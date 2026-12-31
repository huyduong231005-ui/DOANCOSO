import sys,json,random,re,time,html; import bo_mu2 as m; b=m.b; import lay_phan_anh as l
R=lambda f:b.doc(b.ML/f)
ds={x['ma']:x for f in('thuc_te/danh_sach.jsonl','thuc_te/tim_kiem.jsonl') for x in R(f)}; pa={x['ma'] for x in R('thuc_te/phan_anh.jsonl')}
C=sorted((x for k,x in ds.items() if k not in pa and b.trong_pham_vi(x['tieu_de'])),key=lambda x:int(x['ma'])); random.Random(31122026).shuffle(C); C=C[:200]
k=int(sys.argv[1]); f=m.H/f'noi_dung_moi_{k+2}.jsonl'; xong={x['ma'] for x in b.doc(f)} if f.exists() else set(); t=l.Trinh()
with open(f,'a',encoding='utf8',newline='\n') as g:
    for x in C[k::2]:
        if x['ma'] in xong: continue
        try: s=t.mo(x['duong_dan'].replace(l.GOC,''))
        except Exception as e: print('lỗi',x['ma'],e); time.sleep(20); continue
        d=l.chu(re.sub(r"<script.*?</script>|<style.*?</style>"," ",s,flags=re.S)); q=re.search(r"(.{15,4000}?)\s*Lượt xem:",d,re.S)
        than,mau=l.che(q.group(1)) if q else '',l.che(html.unescape(x['doan'])).rstrip('. ')[:25]; vt=than.rfind(mau) if mau else -1
        g.write(json.dumps({**x,'noi_dung':than[vt:] if vt>=0 else None},ensure_ascii=False)+'\n'); g.flush()
print(k,len(b.doc(f)),'trống',sum(not x['noi_dung'] for x in b.doc(f)))
