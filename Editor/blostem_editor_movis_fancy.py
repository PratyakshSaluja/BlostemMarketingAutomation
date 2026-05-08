"""
Blostem experimental Movis renderer.

This is intentionally separate from blostem_editor_v2.py. The V2 file remains the
fast FFmpeg-first production candidate; this file is a comparison render that uses
Movis layer transforms/easing/blending for fancier B-roll entrances.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import subprocess
from pathlib import Path
from typing import Any

import movis as mv

from blostem_editor_v2 import (
    CANVAS_H,
    CANVAS_W,
    FPS,
    STYLES,
    EditStyle,
    build_broll_plan,
    group_words_no_overlap,
    load_beats,
    load_words,
    write_ass,
    write_srt,
)


FANCY_PRESETS = [
    "whip_rotate",
    "zoom_pop",
    "tilt_snap",
    "soft_float",
    "parallax_push",
    "screen_flash",
]


def stable_choice(options: list[str], *parts: object) -> str:
    digest = hashlib.sha256("|".join(str(p) for p in parts).encode("utf-8")).digest()
    return options[int.from_bytes(digest[:8], "big") % len(options)]


def ffmpeg_burn_captions_and_audio(visual: Path, audio_source: Path, ass_path: Path, output: Path) -> None:
    ass_escaped = str(ass_path).replace("\\", "/").replace(":", r"\:")
    cmd = [
        "ffmpeg",
        "-y",
        "-i",
        str(visual),
        "-i",
        str(audio_source),
        "-vf",
        f"subtitles='{ass_escaped}'",
        "-map",
        "0:v:0",
        "-map",
        "1:a?",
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
        str(output),
    ]
    print("[cmd]", " ".join(cmd))
    subprocess.run(cmd, check=True)


def source_scale(video_layer: mv.layer.Video, target_w: int = CANVAS_W, target_h: int = CANVAS_H) -> float:
    src_w, src_h = video_layer.size
    return max(target_w / src_w, target_h / src_h)


def add_motion(attr: mv.Attribute, keyframes: list[tuple[float, Any, str]]) -> None:
    motion = attr.enable_motion()
    motion.clear()
    for time, value, easing in keyframes:
        motion.append(time, value, easing)


def animate_broll(item: mv.layer.LayerItem, preset: str, duration: float, scale: float) -> None:
    td = min(0.55, max(0.22, duration * 0.24))
    hold = max(td + 0.01, duration - td)
    center = (CANVAS_W / 2, CANVAS_H / 2)
    left = (-CANVAS_W * 0.18, CANVAS_H / 2)
    right = (CANVAS_W * 1.18, CANVAS_H / 2)
    top = (CANVAS_W / 2, -CANVAS_H * 0.12)
    bottom = (CANVAS_W / 2, CANVAS_H * 1.12)

    add_motion(item.opacity, [(0.0, 0.0, "linear"), (td, 1.0, "ease_out4"), (hold, 1.0, "linear"), (duration, 0.0, "ease_in4")])

    if preset == "whip_rotate":
        add_motion(item.position, [(0.0, right, "ease_out5"), (td, center, "ease_out5"), (hold, center, "linear"), (duration, left, "ease_in4")])
        add_motion(item.rotation, [(0.0, -7.0, "ease_out5"), (td, 0.0, "ease_out5"), (hold, 0.0, "linear"), (duration, 4.0, "ease_in4")])
        add_motion(item.scale, [(0.0, (scale * 1.08, scale * 1.08), "ease_out5"), (td, (scale, scale), "ease_out4"), (duration, (scale * 1.04, scale * 1.04), "ease_in4")])
    elif preset == "zoom_pop":
        add_motion(item.position, [(0.0, center, "linear"), (duration, center, "linear")])
        add_motion(item.rotation, [(0.0, 0.0, "linear"), (duration, 0.0, "linear")])
        add_motion(item.scale, [(0.0, (scale * 0.72, scale * 0.72), "ease_out6"), (td, (scale * 1.04, scale * 1.04), "ease_out5"), (duration, (scale * 1.10, scale * 1.10), "ease_in_out2")])
    elif preset == "tilt_snap":
        add_motion(item.position, [(0.0, bottom, "ease_out5"), (td, center, "ease_out5"), (hold, center, "linear"), (duration, top, "ease_in4")])
        add_motion(item.rotation, [(0.0, 8.0, "ease_out5"), (td, -1.0, "ease_out5"), (hold, 0.0, "linear"), (duration, -5.0, "ease_in4")])
        add_motion(item.scale, [(0.0, (scale * 1.02, scale * 1.02), "ease_out5"), (duration, (scale * 1.08, scale * 1.08), "linear")])
    elif preset == "soft_float":
        add_motion(item.position, [(0.0, (CANVAS_W / 2, CANVAS_H * 0.54), "ease_out4"), (td, center, "ease_out4"), (duration, (CANVAS_W / 2, CANVAS_H * 0.46), "ease_in_out2")])
        add_motion(item.rotation, [(0.0, -2.0, "ease_out4"), (duration, 2.0, "ease_in_out2")])
        add_motion(item.scale, [(0.0, (scale * 1.03, scale * 1.03), "ease_out4"), (duration, (scale * 1.11, scale * 1.11), "ease_in_out2")])
    elif preset == "parallax_push":
        add_motion(item.position, [(0.0, left, "ease_out5"), (td, center, "ease_out5"), (duration, (CANVAS_W * 0.54, CANVAS_H / 2), "ease_in_out2")])
        add_motion(item.rotation, [(0.0, 0.0, "linear"), (duration, 0.0, "linear")])
        add_motion(item.scale, [(0.0, (scale * 1.16, scale * 1.16), "ease_out5"), (td, (scale * 1.02, scale * 1.02), "ease_out5"), (duration, (scale * 1.12, scale * 1.12), "ease_in_out2")])
    else:
        add_motion(item.position, [(0.0, center, "linear"), (duration, center, "linear")])
        add_motion(item.rotation, [(0.0, 0.0, "linear"), (duration, 0.0, "linear")])
        add_motion(item.scale, [(0.0, (scale * 1.18, scale * 1.18), "ease_out5"), (td, (scale, scale), "ease_out5"), (duration, (scale * 1.08, scale * 1.08), "ease_in_out2")])


def add_screen_flash(comp: mv.layer.Composition, offset: float, duration: float) -> None:
    td = min(0.35, duration * 0.18)
    flash = mv.layer.Rectangle((CANVAS_W, CANVAS_H), color=(255, 244, 214), duration=duration)
    item = comp.add_layer(flash, offset=offset, start_time=0.0, end_time=duration, blending_mode=mv.BlendingMode.SCREEN, audio=False)
    add_motion(item.opacity, [(0.0, 0.0, "linear"), (td * 0.45, 0.42, "ease_out3"), (td, 0.0, "ease_in4"), (duration, 0.0, "linear")])


def render_movis_fancy(
    input_video: Path,
    words: list[Any],
    style: EditStyle,
    broll_plan: list[dict[str, Any]],
    output_video: Path,
    work_dir: Path,
    seed: str,
) -> None:
    work_dir.mkdir(parents=True, exist_ok=True)
    srt_path = work_dir / f"{style.name}.movis_fancy.captions.srt"
    ass_path = work_dir / f"{style.name}.movis_fancy.captions.ass"
    visual_path = work_dir / f"{style.name}.movis_fancy.visual.mp4"

    groups = group_words_no_overlap(words, style.caption_words_per_group, style.caption_max_chars_per_line)
    write_srt(groups, srt_path)
    write_ass(groups, ass_path, style)

    base = mv.layer.Video(input_video, audio=False)
    comp = mv.layer.Composition(size=(CANVAS_W, CANVAS_H), duration=base.duration)
    comp.add_layer(base, scale=source_scale(base), audio=False)

    manifest: list[dict[str, Any]] = []
    for item in broll_plan:
        preset = stable_choice(FANCY_PRESETS, seed, style.name, item["id"])
        layer = mv.layer.Video(item["path"], audio=False)
        duration = float(item["duration"])
        start = float(item["start"])
        scale = source_scale(layer)
        layer_item = comp.add_layer(layer, offset=start, start_time=0.0, end_time=duration, scale=scale, audio=False)
        animate_broll(layer_item, preset, duration, scale)
        if preset in {"screen_flash", "whip_rotate", "tilt_snap"}:
            add_screen_flash(comp, start, duration)
        manifest.append(
            {
                "beat_id": item["id"],
                "start": round(start, 3),
                "duration": round(duration, 3),
                "preset": preset,
                "path": str(item["path"]),
            }
        )

    manifest_path = work_dir / f"{style.name}.movis_fancy.transitions.json"
    manifest_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print("[movis transitions]", ", ".join(f"B{x['beat_id']}={x['preset']}" for x in manifest))

    comp.write_video(
        visual_path,
        fps=FPS,
        audio=False,
        codec="libx264",
        pixelformat="yuv420p",
        output_params=["-preset", "veryfast", "-crf", "19", "-movflags", "+faststart"],
    )
    ffmpeg_burn_captions_and_audio(visual_path, input_video, ass_path, output_video)


def main() -> None:
    parser = argparse.ArgumentParser(description="Blostem Movis fancy transition experiment")
    parser.add_argument("--video", required=True)
    parser.add_argument("--project-dir", default="blostem_output/1_1080p")
    parser.add_argument("--style", default="zoom_punch", choices=list(STYLES.keys()))
    parser.add_argument("--output", default="")
    parser.add_argument("--transition-seed", default="blostem-movis-v1")
    args = parser.parse_args()

    project_dir = Path(args.project_dir)
    style = STYLES[args.style]
    words = load_words(project_dir / "transcript.json")
    beats = load_beats(project_dir / "analysis.json")
    broll_plan = build_broll_plan(beats, project_dir / "brolls", style, args.transition_seed)

    output = Path(args.output) if args.output else project_dir / args.style / f"{Path(args.video).stem}_{args.style}_movis_fancy.mp4"
    output.parent.mkdir(parents=True, exist_ok=True)
    work_dir = project_dir / args.style / "_movis_fancy_work"
    render_movis_fancy(Path(args.video), words, style, broll_plan, output, work_dir, args.transition_seed)
    print(f"[done] {output}")


if __name__ == "__main__":
    main()
