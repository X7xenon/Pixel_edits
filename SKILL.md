---
name: pixel-edits
description: Build 40-45 second 1080x1920 vertical editorial tech Reels with a bottom-right pixel-art presenter sticker, warm paper canvas, tilted macOS windows, kinetic sans + red italic serif captions, and procedural SFX/music. Use when asked to create or recreate an editorial tech Reel, animate a pixel-art avatar over macOS/terminal/GitHub cards, or turn a tech/AI topic into a ready-to-publish vertical MP4.
---

# Pixel_edits

Produce 40-45 second 9:16 (`1080x1920`, `30 fps`) editorial tech Reels anchored by a bottom-right pixel-art presenter sticker, tilted macOS windows, kinetic typography, and procedural audio.

## When to Use

- Recreating an editorial tech Reel with a custom pixel-art presenter avatar
- Turning a GitHub repo, AI tool, or developer story into a fast-paced 9:16 tech Reel
- Building a ready-to-publish `.mp4` with synced voiceover, SFX, and zero-overlap captions

## Non-Negotiable Rules

- **Canvas & Encode**: `1080x1920`, `30 fps`, H.264 `yuv420p` (`-crf 19 -movflags +faststart`) + AAC `192 kbps` `.mp4`
- **Zero Emojis**: No emojis anywhere in captions, cards, terminal text, or scripts
- **Character Safe Zone**: Anchor presenter sticker bottom-right with a `24px` right-edge margin (range `18-26px`) so arms never clip
- **Caption Safe Zone**: Left-aligned at `x = 64px`, `y = 1150px`, max width `570px` so captions never collide with the bottom-right presenter
- **Global Chroma-Key**: Remove all bright chroma-green pixels globally (`(G > 125) & (G - max(R, B) > 32)`), not via border-only flood-fill, so enclosed arm/neck pockets never leak green

## 8-Step Pipeline

1. **Script & 6-Section Beats (`templates/SCRIPT_example.md`)**: Write 130-150 words (~40-45s at `1.05x`) across 6 numbered header sections (`01 • THE TREND` through `06 • GET IT`). Tag emphasis words/numbers with `*word*` for crimson italic serif rendering.
2. **Voiceover & Beat Alignment (`templates/scripts/align_vo.py`)**: Generate clean TTS voiceover (spell out numbers and brand phonetics), apply `atempo=1.05` if needed to hit 40-45s, and extract exact silence-separated segment timestamps.
3. **Character Pose Generation**: Generate 4 consistent waist-up pixel-art poses from the user's base sprite on flat `#00FF00`: `point_fwd`, `point_up`, `thumbs_up`, `cup_ear`.
4. **Sticker Cutout & White Outline (`templates/scripts/make_stickers.py`)**: Run global green chroma-key, edge despill, and `15px` white sticker outline dilation. Visually verify the 2x2 sticker sheet before rendering.
5. **Visual Inserts**: Prepare copyright-safe 16:9 visuals for footage windows; render terminals, setup checklists, GitHub cards, `"ADS GONE"` stamps, black CTA cards, 3D keycaps, and DM pills natively in code.
6. **Procedural Audio Mix (`templates/audio/mix.py`)**: Synthesize 116 BPM muted Rhodes/kick/hat editorial bed plus synced SFX (whoosh on scene cuts, keyclicks on terminal/keycaps, stamp thud, DM pops) and mix under normalized voiceover.
7. **Frame Render & MP4 Encode (`templates/reel/render_example.py`)**: Adapt `BASE`/`GEN`/`WORK`/`OUT_DIR`, font paths, timestamps, captions, and pose switches, render `1080x1920` frames via multiprocessing, and mux with `ffmpeg` (`-crf 19 -movflags +faststart`).
8. **Contact Sheet & Automated QA (`templates/scripts/sbs_sheet.py`, `templates/scripts/reel_qa.py`)**: Generate a 4x2 contact sheet across all 6 sections, run `reel_qa.py` to check for stray chroma-green pixels in the presenter quadrant, and inspect the contact sheet visually before delivery.

## Tuned Final Look Values

- **Paper Canvas**: `#EDEAE2` center to `#E0DCD2` edge + radial vignette (`0.25 -> 1.30`, power `1.6`) + seeded Gaussian grain (`sigma = 2.2`, `seed = 42`)
- **Ink & Accents**: Ink black `#161513`; muted label grey `#76726A`; accent crimson `#D92D20`; terminal `#111318` / `#1C1F26`; matte CTA `#121214`
- **Persistent Header Bar**: `y = 88px`, `58px` horizontal padding, `8px` red dot, `LiberationMono-Bold` `25px`, hairline divider at `y = 138px`
- **Floating Windows / Cards**: `860-900px` wide, `24-34px` corner radius, alternating tilt `-2.4 deg` to `+2.2 deg`, Gaussian drop shadow (`radius = 18`, `alpha = 68`)
- **Captions**: `NotoSans-Bold` `56px` black + `LiberationSerif-BoldItalic` `64px` crimson (`#D92D20`, `-4px` vertical baseline offset), word-by-word `ease_out_cubic` reveal (`0.16s`, `16px` rise)
- **Presenter Sticker**: `620px` tall, bottom-right anchored (`x = W - 24 - width`), `ease_out_back` `26px` bounce on pose switch (`0.24s`) + `3.5px` idle bob (`sin(t * 2.8)`)

## Gotchas

- Never use border-only flood-fill for chroma-keying poses where an arm forms a closed loop against the neck or torso (`cup_ear`).
- Always check long repo subtitles inside `880px` cards so text keeps at least `36px` right padding.
- Keep `references/reports/` synced whenever you add new card archetypes from additional reference Reels.
