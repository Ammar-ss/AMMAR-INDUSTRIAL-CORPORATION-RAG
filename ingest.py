"""
ingest.py  |  PaperMind Industrial
─────────────────────────────────────────────────────────────────
Run this ONCE to build the database from your PDF catalogues.
After that, run app.py for the chat interface.

Usage:
    python ingest.py                        # reads ./catalogues/ folder
    python ingest.py --folder /path/to/pdfs # custom folder

What it does:
    1. Reads every PDF from the catalogues folder
    2. Extracts text page-by-page using pdfplumber
    3. Chunks + embeds each page
    4. Saves to a persistent ChromaDB at ./papermind_db/

Re-run anytime you add new catalogues.
"""

import os
import sys
import argparse
import hashlib

import pdfplumber
import chromadb
from sentence_transformers import SentenceTransformer

# ─────────────────────────────────────────────────────────────────────────────
# CONFIG
# ─────────────────────────────────────────────────────────────────────────────
DB_PATH    = "./papermind_db"          # persistent ChromaDB folder
COLLECTION = "catalogues"
EMBED_MODEL = "all-MiniLM-L6-v2"
MIN_CHARS   = 50                       # skip near-empty pages


# ─────────────────────────────────────────────────────────────────────────────
# HELPERS
# ─────────────────────────────────────────────────────────────────────────────

def extract_pages(pdf_path: str) -> list[dict]:
    """
    Extract text from every page of a PDF.
    Returns list of { text, page_num, source } dicts.
    """
    pages = []
    try:
        with pdfplumber.open(pdf_path) as pdf:
            for i, page in enumerate(pdf.pages, start=1):
                text = page.extract_text() or ""
                text = text.strip()
                if len(text) >= MIN_CHARS:
                    pages.append({
                        "text":     text,
                        "page_num": i,
                        "source":   os.path.basename(pdf_path),
                    })
    except Exception as e:
        print(f"  ⚠  Could not read {pdf_path}: {e}")
    return pages


def make_doc_id(source: str, page_num: int) -> str:
    """Stable unique ID so re-ingestion deduplicates correctly."""
    raw = f"{source}::page{page_num}"
    return hashlib.md5(raw.encode()).hexdigest()


# ─────────────────────────────────────────────────────────────────────────────
# MAIN
# ─────────────────────────────────────────────────────────────────────────────

def ingest(folder: str):
    pdf_files = [
        os.path.join(folder, f)
        for f in sorted(os.listdir(folder))
        if f.lower().endswith(".pdf")
    ]

    if not pdf_files:
        print(f"No PDF files found in '{folder}'. Please add your catalogues and try again.")
        sys.exit(1)

    print(f"\nFound {len(pdf_files)} PDF(s) in '{folder}'")

    # ── Embedder ─────────────────────────────────────────────────────────────
    print("Loading sentence embedder (downloads ~90 MB on first run)…")
    embedder = SentenceTransformer(EMBED_MODEL)
    print("Embedder ready ✓\n")

    # ── Persistent ChromaDB ───────────────────────────────────────────────────
    os.makedirs(DB_PATH, exist_ok=True)
    client     = chromadb.PersistentClient(path=DB_PATH)

    # Get or create collection (preserves existing data on re-run)
    collection = client.get_or_create_collection(COLLECTION)
    existing   = set(collection.get()["ids"])
    print(f"Existing chunks in DB: {len(existing)}\n")

    # ── Process PDFs ──────────────────────────────────────────────────────────
    total_added = 0

    for pdf_path in pdf_files:
        fname = os.path.basename(pdf_path)
        print(f"  Processing: {fname}")
        pages = extract_pages(pdf_path)

        if not pages:
            print(f"    → No usable text found. Skipping.")
            continue

        new_pages = [p for p in pages if make_doc_id(p["source"], p["page_num"]) not in existing]

        if not new_pages:
            print(f"    → Already in DB ({len(pages)} pages). Skipping.")
            continue

        # Embed in batches of 32 for memory efficiency
        batch_size = 32
        for start in range(0, len(new_pages), batch_size):
            batch = new_pages[start : start + batch_size]
            texts      = [p["text"]     for p in batch]
            ids        = [make_doc_id(p["source"], p["page_num"]) for p in batch]
            metadatas  = [{"source": p["source"], "page": p["page_num"]} for p in batch]
            embeddings = embedder.encode(texts).tolist()

            collection.add(
                documents=texts,
                embeddings=embeddings,
                ids=ids,
                metadatas=metadatas,
            )
            existing.update(ids)

        total_added += len(new_pages)
        print(f"    → Added {len(new_pages)} pages  (total pages in file: {len(pages)})")

    # ── Summary ───────────────────────────────────────────────────────────────
    final_count = collection.count()
    print(f"\n{'═'*55}")
    print(f"  Ingestion complete!")
    print(f"  Pages added this run : {total_added}")
    print(f"  Total pages in DB    : {final_count}")
    print(f"  Database location    : {os.path.abspath(DB_PATH)}")
    print(f"{'═'*55}\n")
    print("Now run:  streamlit run app.py")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="PaperMind PDF Ingestion")
    parser.add_argument(
        "--folder", default="./catalogues",
        help="Folder containing your PDF catalogues (default: ./catalogues)"
    )
    args = parser.parse_args()

    if not os.path.isdir(args.folder):
        print(f"Folder not found: '{args.folder}'")
        print("Create it and drop your PDF files inside, then run again.")
        os.makedirs(args.folder, exist_ok=True)
        print(f"Created empty folder: {args.folder}")
        sys.exit(1)

    ingest(args.folder)
