# Pixel_edits

**Pixel_edits** (`pixel-edits`) is a self-contained AI skill, design system, and Python rendering/audio pipeline for producing **40–45 second vertical (`1080x1920`, `30 fps`) editorial tech Reels** featuring a bottom-right pixel-art presenter sticker, warm paper canvas, tilted macOS windows, kinetic sans + crimson italic serif captions, and synthesized sound design.

Structured to mirror [`X7xenon/animated_shorts_gemini`](https://github.com/X7xenon/animated_shorts_gemini) (`SKILL.md`, `references/`, `templates/`, `docs/`).

<div align="center">
  <img src="./references/sheets/qa_contact_sheet.jpg" alt="Pixel_edits 4x2 QA Contact Sheet across all 6 editorial sections" width="840" />
</div>

---

## Table of Contents

1. [Visual Architecture & Safe Zones](#visual-architecture--safe-zones)
2. [Repository Structure](#repository-structure)
3. [Prerequisites & Installation](#prerequisites--installation)
4. [Quick Start (End-to-End Pipeline)](#quick-start-end-to-end-pipeline)
5. [Design System & Measured Specifications](#design-system--measured-specifications)
6. [Audio Synthesis & Mixing Pipeline](#audio-synthesis--mixing-pipeline)
7. [QA & Diagnostic Tooling](#qa--diagnostic-tooling)
8. [Troubleshooting & Gotchas](#troubleshooting--gotchas)
9. [License](#license)

---

## Visual Architecture & Safe Zones

Every frame is composed on a `1080x1920` vertical canvas split into four strictly separated layout zones so hero cards, kinetic captions, and the presenter sticker never collide:

```text
+-------------------------------------------------------+  y = 0
|  * 01 . THE TREND              CLEAN-YOUTV . 34,210   |  <- Persistent Monospace Header (y = 88px)
|-------------------------------------------------------|  y = 138px (Hairline Divider)
|                                                       |
|      +-----------------------------------------+      |
|      | o o o     @handle on instagram          |      |  <- Hero Zone (y = 170..1080px)
|      |                                         |      |     Tilted macOS windows, terminal,
|      |     [ Single Focused Card / Media ]     |      |     setup checklist, GitHub + stamp,
|      |                                         |      |     matte CTA card, or keycaps + DMs
|      +-----------------------------------------+      |
|                                                       |  y = 1080px
|  [ Kinetic Captions ]        +-------------------+    |  y = 1150px
|  x = 64..634px               |   Pixel-Art       |    |
|  Max width: 570px            |   Presenter       |    |  <- Presenter Sticker (620px tall)
|  Sans Bold + Crimson         |   Sticker         |    |     Anchored bottom-right (24px margin)
|  Italic Serif                |   (4 poses)       |    |     26px pop bounce + 3.5px idle bob
+-------------------------------------------------------+  y = 1920px
```

### 6-Section Narrative Beat Formula (`40–45s`)

| Section | Role in Reel | Visual Archetype |
| :--- | :--- | :--- |
| `01 • THE TREND` | Hook + live proof | Tilted macOS media window + stat pill, then dark terminal typing (`58 chars/s`) with progress bars |
| `02 • DO YOURS` | Actionable steps + scale/safety | Tilted white setup checklist card (`01`, `02`, `03` + time pill), then GitHub repo card + slamming `"ADS GONE"` stamp |
| `03 • TOO FAR` | Escalating build showcase | Tilted `@handle on instagram` window with Ken Burns zoom/pan |
| `04 • THE END BOSS` | Peak payoff build | Tilted `@handle on instagram` window highlighting the standout build |
| `05 • YOURS` | Audience prompt | Matte black tilted CTA card (`WHAT WOULD YOU BUILD?`) |
| `06 • GET IT` | Keyword conversion CTA | Tilted 3D keycap tiles (`T`, `V`, etc.) + dark user reply pill + crimson DM confirmation pill |

---

## Repository Structure

| Path | Purpose |
| :--- | :--- |
| [`SKILL.md`](./SKILL.md) | Skill definition, non-negotiable rules, 8-step production workflow, tuned look values, and gotchas |
| [`README.md`](./README.md) | Full project documentation, installation, CLI usage, and design specs |
| [`docs/ARCHITECTURE.md`](./docs/ARCHITECTURE.md) | Deep-dive technical reference for `render_example.py`, DSP/SFX modules, and script internals |
| [`requirements.txt`](./requirements.txt) | Python package dependencies (`pillow`, `opencv-python`, `numpy`, `scipy`) |
| [`LICENSE`](./LICENSE) | MIT License |
| [`references/STYLE_BIBLE.md`](./references/STYLE_BIBLE.md) | 6-section narrative formula and visual hierarchy specification |
| [`references/reports/palette_paper.md`](./references/reports/palette_paper.md) | Paper gradient, radial vignette, deterministic grain, and surface color tokens |
| [`references/reports/typography.md`](./references/reports/typography.md) | Font families, sizes, baseline offsets, and role mapping |
| [`references/reports/windows_cards.md`](./references/reports/windows_cards.md) | Dimensions, corner radii, tilt angles, and drop shadows for all 6 card archetypes |
| [`references/reports/character_stickers.md`](./references/reports/character_stickers.md) | Global chroma-key formula, edge despill, `15px` white sticker outline, and placement rules |
| [`references/reports/motion_timing.md`](./references/reports/motion_timing.md) | Spring/cubic easing parameters, stamp slam, word-reveal stagger, and pose bounce |
| [`references/frames/`](./references/frames/) | 8 full-size (`1080x1920`) reference frames (`ref01_trend_tv.jpg` – `ref08_keycaps_dm.jpg`) |
| [`references/sheets/`](./references/sheets/) | `qa_contact_sheet.jpg` (4x2 scene verification) and `stickers_preview.png` (chroma-pocket diagnostic) |
| [`templates/SCRIPT_example.md`](./templates/SCRIPT_example.md) | Proven 8-beat script (`44.5s @ 1.05x`) with `*word*` emphasis markup and CTA keyword |
| [`templates/reel/render_example.py`](./templates/reel/render_example.py) | Complete `1080x1920 @ 30fps` multiprocessing renderer + `ffmpeg` MP4 muxer (668 lines) |
| [`templates/audio/cues.md`](./templates/audio/cues.md) | Audio mix levels, BPM/chord progression, and SFX cue timing rules |
| [`templates/audio/dsp.py`](./templates/audio/dsp.py) | Peak normalization (`normalize_peak`), `tanh` soft clipping (`soft_clip`), linear `fade_out` |
| [`templates/audio/music.py`](./templates/audio/music.py) | Procedural 116 BPM muted Rhodes (`Am9 - Fmaj7 - Cmaj7 - G6`) + kick + off-beat hat generator |
| [`templates/audio/sfx.py`](./templates/audio/sfx.py) | Procedural `add_whoosh`, `add_pop`, `add_stamp`, and `add_keyclick` synthesizers |
| [`templates/audio/mix.py`](./templates/audio/mix.py) | Voiceover `atempo` resampling (`1.05x`), SFX placement, bed ducking, and 44.1 kHz WAV export |
| [`templates/scripts/make_stickers.py`](./templates/scripts/make_stickers.py) | Global `#00FF00` chroma-keyer, boundary green despill, and `15px` white sticker outline generator |
| [`templates/scripts/align_vo.py`](./templates/scripts/align_vo.py) | RMS silence-window speech segment detector (`0.02s` window) for beat synchronization |
| [`templates/scripts/sbs_sheet.py`](./templates/scripts/sbs_sheet.py) | 4x2 (`360x640` tile) contact sheet builder across key Reel timestamps |
| [`templates/scripts/reel_qa.py`](./templates/scripts/reel_qa.py) | Automated frame sampler checking the bottom-right quadrant for stray chroma-green pixels |

---

## Prerequisites & Installation

### 1. System Dependencies

- **Python 3.10+**
- **`ffmpeg` & `ffprobe`** available on `PATH`
- **Fonts** (Linux paths expected by `templates/reel/render_example.py` by default; map to local paths on Windows/macOS):
  - `NotoSans-Bold.ttf` & `NotoSans-Regular.ttf`
  - `LiberationSerif-BoldItalic.ttf`
  - `LiberationMono-Bold.ttf` & `LiberationMono-Regular.ttf`

### 2. Clone & Install Python Packages

```bash
git clone https://github.com/X7xenon/Pixel_edits.git
cd Pixel_edits
pip install -r requirements.txt
```

### 3. Install as an AI Agent Skill (Optional)

Copy or symlink this repository into your agent's skills directory:

- **Claude Code / Gemini**: `~/.claude/skills/pixel-edits/` or `~/.gemini/config/skills/pixel-edits/`

Then prompt your agent:

> *"Use the `pixel-edits` skill to create a 45-second editorial tech Reel about `<repo or topic>` with my pixel character and CTA keyword `<KEYWORD>`."*

---

## Quick Start (End-to-End Pipeline)

### Step 1: Write the 6-Section Beat Script
Draft 130–150 words modeled on [`templates/SCRIPT_example.md`](./templates/SCRIPT_example.md). Wrap emphasis words/numbers in `*asterisks*` so the caption engine renders them in `64px` crimson italic serif (`#D92D20`). Keep scripts free of emojis.

### Step 2: Generate & Cut Out 4 Presenter Sticker Poses
Generate four waist-up pixel-art poses (`point_fwd`, `point_up`, `thumbs_up`, `cup_ear`) on flat `#00FF00`, then convert each into an outlined RGBA sticker:

```bash
python3 templates/scripts/make_stickers.py raw_point_fwd.jpg stickers/point_fwd.png
python3 templates/scripts/make_stickers.py raw_point_up.jpg stickers/point_up.png
python3 templates/scripts/make_stickers.py raw_thumbs_up.jpg stickers/thumbs_up.png
python3 templates/scripts/make_stickers.py raw_cup_ear.jpg stickers/cup_ear.png
```

### Step 3: Speed-Adjust Voiceover & Extract Beat Timestamps
Synthesize your TTS voiceover WAV, then inspect speech-segment boundaries (`Duration` and `Seg 01..08`) for exact caption and scene-cut alignment:

```bash
python3 templates/scripts/align_vo.py path/to/voiceover.wav
```

### Step 4: Mix Voiceover, Music Bed & Procedural SFX
Use `build_mix(...)` in [`templates/audio/mix.py`](./templates/audio/mix.py) (or invoke it directly to test a baseline mix without extra SFX cues):

```bash
# Default mix (vo @ 1.05x + 116 BPM bed)
PYTHONPATH=templates/audio python3 templates/audio/mix.py path/to/voiceover.wav final_audio.wav
```

To place synced whooshes, pops, stamps, and keyclicks, import `build_mix` in your build script and pass timestamp tuples (`whooshes`, `pops`, `stamps`, `clicks`). See [`docs/ARCHITECTURE.md`](./docs/ARCHITECTURE.md) for exact signatures.

### Step 5: Configure & Render the `1080x1920` MP4
Copy [`templates/reel/render_example.py`](./templates/reel/render_example.py) into your working project, update:
- `BASE`, `GEN`, `WORK`, `OUT_DIR` paths
- Font paths (`F_SANS_BOLD`, `F_SANS_REG`, `F_SERIF_BIT`, `F_MONO_BOLD`, `F_MONO_REG`)
- Beat timestamps, `POSE_EVENTS`, card assets, and caption text

Run the multiprocessing frame renderer + `ffmpeg` muxer:

```bash
python3 render_example.py
```

### Step 6: Build Contact Sheet & Run Automated QA
Verify all 6 sections at a glance and scan rendered frames for chroma-green leaks:

```bash
python3 templates/scripts/sbs_sheet.py reel_build/frames qa_contact_sheet.jpg
python3 templates/scripts/reel_qa.py reel_build/frames
```

---

## Design System & Measured Specifications

### Color Palette ([`palette_paper.md`](./references/reports/palette_paper.md))

| Token | RGB | Hex | Usage |
| :--- | :--- | :--- | :--- |
| `BG_CENTER` | `237, 234, 226` | `#EDEAE2` | Warm paper canvas center |
| `BG_EDGE` | `224, 220, 210` | `#E0DCD2` | Paper radial vignette edge (`dist 0.25 -> 1.30`, power `1.6`, grain `sigma=2.2`) |
| `INK_BLACK` | `22, 21, 19` | `#161513` | Primary captions & body text |
| `INK_MUTED` | `118, 114, 106` | `#76726A` | Header labels & subtle metadata |
| `RED_ACCENT` | `217, 45, 32` | `#D92D20` | Crimson italic serif emphasis, header beacon, rubber stamp, CTA keycap/DM pill |
| `CARD_WHITE` | `255, 255, 255` | `#FFFFFF` | Setup checklist, GitHub card, secondary keycap |
| `CARD_BLACK` | `18, 18, 20` | `#121214` | Matte black CTA card & user reply pill |
| `TERM_BG` | `17, 19, 24` | `#111318` | Dark terminal body (header `#1C1F26`, green `#4ADE80`, cyan `#60A5FA`, amber `#FBBF24`) |

### Typography Scale ([`typography.md`](./references/reports/typography.md))

| Role | Font | Size | Color / Notes |
| :--- | :--- | :--- | :--- |
| Header Bar | `LiberationMono-Bold` | `25px` | Uppercase, `8px` red dot indicator |
| Window Title Bar | `LiberationMono-Regular` | `22px` | Centered in `54px` macOS chrome |
| Kinetic Caption (Base) | `NotoSans-Bold` | `56px` | `#161513`, `78px` line height |
| Kinetic Caption (Emphasis) | `LiberationSerif-BoldItalic` | `64px` | `#D92D20`, `-4px` vertical baseline offset |
| Step Numbers / Hero Metrics | `LiberationSerif-BoldItalic` | `54px` | `#D92D20` |
| Black CTA Headline / Sub | `NotoSans-Bold` / `LiberationSerif-BoldItalic` | `74px` / `46px` | Uppercase white + crimson italic subline |
| 3D Keycaps | `NotoSans-Bold` | `124px` | Centered on `230x230px` rounded tile |

---

## Audio Synthesis & Mixing Pipeline

All music beds and UI/motion SFX are synthesized deterministically in pure NumPy (zero external sample packs required):

- **Voiceover**: Resampled via `ffmpeg` (`atempo=1.05, aresample=44100`, mono `pcm_s16le`), peak-normalized to `0.86` (`~ -1.3 dBFS`).
- **Music Bed (`music.py`)**: 116 BPM four-bar Rhodes-style harmonic loop (`Am9 -> Fmaj7 -> Cmaj7 -> G6`) with soft kick on beats `0`/`2` and subtle off-beat hi-hat, fading out over the final `0.8s`.
- **Procedural SFX (`sfx.py`)**:
  - `add_whoosh`: `0.24s` smoothed noise sweep (`sin(pi * t / dur)^1.6`) on scene transitions
  - `add_keyclick`: `0.025s` transient click + `1800 Hz` ping for terminal typing & keycaps
  - `add_pop`: `0.085s` upward pitch-swept sine pop (`540 / 620 / 700 / 760 Hz`) for checklists & DM pills
  - `add_stamp`: `0.22s` `165 Hz -> 48 Hz` sub-bass thud + transient impact click
- **Master Bus (`mix.py`)**: Combines `vo_pad * 0.92 + bed * 0.65 + sfx_buf * 0.85` through `tanh` soft-clipping (`drive=1.05, ceiling=0.94`).

---

## QA & Diagnostic Tooling

- **`templates/scripts/sbs_sheet.py`**: Samples 8 frames (`[5.5, 11.8, 18.5, 22.4, 31.8, 36.2, 39.8, 43.4]` by default) and builds a `4x2` (`1440x1280`) JPEG contact sheet for side-by-side visual review.
- **`templates/scripts/reel_qa.py`**: Uniformly samples ~24 rendered frames across `frame_*.jpg` and counts pixels matching `(G > 150) & (G - max(R, B) > 60)` in the bottom-right quadrant (`H/2:, W/2:`). Exits non-zero (`2`) if any sampled frame has `> 25` stray green pixels.

---

## Troubleshooting & Gotchas

### Enclosed Chroma-Green Pockets (`cup_ear` Pose)
Using a border-only flood-fill to remove `#00FF00` leaves bright green triangles trapped inside closed loops (for example, between the raised forearm and neck in `cup_ear`):

<div align="center">
  <img src="./references/sheets/stickers_preview.png" alt="Chroma-key enclosed pocket example on cup_ear pose" width="460" />
</div>

[`templates/scripts/make_stickers.py`](./templates/scripts/make_stickers.py) solves this by applying a **global** green-dominance mask `((g > 125) & ((g - max(r, b)) > 32))`, extracting the largest connected foreground component, despilling boundary pixels (`gg > max(rr, bb) + 10`), and dilating a `15px` white sticker border.

### Cross-Platform Paths in `render_example.py`
`templates/reel/render_example.py` includes Linux container paths (`/working_dir/...` and `/usr/share/fonts/truetype/...`) from its reference run. Update `BASE`, `GEN`, `WORK`, `OUT_DIR`, and `F_*` font constants before running locally on Windows or macOS.

---

## License

Code and documentation are released under the [MIT License](./LICENSE). Reference frames in `references/frames/` and `references/sheets/` are included for style and layout reference.
