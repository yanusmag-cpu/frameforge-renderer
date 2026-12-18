"""Procedural foley for the pyramid Short, generated from the same timeline as the animation (config.py).
Obelisk version: crane engine + strain, cable snap with sparks, slab thud, test-yard chisel clangs, grit hiss,
stone-pounder thuds, the big crack, whooshes on location cuts, site / quarry ambience.  Usage: python post/sfx.py out.wav"""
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
def snap():
    n = int(0.9 * SR); t = np.arange(n) / SR
    crack = hp(rng.standard_normal(n), 1800) * env(n, 0.0003, 0.03)
    twang = np.sin(2 * np.pi * (180 + 90 * np.exp(-t / 0.1)) * t) * env(n, 0.001, 0.35) * 0.6
    return crack * 1.4 + twang
def rumble(dur):
    n = int(dur * SR); t = np.arange(n) / SR
    s = lp(rng.standard_normal(n), 120) * 3 + 0.3 * np.sin(2 * np.pi * 38 * t) * (1 + 0.3 * np.sin(2 * np.pi * 9 * t))
    return s * np.minimum(1, np.minimum(np.arange(n), n - np.arange(n)) / (0.05 * SR))
def rock_crack():
    n = int(1.4 * SR); t = np.arange(n) / SR
    crk = sum(hp(rng.standard_normal(n), 900) * env(n, 0.0005, 0.02) * np.roll(np.ones(n), 0) for _ in range(1))
    pops = np.zeros(n)
    for k in range(14):
        i = int(R_.uniform(0, 0.35) * SR); m = int(0.03 * SR)
        pops[i:i + m] += hp(rng.standard_normal(m), 1200) * np.exp(-np.arange(m) / (0.006 * SR))
    boom = np.sin(2 * np.pi * 42 * t) * env(n, 0.003, 0.5)
    return crk * 0.8 + pops * 0.9 + boom * 0.9
import random as _r; R_ = _r.Random(3)

def in_shots(f, names):
    return shot_at(f)[:3] in names

modern = ("S01", "S02", "S03", "S04", "S08", "S21")
for s in C.SHOTS:     # engine rumble under every modern-site shot
    if s["name"][:3] in modern:
        add(rumble((s["end"] - s["start"] + 1) / C.FPS), t_of(s["start"]), 0.18)
n = int((C.SNAP - 18) / C.FPS * SR)   # cable strain creaks before the snap
for k in range(5):
    add(creak(), t_of(20 + k * 13), 0.28)
add(snap(), t_of(C.SNAP), 0.9)
add(noise_burst(0.5, 3000, 9000, 0.001, 0.15), t_of(C.SNAP), 0.35)          # spark sizzle
add(thud(1.5), t_of(C.SNAP + 5), 1.0)
for I in C.TEST_STRIKES:
    add(clang(rng.uniform(1.0, 1.1)), t_of(I), 0.4)
gn = int(90 / C.FPS * SR)
add(hp(rng.standard_normal(gn), 4000) * np.minimum(1, np.minimum(np.arange(gn), gn - np.arange(gn)) / (0.1 * SR)), t_of(560), 0.1)
# pounders: replay the crews' hit schedules, audible only in quarry shots that show them
spots = [(1, -17), (1, -3), (1, 9), (1, 17), (-1, -12), (-1, 2), (-1, 14)]
for i, sp in enumerate(spots):
    hits = list(range(30 + (i * 7) % 30, C.CRACK - 6, 30)) + ([915, 945] if sp == (1, 9) else [])
    for I in hits:
        if in_shots(I, ("S13", "S14", "S15", "S16", "S17")):
            add(thud(1.0), t_of(I), 0.45 if in_shots(I, ("S15",)) else 0.22, rng.uniform(-0.3, 0.3))
for i in range(4):
    for I in range(20 + i * 8, C.FRAME_END, 32):
        if in_shots(I, ("S22",)):
            add(thud(1.0), t_of(I), 0.4, (-0.4, -0.1, 0.1, 0.4)[i])
add(rock_crack(), t_of(C.CRACK), 1.0)
for f in C.WHOOSH_FRAMES:
    add(whoosh(), t_of(f) - 0.3, 0.5)
N = len(mix)
wind = lp(rng.standard_normal(N), 400) * (0.6 + 0.4 * np.sin(np.linspace(0, 9, N)))
murmur = bp(rng.standard_normal(N), 250, 900) * (0.5 + 0.5 * np.abs(np.sin(np.linspace(0, 200, N))))
mix[:, 0] += (wind * 0.05 + murmur * 0.025).astype(np.float32)
mix[:, 1] += (wind * 0.05 + np.roll(murmur, 2000) * 0.025).astype(np.float32)
peak = np.abs(mix).max(); mix *= 0.7 / peak
import wave
out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "sfx.wav")
with wave.open(out, "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((np.clip(mix, -1, 1) * 32767).astype("<i2").tobytes())
print("wrote", out, f"{len(mix) / SR:.2f}s")
