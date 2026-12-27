"""
Exports aggregated real-data metrics from the validated Star Schema (data/processed/*.csv)
and invokes the native Windows GDI+ renderer (scripts/render_previews.ps1) to produce
1280x720 anti-aliased PNG previews in screenshots/.
"""

import json
import os
import subprocess
import pandas as pd

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PROC_DIR = os.path.join(PROJECT_ROOT, "data", "processed")
SHOTS_DIR = os.path.join(PROJECT_ROOT, "screenshots")
os.makedirs(SHOTS_DIR, exist_ok=True)

fact = pd.read_csv(os.path.join(PROC_DIR, "FactSales.csv"), parse_dates=["Order Date", "Ship Date"])
dim_date = pd.read_csv(os.path.join(PROC_DIR, "DimDate.csv"), parse_dates=["Date"])
dim_prod = pd.read_csv(os.path.join(PROC_DIR, "DimProduct.csv"))
dim_cust = pd.read_csv(os.path.join(PROC_DIR, "DimCustomer.csv"))
dim_geo = pd.read_csv(os.path.join(PROC_DIR, "DimGeography.csv"), dtype={"Postal Code": str})

df = (
    fact.merge(dim_prod[["ProductKey", "Product Name", "Category", "Sub-Category"]], on="ProductKey")
        .merge(dim_cust, on="Customer ID")
        .merge(dim_geo, on="GeographyKey")
        .merge(dim_date, left_on="Order Date", right_on="Date")
)

tot_sales = float(df["Sales"].sum())
tot_profit = float(df["Profit"].sum())
tot_orders = int(df["Order ID"].nunique())
tot_customers = int(df["Customer ID"].nunique())

# Monthly series
m = df.groupby(["Year Month", "Year Month Sort"])["Sales"].sum().reset_index().sort_values("Year Month Sort")
monthly = [{"ym": r["Year Month"], "sales": round(float(r["Sales"]), 2)} for _, r in m.iterrows()]

# Region
reg = df.groupby("Region").agg(Sales=("Sales", "sum"), Profit=("Profit", "sum"), AvgDisc=("Discount", "mean")).reset_index().sort_values("Sales", ascending=False)
regions = [
    {
        "name": r["Region"],
        "sales": round(float(r["Sales"]), 2),
        "profit": round(float(r["Profit"]), 2),
        "margin": round(float(r["Profit"] / r["Sales"] * 100), 2),
        "disc": round(float(r["AvgDisc"] * 100), 1),
    }
    for _, r in reg.iterrows()
]

# Category
cat = df.groupby("Category").agg(Sales=("Sales", "sum"), Profit=("Profit", "sum")).reset_index().sort_values("Sales", ascending=False)
categories = [
    {
        "name": r["Category"],
        "sales": round(float(r["Sales"]), 2),
        "profit": round(float(r["Profit"]), 2),
        "margin": round(float(r["Profit"] / r["Sales"] * 100), 2),
    }
    for _, r in cat.iterrows()
]

# Segment
seg = df.groupby("Segment").agg(Orders=("Order ID", "nunique"), Sales=("Sales", "sum"), Profit=("Profit", "sum")).reset_index().sort_values("Sales", ascending=False)
segments = [
    {
        "name": r["Segment"],
        "orders": int(r["Orders"]),
        "sales": round(float(r["Sales"]), 2),
        "share": round(float(r["Sales"] / tot_sales * 100), 1),
        "margin": round(float(r["Profit"] / r["Sales"] * 100), 1),
    }
    for _, r in seg.iterrows()
]

# Products
prod = df.groupby(["ProductKey", "Product Name", "Category", "Sub-Category"]).agg(
    Sales=("Sales", "sum"), Profit=("Profit", "sum"), AvgDisc=("Discount", "mean")
).reset_index()
prod["Margin"] = prod["Profit"] / prod["Sales"] * 100

def pack_prod(subdf):
    return [
        {
            "name": r["Product Name"],
            "cat": r["Category"],
            "sub": r["Sub-Category"],
            "sales": round(float(r["Sales"]), 2),
            "profit": round(float(r["Profit"]), 2),
            "margin": round(float(r["Margin"]), 1),
            "disc": round(float(r["AvgDisc"] * 100), 0),
        }
        for _, r in subdf.iterrows()
    ]

# Sub-Categories
sub = df.groupby(["Category", "Sub-Category"]).agg(
    Sales=("Sales", "sum"), Profit=("Profit", "sum"), AvgDisc=("Discount", "mean")
).reset_index()
sub["Margin"] = sub["Profit"] / sub["Sales"] * 100
subcats = [
    {
        "cat": r["Category"],
        "sub": r["Sub-Category"],
        "sales": round(float(r["Sales"]), 2),
        "profit": round(float(r["Profit"]), 2),
        "margin": round(float(r["Margin"]), 1),
        "disc": round(float(r["AvgDisc"] * 100), 1),
    }
    for _, r in sub.sort_values("Profit", ascending=False).iterrows()
]

# States
st = df.groupby(["State", "Region"]).agg(Sales=("Sales", "sum"), Profit=("Profit", "sum"), AvgDisc=("Discount", "mean")).reset_index()
st["Margin"] = st["Profit"] / st["Sales"] * 100
def pack_state(subdf):
    return [
        {
            "state": r["State"],
            "sales": round(float(r["Sales"]), 2),
            "profit": round(float(r["Profit"]), 2),
            "margin": round(float(r["Margin"]), 1),
            "disc": round(float(r["AvgDisc"] * 100), 0),
        }
        for _, r in subdf.iterrows()
    ]

# Customers
cust = df.groupby(["Customer ID", "Customer Name", "Segment"]).agg(
    Orders=("Order ID", "nunique"), Sales=("Sales", "sum"), Profit=("Profit", "sum"), AvgDisc=("Discount", "mean")
).reset_index().sort_values("Sales", ascending=False).head(10)
cust["Margin"] = cust["Profit"] / cust["Sales"] * 100
top_customers = [
    {
        "name": r["Customer Name"],
        "seg": r["Segment"],
        "orders": int(r["Orders"]),
        "sales": round(float(r["Sales"]), 2),
        "profit": round(float(r["Profit"]), 2),
        "margin": round(float(r["Margin"]), 1),
    }
    for _, r in cust.iterrows()
]

# Cities
cit = df.groupby(["City", "State"]).agg(Sales=("Sales", "sum"), Profit=("Profit", "sum"), AvgDisc=("Discount", "mean")).reset_index().sort_values("Sales", ascending=False).head(9)
cit["Margin"] = cit["Profit"] / cit["Sales"] * 100
top_cities = [
    {
        "city": r["City"],
        "state": r["State"],
        "sales": round(float(r["Sales"]), 2),
        "profit": round(float(r["Profit"]), 2),
        "margin": round(float(r["Margin"]), 1),
        "disc": round(float(r["AvgDisc"] * 100), 0),
    }
    for _, r in cit.iterrows()
]

payload = {
    "kpis": {
        "sales": round(tot_sales, 2),
        "profit": round(tot_profit, 2),
        "margin": round(tot_profit / tot_sales * 100, 2),
        "orders": tot_orders,
        "customers": tot_customers,
        "aov": round(tot_sales / tot_orders, 2),
        "avg_disc": round(float(df["Discount"].mean() * 100), 1),
    },
    "monthly": monthly,
    "regions": regions,
    "categories": categories,
    "segments": segments,
    "top_sales_prods": pack_prod(prod.nlargest(8, "Sales")),
    "top_profit_prods": pack_prod(prod.nlargest(8, "Profit")),
    "bot_profit_prods": pack_prod(prod.nsmallest(8, "Profit")),
    "subcats": subcats,
    "top_states": pack_state(st.nlargest(5, "Profit")),
    "bot_states": pack_state(st.nsmallest(5, "Profit")),
    "top_customers": top_customers,
    "top_cities": top_cities,
}

payload_path = os.path.join(PROC_DIR, "preview_payload.json")
with open(payload_path, "w", encoding="utf-8") as f:
    json.dump(payload, f, indent=2)

ps_script = os.path.join(PROJECT_ROOT, "scripts", "render_previews.ps1")
subprocess.run(
    ["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", ps_script, payload_path, SHOTS_DIR],
    check=True,
)
for fn in ("executive_overview.png", "product_performance.png", "customer_analysis.png"):
    p = os.path.join(SHOTS_DIR, fn)
    print(f"Generated {fn}: {os.path.getsize(p):,} bytes")
