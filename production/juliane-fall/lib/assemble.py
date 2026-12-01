"""Assemble a frame range: TAA + vector motion blur -> postfx -> 1080x1920 -> H.264 with the mixed audio
cut to exactly the same range. Chunks can be concatenated losslessly afterwards (same encode settings).
python3 assemble.py SRC_DIR F0 F1 AUDIO.wav OUT.mp4 [fps]"""
import sys, os, subprocess, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image
import taa
from postfx import bloom, grade, finish, vignette, W, H

src, f0, f1, audio, out = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4], sys.argv[5]
fps = int(sys.argv[6]) if len(sys.argv) > 6 else 30
tmp = tempfile.mkdtemp(); raw, ta = tmp + '/raw', tmp + '/taa'
ta = src if os.environ.get('NOTAA') else ta
if not os.environ.get('NOTAA'): taa.run(src, f0, f1, raw, ta, alpha=0.35, shutter=0.5)
fin = tmp + '/fin'; os.makedirs(fin)
for i, f in enumerate(range(f0, f1 + 1)):
    a = np.asarray(Image.open('%s/%04d.png' % (ta, f)).convert('RGB').resize((W, H), Image.LANCZOS), np.float32) / 255
    a = bloom(a, 0.8, 0.3, (10, 30, 70), (1.0, 0.88, 0.7)); a = grade(a, float(os.environ.get('SAT', '1.12')), float(os.environ.get('CON', '1.06')), (float(os.environ.get('LIFT', '0')),) * 3)
    lum = a.mean(axis=2, keepdims=True)                     # split tone: warm highlights, cool purple shadows
    a = a + (np.clip(lum - 0.55, 0, 1) * np.array([0.05, 0.02, -0.03]) + np.clip(0.4 - lum, 0, 1) * np.array([-0.01, -0.005, 0.04])).astype(np.float32)
    a = vignette(a, 0.22)
    if os.environ.get('CAPS'):
        import captions
        o = captions.overlay((f - 1) / fps)
        if o is not None: al = o[..., 3:]; a = (a * (1 - al) + o[..., :3] * al).astype(np.float32)
    finish(a, '%s/%05d.png' % (fin, i), sharpen=False)
t0 = (f0 - 1) / fps; dur = (f1 - f0 + 1) / fps
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-framerate', str(fps), '-i', fin + '/%05d.png',
                '-ss', '%.6f' % t0, '-t', '%.6f' % dur, '-i', audio,
                '-map', '0:v', '-map', '1:a'] + (['-vf', os.environ['VF']] if os.environ.get('VF') else []) + [ '-c:v', 'libx264', '-crf', '17', '-preset', 'veryfast', '-pix_fmt', 'yuv420p',
                '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', out], check=True)
import shutil; shutil.rmtree(tmp, ignore_errors=True)
print('assembled', out, 'frames', f0, f1)
