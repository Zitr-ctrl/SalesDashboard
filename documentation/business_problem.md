# Business Problem & Analytical Scope

## 1. Business Context

A U.S.-based retail company sells **Furniture**, **Office Supplies**, and **Technology** across four national regions (**West, East, Central, South**) to three customer segments (**Consumer, Corporate, Home Office**). While top-line revenue has grown strongly between 2014 and 2017 (`+51.50%` cumulative growth), management lacks a unified Business Intelligence solution to diagnose **where profitability is being created versus eroded** across products, geographies, customer accounts, and discount tiers.

## 2. Core Problem Statement

Despite generating **$2.30M in total sales**, overall operating profit margin sits at **12.47% ($286.41K)**—significantly below the **29.51%** margin achieved on full-price orders. Nearly **1 in 5 transaction lines (18.71%)** lose money, and entire categories (`Furniture` at `2.49%` margin) and major states (`Texas`, `Ohio`, `Pennsylvania`, `Illinois`) operate at substantial net losses.

Leadership needs an executive-ready, self-service Power BI solution to:
1. Monitor historical sales, profit, and growth KPIs with consistent definitions.
2. Isolate high-revenue products and customer accounts that erode margin.
3. Quantify the financial impact of discounting policies across categories and regions.
4. Identify seasonal peaks to align inventory, staffing, and promotional budgets.

## 3. Project Objectives

### General Objective
Develop a scalable Business Intelligence solution following Star Schema and DAX best practices to evaluate commercial performance, uncover margin leakage, and deliver evidence-based recommendations to improve retail profitability.

### Specific Objectives
- Track multi-year and monthly sales evolution (`YoY`, `MoM`, `YTD`) and seasonal demand patterns.
- Evaluate revenue and profit margins across categories, sub-categories, and individual products.
- Identify loss-making products and high-volume/low-margin SKUs.
- Assess regional, state, and city commercial performance to detect underperforming territories.
- Analyze customer segments and top accounts by both revenue contribution and net profitability.
- Measure the empirical relationship between discount tiers and profit margins.

## 4. Business Questions & Dashboard Traceability

Every visual in the three-page Power BI dashboard maps directly to one of the 12 core business questions:

| # | Business Question | Primary KPI / Measure | Dashboard Page & Visual |
|---|---|---|---|
| 1 | What is the company's total sales? | `Total Sales` | Page 1 — Executive KPI Cards |
| 2 | What is the total profit? | `Total Profit` | Page 1 — Executive KPI Cards |
| 3 | What is the overall profit margin? | `Profit Margin` | Page 1 — Executive KPI Cards |
| 4 | How do sales evolve month over month? | `Total Sales`, `Monthly Sales Growth`, `Sales LY` | Page 1 — Monthly Sales Trend Line Chart |
| 5 | Which categories generate the highest revenue? | `Sales by Category`, `Total Sales` | Page 1 — Sales by Category Bar Chart |
| 6 | Which products generate the highest profit? | `Total Profit`, `Product Ranking` | Page 2 — Top 10 Products by Profit |
| 7 | Which products generate losses? | `Total Profit`, `Profit Margin` (filtered `< 0`) | Page 2 — Loss-Making Products Table & Bar Chart |
| 8 | Which regions deliver the best commercial performance? | `Total Sales`, `Total Profit`, `Profit Margin` | Page 1 & Page 3 — Regional Sales & Profit Charts |
| 9 | Which customer segments generate the highest sales? | `Sales by Segment`, `Total Orders` | Page 1 & Page 3 — Segment Donut & Orders by Segment |
| 10 | Who are the most important customers? | `Total Sales`, `Total Profit`, `Customer Ranking` | Page 3 — Top 10 Customers Table + Drillthrough |
| 11 | What relationship exists between discounts and profitability? | `Average Discount`, `Total Sales`, `Total Profit` | Page 2 — Discount vs. Sales & Profit Scatter Plot |
| 12 | Are there peak seasons with higher commercial activity? | `Total Sales` by `Month` / `Quarter` | Page 1 — Monthly Evolution & Seasonality View |

## 5. Analytical Constraints & Assumptions

- **Grain:** Each source row represents an **order line item**, not a unique order. Order-level KPIs (`Total Orders`, `Average Order Value`) must always use `DISTINCTCOUNT(FactSales[Order ID])`.
- **No Cost Breakdown:** The dataset provides `Sales`, `Discount`, and `Profit`, but does not separate wholesale COGS, freight cost, or return rates. Therefore, causal claims are strictly bounded to what the empirical data demonstrates (e.g., strong observed association between discount tiers and negative profit margins).
- **Geographic Scope:** Covers 48 contiguous U.S. states plus the District of Columbia (49 jurisdictions; Alaska and Hawaii are not present in the source dataset).
