"""Shared sound mixer: film sfx.py execs this, places effects with put()/bed(), then calls finish(VO, OUT[, STEM]).
Effects come from common/sfx/*.wav (earshot renders of real recordings); ducked -6 dB under the voice, loudest effect
peaks 6 dB below the voice peak so there is room for music."""
import sys, os, wave, subprocess, numpy as np
SFXDIR = os.path.join(COMMON, 'sfx')
SR = 44100; N = int(round(DUR * SR)); fx = np.zeros(N, np.float32)
_c = {}


def load(name):
    if name not in _c:
        _c[name] = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', os.path.join(SFXDIR, name + '.wav'), '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-'],
                                                capture_output=True, check=True).stdout, np.float32).copy()
    return _c[name]


def db(x): return 10 ** (x / 20)


def put(name, t, gdb, dur=None, fi=0.0, fo=0.0, off=0.0, rate=1.0):
    x = load(name)
    if rate != 1.0: x = np.interp(np.arange(0, len(x) - 1, rate), np.arange(len(x)), x).astype(np.float32)
    x = x[int(off * SR):]
    if dur is not None: x = x[:int(dur * SR)]
    x = x.copy(); n = len(x)
    if fi: k = min(n, int(fi * SR)); x[:k] *= np.linspace(0, 1, k)
    if fo: k = min(n, int(fo * SR)); x[n - k:] *= np.linspace(1, 0, k)
    i = int(t * SR)
    if i < 0: x = x[-i:]; i = 0
    x = x[:max(0, N - i)]; fx[i:i + len(x)] += db(gdb) * x


def bed(name, t0, t1, gdb, fi=0.25, fo=0.3):
    """loop an ambience across a scene (crossfaded restarts at a random offset each pass)."""
    x = load(name); L = len(x) / SR; t = t0; off = 0.37 * L
    while t < t1:
        d = min(L - off, t1 - t)
        put(name, t, gdb, d + 0.25, fi if t == t0 else 0.25, fo if t + d >= t1 else 0.25, off)
        t += d; off = 0.0


A = lambda n: T[n][0]; B = lambda n: T[n][1]


def finish(vo_path, out_path, stem=None):
    global fx
    vo = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', vo_path, '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-'],
                                      capture_output=True, check=True).stdout, np.float32)[:N]
    vo = np.pad(vo, (0, N - len(vo)))
    w = int(0.05 * SR); ve = np.sqrt(np.convolve(vo ** 2, np.ones(w) / w, 'same'))
    speak = np.convolve((ve > 0.015).astype(np.float32), np.ones(int(0.2 * SR)) / int(0.2 * SR), 'same')
    fx *= (1 - 0.5 * speak)                                           # duck under the voice (-6 dB while she's talking)
    pk = np.max(np.abs(vo)); fx *= (pk * db(-6)) / max(1e-6, np.max(np.abs(fx)))   # loudest effect peaks 6 dB under the voice peak
    rms = lambda x: np.sqrt(np.mean(x ** 2) + 1e-12)
    print('voice rms dBFS %.1f  sfx rms dBFS %.1f' % (20 * np.log10(rms(vo)), 20 * np.log10(rms(fx))))
    mix = vo + fx; mix /= max(1.0, np.max(np.abs(mix)) / 0.89)
    
    
    def save(p, x):
        with wave.open(p, 'wb') as wf:
            wf.setnchannels(1); wf.setsampwidth(2); wf.setframerate(SR); wf.writeframes((np.clip(x, -1, 1) * 32767).astype(np.int16).tobytes())
    
    
    save(out_path, mix)
    if stem: save(stem, fx)
    print('mix', round(len(mix) / SR, 3), 's')
    