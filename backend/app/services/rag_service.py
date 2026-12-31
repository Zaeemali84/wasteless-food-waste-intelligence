"""RAG Assistant service for WasteLess (Partner A — Phase 3).

Combines:
1. Deterministic analytics tool routing for exact dataset numbers & ML metrics
   (NEVER asks the LLM to guess numeric totals).
2. LangChain + prebuilt FAISS vector retrieval over curated food-safety,
   food-storage, portion-planning, waste-reduction docs & data dictionary.
3. Google Gemini LLM (hosted free tier; zero PyTorch / Render 512 MB friendly).
4. Grounded citations, insufficient-evidence detection, and food-safety disclaimer.
"""

from __future__ import annotations

import os
import re
from functools import lru_cache
from pathlib import Path
from typing import Any

import pandas as pd

from app.services.ml_service import load_model_metrics

BACKEND_ROOT = Path(__file__).resolve().parents[2]
REPO_ROOT = BACKEND_ROOT.parent
DEFAULT_FAISS_DIR = BACKEND_ROOT / "artifacts" / "faiss_index"
DEFAULT_DATA_PATH = REPO_ROOT / "data" / "processed" / "cleaned_food_waste.csv"

DISCLAIMER = (
    "Not food-safety certification. Informational and educational guidance only; "
    "always follow local health authority regulations."
)

# Lower L2 distance = more similar in FAISS IndexFlatL2.
# Chunks above this threshold are treated as weak/irrelevant evidence.
RELEVANCE_DISTANCE_THRESHOLD = 1.15

ANALYTICS_PATTERNS = re.compile(
    r"\b("
    r"total|sum|average|mean|median|how many|count|records?|rows?|dataset|"
    r"date range|coverage|earliest|latest|min|max|highest|lowest|most waste|"
    r"least waste|which category|compare categor|category breakdown|"
    r"by day|which day|day of week|special event|mae|rmse|r2|r\^2|"
    r"model accuracy|baseline|error|outlier"
    r")\b",
    re.IGNORECASE,
)

MODEL_METRIC_PATTERNS = re.compile(
    r"\b(mae|rmse|r2|r\^2|baseline|linear regression|model accuracy|model performance|residual|clip)\b",
    re.IGNORECASE,
)


def _resolve_faiss_dir() -> Path:
    raw = os.getenv("FAISS_INDEX_DIR", "").strip()
    if not raw:
        return DEFAULT_FAISS_DIR
    candidate = Path(raw)
    return candidate if candidate.is_absolute() else (BACKEND_ROOT / candidate).resolve()


def _resolve_data_path() -> Path:
    raw = os.getenv("CLEAN_DATA_PATH", "").strip()
    if not raw:
        return DEFAULT_DATA_PATH
    candidate = Path(raw)
    if candidate.is_absolute():
        return candidate
    for base in (BACKEND_ROOT, REPO_ROOT):
        resolved = (base / candidate).resolve()
        if resolved.exists():
            return resolved
    return (BACKEND_ROOT / candidate).resolve()


def _normalize_model_name(name: str, default: str) -> str:
    clean = (name or default).strip()
    return clean if clean.startswith("models/") else f"models/{clean}"


def is_faiss_loaded() -> bool:
    """Return True if prebuilt FAISS index files exist on disk."""
    faiss_dir = _resolve_faiss_dir()
    return (faiss_dir / "index.faiss").exists() and (faiss_dir / "index.pkl").exists()


@lru_cache(maxsize=1)
def _load_clean_df() -> pd.DataFrame:
    path = _resolve_data_path()
    if not path.exists():
        raise FileNotFoundError(f"Cleaned dataset not found at {path}")
    return pd.read_csv(path)


def _compute_analytics_context(question: str) -> tuple[str, list[dict[str, str]]]:
    """Deterministically compute exact dataset numbers & ML metrics using Pandas/JSON."""
    df = _load_clean_df()
    lines = [
        "Verified Dataset Analytics (computed directly from cleaned_food_waste.csv — exact figures):",
        f"- Record count: {len(df)} unique daily records",
        f"- Date coverage: {df['date'].min()} to {df['date'].max()}",
        f"- Total food_waste_kg: {df['food_waste_kg'].sum():,.2f} kg",
        f"- Mean food_waste_kg: {df['food_waste_kg'].mean():.2f} kg",
        f"- Median food_waste_kg: {df['food_waste_kg'].median():.2f} kg",
        f"- Min / Max food_waste_kg: {df['food_waste_kg'].min():.2f} kg / {df['food_waste_kg'].max():.2f} kg",
        f"- Mean waste_per_meal_kg (EDA proxy): {df['waste_per_meal_kg'].mean():.4f} kg/meal",
        f"- Flagged high-volume outliers (meals_served > 500): {int((df['is_high_volume_outlier'] == 1).sum())} records",
        f"- Flagged temperature anomalies (set to NaN): {int((df['is_temp_anomaly'] == 1).sum())} records",
    ]

    cat_summary = (
        df.groupby("waste_category")["food_waste_kg"]
        .agg(["count", "sum", "mean"])
        .sort_values("sum", ascending=False)
    )
    cat_lines = [
        f"  * {cat}: {int(r['count'])} records, total {r['sum']:,.2f} kg, mean {r['mean']:.2f} kg"
        for cat, r in cat_summary.iterrows()
    ]
    lines.append("- By waste_category (descending total):")
    lines.extend(cat_lines)

    dow_summary = (
        df.groupby("day_name")["food_waste_kg"]
        .agg(["count", "mean", "sum"])
        .sort_values("mean", ascending=False)
    )
    dow_lines = [
        f"  * {day}: {int(r['count'])} records, mean {r['mean']:.2f} kg, total {r['sum']:,.2f} kg"
        for day, r in dow_summary.iterrows()
    ]
    lines.append("- By day_name (descending mean):")
    lines.extend(dow_lines)

    ev_summary = df.groupby("special_event")["food_waste_kg"].agg(["count", "mean", "sum"])
    for flag, r in ev_summary.iterrows():
        label = "Special event (1)" if int(flag) == 1 else "Regular day (0)"
        lines.append(
            f"- {label}: {int(r['count'])} records, mean {r['mean']:.2f} kg, total {r['sum']:,.2f} kg"
        )

    sources = [
        {
            "title": "WasteLess Cleaned Dataset Analytics (Pandas)",
            "source": "data/processed/cleaned_food_waste.csv",
            "url": "local://data/processed/cleaned_food_waste.csv",
            "snippet": (
                f"{len(df)} unique daily records ({df['date'].min()} to {df['date'].max()}), "
                f"total waste {df['food_waste_kg'].sum():,.2f} kg, mean {df['food_waste_kg'].mean():.2f} kg."
            ),
        }
    ]

    if MODEL_METRIC_PATTERNS.search(question):
        try:
            m = load_model_metrics()
            b = m["baseline"]
            lr = m["linear_regression_clipped"]
            nv = m["error_summary"]["volume_sensitivity"].get("normal_volume_metrics", {})
            hv = m["error_summary"]["volume_sensitivity"].get("high_volume_metrics", {})
            lines.extend(
                [
                    "Verified ML Evaluation Metrics (chronological 80/20 holdout from metrics.json):",
                    f"- Train/Test size: {m['train_size']} / {m['test_size']} ({m['test_date_range'][0]} to {m['test_date_range'][1]})",
                    f"- Naive baseline (train mean {b['value_kg']:.2f} kg): MAE={b['mae']:.4f}, RMSE={b['rmse']:.4f}, R2={b['r2']:.4f}",
                    f"- Linear Regression (clipped >= 0): MAE={lr['mae']:.4f}, RMSE={lr['rmse']:.4f}, R2={lr['r2']:.4f}",
                    f"- Negative test predictions clipped: {m['negative_prediction_count_test']}",
                ]
            )
            if nv:
                lines.append(
                    f"- Normal volume (<=500 meals): MAE={nv['mae']:.4f}, RMSE={nv['rmse']:.4f}, R2={nv['r2']:.4f}"
                )
            if hv:
                lines.append(
                    f"- High volume (>500 meals): MAE={hv['mae']:.4f}, RMSE={hv['rmse']:.4f}, R2={hv['r2']:.4f}"
                )
            sources.append(
                {
                    "title": "WasteLess Linear Regression Evaluation Metrics",
                    "source": "backend/artifacts/metrics.json",
                    "url": "local://backend/artifacts/metrics.json",
                    "snippet": (
                        f"Holdout MAE={lr['mae']:.2f} kg, RMSE={lr['rmse']:.2f} kg, R2={lr['r2']:.4f} "
                        f"vs baseline MAE={b['mae']:.2f} kg."
                    ),
                }
            )
        except Exception:
            pass

    return "\n".join(lines), sources


def _get_vectorstore(api_key: str):
    """Load the prebuilt FAISS index using the configured Gemini embedding model."""
    from langchain_community.vectorstores import FAISS
    from langchain_google_genai import GoogleGenerativeAIEmbeddings

    faiss_dir = _resolve_faiss_dir()
    if not is_faiss_loaded():
        raise FileNotFoundError(f"FAISS index not found in {faiss_dir}")

    emb_model = _normalize_model_name(
        os.getenv("GEMINI_EMBEDDING_MODEL", "gemini-embedding-2"),
        "gemini-embedding-2",
    )
    embeddings = GoogleGenerativeAIEmbeddings(model=emb_model, google_api_key=api_key)
    return FAISS.load_local(
        str(faiss_dir),
        embeddings,
        allow_dangerous_deserialization=True,
    )


def _get_llm(api_key: str):
    from langchain_google_genai import ChatGoogleGenerativeAI

    llm_model = os.getenv("GEMINI_LLM_MODEL", "gemini-3.5-flash-lite").strip()
    return ChatGoogleGenerativeAI(
        model=llm_model,
        google_api_key=api_key,
        temperature=0.1,
    )


def answer_question(question: str, k: int = 4) -> dict[str, Any]:
    """Answer a user question using RAG + deterministic analytics tools."""
    q = (question or "").strip()
    if not q:
        return {
            "answer": "Please enter a question about food safety, food storage, waste reduction, or the WasteLess dataset.",
            "sources": [],
            "used_analytics_tool": False,
            "insufficient_evidence": True,
            "disclaimer": DISCLAIMER,
        }

    needs_analytics = bool(ANALYTICS_PATTERNS.search(q))
    analytics_context = ""
    analytics_sources: list[dict[str, str]] = []
    if needs_analytics:
        try:
            analytics_context, analytics_sources = _compute_analytics_context(q)
        except Exception:
            needs_analytics = False

    api_key = os.getenv("GEMINI_API_KEY", "").strip()
    if not api_key or api_key == "your_gemini_api_key_here":
        # If the user asked a pure analytics question, still give exact verified numbers!
        if needs_analytics and analytics_context:
            return {
                "answer": (
                    "GEMINI_API_KEY is not configured, so semantic document search is unavailable. "
                    "Here are the exact figures computed directly from the dataset:\n\n"
                    f"{analytics_context}"
                ),
                "sources": analytics_sources,
                "used_analytics_tool": True,
                "insufficient_evidence": False,
                "disclaimer": DISCLAIMER,
            }
        raise RuntimeError(
            "GEMINI_API_KEY is missing or still a placeholder in backend environment variables."
        )

    # 1. Retrieve relevant passages from prebuilt FAISS index
    retrieved_sources: list[dict[str, str]] = []
    doc_snippets: list[str] = []
    try:
        vectorstore = _get_vectorstore(api_key)
        docs_and_scores = vectorstore.similarity_search_with_score(q, k=k)
        for doc, score in docs_and_scores:
            if float(score) <= RELEVANCE_DISTANCE_THRESHOLD:
                meta = doc.metadata or {}
                snippet = doc.page_content.strip().replace("\n", " ")[:280]
                retrieved_sources.append(
                    {
                        "title": str(meta.get("title", meta.get("source", "Knowledge Base"))),
                        "source": str(meta.get("source", "unknown")),
                        "url": str(meta.get("url", "")),
                        "snippet": snippet,
                    }
                )
                doc_snippets.append(
                    f"[Source: {meta.get('title', meta.get('source', 'doc'))} | "
                    f"URL: {meta.get('url', 'local')}]\n{doc.page_content.strip()}"
                )
    except FileNotFoundError:
        if not needs_analytics:
            raise

    all_sources = analytics_sources + retrieved_sources

    # 2. Insufficient evidence guardrail
    if not doc_snippets and not analytics_context:
        return {
            "answer": (
                "I do not have sufficient evidence in the WasteLess knowledge base or dataset "
                "to answer this question reliably. Try asking about leftover food safety, cold "
                "storage guidelines, cafeteria portion planning, waste-reduction practices, or "
                "exact statistics from the cleaned WasteLess dataset."
            ),
            "sources": [],
            "used_analytics_tool": False,
            "insufficient_evidence": True,
            "disclaimer": DISCLAIMER,
        }

    # 3. Grounded generation via Gemini
    context_blocks = []
    if analytics_context:
        context_blocks.append(analytics_context)
    if doc_snippets:
        context_blocks.append("Retrieved Knowledge Base Passages:\n\n" + "\n\n---\n\n".join(doc_snippets))
    combined_context = "\n\n================================\n\n".join(context_blocks)

    prompt = (
        "You are WasteLess, a cafeteria food-waste intelligence assistant.\n"
        "Strict rules:\n"
        "1. Answer ONLY using the provided VERIFIED CONTEXT below.\n"
        "2. If the context does not contain enough evidence to answer the question, explicitly say "
        "'There is insufficient evidence in the provided sources to answer this reliably.'\n"
        "3. Never guess or invent dataset numbers. Only cite exact figures present in the "
        "'Verified Dataset Analytics' or 'Verified ML Evaluation Metrics' sections.\n"
        "4. Cite source titles inline when referencing knowledge-base guidance.\n"
        "5. Keep the answer concise, practical, and clear. Never claim to provide food-safety certification.\n\n"
        f"VERIFIED CONTEXT:\n{combined_context}\n\n"
        f"USER QUESTION: {q}\n\n"
        "ANSWER:"
    )

    llm = _get_llm(api_key)
    response = llm.invoke(prompt)
    answer_text = str(getattr(response, "content", response)).strip()

    insufficient_flag = "insufficient evidence" in answer_text.lower()
    return {
        "answer": answer_text,
        "sources": all_sources,
        "used_analytics_tool": needs_analytics,
        "insufficient_evidence": insufficient_flag,
        "disclaimer": DISCLAIMER,
    }
