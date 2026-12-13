"""Pictorial storyboard: one mocked-up 1080x1920 key frame per beat, built from the real footage,
generated plates, speaker cut-outs and the locked style (Inter Light / Inter ExtraBold gradient, amber, paper/cloth/halftone)."""
import cv2, numpy as np, os, json
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageOps, ImageEnhance
from fontTools.ttLib import TTFont
R='/home/user/Sadaf/clips/adhd_sensitivity_question/'; A=R+'assets/'; OUT=R+'storyboard/'
S='/tmp/claude-0/s/041009523303/scratchpad/sw/'; os.makedirs(S,exist_ok=True)
def ttf(n):
    p=S+n+'.ttf'
    if not os.path.exists(p): f=TTFont(A+'fonts/'+n+'.woff2'); f.flavor=None; f.save(p)
    return p
LIGHT=ttf('inter-latin-300-normal'); XB=ttf('inter-latin-800-normal'); BOLD=ttf('inter-latin-700-normal'); VT=ttf('vt323-latin-400-normal'); THIN=ttf('inter-latin-200-normal')
W,H=1080,1920; INK=(29,25,20); DEEP=(154,82,16); AMB=(245,167,58); PALE=(247,196,128)
VID=R+'adhd_raw_cut_nose_centred_40s_clean_audio.mp4'
def frame(t):
    cap=cv2.VideoCapture(VID); cap.set(cv2.CAP_PROP_POS_MSEC,t*1000); ok,f=cap.read(); return Image.fromarray(cv2.cvtColor(f,cv2.COLOR_BGR2RGB)).convert('RGBA')
def plate(n,size=(W,H)):
    im=Image.open(A+n).convert('RGB'); return ImageOps.fit(im,size,Image.LANCZOS).convert('RGBA')
def cut(n,h=None,gray=False):
    im=Image.open(A+'stills/'+n).convert('RGBA'); im=im.crop(im.getbbox())
    if h: im=im.resize((int(im.width*h/im.height),h),Image.LANCZOS)
    if gray: a=im.split()[3]; im=ImageOps.grayscale(im).convert('RGBA'); im.putalpha(a)
    return im
def key(n,bg='white',th=235):
    a=np.array(Image.open(A+n).convert('RGB')).astype(np.int16)
    m=(a.min(2)>th) if bg=='white' else (a.max(2)<18)
    al=np.where(m,0,255).astype(np.uint8); al=cv2.GaussianBlur(al,(5,5),0)
    im=Image.fromarray(a.astype(np.uint8)).convert('RGBA'); im.putalpha(Image.fromarray(al)); return im.crop(im.getbbox())
paper=Image.open(A+'textures/light_paper.png').convert('RGB')
cloth=np.array(Image.open(A+'textures/rough_cloth_overlay.png').convert('L')).astype(np.float32)
def textured(im,amt=0.45):
    a=np.array(im.convert('RGB')).astype(np.float32); return Image.fromarray(np.clip(a+(cloth-128)[...,None]*amt,0,255).astype(np.uint8)).convert('RGBA')
def paper_bg(): return textured(paper,0.5)
def halftone(im,col=INK,pitch=12):
    a=np.array(im.convert('RGBA')); g=cv2.cvtColor(a[...,:3],cv2.COLOR_RGB2GRAY).astype(np.float32)/255; al=a[...,3]/255
    m=np.zeros(g.shape,np.uint8)
    for y in range(pitch//2,g.shape[0],pitch):
        for x in range(pitch//2,g.shape[1],pitch):
            if al[y,x]<0.5: continue
            r=(1-g[y,x])**0.9*pitch*0.62
            if r>0.6: cv2.circle(m,(x,y),int(round(r)),255,-1,cv2.LINE_AA)
    o=Image.new('RGBA',im.size,col+(255,)); o.putalpha(Image.fromarray(m)); return o
def shadow(im,base,xy,blur=18,op=110):
    sh=Image.new('RGBA',base.size,(0,0,0,0)); a=im.split()[3].point(lambda v:v*op//255)
    s=Image.new('RGBA',im.size,(0,0,0,255)); s.putalpha(a); sh.alpha_composite(s,(int(xy[0]),int(xy[1])+14))
    base.alpha_composite(sh.filter(ImageFilter.GaussianBlur(blur))); base.alpha_composite(im,(int(xy[0]),int(xy[1])))
def tw(d,t,f,tr): return sum(d.textlength(c,font=f)+tr for c in t)-tr
def tdraw(d,x,y,t,f,fill,tr):
    for c in t: d.text((x,y),c,font=f,fill=fill); x+=d.textlength(c,font=f)+tr
def caption(im,setup,hero,y=1150,light=False,size=128,setup_size=58,center=True):
    """setup in Inter Light; hero in Inter ExtraBold -4% with gradient. Footage/dark: white->pale amber. Paper: ink->deep amber."""
    d=ImageDraw.Draw(im); sf=ImageFont.truetype(LIGHT,setup_size); hs=size; hf=ImageFont.truetype(XB,hs)
    while tw(d,hero,hf,-0.04*hs)>W-140: hs-=4; hf=ImageFont.truetype(XB,hs)
    ht=-0.04*hs; hw=tw(d,hero,hf,ht); x0=(W-hw)/2 if center else 80
    m=Image.new('L',im.size,0); tdraw(ImageDraw.Draw(m),x0,y+setup_size+4,hero,hf,255,ht)
    t=np.clip((np.arange(W)-x0)/max(hw,1),0,1)[None,:,None]**1.2
    c0,c1=(np.array(INK),np.array(DEEP)) if light else (np.array([255,255,255]),np.array(PALE))
    g=np.broadcast_to((1-t)*c0+t*c1,(H,W,3)).astype(np.uint8)
    if not light:
        sh=Image.new('RGBA',im.size,(0,0,0,0)); sd=ImageDraw.Draw(sh); tdraw(sd,x0,y,setup,sf,(0,0,0,150),-0.6); sd.bitmap((0,0),m,fill=(0,0,0,150))
        im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(12)))
    fill=Image.fromarray(g).convert('RGBA'); fill.putalpha(m); im.alpha_composite(fill)
    tdraw(ImageDraw.Draw(im),x0+4,y,setup,sf,(INK+(255,)) if light else (255,255,255,255),-0.6)
    return im
def vignette(im,amt=0.55):
    yy,xx=np.mgrid[0:H,0:W]; r=np.sqrt(((xx-W/2)/(W/2))**2+((yy-H*0.45)/(H*0.6))**2)
    v=np.clip(1-amt*np.clip(r-0.55,0,1),0,1)[...,None]; a=np.array(im.convert('RGB')).astype(np.float32)*v
    return Image.fromarray(a.astype(np.uint8)).convert('RGBA')
def brackets(d,box,col=(255,255,255),L=70,w=5):
    x0,y0,x1,y1=box
    for (x,y,sx,sy) in [(x0,y0,1,1),(x1,y0,-1,1),(x0,y1,1,-1),(x1,y1,-1,-1)]:
        d.line([(x,y),(x+sx*L,y)],fill=col,width=w); d.line([(x,y),(x,y+sy*L)],fill=col,width=w)
def screens(plate_im,thr=150):
    a=np.array(plate_im.convert('RGB')); g=cv2.cvtColor(a,cv2.COLOR_RGB2GRAY); m=(g>thr).astype(np.uint8)*255
    m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((15,15),np.uint8)); n,l,st,_=cv2.connectedComponentsWithStats(m)
    return sorted([tuple(st[i][:4]) for i in range(1,n) if st[i][4]>6000],key=lambda b:-b[2]*b[3])
def into(base,img,box,tint=None,alpha=235):
    x,y,w,h=box; im=ImageOps.fit(img.convert('RGB'),(w,h),Image.LANCZOS)
    if tint: im=Image.blend(im,Image.new('RGB',im.size,tint),0.25)
    im=im.convert('RGBA'); im.putalpha(alpha); base.alpha_composite(im,(x,y))
def tv_with(im,content,x,y,width=900):
    tv=key('objects/l7-l10_crt_tv_on_white.png'); tv=tv.resize((width,int(tv.height*width/tv.width)),Image.LANCZOS)
    shadow(tv,im,(x,y),op=90)
    sx,sy,sw,sh=int(x+tv.width*0.090),int(y+tv.height*0.165),int(tv.width*0.533),int(tv.height*0.585)
    c=ImageOps.fit(content.convert('RGB'),(sw,sh),Image.LANCZOS).convert('RGBA')
    mk=Image.new('L',(sw,sh),0); ImageDraw.Draw(mk).rounded_rectangle([0,0,sw-1,sh-1],radius=int(sw*0.09),fill=255)
    gl=Image.new('RGBA',(sw,sh),(255,255,255,0)); ImageDraw.Draw(gl).ellipse([-sw*0.2,-sh*0.6,sw*0.9,sh*0.35],fill=(255,255,255,40))
    c.alpha_composite(gl.filter(ImageFilter.GaussianBlur(20))); c.putalpha(mk); im.alpha_composite(c,(sx,sy)); return tv
