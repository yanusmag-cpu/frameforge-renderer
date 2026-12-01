"""Sound for 'Grandma Went Over Niagara': real-recording-based effects (earshot renders, sfx/*.wav) placed on the
on-screen action, ambience beds per scene, everything ducked under the untouched narration with headroom left for
music. python3 juliane_sfx.py VO.wav OUT_MIX.wav [OUT_SFX_STEM.wav]"""
import sys, os, wave, subprocess, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from niagara_story import DUR, T, CUE, LAND_T

SR = 44100; N = int(round(DUR * SR)); fx = np.zeros(N, np.float32)
_c = {}


def load(name):
    if name not in _c:
        _c[name] = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', os.path.join(HERE, 'sfx', name + '.wav'), '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-'],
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


def roar(t0, t1, g):                                               # the falls: river + crashing surf + low rumble
    bed('stream_river', t0, t1, g); bed('waves_rocks', t0, t1, g - 2); bed('rumble_quake', t0, t1, g - 6)


roar(0.0, B('hook'), -6)
for t in (1.2, 2.6, 3.9): put('hit_wood', t, -10)
put('crowd_gasp', 4.6, -12); put('pro_whoosh_big_windy', CUE['hookover'] - 0.2, -6); put('whoosh_fast_heavy', 5.75, -10)
bed('clock_tick', A('broke'), B('broke'), -14, 0.05)
put('coin_drop', CUE['broke'] - 0.05, -9); put('whoosh_airy', CUE['plan'] - 0.15, -12, 0.8, fo=0.3)
roar(A('plan'), B('plan'), -16); bed('forest_morning', A('plan'), B('plan'), -20); bed('laugh_crowd', A('plan'), B('plan'), -30)
bed('stream_river', A('cattest'), B('friend'), -15); bed('forest_morning', A('cattest'), B('friend'), -19)
put('cat_meow', 13.15, -9); put('hit_wood', CUE['catin'] + 0.35, -9); put('knock_wood', CUE['catin'] + 0.45, -12)
put('pad_2', 15.4, -15); put('cat_meow', 18.3, -20)
roar(A('catfine'), B('catfine'), -9); put('splash_plunge', A('catfine') + 0.05, -14); put('cat_hiss', CUE['catout'] + 0.45, -8)
bed('rumble_quake', A('straps'), B('straps'), -16); put('wood_creak', 20.5, -10); put('drop_sack', CUE['mattress'] - 0.05, -12)
put('impact_slam', 21.97, -7); put('knock_wood', 22.05, -12)
roar(A('drift'), B('drift'), -7); put('crowd_gasp', 22.9, -11); put('hit_wood', 23.3, -12)
roar(A('smash'), B('smash'), -4); put('pro_whoosh_big_windy', CUE['over'] - 0.1, -7)
put('splash_big', LAND_T - 0.03, -3); put('land_heavy', LAND_T, -4); put('impact_deep', LAND_T, -6); put('splash_plunge', CUE['whirl'], -9)
roar(A('rescue'), B('alive'), -14)
for k, t in enumerate((26.6, 27.0, 27.4)): put('pad_%d' % (1 + k % 3), t, -13)
put('hit_metal', CUE['pry'], -9); put('wood_creak', CUE['pry'] + 0.1, -10); put('knock_wood', CUE['open_'], -7)
put('crowd_cheer', CUE['alive'], -6); put('applause_audience', CUE['alive'] + 0.2, -10)
bed('night_crickets', A('thief'), B('poor'), -15); put('owl_hoot', 30.75, -14); bed('bicycle_freewheel', A('thief'), B('thief'), -16)
for k, t in enumerate(np.arange(A('thief') + 0.15, B('thief') - 0.2, 0.36)): put('stone_%d' % (1 + k % 3), t, -15)
put('owl_hoot', 33.0, -18)
roar(A('end'), DUR, -18); bed('forest_morning', A('end'), DUR, -20)
for t in (A('broke'), A('plan'), A('cattest'), A('catfine'), A('straps'), A('drift'), A('smash'), A('rescue'), A('thief'), A('end')): put('whoosh_fast_heavy', t - 0.18, -16)

vo = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', sys.argv[1], '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-'],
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


save(sys.argv[2], mix)
if len(sys.argv) > 3: save(sys.argv[3], fx)
print('mix', round(len(mix) / SR, 3), 's')
