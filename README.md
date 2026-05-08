# Blostem — AI-Powered Marketing Automation Pipeline

> **Hackathon project.** End-to-end content engine: market research → voiceover script → TTS audio → animated pitch video, all wired together with n8n, ElevenLabs, HyperFrames, and an FFmpeg video editor.

---

## What Is Blostem?

Blostem is a **Banking Infrastructure SDK** targeting Indian B2B fintechs. Rather than building in-house payment rails (₹3–5 Cr, 9 months), teams embed Blostem's SDK and get deposit + payment infrastructure in days.

This repo is the **marketing automation stack** built at the hackathon. It converts raw market signals into production-ready pitch content and voiceover scripts — entirely automated.

---

## High-Level Architecture

```
Market Signal (web content, forums, competitor copy, transcripts)
        │
        ▼
┌──────────────────────────────────────────────────────┐
│  n8n Workflow: "Market Signal Intelligence"          │
│                                                      │
│  Apify Scraper ──► Extract transcript / body text    │
│         │                                            │
│         ▼                                            │
│  AI Agent (GPT-4.1-mini) ◄──── Think tool            │
│  └─► Pain points, quotes, triggers, outcomes         │
│                                                      │
│  AI Agent 2 (Claude Sonnet 4.5) ◄── Think tool       │
│  └─► Rewrites as a branded VO / pitch script         │
│                                                      │
│  Merge + Normalise ──► Google Sheets (MARKET SIGNALS │
└──────────────────────────────────────────────────────┘
        │
        │  Google Sheets Trigger (new row)
        ▼
┌──────────────────────────────────────────────────────┐
│  ElevenLabs TTS (voice: Monika Sogam)                │
│  Generates MP3 voiceover from the branded VO script  │
└──────────────────────────────────────────────────────┘
        │
        │  Gmail (MP3 attached) ──► manual handoff
        │       OR
        │  Direct path into HyperFrames / FFmpeg Editor
        ▼
┌──────────────────────────────────────────────────────┐
│  HyperFrames Pitch Video  (index.html)               │
│  10-scene animated HTML composition (44 s, 1920×1080)│
│  Scenes: Hook → Bleed → Pivot → Code → Products →    │
│          Network → Live → Trust → Economics → Close  │
└──────────────────────────────────────────────────────┘
        │
        ▼
┌──────────────────────────────────────────────────────┐
│  Blostem Editor  (Editor/)                           │
│  FFmpeg-first short-form vertical video editor       │
│  Input: avatar/talking-head video + narration.mp3    │
│  Output: 1080×1920 vertical video (pitch / demo cut) │
│  with animated captions, B-rolls, styled transitions │
└──────────────────────────────────────────────────────┘
```

---

## Repo Structure

```
Blostem/
├── index.html                  # HyperFrames root composition (pitch video entry point)
├── meta.json                   # Composition metadata
├── narration.mp3               # ElevenLabs-generated voiceover
├── narration.json              # Word-level narration timing data
│
├── compositions/               # 10 HyperFrames scene HTML files
│   ├── b1-hook.html            # "What it costs to build a bank" — animated counter tiles
│   ├── b2-bleed.html           # Bleed-the-pain scene
│   ├── b3-pivot.html           # Pivot / solution intro
│   ├── b4-code.html            # SDK code reveal
│   ├── b5-products.html        # Product showcase
│   ├── b6-network.html         # Network / partner slide
│   ├── b7-live.html            # Live demo moment
│   ├── b8-trust.html           # Trust / compliance
│   ├── b9-economics.html       # Unit economics
│   └── b10-close.html          # CTA / close
│
├── assets/                     # Static assets (fonts, images, etc.)
│
├── Editor/                     # Python video editor pipeline
│   ├── blostem_editor.py       # v1 — Whisper + GPT + fal.ai B-roll gen + legacy MoviePy render
│   ├── blostem_editor_v2.py    # v2 — FFmpeg-first overlay renderer (primary)
│   ├── blostem_editor_v2 copy.py  # v2 variant — ALL-CAPS captions
│   ├── blostem_editor_movis_fancy.py  # Experimental Movis renderer
│   ├── requirements.txt
│   ├── blostem_output/         # Cached artifacts: transcript.json, analysis.json, brolls/
│   └── todo/                   # Input HeyGen avatar videos (gitignored)
│
└── .agents/                    # Agent skill files (HyperFrames, GSAP, etc.)
```

---

## 1 · n8n Workflow — Market Signal Intelligence

**Workflow ID:** `CQl3CVLnFQAljxzu`

This is the intelligence layer of the pipeline. It ingests raw market signals — competitor copy, industry forums, conference talk transcripts, analyst content — extracts structured B2B insight, and writes a production-ready VO or pitch script that positions Blostem as the solution.

### Trigger Options

| Trigger | How to use |
|---|---|
| **n8n Form** | Fill in keyword / topic, number of sources, product description → runs end-to-end |
| **Webhook (POST)** | `POST /webhook/733fb9ce-6946-4457-953e-32638354c0fb` with same fields |
| **Google Sheets Trigger** | Fires the TTS branch automatically when a new insight row is added |

### Node-by-Node Flow

```
[On form submission / Webhook]
        │
        ▼
[Edit Fields]  — normalise input field names
        │
        ▼
[Scrape Signal Source (Apify)]  — configurable actor per source type
  • searchQueries: [keyword / topic]
  • resultsPerPage: N
  • shouldDownloadSubtitles: true  (for video sources)
        │
        ▼
[Get Subtitles / Body Text]  — filter ASR English subtitle links or page body
        │
        ▼
[Get Transcript]  — HTTP download of .vtt or plain text
        │
        ▼
[Code]  — strip WEBVTT headers, join into plain transcript text
        │
        ├──────────────────────────────────────┐
        ▼                                      ▼
[AI Agent — GPT-4.1-mini]           [AI Agent1 — Claude Sonnet 4.5]
  + Think tool                         + Think tool
  Extracts:                            Rewrites signal as branded pitch copy:
  • Pain points                        • Frames Blostem as the solution
  • Desired outcomes                   • Professional B2B tone
  • Triggers / motivating events       • Suitable for VO, deck, or one-pager
  • Direct quotes / data points        • Output only — ready for TTS
        │                                      │
        ▼                                      │
[Code1]  — parse structured fields             │
        │                                      │
        └──────────────┬───────────────────────┘
                       ▼
                   [Merge]
                       │
                       ▼
                   [Code2]  — zip insight rows with VO scripts
                       │
                       ▼
        [Append or update row in sheet]
        Google Sheet: MARKET SIGNALS
        Columns: painPoints | desiredOutcomes | triggers | quotes | newScript

──────────── Second Branch (TTS) ────────────

[Google Sheets Trigger]  — polls for new rows
        │
        ▼
[ElevenLabs TTS]  — voice: Monika Sogam
  Input: newScript column
  Output: MP3 binary
        │
        ▼
[Gmail]  — sends MP3 to pratyakshsirsa@gmail.com
  Subject: "Heres the generated VO"
```

### Configuring for Blostem B2B

The workflow is source-agnostic — point it at any signal (industry articles, conference transcripts, competitor landing pages, analyst reports). Recommended setup for Blostem:

1. **Keywords / topics:** `"fintech infrastructure"`, `"payment rails India"`, `"RBI compliance"`, `"banking as a service"`, `"embedded finance"`, `"neo bank stack"`
2. **Your Product Description field:** `"Blostem — Banking Infrastructure SDK. Indian fintechs embed our SDK to get payment + deposit rails in days, not months. No in-house bank license, no ₹3–5 Cr build cost."`
3. **Voice (ElevenLabs):** Use a professional male or female founder voice suitable for investor / CTO audience (swap voice ID in the TTS node).
4. **VO / pitch script output (AI Agent1):** The system prompt produces audio-ready copy only — drop it into ElevenLabs, paste it into a deck, or feed it directly into HyperFrames `narration.mp3`.

### APIs / Credentials Required

| Service | Purpose |
|---|---|
| Apify | Web / content scraping (token in node parameters) |
| OpenAI (GPT-4.1-mini) | Insight extraction |
| Anthropic (Claude Sonnet 4.5) | VO script rewriting |
| Google Sheets | Insight storage + TTS trigger |
| ElevenLabs | Text-to-speech (voice ID: `2zRM7PkgwBPiau2jvVXc`) |
| Gmail | VO delivery |

---

## 2 · HyperFrames Pitch Video

A **44-second animated pitch video** built in pure HTML/JS using the HyperFrames composition framework and GSAP.

### Composition: `blostem-reel-v2`  
Resolution: **1920 × 1080** · Duration: **44 s**

### Scene Breakdown

| Scene | File | Start | Duration | Content |
|---|---|---|---|---|
| Hook | `b1-hook.html` | 0s | 9.6s | Animated cost counter (₹0 → ₹3–5 Cr), time counter (0 → 9 months), India node map, compliance badges |
| Bleed | `b2-bleed.html` | 9.6s | 4.2s | Pain amplification |
| Pivot | `b3-pivot.html` | 12.76s | 5.7s | Blostem solution reveal |
| Code | `b4-code.html` | 19.5s | 2.6s | SDK code snippet reveal |
| Products | `b5-products.html` | 22.1s | 3.59s | Product feature tiles |
| Network | `b6-network.html` | 25.69s | 4.61s | Partner/network graph |
| Live | `b7-live.html` | 30.3s | 3.3s | Live demo / metrics |
| Trust | `b8-trust.html` | 33.6s | 3.9s | RBI compliance, trust signals |
| Economics | `b9-economics.html` | 37.5s | 4.1s | Unit economics / ROI |
| Close | `b10-close.html` | 41.6s | 2.4s | CTA |

### Design System

- **Background:** `#0A0820` (deep indigo)
- **Primary accent:** `#00D4FF` (cyan) — SDK / infrastructure
- **Alert accent:** `#EF4444` (red) — pain / cost
- **Typography:**
  - `Outfit` — UI labels and body
  - `Instrument Serif` — hero headlines
  - `JetBrains Mono` — metrics, data, tags
- **Effects:** Hex mesh canvas, glassmorphism tiles, GSAP odometer counters, city pulse nodes on India SVG map

### Previewing / Rendering

```bash
# Install HyperFrames CLI globally
npm install -g hyperframes

# Preview in studio
hyperframes preview

# Render to MP4
hyperframes render index.html --output renders/blostem-pitch-v2.mp4
```

---

## 3 · Blostem Editor (Python)

FFmpeg-first vertical video editor for pitch demos, investor decks, and short-form content.

**Input:** HeyGen/Higgsfield avatar video + ElevenLabs `narration.mp3`  
**Output:** 1080 × 1920 MP4 with animated captions, AI-generated B-rolls, and styled transitions

### Pipeline Stages

```
Input video
    │
    ├── Whisper (word-level transcript)
    ├── GPT editorial analysis (beats, emotions, B-roll prompts)
    └── fal.ai B-roll generation (parallel, image-to-video via kling-video)
            │
            ▼
    FFmpeg filter_complex assembly
    ├── Color grade per style
    ├── B-roll overlays with xfade transitions
    ├── Split-screen moments (every N beats)
    └── Letterbox (cinematic style)
            │
            ▼
    ASS caption burn (pycaps or ffmpeg subtitles filter)
            │
            ▼
    Output MP4
```

### Editing Styles

| Style | Caption Font | Transition Palette | Color Grade | Split Screen |
|---|---|---|---|---|
| `zoom_punch` | Arial Black 78px / yellow highlight | pixel, flash, rgb, diagonal | +8% contrast | every 5 beats |
| `kinetic` | Arial Black 112px ALL CAPS | flash, rgb, slide | +10% contrast | every 6 beats |
| `documentary` | Segoe UI Semibold 62px | dissolve, blur fade | neutral | every 4 beats |
| `viral` | Impact 88px ALL CAPS / red highlight | rgb shift, pixel, chroma | +12% contrast | every 3 beats |
| `cinematic` | Georgia 66px | fade black, blur fade, diagonal | strong contrast curve + letterbox | every 7 beats |
| `fast_cuts` | Arial Black 82px ALL CAPS / purple | flash, rgb, wipe, pixel slide | +15% contrast | every 2 beats |

### Setup

```bash
pip install -r Editor/requirements.txt
# Also requires ffmpeg + ffprobe in PATH
```

Environment variables for full regeneration (transcript + B-rolls):

```bash
OPENAI_API_KEY=sk-...       # Whisper transcription + GPT analysis
FAL_KEY=...                 # fal.ai B-roll image-to-video generation
USE_PYCAPS=1                # (optional) use pycaps for CapCut-quality captions
```

### Usage

```bash
# Run with a HeyGen output video, project cache, and a style
python Editor/blostem_editor_v2.py \
  --video Editor/todo/1_1080p.mp4 \
  --project-dir Editor/blostem_output/1_1080p \
  --style zoom_punch

# ALL-CAPS caption variant
python "Editor/blostem_editor_v2 copy.py" \
  --video Editor/todo/1_1080p.mp4 \
  --project-dir Editor/blostem_output/1_1080p \
  --style viral
```

### Cached Artifacts

Pre-computed outputs stored in `Editor/blostem_output/1_1080p/`:

| File | Description |
|---|---|
| `transcript.json` | 224 words with word-level timestamps from Whisper |
| `analysis.json` | 11 editorial beats with emotions, emphasis words, B-roll prompts |
| `brolls/` | 11 AI-generated B-roll clips (fal.ai kling-video) |

---

## Full End-to-End Flow (Connecting Everything)

```
1. Run n8n "Market Signal Intelligence" (form or webhook)
        ↓
2. Google Sheets gets: pain points, desired outcomes, triggers, quotes, newScript
        ↓
3. Google Sheets Trigger fires ElevenLabs TTS on `newScript` column
        ↓
4. MP3 voiceover delivered via Gmail (or piped directly)
        ↓
5a. [Pitch Video Path]
    Replace narration.mp3 in the HyperFrames root
    → hyperframes render → branded pitch video

5b. [Demo / Social Content Path]
    Feed MP3 into HeyGen → avatar talking-head video
    → blostem_editor_v2.py → styled vertical video with B-rolls + captions
```

---

## Tech Stack

| Layer | Technology |
|---|---|
| Automation / Orchestration | n8n (self-hosted / cloud) |
| Market Signal Scraping | Apify — configurable actor per source |
| LLM (insight extraction) | OpenAI GPT-4.1-mini |
| LLM (VO scriptwriting) | Anthropic Claude Sonnet 4.5 |
| Text-to-Speech | ElevenLabs (voice: Monika Sogam) |
| Data Store | Google Sheets |
| Pitch Video (HTML) | HyperFrames + GSAP 3.14 |
| Avatar Video | HeyGen / Higgsfield |
| Video Editing (Python) | FFmpeg (`filter_complex`, `xfade`, `subtitles`) |
| Transcription | OpenAI Whisper |
| B-roll Generation | fal.ai (`flux/schnell` + `kling-video`) |
| Caption Rendering | pycaps (optional) / FFmpeg ASS subtitles |

---

## Environment Variables

```bash
# Required for video editor full run
OPENAI_API_KEY=sk-...
FAL_KEY=...

# Optional
USE_PYCAPS=1   # Enable pycaps caption renderer (CapCut-quality)
```

Secrets for n8n nodes (set inside n8n credentials UI):
- `Apify API Token`
- `OpenAI API Key`
- `Anthropic API Key`
- `Google OAuth2` (Sheets + Gmail)
- `ElevenLabs API Key`

---

## What's Gitignored

- `Editor/todo/*.mp4` — input HeyGen videos (large)
- `Editor/blostem_output/*/*/*.mp4` — rendered outputs
- `Editor/blostem_output/*/*/_*_work/` — FFmpeg work dirs
- `Editor/*copy*.py` — copy variants
- `.env`, `.claude`, `.agents`

---

## Roadmap / Next Steps

- [ ] Wire n8n webhook directly to HyperFrames render pipeline (skip Gmail handoff)
- [ ] B2B keyword set and product description tuned for Blostem fintech positioning
- [ ] Auto-swap `narration.mp3` in HyperFrames composition on TTS completion
- [ ] Add Delhivery/RBI compliance stats as live data into HyperFrames scenes
- [ ] Publish rendered pitch video to LinkedIn and investor portals via n8n

---

## License

MIT — Hackathon project by Pratyaksh Saluja.
