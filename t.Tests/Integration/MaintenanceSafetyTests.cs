using System.Net;
using System.Text.RegularExpressions;
using Microsoft.EntityFrameworkCore;
using Microsoft.Extensions.DependencyInjection;
using t.Data;
using t.Infrastructure.Maintenance;
using t.Models.Entities;
using Xunit;
using static t.Models.Entities.MaintenancePriority;
using static t.Models.Entities.MaintenanceStatus;

namespace t.Tests.Integration;

public sealed partial class MaintenanceFlowTests
{
    private async Task<int> SafetyReport(string title, string text, MaintenancePriority level = Low)
    {
        using var client = await ClientAsync("renter@luxehaven.vn",TestWebApplicationFactory.DemoPassword);
        const string route = "/Tenant/Maintenance/Create";
        using var response = await client.PostAsync(route, Form(await TokenAsync(client, route), new()
        {
            ["Title"] = title, ["Description"] = text, ["Category"] = "Other",
            ["Priority"] = level.ToString(), ["CommonArea"] = "false"
        }));
        Assert.Equal(HttpStatusCode.Redirect, response.StatusCode);
        int id = int.Parse(Regex.Match(response.Headers.Location!.OriginalString, @"/Details/(\d+)").Groups[1].Value);
        await WaitTriagedAsync(id);
        return id;
    }

    [Theory]
    [InlineData("Rò gas ở bếp", "Nhờ kiểm tra ngay ở tầng hai")]
    [InlineData("Sảnh tầng bốn", "Nước tràn lan rộng ra các căn hộ")]
    [InlineData("Cứu hộ", "Có người kẹt trong thang máy")]
    [InlineData("Cầu thang", "Có đám cháy ở cửa thoát hiểm")]
    [InlineData("Báo cháy", "Khói dày đặc ở hành lang")]
    [InlineData("Bao su co", "mui ga rat nong")]
    [InlineData("Bếp tầng 2", "Bếp bị rò-gas!")]
    public async Task Safety_EmergencyWithoutModel(string title,string description)
    {
        var r = await LoadAsync(await SafetyReport(title,description));
        Assert.Equal(Urgent,r.Priority);
        Assert.Equal(r.ReportedAt.AddHours(2),r.DueAt!.Value,TimeSpan.FromSeconds(1));
        Assert.False(r.AiPending);
        Assert.Contains(r.History,h=>h.Note!.Contains("Người báo chọn mức Thấp, luật an toàn nâng lên Khẩn cấp"));
        Assert.Contains("Điều phối: ",Assert.Single(r.Triages).Detail);
        if(title.StartsWith("Rò gas")) Assert.Null(r.AssignedToId);
    }

    [Fact]
    public async Task Safety_AdminIntakeAppliesSameRules()
    {
        using var admin=await ClientAsync("admin@luxehaven.vn",TestWebApplicationFactory.DemoPassword);
        using var scope=_factory.Services.CreateScope();
        var db=scope.ServiceProvider.GetRequiredService<AppDbContext>();
        string title="Bếp "+Guid.NewGuid().ToString("N");
        await PostAsync(admin,"/Admin/Maintenance/Create","/Admin/Maintenance/Edit",new()
        {
            ["Title"]=title,["Description"]="Mùi gas nồng trong bếp",
            ["ApartmentId"]=(await db.Apartments.Select(a=>a.Id).FirstAsync()).ToString(),
            ["Priority"]="Low",["Category"]="Other"
        });
        var r=await db.MaintenanceRequests.Include(x=>x.History).SingleAsync(x=>x.Title==title);
        Assert.Equal(Urgent,r.Priority);
        Assert.Equal(r.ReportedAt.AddHours(2),r.DueAt!.Value,TimeSpan.FromSeconds(1));
        Assert.Contains("Người báo chọn mức Thấp, luật an toàn nâng lên Khẩn cấp",Assert.Single(r.History).Note);
    }

    // Biểu mẫu gửi cả hai khối, kể cả khối đang ẩn: chỗ sự cố theo lựa chọn "Sự cố ở đâu?", không theo ô nào có giá trị.
    [Theory]
    [InlineData("true")]
    [InlineData("false")]
    public async Task AdminIntake_PlaceFollowsChoice(string common)
    {
        using var admin=await ClientAsync("admin@luxehaven.vn",TestWebApplicationFactory.DemoPassword);
        using var scope=_factory.Services.CreateScope();
        var db=scope.ServiceProvider.GetRequiredService<AppDbContext>();
        var apartment=await db.Apartments.FirstAsync();
        string title="Đèn "+Guid.NewGuid().ToString("N");
        await PostAsync(admin,"/Admin/Maintenance/Create","/Admin/Maintenance/Edit",new()
        {
            ["Title"]=title,["Description"]="Đèn không sáng",["CommonArea"]=common,["ApartmentId"]=apartment.Id.ToString(),
            ["CommonBuildingId"]=apartment.BuildingId.ToString(),["Location"]="Hành lang tầng 3",["Priority"]="Low",["Category"]="Electrical"
        });
        var r=await db.MaintenanceRequests.SingleAsync(x=>x.Title==title);
        Assert.Equal(common=="true" ? (null,(int?)apartment.BuildingId,"Hành lang tầng 3") : ((int?)apartment.Id,null,null),(r.ApartmentId,r.CommonBuildingId,r.Location));
    }

    private async Task SafetyChange(int id, string level, bool verified, string reason)
    {
        using var admin=await ClientAsync("admin@luxehaven.vn",TestWebApplicationFactory.DemoPassword);
        await PostAsync(admin,$"/Admin/Maintenance/Details/{id}",$"/Admin/Maintenance/Reclassify/{id}",
            new(){["category"]="Other",["priority"]=level,["verified"]=verified.ToString(),["reason"]=reason});
    }

    [Theory]
    [InlineData(false,"Đã xem tại chỗ","High")]
    [InlineData(true,"   ","High")]
    [InlineData(true,"Đã xác minh","invalid")]
    public async Task Safety_NoUnverifiedDowngrade(bool verified,string why,string level)
    {
        var id=await SafetyReport("Cần kiểm tra "+Guid.NewGuid().ToString("N"),"Bất thường ở cửa chính",Urgent);
        var before=await LoadAsync(id);
        Assert.Equal(Urgent,before.Priority);
        await SafetyChange(id,level,verified,why);
        var after=await LoadAsync(id);
        Assert.Equal(Urgent,after.Priority);
        Assert.Equal(before.DueAt,after.DueAt);
        Assert.DoesNotContain(after.History,h=>h.Event==MaintenanceEvent.Reclassified);
    }

    [Fact]
    public async Task Safety_VerifiedCorrectionIsAuditedFromOriginalReport()
    {
        int id=await SafetyReport("Bếp có mùi lạ","Có mùi gas tại cửa");
        using(var manager=await ClientAsync("quanly@luxehaven.vn",TestWebApplicationFactory.DemoPassword))
        {
            // Form phải có ô xác minh, nếu không quản lý không hạ mức được từ giao diện.
            var page=await manager.GetStringAsync($"/Admin/Maintenance/Details/{id}");
            var form=Regex.Match(page,"<form[^>]*/Reclassify/.*?</form>",RegexOptions.Singleline).Value;
            Assert.Matches("<input[^>]*type=\"checkbox\"[^>]*name=\"verified\"[^>]*value=\"true\"",form);
        }
        await SafetyChange(id,"High",true,"Đã kiểm tra tại chỗ, xác nhận báo nhầm.");
        var r=await LoadAsync(id);
        Assert.Equal(High,r.Priority);
        Assert.Equal(r.ReportedAt.AddHours(8),r.DueAt!.Value,TimeSpan.FromSeconds(1));
        var h=Assert.Single(r.History,h=>h.Event==MaintenanceEvent.Reclassified);
        Assert.NotNull(h.ChangedById); Assert.Contains("báo nhầm",h.Note);
        Assert.Contains("đã xác minh",h.Note!.ToLowerInvariant());
        Assert.StartsWith("Khác / Khẩn cấp → Khác / Cao.",h.Note);
        // Cư dân không thấy lý do sửa phân loại nội bộ.
        using var resident=await ClientAsync("renter@luxehaven.vn",TestWebApplicationFactory.DemoPassword);
        Assert.DoesNotContain("báo nhầm",WebUtility.HtmlDecode(await resident.GetStringAsync($"/Tenant/Maintenance/Details/{id}")));
    }

    [Fact]
    public async Task Safety_ResidentCannotReclassifyEvenWithVerification()
    {
        int id=await SafetyReport("Cần đến ngay","Cửa hành lang có tiếng nổ");
        using var resident=await ClientAsync("renter@luxehaven.vn",TestWebApplicationFactory.DemoPassword);
        var token=await TokenAsync(resident,"/Tenant/Maintenance/Create");
        using var result=await resident.PostAsync($"/Admin/Maintenance/Reclassify/{id}",Form(token,
            new(){["priority"]="Low",["category"]="Other",["verified"]="true",["reason"]="Đã kiểm tra"}));
        Assert.True(result.StatusCode==HttpStatusCode.Forbidden ||
            result.StatusCode==HttpStatusCode.Redirect && !result.Headers.Location!.OriginalString.StartsWith("/Admin/Maintenance/Details"));
        var r=await LoadAsync(id);
        Assert.Equal(Urgent,r.Priority);
        Assert.DoesNotContain(r.History,h=>h.Event==MaintenanceEvent.Reclassified);
    }

    [Theory]
    [InlineData(WorkflowActor.Manager)]
    [InlineData(WorkflowActor.Technician)]
    public void Safety_NoEmergencyPause(WorkflowActor actor)
    {
        var r=new MaintenanceRequest { Status=InProgress,Priority=Urgent,AssignedToId="tech" };
        Assert.NotNull(MaintenanceWorkflow.Check(r,OnHold,actor,"tech","Chờ linh kiện",null));
        Assert.DoesNotContain(OnHold,MaintenanceWorkflow.NextStatuses(r,actor,"tech"));
    }

    [Fact]
    public async Task Safety_EscalationNotLostAsDuplicate()
    {
        const string title="Cửa khu vực kỹ thuật";
        const string description="Kiểm tra tại chỗ ở sảnh.";
        int normal=await SafetyReport(title,description,Low);
        int urgent=await SafetyReport(title,description,Urgent);
        Assert.NotEqual(normal,urgent);
        Assert.Equal(Urgent,(await LoadAsync(urgent)).Priority);
        Assert.Equal(urgent,await SafetyReport(title,description,Urgent));
    }

    [Fact]
    public async Task Safety_TechnicianCannotReclassify()
    {
        int id=await AssignedPlumbing();
        using var tech=await ClientAsync("tho.nuoc@luxehaven.vn",TestWebApplicationFactory.DemoPassword);
        var token=await TokenAsync(tech,$"/Staff/Jobs/Details/{id}");
        using var response=await tech.PostAsync($"/Admin/Maintenance/Reclassify/{id}",Form(token,
            new(){["priority"]="Low",["category"]="Other",["verified"]="true",["reason"]="Đã kiểm tra"}));
        Assert.True(response.StatusCode==HttpStatusCode.Forbidden ||
            response.StatusCode==HttpStatusCode.Redirect && !response.Headers.Location!.OriginalString.StartsWith("/Admin/Maintenance/Details"));
        Assert.Equal(Medium,(await LoadAsync(id)).Priority);
    }

    [Theory]
    [InlineData("Không còn có mùi gas",Hazard.None)]
    [InlineData("Không có mùi gas nhưng ổ cắm bị chập điện",Hazard.Electric)]
    [InlineData("Không có đám cháy",Hazard.None)]
    [InlineData("Nước chảy nhỏ giọt ở bếp",Hazard.None)]
    public void Safety_NegativeControls(string text,Hazard hazard) =>
        Assert.Equal(hazard,HazardRules.Detect(text));
}
