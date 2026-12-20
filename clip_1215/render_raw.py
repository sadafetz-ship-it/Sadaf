"""Render the multicam vertical clip from edl.json.

Video: frames from upright.mp4 (rotated + cropped 1280x720 master), each shot cropped
to 9:16 at its camera "angle" (zoom + centre), with the skill's settle-out move
(104% -> 100%, ease-out, 12 f), resampled with Lanczos to 1080x1920.
Audio: source audio cut at the same frame-quantised times, 8 ms fades at real jumps.
Face tracking: the crop follows tracks.json (smoothed nose), so the nose sits on the vertical
centre line and at NOSE_Y of the frame height (upper half); the crop is clamped inside the source.
Writes frames.csv (one row per output frame).
Usage: python3 render_raw.py edl.json source.mp4 upright.mp4 tracks.json out.mp4
"""
import json, subprocess, sys
import cv2, numpy as np

edl_p, src, upright, tracks_p, out = sys.argv[1:6]
T = json.load(open(tracks_p)); NOSE_Y = 0.36
rows = ["out_frame,time_s,shot,angle,src_frame,nose_x,nose_y,crop_x,crop_y,crop_w,crop_h,nose_out_x,nose_out_y"]
of = 0
E = json.load(open(edl_p))
FPS = E["fps"]; OW, OH = 1080, 1920; SW, SH = 1280, 720
BASE_W, BASE_H = SH * 9 / 16, SH  # 405 x 720 at zoom 1

def fr(t): return int(round(t * FPS))

def ease_out(x): return 1 - (1 - x) ** 3

cap = cv2.VideoCapture(upright)
ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24",
                       "-s", f"{OW}x{OH}", "-r", str(FPS), "-i", "-",
                       "-c:v", "libx264", "-crf", "14", "-preset", "slow", "-pix_fmt", "yuv420p",
                       "/tmp/claude-0/s/498009736974/scratchpad/video_only.mp4"], stdin=subprocess.PIPE)
sharpen = np.array([[0, -0.25, 0], [-0.25, 2, -0.25], [0, -0.25, 0]], np.float32)

audio_parts = []
for si, seg in enumerate(E["segments"]):
    a = E["angles"][seg["angle"]]; tr = T[si]
    f0, f1 = fr(seg["v"][0]), fr(seg["v"][1])
    n = f1 - f0
    at0 = seg.get("a", seg["v"])[0]
    audio_parts.append((at0 if "a" in seg else fr(at0) / FPS, n / FPS, seg.get("fade_in", 0.008)))
    cap.set(cv2.CAP_PROP_POS_FRAMES, f0)
    settle = seg.get("settle", True)
    for i in range(n):
        ok, img = cap.read()
        if not ok: break
        s = 1.0 + (0.04 * (1 - ease_out(min(i / 12, 1))) if settle else 0)
        z = a["zoom"] * s
        w, h = BASE_W / z, BASE_H / z
        nx, ny = tr["nose"][i]
        x0 = min(max(nx - w / 2, 0), SW - w)
        y0 = min(max(ny - NOSE_Y * h, 0), SH - h)
        rows.append(f"{of},{of/FPS:.3f},{si+1},{seg['angle']},{f0+i},{nx:.1f},{ny:.1f},{x0:.1f},{y0:.1f},{w:.1f},{h:.1f},{(nx-x0)/w*OW:.0f},{(ny-y0)/h*OH:.0f}")
        of += 1
        sx = OW / w
        M = np.float32([[sx, 0, -x0 * sx], [0, sx, -y0 * sx]])
        frame = cv2.warpAffine(img, M, (OW, OH), flags=cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_REFLECT)
        frame = cv2.addWeighted(frame, 0.65, cv2.filter2D(frame, -1, sharpen), 0.35, 0)
        ff.stdin.write(frame.tobytes())
ff.stdin.close(); ff.wait()
open("frames.csv", "w").write("\n".join(rows) + "\n")

# audio: merge contiguous parts, fade only at true jumps
merged = []
for st, d, fi in audio_parts:
    if merged and abs(merged[-1][0] + merged[-1][1] - st) < 1e-3:
        merged[-1] = (merged[-1][0], merged[-1][1] + d, merged[-1][2])
    else:
        merged.append((st, d, fi))
fc, labels = [], []
for k, (st, d, fi) in enumerate(merged):
    fc.append(f"[0:a]atrim=start={st:.4f}:duration={d:.4f},asetpts=PTS-STARTPTS,"
              f"afade=t=in:d={fi},afade=t=out:st={d-0.008:.4f}:d=0.008[a{k}]")
    labels.append(f"[a{k}]")
fc.append("".join(labels) + f"concat=n={len(labels)}:v=0:a=1,loudnorm=I=-14:TP=-1.5:LRA=11[aout]")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src, "-i",
                "/tmp/claude-0/s/498009736974/scratchpad/video_only.mp4",
                "-filter_complex", ";".join(fc), "-map", "1:v", "-map", "[aout]",
                "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-shortest",
                "-movflags", "+faststart", out], check=True)
print("total", sum(p[1] for p in audio_parts), "s;", len(E["segments"]), "shots")
