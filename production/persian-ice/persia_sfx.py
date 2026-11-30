"""Sound effects synced to on-screen actions only (no music, no ambience beds), mixed under the untouched voiceover.
python3 persia_sfx.py VO.wav OUT.wav"""
import sys, wave, subprocess, numpy as np
from scipy import signal
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from persia_story import DUR, T, CUE

SR = 44100; N = int(round(DUR * SR)); rng = np.random.default_rng(3)
fx = np.zeros(N, np.float32)


def filt(x, lo=None, hi=None, o=2):
    if lo and hi: b, a = signal.butter(o, [lo / (SR / 2), hi / (SR / 2)], 'band')
    elif hi: b, a = signal.butter(o, hi / (SR / 2), 'low')
    else: b, a = signal.butter(o, lo / (SR / 2), 'high')
    return signal.lfilter(b, a, x).astype(np.float32)


def nz(s): return rng.standard_normal(int(s * SR)).astype(np.float32)
def env(n, a, r): t = np.arange(n) / SR; return (np.minimum(1, t / a) * np.exp(-t / r)).astype(np.float32)


def put(t, x, g):
    i = int(t * SR)
    if 0 <= i < N: x = x[:N - i]; fx[i:i + len(x)] += g * x


def fade(x, a=0.08, b=0.15):
    t = np.arange(len(x)) / SR; return x * np.minimum(1, t / a) * np.minimum(1, (t[-1] - t) / b + 1e-3)


def pour(t0, t1, g):            # gurgling liquid stream
    x = filt(nz(t1 - t0), 250, 3200); t = np.arange(len(x)) / SR
    put(t0, fade(x * (0.55 + 0.45 * np.sin(2 * np.pi * (8 + 4 * np.sin(t * 1.7)) * t))), g)


def splash(t, g):
    n = int(0.3 * SR); put(t, filt(nz(0.3), 600, 7000) * env(n, 0.002, 0.07), g)
    put(t, (np.sin(2 * np.pi * 110 * np.arange(n // 2) / SR) * env(n // 2, 0.002, 0.03)).astype(np.float32), g * 0.5)


def slosh(t, g):                 # feet stomping in the vat
    n = int(0.25 * SR); put(t, filt(nz(0.25), 150, 1500) * env(n, 0.004, 0.06), g)


def step(t, g):
    n = int(0.1 * SR); put(t, filt(nz(0.1), hi=1000) * env(n, 0.001, 0.02), g)
    put(t, filt(nz(0.04), 2500, 7000) * env(int(0.04 * SR), 0.001, 0.006), g * 0.35)


def clink(t, g):
    tt = np.arange(int(0.6 * SR)) / SR
    put(t, (sum(np.sin(2 * np.pi * f * tt) * np.exp(-tt * d) for f, d in ((2700, 8), (4050, 11), (5400, 15))) / 3).astype(np.float32), g)


def whoosh(t, d, g, up=True):
    n = int(d * SR); x = nz(d); out = np.zeros(n, np.float32)
    for k in range(10):
        sl = slice(k * n // 10, (k + 1) * n // 10); f = 350 + 3200 * (k / 9 if up else 1 - k / 9)
        out[sl] = filt(x, f * 0.7, f * 1.3)[sl]
    put(t, out * np.sin(np.pi * np.arange(n) / n) ** 2, g)


def swish(t, d, g):              # cloth movement
    x = filt(nz(d), 1500, 7500); put(t, x * np.sin(np.pi * np.arange(len(x)) / len(x)) * (0.5 + 0.5 * np.abs(np.sin(np.arange(len(x)) / SR * 35))), g)


def ting(t, f, g):
    tt = np.arange(int(0.25 * SR)) / SR; put(t, (np.sin(2 * np.pi * (f + 500 * tt) * tt) * np.exp(-tt * 14)).astype(np.float32), g)


def boom(t, g):
    tt = np.arange(int(0.5 * SR)) / SR
    put(t, (np.sin(2 * np.pi * (60 + 70 * np.exp(-tt * 25)) * tt) * np.exp(-tt * 7)).astype(np.float32), g)


def sniff(t, g):
    x = filt(nz(0.5), 900, 4500); tt = np.arange(len(x)) / SR
    put(t, x * np.sin(np.pi * tt / 0.5) ** 2 * (0.6 + 0.4 * np.sin(2 * np.pi * 6 * tt)), g)




def knock(t, g):
    tt = np.arange(int(0.18 * SR)) / SR; put(t, (np.sin(2 * np.pi * 180 * tt) * np.exp(-tt * 40) + 0.3 * filt(nz(0.18), 400, 2000) * np.exp(-tt * 60)).astype(np.float32), g)


def crunch(t, g):                # ice cracking under a mallet
    n = int(0.35 * SR); x = filt(nz(0.35), 1200, 9000) * env(n, 0.001, 0.05)
    x += 0.6 * filt(nz(0.35), 300, 1500) * env(n, 0.001, 0.03); put(t, x, g); ting(t + 0.01, 2400, g * 0.3)


def creak(t, d, g):
    tt = np.arange(int(d * SR)) / SR; f = 140 + 60 * np.sin(2 * np.pi * 1.5 * tt)
    x = signal.sawtooth(2 * np.pi * np.cumsum(f) / SR) * (0.5 + 0.5 * np.abs(np.sin(2 * np.pi * 9 * tt)))
    put(t, fade(filt(x.astype(np.float32), 300, 2500), 0.05, 0.1), g)


def bleat(t, g):
    tt = np.arange(int(0.75 * SR)) / SR; f = 420 + 40 * np.sin(2 * np.pi * 7 * tt) - 80 * tt
    x = signal.sawtooth(2 * np.pi * np.cumsum(f) / SR) * (0.6 + 0.4 * np.sin(2 * np.pi * 14 * tt))
    put(t, fade(filt(x.astype(np.float32), 500, 3500), 0.03, 0.2), g)


def snore(t, g):
    x = filt(nz(0.9), 80, 500); tt = np.arange(len(x)) / SR; put(t, x * np.sin(np.pi * tt / 0.9) ** 2, g)


def chatter(t0, t1, g):
    for tc in np.arange(t0, t1, 0.055): put(tc, filt(nz(0.02), 2000, 6000) * env(int(0.02 * SR), 0.0005, 0.004), g * rng.uniform(0.6, 1.0))


def gust(t, d, g):
    x = filt(nz(d), 200, 1800, 3); tt = np.arange(len(x)) / SR
    put(t, x * np.sin(np.pi * tt / d) ** 1.5 * (0.7 + 0.3 * np.sin(2 * np.pi * 2.3 * tt)), g)


def slurp(t, g):
    x = filt(nz(0.3), 700, 3500); tt = np.arange(len(x)) / SR; put(t, x * np.sin(np.pi * tt / 0.3) ** 2 * (0.5 + 0.5 * np.sin(2 * np.pi * 30 * tt)), g)


def puff(t, g):
    n = int(0.25 * SR); put(t, filt(nz(0.25), 300, 3000) * env(n, 0.01, 0.06), g)


def thud(t, g):
    tt = np.arange(int(0.4 * SR)) / SR; put(t, (np.sin(2 * np.pi * (70 + 60 * np.exp(-tt * 30)) * tt) * np.exp(-tt * 12)).astype(np.float32), g)


def crackle(t0, t1, g):
    for tc in np.arange(t0, t1, 0.03): put(tc + rng.uniform(0, 0.02), filt(nz(0.01), 3000, 9000) * env(int(0.01 * SR), 0.0005, 0.002), g * rng.uniform(0.2, 1))


a = lambda n: T[n][0]
for t in np.arange(0.15, 3.3, 1 / 2.7): step(t, 0.16)                       # Darius trudging
swish(1.35, 0.6, 0.1)
for k in range(2): slurp(3.45 + 0.77 * k, 0.15); clink(3.75 + 0.77 * k, 0.1)
for t in np.arange(4.95, 6.0, 0.29): swish(t, 0.15, 0.06)                   # fanning
whoosh(6.0, 0.3, 0.2); whoosh(6.85, 0.45, 0.32)                             # arms out, whip to the dome
knock(CUE['needed'] - 0.1, 0.2); knock(CUE['needed'] + 0.25, 0.12); knock(CUE['needed'] + 0.5, 0.1)    # hollow empty jar
whoosh(9.95, 0.3, 0.2, up=False)
pour(9.95, 14.0, 0.18)
for t in np.arange(10.1, 14.0, 1 / 3.0): step(t, 0.13)
gust(14.0, 2.4, 0.3)
creak(CUE['flood'] - 0.1, 0.7, 0.18); pour(CUE['flood'] + 0.1, 19.2, 0.3); splash(CUE['flood'] + 0.15, 0.2)
whoosh(19.25, 0.35, 0.15)
for t in (20.9, 21.9): snore(t, 0.2)
crackle(CUE['froze'], 22.7, 0.08)
whoosh(22.85, 0.25, 0.15)
for n in range(3):
    crunch(23.89 + 0.62 * n, 0.35); crunch(24.2 + 0.62 * n, 0.3)
whoosh(25.45, 0.25, 0.15)
for t in np.arange(25.5, 27.05, 1 / 3.0): step(t, 0.14)
x = filt(nz(1.6), 200, 1200); put(25.45, fade(x, 0.1, 0.2), 0.12)               # sledge scraping
whoosh(27.05, 0.5, 0.3, up=True); whoosh(28.2, 0.3, 0.15)
for c in ('sand', 'clay', 'lime', 'ash'): swish(CUE[c] - 0.15, 0.25, 0.12); puff(CUE[c] + 0.2, 0.15)
knock(CUE['egg'] + 0.12, 0.2); splash(CUE['egg'] + 0.35, 0.08)
put(CUE['goat'] + 0.05, filt(nz(0.05), 2000, 8000) * env(int(0.05 * SR), 0.001, 0.01), 0.25); bleat(CUE['goat'] + 0.1, 0.3)
whoosh(34.55, 0.35, 0.2)
for c_ in (CUE['thick'] - 0.1, CUE['thick'] + 0.2, CUE['heat']): knock(c_, 0.3)
whoosh(37.3, 0.4, 0.2); whoosh(38.6, 0.8, 0.22, up=False); thud(CUE['buried'] + 0.5, 0.3); clink(CUE['buried'] + 0.55, 0.15)
gust(39.85, 1.9, 0.35); whoosh(CUE['down'] - 0.2, 0.5, 0.2, up=False)
chatter(41.8, 43.8, 0.12)
whoosh(43.85, 0.25, 0.15)
for t in np.arange(43.9, 45.6, 0.25): swish(t, 0.12, 0.06)
whoosh(45.65, 0.3, 0.15)
for k in range(4): slurp(45.9 + 0.77 * k, 0.14); clink(46.15 + 0.77 * k, 0.09)
whoosh(48.45, 0.2, 0.12); ting(CUE['cool'] - 0.05, 1800, 0.18)

vo = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', sys.argv[1], '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-'],
                                  capture_output=True, check=True).stdout, np.float32)[:N]
vo = np.pad(vo, (0, N - len(vo)))
w = int(0.05 * SR); ve = np.sqrt(np.convolve(vo ** 2, np.ones(w) / w, 'same'))
speak = np.convolve((ve > 0.02).astype(np.float32), np.ones(int(0.15 * SR)) / int(0.15 * SR), 'same')
fx *= (1 - 0.45 * speak)
fx *= (np.max(np.abs(vo)) * 10 ** (-12 / 20)) / max(1e-6, np.max(np.abs(fx)))
mix = vo + fx; mix /= max(1.0, np.max(np.abs(mix)) / 0.97)
with wave.open(sys.argv[2], 'wb') as wf:
    wf.setnchannels(1); wf.setsampwidth(2); wf.setframerate(SR); wf.writeframes((np.clip(mix, -1, 1) * 32767).astype(np.int16).tobytes())
print('mix', round(len(mix) / SR, 3), 's')
