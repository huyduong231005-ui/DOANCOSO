"""Lấy xác suất mức ưu tiên và nguy hiểm của mô hình cho từng câu (chạy tiếp được)."""
import sys,json,math,time; sys.path.insert(0,'D:/DOANCOSO/ml'); sys.stdout.reconfigure(encoding='utf-8')
import run_test as r
from pathlib import Path
RA=Path(__file__).parent; ML=Path('D:/DOANCOSO/ml')
BO={'208':'bo_mu/nhan_chot.jsonl','200':'probe_cases.jsonl','120':'test_cases.jsonl','500':'thuc_te/bo_giu_lai.jsonl','1000':'thuc_nghiem/bo_1000.jsonl'}
def goi(text,mh='qwen3-suco7:latest'):
    p={"model":mh,"messages":[{"role":"system","content":r.SYSTEM_PROMPT},{"role":"user","content":text[:2000]}],"stream":False,"format":"json","think":False,"logprobs":True,"top_logprobs":8,"options":{"temperature":0,"num_ctx":2048,"num_predict":45,"stop":["need_more"]}}
    o=r.post_json("http://127.0.0.1:11434/api/chat",p,180); lp=o['logprobs']; s=''; ra={}
    for x in lp:
        k='uu' if s.endswith('"priority": "') else 'ng' if s.endswith('"is_dangerous":') else 'loai' if s.endswith('"category": "') else None
        if k:
            d={}
            for y in x['top_logprobs']: d[y['token'].strip()]=d.get(y['token'].strip(),0)+math.exp(y['logprob'])
            ra[k]={a:round(b,6) for a,b in d.items()}; ra[k+'_chon']=x['token'].strip()
        s+=x['token']
    return ra
if __name__=='__main__':
    for t in sys.argv[1:]:
        bo=[json.loads(l) for l in open(ML/BO[t],encoding='utf8') if l.strip()]; f=RA/f'xs_{t}.jsonl'
        xong={json.loads(l)['id'] for l in open(f,encoding='utf8')} if f.exists() else set(); t0=time.time()
        with open(f,'a',encoding='utf8') as g:
            for i,c in enumerate(bo):
                if c['id'] in xong: continue
                g.write(json.dumps({'id':c['id'],**goi(c['text'])},ensure_ascii=False)+'\n'); g.flush()
        print(t,len(bo),round(time.time()-t0),'s',flush=True)
