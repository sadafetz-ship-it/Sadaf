#!/usr/bin/env python3
"""OCR every Nth frame of a video and save an on-screen-text timeline.

Frames that barely changed since the last OCR'd frame reuse its result.
Boxes are given in 1080-wide coordinates.

Usage: python3 ocr_timeline.py OUT.json video.mp4 [--step 2] [--width 720]
"""
import cv2, json, sys, argparse
import numpy as np
from rapidocr_onnxruntime import RapidOCR

ap = argparse.ArgumentParser()
ap.add_argument('out'); ap.add_argument('video')
ap.add_argument('--step', type=int, default=2); ap.add_argument('--width', type=int, default=720)
a = ap.parse_args()
ocr = RapidOCR()
cap = cv2.VideoCapture(a.video); fps = cap.get(cv2.CAP_PROP_FPS) or 30
W0 = cap.get(3); k = 1080.0 / a.width
res, last_thumb, last = [], None, []
i = 0
while True:
    ok, fr = cap.read()
    if not ok: break
    if i % a.step == 0:
        sm = cv2.resize(fr, (a.width, int(fr.shape[0] * a.width / fr.shape[1])), interpolation=cv2.INTER_AREA)
        th = cv2.resize(cv2.cvtColor(sm, cv2.COLOR_BGR2GRAY), (180, int(180 * sm.shape[0] / sm.shape[1]))).astype(np.int16)
        if last_thumb is None or np.abs(th - last_thumb).mean() > 1.2:
            r, _ = ocr(sm)
            last = []
            for box, txt, conf in (r or []):
                xs = [p[0] for p in box]; ys = [p[1] for p in box]
                last.append({'text': txt, 'conf': round(float(conf), 2),
                             'x': round(min(xs) * k), 'y': round(min(ys) * k),
                             'w': round((max(xs) - min(xs)) * k), 'h': round((max(ys) - min(ys)) * k)})
            last_thumb = th
        res.append({'f': i, 't': round(i / fps, 3), 'items': last})
    i += 1
json.dump({'video': a.video, 'fps': fps, 'step': a.step, 'frames': res}, open(a.out, 'w'))
print('done', a.out, len(res))
