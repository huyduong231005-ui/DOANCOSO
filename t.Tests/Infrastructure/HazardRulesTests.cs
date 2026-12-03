using t.Infrastructure.Maintenance;
using t.Models.Entities;

namespace t.Tests.Infrastructure;

public class HazardRulesTests
{
    [Theory]
    [InlineData("Em ngửi thấy mùi gas trong bếp dù đã khóa van bình.", Hazard.Gas)]
    [InlineData("bep nha em ro ri gas", Hazard.Gas)]
    [InlineData("Ổ cắm phòng ngủ\ntóe lửa", Hazard.Electric)]
    [InlineData("Tủ điện hành lang bốc khói đen", Hazard.Fire)]
    [InlineData("Mẹ em bị nhốt trong thang máy", Hazard.Trapped)]
    [InlineData("thang may bi ket, co nguoi ben trong", Hazard.Trapped)]
    [InlineData("Ổ cắm hơi ấm, có mùi khen khét, chắc không sao", Hazard.Electric)]
    [InlineData("Chạm vào vỏ máy giặt thì bị giật", Hazard.Electric)]
    [InlineData("Đế ấm siêu tốc bốc mùi nhựa cháy", Hazard.Fire)]
    [InlineData("Trần thạch cao võng xuống ngay trên giường", Hazard.Injury)]
    [InlineData("cua kinh sanh vo, manh kinh day loi di", Hazard.Injury)]
    [InlineData("Tổ ong vò vẽ trên mái che khu vui chơi", Hazard.Injury)]
    [InlineData("Bếp gas bật không lên lửa", Hazard.None)]
    [InlineData("Đã sửa xong, không còn khét nữa", Hazard.None)]
    [InlineData("Ổ cắm phòng khách không có điện", Hazard.None)]
    [InlineData("Đã thay van, không còn mùi gas nữa", Hazard.None)]
    [InlineData("Vòi nước đang chảy rỉ rả", Hazard.None)]
    [InlineData("", Hazard.None)]
    public void Detect_finds_the_hazard_unless_the_text_denies_it(string text, Hazard expected) =>
        Assert.Equal(expected, HazardRules.Detect(text));

    [Fact]
    public void Apply_raises_danger_to_urgent_even_when_the_model_missed_it() =>
        Assert.Equal((MaintenanceCategory.Electrical, MaintenancePriority.Urgent),
            HazardRules.Apply(MaintenanceCategory.Electrical, MaintenancePriority.Medium, MaintenanceCategory.Other, Hazard.Electric));

    [Fact]
    public void Apply_leaves_the_result_alone_without_a_hazard() =>
        Assert.Equal((MaintenanceCategory.Plumbing, MaintenancePriority.Low),
            HazardRules.Apply(MaintenanceCategory.Plumbing, MaintenancePriority.Low, MaintenanceCategory.Other, Hazard.None));

    [Fact]
    public void Apply_keeps_gas_out_of_the_technician_categories_the_model_guessed() =>
        Assert.Equal((MaintenanceCategory.Other, MaintenancePriority.Urgent),
            HazardRules.Apply(MaintenanceCategory.Electrical, MaintenancePriority.Medium, MaintenanceCategory.Other, Hazard.Gas));
}
