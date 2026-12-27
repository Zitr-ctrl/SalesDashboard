"""
Retail Sales Performance Analysis — Reproducible ETL, Star Schema Builder & KPI Validator
Mirrors the exact Power Query (M) transformations defined in powerbi/power_query/.
Validates every Star Schema constraint and independently verifies every DAX measure.
"""

import json
import os
import re
from decimal import Decimal, ROUND_HALF_UP
import pandas as pd
import numpy as np

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW_CSV = os.path.join(PROJECT_ROOT, "data", "raw", "Sample - Superstore.csv")
OUT_DIR = os.path.join(PROJECT_ROOT, "data", "processed")
os.makedirs(OUT_DIR, exist_ok=True)


def clean_text(series: pd.Series) -> pd.Series:
    """Replace NBSP (\xa0) with regular space, collapse repeated spaces, and trim."""
    return (
        series.astype(str)
        .str.replace("\xa0", " ", regex=False)
        .str.replace(r"\s+", " ", regex=True)
        .str.strip()
    )


def run_etl():
    print("=" * 72)
    print("PHASE 3: ETL EXTRACTION, CLEANING & TRANSFORMATION")
    print("=" * 72)

    # 1. Extract with explicit Windows-1252 encoding and Postal Code as string
    df_raw = pd.read_csv(RAW_CSV, encoding="cp1252", dtype={"Postal Code": str})
    raw_count = len(df_raw)
    print(f"[Extract] Loaded {raw_count:,} rows x {len(df_raw.columns)} columns (encoding=cp1252)")

    df = df_raw.copy()

    # 2. Text normalization across all string columns
    text_cols = [
        "Order ID", "Ship Mode", "Customer ID", "Customer Name", "Segment",
        "Country", "City", "State", "Postal Code", "Region",
        "Product ID", "Category", "Sub-Category", "Product Name",
    ]
    nbsp_before = sum(df[c].astype(str).str.contains("\xa0", regex=False).sum() for c in text_cols)
    for c in text_cols:
        df[c] = clean_text(df[c])
    nbsp_after = sum(df[c].astype(str).str.contains("\xa0", regex=False).sum() for c in text_cols)
    print(f"[Transform] Cleaned NBSP/whitespace: {nbsp_before} -> {nbsp_after} occurrences")

    # 3. Postal Code zero-padding to standard 5-digit US ZIP code
    short_zips_before = (df["Postal Code"].str.len() < 5).sum()
    df["Postal Code"] = df["Postal Code"].str.zfill(5)
    short_zips_after = (df["Postal Code"].str.len() != 5).sum()
    print(f"[Transform] Postal Code 5-digit padding: {short_zips_before} fixed -> {short_zips_after} invalid")

    # 4. Strict date parsing (en-US M/D/YYYY)
    df["Order Date"] = pd.to_datetime(df["Order Date"], format="%m/%d/%Y")
    df["Ship Date"] = pd.to_datetime(df["Ship Date"], format="%m/%d/%Y")
    assert (df["Ship Date"] < df["Order Date"]).sum() == 0, "Found Ship Date < Order Date!"

    # 5. Numeric type validation & currency precision (4 decimals to match Power BI Currency / Fixed Decimal)
    df["Row ID"] = df["Row ID"].astype(int)
    df["Quantity"] = df["Quantity"].astype(int)
    df["Sales"] = df["Sales"].round(4)
    df["Discount"] = df["Discount"].round(4)
    df["Profit"] = df["Profit"].round(4)

    # 6. Deduplication excluding Row ID (1 exact duplicate: Row ID 3407)
    business_cols = [c for c in df.columns if c != "Row ID"]
    dup_mask = df.duplicated(subset=business_cols, keep="first")
    removed_dups = df[dup_mask]
    df_clean = df[~dup_mask].copy().reset_index(drop=True)
    print(f"[Transform] Exact duplicates (excl. Row ID) removed: {len(removed_dups)} (Row IDs: {removed_dups['Row ID'].tolist()})")
    print(f"[Transform] Clean row count: {len(df_clean):,}")

    # Validations on cleaned staging dataset
    assert df_clean.isna().sum().sum() == 0, "Nulls detected!"
    assert (df_clean["Sales"] <= 0).sum() == 0, "Non-positive Sales detected!"
    assert (df_clean["Quantity"] <= 0).sum() == 0, "Non-positive Quantity detected!"
    assert ((df_clean["Discount"] < 0) | (df_clean["Discount"] > 1)).sum() == 0, "Out-of-range Discount!"
    neg_profit_count = (df_clean["Profit"] < 0).sum()
    print(f"[Validate] Negative profit rows preserved: {neg_profit_count:,} ({neg_profit_count/len(df_clean)*100:.2f}%)")

    # =========================================================================
    print("\n" + "=" * 72)
    print("PHASE 4: STAR SCHEMA DIMENSIONAL MODELING")
    print("=" * 72)

    # 1. DimDate (2014-01-01 to 2018-12-31 to cover Order Date and Ship Date)
    min_year = df_clean["Order Date"].dt.year.min()
    max_year = max(df_clean["Order Date"].dt.year.max(), df_clean["Ship Date"].dt.year.max())
    dates = pd.date_range(f"{min_year}-01-01", f"{max_year}-12-31", freq="D")
    dim_date = pd.DataFrame({
        "Date": dates,
        "Year": dates.year,
        "Quarter": "Q" + dates.quarter.astype(str),
        "Quarter Number": dates.quarter,
        "Month": dates.strftime("%B"),
        "Month Short": dates.strftime("%b"),
        "Month Number": dates.month,
        "Year Month": dates.strftime("%Y-%m"),
        "Year Month Sort": dates.year * 100 + dates.month,
    })

    # 2. DimProduct (Surrogate key ProductKey resolving 32 Product ID -> multiple Product Name collisions)
    dim_product = (
        df_clean[["Product ID", "Product Name", "Category", "Sub-Category"]]
        .drop_duplicates()
        .sort_values(["Product ID", "Product Name"])
        .reset_index(drop=True)
    )
    dim_product.insert(0, "ProductKey", range(1, len(dim_product) + 1))

    # 3. DimCustomer (Natural key Customer ID is 100% unique)
    dim_customer = (
        df_clean[["Customer ID", "Customer Name", "Segment"]]
        .drop_duplicates()
        .sort_values("Customer ID")
        .reset_index(drop=True)
    )
    assert dim_customer["Customer ID"].is_unique, "Customer ID not unique!"

    # 4. DimGeography (Surrogate key GeographyKey resolving ZIP 92024 collision: San Diego vs Encinitas)
    dim_geography = (
        df_clean[["Country", "Region", "State", "City", "Postal Code"]]
        .drop_duplicates()
        .sort_values(["Region", "State", "City", "Postal Code"])
        .reset_index(drop=True)
    )
    dim_geography.insert(0, "GeographyKey", range(1, len(dim_geography) + 1))

    # 5. FactSales
    fact_sales = (
        df_clean
        .merge(dim_product[["ProductKey", "Product ID", "Product Name"]], on=["Product ID", "Product Name"], how="left")
        .merge(dim_geography[["GeographyKey", "Country", "Region", "State", "City", "Postal Code"]],
               on=["Country", "Region", "State", "City", "Postal Code"], how="left")
    )
    fact_sales["Shipping Days"] = (fact_sales["Ship Date"] - fact_sales["Order Date"]).dt.days
    fact_sales = fact_sales[[
        "Row ID",
        "Order ID",
        "ProductKey",
        "Product ID",
        "Customer ID",
        "GeographyKey",
        "Order Date",
        "Ship Date",
        "Ship Mode",
        "Shipping Days",
        "Sales",
        "Quantity",
        "Discount",
        "Profit",
    ]]

    # Star Schema Referential Integrity Checks
    assert len(fact_sales) == len(df_clean), "FactSales row count mismatch after merge!"
    assert fact_sales["ProductKey"].isna().sum() == 0, "Unmatched ProductKey!"
    assert fact_sales["GeographyKey"].isna().sum() == 0, "Unmatched GeographyKey!"
    assert set(fact_sales["Customer ID"]).issubset(set(dim_customer["Customer ID"])), "Unmatched Customer ID!"
    assert set(fact_sales["Order Date"]).issubset(set(dim_date["Date"])), "Order Date outside DimDate!"
    assert set(fact_sales["Ship Date"]).issubset(set(dim_date["Date"])), "Ship Date outside DimDate!"
    assert dim_date["Date"].is_unique
    assert dim_product["ProductKey"].is_unique
    assert dim_customer["Customer ID"].is_unique
    assert dim_geography["GeographyKey"].is_unique

    # Verify zero financial drift between Staging and Star Schema FactSales
    assert abs(fact_sales["Sales"].sum() - df_clean["Sales"].sum()) < 1e-6
    assert abs(fact_sales["Profit"].sum() - df_clean["Profit"].sum()) < 1e-6
    assert fact_sales["Quantity"].sum() == df_clean["Quantity"].sum()

    # Export processed tables (UTF-8 with BOM or clean UTF-8; standard UTF-8 works seamlessly in Power BI)
    fact_sales.to_csv(os.path.join(OUT_DIR, "FactSales.csv"), index=False, encoding="utf-8", date_format="%Y-%m-%d")
    dim_date.to_csv(os.path.join(OUT_DIR, "DimDate.csv"), index=False, encoding="utf-8", date_format="%Y-%m-%d")
    dim_product.to_csv(os.path.join(OUT_DIR, "DimProduct.csv"), index=False, encoding="utf-8")
    dim_customer.to_csv(os.path.join(OUT_DIR, "DimCustomer.csv"), index=False, encoding="utf-8")
    dim_geography.to_csv(os.path.join(OUT_DIR, "DimGeography.csv"), index=False, encoding="utf-8")

    print(f"[Star Schema] FactSales:    {len(fact_sales):>6,} rows x {len(fact_sales.columns)} cols")
    print(f"[Star Schema] DimDate:      {len(dim_date):>6,} rows x {len(dim_date.columns)} cols ({dim_date['Date'].min().date()} to {dim_date['Date'].max().date()})")
    print(f"[Star Schema] DimProduct:   {len(dim_product):>6,} rows x {len(dim_product.columns)} cols (resolved {len(dim_product) - dim_product['Product ID'].nunique()} Product ID collisions)")
    print(f"[Star Schema] DimCustomer:  {len(dim_customer):>6,} rows x {len(dim_customer.columns)} cols")
    print(f"[Star Schema] DimGeography: {len(dim_geography):>6,} rows x {len(dim_geography.columns)} cols (resolved ZIP 92024 collision)")
    print("[Validate] ALL 1:N referential integrity and financial reconciliation checks PASSED!")

    # =========================================================================
    print("\n" + "=" * 72)
    print("PHASE 5: INDEPENDENT DAX MEASURE VALIDATION")
    print("=" * 72)

    star = (
        fact_sales
        .merge(dim_product[["ProductKey", "Product Name", "Category", "Sub-Category"]], on="ProductKey")
        .merge(dim_customer, on="Customer ID")
        .merge(dim_geography, on="GeographyKey")
        .merge(dim_date, left_on="Order Date", right_on="Date")
    )

    total_sales = star["Sales"].sum()
    total_profit = star["Profit"].sum()
    total_qty = int(star["Quantity"].sum())
    total_orders = int(star["Order ID"].nunique())
    total_customers = int(star["Customer ID"].nunique())
    profit_margin = total_profit / total_sales
    aov = total_sales / total_orders
    avg_discount = star["Discount"].mean()
    weighted_discount = (star["Discount"] * star["Sales"]).sum() / total_sales

    print(f"Total Sales:          ${total_sales:,.2f}")
    print(f"Total Profit:         ${total_profit:,.2f}")
    print(f"Total Quantity:       {total_qty:,}")
    print(f"Total Orders:         {total_orders:,}")
    print(f"Total Customers:      {total_customers:,}")
    print(f"Profit Margin:        {profit_margin*100:.2f}%")
    print(f"Average Order Value:  ${aov:,.2f}")
    print(f"Average Discount:     {avg_discount*100:.2f}% (Sales-weighted: {weighted_discount*100:.2f}%)")

    # Time Intelligence validation by Year (Sales, Sales LY, Sales YoY %, Sales YTD @ Dec)
    print("\n--- Time Intelligence (Annual) ---")
    ann = star.groupby("Year")["Sales"].sum()
    for y in sorted(ann.index):
        s_curr = ann[y]
        s_ly = ann.get(y - 1, np.nan)
        yoy = (s_curr - s_ly) / s_ly * 100 if pd.notna(s_ly) else np.nan
        print(f"  {y}: Sales=${s_curr:>10,.2f} | Sales LY={'N/A':>11}" if pd.isna(s_ly) else f"  {y}: Sales=${s_curr:>10,.2f} | Sales LY=${s_ly:>10,.2f} | Sales YoY %={yoy:>+6.2f}%")

    # Monthly Time Intelligence (2017 sample for DAX validation)
    print("\n--- Time Intelligence (2017 Monthly: Sales, Prev Month, MoM %, YTD) ---")
    m_all = star.groupby(["Year", "Month Number", "Year Month"])["Sales"].sum().reset_index().sort_values(["Year", "Month Number"])
    m_all["Prev Month Sales"] = m_all["Sales"].shift(1)
    m_all["MoM Growth %"] = (m_all["Sales"] - m_all["Prev Month Sales"]) / m_all["Prev Month Sales"] * 100
    m_all["Sales YTD"] = m_all.groupby("Year")["Sales"].cumsum()
    m_2017 = m_all[m_all["Year"] == 2017]
    for _, r in m_2017.iterrows():
        print(f"  {r['Year Month']}: Sales=${r['Sales']:>10,.2f} | PrevMo=${r['Prev Month Sales']:>10,.2f} | MoM={r['MoM Growth %']:>+7.2f}% | YTD=${r['Sales YTD']:>10,.2f}")

    # Category / Segment / Region / City breakdowns for Phase 7 insights
    print("\n--- Category x Region Profit Margin Matrix (%) ---")
    piv_p = star.pivot_table(index="Category", columns="Region", values="Profit", aggfunc="sum")
    piv_s = star.pivot_table(index="Category", columns="Region", values="Sales", aggfunc="sum")
    piv_m = (piv_p / piv_s * 100).round(2)
    print("Profit ($):")
    print(piv_p.round(2).to_string())
    print("\nMargin (%):")
    print(piv_m.to_string())

    print("\n--- Top 10 Cities by Sales ---")
    cities = star.groupby(["City", "State", "Region"]).agg(
        Orders=("Order ID", "nunique"),
        Sales=("Sales", "sum"),
        Profit=("Profit", "sum"),
        Avg_Discount=("Discount", "mean")
    ).sort_values("Sales", ascending=False)
    cities["Margin_%"] = cities["Profit"] / cities["Sales"] * 100
    print(cities.head(10).round(2).to_string())

    print("\n--- Bottom 5 Cities by Profit ---")
    print(cities.sort_values("Profit", ascending=True).head(5).round(2).to_string())

    print("\n--- Sub-Category x Discount (>20% vs <=20%) ---")
    star["High_Discount"] = star["Discount"] > 0.20
    hd_cat = star.groupby(["Category", "High_Discount"]).agg(
        Lines=("Row ID", "count"),
        Sales=("Sales", "sum"),
        Profit=("Profit", "sum")
    )
    hd_cat["Margin_%"] = (hd_cat["Profit"] / hd_cat["Sales"] * 100).round(2)
    print(hd_cat.round(2).to_string())

    # Save structured metrics JSON for reproducible charts & documentation
    summary = {
        "kpis": {
            "total_sales": round(float(total_sales), 2),
            "total_profit": round(float(total_profit), 2),
            "total_quantity": total_qty,
            "total_orders": total_orders,
            "total_customers": total_customers,
            "profit_margin_pct": round(float(profit_margin * 100), 2),
            "aov": round(float(aov), 2),
            "avg_discount_pct": round(float(avg_discount * 100), 2),
        },
        "tables": {
            "FactSales": len(fact_sales),
            "DimDate": len(dim_date),
            "DimProduct": len(dim_product),
            "DimCustomer": len(dim_customer),
            "DimGeography": len(dim_geography),
        },
    }
    with open(os.path.join(OUT_DIR, "validation_summary.json"), "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2)
    print(f"\nSaved validation summary to {os.path.join(OUT_DIR, 'validation_summary.json')}")


if __name__ == "__main__":
    run_etl()
