"""Cut the speaker out of base.mp4 for a frame range -> transparent WebM (VP9 + alpha)."""
import sys, subprocess, numpy as np, mediapipe as mp
from mediapipe.tasks import python as mpp
from mediapipe.tasks.python import vision
from PIL import Image, ImageFilter
model, src, f0, f1, out = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), sys.argv[5]
W, H = 1920, 1080
seg = vision.ImageSegmenter.create_from_options(vision.ImageSegmenterOptions(
    base_options=mpp.BaseOptions(model_asset_path=model), output_confidence_masks=True))
dec = subprocess.Popen(["ffmpeg", "-v", "error", "-i", src, "-vf", f"select='between(n\\,{f0}\\,{f1-1})'", "-vsync", "0",
                        "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{W}x{H}", "-r", "30", "-i", "-",
                        "-c:v", "libvpx-vp9", "-pix_fmt", "yuva420p", "-b:v", "6M", "-auto-alt-ref", "0", out], stdin=subprocess.PIPE)
n = 0; prev = None
while True:
    buf = dec.stdout.read(W * H * 3)
    if len(buf) < W * H * 3: break
    rgb = np.frombuffer(buf, np.uint8).reshape(H, W, 3)
    res = seg.segment(mp.Image(image_format=mp.ImageFormat.SRGB, data=np.ascontiguousarray(rgb)))
    m = [np.squeeze(res.confidence_masks[k].numpy_view()) for k in (1, 2, 3, 4)]
    a = np.clip(m[0] + m[1] + m[2] + m[3], 0, 1)   # person only (hair, body, face, clothes); excludes props like the mic
    a = np.array(Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).resize((W, H), Image.BILINEAR).filter(ImageFilter.GaussianBlur(1.5))).astype(np.float32)
    if prev is not None: a = 0.6 * a + 0.4 * prev          # light temporal smoothing against edge flicker
    prev = a
    rgba = np.dstack([rgb, a.astype(np.uint8)])
    enc.stdin.write(rgba.tobytes()); n += 1
enc.stdin.close(); enc.wait(); print(out, n, "frames")
