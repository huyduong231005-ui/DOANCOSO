"""Thử các tình huống thực tế dễ lỗi của phân hệ sự cố qua giao diện. In ĐẠT/LỖI cho từng ca.

    python ngoai_le.py
"""
import re
import sys

from playwright.sync_api import sync_playwright

from luong_loi import GOC, chu, mo

KQ = []


def ca(ten, dat, chi_tiet=""):
    KQ.append((ten, dat))
    print(f"{'ĐẠT' if dat else 'LỖI'}  {ten}  {chi_tiet}", flush=True)


def bao(p, tieu_de, mo_ta, muc="1"):
    p.goto(GOC + "/Tenant/Maintenance/Create")
    p.fill("input[name=Title]", tieu_de)
    p.fill("textarea[name=Description]", mo_ta)
    p.select_option("select[name=Priority]", muc)
    p.click("button:has-text('Gửi yêu cầu')")
    p.wait_for_load_state("networkidle")
    m = re.search(r"/Details/(\d+)", p.url)
    return int(m.group(1)) if m else None


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    with sync_playwright() as pw:
        b = pw.chromium.launch()
        cd_ctx, cd = mo(b, "cu_dan")

        # 1. Mô tả mơ hồ -> hỏi lại -> cư dân bổ sung -> phân loại lại, giao thợ
        yc = bao(cd, "Nhờ xem giúp", "Nhà em bị hư rồi, nhờ BQL xem giúp.")
        t = chu(cd)
        ca("mơ hồ: cư dân thấy câu hỏi lại", "Ban quản lý cần thêm thông tin" in t)
        if "Ban quản lý cần thêm thông tin" in t:
            cd.fill("textarea[name=info], input[name=info]", "Vòi nước bồn rửa bát bị rỉ nước liên tục.")
            cd.click("form[action*='AddInfo'] button")
            cd.wait_for_load_state("networkidle")
            t = chu(cd)
            ca("bổ sung: phân loại lại thành nước, giao thợ nước", "Cấp / thoát nước" in t and "Thợ nước" in t, t[t.find("Thông tin"):][:160])
        mo_ho = yc

        # 2. Huỷ trước khi thợ bắt đầu
        yc = bao(cd, "Bóng đèn hỏng", "Bóng đèn phòng ngủ bị cháy, nhờ thay giúp.")
        cd.on("dialog", lambda d: d.accept())
        cd.click("form[action*='ChangeStatus'] button:has-text('Huỷ')")
        cd.wait_for_load_state("networkidle")
        ca("cư dân huỷ trước khi bắt đầu", "Đã huỷ" in chu(cd))

        # 3. Nhập liệu sai và mã độc
        cd.goto(GOC + "/Tenant/Maintenance/Create")
        cd.click("button:has-text('Gửi yêu cầu')")
        cd.wait_for_load_state("networkidle")
        ca("form trống bị chặn, không tạo yêu cầu", "/Create" in cd.url)
        yc_xss = bao(cd, "<b>đậm</b>", "<script>window.__xss=1</script> Vòi nước rỉ <img src=x onerror=window.__xss=2>")
        ca("mã độc trong mô tả không chạy", cd.evaluate("window.__xss") is None and "<script>" in chu(cd))

        # 4. Xem trộm: id yêu cầu không phải của mình
        r = cd.goto(GOC + "/Tenant/Maintenance/Details/2")
        ca("cư dân mở yêu cầu căn khác -> 404", r.status == 404, f"HTTP {r.status}")
        r = cd.goto(GOC + "/Admin/Maintenance")
        ca("cư dân vào trang quản lý bị chặn", "/Admin/Maintenance" not in cd.url or r.status in (403, 404), cd.url)

        # 5. Thợ: tạm dừng phải có lý do, tiếp tục, hoàn tất; cư dân báo chưa khắc phục
        yc = bao(cd, "Ổ cắm lỏng", "Ổ cắm cạnh giường bị lỏng, cắm sạc hay rơi ra.")
        t = chu(cd)
        tho = "Thợ điện" in t
        ca("ổ cắm lỏng giao thợ điện, không khẩn cấp", tho and "Khẩn cấp" not in t, t[t.find("Thông tin"):][:120])
        th_ctx, th = mo(b, "tho")
        r = th.goto(GOC + f"/Staff/Jobs/Details/{mo_ho}")
        ca("thợ điện mở việc của thợ nước -> 404", r.status == 404, f"HTTP {r.status}")
        th.goto(GOC + f"/Staff/Jobs/Details/{yc}")
        th.click("button:has-text('Bắt đầu xử lý')")
        th.wait_for_load_state("networkidle")
        th.fill("input[name=note]", "Chờ mua ổ cắm loại âm tường")
        th.click("button:has-text('Tạm dừng')")
        th.wait_for_load_state("networkidle")
        ca("thợ tạm dừng có lý do", "Tạm dừng" in chu(th))
        th.click("button:has-text('Tiếp tục xử lý')")
        th.wait_for_load_state("networkidle")
        th.fill("textarea[name=resolutionNote]", "Đã thay ổ cắm mới.")
        th.click("button:has-text('Báo hoàn tất')")
        th.wait_for_load_state("networkidle")
        cd.goto(GOC + f"/Tenant/Maintenance/Details/{yc}")
        cd.fill("input[placeholder='Còn lỗi gì?']", "Cắm sạc vẫn bị lỏng.")
        cd.click("button:has-text('Chưa khắc phục')")
        cd.wait_for_load_state("networkidle")
        ca("cư dân báo chưa khắc phục -> quay lại đang xử lý", "Đang xử lý" in chu(cd), chu(cd)[:120])
        th.goto(GOC + "/Staff/Jobs")
        ca("việc quay lại danh sách của thợ", f"Details/{yc}" in th.content())

        # 6. Quản lý từ chối phải có lý do; giao lại cho thợ khác
        ql_ctx, ql = mo(b, "quan_ly")
        yc2 = bao(cd, "Hỏi phí gửi xe", "Cho em hỏi phí gửi xe máy tháng này là bao nhiêu ạ?")
        ql.goto(GOC + f"/Admin/Maintenance/Details/{yc2}")
        nut = ql.locator("form[action*='ChangeStatus']:has(input[name=note]) button:has-text('Từ chối')")
        if nut.count():
            nut.click()
            ql.wait_for_load_state("networkidle")
            ca("từ chối không lý do bị chặn", "Từ chối" not in chu(ql)[:200] or ql.locator("input[name=note]:invalid").count() > 0)
            ql.locator("form[action*='ChangeStatus']:has(button:has-text('Từ chối')) input[name=note]").fill("Không phải sự cố, đã trả lời qua điện thoại.")
            nut.click()
            ql.wait_for_load_state("networkidle")
            ca("quản lý từ chối có lý do", "Từ chối" in chu(ql)[:300])
        else:
            ca("có nút từ chối cho yêu cầu không phải sự cố", False, chu(ql)[:200])
        ql.goto(GOC + f"/Admin/Maintenance/Details/{yc}")
        ql.evaluate("document.querySelectorAll('details').forEach(d => d.open = true)")
        opts = ql.eval_on_selector_all("select[name=AssignedToId] option", "o => o.map(x => [x.value, x.textContent])")
        khac = next((v for v, s in opts if v and "Thợ nước" in s), None)
        if khac:
            ql.select_option("select[name=AssignedToId]", khac)
            ql.click("form[action*='Assign'] button")
            ql.wait_for_load_state("networkidle")
            ca("quản lý giao lại cho thợ khác", "Thợ nước" in chu(ql))
        th.goto(GOC + f"/Staff/Jobs/Details/{yc}")
        ca("thợ cũ không còn mở được việc đã giao lại", th.url.endswith(f"/{yc}") is False or "404" in th.title() or "Không tìm" in chu(th) or th.locator("text=Bắt đầu xử lý").count() == 0)

        print(f"\n{sum(d for _, d in KQ)}/{len(KQ)} đạt")
        b.close()


if __name__ == "__main__":
    main()
