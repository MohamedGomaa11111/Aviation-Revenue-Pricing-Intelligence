# Aviation Revenue & Pricing Intelligence (Q3 2026)

![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)
![PyArrow](https://img.shields.io/badge/PyArrow-Batch_ETL-0B132B?style=for-the-badge&logo=apache&logoColor=white)
![SQL Server](https://img.shields.io/badge/SQL_Server-Star_Schema_DW-CC2927?style=for-the-badge&logo=microsoftsqlserver&logoColor=white)
![Power BI](https://img.shields.io/badge/Power_BI-PBIP_%2F_TMDL-F2C811?style=for-the-badge&logo=powerbi&logoColor=0B132B)
![Scikit-Learn](https://img.shields.io/badge/Scikit--Learn-HGBR_Pricing_ML-F7931E?style=for-the-badge&logo=scikitlearn&logoColor=white)

![Data Period](https://img.shields.io/badge/Period-Q3_2026_(Jul--Sep)-1F4E78?style=flat-square)
![Records](https://img.shields.io/badge/Dataset-38.9M_Tickets-1F4E78?style=flat-square)
![ML R²](https://img.shields.io/badge/Holdout_R%C2%B2-0.8731-2E7D32?style=flat-square)
![Uplift](https://img.shields.io/badge/Revenue_Uplift-%24278.34M-F4C430?style=flat-square&labelColor=0B132B)

An end-to-end **commercial aviation revenue & pricing intelligence platform** engineered on **38.9 million** U.S. airline ticket records (**Q3 2026 BTS DB1C**). It unifies high-volume batch ETL, a **SQL Server Star Schema** data warehouse, a **leak-free `HistGradientBoostingRegressor`** fair-fare model uncovering **$278.34M** in actionable revenue uplift, and an executive **6-page 1920×1080 Power BI dashboard** stored in version-control-ready **PBIP/TMDL** format.

---

## Business Problem

Airline revenue management teams operate on razor-thin margins across thousands of competing origin-destination corridors, fare buckets, and advance-purchase windows. Raw government ticket filings (**U.S. BTS DB1C** — 288 columns, ~39M quarterly records) are far too large and noisy for direct business intelligence, leaving three core strategic questions unanswered:

1. **Where is revenue actually concentrated** across carriers, months, booking windows, and connecting vs. nonstop networks?
2. **How much pricing elasticity exists** between last-minute (`0–21` day) and advance (`22–90+` day) bookings, and what distortions arise from proration/tax-only anomalies?
3. **Which Route × Airline pairs are systematically underpriced** relative to market-expected fair fares — and how much incremental revenue can be recaptured without sacrificing volume?

This platform solves all three by transforming raw Parquet filings into a production-grade Star Schema warehouse, scoring every Route × Airline market with machine learning, and surfacing decisions through a Dark Navy & Gold executive dashboard.

---

## Key Metrics Summary (Q3 2026)

| Metric | Value | Context |
| --- | ---: | --- |
| **Total Revenue** | **$15.59B** | Base Fare: `$13.61B` (87.3%) · Taxes & Fees: `$1.97B` (12.7%) |
| **Total Passengers / Tickets** | **38.9M** | `38,900,547` clean, validated Q3 2026 records (Jul–Sep) |
| **Weighted Avg Fare** | **$400.68** | Passenger-weighted (`$400.92` excluding `< $10` anomalies) |
| **Active Airlines** | **69** | Modeled in `dbo.Dim_Airlines` |
| **Active Airports** | **670** | `665` origins · `661` destinations (`670/670` geocoded lat/lon) |
| **Unique Routes** | **9,444** | Directional airport-pair corridors (`Origin-Dest`) |
| **ML Fair-Fare Accuracy (R²)** | **0.8731** | Passenger-weighted 80/20 holdout (`MAE = $48.00`, `RMSE = $74.43`) |
| **Est. Uplift Potential** | **$278.34M** | Across `2,068` underpriced Route × Airline pairs (`≥ 100` pax, `≤ -10%` gap) |

---

## Dashboard Showcase

All screenshots below are auto-cropped directly from the **1920×1080 Power BI Desktop canvas** via [`06_Imsge/crop_screenshots.py`](06_Imsge/crop_screenshots.py).

### 1. Executive Cover — Home

![Home — Aviation Revenue & Pricing Intelligence Cover](06_Imsge/01_home.png)

> Live HTML/SVG executive landing page (`HTML_Aviation_Cover`) summarizing the full Q3 2026 BTS DB1C footprint at a glance: **$15.6B** revenue across **38.9M** passengers, **9,444** directional corridors, and **665** origin airports.  
> Establishes the project's Star Schema architecture and Dark Navy & Gold executive design system before stakeholders drill into analytical views.

### 2. Executive Overview

![Executive Overview Dashboard](06_Imsge/02_executive_overview.png)

> **Delta (`DL`)** leads total revenue at **$3.75B (24.1% share)** ahead of `AA` (`$3.53B`) and `UA` (`$3.08B`), while **July** marks the Q3 demand peak at **$5.76B** and **14.3M** passengers before tapering into August–September.  
> Connecting itineraries (`2+` segments) generate **80.53% ($12.6B)** of revenue from **68.7%** of travelers, underscoring the disproportionate yield power of hub-and-spoke networks.

### 3. Pricing & Booking Window

![Pricing & Booking Window Dashboard](06_Imsge/03_pricing_booking.png)

> Close-in bookings (`21AP`: 0–21 days) command a **+$95.15 (+27.0%) fare premium** (`$447.38`) over standard `22–90` day bookings (`$352.23`), driving **53.4% ($8.32B)** of Q3 revenue from **47.8%** of passengers.  
> Connecting passengers pay **$469.56** on average versus **$249.34** for direct flights (**+88.3%**), while taxes absorb **12.66%** of gross ticket value at an average valid first-segment distance of **944.9 mi** (`$0.424/mi`).

### 4. Route & Airport Performance

![Route & Airport Performance Dashboard](06_Imsge/04_route_airport.png)

> Transcontinental trunk routes dominate monetization, led by **`LAX–JFK`** (`$70.9M`, `2,475 mi`, `$747` avg fare, `$0.30/mi`) and **`JFK–LAX`** (`$65.1M`), with the **Top 15 corridors** alone generating **$582.6M**.  
> Dynamic role-playing via an inactive **`USERELATIONSHIP`** on `Dest_Apt` isolates mega-hub arrival/transfer flows — led by **ATL (`$1.06B`)**, **DEN (`$0.98B`)**, **DFW (`$0.88B`)**, and **ORD (`$0.87B`)**.

### 5. Geographic Network

![Geographic Network Dashboard](06_Imsge/05_geographic_network.png)

> Full geospatial mapping across **`670/670` geocoded U.S. airports** reveals coastal and mega-hub revenue concentration led by **LAX (`$591.1M`)**, **ATL (`$504.4M`)**, **DFW (`$482.7M` across `194` active routes)**, **SFO (`$464.1M`)**, and **ORD (`$462.4M`)**.  
> Bubble sizing by revenue and color encoding by weighted average fare expose high-yield coastal fortress hubs versus high-volume mid-continent connecting nodes.

> **Additional Dashboard Page:** Page 6 (**`ML Pricing Intelligence`**, 11 visuals) is included in [`04_powerbi_dashboard/Aviation_Pricing_Q3_2026.pbip`](04_powerbi_dashboard/Aviation_Pricing_Q3_2026.pbip), `.pbix`, and the automated demo video in `05_docs_assets/Aviation_Pricing_LinkedIn_Demo.mp4`.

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

---

## Data Engineering & Star Schema

### Batch ETL Pipeline (`02_python_etl/02_etl_q3_2026.ipynb`)
- Streams 3 monthly **BTS DB1C** Parquet files (`2026-07`, `2026-08`, `2026-09`) in **500,000-row batches** using `pyarrow.parquet` to keep RAM utilization constant.
- Projects **20 analytical columns** out of 288 raw source fields and enforces positive-value hygiene (`Apt_1`, `TotalAmt > 0`, `NumPax > 0`).
- Engineers 3 core pricing features: `BaseFare`, `FarePerPax`, and `Route_Key`.
- Executes a chunked post-load DQ audit verifying **`0` negative `BaseFare` rows** across all **38,900,547** records (`FarePerPax` range: `$0.01` – `$34,454.97`).

### Star Schema Warehouse (`03_sql_warehouse/`)

```mermaid
erDiagram
    Dim_Airlines ||--o{ Fact_Tickets_Summary : "Airline_Code"
    Dim_Routes ||--o{ Fact_Tickets_Summary : "Route_Key"
    Dim_Airports ||--o{ Fact_Tickets_Summary : "Origin_Apt - active"
    Dim_Airports ||--o{ Fact_Tickets_Summary : "Dest_Apt - inactive"
    Dim_Month ||--o{ Fact_Tickets_Summary : "RpMonth"
    Dim_Routes ||--o{ ML_Fare_Predictions : "Route_Key"
    Dim_Airlines ||--o{ ML_Fare_Predictions : "Airline_Code"
```

| SQL / Semantic Table | Rows | Layer | Purpose |
| --- | ---: | --- | --- |
| `dbo.Fact_Tickets_Raw` | 38,900,547 | Staging Fact | Cleaned Q3 2026 ticket records (`LastApt` dropped) |
| `dbo.Fact_Tickets_Summary` | 399,618 | Serving Fact | Materialized aggregate (**99.0% row compression**) powering BI & ML |
| `dbo.Dim_Airlines` | 69 | Dimension | Reporting airline codes (`PK: Airline_Code`) |
| `dbo.Dim_Airports` | 670 | Dimension | Airport codes (`PK: Airport_Code`); geo-enriched with lat/lon in Power BI |
| `dbo.Dim_Routes` | 9,444 | Dimension | Directional `Origin_Apt`–`Dest_Apt` route pairs |
| `Dim_Month` | 3 | Power BI Dim | July, August, September 2026 calendar lookup |
| `dbo.ML_Fare_Predictions` | 22,002 | ML Serving | Route × Airline actual vs. fair fare, gap, status & uplift |
| `dbo.ML_Model_Metrics` | 8 | ML Monitoring | Weighted & unweighted holdout metrics + uplift totals |
| `dbo.ML_Feature_Importance` | 6 | ML Explainability | Ranked permutation importance scores |
| `_Measures` | 39 measures | Semantic Layer | DAX KPIs across 5 folders + 2 HTML visuals |

### Data Quality Highlights
- **`LastApt` 100% Null Remediation:** Auditing revealed `LastApt` was NULL in all 38.9M rows; `Route_Key` cleanly fell back to `Apt_1-Apt_2` and `LastApt` was dropped in SQL Server to reduce storage footprint.
- **Referential Whitespace Hygiene:** `Route_Key` values are stripped of `\r`/`\n` and whitespace in both SQL (`REPLACE`/`LTRIM`/`RTRIM`) and Power Query (`Text.Trim(Text.Clean(_))`) for lossless joins across Fact, Dimension, and ML tables.
- **Outlier & Anomaly Controls:** Automated checks (`04_data_quality_checks.sql`) confirmed `0` invalid-revenue rows, isolated `951` missing/zero-distance rows, and flagged `12,670` `< $10` proration/tax-only summary rows — excluded from ML training and tracked explicitly in DAX via `Avg Fare (Excl. <$10)`.

---

## ML Pricing Pipeline (`02_python_etl/ml_fare_prediction.py`)

A **leak-free `scikit-learn` `Pipeline`** predicts passenger-weighted fair fare per segment-market using 5-fold `TargetEncoder(smooth='auto')` inside a `ColumnTransformer` feeding a regularized **`HistGradientBoostingRegressor`** (`learning_rate=0.06`, `max_iter=300`, `max_leaf_nodes=63`, `min_samples_leaf=30`, `l2_regularization=1.0`, early stopping enabled).

- **Training Hygiene:** Strict **80/20 split** (`308,809` train / `77,203` test; `386,012` valid rows covering `38,752,213` pax). Outliers are clipped at the **99.5th percentile on `y_train` only** while evaluation runs against **uncapped `y_test`**.
- **Sample Weighting:** Trained and primarily evaluated using `Total_Passengers` weights so high-volume commercial markets govern revenue-weighted accuracy.

### Holdout Evaluation Metrics

| Evaluation Basis | R² Score | MAE (USD) | RMSE (USD) | Test Set |
| --- | ---: | ---: | ---: | --- |
| **Passenger-Weighted (Primary)** | **0.8731** | **$48.00** | **$74.43** | `77,203` rows (uncapped `y_test`) |
| Unweighted (Row-Level) | 0.5396 | $126.42 | $263.21 | `77,203` rows (uncapped `y_test`) |

### Permutation Feature Importance (Weighted R² Drop)

| Rank | Feature | Importance Share | Raw ΔR² (± Std) |
| :---: | --- | ---: | ---: |
| 1 | **Coupon Segments** (`CouponSeg`) | **52.1%** | 1.3416 ± 0.0459 |
| 2 | **Airline Carrier** (`Airline_Code`) | **17.4%** | 0.4476 ± 0.0188 |
| 3 | **Flight Distance (mi)** (`Avg_Distance`) | **14.5%** | 0.3730 ± 0.0109 |
| 4 | **Purchase Window** (`Purchase_Window`) | **9.9%** | 0.2549 ± 0.0097 |
| 5 | **Origin Airport** (`Origin_Apt`) | **3.1%** | 0.0795 ± 0.0071 |
| 6 | **Destination Airport** (`Dest_Apt`) | **3.0%** | 0.0779 ± 0.0038 |

### Pricing Gap Classification (`22,002` Route × Airline Pairs)

| Pricing Status | Pairs | Passengers | Est. Revenue Uplift |
| --- | ---: | ---: | ---: |
| **Underpriced – Uplift Opportunity** (`≤ -10%`, `≥ 100` pax) | **2,068** | 5,391,853 | **$278,342,803.55** |
| Fairly Priced (`-10%` to `+10%`, `≥ 100` pax) | 5,916 | 28,777,069 | $0.00 |
| Overpriced – Yield Risk (`≥ +10%`, `≥ 100` pax) | 2,315 | 4,455,923 | $0.00 |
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

## Key Findings

- **Monthly Seasonality:** July peaked at **14.28M pax / $5.76B** (`$403.50` avg fare), August dipped in fare (**12.59M pax / $4.87B**, `$386.85`), and September rebounded to the highest unit fare (**12.03M pax / $4.95B**, **`$411.79`**).
- **Network Economics:** Connecting flights (`26.73M` pax, `68.7%`) generate **$12.55B (80.5%)** at `$469.56` avg fare — nearly **2×** direct flights (`12.17M` pax, `$3.03B`, `$249.34`).
- **Carrier Strategy Split:** **DL** (`$3.75B`, `$490.52`), **AA** (`$3.53B`, `$462.26`), and **UA** (`$3.08B`, `$476.50`) dominate revenue via premium connecting yields, while **WN** moves the **highest passenger volume (`8.10M`)** at `$328.74` avg fare.
- **Booking Window Elasticity:** `21AP` (`0–21` days) captures **`$8.32B`** at **`$447.38`** (`+$95.15 / +27.0%` over `2290` at `$352.23`), confirming acute late-booking willingness to pay.
- **ML Actionability:** Just **2,068 underpriced Route × Airline pairs** (`9.4%` of pairs, `5.39M` pax) represent **$278.34M** in addressable revenue recovery within a conservative `≥ 100` pax / `≤ -10%` band.

---

## Power BI Semantic Layer (6 Pages · 59 Visuals · 39 DAX Measures)

- **Version-Controlled PBIP/TMDL:** Full report layout JSONs (`Aviation_Pricing_Q3_2026.Report/`) and TMDL semantic definitions (`Aviation_Pricing_Q3_2026.SemanticModel/`) alongside the binary `.pbix` workbook.
- **DAX Folder Organization:** `01. Core Financials` (5) · `02. Pricing & Yield` (6) · `03. Network & Airports` (7, incl. inactive `USERELATIONSHIP`) · `04. ML Pricing` (11) · `05. Executive HTML Suite` (8) + 2 HTML custom visuals (`HTML_Aviation_Cover`, `HTML_Route_Command`).
- **Automated Demo Tooling (`05_docs_assets/`):** Autonomous Windows UI Automation recorder (`auto_record_powerbi_linkedin.py`) and Dark Navy & Gold lower-third caption compositor (`build_linkedin_demo.py`) exporting LinkedIn-ready 1080p H.264 MP4s.

---

## Project Structure

```text
Aviation-Revenue-Pricing-Intelligence/
├── 01_raw_data/                          # Excluded from Git (raw BTS DB1C Parquet/ZIP + PDF)
├── 02_python_etl/
│   ├── 02_etl_q3_2026.ipynb              # Streaming PyArrow/Pandas ETL & DQ audit
│   ├── ml_fare_prediction.py             # Leak-free HGBR pricing & uplift pipeline
│   ├── columns_list.txt                  # 288-column BTS DB1C reference
│   └── cleaned_data/                     # Excluded from Git (Fact_Tickets_Q3_2026.csv, 3.90 GB)
├── 03_sql_warehouse/
│   ├── 02_star_schema.sql                # Drop LastApt & build PK-constrained Dimensions
│   ├── 03_summary_view.sql               # Aggregate view dbo.vw_Fact_Tickets_Summary
│   ├── 04_data_quality_checks.sql        # Duplicate route & anomaly validation queries
│   └── 5_fact_summary_table.sql          # Materialize dbo.Fact_Tickets_Summary
├── 04_powerbi_dashboard/
│   ├── Aviation_Pricing_Q3_2026.pbip     # Power BI Project entry file
│   ├── Aviation_Pricing_Q3_2026.pbix     # Standalone workbook
│   ├── Aviation_Pricing_Q3_2026.Report/  # 6-page 1920×1080 report JSONs
│   └── Aviation_Pricing_Q3_2026.SemanticModel/  # TMDL model, relationships & DAX
├── 05_docs_assets/
│   ├── auto_record_powerbi_linkedin.py   # Autonomous UIA + FFmpeg screen recorder
│   ├── build_linkedin_demo.py            # Dark Navy & Gold caption compositor
│   ├── RUN_AUTO_RECORD.bat               # One-click recorder launcher
│   ├── RUN_CAPTION_MY_RECORDING.bat      # One-click captioning launcher
│   └── Aviation_Pricing_LinkedIn_Demo.mp4
├── 06_Imsge/
│   ├── crop_screenshots.py               # Automated PIL/NumPy border & panel cropper
│   ├── 01_home.png                       # Cropped Home executive cover (1455×818)
│   ├── 02_executive_overview.png         # Cropped Executive Overview (1455×818)
│   ├── 03_pricing_booking.png            # Cropped Pricing & Booking Window (1455×818)
│   ├── 04_route_airport.png              # Cropped Route & Airport Performance (1455×818)
│   └── 05_geographic_network.png         # Cropped Geographic Network (1455×810)
└── README.md
```

---

## How to Reproduce

> **Data Availability Note:** Raw **U.S. BTS DB1C** `.parquet`/`.zip` archives (`~2.0 GB+` compressed) and the generated `Fact_Tickets_Q3_2026.csv` (`3.90 GB`) are **excluded from this repository** due to GitHub file size limits. Download the Q3 2026 DB1C monthly releases directly from the U.S. Bureau of Transportation Statistics (TranStats) into `01_raw_data/` before executing the pipeline.

### Prerequisites
- **Python 3.10+** (`pandas`, `pyarrow`, `numpy`, `scikit-learn`, `pyodbc`, `sqlalchemy`; optional: `pillow`, `imageio-ffmpeg`)
- **Microsoft SQL Server** (Express or Developer) + **ODBC Driver 18 for SQL Server**
- **Power BI Desktop** (supports `.pbip` or direct `.pbix` open)

### Execution Steps
1. **Install dependencies**
   ```powershell
   pip install pandas pyarrow numpy scikit-learn pyodbc sqlalchemy pillow imageio-ffmpeg
   ```
2. **Run Batch ETL** — Place the 3 Q3 2026 DB1C `.parquet` files in `01_raw_data/` and execute `02_python_etl/02_etl_q3_2026.ipynb` to produce `02_python_etl/cleaned_data/Fact_Tickets_Q3_2026.csv`.
3. **Build the SQL Server Warehouse (`Aviation_Pricing_DW`)** — Bulk-load `Fact_Tickets_Q3_2026.csv` into `dbo.Fact_Tickets_Raw` (`BULK INSERT` / `bcp` / SSMS Import), then execute:
   1. `03_sql_warehouse/02_star_schema.sql`
   2. `03_sql_warehouse/03_summary_view.sql`
   3. `03_sql_warehouse/04_data_quality_checks.sql`
   4. `03_sql_warehouse/5_fact_summary_table.sql`
4. **Train & Score the ML Model** — Update `SERVER` in `02_python_etl/ml_fare_prediction.py` to your local SQL Server instance and run:
   ```powershell
   python 02_python_etl/ml_fare_prediction.py
   ```
5. **Explore the Power BI Dashboard** — Open `04_powerbi_dashboard/Aviation_Pricing_Q3_2026.pbip` (or `.pbix`) in Power BI Desktop and repoint the SQL Server connection string if refreshing locally.
6. **Re-generate Cropped Screenshots or Demo Video (Optional)**
   ```powershell
   python 06_Imsge/crop_screenshots.py
   ```
   Or launch `05_docs_assets/RUN_AUTO_RECORD.bat` while Power BI Desktop is open on `Home`.
