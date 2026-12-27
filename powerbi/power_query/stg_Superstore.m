// =============================================================================
// Query Name: stg_Superstore
// Load Setting: Disable Load (Staging query only — referenced by Fact & Dims)
// Parameter Required: pDataFilePath (Text) -> Path to "Sample - Superstore.csv"
// =============================================================================
let
    // 1. EXTRACT: Explicit Windows-1252 (cp1252) encoding prevents mojibake on 624 non-ASCII chars
    Source = Csv.Document(
        File.Contents(pDataFilePath),
        [
            Delimiter = ",",
            Columns = 21,
            Encoding = 1252,
            QuoteStyle = QuoteStyle.Csv
        ]
    ),
    PromotedHeaders = Table.PromoteHeaders(Source, [PromoteAllScalars = true]),

    // 2. DATA TYPES (Locale-safe "en-US" for M/D/YYYY dates and "." decimal separator)
    // Postal Code is intentionally kept as Text to preserve leading zeros.
    // Sales and Profit use Currency.Type (Fixed Decimal, 4 decimal places) to avoid floating-point drift.
    TypedColumns = Table.TransformColumnTypes(
        PromotedHeaders,
        {
            {"Row ID", Int64.Type},
            {"Order ID", type text},
            {"Order Date", type date},
            {"Ship Date", type date},
            {"Ship Mode", type text},
            {"Customer ID", type text},
            {"Customer Name", type text},
            {"Segment", type text},
            {"Country", type text},
            {"City", type text},
            {"State", type text},
            {"Postal Code", type text},
            {"Region", type text},
            {"Product ID", type text},
            {"Category", type text},
            {"Sub-Category", type text},
            {"Product Name", type text},
            {"Sales", Currency.Type},
            {"Quantity", Int64.Type},
            {"Discount", type number},
            {"Profit", Currency.Type}
        },
        "en-US"
    ),

    // 3. TEXT NORMALIZATION: Replace non-breaking spaces (U+00A0), collapse whitespace, and trim
    CleanTextFn = (txt as nullable text) as nullable text =>
        if txt = null then null
        else
            let
                NoNbsp = Text.Replace(txt, Character.FromNumber(160), " "),
                Trimmed = Text.Trim(NoNbsp),
                Collapsed = Text.Combine(List.Select(Text.Split(Trimmed, " "), each _ <> ""), " ")
            in
                Collapsed,

    TextColumns = {
        "Order ID", "Ship Mode", "Customer ID", "Customer Name", "Segment",
        "Country", "City", "State", "Postal Code", "Region",
        "Product ID", "Category", "Sub-Category", "Product Name"
    },
    CleanedText = Table.TransformColumns(
        TypedColumns,
        List.Transform(TextColumns, each {_, CleanTextFn, type text})
    ),

    // 4. POSTAL CODE STANDARDIZATION: Pad 4-digit northeastern US ZIP codes with leading zero (438 rows)
    PaddedPostalCode = Table.TransformColumns(
        CleanedText,
        {{"Postal Code", each Text.PadStart(_, 5, "0"), type text}}
    ),

    // 5. DEDUPLICATION: Remove 1 exact duplicate business record excluding Row ID (Row ID 3407)
    // Preserves the 7 legitimate same-(Order ID, Product ID) multi-line items with distinct quantities/sales
    BusinessKeyColumns = List.RemoveItems(Table.ColumnNames(PaddedPostalCode), {"Row ID"}),
    Deduplicated = Table.Distinct(PaddedPostalCode, BusinessKeyColumns),

    // 6. DERIVED OPERATIONAL ATTRIBUTE: Shipping Days (validated >= 0 across all 9,993 rows)
    AddedShippingDays = Table.AddColumn(
        Deduplicated,
        "Shipping Days",
        each Duration.Days([Ship Date] - [Order Date]),
        Int64.Type
    )
in
    AddedShippingDays
