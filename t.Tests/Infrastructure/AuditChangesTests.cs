using Microsoft.EntityFrameworkCore;
using t.Data;
using t.Infrastructure.Localization;
using t.Models.Entities;

namespace t.Tests.Infrastructure;

public sealed class AuditChangesTests
{
    /// <summary>Thêm cột mới mà quên nhãn thì trang nhật ký lại hiện tên tiếng Anh.</summary>
    [Fact]
    public void EveryAuditedColumn_HasVietnameseLabelOrIsHidden()
    {
        using var db = new AppDbContext(new DbContextOptionsBuilder<AppDbContext>().UseNpgsql("Host=khong-ket-noi").Options);
        var missing = db.Model.GetEntityTypes()
            .Where(e => e.ClrType.Assembly == typeof(AuditLog).Assembly && e.ClrType != typeof(AuditLog))
            .SelectMany(e => e.GetProperties().Select(p => (Entity: e.ClrType.Name, p.Name)))
            .Where(p => !AuditChanges.Hidden.Contains(p.Name) && !AuditChanges.Labels.ContainsKey(p.Name))
            .Select(p => $"{p.Entity}.{p.Name}").ToList();
        Assert.Empty(missing);
    }

    [Fact]
    public void Read_TranslatesValuesAndSkipsEmptyRows()
    {
        var log = new AuditLog
        {
            EntityName = nameof(Invoice), Action = AuditAction.Update,
            OldValues = """{"Status":1,"Balance":1720500,"BillingMonth":202612,"ApartmentId":7,"Note":null,"UpdatedAt":null,"DueDate":"2026-12-08T00:00:00"}""",
            NewValues = """{"Status":4,"Balance":1754910.5,"BillingMonth":202701,"ApartmentId":8,"Note":null,"UpdatedAt":"2026-12-30T01:00:00Z","DueDate":"2026-12-29T18:30:00Z"}"""
        };

        var changes = AuditChanges.Read(log, (key, id) => key == "ApartmentId" && id == "7" ? "A-12.05" : null);

        Assert.Equal(new AuditChange[]
        {
            new("Căn hộ", "A-12.05", "8"),
            new("Trạng thái", "Đã phát hành", "Quá hạn"),
            new("Kỳ", "12/2026", "01/2027"),
            new("Hạn thanh toán", "08/12/2026", "01:30 30/12/2026"),
            new("Còn nợ (đ)", "1.720.500", "1.754.910,5")
        }, changes);
    }

    [Fact]
    public void Read_KeepsUnknownOldEntityReadable()
    {
        var log = new AuditLog { EntityName = "Floor", Action = AuditAction.Create, NewValues = """{"CotLa":true,"IsDeleted":false,"Number":3,"Label":""}""" };
        Assert.Equal(new AuditChange[] { new("Số hợp đồng", null, "3"), new("CotLa", null, "Có") }, AuditChanges.Read(log, (_, _) => null));
    }
}
