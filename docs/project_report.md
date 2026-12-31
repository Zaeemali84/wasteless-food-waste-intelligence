# WasteLess — Cafeteria Food Waste Intelligence
**Introduction to Data Science — Semester Project Report (Option 5)**

- **Instructor:** Dr. Muhammad Nadeem Majeed
- **Team:** Muhammad Zaeem Shahzad (`Zaeemali84`, Partner A) & Tehreem Sanaullah (`tehreemsanaullah`, Partner B)
- **Repository:** https://github.com/Zaeemali84/wasteless-food-waste-intelligence
- **Dataset:** Kaggle [Messy Food Waste Prediction Dataset](https://www.kaggle.com/competitions/messy-food-waste-prediction-dataset)

---

## 1. Problem Statement & Objective
Institutional cafeterias generate significant preventable food waste due to static batch cooking, fluctuating attendance, and inconsistent monitoring. **WasteLess** delivers an end-to-end data science web application that:
1. Cleans and audits messy daily cafeteria records transparently.
2. Explores waste patterns using statistical visualizations (Matplotlib/Seaborn) and interactive charts (Recharts).
3. Estimates daily `food_waste_kg` using an interpretable, leakage-free Scikit-learn **Linear Regression** pipeline compared against naive baselines.
4. Provides a grounded **RAG AI Assistant** (LangChain + FAISS + Google Gemini) over credible food-safety, storage, portion-planning, and waste-reduction guides while routing exact dataset numbers to deterministic Pandas/JSON analytics.

---

## 2. Dataset Audit & Data Cleaning
Raw Kaggle files were inspected first (`data/raw/` is kept `.gitignore`d under Kaggle Competition Rules):
- `train.csv` (`911 × 12`) contains target `food_waste_kg`.
- `test.csv` (`911 × 11`) is **100% identical** to `train.csv` features; `submission.csv` matches `train.csv` targets.
- **Decision:** Evaluation uses a **chronological 80/20 split of cleaned `train.csv` only**.

### Cleaning Rules & Before/After Counts
| Step | Rule | Before | After |
|---|---|---:|---:|
| Near-duplicate dates | 44 same-date pairs with identical target/meals (tiny temp noise); kept lowest `ID` | 911 rows | 867 rows |
| Date vs `day_of_week` | Parsed ISO `YYYY-MM-DD`; checked `Mon=0..Sun=6` | 0 unparseable | 0 mismatches |
| `waste_category` casing | Strip + `.title()` (`MEAT`/`MeAt` → `Meat`, etc.) | 5 labels | 4 labels |
| `staff_experience` | Strip + `.title()`; missing labeled `"Unknown"` (zero leakage) | 156 missing | 156 tagged `"Unknown"` |
| `temperature_C` spikes | `<= 0°C` / `>= 45°C` preserved in `temperature_C_raw`, flagged `is_temp_anomaly=1`, set to `NaN` | 21 anomalies | 21 imputed inside ML pipeline |
| High-volume outliers | `meals_served > 500` (all divisible by 10, `1070–4730`) **kept and flagged** `is_high_volume_outlier=1` | 22 rows | 22 flagged for sensitivity analysis |

**Dataset Totals (`2022-01-01` → `2024-09-26`, 1,000-day span):** `867` unique daily records, **`38,793.14 kg`** total measured waste, mean **`44.74 kg`**, median **`41.26 kg`**, min **`10.82 kg`**, max **`274.33 kg`**. Because `prepared_food_kg` and `leftover_kg` are absent, true waste `%` cannot be calculated; `waste_per_meal_kg` is reported as an EDA-only proxy.

---

## 3. Exploratory Data Analysis (EDA)
Twelve Matplotlib/Seaborn charts were produced in `notebooks/02_eda_and_insights.ipynb` and exported to `docs/eda_charts/`, covering distributions, daily/weekly/monthly trends, category comparisons, day-of-week, special events, meals served, staff count/experience, temperature, humidity, past waste, and Pearson correlation.
- **Observed facts:** `meals_served` and `past_waste_kg` show the strongest positive linear relationships with `food_waste_kg`; the 22 flagged high-volume days average `194.11 kg` waste vs `40.86 kg` on normal days; `Meat` leads total waste across `361` records (`16,640.78 kg`).
- **Hypotheses (not proven causal):** Special events and larger service surges likely amplify overproduction risk; staff experience differences are modest and should be verified with controlled operational logs.

---

## 4. Machine Learning Pipeline & Honest Evaluation
- **Leakage audit:** Excluded `waste_category` (known post-hoc after waste occurs), `waste_per_meal_kg` (direct target formula), IDs, and QA flags. Documented pre-service assumptions for `meals_served` and `past_waste_kg`.
- **Pipeline:** Scikit-learn `ColumnTransformer` + `LinearRegression` (median imputer + `StandardScaler` on numeric; most-frequent + `OneHotEncoder(handle_unknown="ignore")` on `staff_experience`), **fitted strictly on the training split** (`693` rows, `2022-01-01` → `2024-03-10`).
- **Negative predictions:** Clipped to `max(0, y_hat)` at inference (`0` negative predictions on the holdout set).

### Chronological Holdout Results (`174` rows: `2024-03-11` → `2024-09-26`)
| Model | MAE (kg) | RMSE (kg) | R² |
|---|---:|---:|---:|
| Naive Baseline (train mean `44.94 kg`) | 13.80 | 26.09 | -0.0014 |
| Naive Baseline (train median `41.76 kg`) | 12.98 | 26.16 | -0.0071 |
| **Linear Regression (raw & clipped)** | **4.83** | **7.51** | **0.9170** |

### Volume Sensitivity Analysis
| Subset | n | MAE (kg) | RMSE (kg) | R² |
|---|---:|---:|---:|---:|
| Normal volume (`meals_served <= 500`) | 169 | 4.12 | 5.19 | 0.7853 |
| High-volume outliers (`meals_served > 500`) | 5 | 28.79 | 32.42 | -4.5224 |

High-volume leverage points inflate overall R² and produce the largest absolute errors, underscoring why predictions warn users whenever `meals_served > 500`.

---

## 5. RAG Assistant & Safety Guardrails
- **Knowledge base (`knowledge_base/`):** 5 curated Markdown documents with authoritative YAML frontmatter (`USDA FSIS`, `FDA`, `EPA`, `FAO`, and WasteLess `data_dictionary.md`).
- **Index:** Chunked with LangChain `RecursiveCharacterTextSplitter`, embedded via hosted Google Gemini (`gemini-embedding-2`), and shipped as a prebuilt local FAISS index (`backend/artifacts/faiss_index/`) to respect Render's 512 MB RAM free tier (**no PyTorch**).
- **Guardrails:** Deterministic Pandas/JSON analytics tool routing supplies exact dataset totals & ML metrics (never LLM guesses); relevance-distance threshold flags `insufficient_evidence`; every response cites sources and states **"Not food-safety certification."**

---

## 6. Full-Stack Application & Collaboration
- **Backend (FastAPI):** `/health`, `/api/filters`, `/api/summary`, `/api/data`, `/api/eda`, `/api/report/download` (`csv`/`md`), `/api/model-info`, `/api/predict`, `/api/assistant`.
- **Frontend (React + Vite + Recharts):** 6 pages (`Overview`, `Explore Data`, `EDA & Insights`, `Predictions`, `AI Assistant`, `About & Methodology`), all wired strictly to live APIs with **Measured Data / Model Estimate / Recommendation** badges.
- **50/50 Parallel Git Workflow:** Shared `PLAN.md` split into 5 synchronized parallel phases across feature branches and reviewed Pull Requests (#1–#9) with both contributors committing from their own GitHub accounts.

---

## 7. Limitations & Future Work
- No `prepared_food_kg`, `leftover_kg`, `meal_period`, or `location` columns in the Kaggle dataset.
- Render Free Web Service sleeps after 15 min idle (~50s cold start), has 512 MB RAM, and ephemeral disk.
- Future work: compare regularized/tree models (Ridge, Random Forest) on normal-volume days, add scheduled waste logging, and capture live portion-weight feedback.
