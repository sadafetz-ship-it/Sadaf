"""Builds the three house textures (1080x1920): light paper, rough cloth (linen weave), halftone dots."""
import cv2, numpy as np, sys
out=sys.argv[1]; paper_src=sys.argv[2]; rng=np.random.default_rng(7); W,H=1080,1920
# 1. light paper: the generated cream paper, lifted to a light warm white, fibres kept
p=cv2.resize(cv2.imread(paper_src),(W,H),interpolation=cv2.INTER_CUBIC).astype(np.float32)
g=cv2.cvtColor(p.astype(np.uint8),cv2.COLOR_BGR2GRAY).astype(np.float32); detail=(g-cv2.GaussianBlur(g,(0,0),25))*1.6
base=np.array([0xDA,0xE6,0xEF],np.float32)  # #EFE6DA (BGR)
fine=rng.normal(0,2.2,(H,W)).astype(np.float32)
light=np.clip(base+detail[...,None]+fine[...,None]+(-np.linspace(0,1,H)[:,None,None]**2*6),0,255).astype(np.uint8)
cv2.imwrite(f'{out}/light_paper.png',light)
# 2. rough cloth: linen weave = horizontal + vertical thread noise with slubs, as a neutral overlay (128 = no change)
def threads(axis):
    n=rng.normal(0,1,(H,W)).astype(np.float32)
    k=(1,41) if axis==0 else (41,1)
    t=cv2.blur(n,k); t/=t.std()
    slub=cv2.GaussianBlur(rng.normal(0,1,(H//8,W//8)).astype(np.float32),(0,0),3); slub=cv2.resize(slub,(W,H)); slub/=slub.std()
    return t*(1+0.35*slub)
weave=(threads(0)+threads(1))*0.5
yy,xx=np.mgrid[0:H,0:W]; grid=np.sin(xx*np.pi/2.2)*np.sin(yy*np.pi/2.2)*0.35
cloth=np.clip(128+(weave+grid)*14,0,255).astype(np.uint8)
cv2.imwrite(f'{out}/rough_cloth_overlay.png',cloth)
cl=np.clip(np.array([0xB5,0xCB,0xD9],np.float32)+((cloth.astype(np.float32)-128)*1.1)[...,None],0,255).astype(np.uint8)  # on #D9CBB5 linen
cv2.imwrite(f'{out}/rough_cloth_linen.png',cl)
# 3. halftone dots: 12 px pitch (house dot-grid period), alpha PNG of a soft vertical fade (for overlays / flash transition)
P=12; a=np.zeros((H,W),np.uint8)
for y in range(P//2,H,P):
    for x in range(P//2,W,P):
        v=1-y/H; r=max(0.4,(P/2-0.5)*v**0.8)
        cv2.circle(a,(x,y),int(round(r)),255,-1,cv2.LINE_AA)
ht=np.dstack([np.full((H,W),0x1A,np.uint8)]*3+[a]); cv2.imwrite(f'{out}/halftone_dots_fade.png',ht)
print('ok')
