using System.Data.Common;
using Npgsql;
using t.Infrastructure.Residents;
using System.Net;
using System.Text.RegularExpressions;
using Microsoft.AspNetCore.Hosting;
using Microsoft.AspNetCore.Identity;
using Microsoft.AspNetCore.Mvc.Testing;
using Microsoft.EntityFrameworkCore;
using Microsoft.EntityFrameworkCore.Diagnostics;
using Microsoft.Extensions.DependencyInjection;
using t.Data;
using t.Infrastructure.Time;
using t.Models.Entities;
using Xunit.Abstractions;

namespace t.Tests.Integration;

// Before the fix, synchronize at the first write. With locking, wait immediately
// BEFORE acquisition. Waiting after acquisition would block the second session.
public sealed class ResidencyBarrier : DbCommandInterceptor
{
    private TaskCompletionSource? release;
    private readonly HashSet<Guid> contexts = new();
    public int Count => contexts.Count;
    private int expected;
    public void Arm(int participants=2)
    {
        expected=participants;
        contexts.Clear();
        release=new(TaskCreationOptions.RunContinuationsAsynchronously);
    }
    private async Task Meet(DbCommand cmd, CommandEventData data, CancellationToken ct)
    {
        var gate=release;
        if (gate==null || gate.Task.IsCompleted || data.Context==null) return;
        var sql=cmd.CommandText;
        if (!sql.Contains("resident-apartment-lock") && !sql.Contains("UPDATE \"CuTru\"") && !sql.Contains("INSERT INTO \"CuTru\"")) return;
        lock (contexts)
        {
            contexts.Add(data.Context.ContextId.InstanceId);
            if (contexts.Count==expected) gate.TrySetResult();
        }
        await gate.Task.WaitAsync(TimeSpan.FromSeconds(15),ct);
    }
    public override async ValueTask<InterceptionResult<DbDataReader>> ReaderExecutingAsync(DbCommand cmd,
        CommandEventData data,InterceptionResult<DbDataReader> result,CancellationToken ct=default)
    { await Meet(cmd,data,ct); return result; }
    public override async ValueTask<InterceptionResult<int>> NonQueryExecutingAsync(DbCommand cmd,
        CommandEventData data,InterceptionResult<int> result,CancellationToken ct=default)
    { await Meet(cmd,data,ct); return result; }
}
public sealed class ResidencyFactory : TestWebApplicationFactory
{
    public readonly ResidencyBarrier Barrier=new();
    public readonly PromotionFailure Failure=new();
    protected override void ConfigureWebHost(IWebHostBuilder builder)
    {
        base.ConfigureWebHost(builder);
        builder.ConfigureServices(s=>s.ConfigureDbContext<AppDbContext>(o=>o.AddInterceptors(Barrier,Failure)));
    }
}
public sealed class ResidencyIntegrityTests(ResidencyFactory factory, ITestOutputHelper log) : IClassFixture<ResidencyFactory>
{
    private static string Page(int id)=> $"/Admin/Apartments/Details/{id}";
    private static async Task<string> Token(HttpClient c,string path)
    {
        var m=Regex.Match(await c.GetStringAsync(path),"name=\"__RequestVerificationToken\"[^>]*value=\"([^\"]+)\"");
        Assert.True(m.Success);
        return WebUtility.HtmlDecode(m.Groups[1].Value);
    }
    private async Task<HttpClient> Manager()
    {
        using var scope=factory.Services.CreateScope();
        var users=scope.ServiceProvider.GetRequiredService<UserManager<AppUser>>();
        var email=Guid.NewGuid().ToString("N")+"@example.invalid";
        var u=new AppUser { UserName=email, Email=email, FullName="Manager test",EmailConfirmed=true };
        var pass=Guid.NewGuid().ToString("N")+"-Aa9!";
        Assert.True((await users.CreateAsync(u,pass)).Succeeded);
        Assert.True((await users.AddToRoleAsync(u,SeedData.RoleManager)).Succeeded);
        var c=factory.CreateClient(new WebApplicationFactoryClientOptions { AllowAutoRedirect=false });
        using var login=await c.PostAsync("/Home/Login",new FormUrlEncodedContent(new Dictionary<string,string>{
            ["Email"]=email,["Password"]=pass,["__RequestVerificationToken"]=await Token(c,"/Home/Login")}));
        Assert.Equal(HttpStatusCode.Redirect,login.StatusCode);
        return c;
    }
    private async Task<Apartment> Seed(int count=3,int head=0)
    {
        using var scope=factory.Services.CreateScope();
        var db=scope.ServiceProvider.GetRequiredService<AppDbContext>();
        Assert.True(db.Database.IsNpgsql());
        Assert.NotEmpty(await db.Database.GetAppliedMigrationsAsync());
        var a=new Apartment { UnitCode=Guid.NewGuid().ToString("N"),BuildingId=await db.Buildings.Select(x=>x.Id).FirstAsync(),
            Area=60, FloorNumber=2,Condition=ApartmentCondition.HandedOver };
        db.Apartments.Add(a);
        await db.SaveChangesAsync();
        await using var tx=await db.Database.BeginTransactionAsync();
        for (int i=0;i<count;i++)
        {
            var r=new ApartmentResident { ApartmentId=a.Id,User=PendingAccounts.New("Resident "+i,null,null,null),
                MoveInDate=VnTime.Today.AddDays(-10-i),Role=i==0?ResidentRole.Owner:ResidentRole.Tenant,IsPrimary=i==head };
            db.ApartmentResidents.Add(r);
            await db.SaveChangesAsync();
        }
        await tx.CommitAsync();
        return a;
    }
    private static int Id(Apartment a,int i)=>a.Residents.OrderBy(x=>x.Id).ElementAt(i).Id;
    private static async Task<int> Send(HttpClient c,string token,string action,int id,string? name=null,bool primary=false)
    {
        var form=new Dictionary<string,string>{{"__RequestVerificationToken",token},{"residentId",id.ToString()}};
        if(action=="ChangeStatus")
        {
            form["id"]=id.ToString(); form["status"]="NotHandedOver";
        }
        if(action=="AddResident")
        {
            form["ApartmentId"]=id.ToString();form["FullName"]=name!;form["Role"]="Member";
            form["MoveInDate"]=VnTime.Today.ToString("yyyy-MM-dd");form["IsPrimary"]=primary.ToString();
        }
        using var res=await c.PostAsync("/Admin/Apartments/"+action,new FormUrlEncodedContent(form));
        return (int)res.StatusCode;
    }
    private async Task<List<ApartmentResident>> Verify(Apartment a,int expected,int? head=null)
    {
        using var scope=factory.Services.CreateScope();
        var db=scope.ServiceProvider.GetRequiredService<AppDbContext>();
        var rows=await db.ApartmentResidents.IgnoreQueryFilters().IgnoreAutoIncludes().AsNoTracking()
            .Where(r=>r.ApartmentId==a.Id).OrderBy(r=>r.Id).ToListAsync();
        var active=rows.Where(r=>!r.IsDeleted && r.MoveOutDate==null).ToList();
        var reps=active.Where(r=>r.IsPrimary).ToList();
        log.WriteLine($"total={rows.Count}, active={active.Count}, representatives={reps.Count}, departed={rows.Count(r=>r.MoveOutDate!=null)}");
        Assert.Equal(expected,active.Count);
        Assert.Equal(expected==0?0:1,reps.Count);
        if(head!=null)Assert.Equal(head,reps.Single().Id);
        Assert.DoesNotContain(rows,r=>r.MoveOutDate!=null && r.IsPrimary);
        return rows;
    }
    private async Task Race(Apartment a,string act1,int id1,string act2,int id2,int expected,int? head=null)
    {
        using var c1=await Manager();using var c2=await Manager();
        var token1=await Token(c1,Page(a.Id));var token2=await Token(c2,Page(a.Id));
        factory.Barrier.Arm();
        var results=await Task.WhenAll(Send(c1,token1,act1,id1,"First"),Send(c2,token2,act2,id2,"Second"));
        log.WriteLine($"Managers=2, contexts={factory.Barrier.Count}, HTTP={results[0]}/{results[1]}");
        Assert.Equal(2,factory.Barrier.Count);
        await Verify(a,expected,head);
        Assert.All(results,s=>Assert.Equal(302,s));
    }
    [PgFact] public async Task HeadLeaves_NextThenLastLeaves_HistoryPreserved()
    {
        var a=await Seed(2);
        using var c=await Manager();var token=await Token(c,Page(a.Id));
        Assert.Equal(302,await Send(c,token,"MoveOut",Id(a,0)));
        var rows=await Verify(a,1,Id(a,1));
        Assert.Equal(VnTime.Today,rows.First().MoveOutDate);
        Assert.Equal(302,await Send(c,token,"MoveOut",Id(a,1)));
        Assert.Equal(2,(await Verify(a,0)).Count);
    }
    [PgFact] public async Task HeadLeaves_PreviousIdOwnerTakesOver()
    {
        var a=await Seed(3,2);
        using var c=await Manager();
        var result=await Send(c,await Token(c,Page(a.Id)),"MoveOut",Id(a,2));
        log.WriteLine($"HTTP={result}");await Verify(a,2,Id(a,0)); Assert.Equal(302,result);
    }
    [PgFact] public async Task EqualRole_UsesEarliestMoveIn()
    {
        var a=await Seed();
        using var c=await Manager();
        Assert.Equal(302,await Send(c,await Token(c,Page(a.Id)),"MoveOut",Id(a,0)));
        await Verify(a,2,Id(a,2));
    }
    [PgFact] public async Task NewHeadAndExplicitSwitchToLowerId()
    {
        var a=await Seed(1);
        using var c=await Manager();var token=await Token(c,Page(a.Id));
        Assert.Equal(302,await Send(c,token,"AddResident",a.Id,"New head",true));
        var rows=await Verify(a,2);Assert.True(rows.Last().IsPrimary);
        Assert.Equal(302,await Send(c,token,"SetPrimary",Id(a,0)));
        await Verify(a,2,Id(a,0));
    }
    [PgFact] public async Task TwoManagers_AddFirstResidents()
    {var a=await Seed(0);await Race(a,"AddResident",a.Id,"AddResident",a.Id,2);}
    [PgFact] public async Task TwoManagers_LastLeavesDuringArrival()
    {var a=await Seed(1);await Race(a,"MoveOut",Id(a,0),"AddResident",a.Id,1);}
    [PgFact] public async Task TwoManagers_HeadAndSuccessorLeave()
    {var a=await Seed(2);await Race(a,"MoveOut",Id(a,0),"MoveOut",Id(a,1),0);}
    [PgFact] public async Task TwoManagers_AppointDifferentPeople()
    {var a=await Seed();await Race(a,"SetPrimary",Id(a,1),"SetPrimary",Id(a,2),3);
        Assert.False((await Verify(a,3)).First().IsPrimary);}
    [PgFact] public async Task TwoManagers_LeaveAndPromoteSamePerson()
    {var a=await Seed(2);await Race(a,"MoveOut",Id(a,1),"SetPrimary",Id(a,1),1,Id(a,0));}
    [PgFact] public async Task TwoManagers_DuplicateDeparture()
    {var a=await Seed(2);await Race(a,"MoveOut",Id(a,0),"MoveOut",Id(a,0),1,Id(a,1));}
    [PgFact] public async Task SqlCannotLeaveOnlyOrdinaryResidents()
    {
        var a=await Seed(2);
        using var scope=factory.Services.CreateScope();
        var db=scope.ServiceProvider.GetRequiredService<AppDbContext>();
        var error=await Assert.ThrowsAsync<PostgresException>(()=>db.Database.ExecuteSqlInterpolatedAsync(
            $"""UPDATE "CuTru" SET "LaDaiDien"=false WHERE "CanHoId"={a.Id}"""));
        Assert.Equal("23514",error.SqlState);
        await Verify(a,2,Id(a,0));
    }

    [PgFact]
    public async Task NonHeadLeaves_ThenStaleRequestDoesNotPromoteDeparted()
    {
        var a=await Seed(3);
        using var manager=await Manager();
        var token=await Token(manager,Page(a.Id));
        Assert.Equal(302,await Send(manager,token,"MoveOut",Id(a,1)));
        await Verify(a,2,Id(a,0));
        Assert.Equal(302,await Send(manager,token,"SetPrimary",Id(a,1)));
        await Verify(a,2,Id(a,0));
    }

    [PgFact]
    public async Task SameRoleAndMoveIn_UsesLowerResidenceId()
    {
        var a=await Seed(3);
        using var scope=factory.Services.CreateScope();
        var db=scope.ServiceProvider.GetRequiredService<AppDbContext>();
        await db.Database.ExecuteSqlInterpolatedAsync($"""UPDATE "CuTru" SET "NgayVaoO"={VnTime.Today} WHERE "CanHoId"={a.Id}""");
        using var c=await Manager();
        Assert.Equal(302,await Send(c,await Token(c,Page(a.Id)),"MoveOut",Id(a,0)));
        await Verify(a,2,Id(a,1));
    }

    [PgFact]
    public async Task FailedPromotion_RollsBackDepartureAndAudit()
    {
        var a=await Seed(2);
        using var c=await Manager();var token=await Token(c,Page(a.Id));
        var fail=factory.Failure;
        fail.Arm(Id(a,1));
        try
        {
            Assert.Equal(302,await Send(c,token,"MoveOut",Id(a,0)));
            Assert.True(fail.Injected);
        }
        finally { fail.Disarm(); }
        var rows=await Verify(a,2,Id(a,0));
        Assert.All(rows,x=>Assert.Null(x.MoveOutDate));
        using var scope=factory.Services.CreateScope();
        var db=scope.ServiceProvider.GetRequiredService<AppDbContext>();
        var keys=rows.Select(x=>x.Id.ToString()).ToArray();
        Assert.False(await db.AuditLogs.AnyAsync(l=>l.EntityName==nameof(ApartmentResident) && keys.Contains(l.EntityKey) && l.Action==AuditAction.Update));
        log.WriteLine("Injected second-save failure: rollback includes first save and audit.");
    }

    [PgFact]
    public async Task TwoManagers_HeadAndChosenSuccessorLeave_ThirdStays()
    {
        var a=await Seed(3);
        await Race(a,"MoveOut",Id(a,0),"MoveOut",Id(a,2),1,Id(a,1));
        using var scope=factory.Services.CreateScope();
        var db=scope.ServiceProvider.GetRequiredService<AppDbContext>();
        string[] keys={Id(a,0).ToString(),Id(a,2).ToString()};
        var actors=await db.AuditLogs.Where(l=>l.EntityName==nameof(ApartmentResident) && keys.Contains(l.EntityKey)
            && l.Action==AuditAction.Update && l.UserId!=null).Select(l=>l.UserId).Distinct().CountAsync();
        Assert.Equal(2,actors);
        log.WriteLine("Both manager IDs are recorded in committed residence audit logs.");
    }

    [PgFact]
    public async Task SqlGuard_RejectsSoftDeleteHardDeleteAndSecondHead()
    {
        var a=await Seed(2);
        using var scope=factory.Services.CreateScope();
        var db=scope.ServiceProvider.GetRequiredService<AppDbContext>();
        int head=Id(a,0),other=Id(a,1);
        async Task Deny(FormattableString sql,string state)
        {
            var e=await Assert.ThrowsAsync<PostgresException>(()=>db.Database.ExecuteSqlInterpolatedAsync(sql));
            Assert.Equal(state,e.SqlState);
            log.WriteLine($"Rejected {e.SqlState} {e.ConstraintName}");
            await Verify(a,2,head);
        }
        await Deny($"""UPDATE "CuTru" SET "DaXoa"=true WHERE "CuTruId"={head}""","23514");
        await Deny($"""DELETE FROM "CuTru" WHERE "CuTruId"={head}""","23514");
        await Deny($"""UPDATE "CuTru" SET "LaDaiDien"=true WHERE "CuTruId"={other}""","23505");
        await Deny($"""UPDATE "CanHo" SET "TinhTrangCanHo"=1 WHERE "CanHoId"={a.Id}""","23514");
        await Deny($"""UPDATE "CanHo" SET "DaXoa"=true WHERE "CanHoId"={a.Id}""","23514");
    }

    [PgFact]
    public async Task SqlMovingHeadToEmptyUnit_ChecksSourceAndDestination()
    {
        var a=await Seed(2);var b=await Seed(0);
        using var scope=factory.Services.CreateScope();
        var db=scope.ServiceProvider.GetRequiredService<AppDbContext>();
        foreach(int i in new[]{0,1})
        {
            var e=await Assert.ThrowsAsync<PostgresException>(()=>db.Database.ExecuteSqlInterpolatedAsync(
                $"""UPDATE "CuTru" SET "CanHoId"={b.Id} WHERE "CuTruId"={Id(a,i)}"""));
            Assert.Equal("23514",e.SqlState);
        }
        await Verify(a,2,Id(a,0));await Verify(b,0);
    }

    [PgFact]
    public async Task FourManagers_TwoDepartures_OneArrival_OneAppointment()
    {
        var a=await Seed(3);
        using var c1=await Manager();using var c2=await Manager();
        using var c3=await Manager();using var c4=await Manager();
        var tokens=await Task.WhenAll(new[]{c1,c2,c3,c4}.Select(c=>Token(c,Page(a.Id))));
        factory.Barrier.Arm(4);
        var results=await Task.WhenAll(
            Send(c1,tokens[0],"MoveOut",Id(a,0)),Send(c2,tokens[1],"MoveOut",Id(a,2)),
            Send(c3,tokens[2],"AddResident",a.Id,"Fourth"),Send(c4,tokens[3],"SetPrimary",Id(a,1)));
        log.WriteLine($"Managers=4, contexts={factory.Barrier.Count}, HTTP={string.Join("/",results)}");
        Assert.Equal(4,factory.Barrier.Count);
        Assert.All(results,x=>Assert.Equal(302,x));
        var rows=await Verify(a,2,Id(a,1));
        Assert.Equal(4,rows.Count);
        Assert.Equal(2,rows.Count(x=>x.MoveOutDate!=null));
    }

    [PgFact]
    public async Task TwoManagers_ArrivalAndMarkUnitNotHandedOver()
    {
        var a=await Seed(0);
        await Race(a,"AddResident",a.Id,"ChangeStatus",a.Id,1);
        using var scope=factory.Services.CreateScope();
        var db=scope.ServiceProvider.GetRequiredService<AppDbContext>();
        Assert.Equal(ApartmentCondition.HandedOver,await db.Apartments.Where(x=>x.Id==a.Id).Select(x=>x.Condition).SingleAsync());
    }

    [PgFact]
    public Task MixedIsolation_StaleSnapshotCannotCommit() => ConcurrentSql(true);

    [PgFact]
    public Task PostgreSql_TwoIndependentTransactions_PreventWriteSkew() => ConcurrentSql(false);

    private async Task ConcurrentSql(bool mixed)
    {
        var a=await Seed(1);
        using var scope1=factory.Services.CreateScope();using var scope2=factory.Services.CreateScope();
        var db1=scope1.ServiceProvider.GetRequiredService<AppDbContext>();
        var db2=scope2.ServiceProvider.GetRequiredService<AppDbContext>();
        Assert.Contains("20261222074709_EnforceResidentRepresentative",await db1.Database.GetAppliedMigrationsAsync());
        var user=PendingAccounts.New("Another resident",null,null,null);
        db1.Users.Add(user);await db1.SaveChangesAsync();
        await using var t1=await db1.Database.BeginTransactionAsync(System.Data.IsolationLevel.ReadCommitted);
        await using var t2=await db2.Database.BeginTransactionAsync(mixed ? System.Data.IsolationLevel.RepeatableRead : System.Data.IsolationLevel.ReadCommitted);
        await db1.Database.ExecuteSqlInterpolatedAsync($"""UPDATE "CuTru" SET "NgayChuyenDi"={VnTime.Today},"LaDaiDien"=false WHERE "CuTruId"={Id(a,0)}""");
        db2.ApartmentResidents.Add(new ApartmentResident { UserId=user.Id,ApartmentId=a.Id,Role=ResidentRole.Member,IsPrimary=false,MoveInDate=VnTime.Today });
        await db2.SaveChangesAsync();
        static async Task<string> Commit(Microsoft.EntityFrameworkCore.Storage.IDbContextTransaction tx)
        {
            try { await tx.CommitAsync(); return "committed"; }
            catch(PostgresException e){return e.SqlState;}
        }
        var results=mixed ? new[]{await Commit(t1),await Commit(t2)}
            : await Task.WhenAll(Commit(t1),Commit(t2)).WaitAsync(TimeSpan.FromSeconds(15));
        log.WriteLine("Two PostgreSQL commits: "+string.Join(", ",results));
        Assert.Contains("committed",results);Assert.Contains(mixed ? "40001" : "23514",results);
        await Verify(a,results[0]=="committed"?0:2);
    }
}
public sealed class PromotionFailure : SaveChangesInterceptor
{
    private int target;
    public bool Injected { get; private set; }
    public void Arm(int resident){target=resident;Injected=false;}
    public void Disarm()=>target=0;
    public override ValueTask<InterceptionResult<int>> SavingChangesAsync(DbContextEventData data,
        InterceptionResult<int> result,CancellationToken ct=default)
    {
        if(target!=0 && data.Context!.ChangeTracker.Entries<ApartmentResident>()
            .Any(r=>r.Entity.Id==target && r.Entity.IsPrimary && r.State==EntityState.Modified))
        {
            Injected=true;
            throw new DbUpdateConcurrencyException("Simulated failure while assigning successor.");
        }
        return base.SavingChangesAsync(data,result,ct);
    }
}
