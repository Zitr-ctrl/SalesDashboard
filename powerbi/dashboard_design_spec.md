# Power BI Dashboard Design Specification

## 1. Visual Identity & Canvas Standards

- **Canvas Dimensions:** `1280 × 720 px` (16:9 widescreen standard)
- **Theme File:** `powerbi/theme/retail_corporate_theme.json`
- **Background Canvas:** Soft Cool Gray (`#F1F5F9`) with crisp white visual cards (`#FFFFFF`, `8px` corner radius, `#E2E8F0` 1px border)
- **Color Palette (Semantic & Accessible):**
  - Primary Brand Navy: `#0F2942` (Headers, primary bars, main KPI callouts)
  - Secondary Steel Blue: `#1F5A8A` (Secondary series, regional comparisons)
  - Accent Teal: `#0D9488` (Positive growth / highlights)
  - Profitable Green: `#1E8449` (`Profit Margin >= 10%`)
  - Caution Amber: `#D97706` (`0% <= Profit Margin < 10%`)
  - Loss Crimson: `#C0392B` (`Profit < 0` / loss alerts)
- **Typography:** `Segoe UI` / `Segoe UI Semibold` across all visuals; consistent numeric formats (`$#,##0.00` or `$#,##0K/$M`, `0.0%`, `#,##0`).
- **Navigation Bar:** Top header (`64px` height, `#0F2942`) with report title, subtitle (`2014–2017 U.S. Retail Operations`), and 3 page-navigation buttons (**Executive Overview** | **Product Performance** | **Customer & Regional Analysis**).

---

## 2. Page 1 — Executive Overview

**Goal:** Provide C-level visibility into overall revenue, profitability, growth trajectory, regional strength, category mix, and customer segment share.

### Slicers Bar (Top Strip — Synchronized Across Pages Where Appropriate)
| Slicer | Source Column | Style |
|---|---|---|
| Year | `DimDate[Year]` (filtered `2014–2017`) | Tile / Dropdown |
| Region | `DimGeography[Region]` | Dropdown (Multi-select + Select All) |
| Category | `DimProduct[Category]` | Dropdown |
| Segment | `DimCustomer[Segment]` | Dropdown |

### KPI Row (5 Executive Cards — Equal Width)
1. **Total Sales:** `[Total Sales]` (`$2.30M`) + subtitle `[Sales YoY %]` (`+20.4%` in 2017)
2. **Total Profit:** `[Total Profit]` (`$286.4K`) + subtitle `[Profit YoY %]` (`+14.2%` in 2017)
3. **Profit Margin:** `[Profit Margin]` (`12.47%`) + conditional color via `[Profitability Status Color]`
4. **Total Orders:** `[Total Orders]` (`5,009`) + subtitle `[Average Order Value]` (`$458.56 AOV`)
5. **Total Customers:** `[Total Customers]` (`793`) + subtitle `[Average Discount]` (`15.6% Avg Disc`)

### Main Visual Grid (2 Rows × 2 Columns)
| Position | Visual Type | Business Question | Axis / Legend / Values | Key Formatting |
|---|---|---|---|---|
| Row 1 Left (65% width) | **Line & Clustered Column / Area Line Chart** — *Monthly Sales Evolution & Seasonality* | Q4, Q12 | X: `DimDate[Year Month]` (sorted by `Year Month Sort`); Y: `[Total Sales]`; Secondary/Tooltip: `[Sales LY]`, `[Monthly Sales Growth]`, `[Total Profit]` | Smooth line `#0F2942`, markers on Q4 peaks (Sep/Nov/Dec), average reference line. |
| Row 1 Right (35% width) | **Clustered Bar Chart** — *Sales & Margin by Region* | Q8 | Y: `DimGeography[Region]`; X: `[Total Sales]`; Data label / Tooltip: `[Total Profit]`, `[Profit Margin]`, `[Average Discount]` | Bars sorted descending (`West`, `East`, `Central`, `South`); highlight `Central` low margin (`7.9%`). |
| Row 2 Left (55% width) | **Clustered Bar Chart** — *Sales & Profit by Category* | Q5 | Y: `DimProduct[Category]`; X: `[Total Sales]` (`#0F2942`) & `[Total Profit]` (`#0D9488`) | Clearly contrasts `Furniture` (`$741.7K` sales vs only `$18.5K` profit) against `Technology` and `Office Supplies`. |
| Row 2 Right (45% width) | **Donut Chart** — *Sales Distribution by Segment* | Q9 | Legend: `DimCustomer[Segment]`; Values: `[Sales by Segment]`; Tooltip: `[Profit Margin]`, `[Average Order Value]` | Palette `#0F2942` (Consumer 50.6%), `#1F5A8A` (Corporate 30.7%), `#0D9488` (Home Office 18.7%). |

---

## 3. Page 2 — Product Performance

**Goal:** Diagnose product-level revenue vs. profitability, spotlight loss-making SKUs, and quantify the discount-to-margin inflection point.

### Slicers
- `DimDate[Year]`, `DimProduct[Category]`, `DimProduct[Sub-Category]`, `DimGeography[Region]`

### Visual Grid
| Position | Visual Type | Business Question | Fields & Filters | Design Purpose |
|---|---|---|---|---|
| Top Left | **Horizontal Bar Chart** — *Top 10 Products by Sales* | Q5, Q6 | Y: `DimProduct[Product Name]` (Top N = 10 by `[Total Sales]`); X: `[Total Sales]`; Color: `[Profitability Status Color]` | Instantly exposes high-sales / negative-profit products (e.g., *Cisco TelePresence EX90* in Crimson, *HON 5400 Chairs* in Amber). |
| Top Center | **Horizontal Bar Chart** — *Top 10 Products by Profit* | Q6 | Y: `DimProduct[Product Name]` (Top N = 10 by `[Total Profit]`); X: `[Total Profit]` (`#1E8449`) | Highlights core profit engines led by *Canon imageCLASS 2200 Copier* (`$25.2K`). |
| Top Right | **Horizontal Bar / Table** — *Top 10 Loss-Making Products* | Q7 | Y: `DimProduct[Product Name]` (Bottom N = 10 by `[Total Profit]`, filter `[Total Profit] < 0`); Values: `[Total Profit]`, `[Total Sales]`, `[Average Discount]`, `[Profit Margin]` | Quantifies top profit drains led by *Cubify CubeX 3D Printer Double Head* (`-$8,880`). |
| Bottom Left | **Matrix / Stacked Bar** — *Sales & Profitability by Category & Sub-Category* | Q5, Q7 | Rows: `Product Hierarchy` (`Category` → `Sub-Category`); Values: `[Total Sales]`, `[Total Profit]`, `[Profit Margin]`, `[Average Discount]` | Conditional background/font highlights `Tables` (`-8.6%`), `Bookcases` (`-3.0%`), `Supplies` (`-2.5%`). |
| Bottom Right | **Scatter Chart** — *Discount vs. Sales & Profit Analysis* | Q11 | Details: `DimProduct[Sub-Category]` (or `Product Name`); X: `[Average Discount]`; Y: `[Profit Margin]` (or `[Total Profit]`); Size: `[Total Sales]`; Legend: `DimProduct[Category]` | Vertical reference line at **20% Discount** + horizontal reference line at **0% Margin** visually proving the `>20%` loss cliff. |

---

## 4. Page 3 — Customer & Regional Analysis

**Goal:** Analyze geographic revenue/profit concentration, customer segment behavior, top customer accounts, and enable granular Drillthrough inspection.

### Slicers
- `DimDate[Year]`, `DimCustomer[Segment]`, `DimGeography[Region]`

### Visual Grid
| Position | Visual Type | Business Question | Fields & Config | Design Purpose |
|---|---|---|---|---|
| Top Left | **Filled Map / Bubble Map (U.S.)** — *Geographic Sales & Profitability* | Q8 | Location: `DimGeography[State]` (Data Category: `State or Province`); Bubble Size: `[Total Sales]`; Color Saturation: `[Profit Margin]` (`#C0392B` → `#E2E8F0` → `#1E8449`) | Shows strong coastal profit hubs (CA, NY, WA) vs. crimson loss hubs (TX, OH, PA, IL). |
| Top Center | **Clustered Column Chart** — *Profit by Region* | Q8 | X: `DimGeography[Region]`; Y: `[Total Profit]`; Tooltip: `[Total Sales]`, `[Profit Margin]`, `[Average Discount]` | Highlights `West` (`$108.4K`) & `East` (`$91.5K`) outperforming `South` (`$46.7K`) & `Central` (`$39.7K`). |
| Top Right | **Clustered Bar / Combo Chart** — *Sales & Orders by Segment* | Q9 | Y: `DimCustomer[Segment]`; Values: `[Sales by Segment]`, `[Total Orders]`, `[Profit Margin]` | Compares volume (`Consumer`) vs. efficiency (`Home Office` highest AOV & margin). |
| Bottom Left | **Interactive Table** — *Top 10 Customers by Sales (with Profit Alert)* | Q10 | Rows: `DimCustomer[Customer Name]`, `DimCustomer[Segment]`; Filter: Top 10 by `[Total Sales]`; Columns: `[Customer Ranking]`, `[Total Orders]`, `[Total Sales]`, `[Total Profit]`, `[Profit Margin]`, `[Average Discount]` | Immediately flags #1 revenue customer `Sean Miller` (`$25,043` sales / `-$1,981` loss). **Right-click → Drillthrough → Customer Detail.** |
| Bottom Right | **Matrix (Drill-down)** — *Sales & Profit by State and City* | Q8 | Rows: `DimGeography[State]` → `DimGeography[City]`; Values: `[Total Sales]`, `[Total Profit]`, `[Profit Margin]`, `[Average Discount]` | Exposes profitable cities (`NYC`, `Seattle`, `LA`) vs. heavy loss cities (`Philadelphia`, `Houston`, `Chicago`). **Right-click → Drillthrough → Region/State Detail.** |

---

## 5. Drillthrough Pages (Hidden Detail Pages)

### A. `Customer Detail` (Drillthrough Field: `DimCustomer[Customer Name]`)
- **Back Button** (top-left) + Dynamic Header Title (`"Customer Profile: " & SELECTEDVALUE(DimCustomer[Customer Name])`)
- **KPIs:** `Total Sales`, `Total Profit`, `Profit Margin`, `Total Orders`, `Average Discount`
- **Visuals:** Order History Table (`Order ID`, `Order Date`, `Ship Mode`, `Category`, `Product Name`, `Sales`, `Discount`, `Profit`), Sales by Category Bar Chart, Monthly Order Timeline.

### B. `Regional Detail` (Drillthrough Fields: `DimGeography[Region]`, `DimGeography[State]`)
- **Back Button** + Dynamic Header Title
- **KPIs:** `Total Sales`, `Total Profit`, `Profit Margin`, `Loss-Making Lines %`, `Average Discount`
- **Visuals:** City-Level Performance Table, Category × Margin Bar Chart, Top 5 Profitable & Top 5 Loss-Making Products in the selected territory.
