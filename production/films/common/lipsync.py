"""Audio-driven lip sync: per video frame -> (openness 0..1, viseme). Syllables open/close from the loudness
envelope normalised against a rolling local max; mouth shape from spectral centroid + zero-crossing rate."""
import numpy as np

def analyse(raw16k, fps=30, nframes=None):
    sr = 16000; hop = 160; win = 400
    x = raw16k.astype(np.float32) / 32768.0
    n = (len(x) - win) // hop
    fr = np.lib.stride_tricks.sliding_window_view(x, win)[::hop][:n] * np.hanning(win)
    rms = np.sqrt((fr ** 2).mean(1) + 1e-9)
    zcr = (np.abs(np.diff(np.sign(fr), axis=1)) > 0).mean(1)
    spec = np.abs(np.fft.rfft(fr, axis=1)); freqs = np.fft.rfftfreq(win, 1 / sr)
    cen = (spec * freqs).sum(1) / (spec.sum(1) + 1e-9)
    env = np.convolve(rms, np.ones(3) / 3, 'same')
    loc = np.array([env[max(0, i - 15):i + 15].max() for i in range(n)])        # rolling max over 0.3 s
    floor = np.percentile(env, 20)
    op = np.clip((env - floor) / (loc - floor + 1e-6), 0, 1) * np.clip((env - floor) / (env.max() * 0.15), 0, 1)
    op = np.clip((op - 0.3) / 0.7, 0, 1) ** 0.8                                   # closes between syllables
    nf = nframes or int(len(x) / sr * fps)
    t100 = np.arange(n) * hop / sr
    O, V = np.zeros(nf), []
    last, hold = 'X', 0
    for f in range(nf):
        a, b = f / fps, (f + 1) / fps
        m = (t100 >= a) & (t100 < b)
        if not m.any(): O[f] = 0; V.append('X'); continue
        o = op[m].mean(); z = zcr[m].mean(); ce = cen[m][op[m].argmax()]
        O[f] = o
        if o < 0.12:
            nxt = op[(t100 >= b) & (t100 < b + 0.07)]
            v = 'M' if len(nxt) and nxt.max() > 0.5 else 'X'
        elif z > 0.28 and o < 0.6: v = 'F'
        elif ce < 1000: v = 'O'
        elif ce < 1900: v = 'A'
        else: v = 'E'
        if v != last and hold < 1 and v not in ('M', 'X'): v = last   # hold each shape >= 2 frames
        hold = hold + 1 if v == last else 0
        last = v; V.append(v)
    return O, V
