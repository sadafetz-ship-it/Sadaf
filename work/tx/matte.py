import sys, numpy as np, mediapipe as mp
from mediapipe.tasks import python as mpp
from mediapipe.tasks.python import vision
from PIL import Image, ImageFilter
model, src, out = sys.argv[1:4]
seg = vision.ImageSegmenter.create_from_options(vision.ImageSegmenterOptions(
    base_options=mpp.BaseOptions(model_asset_path=model), output_confidence_masks=True))
img = Image.open(src).convert('RGB')
res = seg.segment(mp.Image(image_format=mp.ImageFormat.SRGB, data=np.array(img)))
# multiclass: 0 background, 1 hair, 2 body-skin, 3 face-skin, 4 clothes, 5 others
bg = np.squeeze(res.confidence_masks[0].numpy_view())
alpha = np.clip(1.0 - bg, 0, 1)
a = Image.fromarray((alpha * 255).astype(np.uint8)).resize(img.size).filter(ImageFilter.GaussianBlur(1.2))
rgba = img.copy(); rgba.putalpha(a); rgba.save(out)
print(out, 'person px %.1f%%' % (100 * (np.array(a) > 128).mean()))
