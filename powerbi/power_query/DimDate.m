// =============================================================================
// Query Name: DimDate
// Load Setting: Enable Load | Mark as Date Table on [Date]
// Coverage: Full calendar years covering both Order Date (2014-2017) & Ship Date (2014-2018)
// =============================================================================
let
    MinOrderYear = Date.Year(List.Min(stg_Superstore[Order Date])),
    MaxShipYear  = Date.Year(List.Max(stg_Superstore[Ship Date])),
    StartDate    = #date(MinOrderYear, 1, 1),
    EndDate      = #date(MaxShipYear, 12, 31),
    DayCount     = Duration.Days(EndDate - StartDate) + 1,

    DateList     = List.Dates(StartDate, DayCount, #duration(1, 0, 0, 0)),
    DateTable    = Table.FromList(DateList, Splitter.SplitByNothing(), {"Date"}, null, ExtraValues.Error),
    TypedDate    = Table.TransformColumnTypes(DateTable, {{"Date", type date}}),

    AddYear          = Table.AddColumn(TypedDate, "Year", each Date.Year([Date]), Int64.Type),
    AddQuarterNum    = Table.AddColumn(AddYear, "Quarter Number", each Date.QuarterOfYear([Date]), Int64.Type),
    AddQuarter       = Table.AddColumn(AddQuarterNum, "Quarter", each "Q" & Number.ToText([Quarter Number]), type text),
    AddMonthNum      = Table.AddColumn(AddQuarter, "Month Number", each Date.Month([Date]), Int64.Type),
    AddMonth         = Table.AddColumn(AddMonthNum, "Month", each Date.MonthName([Date], "en-US"), type text),
    AddMonthShort    = Table.AddColumn(AddMonth, "Month Short", each Text.Start([Month], 3), type text),
    AddYearMonth     = Table.AddColumn(AddMonthShort, "Year Month", each Date.ToText([Date], "yyyy-MM"), type text),
    AddYearMonthSort = Table.AddColumn(AddYearMonth, "Year Month Sort", each [Year] * 100 + [Month Number], Int64.Type),

    Reordered = Table.ReorderColumns(
        AddYearMonthSort,
        {"Date", "Year", "Quarter", "Quarter Number", "Month", "Month Short", "Month Number", "Year Month", "Year Month Sort"}
    )
in
    Reordered
