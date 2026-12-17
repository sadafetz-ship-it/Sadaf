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
from PIL import ImageChops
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
def paper_note(lines,col,size=(240,220),rot=0.0,fs=60,seed=0,curl=True,tape=True):
    """a thin paper sticky note (user: 'paper vibes, not cards'): matte paper with fibre texture and faint wrinkle shading,
    muted colour, a soft light falloff, a lifted bottom-right corner, translucent tape on top, a thin close shadow"""
    w,h=size; M=40; Wd,Hd=w+2*M,h+2*M; rng_=np.random.default_rng(seed)
    p_=np.zeros((h,w,3),np.float32); p_[...]=col
    wr=cv2.GaussianBlur(rng_.normal(0,1,(h,w)).astype(np.float32),(0,0),14); wr/=np.abs(wr).max()+1e-6
    p_*=(1+0.05*wr)[...,None]                                                   # faint wrinkles
    p_*=np.linspace(1.04,0.93,h)[:,None,None]*np.linspace(0.98,1.02,w)[None,:,None]   # soft light falloff
    p_+=rng_.normal(0,3.2,(h,w))[...,None]+cv2.GaussianBlur(rng_.normal(0,6,(h,w)).astype(np.float32),(0,0),0.8)[...,None]  # fibres
    a_=np.ones((h,w),np.float32)
    ey=np.clip(rng_.normal(0,0.6,h).cumsum()*0.2,-1.5,1.5); ex=np.clip(rng_.normal(0,0.6,w).cumsum()*0.2,-1.5,1.5)
    X,Y=np.meshgrid(np.arange(w),np.arange(h)); a_[(X<1+ey[:,None]*0)|(X>w-2+ey[:,None])]=0; a_[(Y>h-2+ex[None,:])]=0   # slightly uneven cut edges
    c=int(min(w,h)*0.26)
    if curl:                                                                    # bottom-right corner lifts off the surface
        d_=(X-(w-c))+(Y-(h-c)); a_[d_>c]=0
        under=(d_>c*0.35)&(d_<=c)
        g=np.clip((d_-c*0.35)/(c*0.65),0,1)
        p_[under]=p_[under]*(0.86+0.22*g[under])[...,None]                     # curl underside catches light toward the tip
    pa=np.concatenate([np.clip(p_,0,255),a_[...,None]*255],-1).astype(np.uint8)
    P=Image.fromarray(pa,'RGBA')
    m=text_mask(lines,HAND,fs,0.0,0.92); ink=Image.new('RGBA',m.size,(0,0,0,0)); ink.paste((30,30,36,228),(0,0),m)
    P.alpha_composite(ink,((w-m.width)//2,(h-m.height)//2+6))
    L=Image.new('RGBA',(Wd,Hd),(0,0,0,0))
    sa=Image.new('L',(Wd,Hd),0); sa.paste(P.getchannel('A'),(M+2,M+4)); sh1=sa.filter(ImageFilter.GaussianBlur(3)).point(lambda v:int(v*0.32))
    sb=Image.new('L',(Wd,Hd),0); sb.paste(P.getchannel('A'),(M+6,M+12)); sh2=sb.filter(ImageFilter.GaussianBlur(12)).point(lambda v:int(v*0.20))
    if curl:                                                                    # darker shadow under the lifted corner
        cc=Image.new('L',(Wd,Hd),0); ImageDraw.Draw(cc).polygon([(M+w-c+4,M+h+6),(M+w+6,M+h-c+4),(M+w+10,M+h+10)],fill=150); sh2=ImageChops.lighter(sh2,cc.filter(ImageFilter.GaussianBlur(8)))
    blk=Image.new('RGBA',(Wd,Hd),(0,0,0,255)); S_=Image.new('RGBA',(Wd,Hd),(0,0,0,0)); S_.paste(blk,(0,0),ImageChops.lighter(sh1,sh2)); L.alpha_composite(S_)
    L.alpha_composite(P,(M,M))
    if tape:                                                                    # translucent tape with zig-zag ends
        tw,th_=int(w*0.34),34; T_=Image.new('RGBA',(tw,th_),(0,0,0,0)); dT=ImageDraw.Draw(T_)
        poly=[(0,0)]+[(tw,0)]+[(tw-(4 if k%2 else 0),k*th_/6) for k in range(7)]+[((4 if k%2 else 0),th_-k*th_/6) for k in range(7)]
        dT.polygon([(x,y) for x,y in poly],fill=(238,236,228,165))
        ta=np.array(T_).astype(np.float32); ta[...,:3]+=rng_.normal(0,4,ta.shape[:2])[...,None]; ta[:5,:,:3]+=14; T_=Image.fromarray(np.clip(ta,0,255).astype(np.uint8),'RGBA')
        T_=T_.rotate(float(rng_.uniform(-6,6)),resample=Image.BICUBIC,expand=True); L.alpha_composite(T_,(M+w//2-T_.width//2,M-T_.height//2+2))
    return L.rotate(rot,resample=Image.BICUBIC,expand=True)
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
b=B('8'); C4['8']=[Cap4(21.0,22.05,"the name is","dumb.",'serif_c','ext_red',96,300,1300,250,behind=True),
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
b=B('10'); C4['10']=[Cap4(b['t0'],b['t1'],"sometimes people have","attention excess.",'serif_c','hand',70,100,1110,240)]
C4['10'][0].hidden=True          # 10 draws its words on the CRT screen (shot10); this Cap4 only supplies the word times
b=B('11'); C4['11']=[Cap4(b['t0'],b['t1'],"and hyperfocus in","certain areas.",'syne_ink','syne_grey',76,56,470,552)]
b=B('12'); C4['12']=[Cap4(b['t0'],b['t1'],"don't present as classically","hyperactive.",'serif_c','cond_cream',70,330,1480,400,
               hero_disp=['HYPER','ACTIVE.'],hero_lines=[1],behind=True)]
b=B('13'); C4['13']=[Cap4(36.65,39.55,"it's just a","",'serif_c','serif_c',80,10,1480,0)]
b=B('14'); C4['14']=[Cap4(b['t0'],b['t1'],"and I","hate it.",'serif_c','serif_c',80,190,1250,1390)]
PAPER_FLIPS.append(round(C4['9b'][0].canvas['t'],3))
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
# 13: the user's reference: three paper notes taped along the bottom of a monitor at night, sticking on one per word
PL13=np.array(Image.open(A+'generated/13_monitor_desk.png').convert('RGB').resize((W,H),Image.LANCZOS))
NOTES=[]
for w_,col,rot,(cx,cy),fs in [("misleading",(206,204,200),-3,(190,820),66),("confusing",(156,194,182),2,(540,812),68),("dumb.",(198,188,176),-2,(890,818),92)]:
    NOTES.append((paper_note([w_],col,(300,250),rot,fs,sum(map(ord,w_))),(cx,cy)))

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

# ---------------- 10: retro CRT on a messy desk (user's reference); the words are written on the screen
# The screen switches on at the cut (a bright line opens to full height in 6 f), the setup words flicker on one by one
# in white, ATTENTION / EXCESS. slam in big and cream-yellow on the spoken words, an orange hand-drawn swoosh draws
# under EXCESS.; four sticky notes stick onto the monitor. CRT look: glow, RGB fringing, scanlines, slight flicker.
# The woman's head stays in front of the screen (u2net matte of the plate).
PL10=np.array(Image.open(A+'generated/10_crt_desk.png').convert('RGB').resize((W,H),Image.LANCZOS))
SCR10=(262,549,816,948)                                          # screen rectangle on the 1080x1920 plate
_pm=person_mask(PL10); _sm=np.zeros((H,W),np.float32); x0_,y0_,x1_,y1_=SCR10; _sm[y0_:y1_,x0_:x1_]=1
_sm=cv2.GaussianBlur(_sm,(0,0),3); SMASK10=(_sm*(1-_pm))[...,None]
SCAN10=np.ones((H,1,1),np.float32); SCAN10[::4]=0.72; SCAN10[1::4]=0.9
T10=B('10')['t0']; C10=C4['10'][0]
def scr_word(w,size,col):
    m=text_mask([w],HEAVY,size,0.0); L=Image.new('RGBA',m.size,(0,0,0,0)); L.paste(col+(255,),(0,0),m); return L
def fit_size(words,start,maxw):
    sz=start
    while sz>20:
        tot=sum(scr_word(w,sz,(255,255,255)).width for w in words)+(len(words)-1)*sz*0.18
        if tot<=maxw: return sz
        sz-=2
    return sz
SW10=[w.upper() for w in "sometimes people have".split()]; HW10=['ATTENTION','EXCESS.']
_ss=fit_size(SW10,46,500); _hs=fit_size(['ATTENTION'],110,505)
def _row(words,size,col,cy):
    Ls=[scr_word(w,size,col) for w in words]; gap=size*0.18; tw=sum(L.width for L in Ls)+gap*(len(Ls)-1); x=539-tw/2; out=[]
    for L in Ls: out.append((L,x,cy-L.height/2)); x+=L.width+gap
    return out
ROWS10=_row(SW10,_ss,(250,248,240),600)+_row(['ATTENTION'],_hs,(248,236,170),668)+_row(['EXCESS.'],_hs,(248,236,170),762)
TIMES10=list(C10.st)+list(C10.ht)
SWOOSH10=Image.new('RGBA',(460,60),(0,0,0,0)); _d=ImageDraw.Draw(SWOOSH10)
_pts=[(8+444*k/40,34+10*math.sin(math.pi*k/40)-14*(k/40)**3) for k in range(41)]
_d.line(_pts,fill=(232,126,40,255),width=7,joint='curve')
NOTES10=[(paper_note(['Deep','dive'],(236,212,120),(220,200),-6,58,1),(160,720),28.45),
         (paper_note(['Side','quest'],(168,206,214),(220,200),4,58,2),(170,1010),28.75),
         (paper_note(['10 tabs','open'],(228,150,170),(220,200),5,54,3),(920,700),29.55),
         (paper_note(['New','hobby'],(236,212,120),(220,200),-4,58,4),(915,1000),29.85)]
for _,_,tn in NOTES10: STICKS.append(round(tn-SAPP*F,3))
json.dump(sorted(STICKS),open(OUT+'sticky_sticks.json','w'))
def shot10(t):
    lt=t-T10; out=PL10.astype(np.float32)
    on=clamp(lt/(6*F))                                           # power-on: a bright line opens to full height
    scr=Image.new('RGBA',(W,H),(0,0,0,0))
    for (L,x,y),wt in zip(ROWS10,TIMES10):
        st=wt-2*F
        if t<st: continue
        q=(t-st)/F; hero=L.height>60
        al=[0.0,1.0,0.3,1.0][int(q)] if q<4 else 1.0             # CRT flicker on
        sc=(1.18-0.18*E_OUT(q/6)) if hero else 1.0               # hero words slam in from 118 %
        paste_c(scr,L,x+L.width/2,y+L.height/2,sc,al)
    ts_=C10.ht[-1]+4*F if C10.ht else 99
    if t>ts_:                                                    # orange swoosh draws under EXCESS.
        pw=eio(clamp((t-ts_)/(8*F))); c=SWOOSH10.crop((0,0,max(1,int(SWOOSH10.width*pw)),SWOOSH10.height)); scr.alpha_composite(c,(310,800))
    a=np.array(scr).astype(np.float32); rgb=a[...,:3]*(a[...,3:]/255)
    glow=cv2.GaussianBlur(rgb,(0,0),9)*0.9+cv2.GaussianBlur(rgb,(0,0),26)*0.5
    fr=np.zeros_like(rgb); fr[...,0]=np.roll(rgb[...,0],4,1); fr[...,1]=rgb[...,1]; fr[...,2]=np.roll(rgb[...,2],-4,1)   # RGB fringing
    lum=(fr+glow)*SCAN10*(0.96+0.04*math.sin(t*61.0))            # scanlines + mains flicker
    base=np.full_like(rgb,10.0)+np.array([4,10,8],np.float32)*on # screen black lifts to a faint green-grey when on
    hh=(SCR10[3]-SCR10[1])*on; cy=(SCR10[1]+SCR10[3])/2
    band=((np.abs(_yy-cy)<=hh/2+1).astype(np.float32))[...,None]
    if on<1: lum=lum*0+np.array([235,240,235],np.float32)*(1-on)**0.5*band   # the power-on line itself
    scrimg=(base+lum)*band
    out=out*(1-SMASK10)+np.clip(scrimg,0,255)*SMASK10 if lt>=0 else out
    im=rgba(np.clip(out,0,255).astype(np.uint8))
    for L,(cx,cy),tn in NOTES10: paste_stick(im,L,cx,cy,t,tn-SAPP*F)
    return np.array(im.convert('RGB'))

# ---------------- frame 7: ADHD full form. Each piece lands on its word, then a dashed connector draws out
# to the full word in a corner (ref: glowing dashed L-curve ending into the text, markup_9101515467105558371.jpg)
B('7')['t1']=21.0; B('8')['t0']=21.0          # hold 7 through "Disorder," (20.40-20.92); "the name" starts ~21.3
INK7=(58,36,24); ACC7=(196,118,66)
def _bez(P0,P1,P2,P3,n=500):
    u=np.linspace(0,1,n)[:,None]; P=[np.array(p_,np.float32) for p_ in (P0,P1,P2,P3)]
    pts=(1-u)**3*P[0]+3*(1-u)**2*u*P[1]+3*(1-u)*u**2*P[2]+u**3*P[3]
    seg=np.r_[0,np.cumsum(np.hypot(*np.diff(pts,axis=0).T))]; return pts,seg
def word7(w,size,maxw):
    d=ImageDraw.Draw(Image.new('L',(1,1)))
    while True:
        f=ImageFont.truetype(XB,size); tr=-0.03*size
        if tw(d,w,f,tr)<=maxw or size<60: break
        size-=4
    L=Image.new('RGBA',(int(tw(d,w,f,tr))+60,int(size*1.45)),(0,0,0,0)); dd=ImageDraw.Draw(L)
    tdraw(dd,20,8,w[0],f,ACC7+(255,),tr); x1=20+tw(d,w[0],f,tr)+tr
    tdraw(dd,x1,8,w[1:],f,INK7+(255,),tr)
    return L.crop(L.getbbox())
LINES7=[]
_bb=[]
for i in range(4):
    L=Image.new('RGBA',(W,H),(0,0,0,0)); RS.puzzle(L,W/2,1170,250,4,"ADHD",only=i); _bb.append(L.getbbox())
#            piece  side  corner x  end y   word            text anchor
DY7=-110                                     # puzzle sits 110 px higher so the S-curves have room
SPEC7=[(0,-1,130, 540,"Attention",   'bl'),
       (1, 1,950, 350,"Deficit",     'br'),
       (2,-1,130,1520,"Hyperactivity",'tl'),
       (3, 1,950,1690,"Disorder",    'tr')]
for (pi,sd,xc,ye,wd,an) in SPEC7:
    x0,y0,x1,y1=_bb[pi]; y0+=DY7; y1+=DY7; cxp=(x0+x1)/2; top=pi<2
    # S-curve: leaves the piece straight up (top row) / down (bottom row), bends once each way, arrives straight under/over its word
    P0=(cxp+(-30 if sd<0 else 30), y0-14 if top else y1+14); xe=170 if sd<0 else W-150; P3=(xe,ye)
    ym=(P0[1]+P3[1])/2; pts,seg=_bez(P0,(P0[0],ym),(xe,ym),P3); cyp=P0[1]
    WL=word7(wd,118,W-260)
    if an=='bl': pos=(70,ye-22-WL.size[1])
    elif an=='br': pos=(W-70-WL.size[0],ye-22-WL.size[1])
    elif an=='tl': pos=(70,ye+22)
    else: pos=(W-70-WL.size[0],ye+22)
    wt=find(wd,18.4) if wd!='Disorder' else (find('Disorder,',18.4) or 20.4)
    LINES7.append(dict(pts=pts,seg=seg,word=WL,pos=pos,wt=wt,up=ye<cyp))
def dashes7(d,pts,seg,upto,col,w,phase=0.0,DL=24,GP=15):
    k=phase
    while k<upto:
        a,b_=k,min(k+DL,upto)
        if b_>a+1:
            i0,i1=np.searchsorted(seg,[a,b_]); sub=pts[i0:max(i1,i0+2)]
            d.line([tuple(p_) for p_ in sub],fill=col,width=w,joint='curve')
            for e_ in (sub[0],sub[-1]): d.ellipse([e_[0]-w/2,e_[1]-w/2,e_[0]+w/2,e_[1]+w/2],fill=col)
        k+=DL+GP
def shot7(t):
    lt=t-18.4; im=BG7.copy(); bob=6*math.sin(2*math.pi*lt/2.0)
    SIDES=[(-900,0,-25),(0,-1100,20),(0,1100,-20),(900,0,25)]
    G=Image.new('RGBA',(W,H),(0,0,0,0)); Ln=Image.new('RGBA',(W,H),(0,0,0,0))
    dg=ImageDraw.Draw(G); dl=ImageDraw.Draw(Ln); words=[]
    for i,(L,(cx,cy)) in enumerate(PIECES):
        D=LINES7[i]; wt=D['wt']
        if wt is None: continue
        st=wt-7*F
        if t<st: continue
        p=E_OUT((t-st)/(7*F)); ox,oy,rot=SIDES[i]; bl=6*(1-p) if p<0.95 else 0
        Lr=L.rotate(rot*(1-p),resample=Image.BICUBIC,expand=True) if p<0.999 else L
        paste_c(im,Lr,cx+ox*(1-p),cy+DY7+oy*(1-p)+bob,1.0,min(1,p*3),bl)
        q=eio(clamp((t-(wt-1*F))/(10*F)))                     # connector draws on over 10 f from the landing
        if q>0:
            tot=D['seg'][-1]; upto=tot*q; ph=-((t*60)%39)      # dashes crawl slowly toward the word
            dashes7(dg,D['pts'],D['seg'],upto,ACC7+(150,),15,ph)
            dashes7(dl,D['pts'],D['seg'],upto,ACC7+(255,),7,ph)
            if q<1:                                            # bright tip while drawing
                e_=D['pts'][np.searchsorted(D['seg'],upto)-1]; dl.ellipse([e_[0]-7,e_[1]-7,e_[0]+7,e_[1]+7],fill=(255,240,220,255))
        r=clamp((t-(wt+6*F))/(8*F))                            # word blur-ins at the line end
        if r>0: words.append((D,r))
    im.alpha_composite(G.filter(ImageFilter.GaussianBlur(7))); im.alpha_composite(Ln)
    for D,r in words:
        p=E_OUT(r); WL=D['word']; x,y=D['pos']; dy=(1-p)*(26 if D['up'] else -26)
        paste_c(im,WL,x+WL.size[0]/2,y+WL.size[1]/2+dy,0.94+0.06*p,min(1,p*1.6),8*(1-p))
    return np.array(im.convert('RGB'))
print('frame 7 connectors ready')

# ---------------- 12 (v5): the user's NVIDIA reference - dark wood board, speaker in a torn-paper photo bottom-left,
# small light setup line, big white HYPER/ACTIVE. tilted, a red dashed zig-zag slash draws across it ("don't present as")
from cine_look import torn_mask
_r=np.random.default_rng(12)
def _fbm(sh,oc=5,s0=8):
    out=np.zeros(sh,np.float32); a=1.0
    for o in range(oc):
        g=_r.normal(0,1,(s0*2**o+1,s0*2**o+1)).astype(np.float32); out+=a*cv2.resize(g,sh[::-1],interpolation=cv2.INTER_CUBIC); a*=0.5
    return out
_yy12,_xx12=np.mgrid[0:H,0:W].astype(np.float32)
def _aniso(gx,gy,sd):                                                 # noise stretched along the grain (vertical)
    g=np.random.default_rng(sd).normal(0,1,(gy,gx)).astype(np.float32); return cv2.resize(g,(W,H),interpolation=cv2.INTER_CUBIC)
_kx,_ky=860,1520; _dx=_xx12-_kx; _dy=(_yy12-_ky)*0.55; _rr=np.hypot(_dx,_dy); _kn=np.exp(-(_rr/150)**2)
_flow=np.exp(-(_rr/330)**2)*np.sign(_dx)*np.clip(330-np.abs(_dx),0,None)*0.55   # grain bends round the knot
_u=_xx12+_aniso(6,5,1)*40+_aniso(20,8,2)*9+_flow
_fine=np.sin(_u/3.1)*0.25+np.sin(_u/7.3+_aniso(40,6,3)*2)*0.35         # fine fibre lines
_band=np.sin(_u/38.0+_aniso(8,4,4)*1.5)                                # wider growth bands
_fib=_aniso(540,30,5)*0.5+_aniso(270,16,6)*0.5                         # streaky fibres
_ring=np.sin(_rr/7.5)*np.exp(-(_rr/120)**2)
_lum=0.50+0.07*_fine+0.10*_band+0.08*_fib+0.10*_ring-0.18*np.exp(-(_rr/55)**2)
_seam=np.exp(-((np.abs(((_xx12+_aniso(3,3,7)*6)%360)-180)-180)/2.2)**2)  # plank seams every 360 px
_lum=_lum*(1-0.55*_seam)
_lum*=0.88+0.22*np.exp(-((_xx12-700)/650)**2-((_yy12-650)/800)**2)
_lum=np.clip(_lum,0.05,1)
_lum=_lum**1.35*(1+0.10*np.random.default_rng(9).normal(0,1,(H,W)).astype(np.float32))   # darker, weathered, fine grit
WOOD12=np.clip(np.stack([_lum*178,_lum*112,_lum*70],-1),0,255).astype(np.float32)
del _yy12,_xx12,_dx,_dy,_rr,_kn,_flow,_u,_fine,_band,_fib,_ring,_lum,_seam
PX12,PY12,PW12,PH12=-220,900,960,1200; ROT12=3.0                     # torn photo bleeds off the left and bottom
tm=np.array(torn_mask(PW12,PH12,inset=30,seed=21,rough=13)).astype(np.float32)/255
inner=cv2.erode(tm,np.ones((13,13),np.uint8)); full=np.zeros((H,W),np.float32); fi=np.zeros((H,W),np.float32)
ys0,ys1=max(0,PY12),min(H,PY12+PH12); xs0=max(0,PX12)
full[ys0:ys1,xs0:PX12+PW12]=tm[ys0-PY12:ys1-PY12,xs0-PX12:]; fi[ys0:ys1,xs0:PX12+PW12]=inner[ys0-PY12:ys1-PY12,xs0-PX12:]
MR12=cv2.getRotationMatrix2D((PX12+PW12/2,PY12+PH12/2),ROT12,1.0)
EDGE12=cv2.warpAffine(full,MR12,(W,H)); IN12=cv2.GaussianBlur(cv2.warpAffine(fi,MR12,(W,H)),(0,0),0.8)
SC12b=0.85; MS12=np.float32([[SC12b,0,-180],[0,SC12b,706]])              # source -> photo: guest's face lands ~(330,1250)
def _wtxt(txt,f,tr,col,keepv=False):
    d=ImageDraw.Draw(Image.new('L',(1,1))); L=Image.new('RGBA',(int(tw(d,txt,f,tr))+40,int(f.size*1.4)),(0,0,0,0))
    tdraw(ImageDraw.Draw(L),20,4,txt,f,col,tr); bb=L.getbbox(); return L.crop((bb[0],0,bb[2],L.size[1])) if keepv else L.crop(bb)
F12=ImageFont.truetype(XB,236); HL1=_wtxt("HYPER",F12,-9,(246,244,240,255)); HL2=_wtxt("ACTIVE.",F12,-9,(246,244,240,255))
HW12=max(HL1.size[0],HL2.size[0]); HH12=HL1.size[1]+HL2.size[1]+34
HERO12=Image.new('RGBA',(HW12+80,HH12+80),(0,0,0,0)); HERO12.alpha_composite(HL1,(40,40)); HERO12.alpha_composite(HL2,(40+HW12-HL2.size[0],40+HL1.size[1]+34))
ROTH12=-8                                                              # tilted, descending to the right like the reference
SF12=ImageFont.truetype(LIGHT,58); SET12=[("don't",'don\'t'),("present",'present'),("as",'as'),("classically",'classically')]
SETW12=[]; _x=0; _d=ImageDraw.Draw(Image.new('L',(1,1)))
for w_,tok in SET12:
    L=_wtxt(w_,SF12,-0.5,(236,230,222,255),True); SETW12.append((L,_x,find(tok,34.0))); _x+=L.size[0]+16
SETX12=W-70-_x+16; SETY12=290
HERO_T12=(find('hyperactive.',35.5) or 36.08)-3*F                      # slams 3 f ahead of the word
SLASH_T12=HERO_T12+5*F
def _slash_pts():
    w,h=HERO12.size; P=np.array([(-0.04,0.86),(0.20,0.58),(0.36,0.74),(0.56,0.42),(0.72,0.56),(1.04,0.20)])*[w,h]
    for _ in range(4):                                                 # chaikin: soft corners on the zig-zag
        Q=[P[0]]
        for a,b in zip(P[:-1],P[1:]): Q+=[0.75*a+0.25*b,0.25*a+0.75*b]
        P=np.array(Q+[P[-1]])
    seg=np.r_[0,np.cumsum(np.hypot(*np.diff(P,axis=0).T))]; return P.astype(np.float32),seg
SLP12,SLS12=_slash_pts()
# v7 "clean": one wood board in world space, filmed by a virtual camera (like an After Effects comp with a 3D camera),
# with true sub-frame motion blur (averaged samples over a 180-degree shutter) on every move. Ref: NVIDIA board f358-458.
#  979-992   torn photo slides in from the right            (8 shutter samples)
#  996-1014  thin white dashed arc draws; setup line types letter by letter, in the board's own space
#  REFRAME   hard re-frame cut 1.35x on "don't", then a slow push to 1.41x
#  WHIP      the camera flies down-left and out to the final framing in 8 f (12 samples, eased in-out)
#  HERO      HYPER/ACTIVE. falls in from the top (8 samples), the red dashed slash draws (8 f)
F12_IN=int(round(B('12')['t0']*FPS)); WHIP12=1066; WHIPN12=8
HERO_F12=WHIP12+WHIPN12-2; HERO_T12=HERO_F12/FPS; SLASH_T12=(HERO_F12+8)/FPS
REFRAME12=int(round((find("don't",34.0) or 34.30)*FPS))+6
TYPE12=[(w_,find(w_,33.5) or t_) for w_,t_ in [('sometimes',33.74),('people',33.88),("don't",34.30),('present',34.64),('as',34.96),('classically',35.16)]]
LINES12=[[0,1],[2,3,4],[5]]
TF12=ImageFont.truetype(LIGHT,70)
X0W,WW12,WH12=-450,1530,2750                                          # world canvas: x from -450, 1530 x 2750
def _wood_world():
    """the same wood as WOOD12, generated on the whole world canvas (no mirrored edges); canvas x = world x + 450"""
    Wc,Hc=WW12,WH12
    yy,xx=np.mgrid[0:Hc,0:Wc].astype(np.float32); xw=xx+X0W
    def an(gx,gy,sd): g=np.random.default_rng(sd).normal(0,1,(gy,gx)).astype(np.float32); return cv2.resize(g,(Wc,Hc),interpolation=cv2.INTER_CUBIC)
    sx,sy=Wc/W,Hc/H                                                   # keep the noise scale of the 1080x1920 board
    A=lambda gx,gy,sd: an(max(2,int(round(gx*sx))),max(2,int(round(gy*sy))),sd)
    kx,ky=860,1520; dx=xw-kx; dy=(yy-ky)*0.55; rr=np.hypot(dx,dy)
    flow=np.exp(-(rr/330)**2)*np.sign(dx)*np.clip(330-np.abs(dx),0,None)*0.55
    u=xw+A(6,5,1)*40+A(20,8,2)*9+flow
    fine=np.sin(u/3.1)*0.25+np.sin(u/7.3+A(40,6,3)*2)*0.35
    band=np.sin(u/38.0+A(8,4,4)*1.5)
    fib=A(540,30,5)*0.5+A(270,16,6)*0.5
    ring=np.sin(rr/7.5)*np.exp(-(rr/120)**2)
    lum=0.50+0.07*fine+0.10*band+0.08*fib+0.10*ring-0.18*np.exp(-(rr/55)**2)
    seam=np.exp(-((np.abs(((xw+1800+A(3,3,7)*6)%360)-180)-180)/2.2)**2)
    lum=lum*(1-0.55*seam)
    lum*=0.88+0.22*np.exp(-((xw-700)/650)**2-((yy-650)/800)**2)
    lum=np.clip(lum,0.05,1)
    lum=lum**1.35*(1+0.10*np.random.default_rng(9).normal(0,1,(Hc,Wc)).astype(np.float32))
    return np.clip(np.stack([lum*178,lum*112,lum*70],-1),0,255).astype(np.float32)
WOODW=_wood_world()
_tm=np.zeros((WH12,WW12),np.float32); _fi=np.zeros((WH12,WW12),np.float32)
_tm[PY12:PY12+PH12,PX12-X0W:PX12-X0W+PW12]=tm; _fi[PY12:PY12+PH12,PX12-X0W:PX12-X0W+PW12]=inner
_MRW=cv2.getRotationMatrix2D((PX12-X0W+PW12/2,PY12+PH12/2),ROT12,1.0)
EDGEW=cv2.warpAffine(_tm,_MRW,(WW12,WH12)); INW=cv2.GaussianBlur(cv2.warpAffine(_fi,_MRW,(WW12,WH12)),(0,0),0.8)
MSW=MS12.copy(); MSW[0,2]-=X0W
_c=cv2.VideoCapture(SRC); _c.set(cv2.CAP_PROP_POS_FRAMES,1016); _ok,_g=_c.read(); _c.release()
GUEST12=cv2.cvtColor(_g,cv2.COLOR_BGR2RGB)                            # the photo shows the guest from the start (no host->guest jump)
def _cam(z,anchor_w=None,anchor_s=None,c=None):
    if c is None: c=(anchor_w[0]-(anchor_s[0]-W/2)/z, anchor_w[1]-(anchor_s[1]-H/2)/z)
    return z,c
CAM_A=_cam(1.0,c=(210.0,1660.0))                                       # phase 1: photo up-right in frame, text lower-left
def _cam1(fr):
    if fr<REFRAME12: return CAM_A
    z=1.35+0.06*clamp((fr-REFRAME12)/(WHIP12-REFRAME12))
    return _cam(z,(-30.0,2000.0),(300.0,1300.0))
CAM_F=(1.0,(540.0,960.0))
def _cam_at(fr):
    if fr<WHIP12: return _cam1(fr)
    u=eio(clamp((fr-WHIP12)/WHIPN12)); (za,ca),(zb,cb)=_cam1(WHIP12),CAM_F
    z=np.exp(np.log(za)+(np.log(zb)-np.log(za))*u)
    return z,(ca[0]+(cb[0]-ca[0])*u, ca[1]+(cb[1]-ca[1])*u)
def _shoot(world,cam):
    z,(cx,cy)=cam
    M=np.float32([[z,0,z*(X0W-cx)+W/2],[0,z,-z*cy+H/2]])
    return cv2.warpAffine(world,M,(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
def _world(ph,dx,over):
    M=np.float32([[1,0,dx],[0,1,0]])
    ed=cv2.warpAffine(EDGEW,M,(WW12,WH12)); inn=cv2.warpAffine(INW,M,(WW12,WH12)); phw=cv2.warpAffine(ph,M,(WW12,WH12))
    sh=cv2.GaussianBlur(np.roll(np.roll(ed,16,0),10,1),(0,0),16)
    out=WOODW*(1-0.7*sh[...,None])
    rgb=np.array([238,234,226],np.float32)*(1-inn[...,None])+phw*inn[...,None]
    out=out*(1-ed[...,None])+rgb*ed[...,None]
    a=over[...,3:4].astype(np.float32)/255
    return out*(1-a)+over[...,:3].astype(np.float32)*a
def _overlay(fr):
    im=Image.new('RGBA',(WW12,WH12),(0,0,0,0)); d=ImageDraw.Draw(im)
    ox,oy=120,700                                                     # phase-1 screen -> world canvas
    r=eio(clamp((fr-(F12_IN+17))/18))
    if r>0:
        u=np.linspace(0,1,200); P0,C,P1=np.array([170+ox,1360.+oy]),np.array([40+ox,1160.+oy]),np.array([300+ox,1000.+oy])
        pts=((1-u)**2)[:,None]*P0+(2*(1-u)*u)[:,None]*C+(u**2)[:,None]*P1
        sg=np.r_[0,np.cumsum(np.hypot(*np.diff(pts,axis=0).T))]; up=sg[-1]*r; k=0.0
        while k<up:
            i0,i1=np.searchsorted(sg,[k,min(k+14,up)]); sub=pts[i0:max(i1,i0+2)]
            d.line([tuple(q) for q in sub],fill=(236,232,226,230),width=4); k+=24
    for li,ws in enumerate(LINES12):
        x=130+ox; y=1430+li*86+oy
        for wi in ws:
            w_,wt=TYPE12[wi]; n=int(fr-(wt*FPS+4))+1
            if n>0: d.text((x,y),w_[:n],font=TF12,fill=(240,236,230,255))
            x+=d.textlength(w_+' ',font=TF12)
    for L,x,wt in SETW12:                                             # the top-right line lives on the board; the camera reveals it
        im.alpha_composite(L,(int(SETX12+x-X0W),int(SETY12)))
    return np.array(im)
def _hero_layer(t):
    Hm=HERO12.copy(); r=clamp((t-SLASH_T12)/(8*F))
    if r>0:
        d=ImageDraw.Draw(Hm); upto=SLS12[-1]*eio(r); k=0.0
        while k<upto:
            a,b_=k,min(k+46,upto); i0,i1=np.searchsorted(SLS12,[a,b_]); sub=SLP12[i0:max(i1,i0+2)]
            d.line([tuple(p_) for p_ in sub],fill=(230,36,28,255),width=18,joint='curve')
            for e_ in (sub[0],sub[-1]): d.ellipse([e_[0]-9,e_[1]-9,e_[0]+9,e_[1]+9],fill=(230,36,28,255))
            k+=46+26
    Hr=Hm.rotate(-ROTH12,resample=Image.BICUBIC,expand=True)
    shd=Image.new('RGBA',Hr.size,(0,0,0,0)); shd.putalpha(Hr.split()[3].point(lambda v:int(v*0.45)))
    return Hr,shd.filter(ImageFilter.GaussianBlur(14))
def _with_hero(a,fr):
    if fr<HERO_F12-0.5: return a
    t=fr/FPS; Hr,shd=_hero_layer(t)
    def place(f_):
        q=E_OUT(clamp((f_-HERO_F12)/6)); im=rgba(a); cx,cy=560,640-560*(1-q)
        if f_>=HERO_F12:
            paste_c(im,shd,cx+10,cy+16,1.0,q,0); paste_c(im,Hr,cx,cy,1.0,1.0,0)
        return np.array(im.convert('RGB')).astype(np.float32)
    if fr>HERO_F12+7: return place(fr).astype(np.uint8)
    S=24; acc=sum(place(fr-0.25+0.5*k/(S-1)) for k in range(S))   # 180-degree shutter
    return (acc/S).astype(np.uint8)
def shot12b(src,t):
    fr=int(round(t*FPS))
    sv=GUEST12 if fr<1016 else src
    ph=cv2.warpAffine(sv,MSW,(WW12,WH12),borderMode=cv2.BORDER_REFLECT).astype(np.float32)
    ph=np.clip((ph-118)*1.10+108,0,255)
    over=_overlay(fr)
    slide=lambda f_: 1100*(1-E_OUT(clamp((f_-F12_IN)/13)))
    if fr<F12_IN+14:                                                  # slide-in: shutter samples of the photo's travel
        S=32; wd0=None; acc=sum(_shoot(_world(ph,slide(fr-0.25+0.5*k/(S-1)),over),CAM_A) for k in range(S)); a=acc/S
    elif WHIP12<=fr<WHIP12+WHIPN12+1:                                 # camera fly: shutter samples of the camera path
        wd=_world(ph,0,over); S=48; acc=sum(_shoot(wd,_cam_at(fr-0.25+0.5*k/(S-1))) for k in range(S)); a=acc/S
    else:
        a=_shoot(_world(ph,0,over),_cam_at(fr))
    return _with_hero(np.clip(a,0,255).astype(np.uint8),fr)
json.dump(dict(f_in=F12_IN,reframe=REFRAME12,whip=WHIP12,whipn=WHIPN12,hero=HERO_T12,arc=F12_IN+17,type=[w[1] for w in TYPE12]),open(OUT+'hyper12.json','w'))
C4['12'][0].hidden=True          # 12 draws its own type (shot12b); the Cap4 still supplies the word-sound times
json.dump(SLASH_T12,open(OUT+'slash12.json','w'))
print('frame 12 board ready')

def frame_v4(i,src):
    t=i/FPS; b=beat_at(t); n=b['n']; lt=t-b['t0']
    m=None
    if n=='4': a=shot4(src,t)
    elif n=='12': a=shot12b(src,t)
    elif n=='11': a=shot11(t)
    elif n=='9a': a=shot9a(t,lt)
    elif n=='10': a=shot10(t)
    elif n=='7': a=shot7(t)
    elif n=='13':
        im=rgba(PL13)
        for k_,((L,(cx,cy)),st_) in enumerate(zip(NOTES,NOTE_ST)):
            if st_ is None: continue
            paste_stick(im,L,cx,cy,t,st_)
        a=np.array(im.convert('RGB'))
    else: a=shot(b,src,t)
    fi_=int(round(lt*FPS))
    if n in FLICKER_IN and fi_<4 and [1,0,1,1][fi_]: a=255-a
    caps=[c for c in C4.get(n,[]) if c.t0-6*F<=t<c.t1 and not getattr(c,'hidden',False)]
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
    if False and n=='12' and not any(c.behind for c in caps):   # v5: 12 composites inside shot12b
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
