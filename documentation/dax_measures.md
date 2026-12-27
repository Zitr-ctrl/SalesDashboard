# DAX Measures Documentation & Validation

All measures are stored inside a dedicated **Measures** table (no data columns) and grouped into four display folders for discoverability and maintainability. The complete copy-paste script is available in [measures.dax](../powerbi/dax/measures.dax).

---

## 1. Core KPIs (`01. Core KPIs`)

| Measure | DAX Expression | Format | Validated Full-Period Benchmark (2014–2017) |
|---|---|---|---|
| `Total Sales` | `SUM ( FactSales[Sales] )` | `$#,##0.00` | **$2,296,919.49** |
| `Total Profit` | `SUM ( FactSales[Profit] )` | `$#,##0.00` | **$286,409.08** |
| `Total Quantity` | `SUM ( FactSales[Quantity] )` | `#,##0` | **37,871** |
| `Total Orders` | `DISTINCTCOUNT ( FactSales[Order ID] )` | `#,##0` | **5,009** |
| `Total Customers` | `DISTINCTCOUNT ( FactSales[Customer ID] )` | `#,##0` | **793** |
| `Profit Margin` | `DIVIDE ( [Total Profit], [Total Sales], 0 )` | `0.00%` | **12.47%** |
| `Average Order Value` | `DIVIDE ( [Total Sales], [Total Orders], 0 )` | `$#,##0.00` | **$458.56** |
| `Average Discount` | `AVERAGE ( FactSales[Discount] )` | `0.00%` | **15.62%** |
| `Weighted Average Discount` | `DIVIDE ( SUMX ( FactSales, FactSales[Discount] * FactSales[Sales] ), [Total Sales], 0 )` | `0.00%` | **14.04%** |

> **Why `DISTINCTCOUNT` for `Total Orders`?** `FactSales` operates at the **order line-item** grain (9,993 rows). Using `COUNTROWS` would overcount orders by ~2x; `DISTINCTCOUNT(FactSales[Order ID])` guarantees accurate order counts and AOV at any filter granularity.

---

## 2. Time Intelligence (`02. Time Intelligence`)

All time-intelligence measures rely on `DimDate` being marked as the official Date Table on `DimDate[Date]`.

| Measure | Purpose & Key Pattern | Format |
|---|---|---|
| `Sales LY` | `CALCULATE ( [Total Sales], SAMEPERIODLASTYEAR ( DimDate[Date] ) )` | `$#,##0` |
| `Sales YoY %` | Uses `VAR` caching + `DIVIDE` with `NOT ISBLANK` guard so 2014 displays blank instead of `Infinity` or `+100%`. | `+0.0%;-0.0%;0.0%` |
| `Sales YTD` | `TOTALYTD ( [Total Sales], DimDate[Date] )` wrapped in `IF ( NOT ISBLANK ( [Total Sales] ), ... )` so empty 2018 dates do not flat-line. | `$#,##0` |
| `Previous Month Sales` | `CALCULATE ( [Total Sales], PREVIOUSMONTH ( DimDate[Date] ) )` | `$#,##0` |
| `Monthly Sales Growth` | Month-over-month growth % using `VAR` + `DIVIDE` against `[Previous Month Sales]`. | `+0.0%;-0.0%;0.0%` |
| `Profit LY` / `Profit YoY %` | Same-period-last-year profit comparison using `ABS(PriorYearProfit)` in denominator for sign-safe percentage change. | `$#,##0` / `+0.0%` |

### Independent Time-Intelligence Validation Benchmarks (Verified in Python)

#### Annual YoY Reconciliation
| Year | `Total Sales` | `Sales LY` | `Sales YoY %` | `Total Profit` | `Profit Margin` |
|---|---:|---:|---:|---:|---:|
| 2014 | $483,966.13 | *(blank)* | *(blank)* | $49,556.03 | 10.24% |
| 2015 | $470,532.51 | $483,966.13 | -2.78% | $61,618.60 | 13.10% |
| 2016 | $609,205.60 | $470,532.51 | +29.47% | $81,795.17 | 13.43% |
| 2017 | $733,215.26 | $609,205.60 | +20.36% | $93,439.27 | 12.74% |

#### Monthly Reconciliation Sample (2017)
| `Year Month` | `Total Sales` | `Previous Month Sales` | `Monthly Sales Growth` | `Sales YTD` |
|---|---:|---:|---:|---:|
| 2017-01 | $43,971.37 | $96,999.04 *(2016-12)* | -54.67% | $43,971.37 |
| 2017-02 | $20,301.13 | $43,971.37 | -53.83% | $64,272.51 |
| 2017-03 | $58,872.35 | $20,301.13 | +190.00% | $123,144.86 |
| 2017-09 | $87,866.65 | $63,120.89 | +39.20% | $453,161.19 |
| 2017-11 | $118,447.82 | $77,776.92 | +52.29% | $649,385.94 |
| 2017-12 | $83,829.32 | $118,447.82 | -29.23% | $733,215.26 |

---

## 3. Product, Customer & Diagnostic Measures (`03` & `04`)

| Measure | DAX Pattern | Business Purpose |
|---|---|---|
| `Product Ranking` | `RANKX ( ALLSELECTED ( DimProduct[ProductKey], DimProduct[Product Name] ), [Total Sales], , DESC, Dense )` | Dynamic ranking respecting slicers; guarded by `HASONEVALUE` so total rows remain blank. |
| `Customer Ranking` | `RANKX ( ALLSELECTED ( DimCustomer[Customer ID], DimCustomer[Customer Name] ), [Total Sales], , DESC, Dense )` | Dynamic customer rank for Top 10 tables and Drillthrough pages. |
| `Sales by Category` | `CALCULATE ( [Total Sales], KEEPFILTERS ( VALUES ( DimProduct[Category] ) ) )` | Explicit category-scoped revenue measure (`Technology: $836,154.03`, `Furniture: $741,718.42`, `Office Supplies: $719,047.03`). |
| `Profit by Category` | `CALCULATE ( [Total Profit], KEEPFILTERS ( VALUES ( DimProduct[Category] ) ) )` | Explicit category-scoped profit (`Technology: $145,454.95`, `Office Supplies: $122,490.80`, `Furniture: $18,463.33`). |
| `Sales by Segment` | `CALCULATE ( [Total Sales], KEEPFILTERS ( VALUES ( DimCustomer[Segment] ) ) )` | Segment revenue (`Consumer: $1,161,401.34`, `Corporate: $706,146.37`, `Home Office: $429,371.78`). |
| `Category Sales Share %` / `Segment Sales Share %` | `DIVIDE` over `ALLSELECTED` parent | Shows exact mix % dynamically inside slicers. |
| `Loss-Making Lines` / `Loss-Making Lines %` | `CALCULATE ( COUNTROWS ( FactSales ), FactSales[Profit] < 0 )` | Tracks operational loss frequency (`1,870` lines / `18.71%`). |
| `Total Loss Amount` | `CALCULATE ( [Total Profit], FactSales[Profit] < 0 )` | Quantifies gross dollar leakage on unprofitable lines (`-$156,119.23` across all negative lines). |
| `High Discount Sales (>20%)` / `High Discount Profit (>20%)` | `CALCULATE ( ..., FactSales[Discount] > 0.20 )` | Isolates the exact discount threshold (`$362,488.78` sales / `-$135,364.00` net loss). |
| `Profitability Status Color` | `SWITCH ( TRUE(), ... )` | Drives consistent conditional formatting across tables and bar charts (Crimson `< 0%`, Amber `0–10%`, Emerald `>= 10%`). |

---

## 4. DAX Best Practices Applied

1. **Zero Calculated Columns for Ratios:** `Profit Margin`, `Average Order Value`, and `YoY %` are implemented strictly as measures so they aggregate accurately at every hierarchy level.
2. **Safe Division:** Every ratio uses `DIVIDE()` rather than `/` to prevent division-by-zero errors.
3. **Variable Caching (`VAR`):** Growth measures compute base measures once per evaluation context, improving VertiPaq speed and readability.
4. **Clean Total Rows:** Ranking measures check `HASONEVALUE()` so grand total rows never show a misleading `#1` rank.
5. **Independent Verification:** Every measure benchmark was cross-checked via `scripts/etl_and_validate.py` with `$0.00` discrepancy.
