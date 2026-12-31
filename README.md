# WasteLess — Cafeteria Food Waste Intelligence

**Introduction to Data Science — Semester Project (Option 5)**  
An end-to-end data science web application that cleans messy cafeteria food-waste records, visualizes trends and anomalies, predicts daily `food_waste_kg` with a leakage-free Scikit-learn pipeline, and provides a grounded LangChain + FAISS RAG assistant over credible food-safety and waste-reduction guides.

- **Dataset:** Kaggle [Messy Food Waste Prediction Dataset](https://www.kaggle.com/competitions/messy-food-waste-prediction-dataset)
- **Project Report:** [docs/project_report.md](docs/project_report.md)
- **Data Dictionary & Cleaning Log:** [docs/data_dictionary.md](docs/data_dictionary.md) · [docs/cleaning_log.md](docs/cleaning_log.md)
- **Live Frontend (Render Static Site):** `https://<your-frontend>.onrender.com` *(update after Render deploy)*
- **Live Backend API (Render Web Service):** `https://<your-backend>.onrender.com/docs` *(update after Render deploy)*

---

## Features
- **Interactive 6-Page React + Recharts Dashboard:**
  1. **Overview:** KPI cards (total waste, average/record, record count, date coverage), daily/weekly/monthly trends, category comparisons, live filters, and downloadable waste-reduction reports (CSV / Markdown).
  2. **Explore Data:** Searchable, sortable, paginated records table with anomaly/outlier flags.
  3. **EDA & Insights:** Interactive day-of-week, special-event, staff-experience, Pearson correlation, and monthly trend views complementing 12 static Matplotlib/Seaborn charts (`docs/eda_charts/`).
  4. **Predictions:** Prediction form strictly limited to pre-service model inputs (`waste_category` excluded to prevent target leakage), negative-prediction clipping (`>= 0 kg`), high-volume warnings, actual-vs-predicted scatter plot, and standardized coefficients.
  5. **AI Assistant (RAG):** LangChain + prebuilt FAISS + Google Gemini over USDA FSIS, FDA, EPA, FAO guides and the project data dictionary. Exact dataset figures come from deterministic analytics functions, never LLM guesses. Includes explicit *"Not food-safety certification"* disclaimer.
  6. **About & Methodology:** Cleaning rules, leakage audit, model evaluation, and label legend (**Measured Data / Model Estimate / Recommendation**).

---

## System Architecture

```mermaid
flowchart LR
    K["Kaggle train.csv"] --> C["clean_data.py\n(Pandas / NumPy)"]
    C --> D["cleaned_food_waste.csv\n(867 × 20)"]
    D --> E["EDA Notebook\n(12 Matplotlib/Seaborn Charts)"]
    D --> M["train_model.py\n(Scikit-learn LinearRegression)"]
    M --> A["artifacts/*.joblib\nmetrics.json & metadata.json"]
    KB["knowledge_base/*.md\n(USDA/FDA/EPA/FAO + Dict)"] --> F["build_faiss.py\n(Gemini Embeddings → FAISS)"]
    D & A & F --> API["FastAPI Backend\n(Render Web Service, 512 MB)"]
    API <--> UI["React + Vite + Recharts\n(Render Static Site)"]
```

---

## Key Evaluation Results (Chronological 80/20 Holdout)
- **Train:** `693` rows (`2022-01-01` → `2024-03-10`) · **Test:** `174` rows (`2024-03-11` → `2024-09-26`)

| Model | MAE (kg) | RMSE (kg) | R² |
|---|---:|---:|---:|
| Naive Baseline (train mean `44.94 kg`) | 13.80 | 26.09 | -0.0014 |
| Naive Baseline (train median `41.76 kg`) | 12.98 | 26.16 | -0.0071 |
| **Linear Regression (raw & clipped `>= 0`)** | **4.83** | **7.51** | **0.9170** |

*Volume sensitivity:* Normal volume (`meals_served <= 500`, `n=169`) achieves **`MAE = 4.12 kg`, `RMSE = 5.19 kg`, `R² = 0.7853`**. The 5 high-volume outlier rows (`> 500`) have **`MAE = 28.79 kg`, `R² = -4.5224`**, which is why the UI warns users on high-volume inputs.

---

## Local Setup

### 1. Environment Variables
```bash
cp .env.example .env
# Add your Google AI Studio GEMINI_API_KEY in .env (backend only — never in React!)
```

### 2. Backend (FastAPI)
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r backend/requirements.txt

cd backend
uvicorn app.main:app --reload --port 8000
# Swagger UI: http://localhost:8000/docs
```

### 3. Frontend (React + Vite)
```bash
cd frontend
npm install
npm run dev
# Dashboard: http://localhost:5173
```

### 4. Run Automated Tests
```bash
pytest backend/tests/ -v
```

### 5. Docker (Backend Container)
```bash
docker compose up --build
```

---

## API Endpoints
| Method | Endpoint | Purpose |
|---|---|---|
| `GET` | `/health` | Readiness status (`model_loaded`, `data_loaded`, `faiss_loaded`) |
| `GET` | `/api/filters` | Unique filter dropdown values & date bounds |
| `GET` | `/api/summary` | Filtered KPI totals, averages, record count, date coverage |
| `GET` | `/api/data` | Filtered, searchable, sortable, paginated records |
| `GET` | `/api/eda` | Aggregated chart payloads & correlations |
| `GET` | `/api/report/download?format=csv\|md` | Downloadable waste-reduction report |
| `GET` | `/api/model-info` | Model metadata, leakage audit & evaluation metrics |
| `POST` | `/api/predict` | Estimate `food_waste_kg` (clipped `>= 0 kg`) |
| `POST` | `/api/assistant` | Grounded RAG + deterministic analytics response |

---

## Render Deployment Guide (Free Tier)
- **FastAPI Backend (Web Service):**
  - Runtime: **Docker** (`backend/Dockerfile`, context `.`)
  - Env vars: `GEMINI_API_KEY`, `GEMINI_LLM_MODEL`, `GEMINI_EMBEDDING_MODEL`, `CORS_ORIGINS=https://<frontend>.onrender.com`
  - Free-tier note: **512 MB RAM**, sleeps after 15 min idle (~50s cold start), ephemeral disk (no PyTorch; FAISS index is prebuilt and shipped in repo).
- **React Frontend (Static Site):**
  - Root dir: `frontend`
  - Build command: `npm install && npm run build`
  - Publish dir: `dist`
  - Env var: `VITE_API_BASE_URL=https://<backend>.onrender.com`

---

## Team & 50/50 Parallel Workflow
- **Partner A (`Zaeemali84`):** Data cleaning, ML pipeline, predict/RAG API, frontend core, project report & ML/RAG tests.
- **Partner B (`tehreemsanaullah`):** RAG knowledge & FAISS index, EDA notebook (12 charts), core FastAPI API, frontend AI/ML pages, Docker/Render deploy, API tests & README.
