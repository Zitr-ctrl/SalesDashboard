"""
Generates a complete, directly openable Power BI Project (.pbip) in powerbi/:
  - powerbi/Retail_Sales_Dashboard.pbip
  - powerbi/Retail_Sales_Dashboard.SemanticModel/ (TMSL v1.0 model.bim — Star Schema + M ETL + 34 DAX measures)
  - powerbi/Retail_Sales_Dashboard.Report/        (PBIR-Legacy v1.0 report.json — 3 full interactive dashboard pages
                                                   + 2 hidden detail pages + corporate theme)

Single source of truth: reads canonical M scripts from powerbi/power_query/ and
corporate theme JSON from powerbi/theme/.
"""

import json
import os
import shutil
import uuid

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PBI_DIR = os.path.join(PROJECT_ROOT, "powerbi")
PQ_DIR = os.path.join(PBI_DIR, "power_query")
THEME_SRC = os.path.join(PBI_DIR, "theme", "retail_corporate_theme.json")
RAW_CSV_ABS = os.path.join(PROJECT_ROOT, "data", "raw", "Sample - Superstore.csv")

REPORT_NAME = "Retail_Sales_Dashboard"
PBIP_FILE = os.path.join(PBI_DIR, f"{REPORT_NAME}.pbip")
SM_DIR = os.path.join(PBI_DIR, f"{REPORT_NAME}.SemanticModel")
RPT_DIR = os.path.join(PBI_DIR, f"{REPORT_NAME}.Report")
RES_DIR = os.path.join(RPT_DIR, "StaticResources", "RegisteredResources")

os.makedirs(SM_DIR, exist_ok=True)
os.makedirs(RES_DIR, exist_ok=True)


def det_uuid(name: str) -> str:
    return str(uuid.uuid5(uuid.NAMESPACE_URL, f"retail-sales-performance/{name}"))


def vis_id(name: str) -> str:
    return det_uuid(f"vis/{name}").replace("-", "")[:20]


def read_m_lines(filename: str) -> list[str]:
    path = os.path.join(PQ_DIR, filename)
    with open(path, "r", encoding="utf-8") as f:
        lines = f.read().splitlines()
    while lines and (lines[0].strip().startswith("//") or lines[0].strip() == ""):
        lines.pop(0)
    return lines


def col(name, dtype, source_col=None, fmt=None, hidden=False, is_key=False,
        sort_by=None, data_cat=None, summarize="none"):
    c = {
        "name": name,
        "dataType": dtype,
        "sourceColumn": source_col or name,
        "lineageTag": det_uuid(f"col/{name}/{source_col or name}"),
        "summarizeBy": summarize,
    }
    if fmt:
        c["formatString"] = fmt
    if hidden:
        c["isHidden"] = True
    if is_key:
        c["isKey"] = True
    if sort_by:
        c["sortByColumn"] = sort_by
    if data_cat:
        c["dataCategory"] = data_cat
    return c


def meas(name, expr_lines, fmt, folder, desc=""):
    m = {
        "name": name,
        "expression": expr_lines if isinstance(expr_lines, list) else [expr_lines],
        "formatString": fmt,
        "displayFolder": folder,
        "lineageTag": det_uuid(f"meas/{name}"),
    }
    if desc:
        m["description"] = desc
    return m


# =============================================================================
# 1. SEMANTIC MODEL (definition.pbism + model.bim)
# =============================================================================
pbism = {"version": "1.0", "settings": {}}
escaped_csv_path = RAW_CSV_ABS.replace("\\", "\\\\")
param_expr = f'"{escaped_csv_path}" meta [IsParameterQuery=true, Type="Text", IsParameterQueryRequired=true]'

measures_list = [
    # 01. Core KPIs
    meas("Total Sales", "SUM ( FactSales[Sales] )", "$#,0.00;($#,0.00);$0.00", "01. Core KPIs",
         "Total net sales revenue in USD."),
    meas("Total Profit", "SUM ( FactSales[Profit] )", "$#,0.00;($#,0.00);$0.00", "01. Core KPIs",
         "Total net profit (including negative-profit lines) in USD."),
    meas("Total Quantity", "SUM ( FactSales[Quantity] )", "#,0", "01. Core KPIs",
         "Total units sold across all order lines."),
    meas("Total Orders", "DISTINCTCOUNT ( FactSales[Order ID] )", "#,0", "01. Core KPIs",
         "Distinct count of unique orders (FactSales grain is line-item)."),
    meas("Total Customers", "DISTINCTCOUNT ( FactSales[Customer ID] )", "#,0", "01. Core KPIs",
         "Distinct count of active purchasing customers."),
    meas("Profit Margin", "DIVIDE ( [Total Profit], [Total Sales], 0 )", "0.00%;-0.00%;0.00%", "01. Core KPIs",
         "Operating profit margin ratio (Total Profit / Total Sales)."),
    meas("Average Order Value", "DIVIDE ( [Total Sales], [Total Orders], 0 )", "$#,0.00;($#,0.00);$0.00", "01. Core KPIs",
         "Average revenue per unique order."),
    meas("Average Discount", "AVERAGE ( FactSales[Discount] )", "0.0%;-0.0%;0.0%", "01. Core KPIs",
         "Simple line-item average discount rate."),
    meas("Weighted Average Discount", [
        "DIVIDE (",
        "    SUMX ( FactSales, FactSales[Discount] * FactSales[Sales] ),",
        "    [Total Sales],",
        "    0",
        ")",
    ], "0.0%;-0.0%;0.0%", "01. Core KPIs", "Sales-weighted effective discount rate."),

    # 02. Time Intelligence
    meas("Sales LY", [
        "CALCULATE (",
        "    [Total Sales],",
        "    SAMEPERIODLASTYEAR ( DimDate[Date] )",
        ")",
    ], "$#,0.00;($#,0.00);$0.00", "02. Time Intelligence", "Prior-year sales for the same calendar period."),
    meas("Sales YoY %", [
        "VAR CurrentSales = [Total Sales]",
        "VAR PriorYearSales = [Sales LY]",
        "RETURN",
        "    IF (",
        "        NOT ISBLANK ( PriorYearSales ) && NOT ISBLANK ( CurrentSales ),",
        "        DIVIDE ( CurrentSales - PriorYearSales, PriorYearSales )",
        "    )",
    ], "+0.0%;-0.0%;0.0%", "02. Time Intelligence", "Year-over-year sales growth percentage."),
    meas("Sales YTD", [
        "IF (",
        "    NOT ISBLANK ( [Total Sales] ),",
        "    TOTALYTD ( [Total Sales], DimDate[Date] )",
        ")",
    ], "$#,0.00;($#,0.00);$0.00", "02. Time Intelligence", "Year-to-date cumulative sales."),
    meas("Previous Month Sales", [
        "CALCULATE (",
        "    [Total Sales],",
        "    PREVIOUSMONTH ( DimDate[Date] )",
        ")",
    ], "$#,0.00;($#,0.00);$0.00", "02. Time Intelligence", "Prior calendar month sales."),
    meas("Monthly Sales Growth", [
        "VAR CurrentMonthSales = [Total Sales]",
        "VAR PrevMonthSales = [Previous Month Sales]",
        "RETURN",
        "    IF (",
        "        NOT ISBLANK ( PrevMonthSales ) && NOT ISBLANK ( CurrentMonthSales ),",
        "        DIVIDE ( CurrentMonthSales - PrevMonthSales, PrevMonthSales )",
        "    )",
    ], "+0.0%;-0.0%;0.0%", "02. Time Intelligence", "Month-over-month sales growth percentage."),
    meas("Profit LY", [
        "CALCULATE (",
        "    [Total Profit],",
        "    SAMEPERIODLASTYEAR ( DimDate[Date] )",
        ")",
    ], "$#,0.00;($#,0.00);$0.00", "02. Time Intelligence", "Prior-year profit for the same calendar period."),
    meas("Profit YoY %", [
        "VAR CurrentProfit = [Total Profit]",
        "VAR PriorYearProfit = [Profit LY]",
        "RETURN",
        "    IF (",
        "        NOT ISBLANK ( PriorYearProfit ) && NOT ISBLANK ( CurrentProfit ),",
        "        DIVIDE ( CurrentProfit - PriorYearProfit, ABS ( PriorYearProfit ) )",
        "    )",
    ], "+0.0%;-0.0%;0.0%", "02. Time Intelligence", "Year-over-year profit growth percentage."),

    # 03. Product & Customer Analysis
    meas("Product Ranking", [
        "IF (",
        "    HASONEVALUE ( DimProduct[Product Name] ),",
        "    RANKX (",
        "        ALLSELECTED ( DimProduct[Product Name] ),",
        "        [Total Sales],",
        "        ,",
        "        DESC,",
        "        Dense",
        "    )",
        ")",
    ], "#,0", "03. Product & Customer Analysis", "Dynamic sales rank across selected products."),
    meas("Product Profit Ranking", [
        "IF (",
        "    HASONEVALUE ( DimProduct[Product Name] ),",
        "    RANKX (",
        "        ALLSELECTED ( DimProduct[Product Name] ),",
        "        [Total Profit],",
        "        ,",
        "        DESC,",
        "        Dense",
        "    )",
        ")",
    ], "#,0", "03. Product & Customer Analysis", "Dynamic profit rank across selected products."),
    meas("Top 10 Products Sales", [
        "IF (",
        "    [Product Ranking] <= 10 && NOT ISBLANK ( [Product Ranking] ),",
        "    [Total Sales]",
        ")",
    ], "$#,0.00;($#,0.00);$0.00", "03. Product & Customer Analysis", "Sales filtered dynamically to the Top 10 products."),
    meas("Top 10 Products Profit", [
        "IF (",
        "    [Product Profit Ranking] <= 10 && NOT ISBLANK ( [Product Profit Ranking] ),",
        "    [Total Profit]",
        ")",
    ], "$#,0.00;($#,0.00);$0.00", "03. Product & Customer Analysis", "Profit filtered dynamically to the Top 10 most profitable products."),
    meas("Top 10 Loss Products", [
        "VAR LossRank =",
        "    IF (",
        "        HASONEVALUE ( DimProduct[Product Name] ) && [Total Profit] < 0,",
        "        RANKX (",
        "            FILTER ( ALLSELECTED ( DimProduct[Product Name] ), [Total Profit] < 0 ),",
        "            [Total Profit],",
        "            ,",
        "            ASC,",
        "            Dense",
        "        )",
        "    )",
        "RETURN",
        "    IF ( LossRank <= 10 && NOT ISBLANK ( LossRank ), [Total Profit] )",
    ], "$#,0.00;($#,0.00);$0.00", "03. Product & Customer Analysis", "Profit filtered dynamically to the Top 10 loss-making products."),
    meas("Customer Ranking", [
        "IF (",
        "    HASONEVALUE ( DimCustomer[Customer Name] ),",
        "    RANKX (",
        "        ALLSELECTED ( DimCustomer[Customer Name] ),",
        "        [Total Sales],",
        "        ,",
        "        DESC,",
        "        Dense",
        "    )",
        ")",
    ], "#,0", "03. Product & Customer Analysis", "Dynamic sales rank across selected customers."),
    meas("Top 10 Customers Sales", [
        "IF (",
        "    [Customer Ranking] <= 10 && NOT ISBLANK ( [Customer Ranking] ),",
        "    [Total Sales]",
        ")",
    ], "$#,0.00;($#,0.00);$0.00", "03. Product & Customer Analysis", "Sales filtered dynamically to the Top 10 customers."),
    meas("Sales by Category", [
        "CALCULATE (",
        "    [Total Sales],",
        "    KEEPFILTERS ( VALUES ( DimProduct[Category] ) )",
        ")",
    ], "$#,0.00;($#,0.00);$0.00", "03. Product & Customer Analysis", "Sales scoped to product category context."),
    meas("Category Sales Share %", [
        "DIVIDE (",
        "    [Total Sales],",
        "    CALCULATE ( [Total Sales], ALLSELECTED ( DimProduct[Category] ) ),",
        "    0",
        ")",
    ], "0.0%;-0.0%;0.0%", "03. Product & Customer Analysis", "Share of total sales within selected categories."),
    meas("Profit by Category", [
        "CALCULATE (",
        "    [Total Profit],",
        "    KEEPFILTERS ( VALUES ( DimProduct[Category] ) )",
        ")",
    ], "$#,0.00;($#,0.00);$0.00", "03. Product & Customer Analysis", "Profit scoped to product category context."),
    meas("Sales by Segment", [
        "CALCULATE (",
        "    [Total Sales],",
        "    KEEPFILTERS ( VALUES ( DimCustomer[Segment] ) )",
        ")",
    ], "$#,0.00;($#,0.00);$0.00", "03. Product & Customer Analysis", "Sales scoped to customer segment context."),
    meas("Segment Sales Share %", [
        "DIVIDE (",
        "    [Total Sales],",
        "    CALCULATE ( [Total Sales], ALLSELECTED ( DimCustomer[Segment] ) ),",
        "    0",
        ")",
    ], "0.0%;-0.0%;0.0%", "03. Product & Customer Analysis", "Share of total sales within selected segments."),

    # 04. Profitability & Risk Diagnostics
    meas("Loss-Making Lines", [
        "CALCULATE (",
        "    COUNTROWS ( FactSales ),",
        "    FactSales[Profit] < 0",
        ")",
    ], "#,0", "04. Profitability & Risk Diagnostics", "Count of order line items generating negative profit."),
    meas("Loss-Making Lines %", [
        "DIVIDE (",
        "    [Loss-Making Lines],",
        "    COUNTROWS ( FactSales ),",
        "    0",
        ")",
    ], "0.0%;-0.0%;0.0%", "04. Profitability & Risk Diagnostics", "Percentage of order lines generating losses."),
    meas("Total Loss Amount", [
        "CALCULATE (",
        "    [Total Profit],",
        "    FactSales[Profit] < 0",
        ")",
    ], "$#,0.00;($#,0.00);$0.00", "04. Profitability & Risk Diagnostics", "Cumulative dollar losses on unprofitable lines."),
    meas("High Discount Sales (>20%)", [
        "CALCULATE (",
        "    [Total Sales],",
        "    FactSales[Discount] > 0.20",
        ")",
    ], "$#,0.00;($#,0.00);$0.00", "04. Profitability & Risk Diagnostics", "Revenue on lines discounted above 20%."),
    meas("High Discount Profit (>20%)", [
        "CALCULATE (",
        "    [Total Profit],",
        "    FactSales[Discount] > 0.20",
        ")",
    ], "$#,0.00;($#,0.00);$0.00", "04. Profitability & Risk Diagnostics", "Net profit/loss on lines discounted above 20%."),
    meas("Profitability Status Color", [
        "SWITCH (",
        "    TRUE (),",
        '    [Profit Margin] < 0, "#C0392B",',
        '    [Profit Margin] < 0.10, "#D97706",',
        '    "#1E8449"',
        ")",
    ], "", "04. Profitability & Risk Diagnostics", "Hex color code for conditional formatting."),
]

model_bim = {
    "name": "SemanticModel",
    "compatibilityLevel": 1567,
    "model": {
        "culture": "en-US",
        "dataAccessOptions": {"legacyRedirects": True, "returnErrorValuesAsNull": True},
        "defaultPowerBIDataSourceVersion": "powerBI_V3",
        "sourceQueryCulture": "en-US",
        "annotations": [
            {
                "name": "PBI_QueryOrder",
                "value": json.dumps([
                    "pDataFilePath", "stg_Superstore", "DimDate", "DimProduct",
                    "DimCustomer", "DimGeography", "FactSales", "_Measures",
                ]),
            },
            {"name": "__PBI_TimeIntelligenceEnabled", "value": "0"},
        ],
        "expressions": [
            {
                "name": "pDataFilePath",
                "kind": "m",
                "expression": param_expr,
                "lineageTag": det_uuid("expr/pDataFilePath"),
            },
            {
                "name": "stg_Superstore",
                "kind": "m",
                "expression": read_m_lines("stg_Superstore.m"),
                "lineageTag": det_uuid("expr/stg_Superstore"),
            },
        ],
        "tables": [
            {
                "name": "FactSales",
                "lineageTag": det_uuid("table/FactSales"),
                "columns": [
                    col("Row ID", "int64", hidden=True),
                    col("Order ID", "string"),
                    col("ProductKey", "int64", hidden=True),
                    col("Product ID", "string"),
                    col("Customer ID", "string", hidden=True),
                    col("GeographyKey", "int64", hidden=True),
                    col("Order Date", "dateTime", fmt="yyyy-mm-dd", hidden=True),
                    col("Ship Date", "dateTime", fmt="yyyy-mm-dd", hidden=True),
                    col("Ship Mode", "string"),
                    col("Shipping Days", "int64", fmt="#,0", summarize="average"),
                    col("Sales", "decimal", fmt="$#,0.00;($#,0.00);$0.00", summarize="sum"),
                    col("Quantity", "int64", fmt="#,0", summarize="sum"),
                    col("Discount", "double", fmt="0.0%", summarize="average"),
                    col("Profit", "decimal", fmt="$#,0.00;($#,0.00);$0.00", summarize="sum"),
                ],
                "partitions": [{
                    "name": "FactSales",
                    "mode": "import",
                    "source": {"type": "m", "expression": read_m_lines("FactSales.m")},
                }],
            },
            {
                "name": "DimDate",
                "dataCategory": "Time",
                "lineageTag": det_uuid("table/DimDate"),
                "columns": [
                    col("Date", "dateTime", fmt="yyyy-mm-dd", is_key=True),
                    col("Year", "int64", fmt="0"),
                    col("Quarter", "string", sort_by="Quarter Number"),
                    col("Quarter Number", "int64", hidden=True),
                    col("Month", "string", sort_by="Month Number"),
                    col("Month Short", "string", sort_by="Month Number"),
                    col("Month Number", "int64", hidden=True),
                    col("Year Month", "string", sort_by="Year Month Sort"),
                    col("Year Month Sort", "int64", hidden=True),
                ],
                "hierarchies": [{
                    "name": "Calendar Hierarchy",
                    "lineageTag": det_uuid("hier/Calendar"),
                    "levels": [
                        {"name": "Year", "ordinal": 0, "column": "Year", "lineageTag": det_uuid("lvl/Cal/Year")},
                        {"name": "Quarter", "ordinal": 1, "column": "Quarter", "lineageTag": det_uuid("lvl/Cal/Quarter")},
                        {"name": "Month", "ordinal": 2, "column": "Month", "lineageTag": det_uuid("lvl/Cal/Month")},
                        {"name": "Date", "ordinal": 3, "column": "Date", "lineageTag": det_uuid("lvl/Cal/Date")},
                    ],
                }],
                "partitions": [{
                    "name": "DimDate",
                    "mode": "import",
                    "source": {"type": "m", "expression": read_m_lines("DimDate.m")},
                }],
            },
            {
                "name": "DimProduct",
                "lineageTag": det_uuid("table/DimProduct"),
                "columns": [
                    col("ProductKey", "int64", hidden=True, is_key=True),
                    col("Product ID", "string"),
                    col("Product Name", "string"),
                    col("Category", "string"),
                    col("Sub-Category", "string"),
                ],
                "hierarchies": [{
                    "name": "Product Hierarchy",
                    "lineageTag": det_uuid("hier/Product"),
                    "levels": [
                        {"name": "Category", "ordinal": 0, "column": "Category", "lineageTag": det_uuid("lvl/Prod/Cat")},
                        {"name": "Sub-Category", "ordinal": 1, "column": "Sub-Category", "lineageTag": det_uuid("lvl/Prod/Sub")},
                        {"name": "Product Name", "ordinal": 2, "column": "Product Name", "lineageTag": det_uuid("lvl/Prod/Name")},
                    ],
                }],
                "partitions": [{
                    "name": "DimProduct",
                    "mode": "import",
                    "source": {"type": "m", "expression": read_m_lines("DimProduct.m")},
                }],
            },
            {
                "name": "DimCustomer",
                "lineageTag": det_uuid("table/DimCustomer"),
                "columns": [
                    col("Customer ID", "string", is_key=True),
                    col("Customer Name", "string"),
                    col("Segment", "string"),
                ],
                "partitions": [{
                    "name": "DimCustomer",
                    "mode": "import",
                    "source": {"type": "m", "expression": read_m_lines("DimCustomer.m")},
                }],
            },
            {
                "name": "DimGeography",
                "lineageTag": det_uuid("table/DimGeography"),
                "columns": [
                    col("GeographyKey", "int64", hidden=True, is_key=True),
                    col("Country", "string", data_cat="Country"),
                    col("Region", "string"),
                    col("State", "string", data_cat="StateOrProvince"),
                    col("City", "string", data_cat="City"),
                    col("Postal Code", "string", data_cat="PostalCode"),
                ],
                "hierarchies": [{
                    "name": "Geography Hierarchy",
                    "lineageTag": det_uuid("hier/Geography"),
                    "levels": [
                        {"name": "Country", "ordinal": 0, "column": "Country", "lineageTag": det_uuid("lvl/Geo/Country")},
                        {"name": "Region", "ordinal": 1, "column": "Region", "lineageTag": det_uuid("lvl/Geo/Region")},
                        {"name": "State", "ordinal": 2, "column": "State", "lineageTag": det_uuid("lvl/Geo/State")},
                        {"name": "City", "ordinal": 3, "column": "City", "lineageTag": det_uuid("lvl/Geo/City")},
                        {"name": "Postal Code", "ordinal": 4, "column": "Postal Code", "lineageTag": det_uuid("lvl/Geo/Zip")},
                    ],
                }],
                "partitions": [{
                    "name": "DimGeography",
                    "mode": "import",
                    "source": {"type": "m", "expression": read_m_lines("DimGeography.m")},
                }],
            },
            {
                "name": "_Measures",
                "lineageTag": det_uuid("table/_Measures"),
                "columns": [col("_Placeholder", "string", hidden=True)],
                "measures": measures_list,
                "partitions": [{
                    "name": "_Measures",
                    "mode": "import",
                    "source": {
                        "type": "m",
                        "expression": [
                            "let",
                            '    Source = #table({"_Placeholder"}, {{null}})',
                            "in",
                            "    Source",
                        ],
                    },
                }],
            },
        ],
        "relationships": [
            {
                "name": det_uuid("rel/FactSales_OrderDate_DimDate"),
                "fromTable": "FactSales", "fromColumn": "Order Date",
                "toTable": "DimDate", "toColumn": "Date",
                "crossFilteringBehavior": "oneDirection", "isActive": True,
            },
            {
                "name": det_uuid("rel/FactSales_ShipDate_DimDate"),
                "fromTable": "FactSales", "fromColumn": "Ship Date",
                "toTable": "DimDate", "toColumn": "Date",
                "crossFilteringBehavior": "oneDirection", "isActive": False,
            },
            {
                "name": det_uuid("rel/FactSales_ProductKey_DimProduct"),
                "fromTable": "FactSales", "fromColumn": "ProductKey",
                "toTable": "DimProduct", "toColumn": "ProductKey",
                "crossFilteringBehavior": "oneDirection", "isActive": True,
            },
            {
                "name": det_uuid("rel/FactSales_CustomerID_DimCustomer"),
                "fromTable": "FactSales", "fromColumn": "Customer ID",
                "toTable": "DimCustomer", "toColumn": "Customer ID",
                "crossFilteringBehavior": "oneDirection", "isActive": True,
            },
            {
                "name": det_uuid("rel/FactSales_GeographyKey_DimGeography"),
                "fromTable": "FactSales", "fromColumn": "GeographyKey",
                "toTable": "DimGeography", "toColumn": "GeographyKey",
                "crossFilteringBehavior": "oneDirection", "isActive": True,
            },
        ],
    },
}

# =============================================================================
# 2. REPORT VISUAL BUILDERS (PBIR-Legacy v1.0 report.json)
# =============================================================================
ALIAS = {
    "FactSales": "f",
    "DimDate": "d",
    "DimProduct": "p",
    "DimCustomer": "c",
    "DimGeography": "g",
    "_Measures": "m",
}


def pq_select_and_from(fields: list[tuple[str, str, str]], order_by=None):
    """
    fields: list of (kind, entity, prop) where kind in ("Column", "Measure")
    order_by: optional list of (direction, kind, entity, prop) where 1=Asc, 2=Desc
    """
    entities = []
    select = []
    seen_qrefs = set()
    for kind, ent, prop in fields:
        if ent not in entities:
            entities.append(ent)
        qref = f"{ent}.{prop}"
        if qref in seen_qrefs:
            continue
        seen_qrefs.add(qref)
        select.append({
            kind: {
                "Expression": {"SourceRef": {"Source": ALIAS[ent]}},
                "Property": prop,
            },
            "Name": qref,
        })
    pq = {
        "Version": 2,
        "From": [{"Name": ALIAS[e], "Entity": e, "Type": 0} for e in entities],
        "Select": select,
    }
    if order_by:
        pq["OrderBy"] = [
            {
                "Direction": d,
                "Expression": {
                    k: {"Expression": {"SourceRef": {"Source": ALIAS[e]}}, "Property": pr}
                },
            }
            for d, k, e, pr in order_by
        ]
    return pq


def make_vc(key, vtype, x, y, w, h, z, projections, fields, title=None,
            order_by=None, objects=None, vc_objects=None):
    sv = {
        "visualType": vtype,
        "projections": projections,
        "prototypeQuery": pq_select_and_from(fields, order_by),
        "drillFilterOtherVisuals": True,
    }
    if objects:
        sv["objects"] = objects
    vco = dict(vc_objects or {})
    if title is not None:
        vco["title"] = [{
            "properties": {
                "show": {"expr": {"Literal": {"Value": "true"}}},
                "text": {"expr": {"Literal": {"Value": f"'{title}'"}}},
            }
        }]
    if vco:
        sv["vcObjects"] = vco
    cfg = {
        "name": vis_id(key),
        "layouts": [{
            "id": 0,
            "position": {"x": x, "y": y, "z": z, "width": w, "height": h, "tabOrder": z},
        }],
        "singleVisual": sv,
    }
    return {
        "config": json.dumps(cfg),
        "filters": "[]",
        "height": float(h),
        "width": float(w),
        "x": float(x),
        "y": float(y),
        "z": float(z),
        "tabOrder": z,
    }


def make_banner(key, title_text, subtitle_text, z=100):
    cfg = {
        "name": vis_id(key),
        "layouts": [{
            "id": 0,
            "position": {"x": 0, "y": 0, "z": z, "width": 1280, "height": 54, "tabOrder": z},
        }],
        "singleVisual": {
            "visualType": "textbox",
            "drillFilterOtherVisuals": True,
            "objects": {
                "general": [{
                    "properties": {
                        "paragraphs": [
                            {
                                "textRuns": [{
                                    "value": title_text,
                                    "textStyle": {
                                        "fontWeight": "bold",
                                        "fontFamily": "Segoe UI",
                                        "fontSize": "14pt",
                                        "color": "#ffffff",
                                    },
                                }]
                            },
                            {
                                "textRuns": [{
                                    "value": subtitle_text,
                                    "textStyle": {
                                        "fontFamily": "Segoe UI",
                                        "fontSize": "9pt",
                                        "color": "#cbd5e1",
                                    },
                                }]
                            },
                        ]
                    }
                }]
            },
            "vcObjects": {
                "background": [{
                    "properties": {
                        "show": {"expr": {"Literal": {"Value": "true"}}},
                        "color": {"solid": {"color": {"expr": {"Literal": {"Value": "'#0F2942'"}}}}},
                        "transparency": {"expr": {"Literal": {"Value": "0D"}}},
                    }
                }],
                "border": [{"properties": {"show": {"expr": {"Literal": {"Value": "false"}}}}}],
                "dropShadow": [{"properties": {"show": {"expr": {"Literal": {"Value": "false"}}}}}],
            },
        },
    }
    return {
        "config": json.dumps(cfg),
        "filters": "[]",
        "height": 54.0,
        "width": 1280.0,
        "x": 0.0,
        "y": 0.0,
        "z": float(z),
        "tabOrder": z,
    }


def make_slicer(key, entity, prop, x, y, w, h, z):
    return make_vc(
        key, "slicer", x, y, w, h, z,
        projections={"Values": [{"queryRef": f"{entity}.{prop}", "active": True}]},
        fields=[("Column", entity, prop)],
        objects={
            "data": [{"properties": {"mode": {"expr": {"Literal": {"Value": "'Dropdown'"}}}}}],
            "header": [{"properties": {"show": {"expr": {"Literal": {"Value": "true"}}}}}],
        },
    )


def make_card(key, measure_name, x, y, w, h, z):
    return make_vc(
        key, "card", x, y, w, h, z,
        projections={"Values": [{"queryRef": f"_Measures.{measure_name}"}]},
        fields=[("Measure", "_Measures", measure_name)],
    )


# -----------------------------------------------------------------------------
# PAGE 1: EXECUTIVE OVERVIEW
# -----------------------------------------------------------------------------
p1_visuals = [
    make_banner(
        "p1_banner",
        "RETAIL SALES PERFORMANCE ANALYSIS  |  Executive Overview",
        "Rendimiento comercial global, evolucion mensual, regiones, categorias y segmentos (2014-2017)",
        z=100,
    ),
    make_slicer("p1_sl_year", "DimDate", "Year", 16, 62, 180, 48, 200),
    make_slicer("p1_sl_reg", "DimGeography", "Region", 206, 62, 200, 48, 300),
    make_slicer("p1_sl_cat", "DimProduct", "Category", 416, 62, 220, 48, 400),
    make_slicer("p1_sl_seg", "DimCustomer", "Segment", 646, 62, 200, 48, 500),

    make_card("p1_kpi_sales", "Total Sales", 16, 118, 240, 86, 600),
    make_card("p1_kpi_profit", "Total Profit", 268, 118, 240, 86, 700),
    make_card("p1_kpi_margin", "Profit Margin", 520, 118, 240, 86, 800),
    make_card("p1_kpi_orders", "Total Orders", 772, 118, 240, 86, 900),
    make_card("p1_kpi_cust", "Total Customers", 1024, 118, 240, 86, 1000),

    make_vc(
        "p1_line_monthly", "lineChart", 16, 214, 780, 244, 1100,
        projections={
            "Category": [{"queryRef": "DimDate.Year Month", "active": True}],
            "Y": [{"queryRef": "_Measures.Total Sales"}],
            "Tooltips": [
                {"queryRef": "_Measures.Total Profit"},
                {"queryRef": "_Measures.Monthly Sales Growth"},
            ],
        },
        fields=[
            ("Column", "DimDate", "Year Month"),
            ("Measure", "_Measures", "Total Sales"),
            ("Measure", "_Measures", "Total Profit"),
            ("Measure", "_Measures", "Monthly Sales Growth"),
        ],
        order_by=[(1, "Column", "DimDate", "Year Month")],
        title="Evolucion Mensual de Ventas y Estacionalidad",
    ),
    make_vc(
        "p1_bar_region", "clusteredBarChart", 808, 214, 456, 244, 1200,
        projections={
            "Category": [{"queryRef": "DimGeography.Region", "active": True}],
            "Y": [{"queryRef": "_Measures.Total Sales"}],
            "Tooltips": [
                {"queryRef": "_Measures.Total Profit"},
                {"queryRef": "_Measures.Profit Margin"},
                {"queryRef": "_Measures.Average Discount"},
            ],
        },
        fields=[
            ("Column", "DimGeography", "Region"),
            ("Measure", "_Measures", "Total Sales"),
            ("Measure", "_Measures", "Total Profit"),
            ("Measure", "_Measures", "Profit Margin"),
            ("Measure", "_Measures", "Average Discount"),
        ],
        order_by=[(2, "Measure", "_Measures", "Total Sales")],
        title="Ventas por Region",
    ),
    make_vc(
        "p1_bar_cat", "clusteredBarChart", 16, 468, 690, 238, 1300,
        projections={
            "Category": [{"queryRef": "DimProduct.Category", "active": True}],
            "Y": [
                {"queryRef": "_Measures.Sales by Category"},
                {"queryRef": "_Measures.Profit by Category"},
            ],
            "Tooltips": [{"queryRef": "_Measures.Profit Margin"}],
        },
        fields=[
            ("Column", "DimProduct", "Category"),
            ("Measure", "_Measures", "Sales by Category"),
            ("Measure", "_Measures", "Profit by Category"),
            ("Measure", "_Measures", "Profit Margin"),
        ],
        order_by=[(2, "Measure", "_Measures", "Sales by Category")],
        title="Ventas y Ganancias por Categoria",
    ),
    make_vc(
        "p1_donut_seg", "donutChart", 718, 468, 546, 238, 1400,
        projections={
            "Category": [{"queryRef": "DimCustomer.Segment", "active": True}],
            "Y": [{"queryRef": "_Measures.Sales by Segment"}],
            "Tooltips": [
                {"queryRef": "_Measures.Profit Margin"},
                {"queryRef": "_Measures.Average Order Value"},
            ],
        },
        fields=[
            ("Column", "DimCustomer", "Segment"),
            ("Measure", "_Measures", "Sales by Segment"),
            ("Measure", "_Measures", "Profit Margin"),
            ("Measure", "_Measures", "Average Order Value"),
        ],
        title="Distribucion de Ventas por Segmento",
    ),
]

# -----------------------------------------------------------------------------
# PAGE 2: PRODUCT PERFORMANCE
# -----------------------------------------------------------------------------
p2_visuals = [
    make_banner(
        "p2_banner",
        "PRODUCT PERFORMANCE  |  Rentabilidad, Perdidas y Descuentos",
        "Top 10 productos por ventas y ganancias, productos deficitarios y dispersion Descuento vs. Margen",
        z=100,
    ),
    make_slicer("p2_sl_year", "DimDate", "Year", 16, 62, 180, 48, 200),
    make_slicer("p2_sl_cat", "DimProduct", "Category", 206, 62, 220, 48, 300),
    make_slicer("p2_sl_sub", "DimProduct", "Sub-Category", 436, 62, 230, 48, 400),
    make_slicer("p2_sl_reg", "DimGeography", "Region", 676, 62, 200, 48, 500),

    make_vc(
        "p2_top10_sales", "clusteredBarChart", 16, 118, 408, 292, 600,
        projections={
            "Category": [{"queryRef": "DimProduct.Product Name", "active": True}],
            "Y": [{"queryRef": "_Measures.Top 10 Products Sales"}],
            "Tooltips": [
                {"queryRef": "_Measures.Total Profit"},
                {"queryRef": "_Measures.Profit Margin"},
                {"queryRef": "_Measures.Average Discount"},
            ],
        },
        fields=[
            ("Column", "DimProduct", "Product Name"),
            ("Measure", "_Measures", "Top 10 Products Sales"),
            ("Measure", "_Measures", "Total Profit"),
            ("Measure", "_Measures", "Profit Margin"),
            ("Measure", "_Measures", "Average Discount"),
        ],
        order_by=[(2, "Measure", "_Measures", "Top 10 Products Sales")],
        title="Top 10 Productos por Ventas",
    ),
    make_vc(
        "p2_top10_profit", "clusteredBarChart", 436, 118, 408, 292, 700,
        projections={
            "Category": [{"queryRef": "DimProduct.Product Name", "active": True}],
            "Y": [{"queryRef": "_Measures.Top 10 Products Profit"}],
            "Tooltips": [
                {"queryRef": "_Measures.Total Sales"},
                {"queryRef": "_Measures.Profit Margin"},
            ],
        },
        fields=[
            ("Column", "DimProduct", "Product Name"),
            ("Measure", "_Measures", "Top 10 Products Profit"),
            ("Measure", "_Measures", "Total Sales"),
            ("Measure", "_Measures", "Profit Margin"),
        ],
        order_by=[(2, "Measure", "_Measures", "Top 10 Products Profit")],
        title="Top 10 Productos por Ganancias",
    ),
    make_vc(
        "p2_top10_loss", "clusteredBarChart", 856, 118, 408, 292, 800,
        projections={
            "Category": [{"queryRef": "DimProduct.Product Name", "active": True}],
            "Y": [{"queryRef": "_Measures.Top 10 Loss Products"}],
            "Tooltips": [
                {"queryRef": "_Measures.Total Sales"},
                {"queryRef": "_Measures.Average Discount"},
                {"queryRef": "_Measures.Profit Margin"},
            ],
        },
        fields=[
            ("Column", "DimProduct", "Product Name"),
            ("Measure", "_Measures", "Top 10 Loss Products"),
            ("Measure", "_Measures", "Total Sales"),
            ("Measure", "_Measures", "Average Discount"),
            ("Measure", "_Measures", "Profit Margin"),
        ],
        order_by=[(1, "Measure", "_Measures", "Top 10 Loss Products")],
        title="Top 10 Productos con Perdidas",
    ),
    make_vc(
        "p2_mtx_cat", "pivotTable", 16, 420, 616, 286, 900,
        projections={
            "Rows": [
                {"queryRef": "DimProduct.Category", "active": True},
                {"queryRef": "DimProduct.Sub-Category", "active": True},
            ],
            "Values": [
                {"queryRef": "_Measures.Total Sales"},
                {"queryRef": "_Measures.Total Profit"},
                {"queryRef": "_Measures.Profit Margin"},
                {"queryRef": "_Measures.Average Discount"},
            ],
        },
        fields=[
            ("Column", "DimProduct", "Category"),
            ("Column", "DimProduct", "Sub-Category"),
            ("Measure", "_Measures", "Total Sales"),
            ("Measure", "_Measures", "Total Profit"),
            ("Measure", "_Measures", "Profit Margin"),
            ("Measure", "_Measures", "Average Discount"),
        ],
        title="Ventas y Rentabilidad por Categoria y Subcategoria",
    ),
    make_vc(
        "p2_scatter_disc", "scatterChart", 644, 420, 620, 286, 1000,
        projections={
            "Category": [{"queryRef": "DimProduct.Sub-Category", "active": True}],
            "Series": [{"queryRef": "DimProduct.Category", "active": True}],
            "X": [{"queryRef": "_Measures.Average Discount"}],
            "Y": [{"queryRef": "_Measures.Profit Margin"}],
            "Size": [{"queryRef": "_Measures.Total Sales"}],
            "Tooltips": [{"queryRef": "_Measures.Total Profit"}],
        },
        fields=[
            ("Column", "DimProduct", "Sub-Category"),
            ("Column", "DimProduct", "Category"),
            ("Measure", "_Measures", "Average Discount"),
            ("Measure", "_Measures", "Profit Margin"),
            ("Measure", "_Measures", "Total Sales"),
            ("Measure", "_Measures", "Total Profit"),
        ],
        title="Relacion Descuentos vs. Rentabilidad y Ventas (por Subcategoria)",
    ),
]

# -----------------------------------------------------------------------------
# PAGE 3: CUSTOMER & REGIONAL ANALYSIS
# -----------------------------------------------------------------------------
p3_visuals = [
    make_banner(
        "p3_banner",
        "CUSTOMER & REGIONAL ANALYSIS  |  Clientes, Segmentos y Territorios",
        "Distribucion geografica, ganancias regionales, pedidos por segmento y Top 10 clientes",
        z=100,
    ),
    make_slicer("p3_sl_year", "DimDate", "Year", 16, 62, 180, 48, 200),
    make_slicer("p3_sl_reg", "DimGeography", "Region", 206, 62, 200, 48, 300),
    make_slicer("p3_sl_seg", "DimCustomer", "Segment", 416, 62, 220, 48, 400),

    make_vc(
        "p3_map_geo", "map", 16, 118, 456, 278, 500,
        projections={
            "Category": [{"queryRef": "DimGeography.State", "active": True}],
            "Series": [{"queryRef": "DimGeography.Region", "active": True}],
            "Size": [{"queryRef": "_Measures.Total Sales"}],
            "Tooltips": [
                {"queryRef": "_Measures.Total Profit"},
                {"queryRef": "_Measures.Profit Margin"},
                {"queryRef": "_Measures.Average Discount"},
            ],
        },
        fields=[
            ("Column", "DimGeography", "State"),
            ("Column", "DimGeography", "Region"),
            ("Measure", "_Measures", "Total Sales"),
            ("Measure", "_Measures", "Total Profit"),
            ("Measure", "_Measures", "Profit Margin"),
            ("Measure", "_Measures", "Average Discount"),
        ],
        title="Distribucion Geografica de Ventas por Estado",
    ),
    make_vc(
        "p3_col_reg_profit", "clusteredColumnChart", 484, 118, 376, 278, 600,
        projections={
            "Category": [{"queryRef": "DimGeography.Region", "active": True}],
            "Y": [{"queryRef": "_Measures.Total Profit"}],
            "Tooltips": [
                {"queryRef": "_Measures.Total Sales"},
                {"queryRef": "_Measures.Profit Margin"},
                {"queryRef": "_Measures.Average Discount"},
            ],
        },
        fields=[
            ("Column", "DimGeography", "Region"),
            ("Measure", "_Measures", "Total Profit"),
            ("Measure", "_Measures", "Total Sales"),
            ("Measure", "_Measures", "Profit Margin"),
            ("Measure", "_Measures", "Average Discount"),
        ],
        order_by=[(2, "Measure", "_Measures", "Total Profit")],
        title="Ganancias por Region",
    ),
    make_vc(
        "p3_bar_seg_ord", "clusteredBarChart", 872, 118, 392, 278, 700,
        projections={
            "Category": [{"queryRef": "DimCustomer.Segment", "active": True}],
            "Y": [{"queryRef": "_Measures.Total Orders"}],
            "Tooltips": [
                {"queryRef": "_Measures.Sales by Segment"},
                {"queryRef": "_Measures.Profit Margin"},
                {"queryRef": "_Measures.Average Order Value"},
            ],
        },
        fields=[
            ("Column", "DimCustomer", "Segment"),
            ("Measure", "_Measures", "Total Orders"),
            ("Measure", "_Measures", "Sales by Segment"),
            ("Measure", "_Measures", "Profit Margin"),
            ("Measure", "_Measures", "Average Order Value"),
        ],
        order_by=[(2, "Measure", "_Measures", "Total Orders")],
        title="Pedidos por Segmento",
    ),
    make_vc(
        "p3_tbl_top10_cust", "tableEx", 16, 406, 700, 300, 800,
        projections={
            "Values": [
                {"queryRef": "_Measures.Customer Ranking"},
                {"queryRef": "DimCustomer.Customer Name"},
                {"queryRef": "DimCustomer.Segment"},
                {"queryRef": "_Measures.Total Orders"},
                {"queryRef": "_Measures.Top 10 Customers Sales"},
                {"queryRef": "_Measures.Total Profit"},
                {"queryRef": "_Measures.Profit Margin"},
            ]
        },
        fields=[
            ("Measure", "_Measures", "Customer Ranking"),
            ("Column", "DimCustomer", "Customer Name"),
            ("Column", "DimCustomer", "Segment"),
            ("Measure", "_Measures", "Total Orders"),
            ("Measure", "_Measures", "Top 10 Customers Sales"),
            ("Measure", "_Measures", "Total Profit"),
            ("Measure", "_Measures", "Profit Margin"),
        ],
        order_by=[(2, "Measure", "_Measures", "Top 10 Customers Sales")],
        title="Top 10 Clientes por Ventas (con Rentabilidad)",
    ),
    make_vc(
        "p3_mtx_geo", "pivotTable", 728, 406, 536, 300, 900,
        projections={
            "Rows": [
                {"queryRef": "DimGeography.State", "active": True},
                {"queryRef": "DimGeography.City", "active": True},
            ],
            "Values": [
                {"queryRef": "_Measures.Total Sales"},
                {"queryRef": "_Measures.Total Profit"},
                {"queryRef": "_Measures.Profit Margin"},
                {"queryRef": "_Measures.Average Discount"},
            ],
        },
        fields=[
            ("Column", "DimGeography", "State"),
            ("Column", "DimGeography", "City"),
            ("Measure", "_Measures", "Total Sales"),
            ("Measure", "_Measures", "Total Profit"),
            ("Measure", "_Measures", "Profit Margin"),
            ("Measure", "_Measures", "Average Discount"),
        ],
        title="Ventas y Ganancias por Estado y Ciudad",
    ),
]

# -----------------------------------------------------------------------------
# PAGE 4 (HIDDEN): CUSTOMER DETAIL (DRILLTHROUGH)
# -----------------------------------------------------------------------------
p4_visuals = [
    make_banner(
        "p4_banner",
        "CUSTOMER DETAIL  |  Vista de Detalle de Cliente",
        "Agrega DimCustomer[Customer Name] al panel de Obtencion de detalles (Drillthrough) si deseas navegar desde Pagina 3",
        z=100,
    ),
    make_slicer("p4_sl_cust", "DimCustomer", "Customer Name", 16, 62, 320, 48, 200),
    make_card("p4_kpi_sales", "Total Sales", 16, 118, 300, 86, 300),
    make_card("p4_kpi_profit", "Total Profit", 332, 118, 300, 86, 400),
    make_card("p4_kpi_margin", "Profit Margin", 648, 118, 300, 86, 500),
    make_card("p4_kpi_orders", "Total Orders", 964, 118, 300, 86, 600),
    make_vc(
        "p4_tbl_orders", "tableEx", 16, 214, 1248, 492, 700,
        projections={
            "Values": [
                {"queryRef": "FactSales.Order ID"},
                {"queryRef": "DimDate.Date"},
                {"queryRef": "DimProduct.Category"},
                {"queryRef": "DimProduct.Sub-Category"},
                {"queryRef": "DimProduct.Product Name"},
                {"queryRef": "_Measures.Total Sales"},
                {"queryRef": "_Measures.Average Discount"},
                {"queryRef": "_Measures.Total Profit"},
            ]
        },
        fields=[
            ("Column", "FactSales", "Order ID"),
            ("Column", "DimDate", "Date"),
            ("Column", "DimProduct", "Category"),
            ("Column", "DimProduct", "Sub-Category"),
            ("Column", "DimProduct", "Product Name"),
            ("Measure", "_Measures", "Total Sales"),
            ("Measure", "_Measures", "Average Discount"),
            ("Measure", "_Measures", "Total Profit"),
        ],
        title="Historial Detallado de Pedidos",
    ),
]

# -----------------------------------------------------------------------------
# PAGE 5 (HIDDEN): REGIONAL DETAIL (DRILLTHROUGH)
# -----------------------------------------------------------------------------
p5_visuals = [
    make_banner(
        "p5_banner",
        "REGIONAL DETAIL  |  Vista de Detalle Territorial",
        "Desempeno granular por estado, ciudad y categoria",
        z=100,
    ),
    make_slicer("p5_sl_reg", "DimGeography", "Region", 16, 62, 220, 48, 200),
    make_slicer("p5_sl_st", "DimGeography", "State", 246, 62, 260, 48, 300),
    make_card("p5_kpi_sales", "Total Sales", 16, 118, 300, 86, 400),
    make_card("p5_kpi_profit", "Total Profit", 332, 118, 300, 86, 500),
    make_card("p5_kpi_margin", "Profit Margin", 648, 118, 300, 86, 600),
    make_card("p5_kpi_disc", "Average Discount", 964, 118, 300, 86, 700),
    make_vc(
        "p5_bar_cat", "clusteredBarChart", 16, 214, 520, 492, 800,
        projections={
            "Category": [{"queryRef": "DimProduct.Sub-Category", "active": True}],
            "Y": [{"queryRef": "_Measures.Total Profit"}],
            "Tooltips": [
                {"queryRef": "_Measures.Total Sales"},
                {"queryRef": "_Measures.Profit Margin"},
            ],
        },
        fields=[
            ("Column", "DimProduct", "Sub-Category"),
            ("Measure", "_Measures", "Total Profit"),
            ("Measure", "_Measures", "Total Sales"),
            ("Measure", "_Measures", "Profit Margin"),
        ],
        order_by=[(2, "Measure", "_Measures", "Total Profit")],
        title="Ganancia por Subcategoria en Territorio Seleccionado",
    ),
    make_vc(
        "p5_tbl_city", "tableEx", 548, 214, 716, 492, 900,
        projections={
            "Values": [
                {"queryRef": "DimGeography.State"},
                {"queryRef": "DimGeography.City"},
                {"queryRef": "_Measures.Total Orders"},
                {"queryRef": "_Measures.Total Sales"},
                {"queryRef": "_Measures.Total Profit"},
                {"queryRef": "_Measures.Profit Margin"},
                {"queryRef": "_Measures.Average Discount"},
            ]
        },
        fields=[
            ("Column", "DimGeography", "State"),
            ("Column", "DimGeography", "City"),
            ("Measure", "_Measures", "Total Orders"),
            ("Measure", "_Measures", "Total Sales"),
            ("Measure", "_Measures", "Total Profit"),
            ("Measure", "_Measures", "Profit Margin"),
            ("Measure", "_Measures", "Average Discount"),
        ],
        order_by=[(2, "Measure", "_Measures", "Total Sales")],
        title="Rendimiento Detallado por Estado y Ciudad",
    ),
]

# -----------------------------------------------------------------------------
# Assemble Report JSON & PBIP Pointer
# -----------------------------------------------------------------------------
shutil.copyfile(THEME_SRC, os.path.join(RES_DIR, "retail_corporate_theme.json"))

pbir = {
    "version": "1.0",
    "datasetReference": {
        "byPath": {"path": f"../{REPORT_NAME}.SemanticModel"},
        "byConnection": None,
    },
}

report_config = {
    "version": "5.53",
    "themeCollection": {
        "baseTheme": {"name": "CY24SU02", "version": "5.53", "type": 2},
        "customTheme": {"name": "retail_corporate_theme.json", "version": "5.53", "type": 1},
    },
    "activeSectionIndex": 0,
    "defaultDrillFilterOtherVisuals": True,
    "linguisticSchemaSyncVersion": 2,
    "settings": {
        "useNewFilterPaneExperience": True,
        "allowChangeFilterTypes": True,
        "useStylableVisualContainerHeader": True,
        "exportDataMode": 1,
    },
}


def make_section(sec_id, display_name, ordinal, visuals, hidden=False):
    cfg = {}
    if hidden:
        cfg["visibility"] = 1
    return {
        "config": json.dumps(cfg),
        "displayName": display_name,
        "displayOption": 1,
        "filters": "[]",
        "height": 720.0,
        "name": sec_id,
        "ordinal": ordinal,
        "visualContainers": visuals,
        "width": 1280.0,
    }


report_json = {
    "config": json.dumps(report_config),
    "layoutOptimization": 0,
    "resourcePackages": [
        {
            "resourcePackage": {
                "disabled": False,
                "items": [{"name": "CY24SU02", "path": "BaseThemes/CY24SU02.json", "type": 202}],
                "name": "SharedResources",
                "type": 2,
            }
        },
        {
            "resourcePackage": {
                "disabled": False,
                "items": [{"name": "retail_corporate_theme.json", "path": "retail_corporate_theme.json", "type": 201}],
                "name": "RegisteredResources",
                "type": 1,
            }
        },
    ],
    "sections": [
        make_section("ReportSectionExecutiveOverview", "Executive Overview", 0, p1_visuals, hidden=False),
        make_section("ReportSectionProductPerformance", "Product Performance", 1, p2_visuals, hidden=False),
        make_section("ReportSectionCustomerRegional", "Customer & Regional Analysis", 2, p3_visuals, hidden=False),
        make_section("ReportSectionCustomerDetail", "Customer Detail", 3, p4_visuals, hidden=True),
        make_section("ReportSectionRegionalDetail", "Regional Detail", 4, p5_visuals, hidden=True),
    ],
}

pbip = {
    "$schema": "https://developer.microsoft.com/json-schemas/fabric/pbip/pbipProperties/1.0.0/schema.json",
    "version": "1.0",
    "artifacts": [{"report": {"path": f"{REPORT_NAME}.Report"}}],
    "settings": {"enableAutoRecovery": True},
}


def write_json(path, obj):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(obj, f, indent=2, ensure_ascii=False)


write_json(PBIP_FILE, pbip)
write_json(os.path.join(SM_DIR, "definition.pbism"), pbism)
write_json(os.path.join(SM_DIR, "model.bim"), model_bim)
write_json(os.path.join(RPT_DIR, "definition.pbir"), pbir)
write_json(os.path.join(RPT_DIR, "report.json"), report_json)

# Validate outer and nested JSON strings in report.json & model.bim
with open(os.path.join(RPT_DIR, "report.json"), "r", encoding="utf-8") as f:
    rj = json.load(f)
json.loads(rj["config"])
total_vis = 0
for sec in rj["sections"]:
    json.loads(sec["config"])
    for vc in sec["visualContainers"]:
        json.loads(vc["config"])
        json.loads(vc["filters"])
        total_vis += 1
    print(f"Page '{sec['displayName']}': {len(sec['visualContainers'])} visuals OK")

with open(os.path.join(SM_DIR, "model.bim"), "r", encoding="utf-8") as f:
    mb = json.load(f)
print(f"\nALL VALIDATED! Total visuals: {total_vis} | Measures: {len(measures_list)} | Tables: {len(mb['model']['tables'])}")
