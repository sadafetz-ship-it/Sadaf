"""Scenes rebuilt from the user's per-frame references on the planning board (frames 6, 7, 9a, 9b, 11).
Reference looks only (layout, light, type placement); all pixels come from the footage, our cut-outs and CC web assets."""
import math, os
from sb_lib import *

SERIF_I=ttf('instrument-serif-latin-400-italic')
WEB=A+'web/'

def gray(im):
    a=im.split()[3] if im.mode=='RGBA' else None
    g=ImageOps.grayscale(im.convert('RGB')).convert('RGBA')
    if a: g.putalpha(a)
    return g

def guest_cut(n,h):
    im=Image.open(A+'stills/'+n).convert('RGBA'); im=im.crop(im.getbbox())
    return im.resize((int(im.width*h/im.height),h),Image.LANCZOS)

# ---------- frame 6: retro OS dialog over dark, warm footage (ref: mirror + "Done" dialog)
def scene6():
    im=frame(17.2).convert('RGB')
    im=ImageEnhance.Brightness(im).enhance(0.55); im=ImageEnhance.Color(im).enhance(0.8)
    warm=Image.new('RGB',im.size,(120,70,25)); im=Image.blend(im,warm,0.18).filter(ImageFilter.GaussianBlur(1.5))
    im=vignette(im.convert('RGBA'),0.9)
    x0,y0,w,h=110,1010,860,380
    dlg=Image.new('RGBA',(w,h),(222,222,218,255)); d=ImageDraw.Draw(dlg)
    d.rectangle([0,0,w-1,h-1],outline=(250,250,250),width=4); d.line([(w-2,0),(w-2,h)],fill=(90,90,90),width=4); d.line([(0,h-2),(w,h-2)],fill=(90,90,90),width=4)
    d.rectangle([6,6,w-7,62],fill=(18,28,128))
    d.text((22,8),"classification.exe",font=ImageFont.truetype(VT,50),fill=(240,240,240))
    bx=w-58; d.rectangle([bx,14,bx+40,54],fill=(222,222,218),outline=(60,60,60),width=2); d.text((bx+9,8),"x",font=ImageFont.truetype(VT,48),fill=INK)
    f=ImageFont.truetype(ttf('archivo-black-latin-400-normal'),66)
    for i,t in enumerate(["NOT CLASSIFIED","CORRECTLY"]):
        tx=(w-d.textlength(t,font=f))/2; d.text((tx,100+i*82),t,font=f,fill=(24,24,30))
    bw,bh=260,70; bx0=(w-bw)/2; by0=h-bh-34
    d.rectangle([bx0,by0,bx0+bw,by0+bh],outline=INK,width=4); d.rectangle([bx0+6,by0+6,bx0+bw-6,by0+bh-6],outline=(120,120,120),width=2)
    ft=ImageFont.truetype(LIGHT,40); d.text((bx0+(bw-d.textlength('Done',font=ft))/2,by0+12),"Done",font=ft,fill=INK)
    shadow(dlg,im,(x0,y0),blur=24,op=170)
    return im

# ---------- frame 7: cream ground, thin setup + hero word in an amber box, four puzzle pieces A D H D
def puzzle(im,cx,cy,size,n,letters,only=None):
    s=2; S2=size*s; big=Image.new('L',(S2*2+40*s,S2*2+40*s),0)
    half=S2; k=int(S2*0.16)
    pieces=[]
    for j in range(2):
        for i in range(2):
            m=Image.new('L',big.size,0); d=ImageDraw.Draw(m)
            x=20*s+i*half; y=20*s+j*half
            d.rounded_rectangle([x,y,x+half,y+half],radius=int(half*0.12) ,fill=255)
            pieces.append((m,d,x,y))
    def tab(a,b,cx_,cy_,sign):  # piece a gets the knob, piece b the hole
        pieces[a][1].ellipse([cx_-k,cy_-k,cx_+k,cy_+k],fill=255); pieces[b][1].ellipse([cx_-k,cy_-k,cx_+k,cy_+k],fill=0)
    o=20*s
    tab(1,0,o+half,o+half*0.5,1)        # TR knob into TL
    tab(0,2,o+half*0.5,o+half,1)        # TL knob into BL
    tab(3,1,o+half*1.5,o+half,1)        # BR knob into TR
    tab(2,3,o+half,o+half*1.5,1)        # BL knob into BR
    cols=[(196,122,72),(170,88,38),(160,80,34),(204,134,86)]
    gap=10*s; offs=[(-gap,-gap),(gap,-gap),(-gap,gap),(gap,gap)]
    layer=Image.new('RGBA',big.size,(0,0,0,0))
    for idx,((m,d,x,y),c) in enumerate(zip(pieces,cols)):
        if idx>=n or (only is not None and idx!=only): continue
        g=np.zeros(big.size[::-1]+(4,),np.uint8)
        yy,xx=np.mgrid[0:big.size[1],0:big.size[0]]; t=np.clip(((xx-x)+(yy-y))/(2*half),0,1)[...,None]
        c0=np.array(c,np.float32); g[...,:3]=(c0*(1.08-0.2*t)).clip(0,255).astype(np.uint8); g[...,3]=np.array(m)
        p=Image.fromarray(g); pl=Image.new('RGBA',big.size,(0,0,0,0)); pl.alpha_composite(p,offs[idx]); layer.alpha_composite(pl)
        f=ImageFont.truetype(XB,int(half*0.5)); ld=ImageDraw.Draw(layer); t_=letters[idx]
        ld.text((x+half/2-ld.textlength(t_,font=f)/2+offs[idx][0],y+half*0.2+offs[idx][1]),t_,font=f,fill=(250,238,222,235))
    layer=layer.resize((big.width//s,big.height//s),Image.LANCZOS)
    shadow(layer,im,(cx-layer.width/2,cy-layer.height/2),blur=26,op=90)

def scene7():
    im=Image.new('RGBA',(W,H),(248,236,228,255)); im=textured(im,0.25)
    glow=Image.new('RGBA',(W,H),(0,0,0,0)); ImageDraw.Draw(glow).ellipse([140,500,940,1500],fill=(255,248,242,160)); im.alpha_composite(glow.filter(ImageFilter.GaussianBlur(120)))
    d=ImageDraw.Draw(im)
    sf=ImageFont.truetype(LIGHT,58); setup="hyperactivity"
    hero="Disorder"; hf=ImageFont.truetype(XB,170); tr=-0.04*170; hw=tw(d,hero,hf,tr)
    bx0=(W-hw)/2-34; by0=560; bx1=bx0+hw+68; by1=by0+214
    tdraw(d,bx0+18,by0-78,setup,sf,(150,70,30),-0.6)
    d.rectangle([bx0,by0,bx1,by1],fill=(196,118,66))
    m=Image.new('L',im.size,0); tdraw(ImageDraw.Draw(m),bx0+34,by0+6,hero,hf,255,tr)
    t=np.clip((np.arange(W)-bx0)/max(hw,1),0,1)[None,:,None]
    g=np.broadcast_to((1-t)*np.array([250,226,206])+t*np.array([255,250,244]),(H,W,3)).astype(np.uint8)
    fl=Image.fromarray(g).convert('RGBA'); fl.putalpha(m); im.alpha_composite(fl)
    puzzle(im,W/2,1170,250,4,"ADHD")
    return im

# ---------- frame 9a: B&W crowd from behind, grey seamless, guest facing camera with a yellow halo, italic serif words spread
def grey_seamless():
    y=np.linspace(0,1,H)[:,None,None]; top=np.array([232,232,230]); bot=np.array([176,176,174])
    a=(top*(1-y)+bot*y)*np.ones((1,W,1)); return Image.fromarray(a.astype(np.uint8)).convert('RGBA')

def scene9a():
    im=grey_seamless()
    halo=Image.new('RGBA',(W,H),(0,0,0,0)); ImageDraw.Draw(halo).ellipse([W/2-150,560,W/2+150,860],fill=(250,232,120,230)); im.alpha_composite(halo.filter(ImageFilter.GaussianBlur(28)))
    g=gray(guest_cut('cutout_l8-l9_guest_a.png',720)); g=ImageEnhance.Contrast(g).enhance(1.1)
    im.alpha_composite(g,(int(W/2-g.width*0.50),560))
    crowd=Image.open(WEB+'s9a_crowd_3.jpg').convert('RGB'); crowd=ImageOps.fit(crowd,(W,int(W*crowd.height/crowd.width)),Image.LANCZOS)
    crowd=crowd.crop((0,int(crowd.height*0.30),W,crowd.height)); crowd=gray(ImageEnhance.Contrast(crowd).enhance(1.15))
    cr=crowd.resize((W,int(crowd.height*1.25)),Image.LANCZOS)
    mk=np.ones((cr.height,W),np.float32); fade=int(cr.height*0.07); mk[:fade]=np.linspace(0,1,fade)[:,None]**1.5
    cr.putalpha(Image.fromarray((mk*255).astype(np.uint8)))
    im.alpha_composite(cr,(0,H-cr.height+40))
    floor=Image.new('RGBA',(W,H),(0,0,0,0)); fd=ImageDraw.Draw(floor); fd.rectangle([0,H-140,W,H],fill=(150,150,148,200)); im.alpha_composite(floor.filter(ImageFilter.GaussianBlur(40)))
    d=ImageDraw.Draw(im); f=ImageFont.truetype(SERIF_I,82)
    for x,t in [(110,'not'),(400,'everybody'),(790,'presents')]: d.text((x,410),t,font=f,fill=(32,30,28))
    a=np.array(im.convert('RGB')).astype(np.float32); n=np.random.default_rng(1).normal(0,7,a.shape[:2])[...,None]
    return vignette(Image.fromarray(np.clip(a+n,0,255).astype(np.uint8)).convert('RGBA'),0.35)

# ---------- frame 9b: guest sharp in the middle of a blurred B&W crowd, white italic serif word
def scene9b():
    bg=Image.open(WEB+'s9a_crowd_5.jpg').convert('RGB'); bg=ImageOps.fit(bg,(W,H),Image.LANCZOS,centering=(0.5,0.4))
    bg=gray(bg).filter(ImageFilter.GaussianBlur(14)); bg=ImageEnhance.Brightness(bg).enhance(1.15)
    haze=Image.new('RGBA',(W,H),(215,215,215,70)); bg.alpha_composite(haze)
    g=gray(guest_cut('cutout_l3_guest_a.png',1250)); g=ImageEnhance.Contrast(g).enhance(1.15)
    sh=Image.new('RGBA',(W,H),(0,0,0,0)); ImageDraw.Draw(sh).ellipse([W/2-420,720,W/2+420,1700],fill=(0,0,0,120)); bg.alpha_composite(sh.filter(ImageFilter.GaussianBlur(80)))
    bg.alpha_composite(g,(int(W/2-g.width*0.5),620))
    fg=Image.open(WEB+'s9a_crowd_5.jpg').convert('RGB'); fg=gray(ImageOps.fit(fg,(W,700),Image.LANCZOS,centering=(0.5,1.0))).filter(ImageFilter.GaussianBlur(30))
    fg=ImageEnhance.Brightness(fg).enhance(0.45)
    mk=np.zeros((700,W),np.float32); mk[:]=np.linspace(0,1,700)[:,None]**0.8; xx=np.abs(np.linspace(-1,1,W))[None,:]; mk*=np.clip(0.35+xx,0,1)
    fg.putalpha(Image.fromarray((mk*255).astype(np.uint8))); bg.alpha_composite(fg,(0,H-700))
    im=vignette(bg,0.6); d=ImageDraw.Draw(im)
    f=ImageFont.truetype(SERIF_I,104); t1='attention'; t2='deficit.'
    for i,t in enumerate([t1,t2]):
        x=(W-d.textlength(t,font=f))/2; y=1330+i*104
        s=Image.new('RGBA',(W,H),(0,0,0,0)); ImageDraw.Draw(s).text((x,y),t,font=f,fill=(0,0,0,170)); im.alpha_composite(s.filter(ImageFilter.GaussianBlur(10)))
        ImageDraw.Draw(im).text((x,y),t,font=f,fill=(248,246,240))
    a=np.array(im.convert('RGB')).astype(np.float32); n=np.random.default_rng(2).normal(0,6,a.shape[:2])[...,None]
    return Image.fromarray(np.clip(a+n,0,255).astype(np.uint8)).convert('RGBA')

# ---------- frame 11: line chart with dotted fill and an amber marker tag (ref: "final meal at 6 PM")
def scene11():
    im=Image.new('RGBA',(W,H),(236,228,218,255)); im=textured(im,0.3)
    sh=Image.new('RGBA',(W,H),(0,0,0,0)); sd=ImageDraw.Draw(sh)
    for k in range(3): sd.polygon([(500+k*260,0),(700+k*260,0),(250+k*260,1500),(50+k*260,1500)],fill=(255,250,240,70))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(40)))
    d=ImageDraw.Draw(im)
    sf=ImageFont.truetype(LIGHT,64); hf=ImageFont.truetype(XB,150)
    tdraw(d,80,560,"ATTENTION",ImageFont.truetype(BOLD,34),INK,4)
    x0,x1,yb=60,1020,1380
    xs=np.linspace(x0,x1-60,220); rng=np.random.default_rng(5)
    base=1170+rng.normal(0,1,xs.size).cumsum()*2.2; base-=np.linspace(0,base[-1]-base[0],xs.size)
    bump=np.exp(-((xs-610)/95)**8)*-300
    ys=np.convolve(base,np.ones(5)/5,'same')+bump; ys[:3]=ys[3]; ys[-3:]=ys[-4]
    dots=Image.new('RGBA',(W,H),(0,0,0,0)); dd=ImageDraw.Draw(dots)
    for x in range(x0,x1-60,12):
        ytop=np.interp(x,xs,ys)
        for y in range(int(ytop)+12,yb,12): dd.ellipse([x-2,y-2,x+2,y+2],fill=(120,110,100,int(120*(1-(y-ytop)/(yb-ytop+1))+30)))
    im.alpha_composite(dots)
    def g(dr,s):
        dr.line([(x*s,y*s) for x,y in zip(xs,ys)],fill=INK+(255,),width=6*s,joint='curve')
        dr.line([(x0*s,yb*s),(x1*s,yb*s)],fill=(150,140,130,255),width=3*s)
        mx=505; dr.line([(mx*s,800*s),(mx*s,(yb+20)*s)],fill=(232,96,40,255),width=6*s)
        ex,ey=xs[-1],ys[-1]
        dr.ellipse([(ex-28)*s,(ey-28)*s,(ex+28)*s,(ey+28)*s],outline=(232,96,40,140),width=3*s); dr.ellipse([(ex-16)*s,(ey-16)*s,(ex+16)*s,(ey+16)*s],fill=(232,96,40,255))
    im.alpha_composite(Image.new('RGBA',(W,H)) if False else _aa(g))
    d=ImageDraw.Draw(im); f=ImageFont.truetype(BOLD,40)
    t='HYPERFOCUS'; tw_=d.textlength(t,font=f); d.rectangle([505-tw_/2-22,730,505+tw_/2+22,800],fill=(232,96,40)); d.text((505-tw_/2,741),t,font=f,fill='white')
    t='usual'; tw2=d.textlength(t,font=f); d.rectangle([890-tw2/2-20,1010,890+tw2/2+20,1074],fill=INK); d.text((890-tw2/2,1018),t,font=f,fill='white')
    fl=ImageFont.truetype(BOLD,30)
    for x,t in [(150,'email'),(380,'chores'),(610,'drawing'),(840,'meetings')]:
        d.line([(x,yb),(x,yb+18)],fill=INK,width=3); d.text((x-d.textlength(t.upper(),font=fl)/2,yb+30),t.upper(),font=fl,fill=INK)
    caption(im,"and hyperfocus in","certain areas.",y=1560,light=True,size=104,setup_size=50)
    return im

def _aa(fn,scale=2):
    big=Image.new('RGBA',(W*scale,H*scale),(0,0,0,0)); fn(ImageDraw.Draw(big),scale); return big.resize((W,H),Image.LANCZOS)

if __name__=='__main__':
    import sys
    for n,fn in [('6',scene6),('7',scene7),('9a',scene9a),('9b',scene9b),('11',scene11)]:
        fn().convert('RGB').save(f'/tmp/claude-0/s/041009523303/scratchpad/ref_{n}.jpg',quality=88)
    ims=[Image.open(f'/tmp/claude-0/s/041009523303/scratchpad/ref_{n}.jpg').resize((432,768)) for n in ['6','7','9a','9b','11']]
    s=Image.new('RGB',(432*5,768)); [s.paste(x,(i*432,0)) for i,x in enumerate(ims)]; s.save('/tmp/claude-0/s/041009523303/scratchpad/ref_sheet.jpg',quality=88)

# ================= v3: user's second-round references =================
def _grain(im,amt=7,seed=1):
    a=np.array(im.convert('RGB')).astype(np.float32); n=np.random.default_rng(seed).normal(0,amt,a.shape[:2])[...,None]
    return Image.fromarray(np.clip(a+n,0,255).astype(np.uint8)).convert('RGBA')

def scene9a_v3():
    """ref: B&W crowd seen from behind on a grey seamless floor; one figure behind them faces camera, soft yellow halo; italic words spread at halo height"""
    y=np.linspace(0,1,H)[:,None,None]; top=np.array([214,214,212]); mid=np.array([232,232,230]); bot=np.array([196,196,194])
    a=np.where(y<0.5,top*(1-y*2)+mid*(y*2),mid*(1-(y-0.5)*2)+bot*((y-0.5)*2))*np.ones((1,W,1)); im=Image.fromarray(a.astype(np.uint8)).convert('RGBA')
    halo=Image.new('RGBA',(W,H),(0,0,0,0)); ImageDraw.Draw(halo).ellipse([W/2-115,555,W/2+115,785],fill=(246,232,140,235)); im.alpha_composite(halo.filter(ImageFilter.GaussianBlur(14)))
    g=gray(guest_cut('cutout_l8-l9_guest_a.png',520)); g=ImageEnhance.Contrast(g).enhance(1.2)
    im.alpha_composite(g,(int(W/2-g.width*0.47),580))
    c=Image.open(A+'web/cutouts/s9a_crowd_3_cut.png').convert('RGBA'); c=c.crop(c.getbbox()); c=ImageEnhance.Contrast(gray(c)).enhance(1.25)
    ca=np.array(c); fw=int(c.width*0.12); ramp=np.ones(c.width,np.float32); ramp[:fw]=np.linspace(0,1,fw); ramp[-fw:]=np.linspace(1,0,fw); ca[...,3]=(ca[...,3]*ramp[None,:]).astype(np.uint8); c=Image.fromarray(ca)
    def put(img,h,x,yb,dark=1.0,flip=False):
        im_=ImageOps.mirror(img) if flip else img; im_=im_.resize((int(im_.width*h/im_.height),h),Image.LANCZOS)
        if dark!=1.0: al=im_.split()[3]; im_=ImageEnhance.Brightness(im_).enhance(dark); im_.putalpha(al)
        sh=Image.new('RGBA',(W,H),(0,0,0,0)); ImageDraw.Draw(sh).ellipse([x+20,yb-30,x+im_.width-20,yb+30],fill=(0,0,0,110)); im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(22)))
        if dark<0.9: im_=im_.filter(ImageFilter.GaussianBlur(2.5 if dark<0.7 else 1.2))
        im.alpha_composite(im_,(int(x),int(yb-h)))
    put(c,470,-150,1330,0.62,False); put(c,470,520,1330,0.62,True)
    put(c,540,180,1410,0.78,True); put(c,540,-480,1410,0.78,False); put(c,540,820,1410,0.78,False)
    put(c,620,-330,1500,1.0,False); put(c,620,470,1500,1.0,True)
    d=ImageDraw.Draw(im); f=ImageFont.truetype(SERIF_I,72)
    for x,t in [(150,'not'),(420,'everybody'),(790,'presents')]: d.text((x,540),t,font=f,fill=(26,24,22))
    im=_grain(im,7,1); im=vignette(im,0.3)
    return im

def orb(r,blur=0):
    s=2; R=r*s; n=R*2+R
    yy,xx=np.mgrid[0:n,0:n].astype(np.float32); cx=cy=n/2; dx=(xx-cx)/R; dy=(yy-cy)/R; rr=np.sqrt(dx*dx+dy*dy)
    th=np.arctan2(dy,dx); sw=0.5+0.5*np.sin(th*5+rr*14+np.sin(th*3)*2)
    core=np.clip(1-rr,0,1)
    col=np.zeros((n,n,4),np.float32)
    base=np.array([255,214,60]); hi=np.array([255,250,210]); edge=np.array([214,150,20])
    c=base*(1-rr[...,None]*0.6)+edge*(rr[...,None]*0.6)
    c=c*(0.85+0.15*sw[...,None]); c=c*(1-0.10*((sw>0.8)&(rr<0.95))[...,None])
    spec=np.exp(-((dx+0.05)**2+(dy+0.1)**2)/0.02)[...,None]; c=c*(1-spec)+hi*spec
    col[...,:3]=c; col[...,3]=np.clip((1-rr)*40,0,1)*255
    glow=np.clip(1-(rr-1)/0.5,0,1)**2*(rr>=0.98)*150
    g=np.zeros((n,n,4),np.float32); g[...,:3]=[255,210,80]; g[...,3]=glow
    out=Image.fromarray(g.astype(np.uint8)).filter(ImageFilter.GaussianBlur(R*0.12)); out.alpha_composite(Image.fromarray(col.astype(np.uint8)))
    out=out.resize((n//s,n//s),Image.LANCZOS)
    return out.filter(ImageFilter.GaussianBlur(blur)) if blur else out

def scene9b_v3():
    """ref: B&W photo of the person at work, glowing warm-yellow orbs floating (one big and soft in the foreground), green sign with heavy cream type at the top"""
    im=frame(27.5) if False else frame(8.2)
    im=ImageEnhance.Contrast(gray(im)).enhance(1.25); im=ImageEnhance.Brightness(im).enhance(0.95)
    warm=Image.new('RGBA',(W,H),(60,45,25,40)); im.alpha_composite(warm)
    sx0,sy0,sx1,sy1=70,190,1010,470
    sign=Image.new('RGBA',(W,H),(0,0,0,0)); sd=ImageDraw.Draw(sign)
    sd.rectangle([sx0,sy0,sx1,sy1],fill=(14,20,16)); sd.rectangle([sx0+14,sy0+14,sx1-14,sy1-14],fill=(28,92,58)); shadow(sign,im,(0,0),blur=20,op=150)
    d=ImageDraw.Draw(im); f1=ImageFont.truetype(XB,52); f2=ImageFont.truetype(XB,84)
    for (t,f,y,tr) in [("NOT EVERYONE EXHIBITS",f1,232,-1),("ATTENTION DEFICIT.",f2,300,-4)]:
        x=(sx0+sx1)/2-tw(d,t,f,tr)/2; tdraw(d,x+5,y+6,t,f,(10,14,10),tr); tdraw(d,x,y,t,f,(240,232,214),tr)
    for (x,y,r,b) in [(170,880,95,0),(840,1480,170,1),(110,1880,230,9)]:
        o=orb(r,b); im.alpha_composite(o,(int(x-o.width/2),int(y-o.height/2)))
    return _grain(im,5,3)

# ================= v4: the user's exact images as the plates =================
def _plate_exact(n):
    im=Image.open(A+'user_refs/'+n).convert('RGB'); w,h=im.size; k=0.04
    im=im.crop((int(w*k/2),int(h*k/2),int(w*(1-k/2)),int(h*(1-k/2))))  # hide the screenshot's rounded corners
    return ImageOps.fit(im,(W,H),Image.LANCZOS).convert('RGBA')
def scene9a_exact():
    im=_plate_exact('9a_crowd_halo_clean.jpg')
    return caption(im,"not everybody presents with","those symptoms.",y=1540,light=True,size=104,setup_size=50)
def scene9b_exact():
    im=_plate_exact('9b_artist_orbs_clean.jpg')
    return caption(im,"not everyone exhibits","attention deficit.",y=1380,size=112,setup_size=54)

# ================= v5: the user's exact images with the guest standing in for the figure =================
_SP='/tmp/claude-0/s/041009523303/scratchpad/'
def _people_mask(n):
    """u2net human mask of the plate (cached in the scratchpad; rebuilt if missing)"""
    p=_SP+n[:2]+'_mask.npy'
    if os.path.exists(p): return np.load(p)
    import onnxruntime as ort
    s=ort.InferenceSession(_SP+'models/u2net_human_seg.onnx'); iname=s.get_inputs()[0].name
    im=_plate_exact(n).convert('RGB')
    def seg(t):
        a=np.array(t.resize((320,320),Image.LANCZOS)).astype(np.float32)/255; a=(a-[0.485,0.456,0.406])/[0.229,0.224,0.225]
        m=s.run(None,{iname:a.transpose(2,0,1)[None].astype(np.float32)})[0][0,0]; m=(m-m.min())/(m.max()-m.min()+1e-6); return cv2.resize(m,t.size,interpolation=cv2.INTER_CUBIC)
    m=seg(im); w,h=im.size; mt=np.zeros((h,w),np.float32)
    for (x0,y0) in [(0,0),(w//2,0),(0,h//2),(w//2,h//2),(w//4,h//4),(0,h//4),(w//2,h//4)]:
        mt[y0:y0+h//2,x0:x0+w//2]=np.maximum(mt[y0:y0+h//2,x0:x0+w//2],seg(im.crop((x0,y0,x0+w//2,y0+h//2))))
    m=np.clip(np.maximum(m,mt*0.9),0,1); np.save(p,m); return m

def _guest_bw(n,scale,nose_src,nose_dst,contrast=1.3,soft=0.0):
    g=Image.open(A+'stills/'+n).convert('RGBA'); g=g.crop(g.getbbox()); g=g.resize((int(g.width*scale),int(g.height*scale)),Image.LANCZOS)
    g=ImageEnhance.Contrast(gray(g)).enhance(contrast)
    if soft: a=g.split()[3]; g=g.filter(ImageFilter.GaussianBlur(soft)); g.putalpha(a)
    return g,(int(nose_dst[0]-nose_src[0]*scale),int(nose_dst[1]-nose_src[1]*scale))

def _paste_rgba(base_rgb,layer,xy):
    b=Image.fromarray(base_rgb).convert('RGBA'); b.alpha_composite(layer,xy) if xy[0]>=0 and xy[1]>=0 else b.paste(layer,xy,layer); return np.array(b.convert('RGB'))

def scene9a_speaker():
    n='9a_crowd_halo_clean.jpg'; plate=np.array(_plate_exact(n).convert('RGB')); m=_people_mask(n)
    bx0,by0,bx1,by1=460,630,700,900; YC=826          # the man's box; crowd heads begin at YC
    man=np.zeros(m.shape,np.uint8); man[by0:YC,bx0:bx1]=(m[by0:YC,bx0:bx1]>0.35)*255
    man=cv2.dilate(man,np.ones((9,9),np.uint8),iterations=2)
    clean=cv2.inpaint(plate,man,7,cv2.INPAINT_TELEA)
    halo=Image.new('RGBA',(W,H),(0,0,0,0)); ImageDraw.Draw(halo).ellipse([580-108,715-118,580+108,715+98],fill=(240,226,150,200))
    ci=Image.fromarray(clean).convert('RGBA'); ci.alpha_composite(halo.filter(ImageFilter.GaussianBlur(12))); clean=np.array(ci.convert('RGB'))
    g,xy=_guest_bw('cutout_l3_guest_a.png',36/230,(392,399),(580,712),1.35,0.6)
    out=_paste_rgba(clean,g,xy)
    crowd=np.zeros(m.shape,np.float32); crowd[YC:,:]=m[YC:,:]; crowd[:YC,:]=m[:YC,:]; crowd[by0:YC,bx0:bx1]=0
    crowd=cv2.GaussianBlur(np.clip((crowd-0.3)/0.4,0,1),(0,0),1.2)[...,None]
    out=(plate*crowd+out*(1-crowd)).astype(np.uint8)
    im=Image.fromarray(out).convert('RGBA')
    return caption(im,"not everybody presents with","those symptoms.",y=1540,light=True,size=104,setup_size=50)

def scene9b_speaker():
    n='9b_artist_orbs_clean.jpg'; plate=np.array(_plate_exact(n).convert('RGB')); m=_people_mask(n)
    hsv=cv2.cvtColor(plate,cv2.COLOR_RGB2HSV)
    orb=((hsv[...,0]>12)&(hsv[...,0]<40)&(hsv[...,1]>70)&(hsv[...,2]>110)).astype(np.uint8)*255
    orb=cv2.morphologyEx(orb,cv2.MORPH_CLOSE,np.ones((25,25),np.uint8)); orb=cv2.dilate(orb,np.ones((9,9),np.uint8))
    art=((m>0.35)&(orb==0)).astype(np.uint8)*255; art=cv2.dilate(art,np.ones((11,11),np.uint8),iterations=2)
    clean=cv2.inpaint(plate,art,5,cv2.INPAINT_TELEA)
    g,xy=_guest_bw('cutout_l3_guest_a.png',225/230*1.05,(392,399),(604,872),1.3,0.4)
    out=_paste_rgba(clean,g,xy)
    DESK=1395   # front edge of the desk: the sketchbooks sit in front of her
    front=np.zeros(m.shape,np.float32); front[DESK:,:]=(m[DESK:,:]<0.3); front=cv2.GaussianBlur(front,(0,0),2)
    ga=np.zeros(m.shape,np.float32); gl=np.array(g.split()[3]).astype(np.float32)/255
    x,y=xy; gh,gw=gl.shape; ys,xs=max(0,y),max(0,x); ye,xe=min(H,y+gh),min(W,x+gw); ga[ys:ye,xs:xe]=gl[ys-y:ye-y,xs-x:xe-x]
    front=front*ga
    o=cv2.GaussianBlur(orb,(0,0),6).astype(np.float32)/255
    keep=np.clip(np.maximum(front,o),0,1)[...,None]
    out=(plate*keep+out*(1-keep)).astype(np.uint8)
    im=Image.fromarray(out).convert('RGBA')
    return caption(im,"not everyone exhibits","attention deficit.",y=1380,size=112,setup_size=54)

# ================= v6: Figma AI plates (speaker standing in the crowd / speaker writing) =================
def _gen(n): return ImageOps.fit(Image.open(A+'generated/'+n).convert('RGB'),(W,H),Image.LANCZOS).convert('RGBA')
def scene9a_gen():
    return caption(_gen('9a_speaker_crowd_halo.png'),"not everybody presents with","those symptoms.",y=300,light=True,size=104,setup_size=50)
def scene9b_gen():
    return caption(_gen('9b_speaker_writing_orbs.png'),"not everyone exhibits","attention deficit.",y=1440,size=104,setup_size=52)
def scene5_gen():
    return caption(_gen('5_hourglass_sky.png'),"ADHD, for","a long time",y=470,size=128,setup_size=58)


def scene11_layers():
    """Frame 11 split into animation layers (same drawing as scene11): bg, chart (line+dots+axis+labels),
    marker (HYPERFOCUS rule+tag), chip ('usual'), end (pulsing end dot) and the end-dot centre."""
    bg=Image.new('RGBA',(W,H),(236,228,218,255)); bg=textured(bg,0.3)
    sh=Image.new('RGBA',(W,H),(0,0,0,0)); sd=ImageDraw.Draw(sh)
    for k in range(3): sd.polygon([(500+k*260,0),(700+k*260,0),(250+k*260,1500),(50+k*260,1500)],fill=(255,250,240,70))
    bg.alpha_composite(sh.filter(ImageFilter.GaussianBlur(40)))
    title=Image.new('RGBA',(W,H),(0,0,0,0)); tdraw(ImageDraw.Draw(title),80,560,"ATTENTION",ImageFont.truetype(BOLD,34),INK,4)
    x0,x1,yb=60,1020,1380
    xs=np.linspace(x0,x1-60,220); rng=np.random.default_rng(5)
    base=1170+rng.normal(0,1,xs.size).cumsum()*2.2; base-=np.linspace(0,base[-1]-base[0],xs.size)
    bump=np.exp(-((xs-610)/95)**8)*-300
    ys=np.convolve(base,np.ones(5)/5,'same')+bump; ys[:3]=ys[3]; ys[-3:]=ys[-4]
    chart=Image.new('RGBA',(W,H),(0,0,0,0)); dd=ImageDraw.Draw(chart)
    for x in range(x0,x1-60,12):
        ytop=np.interp(x,xs,ys)
        for y in range(int(ytop)+12,yb,12): dd.ellipse([x-2,y-2,x+2,y+2],fill=(120,110,100,int(120*(1-(y-ytop)/(yb-ytop+1))+30)))
    def gl(dr,s):
        dr.line([(x*s,y*s) for x,y in zip(xs,ys)],fill=INK+(255,),width=6*s,joint='curve')
        dr.line([(x0*s,yb*s),(x1*s,yb*s)],fill=(150,140,130,255),width=3*s)
    chart.alpha_composite(_aa(gl)); d=ImageDraw.Draw(chart); fl=ImageFont.truetype(BOLD,30); labels=[]
    for x,t in [(150,'email'),(380,'chores'),(610,'drawing'),(840,'meetings')]:
        d.line([(x,yb),(x,yb+18)],fill=INK,width=3)
        lb=Image.new('RGBA',(W,H),(0,0,0,0)); ImageDraw.Draw(lb).text((x-d.textlength(t.upper(),font=fl)/2,yb+30),t.upper(),font=fl,fill=INK); labels.append(lb)
    ex,ey=float(xs[-1]),float(ys[-1])
    def gm(dr,s): dr.line([(505*s,800*s),(505*s,(yb+20)*s)],fill=(232,96,40,255),width=6*s)
    marker=_aa(gm); d=ImageDraw.Draw(marker); f=ImageFont.truetype(BOLD,40)
    t='HYPERFOCUS'; tw_=d.textlength(t,font=f); d.rectangle([505-tw_/2-22,730,505+tw_/2+22,800],fill=(232,96,40)); d.text((505-tw_/2,741),t,font=f,fill='white')
    chip=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(chip)
    t='usual'; tw2=d.textlength(t,font=f); d.rectangle([890-tw2/2-20,1010,890+tw2/2+20,1074],fill=INK); d.text((890-tw2/2,1018),t,font=f,fill='white')
    def ge(dr,s):
        dr.ellipse([(ex-28)*s,(ey-28)*s,(ex+28)*s,(ey+28)*s],outline=(232,96,40,140),width=3*s); dr.ellipse([(ex-16)*s,(ey-16)*s,(ex+16)*s,(ey+16)*s],fill=(232,96,40,255))
    end=_aa(ge)
    return dict(bg=bg,title=title,labels=labels,chart=chart,marker=marker,chip=chip,end=end,endxy=(ex,ey),chipxy=(890,1042))
