"""Build and save the local FAISS vector index for WasteLess RAG assistant.

Reads all Markdown files in `knowledge_base/`, extracts frontmatter metadata
(`title`, `url`, `category`), splits content into overlapping chunks, embeds
them using Google Gemini embeddings (`GEMINI_EMBEDDING_MODEL`), and saves the
index to `backend/artifacts/faiss_index/`.

Usage:
    # Preview loaded documents, metadata, and chunks (no API key needed)
    python backend/scripts/build_faiss.py --dry-run

    # Build and save the FAISS index (requires real GEMINI_API_KEY in .env)
    python backend/scripts/build_faiss.py
"""

from __future__ import annotations

import argparse
import os
import re
import sys
from pathlib import Path
from typing import Tuple

from dotenv import load_dotenv

REPO_ROOT = Path(__file__).resolve().parents[2]
KNOWLEDGE_BASE_DIR = REPO_ROOT / "knowledge_base"
DEFAULT_INDEX_DIR = REPO_ROOT / "backend" / "artifacts" / "faiss_index"

FRONTMATTER_RE = re.compile(r"^---\s*\n(.*?)\n---\s*\n", re.DOTALL)


def parse_frontmatter(text: str, filename: str) -> Tuple[dict, str]:
    """Extract simple YAML key: value frontmatter from a Markdown file."""
    metadata = {
        "source": filename,
        "title": Path(filename).stem.replace("_", " ").title(),
        "url": f"local://knowledge_base/{filename}",
        "category": "waste_reduction",
    }

    match = FRONTMATTER_RE.match(text)
    if not match:
        return metadata, text.strip()

    raw_header = match.group(1)
    body = text[match.end() :].strip()

    for line in raw_header.splitlines():
        if ":" not in line:
            continue
        key, value = line.split(":", 1)
        key = key.strip().lower()
        value = value.strip().strip('"').strip("'")
        if key in {"title", "url", "category", "source"} and value:
            metadata[key] = value

    return metadata, body


def load_markdown_documents(kb_dir: Path) -> list[dict]:
    """Load all .md files from the knowledge base directory."""
    if not kb_dir.exists():
        raise FileNotFoundError(f"Knowledge base directory not found: {kb_dir}")

    md_files = sorted(kb_dir.glob("*.md"))
    if not md_files:
        raise FileNotFoundError(f"No Markdown files found in: {kb_dir}")

    docs = []
    for path in md_files:
        raw_text = path.read_text(encoding="utf-8")
        metadata, body = parse_frontmatter(raw_text, path.name)
        docs.append({"content": body, "metadata": metadata})
    return docs


def split_documents(raw_docs: list[dict], chunk_size: int = 800, chunk_overlap: int = 120):
    """Split loaded documents into overlapping LangChain Document chunks."""
    from langchain_core.documents import Document
    from langchain_text_splitters import RecursiveCharacterTextSplitter

    lc_docs = [Document(page_content=d["content"], metadata=d["metadata"]) for d in raw_docs]
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
        separators=["\n## ", "\n### ", "\n\n", "\n", " ", ""],
    )
    return splitter.split_documents(lc_docs)


def build_index(
    kb_dir: Path,
    output_dir: Path,
    embedding_model: str,
    api_key: str,
    chunk_size: int,
    chunk_overlap: int,
) -> int:
    """Create embeddings with Gemini and save FAISS index locally."""
    from langchain_community.vectorstores import FAISS
    from langchain_google_genai import GoogleGenerativeAIEmbeddings

    raw_docs = load_markdown_documents(kb_dir)
    chunks = split_documents(raw_docs, chunk_size=chunk_size, chunk_overlap=chunk_overlap)

    print(f"Loaded {len(raw_docs)} documents -> {len(chunks)} chunks")
    print(f"Using embedding model: {embedding_model}")

    embeddings = GoogleGenerativeAIEmbeddings(
        model=embedding_model,
        google_api_key=api_key,
    )
    vectorstore = FAISS.from_documents(chunks, embeddings)

    output_dir.mkdir(parents=True, exist_ok=True)
    vectorstore.save_local(str(output_dir))
    print(f"Saved FAISS index to: {output_dir}")
    return len(chunks)


def main() -> int:
    load_dotenv(REPO_ROOT / ".env")

    parser = argparse.ArgumentParser(description="Build WasteLess FAISS index.")
    parser.add_argument("--kb-dir", type=Path, default=KNOWLEDGE_BASE_DIR)
    parser.add_argument("--output-dir", type=Path, default=DEFAULT_INDEX_DIR)
    parser.add_argument("--chunk-size", type=int, default=800)
    parser.add_argument("--chunk-overlap", type=int, default=120)
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Validate documents and chunking without calling the Gemini API.",
    )
    args = parser.parse_args()

    raw_docs = load_markdown_documents(args.kb_dir)
    if args.dry_run:
        print(f"[DRY RUN] Found {len(raw_docs)} knowledge base documents:")
        for doc in raw_docs:
            meta = doc["metadata"]
            print(
                f"  - {meta['source']} | category={meta['category']} | "
                f"chars={len(doc['content'])} | title={meta['title']}"
            )
        return 0

    api_key = os.getenv("GEMINI_API_KEY", "").strip()
    if not api_key or api_key == "your_gemini_api_key_here":
        print(
            "ERROR: GEMINI_API_KEY is missing or still set to the placeholder in .env.\n"
            "Add a valid Google AI Studio API key to your local .env file and re-run.",
            file=sys.stderr,
        )
        return 1

    embedding_model = os.getenv("GEMINI_EMBEDDING_MODEL", "gemini-embedding-2").strip()
    if not embedding_model.startswith("models/"):
        embedding_model = f"models/{embedding_model}"

    build_index(
        kb_dir=args.kb_dir,
        output_dir=args.output_dir,
        embedding_model=embedding_model,
        api_key=api_key,
        chunk_size=args.chunk_size,
        chunk_overlap=args.chunk_overlap,
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
