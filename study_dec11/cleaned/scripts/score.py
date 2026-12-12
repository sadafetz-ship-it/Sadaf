import cv2,numpy as np,sys
W='/tmp/claude-0/s/898527481303/scratchpad/w'
T=np.load(f'{W}/meas/glyph_T.npy')
K=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(15,15))
POS={'TR':(932,452),'BL':(122,1262)}
def scores(f):
    g=cv2.cvtColor(f,cv2.COLOR_BGR2GRAY); out={}
    for k,(x,y) in POS.items():
        P=cv2.morphologyEx(g[y-20:y+100,x-20:x+100],cv2.MORPH_TOPHAT,K)
        s=cv2.matchTemplate(P,T,cv2.TM_CCOEFF_NORMED).max()
        c=f[y:y+80,x:x+80].astype(int); b,gg,r=c[...,0],c[...,1],c[...,2]
        mag=((r>150)&(b>100)&(gg<130)&(r-gg>70)).sum()
        out[k]=(s,mag)
    return out
if __name__=='__main__':
    cap=cv2.VideoCapture(sys.argv[1]); i=0; a,b=float(sys.argv[2]),float(sys.argv[3])
    while True:
        ok,f=cap.read()
        if not ok: break
        t=i/30
        if a<=t<=b:
            if f.shape[1]!=1080: f=cv2.resize(f,(1080,1920))
            s=scores(f); print(i,' '.join(f"{k}:{v[0]:.2f}/{v[1]}" for k,v in s.items()))
        i+=1
