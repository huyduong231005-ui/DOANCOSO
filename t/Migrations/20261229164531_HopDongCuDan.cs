using System;
using Microsoft.EntityFrameworkCore.Migrations;
using Npgsql.EntityFrameworkCore.PostgreSQL.Metadata;

#nullable disable

namespace t.Migrations
{
    /// <inheritdoc />
    public partial class HopDongCuDan : Migration
    {
        /// <inheritdoc />
        protected override void Up(MigrationBuilder migrationBuilder)
        {
            migrationBuilder.CreateTable(
                name: "HopDong",
                columns: table => new
                {
                    HopDongId = table.Column<int>(type: "integer", nullable: false)
                        .Annotation("Npgsql:ValueGenerationStrategy", NpgsqlValueGenerationStrategy.IdentityByDefaultColumn),
                    SoHopDong = table.Column<string>(type: "character varying(40)", maxLength: 40, nullable: false),
                    CuTruId = table.Column<int>(type: "integer", nullable: false),
                    NguoiChoThueId = table.Column<string>(type: "character varying(36)", maxLength: 36, nullable: true),
                    NgayBatDau = table.Column<DateTime>(type: "date", nullable: false),
                    NgayKetThuc = table.Column<DateTime>(type: "date", nullable: true),
                    TienThue = table.Column<decimal>(type: "numeric(18,0)", nullable: true),
                    NgayChamDut = table.Column<DateTime>(type: "date", nullable: true),
                    LyDoChamDut = table.Column<string>(type: "character varying(500)", maxLength: 500, nullable: true),
                    TepQuet = table.Column<string>(type: "character varying(500)", maxLength: 500, nullable: true),
                    GhiChu = table.Column<string>(type: "character varying(1000)", maxLength: 1000, nullable: true),
                    NgayTao = table.Column<DateTime>(type: "timestamp without time zone", nullable: false),
                    NguoiTao = table.Column<string>(type: "character varying(36)", maxLength: 36, nullable: true),
                    NgayCapNhat = table.Column<DateTime>(type: "timestamp without time zone", nullable: true),
                    NguoiCapNhat = table.Column<string>(type: "character varying(36)", maxLength: 36, nullable: true),
                    DaXoa = table.Column<bool>(type: "boolean", nullable: false),
                    NgayXoa = table.Column<DateTime>(type: "timestamp without time zone", nullable: true),
                    NguoiXoa = table.Column<string>(type: "character varying(36)", maxLength: 36, nullable: true)
                },
                constraints: table =>
                {
                    table.PrimaryKey("PK_HopDong", x => x.HopDongId);
                    table.CheckConstraint("CK_HopDong_ChamDut", "\"NgayChamDut\" <= \"NgayKetThuc\"");
                    table.CheckConstraint("CK_HopDong_ThoiHan", "\"NgayKetThuc\" >= \"NgayBatDau\"");
                    table.CheckConstraint("CK_HopDong_ThueCoHan", "\"NguoiChoThueId\" IS NULL OR \"NgayKetThuc\" IS NOT NULL");
                    table.CheckConstraint("CK_HopDong_TienThue", "\"TienThue\" > 0");
                    table.ForeignKey(
                        name: "FK_HopDong_CuTru_CuTruId",
                        column: x => x.CuTruId,
                        principalTable: "CuTru",
                        principalColumn: "CuTruId",
                        onDelete: ReferentialAction.Restrict);
                    table.ForeignKey(
                        name: "FK_HopDong_NguoiDung_NguoiChoThueId",
                        column: x => x.NguoiChoThueId,
                        principalTable: "NguoiDung",
                        principalColumn: "NguoiDungId",
                        onDelete: ReferentialAction.Restrict);
                });

            migrationBuilder.CreateIndex(
                name: "IX_HopDong_CuTruId",
                table: "HopDong",
                column: "CuTruId");

            migrationBuilder.CreateIndex(
                name: "IX_HopDong_NgayKetThuc",
                table: "HopDong",
                column: "NgayKetThuc");

            migrationBuilder.CreateIndex(
                name: "IX_HopDong_NguoiChoThueId",
                table: "HopDong",
                column: "NguoiChoThueId");

            migrationBuilder.CreateIndex(
                name: "UX_HopDong_SoHopDong",
                table: "HopDong",
                column: "SoHopDong",
                unique: true,
                filter: "\"DaXoa\" = false");
        }

        /// <inheritdoc />
        protected override void Down(MigrationBuilder migrationBuilder)
        {
            migrationBuilder.DropTable(
                name: "HopDong");
        }
    }
}
