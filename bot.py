"""
bot.py — Brainstorm Neuroimaging Discord Bot
Retrieves relevant KB chunks then uses local Ollama (llama3.2) to synthesize a real answer.

Usage:
  1. Make sure Ollama is running: ollama serve  (in a separate PowerShell window)
  2. Set token:  $env:DISCORD_TOKEN = "your-token"
  3. python bot.py

Commands:
  !ask <question>        — ask anything about Brainstorm tutorials
  !tutorial <number>     — info about a specific tutorial (1-28)
  !difficulty <level>    — beginner | intermediate | advanced
  !help_bs               — show commands
"""

import os
import json
import urllib.request
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()  # reads .env file if present

import discord
from discord.ext import commands
from sentence_transformers import SentenceTransformer
import chromadb

# ── Config ───────────────────────────────────────────────────────────────────
WORKSPACE       = Path(r"C:\Users\georg\OneDrive - Sante et Services sociaux (1)\`Georges Workspace - Documents\brainstorm_agents")
DB_DIR          = WORKSPACE / "chroma_db"
COLLECTION_NAME = "brainstorm_kb"
MODEL_NAME      = "all-MiniLM-L6-v2"
OLLAMA_URL      = "http://localhost:11434/api/generate"
OLLAMA_MODEL    = "mistral"
TOP_K           = 4

MEDICAL_DISCLAIMER = (
    "\n\n> ⚠️ *Research and education only. Not medical advice. "
    "Clinical decisions require a qualified medical professional.*"
)

SYSTEM_PROMPT = (
    "You are a Brainstorm neuroimaging expert assistant. "
    "Brainstorm is a MATLAB/Python software for EEG, MEG, and SEEG analysis. "
    "Answer the user's question clearly and concisely using ONLY the context provided. "
    "If the context does not contain enough information, say so honestly. "
    "Do not invent parameter values or menu paths. "
    "Keep your answer under 300 words."
)

# ── Load embedding model and DB ───────────────────────────────────────────────
print("Loading embedding model ...")
model = SentenceTransformer(MODEL_NAME)

print(f"Connecting to ChromaDB at {DB_DIR} ...")
client     = chromadb.PersistentClient(path=str(DB_DIR))
collection = client.get_collection(COLLECTION_NAME)
print(f"KB ready — {collection.count()} chunks loaded.")

# ── Ollama helper ─────────────────────────────────────────────────────────────
def ask_ollama(question: str, context_chunks: list[dict]) -> str:
    context = "\n\n---\n\n".join(
        f"[{c['meta'].get('title','')}]\n{c['content']}"
        for c in context_chunks
    )
    prompt = (
        f"{SYSTEM_PROMPT}\n\n"
        f"CONTEXT:\n{context}\n\n"
        f"QUESTION: {question}\n\n"
        f"ANSWER:"
    )
    payload = json.dumps({
        "model": OLLAMA_MODEL,
        "prompt": prompt,
        "stream": False
    }).encode("utf-8")

    req = urllib.request.Request(
        OLLAMA_URL,
        data=payload,
        headers={"Content-Type": "application/json"},
        method="POST"
    )
    with urllib.request.urlopen(req, timeout=120) as resp:
        result = json.loads(resp.read().decode("utf-8"))
    return result.get("response", "").strip()

# ── Retrieval ─────────────────────────────────────────────────────────────────
def retrieve(query: str, n: int = TOP_K, filters: dict = None) -> list[dict]:
    embedding = model.encode([query]).tolist()
    kwargs = dict(
        query_embeddings=embedding,
        n_results=n,
        include=["documents", "metadatas", "distances"]
    )
    if filters:
        kwargs["where"] = filters
    results = collection.query(**kwargs)
    chunks = []
    for doc, meta, dist in zip(
        results["documents"][0],
        results["metadatas"][0],
        results["distances"][0]
    ):
        chunks.append({"content": doc, "meta": meta, "score": round(1 - dist, 3)})
    return chunks

def is_clinical(chunks: list[dict]) -> bool:
    return any(
        c["meta"].get("chunk_type") == "clinical" or c["meta"].get("medical_disclaimer")
        for c in chunks
    )

# ── Discord bot ───────────────────────────────────────────────────────────────
intents = discord.Intents.default()
intents.message_content = True
bot = commands.Bot(command_prefix="!", intents=intents)

@bot.event
async def on_ready():
    print(f"Bot online as {bot.user}")

@bot.command(name="ask")
async def ask_cmd(ctx, *, question: str):
    """Ask anything about Brainstorm tutorials."""
    async with ctx.typing():
        chunks = retrieve(question)
        if not chunks:
            await ctx.send("I couldn't find relevant information for that question.")
            return

        answer = ask_ollama(question, chunks)

        # Build citations footer
        seen = set()
        citations = []
        for c in chunks:
            cite = c["meta"].get("citation", "")
            if cite and cite not in seen:
                seen.add(cite)
                citations.append(f"• {cite}")

        footer = "\n**Sources:**\n" + "\n".join(citations)
        if is_clinical(chunks):
            footer += MEDICAL_DISCLAIMER

        full = answer + "\n" + footer

    for part in [full[i:i+1900] for i in range(0, len(full), 1900)]:
        await ctx.send(part)

@bot.command(name="tutorial")
async def tutorial_cmd(ctx, number: int):
    """Get info about a specific tutorial number (1-28)."""
    async with ctx.typing():
        chunks = retrieve(
            f"tutorial {number} overview what does it cover",
            filters={"source_tutorial": str(number)}
        )
        if not chunks:
            await ctx.send(f"No information found for tutorial {number}.")
            return
        answer = ask_ollama(f"What does Brainstorm tutorial {number} cover and why is it important?", chunks)
        footer = f"\n**Source:** Tutorial {number} KB chunks"
        if is_clinical(chunks):
            footer += MEDICAL_DISCLAIMER
    await ctx.send(answer + footer)

@bot.command(name="difficulty")
async def difficulty_cmd(ctx, level: str):
    """List topics at a difficulty level: beginner | intermediate | advanced"""
    level = level.lower()
    if level not in ("beginner", "intermediate", "advanced"):
        await ctx.send("Use: `!difficulty beginner`, `!difficulty intermediate`, or `!difficulty advanced`")
        return
    async with ctx.typing():
        results = collection.get(where={"difficulty": level}, include=["metadatas"], limit=20)
        seen, topics = set(), []
        for meta in results["metadatas"]:
            slug = meta.get("tutorial_slug", "")
            if slug and slug not in seen:
                seen.add(slug)
                topics.append(f"• {slug} (Tutorial {meta.get('source_tutorial','')})")
        msg = f"**{level.capitalize()} topics in the KB:**\n" + "\n".join(topics)
    await ctx.send(msg)

@bot.command(name="help_bs")
async def help_bs(ctx):
    await ctx.send(
        "**Brainstorm KB Bot — commands:**\n"
        "`!ask <question>` — ask anything about Brainstorm tutorials\n"
        "`!tutorial <1-28>` — overview of a specific tutorial\n"
        "`!difficulty beginner|intermediate|advanced` — browse topics by level\n"
        "`!help_bs` — show this message\n\n"
        "*Powered by local llama3.2 + ChromaDB. Research use only.*"
    )

if __name__ == "__main__":
    token = os.environ.get("DISCORD_TOKEN")
    if not token:
        print("ERROR: Set DISCORD_TOKEN before running.")
        print("PowerShell: $env:DISCORD_TOKEN = 'your-token-here'")
        raise SystemExit(1)
    bot.run(token)
