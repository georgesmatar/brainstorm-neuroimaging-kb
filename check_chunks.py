"""
check_chunks.py
Finds chunk files that failed to embed by comparing chunk files vs ChromaDB contents.
"""

import json
from pathlib import Path
import chromadb

WORKSPACE       = Path(r"C:\Users\georg\OneDrive - Sante et Services sociaux (1)\Georges Workspace - Documents\brainstorm_agents")
CHUNKS_DIR      = WORKSPACE / "docs" / "chatbot_knowledge" / "chunks"
DB_DIR          = WORKSPACE / "chroma_db"
COLLECTION_NAME = "brainstorm_kb"

client     = chromadb.PersistentClient(path=str(DB_DIR))
collection = client.get_collection(COLLECTION_NAME)
existing   = set(collection.get(include=[])["ids"])

print(f"ChromaDB has {len(existing)} chunks.\n")

missing = []
bad_json = []

for f in sorted(CHUNKS_DIR.glob("*.json")):
    try:
        data = json.loads(f.read_text(encoding="utf-8"))
        chunk_id = data.get("chunk_id", "")
        if chunk_id not in existing:
            missing.append((f.name, chunk_id, "not in DB"))
    except Exception as e:
        bad_json.append((f.name, str(e)))

if bad_json:
    print("=== FILES WITH BAD JSON ===")
    for name, err in bad_json:
        print(f"  {name}: {err}")

if missing:
    print(f"\n=== {len(missing)} CHUNKS NOT IN DB ===")
    for name, cid, reason in missing:
        print(f"  {name}  (chunk_id: '{cid}')")
else:
    print("All chunk files are in the DB — nothing missing.")
