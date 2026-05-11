"""
embed_chunks.py
Embeds all 194 KB chunks using free local sentence-transformers
and stores them in a local ChromaDB database.

Run once: python embed_chunks.py
"""

import json
import os
from pathlib import Path

from sentence_transformers import SentenceTransformer
import chromadb

# ── Paths ────────────────────────────────────────────────────────────────────
WORKSPACE = Path(r"C:\Users\georg\OneDrive - Sante et Services sociaux (1)\`Georges Workspace - Documents\brainstorm_agents")
CHUNKS_DIR = WORKSPACE / "docs" / "chatbot_knowledge" / "chunks"
DB_DIR     = WORKSPACE / "chroma_db"

# ── Config ───────────────────────────────────────────────────────────────────
COLLECTION_NAME = "brainstorm_kb"
MODEL_NAME      = "all-MiniLM-L6-v2"   # free, ~90 MB, downloads once

def main():
    print(f"Loading embedding model: {MODEL_NAME} ...")
    model = SentenceTransformer(MODEL_NAME)

    print(f"Opening ChromaDB at: {DB_DIR}")
    DB_DIR.mkdir(exist_ok=True)
    client     = chromadb.PersistentClient(path=str(DB_DIR))
    collection = client.get_or_create_collection(
        name=COLLECTION_NAME,
        metadata={"hnsw:space": "cosine"}
    )

    chunk_files = sorted(CHUNKS_DIR.glob("*.json"))
    print(f"Found {len(chunk_files)} chunk files.")

    # Load existing IDs to skip already-embedded chunks (incremental)
    existing_ids = set(collection.get(include=[])["ids"])
    print(f"Already embedded: {len(existing_ids)} chunks.")

    to_embed = [f for f in chunk_files if json.loads(f.read_text(encoding="utf-8"))["chunk_id"] not in existing_ids]
    print(f"Embedding {len(to_embed)} new chunks ...")

    batch_size = 32
    for i in range(0, len(to_embed), batch_size):
        batch_files = to_embed[i:i + batch_size]
        chunks = [json.loads(f.read_text(encoding="utf-8")) for f in batch_files]

        # Build text to embed: tags + title + content
        texts = []
        for c in chunks:
            tags = ", ".join(c.get("tags", []))
            texts.append(f"[{tags}]\n{c.get('title','')}\n\n{c.get('content','')}")

        embeddings = model.encode(texts, show_progress_bar=False).tolist()

        collection.add(
            ids        = [c["chunk_id"] for c in chunks],
            embeddings = embeddings,
            documents  = [c["content"] for c in chunks],
            metadatas  = [
                {
                    "title":            c.get("title", ""),
                    "source_tutorial":  str(c.get("source_tutorial", "")),
                    "tutorial_slug":    c.get("tutorial_slug", ""),
                    "difficulty":       c.get("difficulty", ""),
                    "chunk_type":       c.get("chunk_type", ""),
                    "citation":         c.get("citation", ""),
                    "medical_disclaimer": c.get("medical_disclaimer", ""),
                    "tags":             ", ".join(c.get("tags", [])),
                }
                for c in chunks
            ],
        )
        print(f"  Embedded {min(i + batch_size, len(to_embed))} / {len(to_embed)}")

    total = collection.count()
    print(f"\nDone. ChromaDB collection '{COLLECTION_NAME}' now has {total} vectors.")
    print(f"Database saved to: {DB_DIR}")

if __name__ == "__main__":
    main()
