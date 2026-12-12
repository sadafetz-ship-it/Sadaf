from PIL import Image, ImageDraw, ImageFont, ImageOps, ImageFilter, ImageEnhance, ImageChops
import numpy as np, random
from scipy import ndimage
F='/usr/share/fonts/opentype/inter/'
def f(n,s): return ImageFont.truetype(F+n,s)
def anton(s): return ImageFont.truetype('/root/.fonts/Anton-Regular.ttf',s)
def play(s,w='Bold Italic'):
    ft=ImageFont.truetype('/root/.fonts/PlayfairDisplay-Italic.ttf',s); ft.set_variation_by_name(w); return ft
def ser(s): return ImageFont.truetype('/root/.fonts/InstrumentSerif-Italic.ttf',s)
hx=lambda h: tuple(int(h[i:i+2],16) for i in (1,3,5))
def mix(a,b,t): return tuple(int(a[i]*(1-t)+b[i]*t) for i in range(3))
BG,CR,DK,HI=hx("#6E7A3C"),hx("#F2EDE3"),hx("#2F3518"),hx("#B5532F")
W,H=1080,1920
def speaker(t):
    im=Image.open(f'seg_{t}.png').convert('RGBA'); a=np.asarray(im)[:,:,3]
    lab,n=ndimage.label(a>40)
    if n>1:
        sizes=ndimage.sum(np.ones_like(a),lab,range(1,n+1)); keep=lab==(1+int(np.argmax(sizes)))
        a=np.where(ndimage.binary_dilation(keep,iterations=3),a,0).astype(np.uint8)
    im.putalpha(Image.fromarray(a)); return im.crop(im.getbbox())
def grain(im,amt=10,seed=1):
    n=np.random.default_rng(seed).normal(0,amt,(im.size[1],im.size[0],1))
    return Image.fromarray(np.clip(np.asarray(im.convert('RGB')).astype(float)+n,0,255).astype(np.uint8))
def vignette(im,s=0.55):
    y,x=np.ogrid[:im.size[1],:im.size[0]]; cx,cy=im.size[0]/2,im.size[1]/2
    r=np.sqrt(((x-cx)/cx)**2+((y-cy)/cy)**2); m=np.clip(1-s*(r-0.35),0.25,1)[...,None]
    return Image.fromarray((np.asarray(im.convert('RGB'))*m).astype(np.uint8))
def to_frame(sc): return ImageOps.fit(sc,(W,H),centering=(0.5,0.5))
def shadow_paste(base,obj,xy,off=(0,18),blur=24,op=110):
    sh=Image.new('RGBA',base.size,(0,0,0,0)); a=obj.split()[3].point(lambda v:v*op//255)
    blk=Image.new('RGBA',obj.size,(0,0,0,255)); blk.putalpha(a); sh.paste(blk,(xy[0]+off[0],xy[1]+off[1]),blk)
    base.alpha_composite(sh.filter(ImageFilter.GaussianBlur(blur))); base.alpha_composite(obj,xy)
def ctext(d,y,t,ft,fill,x=W/2,anchor='mm'): d.text((x,y),t,font=ft,fill=fill,anchor=anchor)
def scene_with_speaker(scene,t,scale,pos,fg_mask_fn):
    sc=Image.open(scene).convert('RGBA'); sp=speaker(t); sp=sp.resize((int(sp.width*scale),int(sp.height*scale)),Image.LANCZOS)
    # warm-grade speaker toward the scene
    out=sc.copy(); out.alpha_composite(sp,pos)
    m=fg_mask_fn(sc.size); out.paste(sc,(0,0),m); return out
out={}
# ---------- L01 computer pops, $30,000 on screen (byalimotions ref)
sc=Image.open('../pics/L01.jpg').convert('RGB')
fr=Image.new('RGBA',(W,H),BG+(255,)); d=ImageDraw.Draw(fr)
g=np.linspace(0,1,H)[:,None]; base=np.asarray(Image.new('RGB',(W,H),BG)).astype(float)
fr=Image.fromarray((base*(0.55+0.45*np.sin(np.pi*np.clip(g,0,1)))[...,None].repeat(1,2).reshape(H,1,3)*np.ones((1,W,1))).astype(np.uint8) if False else base.astype(np.uint8)).convert('RGBA')
comp=sc.crop((180,300,850,1300)).convert('RGBA')
# key out olive bg from the computer crop
arr=np.asarray(comp).astype(int); bgc=np.array(sc.getpixel((40,40)))
dist=np.sqrt(((arr[:,:,:3]-bgc)**2).sum(2)); al=np.clip((dist-28)*8,0,255).astype(np.uint8)
lab,n=ndimage.label(al>128); sizes=ndimage.sum(np.ones_like(al),lab,range(1,n+1)); keep=ndimage.binary_fill_holes(lab==(1+int(np.argmax(sizes))))
al=(np.asarray(Image.fromarray((keep*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.5)))).astype(np.uint8)
comp.putalpha(Image.fromarray(al)); comp=comp.resize((int(comp.width*1.25),int(comp.height*1.25)),Image.LANCZOS)
star=Image.new('RGBA',(520,520),(0,0,0,0)); sd=ImageDraw.Draw(star)
import math
pts=[(260+250*math.cos(math.radians(-90+i*36))*(1 if i%2==0 else .42),260+250*math.sin(math.radians(-90+i*36))*(1 if i%2==0 else .42)) for i in range(10)]
sd.polygon(pts,fill=HI); star=star.rotate(-14,resample=Image.BICUBIC)
fr.alpha_composite(star,(600,500))
cx=(W-comp.width)//2; cy=560
shadow_paste(fr,comp,(cx,cy),off=(-40,30),blur=40,op=150)
d=ImageDraw.Draw(fr)
# selection box around screen number (screen number in crop coords ~ (300-180..720-180, 528-300..630-300))*1.25
bx0,by0,bx1,by1=cx+int((300-180)*1.25),cy+int((540-300)*1.25),cx+int((735-180)*1.25),cy+int((640-300)*1.25)
d.rectangle((bx0,by0,bx1,by1),outline=CR,width=3)
for px,py in [(bx0,by0),(bx1,by0),(bx0,by1),(bx1,by1)]: d.rectangle((px-9,py-9,px+9,py+9),fill=CR,outline=DK,width=2)
d.polygon([(bx0-20,by1+6),(bx0-20,by1+52),(bx0-8,by1+40),(bx0+4,by1+62),(bx0+12,by1+58),(bx0,by1+36),(bx0+16,by1+36)],fill=CR,outline=DK)
ctext(d,cy+int((690-300)*1.25),"the business I left",f('Inter-Medium.otf',30),CR)
out['L01']=vignette(grain(fr,7),0.5)
# ---------- L02 speaker in armchair + laptop + "become a brand"-style 3D headline
sc=Image.open('scenes/L02.jpg').convert('RGBA'); sp=speaker('15.5'); s=0.62; sp=sp.resize((int(sp.width*s),int(sp.height*s)),Image.LANCZOS)
o=sc.copy(); px=512-sp.width//2+10; py=1010-sp.height
o.alpha_composite(sp,(px,py))
lap=sc.crop((300,770,740,1010)); lm=Image.new('L',lap.size,0); ImageDraw.Draw(lm).polygon([(30,230),(110,0),(440,0),(440,240),(0,240)],fill=255)
# put the laptop onto his lap: paste scene's seat front + laptop in front
seat=Image.new('L',sc.size,0); ImageDraw.Draw(seat).rectangle((0,990,1024,1536),fill=255); o.paste(sc,(0,0),seat)
lapbig=lap.resize((int(lap.width*1.1),int(lap.height*1.1)))
o.paste(lapbig,(512-lapbig.width//2+40,930),lm.resize(lapbig.size))
fr=to_frame(o).convert('RGBA'); d=ImageDraw.Draw(fr)
t1="all in on"; ctext(d,260,t1,f('Inter-SemiBold.otf',44),CR)
big=Image.new('RGBA',(W,260),(0,0,0,0)); bd=ImageDraw.Draw(big)
for k in range(10,0,-1): bd.text((W/2,130+k),"digital products",font=f('InterDisplay-ExtraBold.otf',112),fill=mix(DK,(0,0,0),0.3)+(255,),anchor='mm')
bd.text((W/2,130),"digital products",font=f('InterDisplay-ExtraBold.otf',112),fill=CR,anchor='mm')
fr.alpha_composite(big,(0,230))
pill=f('Inter-SemiBold.otf',34); d=ImageDraw.Draw(fr); tw=d.textlength("low ticket",font=pill)
d.rounded_rectangle((W/2-tw/2-30,500,W/2+tw/2+30,560),30,fill=HI); ctext(d,530,"low ticket",pill,CR)
# small product cards floating (like the computer icons in the ref)
for (x,y,r,lbl) in [(90,700,-8,"ebook"),(840,640,7,"course"),(110,1040,5,"template")]:
    c=Image.new('RGBA',(150,190),(0,0,0,0)); cd=ImageDraw.Draw(c); cd.rounded_rectangle((0,0,149,189),16,fill=CR)
    cd.rounded_rectangle((14,14,135,110),10,fill=HI); cd.text((75,150),lbl,font=f('Inter-SemiBold.otf',24),fill=DK,anchor='mm')
    c=c.rotate(r,expand=True,resample=Image.BICUBIC); shadow_paste(fr,c,(x,y),blur=16,op=90)
out['L02']=grain(fr,6)
# ---------- L03 brain + pill headline (BRAINS / glucose refs)
sc=Image.open('../pics/L03.jpg').convert('RGB'); a=np.asarray(sc).copy(); bgc=a[60,60]
a[260:420,300:760]=np.asarray(sc.crop((300,60,760,220)))  # paint over the generated pill with clean backdrop
fr=to_frame(Image.fromarray(a)).convert('RGBA')
fr=Image.fromarray(np.asarray(fr)).convert('RGBA'); d=ImageDraw.Draw(fr)
ctext(d,470,"the decision came from",f('Inter-Medium.otf',46),CR)
gw=play(150,'ExtraBold Italic'); tw=d.textlength("BURNOUT",font=gw)
d.rounded_rectangle((W/2-tw/2-44,545,W/2+tw/2+44,735),28,fill=CR)
ctext(d,632,"BURNOUT",gw,HI)
pur=ser(220); 
lay=Image.new('RGBA',(W,H),(0,0,0,0)); ImageDraw.Draw(lay).text((W/2,880),"pure",font=pur,fill=mix(HI,CR,0.15)+(235,),anchor='mm')
fr.alpha_composite(lay)
out['L03']=grain(vignette(fr,0.45),6)
# ---------- L04 hour calendar (2026 month-tile ref -> hours)
fr=Image.new('RGB',(W,H),BG); a=np.asarray(fr).astype(float)
yy,xx=np.mgrid[:H,:W]; band=np.exp(-((xx*0.8+yy*0.6-1500)/260)**2)[...,None]
fr=Image.fromarray(np.clip(a*(1-0.35*band)+0,0,255).astype(np.uint8)).convert('RGBA')
card=Image.new('RGBA',(760,1180),(0,0,0,0)); cd=ImageDraw.Draw(card)
grad=np.linspace(0,1,1180)[:,None,None]; cg=(np.array(HI)*(1-grad)+np.array(mix(HI,DK,0.75))*grad)*np.ones((1,760,1))
cimg=Image.fromarray(cg.astype(np.uint8)).convert('RGBA'); m=Image.new('L',(760,1180),0); ImageDraw.Draw(m).rounded_rectangle((0,0,759,1179),48,fill=255); cimg.putalpha(m); card=cimg; cd=ImageDraw.Draw(card)
cd.text((380,150),"10–12",font=f('InterDisplay-ExtraBold.otf',170),fill=CR,anchor='mm')
cd.text((380,260),"HOURS A DAY",font=f('Inter-SemiBold.otf',36),fill=mix(CR,HI,0.25),anchor='mm')
cd.line((150,320,150,370),fill=CR,width=4); cd.line((610,320,610,370),fill=CR,width=4); cd.line((150,320,610,320),fill=CR,width=4)
hrs=["8am","9am","10am","11am","12pm","1pm","2pm","3pm","4pm","5pm","6pm","7pm"]
for i,h in enumerate(hrs):
    r,c=divmod(i,4); x=110+c*140; y=430+r*170
    tile=Image.new('RGBA',(120,130),(0,0,0,0)); td=ImageDraw.Draw(tile)
    td.rounded_rectangle((0,8,119,129),18,fill=mix(CR,DK,0.35)); td.rounded_rectangle((0,0,119,118),18,fill=CR)
    td.text((60,60),h,font=f('Inter-SemiBold.otf',30),fill=HI if i<11 else mix(DK,CR,0.4),anchor='mm')
    card.alpha_composite(tile,(x,y))
cd.text((380,1050),"no breaks · no weekends",font=f('Inter-Medium.otf',32),fill=mix(CR,HI,0.2),anchor='mm')
shadow_paste(fr,card,(160,370),off=(20,40),blur=40,op=160)
out['L04']=grain(fr,6)
# ---------- L05 speaker at the desk (behind laptop), big condensed title
sc=Image.open('scenes/L05.jpg').convert('RGBA'); sp=speaker('12.5'); s=0.56; sp=sp.resize((int(sp.width*s),int(sp.height*s)),Image.LANCZOS)
sp=ImageEnhance.Brightness(sp).enhance(0.85)
o=sc.copy(); o.alpha_composite(sp,(512-sp.width//2,980-sp.height))
fg=Image.new('L',sc.size,0); fd=ImageDraw.Draw(fg); fd.rectangle((0,905,1024,1536),fill=255); fd.polygon([(255,745),(745,745),(760,1000),(240,1000)],fill=255)
o.paste(sc,(0,0),fg.filter(ImageFilter.GaussianBlur(2)))
fr=vignette(to_frame(o),0.5).convert('RGBA'); d=ImageDraw.Draw(fr)
lay=Image.new('RGBA',(W,H),(0,0,0,0)); ld=ImageDraw.Draw(lay)
ld.text((W/2,1360),"NO WEEKENDS",font=anton(190),fill=CR+(255,),anchor='mm',stroke_width=0)
ld.rectangle((140,1475,940,1530),fill=HI+(255,)); ld.text((W/2,1502),"fulfilling for clients, every single day",font=f('Inter-SemiBold.otf',30),fill=CR+(255,),anchor='mm')
sh=lay.filter(ImageFilter.GaussianBlur(14)); sh2=Image.new('RGBA',(W,H),(0,0,0,0)); sh2.putalpha(sh.split()[3].point(lambda v:v*0.7)); fr.alpha_composite(sh2); fr.alpha_composite(lay)
out['L05']=grain(fr,8)
# ---------- L06 speaker at the family table
sc=Image.open('scenes/L06.jpg').convert('RGBA'); sp=speaker('15.5'); s=0.36; sp=sp.resize((int(sp.width*s),int(sp.height*s)),Image.LANCZOS)
sp=ImageEnhance.Color(sp).enhance(0.9)
o=sc.copy(); o.alpha_composite(sp,(512-sp.width//2,330))
fg=Image.new('L',sc.size,0); fd=ImageDraw.Draw(fg); fd.rectangle((0,700,1024,1536),fill=255)
o.paste(sc,(0,0),fg.filter(ImageFilter.GaussianBlur(2)))
fr=vignette(to_frame(o),0.45).convert('RGBA')
lay=Image.new('RGBA',(W,H),(0,0,0,0)); ld=ImageDraw.Draw(lay)
ld.text((W/2,1420),"NO TIME",font=anton(220),fill=CR+(255,),anchor='mm')
ld.text((W/2,1560),"with my family or friends",font=ser(84),fill=CR+(255,),anchor='mm')
sh2=Image.new('RGBA',(W,H),(0,0,0,0)); sh2.putalpha(lay.filter(ImageFilter.GaussianBlur(14)).split()[3].point(lambda v:v*0.7)); fr.alpha_composite(sh2); fr.alpha_composite(lay)
out['L06']=grain(fr,8)
# ---------- L07 gym: speaker large in foreground
sc=Image.open('scenes/L07.jpg').convert('RGBA'); sp=speaker('17'); s=0.95; sp=sp.resize((int(sp.width*s),int(sp.height*s)),Image.LANCZOS)
bgf=to_frame(sc).filter(ImageFilter.GaussianBlur(3)).convert('RGBA')
lay=Image.new('RGBA',(W,H),(0,0,0,0)); ld=ImageDraw.Draw(lay)
ld.text((W/2,520),"SIMPLE THINGS",font=anton(170),fill=CR+(255,),anchor='mm')
ld.text((W/2,660),"hitting the gym · going out to eat",font=f('Inter-SemiBold.otf',36),fill=CR+(255,),anchor='mm')
sh2=Image.new('RGBA',(W,H),(0,0,0,0)); sh2.putalpha(lay.filter(ImageFilter.GaussianBlur(14)).split()[3].point(lambda v:v*0.7)); bgf.alpha_composite(sh2); bgf.alpha_composite(lay)
shadow_paste(bgf,sp,(W//2-sp.width//2,H-sp.height),off=(0,0),blur=30,op=160)
out['L07']=grain(vignette(bgf,0.45),8)
# ---------- L08 speaker, flying papers, untouched plate in front
sc=Image.open('scenes/L08.jpg').convert('RGBA'); fr=to_frame(sc).convert('RGBA')
sp=speaker('19.5'); s=0.85; sp=sp.resize((int(sp.width*s),int(sp.height*s)),Image.LANCZOS)
plate_src=to_frame(sc); pm=Image.new('L',(W,H),0); ImageDraw.Draw(pm).ellipse((-40,1180,800,1720),fill=255)
fr.alpha_composite(sp,(W-sp.width+40,H-sp.height))
fr.paste(plate_src,(0,0),pm.filter(ImageFilter.GaussianBlur(10)))
r=random.Random(5)
for i in range(16):
    w,h=r.randint(50,130),r.randint(40,110); col=[CR,HI,mix(CR,BG,0.3),DK][r.randrange(4)]
    p=Image.new('RGBA',(w,h),col+(255,)); p=p.rotate(r.randint(0,360),expand=True,resample=Image.BICUBIC)
    ang=r.uniform(0,2*math.pi); rad=r.uniform(300,470); x=int(700+rad*math.cos(ang)); y=int(780+rad*0.9*math.sin(ang))
    shadow_paste(fr,p,(x,y),blur=8,op=80)
d=ImageDraw.Draw(fr); lbl=f('Inter-SemiBold.otf',54); tw=d.textlength("missing meals",font=lbl)
d.rectangle((W/2-tw/2-30,330,W/2+tw/2+30,420),fill=DK); ctext(d,375,"missing meals",lbl,CR)
out['L08']=grain(vignette(fr,0.4),8)
# ---------- L09 keep editorial
out['L09']=Image.open('../L09.png')
# ---------- L10 B&W speaker popping out of a rust square on lined paper ("25 Year-old" ref)
fr=Image.new('RGB',(W,H),mix(CR,BG,0.12)); d=ImageDraw.Draw(fr)
for y in range(0,H,46): d.line((0,y,W,y),fill=mix(CR,BG,0.3),width=2)
fr=vignette(fr,0.5).convert('RGBA')
sq=(250,760,830,1220); 
sh=Image.new('RGBA',(W,H),(0,0,0,0)); ImageDraw.Draw(sh).rectangle(sq,fill=(0,0,0,150)); fr.alpha_composite(sh.filter(ImageFilter.GaussianBlur(20)))
d=ImageDraw.Draw(fr); d.rectangle(sq,fill=HI)
sp=speaker('7'); s=0.62; sp=sp.resize((int(sp.width*s),int(sp.height*s)),Image.LANCZOS)
g=ImageOps.grayscale(sp.convert('RGB')); g=ImageEnhance.Contrast(g).enhance(1.25); g=g.convert('RGBA'); g.putalpha(sp.split()[3])
spx=540-g.width//2; spy=1220-g.height
# head above the square, body clipped to the square
head=Image.new('RGBA',(W,H),(0,0,0,0)); head.alpha_composite(g,(spx,spy))
clip=Image.new('L',(W,H),0); cdr=ImageDraw.Draw(clip); cdr.rectangle(sq,fill=255); cdr.rectangle((0,0,W,sq[1]+160),fill=255)
ha=ImageChops.multiply(head.split()[3],clip); head.putalpha(ha); fr.alpha_composite(head)
d=ImageDraw.Draw(fr)
ctext(d,1400,"DIGITAL",f('InterDisplay-ExtraBold.otf',230),mix(DK,(0,0,0),0.2))
tg=f('Inter-SemiBold.otf',40); tw=d.textlength("low ticket products",font=tg)
d.rectangle((W/2-tw/2-20,1525,W/2+tw/2+20,1590),fill=DK); ctext(d,1557,"low ticket products",tg,CR)
prod=Image.open('../pics/L10.jpg').convert('RGB')
for (box,xy,r) in [((60,560,400,1260),(40,1180),-6),((420,480,960,1240),(760,560),7)]:
    c=prod.crop(box); c=c.resize((int(c.width*0.5),int(c.height*0.5))).convert('RGBA')
    cm=Image.new('L',c.size,0); ImageDraw.Draw(cm).rounded_rectangle((0,0,c.width-1,c.height-1),14,fill=255); c.putalpha(cm)
    c=c.rotate(r,expand=True,resample=Image.BICUBIC); shadow_paste(fr,c,xy,blur=16,op=110)
ctext(d,560,"to my audience",ser(70),mix(DK,BG,0.2))
out['L10']=grain(fr,6)
# ---------- L11 numbered tabs + quote card + speaker overlapping (corecrew ref)
fr=Image.new('RGB',(W,H),mix(BG,CR,0.12)); d=ImageDraw.Draw(fr)
for x in range(0,W,108): d.line((x,0,x,H),fill=mix(BG,CR,0.22),width=2)
for y in range(0,H,108): d.line((0,y,W,y),fill=mix(BG,CR,0.22),width=2)
fr=fr.convert('RGBA'); d=ImageDraw.Draw(fr)
star=Image.new('RGBA',(400,400),(0,0,0,0)); ImageDraw.Draw(star).polygon([(200,0),(240,160),(400,200),(240,240),(200,400),(160,240),(0,200),(160,160)],fill=mix(BG,CR,0.3)+(255,)); fr.alpha_composite(star,(-60,180))
for i,t in enumerate(["01","02","03","04"]):
    x=120+i*170; act=i==3
    d.rounded_rectangle((x,560,x+140,630),35 if not act else 18,fill=HI if act else mix(BG,CR,0.4)); ctext(d,595,t,f('Inter-Medium.otf',32),CR if act else DK,x=x+70)
d.rounded_rectangle((120,650,900,1500),40,fill=CR); d.rectangle((630,610,800,680),fill=CR) if False else None
d.text((180,700),"“",font=play(260,'Black Italic'),fill=DK)
d.text((180,930),"which, by the way,\nif you're curious",font=f('Inter-Medium.otf',46),fill=DK,spacing=10)
d.text((176,1060),"Link",font=f('InterDisplay-SemiBold.otf',170),fill=DK)
d.text((176,1240),"in bio",font=f('InterDisplay-SemiBold.otf',170),fill=HI)
sp=speaker('25'); a=np.asarray(sp)[:,:,3].copy(); a[:, int(sp.width*0.78):]=0; sp.putalpha(Image.fromarray(a)); sp=sp.crop(sp.getbbox())
s=0.88; sp=sp.resize((int(sp.width*s),int(sp.height*s)),Image.LANCZOS)
shadow_paste(fr,sp,(W-sp.width+60,H-sp.height),off=(-20,0),blur=30,op=140)
out['L11']=grain(fr,6)
for k,im in out.items(): im.convert('RGB').save(f'{k}.png')
S=0.3; CW,CH=int(W*S),int(H*S); M=40; G=24; cols=6
sheet=Image.new('RGB',(M*2+cols*CW+(cols-1)*G, M+70+2*(CH+60)+M),(14,14,16)); sd=ImageDraw.Draw(sheet)
sd.text((M,M),"B3 · each line rebuilt from its own reference, with you in the scenes",font=f('Inter-Bold.otf',34),fill=(240,240,235))
for n,k in enumerate(sorted(out)):
    x=M+(n%cols)*(CW+G); y=M+70+(n//cols)*(CH+60)
    sheet.paste(out[k].convert('RGB').resize((CW,CH)),(x,y)); sd.text((x,y+CH+12),k,font=f('Inter-SemiBold.otf',24),fill=(220,220,215))
sheet.save('B3_frames_v2.png')
