import os
import math
import subprocess
import multiprocessing as mp
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

BASE = "/working_dir/c_45ea816eb49609f1"
GEN = os.path.join(BASE, "user_uploaded_files/ttl=63d/tool_generated")
WORK = os.path.join(BASE, "reel_build")
OUT_DIR = os.path.join(BASE, "artifacts/file_generation/ttl=63d/output")
os.makedirs(OUT_DIR, exist_ok=True)
FRAMES_DIR = os.path.join(WORK, "frames")
os.makedirs(FRAMES_DIR, exist_ok=True)

W, H = 1080, 1920
FPS = 30
DURATION = 44.98
TOTAL_FRAMES = int(round(DURATION * FPS))

# Colors matching @prodmanai editorial paper aesthetic
BG_CENTER = np.array([237, 234, 226], dtype=np.float32)  # #EDEAE2
BG_EDGE = np.array([224, 220, 210], dtype=np.float32)    # #E0DCD2
INK_BLACK = (22, 21, 19)
INK_MUTED = (118, 114, 106)
RED_ACCENT = (217, 45, 32)       # #D92D20
CARD_WHITE = (255, 255, 255)
CARD_BLACK = (18, 18, 20)
TERM_BG = (17, 19, 24)
TERM_HEADER = (28, 31, 38)
TERM_GREEN = (74, 222, 128)
TERM_CYAN = (96, 165, 250)
TERM_AMBER = (251, 191, 36)

# Fonts
F_SANS_BOLD = "/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf"
F_SANS_REG = "/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf"
F_SERIF_BIT = "/usr/share/fonts/truetype/liberation2/LiberationSerif-BoldItalic.ttf"
F_MONO_BOLD = "/usr/share/fonts/truetype/liberation2/LiberationMono-Bold.ttf"
F_MONO_REG = "/usr/share/fonts/truetype/liberation2/LiberationMono-Regular.ttf"

def load_fonts():
    return {
        "hdr_left": ImageFont.truetype(F_MONO_BOLD, 25),
        "hdr_right": ImageFont.truetype(F_MONO_BOLD, 25),
        "win_title": ImageFont.truetype(F_MONO_REG, 22),
        "cap_sans": ImageFont.truetype(F_SANS_BOLD, 56),
        "cap_serif": ImageFont.truetype(F_SERIF_BIT, 64),
        "card_title": ImageFont.truetype(F_SANS_BOLD, 38),
        "card_sub": ImageFont.truetype(F_MONO_BOLD, 22),
        "step_num": ImageFont.truetype(F_SERIF_BIT, 54),
        "step_txt": ImageFont.truetype(F_SANS_BOLD, 36),
        "term_md": ImageFont.truetype(F_MONO_REG, 24),
        "term_bd": ImageFont.truetype(F_MONO_BOLD, 25),
        "term_sm": ImageFont.truetype(F_MONO_REG, 21),
        "cta_big": ImageFont.truetype(F_SANS_BOLD, 74),
        "cta_sub": ImageFont.truetype(F_SERIF_BIT, 46),
        "keycap": ImageFont.truetype(F_SANS_BOLD, 124),
        "pill_bd": ImageFont.truetype(F_SANS_BOLD, 31),
        "pill_tag": ImageFont.truetype(F_MONO_BOLD, 23),
        "stamp": ImageFont.truetype(F_SANS_BOLD, 72),
        "badge_sm": ImageFont.truetype(F_MONO_BOLD, 22),
        "overlay_txt": ImageFont.truetype(F_SANS_BOLD, 28),
    }

def ease_out_cubic(x):
    x = max(0.0, min(1.0, x))
    return 1.0 - (1.0 - x) ** 3

def ease_out_back(x, s=1.55):
    x = max(0.0, min(1.0, x))
    t = x - 1.0
    return 1.0 + (s + 1.0) * (t ** 3) + s * (t ** 2)

def build_paper_bg():
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    nx = (xx - W * 0.5) / (W * 0.65)
    ny = (yy - H * 0.42) / (H * 0.65)
    dist = np.clip(np.sqrt(nx * nx + ny * ny), 0.0, 1.3)
    vig = np.clip((dist - 0.25) / 1.05, 0.0, 1.0) ** 1.6
    bg = BG_CENTER[None, None, :] * (1.0 - vig[:, :, None]) + BG_EDGE[None, None, :] * vig[:, :, None]
    rng = np.random.default_rng(42)
    grain = rng.normal(0.0, 2.2, (H, W, 1)).astype(np.float32)
    bg = np.clip(bg + grain, 0, 255).astype(np.uint8)
    return Image.fromarray(bg, "RGB")

def paste_rotated_with_shadow(base_img, card_rgba, cx, cy, angle_deg, scale=1.0, shadow_alpha=68):
    if scale != 1.0:
        nw = max(2, int(card_rgba.width * scale))
        nh = max(2, int(card_rgba.height * scale))
        card_rgba = card_rgba.resize((nw, nh), Image.Resampling.LANCZOS)

    # Rotate with expand
    rot = card_rgba.rotate(angle_deg, resample=Image.Resampling.BICUBIC, expand=True)

    # Create soft drop shadow from alpha
    pad = 42
    sw, sh = rot.width + pad * 2, rot.height + pad * 2
    sh_alpha = Image.new("L", (sw, sh), 0)
    sh_alpha.paste(rot.split()[3], (pad, pad))
    sh_alpha = sh_alpha.filter(ImageFilter.GaussianBlur(radius=18))
    sh_arr = (np.array(sh_alpha, dtype=np.float32) * (shadow_alpha / 255.0)).astype(np.uint8)
    shadow = Image.new("RGBA", (sw, sh), (20, 18, 15, 0))
    shadow.putalpha(Image.fromarray(sh_arr, "L"))

    px = int(cx - sw / 2)
    py = int(cy - sh / 2) + 16
    base_img.paste(shadow, (px, py), shadow)
    base_img.paste(rot, (int(cx - rot.width / 2), int(cy - rot.height / 2)), rot)

def rounded_rect_mask(w, h, r):
    m = Image.new("L", (w, h), 0)
    d = ImageDraw.Draw(m)
    d.rounded_rectangle([0, 0, w - 1, h - 1], radius=r, fill=255)
    return m

def make_macos_window(title, content_img, width=900, header_h=54, radius=24, dark_chrome=False):
    ch = content_img.height
    cw = content_img.width
    if cw != width:
        ch = int(ch * (width / cw))
        content_img = content_img.resize((width, ch), Image.Resampling.LANCZOS)
    total_h = header_h + ch
    win = Image.new("RGBA", (width, total_h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(win)
    bg_col = TERM_HEADER if dark_chrome else (246, 245, 242)
    txt_col = (180, 185, 195) if dark_chrome else (110, 106, 98)
    border_col = (55, 60, 72, 255) if dark_chrome else (210, 206, 198, 255)

    draw.rounded_rectangle([0, 0, width - 1, total_h - 1], radius=radius, fill=bg_col)
    win.paste(content_img, (0, header_h))

    # Traffic lights
    dots = [(255, 95, 86), (255, 189, 46), (39, 201, 63)]
    for i, col in enumerate(dots):
        dx = 26 + i * 26
        dy = header_h // 2
        draw.ellipse([dx - 7, dy - 7, dx + 7, dy + 7], fill=col)

    # Title centered
    tw = draw.textlength(title, font=FONTS["win_title"])
    draw.text(((width - tw) / 2, (header_h - 24) / 2), title, font=FONTS["win_title"], fill=txt_col)

    # Apply rounded clip mask
    mask = rounded_rect_mask(width, total_h, radius)
    win.putalpha(mask)

    # Crisp outer 2px border
    bdraw = ImageDraw.Draw(win)
    bdraw.rounded_rectangle([1, 1, width - 2, total_h - 2], radius=radius, outline=border_col, width=2)
    return win

def crop_ken_burns(img_rgb, out_w, out_h, progress, zoom_start=1.0, zoom_end=1.08, pan_x=0.0):
    iw, ih = img_rgb.size
    z = zoom_start + (zoom_end - zoom_start) * progress
    target_ar = out_w / out_h
    src_ar = iw / ih
    if src_ar > target_ar:
        base_h = ih
        base_w = ih * target_ar
    else:
        base_w = iw
        base_h = iw / target_ar
    cw = base_w / z
    ch = base_h / z
    cx = iw * 0.5 + pan_x * (iw - cw) * 0.35 * progress
    cy = ih * 0.5
    x0 = max(0, min(iw - cw, cx - cw / 2))
    y0 = max(0, min(ih - ch, cy - ch / 2))
    cropped = img_rgb.crop((x0, y0, x0 + cw, y0 + ch))
    return cropped.resize((out_w, out_h), Image.Resampling.LANCZOS)

# Speech-synced kinetic captions:
# Each entry: (t_start, t_end, list of (word, is_red_serif))
CAPTIONS = [
    (0.00, 1.95, [("People", False), ("are", False), ("hacking", False), ("their", False), ("TVs", True)]),
    (1.95, 3.98, [("with", False), ("Claude Code", True), ("right", False), ("now,", False), ("and", False), ("one", False), ("guy", False), ("took", False), ("it", False), ("way", False), ("too", False), ("far.", True)]),
    (4.51, 7.75, [("CleanYourTV", True), ("hit", False), ("34,000", True), ("GitHub", False), ("stars", False), ("in", False), ("8 days.", True)]),
    (8.27, 10.70, [("One", False), ("prompt", True), ("connected", False), ("over", False), ("Wi-Fi,", False)]),
    (10.70, 13.60, [("and", False), ("it", False), ("deleted", False), ("25", True), ("bloatware", False), ("apps,", False), ("ads,", False), ("and", False), ("trackers.", True)]),
    (14.00, 16.40, [("Turn", False), ("on", False), ("developer", True), ("mode", True), ("on", False), ("the", False), ("TV,", False)]),
    (16.40, 19.45, [("same", False), ("Wi-Fi", True), ("as", False), ("your", False), ("laptop.", False), ("About", False), ("15 min.", True)]),
    (19.83, 21.80, [("Works", False), ("on", False), ("about", False), ("300", True), ("TV", False), ("models,", False)]),
    (21.80, 24.40, [("wipes", False), ("every", False), ("ad,", True), ("and", False), ("one", False), ("line", True), ("restores", False), ("everything.", False)]),
    (24.80, 26.40, [("Then", False), ("Kevin", True), ("went", False), ("off", False), ("the", False), ("rails.", True)]),
    (26.69, 29.90, [("Rebuilt", False), ("his", False), ("TV,", False), ("added", False), ("custom", False), ("screens", False), ("from", False), ("Reverse-Flash,", True)]),
    (29.90, 32.85, [("and", False), ("coded", False), ("a", False), ("movie", True), ("roulette", True), ("carousel.", False)]),
    (33.28, 35.50, [("And", False), ("just", False), ("when", False), ("you", False), ("thought", False), ("he", False), ("was", False), ("done,", True)]),
    (35.50, 38.20, [("he", False), ("turned", False), ("his", False), ("TV", False), ("into", False), ("playable", False), ("chess.", True)]),
    (38.51, 40.70, [("One", False), ("prompt", True), ("to", False), ("start.", False), ("What", False), ("would", False), ("you", True), ("build?", False)]),
    (40.93, 44.80, [("Comment", False), ("TV", True), ("and", False), ("I'll", False), ("DM", True), ("you", False), ("the", False), ("repo", False), ("+", False), ("steps.", True)]),
]

def draw_kinetic_captions(canvas, t):
    active = None
    for ts, te, words in CAPTIONS:
        if ts <= t <= te + 0.08:
            active = (ts, te, words)
            break
    if not active:
        return
    ts, te, words = active
    draw = ImageDraw.Draw(canvas, "RGBA")
    n = len(words)
    span = max(0.35, (te - ts) * 0.88)
    per_word = span / max(1, n)

    # Word-wrap into lines of max_w = 570px (leaves plenty of room for bottom-right character)
    max_w = 570
    x0 = 64
    y0 = 1150
    lines = []
    cur_line = []
    cur_w = 0
    space_w = 18

    for idx, (word, is_red) in enumerate(words):
        font = FONTS["cap_serif"] if is_red else FONTS["cap_sans"]
        ww = draw.textlength(word, font=font)
        if cur_line and cur_w + space_w + ww > max_w:
            lines.append(cur_line)
            cur_line = [(idx, word, is_red, font, ww)]
            cur_w = ww
        else:
            if cur_line:
                cur_w += space_w
            cur_line.append((idx, word, is_red, font, ww))
            cur_w += ww
    if cur_line:
        lines.append(cur_line)

    line_h = 78
    for li, line in enumerate(lines):
        cx = x0
        cy = y0 + li * line_h
        for idx, word, is_red, font, ww in line:
            wt = (t - (ts + idx * per_word)) / 0.16
            if wt <= 0:
                cx += ww + space_w
                continue
            p = ease_out_cubic(wt)
            alpha = int(255 * p)
            dy = int((1.0 - p) * 16)
            col = (*RED_ACCENT, alpha) if is_red else (*INK_BLACK, alpha)
            y_adj = cy - 4 if is_red else cy
            draw.text((cx, y_adj + dy), word, font=font, fill=col)
            cx += ww + space_w

def draw_header(canvas, t):
    draw = ImageDraw.Draw(canvas, "RGBA")
    if t < 8.25:
        sec = "01 • THE TREND"
        val = int(1200 + (34210 - 1200) * ease_out_cubic(min(1.0, t / 5.5)))
        r_lbl, r_val = "CLEANYOURTV", f"• {val:,}"
    elif t < 13.98:
        sec = "01 • THE TREND"
        val = int(25 * ease_out_cubic(min(1.0, (t - 8.5) / 3.8)))
        r_lbl, r_val = "APPS REMOVED", f"{val}"
    elif t < 19.80:
        sec = "02 • DO YOURS"
        r_lbl, r_val = "SETUP", "~15 MIN"
    elif t < 24.78:
        sec = "02 • DO YOURS"
        r_lbl, r_val = "TV MODELS", "300"
    elif t < 29.90:
        sec = "03 • TOO FAR"
        r_lbl, r_val = "KEVIN'S BUILD", "2"
    elif t < 33.25:
        sec = "03 • TOO FAR"
        r_lbl, r_val = "KEVIN'S BUILD", "4"
    elif t < 38.48:
        sec = "04 • THE END BOSS"
        r_lbl, r_val = "KEVIN'S BUILD", "5"
    elif t < 40.90:
        sec = "05 • YOURS"
        r_lbl, r_val = "NEXT BUILD", "YOURS"
    else:
        sec = "06 • GET IT"
        r_lbl, r_val = "KEYWORD", "TV"

    y_bar = 88
    # Red dot
    draw.ellipse([58, y_bar + 6, 74, y_bar + 22], fill=(*RED_ACCENT, 255))
    draw.text((88, y_bar), sec, font=FONTS["hdr_left"], fill=(*INK_BLACK, 255))

    # Right stat tag
    vw = draw.textlength(r_val, font=FONTS["hdr_right"])
    lw = draw.textlength(r_lbl + " ", font=FONTS["hdr_right"])
    rx = W - 58 - vw
    draw.text((rx - lw, y_bar), r_lbl, font=FONTS["hdr_right"], fill=(*INK_MUTED, 255))
    draw.text((rx, y_bar), r_val, font=FONTS["hdr_right"], fill=(*RED_ACCENT, 255))

    # Hairline divider
    draw.line([58, 138, W - 58, 138], fill=(28, 27, 24, 34), width=2)

def draw_scene_1a(canvas, t):
    # Tilted @ikevinadams TV window + caption box + GitHub star pill at t >= 4.51
    local = t
    enter = ease_out_back(min(1.0, local / 0.35), s=1.1)
    kb_p = min(1.0, local / 8.25)
    tv_crop = crop_ken_burns(TV_IMGS["doom_home"], 880, 560, kb_p, 1.0, 1.09, pan_x=0.15)
    # Add crisp white TikTok/IG creator caption box inside footage
    td = ImageDraw.Draw(tv_crop)
    box_txt = "HELP!! I CANT STOP VIBECODING MY TV"
    bw = td.textlength(box_txt, font=FONTS["overlay_txt"]) + 40
    bx = (880 - bw) / 2
    td.rounded_rectangle([bx, 42, bx + bw, 98], radius=12, fill=(255, 255, 255))
    td.text((bx + 20, 54), box_txt, font=FONTS["overlay_txt"], fill=(18, 18, 20))

    win = make_macos_window("@ikevinadams on instagram", tv_crop, width=880, dark_chrome=False)
    cy = 600 + int((1.0 - enter) * 110)
    paste_rotated_with_shadow(canvas, win, W * 0.5, cy, angle_deg=-2.4, scale=0.94 + 0.06 * min(1.0, enter))

    # GitHub star callout pill pops in at t >= 4.51
    if t >= 4.51:
        sp = ease_out_back(min(1.0, (t - 4.51) / 0.30), s=1.4)
        pill = Image.new("RGBA", (540, 86), (0, 0, 0, 0))
        pd = ImageDraw.Draw(pill)
        pd.rounded_rectangle([0, 0, 539, 85], radius=20, fill=(255, 255, 255, 255), outline=(215, 210, 202, 255), width=2)
        pd.ellipse([24, 30, 44, 50], fill=(*RED_ACCENT, 255))
        pd.text((62, 26), "Gathin23/cleanyourtv", font=FONTS["pill_tag"], fill=(*INK_BLACK, 255))
        pd.text((372, 24), "34,210", font=FONTS["pill_bd"], fill=(*RED_ACCENT, 255))
        paste_rotated_with_shadow(canvas, pill, 355, 920, angle_deg=1.8, scale=0.72 + 0.28 * sp, shadow_alpha=52)

def draw_scene_1b(canvas, t):
    # Tilted dark Claude Code terminal (@nick_saraev on instagram)
    local = t - 8.25
    enter = ease_out_back(min(1.0, local / 0.32), s=1.1)
    term = Image.new("RGB", (880, 575), TERM_BG)
    d = ImageDraw.Draw(term)

    # Terminal top bar prompt
    d.text((30, 24), "claude -- parents-tv", font=FONTS["term_bd"], fill=(226, 232, 240))
    d.line([30, 62, 850, 62], fill=(45, 50, 62), width=2)

    lines = [
        (0.15, "$ arp -a | grep smart-tv", TERM_CYAN),
        (0.65, "  living-room-tv.lan (192.168.1.42) [ether]", (156, 163, 175)),
        (1.15, "$ adb connect 192.168.1.42:5555", TERM_CYAN),
        (1.65, "  connected to 192.168.1.42:5555", TERM_GREEN),
        (2.15, "> Claude Code: scanning bloatware & ad packages...", TERM_AMBER),
    ]
    y = 84
    for delay, txt, col in lines:
        if local >= delay:
            chars = int(min(len(txt), (local - delay) * 58))
            d.text((30, y), txt[:chars], font=FONTS["term_sm"], fill=col)
        y += 40

    # Animated progress bars for bloatware / ads / tracking
    if local >= 2.55:
        bp = min(1.0, (local - 2.55) / 2.2)
        bars = [
            ("bloatware apps", 14, int(14 * min(1.0, bp * 1.15)), RED_ACCENT),
            ("sponsored ads", 7, int(7 * min(1.0, max(0.0, bp - 0.15) * 1.25)), RED_ACCENT),
            ("tracking", 4, int(4 * min(1.0, max(0.0, bp - 0.30) * 1.45)), RED_ACCENT),
        ]
        by = 308
        for lbl, tot, cur, col in bars:
            d.text((30, by), lbl, font=FONTS["term_md"], fill=(235, 238, 244))
            # Track
            bx0, bx1 = 290, 725
            d.rounded_rectangle([bx0, by + 6, bx1, by + 26], radius=8, fill=(38, 43, 55))
            fw = int((bx1 - bx0) * (cur / tot))
            if fw > 6:
                d.rounded_rectangle([bx0, by + 6, bx0 + fw, by + 26], radius=8, fill=col)
            d.text((748, by), f"{cur}/{tot}", font=FONTS["term_bd"], fill=TERM_GREEN if cur == tot else (220, 224, 232))
            by += 58

    if local >= 4.4:
        d.rounded_rectangle([30, 492, 850, 546], radius=12, fill=(22, 46, 34), outline=TERM_GREEN, width=2)
        d.text((54, 506), "DONE  25 packages removed. Zero ads left.", font=FONTS["term_bd"], fill=TERM_GREEN)

    win = make_macos_window("@nick_saraev on instagram", term, width=880, dark_chrome=True)
    cy = 600 + int((1.0 - enter) * 100)
    paste_rotated_with_shadow(canvas, win, W * 0.5, cy, angle_deg=2.1, scale=0.94 + 0.06 * min(1.0, enter))

def draw_scene_2a(canvas, t):
    # Tilted white setup steps card
    local = t - 13.98
    enter = ease_out_back(min(1.0, local / 0.32), s=1.1)
    cw, ch = 860, 590
    card = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    d = ImageDraw.Draw(card)
    d.rounded_rectangle([0, 0, cw - 1, ch - 1], radius=30, fill=(*CARD_WHITE, 255), outline=(218, 214, 206, 255), width=2)

    d.text((54, 46), "HOW TO DO YOURS", font=FONTS["card_sub"], fill=(*RED_ACCENT, 255))
    d.line([54, 88, cw - 54, 88], fill=(230, 226, 218, 255), width=2)

    steps = [
        (0.35, "01", "developer mode on the TV"),
        (2.15, "02", "same Wi-Fi as your laptop"),
        (3.85, "03", "run one Claude Code prompt"),
    ]
    sy = 128
    for delay, num, txt in steps:
        if local >= delay:
            sp = ease_out_cubic(min(1.0, (local - delay) / 0.25))
            al = int(255 * sp)
            dx = int((1.0 - sp) * 28)
            d.text((54 + dx, sy - 8), num, font=FONTS["step_num"], fill=(*RED_ACCENT, al))
            d.text((146 + dx, sy + 2), txt, font=FONTS["step_txt"], fill=(*INK_BLACK, al))
            d.line([54, sy + 80, cw - 54, sy + 80], fill=(238, 235, 228, al), width=2)
        sy += 116

    if local >= 4.2:
        d.rounded_rectangle([54, 492, 410, 546], radius=14, fill=(246, 243, 237, 255))
        d.text((76, 506), "TOTAL SETUP: ~15 MIN", font=FONTS["card_sub"], fill=(*INK_BLACK, 255))

    cy = 605 + int((1.0 - enter) * 100)
    paste_rotated_with_shadow(canvas, card, W * 0.5, cy, angle_deg=-2.1, scale=0.94 + 0.06 * min(1.0, enter))

def draw_scene_2b(canvas, t):
    # Tilted GitHub repo window + slamming "ADS GONE" red stamp at t >= 21.80
    local = t - 19.80
    enter = ease_out_back(min(1.0, local / 0.30), s=1.1)
    gh = Image.new("RGB", (880, 560), (255, 255, 255))
    d = ImageDraw.Draw(gh)

    # GitHub top bar
    d.rectangle([0, 0, 880, 84], fill=(246, 248, 250))
    d.line([0, 84, 880, 84], fill=(216, 222, 228), width=2)
    d.text((34, 26), "Gathin23 / cleanyourtv", font=FONTS["card_title"], fill=(15, 23, 42))
    d.rounded_rectangle([670, 20, 846, 64], radius=10, fill=(255, 255, 255), outline=(208, 215, 222), width=2)
    d.text((692, 30), "Star  34.2k", font=FONTS["badge_sm"], fill=(36, 41, 47))

    # Repo stats & supported models
    d.text((36, 114), "README.md", font=FONTS["card_sub"], fill=INK_MUTED)
    d.text((36, 152), "Remove ads & bloat from 300+ smart TV models", font=FONTS["step_txt"], fill=INK_BLACK)

    # Metric boxes
    metrics = [("300+", "TV MODELS"), ("~15m", "SETUP TIME"), ("1 LINE", "FULL RESTORE")]
    for i, (big, sub) in enumerate(metrics):
        mx = 36 + i * 276
        d.rounded_rectangle([mx, 226, mx + 256, 356], radius=16, fill=(248, 246, 241), outline=(225, 221, 212), width=2)
        d.text((mx + 26, 246), big, font=FONTS["step_num"], fill=RED_ACCENT if i == 0 else INK_BLACK)
        d.text((mx + 26, 314), sub, font=FONTS["badge_sm"], fill=INK_MUTED)

    # One-line restore code block
    d.rounded_rectangle([36, 392, 844, 514], radius=14, fill=(18, 22, 28))
    d.text((60, 414), "# restore every factory app in one command", font=FONTS["term_sm"], fill=(130, 142, 158))
    d.text((60, 456), "$ ./cleanyourtv.sh --restore-all", font=FONTS["term_bd"], fill=TERM_GREEN)

    win = make_macos_window("github.com/Gathin23/cleanyourtv", gh, width=880, dark_chrome=False)
    cy = 600 + int((1.0 - enter) * 100)
    paste_rotated_with_shadow(canvas, win, W * 0.5, cy, angle_deg=2.2, scale=0.94 + 0.06 * min(1.0, enter))

    # Slamming red-bordered "ADS GONE" stamp at t >= 21.80
    if t >= 21.80:
        sp = min(1.0, (t - 21.80) / 0.16)
        sc = 2.1 - 1.1 * ease_out_cubic(sp)
        stamp = Image.new("RGBA", (470, 136), (0, 0, 0, 0))
        sd = ImageDraw.Draw(stamp)
        sd.rounded_rectangle([6, 6, 463, 129], radius=16, fill=(255, 248, 246, 232), outline=(*RED_ACCENT, 255), width=9)
        tw = sd.textlength("ADS GONE", font=FONTS["stamp"])
        sd.text(((470 - tw) / 2, 24), "ADS GONE", font=FONTS["stamp"], fill=(*RED_ACCENT, 255))
        paste_rotated_with_shadow(canvas, stamp, W * 0.52, 650, angle_deg=-11.5, scale=sc, shadow_alpha=45)

def draw_scene_3(canvas, t):
    # Tilted @ikevinadams movie roulette / custom Flash TV UI
    local = t - 24.78
    enter = ease_out_back(min(1.0, local / 0.30), s=1.1)
    kb_p = min(1.0, local / 8.47)
    tv_crop = crop_ken_burns(TV_IMGS["flash_roulette"], 880, 560, kb_p, 1.0, 1.10, pan_x=-0.12)
    td = ImageDraw.Draw(tv_crop)
    tag = "KEVIN'S BUILD 02 // CUSTOM UI" if t < 29.90 else "KEVIN'S BUILD 04 // MOVIE ROULETTE"
    bw = td.textlength(tag, font=FONTS["badge_sm"]) + 36
    td.rounded_rectangle([28, 28, 28 + bw, 74], radius=10, fill=(18, 18, 22))
    td.text((46, 39), tag, font=FONTS["badge_sm"], fill=(255, 255, 255))

    win = make_macos_window("@ikevinadams on instagram", tv_crop, width=880, dark_chrome=False)
    cy = 600 + int((1.0 - enter) * 100)
    ang = -2.3 if t < 29.90 else 2.1
    paste_rotated_with_shadow(canvas, win, W * 0.5, cy, angle_deg=ang, scale=0.94 + 0.06 * min(1.0, enter))

def draw_scene_4(canvas, t):
    # Tilted @ikevinadams playable emerald 3D chess TV
    local = t - 33.25
    enter = ease_out_back(min(1.0, local / 0.30), s=1.1)
    kb_p = min(1.0, local / 5.23)
    tv_crop = crop_ken_burns(TV_IMGS["doom_chess"], 880, 560, kb_p, 1.0, 1.11, pan_x=0.10)
    td = ImageDraw.Draw(tv_crop)
    tag = "THE END BOSS // PLAYABLE TV CHESS"
    bw = td.textlength(tag, font=FONTS["badge_sm"]) + 36
    td.rounded_rectangle([28, 28, 28 + bw, 74], radius=10, fill=RED_ACCENT)
    td.text((46, 39), tag, font=FONTS["badge_sm"], fill=(255, 255, 255))

    win = make_macos_window("@ikevinadams on instagram", tv_crop, width=880, dark_chrome=False)
    cy = 600 + int((1.0 - enter) * 100)
    paste_rotated_with_shadow(canvas, win, W * 0.5, cy, angle_deg=-2.2, scale=0.94 + 0.06 * min(1.0, enter))

def draw_scene_5(canvas, t):
    # Large tilted black card: "WHAT WOULD YOU BUILD?" + red italic "one prompt to start"
    local = t - 38.48
    enter = ease_out_back(min(1.0, local / 0.28), s=1.2)
    cw, ch = 860, 540
    card = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    d = ImageDraw.Draw(card)
    d.rounded_rectangle([0, 0, cw - 1, ch - 1], radius=34, fill=(*CARD_BLACK, 255))

    l1 = "WHAT WOULD"
    l2 = "YOU BUILD?"
    sub = "one prompt to start"
    w1 = d.textlength(l1, font=FONTS["cta_big"])
    w2 = d.textlength(l2, font=FONTS["cta_big"])
    ws = d.textlength(sub, font=FONTS["cta_sub"])
    d.text(((cw - w1) / 2, 118), l1, font=FONTS["cta_big"], fill=(255, 255, 255, 255))
    d.text(((cw - w2) / 2, 212), l2, font=FONTS["cta_big"], fill=(255, 255, 255, 255))
    d.text(((cw - ws) / 2, 344), sub, font=FONTS["cta_sub"], fill=(*RED_ACCENT, 255))

    paste_rotated_with_shadow(canvas, card, W * 0.5, 610, angle_deg=-2.3, scale=0.88 + 0.12 * enter, shadow_alpha=78)

def make_keycap(letter, bg_col, txt_col, rim_col):
    sz = 230
    kc = Image.new("RGBA", (sz, sz), (0, 0, 0, 0))
    d = ImageDraw.Draw(kc)
    # 3D bottom lip
    d.rounded_rectangle([4, 18, sz - 5, sz - 5], radius=36, fill=rim_col)
    # Top face
    d.rounded_rectangle([4, 4, sz - 5, sz - 22], radius=36, fill=bg_col)
    tw = d.textlength(letter, font=FONTS["keycap"])
    d.text(((sz - tw) / 2, 32), letter, font=FONTS["keycap"], fill=txt_col)
    return kc

def draw_scene_6(canvas, t):
    # Red 'T' + White 'V' keycap tiles + simulated DM chat pills
    local = t - 40.90
    # Keycap T
    if local >= 0.08:
        pt = ease_out_back(min(1.0, (local - 0.08) / 0.28), s=1.6)
        kt = make_keycap("T", (*RED_ACCENT, 255), (255, 255, 255, 255), (168, 28, 18, 255))
        paste_rotated_with_shadow(canvas, kt, 405, 450, angle_deg=-5.5, scale=0.45 + 0.55 * pt, shadow_alpha=65)
    # Keycap V
    if local >= 0.28:
        pv = ease_out_back(min(1.0, (local - 0.28) / 0.28), s=1.6)
        kv = make_keycap("V", (255, 255, 255, 255), (*INK_BLACK, 255), (210, 206, 198, 255))
        paste_rotated_with_shadow(canvas, kv, 675, 468, angle_deg=4.5, scale=0.45 + 0.55 * pv, shadow_alpha=65)

    # Dark pill: "you  TV"
    if local >= 0.95:
        p1 = ease_out_back(min(1.0, (local - 0.95) / 0.26), s=1.35)
        pill1 = Image.new("RGBA", (270, 82), (0, 0, 0, 0))
        d1 = ImageDraw.Draw(pill1)
        d1.rounded_rectangle([0, 0, 269, 81], radius=41, fill=(24, 24, 27, 255))
        d1.text((40, 28), "you", font=FONTS["pill_tag"], fill=(161, 161, 170, 255))
        d1.text((132, 22), "TV", font=FONTS["pill_bd"], fill=(255, 255, 255, 255))
        paste_rotated_with_shadow(canvas, pill1, 310, 710, angle_deg=-1.8, scale=0.65 + 0.35 * p1, shadow_alpha=52)

    # Red pill: "DM sent you the repo + steps"
    if local >= 1.55:
        p2 = ease_out_back(min(1.0, (local - 1.55) / 0.28), s=1.35)
        pill2 = Image.new("RGBA", (660, 88), (0, 0, 0, 0))
        d2 = ImageDraw.Draw(pill2)
        d2.rounded_rectangle([0, 0, 659, 87], radius=44, fill=(*RED_ACCENT, 255))
        d2.text((40, 25), "DM sent you the repo + steps  OK", font=FONTS["pill_bd"], fill=(255, 255, 255, 255))
        paste_rotated_with_shadow(canvas, pill2, 540, 835, angle_deg=1.5, scale=0.65 + 0.35 * p2, shadow_alpha=56)

# Pose schedule: (start_time, pose_name)
POSE_EVENTS = [
    (0.00, "point_fwd"),
    (8.25, "point_up"),
    (13.98, "point_up"),
    (19.80, "thumbs_up"),
    (21.80, "point_fwd"),
    (24.78, "point_fwd"),
    (28.50, "point_up"),
    (31.20, "cup_ear"),
    (35.80, "point_fwd"),
    (38.48, "point_fwd"),
    (40.90, "point_up"),
]

def draw_character(canvas, t):
    pose = "point_fwd"
    t_change = 0.0
    for ts, pn in POSE_EVENTS:
        if t >= ts:
            pose = pn
            t_change = ts
    st = STICKERS[pose]
    # Lively pop bounce on pose change
    dt = t - t_change
    bounce = 0.0
    if dt < 0.24:
        bounce = (1.0 - ease_out_back(dt / 0.24, s=1.4)) * 26.0
    # Subtle idle breathing bob
    idle = math.sin(t * 2.8) * 3.5

    # Anchor bottom-right with 24px right-edge safe-zone margin
    px = W - 24 - st.width
    py = int(H - st.height + 16 + bounce + idle)
    canvas.paste(st, (px, py), st)

# Globals initialized per worker
BG_IMG = None
FONTS = None
STICKERS = None
TV_IMGS = None

def init_worker():
    global BG_IMG, FONTS, STICKERS, TV_IMGS
    BG_IMG = build_paper_bg()
    FONTS = load_fonts()
    STICKERS = {}
    target_h = 620
    for name in ["point_fwd", "point_up", "thumbs_up", "cup_ear"]:
        im = Image.open(os.path.join(WORK, "stickers", f"{name}.png")).convert("RGBA")
        scale = target_h / im.height
        nw = int(im.width * scale)
        STICKERS[name] = im.resize((nw, target_h), Image.Resampling.LANCZOS)
    TV_IMGS = {
        "doom_home": Image.open(os.path.join(GEN, "watermarked_img_9503118273403988894.jpg")).convert("RGB"),
        "flash_roulette": Image.open(os.path.join(GEN, "watermarked_img_49549962561761286.jpg")).convert("RGB"),
        "doom_chess": Image.open(os.path.join(GEN, "watermarked_img_14533883057033327524.jpg")).convert("RGB"),
    }

def render_frame(fidx):
    t = fidx / FPS
    canvas = BG_IMG.copy()
    draw_header(canvas, t)

    if t < 8.25:
        draw_scene_1a(canvas, t)
    elif t < 13.98:
        draw_scene_1b(canvas, t)
    elif t < 19.80:
        draw_scene_2a(canvas, t)
    elif t < 24.78:
        draw_scene_2b(canvas, t)
    elif t < 33.25:
        draw_scene_3(canvas, t)
    elif t < 38.48:
        draw_scene_4(canvas, t)
    elif t < 40.90:
        draw_scene_5(canvas, t)
    else:
        draw_scene_6(canvas, t)

    draw_kinetic_captions(canvas, t)
    draw_character(canvas, t)

    out_path = os.path.join(FRAMES_DIR, f"frame_{fidx:05d}.jpg")
    canvas.save(out_path, "JPEG", quality=93)
    return fidx

if __name__ == "__main__":
    print(f"Rendering {TOTAL_FRAMES} frames ({DURATION:.2f}s @ {FPS}fps)...")
    workers = max(2, os.cpu_count() or 2)
    with mp.Pool(workers, initializer=init_worker) as pool:
        for done, _ in enumerate(pool.imap_unordered(render_frame, range(TOTAL_FRAMES), chunksize=16), 1):
            if done % 250 == 0 or done == TOTAL_FRAMES:
                print(f"  Rendered {done}/{TOTAL_FRAMES} frames")

    out_mp4 = os.path.join(OUT_DIR, "cleanyourtv_reel_recreation.mp4")
    audio_wav = os.path.join(WORK, "final_audio.wav")
    cmd = [
        "ffmpeg", "-y",
        "-framerate", str(FPS),
        "-i", os.path.join(FRAMES_DIR, "frame_%05d.jpg"),
        "-i", audio_wav,
        "-c:v", "libx264", "-preset", "medium", "-crf", "19",
        "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "192k",
        "-shortest", "-movflags", "+faststart",
        out_mp4
    ]
    subprocess.run(cmd, check=True)
    print(f"DONE! Saved final video to {out_mp4}")
