import cv2, numpy as np, json, sys, subprocess
src, dj, out = sys.argv[1:4]
d = json.load(open(dj)); fps=d['fps']; N=d['N']; W=d['W']; H=d['H']; cuts=d['cuts']
CW = int(round(H*9/16)) // 2 * 2
det = {int(k):v for k,v in d['det'].items()}
shot = np.array([max(k for k,c in enumerate(cuts) if c<=i/fps) for i in range(N)])
cx = np.zeros(N)
for s in np.unique(shot):
    idx = np.where(shot==s)[0]
    pts = [(i,det[i]) for i in idx if i in det and not (s==10 and det[i] < W/2)]
    if not pts: cx[idx]=W/2; continue
    xs = np.array([p[1] for p in pts]); ii = np.array([p[0] for p in pts])
    k=4; xs = np.array([np.median(xs[max(0,j-k):j+k+1]) for j in range(len(xs))])   # kill outliers
    raw = np.interp(idx, ii, xs)
    if len(idx) < 2.5*fps:                       # short shot: locked-off frame
        sm = np.full(len(idx), np.median(raw))
    else:                                        # gentle gaussian pan (sigma 1.2 s), reflect at shot edges
        sig = 1.2*fps; r = int(3*sig); ker = np.exp(-0.5*(np.arange(-r,r+1)/sig)**2); ker/=ker.sum()
        sm = np.convolve(np.pad(raw,r,mode='reflect'), ker, mode='valid')
    cx[idx] = sm
    err = np.abs(raw-sm).max(); print(f"shot {s:2d} @{cuts[s]:6.2f}s  centre {np.median(sm):6.0f}  pan range {np.ptp(sm):5.1f}px  max face offset {err:5.1f}px (crop half-width {CW//2})")
x0 = np.clip(np.round(cx - CW/2), 0, W-CW).astype(int)
np.save(out+'.x0.npy', x0)
cap = cv2.VideoCapture(src)
p = subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','1080x1920','-r',str(fps),'-i','-','-i',src,
     '-map','0:v','-map','1:a','-c:v','libx264','-crf','14','-preset','fast','-pix_fmt','yuv420p','-c:a','copy','-shortest',out], stdin=subprocess.PIPE)
for i in range(N):
    ok,f = cap.read()
    if not ok: break
    c = f[:, x0[i]:x0[i]+CW]
    p.stdin.write(cv2.resize(c,(1080,1920),interpolation=cv2.INTER_LANCZOS4).tobytes())
p.stdin.close(); p.wait(); print('wrote', out)
