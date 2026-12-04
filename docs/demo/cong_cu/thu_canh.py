"""Chạy thử các cảnh của quay_demo.py, không quay, không đọc lời: python thu_canh.py <từ cảnh số> '<json trạng thái>'"""
import json
import sys

from playwright.sync_api import sync_playwright

import quay_demo as q


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    tu, S = int(sys.argv[1]), json.loads(sys.argv[2] if len(sys.argv) > 2 else "{}")
    with sync_playwright() as pw:
        b = pw.chromium.launch()
        ctx = {}
        for vai in (None, "cu_dan", "quan_ly", "tho", "admin"):
            c = b.new_context(viewport=q.KHUNG)
            c.on("page", lambda pg: pg.on("dialog", lambda d: d.accept()))
            if vai:
                p = c.new_page()
                p.goto(q.GOC + "/Home/Login"); p.fill("input[name=Email]", q.TK[vai][0]); p.fill("input[name=Password]", q.TK[vai][1])
                p.click("button[type=submit]"); p.wait_for_load_state("networkidle"); p.close()
            ctx[vai] = c
        for i, (ma, vai, _, lam, _) in enumerate(q.CANH, 1):
            if i < tu or ma == "10_cong_cu_dan":
                continue
            p = ctx[vai].new_page()
            lam(p, S)
            p.close()
            print("OK", ma, json.dumps(S), flush=True)
        b.close()


if __name__ == "__main__":
    main()
