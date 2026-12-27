# ETL Process & Data Quality Documentation

## 1. Architecture Overview

The ETL pipeline uses a **Staging-to-Star-Schema** pattern implemented natively in **Power Query (M)** (stored in `powerbi/power_query/`) and mirrored identically in Python (`scripts/etl_and_validate.py`) for automated verification.

1. **`stg_Superstore` (Staging Query — Load Disabled):** Extracts the raw CSV, enforces encoding/types/locale, cleans text, standardizes ZIP codes, removes verified duplicates, and calculates `Shipping Days`.
2. **Dimension Queries (`DimDate`, `DimProduct`, `DimCustomer`, `DimGeography`):** Reference `stg_Superstore` to build deduplicated dimension tables with clean primary/surrogate keys.
3. **Fact Query (`FactSales`):** References `stg_Superstore` and performs Left Outer Joins against `DimProduct` and `DimGeography` to replace descriptive text attributes with lightweight integer surrogate keys.

---

## 2. Data Quality Audit & Transformation Rules

Every quality issue discovered during Phase 1 profiling was addressed with an explicit, justified rule:

| # | Issue Detected in Raw Data | Evidence | Transformation Rule Applied | Justification |
|---|---|---|---|---|
| 1 | **Non-UTF-8 Encoding** | UTF-8 decoding failed at byte `0xA0` (pos 2944); 624 non-ASCII chars (`cp1252`). | Set `Encoding = 1252` explicitly in `Csv.Document`. | Prevents mojibake in product names (`”`, `ö`, `ä`, `é`, `¾`). |
| 2 | **Locale-dependent Dates** | `Order Date` and `Ship Date` use U.S. `M/D/YYYY` format (`11/8/2016`). | Apply `Table.TransformColumnTypes(..., "en-US")`. | Prevents date-parsing errors or month/day inversion on Spanish/European Power BI desktops. |
| 3 | **Hidden Whitespace & NBSP** | 427 non-breaking spaces (`U+00A0`) and 16 leading/trailing spaces in `Product Name`. | Replace `Character.FromNumber(160)` with `" "`, collapse spaces, and `Text.Trim` all text fields. | Ensures clean grouping, search, and exact join matching. |
| 4 | **Truncated Postal Codes** | 438 rows (51 ZIPs in NJ, MA, CT, etc.) had 4 digits (e.g., `7002`). | Import `Postal Code` as `Text` and apply `Text.PadStart(_, 5, "0")`. | Restores valid 5-digit U.S. ZIP codes for accurate Power BI map geocoding. |
| 5 | **Floating-point Residual Drift** | *HON 5400 Series Task Chairs* summed to `5.68e-14` instead of `$0.00`. | Cast `Sales` and `Profit` to `Currency.Type` (Fixed Decimal, 4 decimal places). | Eliminates binary float artifacts in `< 0` and `= 0` profitability filters. |
| 6 | **1 Exact Duplicate Row** | `Row ID = 3406` and `3407` share identical `Order ID` (`US-2014-150119`), `Product ID`, `Sales` (`$281.372`), `Qty` (`2`), `Discount` (`0.3`), `Profit` (`-$12.0588`). | Deduplicate on all columns except `Row ID` (`Table.Distinct`). | Removes true duplicate ingestion (`-$281.37` Sales, `+$12.06` Profit; `<0.012%` impact) while **preserving** the 7 legitimate multi-line `(Order ID, Product ID)` pairs with distinct quantities/prices. |
| 7 | **Negative Profits** | 1,870 cleaned rows (`18.71%`) have `Profit < 0`. | **Retained 100% untouched.** | Essential to answer business questions #7 (loss-making products) and #11 (discount impact). |
| 8 | **Extreme Outliers** | High-ticket B2B transactions (e.g., `$22,638.48` videoconferencing unit, `-$6,599.98` loss). | **Retained 100% untouched.** | Verified legitimate commercial transactions; removing them would distort revenue and loss analysis. |
| 9 | **Nulls & Invalid Dates** | Audited all 21 columns and `Ship Date >= Order Date`. | Verified `0` nulls, `0` negative sales/qty, `0` inverted ship dates. | Passed automated quality gates without imputation. |

---

## 3. Reconciliation: Raw vs. Cleaned Dataset

| Metric | Raw Source (9,994 rows) | Cleaned Star Schema (9,993 rows) | Variance | Root Cause |
|---|---:|---:|---:|---|
| Row Count | 9,994 | 9,993 | -1 | Exact duplicate `Row ID = 3407` removed |
| Total Sales | $2,297,200.86 | $2,296,919.49 | -$281.37 (-0.012%) | `US-2014-150119` duplicate line |
| Total Profit | $286,397.02 | $286,409.08 | +$12.06 (+0.004%) | Duplicate line had `-$12.06` profit |
| Profit Margin | 12.47% | 12.47% | 0.00 pp | Unchanged |
| Total Quantity | 37,873 | 37,871 | -2 | Duplicate line had `Quantity = 2` |
| Unique Orders | 5,009 | 5,009 | 0 | Same `Order ID` had other lines |
| Unique Customers | 793 | 793 | 0 | Unchanged |

---

## 4. Power Query (M) Implementation Files

All production M scripts are version-controlled under `powerbi/power_query/`:
- `stg_Superstore.m` — Parameterized extraction and cleaning (`Load Disabled`)
- `DimDate.m` — Calendar dimension (`2014-01-01` to `2018-12-31`)
- `DimProduct.m` — Product dimension with `ProductKey`
- `DimCustomer.m` — Customer dimension on `Customer ID`
- `DimGeography.m` — Geography dimension with `GeographyKey`
- `FactSales.m` — Fact table with integer surrogate keys and numeric measures

## 5. Validation Gates Executed

Every pipeline run automatically asserts:
- `0` null values across all fact and dimension columns.
- `100%` of `Postal Code` values match 5 numeric characters (`^\d{5}$`).
- `0` remaining `\xa0` or leading/trailing whitespace characters.
- `100%` of `FactSales` foreign keys match their parent dimension keys (`0` orphans).
- `0.00` USD financial drift between cleaned staging table and Star Schema `FactSales`.
