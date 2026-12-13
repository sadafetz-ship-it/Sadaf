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
# ---------------- beats ----------------
B=[]
def beat(t0,t1,kind,line,sfx,motion,fn): B.append(dict(t0=t0,t1=t1,kind=kind,line=line,sfx=sfx,motion=motion,fn=fn))

def b1():
    im=vignette(frame(1.2)); return caption(im,"but i've never heard of","the tie.")
beat(0.00,1.80,'HEAD-HERO · host close-up','l1 "But I\'ve never heard of the tie…"','soft whoosh in','opens 106 %, settles out; caption on frame 0',b1)

def b2():
    im=plate('plates/l1_crt_wall_dark.png'); sc=screens(im)[:6]
    for i,b in enumerate(sc): into(im,Image.open(A+f'stills/l1_host_eyes_{i%4+1}.jpg'),b,tint=(120,170,220) if i%3 else (245,167,58))
    return caption(im,"between sensitivity","and ADHD.",y=1300)
beat(1.80,3.90,'COMPOSITE · TV wall','l1 "…between sensitivity and ADHD."','CRT power-on click  x 3, low hum','screens flick on one by one (2 f each) with the host\'s eyes; slow push-in 100 to 104 %',b2)

def b3():
    im=plate('plates/l2_blurred_bw_crowd.png'); c=cut('cutout_l1-l2_host_a.png',1250,gray=True)
    x=(W-c.width)//2; shadow(c,im,(x,H-c.height),op=90); d=ImageDraw.Draw(im); brackets(d,(170,420,910,1180))
    return caption(im,"this is not","talked about enough.",y=1330)
beat(4.10,6.65,'COMPOSITE · B&W crowd','l2 "I feel like this is not being talked about enough."','room-tone swell, paper slide','host cut-out sharp, crowd blurred; white corner brackets draw on (8 f) around her face',b3)

def b4():
    im=vignette(frame(8.2)); return caption(im,"the most logical","place to start.")
beat(6.96,9.60,'HEAD · guest medium','l3 "So I think the most logical place to start…"','—','settle-out 106 to 100 %, defocus-in 7 f',b4)

def b5():
    im=plate('plates/l3_purple_brain_on_black.png'); c=cut('cutout_l3_guest_a.png',1050)
    c=Image.blend(c.convert('RGB'),Image.new('RGB',c.size,(90,40,160)),0.25).convert('RGBA'); c.putalpha(cut('cutout_l3_guest_a.png',1050).split()[3])
    shadow(c,im,((W-c.width)//2,H-c.height),op=60)
    return caption(im,"the link between","ADHD and sensitivity.",y=1060)
beat(9.60,12.76,'COMPOSITE · glowing brain','l3 "…the link between ADHD and sensitivity,"','soft riser into a glow "ding"','brain glow breathes (bloom 0 to 1 over 20 f); guest cut-out tinted violet in front',b5)

def b6():
    im=vignette(frame(14.2)); return caption(im,"for a long time,","ADHD has just…")
beat(13.02,15.50,'HEAD · guest medium','l4 "is that ADHD for a long time has just…"','—','settle-out; zoom punch +3 % on "long"',b6)

def b7():
    im=plate('plates/l4-l11_cards_library_fireplace.png'); im=caption(im,"not been classified","in a correct way.",y=420)
    return im
beat(15.50,17.75,'PROP · playing cards','l4 "…not been classified in a correct way."','card flick  x 2','cards fan open (rotate 0 to 12° each, staggered 3 f); warm firelight flicker',b7)

def b8():
    im=paper_bg(); d=ImageDraw.Draw(im); y=360
    for i,(w,hero) in enumerate([("Attention",False),("Deficit",False),("Hyperactivity",True),("Disorder",False)]):
        f=ImageFont.truetype(XB,150 if not hero else 150); tr=-6
        if hero:
            m=Image.new('L',im.size,0); x0=(W-tw(d,w,f,tr))/2; tdraw(ImageDraw.Draw(m),x0,y,w,f,255,tr)
            t=np.clip((np.arange(W)-x0)/tw(d,w,f,tr),0,1)[None,:,None]; g=np.broadcast_to((1-t)*np.array(INK)+t*np.array(DEEP),(H,W,3)).astype(np.uint8)
            fl=Image.fromarray(g).convert('RGBA'); fl.putalpha(m); im.alpha_composite(fl)
        else: tdraw(d,(W-tw(d,w,f,tr))/2,y,w,f,INK,tr)
        y+=190
    d.text(((W-d.textlength("ADHD =",font=ImageFont.truetype(THIN,64)))/2,220),"ADHD =",font=ImageFont.truetype(THIN,64),fill=INK)
    c=halftone(cut('cutout_l5_guest_b.png',640)); im.alpha_composite(c,(W-c.width-40,H-c.height))
    return im
beat(18.52,20.60,'TYPE-CARD · paper + cloth','l5 "ADHD, Attention Deficit Hyperactivity Disorder…"','4  x  typewriter clack (one per word)','each word stamps in on its spoken frame (blur 10 to 0, 4 f); halftone cut-out slides up from the bottom',b8)

def b9():
    im=vignette(frame(20.9)); return caption(im,"the name is","dumb.")
beat(20.60,21.85,'HEAD-HERO · guest medium','l5 "…name is dumb,"','bass hit on "dumb"','zoom punch +4 % on "dumb", 2 f in / 8 f out',b9)

def b10():
    im=frame(22.2); a=np.array(im.convert('RGB')).astype(np.float32)*np.array([0.55,0.42,0.32]); im=Image.fromarray(a.astype(np.uint8)).convert('RGBA')
    d=ImageDraw.Draw(im); x0,y0,x1,y1=150,1040,930,1420
    d.rectangle([x0+12,y0+12,x1+12,y1+12],fill=(0,0,0,140)); d.rectangle([x0,y0,x1,y1],fill=(236,230,218),outline=(20,20,20),width=4)
    d.rectangle([x0,y0,x1,y0+64],fill=(154,82,16)); d.text((x0+22,y0+8),"system.exe",font=ImageFont.truetype(VT,52),fill=(255,255,255))
    d.text((x0+60,y0+110),"I HATE IT.",font=ImageFont.truetype(XB,110),fill=INK)
    d.rectangle([x1-230,y1-90,x1-40,y1-30],fill=(220,212,198),outline=(20,20,20),width=3); d.text((x1-182,y1-88),"Done",font=ImageFont.truetype(VT,52),fill=INK)
    return im
beat(21.93,22.51,'UI · retro error dialog','l6 "I hate it."','error "ding" + mouse click on Done','footage drops to dark-warm; dialog pops 0 to 110 to 100 % (6 f), cursor clicks Done at the end',b10)

def b11():
    im=paper_bg(); tv_with(im,frame(24.0).crop((0,300,1080,1100)),90,560)
    ph=key('objects/l7_phone_receiver_on_white.png'); ph=ph.resize((int(ph.width*700/ph.height),700),Image.LANCZOS); shadow(ph,im,(W-ph.width-30,-120),op=70)
    return caption(im,"not everybody presents with","those symptoms.",y=1420,light=True)
beat(22.59,25.88,'PROP · CRT TV on paper','l7 "…not everybody presents with those symptoms,"','TV static burst 3 f, phone cord swing','wide-shot footage plays inside the screen; receiver swings in from the top (spring, 14 f)',b11)

def b12():
    im=plate('plates/l8_crowd_from_behind_grey.png'); c=cut('cutout_l8-l9_guest_a.png',900)
    glow=Image.new('RGBA',im.size,(0,0,0,0)); gd=ImageDraw.Draw(glow); gd.ellipse([240,520,840,1120],fill=(245,167,58,150)); im.alpha_composite(glow.filter(ImageFilter.GaussianBlur(90)))
    shadow(c,im,((W-c.width)//2,1050-c.height//2-80),op=60)
    return caption(im,"not everyone exhibits","attention deficit.",y=250,light=True)
beat(26.14,28.20,'COMPOSITE · crowd from behind','l8 "…like not everyone exhibits attention deficit."','crowd murmur, single soft "pop"','B&W crowd; guest faces camera, warm amber halo blooms behind her (10 f)',b12)

def b13():
    im=plate('plates/l9_green_hill_blue_sky.png'); d=ImageDraw.Draw(im)
    for r in (300,420,540): d.ellipse([W/2-r,700-r*0.45,W/2+r,700+r*0.45],outline=(255,255,255,200),width=3)
    for (px_,py_,n) in [(W/2+420,650,'l9_nasa_sun.jpg'),(W/2-520,760,'l9_nasa_earth.jpg')]:
        p=Image.open(A+'plates/'+n).convert('RGB'); p=ImageOps.fit(p,(110,110)); mk=Image.new('L',(110,110),0); ImageDraw.Draw(mk).ellipse([0,0,109,109],fill=255); p=p.convert('RGBA'); p.putalpha(mk); im.alpha_composite(p,(int(px_-55),int(py_-55)))
    c=cut('cutout_l8-l9_guest_a.png',1100,gray=True); shadow(c,im,((W-c.width)//2,H-c.height),op=70)
    return caption(im,"sometimes people have","attention excess.",y=230)
beat(28.42,30.60,'COMPOSITE · hill + orbits','l9 "Sometimes people have attention excess…"','whoosh orbit loop','B&W guest on the green hill; planets orbit her head on the rings (one lap 60 f)',b13)

def b14():
    im=vignette(frame(31.4)); return caption(im,"and hyperfocus in","certain areas.",y=1380)
beat(30.60,32.62,'HEAD · wide (1.2 x  push)','l9 "…and hyperfocus in certain areas."','—','slow push-in 100 to 108 % (hyperfocus)',b14)

def b15():
    im=vignette(frame(33.1)); return caption(im,"sometimes people","don't present as…")
beat(32.62,33.67,'HEAD · host reaction','l10 "Sometimes people don\'t present…"','—','hard cut, settle-out',b15)

def b16():
    im=paper_bg(); f=halftone(frame(35.0).crop((0,250,1080,1060)),col=INK,pitch=10); bg=Image.new('RGBA',f.size,(236,230,218,255)); bg.alpha_composite(f); tv_with(im,bg,90,480)
    return caption(im,"as classically","hyperactive.",y=1380,light=True)
beat(33.67,36.60,'PROP · TV, halftone screen','l10 "…as classically hyperactive."','channel-change click','guest footage in the TV turns to a halftone screen; 6-frame halftone flash on the cut in',b16)

def b17():
    im=plate('plates/l4-l11_cards_library_fireplace.png')
    for (w,cx,cy,rot) in [('misleading',470,800,8),('confusing',610,770,12),('dumb',760,790,16)]:
        f=ImageFont.truetype(XB,46); tl=Image.new('RGBA',(330,80),(0,0,0,0)); ImageDraw.Draw(tl).text((10,10),w,font=f,fill=INK+(235,))
        tl=tl.rotate(90-rot,expand=True,resample=Image.BICUBIC); im.alpha_composite(tl,(cx-tl.width//2,cy-tl.height//2))
    return caption(im,"it's just a misleading,","confusing, dumb name.",y=1450)
beat(36.68,39.00,'PROP · cards (callback)','l11 "It\'s just a misleading, confusing dumb name,"','card flick  x 3 (one per word)','callback to the l4 cards; three adjectives stamp in one per card',b17)

def b18():
    im=plate('plates/l12_retro_computer_desk.png'); sc=key('objects/l1-l12_paper_scraps_on_black.png',bg='black')
    for (bx,by,r) in [(60,1320,-8),(700,1380,6),(380,1560,3)]:
        piece=sc.crop((0,0,sc.width//2,sc.height//2)).rotate(r,expand=True,resample=Image.BICUBIC).resize((360,360)); shadow(piece,im,(bx,by),op=80)
    c=cut('cutout_l12_guest_a.png',1000); shadow(c,im,((W-c.width)//2-40,H-c.height),op=80)
    return caption(im,"and I","hate it.",y=420)
beat(39.00,40.48,'COMPOSITE · retro desk (end)','l12 "…and I hate it."','keyboard clack, paper slide, end "pop"','sticky notes drop onto the desk (staggered 3 f); lands on "hate it." and holds',b18)

# ---------------- render ----------------
os.makedirs(OUT+'frames',exist_ok=True)
for i,b in enumerate(B):
    im=b['fn'](); im.convert('RGB').save(OUT+f'frames/{i+1:02d}.jpg',quality=88); b['img']=im
json.dump([{k:v for k,v in b.items() if k not in('fn','img')} for b in B],open(OUT+'storyboard.json','w'),indent=1)
# contact sheets: 6 panels per page row, 2 rows per page
pw,ph=360,640; cap_h=300; pad=24; per=6
LF=ImageFont.truetype(BOLD,22); SF=ImageFont.truetype(LIGHT,19)
def wrap(d,t,f,w):
    out=[];line=''
    for word in t.split():
        if d.textlength((line+' '+word).strip(),font=f)>w: out.append(line); line=word
        else: line=(line+' '+word).strip()
    return out+[line]
pages=[B[i:i+per*2] for i in range(0,len(B),per*2)]
for pi,pg in enumerate(pages):
    rows=(len(pg)+per-1)//per; sheet=Image.new('RGB',(pad+per*(pw+pad),90+rows*(ph+cap_h+pad)),'#141210'); d=ImageDraw.Draw(sheet)
    d.text((pad,24),f"ADHD sensitivity clip · pictorial storyboard · page {pi+1}/{len(pages)}",font=ImageFont.truetype(BOLD,34),fill='#F1EADF')
    for j,b in enumerate(pg):
        k=pi*per*2+j; x=pad+(j%per)*(pw+pad); y=90+(j//per)*(ph+cap_h+pad)
        sheet.paste(b['img'].convert('RGB').resize((pw,ph),Image.LANCZOS),(x,y))
        d.rectangle([x,y,x+64,y+34],fill='#F5A73A'); d.text((x+10,y+4),f"{k+1:02d}",font=LF,fill='#141210')
        yy=y+ph+10; d.text((x,yy),f"{b['t0']:.2f}–{b['t1']:.2f} s  ·  {b['t1']-b['t0']:.1f} s",font=LF,fill='#F5C27A'); yy+=30
        d.text((x,yy),b['kind'],font=LF,fill='#F1EADF'); yy+=32
        for lab,txt in [('',b['line']),('Motion: ',b['motion']),('SFX: ',b['sfx'])]:
            for ln in wrap(d,lab+txt,SF,pw)[:4]: d.text((x,yy),ln,font=SF,fill='#CFC7BD'); yy+=24
            yy+=6
    sheet.save(OUT+f'storyboard_page{pi+1}.jpg',quality=90)
print(len(B),'beats',len(pages),'pages')
