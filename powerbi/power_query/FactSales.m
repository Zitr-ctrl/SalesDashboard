// =============================================================================
// Query Name: FactSales
// Load Setting: Enable Load
// Grain: One row per order line item (9,993 rows across 5,009 unique orders)
// Note: Negative Profit rows (1,870 rows) are intentionally retained for profitability analysis.
// =============================================================================
let
    Source = stg_Superstore,

    // Join ProductKey from DimProduct on composite natural key (Product ID, Product Name)
    MergedProduct = Table.NestedJoin(
        Source,
        {"Product ID", "Product Name"},
        DimProduct,
        {"Product ID", "Product Name"},
        "DimProduct",
        JoinKind.LeftOuter
    ),
    ExpandedProduct = Table.ExpandTableColumn(MergedProduct, "DimProduct", {"ProductKey"}, {"ProductKey"}),

    // Join GeographyKey from DimGeography on composite geographic key
    MergedGeo = Table.NestedJoin(
        ExpandedProduct,
        {"Country", "Region", "State", "City", "Postal Code"},
        DimGeography,
        {"Country", "Region", "State", "City", "Postal Code"},
        "DimGeography",
        JoinKind.LeftOuter
    ),
    ExpandedGeo = Table.ExpandTableColumn(MergedGeo, "DimGeography", {"GeographyKey"}, {"GeographyKey"}),

    // Select only fact keys, degenerate order dimensions, dates, and numeric measures
    FinalFact = Table.SelectColumns(
        ExpandedGeo,
        {
            "Row ID",
            "Order ID",
            "ProductKey",
            "Product ID",
            "Customer ID",
            "GeographyKey",
            "Order Date",
            "Ship Date",
            "Ship Mode",
            "Shipping Days",
            "Sales",
            "Quantity",
            "Discount",
            "Profit"
        }
    )
in
    FinalFact
