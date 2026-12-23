using Microsoft.EntityFrameworkCore.Migrations;

#nullable disable

namespace t.Migrations
{
    public partial class EnforceResidentRepresentative : Migration
    {
        protected override void Up(MigrationBuilder migrationBuilder)
        {
            migrationBuilder.Sql("""
                LOCK TABLE "CanHo", "CuTru" IN SHARE ROW EXCLUSIVE MODE;

                -- Không tự chọn chủ hộ hoặc sửa lịch sử trên dữ liệu đang vận hành.
                DO $$
                BEGIN
                    IF EXISTS (
                        SELECT 1 FROM "CuTru" r JOIN "CanHo" a USING ("CanHoId")
                        WHERE NOT r."DaXoa" AND r."NgayChuyenDi" IS NULL
                        GROUP BY a."CanHoId", a."DaXoa", a."TinhTrangCanHo"
                        HAVING count(*) FILTER (WHERE r."LaDaiDien") <> 1
                            OR a."DaXoa" OR a."TinhTrangCanHo" = 1
                    ) THEN
                        RAISE EXCEPTION 'Reconcile active residences before applying EnforceResidentRepresentative'
                            USING ERRCODE = '23514', CONSTRAINT = 'CK_CuTru_DungMotDaiDien';
                    END IF;
                END $$;

                CREATE FUNCTION public.lh_check_representative(apt_id integer) RETURNS void
                LANGUAGE plpgsql AS $$
                DECLARE unavailable boolean; living bigint; heads bigint;
                BEGIN
                    -- Tạo phiên bản dòng ở mọi mức cô lập, kể cả khi phiên ghi trước
                    -- là READ COMMITTED còn phiên ghi sau dùng snapshot cố định.
                    -- Không đổi giá trị thời gian và không kích hoạt CT_CanHo_CuTru.
                    UPDATE public."CanHo" SET "NgayCapNhat" = "NgayCapNhat"
                    WHERE "CanHoId" = apt_id
                    RETURNING ("DaXoa" OR "TinhTrangCanHo" = 1) INTO unavailable;
                    IF NOT FOUND THEN RETURN; END IF;
                    SELECT count(*), count(*) FILTER (WHERE "LaDaiDien") INTO living, heads
                    FROM public."CuTru"
                    WHERE "CanHoId" = apt_id AND NOT "DaXoa" AND "NgayChuyenDi" IS NULL;
                    IF living > 0 AND (heads <> 1 OR unavailable) THEN
                        RAISE EXCEPTION 'Occupied apartment % requires one active representative and an available unit', apt_id
                            USING ERRCODE = '23514', CONSTRAINT = 'CK_CuTru_DungMotDaiDien';
                    END IF;
                END $$;

                CREATE FUNCTION public.lh_validate_residency() RETURNS trigger
                LANGUAGE plpgsql AS $$
                BEGIN
                    IF TG_OP = 'DELETE' THEN
                        PERFORM public.lh_check_representative(OLD."CanHoId");
                    ELSIF TG_OP = 'UPDATE' AND OLD."CanHoId" <> NEW."CanHoId" THEN
                        PERFORM public.lh_check_representative(least(OLD."CanHoId", NEW."CanHoId"));
                        PERFORM public.lh_check_representative(greatest(OLD."CanHoId", NEW."CanHoId"));
                    ELSE
                        PERFORM public.lh_check_representative(NEW."CanHoId");
                    END IF;
                    RETURN NULL;
                END $$;

                CREATE CONSTRAINT TRIGGER "CT_CuTru_DaiDien"
                    AFTER INSERT OR DELETE OR UPDATE OF "CanHoId", "DaXoa", "NgayChuyenDi", "LaDaiDien"
                    ON public."CuTru" DEFERRABLE INITIALLY DEFERRED
                    FOR EACH ROW EXECUTE FUNCTION public.lh_validate_residency();
                CREATE CONSTRAINT TRIGGER "CT_CanHo_CuTru"
                    AFTER UPDATE OF "DaXoa", "TinhTrangCanHo" ON public."CanHo"
                    DEFERRABLE INITIALLY DEFERRED
                    FOR EACH ROW EXECUTE FUNCTION public.lh_validate_residency();
                """);
        }

        protected override void Down(MigrationBuilder migrationBuilder)
        {
            migrationBuilder.Sql("""
                DROP TRIGGER "CT_CanHo_CuTru" ON public."CanHo";
                DROP TRIGGER "CT_CuTru_DaiDien" ON public."CuTru";
                DROP FUNCTION public.lh_validate_residency();
                DROP FUNCTION public.lh_check_representative(integer);
                """);
        }
    }
}
