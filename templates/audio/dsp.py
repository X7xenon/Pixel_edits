import numpy as np

def normalize_peak(sig, target=0.86):
    peak = np.max(np.abs(sig)) + 1e-6
    return sig * (target / peak)

def soft_clip(sig, drive=1.05, ceiling=0.94):
    return np.tanh(sig * drive) * ceiling

def fade_out(sig, sr, sec=0.8):
    n = min(len(sig), int(sec * sr))
    if n > 0:
        sig[-n:] *= np.linspace(1.0, 0.0, n)
    return sig
