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

# ---------------- paper turn-over (flip about the vertical axis with perspective; the back shows plain paper)
FLIPF=18
def flip(L,p,back):
    a=np.array(L).astype(np.float32); h,w=a.shape[:2]; th=math.pi*(1-p); c,s_=math.cos(th),math.sin(th)
    if abs(c)<0.03: return None
    D=2.2*max(w,h); pad=int(0.3*max(w,h)); OW,OH=w+2*pad,h+2*pad
    src=np.float32([[0,0],[w,0],[w,h],[0,h]]); dst=[]
    for (x,y) in src:
        X=(x-w/2)*c; Z=(x-w/2)*s_; k=D/(D+Z); dst.append([OW/2+X*k,OH/2+(y-h/2)*k])
    if c<0:
        b=np.zeros_like(a); b[...,:3]=back; b[...,3]=(a[...,3]>200)*255.0; a=b
    a[...,:3]*=0.62+0.38*abs(c)
    M=cv2.getPerspectiveTransform(src,np.float32(dst))
    out=cv2.warpPerspective(np.clip(a,0,255).astype(np.uint8),M,(OW,OH),flags=cv2.INTER_LINEAR)
    return Image.fromarray(out,'RGBA')
def paste_flip(im,L,cx,cy,t,st,back,sway=True):
    """paper turns over in 18 f: lifted toward camera (115 %), 160 px high and twisted 14 deg, it turns (ease-in-out)
    while it drops and untwists (ease-out); once landed it keeps a gentle idle sway (+-1.6 deg / 2.4 s)"""
    if t<st: return
    u=clamp((t-st)/(FLIPF*F))
    if u>=1:
        ang=0.0
        if sway:
            lt_=t-st-FLIPF*F; ang=1.6*math.sin(2*math.pi*lt_/2.4)*min(1.0,lt_/0.5)
        paste_c(im,L.rotate(ang,resample=Image.BICUBIC,expand=True) if abs(ang)>0.05 else L,cx,cy); return
    p=eio(u); d=E_OUT(u)
    Lf=flip(L,p,back)
    if Lf is None: return
    Lf=Lf.rotate(14*(1-d),resample=Image.BICUBIC,expand=True); paste_c(im,Lf,cx,cy-160*(1-d),1.15-0.15*d)
PAPER_FLIPS=[]

# ---------------- sticky note sticking onto the background (frames 10, 13)
# the note comes in from the camera side (130 % size, 70 px high, its loose bottom tilted 38 deg toward the viewer),
# the glued top edge touches down at 7 f (a 2 % press), then the bottom flaps down flat by 15 f (ease-out with a small
# bounce); a contact shadow tightens as it lands. Once stuck, its loose bottom edge lifts a few degrees now and then.
SAPP,SLAY=7,8
STICKS=[]
def tilt_bottom(L,th):
    a=np.array(L); h,w=a.shape[:2]
    if abs(th)<0.2: return L,0
    r=math.radians(th); D=2.6*max(w,h); k=D/(D-h*math.sin(r)); yb=h*math.cos(r)
    src=np.float32([[0,0],[w,0],[w,h],[0,h]]); pad=int(w*(k-1)/2)+4
    dst=np.float32([[pad,0],[pad+w,0],[pad+w/2+w*k/2,yb],[pad+w/2-w*k/2,yb]])
    out=cv2.warpPerspective(a,cv2.getPerspectiveTransform(src,dst),(w+2*pad,h),flags=cv2.INTER_LINEAR)
    out=out.astype(np.float32); out[...,:3]*=1.0+0.10*math.sin(r)           # lifted paper catches a little more light
    return Image.fromarray(np.clip(out,0,255).astype(np.uint8),'RGBA'),(h-yb)/2
def paste_stick(im,L,cx,cy,t,st,rot=0.0):
    if t<st: return
    e=(t-st)/F; sc,dy,th,lift=1.0,0.0,0.0,0.0
    if e<SAPP:
        q=E_OUT(e/SAPP); sc=1.30-0.30*q; dy=-70*(1-q); th=38; lift=1-q
    elif e<SAPP+SLAY:
        q=(e-SAPP)/SLAY; th=38*(1-back_out(q,1.4)); sc=1-0.02*math.sin(math.pi*min(1,q*2))
    else:
        lt_=(e-SAPP-SLAY)*F; th=3*max(0,math.sin(2*math.pi*lt_/2.2))**2      # idle: the loose bottom edge lifts slightly
    Lw,oy=tilt_bottom(L,max(th,-4))
    if lift>0.01:                                                              # floating: soft shadow far below the note
        sh=Image.new('RGBA',L.size,(0,0,0,0)); sh.putalpha(L.getchannel('A').point(lambda v:int(v*0.18*lift)))
        sh=sh.filter(ImageFilter.GaussianBlur(10+20*lift))
        if rot: sh=sh.rotate(rot,resample=Image.BICUBIC,expand=True)
        paste_c(im,sh,cx+30*lift,cy+50*lift,1.0+0.1*lift)
    if rot: Lw=Lw.rotate(rot,resample=Image.BICUBIC,expand=True)
    paste_c(im,Lw,cx,cy+dy,sc,clamp(e/1.5))                                    # warped note keeps its top edge in place

# ---------------- page turn-over from the TOP-LEFT corner (frames 4, 10, 13)
# the sheet lands face-down (plain paper, 6 f ease-out), then its top-left corner lifts and the page folds back
# diagonally; the fold line sweeps to the bottom-right over 28 f (ease-in-out) uncovering the design underneath.
# The flap (a strip up to 42 % of the diagonal wide, rolling up tight as it reaches the far corner) shows the back of the paper, shaded toward the fold, casts a soft
# shadow and rolls off the bottom-right corner.
CDROP,CURLF=6,28
CURLS=[]
def curl_layer(L,p,back):
    a=np.array(L).astype(np.float32); h,w=a.shape[:2]; pad=int(0.55*max(w,h))
    A=np.zeros((h+2*pad,w+2*pad,4),np.float32); A[pad:pad+h,pad:pad+w]=a
    m=(A[...,3]>200); cov=A.copy()
    cov[m,:3]=back
    if p<=0: return Image.fromarray(np.clip(cov,0,255).astype(np.uint8),'RGBA')
    if p>=1: return Image.fromarray(np.clip(A,0,255).astype(np.uint8),'RGBA')
    Y,X=np.mgrid[0:A.shape[0],0:A.shape[1]].astype(np.float32); r2=math.sqrt(2)
    proj=((X-pad)+(Y-pad))/r2; mp=(w+h)/r2; s=p*mp; WF=min(s,0.42*mp,1.3*(mp-s)+25)
    rev=(proj<s)[...,None]; out=np.where(rev,A,cov)
    out[...,:3]*=(1-0.30*np.exp(-np.clip(s-proj,0,None)/45)*rev[...,0])[...,None]     # crease shading on the uncovered side
    off=np.clip(proj-s,0,None)*r2
    lift=math.sin(math.pi*p)*0.10*np.clip(proj-s,0,None)          # the flap rises off the sheet: pushed up-left, more toward its tip
    fl=cv2.remap(m.astype(np.float32),X-off+lift,Y-off+lift,cv2.INTER_LINEAR,borderValue=0)*(proj>=s)*(proj<s+WF)   # flap = strip behind the fold; it rolls up tight into the far corner
    lo_=10+22*math.sin(math.pi*p); sh=cv2.GaussianBlur(cv2.warpAffine(fl,np.float32([[1,0,lo_],[0,1,lo_*1.5]]),fl.shape[::-1]),(0,0),10+10*math.sin(math.pi*p))*0.45*(1-fl)
    oa=out[...,3:]/255; na=sh[...,None]+oa*(1-sh[...,None])
    out[...,:3]=np.where(na>1e-4,out[...,:3]*oa*(1-sh[...,None])/np.maximum(na,1e-4),0); out[...,3:]=na*255
    k=np.clip((proj-s)/max(20,WF),0,1)                                         # flap: back of the paper, darker at the fold
    fc=np.array(back,np.float32)*1.06*(0.74+0.30*np.sqrt(k))[...,None]
    f3=fl[...,None]; oa=out[...,3:]/255; na=f3+oa*(1-f3)
    out[...,:3]=(fc*f3+out[...,:3]*oa*(1-f3))/np.maximum(na,1e-4); out[...,3:]=na*255
    return Image.fromarray(np.clip(out,0,255).astype(np.uint8),'RGBA')
def paste_curl(im,L,cx,cy,t,st,back,sway=True,rot=0.0):
    if t<st: return
    e=(t-st)/F; sc,al,ang=1.0,1.0,0.0
    if e<CDROP: q=E_OUT(e/CDROP); C=curl_layer(L,0,back); sc,al=1.07-0.07*q,clamp(e/2.5)
    elif e<CDROP+CURLF: C=curl_layer(L,eio((e-CDROP)/CURLF),back)
    else:
        C=L
        if sway: lt_=(e-CDROP-CURLF)*F; ang=1.6*math.sin(2*math.pi*lt_/2.4)*min(1.0,lt_/0.5)
    a_=rot+ang
    if abs(a_)>0.05: C=C.rotate(a_,resample=Image.BICUBIC,expand=True)
    paste_c(im,C,cx,cy,sc,al)

# ---------------- word styles
CREAM=(244,238,226)
SYNE_B=ttf('syne-latin-700-normal'); SYNE_R=ttf('syne-latin-400-normal')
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
    if style in ('syne_ink','syne_grey'):
        f_=SYNE_B if style=='syne_ink' else SYNE_R; col=(20,20,22,255) if style=='syne_ink' else (150,150,148,255)
        m=text_mask([w],f_,size,-0.045); L=Image.new('RGBA',m.size,(0,0,0,0)); L.paste(col,(0,0),m); return L
    if style=='heavy_w':   return extruded([w],HEAVY,size,face=(250,246,236),side=(14,40,22),depth=4,shadow=0.0,grain=6)
    raise ValueError(style)
GAPK={'syne_ink':0.24,'syne_grey':0.24,'heavy_w':0.3,'serif_c':0.26,'serif_d':0.26,'hand':0.22,'sans_w':0.22,'sans_wl':0.24}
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
def back_out(x,k=1.9):
    x=clamp(x)-1; return 1+(k+1)*x**3+k*x**2
def pop_over(t,st,frames=9):
    q=clamp((t-st)/(frames*F)); return 0.55+0.45*back_out(q,2.2), min(1,q*2.5)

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
    def _words(im,items,times,t,rise,frames,hero=False):
        # setup words: slide up + back-out pop 88 -> 104 -> 100 %; hero words: slide up + pop 62 -> 108 -> 100 % with a blur-in
        for (L,x,y),wt in zip(items,times):
            st=wt-6*F
            if t<st: continue
            p=prog(t,st,frames); q=clamp((t-st)/(10*F if hero else 8*F)); bo=back_out(q)
            sc=(0.62+0.38*bo) if hero else (0.88+0.12*bo)
            paste_c(im,L,x+L.width/2,y+L.height/2+rise*(1-p),sc,min(1,p*(1.8 if hero else 1.3)),(9 if hero else 4)*(1-E_OUT(q)))
    def draw_extras(s,im,t):
        for L,(x,y),ta,kind in s.extras:
            if t<ta: continue
            if kind=='wipe':
                p=eio((t-ta)/(10*F));
                if p<=0: continue
                c=L.crop((0,0,max(1,int(L.width*p)),L.height)); im.alpha_composite(c,(int(x),int(y)))
            else:
                sc,al=pop_over(t,ta)
                if kind=='breathe' and t>ta+9*F: sc*=1+0.03*math.sin(2*math.pi*(t-ta-9*F)/1.6)   # corner brackets breathe in/out
                paste_c(im,L,x+L.width/2,y+L.height/2,sc,al)
    def draw_setup(s,im,t):
        if not(s.canvas and s.canvas.get('setup_in')): s._words(im,s.sw,s.st,t,46,14)
    def draw_hero(s,im,t):
        if s.canvas:
            c=s.canvas
            if t<c['t']: return
            cv=c['bgf'](t) if c.get('bgf') else c['bg'].copy()
            if c.get('setup_in'): s._words(cv,s.sw,s.st,t,30,14)
            s._words(cv,s.hw,s.ht,t,40,18,True)
            if c.get('flip')=='curl': paste_curl(im,cv,c['cx'],c['cy'],t,c['t'],c['back'],rot=c.get('rot',0)); return
            if c.get('flip')=='stick': paste_stick(im,cv,c['cx'],c['cy'],t,c['t'],rot=c.get('rot',0)); return
            if c.get('rot'): cv=cv.rotate(c['rot'],resample=Image.BICUBIC,expand=True)
            if c.get('flip'): paste_flip(im,cv,c['cx'],c['cy'],t,c['t'],c['back'])
            else: sc,al=pop_over(t,c['t']); paste_c(im,cv,c['cx'],c['cy'],sc,al)
        else: s._words(im,s.hw,s.ht,t,70,18,True)

# ---------------- canvases
_YB={}
def yellow_box(w,h,phase=0.0):
    # dashed white border that crawls around the box ("marching ants", 28 px per 0.6 s)
    if (w,h) not in _YB:
        B_=Image.new('RGBA',(w,h),(0,0,0,0))
        sh=Image.new('RGBA',B_.size,(0,0,0,0)); ImageDraw.Draw(sh).rounded_rectangle((26,32,w-22,h-14),18,fill=(0,0,0,140)); B_.alpha_composite(sh.filter(ImageFilter.GaussianBlur(12)))
        ImageDraw.Draw(B_).rounded_rectangle((22,22,w-22,h-22),16,fill=(232,170,32,255)); _YB[(w,h)]=B_
    L=_YB[(w,h)].copy(); d=ImageDraw.Draw(L)
    x0,y0,x1,y1=10,10,w-10,h-10; per=2*((x1-x0)+(y1-y0)); dash=14
    def pt(u):
        u%=per
        if u<x1-x0: return (x0+u,y0)
        u-=x1-x0
        if u<y1-y0: return (x1,y0+u)
        u-=y1-y0
        if u<x1-x0: return (x1-u,y1)
        return (x0,y1-(u-(x1-x0)))
    u=phase%(2*dash)
    while u<per:
        a_,b_=u,min(u+dash,per); m_=[pt(a_+k*(b_-a_)/3) for k in range(4)]
        d.line(m_,fill=(255,255,255,230),width=3); u+=2*dash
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
b=B('1'); C4['1']=[Cap4(b['t0'],b['t1'],"but I've never heard of","the tie.",'serif_c','ext_cream',86,215,1330,330,behind=True)]
b=B('2a'); C4['2a']=[Cap4(b['t0'],b['t1'],"between sensitivity","and ADHD.",'serif_d','ext_ink',72,150,1400,1560)]
b=B('3'); yb=yellow_box(960,230)
C4['3']=[Cap4(b['t0'],b['t1'],"this is not being","talked about.",'serif_c','sans_w',84,104,1300,115,
              canvas=dict(bg=yb,bgf=lambda t:yellow_box(960,230,28*t/0.6),cx=W/2,cy=1440,t=None,padx=60))]
b=B('4'); C4['4']=[Cap4(b['t0'],b['t1'],"the most logical","place to start.",'serif_c','ext_cream',76,170,1440,1640,hero_lines=[2],
              extras=[(red_dash(860),(110,1790),(find('start.',8.0) or 9.0)+6*F,'wipe')])]
b=B('2b'); C4['2b']=[Cap4(b['t0'],b['t1'],"the link between","ADHD and sensitivity.",'serif_d','ext_ink',72,124,1380,1560,hero_lines=[2])]
b=B('5'); C4['5']=[Cap4(b['t0'],b['t1'],"ADHD, for","a long time",'serif_c','ext_cream',80,150,310,520)]
b=B('8'); C4['8']=[Cap4(20.6,22.05,"the name is","dumb.",'serif_c','ext_red',96,300,1300,250,behind=True),
                   Cap4(22.05,b['t1'],"","I hate it.",'serif_c','serif_c',96,190,1300,1330)]
b=B('9a'); C4['9a']=[Cap4(b['t0'],b['t1'],"not everybody presents with","those symptoms.",'serif_d','ext_ink',60,116,240,380)]
def green_scrap(w,h):
    tm_=torn_mask(w,h,inset=22,seed=11,rough=6); L=Image.new('RGBA',(w,h),(0,0,0,0))
    sh=Image.new('RGBA',(w,h),(0,0,0,0)); sh.paste((0,0,0,150),(6,12),tm_); L.alpha_composite(sh.filter(ImageFilter.GaussianBlur(10)))
    L.paste((244,240,228,255),(0,0),tm_)                                   # torn white paper edge
    inner_=tm_.filter(ImageFilter.MinFilter(11)); g=np.zeros((h,w,3),np.float32); g[...]=(26,92,52)
    g+=np.random.default_rng(3).normal(0,7,(h,w))[...,None]; G=Image.fromarray(np.clip(g,0,255).astype(np.uint8)).convert('RGBA')
    L.paste(G,(0,0),inner_); return L
b=B('9b'); gs=green_scrap(1000,220)
C4['9b']=[Cap4(b['t0'],b['t1'],"not everyone exhibits","attention deficit.",'serif_c','heavy_w',74,70,1360,105,
               canvas=dict(bg=gs,cx=W/2,cy=1500,t=None,padx=70,flip=True,back=(236,232,220)))]
b=B('10'); stk=blank_sticky((246,214,88),(440,400))
C4['10']=[Cap4(b['t0'],b['t1'],"sometimes people have","attention excess.",'serif_c','hand',70,100,1110,40+200,hero_lines=[1],
               canvas=dict(bg=stk,cx=310,cy=1420,t=None,rot=-5,padx=30,flip='stick',back=(214,186,74)),extras=[(brackets(520,620),(440,440),b['t0'],'breathe')])]
b=B('11'); C4['11']=[Cap4(b['t0'],b['t1'],"and hyperfocus in","certain areas.",'syne_ink','syne_grey',76,56,470,552)]
b=B('12'); C4['12']=[Cap4(b['t0'],b['t1'],"don't present as classically","hyperactive.",'serif_c','cond_cream',70,330,1480,400,
               hero_disp=['HYPER','ACTIVE.'],hero_lines=[1],behind=True)]
b=B('13'); C4['13']=[Cap4(36.65,39.55,"it's just a","",'serif_d','serif_d',80,10,330,0)]
b=B('14'); C4['14']=[Cap4(b['t0'],b['t1'],"and I","hate it.",'serif_c','serif_c',80,190,1250,1390)]
PAPER_FLIPS.append(round(C4['9b'][0].canvas['t'],3)); STICKS.append(round(C4['10'][0].canvas['t'],3))
print('v4 captions built')
# sound cues for the mix: each word is visible from wt-6F (its pop peaks ~4 f later); canvases and extras
SFX4=dict(setup=[],hero=[],canvas=[],extras=[])
for n_,cs in C4.items():
    for c in cs:
        SFX4['setup']+=[round(x-6*F+3*F,3) for x in c.st]; SFX4['hero']+=[[round(x-6*F+4*F,3),n_] for x in c.ht]
        if c.canvas: SFX4['canvas'].append([round(c.canvas['t'],3),n_,str(c.canvas.get('flip',''))])
        for L_,_,ta,kind in c.extras: SFX4['extras'].append([round(ta,3),n_,kind])
json.dump(SFX4,open(OUT+'sfx_v4_cues.json','w'),indent=0)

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
_ys,_xs=np.where(EDGE4[...,0]>0.01); BB4=(_xs.min(),_ys.min(),_xs.max()+1,_ys.max()+1)
T4=B('4')['t0']; CURLS.append(T4)
def shot4(src,t=99):
    ph=cv2.warpAffine(src,MS,(W,H),borderMode=cv2.BORDER_REFLECT).astype(np.float32)
    p=E_OUT(clamp((t-T4)/(CDROP*F)))
    if t<T4+(CDROP+CURLF)*F:                        # the torn paper lands face-down, then turns over from its top-left corner
        x0,y0,x1,y1=BB4; rgb=np.array([250,246,236],np.float32)*(1-IN4)+ph*IN4
        L=np.concatenate([rgb,EDGE4*255],-1)[y0:y1,x0:x1]
        im=rgba(np.clip(WOOD*(1-0.65*SH4*p),0,255).astype(np.uint8))
        paste_curl(im,Image.fromarray(np.clip(L,0,255).astype(np.uint8),'RGBA'),(x0+x1)/2,(y0+y1)/2,t,T4,(232,226,212),sway=False)
        return np.array(im.convert('RGB'))
    return np.clip(BASE4*(1-IN4)+ph*IN4,0,255).astype(np.uint8)

# ---------------- 12: speaker over solid red, scaled down so the word sits above the head
SC12=0.82; OX12,OY12=int(W*(1-SC12)/2),H-int(H*SC12)
RAYS12=np.zeros((2400,2400,3),np.uint8); RAYS12[...]=(196,58,40)
_ry,_rx=np.mgrid[0:2400,0:2400]; _ang=(np.arctan2(_ry-1200,_rx-1200)+math.pi)/(2*math.pi)*20
RAYS12[(_ang.astype(int)%2)==1]=(178,44,30); del _ry,_rx,_ang
def rays12(t):
    # 20 rays turning 5 deg/s around a point above the head (where HYPER/ACTIVE sits)
    M=cv2.getRotationMatrix2D((1200,1200),-5*(t-B('12')['t0']),1.0); M[:,2]+=np.array([W/2-1200,420-1200])
    return cv2.warpAffine(RAYS12,M,(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
def shot12(src,t=0):
    m0=person_mask(src); f=np.zeros_like(src); m=np.zeros((H,W),np.float32); ws,hs=int(W*SC12),int(H*SC12)
    f[OY12:,OX12:OX12+ws]=cv2.resize(src,(ws,hs),interpolation=cv2.INTER_AREA); m[OY12:,OX12:OX12+ws]=cv2.resize(m0,(ws,hs))
    bg=rays12(t)
    return f,m[...,None],bg

# ---------------- 13: sticky notes slap on, one per spoken word
NOTES=[]
for w_,col,rot,(cx,cy),fs in [("misleading",(246,214,88),-6,(330,700),104),("confusing",(140,214,170),5,(740,1000),104),("dumb.",(244,150,170),-3,(470,1380),150)]:
    NOTES.append((sticky(w_,col=col,size=(470,400) if w_=='dumb.' else (440,360),rot=rot,fs=fs),(cx,cy)))

BACKS=[(214,186,74),(118,186,146),(214,128,148)]
NOTE_ST=[None if wt is None else wt-SAPP*F for wt in ST_T]   # each note's top edge touches down on its word
STICKS+=[round(x,3) for x in NOTE_ST if x is not None]
json.dump(sorted(PAPER_FLIPS),open(OUT+'paper_flips.json','w')); json.dump(sorted(CURLS),open(OUT+'paper_curls.json','w')); json.dump(sorted(STICKS),open(OUT+'sticky_sticks.json','w'))

# ---------------- 11: hyperfocus bar chart in the reference's style (white card, faint ring, two tall yellow bars, tag labels)
BG11=Image.new('RGBA',(W,H),(247,247,245,255)); _d=ImageDraw.Draw(BG11)
_d.ellipse((-40-560,180-560,-40+560,180+560),outline=(236,236,234,255),width=130)
_d.ellipse((1180-470,1760-470,1180+470,1760+470),outline=(241,241,239,255),width=90)
BG11=BG11.filter(ImageFilter.GaussianBlur(2)); _d=ImageDraw.Draw(BG11)
# Animation from the premium-short-form-editor skill (animation_library §4, Bars + Chip):
#   bars move one per spoken item over 10 f with the house ease-out cubic-bezier(.16,1,.3,1);
#   tags pop 0 -> 110 -> 100 % over 6 f; idle bob +-6 px / 2 s once landed; one accent only (theme amber).
# Story: Chores starts high and Drawing low; on "hyperfocus" (4 f lead) Drawing rises while Chores goes down.
T11=B('11')['t0']; FH=(find('hyperfocus',30.6) or 31.24)-T11; FS=max(17,FH*FPS-4)  # swap start frame (after both bars have landed)
MAXH=1120                                                                       # bar height at value 1.0
SWAPF=30                                                                        # the see-saw takes a full second
BARS=[dict(x0=300,x1=495,tag='Chores',side='L',col0=(247,196,128),col1=(252,236,208),keys=[(0,0,0.70,14),(FS,0.70,0.18,SWAPF)]),
      dict(x0=535,x1=730,tag='Drawing',side='R',col0=(245,167,58),col1=(250,214,160),keys=[(3,0,0.30,14),(FS,0.30,0.95,SWAPF)])]
TAG_T=[12,15]                                                                   # tags pop as each bar lands
for b_ in BARS: _d.rounded_rectangle((b_['x0'],H-MAXH-30,b_['x1'],H+30),12,fill=(238,236,232,255))
TAGF=ImageFont.truetype(ttf('inter-latin-700-normal'),40)
def tag_layer(txt,col):
    w_=int(ImageDraw.Draw(Image.new('L',(1,1))).textlength(txt,font=TAGF))+40; L=Image.new('RGBA',(w_,62),(0,0,0,0)); d=ImageDraw.Draw(L)
    d.rounded_rectangle((0,0,w_-1,61),8,fill=col+(255,)); d.text((20,6),txt,font=TAGF,fill=(255,250,242,255)); return L
for b_ in BARS:
    g=np.linspace(0,1,MAXH)[:,None,None]; grad=(1-g)*np.array(b_['col0'])+g*np.array(b_['col1'])
    b_['grad']=np.broadcast_to(grad,(MAXH,b_['x1']-b_['x0'],3)).astype(np.uint8); b_['tagL']=tag_layer(b_['tag'],DEEP)
def bar_val(b_,f):
    v=0.0
    for f0,a_,z_,n_ in b_['keys']:
        if f>=f0: v=a_+(z_-a_)*(E_OUT(clamp((f-f0)/n_)) if n_<20 else eio(clamp((f-f0)/n_)))
    return v
def chip_pop(f,f0):
    q=(f-f0)
    if q<0: return 0.0,0.0
    sc=1.10*E_OUT(q/4) if q<4 else (1.10-0.10*eoq((q-4)/2) if q<6 else 1.0)
    return sc,clamp(q/3)
def shot11(t):
    f=(t-T11)/F; im=BG11.copy(); d=ImageDraw.Draw(im)
    for k,b_ in enumerate(BARS):
        v=bar_val(b_,f)
        if v<=0.002: continue
        cur=max(2,int(MAXH*v)); y=H-cur
        bar=Image.fromarray(b_['grad'][:cur]).convert('RGBA'); m=Image.new('L',bar.size,0); ImageDraw.Draw(m).rounded_rectangle((0,0,bar.width-1,cur+20),12,fill=255)
        im.paste(bar,(b_['x0'],y),m)
        sc,al=chip_pop(f,TAG_T[k])
        if al>0:
            L=tag_layer(f"{b_['tag']}  {int(round(v*100))}%",DEEP); bob=6*math.sin(2*math.pi*(f-TAG_T[k]-6)/60) if f>TAG_T[k]+6 else 0
            ty=y+30+bob
            if b_['side']=='L': ex=b_['x0']; tx=ex-34-L.width/2
            else: ex=b_['x1']; tx=ex+34+L.width/2
            d.line((min(ex,tx),ty,max(ex,tx),ty),fill=DEEP+(int(255*al),),width=3)
            d.ellipse((ex-10,ty-10,ex+10,ty+10),fill=(255,255,255,255),outline=DEEP+(255,),width=4)
            paste_c(im,L,tx,ty,sc,al)
    return np.array(im.convert('RGB'))
json.dump(dict(t0=T11,bars_in=[T11,T11+3*F],tags=[T11+TAG_T[0]*F,T11+TAG_T[1]*F],swap=T11+FS*F),open(OUT+'chart11_cues.json','w'))

# ---------------- 9a "those symptoms": light grade after the user's reference (halo-over-crowd reel frame)
# B&W everywhere except a big saturated yellow halo; the backdrop is a light grey lit by a soft spotlight that falls
# off to darker grey at the top and sides; the speaker is lit and tinted yellow by the halo; the crowd is crushed
# (high contrast, darker toward the bottom); heavier grain and a few thin RGB glitch streaks across the shoulders.
HC9=(535,785)                                                    # halo centre: on the speaker's head
_d9=np.sqrt((_xx-HC9[0])**2+(_yy-HC9[1])**2).astype(np.float32)
SPOT9=((0.98+0.42*np.exp(-(_d9/650)**2))*(1-0.30*np.clip(((np.abs(_xx-W/2)/(W/2))**2+((H*0.75-_yy).clip(0)/(H*0.75))**2)-0.55,0,1)))[...,None]  # backdrop exposure: bright behind the head, darker top/sides
SPOT9=SPOT9*(1-0.45*np.clip((_yy-1450)/470,0,1))[...,None]               # floor under the crowd falls into shadow
HALO9=np.clip(1.0-((_d9-120)/95).clip(0,None),0,1)**1.6          # solid core ~120 px, soft 95 px edge
HALO9=(0.85*HALO9+0.35*np.exp(-(_d9/260)**2))[...,None]           # plus a wide soft bloom
HCOL9=np.array([255,214,64],np.float32)
CROWD_SH9=np.clip(1.0-0.62*((_yy-830)/(H-830)).clip(0,1)**0.7,0,1)[...,None]   # crowd darkens toward the bottom
def _gray(a): g=a[...,0]*0.30+a[...,1]*0.59+a[...,2]*0.11; return np.repeat(g[...,None],3,-1)
def _contrast(a,k,pivot=128.0): return (a-pivot)*k+pivot
def shot9a(t,lt):
    p=E_OUT((lt-3*F)/(30*F)); d=int(round(380*(1-p)))
    f=(lt-33*F)/F; hk=0.0
    if f>=0:
        seq=[0,.5,1,1,.5,0,0,.5,1,1,.5,0,0,.5,1]                  # the halo flicks twice, then stays (board note)
        hk=seq[int(f)] if f<len(seq) else 1.0
    bg=_contrast(_gray(L9A['bg']),1.12,140)*SPOT9                 # light-grey backdrop under a soft spotlight
    h_=HALO9*hk; bg=bg*(1-h_)+HCOL9*h_                           # saturated yellow halo behind the head
    out=bg
    if d<H:                                                      # speaker: B&W, lit, and tinted by the halo
        sp=np.array(L9A['spk']).astype(np.float32); sp_=np.zeros_like(sp); sp_[d:]=sp[:H-d]
        rgb=_contrast(_gray(sp_[...,:3]),1.18,120)*1.05; ta=(0.55*HALO9*hk)
        rgb=rgb*(1-ta)+rgb*np.array([1.18,1.02,0.55],np.float32)*ta   # yellow light falling on the face
        a_=sp_[...,3:]/255; out=out*(1-a_)+rgb*a_
    cr=np.array(L9A['crowd']).astype(np.float32); a_=cr[...,3:]/255
    crgb=_contrast(_gray(cr[...,:3]),1.28,112)*0.98*CROWD_SH9    # crowd: crushed shadows, darker toward the bottom
    out=out*(1-a_)+np.clip(crgb,0,255)*a_
    rng_=np.random.default_rng(int(t*30)+900)                    # heavier grain
    out=out+rng_.normal(0,7.5,(H,W))[...,None]
    if int(t*30)%5!=3:                                           # thin RGB glitch streaks across the shoulders (they flicker)
        for k_ in range(3):
            y0=int(rng_.integers(900,1240)); hh=int(rng_.integers(2,5)); x0=int(rng_.integers(0,500)); x1=x0+int(rng_.integers(250,620))
            sl=out[y0:y0+hh,x0:x1].copy(); sh_=int(rng_.integers(8,22))
            out[y0:y0+hh,x0:x1,0]=np.roll(sl[...,0],sh_,1)+40; out[y0:y0+hh,x0:x1,2]=np.roll(sl[...,2],-sh_,1)+40
    return np.clip(out,0,255).astype(np.uint8)

def frame_v4(i,src):
    t=i/FPS; b=beat_at(t); n=b['n']; lt=t-b['t0']
    m=None
    if n=='4': a=shot4(src,t)
    elif n=='12': f12,m,bg12=shot12(src,t); a=bg12
    elif n=='11': a=shot11(t)
    elif n=='9a': a=shot9a(t,lt)
    elif n=='13':
        im=rgba(PAPER)
        for k_,((L,(cx,cy)),st_) in enumerate(zip(NOTES,NOTE_ST)):
            if st_ is None: continue
            paste_stick(im,L,cx,cy,t,st_)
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
