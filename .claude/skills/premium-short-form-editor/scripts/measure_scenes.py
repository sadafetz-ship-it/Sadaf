#!/usr/bin/env python3
"""Measure a reference edit scene by scene.

For each video:
  * hard-cut detection (HSV histogram distance + pixel difference, adaptive)
  * per scene: duration, palette (k-means in Lab, hex + share), mean luma,
    saturation, grain estimate, sharpness curve
  * camera motion: frame-to-frame similarity transform (ORB + RANSAC)
    -> cumulative zoom %, pan px, rotation, shake (jitter), zoom punches
  * transition signature at each cut: defocus out/in, flash, dip to black,
    inverted frames, zoom ramp
  * a contact sheet with the middle frame of every scene

Usage:
  python3 measure_scenes.py OUTDIR video1.mp4 [video2.mp4 ...]
Writes OUTDIR/<stem>.json and OUTDIR/<stem>_scenes.jpg
"""
import cv2, json, sys, os
import numpy as np

AW = 360  # analysis width


def hexc(bgr):
    b, g, r = [int(x) for x in bgr]
    return '#%02X%02X%02X' % (r, g, b)


def palette(img, k=5):
    small = cv2.resize(img, (90, 160), interpolation=cv2.INTER_AREA)
    lab = cv2.cvtColor(small, cv2.COLOR_BGR2LAB).reshape(-1, 3).astype(np.float32)
    crit = (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 30, 0.5)
    _, lbl, cen = cv2.kmeans(lab, k, None, crit, 3, cv2.KMEANS_PP_CENTERS)
    cnt = np.bincount(lbl.ravel(), minlength=k) / len(lbl)
    cen_bgr = cv2.cvtColor(cen.reshape(1, -1, 3).astype(np.uint8), cv2.COLOR_LAB2BGR).reshape(-1, 3)
    order = np.argsort(-cnt)
    return [{'hex': hexc(cen_bgr[i]), 'share': round(float(cnt[i]), 3)} for i in order]


def grain(gray):
    g = gray.astype(np.float32)
    hp = g - cv2.medianBlur(gray, 3).astype(np.float32)
    gx = cv2.Sobel(g, cv2.CV_32F, 1, 0); gy = cv2.Sobel(g, cv2.CV_32F, 0, 1)
    flat = (np.hypot(gx, gy) < 12)
    return float(hp[flat].std()) if flat.sum() > 500 else None


def motion(prev, cur, orb, bf):
    k1, d1 = orb.detectAndCompute(prev, None)
    k2, d2 = orb.detectAndCompute(cur, None)
    if d1 is None or d2 is None or len(k1) < 12 or len(k2) < 12:
        return None
    m = bf.match(d1, d2)
    if len(m) < 12:
        return None
    p1 = np.float32([k1[x.queryIdx].pt for x in m]); p2 = np.float32([k2[x.trainIdx].pt for x in m])
    M, inl = cv2.estimateAffinePartial2D(p1, p2, method=cv2.RANSAC, ransacReprojThreshold=2.0)
    if M is None or inl is None or inl.sum() < 10:
        return None
    s = float(np.hypot(M[0, 0], M[1, 0])); rot = float(np.degrees(np.arctan2(M[1, 0], M[0, 0])))
    return s, float(M[0, 2]), float(M[1, 2]), rot, int(inl.sum())


def main():
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    orb = cv2.ORB_create(600); bf = cv2.BFMatcher(cv2.NORM_HAMMING, crossCheck=True)
    for path in sys.argv[2:]:
        stem = os.path.splitext(os.path.basename(path))[0]
        cap = cv2.VideoCapture(path); fps = cap.get(cv2.CAP_PROP_FPS) or 30
        W0 = int(cap.get(3)); H0 = int(cap.get(4))
        frames, F = [], []
        prev_g = prev_h = None
        while True:
            ok, fr = cap.read()
            if not ok: break
            h = int(fr.shape[0] * AW / fr.shape[1]); sm = cv2.resize(fr, (AW, h), interpolation=cv2.INTER_AREA)
            g = cv2.cvtColor(sm, cv2.COLOR_BGR2GRAY)
            hsv = cv2.cvtColor(sm, cv2.COLOR_BGR2HSV)
            hist = cv2.calcHist([hsv], [0, 1, 2], None, [16, 8, 8], [0, 180, 0, 256, 0, 256]); cv2.normalize(hist, hist)
            rec = {'luma': float(g.mean()), 'sat': float(hsv[..., 1].mean()),
                   'sharp': float(cv2.Laplacian(g, cv2.CV_32F).var()),
                   'hd': 0.0 if prev_h is None else float(1 - cv2.compareHist(prev_h, hist, cv2.HISTCMP_CORREL)),
                   'pd': 0.0 if prev_g is None else float(np.abs(g.astype(np.int16) - prev_g).mean()),
                   'inv': 0.0 if prev_g is None else float(np.corrcoef(g.ravel(), prev_g.ravel())[0, 1])}
            rec['mot'] = None if prev_g is None else motion(prev_g.astype(np.uint8), g, orb, bf)
            F.append(rec); frames.append(sm)
            prev_g = g.astype(np.int16); prev_h = hist
        n = len(F)
        hd = np.array([f['hd'] for f in F]); pd = np.array([f['pd'] for f in F])
        # adaptive cut test: large histogram jump or pixel jump vs local median, no motion fit
        cuts = [0]
        for i in range(1, n):
            lo, hi = max(1, i - 8), min(n, i + 8)
            med = np.median(pd[lo:hi]) + 1
            fit = F[i]['mot'] is not None and F[i]['mot'][4] > 60
            big = (hd[i] > 0.45) or (pd[i] > 3.2 * med and pd[i] > 14)
            if big and not (fit and hd[i] < 0.6) and i - cuts[-1] >= 4:
                cuts.append(i)
        cuts.append(n)
        scenes = []
        for a, b in zip(cuts[:-1], cuts[1:]):
            mid = (a + b) // 2
            fr = frames[mid]; g = cv2.cvtColor(fr, cv2.COLOR_BGR2GRAY)
            zs, tx, ty, rot, jit = 1.0, 0.0, 0.0, 0.0, []
            punches = []; curve = [0.0]
            for i in range(a + 1, b):
                m = F[i]['mot']
                if not m:
                    curve.append(curve[-1]); continue
                zs *= m[0]; curve.append(round((zs - 1) * 100, 2)); tx += m[1]; ty += m[2]; rot += m[3]; jit.append((m[1], m[2]))
                if abs(m[0] - 1) > 0.025: punches.append([i, round((m[0] - 1) * 100, 1)])
            jit = np.array(jit) if jit else np.zeros((0, 2))
            shake = float(np.abs(np.diff(jit, axis=0)).mean()) if len(jit) > 3 else 0.0
            sc = AW / W0
            cam = {'zoom_pct': round((zs - 1) * 100, 1), 'pan_x_px': round(tx / sc), 'pan_y_px': round(ty / sc),
                   'rot_deg': round(rot, 2), 'shake_px': round(shake / sc, 1), 'tracked_frames': int(len(jit)),
                   'zoom_punches': punches[:8], 'zoom_curve_pct': curve}
            dur = (b - a) / fps
            if len(jit) < 0.4 * max(1, b - a - 1): kind = 'untracked (graphic/blur)'
            elif abs(cam['zoom_pct']) < 1.5 and abs(cam['pan_x_px']) < 15 and abs(cam['pan_y_px']) < 15: kind = 'static'
            elif cam['zoom_pct'] >= 1.5: kind = 'push-in'
            elif cam['zoom_pct'] <= -1.5: kind = 'pull-out'
            else: kind = 'pan'
            if cam['shake_px'] > 3: kind += '+shake'
            if punches: kind += '+punch'
            cam['kind'] = kind
            sh = np.array([F[i]['sharp'] for i in range(a, b)])
            scenes.append({'i': len(scenes), 'start_f': a, 'end_f': b - 1, 't0': round(a / fps, 2), 't1': round(b / fps, 2),
                           'dur_s': round(dur, 2), 'palette': palette(fr), 'luma': round(float(g.mean()), 1),
                           'sat': round(float(np.mean([F[i]['sat'] for i in range(a, b)])), 1),
                           'grain': None if grain(g) is None else round(grain(g), 2),
                           'sharp_first4': [round(float(x)) for x in sh[:4]], 'sharp_med': round(float(np.median(sh))),
                           'sharp_last4': [round(float(x)) for x in sh[-4:]], 'camera': cam})
        # transitions
        trans = []
        for s0, s1 in zip(scenes[:-1], scenes[1:]):
            c = s1['start_f']
            def ratio(lst, med): return round(min(lst) / med, 2) if med > 0 and lst else None
            out_r = ratio(s0['sharp_last4'], s0['sharp_med']); in_r = ratio(s1['sharp_first4'], s1['sharp_med'])
            lum = [F[i]['luma'] for i in range(max(0, c - 4), min(n, c + 4))]
            tags = []
            if out_r is not None and out_r < 0.45: tags.append('defocus-out')
            if in_r is not None and in_r < 0.45: tags.append('defocus-in')
            if max(lum) > max(s0['luma'], s1['luma']) + 40: tags.append('flash')
            if min(lum) < 12 and min(s0['luma'], s1['luma']) > 30: tags.append('dip-black')
            if any(F[i]['inv'] < -0.3 for i in range(c, min(n, c + 4))): tags.append('inverted-frames')
            zz = [F[i]['mot'][0] for i in range(max(1, c - 4), c) if F[i]['mot']]
            if zz and abs(np.prod(zz) - 1) > 0.06: tags.append('zoom-ramp-out')
            sc_ = [F[i]['sharp'] for i in range(n)]
            k_out = 0
            while k_out < 15 and c - 1 - k_out > s0['start_f'] and sc_[c - 1 - k_out] < 0.45 * s0['sharp_med']: k_out += 1
            k_in = 0
            while k_in < 15 and c + k_in < s1['end_f'] and sc_[c + k_in] < 0.45 * s1['sharp_med']: k_in += 1
            trans.append({'at_f': c, 'blur_out_frames': k_out, 'blur_in_frames': k_in, 't': round(c / fps, 2), 'tags': tags or ['hard-cut'],
                          'sharp_out_ratio': out_r, 'sharp_in_ratio': in_r})
        res = {'file': os.path.basename(path), 'w': W0, 'h': H0, 'fps': fps, 'frames': n,
               'dur_s': round(n / fps, 2), 'n_scenes': len(scenes),
               'mean_shot_s': round(n / fps / len(scenes), 2), 'scenes': scenes, 'transitions': trans,
               'luma_curve': [round(f['luma']) for f in F], 'sharp_curve': [round(f['sharp']) for f in F]}
        json.dump(res, open(os.path.join(out, stem + '.json'), 'w'), indent=1)
        # contact sheet of scene middles
        tw, th, per = 200, int(200 * H0 / W0), 8
        rows = (len(scenes) + per - 1) // per
        sheet = np.full((rows * (th + 34), per * tw, 3), 255, np.uint8)
        for s in scenes:
            r, c = divmod(s['i'], per)
            im = cv2.resize(frames[(s['start_f'] + s['end_f']) // 2], (tw, th))
            y = r * (th + 34); sheet[y:y + th, c * tw:c * tw + tw] = im
            cv2.putText(sheet, 'S%d %.1f-%.1fs' % (s['i'], s['t0'], s['t1']), (c * tw + 3, y + th + 14), 0, 0.42, (0, 0, 0), 1)
            cv2.putText(sheet, s['camera']['kind'][:26], (c * tw + 3, y + th + 29), 0, 0.36, (60, 60, 200), 1)
        cv2.imwrite(os.path.join(out, stem + '_scenes.jpg'), sheet, [cv2.IMWRITE_JPEG_QUALITY, 80])
        print(stem, n, 'frames', len(scenes), 'scenes', flush=True)


if __name__ == '__main__':
    main()
