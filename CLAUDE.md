# Brainstorm Neuroimaging Expert Agent Workspace

## Mission

This workspace is a "community of expert agents" for achieving deep, practical mastery of the
Brainstorm neuroimaging software and the underlying science of EEG, SEEG, MRI, CT, and
diffusion MRI data analysis — with a particular focus on epilepsy brain connectivity research.

Long-term objectives:
- Functional and structural connectivity analysis
- Epileptogenic network characterization
- Surgery outcome prediction (research context only)
- Drug-resistant epilepsy classification (research context only)
- Multimodal brain network analysis

## Medical Safety Disclaimer

**CRITICAL: This workspace is for RESEARCH and EDUCATION only.**
- No output from this system constitutes medical advice.
- No outcome predictions should be used for clinical decision-making.
- All claims about surgery outcomes or drug resistance must be hedged with research-quality language.
- Every agent must include this disclaimer in outputs that touch patient-level concepts.
- Cite sources. When uncertain, say so explicitly using `[UNCERTAIN: reason]`.

## Tutorial Scope

Primary source — Brainstorm AllIntroduction series (28 tutorials):
https://neuroimage.usc.edu/brainstorm/Tutorials/AllIntroduction

| # | Slug | URL |
|---|---|---|
| 1 | createprotocol | https://neuroimage.usc.edu/brainstorm/Tutorials/CreateProtocol |
| 2 | importanatomy | https://neuroimage.usc.edu/brainstorm/Tutorials/ImportAnatomy |
| 3 | exploreanatomy | https://neuroimage.usc.edu/brainstorm/Tutorials/ExploreAnatomy |
| 4 | channelfile | https://neuroimage.usc.edu/brainstorm/Tutorials/ChannelFile |
| 5 | reviewraw | https://neuroimage.usc.edu/brainstorm/Tutorials/ReviewRaw |
| 6 | multiplewindows | https://neuroimage.usc.edu/brainstorm/Tutorials/MultipleWindows |
| 7 | eventmarkers | https://neuroimage.usc.edu/brainstorm/Tutorials/EventMarkers |
| 8 | stimdelays | https://neuroimage.usc.edu/brainstorm/Tutorials/StimDelays |
| 9 | pipelineeditor | https://neuroimage.usc.edu/brainstorm/Tutorials/PipelineEditor |
| 10 | artifactsfilter | https://neuroimage.usc.edu/brainstorm/Tutorials/ArtifactsFilter |
| 11 | badchannels | https://neuroimage.usc.edu/brainstorm/Tutorials/BadChannels |
| 12 | artifactsdetect | https://neuroimage.usc.edu/brainstorm/Tutorials/ArtifactsDetect |
| 13 | artifactsssp | https://neuroimage.usc.edu/brainstorm/Tutorials/ArtifactsSsp |
| 14 | badsegments | https://neuroimage.usc.edu/brainstorm/Tutorials/BadSegments |
| 15 | epoching | https://neuroimage.usc.edu/brainstorm/Tutorials/Epoching |
| 16 | averaging | https://neuroimage.usc.edu/brainstorm/Tutorials/Averaging |
| 17 | explorerecordings | https://neuroimage.usc.edu/brainstorm/Tutorials/ExploreRecordings |
| 18 | colormaps | https://neuroimage.usc.edu/brainstorm/Tutorials/Colormaps |
| 19 | channelclusters | https://neuroimage.usc.edu/brainstorm/Tutorials/ChannelClusters |
| 20 | headmodel | https://neuroimage.usc.edu/brainstorm/Tutorials/HeadModel |
| 21 | noisecovariance | https://neuroimage.usc.edu/brainstorm/Tutorials/NoiseCovariance |
| 22 | sourceestimation | https://neuroimage.usc.edu/brainstorm/Tutorials/SourceEstimation |
| 23 | scouts | https://neuroimage.usc.edu/brainstorm/Tutorials/Scouts |
| 24 | timefrequency | https://neuroimage.usc.edu/brainstorm/Tutorials/TimeFrequency |
| 25 | difference | https://neuroimage.usc.edu/brainstorm/Tutorials/Difference |
| 26 | statistics | https://neuroimage.usc.edu/brainstorm/Tutorials/Statistics |
| 27 | workflows | https://neuroimage.usc.edu/brainstorm/Tutorials/Workflows |
| 28 | scripting | https://neuroimage.usc.edu/brainstorm/Tutorials/Scripting |

Secondary sources: every page linked from those 28 tutorials (fetched by `/project:crawl-links`).

## Agent Collaboration Model

```
tutorial-crawler ──► concept-extractor ──► eeg-seeg-expert ──┐
                                        ──► mri-dti-expert    ├──► tutorial-writer ──► lab-designer
                                        ──► connectivity-expert├──► companion-writer
                                        ──► epilepsy-clinician─┘
                                                               └──► knowledge-base-builder
                                                               └──► discord-bot-architect
                  quality-controller validates EVERY output at EVERY stage
```

## Data Flow

| Stage | Agent | Reads | Writes |
|---|---|---|---|
| 1 | tutorial-crawler | URL | docs/raw/ |
| 2 | concept-extractor | docs/raw/ | docs/processed/ |
| 3a | eeg-seeg-expert | docs/processed/ | docs/processed/*-eeg-enriched.md |
| 3b | mri-dti-expert | docs/processed/ | docs/processed/*-mri-enriched.md |
| 3c | connectivity-expert | docs/processed/ | docs/processed/*-connectivity-enriched.md |
| 3d | epilepsy-clinician | docs/processed/ | docs/processed/*-clinical-enriched.md |
| 4a | tutorial-writer | docs/processed/ (all) | docs/labs/learning-companion/ |
| 4b | companion-writer | docs/processed/ (all) | docs/summaries/ + docs/glossary/ |
| 5 | lab-designer | docs/labs/learning-companion/ | docs/labs/exercises/ |
| 6 | knowledge-base-builder | docs/processed/ + docs/summaries/ + docs/labs/ | docs/chatbot_knowledge/ |
| 7 | discord-bot-architect | docs/chatbot_knowledge/index.md | docs/discord_bot/ |
| QC | quality-controller | any output file | quality report (console) |

## Quality Standards

Every agent MUST:
- Cite sources (URL + tutorial number)
- Flag uncertainty: `[UNCERTAIN: reason]`
- Flag gaps: `[CONTENT GAP: description]`
- Include medical disclaimer in any clinical output
- Not hallucinate parameter values, menu paths, or file formats
- Be reviewed by quality-controller before output is final

## Commands Available

Run with `/project:command-name`:

| Command | Purpose |
|---|---|
| `ingest-tutorial` | Fetch all 28 tutorials → docs/raw/ + docs/processed/ |
| `crawl-links` | Deep-fetch all linked pages from a tutorial |
| `generate-learning-companion` | Create simplified beginner-friendly guides |
| `generate-technical-companion` | Create deep technical companion guide + glossary |
| `generate-lab-notebook` | Create practical lab exercises |
| `build-chatbot-kb` | Build Discord chatbot knowledge base chunks |
| `generate-flashcards` | Create Anki-compatible flashcard deck |
| `generate-quiz` | Create multi-level quizzes |
| `validate-understanding` | Socratic comprehension dialogue |

## Uncertainty Markers Used Throughout

| Marker | Meaning |
|---|---|
| `[UNCERTAIN: reason]` | Claim not fully verifiable from source |
| `[CONTENT GAP: description]` | Information that should exist but is missing |
| `[CITATION NEEDED: topic]` | Needs a published paper citation |
| `[EXPERT NOTE: ...]` | Added beyond tutorial source, clearly labeled |
| `[APPROX]` | Parameter value is an approximation |
| `[UNVERIFIED]` | Menu path not confirmed in docs/ |
| `[VERSION - VERIFY CURRENT RELEASE]` | Software version must be verified |
