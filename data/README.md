# Dataset Information & Data Governance

## Source

- **Dataset Name:** Sample Superstore (`Sample - Superstore.csv`)
- **Platform:** Kaggle — [Superstore Dataset Final](https://www.kaggle.com/datasets/vivek468/superstore-dataset-final) (originally derived from Tableau's Sample Superstore retail benchmark dataset)
- **Raw Volume:** 9,994 line-item records × 21 columns (2.29 MB, Windows-1252 encoded)
- **Cleaned Analytical Volume:** 9,993 line-item records across 5,009 unique orders, 793 customers, and 1,894 unique product records (January 2014 – December 2017 order dates; shipping dates through January 2018)

## Data Privacy & Distribution Policy

- Raw and processed CSV files (`data/raw/` and `data/processed/`) are excluded from Git version control via `.gitignore` to keep the repository lightweight and adhere to data-governance best practices (avoiding redistribution of third-party datasets or customer-like name fields).
- The dataset uses synthetic/benchmark retail data publicly distributed for educational and analytical portfolio purposes under Kaggle's dataset distribution terms. Please verify licensing terms directly on the Kaggle source page prior to commercial use.

## How to Reproduce Locally

1. Download `archive.zip` from Kaggle: https://www.kaggle.com/datasets/vivek468/superstore-dataset-final
2. Extract `Sample - Superstore.csv` into `data/raw/Sample - Superstore.csv`.
3. Choose either ETL path (both produce identical Star Schema tables):
   - **Power BI Desktop (Power Query):** Set the `pDataFilePath` parameter to your local `data/raw/Sample - Superstore.csv` and import the M scripts located in `powerbi/power_query/`.
   - **Python Reproducible Pipeline:** Run:
     ```bash
     python scripts/etl_and_validate.py
     ```
     This generates the five validated Star Schema tables in `data/processed/`:
     - `FactSales.csv` (9,993 rows)
     - `DimDate.csv` (1,826 rows)
     - `DimProduct.csv` (1,894 rows)
     - `DimCustomer.csv` (793 rows)
     - `DimGeography.csv` (632 rows)
