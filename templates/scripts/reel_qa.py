import glob
import os
import sys
import numpy as np
from PIL import Image

def run_qa(frames_dir):
    files = sorted(glob.glob(os.path.join(frames_dir, "frame_*.jpg")))
    if not files:
        print("FAIL: No frames found.")
        return 1
    step = max(1, len(files) // 24)
    green_leaks = 0
    for p in files[::step]:
        arr = np.array(Image.open(p), dtype=np.int16)
        r, g, b = arr[:, :, 0], arr[:, :, 1], arr[:, :, 2]
        # Check bottom-right quadrant for stray chroma-key green
        h, w = r.shape
        qr, qg, qb = r[h // 2 :, w // 2 :], g[h // 2 :, w // 2 :], b[h // 2 :, w // 2 :]
        leaks = int(np.sum((qg > 150) & ((qg - np.maximum(qr, qb)) > 60)))
        if leaks > 25:
            green_leaks += 1
            print(f"WARN: Chroma leak ({leaks} px) in {os.path.basename(p)}")
    print(f"QA checked {len(files[::step])} sampled frames out of {len(files)} total. Green leaks: {green_leaks}")
    return 0 if green_leaks == 0 else 2

if __name__ == "__main__":
    sys.exit(run_qa(sys.argv[1]))
