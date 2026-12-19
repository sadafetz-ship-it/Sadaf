"""Reference-15 motion pass over the finished v4 frames (the frames themselves are not changed).
1. Element motion blur: anything moving fast (slides, rises, drops, flips) gets a motion blur along its own optical flow.
2. Camera drift: every scene gets a slow, eased virtual-camera push or pull (max 6 %), so the picture is never still.
3. Reference transitions on the hard cuts: whip-pan, whip-rotate, inverted frames, white blur flash, pixel glitch,
   fade to black at the end. The user's own designed transitions (lens flick, page turn) are kept as they are.
in : SRC video      out: DST video + transitions_v5.json (for the SFX). The TRANS map below is the ADHD clip's (example).
"""
import subprocess, json, sys, os
import numpy as np, cv2

HERE = os.environ.get('WORKDIR', os.getcwd())
# usage: WORKDIR=render/ SRC=video_only_v4.mp4 DST=video_only_v5.mp4 N=1219 python3 motion_pass.py
# Edit TRANS / DESIGNED below for each edit (cut frames come from a scene-diff scan of the finished video).
SRC = os.path.join(HERE, os.environ.get('SRC', 'video_only_v4.mp4')); DST = os.path.join(HERE, os.environ.get('DST', 'video_only_v5.mp4'))
W, H, N = 1080, 1920, int(os.environ.get('N', '1219'))
PREVIEW = os.environ.get('PREVIEW')  # "f1,f2,..." -> writes jpgs only

# ------------------------------------------------------------------ scenes (start frames) and the transition INTO each one
# kept: 70-73 lens flick (designed), 209-231 page turn (designed)
TRANS = {  # cut frame: (kind, dir)
    17: ('flash', 0),        # host/guest jump inside the hook: one white blur flash frame
    117: ('whip', -1),       # venn -> host "talked about": whip-pan left
    177: ('flash', 0),       # host -> guest
    288: ('invert1', 0),     # torn photo -> venn link
    387: ('roll', -1),       # venn -> sky "a long time": whip-rotate smear
    465: ('invert1', 0),     # long time -> "not classified" popup
    552: ('glitch', 0),      # popup -> ADHD puzzle: pixel glitch + white frame
    630: ('invert3', 0),     # puzzle -> "name is dumb": three inverted frames (big beat)
    676: ('whipv', 1),       # "I hate it" -> crowd: camera whips down
    777: ('flash', 0),       # crowd -> lamp room
    846: ('roll', 1),        # lamp room -> CRT desk: whip-rotate the other way
    918: ('flash2', 0),      # CRT -> bars: two-frame white blur flash
    979: ('cut', 0),         # bars -> wood board: clean cut; the board animates its own camera (render_v4 shot12b)
    1100: ('glitch', 0),     # hyperactive -> monitor desk
    1187: ('invert1', 0),    # monitor notes -> "I hate it"
}
CUTS = sorted(TRANS)
DESIGNED = [(69, 74), (208, 232), (979, 1098)]   # 979-1097: the wood board has its own camera + shutter blur           # keep untouched by camera discontinuities
BOUNDS = [0] + CUTS + [N]

# camera per scene: alternate push / pull, eased in-out over the whole scene; tiny drift and roll
def cam_keys(i, a, b):
    push = i % 2 == 0
    s0, s1 = (1.0, 1.06) if push else (1.06, 1.0)
    if b - a < 30: s0, s1 = (1.0, 1.03) if push else (1.03, 1.0)
    dx = [14, -18, 10, -12, 16][i % 5]; dy = [-12, 10, -16, 8, 12][i % 5]
    r = [0.4, -0.5, 0.3, -0.35, 0.5][i % 5]
    return s0, s1, (-dx, dx), (-dy, dy), (-r, r)

def eio(u):
    u = min(1.0, max(0.0, u)); return u * u * (3 - 2 * u) if u < 1 else 1.0

def e_out(u):
    u = min(1.0, max(0.0, u)); return 1 - (1 - u) ** 3

def scene_of(f):
    for i in range(len(BOUNDS) - 1):
        if BOUNDS[i] <= f < BOUNDS[i + 1]: return i, BOUNDS[i], BOUNDS[i + 1]
    return len(BOUNDS) - 2, BOUNDS[-2], BOUNDS[-1]

def warp(img, s, tx, ty, rot):
    M = cv2.getRotationMatrix2D((W / 2, H / 2), rot, s); M[0, 2] += tx; M[1, 2] += ty
    return cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)

def dir_blur(img, dx, dy):
    """linear motion blur of length (dx,dy) px"""
    L = int(max(abs(dx), abs(dy)))
    if L < 2: return img
    k = np.zeros((L * 2 + 1, L * 2 + 1), np.float32)
    cv2.line(k, (L - int(dx / 2), L - int(dy / 2)), (L + int(dx / 2), L + int(dy / 2)), 1.0, 1)
    k /= k.sum(); return cv2.filter2D(img, -1, k, borderType=cv2.BORDER_REFLECT)

def rot_blur(img, ang, s, n=7, spread=None):
    """rotate by ang and smear along the arc (spread = arc of the smear, default = the per-frame step)"""
    sp = abs(ang) * 0.5 if spread is None else spread
    acc = np.zeros_like(img, np.float32)
    for k in range(n):
        acc += warp(img, s, 0, 0, ang + sp * (k / (n - 1) - 0.5)).astype(np.float32)
    return (acc / n).astype(np.uint8)

# ------------------------------------------------------------------ element motion blur from optical flow
_prev_small = None
def flow_blur(img, prev, same_scene):
    if prev is None or not same_scene: return img
    g1 = cv2.cvtColor(cv2.resize(img, (270, 480), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2GRAY)
    g0 = cv2.cvtColor(cv2.resize(prev, (270, 480), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2GRAY)
    if np.abs(g1.astype(np.int16) - g0).mean() > 40: return img          # a cut / flash, not motion
    fl = cv2.calcOpticalFlowFarneback(g1, g0, None, 0.5, 4, 21, 3, 7, 1.5, 0)  # where each pixel was in the previous frame
    fl = cv2.GaussianBlur(fl, (0, 0), 2.0) * 4.0
    fl = cv2.resize(fl, (W, H), interpolation=cv2.INTER_LINEAR)
    mag = np.hypot(fl[..., 0], fl[..., 1])
    wgt = np.clip((mag - 5.0) / 10.0, 0, 1)                             # only fast motion (not lips / small gestures)
    if wgt.max() < 0.05: return img
    xs, ys = np.meshgrid(np.arange(W, dtype=np.float32), np.arange(H, dtype=np.float32))
    shutter = 0.55; S = int(min(41, max(9, np.ceil(float(np.percentile(mag[wgt > 0], 99)) * shutter / 2.5)))); acc = np.zeros(img.shape, np.float32)
    for k in range(S):
        u = (k / (S - 1) - 0.5) * shutter
        acc += cv2.remap(img, xs + fl[..., 0] * u, ys + fl[..., 1] * u, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    bl = acc / S
    wgt = cv2.GaussianBlur(wgt, (0, 0), 6)[..., None]
    return (img * (1 - wgt) + bl * wgt).astype(np.uint8)

# ------------------------------------------------------------------ transitions
def white_flash(img, amt=0.85, blur=40):
    b = cv2.GaussianBlur(img, (0, 0), blur).astype(np.float32)
    return np.clip(b * (1 - amt) + 255 * amt * 0.92 + b * 0.08, 0, 255).astype(np.uint8)

def pixel_glitch(img, block=24, k=0):
    sm = cv2.resize(img, (W // block, H // block), interpolation=cv2.INTER_AREA)
    px = cv2.resize(sm, (W, H), interpolation=cv2.INTER_NEAREST).astype(np.float32)
    rng = np.random.default_rng(100 + k)
    out = px.copy()
    for _ in range(14):                                                # shifted horizontal bands
        y0 = int(rng.integers(0, H - 80)); h = int(rng.integers(20, 120)); sh = int(rng.integers(-140, 140))
        out[y0:y0 + h] = np.roll(px[y0:y0 + h], sh, axis=1)
    lum = out.mean(-1, keepdims=True)
    red = np.concatenate([lum * 0.25, lum * 0.25, np.clip(lum * 1.5 + 40, 0, 255)], -1)  # BGR: push to red
    return np.clip(out * 0.45 + red * 0.55, 0, 255).astype(np.uint8)

def rgb_split(img, d=12, tint=(40, 90, 200)):
    b, g, r = cv2.split(img)
    r = np.roll(r, d, 1); b = np.roll(b, -d, 1)
    out = cv2.merge([b, g, r]).astype(np.float32) * 0.85 + np.array(tint, np.float32) * 0.15
    return np.clip(out, 0, 255).astype(np.uint8)

WHIP_OUT = [0.05, 0.18, 0.42, 0.8]      # fraction of travel on the last 4 outgoing frames
WHIP_IN = [0.75, 0.38, 0.14, 0.03]      # remaining travel on the first 4 incoming frames
def transition(img, f):
    """returns (image, camera override dict or None)"""
    for c in CUTS:
        kind, d = TRANS[c]
        k = f - c                                                     # >=0 incoming, <0 outgoing
        if kind == 'flash' and k == 0: return white_flash(img)
        if kind == 'flash2' and k in (0, 1): return white_flash(img, 0.9 if k == 0 else 0.6, 40 if k == 0 else 20)
        if kind == 'flash' and k == -1: return cv2.GaussianBlur(img, (0, 0), 6)
        if kind == 'invert1' and k == 0: return 255 - img
        if kind == 'invert3' and k in (0, 1, 2): return 255 - img
        if kind == 'glitch' and k in (-2, -1): return pixel_glitch(img, 24, k)
        if kind == 'glitch' and k == 0: return white_flash(img, 0.7, 30)
        if kind in ('whip', 'whipv'):
            T = 1400
            if -4 <= k < 0:
                u = WHIP_OUT[k + 4]; v = (WHIP_OUT[k + 4] - (WHIP_OUT[k + 3] if k > -4 else 0)) * T
                tx, ty = (-d * u * T, 0) if kind == 'whip' else (0, -d * u * T)
                im = warp(img, 1.0 + 0.08 * u, tx, ty, 0)
                return dir_blur(im, v * 0.9, 0) if kind == 'whip' else dir_blur(im, 0, v * 0.9)
            if 0 <= k < 4:
                u = WHIP_IN[k]; v = (WHIP_IN[k] - (WHIP_IN[k + 1] if k < 3 else 0)) * T
                tx, ty = (d * u * T, 0) if kind == 'whip' else (0, d * u * T)
                im = warp(img, 1.0 + 0.08 * u, tx, ty, 0)
                return dir_blur(im, v * 0.9, 0) if kind == 'whip' else dir_blur(im, 0, v * 0.9)
        if kind == 'roll':
            if -5 <= k < 0:
                u = e_out((k + 6) / 5) ** 2; ang = 25 * d * u
                return rot_blur(img, ang, 1.0 + 0.10 * u, 9, spread=6 + 10 * u) if u > 0.15 else warp(img, 1 + 0.1 * u, 0, 0, ang)
            if k == 0: return rgb_split(rot_blur(img, -14 * d, 1.14, 9, spread=14), 12)
            if 1 <= k < 5:
                u = 1 - e_out(k / 5); ang = -12 * d * u
                return rot_blur(img, ang, 1.0 + 0.08 * u, 7, spread=abs(ang) * 0.6) if abs(ang) > 2 else warp(img, 1 + 0.08 * u, 0, 0, ang)
    if f >= N - 8:                                                    # end: scale down and fade to black
        u = e_out((f - (N - 8)) / 7)
        im = warp(img, 1.0 - 0.12 * u, 0, 0, 0)
        return (im.astype(np.float32) * (1 - u)).astype(np.uint8)
    return None

def camera(img, f):
    i, a, b = scene_of(f)
    for d0, d1 in DESIGNED:                                           # inside a designed transition: hold the camera steady
        if d0 <= f < d1: return img
    s0, s1, (x0, x1), (y0, y1), (r0, r1) = cam_keys(i, a, b)
    u = eio((f - a) / max(1, b - a - 1))
    return warp(img, s0 + (s1 - s0) * u, x0 + (x1 - x0) * u, y0 + (y1 - y0) * u, r0 + (r1 - r0) * u)

def frames():
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', SRC, '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], stdout=subprocess.PIPE)
    while True:
        buf = p.stdout.read(W * H * 3)
        if len(buf) < W * H * 3: break
        yield np.frombuffer(buf, np.uint8).reshape(H, W, 3)

def main():
    want = set(int(x) for x in PREVIEW.split(',')) if PREVIEW else None
    out = None
    if not want:
        out = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', '30', '-i', '-',
                                '-c:v', 'libx264', '-preset', 'medium', '-crf', '14', '-pix_fmt', 'yuv420p', DST], stdin=subprocess.PIPE)
    prev = None; prev_scene = -1
    for f, img in enumerate(frames()):
        sc = scene_of(f)[0]
        need = want is None or any(abs(f - w) <= 1 for w in want)
        if need:
            im = img if 979 <= f < 1098 else flow_blur(img, prev, sc == prev_scene)
            im = camera(im, f)
            t = transition(im if True else img, f)
            im = t if t is not None else im
            if want is not None and f in want: cv2.imwrite(os.path.join(HERE, f'v5_preview_{f:04d}.jpg'), im, [cv2.IMWRITE_JPEG_QUALITY, 88])
            if out: out.stdin.write(im.tobytes())
        prev = img; prev_scene = sc
        if f % 100 == 0: print('frame', f, flush=True)
    if out: out.stdin.close(); out.wait()
    json.dump({str(c): TRANS[c][0] for c in CUTS}, open(os.path.join(HERE, 'transitions_v5.json'), 'w'), indent=1)
    print('MOTION_DONE')

if __name__ == '__main__':
    main()
