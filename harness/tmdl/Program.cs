// SPDX-License-Identifier: Apache-2.0
using System.Text.Json;
using System.Text.Json.Nodes;
using Microsoft.AnalysisServices.Tabular;
using Microsoft.AnalysisServices.Tabular.Tmdl;
using TomJson = Microsoft.AnalysisServices.Tabular.JsonSerializer;
using ReceiptJson = System.Text.Json.JsonSerializer;

internal static class Program
{
    private const long MaxDocumentBytes = 1024 * 1024;
    private static readonly string[] FragmentPaths =
    [
        "modules/careops-rims/config/native-canonical-retained-partitions.tmdl",
        "modules/careops-rims/config/native-dora-archive-partitions.tmdl",
        "modules/careops-rims/config/native-ingestion.tmdl",
        "modules/careops-rims/config/native-retained-dora-projection.tmdl",
        "modules/careops-rims/config/native-retained-parameters.tmdl",
        "modules/careops-rims/config/native-retained-projections.tmdl",
    ];

    private static void Require(bool condition)
    {
        if (!condition) throw new InvalidOperationException("Qualification precondition failed.");
    }

    // Only regular files from the reviewed public inventory; never enumerate
    // arbitrary working directories or copy untracked model sources.
    private static string PlainFile(string root, string relative)
    {
        var parts = relative.Split('/');
        Require(parts.All(p => p.Length > 0 && p != "." && p != ".."
            && !p.Contains('\\') && !p.Contains(':')));
        string current = root;
        Require((File.GetAttributes(current) & FileAttributes.ReparsePoint) == 0);
        foreach (string part in parts)
        {
            current = Path.Combine(current, part);
            Require((File.GetAttributes(current) & FileAttributes.ReparsePoint) == 0);
        }
        Require(File.Exists(current) && new FileInfo(current).Length <= MaxDocumentBytes);
        return current;
    }

    private static void RoundTrip(string source, string output)
    {
        var first = TmdlSerializer.DeserializeDatabaseFromFolder(source);
        Require(first.Model is not null && first.Model.Tables.Count > 0);
        Directory.CreateDirectory(output);
        TmdlSerializer.SerializeDatabaseToFolder(first, output);
        var second = TmdlSerializer.DeserializeDatabaseFromFolder(output);
        Require(second.Model is not null && second.Model.Tables.Count > 0);
        Require(JsonNode.DeepEquals(JsonNode.Parse(TomJson.SerializeDatabase(first)),
            JsonNode.Parse(TomJson.SerializeDatabase(second))));
    }

    private static void Controls(string temp)
    {
        string fixture = Path.Combine(temp, "fixture");
        Directory.CreateDirectory(fixture);
        var database = new Database
        {
            Name = "Fixture", ID = "Fixture", CompatibilityLevel = 1600,
            Model = new Model { Name = "Model", Culture = "en-US" },
        };
        var table = new Table { Name = "FixtureTable" };
        database.Model.Tables.Add(table);
        table.Columns.Add(new DataColumn { Name = "Value", DataType = DataType.Int64, SourceColumn = "Value" });
        table.Partitions.Add(new Partition
        {
            Name = "FixturePartition", Mode = ModeType.Import,
            Source = new MPartitionSource { Expression = "let Source = #table({\"Value\"}, {{1}}) in Source" },
        });
        TmdlSerializer.SerializeDatabaseToFolder(database, fixture);
        RoundTrip(fixture, Path.Combine(temp, "fixture-roundtrip"));

        string definition = Path.Combine(fixture, "database.tmdl");
        byte[] original = File.ReadAllBytes(definition);
        bool formatRefused = false;
        try
        {
            File.WriteAllText(definition, "not a valid TMDL document\n");
            TmdlSerializer.DeserializeDatabaseFromFolder(fixture);
        }
        catch (TmdlFormatException) { formatRefused = true; }
        finally { File.WriteAllBytes(definition, original); }
        Require(formatRefused);

        // A missing collection-order reference is not a metadata failure.
        // Force a real dependency on a nonexistent column in the fixture table.
        string tableFile = Path.Combine(fixture, "tables", "FixtureTable.tmdl");
        byte[] originalTable = File.ReadAllBytes(tableFile);
        var tableLines = File.ReadAllLines(tableFile).ToList();
        int columnLine = Enumerable.Range(0, tableLines.Count)
            .Single(i => tableLines[i].Trim() == "sourceColumn: Value");
        string sourceLine = tableLines[columnLine];
        string indent = sourceLine[..(sourceLine.Length - sourceLine.TrimStart().Length)];
        bool metadataRefused = false;
        try
        {
            tableLines.Insert(columnLine + 1, indent + "sortByColumn: MissingFixtureColumn");
            File.WriteAllLines(tableFile, tableLines);
            TmdlSerializer.DeserializeDatabaseFromFolder(fixture);
        }
        catch (TmdlSerializationException) { metadataRefused = true; }
        finally { File.WriteAllBytes(tableFile, originalTable); }
        Require(metadataRefused);
        RoundTrip(fixture, Path.Combine(temp, "fixture-restored-roundtrip"));
    }

    private static int Main(string[] args)
    {
        string stage = "scope";
        try
        {
            Require(args.Length == 1 && Path.IsPathFullyQualified(args[0]));
            string root = Path.GetFullPath(args[0]);
            using var inventory = JsonDocument.Parse(File.ReadAllBytes(PlainFile(root, "PUBLIC_SOURCE_FILES.json")));
            var paths = inventory.RootElement.GetProperty("files").EnumerateArray().Select(x => x.GetString()!).ToArray();
            Require(paths.Length == paths.Distinct(StringComparer.Ordinal).Count());
            var documents = paths.Where(x => x.EndsWith(".tmdl", StringComparison.Ordinal)).ToArray();
            Require(documents.Length > 0 && documents.Length <= 512);
            Require(documents.All(x => x.StartsWith("modules/careops-finance/", StringComparison.Ordinal)
                || x.StartsWith("modules/careops-incidents/", StringComparison.Ordinal)
                || x.StartsWith("modules/careops-rims/", StringComparison.Ordinal)
                || x.StartsWith("modules/careops-workforce/", StringComparison.Ordinal)));
            var roots = documents.Where(x => x.EndsWith("/database.tmdl", StringComparison.Ordinal))
                .Select(x => x[..^"/database.tmdl".Length]).OrderBy(x => x, StringComparer.Ordinal).ToArray();
            Require(roots.Length > 0 && roots.Length <= 32);
            Require(roots.All(x => documents.Contains(x + "/model.tmdl", StringComparer.Ordinal)));
            Require(roots.All(x => !roots.Any(y => x != y && x.StartsWith(y + "/", StringComparison.Ordinal))));
            var fragments = documents.Where(x => !roots.Any(y => x.StartsWith(y + "/", StringComparison.Ordinal))).ToArray();
            Require(fragments.All(x => FragmentPaths.Contains(x, StringComparer.Ordinal)));
            string temp = Directory.CreateTempSubdirectory("careops-tmdl-").FullName;
            try
            {
                stage = "controls";
                Controls(temp);
                stage = "models";
                var results = new List<object>();
                bool passed = true;
                for (int i = 0; i < roots.Length; i++)
                {
                    string modelRoot = roots[i];
                    string input = Path.Combine(temp, "input-" + i);
                    Directory.CreateDirectory(input);
                    string status = "pass";
                    try
                    {
                        foreach (string file in documents.Where(x => x.StartsWith(modelRoot + "/", StringComparison.Ordinal)))
                        {
                            string source = PlainFile(root, file);
                            string destination = Path.Combine(input, file[(modelRoot.Length + 1)..]);
                            Directory.CreateDirectory(Path.GetDirectoryName(destination)!);
                            File.Copy(source, destination);
                        }
                        RoundTrip(input, Path.Combine(temp, "output-" + i));
                    }
                    catch (TmdlFormatException) { status = "syntax-error"; }
                    catch (TmdlSerializationException) { status = "metadata-error"; }
                    catch (Exception) { status = "blocked"; }
                    passed &= status == "pass";
                    results.Add(new { path = modelRoot, status });
                }
                Console.WriteLine(ReceiptJson.Serialize(new { results, excludedFragments = fragments,
                    nativeOperationsExecuted = false, passed }));
                return passed ? 0 : 1;
            }
            finally { Directory.Delete(temp, recursive: true); }
        }
        catch (JsonException)
        {
            Console.Error.WriteLine($"TMDL {stage}: invalid metadata document.");
            return 1;
        }
        catch (IOException)
        {
            Console.Error.WriteLine($"TMDL {stage}: source or temporary I/O refused.");
            return 1;
        }
        catch (InvalidOperationException)
        {
            Console.Error.WriteLine($"TMDL {stage}: qualification assertion failed.");
            return 1;
        }
        catch (Exception)
        {
            Console.Error.WriteLine($"TMDL {stage}: runtime failure; raw diagnostics withheld.");
            return 1;
        }
    }
}
