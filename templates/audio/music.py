import numpy as np
from dsp import fade_out

CHORDS = [
    [220.0, 261.63, 329.63, 392.0],
    [174.61, 220.0, 261.63, 329.63],
    [130.81, 196.0, 246.94, 329.63],
    [196.0, 246.94, 293.66, 329.63],
]

def render_editorial_bed(total_samples, sr=44100, bpm=116.0):
    beat_len = 60.0 / bpm
    music = np.zeros(total_samples, dtype=np.float32)
    num_beats = int((total_samples / sr) / beat_len) + 1
    for b in range(num_beats):
        bt = b * beat_len
        i0 = int(bt * sr)
        if i0 >= total_samples:
            break
        if b % 2 == 0:
            kl = min(int(0.14 * sr), total_samples - i0)
            kt = np.arange(kl) / sr
            freq = 110 * np.exp(-kt * 26) + 46
            phase = 2 * np.pi * np.cumsum(freq) / sr
            music[i0:i0 + kl] += np.sin(phase) * np.exp(-kt * 20) * 0.24
        off_i = int((bt + beat_len * 0.5) * sr)
        if off_i < total_samples:
            hl = min(int(0.045 * sr), total_samples - off_i)
            ht = np.arange(hl) / sr
            rng = np.random.default_rng(1000 + b)
            hp = np.diff(rng.normal(0, 1, hl), prepend=0)
            music[off_i:off_i + hl] += hp * np.exp(-ht * 85) * 0.032
        if b % 4 == 0:
            chord = CHORDS[(b // 4) % len(CHORDS)]
            cl = min(int(beat_len * 3.8 * sr), total_samples - i0)
            ct = np.arange(cl) / sr
            env = (1 - np.exp(-ct * 28)) * np.exp(-ct * 1.15)
            sig = np.zeros(cl, dtype=np.float32)
            for f in chord:
                sig += np.sin(2 * np.pi * f * ct) * 0.65 + np.sin(2 * np.pi * f * 2 * ct) * 0.12
            music[i0:i0 + cl] += sig * env * 0.048
    return fade_out(music, sr, 0.8)
