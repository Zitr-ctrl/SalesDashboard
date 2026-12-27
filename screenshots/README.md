# Dashboard Screenshots

This directory contains visual previews of the three core dashboard pages defined in `powerbi/dashboard_design_spec.md`:

- `executive_overview.png` — Page 1: Executive Overview (KPI cards, monthly seasonality, regional & category performance, segment mix)
- `product_performance.png` — Page 2: Product Performance (Top sales/profit/loss SKUs, sub-category extremes, discount vs. margin scatter plot)
- `customer_analysis.png` — Page 3: Customer & Regional Analysis (state polarization, regional profit, segment orders, Top 10 customers, top cities)

## Generation & Replacement Note

Because binary `.pbix` files require Power BI Desktop to render natively, these 1280×720 PNGs were generated programmatically from the validated Star Schema tables (`data/processed/*.csv`) using the exact corporate theme palette (`powerbi/theme/retail_corporate_theme.json`) via `scripts/generate_dashboard_previews.py`.

Once you assemble `powerbi/Retail_Sales_Dashboard.pbix` in Power BI Desktop following `powerbi/README.md`, you may optionally replace these files with direct Power BI Desktop screenshots using the same filenames so `README.md` updates automatically.
