import os
import sys
import cv2
import numpy as np
from PIL import Image

def make_sticker(src_path, dst_path, outline_px=15):
    bgr = cv2.imread(src_path)
    h, w = bgr.shape[:2]
    b, g, r = cv2.split(bgr.astype(np.int16))
    # Global chroma-green removal catches enclosed arm/neck pockets
    bg_mask = ((g > 125) & ((g - np.maximum(r, b)) > 32)).astype(np.uint8) * 255
    kernel3 = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
    bg_mask_clean = cv2.dilate(bg_mask, kernel3, iterations=1)
    fg_mask = 255 - bg_mask_clean

    num_labels, labels, stats, _ = cv2.connectedComponentsWithStats(fg_mask, connectivity=8)
    if num_labels > 1:
        largest = 1 + np.argmax(stats[1:, cv2.CC_STAT_AREA])
        fg_mask = np.where(labels == largest, 255, 0).astype(np.uint8)

    rgb = cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB).copy()
    edge_band = cv2.dilate(bg_mask_clean, kernel3, iterations=2) & fg_mask
    ys, xs = np.where(edge_band > 0)
    for y, x in zip(ys, xs):
        rr, gg, bb = int(rgb[y, x, 0]), int(rgb[y, x, 1]), int(rgb[y, x, 2])
        if gg > max(rr, bb) + 10:
            rgb[y, x, 1] = max(rr, bb)

    ys, xs = np.where(fg_mask > 0)
    y0, y1 = max(0, ys.min()), min(h, ys.max() + 1)
    x0, x1 = max(0, xs.min()), min(w, xs.max() + 1)

    pad = outline_px + 18
    crop_rgb = rgb[y0:y1, x0:x1]
    crop_alpha = fg_mask[y0:y1, x0:x1]
    ch, cw = crop_rgb.shape[:2]

    canvas_h = ch + pad
    canvas_w = cw + 2 * pad
    full_rgb = np.zeros((canvas_h, canvas_w, 3), dtype=np.uint8)
    full_alpha = np.zeros((canvas_h, canvas_w), dtype=np.uint8)
    full_rgb[pad:pad + ch, pad:pad + cw] = crop_rgb
    full_alpha[pad:pad + ch, pad:pad + cw] = crop_alpha

    k_out = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (outline_px * 2 + 1, outline_px * 2 + 1))
    outline_alpha = cv2.dilate(full_alpha, k_out, iterations=1)
    outline_alpha = cv2.GaussianBlur(outline_alpha, (3, 3), 0)
    outline_alpha = np.clip((outline_alpha.astype(np.float32) - 40) * 1.4, 0, 255).astype(np.uint8)

    out = np.zeros((canvas_h, canvas_w, 4), dtype=np.uint8)
    out[:, :, :3] = 255
    fg_f = full_alpha.astype(np.float32) / 255.0
    for c in range(3):
        out[:, :, c] = (full_rgb[:, :, c] * fg_f + 255.0 * (1.0 - fg_f)).astype(np.uint8)
    out[:, :, 3] = np.maximum(outline_alpha, full_alpha)

    os.makedirs(os.path.dirname(dst_path) or ".", exist_ok=True)
    Image.fromarray(out, "RGBA").save(dst_path)
    print(f"Saved sticker: {dst_path} ({out.shape[1]}x{out.shape[0]})")

if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("Usage: python3 make_stickers.py <input_green_screen.jpg> <output_sticker.png>")
        sys.exit(1)
    make_sticker(sys.argv[1], sys.argv[2])
