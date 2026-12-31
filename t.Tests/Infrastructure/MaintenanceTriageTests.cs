using Microsoft.Extensions.Configuration;
using Microsoft.Extensions.DependencyInjection;
using Microsoft.Extensions.Logging.Abstractions;
using t.Infrastructure.Ai;
using t.Models.Entities;

namespace t.Tests.Infrastructure;

public class MaintenanceTriageTests
{
    private const string ValidJson =
        """{"category":"electrical","priority":"high","is_dangerous":false,"need_more_info":false,"follow_up_question":"","summary":"Mất điện toàn bộ căn hộ"}""";

    [Fact]
    public void Parse_maps_model_labels_to_enums_by_name()
    {
        var result = MaintenanceTriageService.Parse(ValidJson);

        Assert.NotNull(result);
        Assert.Equal(MaintenanceCategory.Electrical, result.Category);
        Assert.Equal(MaintenancePriority.High, result.Priority);
        Assert.False(result.IsDangerous);
    }

    [Fact]
    public void Parse_maps_other_to_enum_value_99()
    {
        var result = MaintenanceTriageService.Parse(ValidJson.Replace("electrical", "other"));

        Assert.Equal(MaintenanceCategory.Other, result!.Category);
    }

    [Fact]
    public void Parse_reads_handler_and_ignores_missing_or_unknown_values()
    {
        var withHandler = ValidJson.Replace("\"priority\"", "\"handler\":\"security\",\"priority\"");
        var unknown = ValidJson.Replace("\"priority\"", "\"handler\":\"police\",\"priority\"");

        Assert.Equal("security", MaintenanceTriageService.Parse(withHandler)!.Handler);
        Assert.Null(MaintenanceTriageService.Parse(unknown)!.Handler);
        Assert.Null(MaintenanceTriageService.Parse(ValidJson)!.Handler);
    }

    [Fact]
    public void Parse_keeps_follow_up_question_only_when_model_needs_more_info()
    {
        var vague = ValidJson.Replace("\"need_more_info\":false,\"follow_up_question\":\"\"",
            "\"need_more_info\":true,\"follow_up_question\":\"Hỏng ở đâu ạ?\"");
        var clearButChatty = ValidJson.Replace("\"follow_up_question\":\"\"", "\"follow_up_question\":\"Hỏng ở đâu ạ?\"");

        Assert.Equal("Hỏng ở đâu ạ?", MaintenanceTriageService.Parse(vague)!.FollowUpQuestion);
        Assert.Null(MaintenanceTriageService.Parse(clearButChatty)!.FollowUpQuestion);
        Assert.Null(MaintenanceTriageService.Parse(ValidJson)!.FollowUpQuestion);
    }

    [Theory]
    [InlineData("không phải json")]
    [InlineData("""{"category":"hvac","priority":"high","is_dangerous":false}""")]
    [InlineData("""{"category":"1","priority":"high","is_dangerous":false}""")]
    [InlineData("""{"category":"electrical","priority":"high"}""")]
    [InlineData("""{"category":"electrical","priority":"asap","is_dangerous":false}""")]
    [InlineData("""{"category":"electrical","priority":"high","is_dangerous":"true"}""")]
    [InlineData("[]")]
    public void Parse_returns_null_for_output_outside_the_schema(string raw)
    {
        Assert.Null(MaintenanceTriageService.Parse(raw));
    }

    [Fact]
    public void Apply_keeps_tenant_choice_when_model_is_unavailable()
    {
        var (category, priority) = MaintenanceTriageService.Apply(
            MaintenanceCategory.Pest, MaintenancePriority.High, null);

        Assert.Equal(MaintenanceCategory.Pest, category);
        Assert.Equal(MaintenancePriority.High, priority);
    }

    [Fact]
    public void Apply_never_lowers_priority_chosen_by_tenant()
    {
        var triage = MaintenanceTriageService.Parse(ValidJson.Replace("\"high\"", "\"low\""));

        var (_, priority) = MaintenanceTriageService.Apply(
            MaintenanceCategory.Other, MaintenancePriority.Urgent, triage);

        Assert.Equal(MaintenancePriority.Urgent, priority);
    }

    [Fact]
    public void Apply_raises_to_urgent_when_model_flags_danger()
    {
        var triage = MaintenanceTriageService.Parse(ValidJson.Replace("\"is_dangerous\":false", "\"is_dangerous\":true"));

        var (category, priority) = MaintenanceTriageService.Apply(
            MaintenanceCategory.Other, MaintenancePriority.Low, triage);

        Assert.Equal(MaintenanceCategory.Electrical, category);
        Assert.Equal(MaintenancePriority.Urgent, priority);
    }

    // Gọi Ollama thật (LUXE_TEST_OLLAMA, vd http://127.0.0.1:11434). Chạy lại sau mỗi lần đổi Ollama:Model.
    [OllamaFact]
    public async Task TriageAsync_classifies_a_dangerous_report_against_live_ollama()
    {
        var url = Environment.GetEnvironmentVariable("LUXE_TEST_OLLAMA");
        var config = new ConfigurationBuilder().AddInMemoryCollection(new Dictionary<string, string?>
        {
            ["Ollama:BaseUrl"] = url,
            ["Ollama:Model"] = "qwen3-suco7",
            ["Ollama:JsonMode"] = "true",
            ["Ollama:TimeoutSeconds"] = "120",
        }).Build();
        using var services = new ServiceCollection().AddHttpClient().BuildServiceProvider();
        var service = new MaintenanceTriageService(
            config, services.GetRequiredService<IHttpClientFactory>(), NullLogger<MaintenanceTriageService>.Instance);

        var triage = await service.TriageAsync("Có khói bốc ra từ tủ điện ở hành lang tầng 9.");

        Assert.NotNull(triage);
        Assert.Equal(MaintenanceCategory.Electrical, triage.Category);
        Assert.True(triage.IsDangerous);
    }

    [Fact]
    public void Apply_raises_priority_when_model_rates_higher_than_tenant()
    {
        var (_, priority) = MaintenanceTriageService.Apply(
            MaintenanceCategory.Other, MaintenancePriority.Low, MaintenanceTriageService.Parse(ValidJson));

        Assert.Equal(MaintenancePriority.High, priority);
    }

    [Theory]
    [InlineData("")]                       // tính năng tắt
    [InlineData("http://127.0.0.1:1")]     // Ollama không chạy
    public async Task TriageAsync_returns_null_instead_of_throwing_when_model_is_unreachable(string baseUrl)
    {
        var config = new ConfigurationBuilder().AddInMemoryCollection(new Dictionary<string, string?>
        {
            ["Ollama:BaseUrl"] = baseUrl,
            ["Ollama:Model"] = "qwen3:4b",
        }).Build();
        using var services = new ServiceCollection().AddHttpClient().BuildServiceProvider();
        var service = new MaintenanceTriageService(
            config, services.GetRequiredService<IHttpClientFactory>(), NullLogger<MaintenanceTriageService>.Instance);

        Assert.Null(await service.TriageAsync("Bồn rửa bị rò nước"));
    }

    [Theory]
    [InlineData("")]
    [InlineData("http://127.0.0.1:1")]
    public async Task WarmUpAsync_returns_false_instead_of_throwing_when_model_is_unreachable(string baseUrl)
    {
        var (service, _) = ServiceWith(baseUrl, new RecordingHandler());

        Assert.False(await service.WarmUpAsync());
    }

    // Lệch num_ctx hay keep_alive thì Ollama nạp lại mô hình ở lời gọi phân loại, bước mồi thành vô ích.
    [Fact]
    public async Task WarmUpAsync_preloads_model_and_system_prompt_with_same_context_as_triage()
    {
        var handler = new RecordingHandler();
        var (service, _) = ServiceWith("http://ollama.test", handler);

        Assert.True(await service.WarmUpAsync());
        await service.TriageAsync("Bồn rửa bị rò nước");

        using var warm = System.Text.Json.JsonDocument.Parse(handler.Bodies[0]);
        using var real = System.Text.Json.JsonDocument.Parse(handler.Bodies[1]);
        Assert.Equal(real.RootElement.GetProperty("messages")[0].ToString(),
            Assert.Single(warm.RootElement.GetProperty("messages").EnumerateArray()).ToString());
        foreach (var path in new[] { "model", "keep_alive" })
            Assert.Equal(real.RootElement.GetProperty(path).ToString(), warm.RootElement.GetProperty(path).ToString());
        Assert.Equal(real.RootElement.GetProperty("options").GetProperty("num_ctx").GetInt32(),
            warm.RootElement.GetProperty("options").GetProperty("num_ctx").GetInt32());
    }

    // Mô hình trả lời "không nguy hiểm" nhưng xác suất chữ true vẫn đáng kể: chỉ đánh dấu nghi ngờ.
    [Theory]
    [InlineData("false", 0.02, true)]
    [InlineData("false", 0.0031, true)]
    [InlineData("false", 0.001, false)]
    [InlineData("true", 0.99, false)]   // đã báo nguy hiểm thì không cần nghi ngờ nữa
    [InlineData("false", null, false)]  // Ollama đời cũ không trả xác suất
    public async Task TriageAsync_marks_suspected_danger_from_token_probability(string answer, double? probability, bool suspected)
    {
        var handler = new RecordingHandler { Answer = answer, TrueProbability = probability };
        var (service, _) = ServiceWith("http://ollama.test", handler);

        var triage = await service.TriageAsync("Trần phòng khách có vết nứt dài");

        Assert.Equal(answer == "true", triage!.IsDangerous);
        Assert.Equal(suspected, triage.SuspectedDanger);
        using var sent = System.Text.Json.JsonDocument.Parse(Assert.Single(handler.Bodies));
        Assert.True(sent.RootElement.GetProperty("logprobs").GetBoolean());
    }

    [Fact]
    public async Task TriageAsync_keeps_the_answer_when_probabilities_are_malformed()
    {
        var (service, _) = ServiceWith("http://ollama.test", new RecordingHandler { TrueProbability = 0.5, Malformed = true });

        var triage = await service.TriageAsync("Trần phòng khách có vết nứt dài");

        Assert.Equal(MaintenanceCategory.Electrical, triage!.Category);
        Assert.False(triage.SuspectedDanger);
    }

    [Fact]
    public void Apply_does_not_raise_priority_for_suspected_danger()
    {
        var triage = MaintenanceTriageService.Parse(ValidJson.Replace("\"high\"", "\"medium\""))! with { SuspectedDanger = true };

        var (_, priority) = MaintenanceTriageService.Apply(MaintenanceCategory.Other, MaintenancePriority.Low, triage);

        Assert.Equal(MaintenancePriority.Medium, priority);
    }

    private static (MaintenanceTriageService, ServiceProvider) ServiceWith(string baseUrl, HttpMessageHandler handler)
    {
        var config = new ConfigurationBuilder().AddInMemoryCollection(new Dictionary<string, string?>
        {
            ["Ollama:BaseUrl"] = baseUrl,
            ["Ollama:Model"] = "qwen3-suco5",
        }).Build();
        var services = new ServiceCollection();
        services.AddHttpClient("ollama").ConfigurePrimaryHttpMessageHandler(() => handler);
        var provider = services.BuildServiceProvider();
        return (new MaintenanceTriageService(config, provider.GetRequiredService<IHttpClientFactory>(),
            NullLogger<MaintenanceTriageService>.Instance), provider);
    }

    private sealed class RecordingHandler : HttpMessageHandler
    {
        public List<string> Bodies { get; } = new();
        public string Answer { get; init; } = "false";
        public double? TrueProbability { get; init; }
        public bool Malformed { get; init; }

        protected override async Task<HttpResponseMessage> SendAsync(HttpRequestMessage request, CancellationToken ct)
        {
            if (request.RequestUri!.Port == 1) throw new HttpRequestException("connection refused");
            Bodies.Add(await request.Content!.ReadAsStringAsync(ct));
            var text = ValidJson.Replace("\"is_dangerous\":false", $"\"is_dangerous\":{Answer}");
            var content = System.Text.Json.JsonSerializer.Serialize(new { message = new { content = text }, logprobs = Logprobs(text) });
            return new HttpResponseMessage(System.Net.HttpStatusCode.OK) { Content = new StringContent(content) };
        }

        /// <summary>Dạng Ollama trả: mỗi token kèm các lựa chọn khác. Trường đứng sau cũng có true để bắt lỗi đọc nhầm chỗ.</summary>
        private object[]? Logprobs(string text)
        {
            if (TrueProbability is not { } p) return null;
            if (Malformed) return new object[] { new { khac = 1 } };
            object Token(string token, params (string Token, double P)[] top) =>
                new { token, logprob = 0.0, top_logprobs = top.Select(t => new { token = t.Token, logprob = Math.Log(t.P) }) };
            var parts = text.Split("\"is_dangerous\":");
            return new[]
            {
                Token(parts[0]), Token("\"is_d"), Token("angerous\":"),
                Token(" " + Answer, (" true", p), (" false", 1 - p)),
                Token(",\"need_more_info\":"), Token(" false", (" false", 0.5), (" true", 0.5))
            };
        }
    }

    [Fact]
    public void Apply_keeps_category_the_tenant_chose_explicitly()
    {
        var triage = MaintenanceTriageService.Parse(ValidJson);

        var (category, _) = MaintenanceTriageService.Apply(
            MaintenanceCategory.Plumbing, MaintenancePriority.Medium, triage);

        Assert.Equal(MaintenanceCategory.Plumbing, category);
    }
}
