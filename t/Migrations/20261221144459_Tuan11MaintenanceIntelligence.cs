using System;
using Microsoft.EntityFrameworkCore.Migrations;
using Npgsql.EntityFrameworkCore.PostgreSQL.Metadata;

#nullable disable

namespace t.Migrations
{
    /// <inheritdoc />
    public partial class Tuan11MaintenanceIntelligence : Migration
    {
        /// <inheritdoc />
        protected override void Up(MigrationBuilder migrationBuilder)
        {
            migrationBuilder.AddColumn<bool>(
                name: "ChoPhanLoaiAi",
                table: "YeuCauBaoTri",
                type: "boolean",
                nullable: false,
                defaultValue: false);

            migrationBuilder.AddColumn<int>(
                name: "NhomSuCoId",
                table: "YeuCauBaoTri",
                type: "integer",
                nullable: true);

            migrationBuilder.CreateTable(
                name: "CauHinhDieuPhoiTho",
                columns: table => new
                {
                    UserId = table.Column<string>(type: "character varying(36)", maxLength: 36, nullable: false),
                    Available = table.Column<bool>(type: "boolean", nullable: false),
                    BuildingId = table.Column<int>(type: "integer", nullable: true),
                    StartMinute = table.Column<int>(type: "integer", nullable: false),
                    EndMinute = table.Column<int>(type: "integer", nullable: false),
                    MaxActive = table.Column<int>(type: "integer", nullable: false),
                    xmin = table.Column<uint>(type: "xid", rowVersion: true, nullable: false)
                },
                constraints: table =>
                {
                    table.PrimaryKey("PK_CauHinhDieuPhoiTho", x => x.UserId);
                    table.CheckConstraint("CK_DispatchProfile_Capacity", "\"MaxActive\" BETWEEN 1 AND 100");
                    table.CheckConstraint("CK_DispatchProfile_Minutes", "\"StartMinute\" BETWEEN 0 AND 1439 AND \"EndMinute\" BETWEEN 0 AND 1440");
                    table.ForeignKey(
                        name: "FK_CauHinhDieuPhoiTho_NguoiDung_UserId",
                        column: x => x.UserId,
                        principalTable: "NguoiDung",
                        principalColumn: "NguoiDungId",
                        onDelete: ReferentialAction.Cascade);
                    table.ForeignKey(
                        name: "FK_CauHinhDieuPhoiTho_ToaNha_BuildingId",
                        column: x => x.BuildingId,
                        principalTable: "ToaNha",
                        principalColumn: "ToaNhaId",
                        onDelete: ReferentialAction.SetNull);
                });

            migrationBuilder.CreateTable(
                name: "NhatKyQuyetDinhBaoTri",
                columns: table => new
                {
                    Id = table.Column<int>(type: "integer", nullable: false)
                        .Annotation("Npgsql:ValueGenerationStrategy", NpgsqlValueGenerationStrategy.IdentityByDefaultColumn),
                    MaintenanceRequestId = table.Column<int>(type: "integer", nullable: false),
                    Kind = table.Column<int>(type: "integer", nullable: false),
                    CreatedAt = table.Column<DateTime>(type: "timestamp without time zone", nullable: false),
                    ActorId = table.Column<string>(type: "character varying(450)", maxLength: 450, nullable: true),
                    BeforeCategory = table.Column<int>(type: "integer", nullable: true),
                    BeforePriority = table.Column<int>(type: "integer", nullable: true),
                    ModelCategory = table.Column<int>(type: "integer", nullable: true),
                    ModelPriority = table.Column<int>(type: "integer", nullable: true),
                    FinalCategory = table.Column<int>(type: "integer", nullable: true),
                    FinalPriority = table.Column<int>(type: "integer", nullable: true),
                    ModelName = table.Column<string>(type: "character varying(200)", maxLength: 200, nullable: true),
                    RawModelJson = table.Column<string>(type: "text", nullable: true),
                    LatencyMs = table.Column<int>(type: "integer", nullable: true),
                    Detail = table.Column<string>(type: "text", nullable: false)
                },
                constraints: table =>
                {
                    table.PrimaryKey("PK_NhatKyQuyetDinhBaoTri", x => x.Id);
                    table.ForeignKey(
                        name: "FK_NhatKyQuyetDinhBaoTri_YeuCauBaoTri_MaintenanceRequestId",
                        column: x => x.MaintenanceRequestId,
                        principalTable: "YeuCauBaoTri",
                        principalColumn: "YeuCauBaoTriId",
                        onDelete: ReferentialAction.Restrict);
                });

            migrationBuilder.CreateTable(
                name: "NhomSuCoBaoTri",
                columns: table => new
                {
                    Id = table.Column<int>(type: "integer", nullable: false)
                        .Annotation("Npgsql:ValueGenerationStrategy", NpgsqlValueGenerationStrategy.IdentityByDefaultColumn),
                    CreatedAt = table.Column<DateTime>(type: "timestamp without time zone", nullable: false),
                    CreatedById = table.Column<string>(type: "character varying(450)", maxLength: 450, nullable: true)
                },
                constraints: table =>
                {
                    table.PrimaryKey("PK_NhomSuCoBaoTri", x => x.Id);
                });

            migrationBuilder.CreateIndex(
                name: "IX_YeuCauBaoTri_ChoPhanLoaiAi",
                table: "YeuCauBaoTri",
                column: "ChoPhanLoaiAi");

            migrationBuilder.CreateIndex(
                name: "IX_YeuCauBaoTri_NhomSuCoId",
                table: "YeuCauBaoTri",
                column: "NhomSuCoId");

            migrationBuilder.CreateIndex(
                name: "IX_CauHinhDieuPhoiTho_BuildingId",
                table: "CauHinhDieuPhoiTho",
                column: "BuildingId");

            migrationBuilder.CreateIndex(
                name: "IX_NhatKyQuyetDinhBaoTri_MaintenanceRequestId_CreatedAt",
                table: "NhatKyQuyetDinhBaoTri",
                columns: new[] { "MaintenanceRequestId", "CreatedAt" });

            migrationBuilder.AddForeignKey(
                name: "FK_YeuCauBaoTri_NhomSuCoBaoTri_NhomSuCoId",
                table: "YeuCauBaoTri",
                column: "NhomSuCoId",
                principalTable: "NhomSuCoBaoTri",
                principalColumn: "Id",
                onDelete: ReferentialAction.Restrict);
        }

        /// <inheritdoc />
        protected override void Down(MigrationBuilder migrationBuilder)
        {
            migrationBuilder.DropForeignKey(
                name: "FK_YeuCauBaoTri_NhomSuCoBaoTri_NhomSuCoId",
                table: "YeuCauBaoTri");

            migrationBuilder.DropTable(
                name: "CauHinhDieuPhoiTho");

            migrationBuilder.DropTable(
                name: "NhatKyQuyetDinhBaoTri");

            migrationBuilder.DropTable(
                name: "NhomSuCoBaoTri");

            migrationBuilder.DropIndex(
                name: "IX_YeuCauBaoTri_ChoPhanLoaiAi",
                table: "YeuCauBaoTri");

            migrationBuilder.DropIndex(
                name: "IX_YeuCauBaoTri_NhomSuCoId",
                table: "YeuCauBaoTri");

            migrationBuilder.DropColumn(
                name: "ChoPhanLoaiAi",
                table: "YeuCauBaoTri");

            migrationBuilder.DropColumn(
                name: "NhomSuCoId",
                table: "YeuCauBaoTri");
        }
    }
}
