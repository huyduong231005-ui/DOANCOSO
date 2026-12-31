using Microsoft.AspNetCore.Hosting;
using Microsoft.EntityFrameworkCore;
using Microsoft.Extensions.Configuration;
using Microsoft.Extensions.DependencyInjection;
using Microsoft.Extensions.Logging.Abstractions;
using System.Net;
using System.Text.RegularExpressions;
using t.Data;
using t.Infrastructure.Ai;
using t.Infrastructure.Maintenance;
using t.Models.Entities;
using static t.Models.Entities.MaintenancePriority;

namespace t.Tests.Integration;

// Never contact Ollama. A blocked HTTP call proves the emergency queue is independent.
public sealed class SafetyProbe : HttpMessageHandler, IHttpClientFactory
{
    public readonly TaskCompletionSource Started = new(TaskCreationOptions.RunContinuationsAsynchronously);
    public readonly TaskCompletionSource Release = new(TaskCreationOptions.RunContinuationsAsynchronously);
    public int Calls;
    public HttpClient CreateClient(string name) => new(this, false);
    protected override async Task<HttpResponseMessage> SendAsync(HttpRequestMessage request, CancellationToken ct)
    {
        Interlocked.Increment(ref Calls);
        var body=await request.Content!.ReadAsStringAsync(ct);
        if (body.Contains("WAIT-AI"))
        {
            Started.TrySetResult();
            await Release.Task.WaitAsync(ct);
            throw new TaskCanceledException("Simulated Ollama timeout");
        }
        if (body.Contains("BAD-JSON")) return new(HttpStatusCode.OK){Content=new StringContent("invalid")};
        if (body.Contains("NGHI-NGO")) return new(HttpStatusCode.OK){Content=new StringContent("""
            {"message":{"content":"{\"category\":\"structural\",\"priority\":\"medium\",\"is_dangerous\":false}"},
             "logprobs":[{"token":"\"is_dangerous\":","logprob":0},{"token":" false","logprob":-0.05,
              "top_logprobs":[{"token":" false","logprob":-0.05},{"token":" true","logprob":-3}]}]}
            """)};
        if (body.Contains("NO-SERVICE")) return new(HttpStatusCode.ServiceUnavailable);
        throw new HttpRequestException("Simulated connection failure");
    }
}
public sealed class SafetyProbeFactory : TestWebApplicationFactory
{
    public readonly SafetyProbe Probe = new();
    protected override void ConfigureWebHost(IWebHostBuilder builder)
    {
        base.ConfigureWebHost(builder);
        var config = new ConfigurationBuilder().AddInMemoryCollection(new Dictionary<string,string?>
        {
            ["Ollama:BaseUrl"]="https://mock.invalid",
            ["Ollama:TimeoutSeconds"]="35"
        }).Build();
        builder.ConfigureServices(s=>s.AddScoped(_=>new MaintenanceTriageService(
            config, Probe, NullLogger<MaintenanceTriageService>.Instance)));
    }
}
public sealed class MaintenanceFallbackTests(SafetyProbeFactory factory) : IClassFixture<SafetyProbeFactory>
{
    private async Task<int> QueueAsync(string description,MaintenancePriority level)
    {
        using var scope=factory.Services.CreateScope();
        var db=scope.ServiceProvider.GetRequiredService<AppDbContext>();
        var r=new MaintenanceRequest
        {
            RequestNumber="SAFE-"+Guid.NewGuid().ToString("N"),
            ApartmentId=await db.Apartments.Select(x=>x.Id).FirstAsync(),
            ReporterId=await db.Users.Where(x=>x.Email=="renter@luxehaven.vn").Select(x=>x.Id).SingleAsync(),
            Title="Kiểm thử hàng đợi", Description=description, Category=MaintenanceCategory.Other,
            Priority=level, Status=MaintenanceStatus.Open, ReportedAt=DateTime.UtcNow, AiPending=true
        };
        await new MaintenanceWorkflow(db).InitializeNewAsync(r,r.ReporterId);
        db.MaintenanceRequests.Add(r);
        await db.SaveChangesAsync();
        factory.Services.GetRequiredService<MaintenanceTriageQueue>().Enqueue(r.Id,level==Urgent);
        return r.Id;
    }

    private async Task<MaintenanceRequest> Result(int id)
    {
        var queue=factory.Services.GetRequiredService<MaintenanceTriageQueue>();
        using var timeout=new CancellationTokenSource(TimeSpan.FromSeconds(12));
        while(queue.IsPending(id)) await Task.Delay(40,timeout.Token);
        using var scope=factory.Services.CreateScope();
        var db=scope.ServiceProvider.GetRequiredService<AppDbContext>();
        var r=await db.MaintenanceRequests.AsNoTracking().Include(x=>x.Triages).SingleAsync(x=>x.Id==id);
        Assert.False(r.AiPending);
        Assert.Contains("Điều phối: ",Assert.Single(r.Triages).Detail);
        return r;
    }

    [Fact]
    public async Task UrgentDoesNotWaitForPreviousInference()
    {
        var probe=factory.Probe;
        var slow=await QueueAsync("WAIT-AI",High);
        try
        {
            await probe.Started.Task.WaitAsync(TimeSpan.FromSeconds(10));
            int before=probe.Calls;
            var r=await Result(await QueueAsync("Mùi gas ở tầng 3",Urgent));
            Assert.False(probe.Release.Task.IsCompleted);
            Assert.Equal(before,probe.Calls);
            Assert.Equal(Urgent,r.Priority);
            Assert.Null(r.AssignedToId);
            Assert.Contains(r.Triages,x=>x.Detail.Contains("không gọi AI") && x.RawModelJson==null);
        }
        finally { probe.Release.TrySetResult(); }
        var ordinary=await Result(slow);
        Assert.Equal(High,ordinary.Priority);
        Assert.All(ordinary.Triages,x=>Assert.Null(x.RawModelJson));
    }

    /// <summary>AI nghi nguy hiểm: giữ mức, quản lý thấy cảnh báo ở trang chi tiết cho tới khi xác nhận phân loại.</summary>
    [Fact]
    public async Task SuspectedDanger_ShowsWarning_UntilManagerConfirms()
    {
        var r=await Result(await QueueAsync("NGHI-NGO",Low));
        Assert.Equal(Medium,r.Priority);
        Assert.True(Assert.Single(r.Triages).SuspectedDanger);
        Assert.False(Assert.Single((await Result(await QueueAsync("NO-SERVICE",Low))).Triages).SuspectedDanger);

        using var manager=factory.CreateClient();
        async Task<Dictionary<string,string>> FormAsync(string page) => new(){["__RequestVerificationToken"]=
            Regex.Match(await manager.GetStringAsync(page),"name=\"__RequestVerificationToken\"[^>]*value=\"([^\"]+)\"").Groups[1].Value};
        await manager.PostAsync("/Home/Login",new FormUrlEncodedContent(new Dictionary<string,string>(await FormAsync("/Home/Login"))
            {["Email"]="quanly@luxehaven.vn",["Password"]=TestWebApplicationFactory.DemoPassword,["RememberMe"]="false"}));
        var page=$"/Admin/Maintenance/Details/{r.Id}";
        const string warning="AI nghi sự cố này có nguy cơ mất an toàn";
        Assert.Contains(warning,WebUtility.HtmlDecode(await manager.GetStringAsync(page)));

        await manager.PostAsync($"/Admin/Maintenance/Reclassify/{r.Id}",new FormUrlEncodedContent(new Dictionary<string,string>(await FormAsync(page))
            {["category"]=((int)r.Category).ToString(),["priority"]=((int)r.Priority).ToString()}));
        Assert.DoesNotContain(warning,WebUtility.HtmlDecode(await manager.GetStringAsync(page)));
    }

    [Theory]
    [InlineData("NO-SERVICE")]
    [InlineData("BAD-JSON")]
    [InlineData("CONNECTION-ERROR")]
    public async Task InvalidModelResponseKeepsPriorityAndDispatches(string description)
    {
        int before=factory.Probe.Calls;
        var r=await Result(await QueueAsync(description,High));
        Assert.True(factory.Probe.Calls>before);
        Assert.Equal(High,r.Priority);
        Assert.Equal(r.ReportedAt.AddHours(8),r.DueAt!.Value,TimeSpan.FromSeconds(1));
        Assert.All(r.Triages,x=>Assert.Null(x.RawModelJson));
        Assert.Contains(r.Triages,x=>x.Detail.Contains("không phản hồi hợp lệ"));
    }
}
