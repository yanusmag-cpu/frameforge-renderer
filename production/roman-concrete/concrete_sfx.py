"""Sound effects synced to on-screen actions only (no music, no ambience beds), mixed under the untouched voiceover.
python3 persia_sfx.py VO.wav OUT.wav"""
import sys, wave, subprocess, numpy as np
from scipy import signal
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from concrete_story import DUR, T, CUE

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



def bubbles(t0, t1, g):
    for tb in np.arange(t0, t1, 0.09):
        tt = np.arange(int(0.08 * SR)) / SR; f0 = rng.uniform(300, 900)
        put(tb + rng.uniform(0, 0.05), (np.sin(2 * np.pi * (f0 + 2500 * tt) * tt) * np.exp(-tt * 40)).astype(np.float32), g * rng.uniform(0.4, 1))


def wave_crash(t, g):
    x = filt(nz(1.6), 200, 6000); tt = np.arange(len(x)) / SR
    put(t, x * np.minimum(1, tt / 0.05) * np.exp(-tt * 2.2), g); thud(t, g * 0.6)


def scrape(t, g):
    x = filt(nz(0.3), 800, 5000); tt = np.arange(len(x)) / SR; put(t, x * np.sin(np.pi * tt / 0.3), g)


def gull(t, g):
    tt = np.arange(int(0.35 * SR)) / SR; f = 1900 - 900 * tt / 0.35
    put(t, (np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * tt / 0.35) * (0.6 + 0.4 * np.sin(2 * np.pi * 25 * tt))).astype(np.float32), g)


pour(0.45, 2.8, 0.22); [splash(t, 0.1) for t in np.arange(0.7, 2.8, 0.35)]; swish(0.25, 0.35, 0.1); gull(0.9, 0.05)
whoosh(2.85, 0.25, 0.15)
for t in np.arange(2.95, 4.05, 0.19): step(t, 0.2)
x = filt(nz(2.4), 150, 2000); put(5.3, fade(x * (0.6 + 0.4 * np.sin(np.arange(len(x)) / SR * 2.5)), 0.4, 0.6), 0.1)        # wave lapping the beach
crunch(CUE['wrecks'] + 0.05, 0.3); [knock(CUE['wrecks'] + 0.3 + 0.06 * k, 0.05) for k in range(5)]
whoosh(7.9, 0.5, 0.3, up=False); bubbles(8.0, 9.3, 0.08); thud(9.0, 0.25)
whoosh(9.3, 0.25, 0.15)
for k in range(3): scrape(9.6 + 0.95 * k, 0.18); puff(10.2 + 0.95 * k, 0.18)
for k in range(9): ting(12.4 + 0.18 * k, 900 + 160 * k, 0.1)
whoosh(14.15, 0.25, 0.15)
for k in range(2): slurp(14.3 + 1.1 * k, 0.1)
wave_crash(CUE['stronger'] - 0.25, 0.45); splash(CUE['stronger'] - 0.1, 0.25)
crunch(CUE['cracks'], 0.25); whoosh(CUE['seal'] - 0.2, 0.6, 0.2); ting(CUE['seal'] + 0.4, 1700, 0.18)
whoosh(19.5, 1.4, 0.25); whoosh(21.0, 1.4, 0.25)
whoosh(22.6, 0.3, 0.18)
for k in range(10): crunch(CUE['crumbling'] - 0.1 + 0.13 * k, 0.12); splash(CUE['crumbling'] + 0.4 + 0.12 * k, 0.07)
knock(CUE['fifty'] + 0.05, 0.2)
whoosh(25.9, 0.25, 0.15); swish(CUE['basket'] - 0.2, 0.35, 0.15)
whoosh(28.0, 0.25, 0.15); pour(28.6, 30.8, 0.2); [splash(t, 0.08) for t in np.arange(28.8, 30.8, 0.35)]; gull(29.8, 0.06); gull(30.7, 0.05)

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
