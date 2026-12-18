"""Finish the Short: burn word-by-word captions (Anton, lower third, active word yellow) and mix voiceover + SFX.
Usage: python post/finalize.py silent.mp4 voiceover.mp3 sfx.wav out.mp4   (needs ffmpeg with libass)"""
import sys, os, json, subprocess, tempfile
HERE = os.path.dirname(os.path.abspath(__file__))
silent, vo, sfx, out = sys.argv[1:5]
words = json.load(open(os.path.join(HERE, "words.json")))
CAP_Y, SIZE, END = 1480, 152, 52.11

toks = [[w.upper().strip(",."), s, e, w[-1] in ".,?!"] for w, s, e in words]
groups, cur = [], []
for k, (t, s, e, p) in enumerate(toks):
    if cur and (len(cur) == 2 or s - toks[k - 1][2] > 0.25 or len(toks[cur[0]][0]) + len(t) > 13):
        groups.append(cur); cur = []
    cur.append(k)
    if p: groups.append(cur); cur = []
if cur: groups.append(cur)
ts = lambda x: f"{int(x // 3600)}:{int(x % 3600 // 60):02d}:{x % 60:05.2f}"
ass = [f"""[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Cap,Anton,{SIZE},&H00FFFFFF,&H00FFFFFF,&H00111111,&H64000000,0,0,0,0,100,100,2,0,1,6,5,5,40,40,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text"""]
for gi, g in enumerate(groups):
    nxt = toks[groups[gi + 1][0]][1] if gi + 1 < len(groups) else END
    gend = min(nxt, toks[g[-1]][2] + 0.35)
    for j, k in enumerate(g):
        s = toks[k][1]; e = toks[g[j + 1]][1] if j + 1 < len(g) else gend
        parts = [(r"{\c&H35E1FF&}" + toks[kk][0] + r"{\c&HFFFFFF&}") if kk == k else toks[kk][0] for kk in g]
        pop = r"{\fscx80\fscy80\t(0,80,\fscx100\fscy100)}" if j == 0 else ""
        ass.append(f"Dialogue: 0,{ts(s)},{ts(e)},Cap,,0,0,0,,{{\\pos(540,{CAP_Y})}}{pop}" + "  ".join(parts))
# test-yard time indicator (bottom, below captions): hours tick up while researchers work
ass.insert(1, "")
ass[0] = ass[0].replace("Style: Cap,", "Style: Tim,Anton,64,&H00FFFFFF,&H00FFFFFF,&H00111111,&H64000000,0,0,0,0,100,100,1,0,1,4,3,5,40,40,0,1\nStyle: Cap,")
t0, t1 = 427 / 30, 721 / 30
for h in range(6):
    a = t0 + (t1 - t0) * h / 6; b = t0 + (t1 - t0) * (h + 1) / 6
    bar = "\u2588" * (h + 1) + "\u2591" * (5 - h)
    ass.append(f"Dialogue: 1,{ts(a)},{ts(b)},Tim,,0,0,0,,{{\\pos(540,1700)}}TIME SPENT: {h + 1} HR{'S' if h else ''}")
d = tempfile.mkdtemp()
open(os.path.join(d, "caps.ass"), "w").write("\n".join(ass) + "\n")
fonts = os.path.join(os.path.dirname(HERE), "assets", "fonts")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", silent, "-i", vo, "-i", sfx,
                "-filter_complex", f"[0:v]ass={d}/caps.ass:fontsdir={fonts}[v];"
                "[1:a]aformat=sample_rates=48000:channel_layouts=stereo,volume=1.0[a1];[2:a]volume=0.45[a2];"
                "[a1][a2]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.95[a]",
                "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-crf", "17", "-preset", "veryfast",
                "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", out], check=True)
print("wrote", out)
