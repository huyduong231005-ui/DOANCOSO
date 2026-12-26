"""Chạy bộ 1.000 dòng qua ứng dụng thật: đăng nhập cư dân mẫu, gửi từng sự cố bằng form, rồi đọc kết quả từ CSDL.

Dùng bản SAO CSDL (tên kết thúc _thu), thư chỉ ghi nhật ký; không đụng CSDL thật.
    python chay_qua_ung_dung.py ai          # AI bật (Ollama ở 127.0.0.1:11434)
    python chay_qua_ung_dung.py tat         # AI tắt: chỉ còn luật từ khoá
    python chay_qua_ung_dung.py ai ../thuc_te/bo_thuc_te.jsonl     # chạy bộ khác, kết quả ghi cạnh bộ đó
Kết quả: ket_qua_ai.jsonl / ket_qua_tat.jsonl, kèm ket_qua_*.meta.json (thời điểm, mô hình, phiên bản).
"""
import http.cookiejar
import json
import os
import re
import subprocess
import sys
import tempfile
import time
import urllib.parse
import urllib.request
from datetime import datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "docs" / "baocao" / "tools"))
import pgenv  # noqa: E402

sys.stdout.reconfigure(encoding="utf-8")
CHE_DO = sys.argv[1]
BO = (HERE / (sys.argv[2] if len(sys.argv) > 2 else "bo_1000.jsonl")).resolve()
assert CHE_DO in ("ai", "tat")
OLLAMA = "http://127.0.0.1:11434"
BASE = "http://localhost:5082"
c = pgenv.conn()
DB = c["Database"] + "_thu"
ENV = {**os.environ, "PGPASSWORD": c["Password"], "PGCLIENTENCODING": "UTF8"}
LOAI = {"plumbing": "Plumbing", "electrical": "Electrical", "appliance": "Appliance", "structural": "Structural",
        "cleaning": "Cleaning", "pest": "Pest", "network": "Network", "other": "Other"}


def sql(q):
    r = subprocess.run([str(pgenv.PSQL), "-h", c["Host"], "-p", c.get("Port", "5432"), "-U", c["Username"], "-d", DB, "-v",
                        "ON_ERROR_STOP=1", "-tA", "-q"], input=q, capture_output=True, text=True, encoding="utf-8", env=ENV)
    assert r.returncode == 0, r.stderr
    return r.stdout.strip()


class CuDan:
    def __init__(self):
        self.o = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar()))
        self.post("/Home/Login", {"Email": "renter@luxehaven.vn", "Password": os.environ["Demo__Password"]})
        self.tk = self.token("/Tenant/Maintenance/Create")

    def token(self, trang):
        html = self.o.open(BASE + trang, timeout=60).read().decode("utf8")
        return re.search(r'name="__RequestVerificationToken"[^>]*value="([^"]+)"', html).group(1)

    def post(self, trang, du_lieu, tk=None):
        d = urllib.parse.urlencode({**du_lieu, "__RequestVerificationToken": tk or self.token(trang)}).encode()
        return self.o.open(BASE + trang, d, timeout=120)

    def gui(self, ca):
        t = time.perf_counter()
        r = self.post("/Tenant/Maintenance/Create", {
            "Title": f"TN {ca['id']:04d}", "Description": ca["text"], "Category": LOAI[ca["cu_dan_chon_loai"]],
            "Priority": ca["cu_dan_chon_muc"].capitalize(), "CommonArea": "false"}, self.tk)
        giay = time.perf_counter() - t
        m = re.search(r"/Details/(\d+)", r.url)
        assert m, (ca["id"], r.url)
        return int(m.group(1)), round(giay, 2)


def main():
    ds = [json.loads(x) for x in BO.read_text(encoding="utf8").splitlines()]
    env = {**os.environ, "ASPNETCORE_ENVIRONMENT": "Development",
           "Ollama__BaseUrl": OLLAMA if CHE_DO == "ai" else " ",      # chuỗi trắng = tắt AI có chủ ý
           "Logging__LogLevel__Default": "Warning",
           "ConnectionStrings__DefaultConnection": ";".join(f"{k}={v}" for k, v in {**c, "Database": DB}.items())}
    for k in [k for k in env if k.startswith("Smtp__")]:
        del env[k]
    cwd = tempfile.mkdtemp()          # thư mục không có .env nên không rơi về CSDL thật
    log = open(os.path.join(cwd, "app.log"), "w", encoding="utf8")
    app = subprocess.Popen(["dotnet", str(ROOT / "t/bin/Debug/net10.0/t.dll"), "--contentRoot", str(ROOT / "t"), "--urls", BASE],
                           cwd=cwd, env=env, stdout=log, stderr=log)
    try:
        for _ in range(60):
            try:
                urllib.request.urlopen(BASE + "/Home/Login", timeout=3)
                break
            except Exception:
                time.sleep(1)
        time.sleep(12 if CHE_DO == "ai" else 2)      # chờ nạp sẵn mô hình
        truoc = int(sql('select count(*) from "YeuCauSuCo"'))
        bat_dau = datetime.now()
        p, gui = CuDan(), {}
        for k, ca in enumerate(ds, 1):
            gui[ca["id"]] = (*p.gui(ca), datetime.now().strftime("%H:%M:%S"))
            if k % 100 == 0:
                print(k, "dòng", round((datetime.now() - bat_dau).total_seconds()), "giây", flush=True)
        ket_thuc = datetime.now()
        ids = ",".join(str(v[0]) for v in gui.values())
        rows = {json.loads(x)["ma"]: json.loads(x) for x in sql(f'''select json_build_object(
            'ma', y."YeuCauSuCoId", 'so', y."SoYeuCau", 'loai', y."LoaiSuCo", 'muc', y."MucUuTienId", 'trang_thai', y."TrangThaiYeuCau",
            'tho', n."Email", 'ai', (select p."KetQuaMoHinh" from "NhatKyPhanLoai" p where p."YeuCauSuCoId"=y."YeuCauSuCoId" order by p."NhatKyPhanLoaiId" desc limit 1), 'phut_han', extract(epoch from (y."HanXuLy" - y."NgayBao"))/60,
            'phut_sla', s."PhutHoanTat", 'lich_su', (select count(*) from "LichSuYeuCau" l where l."YeuCauSuCoId"=y."YeuCauSuCoId"),
            'mo_ta', y."MoTa") from "YeuCauSuCo" y left join "NguoiDung" n on n."NguoiDungId"=y."NguoiPhuTrachId"
            join "MucUuTien" s on s."MucUuTienId"=y."MucUuTienId" where y."YeuCauSuCoId" in ({ids})''').splitlines()}
        them = int(sql('select count(*) from "YeuCauSuCo"')) - truoc
        with open(BO.parent / f"ket_qua_{CHE_DO}.jsonl", "w", encoding="utf8", newline="\n") as f:
            for ca in ds:
                ma, giay, gio = gui[ca["id"]]
                f.write(json.dumps({"id": ca["id"], "gio_gui": gio, "giay": giay, **rows[ma]}, ensure_ascii=False) + "\n")
        (BO.parent / f"ket_qua_{CHE_DO}.meta.json").write_text(json.dumps({
            "che_do": CHE_DO, "bat_dau": bat_dau.isoformat(timespec="seconds"), "ket_thuc": ket_thuc.isoformat(timespec="seconds"),
            "so_dong_gui": len(gui), "so_dong_them_trong_csdl": them, "mo_hinh": "qwen3-suco5" if CHE_DO == "ai" else "tắt",
            "ollama": json.load(urllib.request.urlopen(OLLAMA + "/api/version"))["version"] if CHE_DO == "ai" else None},
            ensure_ascii=False, indent=1), encoding="utf8")
        print("xong", them)
    finally:
        app.terminate()
        app.wait()
        log.close()
        print(os.path.join(cwd, "app.log"))


if __name__ == "__main__":
    main()
