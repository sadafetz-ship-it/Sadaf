"""Final render of the ADHD x sensitivity short (1080x1920, 30 fps), following storyboard v3.
Reuses the storyboard's drawing code (sb_lib, make_storyboard helpers, ref_scenes) and animates it per frame:
word-by-word setup captions, blur-in hero words, settle-in / punch zooms on talking heads, draw-on diagrams,
dialog pop, puzzle pieces per spoken word, chart draw-on, stamped type card, push-ins on plates.
Frames are piped straight into ffmpeg; the cleaned voice is mixed with SFX from assets/sfx."""
import sys, os, json, math, subprocess
R='/home/user/Sadaf/clips/adhd_sensitivity_question/'
sys.path.insert(0, R+'storyboard')
from sb_lib import *                     # W,H,fonts,caption internals,textures,vignette...
import ref_scenes as RS
import cv2, numpy as np

ns={'__file__':R+'storyboard/make_storyboard.py'}; exec(open(R+'storyboard/make_storyboard.py').read().split('\nB=[]')[0], ns)   # P, venn, stack, chip, lab...
P, venn, stack = ns['P'], ns['venn'], ns['stack']

FPS=30; OUT=R+'render/'; os.makedirs(OUT,exist_ok=True)
SRC=R+'adhd_raw_cut_nose_centred_40s_clean_audio.mp4'
cap=cv2.VideoCapture(SRC); N=int(cap.get(cv2.CAP_PROP_FRAME_COUNT)); TEND=N/FPS
PREVIEW=[float(x) for x in os.environ.get('PREVIEW','').split(',') if x]   # render only these times as stills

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

# ---------------- easing
def clamp(x): return max(0.0,min(1.0,x))
def eo(x): x=clamp(x); return 1-(1-x)**3
def eback(x,s=1.7): x=clamp(x); return 1+(s+1)*(x-1)**3+s*(x-1)**2

# ---------------- caption builder (same look as sb_lib.caption, split into per-word / hero layers)
def crop_layer(im,pad=0):
    bb=im.getbbox()
    if not bb: return None
    x0,y0,x1,y1=bb; x0=max(0,x0-pad); y0=max(0,y0-pad); x1=min(W,x1+pad); y1=min(H,y1+pad)
    return (im.crop((x0,y0,x1,y1)),(x0,y0))
class Cap:
    def __init__(s,setup,hero,y=1150,light=False,size=128,setup_size=58,times=None,hero_t=None):
        d=ImageDraw.Draw(Image.new('L',(1,1))); sf=ImageFont.truetype(LIGHT,setup_size); hs=size; hf=ImageFont.truetype(XB,hs)
        while tw(d,hero,hf,-0.04*hs)>W-140: hs-=4; hf=ImageFont.truetype(XB,hs)
        ht=-0.04*hs; hw=tw(d,hero,hf,ht); x0=(W-hw)/2
        ink=(INK+(255,)) if light else (255,255,255,255)
        s.words=[]; xs=x0+4; toks=setup.split(' ') if setup else []
        for k,tok in enumerate(toks):
            L=Image.new('RGBA',(W,H),(0,0,0,0))
            if not light:
                sh=Image.new('RGBA',(W,H),(0,0,0,0)); tdraw(ImageDraw.Draw(sh),xs,y,tok,sf,(0,0,0,150),-0.6); L.alpha_composite(sh.filter(ImageFilter.GaussianBlur(12)))
            tdraw(ImageDraw.Draw(L),xs,y,tok,sf,ink,-0.6)
            s.words.append(crop_layer(L,2)); xs+=sum(d.textlength(c,font=sf)-0.6 for c in tok+' ')
        m=Image.new('L',(W,H),0); tdraw(ImageDraw.Draw(m),x0,y+setup_size+4,hero,hf,255,ht)
        t=np.clip((np.arange(W)-x0)/max(hw,1),0,1)[None,:,None]**1.2
        c0,c1=(np.array(INK),np.array(DEEP)) if light else (np.array([255,255,255]),np.array(PALE))
        g=np.broadcast_to((1-t)*c0+t*c1,(H,W,3)).astype(np.uint8)
        L=Image.new('RGBA',(W,H),(0,0,0,0))
        if not light:
            sh=Image.new('RGBA',(W,H),(0,0,0,0)); ImageDraw.Draw(sh).bitmap((0,0),m,fill=(0,0,0,150)); L.alpha_composite(sh.filter(ImageFilter.GaussianBlur(12)))
        fl=Image.fromarray(g).convert('RGBA'); fl.putalpha(m); L.alpha_composite(fl)
        s.hero=crop_layer(L,30); s.times=times or [0]*len(toks); s.hero_t=hero_t
    def draw(s,im,t):
        for (lay,(x,y)),wt in zip(s.words,s.times):
            a=clamp((t-wt+0.02)/0.1)
            if a<=0: continue
            l=lay if a>=1 else _fade(lay,a); im.alpha_composite(l,(x,int(y+6*(1-eo(a)))))
        if s.hero and s.hero_t is not None:
            p=(t-(s.hero_t-4/FPS))/(5/FPS)
            if p<=0: return
            lay,(x,y)=s.hero
            if p<1: lay=_fade(lay.filter(ImageFilter.GaussianBlur(10*(1-eo(p)))),eo(p))
            im.alpha_composite(lay,(x,y))
def _fade(l,a):
    l=l.copy(); al=np.array(l.split()[3]).astype(np.float32)*a; l.putalpha(Image.fromarray(al.astype(np.uint8))); return l

def make_cap(setup,hero,t0,t1,**kw):
    toks=setup.split(' ') if setup else []; times=[]; cur=t0
    for tok in toks:
        ft=find(tok,cur,t1); ft=ft if ft is not None else cur; times.append(ft); cur=ft+0.01
    last=times[-1] if times else t0; ht=None
    for tok in hero.replace('…','').split(' '):
        ft=find(tok,last,t1+0.4)
        if ft is not None: ht=ft if ht is None else min(ht,ft)
    if ht is None: ht=last+0.25
    times=[min(x,ht) for x in times]
    return Cap(setup,hero,times=times,hero_t=ht,**kw)

# ---------------- beats (storyboard v3; 13/14 boundary moved to 39.55 s so "dumb" lands inside 13)
SB=json.load(open(R+'storyboard/storyboard.json'))['beats']
for b in SB:
    if b['n']=='13': b['t1']=39.55
    if b['n']=='14': b['t0']=39.55; b['t1']=TEND
beat_at=lambda t: next((b for b in SB if b['t0']<=t<b['t1']), SB[-1])

HEADCAP={'1':[("but i've never heard of","the tie.",{})],
 '3':[("this is not being","talked about.",{})],
 '4':[("the most logical","place to start.",{})],
 '8':[("the name is","dumb.",{}),("","I hate it.",{'from':22.05})],
 '10':[("sometimes people have","attention excess.",{'y':1380})],
 '12':[("don't present as classically","hyperactive.",{})],
 '14':[("and I","hate it.",{})]}
INSCAP={'5':("ADHD, for","a long time",dict(y=470,size=128,setup_size=58)),
 '2a':("between sensitivity","and ADHD.",dict(y=1460,light=True)),
 '2b':("the link between","ADHD and sensitivity.",dict(y=1460,light=True)),
 '9a':("not everybody presents with","those symptoms.",dict(y=300,light=True,size=104,setup_size=50)),
 '9b':("not everyone exhibits","attention deficit.",dict(y=1440,size=104,setup_size=52)),
 '11':("and hyperfocus in","certain areas.",dict(y=1560,light=True,size=104,setup_size=50))}
CAPS={}
for b in SB:
    n=b['n']
    if n in HEADCAP:
        lst=[]; segs=HEADCAP[n]
        for i,(s,h,o) in enumerate(segs):
            st=o.get('from',b['t0']); en=segs[i+1][2]['from'] if i+1<len(segs) else b['t1']
            kw={k:v for k,v in o.items() if k!='from'}
            lst.append((st,en,make_cap(s,h,st,en,**kw)))
        CAPS[n]=lst
    if n in INSCAP:
        s,h,kw=INSCAP[n]; CAPS[n]=[(b['t0'],b['t1'],make_cap(s,h,b['t0'],b['t1'],**kw))]
print('captions built')

# ---------------- precomputed scene layers
VIG=None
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

def dialog_layer():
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
DLG,DLG_P=dialog_layer()

def scene7_bg():
    im=Image.new('RGBA',(W,H),(248,236,228,255)); im=textured(im,0.25)
    glow=Image.new('RGBA',(W,H),(0,0,0,0)); ImageDraw.Draw(glow).ellipse([140,500,940,1500],fill=(255,248,242,160)); im.alpha_composite(glow.filter(ImageFilter.GaussianBlur(120)))
    return im
BG7=scene7_bg(); PZ=[]
for n in range(5):
    im=BG7.copy()
    if n: RS.puzzle(im,W/2,1170,250,n,"ADHD")
    PZ.append(np.array(im.convert('RGB')))
def box_layer(setup,hero):
    L=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(L)
    sf=ImageFont.truetype(LIGHT,58); hs=170; hf=ImageFont.truetype(XB,hs)
    while tw(d,hero,hf,-0.04*hs)>W-220: hs-=6; hf=ImageFont.truetype(XB,hs)
    tr=-0.04*hs; hw=tw(d,hero,hf,tr); bx0=(W-hw)/2-34; by0=560+(170-hs)*0.6; bx1=bx0+hw+68; by1=by0+hs*1.26
    tdraw(d,bx0+18,by0-78,setup,sf,(150,70,30,255),-0.6); d.rectangle([bx0,by0,bx1,by1],fill=(196,118,66,255))
    m=Image.new('L',(W,H),0); tdraw(ImageDraw.Draw(m),bx0+34,by0+6,hero,hf,255,tr)
    t=np.clip((np.arange(W)-bx0)/max(hw,1),0,1)[None,:,None]
    g=np.broadcast_to((1-t)*np.array([250,226,206])+t*np.array([255,250,244]),(H,W,3)).astype(np.uint8)
    fl=Image.fromarray(g).convert('RGBA'); fl.putalpha(m); L.alpha_composite(fl); return crop_layer(L,4)
W7=[("ADHD",18.40,"the name"),("Attention",find('Attention',18.4),"A is for"),("Deficit",find('Deficit',18.4),"D is for"),
    ("Hyperactivity",find('Hyperactivity',18.4),"H is for"),("Disorder",find('Disorder,',18.4) or 20.4,"D is for")]
BOX=[box_layer(s,h) for h,_,s in W7]
print('puzzle ready')

_cap=RS.caption; RS.caption=lambda im,*a,**k: im; F11=np.array(RS.scene11().convert('RGB')); RS.caption=_cap
B11=Image.new('RGBA',(W,H),(236,228,218,255)); B11=textured(B11,0.3)
sh=Image.new('RGBA',(W,H),(0,0,0,0)); sd=ImageDraw.Draw(sh)
for k in range(3): sd.polygon([(500+k*260,0),(700+k*260,0),(250+k*260,1500),(50+k*260,1500)],fill=(255,250,240,70))
B11.alpha_composite(sh.filter(ImageFilter.GaussianBlur(40))); B11=np.array(B11.convert('RGB'))
TAGBOX=(505-150,720,505+150,810)

ST=[]
for n in range(4):
    im=paper.copy()
    if n: stack(im,n)
    ST.append(np.array(im.convert('RGB')))
SMALL13=Cap("it's just a","",y=330,light=True,setup_size=54,times=[find("It's",36.6),find('just',36.6),find('a',37.2)],hero_t=None)
ST_T=[find('misleading,',37.0),find('confusing',37.0),39.16]

PLATE={n:np.array(ImageOps.fit(Image.open(A+'generated/'+f).convert('RGB'),(W,H),Image.LANCZOS)) for n,f in [('5','5_hourglass_sky.png'),('9a','9a_speaker_crowd_halo.png'),('9b','9b_speaker_writing_orbs.png')]}
print('plates ready')

# ---------------- per-beat frame builders
def zoom(a,s,cx=0.5,cy=0.42):
    if abs(s-1)<1e-4: return a
    h,w=a.shape[:2]; nw,nh=int(round(w*s)),int(round(h*s)); z=cv2.resize(a,(nw,nh),interpolation=cv2.INTER_LINEAR)
    x0=int((nw-w)*cx); y0=int((nh-h)*cy); return z[y0:y0+h,x0:x0+w]

PUNCH={'8':[(find('dumb.',20.6),0.04)]}
def head_frame(b,src,t):
    n=b['n']; lt=t-b['t0']; s0=1.06 if 'HERO' in b['kind'] else 1.04
    s=1+(s0-1)*(1-eo(lt/0.6))
    if n=='10': s=1+0.08*clamp(lt/(b['t1']-b['t0']))
    for pt,amt in PUNCH.get(n,[]):
        if pt is None: continue
        d=t-pt
        if 0<=d<2/FPS: s*=1+amt*d/(2/FPS)
        elif 2/FPS<=d<10/FPS: s*=1+amt*(1-eo((d-2/FPS)/(8/FPS)))
    a=zoom(src,s); return (a.astype(np.float32)*VIG55).astype(np.uint8)

def insert_frame(b,src,t):
    n=b['n']; lt=t-b['t0']
    if n=='2a':
        t1=find('sensitivity',2.2) or 2.38; t2=find('ADHD.',2.5) or 3.32; t3=t2+0.3
        out=V[0].copy(); p1=eo((t-2.30)/(14/FPS))
        if p1>0: m=(ANG1<=p1*360)[...,None]; out=np.where(m,V[1],out)
        p2=eo((t-min(t1+0.35,t2-0.3))/(12/FPS))
        if p2>0: m=(ANG2<=p2*360)[...,None]; out=np.where(m,V[2],out)
        p3=eo((t-t3)/(6/FPS))
        if p3>0: out=(out*(1-p3)+V[3]*p3).astype(np.uint8)
        return out
    if n=='2b':
        p=eo(lt/(8/FPS)); m=(xx<=p*W*1.05)[...,None]; out=np.where(m,V[2],V[0])
        tl=find('link',9.6) or 10.48
        p3=eo((t-tl)/(5/FPS)); out=(out*(1-p3)+V[3]*p3) if p3>0 else out
        p4=eo((t-(tl+0.3))/(8/FPS)); out=(out*(1-p4)+V[4]*p4) if p4>0 else out
        return np.asarray(out).astype(np.uint8)
    if n=='6':
        k=eo(lt/(8/FPS)); a=src.astype(np.float32)
        dark=a*0.55; dark=dark*0.82+np.array([120,70,25],np.float32)*0.18
        dark=cv2.GaussianBlur(dark,(0,0),1.5)*VIG90
        out=rgba((a*(1-k)+dark*k).astype(np.uint8))
        tc=find('classified',15.5) or 16.3; tw_=find('way.',17.0) or 17.52
        p=(t-tc+2/FPS)/(6/FPS)
        if p>0:
            sc=eback(p)*1.0 if p<1 else 1.0; L=DLG_P if 0<=t-tw_<5/FPS else DLG
            if sc<0.999: L=L.resize((max(1,int(L.width*sc)),max(1,int(L.height*sc))),Image.LANCZOS)
            out.alpha_composite(L,(int(W/2-L.width/2),int(1010+190-L.height/2)))
        return np.array(out.convert('RGB'))
    if n=='7':
        k=sum(1 for (_,wt,_) in W7[1:] if wt is not None and t>=wt-2/FPS)
        out=PZ[k]
        if k>0:
            wt=W7[k][1]; p=eo((t-(wt-2/FPS))/(4/FPS))
            if p<1: out=(PZ[k-1]*(1-p)+PZ[k]*p).astype(np.uint8)
        im=rgba(out); lay,(x,y)=BOX[k]; wt=W7[k][1] if k else b['t0']; p=eo((t-(wt-2/FPS))/(4/FPS))
        if p<1:
            sc=0.9+0.1*p; l2=lay.resize((int(lay.width*sc),int(lay.height*sc)),Image.LANCZOS); l2=_fade(l2,p)
            im.alpha_composite(l2,(int(x+lay.width*(1-sc)/2),int(y+lay.height*(1-sc)/2)))
        else: im.alpha_composite(lay,(x,y))
        return np.array(im.convert('RGB'))
    if n=='5':
        p=clamp(lt/(b['t1']-b['t0'])); a=zoom(PLATE[n],1.0+0.08*p,0.6,0.7)
        M=cv2.getRotationMatrix2D((W*0.6,H*0.7),-1.5*p,1.0); return cv2.warpAffine(a,M,(W,H),borderMode=cv2.BORDER_REFLECT)
    if n in ('9a','9b'):
        s=1+0.06*clamp(lt/(b['t1']-b['t0'])); cy=0.35 if n=='9a' else 0.5
        return zoom(PLATE[n],s,0.5,cy)
    if n=='11':
        p=eo(lt/(18/FPS)); m=(xx<=60+p*960)[...,None]; out=np.where(m,F11,B11)
        th=find('hyperfocus',30.6) or 31.24; q=eo((t-th+2/FPS)/(5/FPS))
        x0,y0,x1,y1=TAGBOX
        if q<1:
            out=out.copy(); region=F11[y0:y1,x0:x1].astype(np.float32); base=B11[y0:y1,x0:x1].astype(np.float32)
            out[y0:y1,x0:x1]=(base*(1-q)+region*q).astype(np.uint8)
        return out
    if n=='13':
        k=sum(1 for x in ST_T if x is not None and t>=x-2/FPS); out=ST[k]
        if k>0:
            p=eo((t-(ST_T[k-1]-2/FPS))/(4/FPS))
            if p<1:
                new=Image.fromarray(ST[k]).filter(ImageFilter.GaussianBlur(10*(1-p))); out=(ST[k-1]*(1-p)+np.array(new)*p).astype(np.uint8)
            if k==3: out=zoom(out,1+0.02*(1-eo((t-ST_T[2])/(8/FPS))) if t>=ST_T[2] else 1)
        return out
    return src

# ---------------- main loop
def frame_at(i,src):
    t=i/FPS; b=beat_at(t); n=b['n']
    a=head_frame(b,src,t) if b['kind'].startswith('HEAD') else insert_frame(b,src,t)
    lt=t-b['t0']
    if 0<lt<3/FPS and b['t0']>0: a=cv2.GaussianBlur(a,(0,0),8*(1-lt/(3/FPS))+0.01)      # defocus-in on every cut
    im=None
    for st,en,c in CAPS.get(n,[]):
        if st<=t<en:
            im=im or rgba(a); c.draw(im,t)
    if n=='13':
        im=im or rgba(a); SMALL13.draw(im,t)
    return np.array(im.convert('RGB')) if im is not None else a

if PREVIEW:
    for tp in PREVIEW:
        i=int(round(tp*FPS)); cap.set(cv2.CAP_PROP_POS_FRAMES,i); ok,f=cap.read()
        Image.fromarray(frame_at(i,cv2.cvtColor(f,cv2.COLOR_BGR2RGB))).save(OUT+f'preview_{tp:05.2f}.jpg',quality=88)
    sys.exit()

ff=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-',
    '-c:v','libx264','-preset','slow','-crf','15','-pix_fmt','yuv420p','-movflags','+faststart',OUT+'video_only.mp4'],stdin=subprocess.PIPE)
import time; t0=time.time()
for i in range(N):
    ok,f=cap.read()
    if not ok: break
    ff.stdin.write(frame_at(i,cv2.cvtColor(f,cv2.COLOR_BGR2RGB)).tobytes())
    if i%150==0: print(f'frame {i}/{N}  {time.time()-t0:.0f}s',flush=True)
ff.stdin.close(); ff.wait(); print('video done',time.time()-t0)
