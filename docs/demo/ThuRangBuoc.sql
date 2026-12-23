-- Phần 4 của demo: gõ thẳng vào PostgreSQL, không qua ứng dụng. Chỉ chạy trên CSDL demo (kiemthu_...), không chạy trên CSDL chính.
-- demo_bon_phan.py chạy từng khối; cũng có thể dán từng khối vào pgAdmin.

-- [1] Thêm căn trùng mã với căn đang có => IX_CanHo_MaCanHo
INSERT INTO "CanHo" ("MaCanHo", "ToaNhaId", "SoTang", "DienTich", "SoPhongNgu", "TinhTrangCanHo", "DaXoa", "NgayTao")
SELECT "MaCanHo", "ToaNhaId", "SoTang", "DienTich", "SoPhongNgu", 0, false, now() FROM "CanHo" WHERE "MaCanHo" = 'A-12.05';

-- [2] Xoá mềm một căn trống rồi cấp mã đó cho căn mới => IX_CanHo_MaCanHo
BEGIN;
UPDATE "CanHo" SET "DaXoa" = true
WHERE "MaCanHo" = (SELECT min("MaCanHo") FROM "CanHo" c WHERE NOT EXISTS (SELECT 1 FROM "CuTru" r WHERE r."CanHoId" = c."CanHoId"));
INSERT INTO "CanHo" ("MaCanHo", "ToaNhaId", "SoTang", "DienTich", "SoPhongNgu", "TinhTrangCanHo", "DaXoa", "NgayTao")
SELECT "MaCanHo", "ToaNhaId", "SoTang", "DienTich", "SoPhongNgu", 0, false, now() FROM "CanHo" WHERE "DaXoa" LIMIT 1;
COMMIT;

-- [3] Bỏ người đại diện của căn đang có người ở => CK_CuTru_DungMotDaiDien
UPDATE "CuTru" SET "LaDaiDien" = false
WHERE "NgayChuyenDi" IS NULL AND "CanHoId" = (SELECT "CanHoId" FROM "CanHo" WHERE "MaCanHo" = 'A-12.05');

-- [4] Đặt mọi người trong căn làm người đại diện => UX_CuTru_DaiDien
UPDATE "CuTru" SET "LaDaiDien" = true
WHERE "NgayChuyenDi" IS NULL AND "CanHoId" = (SELECT "CanHoId" FROM "CanHo" WHERE "MaCanHo" = 'A-12.05');

-- [5] Bàn giao người đại diện trong một giao dịch => được chấp nhận
BEGIN;
CREATE TEMP TABLE nguoi ON COMMIT DROP AS
SELECT min("CuTruId") FILTER (WHERE "LaDaiDien") AS cu, min("CuTruId") FILTER (WHERE NOT "LaDaiDien") AS moi
FROM "CuTru" WHERE "NgayChuyenDi" IS NULL AND "CanHoId" = (SELECT "CanHoId" FROM "CanHo" WHERE "MaCanHo" = 'A-12.05');
UPDATE "CuTru" SET "LaDaiDien" = false WHERE "CuTruId" = (SELECT cu FROM nguoi);
UPDATE "CuTru" SET "LaDaiDien" = true WHERE "CuTruId" = (SELECT moi FROM nguoi);
COMMIT;
