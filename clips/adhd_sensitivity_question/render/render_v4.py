"""Look v4 render: the user's 20 reference frames applied to every frame of the edit.
Re-uses render_edit.py (shots, timings, puzzle, chart, plates) and replaces the text design:
  - head shots: huge 3D extruded type (behind the speaker where it fits) + small italic-serif setup words
  - 3 yellow dashed label box, 4 torn-paper cut-out on wood + red dashed strike, 10 sticky note + corner brackets,
    12 speaker cut out over solid red with HYPER/ACTIVE behind, 9b green sign board, 13 sticky notes
  - every frame gets the film finish (warm grade, moving grain, light halation, slight colour fringing; no vignette)
Words still arrive one by one, sliding up (setup 46 px / 14 f, hero 70 px / 18 f, >= 5 f apart).
PREVIEW=t1,t2 renders stills to render/v4_preview_XX.XX.jpg"""
import os, sys
R='/home/user/Sadaf/clips/adhd_sensitivity_question/'
_src=open(R+'render/render_edit.py').read().split('\nif PREVIEW:')[0]
exec(compile(_src,'render_edit.py','exec'))
sys.path.insert(0,R+'storyboard')
import cine_look as CL
from cine_look import extruded, serif, sans, text_mask, sticky, torn_mask, brackets, person_mask, HEAVY, COND, HAND, SANS, SANS_L

# ---------------- film finish, tuned for motion (no vignette: the user removed it earlier)
_yy,_xx=np.mgrid[0:H,0:W]
def finish(a,t): return CL.film(a,t,warm=0.05,grain=6.0,halation=0.22,fringe=2,vignette=0.0,contrast=1.06,fade=8)

# ---------------- word styles
CREAM=(244,238,226)
def st_layer(style,w,size):
    if style=='ext_cream': return extruded([w],HEAVY,size,face=CREAM,side=(120,96,70),depth=max(6,int(size*0.065)))
    if style=='ext_red':   return extruded([w],HEAVY,size,face=(222,52,40),side=(110,20,16),depth=max(6,int(size*0.065)))
    if style=='ext_ink':   return extruded([w],HEAVY,size,face=(58,36,24),side=(196,118,66),depth=max(5,int(size*0.05)),shadow=0.25)
    if style=='cond_cream':return extruded([w],COND,size,face=(250,238,214),side=(90,24,16),depth=max(6,int(size*0.045)),tracking=0.0)
    if style=='serif_c':   return serif(w,size)
    if style=='serif_d':   return serif(w,size,col=(58,36,24),shadow=False)
    if style=='sans_w':    return sans(w,size,col=(255,250,240),shadow=False)
    if style=='sans_wl':   return sans(w,size,col=(255,250,240),font=SANS_L,shadow=False)
    if style=='hand':
        m=text_mask([w],HAND,size,0.0); L=Image.new('RGBA',m.size,(0,0,0,0)); L.paste((30,30,34,240),(0,0),m); return L
    if style=='heavy_w':   return extruded([w],HEAVY,size,face=(250,246,236),side=(14,40,22),depth=4,shadow=0.0,grain=6)
    raise ValueError(style)
GAPK={'heavy_w':0.3,'serif_c':0.26,'serif_d':0.26,'hand':0.22,'sans_w':0.22,'sans_wl':0.24}
def layout(toks,style,size,cx,cy,maxw,lines=None):
    """word layers laid out centred on (cx,cy); wraps to fit maxw; shrinks if a single word is too wide"""
    while True:
        Ls=[st_layer(style,w,size) for w in toks]; padded=style in ('serif_c','serif_d','sans_w','sans_wl')
        gap=size*GAPK.get(style,0.18)-(52 if padded else 0)
        if max(L.width for L in Ls)<=maxw or size<40: break
        size=int(size*0.9)
    rows=[]; cur=[]; cw=0
    for i,L in enumerate(Ls):
        brk=(lines is not None and i in lines) or (cur and cw+gap+L.width>maxw)
        if brk: rows.append(cur); cur=[]; cw=0
        cur.append(i); cw+=(gap if len(cur)>1 else 0)+L.width
    rows.append(cur)
    lh=[max(Ls[i].height for i in r) for r in rows]; pitch=size*(0.86 if style.startswith(('ext','heavy')) else 0.9 if style.startswith('cond') else 1.0)
    lead=int(pitch-max(lh))
    tot=sum(lh)+lead*(len(rows)-1); y=cy-tot/2; out=[None]*len(Ls)
    for r,h_ in zip(rows,lh):
        rw=sum(Ls[i].width for i in r)+gap*(len(r)-1); x=cx-rw/2
        for i in r: out[i]=(Ls[i],x,y+(h_-Ls[i].height)/2); x+=Ls[i].width+gap
        y+=h_+lead
    return out

def times_for(setup,hero,t0,t1,n_disp=None):
    toks=setup.split(' ') if setup else []; times=[]; cur=t0
    for tok in toks:
        ft=find(tok,cur,t1); ft=ft if ft is not None else cur; times.append(ft); cur=ft+0.01
    last=times[-1] if times else t0; hts=[]
    for tok in hero.split(' ') if hero else []:
        ft=find(tok,last,t1+0.4); ft=ft if ft is not None else last+0.25; hts.append(ft); last=ft+0.01
    if n_disp and n_disp!=len(hts): hts=(hts+[hts[-1]]*n_disp)[:n_disp]
    seq=sequence([max(t0,x) for x in times+hts],t0)
    return seq[:len(times)],seq[len(times):]

def pop_in(t,st,frames=6):
    p=E_OUT(clamp((t-st)/(frames*F))); return 0.9+0.1*p, min(1,p*1.6)

class Cap4:
    """setup + hero words, each word sliding up on its own time. Words can sit on a 'canvas' (label box, sticky, sign)
    that pops in first; 'behind' puts the hero words behind the speaker."""
    def __init__(s,t0,t1,setup,hero,sstyle,hstyle,ssize,hsize,scy,hcy,hero_disp=None,hero_lines=None,behind=False,
                 canvas=None,maxw=W-120,extras=()):
        s.t0,s.t1,s.behind=t0,t1,behind
        hd=hero_disp or (hero.upper().split(' ') if hero and hstyle.startswith(('ext','cond','heavy')) else (hero.split(' ') if hero else []))
        s.st,s.ht=times_for(setup,hero,t0,t1,len(hd))
        s.canvas=canvas
        ccx=canvas['bg'].width/2 if canvas else W/2
        mw=(canvas['bg'].width-2*canvas.get('padx',40)) if canvas else maxw
        s.sw=layout(setup.split(' '),sstyle,ssize,ccx if canvas and canvas.get('setup_in') else W/2,scy,maxw) if setup else []
        s.hw=layout(hd,hstyle,hsize,ccx,hcy,mw,hero_lines) if hd else []
        s.extras=list(extras)      # (layer,(x,y),appear_time,kind)
        if canvas and canvas.get('t') is None: canvas['t']=(s.ht[0] if s.ht else t0)-6*F
    @staticmethod
    def _words(im,items,times,t,rise,frames):
        for (L,x,y),wt in zip(items,times):
            st=wt-6*F
            if t<st: continue
            p=prog(t,st,frames); paste_c(im,L,x+L.width/2,y+L.height/2+rise*(1-p),1.0,min(1,p*1.3),4*(1-p))
    def draw_extras(s,im,t):
        for L,(x,y),ta,kind in s.extras:
            if t<ta: continue
            if kind=='wipe':
                p=eio((t-ta)/(10*F));
                if p<=0: continue
                c=L.crop((0,0,max(1,int(L.width*p)),L.height)); im.alpha_composite(c,(int(x),int(y)))
            else:
                sc,al=pop_in(t,ta); paste_c(im,L,x+L.width/2,y+L.height/2,sc,al)
    def draw_setup(s,im,t):
        if not(s.canvas and s.canvas.get('setup_in')): s._words(im,s.sw,s.st,t,46,14)
    def draw_hero(s,im,t):
        if s.canvas:
            c=s.canvas
            if t<c['t']: return
            cv=c['bg'].copy()
            if c.get('setup_in'): s._words(cv,s.sw,s.st,t,30,14)
            s._words(cv,s.hw,s.ht,t,40,18)
            if c.get('rot'): cv=cv.rotate(c['rot'],resample=Image.BICUBIC,expand=True)
            sc,al=pop_in(t,c['t']); paste_c(im,cv,c['cx'],c['cy'],sc,al)
        else: s._words(im,s.hw,s.ht,t,70,18)

# ---------------- canvases
def yellow_box(w,h):
    L=Image.new('RGBA',(w,h),(0,0,0,0)); d=ImageDraw.Draw(L)
    sh=Image.new('RGBA',L.size,(0,0,0,0)); ImageDraw.Draw(sh).rounded_rectangle((26,32,w-22,h-14),18,fill=(0,0,0,140)); L.alpha_composite(sh.filter(ImageFilter.GaussianBlur(12)))
    d.rounded_rectangle((22,22,w-22,h-22),16,fill=(232,170,32,255))
    x0,y0,x1,y1=10,10,w-10,h-10
    for (ax,ay,bx,by) in [(x0,y0,x1,y0),(x1,y0,x1,y1),(x1,y1,x0,y1),(x0,y1,x0,y0)]:
        n=int(math.hypot(bx-ax,by-ay)/14)
        for i in range(0,n,2): d.line((ax+(bx-ax)*i/n,ay+(by-ay)*i/n,ax+(bx-ax)*(i+1)/n,ay+(by-ay)*(i+1)/n),fill=(255,255,255,230),width=3)
    return L
def green_sign(w,h):
    L=Image.new('RGBA',(w,h),(0,0,0,0)); d=ImageDraw.Draw(L)
    sh=Image.new('RGBA',L.size,(0,0,0,0)); ImageDraw.Draw(sh).rectangle((24,34,w-20,h-12),fill=(0,0,0,160)); L.alpha_composite(sh.filter(ImageFilter.GaussianBlur(14)))
    d.rectangle((20,20,w-20,h-20),fill=(26,92,52,255)); d.rectangle((32,32,w-32,h-32),outline=(236,232,214,255),width=4)
    a=np.array(L).astype(np.float32); a[...,:3]+=np.random.default_rng(3).normal(0,6,a.shape[:2])[...,None]*(a[...,3:]>0); return Image.fromarray(np.clip(a,0,255).astype(np.uint8))
def blank_sticky(col,size):
    w,h=size; L=Image.new('RGBA',(w+80,h+90),(0,0,0,0))
    sh=Image.new('RGBA',L.size,(0,0,0,0)); ImageDraw.Draw(sh).polygon([(44,54),(40+w,50),(44+w,56+h),(36,50+h)],fill=(0,0,0,120)); L.alpha_composite(sh.filter(ImageFilter.GaussianBlur(12)))
    p=np.zeros((h,w,4),np.float32); p[...,:3]=col; p[...,3]=255; p[...,:3]*=np.linspace(1.04,0.9,h)[:,None,None]; p[...,:3]+=np.random.default_rng(5).normal(0,4,(h,w))[...,None]
    P=Image.fromarray(np.clip(p,0,255).astype(np.uint8),'RGBA'); dc=ImageDraw.Draw(P); c=46
    dc.polygon([(w-c,h),(w,h-c),(w,h)],fill=(0,0,0,0)); dc.polygon([(w-c,h),(w,h-c),(w-c+6,h-c+6)],fill=tuple(int(v*0.8) for v in col)+(255,))
    L.alpha_composite(P,(40,40)); ImageDraw.Draw(L).rounded_rectangle((40+w//2-44,22,40+w//2+44,62),6,fill=(236,232,222,215)); return L
def red_dash(w):
    L=Image.new('RGBA',(w,20),(0,0,0,0)); d=ImageDraw.Draw(L)
    for i in range(0,w-26,44): d.line((i,12,i+26,8),fill=(214,40,36,255),width=9)
    return L

# ---------------- per-beat design
def B(n): return next(b for b in SB if b['n']==n)
C4={}
b=B('1'); C4['1']=[Cap4(b['t0'],b['t1'],"but I've never heard of","the tie.",'serif_c','ext_cream',86,215,1330,250,behind=True)]
b=B('2a'); C4['2a']=[Cap4(b['t0'],b['t1'],"between sensitivity","and ADHD.",'serif_d','ext_ink',72,150,1400,1560)]
b=B('3'); yb=yellow_box(960,230)
C4['3']=[Cap4(b['t0'],b['t1'],"this is not being","talked about.",'serif_c','sans_w',84,104,1300,115,
              canvas=dict(bg=yb,cx=W/2,cy=1440,t=None,padx=60))]
b=B('4'); C4['4']=[Cap4(b['t0'],b['t1'],"the most logical","place to start.",'serif_c','ext_cream',76,170,1440,1640,hero_lines=[2],
              extras=[(red_dash(860),(110,1790),(find('start.',8.0) or 9.0)+6*F,'wipe')])]
b=B('2b'); C4['2b']=[Cap4(b['t0'],b['t1'],"the link between","ADHD and sensitivity.",'serif_d','ext_ink',72,124,1380,1560,hero_lines=[2])]
b=B('5'); C4['5']=[Cap4(b['t0'],b['t1'],"ADHD, for","a long time",'serif_c','ext_cream',80,150,310,520)]
b=B('8'); C4['8']=[Cap4(20.6,22.05,"the name is","dumb.",'serif_c','ext_red',96,300,1300,250,behind=True),
                   Cap4(22.05,b['t1'],"","I hate it.",'serif_c','serif_c',96,190,1300,1330)]
b=B('9a'); C4['9a']=[Cap4(b['t0'],b['t1'],"not everybody presents with","those symptoms.",'serif_d','ext_ink',60,116,240,380)]
b=B('9b'); gs=green_sign(1000,210)
C4['9b']=[Cap4(b['t0'],b['t1'],"not everyone exhibits","attention deficit.",'serif_c','heavy_w',74,70,1360,105,
               canvas=dict(bg=gs,cx=W/2,cy=1500,t=None,padx=70))]
b=B('10'); stk=blank_sticky((246,214,88),(440,400))
C4['10']=[Cap4(b['t0'],b['t1'],"sometimes people have","attention excess.",'serif_c','hand',70,100,1110,40+200,hero_lines=[1],
               canvas=dict(bg=stk,cx=310,cy=1420,t=None,rot=-5,padx=30),extras=[(brackets(520,620),(440,440),b['t0'],'pop')])]
b=B('11'); C4['11']=[Cap4(b['t0'],b['t1'],"and hyperfocus in","certain areas.",'serif_d','ext_ink',64,120,1500,1640)]
b=B('12'); C4['12']=[Cap4(b['t0'],b['t1'],"don't present as classically","hyperactive.",'serif_c','cond_cream',70,330,1480,400,
               hero_disp=['HYPER','ACTIVE.'],hero_lines=[1],behind=True)]
b=B('13'); C4['13']=[Cap4(36.65,39.55,"it's just a","",'serif_d','serif_d',80,10,330,0)]
b=B('14'); C4['14']=[Cap4(b['t0'],b['t1'],"and I","hate it.",'serif_c','serif_c',80,190,1250,1390)]
print('v4 captions built')

# ---------------- 4: torn-paper cut-out of the speaker on wood
rng=np.random.default_rng(1)
WOOD=np.zeros((H,W,3),np.float32); WOOD[...]=(120,78,46)
WOOD+=(np.sin(_xx/7+6*np.sin(_yy/180))*14+rng.normal(0,6,(H,W)))[...,None]
WOOD+=(np.sin(_xx/41+2*np.sin(_yy/400))*10)[...,None]; WOOD=np.clip(WOOD,0,255)
PX,PY,PW,PH=60,150,960,1200; ROT=-2.5
tm=np.array(torn_mask(PW,PH,inset=30,seed=5,rough=12)).astype(np.float32)/255
inner=cv2.erode(tm,np.ones((15,15),np.uint8)); full=np.zeros((H,W),np.float32); fi=np.zeros((H,W),np.float32)
full[PY:PY+PH,PX:PX+PW]=tm; fi[PY:PY+PH,PX:PX+PW]=inner
CEN=(PX+PW/2,PY+PH/2); MR=cv2.getRotationMatrix2D(CEN,ROT,1.0)
EDGE4=cv2.warpAffine(full,MR,(W,H))[...,None]; IN4=cv2.GaussianBlur(cv2.warpAffine(fi,MR,(W,H)),(0,0),0.8)[...,None]
SH4=cv2.GaussianBlur(np.roll(np.roll(EDGE4[...,0],14,0),8,1),(0,0),14)[...,None]
BASE4=WOOD*(1-0.65*SH4); BASE4=BASE4*(1-EDGE4)+np.array([250,246,236],np.float32)*EDGE4
SX,SY=70,250                                        # source crop top-left that maps to the paper's top-left
MS=MR.copy(); MS[:,2]+=MR[:,:2]@np.array([PX-SX,PY-SY],np.float32)
def shot4(src):
    ph=cv2.warpAffine(src,MS,(W,H),borderMode=cv2.BORDER_REFLECT).astype(np.float32)
    return np.clip(BASE4*(1-IN4)+ph*IN4,0,255).astype(np.uint8)

# ---------------- 12: speaker over solid red, scaled down so the word sits above the head
SC12=0.82; OX12,OY12=int(W*(1-SC12)/2),H-int(H*SC12)
def shot12(src):
    m0=person_mask(src); f=np.zeros_like(src); m=np.zeros((H,W),np.float32); ws,hs=int(W*SC12),int(H*SC12)
    f[OY12:,OX12:OX12+ws]=cv2.resize(src,(ws,hs),interpolation=cv2.INTER_AREA); m[OY12:,OX12:OX12+ws]=cv2.resize(m0,(ws,hs))
    bg=np.zeros_like(src); bg[...]=(196,58,40)
    return f,m[...,None],bg

# ---------------- 13: sticky notes slap on, one per spoken word
NOTES=[]
for w_,col,rot,(cx,cy),fs in [("misleading",(246,214,88),-6,(330,700),104),("confusing",(140,214,170),5,(740,1000),104),("dumb.",(244,150,170),-3,(470,1380),150)]:
    NOTES.append((sticky(w_,col=col,size=(470,400) if w_=='dumb.' else (440,360),rot=rot,fs=fs),(cx,cy)))

def frame_v4(i,src):
    t=i/FPS; b=beat_at(t); n=b['n']; lt=t-b['t0']
    m=None
    if n=='4': a=shot4(src)
    elif n=='12': f12,m,bg12=shot12(src); a=bg12
    elif n=='13':
        im=rgba(PAPER)
        for (L,(cx,cy)),wt in zip(NOTES,ST_T):
            if wt is None or t<wt-2*F: continue
            p=E_OUT(clamp((t-(wt-2*F))/(5*F))); paste_c(im,L,cx,cy,1.18-0.18*p,min(1,p*2),6*(1-p))
        a=np.array(im.convert('RGB'))
    else: a=shot(b,src,t)
    fi_=int(round(lt*FPS))
    if n in FLICKER_IN and fi_<4 and [1,0,1,1][fi_]: a=255-a
    caps=[c for c in C4.get(n,[]) if c.t0-6*F<=t<c.t1]
    im=rgba(a)
    for c in caps: c.draw_extras(im,t)
    for c in caps:
        if c.behind:
            c.draw_hero(im,t)
            if n=='12': fg=f12
            else: fg=src if n not in ('4',) else a; m=person_mask(fg)[...,None] if m is None else m
            arr=np.array(im.convert('RGB')).astype(np.float32); arr=arr*(1-m)+fg.astype(np.float32)*m
            im=rgba(arr.astype(np.uint8))
        elif n=='12':
            pass
    if n=='12' and not any(c.behind for c in caps):
        arr=np.array(im.convert('RGB')).astype(np.float32)*(1-m)+f12*m; im=rgba(arr.astype(np.uint8))
    for c in caps:
        if not c.behind: c.draw_hero(im,t)
        c.draw_setup(im,t)
    return finish(np.array(im.convert('RGB')),t)

if PREVIEW:
    for tp in PREVIEW:
        i=int(round(tp*FPS)); cap.set(cv2.CAP_PROP_POS_FRAMES,i); ok,f=cap.read()
        Image.fromarray(frame_v4(i,cv2.cvtColor(f,cv2.COLOR_BGR2RGB))).save(OUT+f'v4_preview_{tp:05.2f}.jpg',quality=90)
    sys.exit()

ff=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-',
    '-c:v','libx264','-preset','slow','-crf','15','-pix_fmt','yuv420p','-movflags','+faststart',OUT+'video_only_v4.mp4'],stdin=subprocess.PIPE)
t0=time.time(); cap.set(cv2.CAP_PROP_POS_FRAMES,0)
for i in range(N):
    ok,f=cap.read()
    if not ok: break
    ff.stdin.write(frame_v4(i,cv2.cvtColor(f,cv2.COLOR_BGR2RGB)).tobytes())
    if i%150==0: print(f'frame {i}/{N}  {time.time()-t0:.0f}s',flush=True)
ff.stdin.close(); ff.wait(); print('video done',time.time()-t0)
