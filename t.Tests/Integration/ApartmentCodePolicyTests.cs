using t.Infrastructure.Billing;
using t.Infrastructure.Time;
using System.Net;
using System.Text.RegularExpressions;
using Microsoft.AspNetCore.Mvc.Testing;
using Microsoft.EntityFrameworkCore;
using Microsoft.Extensions.DependencyInjection;
using Npgsql;
using t.Data;
using t.Models.Entities;

namespace t.Tests.Integration;

public sealed class ApartmentCodePolicyTests(TestWebApplicationFactory factory) : IClassFixture<TestWebApplicationFactory>
{
    private const string CreatePage = "/Admin/Apartments/Create";
    private const string EditPath = "/Admin/Apartments/Edit";
    private const string RestorePath = "/Admin/Apartments/Restore";
    private static readonly Regex TokenRegex = new("name=\"__RequestVerificationToken\"[^>]*value=\"([^\"]+)\"");

    [Fact]
    public async Task ApartmentWithHistoricalResidentAndInvoice_CannotBeDeleted()
    {
        var apartment = await SeedApartmentAsync(withResidentHistory: true);
        using (var scope = factory.Services.CreateScope())
        {
            var generator = scope.ServiceProvider.GetRequiredService<InvoiceGenerator>();
            var invoice = await generator.GenerateMonthlyInvoiceAsync(apartment.Id, VnTime.Today);
            Assert.True(invoice.Success, invoice.Message);
        }

        using var admin = await AdminClientAsync();
        using var delete = await PostAsync(admin, $"/Admin/Apartments/Delete/{apartment.Id}", CreatePage, new());
        Assert.Equal(HttpStatusCode.Redirect, delete.StatusCode);
        Assert.StartsWith("/Admin/Apartments/Details", delete.Headers.Location?.OriginalString);
        Assert.False((await FindReservedApartmentAsync(apartment.UnitCode)).IsDeleted);

        using var read = factory.Services.CreateScope();
        var db = read.ServiceProvider.GetRequiredService<AppDbContext>();
        Assert.Single(await db.Invoices.Where(i => i.ApartmentId == apartment.Id).ToListAsync());
        Assert.NotNull((await db.ApartmentResidents.SingleAsync(r => r.ApartmentId == apartment.Id)).MoveOutDate);
    }

    [Fact]
    public async Task Create_RejectsActiveCodeAcrossBuildings()
    {
        var original = await SeedApartmentAsync();
        using var admin = await AdminClientAsync();
        using var response = await PostApartmentAsync(admin, original.UnitCode, await OtherBuildingIdAsync(original.BuildingId), original.FloorNumber);

        Assert.Equal(HttpStatusCode.OK, response.StatusCode);
        var html = await ReadHtmlAsync(response);
        Assert.Contains("Mã căn đã tồn tại.", html);
        Assert.DoesNotContain(RestorePath, html);
        Assert.Equal(original.Id, (await FindReservedApartmentAsync(original.UnitCode)).Id);
    }

    [Fact]
    public async Task DeletedCode_IsReservedUntilExplicitRestore_AndRestoresOriginalHistory()
    {
        var original = await SeedApartmentAsync(withResidentHistory: true);
        using var admin = await AdminClientAsync();
        using (var delete = await PostAsync(admin, $"/Admin/Apartments/Delete/{original.Id}", CreatePage, new()))
            Assert.Equal(HttpStatusCode.Redirect, delete.StatusCode);

        var deleted = await FindReservedApartmentAsync(original.UnitCode);
        Assert.True(deleted.IsDeleted);
        Assert.NotNull(deleted.DeletedAt);
        Assert.NotNull(deleted.DeletedBy);

        using var create = await PostApartmentAsync(admin, $"  {original.UnitCode}  ", original.BuildingId, original.FloorNumber);
        Assert.Equal(HttpStatusCode.OK, create.StatusCode);
        var html = await ReadHtmlAsync(create);
        Assert.Contains(RestorePath, html);
        Assert.Contains("Khôi phục căn đã xoá", html);
        Assert.True((await FindReservedApartmentAsync(original.UnitCode)).IsDeleted);

        var restoreFields = LocationFields(original.UnitCode, original.BuildingId, original.FloorNumber);
        restoreFields["Id"] = original.Id.ToString();
        restoreFields["Area"] = "999";
        restoreFields["Bedrooms"] = "20";
        restoreFields["Condition"] = nameof(ApartmentCondition.NotHandedOver);
        using var restore = await PostAsync(admin, RestorePath, CreatePage, restoreFields);

        Assert.Equal(HttpStatusCode.Redirect, restore.StatusCode);
        Assert.Equal($"/Admin/Apartments/Details/{original.Id}", restore.Headers.Location?.OriginalString);
        using var scope = factory.Services.CreateScope();
        var db = scope.ServiceProvider.GetRequiredService<AppDbContext>();
        var restored = await db.Apartments.SingleAsync(a => a.UnitCode == original.UnitCode);
        Assert.Equal(original.Id, restored.Id);
        Assert.Equal(original.BuildingId, restored.BuildingId);
        Assert.Equal(original.FloorNumber, restored.FloorNumber);
        Assert.Equal(original.Area, restored.Area);
        Assert.Equal(original.Bedrooms, restored.Bedrooms);
        Assert.Equal(original.Condition, restored.Condition);
        Assert.Equal(deleted.CreatedAt, restored.CreatedAt);
        Assert.Equal(deleted.CreatedBy, restored.CreatedBy);
        Assert.Null(restored.DeletedAt);
        Assert.Null(restored.DeletedBy);
        var history = await db.ApartmentResidents.SingleAsync(r => r.ApartmentId == restored.Id);
        Assert.NotNull(history.MoveOutDate);
        Assert.True(await db.AuditLogs.AnyAsync(log => log.EntityName == nameof(Apartment)
            && log.EntityKey == restored.Id.ToString() && log.Action == AuditAction.SoftDelete));
    }

    [Theory]
    [InlineData(false)]
    [InlineData(true)]
    public async Task Restore_RejectsDifferentBuildingOrFloor(bool changeBuilding)
    {
        var original = await SeedApartmentAsync(deleted: true);
        var buildingId = changeBuilding ? await OtherBuildingIdAsync(original.BuildingId) : original.BuildingId;
        var floor = changeBuilding ? original.FloorNumber : original.FloorNumber + 1;
        using var admin = await AdminClientAsync();
        using var create = await PostApartmentAsync(admin, original.UnitCode, buildingId, floor);

        Assert.Equal(HttpStatusCode.OK, create.StatusCode);
        var html = await ReadHtmlAsync(create);
        Assert.Contains("Mã này thuộc về căn đã xoá tại toà hoặc tầng khác.", html);
        Assert.DoesNotContain(RestorePath, html);

        var fields = LocationFields(original.UnitCode, buildingId, floor);
        fields["Id"] = original.Id.ToString();
        using var restore = await PostAsync(admin, RestorePath, CreatePage, fields);
        Assert.Equal(HttpStatusCode.Redirect, restore.StatusCode);
        Assert.StartsWith(CreatePage, restore.Headers.Location?.OriginalString);
        Assert.True((await FindReservedApartmentAsync(original.UnitCode)).IsDeleted);
    }

    [Fact]
    public async Task Edit_CannotReplaceAnEstablishedCodeWithAReservedCode()
    {
        var archived = await SeedApartmentAsync(deleted: true);
        var original = await SeedApartmentAsync();
        using var admin = await AdminClientAsync();
        using var response = await PostApartmentAsync(admin, archived.UnitCode, original.BuildingId, original.FloorNumber, original.Id);

        Assert.Equal(HttpStatusCode.OK, response.StatusCode);
        Assert.Contains("Mã căn đã được cố định khi tạo.", await ReadHtmlAsync(response));
        Assert.Equal(original.Id, (await FindReservedApartmentAsync(original.UnitCode)).Id);
        Assert.Equal(archived.Id, (await FindReservedApartmentAsync(archived.UnitCode)).Id);
    }

    [PgTheory]
    [InlineData(false)]
    [InlineData(true)]
    public async Task Database_RejectsDuplicateCodeFromActiveOrDeletedRow(bool deleted)
    {
        using var scope = factory.Services.CreateScope();
        var db = scope.ServiceProvider.GetRequiredService<AppDbContext>();

        var original = await SeedApartmentAsync(deleted: deleted);
        db.Apartments.Add(new Apartment
        {
            UnitCode = original.UnitCode,
            BuildingId = original.BuildingId,
            FloorNumber = original.FloorNumber,
            Area = 60
        });

        var error = await Assert.ThrowsAsync<DbUpdateException>(() => db.SaveChangesAsync());
        var pgError = Assert.IsType<PostgresException>(error.InnerException);
        Assert.Equal(PostgresErrorCodes.UniqueViolation, pgError.SqlState);
        Assert.Equal("IX_CanHo_MaCanHo", pgError.ConstraintName);
    }

    [PgFact]
    public async Task Database_RejectsSecondRestoreFromAnOutdatedRead()
    {
        using var firstScope = factory.Services.CreateScope();
        using var secondScope = factory.Services.CreateScope();
        var firstDb = firstScope.ServiceProvider.GetRequiredService<AppDbContext>();
        var secondDb = secondScope.ServiceProvider.GetRequiredService<AppDbContext>();

        var original = await SeedApartmentAsync(deleted: true);
        var firstRead = await firstDb.Apartments.IgnoreQueryFilters().SingleAsync(a => a.Id == original.Id);
        var secondRead = await secondDb.Apartments.IgnoreQueryFilters().SingleAsync(a => a.Id == original.Id);
        Assert.True(firstRead.IsDeleted);
        Assert.True(secondRead.IsDeleted);

        firstRead.IsDeleted = false;
        firstRead.DeletedAt = null;
        await firstDb.SaveChangesAsync();

        secondRead.IsDeleted = false;
        secondRead.DeletedAt = null;
        await Assert.ThrowsAsync<DbUpdateConcurrencyException>(() => secondDb.SaveChangesAsync());
        Assert.False((await FindReservedApartmentAsync(original.UnitCode)).IsDeleted);
    }

    [Fact]
    public async Task BuildingGeneration_RejectsReservedCodeBeforeSaving_AndSavesNewGraphWithAuditKeys()
    {
        var conflictingBuildingCode = NewCode();
        var reserved = await SeedApartmentAsync(conflictingBuildingCode + "-01.01", deleted: true);
        var newBuildingCode = NewCode();
        using var admin = await AdminClientAsync();
        using var scope = factory.Services.CreateScope();
        var db = scope.ServiceProvider.GetRequiredService<AppDbContext>();
        var projectId = await db.Projects.Select(p => p.Id).FirstAsync();
        using var collision = await PostBuildingAsync(admin, conflictingBuildingCode, projectId);

        Assert.Equal(HttpStatusCode.OK, collision.StatusCode);
        Assert.Contains(reserved.UnitCode, await ReadHtmlAsync(collision));
        Assert.False(await db.Buildings.IgnoreQueryFilters().AnyAsync(b => b.Code == conflictingBuildingCode));
        Assert.False(await db.Apartments.IgnoreQueryFilters().AnyAsync(a => a.UnitCode == conflictingBuildingCode + "-01.02"));

        using var created = await PostBuildingAsync(admin, newBuildingCode, projectId);
        Assert.Equal(HttpStatusCode.Redirect, created.StatusCode);
        var building = await db.Buildings.Include(b => b.Apartments).SingleAsync(b => b.Code == newBuildingCode);
        Assert.Equal(new[] { newBuildingCode + "-01.01", newBuildingCode + "-01.02" },
            building.Apartments.Select(a => a.UnitCode).Order());
        var apartmentKeys = building.Apartments.Select(a => a.Id.ToString()).ToArray();
        Assert.Equal(2, await db.AuditLogs.CountAsync(l => l.EntityName == nameof(Apartment)
            && l.Action == AuditAction.Create && apartmentKeys.Contains(l.EntityKey)));
        Assert.True(await db.AuditLogs.AnyAsync(l => l.EntityName == nameof(Building)
            && l.Action == AuditAction.Create && l.EntityKey == building.Id.ToString()));
    }

    private async Task<Apartment> SeedApartmentAsync(string? code = null, bool deleted = false, bool withResidentHistory = false)
    {
        using var scope = factory.Services.CreateScope();
        var db = scope.ServiceProvider.GetRequiredService<AppDbContext>();
        var apartment = new Apartment
        {
            UnitCode = code ?? NewCode(),
            BuildingId = await db.Buildings.Select(b => b.Id).FirstAsync(),
            FloorNumber = 2,
            Area = 73.5m,
            Bedrooms = 3,
            Condition = ApartmentCondition.UnderMaintenance
        };
        if (withResidentHistory)
            apartment.Residents.Add(new ApartmentResident
            {
                UserId = await db.Users.Where(u => u.Email == "admin@luxehaven.vn").Select(u => u.Id).SingleAsync(),
                Role = ResidentRole.Owner,
                MoveInDate = new DateTime(2025, 1, 1),
                MoveOutDate = new DateTime(2025, 6, 1)
            });
        db.Apartments.Add(apartment);
        await db.SaveChangesAsync();
        if (deleted)
        {
            db.Apartments.Remove(apartment);
            await db.SaveChangesAsync();
        }
        return apartment;
    }

    private async Task<Apartment> FindReservedApartmentAsync(string code)
    {
        using var scope = factory.Services.CreateScope();
        var db = scope.ServiceProvider.GetRequiredService<AppDbContext>();
        return await db.Apartments.IgnoreQueryFilters().SingleAsync(a => a.UnitCode == code);
    }

    private async Task<int> OtherBuildingIdAsync(int buildingId)
    {
        using var scope = factory.Services.CreateScope();
        var db = scope.ServiceProvider.GetRequiredService<AppDbContext>();
        return await db.Buildings.Where(b => b.Id != buildingId).Select(b => b.Id).FirstAsync();
    }

    private async Task<HttpClient> AdminClientAsync()
    {
        var client = factory.CreateClient(new WebApplicationFactoryClientOptions { AllowAutoRedirect = false });
        using var login = await PostAsync(client, "/Home/Login", "/Home/Login", new()
        {
            ["Email"] = "admin@luxehaven.vn",
            ["Password"] = TestWebApplicationFactory.DemoPassword
        });
        Assert.Equal(HttpStatusCode.Redirect, login.StatusCode);
        return client;
    }

    private static Task<HttpResponseMessage> PostApartmentAsync(HttpClient client, string code, int buildingId, int floor, int id = 0)
    {
        var fields = LocationFields(code, buildingId, floor);
        fields["Id"] = id.ToString();
        fields["Area"] = "99";
        fields["Bedrooms"] = "5";
        fields["Condition"] = nameof(ApartmentCondition.HandedOver);
        return PostAsync(client, EditPath, CreatePage, fields);
    }

    private static Task<HttpResponseMessage> PostBuildingAsync(HttpClient client, string code, int projectId) =>
        PostAsync(client, "/Admin/Buildings/Edit", "/Admin/Buildings/Create", new()
        {
            ["Code"] = code,
            ["ProjectId"] = projectId.ToString(),
            ["FloorCount"] = "1",
            ["UnitsPerFloor"] = "2",
            ["DefaultUnitArea"] = "70"
        });

    private static Dictionary<string, string> LocationFields(string code, int buildingId, int floor) => new()
    {
        ["UnitCode"] = code,
        ["BuildingId"] = buildingId.ToString(),
        ["FloorNumber"] = floor.ToString()
    };

    private static async Task<HttpResponseMessage> PostAsync(
        HttpClient client, string path, string tokenPage, Dictionary<string, string> fields)
    {
        var match = TokenRegex.Match(await client.GetStringAsync(tokenPage));
        Assert.True(match.Success, $"Không thấy anti-forgery token ở {tokenPage}");
        fields["__RequestVerificationToken"] = match.Groups[1].Value;
        using var content = new FormUrlEncodedContent(fields);
        return await client.PostAsync(path, content);
    }

    private static async Task<string> ReadHtmlAsync(HttpResponseMessage response) =>
        WebUtility.HtmlDecode(await response.Content.ReadAsStringAsync());

    private static string NewCode() => $"TEST-{Guid.NewGuid():N}"[..22];
}
