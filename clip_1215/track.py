"""Track the speaker's nose on every frame of every EDL shot.
1) MediaPipe Face Landmarker (nose-tip landmark 1) on the full frame and a face ROI.
2) Shots where it misses (the interviewer is side-on) use Lucas-Kanade optical flow on corner points
   around the face, anchored to the MediaPipe hits (or a hand-set start point), so the path is continuous.
3) Gaussian smoothing (sigma 12 f) per shot.
Writes tracks.json in 1280x720 master coordinates.
Usage: python3 track.py edl.json upright.mp4 face_landmarker.task tracks.json"""
import json, sys, cv2, numpy as np, mediapipe as mp
from mediapipe.tasks.python import vision, BaseOptions
edl, up, model, out = sys.argv[1:5]
E = json.load(open(edl)); FPS = E["fps"]
lm = vision.FaceLandmarker.create_from_options(vision.FaceLandmarkerOptions(
    base_options=BaseOptions(model_asset_path=model), num_faces=1,
    min_face_detection_confidence=0.2, min_face_presence_confidence=0.2))
DEFAULT = {"INT": (618, 285), "GST": (540, 280)}  # hand-set nose start points (checked on stills)
cap = cv2.VideoCapture(up)

def detect(img, guess):
    gx, gy = guess
    for (x0, y0, S) in [(0, 0, None), (int(np.clip(gx - 320, 0, 640)), 0, 640)]:
        im = img if S is None else img[y0:y0 + S, x0:x0 + S]
        r = lm.detect(mp.Image(image_format=mp.ImageFormat.SRGB, data=cv2.cvtColor(im, cv2.COLOR_BGR2RGB).copy()))
        if r.face_landmarks:
            f = r.face_landmarks[0]; h, w = im.shape[:2]
            return f[1].x * w + x0, f[1].y * h + y0
    return None

def gsmooth(a, sigma):
    r = int(3 * sigma); k = np.exp(-0.5 * (np.arange(-r, r + 1) / sigma) ** 2); k /= k.sum()
    return np.convolve(np.pad(a, r, mode="edge"), k, mode="valid")

res = []
for si, seg in enumerate(E["segments"]):
    who = seg["angle"][:3]
    f0, f1 = round(seg["v"][0] * FPS), round(seg["v"][1] * FPS)
    cap.set(cv2.CAP_PROP_POS_FRAMES, f0)
    frames = [cap.read()[1] for _ in range(f0, f1)]
    det = [detect(im, DEFAULT[who]) for im in frames]
    # optical flow: cumulative median motion of corners inside a box around the face
    flow = [np.zeros(2)]
    g_prev = cv2.cvtColor(frames[0], cv2.COLOR_BGR2GRAY)
    anchor = next((d for d in det if d), DEFAULT[who])
    pos = np.array(anchor if det[0] else DEFAULT[who], float)
    for i in range(1, len(frames)):
        g = cv2.cvtColor(frames[i], cv2.COLOR_BGR2GRAY)
        mask = np.zeros_like(g_prev); x, y = int(pos[0] + flow[-1][0]), int(pos[1] + flow[-1][1])
        cv2.rectangle(mask, (x - 90, y - 110), (x + 60, y + 60), 255, -1)
        p0 = cv2.goodFeaturesToTrack(g_prev, 80, 0.01, 5, mask=mask)
        d = np.zeros(2)
        if p0 is not None:
            p1, st, _ = cv2.calcOpticalFlowPyrLK(g_prev, g, p0, None, winSize=(21, 21), maxLevel=3)
            good = st.ravel() == 1
            if good.sum() > 5: d = np.median((p1 - p0).reshape(-1, 2)[good], axis=0)
        flow.append(flow[-1] + d); g_prev = g
    flow = np.array(flow)
    hits = [i for i, d in enumerate(det) if d]
    if len(hits) >= 0.6 * len(det):          # MediaPipe path, gaps interpolated
        idx = np.arange(len(det))
        xs = np.interp(idx, hits, [det[i][0] for i in hits]); ys = np.interp(idx, hits, [det[i][1] for i in hits])
        method = "mediapipe"
    else:                                    # flow path, offset fitted to the MediaPipe hits
        base = flow + np.array(DEFAULT[who])
        if hits:
            off = np.median([np.array(det[i]) - base[i] for i in hits], axis=0)
            base = base + off
        xs, ys = base[:, 0], base[:, 1]
        method = f"optical-flow ({len(hits)} anchors)"
    sx, sy = gsmooth(xs, 12.0), gsmooth(ys, 12.0)
    res.append({"shot": si + 1, "angle": seg["angle"], "f0": f0, "method": method,
                "detected": len(hits), "frames": len(det),
                "nose_raw": [[round(float(a), 1), round(float(b), 1)] for a, b in zip(xs, ys)],
                "nose": [[round(float(a), 2), round(float(b), 2)] for a, b in zip(sx, sy)]})
    print(f"shot {si+1:2d} {seg['angle']:9s} {method:28s} hits {len(hits)}/{len(det)}  nose x {sx.min():.0f}-{sx.max():.0f}  y {sy.min():.0f}-{sy.max():.0f}", flush=True)
json.dump(res, open(out, "w"))
