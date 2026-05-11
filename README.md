# Brainstorm Neuroimaging Expert Knowledge System

![Python](https://img.shields.io/badge/Python-3.10%2B-blue?logo=python)
![License](https://img.shields.io/badge/License-MIT-green)
![Tutorials](https://img.shields.io/badge/Tutorials-28-orange)
![Chunks](https://img.shields.io/badge/KB%20Chunks-194-purple)
![Discord](https://img.shields.io/badge/Discord-Bot-5865F2?logo=discord)

> **Research and education only. Not medical advice.**  
> All content is for learning Brainstorm neuroimaging software.  
> Clinical decisions require a qualified medical professional.

A production-grade, multi-agent knowledge pipeline that ingests all 28 official [Brainstorm](https://neuroimage.usc.edu/brainstorm/) neuroimaging tutorials and transforms them into a layered study system: beginner guides, hands-on lab notebooks, deep technical companions with mathematical foundations, a master glossary, a cross-tutorial concept map, and a retrieval-augmented Discord chatbot — all grounded in epilepsy brain connectivity research.

---

## Architecture

```
tutorial-crawler
      |
      v
concept-extractor
      |
      +---> eeg-seeg-expert ------+
      +---> mri-dti-expert -------+---> tutorial-writer  --> docs/labs/learning-companion/
      +---> connectivity-expert --+---> companion-writer --> docs/summaries/
      +---> epilepsy-clinician ---+---> lab-designer     --> docs/labs/exercises/
                                  |
                                  +--> knowledge-base-builder --> docs/chatbot_knowledge/
                                  +--> discord-bot-architect  --> docs/discord_bot/
                                  
quality-controller validates every agent output at every stage
```

Each tutorial is processed through a **ten-dimensions framework**:
`what | why | input | output | parameters | mistakes | clinical | math | limitations | related`

---

## Knowledge Base Stats

| Layer | Files | Description |
|---|---|---|
| Raw tutorials | 28 | Fetched from neuroimage.usc.edu |
| Concept JSON | 28 | Structured extraction with ten-dimensions framework |
| Expert enrichment | 112 | 4 domain experts × 28 tutorials |
| Beginner guides | 28 | Plain-language step-by-step with epilepsy context |
| Technical companions | 28 | Mathematical foundations, limitations, alternatives |
| Lab notebooks | 28 | Hands-on exercises with troubleshooting tables |
| KB chunks | 194 | JSON chunks for vector retrieval |
| Master glossary | 1 | Deduplicated, categorized across all tutorials |
| Concept map | 1 | 100 cross-tutorial connections, 15 hub concepts |

---

## Discord RAG Chatbot

A locally-hosted retrieval-augmented generation (RAG) chatbot that answers questions about any Brainstorm tutorial using:

- **Retrieval:** `all-MiniLM-L6-v2` (sentence-transformers) + ChromaDB vector store
- **Generation:** Mistral 7B via Ollama (fully local, no API cost)
- **Framework:** discord.py

### Setup

**Prerequisites**
- Python 3.10+
- [Ollama](https://ollama.com) installed with Mistral: `ollama pull mistral`
- A Discord bot token ([discord.com/developers](https://discord.com/developers/applications))

**Install dependencies**
```bash
pip install -r requirements.txt
```

**Configure environment**
```bash
cp .env.example .env
# Edit .env and set your DISCORD_TOKEN
```

**Build the vector store**
```bash
python embed_chunks.py
```

**Run the bot**
```bash
python bot.py
```

### Bot Commands

| Command | Description |
|---|---|
| `!ask <question>` | Ask anything about Brainstorm tutorials |
| `!tutorial <1-28>` | Overview of a specific tutorial |
| `!difficulty beginner\|intermediate\|advanced` | Browse topics by level |
| `!help_bs` | Show all commands |

---

## Repository Structure

```
brainstorm_agents/
|
+-- bot.py                          # Discord RAG bot
+-- embed_chunks.py                 # Vector store builder
+-- requirements.txt
+-- .env.example                    # Token config template
+-- USER MANUAL.md                  # End-user guide
|
+-- docs/
|   +-- raw/                        # Fetched tutorial Markdown (28)
|   +-- processed/                  # Concept JSON + enriched MD (140)
|   +-- labs/
|   |   +-- learning-companion/       # Beginner guides (28)
|   |   +-- exercises/              # Lab notebooks (28)
|   |   +-- lab-index.md
|   +-- summaries/                  # Technical companions (28)
|   +-- glossary/
|   |   +-- master-glossary.md
|   +-- concept_maps/
|   |   +-- all-tutorials-concept-map.md
|   +-- chatbot_knowledge/
|   |   +-- chunks/                 # 194 JSON KB chunks
|   |   +-- index.md
|   +-- discord_bot/                # Architecture docs (4)
```

---

## Tutorial Scope

All 28 Brainstorm AllIntroduction tutorials — from protocol creation through MATLAB scripting:

`CreateProtocol` · `ImportAnatomy` · `ExploreAnatomy` · `ChannelFile` · `ReviewRaw` · `MultipleWindows` · `EventMarkers` · `StimDelays` · `PipelineEditor` · `ArtifactsFilter` · `BadChannels` · `ArtifactsDetect` · `ArtifactsSsp` · `BadSegments` · `Epoching` · `Averaging` · `ExploreRecordings` · `Colormaps` · `ChannelClusters` · `HeadModel` · `NoiseCovariance` · `SourceEstimation` · `Scouts` · `TimeFrequency` · `Difference` · `Statistics` · `Workflows` · `Scripting`

---

## Domain Coverage

- **EEG/SEEG signal processing** — filtering, artifact removal, SSP projectors, bad channel detection
- **Structural neuroimaging** — MRI/CT anatomy, FreeSurfer parcellation, BEM head models
- **Source estimation** — MNE, dSPM, sLORETA, LCMV beamformer, dipole modeling
- **Connectivity analysis** — scouts/ROI time series, time-frequency decomposition, statistical contrasts
- **Epilepsy research** — seizure onset zone localization, SEEG bipolar referencing, interictal spike analysis, presurgical evaluation context

---

## Research Context

Built for epilepsy brain connectivity research with the following long-term objectives:

- Functional and structural connectivity analysis
- Epileptogenic network characterization
- Drug-resistant epilepsy classification (research only)
- Multimodal brain network analysis (EEG + SEEG + MRI + CT + dMRI)

---

## Medical Disclaimer

This repository is for **research and education only**.

- No output constitutes medical advice
- No outcome predictions should inform clinical decisions
- Epilepsy diagnosis and surgical planning require qualified medical professionals
- All claims about surgery outcomes or drug resistance are clearly labeled as investigational research

---

## License

MIT License — see [LICENSE](LICENSE)

---

*Source: [Brainstorm AllIntroduction Tutorial Series](https://neuroimage.usc.edu/brainstorm/Tutorials/AllIntroduction)*
