"""Still mock-ups of look v4 (the 20 reference frames) on our own footage, for approval before re-rendering."""
import numpy as np, cv2, sys
from PIL import Image, ImageDraw
sys.path.insert(0,'.')
from sb_lib import frame, W, H
from cine_look import *
OUT='look_v4/'
def raw(t): return np.array(frame(t).convert('RGB'))
def behind(t,layer,xy,fg_layers=(),dim=0.0):
    """text layer placed behind the speaker (matte), then foreground layers on top, then film finish"""
    f=raw(t); m=person_mask(f)[...,None]
    if dim: f=(f*(1-dim)).astype(np.uint8)
    bg=comp(f,layer,xy); x=(bg*(1-m)+raw(t)*m).astype(np.uint8)
    for L,p in fg_layers: x=comp(x,L,p)
    return film(x,t)
def place_c(L,cy): return ((W-L.width)//2, int(cy-L.height/2))

shots=[]
# 1 — huge extruded "THE TIE." behind the speaker, italic serif setup line in front
T=extruded(['THE TIE.'],HEAVY,215,face=(244,238,226),side=(120,96,70),depth=14)
s=serif("but I've never heard of",86)
shots.append(('01_the_tie',behind(1.8,T,place_c(T,250),[(s,place_c(s,1330))])))
# 3 — yellow dashed label box (NVIDIA ref)
f=film(comp(raw(5.6),label_box('talked about.','this is not being',size=104,small_size=60),(0,0)),5.6)
L=label_box('talked about.','this is not being',size=104,small_size=60)
shots.append(('03_label_box',film(comp(raw(5.6),L,place_c(L,1430)),5.6)))
# 4 — torn-paper cut-out on wood with red dashed strike
f=raw(8.8); wood=np.zeros((H,W,3),np.float32)
yy=np.arange(H)[:,None]; xx=np.arange(W)[None]
wood[...]=np.array([120,78,46],np.float32); grainw=np.sin(xx/7+6*np.sin(yy/180))*14+np.random.default_rng(1).normal(0,6,(H,W))
wood+=grainw[...,None]; wood=np.clip(wood,0,255).astype(np.uint8)
tm=torn_mask(940,1180,inset=30,seed=5,rough=12); edge=Image.new('RGBA',tm.size,(250,246,236,0)); edge.putalpha(tm)
crop=Image.fromarray(f[260:260+1180,70:70+940]).convert('RGBA'); inner=tm.filter(ImageFilter.MinFilter(15)); crop.putalpha(inner)
paper=Image.new('RGBA',(tm.width+40,tm.height+40),(0,0,0,0)); sh=Image.new('RGBA',paper.size,(0,0,0,0)); sh.paste((0,0,0,170),(26,34),tm)
paper.alpha_composite(sh.filter(ImageFilter.GaussianBlur(14))); paper.alpha_composite(edge,(20,20)); paper.alpha_composite(crop,(20,20))
paper=paper.rotate(-2.5,resample=Image.BICUBIC,expand=True)
x=comp(wood,paper,(40,130))
T=extruded(['PLACE TO','START.'],HEAVY,170,face=(246,240,228),side=(70,60,50),depth=12)
x=comp(x,T,place_c(T,1640)); d=Image.fromarray(x); dr=ImageDraw.Draw(d)
for i in range(0,860,44): dr.line((110+i,1800,110+i+26,1796),fill=(214,40,36),width=9)
s=serif('the most logical',76); x=comp(np.array(d),s,place_c(s,1440))
shots.append(('04_torn_paper',film(x,8.8)))
# 8 — red extruded "DUMB." behind the speaker
T=extruded(['DUMB.'],HEAVY,300,face=(222,52,40),side=(110,20,16),depth=16)
s=serif('the name is',96)
shots.append(('08_dumb',behind(21.9,T,place_c(T,250),[(s,place_c(s,1300))])))
# 10 — sticky note + bracket callout
st=sticky('attention\nexcess',lines=['attention','excess'],fs=78,size=360*1 and (380,330),rot=-5)
br=brackets(520,620); s=sans('sometimes people have',52)
x=comp(raw(29.4),br,(440,440)); x=comp(x,st,(80,1180)); x=comp(x,s,place_c(s,1130))
shots.append(('10_sticky',film(x,29.4)))
# 12 — speaker over solid colour, huge condensed word behind
f0=raw(35.5); m0=person_mask(f0); sc=0.82; ox,oy=int(W*(1-sc)/2),H-int(H*sc)
f=np.zeros_like(f0); f[oy:,ox:ox+int(W*sc)]=cv2.resize(f0,(int(W*sc),int(H*sc)))
m=np.zeros((H,W),np.float32); m[oy:,ox:ox+int(W*sc)]=cv2.resize(m0,(int(W*sc),int(H*sc))); m=m[...,None]
bgc=np.zeros_like(f0); bgc[...]=(196,58,40)
T=extruded(['HYPER','ACTIVE.'],COND,330,face=(250,238,214),side=(90,24,16),depth=14,tracking=0.0)
bg=comp(bgc,T,place_c(T,400)); x=(bg*(1-m)+f*m).astype(np.uint8)
s=serif("don't present as classically",70); x=comp(x,s,place_c(s,1480))
shots.append(('12_hyperactive',film(x,35.5)))
# 13 — graphic beat from the current edit, stamps become sticky notes
g=np.array(Image.open('../render/preview_38.00.jpg').convert('RGB')) if os.path.exists('../render/preview_38.00.jpg') else raw(38.0)
for i,(w,c,r,p) in enumerate([('misleading',(246,214,88),-6,(70,1180)),('confusing',(140,214,170),4,(380,1250)),('dumb.',(244,150,170),-3,(690,1170))]):
    g=comp(g,sticky(w,col=c,fs=70,size=(300,260),rot=r),p)
shots.append(('13_sticky_notes',film(g,38.0)))
# 14 — italic serif close
s=serif('and I',80); h=serif('hate it.',190)
x=comp(raw(40.2),s,place_c(s,1250)); x=comp(x,h,place_c(h,1390))
shots.append(('14_serif_close',film(x,40.2)))

thumbs=[]
for n,im in shots:
    Image.fromarray(im).save(OUT+n+'.jpg',quality=90); thumbs.append(Image.fromarray(im).resize((360,640),Image.LANCZOS))
cs=Image.new('RGB',(4*360+5*16,2*640+3*16),(18,18,18))
for i,t in enumerate(thumbs): cs.paste(t,(16+(i%4)*376,16+(i//4)*656))
cs.save(OUT+'look_v4_contact_sheet.jpg',quality=90); print('ok',len(shots))
