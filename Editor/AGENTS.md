# AGENTS.md

This file provides guidance to Codex (Codex.ai/code) when working with code in this repository.

## Project Context

AI-powered video editing pipeline for short-form marketing content (Reels/Shorts/TikTok). Two editors exist:
- `test.py` — Asai Cookware editor (production, do not modify for Blostem work)
- `blostem_editor.py` — Blostem hackathon editor (ACTIVE WORK, being rewritten)

Full upstream pipeline: n8n "TikTok Marketing Insights" workflow → 11Labs TTS → HeyGen/Higgsfield avatar video → this editor auto-edits with B-rolls, captions, transitions.

## Blostem Editor Rewrite (IN PROGRESS)

### Problem
MoviePy v1 is too slow (60-90min render for 84s video) and produces dated output. Captions overlap, transitions are basic, constant shake looks bad.

### New Library Stack (researched 2026-04-27)

**pycaps** (captions) — https://github.com/francozanardi/pycaps
- CSS-styled animated subtitles for TikTok/Reels/Shorts
- `.word-being-narrated` CSS selector for word-by-word highlighting
- Built-in animations: fade, pop, slide, typewriter
- Renders via Playwright — looks identical to CapCut
- `pip install pycaps`

**FFmpeg xfade** (transitions + final assembly) — replaces MoviePy compositing
- 40+ built-in transitions: dissolve, radial, circleopen, pixelize, smoothleft, diagtl, hblur, wipeleft, slideright, circleclose, vertopen, fadeblack, fadewhite, etc.
- xfade-easing extension (https://github.com/scriptituk/xfade-easing) adds GLSL transitions
- Split screen via `filter_complex`, color grading via LUT/colorbalance, speed ramping via `setpts`, letterbox via `pad`
- Call from Python via subprocess or ffmpeg-python
- 10-50x faster than MoviePy (native C, not Python per-frame)

**movis** (optional compositing) — https://github.com/rezoo/movis
- Sub-pixel layer transforms with easing, Photoshop blending modes, keyframe animation
- Use only if FFmpeg filter_complex gets too complex for a specific effect

**Pillow** — storyboard generation only (keep as-is)

### Architecture

```
KEEP AS-IS (prep pipeline):
  Video → Whisper transcription (word-level) → GPT analysis → fal.ai B-roll gen (parallel)

REWRITE (editing engine):
  1. pycaps: burn animated captions onto main video
  2. FFmpeg: assemble final video
     - Captioned video as base
     - B-roll segments via xfade transitions (not clip-after-clip overlays)
     - Split screen via filter_complex
     - Color grading, speed ramping, letterbox via FFmpeg filters
  3. Pillow: storyboard (unchanged)
```

### 6 Editing Styles

| Style | Key Features |
|---|---|
| zoom_punch | Zoom pulses on keywords, bold yellow-highlight captions, punchy hard cuts |
| kinetic | Full-screen word-by-word text, text IS the visual, minimal B-roll |
| documentary | Lower thirds, gradient bars, smooth crossfade B-rolls, warm grade |
| viral | Heavy outline Impact font, red highlights, glitch/RGB transitions |
| cinematic | Letterbox bars, teal-orange color grade, elegant captions, long dissolves |
| fast_cuts | Rapid 1.2s B-roll cuts, speed ramping, split screen moments, purple accents |

### Current Cached Artifacts (blostem_output/1_1080p/)

- `transcript.json` — 224 words with word-level timestamps
- `analysis.json` — 11 beats with emotions, emphasis words, B-roll prompts
- `brolls/` — 11 generated clips ready to use
- `zoom_punch/` — rendered with old MoviePy engine (legacy)

## Key Files

| File | Purpose |
|---|---|
| `blostem_editor.py` | Blostem short-form editor — active rewrite target |
| `test.py` | Asai Cookware B-roll automation (production, separate) |
| `audio_to_broll.py` | Audio-only variant of test.py pipeline |
| `speed_up_mp3.py` | Utility: speed up MP3 files 1.33x via ffmpeg |
| `todo/` | Input HeyGen videos (19 files, 1080x1920, 25fps, ~84s each) |
| `blostem_output/` | Output dir with cached transcripts, analysis, B-rolls |
| `custom_b_rolls/` | Pre-made B-roll clips (Asai Cookware / test.py only) |

## APIs Used

- **OpenAI** (Whisper for transcription, GPT for editorial analysis)
- **fal.ai** (flux/schnell for image gen, kling-video for image-to-video B-rolls)
- **FFmpeg** (must be in PATH)

## User Preferences

- Resume-safe pipelines: cache everything, skip what's already done on re-run
- Parallel processing: B-roll generation uses ThreadPoolExecutor
- Modern visual quality: CapCut-level captions, smooth transitions, no janky effects
- Fast renders: FFmpeg over MoviePy whenever possible
- India-specific content framing (Hinglish, Indian financial context for Blostem)
