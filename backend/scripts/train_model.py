"""Train and evaluate the WasteLess Linear Regression ML pipeline.

Implements:
- Explicit leakage audit (excludes waste_category, waste_per_meal_kg, IDs/flags)
- Chronological 80/20 train/test split on cleaned train.csv data
- Scikit-learn Pipeline (median imputation + scaling for numeric, most-frequent + OHE for categorical)
- Naive baseline comparisons (train mean and train median)
- Linear Regression evaluation (raw and clipped >= 0 kg) with MAE, RMSE, R2
- Detailed error analysis + normal vs high-volume sensitivity breakdown
- Artifact export matching PLAN.md Section 4.2 contract:
    * backend/artifacts/linear_regression_pipeline.joblib
    * backend/artifacts/metrics.json
    * backend/artifacts/model_metadata.json
"""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

REPO_ROOT = Path(__file__).resolve().parents[2]
CLEAN_DATA_PATH = REPO_ROOT / "data" / "processed" / "cleaned_food_waste.csv"
ARTIFACTS_DIR = REPO_ROOT / "backend" / "artifacts"
MODEL_PATH = ARTIFACTS_DIR / "linear_regression_pipeline.joblib"
METRICS_PATH = ARTIFACTS_DIR / "metrics.json"
METADATA_PATH = ARTIFACTS_DIR / "model_metadata.json"

TARGET_COL = "food_waste_kg"

NUMERIC_FEATURES = [
    "meals_served",
    "kitchen_staff",
    "temperature_C",
    "humidity_percent",
    "day_of_week",
    "special_event",
    "past_waste_kg",
]
CATEGORICAL_FEATURES = ["staff_experience"]
FEATURE_COLUMNS = NUMERIC_FEATURES + CATEGORICAL_FEATURES

EXCLUDED_FEATURES = {
    "waste_category": (
        "Excluded (potential target leakage): the category of leftover waste is typically "
        "known only after service/waste occurs, not at pre-service prediction time."
    ),
    "waste_per_meal_kg": (
        "Excluded (direct target leakage): computed directly as food_waste_kg / meals_served."
    ),
    "ID": "Excluded (arbitrary row identifier).",
    "date": "Used strictly as the chronological split key, not as a raw string feature.",
    "day_name": "Redundant with numeric day_of_week (0=Mon..6=Sun).",
    "year_month": "High-cardinality calendar grouping used for EDA trends only.",
    "week_start": "Calendar grouping used for weekly EDA trends only.",
    "temperature_C_raw": "Preserved audit copy containing sentinel spikes (-10 C, 60 C).",
    "is_temp_anomaly": "Data-quality audit flag; sentinel temperatures are imputed inside the pipeline.",
    "is_high_volume_outlier": (
        "Data-quality flag (meals_served > 500); excluded as a feature so the model does not "
        "rely on synthetic flagging, and used strictly for post-hoc sensitivity error analysis."
    ),
    "staff_experience_was_missing": "Audit indicator for originally missing staff_experience values.",
}

FEATURE_ASSUMPTIONS = {
    "meals_served": (
        "Assumed to represent planned/expected meals known before service begins. "
        "If actual served meals are only recorded post-service, replace with a pre-service forecast."
    ),
    "past_waste_kg": (
        "Assumed to represent previously recorded waste from a prior service period, "
        "already available before making today's prediction."
    ),
    "temperature_C": (
        "21 sentinel anomalies (<= 0 C or >= 45 C) were set to NaN during cleaning and are "
        "median-imputed inside the Scikit-learn pipeline using TRAINING data only."
    ),
}


def compute_metrics(y_true: np.ndarray, y_pred: np.ndarray) -> dict[str, float]:
    """Return rounded MAE, RMSE, and R2 metrics."""
    mae = float(mean_absolute_error(y_true, y_pred))
    rmse = float(np.sqrt(mean_squared_error(y_true, y_pred)))
    r2 = float(r2_score(y_true, y_pred))
    return {"mae": round(mae, 4), "rmse": round(rmse, 4), "r2": round(r2, 4)}


def build_pipeline() -> Pipeline:
    """Build the Scikit-learn preprocessing + Linear Regression pipeline."""
    numeric_transformer = Pipeline(
        steps=[
            ("imputer", SimpleImputer(strategy="median")),
            ("scaler", StandardScaler()),
        ]
    )
    categorical_transformer = Pipeline(
        steps=[
            ("imputer", SimpleImputer(strategy="most_frequent")),
            ("encoder", OneHotEncoder(handle_unknown="ignore")),
        ]
    )
    preprocessor = ColumnTransformer(
        transformers=[
            ("num", numeric_transformer, NUMERIC_FEATURES),
            ("cat", categorical_transformer, CATEGORICAL_FEATURES),
        ]
    )
    return Pipeline(
        steps=[
            ("preprocessor", preprocessor),
            ("model", LinearRegression()),
        ]
    )


def train_and_evaluate(data_path: Path = CLEAN_DATA_PATH, train_ratio: float = 0.8) -> tuple[dict, dict]:
    """Train on chronological split of cleaned data and export artifacts."""
    df = pd.read_csv(data_path)
    df = df.sort_values("date").reset_index(drop=True)

    split_idx = int(len(df) * train_ratio)
    train_df = df.iloc[:split_idx].copy()
    test_df = df.iloc[split_idx:].copy()

    X_train = train_df[FEATURE_COLUMNS]
    y_train = train_df[TARGET_COL].to_numpy(dtype=float)
    X_test = test_df[FEATURE_COLUMNS]
    y_test = test_df[TARGET_COL].to_numpy(dtype=float)

    # Naive baselines fitted strictly on training target
    train_mean = float(np.mean(y_train))
    train_median = float(np.median(y_train))
    baseline_mean_pred = np.full_like(y_test, fill_value=train_mean, dtype=float)
    baseline_median_pred = np.full_like(y_test, fill_value=train_median, dtype=float)

    baseline_mean_metrics = compute_metrics(y_test, baseline_mean_pred)
    baseline_median_metrics = compute_metrics(y_test, baseline_median_pred)

    # Fit pipeline strictly on training fold
    pipeline = build_pipeline()
    pipeline.fit(X_train, y_train)

    y_pred_raw = pipeline.predict(X_test).astype(float)
    y_pred_clipped = np.maximum(0.0, y_pred_raw)
    negative_pred_count = int((y_pred_raw < 0.0).sum())

    raw_metrics = compute_metrics(y_test, y_pred_raw)
    clipped_metrics = compute_metrics(y_test, y_pred_clipped)

    # Residuals & actual-vs-predicted payload
    residuals = y_test - y_pred_clipped
    actual_vs_predicted = [
        {
            "date": str(row.date),
            "actual": round(float(act), 3),
            "predicted": round(float(pred_c), 3),
            "predicted_raw": round(float(pred_r), 3),
            "residual": round(float(res), 3),
            "is_high_volume_outlier": int(row.is_high_volume_outlier),
        }
        for row, act, pred_c, pred_r, res in zip(
            test_df.itertuples(index=False),
            y_test,
            y_pred_clipped,
            y_pred_raw,
            residuals,
        )
    ]

    # Sensitivity analysis: normal vs high-volume records in test set
    hv_mask = test_df["is_high_volume_outlier"].to_numpy() == 1
    sensitivity = {
        "normal_volume_count": int((~hv_mask).sum()),
        "high_volume_count": int(hv_mask.sum()),
    }
    if (~hv_mask).sum() > 0:
        sensitivity["normal_volume_metrics"] = compute_metrics(y_test[~hv_mask], y_pred_clipped[~hv_mask])
        sensitivity["normal_volume_baseline_mean"] = compute_metrics(
            y_test[~hv_mask], baseline_mean_pred[~hv_mask]
        )
    if hv_mask.sum() >= 2:
        sensitivity["high_volume_metrics"] = compute_metrics(y_test[hv_mask], y_pred_clipped[hv_mask])

    # Top 5 worst absolute errors
    worst_errors = sorted(
        actual_vs_predicted,
        key=lambda r: abs(r["residual"]),
        reverse=True,
    )[:5]

    # Extract standardized feature coefficients for interpretability
    preprocessor = pipeline.named_steps["preprocessor"]
    model = pipeline.named_steps["model"]
    feature_names = preprocessor.get_feature_names_out().tolist()
    coefficients = sorted(
        [
            {"feature": name.replace("num__", "").replace("cat__", ""), "coefficient": round(float(coef), 4)}
            for name, coef in zip(feature_names, model.coef_)
        ],
        key=lambda item: abs(item["coefficient"]),
        reverse=True,
    )

    metrics = {
        "target": TARGET_COL,
        "split_strategy": "chronological_80_20",
        "train_size": int(len(train_df)),
        "test_size": int(len(test_df)),
        "train_date_range": [str(train_df["date"].min()), str(train_df["date"].max())],
        "test_date_range": [str(test_df["date"].min()), str(test_df["date"].max())],
        "baseline": {
            "strategy": "train_mean",
            "value_kg": round(train_mean, 4),
            **baseline_mean_metrics,
        },
        "baseline_median": {
            "strategy": "train_median",
            "value_kg": round(train_median, 4),
            **baseline_median_metrics,
        },
        "linear_regression_raw": raw_metrics,
        "linear_regression_clipped": clipped_metrics,
        "negative_prediction_count_test": negative_pred_count,
        "actual_vs_predicted_sample": actual_vs_predicted,
        "error_summary": {
            "mean_residual_kg": round(float(np.mean(residuals)), 4),
            "median_abs_error_kg": round(float(np.median(np.abs(residuals))), 4),
            "max_abs_error_kg": round(float(np.max(np.abs(residuals))), 4),
            "std_residual_kg": round(float(np.std(residuals)), 4),
            "worst_5_predictions": worst_errors,
            "volume_sensitivity": sensitivity,
        },
        "model_coefficients_standardized": coefficients,
        "intercept": round(float(model.intercept_), 4),
        "notes": (
            "Honest evaluation on chronological holdout of cleaned train.csv only. "
            "Linear Regression predictions are clipped to >= 0 kg at inference because negative "
            "food waste is physically impossible. Check normal vs high-volume sensitivity metrics "
            "to see how extreme meals_served (>500) records influence overall RMSE and R2."
        ),
    }

    # Metadata contract for React Prediction Form & FastAPI validation (PLAN.md §4.2)
    numeric_ranges = {}
    for col in NUMERIC_FEATURES:
        s = train_df[col].dropna()
        if col in {"meals_served", "kitchen_staff", "day_of_week", "special_event"}:
            numeric_ranges[col] = {
                "min": int(s.min()),
                "max": int(s.max()),
                "median": int(round(float(s.median()))),
                "step": 1,
                "dtype": "int",
            }
        else:
            numeric_ranges[col] = {
                "min": round(float(s.min()), 2),
                "max": round(float(s.max()), 2),
                "median": round(float(s.median()), 2),
                "step": 0.1,
                "dtype": "float",
            }

    categorical_values = {
        col: sorted(df[col].dropna().astype(str).unique().tolist())
        for col in CATEGORICAL_FEATURES
    }

    metadata = {
        "model_name": "Scikit-learn LinearRegression Pipeline",
        "trained_at_utc": datetime.now(timezone.utc).isoformat(),
        "target": TARGET_COL,
        "feature_columns": FEATURE_COLUMNS,
        "numeric_features": NUMERIC_FEATURES,
        "categorical_features": CATEGORICAL_FEATURES,
        "categorical_values": categorical_values,
        "numeric_ranges": numeric_ranges,
        "excluded_features": EXCLUDED_FEATURES,
        "feature_assumptions": FEATURE_ASSUMPTIONS,
        "split_strategy": "chronological_80_20",
        "train_size": int(len(train_df)),
        "test_size": int(len(test_df)),
        "train_date_range": [str(train_df["date"].min()), str(train_df["date"].max())],
        "test_date_range": [str(test_df["date"].min()), str(test_df["date"].max())],
        "clip_negative_predictions": True,
        "disclaimer": (
            "Model estimate only — not a live operational forecast. Built from historical "
            "records (2022-01-01 to 2024-09-26) using Linear Regression; predictions are clipped "
            "to >= 0 kg because negative food waste is impossible."
        ),
    }

    ARTIFACTS_DIR.mkdir(parents=True, exist_ok=True)
    joblib.dump(pipeline, MODEL_PATH)
    METRICS_PATH.write_text(json.dumps(metrics, indent=2), encoding="utf-8")
    METADATA_PATH.write_text(json.dumps(metadata, indent=2), encoding="utf-8")

    return metrics, metadata


def main() -> None:
    metrics, _ = train_and_evaluate()
    print(f"Saved model:    {MODEL_PATH}")
    print(f"Saved metrics:  {METRICS_PATH}")
    print(f"Saved metadata: {METADATA_PATH}")
    print("\n=== EVALUATION SUMMARY ===")
    print(f"Train: {metrics['train_size']} rows ({metrics['train_date_range'][0]} to {metrics['train_date_range'][1]})")
    print(f"Test:  {metrics['test_size']} rows ({metrics['test_date_range'][0]} to {metrics['test_date_range'][1]})")
    print("Baseline (mean):   ", metrics["baseline"])
    print("Baseline (median): ", metrics["baseline_median"])
    print("LinReg (raw):      ", metrics["linear_regression_raw"])
    print("LinReg (clipped):  ", metrics["linear_regression_clipped"])
    print("Negative preds:    ", metrics["negative_prediction_count_test"])
    print("Sensitivity:       ", json.dumps(metrics["error_summary"]["volume_sensitivity"], indent=2))
    print("\nTop standardized coefficients:")
    for item in metrics["model_coefficients_standardized"]:
        print(f"  {item['feature']:30s} {item['coefficient']:+.4f}")


if __name__ == "__main__":
    main()
