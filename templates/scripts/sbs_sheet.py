import os
import sys
from PIL import Image

def build_sheet(frames_dir, out_jpg, timestamps, fps=30, cols=4, rows=2):
    tw, th = 360, 640
    sheet = Image.new("RGB", (cols * tw, rows * th), (30, 30, 30))
    for i, sec in enumerate(timestamps[: cols * rows]):
        fidx = int(sec * fps)
        p = os.path.join(frames_dir, f"frame_{fidx:05d}.jpg")
        if os.path.exists(p):
            im = Image.open(p).resize((tw, th), Image.Resampling.LANCZOS)
            sheet.paste(im, ((i % cols) * tw, (i // cols) * th))
    sheet.save(out_jpg, "JPEG", quality=90)
    print(f"Saved contact sheet: {out_jpg}")

if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("Usage: python3 sbs_sheet.py <frames_dir> <out_sheet.jpg>")
        sys.exit(1)
    default_ts = [5.5, 11.8, 18.5, 22.4, 31.8, 36.2, 39.8, 43.4]
    build_sheet(sys.argv[1], sys.argv[2], default_ts)
