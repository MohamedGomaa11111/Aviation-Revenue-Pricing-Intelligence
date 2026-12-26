# Aviation Revenue & Pricing Intelligence (Q3 2026)

![Period](https://img.shields.io/badge/Data_Period-Q3_2026_(Jul--Sep)-0B132B?style=flat-square)
![Records](https://img.shields.io/badge/Records-38.9M_Tickets-1F4E78?style=flat-square)
![Python](https://img.shields.io/badge/Python-PyArrow_%7C_Pandas_%7C_scikit--learn-3776AB?style=flat-square&logo=python&logoColor=white)
![SQL Server](https://img.shields.io/badge/SQL_Server-Star_Schema_DW-CC2927?style=flat-square&logo=microsoftsqlserver&logoColor=white)
![Power BI](https://img.shields.io/badge/Power_BI-PBIP_%2F_TMDL_%7C_39_DAX_Measures-F2C811?style=flat-square&logo=powerbi&logoColor=0B132B)
![ML Model](https://img.shields.io/badge/ML_Holdout_R%C2%B2-0.8731-2E7D32?style=flat-square)

An end-to-end **Aviation Revenue & Pricing Intelligence** platform built on **38.9 million** U.S. commercial airline ticket records from **Q3 2026** (Bureau of Transportation Statistics DB1C survey). The project spans raw Parquet batch ETL, a **SQL Server Star Schema** data warehouse, a **leak-free `HistGradientBoostingRegressor`** pricing model identifying **$278.3M** in actionable revenue uplift, a **6-page 1920×1080 Power BI executive dashboard** (stored in version-control-friendly **PBIP/TMDL** format), and an **autonomous LinkedIn demo video recorder**.

---

## Executive Snapshot (Q3 2026)

| Metric | Value | Notes |
| --- | ---: | --- |
| **Total Revenue** | **$15.59B** | Base Fare: `$13.61B` (87.3%) · Taxes & Fees: `$1.97B` (12.7%) |
| **Total Tickets / Passengers** | **38,900,547** | Clean, validated records across Jul–Sep 2026 |
| **Passenger-Weighted Avg Fare** | **$400.68** | Computed as `SUM(Total_Revenue) / SUM(Total_Passengers)` |
| **Active Airlines** | **69** | Modeled in `dbo.Dim_Airlines` |
| **Active Airports** | **670** | `665` origins · `661` destinations (enriched with lat/lon) |
| **Unique Routes** | **9,444** | Directional airport-pair corridors (`Origin-Dest`) |
| **ML Fair-Fare Accuracy (R²)** | **0.8731** | Passenger-weighted 80/20 holdout (`MAE = $48.00`, `RMSE = $74.43`) |
| **Est. Revenue Uplift Potential** | **$278.34M** | Across `2,068` underpriced Route × Airline pairs (`≥ 100` pax, `≤ -10%` gap) |

---

## End-to-End Architecture

```mermaid
flowchart LR
    A["BTS DB1C Raw Data<br/>3 Monthly Parquet Files<br/>288 Columns"] --> B["Python Batch ETL<br/>PyArrow & Pandas<br/>500k-Row Chunks"]
    B --> C["Cleaned Fact CSV<br/>38.9M Rows · 3.90 GB<br/>20 Cols + 3 Features"]
    C --> D["SQL Server DW<br/>Aviation_Pricing_DW<br/>Star Schema & Summary"]
    D --> E["ML Pricing Pipeline<br/>TargetEncoder + HGBR<br/>80/20 Holdout Split"]
    E --> D
    D --> F["Power BI Dashboard<br/>PBIP / TMDL · 6 Pages<br/>39 DAX Measures"]
    F --> G["Demo Automation<br/>UI Automation + FFmpeg<br/>1080p LinkedIn MP4"]
```

### Pipeline Stages

1. **Data Ingestion & Batch ETL** (`02_python_etl/02_etl_q3_2026.ipynb`)
   - Reads 3 monthly **U.S. BTS DB1C** Parquet files (`2026-07`, `2026-08`, `2026-09`) in **500,000-row** streaming batches via `pyarrow.parquet` to keep memory usage bounded.
   - Projects **20 analytical columns** out of 288 raw columns.
   - Filters out null `Apt_1`, `TotalAmt`, or `NumPax` records and removes non-positive fares or passenger counts.
   - Engineers 3 pricing features: `BaseFare`, `FarePerPax`, and `Route_Key`.
   - Runs a chunked post-load DQ audit (`0` negative `BaseFare` rows, column null profile, and fare range verification: `$0.01` to `$34,454.97`).

2. **SQL Server Star Schema Warehouse** (`03_sql_warehouse/`)
   - Loads `38,900,547` clean records into `dbo.Fact_Tickets_Raw` (dropping the 100%-NULL `LastApt` column).
   - Builds primary-keyed dimension tables: `Dim_Airlines` (`69`), `Dim_Airports` (`670`), and `Dim_Routes` (`9,444`).
   - Aggregates transactions through `dbo.vw_Fact_Tickets_Summary` and materializes `dbo.Fact_Tickets_Summary` (**`399,618` rows** — a **99.0% row reduction**) for sub-second Power BI import and ML training.
   - Executes automated SQL data quality checks (`04_data_quality_checks.sql`) for duplicate routes, bad revenue, missing distance, and `< $10` proration anomalies.

3. **Machine Learning Fare Prediction** (`02_python_etl/ml_fare_prediction.py`)
   - Trains a **leak-free `scikit-learn` `Pipeline`** combining 5-fold `TargetEncoder` (for categorical route/carrier/window features) with `HistGradientBoostingRegressor`.
   - Uses a strict **80/20 train-test split** (`308,809` train / `77,203` test rows; `386,012` valid records covering `38,752,213` passengers).
   - Caps extreme luxury outliers at the **99.5th percentile on `y_train` only** to stabilize squared-error loss, while evaluating strictly against **uncapped `y_test`**.
   - Computes holdout **permutation feature importance** (25,000-row sample, 5 repeats, weighted R² drop).
   - Scores `22,002` Route × Airline pairs, flags actionable pricing gaps (`≥ 100` pax, `±10%` band around predicted fair fare), and writes `ML_Fare_Predictions`, `ML_Model_Metrics`, and `ML_Feature_Importance` directly back to SQL Server.

4. **Interactive Power BI Dashboard** (`04_powerbi_dashboard/`)
   - Delivered in both binary (`.pbix`) and Git-friendly **Power BI Project (`.pbip` / TMDL)** formats.
   - **6 custom 1920×1080 pages** with **59 visuals** and **39 DAX measures** organized across 5 display folders (including custom HTML executive KPI strips, animated cover, and route command card).
   - Uses role-playing airport analysis via an **inactive relationship** (`Dest_Apt → Dim_Airports[Airport_Code]`) activated dynamically with `USERELATIONSHIP()`.

5. **Automated Demo Video Production** (`05_docs_assets/`)
   - Autonomous Windows UI Automation recorder (`auto_record_powerbi_linkedin.py`) that locates Power BI Desktop tabs, captures 1080p 30fps video via `ffmpeg`, and composites Dark Navy (`#0B132B`) & Gold (`#F4C430`) lower-third captions.
   - Standalone post-processor (`build_linkedin_demo.py`) for captioning any manual screen recording.

---

## Key Business Insights (Q3 2026)

### Monthly Performance Trend

| Month | Passengers | Revenue | Weighted Avg Fare |
| --- | ---: | ---: | ---: |
| **July 2026** | 14,280,386 | $5.76B | $403.50 |
| **August 2026** | 12,592,838 | $4.87B | $386.85 |
| **September 2026** | 12,027,323 | $4.95B | $411.79 |

### Trip Type Economics

| Trip Type | Passengers | Share | Revenue | Revenue Share | Avg Fare |
| --- | ---: | ---: | ---: | ---: | ---: |
| **Connecting (`2+` Segments)** | 26,732,704 | 68.7% | $12.55B | 80.5% | $469.56 |
| **Direct (`1` Segment)** | 12,167,843 | 31.3% | $3.03B | 19.5% | $249.34 |

### Purchase Window Elasticity

| Code | Booking Window | Passengers | Share | Revenue | Avg Fare |
| --- | --- | ---: | ---: | ---: | ---: |
| `21AP` | 0–21 Days (Close-in) | 18,606,261 | 47.8% | $8.32B | **$447.38** |
| `2290` | 22–90 Days (Standard) | 16,093,391 | 41.4% | $5.67B | **$352.23** |
| `91UP` | 91+ Days (Early) | 4,196,372 | 10.8% | $1.59B | **$379.69** |
| `21UP` | 21+ Days – LF | 4,523 | <0.1% | $0.54M | $118.82 |

> Close-in bookings (`21AP`) carry a **+$95.15 (+27.0%) fare premium** over standard 22–90 day bookings (`2290`), driving **53.4%** of total Q3 revenue.

### Top 5 Airlines by Revenue

| Carrier | Passengers | Revenue | Weighted Avg Fare |
| --- | ---: | ---: | ---: |
| **DL** | 7,644,914 | $3.75B | $490.52 |
| **AA** | 7,627,174 | $3.53B | $462.26 |
| **UA** | 6,473,591 | $3.08B | $476.50 |
| **WN** | **8,102,262** | $2.66B | $328.74 |
| **AS** | 2,673,047 | $1.21B | $451.62 |

### Top 5 Corridors by Revenue & Top 5 Origin Hubs by Volume

| Rank | Top Route | Pax | Revenue | Avg Fare | Top Origin Hub | Pax | Revenue |
| :---: | --- | ---: | ---: | ---: | --- | ---: | ---: |
| 1 | `LAX-JFK` | 94,846 | $70.89M | $747.44 | `LAX` | 1,324,717 | $591.12M |
| 2 | `JFK-LAX` | 89,919 | $65.07M | $723.67 | `ORD` | 1,265,590 | $462.40M |
| 3 | `JFK-SFO` | 69,203 | $50.03M | $723.00 | `DEN` | 1,218,131 | $440.03M |
| 4 | `SFO-JFK` | 65,913 | $41.93M | $636.20 | `ATL` | 1,211,321 | $504.42M |
| 5 | `SFO-EWR` | 46,223 | $41.68M | $901.76 | `DFW` | 1,083,353 | $482.71M |

---

## Machine Learning: Fair-Fare Model & Uplift Opportunities

### Model Specification & Holdout Performance

- **Algorithm:** `HistGradientBoostingRegressor` (`loss='squared_error'`, `learning_rate=0.06`, `max_iter=300`, `max_leaf_nodes=63`, `min_samples_leaf=30`, `l2_regularization=1.0`, early stopping enabled)
- **Encoding:** 5-fold `TargetEncoder(smooth='auto')` inside a `ColumnTransformer` + `Pipeline`
- **Features (6):** `Avg_Distance`, `Purchase_Window`, `Airline_Code`, `CouponSeg`, `Origin_Apt`, `Dest_Apt`
- **Sample Weighting:** Weighted by `Total_Passengers` during both training and primary evaluation

| Evaluation Basis | R² Score | MAE (USD) | RMSE (USD) | Split |
| --- | ---: | ---: | ---: | --- |
| **Passenger-Weighted (Primary)** | **0.8731** | **$48.00** | **$74.43** | 80/20 Holdout (`77,203` rows, uncapped `y_test`) |
| Unweighted (Row-Level) | 0.5396 | $126.42 | $263.21 | 80/20 Holdout (`77,203` rows, uncapped `y_test`) |

### Permutation Feature Importance (Holdout Weighted R² Drop)

| Rank | Feature | Importance Share | Raw ΔR² (± Std) |
| :---: | --- | ---: | ---: |
| 1 | **Coupon Segments** (`CouponSeg`) | **52.1%** | 1.3416 ± 0.0459 |
| 2 | **Airline Carrier** (`Airline_Code`) | **17.4%** | 0.4476 ± 0.0188 |
| 3 | **Flight Distance (mi)** (`Avg_Distance`) | **14.5%** | 0.3730 ± 0.0109 |
| 4 | **Purchase Window** (`Purchase_Window`) | **9.9%** | 0.2549 ± 0.0097 |
| 5 | **Origin Airport** (`Origin_Apt`) | **3.1%** | 0.0795 ± 0.0071 |
| 6 | **Destination Airport** (`Dest_Apt`) | **3.0%** | 0.0779 ± 0.0038 |

### Pricing Status Segmentation (`22,002` Route × Airline Pairs)

| Pricing Status | Route × Airline Pairs | Passengers | Est. Revenue Uplift |
| --- | ---: | ---: | ---: |
| **Underpriced - Uplift Opportunity** (`≤ -10%`, `≥ 100` pax) | **2,068** | 5,391,853 | **$278,342,803.55** |
| Fairly Priced (`-10%` to `+10%`, `≥ 100` pax) | 5,916 | 28,777,069 | $0.00 |
| Overpriced - Yield Risk (`≥ +10%`, `≥ 100` pax) | 2,315 | 4,455,923 | $0.00 |
| Low Volume (`< 100` pax) | 11,703 | 127,368 | $0.00 |

### Top 5 Underpriced Revenue Uplift Opportunities

| Route | Carrier | Passengers | Actual Avg Fare | Predicted Fair Fare | Pricing Gap | Est. Uplift |
| --- | :---: | ---: | ---: | ---: | ---: | ---: |
| `SFO-DFW` | `AA` | 24,975 | $451.40 | $533.40 | -$82.00 (-15.4%) | **$2,047,950** |
| `SFO-MSP` | `DL` | 11,511 | $549.55 | $684.26 | -$134.71 (-19.7%) | **$1,550,647** |
| `SFO-JFK` | `AS` | 13,718 | $518.71 | $624.26 | -$105.55 (-16.9%) | **$1,447,935** |
| `SFO-LAX` | `DL` | 17,255 | $229.62 | $308.68 | -$79.06 (-25.6%) | **$1,364,180** |
| `ORD-LGA` | `DL` | 16,600 | $259.62 | $340.16 | -$80.54 (-23.7%) | **$1,336,964** |

---

## Data Warehouse Schema

```mermaid
erDiagram
    Dim_Airlines ||--o{ Fact_Tickets_Summary : "Airline_Code"
    Dim_Routes ||--o{ Fact_Tickets_Summary : "Route_Key"
    Dim_Airports ||--o{ Fact_Tickets_Summary : "Origin_Apt (active)"
    Dim_Airports ||--o{ Fact_Tickets_Summary : "Dest_Apt (inactive)"
    Dim_Month ||--o{ Fact_Tickets_Summary : "RpMonth"
    Dim_Routes ||--o{ ML_Fare_Predictions : "Route_Key"
    Dim_Airlines ||--o{ ML_Fare_Predictions : "Airline_Code"
```

| SQL / Model Table | Rows | Layer | Description |
| --- | ---: | --- | --- |
| `dbo.Fact_Tickets_Raw` | 38,900,547 | Staging / Raw Fact | Cleaned Q3 2026 ticket records (`LastApt` dropped) |
| `dbo.Fact_Tickets_Summary` | 399,618 | Serving Fact | Materialized aggregate by Month × Airline × Route × Window × Segment |
| `dbo.Dim_Airlines` | 69 | Dimension | Reporting carrier codes (`PK: Airline_Code`) |
| `dbo.Dim_Airports` | 670 | Dimension | Airport codes (`PK: Airport_Code`); geo-enriched in Power BI |
| `dbo.Dim_Routes` | 9,444 | Dimension | Directional `Origin_Apt`–`Dest_Apt` route pairs |
| `Dim_Month` | 3 | Dimension (Power BI) | July, August, September 2026 calendar lookup |
| `dbo.ML_Fare_Predictions` | 22,002 | ML Serving | Route × Airline fair-fare scores, gaps, status & uplift |
| `dbo.ML_Model_Metrics` | 8 | ML Monitoring | Weighted & unweighted holdout metrics + uplift KPIs |
| `dbo.ML_Feature_Importance` | 6 | ML Explainability | Ranked permutation feature importance scores |
| `_Measures` | 39 measures | Semantic Layer | Organized DAX KPIs and executive HTML visuals |

---

## Power BI Dashboard Pages (1920×1080)

| # | Page | Visuals | Highlights |
| :---: | --- | :---: | --- |
| 1 | **Home** | 1 | Custom animated executive cover (`HTML_Aviation_Cover`) with live Q3 2026 headline KPIs |
| 2 | **Executive Overview** | 13 | `$15.59B` revenue, `38.9M` passengers, monthly trends, carrier share & insight banner |
| 3 | **Pricing & Booking Window** | 13 | Fare yield dynamics, `21AP`/`2290`/`91UP` elasticity, tax vs. base fare split & trip type |
| 4 | **Route & Airport Performance** | 11 | Top corridors, origin/destination hub analysis (via `USERELATIONSHIP`), and `HTML_Route_Command` card |
| 5 | **Geographic Network** | 10 | U.S. hub-to-hub geospatial density & regional revenue mapping using enriched lat/lon coordinates |
| 6 | **ML Pricing Intelligence** | 11 | Model R²/MAE/RMSE strips, feature importance, underpriced vs. overpriced matrix & `$278.3M` uplift targets |

**DAX Measure Folders (39 total):**
- `01. Core Financials` (5) — Total Revenue, Base Fare, Taxes, Passengers, Tickets
- `02. Pricing & Yield` (6) — Weighted Avg Fare, Tax %, Base Fare %, Avg Fare (Excl. `<$10`), Valid Avg Distance, Revenue per Mile
- `03. Network & Airports` (7) — Dest Airport Revenue/Passengers (`USERELATIONSHIP`), Direct vs. Connecting shares, Active Routes & Origin Airports
- `04. ML Pricing` (11) — R², MAE, RMSE, Est. Revenue Uplift Potential, Actual vs. Predicted Avg Fare, Pricing Gap ($ / %), Underpriced Pairs
- `05. Executive HTML Suite` (8) + 2 custom HTML visuals (`HTML_Aviation_Cover`, `HTML_Route_Command`)

---

## Project Structure

```text
Aviation-Revenue-Pricing-Intelligence/
├── 01_raw_data/
│   ├── DB1C.PUBLIC.202607.REL01.15OCT2026.parquet    # Jul 2026 raw BTS DB1C (~328.8 MB)
│   ├── DB1C.PUBLIC.202608.REL02.17NOV2026.parquet    # Aug 2026 raw BTS DB1C (~290.1 MB)
│   ├── DB1C.PUBLIC.202609.REL01.15DEC2026.parquet    # Sep 2026 raw BTS DB1C (~283.9 MB)
│   └── DB1C_Description_for_Bookstore.pdf            # Official DB1C data dictionary
├── 02_python_etl/
│   ├── 02_etl_q3_2026.ipynb                          # Batch ETL & DQ audit notebook
│   ├── ml_fare_prediction.py                         # Leak-free HGBR pricing pipeline
│   ├── columns_list.txt                              # Full 288-column source reference
│   └── cleaned_data/
│       └── Fact_Tickets_Q3_2026.csv                  # 38.9M cleaned rows (~3.90 GB)
├── 03_sql_warehouse/
│   ├── 02_star_schema.sql                            # Drop LastApt & build Dim tables w/ PKs
│   ├── 03_summary_view.sql                           # Aggregate view vw_Fact_Tickets_Summary
│   ├── 04_data_quality_checks.sql                    # Duplicate route & anomaly audit queries
│   └── 5_fact_summary_table.sql                      # Materialize Fact_Tickets_Summary
├── 04_powerbi_dashboard/
│   ├── Aviation_Pricing_Q3_2026.pbip                 # Power BI Project entry file
│   ├── Aviation_Pricing_Q3_2026.pbix                 # Standalone Power BI workbook
│   ├── Aviation_Pricing_Q3_2026.Report/              # 6-page report JSON definitions
│   └── Aviation_Pricing_Q3_2026.SemanticModel/       # TMDL schema, relationships & DAX
├── 05_docs_assets/
│   ├── auto_record_powerbi_linkedin.py               # Autonomous UIA + FFmpeg demo recorder
│   ├── build_linkedin_demo.py                        # Lower-third caption compositor (1080p)
│   ├── pbi_tabs_calibration.json                     # Optional tab coordinate calibration
│   ├── RUN_AUTO_RECORD.bat                           # One-click automated recording launcher
│   ├── RUN_CAPTION_MY_RECORDING.bat                  # One-click captioning launcher
│   └── Aviation_Pricing_LinkedIn_Demo.mp4            # LinkedIn-ready walkthrough video
└── README.md
```

---

## How to Reproduce Locally

### Prerequisites

- **Python 3.10+** with `pandas`, `pyarrow`, `numpy`, `scikit-learn`, `pyodbc`, `sqlalchemy`
- **Video tooling (optional):** `pillow`, `imageio-ffmpeg` (for `05_docs_assets/` demo automation)
- **Microsoft SQL Server** (Express or Developer Edition) + **ODBC Driver 18 for SQL Server**
- **Power BI Desktop** (with **PBIP** preview/standard support for opening `.pbip`, or open `.pbix` directly)

### Step-by-Step Setup

1. **Install Python dependencies**
   ```powershell
   pip install pandas pyarrow numpy scikit-learn pyodbc sqlalchemy pillow imageio-ffmpeg
   ```

2. **Place raw Q3 2026 BTS DB1C Parquet files** inside `01_raw_data/` and run `02_python_etl/02_etl_q3_2026.ipynb` to generate `02_python_etl/cleaned_data/Fact_Tickets_Q3_2026.csv` (`38,900,547` rows).

3. **Build the SQL Server Warehouse (`Aviation_Pricing_DW`)**
   - Bulk-load `Fact_Tickets_Q3_2026.csv` into `dbo.Fact_Tickets_Raw` (e.g., via SSMS Import Wizard / `BULK INSERT` / `bcp`).
   - Run the warehouse scripts in order:
     1. `03_sql_warehouse/02_star_schema.sql`
     2. `03_sql_warehouse/03_summary_view.sql`
     3. `03_sql_warehouse/04_data_quality_checks.sql`
     4. `03_sql_warehouse/5_fact_summary_table.sql`

4. **Train & Score the ML Fare Prediction Model**
   - Update `SERVER` in `02_python_etl/ml_fare_prediction.py` (currently `DESKTOP-M66E32B\SQLEXPRESS`) to match your local SQL Server instance.
   - Run:
     ```powershell
     python 02_python_etl/ml_fare_prediction.py
     ```
   - This writes `dbo.ML_Fare_Predictions`, `dbo.ML_Model_Metrics`, and `dbo.ML_Feature_Importance` back to `Aviation_Pricing_DW`.

5. **Open the Power BI Dashboard**
   - Open `04_powerbi_dashboard/Aviation_Pricing_Q3_2026.pbip` (or `.pbix`) in Power BI Desktop.
   - Update the SQL Server data source connection string if refreshing against your own instance.

6. **Record / Caption the LinkedIn Demo Video (Optional)**
   - Double-click `05_docs_assets/RUN_AUTO_RECORD.bat` while Power BI Desktop is open on `Home`, or pass any existing recording to:
     ```powershell
     python 05_docs_assets/build_linkedin_demo.py "C:\path\to\dashboard_raw.mp4"
     ```

---

## Data Quality & Engineering Notes

- **`LastApt` 100% Null Handling:** During ETL auditing, `LastApt` was NULL across all `38,900,547` rows; `Route_Key` gracefully fell back to `Apt_1-Apt_2` (first coupon origin-to-arrival airport), and `LastApt` was dropped in SQL Server to conserve storage.
- **Line-Ending Cleanup (`\r`/`\n`):** `Route_Key` values are trimmed and cleaned (`REPLACE` in SQL, `Text.Trim(Text.Clean(_))` in Power Query) before joins to guarantee 100% referential matching across fact, dimension, and ML tables.
- **Anomaly & Missing-Distance Filtering:** `04_data_quality_checks.sql` identified `0` bad-revenue rows, `951` rows with missing/zero `Avg_Distance`, and `12,670` summary rows with `< $10` average fares (proration / tax-only artifacts). These are excluded during ML training and flagged in DAX via `Avg Fare (Excl. <$10)` and `Avg Distance (Valid)`.
- **Large Files Notice:** Raw `.zip`/`.parquet` files, `Fact_Tickets_Q3_2026.csv` (`3.90 GB`), and Power BI `.pbi/cache.abf` / `localSettings.json` are heavy local artifacts (see `04_powerbi_dashboard/.gitignore`). When publishing to GitHub, exclude `01_raw_data/` archives and `02_python_etl/cleaned_data/` CSVs or host them externally / via Git LFS.
