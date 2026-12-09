using System.Runtime.Loader;
using System.Text.Json;
using Microsoft.PowerFx;
using Microsoft.PowerFx.Functions;
using Microsoft.PowerFx.Types;

// Resolve dependencies only from the provided, offline PAC installation.
AssemblyLoadContext.Default.Resolving += (context, name) =>
{
    var path = Path.Combine(args[1], name.Name + ".dll");
    return File.Exists(path) ? context.LoadFromAssemblyPath(path) : null;
};
var config = new PowerFxConfig { MaximumExpressionLength = 32768 };
config.EnableJsonFunctions();
config.EnableRegExFunctions();
var engine = new RecalcEngine(config);
var runtime = new RuntimeConfig();
runtime.SetClock(new FixtureClock());
var expressions = JsonSerializer.Deserialize<Dictionary<string, string>>(File.ReadAllText(args[0]))!;
var result = new Dictionary<string, object?>();
foreach (var (name, formula) in expressions)
{
    var check = engine.Check(formula);
    if (!check.IsSuccess)
        throw new InvalidDataException(name + " " + String.Join("\n", check.Errors));
    var value = await check.GetEvaluator().EvalAsync(CancellationToken.None, runtime);
    if (value is ErrorValue error)
        throw new InvalidDataException(name + " " + String.Join("\n", error.Errors));
    result[name] = value.ToObject();
}
Console.WriteLine(JsonSerializer.Serialize(result));

sealed class FixtureClock : IClockService
{
    // The workflow fixture receives the request half an hour later.
    public DateTime UtcNow => new(2026, 11, 26, 23, 30, 0, DateTimeKind.Utc);
}
