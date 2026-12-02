import sys
import wave
import numpy as np

def detect_segments(wav_path, rms_thresh=0.015, min_silence_windows=9, win_sec=0.02):
    with wave.open(wav_path, "rb") as wf:
        sr = wf.getframerate()
        data = np.frombuffer(wf.readframes(wf.getnframes()), dtype=np.int16).astype(np.float32) / 32768.0
        if wf.getnchannels() > 1:
            data = data.reshape(-1, wf.getnchannels()).mean(axis=1)
    win = int(sr * win_sec)
    rms = np.array([np.sqrt(np.mean(data[i:i + win] ** 2)) for i in range(0, len(data) - win, win)])
    silent = rms < rms_thresh
    segs, in_speech, start, sil = [], False, 0.0, 0
    for i, s in enumerate(silent):
        if not s:
            if not in_speech:
                in_speech, start = True, i * win_sec
            sil = 0
        elif in_speech:
            sil += 1
            if sil >= min_silence_windows:
                segs.append((start, (i - sil + 1) * win_sec))
                in_speech = False
    if in_speech:
        segs.append((start, len(silent) * win_sec))
    return len(data) / sr, segs

if __name__ == "__main__":
    dur, segs = detect_segments(sys.argv[1])
    print(f"Duration: {dur:.3f}s ({len(segs)} segments)")
    for idx, (a, b) in enumerate(segs, 1):
        print(f"  Seg {idx:02d}: {a:.2f}s - {b:.2f}s (len {b - a:.2f}s)")
