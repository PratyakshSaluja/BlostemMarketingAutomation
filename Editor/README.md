# Blostem Video Editor

FFmpeg-first short-form video editor for the Blostem hackathon pipeline.

## Files

- `blostem_editor.py` - original Blostem pipeline with transcription, analysis, B-roll generation, and legacy MoviePy rendering.
- `blostem_editor_v2.py` - current FFmpeg-first renderer with modern captions, randomized transitions, and aspect-safe split screens.
- `blostem_editor_movis_fancy.py` - experimental Movis renderer for fancier transition tests.
- `blostem_output/1_1080p/analysis.json` - cached editorial beat analysis for the demo input.
- `blostem_output/1_1080p/transcript.json` - cached word-level transcript for the demo input.

## Local Setup

Install Python dependencies:

```bash
pip install -r requirements.txt
```

Install FFmpeg and make sure `ffmpeg` and `ffprobe` are available in `PATH`.

For full regeneration, set:

```bash
OPENAI_API_KEY=...
FAL_KEY=...
```

## Example

```bash
python blostem_editor_v2.py --video todo/1_1080p.mp4 --project-dir blostem_output/1_1080p --style zoom_punch
```

Large local videos and rendered outputs are intentionally ignored by Git.
