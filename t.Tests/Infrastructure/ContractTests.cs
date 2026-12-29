using t.Models.Entities;

namespace t.Tests.Infrastructure;

public sealed class ContractTests
{
    private static readonly DateTime Today = new(2026, 12, 30);

    [Theory]
    [InlineData("2026-12-31", "2027-12-30", null, ContractState.Upcoming)]
    [InlineData("2026-12-30", null, null, ContractState.Active)]
    [InlineData("2026-01-31", "2027-01-30", null, ContractState.Active)]    // còn 31 ngày
    [InlineData("2026-01-30", "2027-01-29", null, ContractState.Expiring)]  // còn 30 ngày
    [InlineData("2025-12-31", "2026-12-30", null, ContractState.Expiring)]  // ngày cuối vẫn còn hiệu lực
    [InlineData("2025-12-30", "2026-12-29", null, ContractState.Expired)]
    [InlineData("2026-01-01", "2027-12-31", "2026-06-01", ContractState.Ended)]
    public void State_FollowsDates(string start, string? end, string? endedOn, ContractState expected) =>
        Assert.Equal(expected, new Contract { StartDate = DateTime.Parse(start), EndDate = Date(end), EndedOn = Date(endedOn) }.StateOn(Today));

    [Theory]
    [InlineData("2026-01-01", "2026-12-31", "1 năm")]
    [InlineData("2024-02-29", "2027-02-27", "3 năm")] // năm 2027 không có ngày 29/02
    [InlineData("2026-01-15", "2028-07-14", "2 năm 6 tháng")]
    [InlineData("2026-01-31", "2026-02-27", "1 tháng")]
    [InlineData("2026-02-01", "2026-02-27", "27 ngày")]
    [InlineData("2026-01-01", "2026-02-10", "1 tháng 10 ngày")]
    [InlineData("2026-01-01", null, "không thời hạn")]
    public void Term_CountsWholeLastDay(string start, string? end, string expected) =>
        Assert.Equal(expected, Contract.TermText(DateTime.Parse(start), Date(end)));

    [Theory]
    [InlineData("2026-01-01", "2026-12-31", "2027-01-01", "2027-12-31", false)] // nối tiếp nhau
    [InlineData("2026-01-01", "2026-12-31", "2026-12-31", null, true)]          // chung đúng một ngày
    [InlineData("2026-01-01", null, "2030-01-01", null, true)]
    [InlineData("2026-01-01", null, "2020-01-01", "2025-12-31", false)]
    public void Overlap_IsSymmetric(string s1, string? e1, string s2, string? e2, bool expected)
    {
        Assert.Equal(expected, Contract.Overlaps(DateTime.Parse(s1), Date(e1), DateTime.Parse(s2), Date(e2)));
        Assert.Equal(expected, Contract.Overlaps(DateTime.Parse(s2), Date(e2), DateTime.Parse(s1), Date(e1)));
    }

    private static DateTime? Date(string? s) => s == null ? null : DateTime.Parse(s);
}
