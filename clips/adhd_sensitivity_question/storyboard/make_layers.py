"""Split the generated plates into animatable layers (1080x1920) for the board notes:
 5  : hourglass (rises out of the clouds), cloud foreground, clean sky background
 9a : speaker (rises from behind the crowd), crowd foreground, halo, background without speaker/halo
 9b : three orbs, lamp, background with orbs removed"""
import numpy as np, cv2, onnxruntime as ort
from PIL import Image, ImageOps
R='/home/user/Sadaf/clips/adhd_sensitivity_question/assets/generated/'; O=R+'layers/'; W,H=1080,1920
SP='/tmp/claude-0/s/041009523303/scratchpad/models/u2net_human_seg.onnx'
def fit(n): return np.array(ImageOps.fit(Image.open(R+n).convert('RGB'),(W,H),Image.LANCZOS))
def save(a,m,n):
    Image.fromarray(np.dstack([a,(np.clip(m,0,1)*255).astype(np.uint8)]),'RGBA').save(O+n)
def saveRGB(a,n): Image.fromarray(a).save(O+n)
_s=ort.InferenceSession(SP); _in=_s.get_inputs()[0].name
def seg(rgb):
    h,w=rgb.shape[:2]; a=cv2.resize(rgb,(320,320),interpolation=cv2.INTER_AREA).astype(np.float32)/255
    a=(a-[0.485,0.456,0.406])/[0.229,0.224,0.225]; m=_s.run(None,{_in:a.transpose(2,0,1)[None].astype(np.float32)})[0][0,0]
    m=(m-m.min())/(m.max()-m.min()+1e-6); return cv2.resize(m,(w,h),interpolation=cv2.INTER_CUBIC)

# ---------- 9a
p=fit('9a_speaker_crowd_halo.png')
x0,y0,x1,y1=int(.33*W),int(.31*H),int(.67*W),int(.56*H)
m=np.zeros((H,W),np.float32); m[y0:y1,x0:x1]=seg(p[y0:y1,x0:x1])
mb=(m>0.5).astype(np.uint8)
n,lab=cv2.connectedComponents(mb); c=lab[int(.405*H),int(.5*W)]
np.save(O+'9a_people_crop.npy',m)
print('9a components',n,'speaker label',c)

def seg_tiled(rgb):
    h,w=rgb.shape[:2]; mt=seg(rgb)
    for (xa,ya) in [(0,0),(w//2,0),(0,h//2),(w//2,h//2),(w//4,h//4),(0,h//4),(w//2,h//4),(w//4,0),(w//4,h//2)]:
        sub=rgb[ya:ya+h//2,xa:xa+w//2]; mt[ya:ya+h//2,xa:xa+w//2]=np.maximum(mt[ya:ya+h//2,xa:xa+w//2],seg(sub)*0.95)
    return np.clip(mt,0,1)
allp=seg_tiled(p)
# speaker = crop blob limited by a hand polygon (shoulders and up; torso between the two front heads)
poly=np.zeros((H,W),np.uint8)
cv2.fillPoly(poly,[np.array([[.40*W,.30*H],[.60*W,.30*H],[.60*W,.470*H],[.555*W,.470*H],[.555*W,.488*H],[.445*W,.488*H],[.445*W,.470*H],[.40*W,.470*H]],np.int32)],1)
spk=np.clip((m-0.35)/0.4,0,1)*poly
spk=cv2.GaussianBlur(spk,(0,0),1.2)
crowd=np.clip((allp-0.35)/0.4,0,1)*(1-spk); crowd[:int(.43*H)]=0
crowd[int(.49*H):]=1.0                                            # everything lower is crowd
crowd=cv2.GaussianBlur(crowd.astype(np.float32),(0,0),1.0)
# background: her removed (inpaint), halo removed
hole=cv2.dilate((spk>0.05).astype(np.uint8)*255,np.ones((15,15)))
yy,xx=np.mgrid[0:H,0:W]; cx,cy=.5*W,.395*H; r=np.hypot(xx-cx,yy-cy)
fillm=np.maximum((hole>0).astype(np.float32),(r<300).astype(np.float32))*(1-np.clip(crowd*(yy>.45*H),0,1))
fillm=cv2.GaussianBlur(fillm,(0,0),10)
src=np.roll(p,520,axis=0).astype(np.float32)                    # plain wall texture from 520 px above
peop=cv2.dilate((np.maximum(allp,m)>0.15).astype(np.uint8),np.ones((25,25))).astype(np.float32)
known=(1-np.clip(fillm*3,0,1))*(1-peop)*(r>320)*(yy<.43*H)
def lowpass(a,k): 
    num=cv2.GaussianBlur(a*known[...,None],(0,0),k); den=cv2.GaussianBlur(known,(0,0),k)[...,None]; return num/np.maximum(den,1e-12)
target=lowpass(p.astype(np.float32),150); srclow=cv2.GaussianBlur(src,(0,0),90)
tex=np.clip(src-srclow+target,0,255)
bg_nohalo=(p*(1-fillm[...,None])+tex*fillm[...,None]).astype(np.uint8)
saveRGB(bg_nohalo,'9a_bg_nohalo.png')
halo=np.clip(p.astype(np.float32)-bg_nohalo.astype(np.float32),0,255)*(r<330)[...,None]*(1-np.clip(crowd,0,1))[...,None]*(1-spk)[...,None]
hk=cv2.dilate((spk>0.02).astype(np.uint8),np.ones((9,9)))
halo=np.dstack([cv2.inpaint(np.clip(halo[...,c]*4,0,255).astype(np.uint8),hk,15,cv2.INPAINT_TELEA).astype(np.float32)/4 for c in range(3)])
halo=cv2.GaussianBlur(halo,(0,0),6)*(r<330)[...,None]
np.save(O+'9a_halo_add.npy',halo.astype(np.float16))
save(p,spk,'9a_speaker.png'); save(p,crowd,'9a_crowd_fg.png')
print('9a done')

# ---------- 5: hourglass rises out of the clouds
p=fit('5_hourglass_sky.png')
s_=0.5; sm=cv2.resize(p,None,fx=s_,fy=s_)
gm=np.full(sm.shape[:2],cv2.GC_BGD,np.uint8)
pf=np.zeros((H,W),np.uint8); cv2.line(pf,(60,1760),(960,1010),1,520); pf[:870]=0
gm[cv2.resize(pf,(sm.shape[1],sm.shape[0]),interpolation=cv2.INTER_NEAREST)==1]=cv2.GC_PR_FGD
core=np.zeros((H,W),np.uint8); cv2.line(core,(330,1500),(700,1170),1,40); cv2.line(core,(100,1700),(240,1840),1,30)
gm[cv2.resize(core,(sm.shape[1],sm.shape[0]),interpolation=cv2.INTER_NEAREST)==1]=cv2.GC_FGD
bgd=np.zeros((1,65)); fgd=np.zeros((1,65))
cv2.grabCut(cv2.cvtColor(sm,cv2.COLOR_RGB2BGR),gm,None,bgd,fgd,6,cv2.GC_INIT_WITH_MASK)
hm=cv2.resize(np.where((gm==1)|(gm==3),1.0,0.0).astype(np.float32),(W,H))
hsv=cv2.cvtColor(p,cv2.COLOR_RGB2HSV); cloud=((hsv[...,2]>200)&(hsv[...,1]<30)).astype(np.float32)
hm=hm*(1-cloud*(np.mgrid[0:H,0:W][0]>.86*H))                       # drop the cloud wisps at the base
hm=cv2.GaussianBlur(hm,(0,0),1.2)
save(p,hm,'5_hourglass.png')
hole=cv2.dilate((hm>0.02).astype(np.uint8),np.ones((61,61)))
q=4; smp=cv2.resize(p,(W//q,H//q),interpolation=cv2.INTER_AREA); smh=cv2.resize(hole,(W//q,H//q),interpolation=cv2.INTER_NEAREST)
fill=cv2.inpaint(smp,smh*255,25,cv2.INPAINT_TELEA); fill=cv2.GaussianBlur(fill,(0,0),6)
fill=cv2.resize(fill,(W,H),interpolation=cv2.INTER_CUBIC).astype(np.float32)
noise=np.random.default_rng(3).normal(0,2.2,(H,W,1)).astype(np.float32)
hs=cv2.GaussianBlur(hole.astype(np.float32),(0,0),8)[...,None]
sky=np.clip(p*(1-hs)+(fill+noise)*hs,0,255).astype(np.uint8)
saveRGB(sky,'5_sky.png')
yy,xx=np.mgrid[0:H,0:W]
hsv2=cv2.cvtColor(sky,cv2.COLOR_RGB2HSV); white=np.clip((hsv2[...,2].astype(np.float32)-170)/50,0,1)*np.clip((60-hsv2[...,1].astype(np.float32))/40,0,1)
ramp=np.clip((yy-.80*H)/(.08*H),0,1)
cf=cv2.GaussianBlur(np.maximum(white*ramp,np.clip((yy-.93*H)/(.05*H),0,1)),(0,0),5)
save(sky,cf,'5_cloud_fg.png')
print('5 done')

# ---------- 9b: orbs move, lamp swings
p=fit('9b_speaker_writing_orbs.png'); pf_=p.astype(np.float32)
hsv=cv2.cvtColor(p,cv2.COLOR_RGB2HSV).astype(np.float32)
yel=np.clip((hsv[...,1]-70)/80,0,1)*np.clip((hsv[...,2]-60)/120,0,1)*((hsv[...,0]>8)&(hsv[...,0]<40))
n,lab_,st,cen=cv2.connectedComponentsWithStats((cv2.GaussianBlur(yel,(0,0),4)>0.35).astype(np.uint8))
orbs=[(int(cen[i][0]),int(cen[i][1]),int(max(st[i][2],st[i][3])/2)) for i in range(1,n) if st[i][4]>3000]
print('orbs found',orbs)
yy,xx=np.mgrid[0:H,0:W]; hole=np.zeros((H,W),np.uint8)
for (cx,cy,r) in orbs: cv2.circle(hole,(cx,cy),int(r*1.45)+20,1,-1)
q=4; smp=cv2.resize(p,(W//q,H//q),interpolation=cv2.INTER_AREA); smh=cv2.resize(hole,(W//q,H//q),interpolation=cv2.INTER_NEAREST)
fill=cv2.inpaint(smp,smh*255,30,cv2.INPAINT_TELEA); fill=cv2.GaussianBlur(fill,(0,0),5)
fill=cv2.resize(fill,(W,H),interpolation=cv2.INTER_CUBIC).astype(np.float32)
fill=fill*0.85                                                          # glow-free surfaces are darker
hs=cv2.GaussianBlur(hole.astype(np.float32),(0,0),14)[...,None]
clean=np.clip(pf_*(1-hs)+fill*hs+np.random.default_rng(4).normal(0,2,(H,W,1)),0,255)
add=np.clip(pf_-clean,0,255)*hs                                          # additive orb light
saveRGB(clean.astype(np.uint8),'9b_clean.png')
for k,(cx,cy,r) in enumerate(orbs):
    m=np.zeros((H,W),np.float32); cv2.circle(m,(cx,cy),int(r*1.45)+20,1,-1); m=cv2.GaussianBlur(m,(0,0),10)
    np.save(O+f'9b_orb{k}.npy',(add*m[...,None]).astype(np.float16))
import json; json.dump(dict(orbs=orbs),open(O+"9b_meta.json","w"))
print('9b done')

# ---------- 9b v2: only the orb bodies move (tight discs); everything else stays put
p=fit('9b_speaker_writing_orbs.png'); orbs=json.load(open(O+'9b_meta.json'))['orbs']
hsv=cv2.cvtColor(p,cv2.COLOR_RGB2HSV).astype(np.float32)
bright=np.clip((hsv[...,2]-150)/60,0,1)*((hsv[...,0]>8)&(hsv[...,0]<40))*np.clip((hsv[...,1]-60)/60,0,1)
discs=np.zeros((H,W),np.uint8); info=[]
for k,(cx,cy,r) in enumerate(orbs):
    # radius of the solid body: where the bright-yellow fraction along rings drops below 50 %
    rr=np.hypot(xx-cx,yy-cy); rb=r
    for R_ in range(int(r*0.5),int(r*1.4)):
        ring=(rr>=R_)&(rr<R_+2)&(xx>=0)
        if ring.sum()>0 and bright[ring].mean()<0.5: rb=R_; break
    cv2.circle(discs,(cx,cy),rb+6,1,-1); info.append((cx,cy,rb))
q=2; smp=cv2.resize(p,(W//q,H//q),interpolation=cv2.INTER_AREA); smh=cv2.resize(discs,(W//q,H//q),interpolation=cv2.INTER_NEAREST)
fill=cv2.resize(cv2.inpaint(smp,smh*255,12,cv2.INPAINT_TELEA),(W,H),interpolation=cv2.INTER_CUBIC)
dm=cv2.GaussianBlur(discs.astype(np.float32),(0,0),3)[...,None]
saveRGB((p*(1-dm)+fill*dm).astype(np.uint8),'9b_bg_bodies.png')
for k,(cx,cy,rb) in enumerate(info):
    m=np.zeros((H,W),np.float32); cv2.circle(m,(cx,cy),rb+4,1,-1); m=cv2.GaussianBlur(m,(0,0),2.5)
    x0,y0,x1,y1=max(0,cx-rb-12),max(0,cy-rb-12),min(W,cx+rb+12),min(H,cy+rb+12)
    Image.fromarray(np.dstack([p[y0:y1,x0:x1],(m[y0:y1,x0:x1]*255).astype(np.uint8)]),'RGBA').save(O+f'9b_body{k}.png')
    info[k]=(cx,cy,rb,x0,y0)
json.dump(dict(orbs=orbs,bodies=info),open(O+'9b_meta.json','w'))
print('9b v2 done',info)
