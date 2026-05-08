"""
Blostem Short-Form Video Editor
================================
Takes a HeyGen/Higgsfield talking-head video and transforms it into
a polished short-form video with 6 distinct editing styles.

Styles: zoom_punch | kinetic | documentary | viral | cinematic | fast_cuts

Pipeline: Video -> Transcribe -> Analyze -> Generate B-Rolls ->
          Render Captions -> Apply Style -> Storyboard -> Output
"""

import os
import json
import sys
import requests
import time
import math
import random
import gc
import shutil
import concurrent.futures
from dataclasses import dataclass, field, asdict
from typing import Optional
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from moviepy.editor import (
    VideoFileClip, ImageClip, CompositeVideoClip, ColorClip,
    concatenate_videoclips, AudioFileClip
)
from openai import OpenAI
import fal_client as fal

# ═══════════════════════════════════════════════════════════════════════════════
# CONFIG
# ═══════════════════════════════════════════════════════════════════════════════

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
FAL_KEY = os.getenv("FAL_KEY")

if not OPENAI_API_KEY or not FAL_KEY:
    print("Set OPENAI_API_KEY and FAL_KEY environment variables.")
    print("  export OPENAI_API_KEY=your_key_here")
    print("  export FAL_KEY=...")
    sys.exit(1)

os.environ["FAL_KEY"] = FAL_KEY
client = OpenAI(api_key=OPENAI_API_KEY)

CANVAS_W, CANVAS_H = 1080, 1920
FPS = 25

# ═══════════════════════════════════════════════════════════════════════════════
# FONTS
# ═══════════════════════════════════════════════════════════════════════════════

FONT_DIR = "C:/Windows/Fonts"

def _load_font(name, size):
    try:
        return ImageFont.truetype(os.path.join(FONT_DIR, name), size)
    except Exception:
        return ImageFont.load_default()

def get_fonts(style_name):
    """Return (caption_font, accent_font, small_font) tuple for a style."""
    families = {
        "zoom_punch":  ("arialbd.ttf",   "arialbd.ttf",   "arial.ttf"),
        "kinetic":     ("bahnschrift.ttf","bahnschrift.ttf","bahnschrift.ttf"),
        "documentary": ("arial.ttf",      "arialbd.ttf",   "arial.ttf"),
        "viral":       ("impact.ttf",     "impact.ttf",    "arialbd.ttf"),
        "cinematic":   ("arial.ttf",      "ariali.ttf",    "arial.ttf"),
        "fast_cuts":   ("arialbd.ttf",    "impact.ttf",    "arialbd.ttf"),
    }
    f = families.get(style_name, families["zoom_punch"])
    sizes = {
        "zoom_punch":  (64, 72, 32),
        "kinetic":     (88, 96, 36),
        "documentary": (48, 56, 28),
        "viral":       (76, 84, 34),
        "cinematic":   (44, 52, 26),
        "fast_cuts":   (60, 68, 30),
    }
    s = sizes.get(style_name, sizes["zoom_punch"])
    return (_load_font(f[0], s[0]), _load_font(f[1], s[1]), _load_font(f[2], s[2]))


# ═══════════════════════════════════════════════════════════════════════════════
# STYLE DEFINITIONS
# ═══════════════════════════════════════════════════════════════════════════════

@dataclass
class EditStyle:
    name: str
    caption_color: tuple          # RGB for normal text
    highlight_color: tuple        # RGB for current word
    caption_bg: bool              # draw dark box behind captions
    caption_y_pct: float          # vertical position as % of canvas height
    outline_width: int            # text outline thickness
    outline_color: tuple          # outline color
    broll_duration: float         # seconds per B-roll
    broll_transition: str         # "hard_cut" | "crossfade" | "glitch"
    zoom_intensity: float         # 1.0 = no zoom, 1.3 = 30% zoom
    shake_intensity: float        # pixels of random offset (0 = off)
    letterbox: bool
    color_grade: str              # "none" | "warm" | "cinematic" | "high_contrast" | "desaturated"
    speed_ramp: bool
    caption_style: str            # "highlight" | "fullscreen" | "lower_third" | "outline_heavy" | "elegant" | "stacked"

STYLES = {
    "zoom_punch": EditStyle(
        name="zoom_punch",
        caption_color=(255, 255, 255),
        highlight_color=(255, 220, 40),
        caption_bg=True,
        caption_y_pct=0.68,
        outline_width=2,
        outline_color=(0, 0, 0),
        broll_duration=2.5,
        broll_transition="hard_cut",
        zoom_intensity=1.25,
        shake_intensity=4,
        letterbox=False,
        color_grade="high_contrast",
        speed_ramp=False,
        caption_style="highlight",
    ),
    "kinetic": EditStyle(
        name="kinetic",
        caption_color=(255, 255, 255),
        highlight_color=(0, 230, 180),
        caption_bg=False,
        caption_y_pct=0.45,
        outline_width=3,
        outline_color=(0, 0, 0),
        broll_duration=2.0,
        broll_transition="hard_cut",
        zoom_intensity=1.05,
        shake_intensity=0,
        letterbox=False,
        color_grade="high_contrast",
        speed_ramp=False,
        caption_style="fullscreen",
    ),
    "documentary": EditStyle(
        name="documentary",
        caption_color=(240, 240, 240),
        highlight_color=(100, 180, 255),
        caption_bg=True,
        caption_y_pct=0.88,
        outline_width=0,
        outline_color=(0, 0, 0),
        broll_duration=4.0,
        broll_transition="crossfade",
        zoom_intensity=1.02,
        shake_intensity=0,
        letterbox=False,
        color_grade="warm",
        speed_ramp=False,
        caption_style="lower_third",
    ),
    "viral": EditStyle(
        name="viral",
        caption_color=(255, 255, 255),
        highlight_color=(255, 50, 50),
        caption_bg=False,
        caption_y_pct=0.50,
        outline_width=4,
        outline_color=(0, 0, 0),
        broll_duration=1.5,
        broll_transition="glitch",
        zoom_intensity=1.35,
        shake_intensity=8,
        letterbox=False,
        color_grade="none",
        speed_ramp=False,
        caption_style="outline_heavy",
    ),
    "cinematic": EditStyle(
        name="cinematic",
        caption_color=(220, 220, 220),
        highlight_color=(255, 200, 120),
        caption_bg=False,
        caption_y_pct=0.82,
        outline_width=1,
        outline_color=(30, 30, 30),
        broll_duration=5.0,
        broll_transition="crossfade",
        zoom_intensity=1.04,
        shake_intensity=0,
        letterbox=True,
        color_grade="cinematic",
        speed_ramp=False,
        caption_style="elegant",
    ),
    "fast_cuts": EditStyle(
        name="fast_cuts",
        caption_color=(255, 255, 255),
        highlight_color=(180, 0, 255),
        caption_bg=True,
        caption_y_pct=0.62,
        outline_width=2,
        outline_color=(0, 0, 0),
        broll_duration=1.2,
        broll_transition="glitch",
        zoom_intensity=1.15,
        shake_intensity=3,
        letterbox=False,
        color_grade="high_contrast",
        speed_ramp=True,
        caption_style="stacked",
    ),
}


# ═══════════════════════════════════════════════════════════════════════════════
# TRANSCRIPTION  (Whisper word-level)
# ═══════════════════════════════════════════════════════════════════════════════

@dataclass
class Word:
    text: str
    start: float
    end: float

def transcribe(video_path: str) -> list[Word]:
    """Extract word-level timestamps via Whisper."""
    print("[transcribe] Extracting audio...")
    audio_tmp = "_blostem_tmp_audio.mp3"
    clip = VideoFileClip(video_path)
    clip.audio.write_audiofile(audio_tmp, verbose=False, logger=None)
    clip.close()

    print("[transcribe] Sending to Whisper...")
    with open(audio_tmp, "rb") as f:
        resp = client.audio.transcriptions.create(
            model="whisper-1",
            file=f,
            response_format="verbose_json",
            timestamp_granularities=["word"],
        )
    os.remove(audio_tmp)

    words = []
    if hasattr(resp, "words") and resp.words:
        for w in resp.words:
            words.append(Word(text=w.word.strip(), start=w.start, end=w.end))
    print(f"[transcribe] Got {len(words)} words")
    return words


# ═══════════════════════════════════════════════════════════════════════════════
# SCRIPT ANALYSIS  (GPT)
# ═══════════════════════════════════════════════════════════════════════════════

@dataclass
class BeatInfo:
    id: int
    text: str
    start: float
    end: float
    emotion: str
    emphasis_words: list[str]
    on_screen_text: str
    broll_prompt: str
    broll_motion: str

@dataclass
class ScriptAnalysis:
    hook_end: float
    beats: list[BeatInfo]
    cta_start: float
    cta_text: str
    overall_mood: str
    data_points: list[dict]

def analyze_script(words: list[Word], video_duration: float) -> ScriptAnalysis:
    """Use GPT to break the transcript into editorial beats."""
    transcript_text = ""
    for w in words:
        transcript_text += f"[{w.start:.2f}s] {w.text} "

    prompt = f"""You are a professional short-form video editor analyzing a transcript for editing decisions.

Video duration: {video_duration:.1f}s

Transcript with word timestamps:
{transcript_text}

Analyze this and return JSON:
{{
  "hook_end": <float, timestamp where the opening hook ends, usually 2-4s>,
  "beats": [
    {{
      "id": <int>,
      "text": "<the spoken text for this beat>",
      "start": <float>,
      "end": <float>,
      "emotion": "<one of: excitement, concern, authority, curiosity, relief, urgency, humor>",
      "emphasis_words": ["<2-3 key words to visually emphasize>"],
      "on_screen_text": "<short punchy text to display on screen, max 8 words>",
      "broll_prompt": "<image generation prompt for a contextual B-roll visual, specific and vivid>",
      "broll_motion": "<camera motion: slow zoom in, gentle pan left, static, dramatic push in>"
    }}
  ],
  "cta_start": <float, where the call-to-action begins>,
  "cta_text": "<the CTA text to display>",
  "overall_mood": "<dominant mood of the video>",
  "data_points": [
    {{"label": "<stat label>", "value": "<stat value>", "timestamp": <float>}}
  ]
}}

Rules:
- Create 6-12 beats depending on video length (roughly one beat per 5-8 seconds)
- Every beat MUST have a broll_prompt — make it specific and visual
- broll_prompt must describe clean visual footage only; do NOT request text overlays, captions, labels, typography, logos, UI screenshots, or watermarks
- emphasis_words should be words that deserve a zoom punch or highlight
- on_screen_text should be punchy, not a full sentence
- data_points are optional, only if the speaker mentions numbers/stats
- Beats must cover the entire video duration with no gaps
- First beat starts at 0.0s"""

    print("[analyze] Sending transcript to GPT for editorial analysis...")
    resp = client.chat.completions.create(
        model="gpt-4.1-mini",
        messages=[
            {"role": "system", "content": "You are a video editing AI. Return valid JSON only."},
            {"role": "user", "content": prompt},
        ],
        response_format={"type": "json_object"},
    )

    data = json.loads(resp.choices[0].message.content)

    beats = []
    for b in data.get("beats", []):
        beats.append(BeatInfo(
            id=b["id"],
            text=b["text"],
            start=b["start"],
            end=b["end"],
            emotion=b.get("emotion", "neutral"),
            emphasis_words=b.get("emphasis_words", []),
            on_screen_text=b.get("on_screen_text", ""),
            broll_prompt=b.get("broll_prompt", ""),
            broll_motion=b.get("broll_motion", "slow zoom in"),
        ))

    analysis = ScriptAnalysis(
        hook_end=data.get("hook_end", 3.0),
        beats=beats,
        cta_start=data.get("cta_start", video_duration - 5),
        cta_text=data.get("cta_text", ""),
        overall_mood=data.get("overall_mood", "neutral"),
        data_points=data.get("data_points", []),
    )
    print(f"[analyze] {len(beats)} beats, mood={analysis.overall_mood}")
    return analysis


# ═══════════════════════════════════════════════════════════════════════════════
# CAPTION RENDERING  (Pillow)
# ═══════════════════════════════════════════════════════════════════════════════

@dataclass
class CaptionGroup:
    words: list[Word]
    start: float
    end: float

def group_words_into_captions(words: list[Word], max_words: int = 4) -> list[CaptionGroup]:
    """Chunk words into display groups of max_words."""
    groups = []
    i = 0
    while i < len(words):
        chunk = words[i : i + max_words]
        groups.append(CaptionGroup(
            words=chunk,
            start=chunk[0].start,
            end=chunk[-1].end,
        ))
        i += max_words
    return groups


def _draw_text_with_outline(draw, xy, text, font, fill, outline_color, outline_width):
    """Draw text with outline for readability."""
    x, y = xy
    if outline_width > 0:
        for dx in range(-outline_width, outline_width + 1):
            for dy in range(-outline_width, outline_width + 1):
                if dx == 0 and dy == 0:
                    continue
                draw.text((x + dx, y + dy), text, font=font, fill=outline_color)
    draw.text((x, y), text, font=font, fill=fill)


def render_caption_frame(
    group: CaptionGroup,
    highlight_index: int,
    style: EditStyle,
    fonts: tuple,
) -> Image.Image:
    """
    Render a single caption frame as RGBA.
    highlight_index = which word in the group is currently being spoken.
    """
    cap_font, accent_font, _ = fonts
    img = Image.new("RGBA", (CANVAS_W, CANVAS_H), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    words_text = [w.text for w in group.words]
    full_text = " ".join(words_text)

    # Measure full line width
    bbox = draw.textbbox((0, 0), full_text, font=cap_font)
    text_w = bbox[2] - bbox[0]
    text_h = bbox[3] - bbox[1]

    y_pos = int(CANVAS_H * style.caption_y_pct)
    x_start = (CANVAS_W - text_w) // 2

    # Draw background box if style uses one
    if style.caption_bg:
        pad_x, pad_y = 28, 16
        box_x0 = x_start - pad_x
        box_y0 = y_pos - pad_y
        box_x1 = x_start + text_w + pad_x
        box_y1 = y_pos + text_h + pad_y
        # Rounded rectangle
        draw.rounded_rectangle(
            [box_x0, box_y0, box_x1, box_y1],
            radius=16,
            fill=(0, 0, 0, 180),
        )

    # Draw each word, highlighting the current one
    x_cursor = x_start
    for i, word_text in enumerate(words_text):
        is_active = (i == highlight_index)
        color = style.highlight_color if is_active else style.caption_color
        font = accent_font if is_active else cap_font

        _draw_text_with_outline(
            draw, (x_cursor, y_pos), word_text, font,
            fill=color,
            outline_color=style.outline_color,
            outline_width=style.outline_width,
        )
        word_bbox = draw.textbbox((0, 0), word_text + " ", font=cap_font)
        x_cursor += word_bbox[2] - word_bbox[0]

    return img


def render_fullscreen_caption(
    group: CaptionGroup,
    highlight_index: int,
    style: EditStyle,
    fonts: tuple,
) -> Image.Image:
    """Kinetic style: large centered text, one or two words at a time."""
    _, accent_font, _ = fonts
    big_font = _load_font("bahnschrift.ttf", 110)
    img = Image.new("RGBA", (CANVAS_W, CANVAS_H), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # Show only the highlighted word (+ neighbors for context)
    words = [w.text for w in group.words]
    active = words[highlight_index] if highlight_index < len(words) else words[-1]

    bbox = draw.textbbox((0, 0), active, font=big_font)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    x = (CANVAS_W - tw) // 2
    y = int(CANVAS_H * 0.42)

    _draw_text_with_outline(
        draw, (x, y), active, big_font,
        fill=style.highlight_color,
        outline_color=(0, 0, 0),
        outline_width=4,
    )

    # Smaller context words above and below
    small_font = _load_font("bahnschrift.ttf", 44)
    context_before = " ".join(words[:highlight_index])
    context_after = " ".join(words[highlight_index + 1:])

    if context_before:
        bb = draw.textbbox((0, 0), context_before, font=small_font)
        cx = (CANVAS_W - (bb[2] - bb[0])) // 2
        _draw_text_with_outline(
            draw, (cx, y - 60), context_before, small_font,
            fill=(180, 180, 180, 200), outline_color=(0, 0, 0), outline_width=2,
        )
    if context_after:
        bb = draw.textbbox((0, 0), context_after, font=small_font)
        cx = (CANVAS_W - (bb[2] - bb[0])) // 2
        _draw_text_with_outline(
            draw, (cx, y + th + 20), context_after, small_font,
            fill=(180, 180, 180, 200), outline_color=(0, 0, 0), outline_width=2,
        )

    return img


def render_lower_third(
    group: CaptionGroup,
    highlight_index: int,
    style: EditStyle,
    fonts: tuple,
) -> Image.Image:
    """Documentary style: gradient bar at bottom with clean text."""
    cap_font, accent_font, _ = fonts
    img = Image.new("RGBA", (CANVAS_W, CANVAS_H), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # Gradient bar
    bar_h = 100
    bar_y = int(CANVAS_H * style.caption_y_pct) - 20
    for row in range(bar_h):
        alpha = int(200 * (row / bar_h))
        draw.line([(0, bar_y + row), (CANVAS_W, bar_y + row)], fill=(15, 15, 25, alpha))

    # Text on the bar
    words = [w.text for w in group.words]
    full = " ".join(words)
    bbox = draw.textbbox((0, 0), full, font=cap_font)
    tw = bbox[2] - bbox[0]
    x = (CANVAS_W - tw) // 2
    y = bar_y + 28

    x_cursor = x
    for i, word in enumerate(words):
        color = style.highlight_color if i == highlight_index else style.caption_color
        font = accent_font if i == highlight_index else cap_font
        _draw_text_with_outline(
            draw, (x_cursor, y), word, font,
            fill=color, outline_color=(0, 0, 0), outline_width=0,
        )
        wb = draw.textbbox((0, 0), word + " ", font=cap_font)
        x_cursor += wb[2] - wb[0]

    return img


def render_on_screen_text(text: str, style: EditStyle, fonts: tuple) -> Image.Image:
    """Render an on-screen text overlay (beat label / stat)."""
    _, accent_font, small_font = fonts
    img = Image.new("RGBA", (CANVAS_W, CANVAS_H), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    display_font = _load_font("arialbd.ttf", 52)
    bbox = draw.textbbox((0, 0), text, font=display_font)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]

    x = (CANVAS_W - tw) // 2
    y = int(CANVAS_H * 0.22)

    # Background pill
    pad_x, pad_y = 32, 14
    draw.rounded_rectangle(
        [x - pad_x, y - pad_y, x + tw + pad_x, y + th + pad_y],
        radius=24,
        fill=(0, 0, 0, 160),
    )
    draw.text((x, y), text, font=display_font, fill=style.highlight_color)
    return img


def render_data_card(label: str, value: str, style: EditStyle) -> Image.Image:
    """Render a floating data card (e.g. 'FD Returns: 9.1%')."""
    img = Image.new("RGBA", (CANVAS_W, CANVAS_H), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    label_font = _load_font("arial.ttf", 32)
    value_font = _load_font("arialbd.ttf", 72)

    vbox = draw.textbbox((0, 0), value, font=value_font)
    lbox = draw.textbbox((0, 0), label, font=label_font)
    card_w = max(vbox[2] - vbox[0], lbox[2] - lbox[0]) + 80
    card_h = 160

    cx = (CANVAS_W - card_w) // 2
    cy = int(CANVAS_H * 0.30)

    draw.rounded_rectangle(
        [cx, cy, cx + card_w, cy + card_h],
        radius=20,
        fill=(20, 20, 35, 210),
        outline=(*style.highlight_color, 200),
        width=2,
    )

    draw.text((cx + 40, cy + 18), label, font=label_font, fill=(180, 180, 180))
    draw.text((cx + 40, cy + 58), value, font=value_font, fill=style.highlight_color)
    return img


CAPTION_RENDERERS = {
    "highlight": render_caption_frame,
    "fullscreen": render_fullscreen_caption,
    "lower_third": render_lower_third,
    "outline_heavy": render_caption_frame,   # same layout, heavier outline via style
    "elegant": render_caption_frame,
    "stacked": render_caption_frame,
}

def build_caption_clips(words: list[Word], style: EditStyle, fonts: tuple) -> list:
    """
    Build MoviePy ImageClip list for word-by-word captions.
    ONE clip per caption group (not per word) — renders the mid-word highlight
    as a single image per group to keep layer count low.
    """
    groups = group_words_into_captions(words, max_words=4)
    renderer = CAPTION_RENDERERS.get(style.caption_style, render_caption_frame)
    clips = []

    tmp_dir = "_blostem_caption_frames"
    os.makedirs(tmp_dir, exist_ok=True)

    for g_idx, group in enumerate(groups):
        # Render one frame per group with the middle word highlighted
        mid = len(group.words) // 2
        img = renderer(group, mid, style, fonts)
        frame_path = os.path.join(tmp_dir, f"cap_{g_idx:05d}.png")
        img.save(frame_path)

        duration = group.end - group.start
        if duration <= 0:
            duration = 0.1

        ic = (
            ImageClip(frame_path, transparent=True)
            .set_duration(duration)
            .set_start(group.start)
        )
        clips.append(ic)

    print(f"[captions] Rendered {len(groups)} caption clips (1 per group)")
    return clips


# ═══════════════════════════════════════════════════════════════════════════════
# B-ROLL GENERATION  (fal.ai)
# ═══════════════════════════════════════════════════════════════════════════════

def generate_broll(prompt: str, motion: str, output_path: str, duration: str = "5") -> Optional[str]:
    """Generate a single B-roll clip via fal.ai."""
    try:
        print(f"[broll] Generating image: {prompt[:60]}...")
        img_result = fal.run(
            "fal-ai/flux/schnell",
            arguments={"prompt": prompt, "image_size": "portrait_16_9"},
        )
        image_url = img_result["images"][0]["url"]

        print(f"[broll] Image -> Video with motion: {motion[:40]}...")
        vid_result = fal.run(
            "fal-ai/kling-video/v2.1/standard/image-to-video",
            arguments={
                "image_url": image_url,
                "prompt": motion,
                "duration": duration,
                "aspect_ratio": "9:16",
            },
        )
        video_url = vid_result["video"]["url"]

        data = requests.get(video_url).content
        with open(output_path, "wb") as f:
            f.write(data)
        print(f"[broll] Saved: {output_path}")
        return output_path
    except Exception as e:
        print(f"[broll] Error: {e}")
        return None


def _generate_broll_worker(args):
    """Worker for parallel B-roll generation."""
    beat_id, prompt, motion, out_path = args
    if os.path.exists(out_path):
        print(f"[broll] Beat {beat_id} already exists, skipping")
        return beat_id, out_path
    path = generate_broll(prompt, motion, out_path)
    return beat_id, path


def generate_all_brolls(analysis: ScriptAnalysis, output_dir: str, max_workers: int = 4) -> dict[int, str]:
    """Generate B-rolls for each beat IN PARALLEL. Returns {beat_id: filepath}."""
    os.makedirs(output_dir, exist_ok=True)
    results = {}

    tasks = []
    for beat in analysis.beats:
        out_path = os.path.join(output_dir, f"broll_{beat.id:02d}.mp4")
        if os.path.exists(out_path):
            print(f"[broll] Beat {beat.id} already exists, skipping")
            results[beat.id] = out_path
        else:
            tasks.append((beat.id, beat.broll_prompt, beat.broll_motion, out_path))

    if not tasks:
        print(f"[broll] All {len(results)} B-rolls already cached")
        return results

    print(f"[broll] Generating {len(tasks)} B-rolls in parallel (workers={max_workers})...")
    with concurrent.futures.ThreadPoolExecutor(max_workers=max_workers) as pool:
        futures = {pool.submit(_generate_broll_worker, t): t[0] for t in tasks}
        for future in concurrent.futures.as_completed(futures):
            beat_id, path = future.result()
            if path:
                results[beat_id] = path
                print(f"[broll] Beat {beat_id} done ({len(results)}/{len(analysis.beats)})")
            else:
                print(f"[broll] Beat {beat_id} FAILED")

    print(f"[broll] {len(results)}/{len(analysis.beats)} B-rolls ready")
    return results


# ═══════════════════════════════════════════════════════════════════════════════
# STORYBOARD GENERATION  (Pillow)
# ═══════════════════════════════════════════════════════════════════════════════

def extract_frame(video_path: str, timestamp: float) -> Image.Image:
    """Extract a single frame from a video at the given timestamp."""
    clip = VideoFileClip(video_path)
    t = min(timestamp, clip.duration - 0.1)
    frame = clip.get_frame(t)
    clip.close()
    return Image.fromarray(frame)


def generate_storyboard(
    video_path: str,
    analysis: ScriptAnalysis,
    style: EditStyle,
    output_path: str,
):
    """
    Create a visual storyboard PNG: grid of video frames at each beat
    with annotations (beat text, on-screen text, emotion, B-roll note).
    """
    print("[storyboard] Generating...")
    beats = analysis.beats
    cols = 3
    rows = math.ceil(len(beats) / cols)

    thumb_w, thumb_h = 360, 640
    pad = 20
    anno_h = 160  # space below each thumbnail for text
    board_w = cols * (thumb_w + pad) + pad
    board_h = rows * (thumb_h + anno_h + pad) + pad + 80  # +80 for title

    board = Image.new("RGB", (board_w, board_h), (18, 18, 28))
    draw = ImageDraw.Draw(board)

    title_font = _load_font("arialbd.ttf", 32)
    beat_font = _load_font("arial.ttf", 18)
    label_font = _load_font("arialbd.ttf", 20)

    # Title bar
    draw.text((pad, pad), f"STORYBOARD  |  Style: {style.name}  |  {len(beats)} beats",
              font=title_font, fill=(255, 255, 255))

    clip = VideoFileClip(video_path)
    for i, beat in enumerate(beats):
        col = i % cols
        row = i // cols

        x = pad + col * (thumb_w + pad)
        y = 80 + row * (thumb_h + anno_h + pad)

        # Extract and paste thumbnail
        t = min((beat.start + beat.end) / 2, clip.duration - 0.1)
        frame = Image.fromarray(clip.get_frame(t))
        frame = frame.resize((thumb_w, thumb_h), Image.LANCZOS)
        board.paste(frame, (x, y))

        # Beat number badge
        draw.rounded_rectangle([x, y, x + 50, y + 30], radius=6, fill=(255, 70, 70))
        draw.text((x + 8, y + 4), f"B{beat.id}", font=label_font, fill=(255, 255, 255))

        # Timestamp
        draw.text((x + 56, y + 6), f"{beat.start:.1f}s - {beat.end:.1f}s",
                  font=beat_font, fill=(200, 200, 200))

        # Annotations below thumbnail
        ay = y + thumb_h + 6
        draw.text((x, ay), f"[{beat.emotion}]", font=label_font,
                  fill=style.highlight_color)
        ay += 24

        # On-screen text
        ost = beat.on_screen_text[:45]
        draw.text((x, ay), ost, font=beat_font, fill=(220, 220, 220))
        ay += 22

        # Emphasis words
        emp = ", ".join(beat.emphasis_words[:3])
        draw.text((x, ay), f"Emphasis: {emp}", font=beat_font, fill=(180, 180, 180))
        ay += 22

        # B-roll note
        broll_short = beat.broll_prompt[:40] + "..."
        draw.text((x, ay), f"B-roll: {broll_short}", font=beat_font, fill=(140, 140, 160))

    clip.close()
    board.save(output_path, quality=95)
    print(f"[storyboard] Saved: {output_path}")


# ═══════════════════════════════════════════════════════════════════════════════
# VIDEO EFFECTS  (MoviePy + numpy)
# ═══════════════════════════════════════════════════════════════════════════════

def effect_zoom_pulse(clip, center_time: float, intensity: float = 1.3, spread: float = 0.6):
    """Zoom in then back out around center_time."""
    def zoom_fn(t):
        dist = abs(t - center_time)
        if dist > spread:
            return 1.0
        progress = 1.0 - (dist / spread)
        ease = progress * progress * (3 - 2 * progress)  # smoothstep
        return 1.0 + (intensity - 1.0) * ease
    return clip.resize(zoom_fn)


def effect_shake(clip, intensity: float = 5, freq: float = 24):
    """Random positional shake."""
    rng = random.Random(42)
    offsets = [(rng.uniform(-intensity, intensity), rng.uniform(-intensity, intensity))
               for _ in range(int(clip.duration * freq) + 2)]

    def shake_pos(t):
        idx = int(t * freq) % len(offsets)
        return offsets[idx]
    return clip.set_position(shake_pos)


def effect_letterbox(clip, bar_pct: float = 0.12):
    """Add cinematic black bars."""
    bar_h = int(CANVAS_H * bar_pct)
    top_bar = ColorClip(size=(CANVAS_W, bar_h), color=(0, 0, 0)).set_duration(clip.duration)
    bot_bar = ColorClip(size=(CANVAS_W, bar_h), color=(0, 0, 0)).set_duration(clip.duration)
    bot_bar = bot_bar.set_position((0, CANVAS_H - bar_h))
    return CompositeVideoClip([clip, top_bar, bot_bar], size=(CANVAS_W, CANVAS_H))


def _grade_cinematic(frame):
    """Teal shadows, orange highlights."""
    f = frame.astype(np.float32)
    luma = 0.299 * f[:, :, 0] + 0.587 * f[:, :, 1] + 0.114 * f[:, :, 2]
    shadow_mask = np.clip(1.0 - luma / 128.0, 0, 1)[:, :, None]
    highlight_mask = np.clip((luma - 128.0) / 128.0, 0, 1)[:, :, None]
    # Teal into shadows
    f[:, :, 1] += shadow_mask[:, :, 0] * 12
    f[:, :, 2] += shadow_mask[:, :, 0] * 18
    # Orange into highlights
    f[:, :, 0] += highlight_mask[:, :, 0] * 15
    f[:, :, 1] += highlight_mask[:, :, 0] * 5
    f[:, :, 2] -= highlight_mask[:, :, 0] * 10
    return np.clip(f, 0, 255).astype(np.uint8)


def _grade_warm(frame):
    f = frame.astype(np.float32)
    f[:, :, 0] *= 1.06
    f[:, :, 2] *= 0.90
    return np.clip(f, 0, 255).astype(np.uint8)


def _grade_high_contrast(frame):
    f = frame.astype(np.float32)
    mean = f.mean()
    f = (f - mean) * 1.25 + mean + 5
    return np.clip(f, 0, 255).astype(np.uint8)


COLOR_GRADES = {
    "none": lambda f: f,
    "cinematic": _grade_cinematic,
    "warm": _grade_warm,
    "high_contrast": _grade_high_contrast,
}

def apply_color_grade(clip, grade_name: str):
    fn = COLOR_GRADES.get(grade_name, COLOR_GRADES["none"])
    if grade_name == "none":
        return clip
    return clip.fl_image(fn)


def effect_glitch_transition(clip, duration: float = 0.25):
    """Apply RGB-split glitch on the first `duration` seconds."""
    def glitch_frame(get_frame, t):
        frame = get_frame(t)
        if t > duration:
            return frame
        h, w = frame.shape[:2]
        if w < 20 or h < 20 or len(frame.shape) < 3:
            return frame
        progress = t / duration
        shift = max(1, int(20 * (1 - progress)))
        result = frame.copy()
        if shift < w:
            result[:, shift:, 0] = frame[:, :-shift, 0]
            result[:, :-shift, 2] = frame[:, shift:, 2]
        return result
    return clip.fl(glitch_frame)


def effect_crossfade_in(clip, duration: float = 0.5):
    return clip.crossfadein(duration)


# ═══════════════════════════════════════════════════════════════════════════════
# PROGRESS BAR OVERLAY  (modern Reels staple)
# ═══════════════════════════════════════════════════════════════════════════════

def build_progress_bar(video_duration: float, style: EditStyle) -> list:
    """Single animated progress bar clip (1 layer instead of 85+)."""
    bar_h = 6
    hr, hg, hb = style.highlight_color

    def make_frame(t):
        frame = np.zeros((bar_h, CANVAS_W, 3), dtype=np.uint8)
        # Track background (dark grey)
        frame[:, :] = (40, 40, 40)
        # Filled portion
        fill_w = max(1, int(CANVAS_W * (t / video_duration)))
        frame[:, :fill_w, 0] = hr
        frame[:, :fill_w, 1] = hg
        frame[:, :fill_w, 2] = hb
        return frame

    from moviepy.video.VideoClip import VideoClip
    bar_clip = (
        VideoClip(make_frame, duration=video_duration)
        .set_fps(FPS)
        .set_position((0, 50))
    )

    print(f"[progress_bar] Built as single clip")
    return [bar_clip]


# ═══════════════════════════════════════════════════════════════════════════════
# ON-SCREEN TEXT OVERLAYS (beat labels)
# ═══════════════════════════════════════════════════════════════════════════════

def build_on_screen_text_clips(analysis: ScriptAnalysis, style: EditStyle, fonts: tuple) -> list:
    """Render on-screen text overlays for each beat."""
    clips = []
    tmp_dir = "_blostem_ost_frames"
    os.makedirs(tmp_dir, exist_ok=True)

    for beat in analysis.beats:
        if not beat.on_screen_text:
            continue

        img = render_on_screen_text(beat.on_screen_text, style, fonts)
        path = os.path.join(tmp_dir, f"ost_{beat.id:02d}.png")
        img.save(path)

        duration = min(3.0, beat.end - beat.start)
        ic = (
            ImageClip(path, transparent=True)
            .set_duration(duration)
            .set_start(beat.start)
            .fadein(0.3)
            .fadeout(0.3)
        )
        clips.append(ic)

    print(f"[ost] Built {len(clips)} on-screen text overlays")
    return clips


def build_data_card_clips(analysis: ScriptAnalysis, style: EditStyle) -> list:
    """Render floating data cards for data_points."""
    clips = []
    tmp_dir = "_blostem_data_frames"
    os.makedirs(tmp_dir, exist_ok=True)

    for i, dp in enumerate(analysis.data_points):
        img = render_data_card(dp.get("label", ""), dp.get("value", ""), style)
        path = os.path.join(tmp_dir, f"data_{i:02d}.png")
        img.save(path)

        ic = (
            ImageClip(path, transparent=True)
            .set_duration(3.0)
            .set_start(dp.get("timestamp", 0))
            .fadein(0.4)
            .fadeout(0.4)
        )
        clips.append(ic)

    print(f"[data_cards] Built {len(clips)} data cards")
    return clips


# ═══════════════════════════════════════════════════════════════════════════════
# STYLE EDITORS
# ═══════════════════════════════════════════════════════════════════════════════

def _load_broll_clip(path: str, target_dur: float, style: EditStyle):
    """Load a B-roll clip, trim/loop, resize, apply entry transition."""
    bc = VideoFileClip(path)

    # Trim or loop
    if bc.duration > target_dur:
        bc = bc.subclip(0, target_dur)
    elif bc.duration < target_dur:
        loops = int(target_dur / bc.duration) + 1
        bc = concatenate_videoclips([bc] * loops).subclip(0, target_dur)

    # Resize to canvas
    scale = max(CANVAS_W / bc.w, CANVAS_H / bc.h)
    bc = bc.resize(scale)
    bc = bc.crop(
        x_center=bc.w / 2, y_center=bc.h / 2,
        width=CANVAS_W, height=CANVAS_H,
    )

    # Entry transition
    if style.broll_transition == "crossfade":
        bc = effect_crossfade_in(bc, 0.5)
    elif style.broll_transition == "glitch":
        bc = effect_glitch_transition(bc, 0.25)

    bc = bc.fadeout(0.3).without_audio()
    return bc


def edit_video(
    video_path: str,
    words: list[Word],
    analysis: ScriptAnalysis,
    broll_paths: dict[int, str],
    style: EditStyle,
    output_path: str,
):
    """
    Core editor: composes the final video for a given style.
    """
    print(f"\n[edit] Style: {style.name}")
    print(f"[edit] Loading main clip...")
    main_clip = VideoFileClip(video_path)
    fonts = get_fonts(style.name)
    layers = [main_clip]

    # ── Color grade ──
    if style.color_grade != "none":
        print(f"[edit] Applying color grade: {style.color_grade}")
        layers[0] = apply_color_grade(main_clip, style.color_grade)

    # ── Zoom pulses on emphasis words ──
    if style.zoom_intensity > 1.0:
        print(f"[edit] Adding zoom pulses (intensity={style.zoom_intensity})")
        emphasis_times = []
        for beat in analysis.beats:
            for ew in beat.emphasis_words:
                for w in words:
                    if w.text.lower().strip(".,!?") == ew.lower().strip(".,!?"):
                        emphasis_times.append((w.start + w.end) / 2)
                        break

        base = layers[0]
        for et in emphasis_times[:12]:  # cap at 12 zooms
            base = effect_zoom_pulse(base, et, style.zoom_intensity, spread=0.5)
        layers[0] = base

    # ── Shake ──
    if style.shake_intensity > 0:
        print(f"[edit] Adding shake (intensity={style.shake_intensity}px)")
        layers[0] = effect_shake(layers[0], style.shake_intensity)

    # ── B-roll overlays ──
    broll_count = 0
    for beat in analysis.beats:
        if beat.id not in broll_paths:
            continue
        bp = broll_paths[beat.id]
        if not os.path.exists(bp):
            continue

        # Place B-roll in the middle of the beat
        beat_mid = (beat.start + beat.end) / 2
        broll_start = max(0, beat_mid - style.broll_duration / 2)

        try:
            bc = _load_broll_clip(bp, style.broll_duration, style)
            bc = bc.set_start(broll_start)
            layers.append(bc)
            broll_count += 1
        except Exception as e:
            print(f"[edit] B-roll {beat.id} failed: {e}")
    print(f"[edit] Added {broll_count} B-roll overlays")

    # ── Captions ──
    print(f"[edit] Building captions ({style.caption_style})...")
    caption_clips = build_caption_clips(words, style, fonts)
    layers.extend(caption_clips)

    # ── On-screen text ──
    ost_clips = build_on_screen_text_clips(analysis, style, fonts)
    layers.extend(ost_clips)

    # ── Data cards ──
    data_clips = build_data_card_clips(analysis, style)
    layers.extend(data_clips)

    # ── Progress bar ──
    progress_clips = build_progress_bar(main_clip.duration, style)
    layers.extend(progress_clips)

    # ── Letterbox ──
    # (applied after compositing — handled below)

    # ── Composite ──
    print(f"[edit] Compositing {len(layers)} layers...")
    final = CompositeVideoClip(layers, size=(CANVAS_W, CANVAS_H))

    if style.letterbox:
        final = effect_letterbox(final)

    # ── Render ──
    print(f"[edit] Rendering {output_path}...")
    final.write_videofile(
        output_path,
        codec="libx264",
        audio_codec="aac",
        fps=FPS,
        preset="medium",
        verbose=False,
        logger=None,
        temp_audiofile="_blostem_tmp_audio.m4a",
        remove_temp=True,
    )

    # Cleanup
    for c in layers:
        try:
            c.close()
        except Exception:
            pass
    try:
        final.close()
    except Exception:
        pass
    del layers, final
    gc.collect()

    print(f"[edit] Done: {output_path}")


# ═══════════════════════════════════════════════════════════════════════════════
# CLEANUP TEMP DIRS
# ═══════════════════════════════════════════════════════════════════════════════

def cleanup_temp():
    for d in ["_blostem_caption_frames", "_blostem_progress_frames",
              "_blostem_ost_frames", "_blostem_data_frames"]:
        if os.path.exists(d):
            shutil.rmtree(d, ignore_errors=True)


# ═══════════════════════════════════════════════════════════════════════════════
# ORCHESTRATOR
# ═══════════════════════════════════════════════════════════════════════════════

def _load_or_create_analysis(path: str) -> ScriptAnalysis:
    with open(path, "r") as f:
        data = json.load(f)
    return ScriptAnalysis(
        hook_end=data["hook_end"],
        beats=[BeatInfo(**b) for b in data["beats"]],
        cta_start=data["cta_start"],
        cta_text=data["cta_text"],
        overall_mood=data["overall_mood"],
        data_points=data["data_points"],
    )


def prepare_video(video_path: str, output_dir: str = "blostem_output"):
    """
    Shared prep: transcribe, analyze, generate B-rolls ONCE per video.
    All styles reuse these artifacts.
    """
    video_name = Path(video_path).stem
    shared_dir = os.path.join(output_dir, video_name)
    os.makedirs(shared_dir, exist_ok=True)
    broll_dir = os.path.join(shared_dir, "brolls")
    os.makedirs(broll_dir, exist_ok=True)

    print(f"\n{'='*70}")
    print(f"  BLOSTEM PREP | {video_name}")
    print(f"{'='*70}\n")

    # ── 1. Transcribe (cached) ──
    transcript_path = os.path.join(shared_dir, "transcript.json")
    if os.path.exists(transcript_path):
        print("[prep] Loading cached transcript...")
        with open(transcript_path, "r") as f:
            words = [Word(**w) for w in json.load(f)]
    else:
        words = transcribe(video_path)
        with open(transcript_path, "w") as f:
            json.dump([asdict(w) for w in words], f, indent=2)

    # ── 2. Video duration ──
    tmp = VideoFileClip(video_path)
    duration = tmp.duration
    tmp.close()

    # ── 3. Analyze (cached) ──
    analysis_path = os.path.join(shared_dir, "analysis.json")
    if os.path.exists(analysis_path):
        print("[prep] Loading cached analysis...")
        analysis = _load_or_create_analysis(analysis_path)
    else:
        analysis = analyze_script(words, duration)
        with open(analysis_path, "w") as f:
            json.dump(asdict(analysis), f, indent=2)

    # ── 4. Generate B-rolls in PARALLEL (cached per-clip) ──
    broll_paths = generate_all_brolls(analysis, broll_dir)

    print(f"[prep] Ready: {len(words)} words, {len(analysis.beats)} beats, {len(broll_paths)} B-rolls")
    return words, analysis, broll_paths, shared_dir


def process_video(
    video_path: str,
    style_name: str,
    words: list[Word],
    analysis: ScriptAnalysis,
    broll_paths: dict[int, str],
    shared_dir: str,
):
    """
    Edit a single video with a specific style, reusing shared artifacts.
    Skips if output already exists (resume-safe).
    """
    if style_name not in STYLES:
        print(f"Unknown style '{style_name}'. Available: {list(STYLES.keys())}")
        return

    style = STYLES[style_name]
    video_name = Path(video_path).stem
    style_dir = os.path.join(shared_dir, style_name)
    os.makedirs(style_dir, exist_ok=True)

    output_video = os.path.join(style_dir, f"{video_name}_{style_name}.mp4")

    # ── Resume: skip if already rendered ──
    if os.path.exists(output_video):
        print(f"\n[skip] {style_name} already rendered: {output_video}")
        return style_dir

    print(f"\n{'='*70}")
    print(f"  BLOSTEM EDITOR | {video_name} | Style: {style_name}")
    print(f"{'='*70}\n")

    # ── Storyboard (per-style, cached) ──
    storyboard_path = os.path.join(style_dir, "storyboard.png")
    if not os.path.exists(storyboard_path):
        generate_storyboard(video_path, analysis, style, storyboard_path)
    else:
        print("[pipeline] Storyboard already exists, skipping")

    # ── Edit ──
    edit_video(video_path, words, analysis, broll_paths, style, output_video)

    # ── Cleanup temp frames ──
    cleanup_temp()

    print(f"\n{'='*70}")
    print(f"  OUTPUT: {style_dir}/")
    print(f"    - {video_name}_{style_name}.mp4")
    print(f"    - storyboard.png")
    print(f"{'='*70}\n")
    return style_dir


# ═══════════════════════════════════════════════════════════════════════════════
# MAIN
# ═══════════════════════════════════════════════════════════════════════════════

def main():
    import argparse
    parser = argparse.ArgumentParser(description="Blostem Short-Form Video Editor")
    parser.add_argument("video", nargs="?", help="Path to input video (or processes todo/ folder)")
    parser.add_argument(
        "--style", "-s",
        default="zoom_punch",
        choices=list(STYLES.keys()),
        help="Editing style",
    )
    parser.add_argument(
        "--all-styles", "-a",
        action="store_true",
        help="Render all 6 styles for each video",
    )
    parser.add_argument("--output", "-o", default="blostem_output", help="Output directory")
    args = parser.parse_args()

    # Determine input videos
    if args.video:
        videos = [args.video]
    else:
        todo = "todo"
        if not os.path.exists(todo):
            print("No video specified and no 'todo/' folder found.")
            return
        videos = [
            os.path.join(todo, f)
            for f in sorted(os.listdir(todo))
            if f.lower().endswith(".mp4")
        ]

    if not videos:
        print("No .mp4 files found.")
        return

    print(f"\nFound {len(videos)} video(s)")
    styles_to_run = list(STYLES.keys()) if args.all_styles else [args.style]

    for vid in videos:
        # Shared prep: transcribe + analyze + B-rolls ONCE per video
        words, analysis, broll_paths, shared_dir = prepare_video(vid, args.output)

        # Then render each style (skips already-done ones)
        for sty in styles_to_run:
            try:
                process_video(vid, sty, words, analysis, broll_paths, shared_dir)
            except Exception as e:
                print(f"\nERROR processing {vid} with style {sty}: {e}")
                import traceback
                traceback.print_exc()
                continue

    print("\nAll done.")


if __name__ == "__main__":
    main()
