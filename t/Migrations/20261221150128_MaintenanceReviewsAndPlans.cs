using System;
using Microsoft.EntityFrameworkCore.Migrations;
using Npgsql.EntityFrameworkCore.PostgreSQL.Metadata;

#nullable disable

namespace t.Migrations
{
    /// <inheritdoc />
    public partial class MaintenanceReviewsAndPlans : Migration
    {
        /// <inheritdoc />
        protected override void Up(MigrationBuilder migrationBuilder)
        {
            migrationBuilder.CreateTable(
                name: "DuyetMauBaoTri",
                columns: table => new
                {
                    Id = table.Column<int>(type: "integer", nullable: false)
                        .Annotation("Npgsql:ValueGenerationStrategy", NpgsqlValueGenerationStrategy.IdentityByDefaultColumn),
                    DecisionId = table.Column<int>(type: "integer", nullable: false),
                    Approved = table.Column<bool>(type: "boolean", nullable: false),
                    Reviewer = table.Column<string>(type: "text", nullable: false),
                    ReviewedAt = table.Column<DateTime>(type: "timestamp without time zone", nullable: false),
                    TrainingText = table.Column<string>(type: "character varying(1000)", maxLength: 1000, nullable: true),
                    TrainingSummary = table.Column<string>(type: "character varying(200)", maxLength: 200, nullable: true),
                    Category = table.Column<int>(type: "integer", nullable: false),
                    Priority = table.Column<int>(type: "integer", nullable: false),
                    Dangerous = table.Column<bool>(type: "boolean", nullable: false),
                    Handler = table.Column<string>(type: "character varying(40)", maxLength: 40, nullable: true),
                    Question = table.Column<string>(type: "character varying(200)", maxLength: 200, nullable: true),
                    xmin = table.Column<uint>(type: "xid", rowVersion: true, nullable: false)
                },
                constraints: table =>
                {
                    table.PrimaryKey("PK_DuyetMauBaoTri", x => x.Id);
                    table.ForeignKey(
                        name: "FK_DuyetMauBaoTri_NhatKyQuyetDinhBaoTri_DecisionId",
                        column: x => x.DecisionId,
                        principalTable: "NhatKyQuyetDinhBaoTri",
                        principalColumn: "Id",
                        onDelete: ReferentialAction.Restrict);
                });

            migrationBuilder.CreateTable(
                name: "LichKiemTraBaoTri",
                columns: table => new
                {
                    Id = table.Column<int>(type: "integer", nullable: false)
                        .Annotation("Npgsql:ValueGenerationStrategy", NpgsqlValueGenerationStrategy.IdentityByDefaultColumn),
                    BuildingId = table.Column<int>(type: "integer", nullable: false),
                    Floor = table.Column<int>(type: "integer", nullable: true),
                    Category = table.Column<int>(type: "integer", nullable: false),
                    Scheduled = table.Column<DateOnly>(type: "date", nullable: false),
                    CreatedBy = table.Column<string>(type: "text", nullable: false),
                    CreatedAt = table.Column<DateTime>(type: "timestamp without time zone", nullable: false),
                    CompletedBy = table.Column<string>(type: "text", nullable: true),
                    CompletedAt = table.Column<DateTime>(type: "timestamp without time zone", nullable: true),
                    Result = table.Column<string>(type: "character varying(500)", maxLength: 500, nullable: true),
                    xmin = table.Column<uint>(type: "xid", rowVersion: true, nullable: false)
                },
                constraints: table =>
                {
                    table.PrimaryKey("PK_LichKiemTraBaoTri", x => x.Id);
                    table.ForeignKey(
                        name: "FK_LichKiemTraBaoTri_ToaNha_BuildingId",
                        column: x => x.BuildingId,
                        principalTable: "ToaNha",
                        principalColumn: "ToaNhaId",
                        onDelete: ReferentialAction.Restrict);
                });

            migrationBuilder.CreateIndex(
                name: "IX_DuyetMauBaoTri_Approved_ReviewedAt",
                table: "DuyetMauBaoTri",
                columns: new[] { "Approved", "ReviewedAt" });

            migrationBuilder.CreateIndex(
                name: "IX_DuyetMauBaoTri_DecisionId",
                table: "DuyetMauBaoTri",
                column: "DecisionId",
                unique: true);

            migrationBuilder.CreateIndex(
                name: "IX_LichKiemTraBaoTri_BuildingId_Floor_Category",
                table: "LichKiemTraBaoTri",
                columns: new[] { "BuildingId", "Floor", "Category" },
                unique: true,
                filter: "\"CompletedAt\" IS NULL")
                .Annotation("Npgsql:NullsDistinct", false);

            migrationBuilder.CreateIndex(
                name: "IX_LichKiemTraBaoTri_Scheduled",
                table: "LichKiemTraBaoTri",
                column: "Scheduled");
        }

        /// <inheritdoc />
        protected override void Down(MigrationBuilder migrationBuilder)
        {
            migrationBuilder.DropTable(
                name: "DuyetMauBaoTri");

            migrationBuilder.DropTable(
                name: "LichKiemTraBaoTri");
        }
    }
}
