"""Gritty print grade for generated plates: colour held to the red accent, crushed contrast, halftone, paper + grain."""
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter
S = '/tmp/claude-0/s/678678331879/scratchpad'
RAW, OUT = S + '/work/raw_assets/', S + '/edit/public/assets/'
W, H = 1080, 1920
rng = np.random.default_rng(3)
paper = np.asarray(Image.open(OUT + 'tex_paper.png').convert('L'), np.float32) / 255; paper /= paper.mean()
yy, xx = np.mgrid[0:H, 0:W]
def grade(name, keep_red=True, sat=0.0, contrast=1.3, darken=0.04, half=0.3, grain=0.06, cell=10):
    im = Image.open(RAW + name + '.png').convert('RGB').resize((W, H), Image.LANCZOS)
    hsv = np.asarray(im.convert('HSV'), np.float32) / 255
    h, s, v = hsv[..., 0], hsv[..., 1], hsv[..., 2]
    red = ((h < 0.05) | (h > 0.94)) & (s > 0.35) & (v > 0.15)
    m = gaussian_filter(red.astype(np.float32), 2) if keep_red else 0
    s2 = s * (m + (1 - m) * sat)
    v2 = np.clip((v - 0.5) * contrast + 0.5 - darken, 0, 1)
    rgb = np.asarray(Image.fromarray((np.stack([h, s2, v2], -1) * 255).astype(np.uint8), 'HSV').convert('RGB'), np.float32) / 255
    L = rgb @ np.array([.299, .587, .114], np.float32)
    # halftone dots sized by darkness (45° grid)
    u = (xx + yy) / np.sqrt(2); w = (xx - yy) / np.sqrt(2)
    d = np.hypot((u % cell) - cell / 2, (w % cell) - cell / 2)
    Lc = gaussian_filter(L, cell / 3)
    dots = (d < np.sqrt(np.clip(1 - Lc, 0, 1)) * cell * 0.62).astype(np.float32)
    dots = gaussian_filter(dots, 0.6)
    rgb = rgb * (1 - half * dots[..., None])
    rgb = rgb * (0.85 + 0.15 * paper[..., None])
    rgb = rgb + rng.standard_normal((H, W, 1)).astype(np.float32) * grain
    Image.fromarray((np.clip(rgb, 0, 1) * 255).astype(np.uint8)).save(OUT + 'g_' + name + '.png')
    print('graded', name)
grade('chessboard', sat=0.0, contrast=1.35, half=0.28)
grade('gift', sat=0.3, contrast=1.25, half=0.3)
grade('computer', keep_red=False, sat=0.55, contrast=1.3, darken=0.06, half=0.3)
grade('dinner', sat=0.25, contrast=1.35, half=0.35)
grade('desk', sat=0.15, contrast=1.15, darken=-0.12, half=0.3)
grade('castle', keep_red=False, sat=0.75, contrast=1.15, darken=0.04, half=0.18, grain=0.07)
grade('hands', keep_red=False, sat=0.75, contrast=1.15, darken=0.04, half=0.18, grain=0.07)
