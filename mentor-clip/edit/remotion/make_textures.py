import numpy as np
from PIL import Image, ImageFilter
rng = np.random.default_rng(7)
W, H = 1080, 1920
out = '/tmp/claude-0/s/678678331879/scratchpad/edit/public/assets/'
from scipy.ndimage import gaussian_filter
def blur(a, r): return gaussian_filter(a.astype(np.float32), r)
def lowfreq(sc, r):
    a = rng.standard_normal((H // sc + 2, W // sc + 2)).astype(np.float32)
    return gaussian_filter(np.asarray(Image.fromarray(a, 'F').resize((W, H), Image.BICUBIC)), r)
# rough cloth: woven threads
y, x = np.mgrid[0:H, 0:W]
rows = blur(rng.standard_normal((H, 1)).repeat(W, 1), 0.6); cols = blur(rng.standard_normal((1, W)).repeat(H, 0), 0.6)
weave = np.where((x // 3 + y // 3) % 2 == 0, rows, cols)
fine = rng.standard_normal((H, W)) * 0.6
lum = 0.55 * weave + 0.25 * fine + 0.9 * lowfreq(60, 20)
base = np.array([216, 199, 166], np.float32)
cloth = np.clip(base[None, None] * (1 + 0.06 * lum[..., None]), 0, 255).astype(np.uint8)
Image.fromarray(cloth).save(out + 'tex_cloth.png')
# light paper: mottling + fibres
p = 0.9 * lowfreq(80, 30) + 0.5 * lowfreq(12, 4) + 0.25 * rng.standard_normal((H, W))
fib = np.zeros((H, W), np.float32)
for _ in range(1400):
    cx, cy = rng.integers(0, W), rng.integers(0, H); ang = rng.uniform(0, np.pi); L = rng.integers(10, 50)
    t = np.linspace(0, L, L * 2); xs = (cx + t * np.cos(ang)).astype(int) % W; ys = (cy + t * np.sin(ang)).astype(int) % H
    fib[ys, xs] -= rng.uniform(0.4, 1.0)
p += blur(fib, 0.7) * 1.4
pbase = np.array([241, 238, 232], np.float32)
paper = np.clip(pbase[None, None] * (1 + 0.025 * p[..., None]), 0, 255).astype(np.uint8)
Image.fromarray(paper).save(out + 'tex_paper.png')
# halftone tile (dark dots on transparent), for overlays
cell = 12; t = np.zeros((cell * 8, cell * 8, 4), np.uint8)
yy, xx = np.mgrid[0:cell * 8, 0:cell * 8]
d = np.hypot((xx % cell) - cell / 2 + .5, (yy % cell) - cell / 2 + .5)
t[..., 3] = np.where(d < cell * 0.32, 255, 0)
Image.fromarray(t).save(out + 'tex_halftone.png')
print('ok')
