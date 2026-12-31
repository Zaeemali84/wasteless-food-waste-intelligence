---
title: WasteLess Dataset Data Dictionary and Schema Rules
url: local://docs/data_dictionary.md
category: data_dictionary
---

# WasteLess — Data Dictionary

- **File:** `data/processed/cleaned_food_waste.csv` (`867` rows × `20` columns)
- **Source:** Kaggle *Messy Food Waste Prediction Dataset* (`train.csv`, deduplicated to one record per date)
- **Coverage:** `2022-01-01` to `2024-09-26` (`867` unique dates across a `1,000`-day span)

> **Important for RAG & ML:** Columns marked **EDA-Only** or **Excluded (Leakage)** must never be fed into the Linear Regression prediction pipeline. Exact dataset totals must always come from the FastAPI analytics endpoints, never from LLM guesses.

## Column Definitions

| Column | Type | Units / Values | Missing | Role / ML Leakage Status | Description |
|---|---|---|---:|---|---|
| `ID` | `int` | Unique row identifier | 0 | **Excluded (ID)** | Original row ID from `train.csv`. Lowest `ID` kept when deduplicating same-date pairs. |
| `date` | `str` (`YYYY-MM-DD`) | `2022-01-01` – `2024-09-26` | 0 | **Split Key** | Service date. Used for chronological train/test splitting and time-trend charts. |
| `day_of_week` | `int` | `0` (Mon) – `6` (Sun) | 0 | **Safe ML Feature** | Day of week index; verified 100% consistent with `date` (`0` mismatches). |
| `day_name` | `str` | `Monday` – `Sunday` | 0 | **Display / Filter** | Human-readable name derived from `day_of_week`. |
| `year_month` | `str` (`YYYY-MM`) | `2022-01` – `2024-09` | 0 | **EDA / Chart Grouping** | Monthly aggregation key derived from `date`. |
| `week_start` | `str` (`YYYY-MM-DD`) | Monday ISO date | 0 | **EDA / Chart Grouping** | Week start date (Monday) for weekly trend charts. |
| `meals_served` | `int` | `100–499` normal; `1070–4730` flagged (22 rows) | 0 | **Audit Assumption** | Number of meals served. Usable *only* if estimated/planned before service (pre-service forecast); document assumption clearly. |
| `kitchen_staff` | `int` | `5` – `19` staff | 0 | **Safe ML Feature** | Number of kitchen staff scheduled on that date (known before service). |
| `temperature_C` | `float` | `9.78` – `35.12` °C (valid) | 21 (`NaN`) | **Safe ML Feature (impute in pipeline)** | Ambient temperature with sentinel anomalies (`<=0°C`, `>=45°C`) set to `NaN` so ML imputes on training split only. |
| `temperature_C_raw` | `float` | `-10.37` – `60.0` °C | 0 | **Audit Only** | Unmodified temperature value preserved for transparency and QA. |
| `humidity_percent` | `float` | `30.12` – `89.98` % | 0 | **Safe ML Feature** | Relative humidity percentage. All values within `[0, 100]`. |
| `special_event` | `int` | `0` (No), `1` (Yes) | 0 | **Safe ML Feature** | Binary indicator for a special cafeteria event (known in advance). |
| `past_waste_kg` | `float` | `5.01` – `49.80` kg | 0 | **Audit Assumption** | Prior recorded waste in kg. Assumed known before predicting the current day's waste; document assumption clearly. |
| `staff_experience` | `str` | `Beginner`, `Intermediate`, `Expert`, `Unknown` | 0 | **Safe ML Feature** | Standardized experience level; `156` originally missing values labeled `"Unknown"` without using target or global mode. |
| `staff_experience_was_missing` | `int` | `0` or `1` | 0 | **Audit / Optional Feature** | Indicator flagging whether `staff_experience` was missing in raw `train.csv`. |
| `waste_category` | `str` | `Dairy`, `Grains`, `Meat`, `Vegetables` | 0 | **Excluded (Potential Leakage)** | Dominant category of waste. Because the category of leftover waste is typically only known *after* waste occurs, it is **excluded from ML inputs** by default and retained for EDA/dashboard filtering. |
| `food_waste_kg` | `float` | `10.82` – `274.33` kg | 0 | **Target Variable** | Total measured food waste in kilograms for that service date. |
| `waste_per_meal_kg` | `float` | `food_waste_kg / meals_served` | 0 | **EDA-Only (Leaks Target!)** | Descriptive waste intensity per meal served. **Strictly prohibited as an ML feature.** |
| `is_temp_anomaly` | `int` | `0` or `1` | 0 | **Quality Flag** | `1` for the `21` rows whose raw temperature was `<= 0°C` or `>= 45°C`. |
| `is_high_volume_outlier` | `int` | `0` or `1` | 0 | **Quality Flag** | `1` for the `22` rows with `meals_served > 500` (all divisible by 10; kept for sensitivity analysis). |

## Fields NOT Present in This Dataset
The following fields are mentioned as *conditional* in the project proposal and **do not exist** in this Kaggle dataset (do not fabricate them):
- `prepared_food_kg` / `leftover_kg` / `consumed_kg` (so prepared-vs-consumed-vs-wasted and true waste `%` cannot be calculated)
- `meal_period` (e.g., breakfast/lunch/dinner)
- `location` / cafeteria branch ID
