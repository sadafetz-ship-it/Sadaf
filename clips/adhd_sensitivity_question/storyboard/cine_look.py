"""Look v4 (from the user's 20 reference frames): full-bleed cinematic scenes, huge heavy type with a 3D extrusion and
grain (often placed behind the subject), small italic-serif accent words, handwritten sticky notes, yellow dashed label
boxes, torn-paper collage, corner-bracket callouts, and a film finish (grade, halation, colour fringing, grain, vignette)."""
import numpy as np, cv2, os, math
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from sb_lib import ttf, W, H
HEAVY=ttf('archivo-black-latin-400-normal'); COND=ttf('anton-latin-400-normal')
SERIF_I=ttf('instrument-serif-latin-400-italic'); SERIF=ttf('instrument-serif-latin-400-normal')
HAND=ttf('caveat-latin-700-normal'); MARKER=ttf('permanent-marker-latin-400-normal')
SANS=ttf('inter-latin-700-normal'); SANS_L=ttf('inter-latin-300-normal')
_SP='/tmp/claude-0/s/041009523303/scratchpad/'

# ---------------------------------------------------------------- film finish
_rng=np.random.default_rng(7)
_GRAIN=[(_rng.normal(0,1,(H//2,W//2)).astype(np.float32)) for _ in range(6)]
def film(rgb,t=0.0,warm=0.06,grain=7.0,halation=0.35,fringe=2,vignette=0.42,contrast=1.08,fade=10):
    """rgb uint8 HxWx3 -> graded uint8. t picks the grain plate so grain moves at ~12 fps."""
    x=rgb.astype(np.float32)
    # grade: gentle S contrast around mid grey, lifted blacks (fade), warm highlights / cool shadows
    x=(x-128)*contrast+128; x=fade+x*(1-fade/255)
    lum=x.mean(2,keepdims=True)/255
    x[...,0]+=warm*40*lum[...,0]; x[...,2]-=warm*30*lum[...,0]; x[...,2]+=warm*12*(1-lum[...,0])
    # halation: blurred highlights pushed into red/orange
    hi=np.clip((x.mean(2)-170)/85,0,1); hb=cv2.GaussianBlur(hi,(0,0),18)[...,None]
    x+=halation*hb*np.array([90,45,20],np.float32)
    # colour fringing toward the edges (red out, blue in)
    if fringe:
        M1=np.float32([[1+fringe/W,0,-fringe/2],[0,1+fringe/H,-fringe/2]]); M2=np.float32([[1-fringe/W,0,fringe/2],[0,1-fringe/H,fringe/2]])
        x[...,0]=cv2.warpAffine(x[...,0],M1,(W,H),borderMode=cv2.BORDER_REFLECT)
        x[...,2]=cv2.warpAffine(x[...,2],M2,(W,H),borderMode=cv2.BORDER_REFLECT)
    # vignette
    yy,xx=np.mgrid[0:H,0:W]; r=np.sqrt(((xx-W/2)/(W*0.62))**2+((yy-H/2)/(H*0.6))**2)
    x*=(1-vignette*np.clip(r-0.35,0,1)**1.6)[...,None]
    # grain (luma, stronger in mids)
    g=cv2.resize(_GRAIN[int(t*12)%len(_GRAIN)],(W,H),interpolation=cv2.INTER_LINEAR)
    x+=grain*g[...,None]*(0.6+0.8*lum*(1-lum)*4)
    return np.clip(x,0,255).astype(np.uint8)

# ---------------------------------------------------------------- type
def _font(p,s): return ImageFont.truetype(p,s)
def text_mask(lines,font,size,tracking=-0.02,leading=0.92,align='center',width=None):
    """multi-line text -> L mask (tight). lines: list of str."""
    f=_font(font,size); d=ImageDraw.Draw(Image.new('L',(1,1)))
    def lw(s): return sum(d.textlength(c,font=f)+tracking*size for c in s)-tracking*size
    ws=[lw(s) for s in lines]; Wm=int(max(ws))+40; asc,desc=f.getmetrics(); lh=int(size*leading)
    Hm=lh*(len(lines)-1)+asc+desc+40; m=Image.new('L',(Wm,Hm),0); dr=ImageDraw.Draw(m)
    for i,(s,w) in enumerate(zip(lines,ws)):
        x=20+((Wm-40-w)/2 if align=='center' else (Wm-40-w if align=='right' else 0)); y=20+i*lh
        for c in s: dr.text((x,y),c,font=f,fill=255); x+=d.textlength(c,font=f)+tracking*size
    bb=m.getbbox(); return m.crop((bb[0]-6,0,bb[2]+6,Hm))   # keep full height so words share a baseline
def extruded(lines,font=HEAVY,size=200,face=(240,236,226),side=(60,56,50),depth=14,angle=60,shadow=0.55,
             tracking=-0.02,leading=0.92,grain=10,outline=0,outline_col=(20,20,20)):
    """heavy 3D type: face + a stack of offset copies (the extrusion) + soft drop shadow + printed grain."""
    m=text_mask(lines,font,size,tracking,leading); a=math.radians(angle); dx,dy=math.cos(a),math.sin(a)
    pad=depth+40; Wl,Hl=m.width+2*pad,m.height+2*pad
    out=np.zeros((Hl,Wl,4),np.float32); M=np.array(m,np.float32)/255
    def put(mask,col,ox,oy,alpha=1.0):
        y0,x0=pad+int(round(oy)),pad+int(round(ox)); sl=(slice(y0,y0+mask.shape[0]),slice(x0,x0+mask.shape[1]))
        a_=mask*alpha; out[sl][...,:3]=out[sl][...,:3]*(1-a_[...,None])+np.array(col,np.float32)*a_[...,None]; out[sl][...,3]=np.maximum(out[sl][...,3],a_)
    # shadow
    sh=cv2.GaussianBlur(M,(0,0),10); put(sh,(0,0,0),dx*(depth+14),dy*(depth+14),shadow)
    for k in range(depth,0,-1):
        sc=0.75+0.25*(1-k/depth); put(M,tuple(int(c*sc) for c in side),dx*k,dy*k)
    if outline:
        Mo=cv2.dilate(M,np.ones((outline*2+1,outline*2+1),np.uint8)); put(Mo,outline_col,0,0)
    put(M,face,0,0)
    # print texture: grain + slight edge softness on the face
    n=_rng.normal(0,grain,(Hl,Wl)).astype(np.float32); out[...,:3]+=n[...,None]*(out[...,3:]>0)
    out[...,3]*=255
    img=Image.fromarray(np.clip(out,0,255).astype(np.uint8),'RGBA'); bb=img.getbbox(); return img.crop((bb[0],0,bb[2],img.height))
def serif(text,size=90,col=(245,240,230),italic=True,shadow=True,tracking=-0.01):
    m=text_mask([text],SERIF_I if italic else SERIF,size,tracking)
    L=Image.new('RGBA',(m.width+40,m.height+40),(0,0,0,0))
    if shadow:
        s=Image.new('RGBA',L.size,(0,0,0,0)); s.paste((0,0,0,170),(20,24),m); L.alpha_composite(s.filter(ImageFilter.GaussianBlur(10)))
    c=Image.new('RGBA',L.size,(0,0,0,0)); c.paste(col+(255,),(20,20),m); L.alpha_composite(c); return L
def sans(text,size=60,col=(255,255,255),font=SANS,shadow=True):
    m=text_mask([text],font,size,-0.02); L=Image.new('RGBA',(m.width+40,m.height+40),(0,0,0,0))
    if shadow:
        s=Image.new('RGBA',L.size,(0,0,0,0)); s.paste((0,0,0,160),(20,23),m); L.alpha_composite(s.filter(ImageFilter.GaussianBlur(8)))
    c=Image.new('RGBA',L.size,(0,0,0,0)); c.paste(col+(255,),(20,20),m); L.alpha_composite(c); return L

def label_box(big,small,fill=(232,170,32),ink=(255,250,240),size=96,small_size=74,pad=(46,26)):
    """yellow rounded box with a dashed border; a bold line over a lighter, mixed-weight line (NVIDIA ref)."""
    b=text_mask([big],SANS,size,-0.035); s=text_mask([small],SANS_L,small_size,-0.02)
    w=max(b.width,s.width)+2*pad[0]; h=b.height+s.height-8+2*pad[1]
    L=Image.new('RGBA',(w+60,h+60),(0,0,0,0)); d=ImageDraw.Draw(L)
    sh=Image.new('RGBA',L.size,(0,0,0,0)); ImageDraw.Draw(sh).rounded_rectangle((34,40,30+w,36+h),18,fill=(0,0,0,150)); L.alpha_composite(sh.filter(ImageFilter.GaussianBlur(14)))
    d.rounded_rectangle((30,30,30+w,30+h),16,fill=fill+(255,))
    # dashed border, 10 px outside the box
    x0,y0,x1,y1=18,18,42+w,42+h
    for (ax,ay,bx,by) in [(x0,y0,x1,y0),(x1,y0,x1,y1),(x1,y1,x0,y1),(x0,y1,x0,y0)]:
        n=int(math.hypot(bx-ax,by-ay)/14)
        for i in range(0,n,2): d.line((ax+(bx-ax)*i/n,ay+(by-ay)*i/n,ax+(bx-ax)*(i+1)/n,ay+(by-ay)*(i+1)/n),fill=(255,255,255,230),width=3)
    L.paste(ink+(255,),(30+(w-b.width)//2,30+pad[1]),b); L.paste(ink+(235,),(30+(w-s.width)//2,30+pad[1]+b.height-8),s); return L

def sticky(text,col=(246,214,88),size=(300,290),rot=-4,font=HAND,fs=86,ink=(30,30,34),tape=True,curl=True,lines=None):
    w,h=size; L=Image.new('RGBA',(w+80,h+90),(0,0,0,0))
    sh=Image.new('RGBA',L.size,(0,0,0,0)); ImageDraw.Draw(sh).polygon([(44,54),(40+w,50),(44+w,46+h+10),(36,50+h)],fill=(0,0,0,120)); L.alpha_composite(sh.filter(ImageFilter.GaussianBlur(12)))
    paper=np.zeros((h,w,4),np.float32); paper[...,:3]=col; paper[...,3]=255
    g=np.linspace(1.04,0.9,h)[:,None]; paper[...,:3]*=g[...,None]; paper[...,:3]+=_rng.normal(0,4,(h,w))[...,None]
    P=Image.fromarray(np.clip(paper,0,255).astype(np.uint8),'RGBA')
    if curl:   # folded corner bottom-right
        dc=ImageDraw.Draw(P); c=46; dc.polygon([(w-c,h),(w,h-c),(w,h)],fill=(0,0,0,0)); dc.polygon([(w-c,h),(w,h-c),(w-c+6,h-c+6)],fill=tuple(int(v*0.8) for v in col)+(255,))
    m=text_mask(lines or [text],font,fs,0.0,0.95); P.paste(ink+(240,),((w-m.width)//2,(h-m.height)//2),m)
    L.alpha_composite(P,(40,40))
    if tape: ImageDraw.Draw(L).rounded_rectangle((40+w//2-44,22,40+w//2+44,62),6,fill=(236,232,222,215))
    return L.rotate(rot,resample=Image.BICUBIC,expand=True)

def torn_mask(w,h,inset=40,seed=3,rough=16):
    """irregular torn-paper outline (L mask) with a white paper edge band."""
    rng=np.random.default_rng(seed); pts=[]
    for side in range(4):
        n=24
        for i in range(n):
            u=i/n
            p={0:(inset+u*(w-2*inset),inset),1:(w-inset,inset+u*(h-2*inset)),2:(w-inset-u*(w-2*inset),h-inset),3:(inset,h-inset-u*(h-2*inset))}[side]
            j=rng.normal(0,rough,2); pts.append((p[0]+j[0],p[1]+j[1]))
    m=Image.new('L',(w,h),0); ImageDraw.Draw(m).polygon(pts,fill=255); return m

def brackets(w,h,col=(255,255,255),arm=34,width=4):
    L=Image.new('RGBA',(w+10,h+10),(0,0,0,0)); d=ImageDraw.Draw(L); x0,y0,x1,y1=5,5,w+5,h+5
    for (cx,cy,sx,sy) in [(x0,y0,1,1),(x1,y0,-1,1),(x0,y1,1,-1),(x1,y1,-1,-1)]:
        d.line((cx,cy,cx+sx*arm,cy),fill=col+(255,),width=width); d.line((cx,cy,cx,cy+sy*arm),fill=col+(255,),width=width)
    return L

# ---------------------------------------------------------------- speaker matte (text behind the subject)
_sess=None
def person_mask(rgb):
    """u2net human matte for a 1080x1920 frame, float 0..1"""
    global _sess
    import onnxruntime as ort
    if _sess is None: _sess=ort.InferenceSession(_SP+'models/u2net_human_seg.onnx')
    iname=_sess.get_inputs()[0].name
    a=cv2.resize(rgb,(320,320),interpolation=cv2.INTER_AREA).astype(np.float32)/255; a=(a-[0.485,0.456,0.406])/[0.229,0.224,0.225]
    m=_sess.run(None,{iname:a.transpose(2,0,1)[None].astype(np.float32)})[0][0,0]; m=(m-m.min())/(m.max()-m.min()+1e-6)
    m=cv2.resize(m,(rgb.shape[1],rgb.shape[0]),interpolation=cv2.INTER_CUBIC)
    m=np.clip((m-0.35)/0.4,0,1); return cv2.GaussianBlur(m,(0,0),1.5)
def comp(base_rgb,layer,xy):
    b=Image.fromarray(base_rgb).convert('RGBA'); x,y=xy
    if x<0 or y<0:
        layer=layer.crop((max(0,-x),max(0,-y),layer.width,layer.height)); x,y=max(0,x),max(0,y)
    b.alpha_composite(layer,(int(x),int(y))); return np.array(b.convert('RGB'))
