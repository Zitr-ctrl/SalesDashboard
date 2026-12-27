// =============================================================================
// Query Name: DimProduct
// Load Setting: Enable Load
// Surrogate Key: ProductKey (resolves 32 Product ID -> multiple Product Name collisions)
// Expected Rows: 1,894 unique (Product ID, Product Name) combinations
// =============================================================================
let
    Source = stg_Superstore,
    SelectedColumns = Table.SelectColumns(
        Source,
        {"Product ID", "Product Name", "Category", "Sub-Category"}
    ),
    DistinctProducts = Table.Distinct(SelectedColumns),
    SortedProducts = Table.Sort(
        DistinctProducts,
        {{"Product ID", Order.Ascending}, {"Product Name", Order.Ascending}}
    ),
    AddedSurrogateKey = Table.AddIndexColumn(SortedProducts, "ProductKey", 1, 1, Int64.Type),
    Reordered = Table.ReorderColumns(
        AddedSurrogateKey,
        {"ProductKey", "Product ID", "Product Name", "Category", "Sub-Category"}
    )
in
    Reordered
