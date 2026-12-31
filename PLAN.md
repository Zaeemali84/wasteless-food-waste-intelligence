# WasteLess — Cafeteria Food Waste Intelligence (Option 5)
**Shared 2-Person Parallel Execution Plan & Agent Coordination Contract**

- **Date:** 31 December 2026
- **Target Submission:** Night of 2 January 2027 (3 January 2027 kept as buffer)
- **Course:** Introduction to Data Science — Semester Project (Dr. Muhammad Nadeem Majeed)
- **Dataset:** Kaggle [Messy Food Waste Prediction Dataset](https://www.kaggle.com/competitions/messy-food-waste-prediction-dataset)
- **GitHub Repo:** https://github.com/Zaeemali84/wasteless-food-waste-intelligence (Owner: **Partner A / Zaeem**, Collaborator: **Partner B**)

> **For both coding agents:** Read this file completely before starting work. **Both partners work side-by-side in every phase** — neither waits on the other for half the project, and both gain hands-on experience across Data Science, ML/RAG, FastAPI, React, and Delivery. **Only edit files assigned to your branch** and follow the interface contracts in Section 4 so merges stay conflict-free.

---

## 1. Side-by-Side 50 / 50 Split (Parallel in Every Phase)

| Phase & Window | Partner A (Zaeem) — Branch & Ownership | Partner B (Collaborator) — Branch & Ownership |
|---|---|---|
| **Phase 1: Data & Knowledge**<br>*(Day 1 Morning — 31 Dec)* | **`feature/data-cleaning`**<br>• `notebooks/01_data_cleaning.ipynb`<br>• `backend/scripts/clean_data.py`<br>• `docs/cleaning_log.md`<br>• `docs/data_dictionary.md`<br>• `data/processed/cleaned_food_waste.csv`<br>*Inspect schema, missing values, duplicates, impossible values, outliers, `date` vs `day_of_week`, before/after counts.* | **`feature/rag-knowledge`**<br>• `backend/requirements.txt` *(pinned shared deps)*<br>• `knowledge_base/*.md`<br>• `backend/scripts/build_faiss.py`<br>• `backend/artifacts/faiss_index/`<br>*Curate credible food-safety, storage, portion-planning & waste-reduction docs; chunk + Gemini embeddings + build FAISS index locally. Runs 100% in parallel with cleaning! (Add `data_dictionary.md` once PR 1 merges.)* |
| **Phase 2: EDA & ML**<br>*(Day 1 Afternoon — 31 Dec)* | **`feature/ml-pipeline`**<br>• `backend/scripts/train_model.py`<br>• `backend/artifacts/linear_regression_pipeline.joblib`<br>• `backend/artifacts/metrics.json`<br>• `backend/artifacts/model_metadata.json`<br>*Leakage audit (`waste_category`, `past_waste_kg`, `meals_served`), chronological split of `train.csv`, Scikit-learn `Pipeline`, naive baseline, MAE/RMSE/R², negative-prediction handling, error analysis.* | **`feature/eda-analysis`**<br>• `notebooks/02_eda_and_insights.ipynb`<br>• `docs/eda_charts/*.png`<br>*10+ Matplotlib/Seaborn visualizations (distributions, daily/weekly trends, category, day of week, events, meals, staff, experience, temp, humidity, correlation). Plain-language findings; separate facts from hypotheses.* |
| **Phase 3: FastAPI Backend**<br>*(Day 2 Morning — 1 Jan)* | **`feature/rag-and-predict-api`**<br>• `backend/app/routers/{predict,rag}.py`<br>• `backend/app/services/{ml_service,rag_service}.py`<br>*Prediction endpoint (clipped `>= 0` + raw warning) and LangChain + FAISS + Gemini RAG endpoint with citations, insufficient-evidence handling, disclaimer, and analytics tool calls for exact numbers.* | **`feature/core-api`**<br>• `backend/app/main.py`<br>• `backend/app/config.py`<br>• `backend/app/routers/{health,summary,data,eda,report}.py`<br>• `backend/app/services/{analytics,report_service}.py`<br>*FastAPI shell, CORS, `/health`, KPI summary, live filters, searchable/sortable/paginated table, EDA payloads, downloadable waste-reduction report (CSV/MD).* |
| **Phase 4: React Dashboard**<br>*(Day 2 Afternoon — 1 Jan)* | **`feature/frontend-core`**<br>• `frontend/package.json`, `vite.config.js`, `index.html`<br>• `frontend/src/api/client.js`<br>• `frontend/src/components/*`<br>• `frontend/src/pages/{Overview,ExploreData,EdaInsights}.jsx`<br>*App shell, nav, KPI cards, live filters, daily/weekly trends, category comparisons, searchable/sortable table. No hardcoded data.* | **`feature/frontend-ai-ml`**<br>• `frontend/src/pages/{Predictions,AiAssistant,AboutMethodology}.jsx`<br>*Prediction form (only model inputs!), AI Assistant chat with source citations & disclaimers, About & Methodology page, clear **Measured / Estimated / Recommendation** badges.* |
| **Phase 5: Tests, Deploy & Docs**<br>*(Day 3 — 2 Jan)* | **`docs/report-and-tests`**<br>• `docs/project_report.md`<br>• `backend/tests/test_pipeline.py`<br>• `backend/tests/test_rag_predict.py`<br>*Concise project report + pytest tests for cleaning, ML artifact, prediction clipping, and RAG retrieval/guardrails.* | **`chore/docker-and-deploy`**<br>• `backend/Dockerfile`, `docker-compose.yml`<br>• `backend/tests/test_api.py`<br>• `README.md`, `docs/screenshots/*.png`<br>*Docker packaging, core API pytest tests, Render Web Service + Static Site deploy, live screenshots, final README with setup, API docs, results & live links.* |

### Summary of Balance
- **Partner A:** Data Cleaning → ML Pipeline → Predict & RAG API → Frontend Core (Overview/Explore/EDA) → Report & ML/RAG Tests.
- **Partner B:** RAG Knowledge & FAISS → EDA Notebook (10+ charts) → Core FastAPI (Summary/Data/EDA/Report) → Frontend AI/ML (Predictions/Assistant/About) → Docker, Render Deploy, README & Core API Tests.
- **Shared Final Items (Both):** Cross-review each other's PRs before merging to `main`, confirm no secrets committed, publish **individual** LinkedIn posts, deliver **individual** final presentations.

---

## 2. Dataset Placement Instructions (Before Phase 1 Starts)

Download the competition files from Kaggle ([Messy Food Waste Prediction Dataset](https://www.kaggle.com/competitions/messy-food-waste-prediction-dataset)) and place them here:

```text
IDS Project/
└── data/
    └── raw/
        ├── train.csv
        ├── test.csv
        └── sample_submission.csv   # if included in the download
```

> **Note:** Check Kaggle competition rules/license before committing `data/raw/` or `data/processed/`. Currently `data/raw/` is **gitignored** in `.gitignore`.

---

## 3. Repository Structure

```text
IDS Project/
├── .env                          # LOCAL ONLY — never commit (gitignored)
├── .env.example                  # Committed template
├── .gitignore
├── PLAN.md                       # This shared coordination file
├── README.md                     # Partner B (results updated with Partner A)
├── docker-compose.yml            # Partner B
├── data/
│   ├── raw/                      # Gitignored (download from Kaggle)
│   └── processed/
│       └── cleaned_food_waste.csv # Partner A -> consumed by both
├── notebooks/
│   ├── 01_data_cleaning.ipynb    # Partner A
│   └── 02_eda_and_insights.ipynb # Partner B
├── knowledge_base/               # Partner B (curated docs; includes Partner A's data dictionary)
├── docs/
│   ├── cleaning_log.md           # Partner A
│   ├── data_dictionary.md        # Partner A
│   ├── project_report.md         # Partner A
│   ├── eda_charts/               # Partner B (PNGs from notebook)
│   └── screenshots/              # Partner B (live app screenshots)
├── backend/
│   ├── Dockerfile                # Partner B
│   ├── requirements.txt          # Partner B (shared pinned versions)
│   ├── scripts/
│   │   ├── clean_data.py         # Partner A
│   │   ├── train_model.py        # Partner A
│   │   └── build_faiss.py        # Partner B
│   ├── artifacts/
│   │   ├── linear_regression_pipeline.joblib  # Partner A
│   │   ├── metrics.json                       # Partner A
│   │   ├── model_metadata.json                # Partner A
│   │   └── faiss_index/                       # Partner B
│   ├── app/
│   │   ├── main.py               # Partner B (includes routers from both)
│   │   ├── config.py             # Partner B
│   │   ├── routers/
│   │   │   ├── health.py         # Partner B
│   │   │   ├── summary.py        # Partner B
│   │   │   ├── data.py           # Partner B
│   │   │   ├── eda.py            # Partner B
│   │   │   ├── report.py         # Partner B
│   │   │   ├── predict.py        # Partner A
│   │   │   └── rag.py            # Partner A
│   │   └── services/
│   │       ├── analytics.py      # Partner B (also imported by rag_service.py!)
│   │       ├── report_service.py # Partner B
│   │       ├── ml_service.py     # Partner A
│   │       └── rag_service.py    # Partner A
│   └── tests/
│       ├── test_pipeline.py      # Partner A
│       ├── test_rag_predict.py   # Partner A
│       └── test_api.py           # Partner B
└── frontend/
    ├── package.json              # Partner A
    ├── vite.config.js            # Partner A
    ├── index.html                # Partner A
    └── src/
        ├── api/client.js         # Partner A
        ├── components/           # Partner A
        └── pages/
            ├── Overview.jsx          # Partner A
            ├── ExploreData.jsx       # Partner A
            ├── EdaInsights.jsx       # Partner A
            ├── Predictions.jsx       # Partner B
            ├── AiAssistant.jsx       # Partner B
            └── AboutMethodology.jsx  # Partner B
```

---

## 4. Shared Interface Contracts (Do NOT Break Without Coordinating)

### 4.1 Environment Variables (`.env` / Render)
Backend only (NEVER in React):
- `GEMINI_API_KEY` — Google AI Studio free-tier key
- `GEMINI_LLM_MODEL` — e.g. `gemini-3.5-flash-lite` (verify exact free-tier ID in AI Studio)
- `GEMINI_EMBEDDING_MODEL` — `gemini-embedding-2`
- `CORS_ORIGINS` — comma-separated origins (e.g. `http://localhost:5173,https://<frontend>.onrender.com`)
- `MODEL_PATH` — `artifacts/linear_regression_pipeline.joblib`
- `CLEAN_DATA_PATH` — `../data/processed/cleaned_food_waste.csv`
- `FAISS_INDEX_DIR` — `artifacts/faiss_index`

Frontend only (public, NO secrets):
- `VITE_API_BASE_URL` — `http://localhost:8000` locally, `https://<backend>.onrender.com` on Render

### 4.2 ML Artifact Contract (`backend/artifacts/`)
- `linear_regression_pipeline.joblib` — Scikit-learn `Pipeline` (`ColumnTransformer` + `LinearRegression`) trained **only on training split**.
- `model_metadata.json` — Contains:
  - `target`: target column name (e.g. `"food_waste_kg"`)
  - `feature_columns`: ordered list of inputs expected by the pipeline (and shown in the React Prediction Form)
  - `categorical_values`: allowed options for dropdowns
  - `numeric_ranges`: min/max/median defaults for numeric inputs
  - `excluded_features`: dict explaining why features like `waste_category` were excluded (leakage notes)
  - `split_strategy`: `"chronological"` or rationale
  - `clip_negative_predictions`: `true`
- `metrics.json` — `baseline` (`mae`, `rmse`, `r2`), `linear_regression_raw` (`mae`, `rmse`, `r2`), `linear_regression_clipped` (`mae`, `rmse`, `r2`), `actual_vs_predicted_sample` (array of `{date, actual, predicted}`), `error_summary`.

### 4.3 FAISS Index Contract (`backend/artifacts/faiss_index/`)
- Built locally with `gemini-embedding-2` and saved via `FAISS.save_local("backend/artifacts/faiss_index")`.
- Each chunk stores metadata: `{ "source": "<filename>", "title": "<doc title>", "url": "<authoritative URL or local>", "category": "food_safety|food_storage|portion_planning|waste_reduction|data_dictionary" }`.
- Loaded with `FAISS.load_local(..., embeddings, allow_dangerous_deserialization=True)` (only from our own trusted repo artifact).

### 4.4 FastAPI Endpoint Contract
All endpoints under `/api` (except `/health`):
- `GET /health` *(B)* → `{ "status": "ok", "model_loaded": bool, "data_loaded": bool, "faiss_loaded": bool }`
- `GET /api/summary` *(B)* (filters: `start_date`, `end_date`, `category`, `day_of_week`, `special_event`) → KPIs (`total_waste_kg`, `avg_waste_kg`, `record_count`, `date_min`, `date_max`, `waste_pct` if calculable) + `label: "measured"`
- `GET /api/data` *(B)* (same filters + `search`, `sort_by`, `sort_dir`, `page`, `page_size`) → paginated rows + `total_rows` + `columns`
- `GET /api/filters` *(B)* → unique filter options (`categories`, `days`, `special_events`, `date_min`, `date_max`)
- `GET /api/eda` *(B)* (same filters) → aggregated chart datasets (`daily_trend`, `weekly_trend`, `by_category`, `by_day_of_week`, `by_special_event`, `correlations`, `notes`)
- `GET /api/report/download` *(B)* (same filters, `format=csv|md`) → downloadable waste-reduction report file
- `GET /api/model-info` *(A)* → contents of `model_metadata.json` + `metrics.json`
- `POST /api/predict` *(A)* → body matches `feature_columns`; returns `{ "predicted_waste_kg": float, "raw_prediction_kg": float, "was_clipped": bool, "label": "model_estimate", "disclaimer": "..." }`
- `POST /api/assistant` *(A)* → body `{ "question": string }`; returns `{ "answer": string, "sources": [{title, source, url, snippet}], "used_analytics_tool": bool, "insufficient_evidence": bool, "disclaimer": "Not food-safety certification." }`

---

## 5. GitHub Merge Order (Synchronized Checkpoints)

- **Checkpoint 1 (Day 1 Noon):** Merge `feature/data-cleaning` *(A)* + `feature/rag-knowledge` *(B)* → both unblock Phase 2.
- **Checkpoint 2 (Day 1 Night):** Merge `feature/ml-pipeline` *(A)* + `feature/eda-analysis` *(B)* → all data/ML/EDA/FAISS artifacts live on `main`.
- **Checkpoint 3 (Day 2 Noon):** Merge `feature/core-api` *(B)* + `feature/rag-and-predict-api` *(A)* → full backend works end-to-end.
- **Checkpoint 4 (Day 2 Night):** Merge `feature/frontend-core` *(A)* + `feature/frontend-ai-ml` *(B)* → full 6-page dashboard works locally.
- **Checkpoint 5 (Day 3):** Merge `docs/report-and-tests` *(A)* + `chore/docker-and-deploy` *(B)* → live Render URLs, screenshots, README, report.
- **Night of 2 Jan:** Smoke-test live Render app, publish individual LinkedIn posts, submit.
- **Buffer (3 Jan):** Hotfixes if needed + individual presentation prep.

---

## 6. Technical Traps & Platform Limits Checklist

- [ ] **No leakage:** Exclude `waste_category` unless justified as pre-event; audit `past_waste_kg` and `meals_served`.
- [ ] **Split `train.csv` only:** `test.csv` has no target. Use chronological split if dates support it.
- [ ] **Fit inside Pipeline:** Imputers, scalers, encoders fitted on training fold only.
- [ ] **Explicit cleaning rules:** Log every dropped/imputed/corrected row with before/after counts.
- [ ] **Negative predictions:** Handle `max(0, y_hat)` and explain raw vs clipped.
- [ ] **Honest reporting:** Report if Linear Regression barely beats the naive baseline.
- [ ] **Render 512 MB RAM / no PyTorch / ~50s cold start / no persistent disk:** Hosted Gemini embeddings + LLM, prebuilt FAISS shipped in repo.
- [ ] **No API keys in React / no secrets in Git.**
- [ ] **RAG honesty:** Cite sources, admit insufficient evidence, never guess exact dataset numbers, include food-safety disclaimer.
- [ ] **Local tools note (Partner A):** Python `3.14.10`, Node `v26.15.0`, npm `11.21.3`, Git `2.98.0`. Docker is not installed on Partner A's machine (validate container build on Render or Partner B's machine if Docker is installed there).
