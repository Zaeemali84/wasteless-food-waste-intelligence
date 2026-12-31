# WasteLess — Cafeteria Food Waste Intelligence (Option 5)
**Shared 2-Person Execution Plan & Agent Coordination Contract**

- **Date:** 31 December 2026
- **Target Submission:** Night of 2 January 2027 (3 January 2027 kept as buffer)
- **Course:** Introduction to Data Science — Semester Project (Dr. Muhammad Nadeem Majeed)
- **Dataset:** Kaggle [Messy Food Waste Prediction Dataset](https://www.kaggle.com/competitions/messy-food-waste-prediction-dataset)
- **GitHub Setup:** Single shared repository (Owner: **Partner A / Zaeem**, Collaborator: **Partner B**) — 2-person group submission approved by instructor.

> **For both coding agents:** Read this file completely before starting work. **Only edit files assigned to your track** (or coordinate via PR if a shared file needs changing). Follow the interface contracts in Section 4 exactly so Track A and Track B integrate cleanly without merge conflicts.

---

## 1. 50 / 50 Ownership Split

### Track A — Partner A (Muhammad Zaeem Shahzad): Data, EDA, ML, RAG Knowledge & Report
Owns the **data science, modeling, knowledge index, and project report**.

| Branch Name | Files Owned | Deliverables |
|---|---|---|
| `chore/project-setup` | `.gitignore`, `.env.example`, `PLAN.md`, `data/raw/` (gitignored), directory skeleton | Initialized repo, shared contract, env template |
| `feature/data-cleaning` | `notebooks/01_data_cleaning.ipynb`, `backend/scripts/clean_data.py`, `docs/cleaning_log.md`, `docs/data_dictionary.md`, `data/processed/cleaned_food_waste.csv` | Schema inspection, types, missing values, duplicates, impossible values, outliers, `date` vs `day_of_week` check, before/after row counts |
| `feature/eda-analysis` | `notebooks/02_eda_and_insights.ipynb`, `docs/eda_charts/*.png` | 10+ Matplotlib/Seaborn visualizations with plain-language findings, facts separated from hypotheses |
| `feature/ml-pipeline` | `backend/scripts/train_model.py`, `backend/artifacts/linear_regression_pipeline.joblib`, `backend/artifacts/metrics.json`, `backend/artifacts/model_metadata.json` | Leakage audit (`waste_category`, `past_waste_kg`, `meals_served`), chronological split of `train.csv`, Scikit-learn `Pipeline`, naive baseline comparison, MAE/RMSE/R², negative-prediction handling, actual-vs-predicted & residual error analysis |
| `feature/rag-knowledge` | `knowledge_base/*.md`, `backend/scripts/build_faiss.py`, `backend/artifacts/faiss_index/` | Credible food-storage, food-safety, portion-planning & waste-reduction docs + data dictionary; LangChain chunking + Gemini embeddings (`gemini-embedding-2`) + prebuilt FAISS index |
| `docs/project-report` | `docs/project_report.md`, `backend/tests/test_pipeline.py` | Concise project report + pytest tests for data cleaning, ML artifact, and FAISS index retrieval |

### Track B — Partner B (Collaborator): FastAPI Backend, React Dashboard, Docker & Render Deploy
Owns the **web application, REST API, RAG service endpoint, containerization, and deployment**.

| Branch Name | Files Owned | Deliverables |
|---|---|---|
| `feature/backend-api` | `backend/requirements.txt` (pinned), `backend/app/main.py`, `backend/app/config.py`, `backend/app/routers/{health,summary,data,eda,predict,report}.py`, `backend/app/services/{analytics,ml_service,report_service}.py` | FastAPI app with CORS, KPI summary, filtered/searchable/sortable/paginated data, EDA chart payloads, prediction endpoint (clipped `>= 0` + raw warning), downloadable waste-reduction report (CSV/Markdown) |
| `feature/rag-api` | `backend/app/routers/rag.py`, `backend/app/services/rag_service.py` | LangChain + prebuilt FAISS retrieval + Gemini LLM (`gemini-3.5-flash-lite` or verified free-tier model); cites sources; says when evidence is insufficient; disclaimer (*not food-safety certification*); routes **exact dataset numbers** to `analytics.py`, never LLM guesses |
| `feature/frontend-core` | `frontend/package.json`, `frontend/vite.config.js`, `frontend/index.html`, `frontend/src/api/client.js`, `frontend/src/components/*`, `frontend/src/pages/{Overview,ExploreData,EdaInsights}.jsx` | React + Recharts shell, navigation, KPI cards, live filters (date, category, day, special event), daily/weekly trends, category comparisons, searchable/sortable table |
| `feature/frontend-ai-ml` | `frontend/src/pages/{Predictions,AiAssistant,AboutMethodology}.jsx` | Prediction form (only model inputs!), AI Assistant chat with source citations, About & Methodology page, clear **Measured / Estimated / Recommendation** badges |
| `chore/docker-and-deploy` | `backend/Dockerfile`, `docker-compose.yml`, `backend/tests/test_api.py`, `README.md`, `docs/screenshots/*.png` | Docker packaging, pytest API tests, Render Web Service (FastAPI) + Static Site (React) live deploy, screenshots, complete README with setup, API docs, results & live links |

### Shared Final Items (Both Students)
- Cross-review each other's Pull Requests before merging into `main` (at least 1 review comment/approval).
- Verify no secrets (`.env`, API keys) are ever committed.
- **Individual** LinkedIn post announcing the project (with problem, solution, tech, key results, GitHub URL, and live Render URL).
- **Individual** short final presentation demonstrating the full solution.

---

## 2. Dataset Placement Instructions (Before Day 1 Cleaning Starts)

Download the competition files from Kaggle ([Messy Food Waste Prediction Dataset](https://www.kaggle.com/competitions/messy-food-waste-prediction-dataset)) and place them here:

```text
IDS Project/
└── data/
    └── raw/
        ├── train.csv
        ├── test.csv
        └── sample_submission.csv   # if included in the download
```

> **Note:** Check the Kaggle competition rules/license before committing `data/raw/` or `data/processed/`. Right now `data/raw/` is **gitignored** in `.gitignore` so raw competition files are never pushed accidentally.

---

## 3. Repository Structure

```text
IDS Project/
├── .env                          # LOCAL ONLY — never commit (already gitignored)
├── .env.example                  # Committed template
├── .gitignore
├── PLAN.md                       # This shared coordination file
├── README.md                     # Maintained by Track B (results updated by Track A)
├── docker-compose.yml            # Track B
├── data/
│   ├── raw/                      # Gitignored (user downloads from Kaggle)
│   └── processed/
│       └── cleaned_food_waste.csv # Track A output -> Track B input
├── notebooks/
│   ├── 01_data_cleaning.ipynb    # Track A
│   └── 02_eda_and_insights.ipynb # Track A
├── knowledge_base/               # Track A (curated food safety/storage/waste docs + data dictionary)
├── docs/
│   ├── cleaning_log.md           # Track A
│   ├── data_dictionary.md        # Track A
│   ├── project_report.md         # Track A
│   ├── eda_charts/               # Track A (PNGs exported from notebook)
│   └── screenshots/              # Track B (live dashboard screenshots)
├── backend/
│   ├── Dockerfile                # Track B
│   ├── requirements.txt          # Shared contract (pinned versions)
│   ├── scripts/
│   │   ├── clean_data.py         # Track A
│   │   ├── train_model.py        # Track A
│   │   └── build_faiss.py        # Track A
│   ├── artifacts/                # Track A outputs -> Track B inputs
│   │   ├── linear_regression_pipeline.joblib
│   │   ├── metrics.json
│   │   ├── model_metadata.json
│   │   └── faiss_index/
│   ├── app/                      # Track B
│   │   ├── main.py
│   │   ├── config.py
│   │   ├── routers/
│   │   └── services/
│   └── tests/
│       ├── test_pipeline.py      # Track A
│       └── test_api.py           # Track B
└── frontend/                     # Track B
    ├── package.json
    ├── vite.config.js
    └── src/
        ├── api/client.js
        ├── components/
        └── pages/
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
- `CLEAN_DATA_PATH` — `../data/processed/cleaned_food_waste.csv` (or bundled path inside Docker `data/processed/cleaned_food_waste.csv`)
- `FAISS_INDEX_DIR` — `artifacts/faiss_index`

Frontend only (public, NO secrets):
- `VITE_API_BASE_URL` — `http://localhost:8000` locally, `https://<backend>.onrender.com` on Render

### 4.2 ML Artifact Contract (`backend/artifacts/`)
- `linear_regression_pipeline.joblib` — Scikit-learn `Pipeline` (`ColumnTransformer` + `LinearRegression`) trained **only on training split**.
- `model_metadata.json` — Must contain:
  - `target`: target column name (e.g. `"food_waste_kg"`)
  - `feature_columns`: exact ordered list of inputs expected by the pipeline (and displayed in the React Prediction Form!)
  - `categorical_values`: allowed options for dropdowns in React
  - `numeric_ranges`: min/max/median defaults for numeric inputs
  - `excluded_features`: dict explaining why features like `waste_category` were excluded (leakage notes)
  - `split_strategy`: `"chronological"` or rationale
  - `clip_negative_predictions`: `true`
- `metrics.json` — `baseline` (`mae`, `rmse`, `r2`), `linear_regression_raw` (`mae`, `rmse`, `r2`), `linear_regression_clipped` (`mae`, `rmse`, `r2`), `actual_vs_predicted_sample` (array of `{date, actual, predicted}`), `error_summary`.

### 4.3 FAISS Index Contract (`backend/artifacts/faiss_index/`)
- Built locally with `gemini-embedding-2` and saved via `FAISS.save_local("backend/artifacts/faiss_index")`.
- Each chunk stores metadata: `{ "source": "<filename>", "title": "<doc title>", "url": "<authoritative URL or local>", "category": "food_safety|food_storage|portion_planning|waste_reduction|data_dictionary" }`.
- Loaded on Render with `FAISS.load_local(..., embeddings, allow_dangerous_deserialization=True)` (only from our own trusted repo artifact).

### 4.4 FastAPI Endpoint Contract
All endpoints under `/api` (except `/health`):
- `GET /health` → `{ "status": "ok", "model_loaded": bool, "data_loaded": bool, "faiss_loaded": bool }`
- `GET /api/summary` (query params: `start_date`, `end_date`, `category`, `day_of_week`, `special_event`) → KPIs (`total_waste_kg`, `avg_waste_kg`, `record_count`, `date_min`, `date_max`, `waste_pct` if calculable) + `label: "measured"`
- `GET /api/data` (query params: same filters + `search`, `sort_by`, `sort_dir`, `page`, `page_size`) → paginated rows + `total_rows` + `columns`
- `GET /api/filters` → unique filter options (`categories`, `days`, `special_events`, `date_min`, `date_max`)
- `GET /api/eda` (query params: same filters) → aggregated chart datasets (`daily_trend`, `weekly_trend`, `by_category`, `by_day_of_week`, `by_special_event`, `correlations`, `notes`)
- `GET /api/model-info` → contents of `model_metadata.json` + `metrics.json`
- `POST /api/predict` → body matches `feature_columns`; returns `{ "predicted_waste_kg": float, "raw_prediction_kg": float, "was_clipped": bool, "label": "model_estimate", "disclaimer": "..." }`
- `GET /api/report/download` (query params: same filters, `format=csv|md`) → downloadable waste-reduction report file
- `POST /api/assistant` → body `{ "question": string }`; returns `{ "answer": string, "sources": [{title, source, url, snippet}], "used_analytics_tool": bool, "insufficient_evidence": bool, "disclaimer": "Not food-safety certification." }`

---

## 5. GitHub Branch & Pull Request Order

1. **Partner A:** Push initial commit on `main` (`.gitignore`, `.env.example`, `PLAN.md`), invite Partner B as collaborator, create GitHub Issues for each branch above.
2. **Track A Day 1 (31 Dec):**
   - PR 1: `feature/data-cleaning` → `main` *(unblocks Track B real data schema!)*
   - PR 2: `feature/eda-analysis` → `main`
   - PR 3: `feature/ml-pipeline` → `main` *(unblocks Track B real prediction endpoint!)*
3. **Track B Day 1–2 (31 Dec → 1 Jan):**
   - PR 4: `feature/backend-api` → `main` *(can scaffold against contract while Track A runs PR 1–3, then test with real files)*
   - PR 5: `feature/frontend-core` → `main`
4. **Day 2 (1 Jan):**
   - PR 6 (Track A): `feature/rag-knowledge` → `main` *(ships prebuilt FAISS index)*
   - PR 7 (Track B): `feature/rag-api` → `main`
   - PR 8 (Track B): `feature/frontend-ai-ml` → `main`
5. **Day 3 (2 Jan):**
   - PR 9 (Track A): `docs/project-report` → `main`
   - PR 10 (Track B): `chore/docker-and-deploy` → `main` *(Render live links + screenshots + final README)*
   - **Night of 2 Jan:** Smoke-test live Render frontend + backend, publish individual LinkedIn posts, submit.
6. **Buffer (3 Jan):** Any bug fixes via hotfix PR, individual presentation prep.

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
- [ ] **Local tools note:** Python `3.14.10`, Node `v26.15.0`, npm `11.21.3`, Git `2.98.0`. Docker is not installed on Partner A's machine (validate container build on Render or Partner B's machine if Docker is installed there).
