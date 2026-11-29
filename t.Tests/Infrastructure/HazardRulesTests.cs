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
    [InlineData("Bếp gas bật không lên lửa", Hazard.None)]
    [InlineData("Đã thay van, không còn mùi gas nữa", Hazard.None)]
    [InlineData("Vòi nước đang chảy rỉ rả", Hazard.None)]
    [InlineData("", Hazard.None)]
    public void Detect_finds_the_hazard_unless_the_text_denies_it(string text, Hazard expected) =>
        Assert.Equal(expected, HazardRules.Detect(text));

    [Fact]
    public void Apply_raises_danger_to_urgent_when_the_model_is_unavailable() =>
        Assert.Equal((MaintenanceCategory.Electrical, MaintenancePriority.Urgent),
            HazardRules.Apply(MaintenanceCategory.Electrical, MaintenancePriority.Low, MaintenanceCategory.Electrical,
                Hazard.Electric, aiAnswered: false));

    [Fact]
    public void Apply_leaves_ordinary_danger_to_the_model_when_it_answered() =>
        Assert.Equal((MaintenanceCategory.Electrical, MaintenancePriority.Medium),
            HazardRules.Apply(MaintenanceCategory.Electrical, MaintenancePriority.Medium, MaintenanceCategory.Other,
                Hazard.Electric, aiAnswered: true));

    [Fact]
    public void Apply_keeps_gas_out_of_the_technician_categories_the_model_guessed() =>
        Assert.Equal((MaintenanceCategory.Other, MaintenancePriority.Urgent),
            HazardRules.Apply(MaintenanceCategory.Electrical, MaintenancePriority.Medium, MaintenanceCategory.Other,
                Hazard.Gas, aiAnswered: true));
}
