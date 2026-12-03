"""Train suco6 ngay trên máy (GPU 4 GB), cùng cách làm với notebook Kaggle: Qwen3-4B 4-bit + LoRA r=16 trên mọi lớp chiếu,
3 epoch, lr 2e-4, lô hiệu dụng 16, chỉ tính loss trên phần JSON trả lời. Lưu checkpoint thường xuyên để chạy tiếp được.

    ..\\.venv-train\\Scripts\\python train_may.py            # train (chạy tiếp từ checkpoint nếu có)
    ..\\.venv-train\\Scripts\\python train_may.py --thu 8    # chạy thử 8 bước để xem bộ nhớ, tốc độ
    ..\\.venv-train\\Scripts\\python train_may.py --gop      # gộp LoRA vào mô hình gốc (fp16) để đưa vào Ollama
"""
import argparse
import json
import os
import sys
from pathlib import Path

os.environ.setdefault("HF_HOME", r"D:\huggingface")
os.environ.setdefault("PYTORCH_CUDA_ALLOC_CONF", "expandable_segments:True")

import torch  # noqa: E402
from peft import LoraConfig, PeftModel, get_peft_model  # noqa: E402
from transformers import (AutoModelForCausalLM, AutoTokenizer, BitsAndBytesConfig, Trainer,  # noqa: E402
                          TrainingArguments)

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from run_test import SYSTEM_PROMPT  # noqa: E402  (notebook phải dùng đúng prompt này)

GOC = "Qwen/Qwen3-4B"
RA = HERE / "may_suco6"
FIELDS = ["category", "handler", "priority", "is_dangerous", "need_more_info", "follow_up_question", "summary"]
MAX_LEN = 1024
CHIA = {"": 0}


def doc(p):
    return [json.loads(x) for x in p.read_text(encoding="utf8").splitlines() if x.strip()]


class BoDuLieu(torch.utils.data.Dataset):
    """Mỗi mẫu: prompt hệ thống + câu cư dân (không tính loss) + JSON trả lời + <|im_end|> (tính loss)."""

    def __init__(self, hang, tok):
        self.mau = []
        for r in hang:
            vao = tok.apply_chat_template([{"role": "system", "content": SYSTEM_PROMPT}, {"role": "user", "content": r["text"]}],
                                          tokenize=False, add_generation_prompt=True, enable_thinking=False)
            ra = json.dumps({k: r[k] for k in FIELDS}, ensure_ascii=False) + "<|im_end|>\n"
            a, b = tok(vao, add_special_tokens=False)["input_ids"], tok(ra, add_special_tokens=False)["input_ids"]
            ids = (a + b)[:MAX_LEN]
            self.mau.append((ids, ([-100] * len(a) + b)[:MAX_LEN]))
        self.dai = max(len(i) for i, _ in self.mau)

    def __len__(self):
        return len(self.mau)

    def __getitem__(self, i):
        ids, nhan = self.mau[i]
        return {"input_ids": ids, "labels": nhan}


def ghep(lo):
    n = max(len(x["input_ids"]) for x in lo)
    pad = lambda v, x: v + [x] * (n - len(v))
    return {"input_ids": torch.tensor([pad(x["input_ids"], 0) for x in lo]),
            "labels": torch.tensor([pad(x["labels"], -100) for x in lo]),
            "attention_mask": torch.tensor([[1] * len(x["input_ids"]) + [0] * (n - len(x["input_ids"])) for x in lo])}


class TrainerGon(Trainer):
    """Chỉ tính logits ở phần trả lời (cuối chuỗi): bỏ được ma trận 151k từ × cả câu, đủ cho GPU 4 GB.
    Lô 1 câu nên không có đệm, phần trả lời luôn nằm cuối."""

    def compute_loss(self, model, inputs, return_outputs=False, num_items_in_batch=None):
        nhan = inputs["labels"]
        k = int((nhan[0] != -100).sum()) + 1
        out = model(input_ids=inputs["input_ids"], attention_mask=inputs["attention_mask"], logits_to_keep=k)
        lg = out.logits[:, :-1, :].float()
        dich = nhan[:, -(k - 1):]
        loss = torch.nn.functional.cross_entropy(lg.reshape(-1, lg.size(-1)), dich.reshape(-1), ignore_index=-100)
        return (loss, out) if return_outputs else loss


def train(thu):
    tok = AutoTokenizer.from_pretrained(GOC)
    model = AutoModelForCausalLM.from_pretrained(
        GOC, device_map=CHIA, dtype=torch.float16,
        quantization_config=BitsAndBytesConfig(load_in_4bit=True, bnb_4bit_quant_type="nf4", bnb_4bit_use_double_quant=True,
                                               bnb_4bit_compute_dtype=torch.float16))
    # Không dùng prepare_model_for_kbit_training: nó đổi bảng từ vựng sang fp32 (1,6 GB), GPU 4 GB không chứa nổi.
    model.gradient_checkpointing_enable(gradient_checkpointing_kwargs={"use_reentrant": False})
    model.enable_input_require_grads()
    model = get_peft_model(model, LoraConfig(r=16, lora_alpha=16, lora_dropout=0, bias="none", task_type="CAUSAL_LM",
                                             target_modules=["q_proj", "k_proj", "v_proj", "o_proj", "gate_proj", "up_proj", "down_proj"]))
    model.print_trainable_parameters()
    tr, va = BoDuLieu(doc(HERE / "train_suco6.jsonl"), tok), BoDuLieu(doc(HERE / "val_suco6.jsonl"), tok)
    print("mẫu", len(tr), len(va), "dài nhất", tr.dai, "token", flush=True)
    args = TrainingArguments(
        output_dir=str(RA / "checkpoint"), per_device_train_batch_size=1, gradient_accumulation_steps=16, per_device_eval_batch_size=1,
        num_train_epochs=3, max_steps=thu or -1, learning_rate=2e-4, warmup_steps=10, lr_scheduler_type="linear", weight_decay=0.01,
        optim="paged_adamw_8bit", fp16=True, logging_steps=5, eval_strategy="no" if thu else "epoch",
        save_strategy="no" if thu else "steps", save_steps=20, save_total_limit=2, seed=3407, report_to="none",
        group_by_length=True, dataloader_num_workers=0, gradient_checkpointing=True,
        gradient_checkpointing_kwargs={"use_reentrant": False})
    t = TrainerGon(model=model, args=args, train_dataset=tr, eval_dataset=va, data_collator=ghep)
    ck = sorted((RA / "checkpoint").glob("checkpoint-*"), key=lambda p: int(p.name.split("-")[1])) if not thu else []
    t.train(resume_from_checkpoint=str(ck[-1]) if ck else None)
    print("GPU tối đa", round(torch.cuda.max_memory_allocated() / 2 ** 30, 2), "GB", flush=True)
    if not thu:
        model.save_pretrained(RA / "lora")
        tok.save_pretrained(RA / "lora")
        print(json.dumps(t.state.log_history, ensure_ascii=False)[-3000:])


def gop():
    """Gộp LoRA vào bản fp16 trên CPU (cần khoảng 16 GB RAM), lưu safetensors để `ollama create --quantize q4_K_M`."""
    tok = AutoTokenizer.from_pretrained(RA / "lora")
    goc = AutoModelForCausalLM.from_pretrained(GOC, torch_dtype=torch.float16, device_map={"": "cpu"}, low_cpu_mem_usage=True)
    m = PeftModel.from_pretrained(goc, RA / "lora").merge_and_unload()
    m.save_pretrained(RA / "gop", safe_serialization=True, max_shard_size="2GB")
    tok.save_pretrained(RA / "gop")
    print("đã gộp:", RA / "gop")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("--thu", type=int, default=0)
    ap.add_argument("--gop", action="store_true")
    a = ap.parse_args()
    gop() if a.gop else train(a.thu)
