"""World-space board + virtual camera + shutter-sample motion blur (After Effects-like), numpy/cv2 only.

    from shutter_cam import Cam, shoot, cam_lerp, anchored, shutter
    world = big RGB float32 canvas (the whole area the camera will see), origin offset X0 (world x = canvas x + X0)
    a = shutter(lambda f: shoot(world, cam_at(f), X0), fr, samples=48)      # motion-blurred frame

Rules learned (smooth_motion.md): one continuous camera (no jump between layouts), zoom interpolated in log space,
samples so one step <= 2.5 px, textures generated over the whole canvas (never reflect-pad: mirrored knots show).
Self-test:  python3 -I shutter_cam.py out.jpg   (renders a strip: slide-in, re-frame, camera fly)
"""
import math, sys
import numpy as np, cv2

W, H = 1080, 1920


class Cam:
    """zoom z and world centre (cx, cy): screen = z * (world - c) + screen_centre"""
    def __init__(self, z, cx, cy): self.z, self.cx, self.cy = float(z), float(cx), float(cy)


def anchored(z, world_pt, screen_pt):
    """camera of zoom z that keeps world_pt at screen_pt (re-frame cut / push on an anchor)"""
    return Cam(z, world_pt[0] - (screen_pt[0] - W / 2) / z, world_pt[1] - (screen_pt[1] - H / 2) / z)


def eio(u):
    u = min(1.0, max(0.0, u)); return 4 * u ** 3 if u < .5 else 1 - (-2 * u + 2) ** 3 / 2


def e_out(u):  # bezier(.16,1,.3,1) approximated by an expo-out
    u = min(1.0, max(0.0, u)); return 1 - 2 ** (-10 * u) if u < 1 else 1.0


def cam_lerp(a, b, u):
    """eased fly from camera a to b: log-space zoom, linear centre"""
    z = math.exp(math.log(a.z) + (math.log(b.z) - math.log(a.z)) * u)
    return Cam(z, a.cx + (b.cx - a.cx) * u, a.cy + (b.cy - a.cy) * u)


def shoot(world, cam, X0=0.0, Y0=0.0):
    z = cam.z
    M = np.float32([[z, 0, z * (X0 - cam.cx) + W / 2], [0, z, z * (Y0 - cam.cy) + H / 2]])
    return cv2.warpAffine(world, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)


def shutter(render, fr, samples=24, angle=180):
    """average render(t) over a shutter centred on frame fr (180 deg = +-0.25 f)"""
    if samples <= 1: return render(fr)
    half = angle / 360 / 2
    acc = None
    for k in range(samples):
        t = fr - half + 2 * half * k / (samples - 1)
        r = render(t).astype(np.float32); acc = r if acc is None else acc + r
    return acc / samples


def samples_for(px_per_frame, angle=180, step=2.5, lo=6, hi=64):
    return int(min(hi, max(lo, math.ceil(abs(px_per_frame) * angle / 360 / step))))


def over(dst, layer_rgba, x, y):
    """alpha-composite a float RGBA layer onto float RGB dst at (x, y) (top-left), clipped"""
    h, w = layer_rgba.shape[:2]; x0, y0 = int(round(x)), int(round(y))
    xa, ya, xb, yb = max(0, x0), max(0, y0), min(dst.shape[1], x0 + w), min(dst.shape[0], y0 + h)
    if xa >= xb or ya >= yb: return dst
    L = layer_rgba[ya - y0:yb - y0, xa - x0:xb - x0]; a = L[..., 3:4] / 255.0
    dst[ya:yb, xa:xb] = dst[ya:yb, xa:xb] * (1 - a) + L[..., :3] * a
    return dst


def _selftest(out):
    X0, WW, WH = -450, 1530, 2750
    yy, xx = np.mgrid[0:WH, 0:WW].astype(np.float32)
    g = np.random.default_rng(1).normal(0, 1, (12, 40)).astype(np.float32)
    u = xx + cv2.resize(g, (WW, WH), interpolation=cv2.INTER_CUBIC) * 40
    lum = 0.5 + 0.12 * np.sin(u / 9) + 0.1 * np.sin(u / 41)
    wood = np.stack([lum * 178, lum * 112, lum * 70], -1).astype(np.float32)
    card = np.zeros((900, 700, 4), np.float32); card[..., :3] = (236, 232, 226); card[..., 3] = 255
    card[40:860, 40:660, :3] = (60, 90, 140)
    A, Fc = Cam(1, 210, 1660), Cam(1, 540, 960)

    def world_at(t):
        w = wood.copy(); dx = 1100 * (1 - e_out((t - 0) / 13))
        return over(w, card, 230 + 450 + dx, 1000)

    def cam_at(t):
        if t < 40: return A if t < 25 else anchored(1.35, (-30, 2000), (300, 1300))
        return cam_lerp(anchored(1.35, (-30, 2000), (300, 1300)), Fc, eio((t - 40) / 8))
    frames = []
    for fr in (2, 6, 20, 30, 42, 44, 46, 50):
        if fr < 14: im = shutter(lambda t: shoot(world_at(t), A, X0), fr, 32)
        elif 40 <= fr <= 48: wd = world_at(fr); im = shutter(lambda t: shoot(wd, cam_at(t), X0), fr, 48)
        else: im = shoot(world_at(fr), cam_at(fr), X0)
        frames.append(cv2.resize(np.clip(im, 0, 255).astype(np.uint8), (216, 384)))
    cv2.imwrite(out, cv2.cvtColor(np.hstack(frames), cv2.COLOR_RGB2BGR)); print('wrote', out)


if __name__ == '__main__':
    _selftest(sys.argv[1] if len(sys.argv) > 1 else 'shutter_cam_selftest.jpg')
