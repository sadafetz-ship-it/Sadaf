import json, numpy as np, subprocess, os
from rembg import remove, new_session
from PIL import Image
fs = json.load(open('seg/frames.json')); os.makedirs('edit/public/matte', exist_ok=True)
# decode all frames once at 540x960
W, H = 540, 960
p = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', 'edit/public/raw.mp4', '-vf', f'scale={W}:{H}', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
want = set(fs); frames = {}; i = 0
while True:
    b = p.stdout.read(W * H * 3)
    if len(b) < W * H * 3: break
    if i in want: frames[i] = np.frombuffer(b, np.uint8).reshape(H, W, 3)
    i += 1
s = new_session('u2net_human_seg'); A = {}
for k, f in enumerate(fs):
    A[f] = np.asarray(remove(Image.fromarray(frames[f]), session=s, only_mask=True), np.float32)
    if k % 40 == 0: print(k, len(fs), flush=True)
for f in fs:   # temporal smoothing (neighbours within the same shot)
    nb = [A[g] for g in (f - 1, f, f + 1) if g in A]
    a = np.median(np.stack(nb), 0) if len(nb) == 3 else A[f]
    rgba = np.dstack([np.full((H, W, 3), 255, np.uint8), a.clip(0, 255).astype(np.uint8)])
    Image.fromarray(rgba, 'RGBA').save(f'edit/public/matte/m{f}.png', optimize=True)
print('done', len(fs))
