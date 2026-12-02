# Pixel_edits Technical Architecture

This document details the implementation internals of every module in `Pixel_edits` (`templates/reel/render_example.py`, `templates/audio/`, and `templates/scripts/`).

---

## 1. Frame Renderer (`templates/reel/render_example.py`)

### Global Configuration & Constants

- **Output Geometry**: `W = 1080`, `H = 1920`, `FPS = 30`, `DURATION = 44.98` (`TOTAL_FRAMES = 1349`).
- **Path Constants** (configure per project):
  - `BASE`: Project root directory.
  - `GEN`: Directory containing 16:9 visual inserts (`doom_home`, `flash_roulette`, `doom_chess`).
  - `WORK`: Working build directory holding `stickers/*.png`, `frames/frame_%05d.jpg`, and `final_audio.wav`.
  - `OUT_DIR`: Destination directory for `cleanyourtv_reel_recreation.mp4`.
- **Fonts**: Loaded once per multiprocessing worker via `load_fonts()` into global `FONTS` dict (21 named font sizes from `21px` to `124px`).

### Core Compositing & Motion Primitives

| Function | Signature / Role |
| :--- | :--- |
| `ease_out_cubic(x)` | `1 - (1 - x)^3` clamped to `[0, 1]`; used for word reveals and stamp slam |
| `ease_out_back(x, s=1.55)` | Overshoot spring curve used for floating card entrances (`s=1.1`) and presenter pose switches (`s=1.4`) |
| `build_paper_bg()` | Vectorized radial gradient from `#EDEAE2` (center `0.5W, 0.42H`) to `#E0DCD2` plus seeded (`seed=42`) Gaussian grain (`sigma=2.2`) |
| `paste_rotated_with_shadow(...)` | Resizes RGBA card, rotates via `BICUBIC` with `expand=True`, synthesizes a `radius=18` blurred drop shadow (`+16px` Y offset, `shadow_alpha=68` default), and composites onto the canvas |
| `make_macos_window(...)` | Wraps any content image inside a `54px` macOS title bar (`#F6F5F2` light or `#1C1F26` dark chrome), 3 traffic lights, centered `LiberationMono-Regular` title, `24px` rounded clip mask, and `2px` border |
| `crop_ken_burns(...)` | Aspect-preserving progressive zoom (`zoom_start -> zoom_end`) with horizontal pan (`pan_x`) |

### Timeline & Scene Dispatch (`render_frame(fidx)`)

`render_frame` maps frame index `fidx` to `t = fidx / 30.0`, draws the persistent header (`draw_header`), dispatches one active scene function, overlays kinetic captions (`draw_kinetic_captions`), and pastes the active presenter pose (`draw_character`):

| Time Range | Scene Function | Content |
| :--- | :--- | :--- |
| `0.00s - 8.25s` | `draw_scene_1a` | Tilted macOS media window + stat badge |
| `8.25s - 13.98s` | `draw_scene_1b` | Dark terminal window with progressive CLI typing and animated bar meters |
| `13.98s - 19.80s` | `draw_scene_2a` | Tilted white setup checklist card (`01`, `02`, `03` + time pill) |
| `19.80s - 24.78s` | `draw_scene_2b` | GitHub repository card + slamming red `"ADS GONE"` rubber stamp |
| `24.78s - 33.25s` | `draw_scene_3` | `@handle` macOS window with Ken Burns motion (`flash_roulette`) |
| `33.25s - 38.48s` | `draw_scene_4` | `@handle` macOS window (`doom_chess`) |
| `38.48s - 40.90s` | `draw_scene_5` | Matte black CTA card (`WHAT WOULD YOU BUILD?`) |
| `40.90s - 44.98s` | `draw_scene_6` | Tilted 3D keycaps (`make_keycap`) + user reply pill + crimson DM pill |

### Presenter Pose Choreography (`draw_character`)

`POSE_EVENTS` defines `(timestamp_sec, pose_name)` transitions across `point_fwd`, `point_up`, `thumbs_up`, and `cup_ear`. On each transition (`dt < 0.24s`), the sticker pops upward by `(1 - ease_out_back(dt / 0.24, s=1.4)) * 26px` while maintaining a continuous `sin(t * 2.8) * 3.5px` breathing bob, anchored at `px = W - 24 - st.width`.

### Multiprocessing & Encode

`mp.Pool(max(2, os.cpu_count() or 2), initializer=init_worker)` renders JPEG frames (`quality=93`, `chunksize=16`) into `FRAMES_DIR`, then invokes:

```text
ffmpeg -y -framerate 30 -i frame_%05d.jpg -i final_audio.wav \
  -c:v libx264 -preset medium -crf 19 -pix_fmt yuv420p \
  -c:a aac -b:a 192k -shortest -movflags +faststart out.mp4
```

---

## 2. Audio Pipeline (`templates/audio/`)

Note: `music.py` and `mix.py` use bare module imports (`from dsp import ...`, `from music import ...`), so run them with `templates/audio` on `PYTHONPATH` (or from inside `templates/audio/`).

### `dsp.py`
- `normalize_peak(sig, target=0.86)`: Scales signal so `max(|sig|) == target`.
- `soft_clip(sig, drive=1.05, ceiling=0.94)`: Smooth saturation via `tanh(sig * drive) * ceiling`.
- `fade_out(sig, sr, sec=0.8)`: Linear gain ramp from `1.0 -> 0.0` across the final `sec` seconds.

### `music.py`
- `render_editorial_bed(total_samples, sr=44100, bpm=116.0)`:
  - **Kick** (even beats `b % 2 == 0`): `0.14s` exponential pitch drop `110 Hz * exp(-26t) + 46 Hz` (`0.24` gain).
  - **Hi-hat** (half-beat off-beats): `0.045s` differentiated Gaussian noise (`exp(-85t) * 0.032`).
  - **Rhodes Chords** (`b % 4 == 0`): Cycles `[Am9, Fmaj7, Cmaj7, G6]` (`CHORDS`), fundamental `0.65` + 2nd harmonic `0.12`, fast attack (`1 - exp(-28t)`) and `exp(-1.15t)` decay (`0.048` gain), followed by `0.8s` fade-out.

### `sfx.py`
- `add_whoosh(buf, sr, t_sec, vol=0.20, dur_s=0.24)`: Moving-average (`18`-tap) smoothed noise shaped by `sin(pi * t / dur_s)^1.6`.
- `add_pop(buf, sr, t_sec, freq=620.0, vol=0.22)`: Pitch-modulated sine burst `freq * (1 + 0.55 * exp(-45t))` with `exp(-42t)` decay.
- `add_stamp(buf, sr, t_sec, vol=0.45)`: `0.22s` sub-bass pitch drop `165 * exp(-28t) + 48 Hz` layered with `exp(-90t)` transient noise burst.
- `add_keyclick(buf, sr, t_sec, vol=0.14)`: `0.025s` noise transient (`exp(-190t)`) + `1800 Hz` resonant ping (`exp(-160t) * 0.4`).

### `mix.py`
- `build_mix(vo_wav, out_wav, tempo=1.05, whooshes=(), pops=(), stamps=(), clicks=())`:
  1. Speed-adjusts and resamples `vo_wav` to `44.1 kHz` mono PCM via `ffmpeg` (`tmp_vo = out_wav + ".vo_fast.wav"`).
  2. Pads `0.45s` tail silence and normalizes VO to `0.86`.
  3. Renders `116 BPM` bed and layers all cue tuples onto `sfx_buf`.
  4. Sums `vo_pad * 0.92 + bed * 0.65 + sfx_buf * 0.85` through `soft_clip()` and writes 16-bit PCM WAV.

---

## 3. Utility & QA Scripts (`templates/scripts/`)

### `make_stickers.py`
```bash
python3 templates/scripts/make_stickers.py <input_green_screen.jpg> <output_sticker.png>
```
1. Computes global green mask `(g > 125) & ((g - max(r, b)) > 32)` and dilates once with a `5x5` ellipse kernel.
2. Keeps only the largest 8-connected foreground component (`cv2.connectedComponentsWithStats`).
3. Despills a 2-iteration foreground border band where `G > max(R, B) + 10` by clamping `G = max(R, B)`.
4. Crops tight to foreground bounds with `pad = outline_px + 18` (`outline_px = 15` default), dilates an elliptical `31x31` white border, smooths with `3x3` Gaussian blur + contrast curve, and writes 4-channel RGBA PNG.

### `align_vo.py`
```bash
python3 templates/scripts/align_vo.py <voiceover.wav>
```
Computes RMS energy in `20ms` (`win_sec=0.02`) non-overlapping windows. Splits speech segments whenever `rms < 0.015` persists for `>= 9` consecutive windows (`180ms` silence) and prints exact `(start, end, length)` timestamps.

### `sbs_sheet.py`
```bash
python3 templates/scripts/sbs_sheet.py <frames_dir> <out_sheet.jpg>
```
Reads `frame_%05d.jpg` at timestamps `[5.5, 11.8, 18.5, 22.4, 31.8, 36.2, 39.8, 43.4]` (`fps=30`), resizes each to `360x640`, and tiles a `4x2` JPEG (`1440x1280`, `quality=90`).

### `reel_qa.py`
```bash
python3 templates/scripts/reel_qa.py <frames_dir>
```
Samples ~24 frames across `frame_*.jpg` and checks the bottom-right quadrant (`H/2:, W/2:`) for chroma-green pixels (`(qg > 150) & ((qg - max(qr, qb)) > 60)`). Returns exit code `0` if clean or `2` if any sampled frame exceeds `25` stray green pixels.
