import numpy as np

def add_whoosh(buf, sr, t_sec, vol=0.20, dur_s=0.24):
    i0 = int(t_sec * sr)
    ln = min(int(dur_s * sr), len(buf) - i0)
    if ln <= 0 or i0 < 0:
        return
    wt = np.arange(ln) / sr
    rng = np.random.default_rng(int(t_sec * 1000))
    noise = rng.normal(0, 1, ln)
    sm = np.convolve(noise, np.ones(18) / 18.0, mode="same")
    env = np.sin(np.pi * wt / dur_s) ** 1.6
    buf[i0:i0 + ln] += sm * env * vol

def add_pop(buf, sr, t_sec, freq=620.0, vol=0.22):
    i0 = int(t_sec * sr)
    ln = min(int(0.085 * sr), len(buf) - i0)
    if ln <= 0 or i0 < 0:
        return
    pt = np.arange(ln) / sr
    f = freq * (1.0 + 0.55 * np.exp(-pt * 45))
    ph = 2 * np.pi * np.cumsum(f) / sr
    buf[i0:i0 + ln] += np.sin(ph) * np.exp(-pt * 42) * vol

def add_stamp(buf, sr, t_sec, vol=0.45):
    i0 = int(t_sec * sr)
    ln = min(int(0.22 * sr), len(buf) - i0)
    if ln <= 0 or i0 < 0:
        return
    st = np.arange(ln) / sr
    f = 165 * np.exp(-st * 28) + 48
    ph = 2 * np.pi * np.cumsum(f) / sr
    thud = np.sin(ph) * np.exp(-st * 18)
    rng = np.random.default_rng(999)
    click = rng.normal(0, 1, ln) * np.exp(-st * 90) * 0.45
    buf[i0:i0 + ln] += (thud + click) * vol

def add_keyclick(buf, sr, t_sec, vol=0.14):
    i0 = int(t_sec * sr)
    ln = min(int(0.025 * sr), len(buf) - i0)
    if ln <= 0 or i0 < 0:
        return
    kt = np.arange(ln) / sr
    rng = np.random.default_rng(int(t_sec * 10000) % 99999)
    sig = rng.normal(0, 1, ln) * np.exp(-kt * 190) + np.sin(2 * np.pi * 1800 * kt) * np.exp(-kt * 160) * 0.4
    buf[i0:i0 + ln] += sig * vol
