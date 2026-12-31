# WasteLess — Data Cleaning Log

- **Source dataset:** Kaggle [Messy Food Waste Prediction Dataset](https://www.kaggle.com/competitions/messy-food-waste-prediction-dataset)
- **Script:** [backend/scripts/clean_data.py](../backend/scripts/clean_data.py)
- **Notebook:** [notebooks/01_data_cleaning.ipynb](../notebooks/01_data_cleaning.ipynb)
- **Output:** `data/processed/cleaned_food_waste.csv` (`867` rows × `20` columns)
- **Audit JSON:** `data/processed/cleaning_summary.json`

> [!NOTE]
> **Competition rules & redistribution check:** This dataset is hosted as a Kaggle Competition (`messy-food-waste-prediction-dataset`), so Kaggle Competition Rules govern raw redistribution. `data/raw/` is kept in `.gitignore` and never committed.

---

## 1. Raw File & Competition Structure Audit

| File | Rows | Columns | Observation |
|---|---:|---:|---|
| `data/raw/train.csv` | 911 | 12 | Contains target `food_waste_kg`. Used as our sole modeling and analytics source. |
| `data/raw/test.csv` | 911 | 11 | **100% identical** feature rows and `ID`s to `train.csv` (without `food_waste_kg`). |
| `data/raw/submission.csv` | 911 | 2 | **100% identical** `food_waste_kg` values to `train.csv` (within floating-point tolerance). |

**Decision:** Never use `test.csv` or `submission.csv` for evaluation or tuning. Split `data/processed/cleaned_food_waste.csv` (derived strictly from `train.csv`) chronologically for ML evaluation.

---

## 2. Cleaning Steps & Before/After Counts

| # | Issue Detected | Rule Applied | Before | After | Rows Removed |
|---|---|---|---:|---:|---:|
| 1 | **Near-duplicate daily records** | All 44 duplicate `date` pairs share identical `meals_served`, `kitchen_staff`, `humidity_percent`, `waste_category`, and `food_waste_kg`, differing only by small `temperature_C` noise. Exact row duplicates = `0`. Keep the **lowest `ID`** per date. | 911 rows | 867 rows | 44 |
| 2 | **`date` vs `day_of_week` check** | Parse `date` to ISO `YYYY-MM-DD`; verify `dt.day_of_week == day_of_week` (`Mon=0 .. Sun=6`). | 0 unparseable; 0 mismatches | 0 mismatches (`2022-01-01` to `2024-09-26`) | 0 |
| 3 | **Inconsistent `waste_category` casing** | Strip whitespace and apply `.title()` (`MEAT` / `MeAt` → `Meat`, `dairy` → `Dairy`, `GRAINS` → `Grains`, `Vegetables` → `Vegetables`). | 5 unique labels | 4 unique labels | 0 |
| 4 | **Inconsistent casing & missing `staff_experience`** | Strip whitespace, apply `.title()` (`EXPERT` → `Expert`, `intermediate` → `Intermediate`). Replace missing values with explicit `"Unknown"` category and add `staff_experience_was_missing` indicator (**zero leakage**: uses no dataset-wide statistic). | 4 non-null labels; 156 missing (after dedup) | 4 labels including `"Unknown"` (156 tagged) | 0 |
| 5 | **Sentinel `temperature_C` anomalies** | Normal range is `9.78°C` to `35.12°C` (mean `22.32°C`). Extreme values are exact sentinel spikes (`<= 0°C` / `-10°C`: 12 rows; `>= 45°C` / `60°C`: 9 rows). **Do not delete rows.** Save raw value in `temperature_C_raw`, flag `is_temp_anomaly = 1`, set `temperature_C = NaN` so EDA is unskewed and ML imputes on the **training split only**. | 867 rows (21 extreme temps) | 867 rows (`21` flagged & set to `NaN`) | 0 |
| 6 | **High-volume outliers (`meals_served > 500`)** | Normal `meals_served` is `100–499` (mean waste `40.86 kg`). All `22` rows above `500` span `1070–4730`, are **100% divisible by 10**, and average `194.11 kg` waste. Cannot prove whether these are synthetic 10× typos or real large-event surges. **Do not delete or divide blindly.** Flag with `is_high_volume_outlier = 1` for sensitivity analysis in EDA & ML. | 867 rows (22 > 500 meals) | 867 rows (22 flagged) | 0 |
| 7 | **Bounds validation** | Verified `humidity_percent` in `[0, 100]`, `kitchen_staff > 0`, `meals_served > 0`, `past_waste_kg >= 0`, `food_waste_kg >= 0`, `special_event` in `{0, 1}`. | 0 violations | 0 violations | 0 |
| 8 | **Calendar & descriptive columns** | Added `day_name`, `year_month`, `week_start`, and `waste_per_meal_kg = food_waste_kg / meals_served` (**descriptive EDA only — never an ML feature!**). | 12 columns | 20 columns | 0 |

---

## 3. Cleaned Dataset Summary

- **Total rows:** `867` unique daily records
- **Date range:** `2022-01-01` to `2024-09-26` (`1,000` calendar days; `133` calendar dates have no record)
- **Total measured `food_waste_kg`:** `38,793.14 kg`
- **Mean / Median / Min / Max `food_waste_kg`:** `44.74 kg` / `41.26 kg` / `10.82 kg` / `274.33 kg`
- **Remaining `NaN` values:** `temperature_C` (`21` rows — intentionally left `NaN` so the ML `SimpleImputer` fits on the training split only).

---

## 4. Limitations Documented for EDA, ML & Dashboard

1. **No prepared/served/leftover breakdown:** Only `meals_served`, `past_waste_kg`, and `food_waste_kg` exist. Therefore **waste percentage (%)** of total food prepared cannot be computed from this dataset; we compute **`waste_per_meal_kg`** as a descriptive proxy only.
2. **No meal period or location columns:** Filters and charts adapt strictly to available fields (`date`, `waste_category`, `day_of_week`/`day_name`, `special_event`, `staff_experience`).
3. **133 missing calendar dates:** Not every day in the 1,000-day span is present; time-series charts must handle gaps honestly rather than assuming contiguous daily rows.
4. **Data leakage caution:** `waste_category` and `waste_per_meal_kg` must NOT be used blindly as prediction inputs (see [data_dictionary.md](data_dictionary.md)).
