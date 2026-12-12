import cv2,numpy as np,sys,subprocess
sys.path.insert(0,'/tmp/claude-0/s/898527481303/scratchpad/py')
from score import scores
W='/tmp/claude-0/s/898527481303/scratchpad/w'
K15=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(15,15)); K27=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(27,27))
BAR={'V01':345,'V03':345,'V04':705,'V05':385,'V06':285,'V08':305,'V11':385}
GLY={'V14':262,'V02':232,'V07':182,'V09':262,'V10':318,'V12':262,'V13':200}
EXTRA={'V09':[(492,1638,598,1762,10)],'V12':[(375,1688,705,1748,5)]}
FIXED_BOTH={'V01':[(595,1365,785,1425)],'V11':[(535,1322,775,1364)]}   # static text that flips light/dark
TRIM={'V08':1415/30,'V06':881/30}
id=sys.argv[1]; src=f'{W}/clips/{id}.mp4'; out=sys.argv[2]
cap=cv2.VideoCapture(src); fps=cap.get(5); w=int(cap.get(3)); h=int(cap.get(4))
s=w/1080.0
def box(x0,y0,x1,y1): return (int(x0*s),int(y0*s),int(x1*s),int(y1*s))
def th(r,K=K15): return cv2.morphologyEx(r,cv2.MORPH_TOPHAT,K)
def bh(r,K=K15): return cv2.morphologyEx(r,cv2.MORPH_BLACKHAT,K)
# static text boxes: name -> (box, mode)
tb={}
if id in BAR: tb['bar']=(box(48,215,BAR[id],338 if id=='V04' else 290),'w')
if id in GLY:
    tw=GLY[id]; tb['TR']=(box(1000-tw-12,556,1014,610),'w'); tb['BL']=(box(118,1366,135+tw+12,1424),'w')
for k,b in enumerate(FIXED_BOTH.get(id,[])): tb[f'fb{k}']=(box(*b),'both')
acc={k:np.zeros((b[3]-b[1],b[2]-b[0]),np.float32) for k,(b,m) in tb.items()}; cnt={k:0 for k in tb}
act={'TR':[],'BL':[]}; N=0
while True:
    ok,f=cap.read()
    if not ok: break
    N+=1; g=cv2.cvtColor(f,cv2.COLOR_BGR2GRAY)
    on={'bar':True}
    for k in FIXED_BOTH.get(id,[]): pass
    if id in GLY:
        f2=f if w==1080 else cv2.resize(f,(1080,1920)); sc=scores(f2)
        for k in act: a=sc[k][0]>0.3 or sc[k][1]>40; act[k].append(a); on[k]=sc[k][0]>0.6
    for k,(b,m) in tb.items():
        if k.startswith('fb'): on[k]=True
        if not on.get(k): continue
        x0,y0,x1,y1=b; r=g[y0:y1,x0:x1]
        acc[k]+= ((th(r)>18)&((r>=245) if k in ('TR','BL') else True)) if m=='w' else ((th(r)>15)|(bh(r)>15)); cnt[k]+=1
fixed={}
for k in tb:
    fixed[k]=(acc[k]/max(cnt[k],1)>0.5).astype(np.uint8) if cnt[k] else None
if id in GLY:
    for k in act:
        a=np.array(act[k]); d=a.copy()
        for o in range(1,5): d[o:]|=a[:-o]; d[:-o]|=a[o:]
        act[k]=d
    last=max(np.nonzero(act['TR']|act['BL'])[0]); TRIM[id]=(last+1-4)/fps
nkeep=int(round(TRIM[id]*fps)) if id in TRIM else N
cap.release(); cap=cv2.VideoCapture(src)
print(id,'fixed px',{k:(int(v.sum()) if v is not None else None) for k,v in fixed.items()},flush=True)
cv2.imwrite(f'{W}/meas/fixed_{id}.png',np.vstack([cv2.resize(v*255,(600,int(600*v.shape[0]/v.shape[1]))) for v in fixed.values() if v is not None]) if any(v is not None for v in fixed.values()) else np.zeros((2,2)))
ff=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{w}x{h}','-r',str(fps),'-i','-',
    '-i',src,'-map','0:v','-map','1:a?','-t',f'{nkeep/fps:.4f}','-c:v','libx264','-crf','19','-preset','medium','-pix_fmt','yuv420p',
    '-c:a','aac','-b:a','160k','-movflags','+faststart',out],stdin=subprocess.PIPE)
i=0
while i<nkeep:
    ok,f=cap.read()
    if not ok: break
    g=cv2.cvtColor(f,cv2.COLOR_BGR2GRAY); M=np.zeros(g.shape,np.uint8); M2=np.zeros(g.shape,np.uint8)
    def put(k,MM=None):
        if fixed.get(k) is None: return
        x0,y0,x1,y1=tb[k][0]; (M if MM is None else MM)[y0:y1,x0:x1]|=fixed[k]
    if id in BAR:
        put('bar', M if id=='V03' else M2)
        x0,y0,x1,y1=box(922,215,1036,290); r=g[y0:y1,x0:x1]
        M2[y0:y1,x0:x1]|=((th(r)>10)|(bh(r)>10)).astype(np.uint8)
    if id in GLY:
        if act['TR'][i]: x0,y0,x1,y1=box(920,440,1020,540); M[y0:y1,x0:x1]=1; put('TR')
        if act['BL'][i]: x0,y0,x1,y1=box(110,1250,210,1350); M[y0:y1,x0:x1]=1; put('BL')
    for k in tb:
        if k.startswith('fb'): put(k)
    for (a,b_,c,d,t) in EXTRA.get(id,[]):
        x0,y0,x1,y1=box(a,b_,c,d); r=g[y0:y1,x0:x1]
        M[y0:y1,x0:x1]|=((th(r,K27)>t)|(bh(r,K27)>t)).astype(np.uint8)
    if M.any() or M2.any():
        M=cv2.dilate(M,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(11,11)))|cv2.dilate(M2,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(19,19)))
        f=cv2.inpaint(f,M*255,5,cv2.INPAINT_TELEA)
    ff.stdin.write(f.tobytes()); i+=1
ff.stdin.close(); ff.wait()
print(id,'frames',i,'of',N,'trim_s',round(i/fps,2))
