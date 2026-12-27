# Data Dictionary

## 1. Raw Source Schema (`Sample - Superstore.csv`)

- **File Format:** Comma-Separated Values (CSV), `Windows-1252 (cp1252)` encoding, CRLF line endings
- **Raw Dimensions:** 9,994 rows × 21 columns (0 null values; 1 exact duplicate row excluding `Row ID`)
- **Cleaned Staging Dimensions:** 9,993 rows × 22 columns (after deduplication and adding `Shipping Days`)

| # | Column Name | Source Type | Target Type | Distinct (Clean) | Nulls | Description & Quality Notes |
|---|---|---|---|---:|---:|---|
| 1 | `Row ID` | Integer | `Int64` | 9,993 | 0 | Sequential source line identifier (`1`–`9,994`; `3407` removed as exact duplicate). |
| 2 | `Order ID` | Text | `Text` | 5,009 | 0 | Unique order code (`CA/US-YYYY-XXXXXX`). Multiple lines can share one `Order ID`. |
| 3 | `Order Date` | Text (`M/D/YYYY`) | `Date` | 1,237 | 0 | Order placement date (`2014-01-03` to `2017-12-30`). Parsed using `en-US` locale. |
| 4 | `Ship Date` | Text (`M/D/YYYY`) | `Date` | 1,334 | 0 | Order shipment date (`2014-01-07` to `2018-01-05`). Always `>= Order Date`. |
| 5 | `Ship Mode` | Text | `Text` | 4 | 0 | Delivery tier: `Standard Class`, `Second Class`, `First Class`, `Same Day`. |
| 6 | `Customer ID` | Text | `Text` | 793 | 0 | Unique customer identifier (`AA-10315` format). Strict 1:1 with `Customer Name`. |
| 7 | `Customer Name` | Text | `Text` | 793 | 0 | Full customer name (synthetic benchmark data). |
| 8 | `Segment` | Text | `Text` | 3 | 0 | Market segment: `Consumer`, `Corporate`, `Home Office`. |
| 9 | `Country` | Text | `Text` | 1 | 0 | Country of delivery (`United States` for all records). |
| 10 | `City` | Text | `Text` | 531 | 0 | Destination city (`604` unique `City + State` pairs). |
| 11 | `State` | Text | `Text` | 49 | 0 | U.S. state or `District of Columbia` (`Alaska` and `Hawaii` absent). |
| 12 | `Postal Code` | Numeric string | `Text` (5 chars) | 631 | 0 | U.S. ZIP code. 438 rows had stripped leading zeros; left-padded to 5 digits (`07002`). |
| 13 | `Region` | Text | `Text` | 4 | 0 | Sales territory: `West`, `East`, `Central`, `South`. |
| 14 | `Product ID` | Text | `Text` | 1,862 | 0 | Product SKU code (`CAT-SUB-XXXXXXXX`). **32 IDs map to 2 different `Product Name`s.** |
| 15 | `Category` | Text | `Text` | 3 | 0 | Top-level product category: `Furniture`, `Office Supplies`, `Technology`. |
| 16 | `Sub-Category` | Text | `Text` | 17 | 0 | Second-level product grouping (e.g., `Copiers`, `Tables`, `Binders`, `Chairs`). |
| 17 | `Product Name` | Text | `Text` | 1,850 | 0 | Product description. Cleaned of `225` NBSP (`\xa0`) / extra whitespace occurrences. |
| 18 | `Sales` | Decimal | `Currency` | 5,825 | 0 | Net line-item revenue in USD (`$0.44` to `$22,638.48`). Always `> 0`. |
| 19 | `Quantity` | Integer | `Int64` | 14 | 0 | Units sold on the line item (`1` to `14`). Always `> 0`. |
| 20 | `Discount` | Decimal | `Decimal` (%) | 12 | 0 | Fractional discount applied (`0.00` to `0.80` across 12 discrete tiers). |
| 21 | `Profit` | Decimal | `Currency` | 7,287 | 0 | Line-item profit/loss in USD (`-$6,599.98` to `+$8,399.98`). `1,870` negative rows kept. |

---

## 2. Dimensional Model Tables (Star Schema)

### `FactSales` (9,993 rows)

| Column | Type | Key Role | Format | Description |
|---|---|---|---|---|
| `Row ID` | `Int64` | Degenerate PK | Whole Number | Unique line-item sequence ID |
| `Order ID` | `Text` | Degenerate Dim | Text | Order identifier used for `DISTINCTCOUNT` order KPIs |
| `ProductKey` | `Int64` | FK → `DimProduct` | Hidden | Surrogate key linking to unique `(Product ID, Product Name)` |
| `Product ID` | `Text` | Audit Attribute | Text | Original SKU retained for traceability |
| `Customer ID` | `Text` | FK → `DimCustomer` | Hidden | Links to customer dimension |
| `GeographyKey` | `Int64` | FK → `DimGeography` | Hidden | Surrogate key linking to unique geographic location |
| `Order Date` | `Date` | Active FK → `DimDate` | `YYYY-MM-DD` | Primary analytical date (active relationship) |
| `Ship Date` | `Date` | Inactive FK → `DimDate` | `YYYY-MM-DD` | Shipment date (inactive relationship for `USERELATIONSHIP`) |
| `Ship Mode` | `Text` | Degenerate Dim | Text | Delivery service level |
| `Shipping Days` | `Int64` | Operational Metric | Whole Number | Derived `Ship Date - Order Date` in days (`0`–`7`) |
| `Sales` | `Currency` | Additive Measure | `$#,##0.00` | Line revenue in USD |
| `Quantity` | `Int64` | Additive Measure | `#,##0` | Units sold |
| `Discount` | `Decimal` | Non-Additive Rate | `0.0%` | Line discount rate (`0.00`–`0.80`) |
| `Profit` | `Currency` | Additive Measure | `$#,##0.00` | Line profit or loss in USD |

### `DimDate` (1,826 rows — `2014-01-01` to `2018-12-31`)

| Column | Type | Key Role | Sort By | Description |
|---|---|---|---|---|
| `Date` | `Date` | PK (Date Table) | — | Continuous daily calendar date |
| `Year` | `Int64` | Attribute | — | Calendar year (`2014`–`2018`) |
| `Quarter` | `Text` | Attribute | `Quarter Number` | Quarter label (`Q1`–`Q4`) |
| `Quarter Number` | `Int64` | Sort Helper | — | Numeric quarter (`1`–`4`) |
| `Month` | `Text` | Attribute | `Month Number` | Full English month name (`January`–`December`) |
| `Month Short` | `Text` | Attribute | `Month Number` | 3-letter month abbreviation (`Jan`–`Dec`) |
| `Month Number` | `Int64` | Sort Helper | — | Numeric month (`1`–`12`) |
| `Year Month` | `Text` | Attribute | `Year Month Sort` | Period label (`2014-01` through `2018-12`) |
| `Year Month Sort` | `Int64` | Sort Helper | — | Integer sort key (`YYYYMM`, e.g., `201711`) |

### `DimProduct` (1,894 rows)

| Column | Type | Key Role | Description |
|---|---|---|---|
| `ProductKey` | `Int64` | Surrogate PK | Unique integer key (`1`–`1,894`) |
| `Product ID` | `Text` | Business Key | Original SKU code (`1,862` distinct values) |
| `Product Name` | `Text` | Attribute | Cleaned product title |
| `Category` | `Text` | Hierarchy Level 1 | `Furniture`, `Office Supplies`, `Technology` |
| `Sub-Category` | `Text` | Hierarchy Level 2 | 17 product sub-categories |

### `DimCustomer` (793 rows)

| Column | Type | Key Role | Description |
|---|---|---|---|
| `Customer ID` | `Text` | Natural PK | Unique customer identifier |
| `Customer Name` | `Text` | Attribute | Customer full name |
| `Segment` | `Text` | Attribute | `Consumer`, `Corporate`, `Home Office` |

### `DimGeography` (632 rows)

| Column | Type | Key Role | Data Category (Power BI) | Description |
|---|---|---|---|---|
| `GeographyKey` | `Int64` | Surrogate PK | Uncategorized | Unique integer key (`1`–`632`) |
| `Country` | `Text` | Hierarchy Level 1 | `Country/Region` | `United States` |
| `Region` | `Text` | Hierarchy Level 2 | Uncategorized | `West`, `East`, `Central`, `South` |
| `State` | `Text` | Hierarchy Level 3 | `State or Province` | U.S. state / DC |
| `City` | `Text` | Hierarchy Level 4 | `City` | Destination city |
| `Postal Code` | `Text` | Hierarchy Level 5 | `Postal Code` | Zero-padded 5-digit U.S. ZIP code |
