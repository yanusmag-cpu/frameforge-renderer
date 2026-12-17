"""Procedural foley for the pyramid Short, generated from the same timeline as the animation (config.py).
Writes a 48 kHz stereo WAV: copper clangs, a creaking bend, stone thuds, block drops, sand hiss, saw scrape/grind,
whooshes on location cuts and a quiet desert + distant-crowd bed.  Usage: python post/sfx.py out.wav"""
import sys, os, numpy as np
from scipy.signal import butter, sosfilt

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import config as C

SR = 48000
DUR = C.FRAME_END / C.FPS + 0.3
rng = np.random.default_rng(7)
mix = np.zeros((int(DUR * SR), 2), np.float32)

def t_of(frame): return (frame - 1) / C.FPS
def bp(x, lo, hi, order=2): return sosfilt(butter(order, [lo, hi], "bandpass", fs=SR, output="sos"), x)
def lp(x, f, order=2): return sosfilt(butter(order, f, "lowpass", fs=SR, output="sos"), x)
def hp(x, f, order=2): return sosfilt(butter(order, f, "highpass", fs=SR, output="sos"), x)
def env(n, a, d): t = np.arange(n) / SR; return (1 - np.exp(-t / max(a, 1e-4))) * np.exp(-t / d)

def add(sig, t, gain=1.0, pan=0.0):
    i = int(t * SR)
    if i >= len(mix): return
    sig = sig[: len(mix) - i] * gain
    mix[i:i + len(sig), 0] += sig * (1 - max(pan, 0))
    mix[i:i + len(sig), 1] += sig * (1 + min(pan, 0))

def clang(pitch=1.0):
    n = int(0.6 * SR); t = np.arange(n) / SR
    s = sum(a * np.sin(2 * np.pi * f * pitch * t) * np.exp(-t / d)
            for f, a, d in ((820, 1, .16), (2263, .6, .09), (4410, .35, .05), (7290, .2, .03)))
    click = hp(rng.standard_normal(n), 2500) * env(n, 0.0005, 0.008)
    return (0.55 * s + 0.6 * click) * 0.6

def thud(size=1.0):
    n = int(0.9 * SR); t = np.arange(n) / SR
    body = np.sin(2 * np.pi * (55 / size) * t * (1 + 0.6 * np.exp(-t / 0.05))) * env(n, 0.002, 0.22 * size)
    crunch = bp(rng.standard_normal(n), 300, 2400) * env(n, 0.001, 0.07)
    return body * 0.9 + crunch * 0.5

def creak():
    n = int(0.45 * SR); t = np.arange(n) / SR
    f = 380 - 160 * t / t[-1]
    s = np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * 0.3
    return bp(s, 300, 2200) * env(n, 0.02, 0.18)

def noise_burst(dur, lo, hi, a, d): n = int(dur * SR); return bp(rng.standard_normal(n), lo, hi) * env(n, a, d)

def whoosh():
    n = int(0.55 * SR); t = np.arange(n) / SR
    x = rng.standard_normal(n); out = np.zeros(n)
    for k in range(0, n, 2400):                       # sweeping band-pass, block by block
        c = 400 + 3200 * np.sin(np.pi * min(1, k / n)) ** 2
        seg = bp(x[k:k + 2400 + 400], c * 0.7, min(c * 1.4, 20000))[:2400]
        out[k:k + len(seg)] = seg
    return out * np.sin(np.pi * t / t[-1]) ** 2 * 1.4

def shot_at(frame):
    for s in C.SHOTS:
        if s["start"] <= frame <= s["end"]: return s["name"]
    return ""

# -------------------------------------------------- events
for I in C.STRIKE_FRAMES:                                   # copper on granite
    add(clang(rng.uniform(0.95, 1.05)), t_of(I), 0.5, -0.1)
    add(noise_burst(0.25, 200, 1500, 0.001, 0.05), t_of(I), 0.35)
for fb, _ in C.BENDS:
    add(creak(), t_of(fb) + 0.03, 0.45)
for I in C.POUND_HITS:                                      # dolerite ball smashing granite
    add(thud(1.3), t_of(I), 0.95)
    add(noise_burst(0.6, 150, 3000, 0.002, 0.16), t_of(I), 0.5, 0.15)
# stack time-lapse block drops (same schedule as stations.stack_site)
order = sum(n * n for n in (5, 4, 3, 2, 1)); pre = 18
f0, f1 = C.STACK_RANGE; step = (f1 - f0) / max(1, order - pre)
for k in range(pre, order):
    land = int(f0 + (k - pre) * step)
    if shot_at(land)[:1] in ("I", "J", "K"):
        add(thud(0.8), t_of(land), 0.28, rng.uniform(-0.4, 0.4))
# saw: dry scrape before the sand, gritty grind after it; only while the saw is on screen
saw_shots = ("M", "N", "O", "P", "Q", "R", "S", "T", "X")
for i, f in enumerate(range(C.SAW_LOWER + 4, C.FRAME_END + 1, C.STROKE)):
    if shot_at(f)[:1] not in saw_shots: continue
    gritty = f > C.SAND_POUR[0] + 10
    lo, hi = (1500, 6500) if not gritty else (500, 5000)
    add(noise_burst(C.STROKE / C.FPS * 0.95, lo, hi, 0.05, 0.25), t_of(f), 0.22 if gritty else 0.12, 0.2 if i % 2 else -0.2)
# sand pouring hiss
p0, p1 = C.SAND_POUR; n = int((p1 - p0) / C.FPS * SR)
hiss = hp(rng.standard_normal(n), 3000) * (0.6 + 0.4 * np.sin(np.linspace(0, 40, n)) ** 2)
hiss *= np.minimum(1, np.minimum(np.arange(n), n - np.arange(n)) / (0.15 * SR))
add(hiss, t_of(p0), 0.16)
for f in C.WHOOSH_FRAMES:
    add(whoosh(), t_of(f) - 0.3, 0.5)
# ambience: soft wind + distant crowd murmur, very quiet under the voice
N = len(mix)
wind = lp(rng.standard_normal(N), 400) * (0.6 + 0.4 * np.sin(np.linspace(0, 9, N)))
murmur = bp(rng.standard_normal(N), 250, 900) * (0.5 + 0.5 * np.abs(np.sin(np.linspace(0, 160, N))))
mix[:, 0] += (wind * 0.05 + murmur * 0.03).astype(np.float32)
mix[:, 1] += (wind * 0.05 + np.roll(murmur, 2000) * 0.03).astype(np.float32)

peak = np.abs(mix).max()
mix *= 0.7 / peak
import wave
out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "sfx.wav")
with wave.open(out, "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((np.clip(mix, -1, 1) * 32767).astype("<i2").tobytes())
print("wrote", out, f"{len(mix) / SR:.2f}s")
