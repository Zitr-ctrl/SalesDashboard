# Dimensional Data Model (Star Schema)

## 1. Architecture Overview

The Power BI semantic model implements a clean **Star Schema** centered on `FactSales`, surrounded by four conformed dimension tables (`DimDate`, `DimProduct`, `DimCustomer`, `DimGeography`) and one dedicated measure container table (`Measures`).

```mermaid
erDiagram
    DimDate ||--o{ FactSales : "Date (1) -> Order Date (*)[Active]"
    DimDate ||..o{ FactSales : "Date (1) -> Ship Date (*)[Inactive]"
    DimProduct ||--o{ FactSales : "ProductKey (1) -> ProductKey (*)"
    DimCustomer ||--o{ FactSales : "Customer ID (1) -> Customer ID (*)"
    DimGeography ||--o{ FactSales : "GeographyKey (1) -> GeographyKey (*)"

    FactSales {
        int Row_ID PK
        string Order_ID
        int ProductKey FK
        string Product_ID
        string Customer_ID FK
        int GeographyKey FK
        date Order_Date FK
        date Ship_Date FK
        string Ship_Mode
        int Shipping_Days
        currency Sales
        int Quantity
        decimal Discount
        currency Profit
    }

    DimDate {
        date Date PK
        int Year
        string Quarter
        int Quarter_Number
        string Month
        string Month_Short
        int Month_Number
        string Year_Month
        int Year_Month_Sort
    }

    DimProduct {
        int ProductKey PK
        string Product_ID
        string Product_Name
        string Category
        string Sub_Category
    }

    DimCustomer {
        string Customer_ID PK
        string Customer_Name
        string Segment
    }

    DimGeography {
        int GeographyKey PK
        string Country
        string Region
        string State
        string City
        string Postal_Code
    }
```

---

## 2. Relationship Specification

| From Table (Many-side) | Column | To Table (One-side) | Column | Cardinality | Cross-Filter Direction | Active | Purpose |
|---|---|---|---|---|---|---|---|
| `FactSales` | `Order Date` | `DimDate` | `Date` | Many-to-One (`*:1`) | Single (`DimDate → FactSales`) | **Yes** | Primary commercial reporting & Time Intelligence |
| `FactSales` | `Ship Date` | `DimDate` | `Date` | Many-to-One (`*:1`) | Single (`DimDate → FactSales`) | No | Role-playing shipping analysis via `USERELATIONSHIP` |
| `FactSales` | `ProductKey` | `DimProduct` | `ProductKey` | Many-to-One (`*:1`) | Single (`DimProduct → FactSales`) | **Yes** | Category, Sub-Category & Product performance |
| `FactSales` | `Customer ID` | `DimCustomer` | `Customer ID` | Many-to-One (`*:1`) | Single (`DimCustomer → FactSales`) | **Yes** | Segment & customer-level analysis |
| `FactSales` | `GeographyKey` | `DimGeography` | `GeographyKey` | Many-to-One (`*:1`) | Single (`DimGeography → FactSales`) | **Yes** | Region, State, City & ZIP geographic mapping |

---

## 3. Critical Modeling Decisions & Rationale

### A. Why Surrogate Key `ProductKey` Instead of `Product ID`?
During Phase 1 functional dependency testing, **32 `Product ID` values were found to map to two completely different `Product Name`s** (for example, `FUR-FU-10004848` maps to both *"Howard Miller 13-3/4" Diameter Brushed Chrome Round Wall Clock"* and *"DAX Solid Wood Frames"*).
- **Risk if using `Product ID` directly:** Power BI would either fail to create a `1:*` relationship or force deduplication by `Product ID`, silently corrupting product names and merging unrelated SKUs in Top 10 / Loss-Making Product visuals.
- **Solution:** `DimProduct` generates an integer surrogate key `ProductKey` over unique `(Product ID, Product Name)` combinations (`1,894` rows), preserving `Product ID` as an analytical attribute while enforcing strict `1:*` integrity.

### B. Why Surrogate Key `GeographyKey` Instead of `Postal Code`?
Functional dependency testing revealed that ZIP code **`92024` (California)** appears under both **`San Diego`** and **`Encinitas`**.
- **Solution:** `DimGeography` uses an integer surrogate key `GeographyKey` over unique `(Country, Region, State, City, Postal Code)` tuples (`632` rows), preventing many-to-many ambiguity while retaining clean geographic hierarchies.

### C. Why `DimDate` Spans `2014-01-01` to `2018-12-31`?
- `Order Date` spans `2014-01-03` to `2017-12-30`, whereas `Ship Date` extends to `2018-01-05`.
- Power BI Time Intelligence functions (`SAMEPERIODLASTYEAR`, `TOTALYTD`, `PREVIOUSMONTH`) require **contiguous full calendar years with zero gaps**. Extending `DimDate` through `2018-12-31` guarantees full referential coverage for both the active (`Order Date`) and inactive (`Ship Date`) relationships.
- **Power BI Setting:** Mark `DimDate` as the official **Date Table** on `DimDate[Date]`, disable *Auto Date/Time* in File → Options → Current File → Data Load, and configure:
  - `DimDate[Month]` → **Sort by Column** → `DimDate[Month Number]`
  - `DimDate[Month Short]` → **Sort by Column** → `DimDate[Month Number]`
  - `DimDate[Quarter]` → **Sort by Column** → `DimDate[Quarter Number]`
  - `DimDate[Year Month]` → **Sort by Column** → `DimDate[Year Month Sort]`

### D. Single-Directional Filtering & Ambiguity Validation
- All relationships use **Single** cross-filter direction (Dimensions → Fact). Bidirectional filters are intentionally avoided to eliminate ambiguous filter paths and maximize VertiPaq query performance.
- All foreign keys on `FactSales` (`ProductKey`, `Customer ID`, `GeographyKey`, `Order Date`, `Ship Date`) and technical sort keys (`Row ID`, `Quarter Number`, `Month Number`, `Year Month Sort`) are **hidden from Report View** so report authors and end users filter exclusively through clean dimension attributes.
- **Hierarchies configured in Model View:**
  - `Product Hierarchy` (`DimProduct`): `Category` → `Sub-Category` → `Product Name`
  - `Geography Hierarchy` (`DimGeography`): `Country` → `Region` → `State` → `City` → `Postal Code`
  - `Calendar Hierarchy` (`DimDate`): `Year` → `Quarter` → `Month` → `Date`

---

## 4. Model Validation Summary

| Table | Rows | Primary Key | Uniqueness Check | Orphan FKs in `FactSales` |
|---|---:|---|---|---:|
| `FactSales` | 9,993 | `Row ID` | PASS (9,993 unique) | — |
| `DimDate` | 1,826 | `Date` | PASS (1,826 unique, contiguous) | 0 (`Order Date` & `Ship Date`) |
| `DimProduct` | 1,894 | `ProductKey` | PASS (1,894 unique) | 0 |
| `DimCustomer` | 793 | `Customer ID` | PASS (793 unique) | 0 |
| `DimGeography` | 632 | `GeographyKey` | PASS (632 unique) | 0 |
