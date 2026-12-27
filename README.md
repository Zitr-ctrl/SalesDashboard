# Retail Sales Performance Analysis (Power BI & Business Intelligence)

![Power BI](https://img.shields.io/badge/Power%20BI-Star%20Schema%20%26%20DAX-F2C811?logo=powerbi&logoColor=black)
![Power Query M](https://img.shields.io/badge/ETL-Power%20Query%20(M)-217346)
![Python Validation](https://img.shields.io/badge/Validation-Python%203%20%2B%20Pandas-3776AB?logo=python&logoColor=white)
![License: MIT](https://img.shields.io/badge/License-MIT-0F2942)

## Project Overview

**Retail Sales Performance Analysis** is an end-to-end Business Intelligence portfolio project evaluating four years of U.S. retail operations (`2014–2017`) from the **Sample Superstore** dataset. Beyond visual reporting, this project demonstrates production-grade BI engineering: rigorous data-quality auditing, locale-safe Power Query (`M`) ETL, a normalized **Star Schema** resolving real-world key collisions, a **25-measure DAX library** independently reconciled in Python, a three-page interactive dashboard specification with Drillthrough analysis, and evidence-backed business recommendations.

---

## Business Problem & Analytical Objectives

Between 2014 and 2017, the retailer grew annual revenue by **`+51.50%`** (`$484.0K` → `$733.2K`), yet overall operating profit margin remained constrained at **`12.47%`** (`$286.41K` profit on `$2.30M` sales), with **`18.71%`** of transaction lines generating losses.

### Core Objectives
- Evaluate historical sales evolution (`YoY`, `MoM`, `YTD`) and seasonal demand peaks.
- Measure revenue and profitability across categories, sub-categories, and individual products.
- Isolate loss-making SKUs and high-volume/low-margin traps.
- Diagnose commercial performance across regions, states, cities, customer segments, and top accounts.
- Quantify the empirical relationship between discount tiers and profit margins to recommend actionable margin-recovery levers.

Full scope & question-to-visual traceability: [documentation/business_problem.md](documentation/business_problem.md).

---

## Dataset & Data Dictionary

- **Source:** [Sample Superstore Dataset (Kaggle)](https://www.kaggle.com/datasets/vivek468/superstore-dataset-final)
- **Raw Volume:** `9,994` order line items × `21` columns (`Windows-1252` encoded)
- **Cleaned Analytical Volume:** `9,993` order line items | `5,009` unique orders | `793` customers | `1,894` unique `(Product ID, Product Name)` records | `49` U.S. jurisdictions (`48` contiguous states + DC)
- **Time Span:** `Order Date` (`2014-01-03` – `2017-12-30`), `Ship Date` (`2014-01-07` – `2018-01-05`)

| Table | Role | Rows | Primary Key | Key Columns |
|---|---|---:|---|---|
| `FactSales` | Fact Table (Line-Item Grain) | 9,993 | `Row ID` | `Order ID`, `ProductKey`, `Customer ID`, `GeographyKey`, `Order Date`, `Ship Date`, `Sales`, `Quantity`, `Discount`, `Profit` |
| `DimDate` | Conformed Date Dimension | 1,826 | `Date` | `Date`, `Year`, `Quarter`, `Month`, `Month Number`, `Year Month`, `Year Month Sort` |
| `DimProduct` | Product Dimension | 1,894 | `ProductKey` | `ProductKey`, `Product ID`, `Product Name`, `Category`, `Sub-Category` |
| `DimCustomer` | Customer Dimension | 793 | `Customer ID` | `Customer ID`, `Customer Name`, `Segment` |
| `DimGeography` | Geography Dimension | 632 | `GeographyKey` | `GeographyKey`, `Country`, `Region`, `State`, `City`, `Postal Code` |

Complete column-level dictionary: [documentation/data_dictionary.md](documentation/data_dictionary.md) | Data governance: [data/README.md](data/README.md).

---

## Tech Stack

- **Power BI Desktop:** Semantic data modeling, DAX analytics, interactive reporting & Drillthrough
- **Power Query (M):** Parameterized staging-to-star-schema ETL (`powerbi/power_query/*.m`)
- **DAX:** Dedicated `Measures` table with 25 validated measures (`powerbi/dax/measures.dax`)
- **JSON Theme:** Corporate visual identity (`powerbi/theme/retail_corporate_theme.json`)
- **Python (`pandas`, `numpy`):** Independent ETL verification & KPI reconciliation (`scripts/etl_and_validate.py`)
- **Git & Markdown:** Version control and technical documentation

---

## ETL Process & Data Quality Engineering

Data profiling uncovered six critical quality/modeling hazards that were resolved explicitly in Power Query (`M`) without distorting analytical integrity:

1. **Encoding Recovery (`cp1252`):** Raw CSV fails UTF-8 decoding (`624` non-ASCII characters including `427` non-breaking spaces `\xa0`). Fixed via `Encoding = 1252` + NBSP/whitespace normalization.
2. **Locale-Safe Date Parsing:** Enforced `"en-US"` culture on `M/D/YYYY` dates to prevent month/day inversion on non-U.S. desktops (`0` inverted `Ship Date < Order Date` records).
3. **5-Digit ZIP Code Standardization:** Restored stripped leading zeros on `438` northeastern U.S. rows via `Text.PadStart(..., 5, "0")`.
4. **Fixed Decimal Currency Precision:** Cast `Sales` and `Profit` to `Currency.Type` to eliminate floating-point drift (e.g., `5.68e-14` vs. `$0.00`).
5. **Justified Deduplication:** Removed `1` verified exact duplicate (`Row ID = 3407`, identical across all 20 business attributes; `-0.012%` sales impact) while preserving `7` legitimate multi-line `(Order ID, Product ID)` items with distinct quantities/prices.
6. **Negative Profits & Outliers Retained:** Preserved all `1,870` negative-profit lines (`18.71%`) and legitimate high-ticket B2B transactions for accurate profitability diagnostics.

Detailed ETL log & reconciliation: [documentation/etl_process.md](documentation/etl_process.md).

---

## Dimensional Data Model (Star Schema)

The model enforces strict single-directional `1:*` relationships from four conformed dimensions to `FactSales`, resolving two hidden real-world key collisions detected during profiling:
- **`ProductKey` surrogate key** resolves **`32` `Product ID` collisions** where a single SKU code mapped to two different `Product Name`s.
- **`GeographyKey` surrogate key** resolves **`1` `Postal Code` collision** (`92024` mapped to both `San Diego` and `Encinitas`, CA).
- **`DimDate`** spans `2014-01-01` to `2018-12-31` with an **active** relationship to `Order Date` and an **inactive** relationship to `Ship Date`.

```mermaid
erDiagram
    DimDate ||--o{ FactSales : "Date -> Order Date (Active)"
    DimDate ||..o{ FactSales : "Date -> Ship Date (Inactive)"
    DimProduct ||--o{ FactSales : "ProductKey"
    DimCustomer ||--o{ FactSales : "Customer ID"
    DimGeography ||--o{ FactSales : "GeographyKey"
```

Full schema documentation: [documentation/data_model.md](documentation/data_model.md).

---

## Key KPIs & DAX Measures

All 25 measures live in a dedicated `Measures` table grouped into four display folders (`01. Core KPIs`, `02. Time Intelligence`, `03. Product & Customer Analysis`, `04. Profitability & Risk Diagnostics`) and were independently validated in Python:

| KPI Measure | Validated Value (2014–2017) | Notes |
|---|---:|---|
| `Total Sales` | **$2,296,919.49** | 2017 YoY: `+20.36%` (`$733,215.26`) |
| `Total Profit` | **$286,409.08** | 2017 YoY: `+14.24%` (`$93,439.27`) |
| `Profit Margin` | **12.47%** | `29.51%` on `0%` discount lines |
| `Total Quantity` | **37,871** | Average `3.79` units per line |
| `Total Orders` | **5,009** | `DISTINCTCOUNT(FactSales[Order ID])` |
| `Total Customers` | **793** | `19.5%` (`155`) net unprofitable |
| `Average Order Value` | **$458.56** | Highest in `Home Office` (`$472.36`) |
| `Average Discount` | **15.62%** | `14.04%` sales-weighted discount |

Full DAX formulas & monthly reconciliation tables: [documentation/dax_measures.md](documentation/dax_measures.md) | Raw DAX script: [powerbi/dax/measures.dax](powerbi/dax/measures.dax).

---

## Dashboard Visuals

> *Note: The visuals below are data-driven 16:9 dashboard previews generated directly from the validated Star Schema tables using the exact corporate theme (`powerbi/theme/retail_corporate_theme.json`) and layout specification (`powerbi/dashboard_design_spec.md`). See [powerbi/README.md](powerbi/README.md) to assemble the `.pbix` in Power BI Desktop.*

### 1. Executive Overview
![Executive Overview](screenshots/executive_overview.png)

### 2. Product Performance & Discount Diagnostics
![Product Performance](screenshots/product_performance.png)

### 3. Customer & Regional Analysis
![Customer and Regional Analysis](screenshots/customer_analysis.png)

---

## Key Business Findings

1. **The >20% Discount Profit Cliff (`r = -0.8645`):** Full-price lines (`0%` discount) earn a **`+29.51%`** margin with `0%` loss rate, and `1%–20%` discounts remain profitable (`+11.91%`). Above **`20%`**, `90.2%` of lines (`21%–40%`) and **`100.0%` of lines (`>40%`)** lose money—destroying **`-$135,364.00`** across just `15.78%` of total revenue.
2. **Furniture's Margin Paradox (`2.49%` vs. `13.34%`):** Furniture accounts for `32.29%` of revenue (`$741.7K`) but only `6.45%` of profit (`$18.5K`). At discounts `≤20%`, Furniture achieves a healthy **`+13.34%`** margin (`+$72.9K`); discounts `>20%` wipe out **`-$54.5K`**, led by `Tables` (`-$17.7K`, `-8.56%` margin) and `Bookcases` (`-$3.5K`).
3. **High-Volume SKU Traps & Catalog Drag:** `306` of `1,894` SKUs (`16.2%`) accumulate **`-$77,092.02`** in net losses. Even Top-10 revenue items—such as *Cisco TelePresence System EX90* (`$22.6K` sales / `-$1.8K` profit) and *HON 5400 Task Chairs* (`$21.9K` sales / `$0.00` profit)—fail to generate positive returns.
4. **Severe Geographic Polarization:** `West` (`14.94%` margin) and `East` (`13.49%`) produce `69.81%` of total profit, while `Central` drops to **`7.92%`** due to a `24.0%` average discount. Ten states run at a net loss—led by `Texas` (`-$25.7K`), `Ohio` (`-$17.0K`), `Pennsylvania` (`-$15.6K`), and `Illinois` (`-$12.6K`), all averaging `32.5%–39.0%` discounts.
5. **Account-Level Profitability Risk:** Although Top-10 customer concentration is low (`6.70%`), the **#1 customer by sales** (*Sean Miller*, `$25,043`) generates a **`-$1,981` net loss**, while `Home Office` delivers the strongest segment margin (`14.05%`) and AOV (`$472.36`).
6. **Pronounced Q4 Seasonality:** `Q4` captures **`38.23%`** of annual sales (`$878.1K`), and `September + November + December` represent **`42.90%`** of yearly volume. November hits peak revenue (`$352.5K`) but suffers margin compression (`10.06%`) compared to February (`17.23%`).

Complete evidence & strategic recommendations: [documentation/business_insights.md](documentation/business_insights.md).

---

## Conclusions

The retailer's primary profitability challenge is **not demand generation—it is discount governance**. Enforcing a **20% discount cap** across standard sales, restructuring pricing on **Tables, Bookcases, and high-ticket Machines**, standardizing regional discount policies in **TX, OH, PA, and IL**, and shifting sales KPIs from revenue-only to **margin-weighted targets** can recover tens of thousands of dollars in annual operating profit without sacrificing core growth momentum.

---

## How to Reproduce This Project

1. **Clone the repository:**
   ```bash
   git clone https://github.com/<your-username>/retail-sales-performance.git
   cd retail-sales-performance
   ```
2. **Download the raw dataset:**
   Download `Sample - Superstore.csv` from [Kaggle](https://www.kaggle.com/datasets/vivek468/superstore-dataset-final) and place it in `data/raw/Sample - Superstore.csv`.
3. **Run automated ETL & KPI validation (optional verification):**
   ```bash
   python scripts/etl_and_validate.py
   ```
   Generates the five Star Schema CSVs in `data/processed/` and reconciles every DAX benchmark.
4. **Build the interactive Power BI report:**
   Follow the step-by-step instructions in [powerbi/README.md](powerbi/README.md) using the Power Query scripts (`powerbi/power_query/`), DAX library (`powerbi/dax/measures.dax`), corporate theme (`powerbi/theme/retail_corporate_theme.json`), and layout spec (`powerbi/dashboard_design_spec.md`).

---

## Repository Structure

```text
retail-sales-performance/
├── data/
│   └── README.md
├── powerbi/
│   ├── README.md
│   ├── dashboard_design_spec.md
│   ├── power_query/
│   │   ├── stg_Superstore.m
│   │   ├── DimDate.m
│   │   ├── DimProduct.m
│   │   ├── DimCustomer.m
│   │   ├── DimGeography.m
│   │   └── FactSales.m
│   ├── dax/
│   │   └── measures.dax
│   └── theme/
│       └── retail_corporate_theme.json
├── documentation/
│   ├── business_problem.md
│   ├── data_dictionary.md
│   ├── etl_process.md
│   ├── data_model.md
│   ├── dax_measures.md
│   └── business_insights.md
├── scripts/
│   ├── etl_and_validate.py
│   └── generate_dashboard_previews.py
├── screenshots/
│   ├── README.md
│   ├── executive_overview.png
│   ├── product_performance.png
│   └── customer_analysis.png
├── .gitignore
├── LICENSE
└── README.md
```

## License

This project's code, DAX measures, Power Query scripts, and documentation are released under the [MIT License](LICENSE). Dataset rights remain with the original publisher on Kaggle.
