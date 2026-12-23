using Microsoft.EntityFrameworkCore.Migrations;

#nullable disable

namespace t.Migrations
{
    /// <inheritdoc />
    public partial class Tuan11TenCotTiengViet : Migration
    {
        /// <inheritdoc />
        protected override void Up(MigrationBuilder migrationBuilder)
        {
            migrationBuilder.DropForeignKey(
                name: "FK_CauHinhDieuPhoiTho_NguoiDung_UserId",
                table: "CauHinhDieuPhoiTho");

            migrationBuilder.DropForeignKey(
                name: "FK_CauHinhDieuPhoiTho_ToaNha_BuildingId",
                table: "CauHinhDieuPhoiTho");

            migrationBuilder.DropForeignKey(
                name: "FK_DuyetMauBaoTri_NhatKyQuyetDinhBaoTri_DecisionId",
                table: "DuyetMauBaoTri");

            migrationBuilder.DropForeignKey(
                name: "FK_LichKiemTraBaoTri_ToaNha_BuildingId",
                table: "LichKiemTraBaoTri");

            migrationBuilder.DropForeignKey(
                name: "FK_NhatKyQuyetDinhBaoTri_YeuCauBaoTri_MaintenanceRequestId",
                table: "NhatKyQuyetDinhBaoTri");

            migrationBuilder.DropIndex(
                name: "IX_LichKiemTraBaoTri_BuildingId_Floor_Category",
                table: "LichKiemTraBaoTri");

            migrationBuilder.DropCheckConstraint(
                name: "CK_DispatchProfile_Capacity",
                table: "CauHinhDieuPhoiTho");

            migrationBuilder.DropCheckConstraint(
                name: "CK_DispatchProfile_Minutes",
                table: "CauHinhDieuPhoiTho");

            migrationBuilder.RenameColumn(
                name: "Revision",
                table: "NhomSuCoBaoTri",
                newName: "PhienBan");

            migrationBuilder.RenameColumn(
                name: "CreatedById",
                table: "NhomSuCoBaoTri",
                newName: "NguoiTao");

            migrationBuilder.RenameColumn(
                name: "CreatedAt",
                table: "NhomSuCoBaoTri",
                newName: "NgayTao");

            migrationBuilder.RenameColumn(
                name: "Id",
                table: "NhomSuCoBaoTri",
                newName: "NhomSuCoBaoTriId");

            migrationBuilder.RenameColumn(
                name: "RawModelJson",
                table: "NhatKyQuyetDinhBaoTri",
                newName: "KetQuaMoHinh");

            migrationBuilder.RenameColumn(
                name: "ModelPriority",
                table: "NhatKyQuyetDinhBaoTri",
                newName: "MucUuTienAi");

            migrationBuilder.RenameColumn(
                name: "ModelName",
                table: "NhatKyQuyetDinhBaoTri",
                newName: "TenMoHinh");

            migrationBuilder.RenameColumn(
                name: "ModelCategory",
                table: "NhatKyQuyetDinhBaoTri",
                newName: "LoaiSuCoAi");

            migrationBuilder.RenameColumn(
                name: "MaintenanceRequestId",
                table: "NhatKyQuyetDinhBaoTri",
                newName: "YeuCauBaoTriId");

            migrationBuilder.RenameColumn(
                name: "LatencyMs",
                table: "NhatKyQuyetDinhBaoTri",
                newName: "ThoiGianPhanLoaiMs");

            migrationBuilder.RenameColumn(
                name: "Kind",
                table: "NhatKyQuyetDinhBaoTri",
                newName: "LoaiQuyetDinh");

            migrationBuilder.RenameColumn(
                name: "FinalPriority",
                table: "NhatKyQuyetDinhBaoTri",
                newName: "MucUuTienSau");

            migrationBuilder.RenameColumn(
                name: "FinalCategory",
                table: "NhatKyQuyetDinhBaoTri",
                newName: "LoaiSuCoSau");

            migrationBuilder.RenameColumn(
                name: "Detail",
                table: "NhatKyQuyetDinhBaoTri",
                newName: "NoiDung");

            migrationBuilder.RenameColumn(
                name: "CreatedAt",
                table: "NhatKyQuyetDinhBaoTri",
                newName: "ThoiDiem");

            migrationBuilder.RenameColumn(
                name: "BeforePriority",
                table: "NhatKyQuyetDinhBaoTri",
                newName: "MucUuTienTruoc");

            migrationBuilder.RenameColumn(
                name: "BeforeCategory",
                table: "NhatKyQuyetDinhBaoTri",
                newName: "LoaiSuCoTruoc");

            migrationBuilder.RenameColumn(
                name: "ActorId",
                table: "NhatKyQuyetDinhBaoTri",
                newName: "NguoiThucHien");

            migrationBuilder.RenameColumn(
                name: "Id",
                table: "NhatKyQuyetDinhBaoTri",
                newName: "NhatKyQuyetDinhBaoTriId");

            migrationBuilder.RenameIndex(
                name: "IX_NhatKyQuyetDinhBaoTri_MaintenanceRequestId_CreatedAt",
                table: "NhatKyQuyetDinhBaoTri",
                newName: "IX_NhatKyQuyetDinhBaoTri_YeuCauBaoTriId_ThoiDiem");

            migrationBuilder.RenameColumn(
                name: "Scheduled",
                table: "LichKiemTraBaoTri",
                newName: "NgayKiemTra");

            migrationBuilder.RenameColumn(
                name: "Result",
                table: "LichKiemTraBaoTri",
                newName: "KetQua");

            migrationBuilder.RenameColumn(
                name: "Floor",
                table: "LichKiemTraBaoTri",
                newName: "SoTang");

            migrationBuilder.RenameColumn(
                name: "CreatedBy",
                table: "LichKiemTraBaoTri",
                newName: "NguoiTao");

            migrationBuilder.RenameColumn(
                name: "CreatedAt",
                table: "LichKiemTraBaoTri",
                newName: "NgayTao");

            migrationBuilder.RenameColumn(
                name: "CompletedBy",
                table: "LichKiemTraBaoTri",
                newName: "NguoiHoanThanh");

            migrationBuilder.RenameColumn(
                name: "CompletedAt",
                table: "LichKiemTraBaoTri",
                newName: "NgayHoanThanh");

            migrationBuilder.RenameColumn(
                name: "Category",
                table: "LichKiemTraBaoTri",
                newName: "LoaiSuCo");

            migrationBuilder.RenameColumn(
                name: "BuildingId",
                table: "LichKiemTraBaoTri",
                newName: "ToaNhaId");

            migrationBuilder.RenameColumn(
                name: "Id",
                table: "LichKiemTraBaoTri",
                newName: "LichKiemTraBaoTriId");

            migrationBuilder.RenameIndex(
                name: "IX_LichKiemTraBaoTri_Scheduled",
                table: "LichKiemTraBaoTri",
                newName: "IX_LichKiemTraBaoTri_NgayKiemTra");

            migrationBuilder.RenameColumn(
                name: "TrainingText",
                table: "DuyetMauBaoTri",
                newName: "NoiDungMau");

            migrationBuilder.RenameColumn(
                name: "TrainingSummary",
                table: "DuyetMauBaoTri",
                newName: "TomTatMau");

            migrationBuilder.RenameColumn(
                name: "Reviewer",
                table: "DuyetMauBaoTri",
                newName: "NguoiDuyet");

            migrationBuilder.RenameColumn(
                name: "ReviewedAt",
                table: "DuyetMauBaoTri",
                newName: "NgayDuyet");

            migrationBuilder.RenameColumn(
                name: "Question",
                table: "DuyetMauBaoTri",
                newName: "CauHoiLai");

            migrationBuilder.RenameColumn(
                name: "Priority",
                table: "DuyetMauBaoTri",
                newName: "MucUuTien");

            migrationBuilder.RenameColumn(
                name: "Handler",
                table: "DuyetMauBaoTri",
                newName: "NhomXuLy");

            migrationBuilder.RenameColumn(
                name: "DecisionId",
                table: "DuyetMauBaoTri",
                newName: "NhatKyQuyetDinhBaoTriId");

            migrationBuilder.RenameColumn(
                name: "Dangerous",
                table: "DuyetMauBaoTri",
                newName: "CoNguyHiem");

            migrationBuilder.RenameColumn(
                name: "Category",
                table: "DuyetMauBaoTri",
                newName: "LoaiSuCo");

            migrationBuilder.RenameColumn(
                name: "Approved",
                table: "DuyetMauBaoTri",
                newName: "DaDuyet");

            migrationBuilder.RenameColumn(
                name: "Id",
                table: "DuyetMauBaoTri",
                newName: "DuyetMauBaoTriId");

            migrationBuilder.RenameIndex(
                name: "IX_DuyetMauBaoTri_DecisionId",
                table: "DuyetMauBaoTri",
                newName: "IX_DuyetMauBaoTri_NhatKyQuyetDinhBaoTriId");

            migrationBuilder.RenameIndex(
                name: "IX_DuyetMauBaoTri_Approved_ReviewedAt",
                table: "DuyetMauBaoTri",
                newName: "IX_DuyetMauBaoTri_DaDuyet_NgayDuyet");

            migrationBuilder.RenameColumn(
                name: "StartMinute",
                table: "CauHinhDieuPhoiTho",
                newName: "PhutVaoCa");

            migrationBuilder.RenameColumn(
                name: "MaxActive",
                table: "CauHinhDieuPhoiTho",
                newName: "SoViecToiDa");

            migrationBuilder.RenameColumn(
                name: "EndMinute",
                table: "CauHinhDieuPhoiTho",
                newName: "PhutHetCa");

            migrationBuilder.RenameColumn(
                name: "BuildingId",
                table: "CauHinhDieuPhoiTho",
                newName: "ToaNhaId");

            migrationBuilder.RenameColumn(
                name: "Available",
                table: "CauHinhDieuPhoiTho",
                newName: "SanSang");

            migrationBuilder.RenameColumn(
                name: "UserId",
                table: "CauHinhDieuPhoiTho",
                newName: "NguoiDungId");

            migrationBuilder.RenameIndex(
                name: "IX_CauHinhDieuPhoiTho_BuildingId",
                table: "CauHinhDieuPhoiTho",
                newName: "IX_CauHinhDieuPhoiTho_ToaNhaId");

            migrationBuilder.CreateIndex(
                name: "IX_LichKiemTraBaoTri_ToaNhaId_SoTang_LoaiSuCo",
                table: "LichKiemTraBaoTri",
                columns: new[] { "ToaNhaId", "SoTang", "LoaiSuCo" },
                unique: true,
                filter: "\"NgayHoanThanh\" IS NULL")
                .Annotation("Npgsql:NullsDistinct", false);

            migrationBuilder.AddCheckConstraint(
                name: "CK_CauHinhDieuPhoiTho_CaLam",
                table: "CauHinhDieuPhoiTho",
                sql: "\"PhutVaoCa\" BETWEEN 0 AND 1439 AND \"PhutHetCa\" BETWEEN 0 AND 1440");

            migrationBuilder.AddCheckConstraint(
                name: "CK_CauHinhDieuPhoiTho_SoViecToiDa",
                table: "CauHinhDieuPhoiTho",
                sql: "\"SoViecToiDa\" BETWEEN 1 AND 100");

            migrationBuilder.AddForeignKey(
                name: "FK_CauHinhDieuPhoiTho_NguoiDung_NguoiDungId",
                table: "CauHinhDieuPhoiTho",
                column: "NguoiDungId",
                principalTable: "NguoiDung",
                principalColumn: "NguoiDungId",
                onDelete: ReferentialAction.Cascade);

            migrationBuilder.AddForeignKey(
                name: "FK_CauHinhDieuPhoiTho_ToaNha_ToaNhaId",
                table: "CauHinhDieuPhoiTho",
                column: "ToaNhaId",
                principalTable: "ToaNha",
                principalColumn: "ToaNhaId",
                onDelete: ReferentialAction.SetNull);

            migrationBuilder.AddForeignKey(
                name: "FK_DuyetMauBaoTri_NhatKyQuyetDinhBaoTri_NhatKyQuyetDinhBaoTriId",
                table: "DuyetMauBaoTri",
                column: "NhatKyQuyetDinhBaoTriId",
                principalTable: "NhatKyQuyetDinhBaoTri",
                principalColumn: "NhatKyQuyetDinhBaoTriId",
                onDelete: ReferentialAction.Restrict);

            migrationBuilder.AddForeignKey(
                name: "FK_LichKiemTraBaoTri_ToaNha_ToaNhaId",
                table: "LichKiemTraBaoTri",
                column: "ToaNhaId",
                principalTable: "ToaNha",
                principalColumn: "ToaNhaId",
                onDelete: ReferentialAction.Restrict);

            migrationBuilder.AddForeignKey(
                name: "FK_NhatKyQuyetDinhBaoTri_YeuCauBaoTri_YeuCauBaoTriId",
                table: "NhatKyQuyetDinhBaoTri",
                column: "YeuCauBaoTriId",
                principalTable: "YeuCauBaoTri",
                principalColumn: "YeuCauBaoTriId",
                onDelete: ReferentialAction.Restrict);
        }

        /// <inheritdoc />
        protected override void Down(MigrationBuilder migrationBuilder)
        {
            migrationBuilder.DropForeignKey(
                name: "FK_CauHinhDieuPhoiTho_NguoiDung_NguoiDungId",
                table: "CauHinhDieuPhoiTho");

            migrationBuilder.DropForeignKey(
                name: "FK_CauHinhDieuPhoiTho_ToaNha_ToaNhaId",
                table: "CauHinhDieuPhoiTho");

            migrationBuilder.DropForeignKey(
                name: "FK_DuyetMauBaoTri_NhatKyQuyetDinhBaoTri_NhatKyQuyetDinhBaoTriId",
                table: "DuyetMauBaoTri");

            migrationBuilder.DropForeignKey(
                name: "FK_LichKiemTraBaoTri_ToaNha_ToaNhaId",
                table: "LichKiemTraBaoTri");

            migrationBuilder.DropForeignKey(
                name: "FK_NhatKyQuyetDinhBaoTri_YeuCauBaoTri_YeuCauBaoTriId",
                table: "NhatKyQuyetDinhBaoTri");

            migrationBuilder.DropIndex(
                name: "IX_LichKiemTraBaoTri_ToaNhaId_SoTang_LoaiSuCo",
                table: "LichKiemTraBaoTri");

            migrationBuilder.DropCheckConstraint(
                name: "CK_CauHinhDieuPhoiTho_CaLam",
                table: "CauHinhDieuPhoiTho");

            migrationBuilder.DropCheckConstraint(
                name: "CK_CauHinhDieuPhoiTho_SoViecToiDa",
                table: "CauHinhDieuPhoiTho");

            migrationBuilder.RenameColumn(
                name: "PhienBan",
                table: "NhomSuCoBaoTri",
                newName: "Revision");

            migrationBuilder.RenameColumn(
                name: "NguoiTao",
                table: "NhomSuCoBaoTri",
                newName: "CreatedById");

            migrationBuilder.RenameColumn(
                name: "NgayTao",
                table: "NhomSuCoBaoTri",
                newName: "CreatedAt");

            migrationBuilder.RenameColumn(
                name: "NhomSuCoBaoTriId",
                table: "NhomSuCoBaoTri",
                newName: "Id");

            migrationBuilder.RenameColumn(
                name: "YeuCauBaoTriId",
                table: "NhatKyQuyetDinhBaoTri",
                newName: "MaintenanceRequestId");

            migrationBuilder.RenameColumn(
                name: "ThoiGianPhanLoaiMs",
                table: "NhatKyQuyetDinhBaoTri",
                newName: "LatencyMs");

            migrationBuilder.RenameColumn(
                name: "ThoiDiem",
                table: "NhatKyQuyetDinhBaoTri",
                newName: "CreatedAt");

            migrationBuilder.RenameColumn(
                name: "TenMoHinh",
                table: "NhatKyQuyetDinhBaoTri",
                newName: "ModelName");

            migrationBuilder.RenameColumn(
                name: "NoiDung",
                table: "NhatKyQuyetDinhBaoTri",
                newName: "Detail");

            migrationBuilder.RenameColumn(
                name: "NguoiThucHien",
                table: "NhatKyQuyetDinhBaoTri",
                newName: "ActorId");

            migrationBuilder.RenameColumn(
                name: "MucUuTienTruoc",
                table: "NhatKyQuyetDinhBaoTri",
                newName: "BeforePriority");

            migrationBuilder.RenameColumn(
                name: "MucUuTienSau",
                table: "NhatKyQuyetDinhBaoTri",
                newName: "FinalPriority");

            migrationBuilder.RenameColumn(
                name: "MucUuTienAi",
                table: "NhatKyQuyetDinhBaoTri",
                newName: "ModelPriority");

            migrationBuilder.RenameColumn(
                name: "LoaiSuCoTruoc",
                table: "NhatKyQuyetDinhBaoTri",
                newName: "BeforeCategory");

            migrationBuilder.RenameColumn(
                name: "LoaiSuCoSau",
                table: "NhatKyQuyetDinhBaoTri",
                newName: "FinalCategory");

            migrationBuilder.RenameColumn(
                name: "LoaiSuCoAi",
                table: "NhatKyQuyetDinhBaoTri",
                newName: "ModelCategory");

            migrationBuilder.RenameColumn(
                name: "LoaiQuyetDinh",
                table: "NhatKyQuyetDinhBaoTri",
                newName: "Kind");

            migrationBuilder.RenameColumn(
                name: "KetQuaMoHinh",
                table: "NhatKyQuyetDinhBaoTri",
                newName: "RawModelJson");

            migrationBuilder.RenameColumn(
                name: "NhatKyQuyetDinhBaoTriId",
                table: "NhatKyQuyetDinhBaoTri",
                newName: "Id");

            migrationBuilder.RenameIndex(
                name: "IX_NhatKyQuyetDinhBaoTri_YeuCauBaoTriId_ThoiDiem",
                table: "NhatKyQuyetDinhBaoTri",
                newName: "IX_NhatKyQuyetDinhBaoTri_MaintenanceRequestId_CreatedAt");

            migrationBuilder.RenameColumn(
                name: "ToaNhaId",
                table: "LichKiemTraBaoTri",
                newName: "BuildingId");

            migrationBuilder.RenameColumn(
                name: "SoTang",
                table: "LichKiemTraBaoTri",
                newName: "Floor");

            migrationBuilder.RenameColumn(
                name: "NguoiTao",
                table: "LichKiemTraBaoTri",
                newName: "CreatedBy");

            migrationBuilder.RenameColumn(
                name: "NguoiHoanThanh",
                table: "LichKiemTraBaoTri",
                newName: "CompletedBy");

            migrationBuilder.RenameColumn(
                name: "NgayTao",
                table: "LichKiemTraBaoTri",
                newName: "CreatedAt");

            migrationBuilder.RenameColumn(
                name: "NgayKiemTra",
                table: "LichKiemTraBaoTri",
                newName: "Scheduled");

            migrationBuilder.RenameColumn(
                name: "NgayHoanThanh",
                table: "LichKiemTraBaoTri",
                newName: "CompletedAt");

            migrationBuilder.RenameColumn(
                name: "LoaiSuCo",
                table: "LichKiemTraBaoTri",
                newName: "Category");

            migrationBuilder.RenameColumn(
                name: "KetQua",
                table: "LichKiemTraBaoTri",
                newName: "Result");

            migrationBuilder.RenameColumn(
                name: "LichKiemTraBaoTriId",
                table: "LichKiemTraBaoTri",
                newName: "Id");

            migrationBuilder.RenameIndex(
                name: "IX_LichKiemTraBaoTri_NgayKiemTra",
                table: "LichKiemTraBaoTri",
                newName: "IX_LichKiemTraBaoTri_Scheduled");

            migrationBuilder.RenameColumn(
                name: "TomTatMau",
                table: "DuyetMauBaoTri",
                newName: "TrainingSummary");

            migrationBuilder.RenameColumn(
                name: "NoiDungMau",
                table: "DuyetMauBaoTri",
                newName: "TrainingText");

            migrationBuilder.RenameColumn(
                name: "NhomXuLy",
                table: "DuyetMauBaoTri",
                newName: "Handler");

            migrationBuilder.RenameColumn(
                name: "NhatKyQuyetDinhBaoTriId",
                table: "DuyetMauBaoTri",
                newName: "DecisionId");

            migrationBuilder.RenameColumn(
                name: "NguoiDuyet",
                table: "DuyetMauBaoTri",
                newName: "Reviewer");

            migrationBuilder.RenameColumn(
                name: "NgayDuyet",
                table: "DuyetMauBaoTri",
                newName: "ReviewedAt");

            migrationBuilder.RenameColumn(
                name: "MucUuTien",
                table: "DuyetMauBaoTri",
                newName: "Priority");

            migrationBuilder.RenameColumn(
                name: "LoaiSuCo",
                table: "DuyetMauBaoTri",
                newName: "Category");

            migrationBuilder.RenameColumn(
                name: "DaDuyet",
                table: "DuyetMauBaoTri",
                newName: "Approved");

            migrationBuilder.RenameColumn(
                name: "CoNguyHiem",
                table: "DuyetMauBaoTri",
                newName: "Dangerous");

            migrationBuilder.RenameColumn(
                name: "CauHoiLai",
                table: "DuyetMauBaoTri",
                newName: "Question");

            migrationBuilder.RenameColumn(
                name: "DuyetMauBaoTriId",
                table: "DuyetMauBaoTri",
                newName: "Id");

            migrationBuilder.RenameIndex(
                name: "IX_DuyetMauBaoTri_NhatKyQuyetDinhBaoTriId",
                table: "DuyetMauBaoTri",
                newName: "IX_DuyetMauBaoTri_DecisionId");

            migrationBuilder.RenameIndex(
                name: "IX_DuyetMauBaoTri_DaDuyet_NgayDuyet",
                table: "DuyetMauBaoTri",
                newName: "IX_DuyetMauBaoTri_Approved_ReviewedAt");

            migrationBuilder.RenameColumn(
                name: "ToaNhaId",
                table: "CauHinhDieuPhoiTho",
                newName: "BuildingId");

            migrationBuilder.RenameColumn(
                name: "SoViecToiDa",
                table: "CauHinhDieuPhoiTho",
                newName: "MaxActive");

            migrationBuilder.RenameColumn(
                name: "SanSang",
                table: "CauHinhDieuPhoiTho",
                newName: "Available");

            migrationBuilder.RenameColumn(
                name: "PhutVaoCa",
                table: "CauHinhDieuPhoiTho",
                newName: "StartMinute");

            migrationBuilder.RenameColumn(
                name: "PhutHetCa",
                table: "CauHinhDieuPhoiTho",
                newName: "EndMinute");

            migrationBuilder.RenameColumn(
                name: "NguoiDungId",
                table: "CauHinhDieuPhoiTho",
                newName: "UserId");

            migrationBuilder.RenameIndex(
                name: "IX_CauHinhDieuPhoiTho_ToaNhaId",
                table: "CauHinhDieuPhoiTho",
                newName: "IX_CauHinhDieuPhoiTho_BuildingId");

            migrationBuilder.CreateIndex(
                name: "IX_LichKiemTraBaoTri_BuildingId_Floor_Category",
                table: "LichKiemTraBaoTri",
                columns: new[] { "BuildingId", "Floor", "Category" },
                unique: true,
                filter: "\"CompletedAt\" IS NULL")
                .Annotation("Npgsql:NullsDistinct", false);

            migrationBuilder.AddCheckConstraint(
                name: "CK_DispatchProfile_Capacity",
                table: "CauHinhDieuPhoiTho",
                sql: "\"MaxActive\" BETWEEN 1 AND 100");

            migrationBuilder.AddCheckConstraint(
                name: "CK_DispatchProfile_Minutes",
                table: "CauHinhDieuPhoiTho",
                sql: "\"StartMinute\" BETWEEN 0 AND 1439 AND \"EndMinute\" BETWEEN 0 AND 1440");

            migrationBuilder.AddForeignKey(
                name: "FK_CauHinhDieuPhoiTho_NguoiDung_UserId",
                table: "CauHinhDieuPhoiTho",
                column: "UserId",
                principalTable: "NguoiDung",
                principalColumn: "NguoiDungId",
                onDelete: ReferentialAction.Cascade);

            migrationBuilder.AddForeignKey(
                name: "FK_CauHinhDieuPhoiTho_ToaNha_BuildingId",
                table: "CauHinhDieuPhoiTho",
                column: "BuildingId",
                principalTable: "ToaNha",
                principalColumn: "ToaNhaId",
                onDelete: ReferentialAction.SetNull);

            migrationBuilder.AddForeignKey(
                name: "FK_DuyetMauBaoTri_NhatKyQuyetDinhBaoTri_DecisionId",
                table: "DuyetMauBaoTri",
                column: "DecisionId",
                principalTable: "NhatKyQuyetDinhBaoTri",
                principalColumn: "Id",
                onDelete: ReferentialAction.Restrict);

            migrationBuilder.AddForeignKey(
                name: "FK_LichKiemTraBaoTri_ToaNha_BuildingId",
                table: "LichKiemTraBaoTri",
                column: "BuildingId",
                principalTable: "ToaNha",
                principalColumn: "ToaNhaId",
                onDelete: ReferentialAction.Restrict);

            migrationBuilder.AddForeignKey(
                name: "FK_NhatKyQuyetDinhBaoTri_YeuCauBaoTri_MaintenanceRequestId",
                table: "NhatKyQuyetDinhBaoTri",
                column: "MaintenanceRequestId",
                principalTable: "YeuCauBaoTri",
                principalColumn: "YeuCauBaoTriId",
                onDelete: ReferentialAction.Restrict);
        }
    }
}
