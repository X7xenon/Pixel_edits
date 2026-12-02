import subprocess
import sys
import wave
import numpy as np
from dsp import normalize_peak, soft_clip
from music import render_editorial_bed
from sfx import add_whoosh, add_pop, add_stamp, add_keyclick

def build_mix(vo_wav, out_wav, tempo=1.05, whooshes=(), pops=(), stamps=(), clicks=()):
    tmp_vo = out_wav + ".vo_fast.wav"
    subprocess.run([
        "ffmpeg", "-y", "-i", vo_wav,
        "-filter:a", f"atempo={tempo},aresample=44100",
        "-ac", "1", "-c:a", "pcm_s16le", tmp_vo
    ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    with wave.open(tmp_vo, "rb") as wf:
        sr = wf.getframerate()
        vo = np.frombuffer(wf.readframes(wf.getnframes()), dtype=np.int16).astype(np.float32) / 32768.0

    total_samples = len(vo) + int(0.45 * sr)
    vo_pad = np.zeros(total_samples, dtype=np.float32)
    vo_pad[:len(vo)] = normalize_peak(vo, 0.86)

    bed = render_editorial_bed(total_samples, sr=sr, bpm=116.0)
    sfx_buf = np.zeros(total_samples, dtype=np.float32)
    for ts in whooshes:
        add_whoosh(sfx_buf, sr, ts)
    for ts, freq in pops:
        add_pop(sfx_buf, sr, ts, freq=freq)
    for ts in stamps:
        add_stamp(sfx_buf, sr, ts)
    for ts in clicks:
        add_keyclick(sfx_buf, sr, ts)

    mix = soft_clip(vo_pad * 0.92 + bed * 0.65 + sfx_buf * 0.85)
    with wave.open(out_wav, "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes((mix * 32767.0).astype(np.int16).tobytes())
    print(f"Wrote {out_wav} ({total_samples / sr:.2f}s)")

if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("Usage: python3 mix.py <vo.wav> <out.wav>")
        sys.exit(1)
    build_mix(sys.argv[1], sys.argv[2])
