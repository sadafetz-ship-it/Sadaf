"""v2 frames from the user's plan-page notes and references: Figma AI plates + real speaker stills + code type."""
import sys;sys.path.insert(0,"/tmp/claude-0/s/318028508740/scratchpad/bin")
from boards import *
PL="/tmp/claude-0/s/318028508740/scratchpad/plates/";OUT=WD+"boards_v2/";os.makedirs(OUT,exist_ok=True)
SCRIPT=FD+"pinyon-script-latin-400-normal.woff2";INTER_R="/usr/share/fonts/opentype/inter/Inter-Regular.otf";INTER_SB="/usr/share/fonts/opentype/inter/Inter-SemiBold.otf"
GREEN=(0x6E,0x9A,0x2B);LGREEN=(0xB7,0xCC,0x91);rnd=random.Random(5)
def plate(n,size=(W,H)):return Image.open(PL+n+".png").convert("RGBA").resize(size,Image.LANCZOS)
def save(n,img):img.save(OUT+n+".jpg",quality=92);print(n)
def crop_face(t,box):return frame(t).crop(box)
def photo(img,w,border=14,col=(246,244,238)):
    p=img.convert("RGB").resize((w,int(w*img.height/img.width)),Image.LANCZOS)
    o=Image.new("RGBA",(p.width+border*2,p.height+border*2),col+(255,));o.paste(p,(border,border));return o
def key_black(img,lo=18,hi=40):
    a=np.array(img.convert("RGB")).astype(np.float32);v=a.max(2);al=np.clip((v-lo)/(hi-lo),0,1)
    o=img.convert("RGBA");o.putalpha(Image.fromarray((cv2.GaussianBlur(al,(0,0),1.2)*255).astype(np.uint8)));return o
def dark_bottom(cv,y0=1300,op=200):
    g=np.zeros((H,W),np.float32);y=np.arange(H)[:,None];g[:]=np.clip((y-y0)/(H-y0),0,1)**1.2*op
    l=Image.new("RGBA",(W,H),(0,0,0,0));l.putalpha(Image.fromarray(g.astype(np.uint8)));cv.alpha_composite(l)
def chroma(img,px=3):
    r,g,b,a=img.split();return Image.merge("RGBA",(ImageChops.offset(r,px,0),g,ImageChops.offset(b,-px,0),a))
def scanlines(img,op=0.18,step=4):
    a=np.array(img).astype(np.float32);a[::step,:,:3]*=1-op;return Image.fromarray(a.astype(np.uint8),img.mode)
def dash_path(d,pts,col,w=8,dash=24,gap=16):dashed(d,pts,col,w=w,dash=dash,gap=gap)
def bez(p0,p1,p2,n=40):return [((1-t)**2*p0[0]+2*(1-t)*t*p1[0]+t*t*p2[0],(1-t)**2*p0[1]+2*(1-t)*t*p1[1]+t*t*p2[1]) for t in np.linspace(0,1,n)]
def arrow_head(d,p,q,col,w=5,L=26):
    ang=math.atan2(q[1]-p[1],q[0]-p[0])
    for s in (-0.5,0.5):d.line([q,(q[0]-L*math.cos(ang+s),q[1]-L*math.sin(ang+s))],fill=col,width=w)
def zoom_blur(img,cx,cy,strength=0.08,n=14):
    acc=np.zeros((img.height,img.width,4),np.float32)
    for i in range(n):
        s=1+strength*i/n;r=img.resize((int(img.width*s),int(img.height*s)),Image.BILINEAR)
        x0=int(cx*s-cx);y0=int(cy*s-cy);acc+=np.array(r.crop((x0,y0,x0+img.width,y0+img.height))).astype(np.float32)
    return Image.fromarray((acc/n).astype(np.uint8),img.mode)

# ---- S02 "a particular way now," : one path drawn and marked on the receding road (ref: logo at the end of a perspective road)
cv=plate("s02_path");d=ImageDraw.Draw(cv)
apex=(W/2,1015)
# faint paths not taken
for side in (-1,1):
    pts=bez((W/2+side*260,H),(W/2+side*560,1500),(W/2+side*980,1180));dash_path(d,pts,(255,255,255,70),w=6,dash=18,gap=18)
# the chosen path: winding dashed line up the road to the marker
pts=bez((W/2-120,H),(W/2+230,1500),(W/2-40,1230))+bez((W/2-40,1230),(W/2-150,1120),apex)[1:]
d.line([(x,y) for x,y in pts],fill=(*LGREEN,90),width=26);dash_path(d,pts,(250,252,244,255),w=10,dash=30,gap=18)
tile=crop_face(1.0,(120,80,960,920)).resize((300,300),Image.LANCZOS);m=Image.new("L",(300,300),0);ImageDraw.Draw(m).rounded_rectangle([0,0,299,299],radius=44,fill=255)
t=Image.new("RGBA",(324,324),(0,0,0,0));ImageDraw.Draw(t).rounded_rectangle([0,0,323,323],radius=54,fill=GREEN+(255,));tt=tile.convert("RGBA");tt.putalpha(m);t.alpha_composite(tt,(12,12))
place(cv,chroma(t,3),W/2,apex[1]-170)
pin=Image.new("RGBA",(90,120),(0,0,0,0));pd=ImageDraw.Draw(pin);pd.ellipse([5,0,85,80],fill=(250,252,244,255));pd.polygon([(14,58),(76,58),(45,118)],fill=(250,252,244,255));pd.ellipse([28,22,62,56],fill=GREEN+(255,))
place(cv,pin,apex[0],apex[1]-2,sh=True)
lab=text_layer("THIS WAY",F(INTER_SB,40),(40,60,24),track=0.12);place(cv,lab,W/2+270,apex[1]-170,rot=0,sh=False)
save("S02",finish(scanlines(cv,0.08,3),"a particular","way now,",0.35,5))

# ---- S03 "switches in me": torn scrap with a brass clip, word on the paper, blurred landscape behind
cv=plate("s03_bg");paper=key_black(Image.open(PL+"s03_paper.png"))
bb_=paper.getbbox();paper=paper.crop(bb_);paper=paper.resize((900,int(900*paper.height/paper.width)),Image.LANCZOS)
pw=text_layer("switches",F(INTER_SB,150),(24,22,20),track=-0.04);pw=chroma(pw.filter(ImageFilter.GaussianBlur(0.8)),2)
paper.alpha_composite(pw,(int(paper.width/2-pw.width/2),int(paper.height*0.58-pw.height/2)))
place(cv,paper,W/2,1000,rot=-1.5)
save("S03",finish(cv,"","in me",0.45,7))

# ---- S04 "that passion": clipboard collage, speaker photos + Figma AI passion photos, script title
cv=plate("s04_board");d=ImageDraw.Draw(cv)
pa=Image.open(PL+"s04_passion.png").convert("RGB");q=[pa.crop((0,0,505,505)),pa.crop((519,0,1024,505)),pa.crop((0,519,505,1024)),pa.crop((519,519,1024,1024))]
ti=text_layer("Passion",F(SCRIPT,190),(36,28,30));place(cv,ti,330,370,rot=-4,sh=False)
small=text_layer("that passion you're looking for.",F(SERIF_I,40),(70,60,58));place(cv,small,420,500,rot=-4,sh=False)
host1=photo(crop_face(1.0,(60,60,1020,1020)),300);host2=photo(crop_face(7.0,(80,120,1000,1040)),280)
place(cv,host1,250,640,rot=-3);place(cv,photo(q[0],250),520,640,rot=2)
place(cv,photo(q[1],250),230,930,rot=2);place(cv,host2,500,960,rot=-2)
# polaroid stack on the right with clip
pol=Image.new("RGBA",(420,900),(244,242,236,255));pp=crop_face(5.0,(40,0,1040,1000)).resize((380,380),Image.LANCZOS);pol.paste(pp,(20,20))
pol.paste(q[2].resize((380,250)),(20,415));pol.paste(q[3].resize((380,200)),(20,680))
place(cv,pol,820,1010,rot=3)
body=["He says passion is something","you can switch on and activate."]
for i,l in enumerate(body):place(cv,text_layer(l,F(SERIF_I,40),(60,52,50)),330,1195+i*48,rot=-2,sh=False)
dark_bottom(cv,1350,215)
save("S04",finish(cv,"that","passion",0.45,7))

# ---- S06 "but actually you're / not in it": crowd from behind, the guest lit in the middle, spaced serif words
cv=plate("s06_crowd");base=cv.copy()
co=cutout(16.0,fade=(0.55,0.7)).convert("RGBA");bb=co.getbbox();co=co.crop(bb)
g=np.array(co).astype(np.float32);lum=g[...,:3].mean(2,keepdims=True);g[...,:3]=g[...,:3]*0.45+lum*0.55;co=Image.fromarray(g.astype(np.uint8),"RGBA")
co=co.resize((int(co.width*0.42),int(co.height*0.42)),Image.LANCZOS);al=np.array(co.getchannel("A"))[:int(co.height*0.25)];hx=int(np.mean(np.where(al>128)[1]))
glow=Image.new("RGBA",(W,H),(0,0,0,0));ImageDraw.Draw(glow).ellipse([W/2-200,590,W/2+200,990],fill=(*LGREEN,235));cv.alpha_composite(glow.filter(ImageFilter.GaussianBlur(26)))
cv.alpha_composite(co,(int(W/2-hx),690))
# put the crowd back in front of her: dark pixels of the plate below the heads line
pa_=np.array(base).astype(np.float32);v=pa_[...,:3].max(2);m=np.clip((150-v)/40,0,1);m[:760]=0;m=cv2.GaussianBlur(cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((7,7))),(0,0),1.2)
front=base.copy();front.putalpha(Image.fromarray((m*255).astype(np.uint8)));cv.alpha_composite(front)
for w_,x_ in [("not",260),("in",560),("it.",820)]:place(cv,chroma(text_layer(w_,F(SERIF_I,96),(30,28,28),track=-0.03),2),x_,560,sh=False)
dark_bottom(cv,1380,150)
save("S06",finish(scanlines(cv,0.1,4),"but actually you're","not in it",0.4,6))

# ---- S08 "the right energy,": energetic person, scan box with corner ticks, label + curved arrow
cv=plate("s08_energy");d=ImageDraw.Draw(cv)
bx=[150,220,760,1080];reg=cv.crop(bx);reg=scanlines(chroma(reg,4),0.25,4)
tint=Image.new("RGBA",reg.size,(255,255,255,26));reg.alpha_composite(tint);cv.paste(reg,bx[:2])
d.rectangle(bx,outline=(255,255,255,150),width=2);L=46
for (x,y,sx,sy) in [(bx[0],bx[1],1,1),(bx[2],bx[1],-1,1),(bx[0],bx[3],1,-1),(bx[2],bx[3],-1,-1)]:
    d.line([(x,y),(x+sx*L,y)],fill=(255,255,255),width=6);d.line([(x,y),(x,y+sy*L)],fill=(255,255,255),width=6)
lab=text_layer("Energy",F(INTER_SB,110),(255,255,255),track=-0.05);place(cv,lab,880,300,sh=True)
arc=bez((930,370),(1000,560),(785,640),30);d.line(arc,fill=(255,255,255),width=5);arrow_head(d,arc[-3],arc[-1],(255,255,255),5)
s=text_layer("the right",F(SERIF_I,84),(255,255,255));place(cv,s,470,1170,sh=True)
dark_bottom(cv,1320,190)
save("S08",finish(cv,"So you've got to have the right","energy,",0.45,7))

# ---- S09 "that I feel in you.": retro computer in the green landscape, words written on the screen
cv=plate("s09_computer");a=np.array(cv.convert("RGB")).astype(int)
cy_=((a[...,1]>200)&(a[...,2]>200)&(a[...,0]<150));ys,xs=np.where(cy_);sx0,sx1,sy0,sy1=np.percentile(xs,2),np.percentile(xs,98),np.percentile(ys,2),np.percentile(ys,98)
scr=Image.new("RGBA",cv.size,(0,0,0,0));sd=ImageDraw.Draw(scr)
f=F(SCRIPT,74);tx=text_layer("feel in you.",f,(18,70,72));scr.alpha_composite(tx,(int((sx0+sx1)/2-tx.width/2),int((sy0+sy1)/2-tx.height/2+6)))
sd.line([(sx0+24,sy1-28),(sx1-24,sy1-28)],fill=(18,70,72,120),width=3)
cv.alpha_composite(scr.filter(ImageFilter.GaussianBlur(0.6)))
sky=text_layer("that I",F(INTER_XB,150),(250,252,255),track=-0.05);sky=sky.filter(ImageFilter.GaussianBlur(2.5));sky.putalpha(sky.getchannel("A").point(lambda v:int(v*0.85)))
place(cv,sky,W/2,700,sh=False)
blur=cv.filter(ImageFilter.GaussianBlur(5));mask=Image.new("L",cv.size,0);ImageDraw.Draw(mask).rectangle([sx0-200,sy0-260,sx1+330,sy1+380],fill=255)
cv=Image.composite(cv,blur,mask.filter(ImageFilter.GaussianBlur(90)))
dark_bottom(cv,1380,170)
save("S09",finish(cv,"that I","feel in you.",0.5,7))

# ---- S10 "and the right connection": envelope on the green cutting mat, both speakers' photos coming out of it
cv=plate("s10_mat");env=key_black(Image.open(PL+"s10_envelope.png"),8,24)
ex0,ey0,ex1,ey1=380,40,1160,925;env=env.crop((ex0,ey0,ex1,ey1));sc=760/env.width;env=env.resize((760,int(env.height*sc)),Image.LANCZOS)
front=env.copy();fm=Image.new("L",env.size,0)
P=lambda x,y:((x-ex0)*sc,(y-ey0)*sc)
ImageDraw.Draw(fm).polygon([P(380,392),P(700,586),P(835,586),P(1160,392),P(1160,925),P(380,925)],fill=255);front.putalpha(ImageChops.multiply(front.getchannel("A"),fm))
ox,oy=int(W/2-env.width/2),640
cv.alpha_composite(env,(ox,oy))
host=photo(crop_face(1.0,(120,60,960,900)),300);guest=photo(crop_face(23.2,(140,120,980,960)),300)
place(cv,host,W/2-120,oy+300,rot=-9);place(cv,guest,W/2+130,oy+250,rot=7)
fl=front.copy();cv.alpha_composite(fl,(ox,oy))
dark_bottom(cv,1400,160)
save("S10",finish(cv,"and the right","connection",0.5,7))

# ---- S12 "But if you've got the right energy": no talking head - giant ENERGY band, guest pictures around with zoom blur
cv=Image.new("RGBA",(W,H),(8,8,8,255))
top=photo(crop_face(19.0,(0,150,1080,900)),940,border=0);cv.alpha_composite(top,(70,180))
main=photo(crop_face(33.5,(130,330,950,1000)),860,border=0);cv.alpha_composite(main,(110,1010))
for t_,x_ in ((25.0,-170),(14.0,990)):
    sp=photo(crop_face(t_,(200,250,900,1250)),300,border=0);cv.alpha_composite(sp,(x_,560))
zb=zoom_blur(cv,W/2,930,0.16,18);m=np.zeros((H,W),np.float32);y,x=np.mgrid[0:H,0:W];r=np.sqrt(((x-W/2)/560)**2+((y-930)/700)**2)
m=np.clip((r-0.55)/0.45,0,1);cv=Image.composite(zb,cv,Image.fromarray((m*255).astype(np.uint8)))
band=text_layer("ENERGY",F(ANTON,330),(255,255,255),track=0.01);gl=Image.new("RGBA",band.size,(*LGREEN,0));gl.putalpha(band.getchannel("A").filter(ImageFilter.GaussianBlur(26)).point(lambda v:int(v*0.85)))
strip=Image.new("RGBA",(W,300),(0,0,0,150));cv.alpha_composite(strip.filter(ImageFilter.GaussianBlur(20)),(0,790))
place(cv,gl,W/2,920,sh=False);place(cv,band,W/2,920,sh=True)
dark_bottom(cv,1420,190)
save("S12",finish(cv,"But if you've got the right","energy",0.45,7))
