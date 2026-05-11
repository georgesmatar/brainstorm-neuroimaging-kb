# Brainstorm Neuroimaging Learning System — User Manual

> **Research and education only. Not medical advice.**
> All content in this workspace is for learning Brainstorm neuroimaging software.
> Clinical decisions require a qualified medical professional.

---

## What is this?

This workspace is a complete self-study system for the
[Brainstorm neuroimaging software](https://neuroimage.usc.edu/brainstorm/),
covering 28 tutorials focused on EEG, MEG, SEEG, MRI, and epilepsy brain
connectivity analysis.

It was built by a pipeline of AI agents that read all 28 official Brainstorm
tutorials and produced study materials at multiple levels of depth.

---

## Who is this for?

- New lab members learning Brainstorm from scratch
- Researchers who want to understand the math behind the software
- Students preparing for epilepsy connectivity analysis projects

---

## Recommended Learning Path

Follow this order. Each stage builds on the previous one.

### Stage 1 — Start here (beginner)
Read the learning companion guide for each tutorial in order.

**Folder:** `docs/labs/learning-companion/`
**Files:** `tutorial-01-createprotocol-guide.md` -> `tutorial-28-scripting-guide.md`

Each guide contains:
- Plain-language explanation of what the tutorial does and why it matters
- Key terms table
- Step-by-step instructions with common mistakes
- Verify your work checkpoints
- Epilepsy research connection
- Medical disclaimer

**Tip:** Start with tutorials 1-9 (setup and basics) before moving to 10-28.

---

### Stage 2 — Hands-on practice (intermediate)
Do the lab exercises for each tutorial.

**Folder:** `docs/labs/exercises/`
**Index:** `docs/labs/lab-index.md` — open this first for the full list and progress tracker

Each lab notebook contains:
- 3-6 hands-on exercises with expected outputs
- Troubleshooting tables for common errors
- Reflection questions that test real understanding
- Epilepsy context exercises with model answers
- Self-assessment checklist

**Tip:** Do the lab for a tutorial immediately after reading its learning companion guide.

---

### Stage 3 — Deep understanding (advanced)
Read the technical companion for topics you want to master deeply.

**Folder:** `docs/summaries/`
**Files:** `tutorial-22-sourceestimation-companion.md` is a good starting point

Each companion contains:
- Full mathematical foundations with formulas
- Limitations tables
- Comparison with alternative methods
- Clinical connections for epilepsy research
- Glossary contributions

---

### Stage 4 — Reference materials

| Resource | Location | Use it when... |
|---|---|---|
| Master glossary | `docs/glossary/master-glossary.md` | You encounter an unfamiliar term |
| Concept map | `docs/concept_maps/all-tutorials-concept-map.md` | You want to see how tutorials connect |
| Raw tutorial content | `docs/raw/` | You want the original Brainstorm tutorial text |
| Structured concepts | `docs/processed/` | You want JSON-structured concept data |

---

## Using the Discord Bot

The Discord bot lets you ask questions about any Brainstorm tutorial in plain language.

### Starting the bot

1. Double-click **`START BOT.bat`** in this folder
2. A black command window opens — keep it open
3. You should see: `Bot online as Brainstorm KB#4296`
4. Go to your Discord server and use the commands below

> The bot goes offline when you close the window or shut down your PC.

### Bot commands

| Command | What it does | Example |
|---|---|---|
| `!ask <question>` | Ask anything about Brainstorm tutorials | `!ask what is source estimation?` |
| `!tutorial <1-28>` | Get an overview of a specific tutorial | `!tutorial 22` |
| `!difficulty <level>` | Browse topics by level | `!difficulty beginner` |
| `!help_bs` | Show all available commands | `!help_bs` |

### Example questions to try

    !ask what is the difference between MNE and dSPM?
    !ask how do I remove cardiac artifacts in Brainstorm?
    !ask what inputs do I need before running source estimation?
    !ask why is the noise covariance matrix important?
    !ask how does SEEG differ from scalp EEG?
    !tutorial 20
    !difficulty advanced

### How the bot works

1. Your question is converted to a vector (embedding)
2. The 4 most relevant knowledge chunks are retrieved from the local database
3. A local AI model (Mistral) reads those chunks and writes a real answer
4. Sources are cited at the bottom of every answer

No internet is required except for Discord itself. No API keys, no cost per query.

---

## Folder Structure

    brainstorm_agents/
    |
    +-- START BOT.bat              <- Double-click to start the Discord bot
    +-- bot.py                     <- Bot source code
    +-- embed_chunks.py            <- Script that built the vector database
    +-- USER MANUAL.md             <- This file
    |
    +-- docs/
    |   +-- raw/                   <- Original tutorial content (28 files)
    |   +-- processed/             <- Structured concepts JSON + enriched MD
    |   +-- labs/
    |   |   +-- learning-companion/  <- Simplified beginner guides (28 files)
    |   |   +-- exercises/         <- Lab notebook exercises (28 files)
    |   |   +-- lab-index.md       <- Lab progress tracker
    |   +-- summaries/             <- Deep technical companions (28 files)
    |   +-- glossary/
    |   |   +-- master-glossary.md <- Master glossary of all terms
    |   +-- concept_maps/
    |   |   +-- all-tutorials-concept-map.md
    |   +-- chatbot_knowledge/
    |   |   +-- chunks/            <- 194 JSON knowledge chunks for the bot
    |   |   +-- index.md           <- KB index and statistics
    |   +-- discord_bot/           <- Bot architecture documentation (4 files)
    |
    +-- chroma_db/                 <- Local vector database (do not delete)

---

## Tutorial Coverage

All 28 official Brainstorm introduction tutorials are covered:

| # | Topic | Difficulty |
|---|---|---|
| 1 | Create Protocol | Beginner |
| 2 | Import Anatomy | Beginner |
| 3 | Explore Anatomy | Beginner |
| 4 | Channel File | Beginner |
| 5 | Review Raw | Beginner |
| 6 | Multiple Windows | Beginner |
| 7 | Event Markers | Beginner |
| 8 | Stimulus Delays | Intermediate |
| 9 | Pipeline Editor | Intermediate |
| 10 | Artifacts Filter | Intermediate |
| 11 | Bad Channels | Intermediate |
| 12 | Artifacts Detect | Intermediate |
| 13 | Artifacts SSP | Intermediate |
| 14 | Bad Segments | Intermediate |
| 15 | Epoching | Intermediate |
| 16 | Averaging | Intermediate |
| 17 | Explore Recordings | Intermediate |
| 18 | Colormaps | Beginner |
| 19 | Channel Clusters | Intermediate |
| 20 | Head Model | Advanced |
| 21 | Noise Covariance | Advanced |
| 22 | Source Estimation | Advanced |
| 23 | Scouts | Advanced |
| 24 | Time-Frequency | Advanced |
| 25 | Difference | Intermediate |
| 26 | Statistics | Advanced |
| 27 | Workflows | Advanced |
| 28 | Scripting | Advanced |

---

## Troubleshooting

**Bot does not respond in Discord**
- Make sure the black START BOT.bat window is still open
- Check that you typed !ask (not ask!)
- Wait 10-20 seconds for the first response (model warm-up)

**Bot gives vague answers**
- Ask more specific questions: include the tutorial number or exact term
- Try !tutorial 22 instead of a general question

**START BOT.bat window closes immediately**
- Open PowerShell manually, cd into this folder, and run: python bot.py

**Bot goes offline after PC restart**
- Double-click START BOT.bat again to bring it back online

---

## Medical Disclaimer

This workspace is for **research and education only**.

- No content constitutes medical advice
- No outcome predictions should inform clinical decisions
- Epilepsy diagnosis and surgical planning require qualified medical professionals
- All claims about surgery outcomes or drug resistance are research-context only

---

*Built with the Brainstorm Expert Agent Pipeline*
*Source: https://neuroimage.usc.edu/brainstorm/Tutorials/AllIntroduction*
