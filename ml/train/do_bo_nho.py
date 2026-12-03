"""Đo bộ nhớ GPU và thời gian một lượt train của train_may.py (một câu dài nhất), để chọn cấu hình vừa GPU 4 GB."""
import sys
import time

import torch
from peft import LoraConfig, get_peft_model

import train_may as t

GB = lambda: f"{torch.cuda.memory_allocated() / 2 ** 30:.2f}/{torch.cuda.max_memory_allocated() / 2 ** 30:.2f} GB"


def main(muc):
    sys.stdout.reconfigure(encoding="utf-8")
    tok = t.AutoTokenizer.from_pretrained(t.GOC)
    m = t.AutoModelForCausalLM.from_pretrained(
        t.GOC, device_map=t.CHIA, dtype=torch.float16,
        quantization_config=t.BitsAndBytesConfig(load_in_4bit=True, bnb_4bit_quant_type="nf4", bnb_4bit_use_double_quant=True,
                                                 bnb_4bit_compute_dtype=torch.float16))
    print("nạp xong", GB(), "embed ở", m.model.embed_tokens.weight.device, m.model.embed_tokens.weight.dtype, flush=True)
    m.gradient_checkpointing_enable(gradient_checkpointing_kwargs={"use_reentrant": False})
    m.enable_input_require_grads()
    m = get_peft_model(m, LoraConfig(r=16, lora_alpha=16, lora_dropout=0, bias="none", task_type="CAUSAL_LM", target_modules=muc))
    m.train()
    print("LoRA", GB(), flush=True)
    bo = t.BoDuLieu(t.doc(t.HERE / "train_suco6.jsonl")[:400], tok)
    ids, nhan = max(bo.mau, key=lambda x: len(x[0]))
    x = {"input_ids": torch.tensor([ids]).to(0), "attention_mask": torch.ones(1, len(ids), dtype=torch.long).to(0), "labels": torch.tensor([nhan]).to(0)}
    opt = torch.optim.AdamW([p for p in m.parameters() if p.requires_grad], lr=1e-5)
    for i in range(3):
        a = time.time()
        k = int((x["labels"][0] != -100).sum()) + 1
        out = m(input_ids=x["input_ids"], attention_mask=x["attention_mask"], logits_to_keep=k)
        loss = torch.nn.functional.cross_entropy(out.logits[0, :-1].float(), x["labels"][0, -(k - 1):].to(out.logits.device))
        loss.backward()
        opt.step()
        opt.zero_grad()
        torch.cuda.synchronize()
        print(f"lượt {i}: {time.time() - a:.1f} giây, {len(ids)} token, loss {loss.item():.3f}, GPU {GB()}", flush=True)


if __name__ == "__main__":
    main(sys.argv[1].split(",") if len(sys.argv) > 1 else ["q_proj", "k_proj", "v_proj", "o_proj", "gate_proj", "up_proj", "down_proj"])
