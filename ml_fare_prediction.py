"""
ML Fare Prediction & Pricing Opportunity Pipeline
-------------------------------------------------
Reads Q3 2026 commercial aviation summary records from SQL Server (Aviation_Pricing_DW),
trains a leak-free HistGradientBoostingRegressor with an 80/20 train-test split to predict
passenger-weighted average fare, evaluates holdout metrics & permutation feature importance,
scores actionable Route x Airline pricing gaps, and persists 3 clean analytics tables back
to SQL Server:
  - dbo.ML_Fare_Predictions
  - dbo.ML_Model_Metrics
  - dbo.ML_Feature_Importance
"""

from datetime import datetime, timezone
import numpy as np
import pandas as pd
import pyodbc
from sqlalchemy import create_engine, text
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.inspection import permutation_importance
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import TargetEncoder

SERVER = r"DESKTOP-M66E32B\SQLEXPRESS"
DATABASE = "Aviation_Pricing_DW"
DRIVER = "ODBC Driver 18 for SQL Server"
RANDOM_STATE = 42
MODEL_NAME = "HistGradientBoostingRegressor (TargetEncoded)"
MIN_VALID_FARE = 10.0          # Exclude known <$10 proration/anomaly rows
MIN_ACTIONABLE_PAX = 100       # Minimum pax per Route x Airline for uplift classification
GAP_THRESHOLD_PCT = 0.10       # +/-10% band around predicted fair fare


def get_engine():
    odbc_str = (
        f"DRIVER={{{DRIVER}}};"
        f"SERVER={SERVER};"
        f"DATABASE={DATABASE};"
        "Trusted_Connection=yes;"
        "TrustServerCertificate=yes;"
    )
    return create_engine(f"mssql+pyodbc:///?odbc_connect={odbc_str}", fast_executemany=True)


def load_data(engine) -> pd.DataFrame:
    query = """
    SELECT
        f.RpYear,
        f.RpMonth,
        RTRIM(LTRIM(REPLACE(REPLACE(f.Route_Key, CHAR(13), ''), CHAR(10), ''))) AS Route_Key,
        f.Airline_Code,
        f.Origin_Apt,
        f.Dest_Apt,
        f.Purchase_Window,
        f.CouponSeg,
        f.Total_Tickets,
        f.Total_Passengers,
        f.Total_Revenue,
        f.Avg_Distance,
        CASE WHEN f.Total_Passengers > 0
             THEN f.Total_Revenue / CAST(f.Total_Passengers AS FLOAT)
             ELSE NULL
        END AS Weighted_Avg_Fare
    FROM dbo.Fact_Tickets_Summary f
    INNER JOIN dbo.Dim_Airlines a ON f.Airline_Code = a.Airline_Code
    INNER JOIN dbo.Dim_Airports ao ON f.Origin_Apt = ao.Airport_Code
    INNER JOIN dbo.Dim_Airports ad ON f.Dest_Apt = ad.Airport_Code
    INNER JOIN dbo.Dim_Routes r
        ON RTRIM(LTRIM(REPLACE(REPLACE(f.Route_Key, CHAR(13), ''), CHAR(10), '')))
         = RTRIM(LTRIM(REPLACE(REPLACE(r.Route_Key, CHAR(13), ''), CHAR(10), '')))
    WHERE f.Avg_Distance IS NOT NULL
      AND f.Avg_Distance > 0
      AND f.Total_Passengers > 0
      AND f.Total_Revenue > 0;
    """
    print("[1/5] Loading modeling dataset from SQL Server...")
    df = pd.read_sql(query, engine)
    raw_count = len(df)
    # Remove known <$10 anomaly / tax-only proration records for clean commercial fare learning
    df = df[df["Weighted_Avg_Fare"] >= MIN_VALID_FARE].copy()
    print(f"      Loaded {raw_count:,} valid-distance rows; {len(df):,} rows >= ${MIN_VALID_FARE:.0f} fare.")
    print(f"      Passengers modeled: {df['Total_Passengers'].sum():,} | Revenue: ${df['Total_Revenue'].sum():,.2f}")
    p995 = np.percentile(df["Weighted_Avg_Fare"], 99.5)
    print(f"      Fare range: ${df['Weighted_Avg_Fare'].min():.2f} - ${df['Weighted_Avg_Fare'].max():,.2f} (p99.5 = ${p995:,.2f})")
    return df


def build_pipeline() -> Pipeline:
    cat_cols = ["Purchase_Window", "Airline_Code", "Origin_Apt", "Dest_Apt"]
    num_cols = ["Avg_Distance", "CouponSeg"]

    pre = ColumnTransformer(
        transformers=[
            (
                "cat",
                TargetEncoder(target_type="continuous", smooth="auto", cv=5, random_state=RANDOM_STATE),
                cat_cols,
            ),
            ("num", "passthrough", num_cols),
        ]
    )

    reg = HistGradientBoostingRegressor(
        loss="squared_error",
        learning_rate=0.06,
        max_iter=300,
        max_leaf_nodes=63,
        min_samples_leaf=30,
        l2_regularization=1.0,
        early_stopping=True,
        validation_fraction=0.1,
        n_iter_no_change=15,
        random_state=RANDOM_STATE,
    )

    return Pipeline([("prep", pre), ("model", reg)])


def main():
    engine = get_engine()
    df = load_data(engine)

    feature_cols = [
        "Avg_Distance",
        "Purchase_Window",
        "Airline_Code",
        "CouponSeg",
        "Origin_Apt",
        "Dest_Apt",
    ]
    feature_labels = {
        "Avg_Distance": "Flight Distance (mi)",
        "Purchase_Window": "Purchase Window",
        "Airline_Code": "Airline Carrier",
        "CouponSeg": "Coupon Segments",
        "Origin_Apt": "Origin Airport",
        "Dest_Apt": "Destination Airport (Apt_2)",
    }

    X = df[feature_cols].copy()
    y = df["Weighted_Avg_Fare"].astype(float).values
    w = df["Total_Passengers"].astype(float).values

    # Strict 80/20 Train-Test Split
    print("[2/5] Splitting 80/20 train-test & training HistGradientBoostingRegressor...")
    X_train, X_test, y_train, y_test, w_train, w_test = train_test_split(
        X, y, w, test_size=0.20, random_state=RANDOM_STATE
    )

    # Cap extreme ultra-luxury single-ticket outliers ONLY in y_train (p99.5) to stabilize squared_error loss
    # while evaluating strictly against TRUE un-capped y_test!
    y_train_cap = np.percentile(y_train, 99.5)
    y_train_fit = np.clip(y_train, None, y_train_cap)
    print(f"      Train rows: {len(X_train):,} | Test rows: {len(X_test):,} | Train clip p99.5: ${y_train_cap:,.2f}")

    pipe = build_pipeline()
    pipe.fit(X_train, y_train_fit, model__sample_weight=w_train)

    # Evaluate on TRUE un-capped 20% holdout test set
    y_pred_test = np.clip(pipe.predict(X_test), MIN_VALID_FARE, None)

    r2_w = float(r2_score(y_test, y_pred_test, sample_weight=w_test))
    mae_w = float(mean_absolute_error(y_test, y_pred_test, sample_weight=w_test))
    rmse_w = float(np.sqrt(mean_squared_error(y_test, y_pred_test, sample_weight=w_test)))

    r2_u = float(r2_score(y_test, y_pred_test))
    mae_u = float(mean_absolute_error(y_test, y_pred_test))
    rmse_u = float(np.sqrt(mean_squared_error(y_test, y_pred_test)))

    print(f"      [HOLDOUT - Passenger-Weighted] R2 = {r2_w:.4f} | MAE = ${mae_w:.2f} | RMSE = ${rmse_w:.2f}")
    print(f"      [HOLDOUT - Unweighted]         R2 = {r2_u:.4f} | MAE = ${mae_u:.2f} | RMSE = ${rmse_u:.2f}")

    # Permutation Importance on holdout sample (weighted R2 drop)
    print("[3/5] Computing Permutation Feature Importance on holdout set...")
    n_imp = min(25_000, len(X_test))
    rng = np.random.RandomState(RANDOM_STATE)
    idx_imp = rng.choice(len(X_test), size=n_imp, replace=False)
    X_imp = X_test.iloc[idx_imp]
    y_imp = y_test[idx_imp]
    w_imp = w_test[idx_imp]

    perm = permutation_importance(
        pipe,
        X_imp,
        y_imp,
        sample_weight=w_imp,
        scoring="r2",
        n_repeats=5,
        random_state=RANDOM_STATE,
        n_jobs=-1,
    )

    imp_rows = []
    pos_means = np.maximum(perm.importances_mean, 0.0)
    total_imp = pos_means.sum() if pos_means.sum() > 0 else 1.0
    for i, col in enumerate(feature_cols):
        imp_rows.append(
            {
                "Feature_Code": col,
                "Feature_Label": feature_labels[col],
                "Importance_Raw": float(perm.importances_mean[i]),
                "Importance_Std": float(perm.importances_std[i]),
                "Importance_Pct": float(pos_means[i] / total_imp),
                "Model_Name": MODEL_NAME,
            }
        )
    imp_df = pd.DataFrame(imp_rows).sort_values("Importance_Pct", ascending=False).reset_index(drop=True)
    imp_df["Rank_Order"] = imp_df.index + 1
    imp_df = imp_df[["Rank_Order", "Feature_Code", "Feature_Label", "Importance_Raw", "Importance_Std", "Importance_Pct", "Model_Name"]]

    print("      Feature Importance (%):")
    for _, r in imp_df.iterrows():
        print(f"        {int(r['Rank_Order'])}. {r['Feature_Label']:<32} {r['Importance_Pct']*100:5.1f}% (dR2={r['Importance_Raw']:.4f})")

    # Score full dataset & aggregate to Route x Airline using exact passenger-weighted averages
    print("[4/5] Generating Route x Airline predictions & pricing gaps...")
    df["Pred_Fare"] = np.clip(pipe.predict(X), MIN_VALID_FARE, None)
    df["Predicted_Revenue"] = df["Pred_Fare"] * df["Total_Passengers"]
    df["Direct_Pax"] = np.where(df["CouponSeg"] == 1, df["Total_Passengers"], 0)
    df["Dist_x_Pax"] = df["Avg_Distance"] * df["Total_Passengers"]

    agg = (
        df.groupby(["Route_Key", "Airline_Code", "Origin_Apt", "Dest_Apt"], as_index=False)
        .agg(
            Total_Passengers=("Total_Passengers", "sum"),
            Total_Tickets=("Total_Tickets", "sum"),
            Total_Revenue=("Total_Revenue", "sum"),
            Predicted_Revenue=("Predicted_Revenue", "sum"),
            Direct_Pax=("Direct_Pax", "sum"),
            Dist_x_Pax=("Dist_x_Pax", "sum"),
        )
    )

    agg["Avg_Distance"] = (agg["Dist_x_Pax"] / agg["Total_Passengers"]).round(1)
    agg["Direct_Share_Pct"] = (agg["Direct_Pax"] / agg["Total_Passengers"]).round(4)
    agg["Actual_Avg_Fare"] = (agg["Total_Revenue"] / agg["Total_Passengers"]).round(2)
    agg["Predicted_Avg_Fare"] = (agg["Predicted_Revenue"] / agg["Total_Passengers"]).round(2)
    agg["Pricing_Gap_USD"] = (agg["Actual_Avg_Fare"] - agg["Predicted_Avg_Fare"]).round(2)
    agg["Pricing_Gap_Pct"] = np.where(
        agg["Predicted_Avg_Fare"] > 0,
        (agg["Actual_Avg_Fare"] - agg["Predicted_Avg_Fare"]) / agg["Predicted_Avg_Fare"],
        0.0,
    ).round(4)

    def classify_status(row):
        if row["Total_Passengers"] < MIN_ACTIONABLE_PAX:
            return "Low Volume (<100 Pax)"
        if row["Pricing_Gap_Pct"] <= -GAP_THRESHOLD_PCT:
            return "Underpriced - Uplift Opportunity"
        if row["Pricing_Gap_Pct"] >= GAP_THRESHOLD_PCT:
            return "Overpriced - Yield Risk"
        return "Fairly Priced"

    agg["Pricing_Status"] = agg.apply(classify_status, axis=1)
    agg["Potential_Revenue_Uplift"] = np.where(
        agg["Pricing_Status"] == "Underpriced - Uplift Opportunity",
        (agg["Predicted_Avg_Fare"] - agg["Actual_Avg_Fare"]) * agg["Total_Passengers"],
        0.0,
    ).round(2)
    agg["Is_Actionable"] = np.where(agg["Total_Passengers"] >= MIN_ACTIONABLE_PAX, 1, 0)
    agg["Model_Name"] = MODEL_NAME
    scored_at = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S")
    agg["Scored_At"] = scored_at

    pred_cols = [
        "Route_Key",
        "Airline_Code",
        "Origin_Apt",
        "Dest_Apt",
        "Total_Passengers",
        "Total_Tickets",
        "Total_Revenue",
        "Avg_Distance",
        "Direct_Share_Pct",
        "Actual_Avg_Fare",
        "Predicted_Avg_Fare",
        "Pricing_Gap_USD",
        "Pricing_Gap_Pct",
        "Pricing_Status",
        "Potential_Revenue_Uplift",
        "Is_Actionable",
        "Model_Name",
        "Scored_At",
    ]
    pred_df = agg[pred_cols].sort_values("Potential_Revenue_Uplift", ascending=False).reset_index(drop=True)

    status_summary = pred_df.groupby("Pricing_Status").agg(
        Pairs=("Route_Key", "count"),
        Pax=("Total_Passengers", "sum"),
        Uplift=("Potential_Revenue_Uplift", "sum"),
    )
    print("\n      Pricing Status Summary:")
    print(status_summary.to_string())
    print(f"\n      Total Est. Revenue Uplift Potential: ${pred_df['Potential_Revenue_Uplift'].sum():,.2f}")

    # Build Metrics table
    metrics_rows = [
        ("R2_Score_Weighted", "Model R² Score (Weighted)", round(r2_w, 4), "ratio", "80/20 Holdout (Passenger-Weighted)"),
        ("MAE_USD_Weighted", "MAE (Weighted)", round(mae_w, 2), "USD", "80/20 Holdout (Passenger-Weighted)"),
        ("RMSE_USD_Weighted", "RMSE (Weighted)", round(rmse_w, 2), "USD", "80/20 Holdout (Passenger-Weighted)"),
        ("R2_Score_Unweighted", "Model R² Score (Unweighted)", round(r2_u, 4), "ratio", "80/20 Holdout (Row-Level)"),
        ("MAE_USD_Unweighted", "MAE (Unweighted)", round(mae_u, 2), "USD", "80/20 Holdout (Row-Level)"),
        ("RMSE_USD_Unweighted", "RMSE (Unweighted)", round(rmse_u, 2), "USD", "80/20 Holdout (Row-Level)"),
        ("Total_Uplift_USD", "Est. Revenue Uplift Potential", round(float(pred_df["Potential_Revenue_Uplift"].sum()), 2), "USD", f"Underpriced >=10% & >={MIN_ACTIONABLE_PAX} pax"),
        ("Underpriced_Pairs", "Underpriced Route-Airline Pairs", float((pred_df["Pricing_Status"] == "Underpriced - Uplift Opportunity").sum()), "count", f">={MIN_ACTIONABLE_PAX} pax"),
    ]
    metrics_df = pd.DataFrame(
        [
            {
                "Metric_Key": k,
                "Metric_Name": n,
                "Metric_Value": v,
                "Metric_Unit": u,
                "Split_Info": s,
                "Model_Name": MODEL_NAME,
                "Train_Rows": int(len(X_train)),
                "Test_Rows": int(len(X_test)),
                "Total_Valid_Rows": int(len(df)),
                "Trained_At": scored_at,
            }
            for k, n, v, u, s in metrics_rows
        ]
    )

    # Persist all 3 tables cleanly to SQL Server
    print("\n[5/5] Writing 3 ML tables to SQL Server (Aviation_Pricing_DW)...")
    pred_df.to_sql("ML_Fare_Predictions", engine, schema="dbo", if_exists="replace", index=False, chunksize=5000)
    metrics_df.to_sql("ML_Model_Metrics", engine, schema="dbo", if_exists="replace", index=False)
    imp_df.to_sql("ML_Feature_Importance", engine, schema="dbo", if_exists="replace", index=False)

    # Verify SQL row counts
    with engine.connect() as conn:
        for tbl in ["ML_Fare_Predictions", "ML_Model_Metrics", "ML_Feature_Importance"]:
            cnt = conn.execute(text(f"SELECT COUNT(*) FROM dbo.{tbl}")).scalar()
            print(f"      dbo.{tbl:<25} -> {cnt:,} rows")

    print("\nTop 5 Underpriced Revenue Uplift Opportunities:")
    top5 = pred_df.head(5)[["Route_Key", "Airline_Code", "Total_Passengers", "Actual_Avg_Fare", "Predicted_Avg_Fare", "Pricing_Gap_USD", "Potential_Revenue_Uplift"]]
    print(top5.to_string(index=False))
    print("\n[DONE] ML Fare Prediction pipeline completed successfully.")


if __name__ == "__main__":
    main()
