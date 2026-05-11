# Student Setup Guide

> **Research and education only. Not medical advice.**

This guide is for medical students and researchers who want to use the
Brainstorm Neuroimaging Knowledge System on their own computer.
No programming experience required.

---

## What You Will Be Able To Do

- Read learning companion guides for all 28 Brainstorm tutorials
- Complete hands-on lab exercises
- Ask a Discord chatbot questions about neuroimaging in plain language
- Access deep technical companions with mathematical explanations

---

## Step 1: Download the Study Materials

1. Go to: **github.com/georgesmatar/brainstorm-neuroimaging-kb**
2. Click the green **"Code"** button
3. Click **"Download ZIP"**
4. Once downloaded, right-click the ZIP file and click **"Extract All"**
5. Choose a folder you will remember (e.g. your Desktop or Documents)

You now have all the study materials. You can open any `.md` file with
Notepad, Word, or VS Code to read the guides and lab notebooks.

---

## Step 2: Read the Study Materials (No Installation Required)

Open the extracted folder and start here:

| File / Folder | What it contains |
|---|---|
| `USER MANUAL.md` | Full guide on how to use everything |
| `docs/labs/learning-companion/` | Simplified beginner guides (start here) |
| `docs/labs/exercises/` | Hands-on lab exercises |
| `docs/labs/lab-index.md` | Progress tracker for all 28 labs |
| `docs/summaries/` | Deep technical companions with math |
| `docs/glossary/master-glossary.md` | All key terms defined |
| `docs/concept_maps/` | How tutorials connect to each other |

**Recommended reading order:**
1. `USER MANUAL.md` — read this first
2. `docs/labs/learning-companion/tutorial-01-createprotocol-guide.md`
3. Continue tutorial-02, tutorial-03 ... up to tutorial-28
4. Do the matching lab exercise after each guide

---

## How Long Will This Take?

Each guide has its own estimated time at the top. Here is the full picture:

| Pace | Sessions | Total time |
|---|---|---|
| Light (1 hr/day) | ~25–35 sessions | 25–35 hours |
| Moderate (2–3 hrs/session) | ~10–18 sessions | 25–35 hours |
| Intensive (full day) | ~4–5 days | 25–35 hours |

**Per tutorial, estimated reading + hands-on time:**

| Tutorial | Topic | Time |
|---|---|---|
| 1 | Create a Protocol | 30–45 min |
| 2 | Import Anatomy | 30–45 min |
| 3 | Explore Anatomy | 45–60 min |
| 4 | Channel File | 60–90 min |
| 5 | Review Raw Data | 45–60 min |
| 6 | Multiple Windows | 30–45 min |
| 7 | Event Markers | 45–60 min |
| 8 | Stimulus Delays | 45–60 min |
| 9 | Pipeline Editor | 45–60 min |
| 10 | Artifact Filtering | 60–90 min |
| 11 | Bad Channels | 30–45 min |
| 12 | Artifact Detection | 45–60 min |
| 13 | Artifact SSP | 60–90 min |
| 14 | Bad Segments | 45–90 min |
| 15 | Epoching | 45–60 min |
| 16 | Averaging | 60–90 min |
| 17 | Explore Recordings | 45–60 min |
| 18 | Colormaps | 30–45 min |
| 19 | Channel Clusters | 45–60 min |
| 20 | Head Model | 60–90 min |
| 21 | Noise Covariance | 30–45 min |
| 22 | Source Estimation | 90–120 min |
| 23 | Scouts | 60–90 min |
| 24 | Time-Frequency | 90–120 min |
| 25 | Difference Maps | 60–90 min |
| 26 | Statistics | 90–120 min |
| 27 | Workflows | 90–120 min |
| 28 | Scripting | 90–120 min |
| **Total** | **All 28 tutorials** | **25–35 hours** |

> Tip: tutorials 1–9 are the foundation (setup and navigation). You can complete them in a weekend. Tutorials 22–28 are the advanced analysis modules — plan more time for those.

---

## Step 3: Set Up the Discord Chatbot (Optional)

The chatbot lets you ask questions in plain language and get smart answers
powered by a local AI. This requires installing 3 programs.

### Install these 3 programs

**1. Python** (the programming language the bot runs on)
- Go to: **python.org/downloads**
- Click **"Download Python"** (latest version)
- Run the installer
- **Important:** check the box **"Add Python to PATH"** before clicking Install

**2. Ollama** (the local AI engine — runs Mistral on your computer)
- Go to: **ollama.com**
- Click **Download** and run the installer
- After install, open a terminal and run:
  ```
  ollama pull mistral
  ```
  This downloads the AI model (~4 GB). Wait for it to finish.

**3. Discord** (if not already installed)
- Go to: **discord.com/download**
- Install and log in or create a free account
- Join or create a server where the bot will live

---

### Set Up the Bot

**Open a terminal:**
- Windows: press **Win + R**, type `cmd`, press Enter
- Mac: open **Terminal** from Applications

**Navigate to your extracted folder** (replace the path with yours):
```
cd C:\Users\YourName\Desktop\brainstorm-neuroimaging-kb
```

**Install the bot dependencies:**
```
pip install -r requirements.txt
```

**Build the knowledge database:**
```
python embed_chunks.py
```
This takes 1-2 minutes. You will see: `Done. ChromaDB collection has 188 vectors.`

**Configure your Discord token:**
- Create a Discord bot at: **discord.com/developers/applications**
- Copy the bot token
- Open the file `.env.example` in Notepad
- Save a copy as `.env`
- Replace `your-discord-bot-token-here` with your actual token

**Start the bot:**
- Double-click **`START BOT.bat`** (Windows)
- Or in the terminal run: `python bot.py`
- Keep the window open while using Discord

---

### Using the Bot in Discord

Type these commands in any channel where the bot is present:

| Command | Example |
|---|---|
| `!ask <your question>` | `!ask what is source estimation?` |
| `!tutorial <number>` | `!tutorial 22` |
| `!difficulty beginner` | `!difficulty intermediate` |
| `!help_bs` | shows all commands |

**The bot may take 10-20 seconds to answer** — it is thinking locally on your computer, no internet needed.

---

## Troubleshooting

| Problem | Solution |
|---|---|
| `.md` files open in a weird program | Right-click → Open with → Notepad or Word |
| `pip` not recognized | Reinstall Python and check "Add to PATH" |
| `ollama` not recognized | Close and reopen the terminal after installing Ollama |
| Bot does not respond in Discord | Make sure the bot window is still open; type `!ask` not `ask!` |
| Bot window closes immediately | Open a terminal, navigate to the folder, run `python bot.py` to see the error |

---

## System Requirements

| Component | Minimum |
|---|---|
| Operating System | Windows 10/11, macOS 12+, Ubuntu 20.04+ |
| RAM | 8 GB (16 GB recommended for faster bot responses) |
| Disk space | 6 GB (4 GB for Mistral AI model + 2 GB for study materials) |
| Internet | Only needed for initial download and Discord |

---

## Medical Disclaimer

All content in this repository is for **research and education only**.

- Nothing here constitutes medical advice
- Do not use any content for clinical decision-making
- Epilepsy diagnosis and surgical planning require qualified medical professionals
- All references to surgery outcomes or drug resistance are strictly research-context

---

*Brainstorm Neuroimaging Knowledge System*
*Source tutorials: neuroimage.usc.edu/brainstorm/Tutorials/AllIntroduction*
