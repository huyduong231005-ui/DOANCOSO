using Microsoft.EntityFrameworkCore.Migrations;

#nullable disable

namespace t.Migrations
{
    /// <inheritdoc />
    public partial class ReserveApartmentCodes : Migration
    {
        /// <inheritdoc />
        protected override void Up(MigrationBuilder migrationBuilder)
        {
            migrationBuilder.Sql("""
                LOCK TABLE "CanHo" IN ACCESS EXCLUSIVE MODE;
                DO $$
                DECLARE
                    duplicate_code text;
                BEGIN
                    SELECT "MaCanHo" INTO duplicate_code
                    FROM "CanHo"
                    GROUP BY "MaCanHo"
                    HAVING COUNT(*) > 1
                    ORDER BY "MaCanHo"
                    LIMIT 1;

                    IF FOUND THEN
                        RAISE EXCEPTION 'Duplicate apartment unit code %. Reconcile active and deleted records before applying ReserveApartmentCodes.', duplicate_code
                            USING ERRCODE = '23505';
                    END IF;
                END $$;
                """);

            migrationBuilder.DropIndex(
                name: "IX_CanHo_MaCanHo",
                table: "CanHo");

            migrationBuilder.CreateIndex(
                name: "IX_CanHo_MaCanHo",
                table: "CanHo",
                column: "MaCanHo",
                unique: true);
        }

        /// <inheritdoc />
        protected override void Down(MigrationBuilder migrationBuilder)
        {
            migrationBuilder.DropIndex(
                name: "IX_CanHo_MaCanHo",
                table: "CanHo");

            migrationBuilder.CreateIndex(
                name: "IX_CanHo_MaCanHo",
                table: "CanHo",
                column: "MaCanHo",
                unique: true,
                filter: "\"DaXoa\" = false");
        }
    }
}
