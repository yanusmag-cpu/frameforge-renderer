"""Sound for 'She Fell 2 Miles and Lived': real-recording-based effects (earshot renders, sfx/*.wav) placed on the
on-screen action, ambience beds per scene, everything ducked under the untouched narration with headroom left for
music. python3 juliane_sfx.py VO.wav OUT_MIX.wav [OUT_SFX_STEM.wav]"""
import sys, os, wave, subprocess, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from juliane_story import DUR, T, CUE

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
# --- hook: free-fall through the storm
bed('wind_gale', 0.0, B('hook'), -6, 0.05, 0.08)
put('pro_whoosh_big_windy', 0.0, -8)
for t in (0.35, 1.6, 2.9, 3.8): put(['tc_1', 'tc_2', 'tc_3', 'thunder_crack'][int(t) % 4], t - 0.4, -6, 3.0, fo=1.0)
for t in (1.0, 2.2, 3.3): put('whoosh_pass', t, -10)
put('whoosh_fast_heavy', 4.42, -6)
# --- lived: jungle bursts into life
bed('forest_morning', A('lived'), B('lived'), -16, 0.02)
put('leaves_1', CUE['lived'] - 0.25, -8); put('leaves_3', CUE['lived'] - 0.05, -10)
# --- ext: the Electra drones toward the storm
bed('wind_trees', A('ext'), B('ext'), -20, 0.05)
put('pass_flyby', A('ext') + 0.2, -10, rate=0.6); put('pass_flyby', A('ext') + 1.2, -14, rate=0.55)
for t in (6.6, 7.3, 7.75): put('thunder_distant', t - 0.2, -12, 2.5, fo=0.8)
# --- cabin: turbulence, muffled thunder, presents tumbling
bed('rumble_quake', A('cabin'), B('cabin'), -12, 0.05)
put('chain_rattle', 8.3, -16); put('chain_rattle', 9.3, -13)
for t in (8.9, 9.7, 10.2): put('thunder_clap', t - 0.15, -11, 2.0, fo=0.6)
for k in range(4): put('land_soft', 9.95 + 0.08 * k + 0.18, -12)
put('gasp_breath', 9.72, -14)
# --- strike: the bolt hits, the plane tears apart
bed('wind_gale', A('strike'), B('strike'), -14, 0.05)
put('tc_2', CUE['strike'] - 0.42, -2, 4.0, fo=1.5)
put('impact_metal', CUE['rips'] - 0.05, -5, 2.5, fo=0.8); put('explosion_near', CUE['rips'], -6); put('cloth_tear', CUE['rips'] + 0.05, -10)
put('explosion_big', CUE['rips'] + 0.1, -12, 2.2, fo=0.8)
# --- spin: back in the free-fall
bed('wind_gale', A('spin'), B('spin'), -7, 0.05)
put('whoosh_big_gust', A('spin') + 0.1, -9); put('tc_3', 12.9 - 0.4, -10, 2.5, fo=0.8); put('whoosh_pass', 13.6, -10)
# --- trees: smashing down through the canopy, the landing thud
put('tree_fall', 14.45, -7, 1.6, off=0.2, fo=0.25)
for t in (14.62, 14.85, 15.1, 15.4, 15.7): put('step_twigs', t, -6)
put('leaves_2', 14.7, -6); put('leaves_1', 15.2, -7)
put('land_heavy', CUE['land'] - 0.02, -1); put('impact_deep', CUE['land'], -6); put('rumble_quake', CUE['land'], -14, 0.9, fo=0.5)
# --- wake / stream / walk / gas / loggers / end: the jungle
bed('forest_morning', A('wake'), B('wake'), -15)
bed('night_crickets', A('wake'), B('wake'), -24)
put('leaves_3', CUE['collar'] - 0.1, -16); put('leaves_2', CUE['shoe'] - 0.1, -16)
put('whoosh_airy', A('dad') - 0.2, -14, 1.2, fo=0.6)
bed('stream_brook', A('dad'), B('dad'), -17); bed('forest_morning', A('dad'), B('dad'), -20)
bed('forest_morning', A('stream'), B('stream'), -16); bed('stream_trickle', A('stream') + 0.3, B('stream'), -14, 0.6)
for k, t in enumerate(np.arange(A('stream') + 0.1, CUE['water'] - 0.1, 0.42)): put('leaves_%d' % (1 + k % 3), t, -14)
bed('stream_river', A('walk'), B('walk'), -15); bed('forest_morning', A('walk'), CUE['rain'], -19)
for k, t in enumerate(np.arange(A('walk') + 0.1, B('walk') - 0.2, 0.4)): put('puddle_%d' % (1 + k % 3), t, -13)
bed('rain_leaves', CUE['rain'] - 0.1, B('walk'), -11, 0.3); bed('rain_water', CUE['rain'], B('walk'), -15, 0.3)
put('thunder_distant', CUE['rain'] - 0.1, -13, 1.6, fo=0.6)
bed('fire_camp', A('gas'), B('loggers'), -19); bed('stream_river', A('gas'), B('loggers'), -19)
put('water_pour', CUE['pour'] - 0.05, -9, 1.2, fo=0.3); put('water_sizzle', CUE['pour'] + 0.2, -11)
bed('forest_morning', A('loggers'), B('loggers'), -19)
for k, t in enumerate(np.arange(A('loggers') + 0.1, A('loggers') + 1.7, 0.42)): put('pad_%d' % (1 + k % 3), t, -14)
put('splash_small', A('loggers') + 1.75, -12); put('step_mud', A('loggers') + 1.9, -12)
put('gasp_breath', CUE['freak'] - 0.05, -10); put('pad_2', CUE['freak'] + 0.05, -14)
bed('stream_river', A('end'), DUR, -16, 0.2, 1.2); bed('forest_morning', A('end'), DUR, -19, 0.2, 1.2)
for k, t in enumerate(np.arange(A('end') + 0.2, DUR - 0.5, 0.85)): put('pad_%d' % (1 + k % 3), t, -17)
for t in (A('ext'), A('cabin'), A('strike'), A('spin'), A('trees'), A('stream'), A('gas'), A('loggers'), A('end')): put('whoosh_fast_heavy', t - 0.18, -16)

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
