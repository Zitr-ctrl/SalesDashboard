# Power BI Desktop Implementation Guide (`Retail_Sales_Dashboard.pbix`)

> **Transparency Note:** Binary `.pbix` files cannot be compiled reliably outside Power BI Desktop. Rather than fabricating or simulating a binary `.pbix`, this folder contains **100% production-ready Power BI source assets** (Power Query M scripts, DAX measure library, Corporate JSON Theme, and pixel-level visual specifications) so you can assemble the exact `.pbix` in Power BI Desktop in ~15 minutes.

## Included Assets

| File / Folder | Purpose |
|---|---|
| `power_query/stg_Superstore.m` | Staging ETL query (`cp1252`, `en-US` dates, text cleanup, ZIP padding, deduplication) |
| `power_query/DimDate.m` | Continuous 2014–2018 Date dimension |
| `power_query/DimProduct.m` | Product dimension with surrogate `ProductKey` (resolves 32 `Product ID` collisions) |
| `power_query/DimCustomer.m` | Customer dimension (`Customer ID`) |
| `power_query/DimGeography.m` | Geography dimension with surrogate `GeographyKey` (resolves ZIP `92024` collision) |
| `power_query/FactSales.m` | Line-item Fact table with surrogate FKs and numeric measures |
| `dax/measures.dax` | Complete library of 25 DAX measures organized in 4 display folders |
| `theme/retail_corporate_theme.json` | Corporate Power BI JSON theme (colors, fonts, card borders, shadows) |
| `dashboard_design_spec.md` | Complete 3-page layout + 2 Drillthrough pages blueprint |

---

## Step-by-Step Build Instructions in Power BI Desktop

### Step 1: Configure Options & Parameter
1. Open **Power BI Desktop** → **File → Options and settings → Options → Current File → Data Load**.
2. **Uncheck** *Auto date/time* (we use our custom `DimDate` table).
3. Click **Transform data** to open Power Query Editor.
4. Click **Manage Parameters → New Parameter**:
   - **Name:** `pDataFilePath`
   - **Type:** `Text`
   - **Current Value:** Full local path to `data/raw/Sample - Superstore.csv` (e.g., `C:\...\retail-sales-performance\data\raw\Sample - Superstore.csv`).

### Step 2: Load Power Query M Scripts
1. For each `.m` file in `powerbi/power_query/`, click **New Source → Blank Query**, open **Advanced Editor**, paste the M code, and rename the query exactly to the filename (without `.m`):
   - `stg_Superstore` → **Right-click → Uncheck "Enable load"** (staging only!)
   - `DimDate` (Enable load)
   - `DimProduct` (Enable load)
   - `DimCustomer` (Enable load)
   - `DimGeography` (Enable load)
   - `FactSales` (Enable load)
2. Click **Close & Apply**.
   *(Shortcut alternative: You can also import the pre-validated CSVs from `data/processed/` directly via Get Data → Text/CSV after running `python scripts/etl_and_validate.py`.)*

### Step 3: Configure the Star Schema (Model View)
1. Switch to **Model View** and verify/create these single-directional (`1:*`) relationships:
   - `DimDate[Date]` (1) → `FactSales[Order Date]` (*) — **Active**
   - `DimDate[Date]` (1) → `FactSales[Ship Date]` (*) — **Inactive**
   - `DimProduct[ProductKey]` (1) → `FactSales[ProductKey]` (*) — **Active**
   - `DimCustomer[Customer ID]` (1) → `FactSales[Customer ID]` (*) — **Active**
   - `DimGeography[GeographyKey]` (1) → `FactSales[GeographyKey]` (*) — **Active**
2. Right-click `DimDate` → **Mark as date table** → select `DimDate[Date]`.
3. Configure **Sort by Column** on `DimDate`:
   - `Month` → `Month Number`
   - `Month Short` → `Month Number`
   - `Quarter` → `Quarter Number`
   - `Year Month` → `Year Month Sort`
4. Set **Data Categories** on `DimGeography` (`Country/Region`, `State or Province`, `City`, `Postal Code`).
5. Hide foreign/technical keys on `FactSales` (`Row ID`, `ProductKey`, `Customer ID`, `GeographyKey`, `Order Date`, `Ship Date`) and sort helper columns on `DimDate`.

### Step 4: Create the `Measures` Table & Load DAX
1. **Home → Enter Data** → Name table `Measures` → Click **Load**.
2. Create each measure from `powerbi/dax/measures.dax` inside `Measures`, assigning Display Folders (`01. Core KPIs`, `02. Time Intelligence`, `03. Product & Customer Analysis`, `04. Profitability & Risk Diagnostics`) and number formats.
3. Delete the empty placeholder `Column1` from `Measures` (the table icon automatically turns into a calculator icon).
4. Validate KPI cards against the independent Python benchmarks in `documentation/dax_measures.md`:
   - `Total Sales` = `$2,296,919.49` | `Total Profit` = `$286,409.08` | `Profit Margin` = `12.47%` | `Total Orders` = `5,009` | `Total Customers` = `793`.

### Step 5: Apply Theme & Build Report Pages
1. **View → Themes → Browse for themes** → select `powerbi/theme/retail_corporate_theme.json`.
2. Build the 3 main pages (**Executive Overview**, **Product Performance**, **Customer & Regional Analysis**) and 2 hidden Drillthrough pages (**Customer Detail**, **Regional Detail**) following `powerbi/dashboard_design_spec.md`.
3. Save as `powerbi/Retail_Sales_Dashboard.pbix`.
4. Export screenshots of the 3 main pages to replace the preview renders in `screenshots/`.
