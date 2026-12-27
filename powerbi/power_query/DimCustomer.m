// =============================================================================
// Query Name: DimCustomer
// Load Setting: Enable Load
// Primary Key: Customer ID (validated 100% unique 1:1 with Customer Name & Segment)
// Expected Rows: 793 unique customers
// =============================================================================
let
    Source = stg_Superstore,
    SelectedColumns = Table.SelectColumns(
        Source,
        {"Customer ID", "Customer Name", "Segment"}
    ),
    DistinctCustomers = Table.Distinct(SelectedColumns, {"Customer ID"}),
    SortedCustomers = Table.Sort(DistinctCustomers, {{"Customer ID", Order.Ascending}})
in
    SortedCustomers
