"""Final render of the ADHD x sensitivity short (1080x1920, 30 fps), storyboard v3.
Motion follows the premium-short-form-editor skill (references/animation_library.md, timing.ts, Caption.tsx,
SettleShot.tsx) number for number:
  CAMERA      every shot settles out with an ease-out quad over 45 f: A-roll 1.04 (HEAD) / 1.06 (HERO),
              DATA / UI / PROP 1.10, LIST / BROLL 1.06, TYPE-CARD 1.04. Push-in only on beat 10 (intensity).
              Zoom punch +3 % in 2 f relaxing over 8 f, one per shot on the stressed word.
              Hand-held shake 3-6 px on BROLL and the TYPE-CARD only, never on the A-roll.
  CUTS        defocus-out 4 f (0->16 px, ease-in) -> hard cut on the word onset -> defocus-in 7 f (24->0 px, ease-out).
              The cut out of the hook (1 -> 2a) is a 4 f invert flicker (inv, normal, inv, inv) instead.
  CAPTIONS    setup words step on at their spoken onset: ghost 30 % grey -> solid in 3 f, built in place.
              Hero starts 4 f early: blur 20->0 px, scale 105->100 %, opacity 0->1 over 6 f, cubic-bezier(.16,1,.3,1).
              Phrase clears with blur 0->10 px + fade over its last 4 f; phrases never stack.
              Captions sit above the shot (they are not blurred or scaled by the camera).
  DIAGRAMS    Venn circles draw on 12 f ease-in-out cubic, one per clause; the lens fill fades in 10 f.
              Chart line draws on 36 f ease-in-out cubic; the marker drops 20 px over 8 f on "hyperfocus";
              the chip pops 0->110->100 % over 6 f; the end dot pulses.
  OBJECTS     chips / pieces / UI card pop 0->110->100 % over 6 f on their spoken word; idle bob +-6 px / 2 s.
              List hero = highlight wipe (box scaleX 0->1 from the left over 6 f, word revealed L->R 2 f later).
              Type card = stamp (scale 1.15->1, blur 10->0 over 4 f, hard offset shadow) word by word.
"""
import sys, os, json, math, subprocess, time
R='/home/user/Sadaf/clips/adhd_sensitivity_question/'
sys.path.insert(0, R+'storyboard')
from sb_lib import *                     # W,H,fonts,textures,vignette...
import ref_scenes as RS
import cv2, numpy as np

ns={'__file__':R+'storyboard/make_storyboard.py'}; exec(open(R+'storyboard/make_storyboard.py').read().split('\nB=[]')[0], ns)
P, venn = ns['P'], ns['venn']

FPS=30; F=1/FPS; OUT=R+'render/'; os.makedirs(OUT,exist_ok=True)
SRC=R+'adhd_raw_cut_nose_centred_40s_clean_audio.mp4'
cap=cv2.VideoCapture(SRC); N=int(cap.get(cv2.CAP_PROP_FRAME_COUNT)); TEND=N/FPS
PREVIEW=[float(x) for x in os.environ.get('PREVIEW','').split(',') if x]

# ---------------- words (whisper small.en, two misheard words fixed by hand)
WD=json.load(open(OUT+'words.json')); words=[]
for w in WD:
    t=w['w']
    if t=='Tom.': t='dumb.'
    if t=='domain': words+= [dict(w='dumb',s=w['s'],e=w['s']+0.22), dict(w='name,',s=w['s']+0.24,e=w['e'])]; continue
    words.append(dict(w=t,s=w['s'],e=w['e']))
norm=lambda s: ''.join(c for c in s.lower() if c.isalnum() or c=="'")
def find(tok,after,before=99):
    for w in words:
        if w['s']>=after-0.05 and w['s']<before and norm(w['w'])==norm(tok): return w['s']
    return None

# ---------------- house easing (timing.ts)
def clamp(x): return max(0.0,min(1.0,x))
def _bez(p1x,p1y,p2x,p2y,n=2048):
    u=np.linspace(0,1,n); bx=3*(1-u)**2*u*p1x+3*(1-u)*u**2*p2x+u**3; by=3*(1-u)**2*u*p1y+3*(1-u)*u**2*p2y+u**3
    return lambda x: float(np.interp(clamp(x),bx,by))
E_OUT=_bez(.16,1,.3,1)                                  # entrances: cubic-bezier(.16,1,.3,1)
def eoq(x): x=clamp(x); return 1-(1-x)**2               # settles: ease-out quad
def eiq(x): x=clamp(x); return x*x                      # blur-out: ease-in quad
def eio(x): x=clamp(x); return 4*x**3 if x<.5 else 1-(-2*x+2)**3/2   # draw-ons: ease-in-out cubic
def prog(t,start,frames,ease=E_OUT): return ease((t-start)/(frames*F))
def pop(t,start):
    """chip pop 0 -> 110 -> 100 % over 6 f (scale), opacity with it"""
    f=(t-start)/F
    if f<0: return 0.0,0.0
    if f<4: s=1.10*E_OUT(f/4)
    elif f<6: s=1.10-0.10*eoq((f-4)/2)
    else: s=1.0
    return s,clamp(f/3)

def blur(a,sig):
    if sig<0.3: return a
    if sig<3: return cv2.GaussianBlur(a,(0,0),sig)
    k=4; h,w=a.shape[:2]; sm=cv2.resize(a,(w//k,h//k),interpolation=cv2.INTER_AREA)
    sm=cv2.GaussianBlur(sm,(0,0),sig/k); return cv2.resize(sm,(w,h),interpolation=cv2.INTER_LINEAR)
def blur_rgba(l,sig):
    if sig<0.3: return l
    a=np.array(l).astype(np.float32); al=a[...,3:4]/255; pm=np.concatenate([a[...,:3]*al,a[...,3:4]],-1)
    pm=cv2.GaussianBlur(pm,(0,0),sig); al2=np.maximum(pm[...,3:4],1e-3)/255
    out=np.concatenate([np.clip(pm[...,:3]/al2,0,255),pm[...,3:4]],-1); return Image.fromarray(out.astype(np.uint8),'RGBA')
def fade(l,a):
    if a>=0.999: return l
    l=l.copy(); al=np.array(l.split()[3]).astype(np.float32)*a; l.putalpha(Image.fromarray(al.astype(np.uint8))); return l
def scaled(l,s):
    return l.resize((max(1,int(round(l.width*s))),max(1,int(round(l.height*s)))),Image.LANCZOS)
def paste_c(im,l,cx,cy,s=1.0,a=1.0,bl=0.0):
    """composite layer l centred at (cx,cy) with scale s, opacity a, blur bl"""
    if a<=0.003 or s<=0.01: return
    if bl>0.3:
        pad=int(bl*2.5)+2; big=Image.new('RGBA',(l.width+2*pad,l.height+2*pad),(0,0,0,0)); big.alpha_composite(l,(pad,pad)); l=blur_rgba(big,bl)
    if abs(s-1)>1e-3: l=scaled(l,s)
    x,y=int(round(cx-l.width/2)),int(round(cy-l.height/2))
    if x>=W or y>=H or x+l.width<=0 or y+l.height<=0: return   # fully off-screen
    if x<0 or y<0:                                    # alpha_composite refuses negative offsets
        l=l.crop((max(0,-x),max(0,-y),l.width,l.height)); x,y=max(0,x),max(0,y)
    im.alpha_composite(fade(l,a),(x,y))
def crop_layer(im,pad=0):
    bb=im.getbbox()
    if not bb: return None
    x0,y0,x1,y1=bb; x0=max(0,x0-pad); y0=max(0,y0-pad); x1=min(W,x1+pad); y1=min(H,y1+pad)
    return (im.crop((x0,y0,x1,y1)),(x0,y0))

# ---------------- caption lockup (Caption.tsx)
GHOST=(154,154,154)
class Cap:
    def __init__(s,setup,hero,y=1150,light=False,size=128,setup_size=58,times=None,hero_t=None):
        d=ImageDraw.Draw(Image.new('L',(1,1))); sf=ImageFont.truetype(LIGHT,setup_size); hs=size; hf=ImageFont.truetype(XB,hs)
        while hero and tw(d,hero,hf,-0.04*hs)>W-140: hs-=4; hf=ImageFont.truetype(XB,hs)
        ht=-0.04*hs; hw=tw(d,hero,hf,ht) if hero else 0; x0=(W-hw)/2
        ink=(INK+(255,)) if light else (255,255,255,255)
        s.words=[]; xs=x0+4; toks=setup.split(' ') if setup else []
        for tok in toks:
            L=Image.new('RGBA',(W,H),(0,0,0,0)); G=Image.new('RGBA',(W,H),(0,0,0,0))
            if not light:
                sh=Image.new('RGBA',(W,H),(0,0,0,0)); tdraw(ImageDraw.Draw(sh),xs,y,tok,sf,(0,0,0,150),-0.6); L.alpha_composite(sh.filter(ImageFilter.GaussianBlur(12)))
            tdraw(ImageDraw.Draw(L),xs,y,tok,sf,ink,-0.6); tdraw(ImageDraw.Draw(G),xs,y,tok,sf,GHOST+(255,),-0.6)
            bb=L.getbbox(); s.words.append((L.crop(bb),G.crop(bb),(bb[0],bb[1])))
            xs+=sum(d.textlength(c,font=sf)-0.6 for c in tok+' ')
        s.hero=None
        if hero:
            m=Image.new('L',(W,H),0); tdraw(ImageDraw.Draw(m),x0,y+setup_size+4,hero,hf,255,ht)
            t=np.clip((np.arange(W)-x0)/max(hw,1),0,1)[None,:,None]**1.2
            c0,c1=(np.array(INK),np.array(DEEP)) if light else (np.array([255,255,255]),np.array(PALE))
            g=np.broadcast_to((1-t)*c0+t*c1,(H,W,3)).astype(np.uint8)
            L=Image.new('RGBA',(W,H),(0,0,0,0))
            if not light:
                sh=Image.new('RGBA',(W,H),(0,0,0,0)); ImageDraw.Draw(sh).bitmap((0,0),m,fill=(0,0,0,150)); L.alpha_composite(sh.filter(ImageFilter.GaussianBlur(12)))
            fl=Image.fromarray(g).convert('RGBA'); fl.putalpha(m); L.alpha_composite(fl)
            s.hero=crop_layer(L,4)
        s.times=times or [0]*len(toks); s.hero_t=hero_t
    def layer(s,t):
        im=Image.new('RGBA',(W,H),(0,0,0,0)); s.draw(im,t); return im
    def draw(s,im,t):
        for (L,G,(x,y)),wt in zip(s.words,s.times):
            if wt is None or t<wt-1e-6: continue
            p=prog(t,wt,3); a=0.3+0.7*p                         # ghost 30 % grey -> solid in 3 f
            im.alpha_composite(fade(G if p<0.5 else L,a),(x,y))
        if s.hero and s.hero_t is not None:
            st=s.hero_t-4*F                                     # 4 f early, 6 f, blur 20->0, scale 105->100
            if t<st: return
            p=prog(t,st,6); lay,(x,y)=s.hero
            paste_c(im,lay,x+lay.width/2,y+lay.height/2,1.05-0.05*p,p,20*(1-p))
    def draw_out(s,im,t,t_end):
        """whole phrase: blur 0->10 px + fade over the last 4 f before t_end"""
        q=prog(t,t_end-4*F,4)
        if q<=0: s.draw(im,t); return
        L=s.layer(t); bb=L.getbbox()
        if not bb: return
        L=L.crop(bb); paste_c(im,L,(bb[0]+bb[2])/2,(bb[1]+bb[3])/2,1.0,1-q,10*q)

def make_cap(setup,hero,t0,t1,**kw):
    toks=setup.split(' ') if setup else []; times=[]; cur=t0
    for tok in toks:
        ft=find(tok,cur,t1); ft=ft if ft is not None else cur; times.append(ft); cur=ft+0.01
    last=times[-1] if times else t0; ht=None
    for tok in hero.replace('…','').split(' '):
        ft=find(tok,last,t1+0.4)
        if ft is not None: ht=ft if ht is None else min(ht,ft)
    if ht is None: ht=last+0.25
    times=[max(t0,min(x,ht)) for x in times]
    return Cap(setup,hero,times=times,hero_t=max(ht,t0+4*F),**kw)

# ---------------- beats (storyboard v3; 13/14 boundary at 39.55 s so "dumb" lands inside 13)
SB=json.load(open(R+'storyboard/storyboard.json'))['beats']
for b in SB:
    if b['n']=='13': b['t1']=39.55
    if b['n']=='14': b['t0']=39.55; b['t1']=TEND
beat_at=lambda t: next((b for b in SB if b['t0']<=t<b['t1']), SB[-1])

# ---------------- captions: the user's text-animation reference (captions_ref.py)
sys.path.insert(0,R+'render'); import captions_ref as CR
def wtimes(spec,after):
    """spoken onset for every word of a lockup spec, matched in order from `after`"""
    toks=[]
    for ln in spec.split(' / '):
        for tok in ln.split(' + '):
            st,tx=tok.split(':',1)
            toks+= tx.replace('|',' ').split(' ')
    out=[]; cur=after
    for tk in toks:
        ft=find(tk,cur,cur+2.5)
        out.append(ft if ft is not None else (out[-1] if out else after)); cur=(ft+0.01) if ft is not None else cur
    return out
LIGHT_BEATS={'2a','2b','9a','11','13'}
EV=[]   # (start, object)
def LK(t,spec,y=1040,after=None):
    lt=beat_at(t)['n'] in LIGHT_BEATS
    tm=[max(t,x) for x in wtimes(spec,after if after is not None else t)]
    EV.append((t,CR.Lockup(spec,tm,y,light=lt),'lock'))
def RN(t,text,y=1160):
    EV.append((t,CR.Running(text,light=beat_at(t)['n'] in LIGHT_BEATS,y=y),'run'))
def OFF(t): EV.append((t,None,'off'))
LK(0.0,"s:But I've + c:never / s:heard of + b:the tie.")
LK(2.30,"c:between + s:sensitivity / s:and + b:ADHD.",y=1370,after=2.0)
RN(3.90,"I feel like"); LK(4.38,"s:this is + c:not being / b:talked about.")
RN(6.56,"I know."); RN(6.98,"So I think"); LK(7.66,"s:the most + c:logical / b:place to start")
RN(9.24,"is if"); RN(9.60,"you're thinking about",y=1500); LK(10.30,"c:the link + s:between / b:ADHD + s2:and|sensitivity,",y=1370)
RN(12.90,"is that",y=600); LK(13.42,"b:ADHD + s2:for|a / c:long time",y=330)
RN(14.98,"has just",y=600); RN(15.66,"not been",y=1600); RN(16.30,"classified",y=1600); RN(16.86,"in the correct way.",y=1600)
OFF(18.40)
LK(21.40,"s:name is / b:dumb."); LK(22.10,"s:I + c:hate + s:it.")
RN(22.74,"I mean, like",y=420); LK(23.54,"c:not everybody + s:presents with / b:those symptoms.",y=200)
RN(26.16,"Like",y=1440); LK(26.22,"s:not everyone + c:exhibits / b:attention deficit.",y=1320,after=26.2)
LK(28.20,"s:Sometimes people have / c:attention / b:excess.",y=1000)
LK(30.88,"s:and + b:hyperfocus / c:in certain areas.",y=1480)
OFF(32.62); RN(33.74,"Sometimes"); RN(33.88,"Sometimes people"); RN(34.30,"don't present"); LK(34.96,"s:as + c:classically / b:hyperactive.")
RN(36.94,"It's",y=380); RN(37.30,"It's just",y=380); RN(37.50,"It's just a",y=380)
LK(39.62,"s:and I / b:hate it.")
EV.sort(key=lambda e:e[0])
def caption_at(t):
    cur=None
    for st,obj,k in EV:
        if st<=t+(2/30 if k=='lock' else 0)+1e-6: cur=(st,obj,k)
    return cur
LOCK_ENDS=[EV[i+1][0] for i in range(len(EV)-1) if EV[i][2]=='lock']   # hard-cut ends (riser cues in the mix)
json.dump(LOCK_ENDS,open(OUT+'lock_ends.json','w'))
print('captions built')

# ---------------- camera plan per beat
SETTLE={'HEAD':1.04,'HEAD-HERO':1.06,'DATA':1.10,'UI':1.10,'PROP':1.10,'LIST':1.06,'BROLL':1.06,'TYPE-CARD':1.04}
def kind(b): return 'HEAD-HERO' if b['kind'].startswith('HEAD + ') else b['kind'].split(' ')[0]
CENTRE={'9a':(0.5,0.35),'5':(0.6,0.62)}
SHAKE=set()                  # shake removed at the user's request
PUNCH={'1':find('tie',0),'3':find('talked',3.9),'8':find('dumb.',20.6),'12':find('hyperactive.',32.6),'14':find('hate',39.6),
       '2b':find('link',9.6),'5':find('long',12.9),'6':find('way.',17.0),'9a':find('those',22.5),'9b':find('attention',25.9),
       '11':30.6+34*F,'13':39.16-2*F}
FLICKER_IN={'2a'}             # cut out of the hook
def settle(lt,frm): return 1+(frm-1)*(1-eoq(lt/(45*F)))
def punch(t,pt):
    if pt is None: return 1.0
    f=(t-pt)/F
    if 0<=f<2: return 1+0.015*(f+1)
    if 2<=f<10: return 1+0.03*(1-(f-2)/8)
    return 1.0
_ph=np.random.default_rng(7).uniform(0,2*np.pi,6)
def shake(t):
    """hand-held jitter, about 3-6 px frame to frame"""
    x=2.6*math.sin(t*23.0+_ph[0])+1.6*math.sin(t*37.0+_ph[1])+0.8*math.sin(t*61.0+_ph[2])
    y=2.2*math.sin(t*19.0+_ph[3])+1.5*math.sin(t*43.0+_ph[4])+0.8*math.sin(t*71.0+_ph[5])
    return x,y
def camera(a,s,cx=0.5,cy=0.5,dx=0.0,dy=0.0):
    """scale about (cx,cy) of the frame, then translate"""
    if abs(s-1)<1e-4 and abs(dx)<0.01 and abs(dy)<0.01: return a
    px,py=cx*W,cy*H
    M=np.float32([[s,0,px-s*px+dx],[0,s,py-s*py+dy]])
    return cv2.warpAffine(a,M,(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)

# ---------------- precomputed scene layers
def vig_mask(amt):
    yy,xx=np.mgrid[0:H,0:W]; r=np.sqrt(((xx-W/2)/(W/2))**2+((yy-H*0.45)/(H*0.6))**2)
    return np.clip(1-amt*np.clip(r-0.55,0,1),0,1)[...,None].astype(np.float32)
VIG55=vig_mask(0.55); VIG90=vig_mask(0.9)
def rgba(a): return Image.fromarray(a).convert('RGBA')

paper=P()
def venn_state(k):
    im=paper.copy()
    if k>0: venn(im,k)
    return np.array(im.convert('RGB'))
V=[venn_state(k) for k in range(5)]
CX,CY,RR,OFF=W/2,860,300,190
yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
def ang_from_top(cx,cy): a=np.degrees(np.arctan2(xx-cx,-(yy-cy))); return (a+360)%360
ANG1=ang_from_top(CX-OFF,CY); ANG2=ang_from_top(CX+OFF,CY)
print('venn ready')

def dialog_layers():
    w,h=860,380; dlg=Image.new('RGBA',(w,h),(222,222,218,255)); d=ImageDraw.Draw(dlg)
    d.rectangle([0,0,w-1,h-1],outline=(250,250,250),width=4); d.line([(w-2,0),(w-2,h)],fill=(90,90,90),width=4); d.line([(0,h-2),(w,h-2)],fill=(90,90,90),width=4)
    d.rectangle([6,6,w-7,62],fill=(18,28,128)); d.text((22,8),"classification.exe",font=ImageFont.truetype(VT,50),fill=(240,240,240))
    bx=w-58; d.rectangle([bx,14,bx+40,54],fill=(222,222,218),outline=(60,60,60),width=2); d.text((bx+9,8),"x",font=ImageFont.truetype(VT,48),fill=INK)
    f=ImageFont.truetype(ttf('archivo-black-latin-400-normal'),66)
    for i,t in enumerate(["NOT CLASSIFIED","CORRECTLY"]): d.text(((w-d.textlength(t,font=f))/2,100+i*82),t,font=f,fill=(24,24,30))
    bw,bh=260,70; bx0=(w-bw)/2; by0=h-bh-34; ft=ImageFont.truetype(LIGHT,40)
    def btn(pressed):
        L=dlg.copy(); dd=ImageDraw.Draw(L)
        dd.rectangle([bx0,by0,bx0+bw,by0+bh],fill=(150,150,150) if pressed else (222,222,218),outline=INK,width=4); dd.rectangle([bx0+6,by0+6,bx0+bw-6,by0+bh-6],outline=(120,120,120),width=2)
        dd.text((bx0+(bw-dd.textlength('Done',font=ft))/2+(3 if pressed else 0),by0+12+(3 if pressed else 0)),"Done",font=ft,fill=INK)
        pad=40; out=Image.new('RGBA',(w+2*pad,h+2*pad),(0,0,0,0)); sh=Image.new('RGBA',out.size,(0,0,0,0))
        s_=Image.new('RGBA',(w,h),(0,0,0,170)); sh.alpha_composite(s_,(pad,pad+14)); out.alpha_composite(sh.filter(ImageFilter.GaussianBlur(24))); out.alpha_composite(L,(pad,pad)); return out
    return btn(False),btn(True)
DLG,DLG_P=dialog_layers()

# --- frame 7: puzzle pieces as separate layers + highlight-wipe boxes
BG7=Image.new('RGBA',(W,H),(248,236,228,255)); BG7=textured(BG7,0.25)
glow=Image.new('RGBA',(W,H),(0,0,0,0)); ImageDraw.Draw(glow).ellipse([140,500,940,1500],fill=(255,248,242,160)); BG7.alpha_composite(glow.filter(ImageFilter.GaussianBlur(120)))
PIECES=[]
for i in range(4):
    L=Image.new('RGBA',(W,H),(0,0,0,0)); RS.puzzle(L,W/2,1170,250,4,"ADHD",only=i); bb=L.getbbox()
    PIECES.append((L.crop(bb),((bb[0]+bb[2])/2,(bb[1]+bb[3])/2)))
def box_parts(setup,hero):
    d=ImageDraw.Draw(Image.new('L',(1,1)))
    sf=ImageFont.truetype(LIGHT,58); hs=170; hf=ImageFont.truetype(XB,hs)
    while tw(d,hero,hf,-0.04*hs)>W-220: hs-=6; hf=ImageFont.truetype(XB,hs)
    tr=-0.04*hs; hw=tw(d,hero,hf,tr); bx0=(W-hw)/2-34; by0=560+(170-hs)*0.6; bx1=bx0+hw+68; by1=by0+hs*1.26
    S=Image.new('RGBA',(W,H),(0,0,0,0)); tdraw(ImageDraw.Draw(S),bx0+18,by0-78,setup,sf,(150,70,30,255),-0.6)
    G=Image.new('RGBA',(W,H),(0,0,0,0)); tdraw(ImageDraw.Draw(G),bx0+18,by0-78,setup,sf,GHOST+(255,),-0.6)
    Bx=Image.new('RGBA',(W,H),(0,0,0,0)); ImageDraw.Draw(Bx).rectangle([bx0,by0,bx1,by1],fill=(196,118,66,255))
    m=Image.new('L',(W,H),0); tdraw(ImageDraw.Draw(m),bx0+34,by0+6,hero,hf,255,tr)
    t=np.clip((np.arange(W)-bx0)/max(hw,1),0,1)[None,:,None]
    g=np.broadcast_to((1-t)*np.array([250,226,206])+t*np.array([255,250,244]),(H,W,3)).astype(np.uint8)
    T_=Image.fromarray(g).convert('RGBA'); T_.putalpha(m)
    return dict(setup=S,ghost=G,box=np.array(Bx),text=np.array(T_),x0=bx0,x1=bx1)
W7=[("ADHD",find('ADHD,',18.3) or 18.58,"the name"),("Attention",find('Attention',18.4),"A is for"),("Deficit",find('Deficit',18.4),"D is for"),
    ("Hyperactivity",find('Hyperactivity',18.4),"H is for"),("Disorder",find('Disorder,',18.4) or 20.4,"D is for")]
BOX=[box_parts(s,h) for h,_,s in W7]
print('puzzle ready')

# --- frame 11 layers
L11=RS.scene11_layers()
B11=np.array(L11['bg'].convert('RGB')); CHART=np.array(L11['chart'])
TITLE11=crop_layer(L11['title'],2); LABELS11=[crop_layer(l,2) for l in L11['labels']]
MARK=crop_layer(L11['marker'],2); CHIP=crop_layer(L11['chip'],2); ENDD=crop_layer(L11['end'],2)

# --- frame 13 stamp words
STAMP=[]; y=470
for w_,sz in [("misleading.",150),("confusing.",150),("dumb.",230)]:
    d=ImageDraw.Draw(Image.new('L',(1,1))); f=ImageFont.truetype(XB,sz); tr=-0.04*sz; x0=(W-tw(d,w_,f,tr))/2
    m=Image.new('L',(W,H),0); tdraw(ImageDraw.Draw(m),x0,y,w_,f,255,tr)
    t=np.clip((np.arange(W)-x0)/tw(d,w_,f,tr),0,1)[None,:,None]**1.2; g=np.broadcast_to((1-t)*np.array(INK)+t*np.array(DEEP),(H,W,3)).astype(np.uint8)
    L=Image.new('RGBA',(W,H),(0,0,0,0)); sh=Image.new('RGBA',(W,H),(0,0,0,0)); ImageDraw.Draw(sh).bitmap((0,0),m,fill=PALE+(150,))
    L.alpha_composite(sh,(6,9))                                          # hard offset shadow in the accent family
    fl=Image.fromarray(g).convert('RGBA'); fl.putalpha(m); L.alpha_composite(fl)
    STAMP.append(crop_layer(L,4)); y+=sz+70
ST_T=[find('misleading,',37.0),find('confusing',37.0),39.16]
PAPER=np.array(paper.convert('RGB'))

PLATE={n:np.array(ImageOps.fit(Image.open(A+'generated/'+f).convert('RGB'),(W,H),Image.LANCZOS)) for n,f in [('5','5_hourglass_sky.png'),('9a','9a_speaker_crowd_halo.png'),('9b','9b_speaker_writing_orbs.png')]}
LY=A+'generated/layers/'
def rgba_im(n): return Image.open(LY+n).convert('RGBA')
L5=dict(sky=np.array(Image.open(LY+'5_sky.png').convert('RGB')),hg=rgba_im('5_hourglass.png'),cf=rgba_im('5_cloud_fg.png'))
L9A=dict(bg=np.array(Image.open(LY+'9a_bg_nohalo.png').convert('RGB')).astype(np.float32),halo=np.load(LY+'9a_halo_add.npy').astype(np.float32),
         spk=rgba_im('9a_speaker.png'),crowd=rgba_im('9a_crowd_fg.png'))
_meta=json.load(open(LY+'9b_meta.json'))
ORBS=[]
for k_ in range(len(_meta['orbs'])):
    o=np.load(LY+f'9b_orb{k_}.npy').astype(np.float32); ys,xs=np.where(o.max(2)>0.5)
    y0,y1,x0,x1=ys.min(),ys.max()+1,xs.min(),xs.max()+1; ORBS.append((o[y0:y1,x0:x1],x0,y0))
CLEAN9B=np.array(Image.open(LY+'9b_clean.png').convert('RGB')).astype(np.float32)
LAMP_BOX=(360,0,750,215); LAMP_PIV=(555,-260)
_lm=np.zeros((H,W),np.float32); _lm[LAMP_BOX[1]:LAMP_BOX[3],LAMP_BOX[0]:LAMP_BOX[2]]=1; LAMP_M=cv2.GaussianBlur(_lm,(0,0),14)[...,None]
print('plates ready')

# ---------------- shot builders (unscaled; the camera is applied afterwards)
def shot(b,src,t):
    n=b['n']; lt=t-b['t0']
    if b['kind'].startswith('HEAD'):
        return (src.astype(np.float32)*VIG55).astype(np.uint8)
    if n=='2a':                                   # circle A on "sensitivity", circle B on "ADHD", lens fill after
        tA=b['t0']; tB=(find('ADHD.',2.5) or 3.32)-4*F; tL=tB+12*F
        out=V[0].copy(); p1=eio((t-tA)/(12*F))
        if p1>0: out=np.where((ANG1<=p1*360)[...,None],V[1],out)
        p2=eio((t-tB)/(12*F))
        if p2>0: out=np.where((ANG2<=p2*360)[...,None],V[2],out)
        f3=int(round((t-tL)/F))                   # the orange lens flicks twice, then stays (board note)
        if f3>=0 and (f3>=12 or [1,1,1,0,0,0,1,1,1,0,0,0][f3]): out=V[3]
        return out
    if n=='2b':                                   # callback: both circles up, lens fills on "link", guest in the lens on "ADHD"
        tl=find('link',9.6) or 10.48; ta=find('ADHD',10.6) or 11.12
        out=V[2].astype(np.float32)
        p3=prog(t,tl,10); out=out*(1-p3)+V[3]*p3
        p4=prog(t,ta,10); out=out*(1-p4)+V[4]*p4
        return out.astype(np.uint8)
    if n=='6':                                    # UI card pops on "classified", button press on "way"
        k=prog(lt,0,8); a=src.astype(np.float32)
        dark=a*0.55; dark=dark*0.82+np.array([120,70,25],np.float32)*0.18
        dark=cv2.GaussianBlur(dark,(0,0),1.5)*VIG90
        out=rgba((a*(1-k)+dark*k).astype(np.uint8))
        tc=find('classified',15.5) or 16.3; tw_=find('way.',17.0) or 17.52
        s,al=pop(t,tc)
        if al>0:
            L=DLG_P if 0<=t-tw_<5*F else DLG
            bob=6*math.sin(2*math.pi*(t-tc-6*F)/2.0) if t>tc+6*F else 0
            paste_c(out,L,W/2,1200+bob,s,al)
        return np.array(out.convert('RGB'))
    if n=='7':                                    # pieces pop one per spoken letter word; hero box highlight-wipes
        im=BG7.copy(); bob=6*math.sin(2*math.pi*lt/2.0)
        SIDES=[(-900,0,-25),(0,-1100,20),(0,1100,-20),(900,0,25)]   # A from the left, D from the top, H from the bottom, D from the right
        for i,(L,(cx,cy)) in enumerate(PIECES):
            wt=W7[i+1][1]
            if wt is None: continue
            st=wt-7*F                                   # flies in over 7 f and lands on the spoken word
            if t<st: continue
            p=E_OUT((t-st)/(7*F)); ox,oy,rot=SIDES[i]
            bl=6*(1-p) if p<0.95 else 0
            Lr=L.rotate(rot*(1-p),resample=Image.BICUBIC,expand=True) if p<0.999 else L
            paste_c(im,Lr,cx+ox*(1-p),cy+oy*(1-p)+bob,1.0,min(1,p*3),bl)
        starts=[b['t0']]+[max(b['t0'],W7[j][1]-4*F) for j in range(1,len(W7))]
        k=max(j for j in range(len(W7)) if t>=starts[j])
        bp=BOX[k]; st=starts[k]
        pb=prog(t,st,6); pt=prog(t,st+2*F,6); ps=prog(t,st,3)
        L=Image.new('RGBA',(W,H),(0,0,0,0))
        L.alpha_composite(fade(bp['ghost'] if ps<0.5 else bp['setup'],0.3+0.7*ps))
        xb=bp['x0']+(bp['x1']-bp['x0'])*pb; xt=bp['x0']+(bp['x1']-bp['x0'])*pt
        bx=bp['box'].copy(); bx[:,int(max(0,xb)):,3]=0; L.alpha_composite(Image.fromarray(bx))
        tx=bp['text'].copy(); tx[:,int(max(0,xt)):,3]=0; L.alpha_composite(Image.fromarray(tx))
        q=prog(t,starts[k+1]-3*F,3,eiq) if k+1<len(W7) else 0   # clears (blur-out 3 f) right before the next wipe
        bb=L.getbbox()
        if bb: paste_c(im,L.crop(bb),(bb[0]+bb[2])/2,(bb[1]+bb[3])/2,1.0,1-q,10*q)
        return np.array(im.convert('RGB'))
    if n=='5':                                    # the hourglass rises out of the clouds (board note)
        p=E_OUT((lt-2*F)/(26*F)); d=int(round(760*(1-p))); rot=-6*(1-p)
        im=rgba(L5['sky']); hg=L5['hg']
        if abs(rot)>0.05: hg=hg.rotate(rot,resample=Image.BICUBIC,center=(560,1500))
        if d<H: im.alpha_composite(hg.crop((0,0,W,H-d)),(0,d))
        im.alpha_composite(L5['cf']); return np.array(im.convert('RGB'))
    if n=='9a':                                   # the speaker rises from behind the crowd, the halo flicks twice (board note)
        p=E_OUT((lt-3*F)/(30*F)); d=int(round(380*(1-p)))
        f=(lt-33*F)/F; hk=0.0
        if f>=0:
            seq=[0,.5,1,1,.5,0,0,.5,1,1,.5,0,0,.5,1]  # fade in/out twice, then stays
            hk=seq[int(f)] if f<len(seq) else 1.0
        base=np.clip(L9A['bg']+L9A['halo']*hk,0,255).astype(np.uint8)
        im=rgba(base)
        if d<H: im.alpha_composite(L9A['spk'].crop((0,0,W,H-d)),(0,d))
        im.alpha_composite(L9A['crowd']); return np.array(im.convert('RGB'))
    if n=='9b':                                   # orbs drift around, the lamp swings and its light sways (board note)
        th=2.6*math.sin(2*math.pi*lt/2.2); thr=math.radians(th)
        M=cv2.getRotationMatrix2D(LAMP_PIV,th,1.0)
        lamp=cv2.warpAffine(PLATE['9b'],M,(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT).astype(np.float32)
        Mm=cv2.getRotationMatrix2D(LAMP_PIV,th,1.0); lm=cv2.warpAffine(LAMP_M[...,0],Mm,(W,H))[...,None]
        out=CLEAN9B*(1-lm)+lamp*lm
        lx=555+600*math.sin(-thr); g=np.exp(-(((xx-lx)/300)**2+((yy-340)/260)**2))[...,None]
        out=out*(1+0.16*g)
        for k_,(o,x0,y0) in enumerate(ORBS):
            amp=[24,20,12][k_]; per=[2.9,3.4,4.1][k_]; ph=[0,2.1,4.0][k_]
            dx=int(round(amp*math.cos(2*math.pi*lt/per+ph))); dy=int(round(amp*0.8*math.sin(2*math.pi*lt/per+ph)))
            br=1+0.12*math.sin(2*math.pi*lt/1.3+ph)
            X0,Y0=x0+dx,y0+dy; h_,w_=o.shape[:2]
            ax0,ay0=max(0,X0),max(0,Y0); ax1,ay1=min(W,X0+w_),min(H,Y0+h_)
            if ax1>ax0 and ay1>ay0: out[ay0:ay1,ax0:ax1]+=o[ay0-Y0:ay1-Y0,ax0-X0:ax1-X0]*br
        return np.clip(out,0,255).astype(np.uint8)
    if n=='11':                                   # line draws, ATTENTION slides in from the left, labels slide up one by one,
        f=lt/F                                    # then the HYPERFOCUS and 'usual' boxes come in (board note)
        p=eio(f/22); xr=57+p*(1023-57)
        ch=CHART.copy(); ch[:,int(xr):,3]=0
        im=rgba(B11); im.alpha_composite(Image.fromarray(ch))
        q=E_OUT((f-12)/9)
        if q>0: L,(x,y)=TITLE11; paste_c(im,L,x+L.width/2-260*(1-q),y+L.height/2,1.0,q)
        for i_,(L,(x,y)) in enumerate(LABELS11):
            q=E_OUT((f-(18+4*i_))/8)
            if q>0: paste_c(im,L,x+L.width/2,y+L.height/2+30*(1-q),1.0,q)
        q=E_OUT((f-34)/8)
        if q>0:
            L,(x,y)=MARK; s_,al=pop(t,b['t0']+34*F); paste_c(im,L,x+L.width/2,y+L.height/2-20*(1-q),1.0,q)
        s_,al=pop(t,b['t0']+39*F)
        if al>0: L,(x,y)=CHIP; paste_c(im,L,x+L.width/2,y+L.height/2,s_,al)
        te=b['t0']+22*F; s2,al2=pop(t,te-4*F)
        if al2>0:
            if t>te: s2*=1+0.14*max(0.0,math.sin(2*math.pi*(t-te)/0.8))
            L,(x,y)=ENDD; paste_c(im,L,x+L.width/2,y+L.height/2,s2,al2)
        return np.array(im.convert('RGB'))
    if n=='13':                                   # stamps, one per spoken word
        im=rgba(PAPER)
        for (L,(x,y)),wt in zip(STAMP,ST_T):
            if wt is None or t<wt-2*F: continue
            p=prog(t,wt-2*F,4); paste_c(im,L,x+L.width/2,y+L.height/2,1.15-0.15*p,p,10*(1-p))
        return np.array(im.convert('RGB'))
    return src

# ---------------- frame assembly: shot -> camera -> defocus / flicker -> captions on top
def frame_at(i,src):
    t=i/FPS; b=beat_at(t); n=b['n']; lt=t-b['t0']; kd=kind(b)
    a=shot(b,src,t)
    cx,cy=CENTRE.get(n,(0.5,0.42 if b['kind'].startswith('HEAD') else 0.5))
    if n=='10': s=1+0.08*eoq(lt/(45*F))                       # push-in for intensity ("attention excess")
    else: s=settle(lt,SETTLE.get(kd,1.04))
    s*=punch(t,PUNCH.get(n))
    dx=dy=0.0
    if n in SHAKE: dx,dy=shake(t); s*=1.012                  # overscan so the jitter never shows an edge
    if n=='5' and lt>1.0: dy=6*math.sin(2*math.pi*(lt-1.0)/2.0); s*=1.008    # idle bob after the settle
    a=camera(a,s,cx,cy,dx,dy)
    fi=int(round(lt*FPS)); fo=int(round((b['t1']-t)*FPS))   # frames since the cut / until the next cut
    if n in FLICKER_IN and fi<4:
        if [1,0,1,1][fi]: a=255-a                            # hook exit: invert flicker
    elif b['t0']>0 and fi<7: a=blur(a,24*(1-eoq(fi/7)))      # defocus-in 7 f
    nxt=beat_at(b['t1']+1e-3)
    if b['t1']<TEND-0.01 and nxt['n'] not in FLICKER_IN and 1<=fo<=4:
        a=blur(a,16*eiq((5-fo)/4))                           # defocus-out 4 f
    im=None; ev=caption_at(t)
    if ev and ev[1] is not None:
        im=rgba(a); ev[1].draw(im,t)
    return np.array(im.convert('RGB')) if im is not None else a

if PREVIEW:
    for tp in PREVIEW:
        i=int(round(tp*FPS)); cap.set(cv2.CAP_PROP_POS_FRAMES,i); ok,f=cap.read()
        Image.fromarray(frame_at(i,cv2.cvtColor(f,cv2.COLOR_BGR2RGB))).save(OUT+f'preview_{tp:05.2f}.jpg',quality=88)
    sys.exit()

ff=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-',
    '-c:v','libx264','-preset','slow','-crf','15','-pix_fmt','yuv420p','-movflags','+faststart',OUT+'video_only.mp4'],stdin=subprocess.PIPE)
t0=time.time()
for i in range(N):
    ok,f=cap.read()
    if not ok: break
    ff.stdin.write(frame_at(i,cv2.cvtColor(f,cv2.COLOR_BGR2RGB)).tobytes())
    if i%150==0: print(f'frame {i}/{N}  {time.time()-t0:.0f}s',flush=True)
ff.stdin.close(); ff.wait(); print('video done',time.time()-t0)
