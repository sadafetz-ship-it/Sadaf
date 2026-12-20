import cv2,json,sys,subprocess,numpy as np
SRC,NOSE,OUT=sys.argv[1:4]
D={int(k):v for k,v in json.load(open(NOSE)).items()}
FR=lambda t: round(t*30)
# crop sizes in source px (9:16). nose sits at horizontal centre; NY = nose height as fraction of crop
SIZE={"med":(405,720,None),"cu":(340,604,0.40),"wide":(405,720,None)}
SEG=[
 (49.53,66.88,[(49.53,"med"),(54.47,"cu"),(60.733,"med"),(63.10,"cu")]),
 (68.27,72.05,[(68.27,"med")]),
 (72.45,75.14,[(72.45,"cu")]),
 (83.85,91.86,[(83.85,"med"),(86.267,"wide"),(91.367,"cu")]),
 (93.70,95.52,[(93.70,"med")]),
 (97.16,98.50,[(97.16,"cu")]),
]
def gauss(a,sig):
    r=int(3*sig);k=np.exp(-0.5*(np.arange(-r,r+1)/sig)**2);k/=k.sum()
    p=np.pad(a,r,mode="edge");return np.convolve(p,k,mode="valid")
shots=[]
for a,b,sh in SEG:
    for i,(s,kind) in enumerate(sh):
        e=sh[i+1][0] if i+1<len(sh) else b
        shots.append((FR(s),FR(e),kind))
enc=subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","bgr24","-s","1080x1920","-r","30","-i","-",
    "-vf","unsharp=5:5:0.5","-c:v","libx264","-preset","slow","-crf","17","-pix_fmt","yuv420p",OUT],stdin=subprocess.PIPE)
cap=cv2.VideoCapture(SRC);cap.set(cv2.CAP_PROP_ORIENTATION_AUTO,0)
log=[];pos=0
for s,e,kind in shots:
    W,H,NY=SIZE[kind]
    xs,ys=[],[]
    for f in range(s,e):
        faces=D[f]
        p=max(faces,key=lambda r:r["nose"][0])["nose"] if kind=="wide" else max(faces,key=lambda r:r["box"][2])["nose"]
        xs.append(p[0]);ys.append(p[1])
    xs=gauss(np.array(xs),3);ys=gauss(np.array(ys),3)   # ~0.17 s smoothing: removes detector jitter, keeps the head locked
    while pos<s:
        cap.grab();pos+=1
    for j,f in enumerate(range(s,e)):
        ok,img=cap.read();pos+=1
        t=j/30; z=1.045-0.045*(1-(1-min(1,t/0.7))**3)          # settle-out 104.5%→100%
        cw,ch=W/z,H/z
        cx=float(np.clip(xs[j],160+cw/2,1440-cw/2))
        cy=float(np.clip(ys[j]-NY*ch+ch/2,ch/2,720-ch/2)) if NY else 360.0
        k=1080/cw
        M=np.float32([[k,0,540-k*cx],[0,k,960-k*cy]])
        enc.stdin.write(cv2.warpAffine(img,M,(1080,1920),flags=cv2.INTER_LANCZOS4,borderMode=cv2.BORDER_REPLICATE).tobytes())
        log.append((f,kind,round(xs[j]),round(cx)))
enc.stdin.close();enc.wait()
json.dump(log,open(OUT+".track.json","w"))
print("frames",len(log))
