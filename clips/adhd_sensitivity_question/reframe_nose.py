"""Vertical reframe that keeps the speaker's NOSE horizontally centred and the face in the upper half.
Input: upright master (1528x864) + nose.json (MediaPipe nose-tip per frame) + det.json (Haar fallback).
Writes a lossless 1080x1920 intermediate and track.csv (per-frame breakdown)."""
import cv2, numpy as np, json, sys, subprocess, csv
src, nj, hj, out, csvp = sys.argv[1:6]
d=json.load(open(nj)); h=json.load(open(hj))
fps=d['fps']; N=d['N']; W=d['W']; H=d['H']; cuts=d['cuts']
F={int(k):v for k,v in d['faces'].items()}; HD={int(k):v for k,v in h['det'].items()}
shot=np.array([max(k for k,c in enumerate(cuts) if c<=i/fps) for i in range(N)])
EDGES=[27.02,34.00,42.20,61.04,61.08,76.45,90.15,94.00]   # edit points: never smooth a pan across a jump cut
seg=np.array([shot[i]*100+sum(e<=i/fps for e in EDGES) for i in range(N)])
HOST={1,4,11,13}; WIDE={10}
label=lambda s:'wide two-shot (guest speaking)' if s in WIDE else ('host close-up' if s in HOST else 'guest medium')
NOSE_Y=0.36                      # nose height in the output frame
ZOOM={10:1.2}                    # wide shot: gentle push-in so the guest sits in the upper half
nx=np.full(N,np.nan); ny=np.full(N,np.nan); src_of=['']*N
for s in np.unique(shot):
    idx=np.where(shot==s)[0]
    allf=[(i,b) for i in idx for b in F.get(i,[])]
    if allf:
        ref=np.median([b[0] for i,b in allf if b[3]-b[2]>=np.median([bb[3]-bb[2] for _,bb in allf])*0.8])
        for i in idx:
            c=[b for b in F.get(i,[]) if abs(b[0]-ref)<120]
            if c: b=min(c,key=lambda b:abs(b[0]-ref)); nx[i],ny[i]=b[0],b[1]; src_of[i]='nose'
        miss=[i for i in idx if np.isnan(nx[i]) and i in HD and abs(HD[i]-ref)<60]   # fallback only near the speaker
    else:
        miss=[i for i in idx if i in HD]
    for i in miss: nx[i]=HD[i]; src_of[i]='face-box'
# per shot: outlier kill, fill, smooth
cx=np.zeros(N); cy=np.zeros(N); cw=np.zeros(N); ch=np.zeros(N)
CW0=int(round(H*9/16))//2*2
report=[]
for g in np.unique(seg):
    idx=np.where(seg==g)[0]; s=shot[idx[0]]; z=ZOOM.get(int(s),1.0)
    hgt=int(round(H/z))//2*2; wid=int(round(hgt*9/16))//2*2
    ok=~np.isnan(nx[idx])
    if not ok.any(): xs=np.full(len(idx),W/2); ys=np.full(len(idx),H*0.36)
    else:
        ii=idx[ok]; vx=nx[ii]; vy=np.where(np.isnan(ny[ii]),np.nanmedian(ny[ii]) if (~np.isnan(ny[ii])).any() else H*0.36,ny[ii])
        k=4; vx=np.array([np.median(vx[max(0,j-k):j+k+1]) for j in range(len(vx))])
        vy=np.array([np.median(vy[max(0,j-k):j+k+1]) for j in range(len(vy))])
        xs=np.interp(idx,ii,vx); ys=np.interp(idx,ii,vy)
    raw=xs.copy()
    if len(idx)<2.0*fps: sx=np.full(len(idx),(xs.min()+xs.max())/2)   # short shot: locked off on the middle of the movement
    else:   # smoothest pan (sigma 1.2 s -> 0.4 s) that keeps the nose within 8 % of centre
        for sg in (1.2,1.0,0.8,0.6,0.5,0.4):
            sig=sg*fps; r=int(3*sig); ker=np.exp(-0.5*(np.arange(-r,r+1)/sig)**2); ker/=ker.sum()
            sx=np.convolve(np.pad(xs,r,mode='reflect'),ker,mode='valid')
            if np.abs(xs-sx).max()<=0.08*wid: break
    # vertical: one fixed framing per shot (no vertical bobbing)
    top=np.clip(np.median(ys)-NOSE_Y*hgt,0,H-hgt)
    cx[idx]=sx; cy[idx]=top; cw[idx]=wid; ch[idx]=hgt
    report.append((int(s),cuts[s],label(int(s)),z,float(np.ptp(sx)),float(np.abs(raw-sx).max()),wid)); nx[idx]=np.where(np.isnan(nx[idx]),np.nan,xs)
x0=np.clip(np.round(cx-cw/2),0,W-cw).astype(int); y0=np.round(cy).astype(int)
# per-frame breakdown
with open(csvp,'w',newline='') as fh:
    w=csv.writer(fh); w.writerow(['src_frame','src_time','shot','camera','track_source','nose_x','nose_y','crop_x','crop_y','crop_w','crop_h','nose_out_x_pct','nose_out_y_pct'])
    for i in range(N):
        ox=(nx[i]-x0[i])/cw[i]*100 if not np.isnan(nx[i]) else ''; oy=(ny[i]-y0[i])/ch[i]*100 if not np.isnan(ny[i]) else ''
        w.writerow([i,f"{i/fps:.3f}",int(shot[i]),label(int(shot[i])),src_of[i] or 'interp',
                    '' if np.isnan(nx[i]) else round(nx[i],1),'' if np.isnan(ny[i]) else round(ny[i],1),x0[i],y0[i],int(cw[i]),int(ch[i]),
                    '' if ox=='' else round(ox,1),'' if oy=='' else round(oy,1)])
for r in report: print("shot %2d @%6.2fs %-32s zoom %.1f pan %5.1fpx  max nose offset %5.1fpx of crop %d"%r)
cap=cv2.VideoCapture(src)
p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','1080x1920','-r',str(fps),'-i','-','-i',src,
   '-map','0:v','-map','1:a','-c:v','libx264rgb','-qp','0','-preset','ultrafast','-pix_fmt','rgb24','-c:a','copy','-shortest',out],stdin=subprocess.PIPE)
for i in range(N):
    ok,f=cap.read()
    if not ok: break
    c=f[y0[i]:y0[i]+int(ch[i]), x0[i]:x0[i]+int(cw[i])]
    p.stdin.write(cv2.resize(c,(1080,1920),interpolation=cv2.INTER_LANCZOS4).tobytes())
p.stdin.close(); p.wait(); print('wrote',out)
