// =============================================================================
// Query Name: DimGeography
// Load Setting: Enable Load
// Surrogate Key: GeographyKey (resolves ZIP 92024 mapping to both San Diego & Encinitas)
// Expected Rows: 632 unique (Country, Region, State, City, Postal Code) locations
// =============================================================================
let
    Source = stg_Superstore,
    SelectedColumns = Table.SelectColumns(
        Source,
        {"Country", "Region", "State", "City", "Postal Code"}
    ),
    DistinctGeo = Table.Distinct(SelectedColumns),
    SortedGeo = Table.Sort(
        DistinctGeo,
        {
            {"Region", Order.Ascending},
            {"State", Order.Ascending},
            {"City", Order.Ascending},
            {"Postal Code", Order.Ascending}
        }
    ),
    AddedSurrogateKey = Table.AddIndexColumn(SortedGeo, "GeographyKey", 1, 1, Int64.Type),
    Reordered = Table.ReorderColumns(
        AddedSurrogateKey,
        {"GeographyKey", "Country", "Region", "State", "City", "Postal Code"}
    )
in
    Reordered
