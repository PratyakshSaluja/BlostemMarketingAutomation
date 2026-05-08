"""
Blostem Editor V2 (FFmpeg-first)
================================
New editing engine focused on:
- non-overlapping captions
- modern transitions
- split-screen moments
- faster FFmpeg-native rendering

This file intentionally does not replace blostem_editor.py yet.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import subprocess
from dataclasses import dataclass
from pathlib import Path
from typing import Any


CANVAS_W = 1080
CANVAS_H = 1920
FPS = 25


@dataclass
class Word:
    text: str
    start: float
    end: float


@dataclass
class Beat:
    id: int
    start: float
    end: float
    emotion: str
    emphasis_words: list[str]
    on_screen_text: str


@dataclass(frozen=True)
class CaptionLook:
    font_name: str
    font_size: int
    normal_color: tuple[int, int, int]
    active_color: tuple[int, int, int]
    outline_color: tuple[int, int, int]
    outline_width: int
    shadow: int
    alignment: int
    margin_v: int
    uppercase: bool = False


@dataclass(frozen=True)
class TransitionPreset:
    name: str
    motion: str
    effect: str = ""
    duration_multiplier: float = 1.0


@dataclass
class EditStyle:
    name: str
    caption_template: str
    transition: str
    transition_duration: float
    broll_duration: float
    broll_min_duration: float
    split_screen_every_n_beats: int
    letterbox: bool
    color_grade: str
    caption_words_per_group: int
    caption_max_chars_per_line: int


STYLES: dict[str, EditStyle] = {
    "zoom_punch": EditStyle("zoom_punch", "modern", "pixelize", 0.35, 5.0, 4.0, 5, False, "eq=contrast=1.08:brightness=0.01:saturation=1.10", 4, 20),
    "kinetic": EditStyle("kinetic", "hype", "hblur", 0.25, 1.3, 1.0, 6, False, "eq=contrast=1.10:saturation=1.14", 3, 14),
    "documentary": EditStyle("documentary", "clean", "dissolve", 0.50, 5.0, 4.0, 4, False, "eq=gamma=1.0:saturation=0.95:brightness=0.01", 6, 28),
    "viral": EditStyle("viral", "hype", "smoothleft", 0.30, 5.0, 4.0, 3, False, "eq=contrast=1.12:saturation=1.18", 3, 16),
    "cinematic": EditStyle("cinematic", "modern", "fadeblack", 0.70, 5.0, 4.0, 7, True, "curves=preset=strong_contrast", 5, 24),
    "fast_cuts": EditStyle("fast_cuts", "hype", "wipeleft", 0.22, 1.2, 1.0, 2, False, "eq=contrast=1.15:saturation=1.20", 3, 15),
}


CAPTION_LOOKS: dict[str, CaptionLook] = {
    "zoom_punch": CaptionLook("Arial Black", 78, (255, 255, 255), (255, 216, 35), (0, 0, 0), 5, 2, 2, 330),
    "kinetic": CaptionLook("Arial Black", 112, (235, 235, 235), (255, 255, 255), (0, 0, 0), 7, 2, 5, 0, True),
    "documentary": CaptionLook("Segoe UI Semibold", 62, (245, 245, 245), (255, 206, 93), (12, 14, 18), 3, 1, 2, 270),
    "viral": CaptionLook("Impact", 88, (255, 255, 255), (255, 46, 46), (0, 0, 0), 7, 1, 2, 300, True),
    "cinematic": CaptionLook("Georgia", 66, (236, 232, 220), (255, 190, 84), (5, 8, 10), 3, 2, 2, 320),
    "fast_cuts": CaptionLook("Arial Black", 82, (255, 255, 255), (196, 96, 255), (0, 0, 0), 5, 2, 2, 310, True),
}


TRANSITION_PRESETS: dict[str, TransitionPreset] = {
    "clean_fade": TransitionPreset("clean_fade", "fade", "", 1.0),
    "flash_fade": TransitionPreset("flash_fade", "fade", "flash", 0.85),
    "pixel_fade": TransitionPreset("pixel_fade", "fade", "pixelize", 1.05),
    "rgb_fade": TransitionPreset("rgb_fade", "fade", "rgbashift", 0.9),
    "blur_fade": TransitionPreset("blur_fade", "fade", "gblur", 1.08),
    "chroma_fade": TransitionPreset("chroma_fade", "fade", "chromashift", 0.9),
    "vignette_fade": TransitionPreset("vignette_fade", "fade", "vignette", 1.0),
    "dissolve": TransitionPreset("dissolve", "fade", "", 1.0),
    "slide_left": TransitionPreset("slide_left", "slide_left", "", 1.0),
    "slide_right": TransitionPreset("slide_right", "slide_right", "", 1.0),
    "slide_up": TransitionPreset("slide_up", "slide_up", "", 1.0),
    "slide_down": TransitionPreset("slide_down", "slide_down", "", 1.0),
    "diag_tl": TransitionPreset("diag_tl", "diag_tl", "", 1.0),
    "diag_tr": TransitionPreset("diag_tr", "diag_tr", "", 1.0),
    "pixel_slide": TransitionPreset("pixel_slide", "slide_left", "pixelize", 1.05),
    "blur_slide": TransitionPreset("blur_slide", "slide_up", "gblur", 1.08),
    "rgb_slide": TransitionPreset("rgb_slide", "slide_right", "rgbashift", 0.9),
    "chroma_diag": TransitionPreset("chroma_diag", "diag_tr", "chromashift", 0.9),
    "flash_up": TransitionPreset("flash_up", "slide_up", "flash", 0.85),
}


STYLE_TRANSITION_PALETTES: dict[str, list[str]] = {
    "zoom_punch": ["clean_fade", "flash_fade", "pixel_fade", "rgb_fade", "slide_left", "slide_right", "diag_tl", "chroma_diag", "blur_slide", "flash_up"],
    "kinetic": ["flash_fade", "rgb_fade", "slide_up", "slide_down", "pixel_slide", "chroma_diag", "flash_up"],
    "documentary": ["clean_fade", "blur_fade", "vignette_fade", "slide_left", "slide_right"],
    "viral": ["rgb_fade", "rgb_slide", "pixel_fade", "pixel_slide", "chroma_fade", "chroma_diag", "flash_up"],
    "cinematic": ["clean_fade", "blur_fade", "vignette_fade", "diag_tl", "slide_left", "slide_right"],
    "fast_cuts": ["flash_fade", "rgb_fade", "slide_left", "slide_right", "slide_up", "slide_down", "pixel_slide", "chroma_diag"],
}


def run(cmd: list[str]) -> None:
    print("[cmd]", " ".join(cmd))
    subprocess.run(cmd, check=True)


def load_words(transcript_json: Path) -> list[Word]:
    raw = json.loads(transcript_json.read_text(encoding="utf-8"))
    return [Word(text=w["text"], start=float(w["start"]), end=float(w["end"])) for w in raw]


def load_beats(analysis_json: Path) -> list[Beat]:
    raw = json.loads(analysis_json.read_text(encoding="utf-8"))
    beats = []
    for b in raw.get("beats", []):
        beats.append(
            Beat(
                id=int(b["id"]),
                start=float(b["start"]),
                end=float(b["end"]),
                emotion=b.get("emotion", "neutral"),
                emphasis_words=list(b.get("emphasis_words", [])),
                on_screen_text=b.get("on_screen_text", ""),
            )
        )
    return beats


def group_words_no_overlap(
    words: list[Word],
    max_words: int,
    max_chars_per_line: int,
    min_duration: float = 0.42,
    min_gap: float = 0.02,
) -> list[dict[str, Any]]:
    """
    Create caption groups guaranteed to never overlap in timeline.
    """
    groups: list[dict[str, Any]] = []
    i = 0
    last_end = 0.0
    while i < len(words):
        chunk = words[i : i + max_words]
        line = " ".join(w.text.strip() for w in chunk).strip()
        while len(line) > max_chars_per_line and len(chunk) > 1:
            chunk = chunk[:-1]
            line = " ".join(w.text.strip() for w in chunk).strip()

        start = max(chunk[0].start, last_end + min_gap)
        end = max(chunk[-1].end, start + min_duration)
        groups.append({"start": start, "end": end, "text": line, "words": chunk})
        last_end = end
        i += len(chunk)
    return groups


def write_srt(groups: list[dict[str, Any]], output_srt: Path) -> None:
    def fmt(ts: float) -> str:
        ms = int(round(ts * 1000))
        h = ms // 3600000
        ms %= 3600000
        m = ms // 60000
        ms %= 60000
        s = ms // 1000
        ms %= 1000
        return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"

    lines: list[str] = []
    for idx, g in enumerate(groups, start=1):
        lines.append(str(idx))
        lines.append(f"{fmt(g['start'])} --> {fmt(g['end'])}")
        lines.append(g["text"])
        lines.append("")
    output_srt.write_text("\n".join(lines), encoding="utf-8")


def _ass_style_color(rgb: tuple[int, int, int], alpha: int = 0) -> str:
    r, g, b = rgb
    return f"&H{alpha:02X}{b:02X}{g:02X}{r:02X}"


def _ass_inline_color(rgb: tuple[int, int, int]) -> str:
    r, g, b = rgb
    return f"&H{b:02X}{g:02X}{r:02X}&"


def _ass_time(ts: float) -> str:
    centiseconds = max(0, int(round(ts * 100)))
    seconds, cs = divmod(centiseconds, 100)
    minutes, sec = divmod(seconds, 60)
    hours, minute = divmod(minutes, 60)
    return f"{hours:d}:{minute:02d}:{sec:02d}.{cs:02d}"


def _ass_escape_text(text: str) -> str:
    return text.replace("{", "(").replace("}", ")").replace("\n", " ").strip()


def _caption_ass_text(
    words: list[Word],
    active_idx: int,
    look: CaptionLook,
    max_chars_per_line: int,
) -> str:
    normal = _ass_inline_color(look.normal_color)
    active = _ass_inline_color(look.active_color)
    pieces: list[str] = []
    line_len = 0

    for idx, word in enumerate(words):
        raw = _ass_escape_text(word.text)
        if not raw:
            continue
        if look.uppercase:
            raw = raw.upper()

        if line_len and line_len + 1 + len(raw) > max_chars_per_line:
            pieces.append(r"\N")
            line_len = 0
        elif pieces and pieces[-1] != r"\N":
            pieces.append(" ")
            line_len += 1

        if idx == active_idx:
            token = f"{{\\1c{active}\\fscx108\\fscy108}}{raw}{{\\rBlostemCaption\\1c{normal}}}"
        else:
            token = raw
        pieces.append(token)
        line_len += len(raw)

    return "".join(pieces)


def write_ass(groups: list[dict[str, Any]], output_ass: Path, style: EditStyle) -> None:
    look = CAPTION_LOOKS.get(style.name, CAPTION_LOOKS["zoom_punch"])
    normal = _ass_style_color(look.normal_color)
    active = _ass_style_color(look.active_color)
    outline = _ass_style_color(look.outline_color)
    back = _ass_style_color((0, 0, 0), 128)

    lines = [
        "[Script Info]",
        "ScriptType: v4.00+",
        f"PlayResX: {CANVAS_W}",
        f"PlayResY: {CANVAS_H}",
        "ScaledBorderAndShadow: yes",
        "YCbCr Matrix: TV.709",
        "",
        "[V4+ Styles]",
        "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding",
        (
            "Style: BlostemCaption,"
            f"{look.font_name},{look.font_size},{normal},{active},{outline},{back},"
            f"-1,0,0,0,100,100,0,0,1,{look.outline_width},{look.shadow},"
            f"{look.alignment},70,70,{look.margin_v},1"
        ),
        "",
        "[Events]",
        "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text",
    ]

    min_slice = 0.06
    for group in groups:
        group_words = list(group.get("words", []))
        if not group_words:
            text = _ass_escape_text(group["text"])
            lines.append(f"Dialogue: 0,{_ass_time(group['start'])},{_ass_time(group['end'])},BlostemCaption,,0,0,0,,{text}")
            continue

        group_start = float(group["start"])
        group_end = float(group["end"])
        first_word_start = max(group_start, float(group_words[0].start))
        if first_word_start - group_start >= min_slice:
            text = _caption_ass_text(group_words, 0, look, style.caption_max_chars_per_line)
            lines.append(f"Dialogue: 0,{_ass_time(group_start)},{_ass_time(first_word_start)},BlostemCaption,,0,0,0,,{text}")

        for idx, word in enumerate(group_words):
            start = max(group_start, float(word.start))
            if idx + 1 < len(group_words):
                end = min(group_end, max(float(group_words[idx + 1].start), float(word.end)))
            else:
                end = group_end
            if end - start < min_slice:
                end = min(group_end, start + min_slice)
            if end <= start:
                continue
            text = _caption_ass_text(group_words, idx, look, style.caption_max_chars_per_line)
            lines.append(f"Dialogue: 0,{_ass_time(start)},{_ass_time(end)},BlostemCaption,,0,0,0,,{text}")

    output_ass.write_text("\n".join(lines) + "\n", encoding="utf-8")


def burn_captions_with_pycaps(input_video: Path, output_video: Path, srt_path: Path, style: EditStyle) -> bool:
    """
    Attempts PyCaps first. Falls back to ffmpeg subtitles if unavailable.
    """
    # Keep deterministic fallback to ffmpeg subtitles unless explicitly enabled.
    if os.environ.get("USE_PYCAPS", "").lower() not in {"1", "true", "yes"}:
        return False

    # pycaps API is evolving; prefer CLI with graceful fallback.
    cmd = [
        "pycaps",
        "render",
        "--input",
        str(input_video),
        "--template",
        style.caption_template,
        "--transcript",
        str(srt_path),
        "--transcript-format",
        "srt",
        "--output",
        str(output_video),
    ]
    try:
        run(cmd)
        return output_video.exists()
    except Exception:
        return False


def burn_captions_ffmpeg(input_video: Path, output_video: Path, ass_path: Path) -> None:
    ass_escaped = str(ass_path).replace("\\", "/").replace(":", r"\:")
    vf = f"subtitles='{ass_escaped}'"
    run(
        [
            "ffmpeg",
            "-y",
            "-i",
            str(input_video),
            "-vf",
            vf,
            "-map",
            "0:v:0",
            "-map",
            "0:a?",
            "-c:v",
            "libx264",
            "-preset",
            "veryfast",
            "-crf",
            "19",
            "-c:a",
            "aac",
            "-movflags",
            "+faststart",
            str(output_video),
        ]
    )


def _stable_choice(options: list[str], *parts: object) -> str:
    digest = hashlib.sha256("|".join(str(p) for p in parts).encode("utf-8")).digest()
    idx = int.from_bytes(digest[:8], "big") % len(options)
    return options[idx]


def choose_transition_name(style: EditStyle, beat_id: int, transition_seed: str) -> str:
    palette = STYLE_TRANSITION_PALETTES.get(style.name, STYLE_TRANSITION_PALETTES["zoom_punch"])
    return _stable_choice(palette, transition_seed, style.name, beat_id)


def build_broll_plan(beats: list[Beat], broll_dir: Path, style: EditStyle, transition_seed: str) -> list[dict[str, Any]]:
    """
    B-roll on-screen time uses min(style.broll_duration, max(style.broll_min_duration, 0.82 * beat_len)).
    Without broll_min_duration, very short analysis beats were capping clips to ~1s.
    """
    plan: list[dict[str, Any]] = []
    for beat in beats:
        clip_path = broll_dir / f"broll_{beat.id:02d}.mp4"
        if not clip_path.exists():
            continue
        beat_len = max(0.8, beat.end - beat.start)
        natural = beat_len * 0.82
        target = min(style.broll_duration, max(style.broll_min_duration, natural))
        duration = max(0.5, min(target, style.broll_duration))
        start = max(0.0, beat.start + (beat_len - duration) * 0.5)
        transition = choose_transition_name(style, beat.id, transition_seed)
        plan.append({"id": beat.id, "start": start, "duration": duration, "path": clip_path, "transition": transition})

    if len(plan) < 2:
        return plan

    plan.sort(key=lambda p: p["start"])
    gap = 0.08
    for i in range(len(plan) - 1):
        cur, nxt = plan[i], plan[i + 1]
        max_end = nxt["start"] - gap
        end = cur["start"] + cur["duration"]
        if end > max_end and max_end > cur["start"] + 0.35:
            cur["duration"] = max(0.35, max_end - cur["start"])
    return plan


def _split_screen_enable_for_beat(beat_id: int, style: EditStyle) -> bool:
    return style.split_screen_every_n_beats > 0 and beat_id % style.split_screen_every_n_beats == 0


def _fit_portrait_filter(width: int = CANVAS_W, height: int = CANVAS_H) -> str:
    return f"scale={width}:{height}:force_original_aspect_ratio=increase,crop={width}:{height},setsar=1"


def _safe_transition_duration(style: EditStyle, duration: float, preset: TransitionPreset) -> float:
    requested = style.transition_duration * preset.duration_multiplier
    return max(0.08, min(requested, duration * 0.32))


def _transition_effect_filter(preset: TransitionPreset, start: float, end: float, td: float) -> str:
    if not preset.effect:
        return ""

    effect_enable = f"between(t,{start:.3f},{start + td:.3f})+between(t,{max(start, end - td):.3f},{end:.3f})"
    if preset.effect == "pixelize":
        return f"pixelize=w=28:h=28:enable='{effect_enable}',"
    if preset.effect == "gblur":
        return f"gblur=sigma=7:steps=1:enable='{effect_enable}',"
    if preset.effect == "rgbashift":
        return f"rgbashift=rh=18:gh=-10:bh=8:edge=wrap:enable='{effect_enable}',"
    if preset.effect == "chromashift":
        return f"chromashift=cbh=18:crh=-18:edge=wrap:enable='{effect_enable}',"
    if preset.effect == "flash":
        return f"eq=brightness=0.16:saturation=1.25:enable='{effect_enable}',"
    if preset.effect == "vignette":
        return f"vignette=angle=PI/4:eval=frame:enable='{effect_enable}',"
    return ""


def _append_fit_contain(
    parts: list[str],
    input_label: str,
    output_label: str,
    width: int,
    height: int,
    blur_sigma: int = 26,
) -> None:
    bg_src = f"{output_label}bgsrc"
    fg_src = f"{output_label}fgsrc"
    bg = f"{output_label}bg"
    fg = f"{output_label}fg"
    parts.append(f"[{input_label}]split=2[{bg_src}][{fg_src}]")
    parts.append(
        f"[{bg_src}]scale={width}:{height}:force_original_aspect_ratio=increase,"
        f"crop={width}:{height},gblur=sigma={blur_sigma}:steps=1,"
        f"eq=brightness=-0.08:saturation=0.85,setsar=1[{bg}]"
    )
    parts.append(f"[{fg_src}]scale={width}:{height}:force_original_aspect_ratio=decrease,setsar=1[{fg}]")
    parts.append(f"[{bg}][{fg}]overlay=x=(W-w)/2:y=(H-h)/2:eval=init,setsar=1[{output_label}]")


def _broll_video_chain(
    v_in: str,
    label: str,
    style: EditStyle,
    preset: TransitionPreset,
    start: float,
    end: float,
    duration: float,
    split_screen: bool,
) -> str:
    td = _safe_transition_duration(style, duration, preset)
    out_start = max(start, end - td)
    width = CANVAS_W // 2 if split_screen else CANVAS_W
    fit = _fit_portrait_filter(width, CANVAS_H)
    effect_filter = _transition_effect_filter(preset, start, end, td)

    return (
        f"[{v_in}]fps={FPS},{fit},{style.color_grade},"
        f"trim=duration={duration:.3f},setpts=PTS-STARTPTS+{start:.3f}/TB,"
        f"{effect_filter}"
        f"format=yuva420p,"
        f"fade=t=in:st={start:.3f}:d={td:.3f}:alpha=1,"
        f"fade=t=out:st={out_start:.3f}:d={td:.3f}:alpha=1[{label}]"
    )


def _overlay_axis_expr(axis: str, direction: str, start: float, end: float, td: float) -> str:
    main = "main_w" if axis == "x" else "main_h"
    in_done = start + td
    out_start = end - td
    if direction == "positive":
        return (
            f"if(lt(t,{in_done:.3f}),"
            f"{main}-((t-{start:.3f})/{td:.3f})*{main},"
            f"if(gt(t,{out_start:.3f}),"
            f"-((t-{out_start:.3f})/{td:.3f})*{main},0))"
        )
    return (
        f"if(lt(t,{in_done:.3f}),"
        f"-{main}+((t-{start:.3f})/{td:.3f})*{main},"
        f"if(gt(t,{out_start:.3f}),"
        f"((t-{out_start:.3f})/{td:.3f})*{main},0))"
    )


def _overlay_xy_expr(preset: TransitionPreset, start: float, end: float, td: float) -> tuple[str, str]:
    if preset.motion == "slide_left":
        return _overlay_axis_expr("x", "positive", start, end, td), "0"
    if preset.motion == "slide_right":
        return _overlay_axis_expr("x", "negative", start, end, td), "0"
    if preset.motion == "slide_up":
        return "0", _overlay_axis_expr("y", "positive", start, end, td)
    if preset.motion == "slide_down":
        return "0", _overlay_axis_expr("y", "negative", start, end, td)
    if preset.motion == "diag_tl":
        return _overlay_axis_expr("x", "positive", start, end, td), _overlay_axis_expr("y", "positive", start, end, td)
    if preset.motion == "diag_tr":
        return _overlay_axis_expr("x", "negative", start, end, td), _overlay_axis_expr("y", "positive", start, end, td)
    return "0", "0"


def _overlay_args(style: EditStyle, preset: TransitionPreset, start: float, end: float, duration: float, split_screen: bool) -> str:
    enable = f"between(t,{start:.3f},{end:.3f})"
    td = _safe_transition_duration(style, duration, preset)
    if split_screen:
        return f"x={CANVAS_W // 2}:y=0:enable='{enable}':eof_action=pass:repeatlast=0:eval=frame"

    x_expr, y_expr = _overlay_xy_expr(preset, start, end, td)
    return f"x='{x_expr}':y='{y_expr}':enable='{enable}':eof_action=pass:repeatlast=0:eval=frame"


def compose_ffmpeg_filter(style: EditStyle, broll_plan: list[dict[str, Any]]) -> str:
    """
    Build filter_complex for:
    - color grading
    - selective B-roll overlays
    - split-screen moments on selected beats
    """
    parts: list[str] = [f"[0:v]fps={FPS},{_fit_portrait_filter()},{style.color_grade}[base0]"]
    last = "base0"

    for idx, b in enumerate(broll_plan):
        v_in = f"{idx + 1}:v"
        scaled = f"b{idx}s"
        out = f"base{idx+1}"
        start = b["start"]
        end = start + b["duration"]
        dur = max(0.1, b["duration"])
        split_screen = _split_screen_enable_for_beat(b["id"], style)
        preset = TRANSITION_PRESETS.get(b["transition"], TRANSITION_PRESETS["dissolve"])

        if split_screen:
            td = _safe_transition_duration(style, dur, preset)
            out_start = max(start, end - td)
            keep = f"{last}keep{idx}"
            left_src = f"split{idx}leftsrc"
            left_pre = f"split{idx}leftpre"
            right_pre = f"split{idx}rightpre"
            left_col = f"split{idx}leftcol"
            right_col = f"split{idx}rightcol"

            parts.append(f"[{last}]split=2[{keep}][{left_src}]")
            parts.append(f"[{left_src}]fps={FPS},trim=start={start:.3f}:end={end:.3f},setpts=PTS-STARTPTS+{start:.3f}/TB[{left_pre}]")
            _append_fit_contain(parts, left_pre, left_col, CANVAS_W // 2, CANVAS_H)

            effect_filter = _transition_effect_filter(preset, start, end, td)
            parts.append(
                f"[{v_in}]fps={FPS},{style.color_grade},"
                f"trim=duration={dur:.3f},setpts=PTS-STARTPTS+{start:.3f}/TB,"
                f"{effect_filter}"
                f"setsar=1[{right_pre}]"
            )
            _append_fit_contain(parts, right_pre, right_col, CANVAS_W // 2, CANVAS_H)

            parts.append(
                f"[{left_col}][{right_col}]hstack=inputs=2,format=yuva420p,"
                f"fade=t=in:st={start:.3f}:d={td:.3f}:alpha=1,"
                f"fade=t=out:st={out_start:.3f}:d={td:.3f}:alpha=1[{scaled}]"
            )
            parts.append(f"[{keep}][{scaled}]overlay={_overlay_args(style, preset, start, end, dur, False)}[{out}]")
        else:
            parts.append(_broll_video_chain(v_in, scaled, style, preset, start, end, dur, split_screen))
            parts.append(f"[{last}][{scaled}]overlay={_overlay_args(style, preset, start, end, dur, split_screen)}[{out}]")
        last = out

    if style.letterbox:
        parts.append(f"[{last}]pad={CANVAS_W}:{CANVAS_H + 140}:0:70:black,scale={CANVAS_W}:{CANVAS_H},format=yuv420p[vout]")
    else:
        parts.append(f"[{last}]format=yuv420p[vout]")
    return ";".join(parts)


def render_style_video(
    input_video: Path,
    words: list[Word],
    beats: list[Beat],
    broll_dir: Path,
    style: EditStyle,
    output_video: Path,
    work_dir: Path,
    transition_seed: str = "blostem-v2",
) -> None:
    work_dir.mkdir(parents=True, exist_ok=True)

    # 1) Non-overlapping captions file
    srt_path = work_dir / f"{style.name}.captions.srt"
    ass_path = work_dir / f"{style.name}.captions.ass"
    groups = group_words_no_overlap(words, style.caption_words_per_group, style.caption_max_chars_per_line)
    write_srt(groups, srt_path)
    write_ass(groups, ass_path, style)

    # 2) Build B-roll + split-screen visual layer first.
    # Captions are burned last so full-screen B-roll never hides them.
    plan = build_broll_plan(beats, broll_dir, style, transition_seed)
    transition_manifest = work_dir / f"{style.name}.transitions.json"
    transition_manifest.write_text(
        json.dumps(
            [
                {
                    "beat_id": item["id"],
                    "start": round(float(item["start"]), 3),
                    "duration": round(float(item["duration"]), 3),
                    "transition": item["transition"],
                    "path": str(item["path"]),
                }
                for item in plan
            ],
            indent=2,
        ),
        encoding="utf-8",
    )
    if plan:
        picked = ", ".join(f"B{item['id']}={item['transition']}" for item in plan)
        print(f"[transitions] {picked}")

    visual = work_dir / f"{style.name}.visual.mp4"
    if not plan:
        visual = input_video
    else:
        ff_inputs = ["-i", str(input_video)]
        for p in plan:
            ff_inputs.extend(["-i", str(p["path"])])

        filter_complex = compose_ffmpeg_filter(style, plan)
        run(
            [
                "ffmpeg",
                "-y",
                *ff_inputs,
                "-filter_complex",
                filter_complex,
                "-map",
                "[vout]",
                "-map",
                "0:a?",
                "-c:v",
                "libx264",
                "-preset",
                "veryfast",
                "-crf",
                "19",
                "-c:a",
                "aac",
                "-movflags",
                "+faststart",
                "-shortest",
                str(visual),
            ]
        )

    # 3) Burn captions over the final visual layer (pycaps preferred).
    if not burn_captions_with_pycaps(visual, output_video, srt_path, style):
        burn_captions_ffmpeg(visual, output_video, ass_path)


def main() -> None:
    parser = argparse.ArgumentParser(description="Blostem Editor V2")
    parser.add_argument("--video", required=True, help="Input avatar/talking-head video")
    parser.add_argument("--project-dir", default="blostem_output/1_1080p", help="Dir containing transcript.json, analysis.json, brolls/")
    parser.add_argument("--style", default="zoom_punch", choices=list(STYLES.keys()))
    parser.add_argument("--output", default="")
    parser.add_argument("--transition-seed", default="blostem-v2", help="Stable seed used to randomize per-B-roll transitions")
    args = parser.parse_args()

    project_dir = Path(args.project_dir)
    words = load_words(project_dir / "transcript.json")
    beats = load_beats(project_dir / "analysis.json")
    broll_dir = project_dir / "brolls"

    output = Path(args.output) if args.output else project_dir / args.style / f"{Path(args.video).stem}_{args.style}_v2.mp4"
    output.parent.mkdir(parents=True, exist_ok=True)
    work_dir = project_dir / args.style / "_v2_work"

    render_style_video(
        input_video=Path(args.video),
        words=words,
        beats=beats,
        broll_dir=broll_dir,
        style=STYLES[args.style],
        output_video=output,
        work_dir=work_dir,
        transition_seed=args.transition_seed,
    )
    print(f"[done] {output}")


if __name__ == "__main__":
    main()

