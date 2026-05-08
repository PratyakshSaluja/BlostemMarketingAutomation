---
name: hyperframes-lessons
description: |
  Hard-won lessons from building a real HyperFrames brand video end-to-end (Asai Cookware, April 2026).
  Use when building any HyperFrames project to avoid the exact failure modes we hit.
  Covers: CSS scoping in templates, inline-style architecture, image sizing, timing, TTS/transcribe workflow, and visual design traps.
---

# HyperFrames Lessons — Asai Cookware Build (April 2026)

These are non-obvious rules we discovered the hard way. The official skill docs tell you what to do. This skill tells you what actually breaks and exactly why.

---

## 1. CSS in `<head>` is dead on arrival

**The trap:** Putting `<link>` and `<style>` tags in the file's `<head>` feels natural. They don't work.

**Why:** HyperFrames sub-compositions are loaded by extracting the content of the `<template>` element and inserting it into the parent document. Only what's inside `<template>` reaches the DOM. The `<head>` of the sub-composition file is never read.

**Fix:** Put BOTH the `<link rel="stylesheet">` for fonts AND the `<style>` block **inside the `<template>`** — ideally as the first child of the composition root div:

```html
<template id="my-comp-template">
  <div data-composition-id="my-comp" ...>
    <link href="https://fonts.googleapis.com/..." rel="stylesheet">
    <style>
      .my-class { ... }
    </style>
    <!-- content -->
  </div>
</template>
```

---

## 2. `[data-composition-id]` CSS selectors are unreliable

**The trap:** Scoping CSS with `[data-composition-id="beat-2-problem"] .foo { ... }` looks correct and lints clean. It silently fails.

**Why:** The framework may transform or strip the `data-composition-id` attribute when processing template content. The attribute used for orchestration may not survive to the rendered DOM in the form you expect.

**Fix:** Use short, unique class names instead. Prefix by beat to avoid collision: `.b2-headline`, `.b3-stat`, `.b4-pill`. These are stable across all framework processing.

```css
/* BAD — unreliable */
[data-composition-id="beat-3-product"] .stat-num { font-size: 180px; }

/* GOOD — always works */
.b3-num { font-size: 180px; }
```

---

## 3. Dark backgrounds expose CSS failures; light ones hide them

**The trap:** A composition with a cream background looks "fine" even when its CSS isn't applying, because the browser default is white — nearly the same colour. You won't notice. A dark background composition with a failed `background: #120A14` shows as a glaring white screen.

**Lesson:** Always test with a dark background composition. If it looks white when it should be dark, your CSS isn't reaching the document.

**Fix:** For critical background colour, use an **inline style** on the root div — not a CSS class. Inline styles survive everything:

```html
<div data-composition-id="beat-3"
     style="width:1920px;height:1080px;overflow:hidden;position:relative;background:#120A14;">
```

---

## 4. Go fully inline for bulletproof layout

**The trap:** Any time a `<style>` block fails silently (see rules 1–3), `position: absolute` elements fall back to `position: static`. They stack vertically from the top-left. Everything looks crushed into a corner.

**When to use fully inline styles:** Any beat where the CSS MUST work — particularly dark-background beats, beats with complex absolute positioning, or beats late in the timeline.

```html
<!-- FRAGILE — depends on <style> applying -->
<div class="stat-col">...</div>
<style>.stat-col { position:absolute; top:200px; left:80px; }</style>

<!-- BULLETPROOF — no style block needed -->
<div style="position:absolute;top:200px;left:80px;...">...</div>
```

Use IDs for GSAP targeting when going full-inline:
```js
tl.fromTo("#bs1", { y:55, opacity:0 }, { y:0, opacity:1, duration:0.55 }, 1.1);
```

---

## 5. Images need explicit pixel dimensions, not percentages

**The trap:** `width: 100%; height: 100%; object-fit: cover` on a full-bleed background image. Looks correct in normal HTML. Fails in HyperFrames sub-compositions.

**Why:** `width: 100%` resolves relative to the containing block. Inside a sub-composition, the containing block may not be 1920px (the parent clip div has no CSS dimensions unless you set them). The image shows at its natural size in the top-left corner.

**Fix:** Use explicit pixel values:
```css
.bg-img {
  position: absolute;
  top: 0; left: 0;
  width: 1920px;    /* explicit, not 100% */
  height: 1080px;   /* explicit, not 100% */
  object-fit: cover;
}
```

Or, for guaranteed rendering, use `background-image` on a div:
```css
.bg-div {
  position: absolute;
  top: 0; left: 0;
  width: 1920px;
  height: 1080px;
  background-image: url('../capture/assets/photo.jpg');
  background-size: cover;
  background-position: center;
}
```

---

## 6. Beat timings must account for scene load time

**The trap:** Setting `data-start="22.8"` on a beat that has VO starting at exactly 22.8s. The user hears the VO but sees a blank or previous screen for the first half-second while the new composition loads and its entrance animations fire.

**Fix:** Start each beat **0.4–0.6s before** its VO begins. Entrance animations should complete by the time the VO line lands:

```
VO line starts at: 22.8s
Beat data-start:   22.3s  ← 0.5s lead time
Entrance duration: 0.4–0.65s each element
```

For the CTA / final beat, err toward earlier: 0.6–0.8s lead time.

---

## 7. The root timeline must have a duration

**The trap:** Registering an empty GSAP timeline as the root: `var tl = gsap.timeline({ paused: true }); window.__timelines["root"] = tl;`. The studio shows `0:00 / 0:00` and the timeline appears empty even though `data-duration` is set on the div.

**Why:** The studio uses the registered GSAP timeline's duration as the authoritative video length, not `data-duration`.

**Fix:** Add a sentinel tween to give the root timeline a real duration:
```js
var tl = gsap.timeline({ paused: true });
tl.to({}, { duration: 29 }, 0);  // 29 = total video seconds
window.__timelines["asai-brand-reel"] = tl;
```

---

## 8. TTS: Kokoro needs `pip install kokoro-onnx soundfile` first

```bash
pip install kokoro-onnx soundfile
npx hyperframes tts narration.txt --voice af_nova --output narration.wav
```

`hyperframes transcribe` uses whisper. On Windows, the whisper binary has a Unicode encoding issue. Bypass it:

```powershell
$env:PYTHONIOENCODING = "utf-8"
& "path\to\whisper.exe" audio.wav --model small --output_format json --output_dir ./
```

The JSON output has segment timestamps in `[HH:MM:SS.sss --> HH:MM:SS.sss]` format. Map these to beats by adding 0.3–0.5s breathing at beat ends.

---

## 9. Don't use og-image.png as a product showcase image

**Lesson:** `og-image.png` captured from a Shopify site is the social share image. It includes promotional text ("5% Off", "Discover...") baked into the image. Using it as a clean product visual in a video looks like a screenshotted ad.

**Fix:** Use individual product images (`grey-1-new.jpg`, `green-1-*.jpg`, `blue-1-*.jpg`) for clean product panels. Stack 3 vertically for a product montage column.

---

## 10. Dark beats read premium; cream beats read warm

**Palette rule learned:** When the brief is "health transparency + Indian cooking":
- **Dark beats** (`#120A14`, `#0D080F`): Use for problem/hook and CTA. Commands attention. Makes numbers and white text pop dramatically.
- **Cream beats** (`#F5F3E7`): Use for product showcase. Warm, approachable, domestic. Matches the brand's earthy pottery-inspired palette.
- **Never use pure `#FFFFFF`** as background — it reads clinical/tech. The brand's cream is `#F5F3E7`.
- **Brand plum** (`#522C5C`) as the accent on both dark and light backgrounds — the one colour that unifies the whole video.

---

## 11. Beat duration minimums for readable content

From testing, minimum durations for content to be readable and animations to feel deliberate:

| Content type | Minimum duration |
|---|---|
| Single bold statement + 1-2 animated words | 4.0s |
| 3 sequential impact words | 5.5s |
| Product showcase (4 items cascade) | 5.0s |
| 3 counter stats + tagline | 7.0s |
| CTA tagline (3 lines) + pill | 4.5s |

Anything shorter feels like a jump cut even at normal playback speed.

---

## Quick Reference Checklist

Before building any HyperFrames brand video:

- [ ] `<link>` and `<style>` are INSIDE the `<template>` content
- [ ] CSS selectors use classes (`.b1-foo`), not `[data-composition-id]`
- [ ] Root div has `background` as **inline style**, not CSS class
- [ ] Dark background beats use fully inline styles for all layout
- [ ] All background images use explicit `1920px` / `1080px`, not `100%`
- [ ] Root timeline has a `tl.to({}, { duration: N }, 0)` sentinel tween
- [ ] Each beat's `data-start` is 0.4–0.6s before its VO line begins
- [ ] Transcription timestamps mapped with 0.3–0.5s breathing at beat ends
- [ ] `og-image.png` not used as a clean product visual
- [ ] Beat durations meet minimums in table above
