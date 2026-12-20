"""Designed key frames (1080x1920) for the passion clip, built in code from real frames."""
import numpy as np,cv2,json,os,math,random
from PIL import Image,ImageDraw,ImageFont,ImageFilter,ImageChops
W,H=1080,1920
WD="/tmp/claude-0/s/318028508740/scratchpad/work/";FD="/tmp/claude-0/s/318028508740/scratchpad/fonts/"
INTER_L="/usr/share/fonts/opentype/inter/Inter-Light.otf";INTER_XB="/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf"
ANTON=FD+"anton-latin-400-normal.woff2";ARCH=FD+"archivo-black-latin-400-normal.woff2";CAVEAT=FD+"caveat-latin-700-normal.woff2";SERIF_I=FD+"instrument-serif-latin-400-italic.woff2"
AMBER=(0xE3,0x9A,0x45);RED=(0xD8,0x2B,0x22)
rng=np.random.default_rng(3)
def F(p,s):return ImageFont.truetype(p,s)
def frame(t):
    cap=cv2.VideoCapture(WD+"raw_cut.mp4");cap.set(cv2.CAP_PROP_POS_MSEC,t*1000);ok,f=cap.read();return Image.fromarray(f[:,:,::-1])
def alpha_of(img):
    import mediapipe as mp
    from mediapipe.tasks.python import vision,BaseOptions
    seg=vision.ImageSegmenter.create_from_options(vision.ImageSegmenterOptions(base_options=BaseOptions(model_asset_path="/tmp/claude-0/s/318028508740/scratchpad/models/selfie_multiclass.tflite"),output_confidence_masks=True))
    R=seg.segment(mp.Image(image_format=mp.ImageFormat.SRGB,data=np.ascontiguousarray(np.array(img.convert("RGB")))))
    a=np.squeeze(1-R.confidence_masks[0].numpy_view())
    n,lab,st,_=cv2.connectedComponentsWithStats((a>0.5).astype(np.uint8));k=1+np.argmax(st[1:,4]);a=a*(lab==k)
    a=cv2.GaussianBlur(np.clip((a-0.35)/0.4,0,1).astype(np.float32),(0,0),1.5)
    return Image.fromarray((a*255).astype(np.uint8))
# ---------- textures
def noise(h,w,s):n=rng.standard_normal((h//s+2,w//s+2)).astype(np.float32);return cv2.resize(n,(w,h),interpolation=cv2.INTER_CUBIC)
def grain(img,amt=7):
    a=np.array(img.convert("RGB")).astype(np.float32);a+=rng.standard_normal(a.shape[:2])[...,None]*amt;return Image.fromarray(np.clip(a,0,255).astype(np.uint8))
def vignette(img,k=0.55):
    y,x=np.mgrid[0:H,0:W];d=np.sqrt(((x-W/2)/(W*0.75))**2+((y-H*0.45)/(H*0.7))**2)
    a=np.array(img).astype(np.float32)*(1-k*np.clip(d,0,1.2)**2)[...,None];return Image.fromarray(np.clip(a,0,255).astype(np.uint8))
def anoise(h,w,sy,sx):n=rng.standard_normal((h//sy+2,w//sx+2)).astype(np.float32);return cv2.resize(n,(w,h),interpolation=cv2.INTER_CUBIC)
def wood(dark=0.55):
    y,x=np.mgrid[0:H,0:W].astype(np.float32)
    warp=anoise(H,W,400,90)*38+anoise(H,W,120,30)*6
    grainl=np.sin((x+warp)/5.5)*0.5+0.5
    streak=anoise(H,W,260,3)*0.35+anoise(H,W,60,2)*0.18
    v=0.62+0.16*grainl+0.22*streak
    img=np.array([112,72,40],np.float32)*dark/0.55*v[...,None]
    for px in (270,540,810): img[:,px-2:px+2]*=0.35; img[:,px+2:px+8]*=1.08
    return Image.fromarray(np.clip(img,0,255).astype(np.uint8))
def spotlight(col=(200,20,18),bg=(22,3,4)):
    y,x=np.mgrid[0:H,0:W].astype(np.float32)
    width=60+y*0.42;cone=np.exp(-((x-W/2)/width)**2)*np.clip(1.1-y/H*0.55,0,1)
    floor=np.exp(-(((x-W/2)/420)**2+((y-1420)/140)**2))*0.55
    m=np.clip(cone*0.95+floor,0,1)+noise(H,W,6)*0.03
    img=np.array(bg,np.float32)*(1-m[...,None])+np.array(col,np.float32)*m[...,None]
    img+=np.exp(-(((x-W/2)/50)**2+((y-20)/40)**2))[...,None]*np.array([255,190,170])
    return Image.fromarray(np.clip(img,0,255).astype(np.uint8))
def green_field():
    y,x=np.mgrid[0:H,0:W].astype(np.float32);d=np.sqrt(((x-W/2)/700)**2+((y-H*0.42)/1100)**2)
    c0=np.array([142,184,78],np.float32);c1=np.array([38,62,22],np.float32);t=np.clip(d,0,1)[...,None]
    img=c0*(1-t)+c1*t
    stripes=(np.sin((x+y)*0.9)>0.6)*6;img+=stripes[...,None]*0.6
    return Image.fromarray(np.clip(img,0,255).astype(np.uint8))
def mat():
    img=Image.new("RGB",(W,H),(32,92,64));d=ImageDraw.Draw(img)
    for i in range(0,max(W,H),45):
        c=(70,140,100) if i%225 else (120,190,140);d.line([(i,0),(i,H)],fill=c,width=1 if i%225 else 2);d.line([(0,i),(W,i)],fill=c,width=1 if i%225 else 2)
    d.line([(0,0),(W,H*0.56)],fill=(90,170,120),width=2);d.line([(W,0),(0,H*0.56)],fill=(90,170,120),width=2)
    return grain(img,5)
# ---------- objects
def shadow(layer,off=(10,18),blur=18,op=0.55):
    a=layer.getchannel("A").filter(ImageFilter.GaussianBlur(blur)).point(lambda v:int(v*op));s=Image.new("RGBA",layer.size,(0,0,0,0));s.putalpha(a)
    out=Image.new("RGBA",(layer.width+abs(off[0])*2+blur*4,layer.height+abs(off[1])*2+blur*4),(0,0,0,0));o=(blur*2,blur*2)
    out.alpha_composite(s,(o[0]+off[0],o[1]+off[1]));out.alpha_composite(layer,o);return out,o
def place(cv,layer,cx,cy,rot=0,sh=True):
    if rot:layer=layer.rotate(rot,resample=Image.BICUBIC,expand=True)
    if sh:layer,o=shadow(layer)
    cv.alpha_composite(layer,(int(cx-layer.width/2),int(cy-layer.height/2)))
def torn_mask(w,h,amp=9):
    m=Image.new("L",(w,h),0);pts=[]
    def edge(n,a):return np.cumsum(rng.normal(0,1,n))*0.6+rng.normal(0,amp*0.35,n)
    for i,(x0,y0,x1,y1) in enumerate([(0,0,w,0),(w,0,w,h),(w,h,0,h),(0,h,0,0)]):
        n=60;e=edge(n,amp);e-=np.linspace(e[0],e[-1],n)
        for k in range(n):
            t=k/n;x=x0+(x1-x0)*t;y=y0+(y1-y0)*t;nx,ny=(0,1) if i==0 else (-1,0) if i==1 else (0,-1) if i==2 else (1,0)
            pts.append((x+nx*(amp+e[k]),y+ny*(amp+e[k])))
    ImageDraw.Draw(m).polygon(pts,fill=255);return m
def torn_photo(img,w,border=22,bw=False):
    p=img.copy().convert("RGB");p=p.resize((w,int(w*p.height/p.width)))
    if bw:p=p.convert("L").convert("RGB")
    pw,ph=p.size;paper=Image.new("RGBA",(pw+border*2,ph+border*2),(238,234,224,255));paper.paste(p,(border,border))
    tex=np.array(paper).astype(np.float32);tex[...,:3]+=noise(paper.height,paper.width,2)[...,None]*4;paper=Image.fromarray(np.clip(tex,0,255).astype(np.uint8),"RGBA")
    paper.putalpha(torn_mask(*paper.size));return paper
def tape(w=210,h=58):
    t=Image.new("RGBA",(w,h),(0,0,0,0));d=ImageDraw.Draw(t);pts=[(0,0)]
    pts+=[(w,0)]+[(w-rng.integers(0,8),y) for y in range(0,h,6)]+[(w,h),(0,h)]+[(rng.integers(0,8),y) for y in range(h,0,-6)]
    d.polygon(pts,fill=(232,222,196,200));return t
def text_layer(txt,font,fill=(255,255,255),track=0.0,grad=None):
    w=int(font.getlength(txt)+abs(track)*font.size*len(txt)+40);h=int(font.size*1.45)
    m=Image.new("L",(w,h),0);d=ImageDraw.Draw(m);x=12
    for ch in txt:d.text((x,int(font.size*0.12)),ch,font=font,fill=255);x+=font.getlength(ch)+track*font.size
    m=m.crop((0,0,int(x)+12,h))
    if grad:g=np.linspace(0,1,m.width)[None,:,None];col=(np.array(grad[0])*(1-g)+np.array(grad[1])*g)*np.ones((h,1,1))
    else:col=np.ones((h,m.width,3))*np.array(fill)
    return Image.fromarray(np.dstack([col,np.array(m)[...,None]]).astype(np.uint8),"RGBA")
def chip(txt,font,bg,fg=(255,255,255),pad=(26,12)):
    t=text_layer(txt,font,fg);c=Image.new("RGBA",(t.width+pad[0]*2-24,t.height+pad[1]*2-10),(0,0,0,0))
    ImageDraw.Draw(c).rounded_rectangle([0,0,c.width-1,c.height-1],radius=10,fill=bg);c.alpha_composite(t,(pad[0]-12,pad[1]-6));return c
def dashed(d,pts,col,w=8,dash=26,gap=16):
    acc=0;on=True
    for (x0,y0),(x1,y1) in zip(pts,pts[1:]):
        L=math.hypot(x1-x0,y1-y0);s=0
        while s<L:
            seg=min(dash if on else gap,L-s)
            if on:d.line([(x0+(x1-x0)*s/L,y0+(y1-y0)*s/L),(x0+(x1-x0)*(s+seg)/L,y0+(y1-y0)*(s+seg)/L)],fill=col,width=w)
            s+=seg;on=not on
def computer(sw=520,screen_text=None,dark=False):
    w=sw+120;h=int(sw*1.62);c=Image.new("RGBA",(w,h),(0,0,0,0));d=ImageDraw.Draw(c)
    body=(206,199,182);shade=(170,163,146)
    d.rounded_rectangle([0,0,w,int(sw*0.98)],radius=26,fill=body,outline=shade,width=4)
    d.rounded_rectangle([40,40,w-40,int(sw*0.98)-60],radius=22,fill=(60,58,54))
    scr=[62,62,w-62,int(sw*0.98)-82];d.rounded_rectangle(scr,radius=30,fill=(26,40,30) if dark else (238,240,236))
    base_y=int(sw*0.98);d.rectangle([20,base_y,w-20,base_y+int(sw*0.26)],fill=shade)
    for i in range(4):d.line([(50,base_y+24+i*14),(w*0.5,base_y+24+i*14)],fill=(140,134,120),width=5)
    d.rounded_rectangle([w*0.56,base_y+40,w*0.86,base_y+58],radius=6,fill=(60,58,54))
    ky=base_y+int(sw*0.26)+10;d.polygon([(30,ky),(w-30,ky),(w,h-4),(0,h-4)],fill=body,outline=shade)
    for r in range(4):
        for k in range(13):
            x=46+k*(w-92)/13+r*6;y=ky+18+r*((h-ky-36)/4);d.rounded_rectangle([x,y,x+(w-92)/13-8,y+(h-ky-36)/4-10],radius=4,fill=(92,88,80))
    a=np.array(c).astype(np.float32);a[...,:3]+=noise(h,w,2)[...,None]*5;c=Image.fromarray(np.clip(a,0,255).astype(np.uint8),"RGBA")
    return c,scr
def sticky(txt,col,size=230,rot=0):
    s=Image.new("RGBA",(size,size),col+(255,));d=ImageDraw.Draw(s);d.rectangle([0,0,size,30],fill=tuple(int(v*0.9) for v in col)+(255,))
    f=F(CAVEAT,int(size*0.27));tw=f.getlength(txt);d.text(((size-tw)/2,size*0.36),txt,font=f,fill=(40,34,30))
    return s
def switch(on=True):
    w,h=300,470;s=Image.new("RGBA",(w,h),(0,0,0,0));d=ImageDraw.Draw(s)
    d.rounded_rectangle([0,0,w,h],radius=30,fill=(236,228,212),outline=(196,186,168),width=5)
    for y in (46,h-46):d.ellipse([w/2-15,y-15,w/2+15,y+15],fill=(190,180,160));d.line([(w/2-10,y),(w/2+10,y)],fill=(120,110,95),width=4)
    d.rounded_rectangle([w/2-58,h/2-110,w/2+58,h/2+110],radius=16,fill=(206,196,178))
    if on:d.rounded_rectangle([w/2-46,h/2-104,w/2+46,h/2+10],radius=18,fill=(250,246,236),outline=(170,160,140),width=3)
    else:d.rounded_rectangle([w/2-46,h/2-10,w/2+46,h/2+104],radius=18,fill=(250,246,236),outline=(170,160,140),width=3)
    return s
# ---------- caption (settled state, same spec as the video)
G0,G1=(0xF5,0xF8,0xF0),(0xB7,0xCC,0x91)
def caption(cv,setup,bold,base=1530,x0=92):
    px=124
    while bold:
        f=F(INTER_XB,px);w=sum(text_layer(t,f,track=-0.04).width-24 for t in bold.split())+f.getlength(" ")*0.8*(len(bold.split())-1)
        if w<=900 or px<70:break
        px-=4
    L=Image.new("RGBA",(W,H),(0,0,0,0));x=x0
    if bold:
        f=F(INTER_XB,px)
        for t in bold.split():l=text_layer(t,f,track=-0.04,grad=(G0,G1));L.alpha_composite(l,(int(x-12),int(base-px*1.05)));x+=l.width-24+f.getlength(" ")*0.8
    if setup:
        fs=F(INTER_L,58);l=text_layer(setup,fs,(250,250,250),track=-0.01);y=base-(px*1.05 if bold else 0)-18-58*1.2 if bold else base-58*1.2
        L.alpha_composite(l,(x0-12,int(y)))
    sh=Image.new("RGBA",(W,H),(0,0,0,0));sh.putalpha(L.getchannel("A").point(lambda v:int(v*0.5)).filter(ImageFilter.GaussianBlur(14)))
    cv.alpha_composite(sh,(0,6));cv.alpha_composite(L)
def finish(cv,setup,bold,vig=0.5,gr=6):
    img=vignette(cv.convert("RGB"),vig);img=grain(img,gr).convert("RGBA");caption(img,setup,bold);return img.convert("RGB")
def cutout(t,box=None,fade=(0.62,0.85),drop_light=False):
    fr=frame(t);a=alpha_of(fr);arr=np.array(a).astype(np.float32)
    if drop_light:
        hsv=cv2.cvtColor(np.array(fr.convert("RGB")),cv2.COLOR_RGB2HSV);light=((hsv[...,2]>125)&(hsv[...,1]<70)).astype(np.float32)
        arr*=1-cv2.GaussianBlur(cv2.dilate(light,np.ones((9,9))),(0,0),3)
    y=np.linspace(0,1,fr.height)[:,None];arr*=np.clip((fade[1]-y)/(fade[1]-fade[0]),0,1)
    o=fr.convert("RGBA");o.putalpha(Image.fromarray(arr.astype(np.uint8)));return o
