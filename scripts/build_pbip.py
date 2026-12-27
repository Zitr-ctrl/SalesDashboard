"""
Generates a Microsoft-spec Power BI Project (.pbip) in powerbi/:
  - powerbi/Retail_Sales_Dashboard.pbip
  - powerbi/Retail_Sales_Dashboard.SemanticModel/ (TMSL v1.0 model.bim)
  - powerbi/Retail_Sales_Dashboard.Report/        (PBIR-Legacy v1.0 report.json + corporate theme)

Reads the canonical Power Query M scripts from powerbi/power_query/ and theme JSON from
powerbi/theme/ so there is a single source of truth across the repository.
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
    """Deterministic UUIDv5 so regenerating the PBIP produces clean Git diffs."""
    return str(uuid.uuid5(uuid.NAMESPACE_URL, f"retail-sales-performance/{name}"))


def read_m_lines(filename: str) -> list[str]:
    path = os.path.join(PQ_DIR, filename)
    with open(path, "r", encoding="utf-8") as f:
        lines = f.read().splitlines()
    # Strip leading header comment lines so M expression starts cleanly at 'let'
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


# -----------------------------------------------------------------------------
# 1. Build Semantic Model (definition.pbism + model.bim)
# -----------------------------------------------------------------------------
pbism = {
    "version": "1.0",
    "settings": {},
}

# Parameter expression escaping backslashes for M string literal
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
        "    HASONEVALUE ( DimProduct[ProductKey] ) || HASONEVALUE ( DimProduct[Product Name] ),",
        "    RANKX (",
        "        ALLSELECTED ( DimProduct[ProductKey], DimProduct[Product Name] ),",
        "        [Total Sales],",
        "        ,",
        "        DESC,",
        "        Dense",
        "    )",
        ")",
    ], "#,0", "03. Product & Customer Analysis", "Dynamic sales rank across selected products."),
    meas("Customer Ranking", [
        "IF (",
        "    HASONEVALUE ( DimCustomer[Customer ID] ) || HASONEVALUE ( DimCustomer[Customer Name] ),",
        "    RANKX (",
        "        ALLSELECTED ( DimCustomer[Customer ID], DimCustomer[Customer Name] ),",
        "        [Total Sales],",
        "        ,",
        "        DESC,",
        "        Dense",
        "    )",
        ")",
    ], "#,0", "03. Product & Customer Analysis", "Dynamic sales rank across selected customers."),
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
        "dataAccessOptions": {
            "legacyRedirects": True,
            "returnErrorValuesAsNull": True,
        },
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
                "partitions": [
                    {
                        "name": "FactSales",
                        "mode": "import",
                        "source": {"type": "m", "expression": read_m_lines("FactSales.m")},
                    }
                ],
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
                "hierarchies": [
                    {
                        "name": "Calendar Hierarchy",
                        "lineageTag": det_uuid("hier/Calendar"),
                        "levels": [
                            {"name": "Year", "ordinal": 0, "column": "Year", "lineageTag": det_uuid("lvl/Cal/Year")},
                            {"name": "Quarter", "ordinal": 1, "column": "Quarter", "lineageTag": det_uuid("lvl/Cal/Quarter")},
                            {"name": "Month", "ordinal": 2, "column": "Month", "lineageTag": det_uuid("lvl/Cal/Month")},
                            {"name": "Date", "ordinal": 3, "column": "Date", "lineageTag": det_uuid("lvl/Cal/Date")},
                        ],
                    }
                ],
                "partitions": [
                    {
                        "name": "DimDate",
                        "mode": "import",
                        "source": {"type": "m", "expression": read_m_lines("DimDate.m")},
                    }
                ],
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
                "hierarchies": [
                    {
                        "name": "Product Hierarchy",
                        "lineageTag": det_uuid("hier/Product"),
                        "levels": [
                            {"name": "Category", "ordinal": 0, "column": "Category", "lineageTag": det_uuid("lvl/Prod/Cat")},
                            {"name": "Sub-Category", "ordinal": 1, "column": "Sub-Category", "lineageTag": det_uuid("lvl/Prod/Sub")},
                            {"name": "Product Name", "ordinal": 2, "column": "Product Name", "lineageTag": det_uuid("lvl/Prod/Name")},
                        ],
                    }
                ],
                "partitions": [
                    {
                        "name": "DimProduct",
                        "mode": "import",
                        "source": {"type": "m", "expression": read_m_lines("DimProduct.m")},
                    }
                ],
            },
            {
                "name": "DimCustomer",
                "lineageTag": det_uuid("table/DimCustomer"),
                "columns": [
                    col("Customer ID", "string", is_key=True),
                    col("Customer Name", "string"),
                    col("Segment", "string"),
                ],
                "partitions": [
                    {
                        "name": "DimCustomer",
                        "mode": "import",
                        "source": {"type": "m", "expression": read_m_lines("DimCustomer.m")},
                    }
                ],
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
                "hierarchies": [
                    {
                        "name": "Geography Hierarchy",
                        "lineageTag": det_uuid("hier/Geography"),
                        "levels": [
                            {"name": "Country", "ordinal": 0, "column": "Country", "lineageTag": det_uuid("lvl/Geo/Country")},
                            {"name": "Region", "ordinal": 1, "column": "Region", "lineageTag": det_uuid("lvl/Geo/Region")},
                            {"name": "State", "ordinal": 2, "column": "State", "lineageTag": det_uuid("lvl/Geo/State")},
                            {"name": "City", "ordinal": 3, "column": "City", "lineageTag": det_uuid("lvl/Geo/City")},
                            {"name": "Postal Code", "ordinal": 4, "column": "Postal Code", "lineageTag": det_uuid("lvl/Geo/Zip")},
                        ],
                    }
                ],
                "partitions": [
                    {
                        "name": "DimGeography",
                        "mode": "import",
                        "source": {"type": "m", "expression": read_m_lines("DimGeography.m")},
                    }
                ],
            },
            {
                "name": "_Measures",
                "lineageTag": det_uuid("table/_Measures"),
                "columns": [
                    col("_Placeholder", "string", hidden=True),
                ],
                "measures": measures_list,
                "partitions": [
                    {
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
                    }
                ],
            },
        ],
        "relationships": [
            {
                "name": det_uuid("rel/FactSales_OrderDate_DimDate"),
                "fromTable": "FactSales",
                "fromColumn": "Order Date",
                "toTable": "DimDate",
                "toColumn": "Date",
                "crossFilteringBehavior": "oneDirection",
                "isActive": True,
            },
            {
                "name": det_uuid("rel/FactSales_ShipDate_DimDate"),
                "fromTable": "FactSales",
                "fromColumn": "Ship Date",
                "toTable": "DimDate",
                "toColumn": "Date",
                "crossFilteringBehavior": "oneDirection",
                "isActive": False,
            },
            {
                "name": det_uuid("rel/FactSales_ProductKey_DimProduct"),
                "fromTable": "FactSales",
                "fromColumn": "ProductKey",
                "toTable": "DimProduct",
                "toColumn": "ProductKey",
                "crossFilteringBehavior": "oneDirection",
                "isActive": True,
            },
            {
                "name": det_uuid("rel/FactSales_CustomerID_DimCustomer"),
                "fromTable": "FactSales",
                "fromColumn": "Customer ID",
                "toTable": "DimCustomer",
                "toColumn": "Customer ID",
                "crossFilteringBehavior": "oneDirection",
                "isActive": True,
            },
            {
                "name": det_uuid("rel/FactSales_GeographyKey_DimGeography"),
                "fromTable": "FactSales",
                "fromColumn": "GeographyKey",
                "toTable": "DimGeography",
                "toColumn": "GeographyKey",
                "crossFilteringBehavior": "oneDirection",
                "isActive": True,
            },
        ],
    },
}

# -----------------------------------------------------------------------------
# 2. Build Report Layer (definition.pbir + report.json + theme resource)
# -----------------------------------------------------------------------------
shutil.copyfile(THEME_SRC, os.path.join(RES_DIR, "retail_corporate_theme.json"))

pbir = {
    "version": "1.0",
    "datasetReference": {
        "byPath": {
            "path": f"../{REPORT_NAME}.SemanticModel",
        },
        "byConnection": None,
    },
}

report_config = {
    "version": "5.53",
    "themeCollection": {
        "baseTheme": {
            "name": "CY24SU02",
            "version": "5.53",
            "type": 2,
        },
        "customTheme": {
            "name": "retail_corporate_theme.json",
            "version": "5.53",
            "type": 1,
        },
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


def make_section(sec_id, display_name, ordinal, hidden=False):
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
        "visualContainers": [],
        "width": 1280.0,
    }


report_json = {
    "config": json.dumps(report_config),
    "layoutOptimization": 0,
    "resourcePackages": [
        {
            "resourcePackage": {
                "disabled": False,
                "items": [
                    {
                        "name": "CY24SU02",
                        "path": "BaseThemes/CY24SU02.json",
                        "type": 202,
                    }
                ],
                "name": "SharedResources",
                "type": 2,
            }
        },
        {
            "resourcePackage": {
                "disabled": False,
                "items": [
                    {
                        "name": "retail_corporate_theme.json",
                        "path": "retail_corporate_theme.json",
                        "type": 201,
                    }
                ],
                "name": "RegisteredResources",
                "type": 1,
            }
        },
    ],
    "sections": [
        make_section("ReportSectionExecutiveOverview", "Executive Overview", 0, hidden=False),
        make_section("ReportSectionProductPerformance", "Product Performance", 1, hidden=False),
        make_section("ReportSectionCustomerRegional", "Customer & Regional Analysis", 2, hidden=False),
        make_section("ReportSectionCustomerDetail", "Customer Detail", 3, hidden=True),
        make_section("ReportSectionRegionalDetail", "Regional Detail", 4, hidden=True),
    ],
}

# -----------------------------------------------------------------------------
# 3. Root .pbip pointer file
# -----------------------------------------------------------------------------
pbip = {
    "$schema": "https://developer.microsoft.com/json-schemas/fabric/pbip/pbipProperties/1.0.0/schema.json",
    "version": "1.0",
    "artifacts": [
        {
            "report": {
                "path": f"{REPORT_NAME}.Report",
            }
        }
    ],
    "settings": {
        "enableAutoRecovery": True,
    },
}

# Write all files
def write_json(path, obj):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(obj, f, indent=2, ensure_ascii=False)

write_json(PBIP_FILE, pbip)
write_json(os.path.join(SM_DIR, "definition.pbism"), pbism)
write_json(os.path.join(SM_DIR, "model.bim"), model_bim)
write_json(os.path.join(RPT_DIR, "definition.pbir"), pbir)
write_json(os.path.join(RPT_DIR, "report.json"), report_json)

# Validate all written JSON files
files_to_check = [
    PBIP_FILE,
    os.path.join(SM_DIR, "definition.pbism"),
    os.path.join(SM_DIR, "model.bim"),
    os.path.join(RPT_DIR, "definition.pbir"),
    os.path.join(RPT_DIR, "report.json"),
    os.path.join(RES_DIR, "retail_corporate_theme.json"),
]
for fp in files_to_check:
    with open(fp, "r", encoding="utf-8") as f:
        json.load(f)
    print(f"OK JSON: {os.path.relpath(fp, PROJECT_ROOT)} ({os.path.getsize(fp):,} bytes)")

print(f"\nPBIP generated successfully! Measures count: {len(measures_list)} | Tables: {len(model_bim['model']['tables'])} | Relationships: {len(model_bim['model']['relationships'])}")
