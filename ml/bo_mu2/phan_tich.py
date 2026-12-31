import json,sys,math; sys.path[:0]=['D:/DOANCOSO/ml','D:/DOANCOSO/ml/bo_mu']; sys.stdout.reconfigure(encoding='utf-8')
import do_luat; from xac_suat import BO,ML,RA
from cham_mu import wilson
def nap(t):
    bo={c['id']:c for c in map(json.loads,open(ML/BO[t],encoding='utf8'))}; ra=[]
    for l in open(RA/f'xs_{t}.jsonl',encoding='utf8'):
        x=json.loads(l); c=bo[x['id']]
        if c['dangerous'] is None: continue
        uu,ng=x.get('uu',{}),x.get('ng',{}); 
        ra.append(dict(c,cao=uu.get('high',0)+uu.get('urgent',0),that=ng.get('true',0),luat=bool(do_luat.bat(c['text'])),goc=x.get('ng_chon')=='true'))
    return ra
def cham(D,f):
    tp=sum(d['dangerous'] and f(d) for d in D); n=sum(bool(d['dangerous']) for d in D); fp=sum((not d['dangerous']) and f(d) for d in D); m=len(D)-n
    return tp,n,fp,m
def auc(D,k):
    p=[d[k] for d in D if d['dangerous']]; q=[d[k] for d in D if not d['dangerous']]
    return sum((a>b)+.5*(a==b) for a in p for b in q)/len(p)/len(q)
if __name__=='__main__':
    for t in sys.argv[1:]:
        D=nap(t); print(f'\n{t}: {len(D)} câu, AUC mức={auc(D,"cao"):.3f} cờ={auc(D,"that"):.3f}')
        for ten,f in [('hiện tại',lambda d:d['goc'] or d['luat'])]+[(f'mức>={g}',lambda d,g=g:d['goc'] or d['luat'] or d['cao']>=g) for g in(.4,.3,.2,.15,.1,.07,.05,.03,.02)]:
            tp,n,fp,m=cham(D,f); print(f'  {ten:10} bắt {tp}/{n}={tp/n:.1%} {wilson(tp,n)}  báo nhầm {fp}/{m}={fp/m:.1%}  precision {tp/(tp+fp):.1%}')
