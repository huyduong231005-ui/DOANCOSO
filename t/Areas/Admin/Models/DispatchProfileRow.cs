using t.Models.Entities;

namespace t.Areas.Admin.Models;

public sealed record DispatchProfileRow(string UserId, string Name, TechnicianDispatchProfile? Profile);
