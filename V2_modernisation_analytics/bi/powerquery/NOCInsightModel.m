section NOCInsightModel;

// Replace locally in Power BI Desktop. Never commit a personal resolved path.
shared pRunRoot = "C:\\path\\to\\repo\\artifacts\\runs\\v2\\<v2_run_id>"
    meta [IsParameterQuery = true, Type = "Text", IsParameterQueryRequired = true];

shared pExpectedContractVersion = "2.0.0"
    meta [IsParameterQuery = true, Type = "Text", IsParameterQueryRequired = true];

shared pExpectedSyntheticOnly = true
    meta [IsParameterQuery = true, Type = "Logical", IsParameterQueryRequired = true];

shared #"Stg Tickets" = let
    ValidatedRunRoot = if Table.RowCount(#"Run Manifest") > 0 then pRunRoot else error "Run manifest evidence is empty.",
    Source = Csv.Document(
        File.Contents(ValidatedRunRoot & "\\data\\curated_tickets.csv"),
        [Delimiter = ",", Encoding = 65001, QuoteStyle = QuoteStyle.Csv]
    ),
    Promoted = Table.PromoteHeaders(Source, [PromoteAllScalars = true]),
    Required = {
        "ticket_id", "opened_at_utc", "resolved_at_utc", "opened_date", "opened_month", "day_of_week",
        "region", "site", "product_area", "priority", "status", "category", "root_cause", "owning_team",
        "source_channel", "customer_tier", "downtime_minutes", "customers_affected", "error_rate_pct",
        "response_minutes", "resolution_minutes", "resolution_hours", "sla_target_minutes", "sla_met_flag",
        "customer_sentiment", "security_incident_flag", "data_loss_flag", "critical_flag", "risk_flag",
        "high_impact_flag", "incident_severity", "impact_score", "source_system", "transformation_version",
        "v2_run_id", "source_row_number"
    },
    Missing = List.Difference(Required, Table.ColumnNames(Promoted)),
    Checked = if List.IsEmpty(Missing) then Promoted else error "Missing curated columns: " & Text.Combine(Missing, ", "),
    Typed = Table.TransformColumnTypes(Checked, {
        {"ticket_id", type text}, {"opened_at_utc", type datetimezone}, {"resolved_at_utc", type datetimezone},
        {"opened_date", type date}, {"opened_month", type text}, {"day_of_week", type text},
        {"region", type text}, {"site", type text}, {"product_area", type text}, {"priority", type text},
        {"status", type text}, {"category", type text}, {"root_cause", type text}, {"owning_team", type text},
        {"source_channel", type text}, {"customer_tier", type text}, {"downtime_minutes", type number},
        {"customers_affected", Int64.Type}, {"error_rate_pct", type number}, {"response_minutes", Int64.Type},
        {"resolution_minutes", Int64.Type}, {"resolution_hours", type number}, {"sla_target_minutes", Int64.Type},
        {"sla_met_flag", type logical}, {"customer_sentiment", type text}, {"security_incident_flag", type logical},
        {"data_loss_flag", type logical}, {"critical_flag", type logical}, {"risk_flag", type logical},
        {"high_impact_flag", type logical}, {"incident_severity", type number}, {"impact_score", Int64.Type},
        {"source_system", type text}, {"transformation_version", type text}, {"v2_run_id", type text},
        {"source_row_number", Int64.Type}
    }, "en-US"),
    VersionMismatch = Table.RowCount(Table.SelectRows(Typed, each [transformation_version] <> pExpectedContractVersion)),
    VersionChecked = if VersionMismatch = 0 then Typed else error "Curated transformation version does not match the expected contract."
in
    VersionChecked;

shared #"Dim Date" = let
    Base = Table.Distinct(Table.SelectColumns(#"Stg Tickets", {"opened_date", "opened_month", "day_of_week"})),
    Sorted = Table.Sort(Base, {{"opened_date", Order.Ascending}}),
    Keyed = Table.AddIndexColumn(Sorted, "date_key", 1, 1, Int64.Type)
in Keyed;

shared #"Dim Region" = let
    Base = Table.Sort(Table.Distinct(Table.SelectColumns(#"Stg Tickets", {"region"})), {{"region", Order.Ascending}}),
    Keyed = Table.AddIndexColumn(Base, "region_key", 1, 1, Int64.Type)
in Keyed;

shared #"Dim Site" = let
    Base = Table.Sort(Table.Distinct(Table.SelectColumns(#"Stg Tickets", {"site", "region"})), {{"site", Order.Ascending}}),
    Keyed = Table.AddIndexColumn(Base, "site_key", 1, 1, Int64.Type)
in Keyed;

shared #"Dim Product Area" = let
    Base = Table.Sort(Table.Distinct(Table.SelectColumns(#"Stg Tickets", {"product_area"})), {{"product_area", Order.Ascending}}),
    Keyed = Table.AddIndexColumn(Base, "product_area_key", 1, 1, Int64.Type)
in Keyed;

shared #"Dim Priority" = #table(
    type table [priority_key = Int64.Type, priority = text, priority_sort = Int64.Type],
    {{1, "P1", 1}, {2, "P2", 2}, {3, "P3", 3}, {4, "P4", 4}}
);

shared #"Dim Status" = #table(
    type table [status_key = Int64.Type, status = text, status_sort = Int64.Type],
    {{1, "Open", 1}, {2, "In Progress", 2}, {3, "Resolved", 3}, {4, "Closed", 4}}
);

shared #"Dim Category" = let
    Base = Table.Sort(Table.Distinct(Table.SelectColumns(#"Stg Tickets", {"category"})), {{"category", Order.Ascending}}),
    Keyed = Table.AddIndexColumn(Base, "category_key", 1, 1, Int64.Type)
in Keyed;

shared #"Dim Root Cause" = let
    Selected = Table.SelectColumns(#"Stg Tickets", {"root_cause"}),
    Normalised = Table.TransformColumns(Selected, {{"root_cause", each if _ = null then "Unconfirmed" else if Text.Trim(_) = "" then "Unconfirmed" else Text.Trim(_), type text}}),
    Base = Table.Sort(Table.Distinct(Normalised), {{"root_cause", Order.Ascending}}),
    Keyed = Table.AddIndexColumn(Base, "root_cause_key", 1, 1, Int64.Type)
in Keyed;

shared #"Dim Owning Team" = let
    Base = Table.Sort(Table.Distinct(Table.SelectColumns(#"Stg Tickets", {"owning_team"})), {{"owning_team", Order.Ascending}}),
    Keyed = Table.AddIndexColumn(Base, "owning_team_key", 1, 1, Int64.Type)
in Keyed;

shared #"Fact Ticket" = let
    NormalisedRootCause = Table.TransformColumns(#"Stg Tickets", {{"root_cause", each if _ = null then "Unconfirmed" else if Text.Trim(_) = "" then "Unconfirmed" else Text.Trim(_), type text}}),
    R1 = Table.NestedJoin(NormalisedRootCause, {"opened_date"}, #"Dim Date", {"opened_date"}, "d", JoinKind.LeftOuter),
    R2 = Table.ExpandTableColumn(R1, "d", {"date_key"}, {"date_key"}),
    R3 = Table.NestedJoin(R2, {"region"}, #"Dim Region", {"region"}, "r", JoinKind.LeftOuter),
    R4 = Table.ExpandTableColumn(R3, "r", {"region_key"}, {"region_key"}),
    R5 = Table.NestedJoin(R4, {"site", "region"}, #"Dim Site", {"site", "region"}, "s", JoinKind.LeftOuter),
    R6 = Table.ExpandTableColumn(R5, "s", {"site_key"}, {"site_key"}),
    R7 = Table.NestedJoin(R6, {"product_area"}, #"Dim Product Area", {"product_area"}, "p", JoinKind.LeftOuter),
    R8 = Table.ExpandTableColumn(R7, "p", {"product_area_key"}, {"product_area_key"}),
    R9 = Table.NestedJoin(R8, {"priority"}, #"Dim Priority", {"priority"}, "pr", JoinKind.LeftOuter),
    R10 = Table.ExpandTableColumn(R9, "pr", {"priority_key"}, {"priority_key"}),
    R11 = Table.NestedJoin(R10, {"status"}, #"Dim Status", {"status"}, "st", JoinKind.LeftOuter),
    R12 = Table.ExpandTableColumn(R11, "st", {"status_key"}, {"status_key"}),
    R13 = Table.NestedJoin(R12, {"category"}, #"Dim Category", {"category"}, "c", JoinKind.LeftOuter),
    R14 = Table.ExpandTableColumn(R13, "c", {"category_key"}, {"category_key"}),
    R15 = Table.NestedJoin(R14, {"root_cause"}, #"Dim Root Cause", {"root_cause"}, "rc", JoinKind.LeftOuter),
    R16 = Table.ExpandTableColumn(R15, "rc", {"root_cause_key"}, {"root_cause_key"}),
    R17 = Table.NestedJoin(R16, {"owning_team"}, #"Dim Owning Team", {"owning_team"}, "o", JoinKind.LeftOuter),
    R18 = Table.ExpandTableColumn(R17, "o", {"owning_team_key"}, {"owning_team_key"}),
    ResolutionBand = Table.AddColumn(R18, "Resolution Band", each
        if [resolution_hours] = null then "Open / unresolved"
        else if [resolution_hours] < 0 then error "Resolution hours cannot be negative."
        else if [resolution_hours] < 4 then "Under 4h"
        else if [resolution_hours] < 12 then "4 to <12h"
        else if [resolution_hours] < 24 then "12 to <24h"
        else "24h+", type text),
    ResolutionBandSort = Table.AddColumn(ResolutionBand, "Resolution Band Sort", each
        if [#"Resolution Band"] = "Under 4h" then 1
        else if [#"Resolution Band"] = "4 to <12h" then 2
        else if [#"Resolution Band"] = "12 to <24h" then 3
        else if [#"Resolution Band"] = "24h+" then 4
        else 5, Int64.Type),
    SeverityBand = Table.AddColumn(ResolutionBandSort, "Severity Band", each
        if [incident_severity] = null then error "Incident severity cannot be null."
        else if [incident_severity] < 0 or [incident_severity] > 100 then error "Incident severity must be between 0 and 100."
        else if [incident_severity] < 35 then "Low (0-34)"
        else if [incident_severity] < 65 then "Medium (35-64)"
        else if [incident_severity] < 80 then "High (65-79)"
        else "Critical (80-100)", type text),
    Final = Table.AddColumn(SeverityBand, "Severity Band Sort", each
        if [#"Severity Band"] = "Low (0-34)" then 1
        else if [#"Severity Band"] = "Medium (35-64)" then 2
        else if [#"Severity Band"] = "High (65-79)" then 3
        else 4, Int64.Type)
in Final;

shared #"Run Manifest" = let
    Raw = Json.Document(File.Contents(pRunRoot & "\\manifest.json")),
    ExpectedPolicy = if pExpectedSyntheticOnly = true then Raw else error "pExpectedSyntheticOnly must remain true for this portfolio build.",
    ManifestSyntheticOnly = try Logical.From(ExpectedPolicy[synthetic_data_only]) otherwise error "Manifest synthetic_data_only must be a logical value.",
    SyntheticChecked = if ManifestSyntheticOnly = pExpectedSyntheticOnly then ExpectedPolicy else error "Manifest synthetic_data_only does not match pExpectedSyntheticOnly=true.",
    Evidence = [
        run_id = Text.From(SyntheticChecked[v2_run_id]),
        overall_status = Text.From(SyntheticChecked[overall_status]),
        source_sha256 = Text.From(SyntheticChecked[source][sha256]),
        source_row_count = Text.From(SyntheticChecked[source][row_count]),
        synthetic_data_only = Text.From(SyntheticChecked[synthetic_data_only]),
        finished_at_utc = Text.From(SyntheticChecked[finished_at_utc])
    ],
    Output = Table.RenameColumns(Record.ToTable(Evidence), {{"Name", "attribute"}, {"Value", "value"}}),
    Typed = Table.TransformColumnTypes(Output, {{"attribute", type text}, {"value", type text}})
in Typed;

shared #"Data Quality Results" = let
    Raw = Csv.Document(File.Contents(pRunRoot & "\\evidence\\dq_summary.csv"), [Delimiter = ",", Encoding = 65001, QuoteStyle = QuoteStyle.Csv]),
    Promoted = Table.PromoteHeaders(Raw, [PromoteAllScalars = true]),
    Typed = Table.TransformColumnTypes(Promoted, {{"rule_id", type text}, {"severity", type text}, {"status", type text}, {"failure_count", Int64.Type}, {"duration_ms", Int64.Type}})
in Typed;
