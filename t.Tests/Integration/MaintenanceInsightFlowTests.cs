using System.Net;
using Microsoft.EntityFrameworkCore;
using Microsoft.Extensions.DependencyInjection;
using t.Data;
using t.Models.Entities;
using t.Infrastructure.Time;
using t.Infrastructure.Intelligence;

namespace t.Tests.Integration;

public sealed partial class MaintenanceFlowTests
{
    [Fact]
    public async Task Insights_admin_reviews_exports_revokes_and_schedules_with_duplicate_protection()
    {
        using var admin = await ClientAsync("admin@luxehaven.vn", TestWebApplicationFactory.DemoPassword);
        using var resident = await ClientAsync("renter@luxehaven.vn", TestWebApplicationFactory.DemoPassword);
        const string root = "/Admin/Intelligence";
        foreach (var path in new[]{"", "/Samples", "/Prevent"})
            Assert.Contains((await resident.GetAsync(root+path)).StatusCode,
                new[]{ HttpStatusCode.Redirect, HttpStatusCode.Forbidden, HttpStatusCode.Unauthorized });
        var html = await admin.GetStringAsync(root);
        Assert.Contains("qwen3-suco7",html);
        Assert.Contains("Ma trận nhầm lẫn",html);
        Assert.Contains("250 tình huống",await admin.GetStringAsync(root+"?dataset=1000&model=qwen3-suco6"));
        var token = await TokenAsync(admin,root);
        var trial = await admin.PostAsync(root+"/Trial", Form(token, new(){["text"]="Vòi chậu rửa bị rỉ nước"}));
        Assert.Contains("Chưa bật Ollama",await trial.Content.ReadAsStringAsync());
        using var scope = _factory.Services.CreateScope();
        var db = scope.ServiceProvider.GetRequiredService<AppDbContext>();
        var b = await db.Buildings.OrderBy(x=>x.Id).FirstAsync();
        var uid = await db.Users.Where(u=>u.Email=="renter@luxehaven.vn").Select(u=>u.Id).SingleAsync();
        var prefix = "QA-" + Guid.NewGuid().ToString("N")[..8];
        var requests = Enumerable.Range(1,3).Select(i => new MaintenanceRequest {
            RequestNumber=prefix+"-"+i, Description="Thiết bị test tại căn 9876",Title="Kiểm tra thiết bị",
            CommonBuildingId=b.Id,Location="Phòng sinh hoạt",ReporterId=uid,Category=MaintenanceCategory.Appliance,
            Priority=MaintenancePriority.Medium, ReportedAt=DateTime.UtcNow.AddDays(-i)
        }).ToList();
        var r=requests[0];
        var ai=new TriageRecord { ModelName="test-model",
            ModelCategory=MaintenanceCategory.Other,ModelPriority=MaintenancePriority.Low };
        r.Triages.Add(ai);
        db.AddRange(requests);
        await db.SaveChangesAsync();
        Assert.Contains(r.RequestNumber,await admin.GetStringAsync(root+"/Samples"));
        var page=root+"/Review/"+ai.Id;
        Assert.Contains(r.Description,await admin.GetStringAsync(page));
        var fields=new Dictionary<string,string> { ["Id"]=ai.Id.ToString(), ["RequestVersion"]=r.Xmin.ToString(), ["ReviewVersion"]=ai.Xmin.ToString(),
            ["Text"]="Máy lạnh không còn mát", ["Summary"]="Máy lạnh mất lạnh", ["Category"]="Appliance",
            ["Priority"]="Medium", ["Dangerous"]="false", ["Handler"]="technician", ["ActionType"]="approve", ["Confirm"]="true" };
        Assert.Equal(HttpStatusCode.BadRequest,(await admin.PostAsync(root+"/SaveReview", new FormUrlEncodedContent(fields))).StatusCode);
        await PostAsync(admin,page,root+"/SaveReview",fields);
        var review=await db.TriageRecords.AsNoTracking().SingleAsync(x=>x.Id==ai.Id);
        Assert.Equal((true,MaintenanceCategory.Appliance,MaintenanceCategory.Other),(review.Approved,review.ReviewCategory,review.ModelCategory));
        Assert.Contains("Dùng thật trong 30 ngày qua",await admin.GetStringAsync(root));
        // Gửi lại biểu mẫu cũ: phiên bản dòng (xmin) đã đổi nên bị chặn; bộ nhớ không có xmin nên chỉ kiểm trên PostgreSQL.
        if (db.Database.IsNpgsql())
            Assert.Equal(HttpStatusCode.Conflict,(await admin.PostAsync(root+"/SaveReview", Form(token, fields))).StatusCode);
        Assert.Contains(r.RequestNumber, await admin.GetStringAsync(root+"/Samples?filter=approved"));
        var export=await admin.PostAsync(root+"/Export", Form(token,new()));
        export.EnsureSuccessStatusCode();
        var data=await export.Content.ReadAsStringAsync();
        Assert.Contains("appliance",data);
        Assert.DoesNotContain("9876",data);
        Assert.DoesNotContain(uid,data);
        r.History.Add(new MaintenanceStatusChange{ Event=MaintenanceEvent.Reclassified, ToStatus=r.Status, ChangedAt=DateTime.UtcNow });
        await db.SaveChangesAsync();
        Assert.False(await Feedback.Exportable(db).AnyAsync(x=>x.Id==review.Id));
        Assert.Contains(r.RequestNumber,await admin.GetStringAsync(root+"/Samples"));
        await db.Entry(r).ReloadAsync();
        fields["RequestVersion"]=r.Xmin.ToString();
        fields["ActionType"]="reject"; fields["ReviewVersion"]=review.Xmin.ToString();
        await PostAsync(admin,page,root+"/SaveReview",fields);
        Assert.False((await db.TriageRecords.AsNoTracking().SingleAsync(x=>x.Id==review.Id)).Approved);
        Assert.Contains("id=\"khu-vuc\"",await admin.GetStringAsync(root+"/Prevent?buildingId="+b.Id));
        var schedule=new Dictionary<string,string> { ["buildingId"]=b.Id.ToString(),["category"]="Appliance",
            ["scheduled"]=VnTime.Today.AddDays(1).ToString("yyyy-MM-dd") };
        await PostAsync(admin,root+"/Prevent",root+"/Schedule",schedule);
        Assert.Equal(HttpStatusCode.Conflict,(await admin.PostAsync(root+"/Schedule",Form(token,schedule))).StatusCode);
        var plan=await db.InspectionPlans.AsNoTracking().SingleAsync(x=>x.BuildingId==b.Id && x.Category==MaintenanceCategory.Appliance);
        await PostAsync(admin,root+"/Prevent",root+"/Complete",new(){["id"]=plan.Id.ToString(), ["result"]="Đã kiểm tra",["version"]=plan.Xmin.ToString()});
        Assert.NotNull((await db.InspectionPlans.AsNoTracking().SingleAsync(x=>x.Id==plan.Id)).CompletedAt);
    }
}
