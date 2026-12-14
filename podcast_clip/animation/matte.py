# usage: matte.py model.onnx video.mp4 outdir frame1 frame2 ... (or a-b ranges)
import sys, os, subprocess, numpy as np, onnxruntime as ort
from PIL import Image
model, video, out = sys.argv[1:4]
frames=[]
for a in sys.argv[4:]:
    if '-' in a: s,e=map(int,a.split('-')); frames+=range(s,e)
    else: frames.append(int(a))
os.makedirs(out, exist_ok=True)
sess = ort.InferenceSession(model, providers=['CPUExecutionProvider'])
iname = sess.get_inputs()[0].name
W,H=1080,1920
raw = subprocess.run(['ffmpeg','-v','error','-i',video,'-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True).stdout
n=len(raw)//(W*H*3)
want=set(frames)
for i in range(n):
    if i not in want: continue
    img=np.frombuffer(raw,np.uint8,W*H*3,i*W*H*3).reshape(H,W,3)
    small=Image.fromarray(img).resize((384,672),Image.BILINEAR)
    x=(np.asarray(small,np.float32)/255-0.5)/0.5
    x=x.transpose(2,0,1)[None]
    m=sess.run(None,{iname:x})[0][0,0]
    m=np.asarray(Image.fromarray((np.clip(m,0,1)*255).astype(np.uint8)).resize((W,H),Image.BILINEAR))
    rgba=np.dstack([img,m])
    Image.fromarray(rgba,'RGBA').save(f'{out}/m{i:04d}.png')
print('done',len(want))
