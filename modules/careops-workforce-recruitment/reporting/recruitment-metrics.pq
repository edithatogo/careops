// Optional standalone Power Query consumer, not an existing Workforce BI feed.
// Define RecruitmentMetricsPath as a private parameter to the reviewed CSV.
let
    Headers = {"Metric", "Category", "Unit", "Value", "ValueState", "CoverageN", "Facility", "Service", "ClinicalYear", "TermRef", "AsOfDate", "SourceVersion", "SourceRecordsDigest", "Basis"},
    Raw = Csv.Document(File.Contents(RecruitmentMetricsPath), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Promoted = Table.PromoteHeaders(Raw, [PromoteAllScalars=true]),
    SchemaChecked = if Table.ColumnNames(Promoted) = Headers then Promoted else error "Recruitment metrics schema mismatch",
    BlankToNull = Table.ReplaceValue(SchemaChecked, "", null, Replacer.ReplaceValue, {"Value", "CoverageN", "TermRef"}),
    Typed = Table.TransformColumnTypes(BlankToNull, {{"Value", type number}, {"CoverageN", Int64.Type}, {"ClinicalYear", Int64.Type}, {"AsOfDate", type date}}, "en-AU"),
    Invalid = Table.SelectRows(Typed, each not List.Contains({"Measured", "Unknown"}, [ValueState]) or ([ValueState] = "Unknown" and [Value] <> null) or ([ValueState] = "Measured" and [Value] = null)),
    Checked = if Table.RowCount(Invalid) = 0 then Typed else error "Unknown/Measured value mismatch"
in
    Checked
