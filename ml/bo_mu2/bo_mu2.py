"""Bộ mù thứ hai: phản ánh gửi SAU bộ 208. Đóng băng ngưỡng, mô hình, script chấm trước khi lấy câu; nhãn khoá trước khi chạy mô hình."""
import sys,json,hashlib,datetime,random; sys.path[:0]=['D:/DOANCOSO/ml/bo_mu','D:/DOANCOSO/ml','D:/DOANCOSO/ml/thuc_te','D:/DOANCOSO/ml/thuc_nghiem']; sys.stdout.reconfigure(encoding='utf-8')
from pathlib import Path
import bo_mu as b
ML=b.ML; GOC=b.GOC; CU=ML/'bo_mu'; H=Path(__file__).parent/'mu2'; H.mkdir(exist_ok=True)
NGUONG, NGUONG_PHU = 0.003, 0.01
b.MOC_MA=max(int(x['ma']) for x in b.doc(CU/'danh_sach_moi.jsonl')); b.HERE=H; b.HAT_GIONG=31122026
def bang():
    f=H/'dong_bang.json'; assert not f.exists()
    f.write_text(json.dumps({'luc':datetime.datetime.now().astimezone().isoformat(timespec='seconds'),'moc_ma':b.MOC_MA,'nguong_chinh':NGUONG,'nguong_phu':NGUONG_PHU,
      'quy_tac':'nguy hiểm = mô hình báo HOẶC luật bắt HOẶC xác suất chữ true ở is_dangerous >= ngưỡng','chon_nguong_tren':'bộ 500, 200, 120 và 208 (208 nay là bộ phát triển)',
      'mo_hinh':b.digest_mo_hinh(),'tep':{p:b.sha(p) for p in map(str,[Path(__file__),Path(__file__).parent/'xac_suat.py',Path(__file__).parent/'phan_tich.py',GOC/'t/Infrastructure/Maintenance/HazardRules.cs',ML/'do_luat.py',ML/'run_test.py'])}},ensure_ascii=False,indent=1),encoding='utf8'); print(f.read_text(encoding='utf8'))
def chon():
    from cham_thuc_te import che_them; from danh_gia_buoc5 import tu; from lap_bo import sach
    cu=[tu(x['text']) for p in ('bo_mu/cau_mu.jsonl','thuc_te/bo_thuc_te.jsonl','train/train_suco7.jsonl') for x in b.doc(ML/p)]
    da,giu=[],[]
    for x in sorted((x for f in H.glob('noi_dung_moi_*.jsonl') for x in b.doc(f)),key=lambda x:int(x['ma'])):
        s=che_them(sach(x['noi_dung'] or '')); w=tu(s)
        if len(s)<b.DAI_IT_NHAT or any(len(w&z)/len(w|z)>=b.GIONG for z in cu+da if w|z): continue
        da.append(w); giu.append({'ma':x['ma'],'text':s,'ngay':x['ngay'],'chuyen_muc':x['chuyen_muc'],'duong_dan':x['duong_dan']})
    random.Random(b.HAT_GIONG).shuffle(giu); b.ghi(H/'cau_mu.jsonl',[{'id':i,**x} for i,x in enumerate(giu,1)]); print('chọn',len(giu),b.sha(H/'cau_mu.jsonl'))
def cham():
    """Chấm đúng một lần, nhãn phải khoá trước."""
    from xac_suat import goi; from phan_tich import cham as dem; from cham_mu import wilson; import do_luat
    d=json.loads((H/'dong_bang.json').read_text(encoding='utf8')); assert all(b.sha(p)==h for p,h in d['tep'].items()) and b.digest_mo_hinh()==d['mo_hinh'],'đã đổi sau đóng băng'
    assert json.loads((H/'khoa_nhan.json').read_text(encoding='utf8'))['sha']==b.sha(H/'nhan_chot.jsonl'); assert not (H/'ket_qua.json').exists()
    D=[]
    for c in b.doc(H/'nhan_chot.jsonl'):
        x=goi(c['text']); D.append({**c,**x,'that':x.get('ng',{}).get('true',0),'goc':x.get('ng_chon')=='true','luat':bool(do_luat.bat(c['text']))})
    b.ghi(H/'tung_cau.jsonl',D); kq={}
    for nhom,loc in (('tất cả',lambda d:1),('mức Cao và Khẩn cấp + câu không nguy',lambda d:not d['dangerous'] or d['priority'] in('high','urgent')),('mức Trung bình trở xuống + câu không nguy',lambda d:not d['dangerous'] or d['priority'] in('medium','low'))):
        E=[d for d in D if d['dangerous'] is not None and loc(d)]
        for ten,g in (('hiện tại',9),('ngưỡng 0,01',NGUONG_PHU),('ngưỡng 0,003',NGUONG)):
            tp,n,fp,m=dem(E,lambda d:d['goc'] or d['luat'] or d['that']>=g); kq[f'{nhom} | {ten}']=dict(tp=tp,n=n,fp=fp,m=m); print(f'{nhom} | {ten}: bắt {tp}/{n}={tp/n:.1%} {wilson(tp,n)}, nhầm {fp}/{m}={fp/m:.1%} {wilson(fp,m)}')
    (H/'ket_qua.json').write_text(json.dumps(kq,ensure_ascii=False,indent=1),encoding='utf8')
if __name__=='__main__':
    {'bang':bang,'danh_sach':b.danh_sach,'noi_dung':lambda *a:b.noi_dung(*a),'chon':chon,'cham':cham}[sys.argv[1]](*sys.argv[2:])
