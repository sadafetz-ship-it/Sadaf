import sys;sys.path.insert(0,"/tmp/claude-0/s/318028508740/scratchpad/bin")
from boards import *
OUT=WD+"boards/";os.makedirs(OUT,exist_ok=True)
def save(n,img):img.save(OUT+n+".jpg",quality=92);print(n)
def footage(t,zoom=1.0):
    f=frame(t).convert("RGBA")
    if zoom!=1:f=f.resize((int(W*zoom),int(H*zoom)),Image.LANCZOS).crop((int(W*(zoom-1)/2),int(H*(zoom-1)/2),int(W*(zoom-1)/2)+W,int(H*(zoom-1)/2)+H))
    return f
# S01 hook: host + title top 25 %
cv=footage(0.9);d=ImageDraw.Draw(cv)
g=Image.new("RGBA",(W,H),(0,0,0,0));ImageDraw.Draw(g).rectangle([0,0,W,520],fill=(0,0,0,150));cv.alpha_composite(g.filter(ImageFilter.GaussianBlur(60)))
for i,(t,sz,col) in enumerate([("CAN PASSION",150,(255,255,255)),("BE SWITCHED ON?",150,AMBER)]):
    l=text_layer(t,F(ANTON,sz),col,track=0.0);place(cv,l,W/2,175+i*165,sh=True)
save("S01",finish(cv,"Do you think it can","change?",0.35,4))
# S02 torn photo on wood + NOW tag
cv=wood().convert("RGBA");p=torn_photo(frame(2.6).crop((60,120,1020,1180)),700)
place(cv,p,W/2,640,rot=-3);place(cv,tape(),W/2-200,215,rot=-28,sh=False);place(cv,tape(),W/2+230,240,rot=24,sh=False)
tag=chip("NOW",F(ARCH,84),AMBER+(255,),(25,18,12));place(cv,tag,W/2+285,1010,rot=7)
l=text_layer("a particular way",F(SERIF_I,92),(245,238,228));place(cv,l,W/2-80,1175,rot=-2,sh=True)
save("S02",finish(cv,"a particular","way now,"))
# S03 light switch on red spotlight stage
cv=spotlight().convert("RGBA");place(cv,switch(True),W/2,720)
on=text_layer("ON",F(ARCH,64),(255,236,220));place(cv,on,W/2,420,sh=False)
glow=Image.new("RGBA",(W,H),(0,0,0,0));ImageDraw.Draw(glow).ellipse([W/2-260,450,W/2+260,990],fill=(255,120,90,60));cv.alpha_composite(glow.filter(ImageFilter.GaussianBlur(80)))
save("S03",finish(cv,"","switches in me",0.45))
# S04 host cut-out under red spotlight, giant ghost PASSION behind
cv=spotlight((150,16,14),(16,2,3)).convert("RGBA")
gt=text_layer("PASSION",F(ANTON,300),(255,96,72));gt.putalpha(gt.getchannel("A").point(lambda v:int(v*0.7)));place(cv,gt,W/2,330,sh=False)
co=cutout(8.0,fade=(0.5,0.66),drop_light=True);place(cv,co.resize((int(W*0.74),int(H*0.74))),W/2,H*0.62,sh=False)
save("S04",finish(cv,"that","passion",0.5))
# S05 guest talking head
save("S05",finish(footage(12.6),"because why are you going to have","passion?",0.3,3))
# S06 wood board: tilted PASSION with red dashed slash + torn B/W photo
cv=wood(0.45).convert("RGBA")
pl=text_layer("PASSION",F(ARCH,170),(246,242,236),track=-0.02);place(cv,pl,W/2,250,rot=6)
d=ImageDraw.Draw(cv);dashed(d,[(110,330),(330,170),(520,330),(720,150),(980,300)],RED+(255,),w=12)
p=torn_photo(frame(15.6).crop((90,60,990,1120)),600,bw=True);place(cv,p,W/2+40,800,rot=-4)
q=text_layer("you're not in it",F(CAVEAT,80),(250,240,220));place(cv,q,W/2-150,1225,rot=-5,sh=True)
save("S06",finish(cv,"but actually you're","not in it",0.5))
# S07 blackout beat with window-light gobo
y,x=np.mgrid[0:H,0:W].astype(np.float32);gob=((np.sin((x*0.75+y*0.45)/38)>0.35)&(x+y*0.6<1500)&(x+y*0.6>500)).astype(np.float32)
gob=cv2.GaussianBlur(gob,(0,0),9)*0.22;base=np.dstack([gob*255,gob*236,gob*205])+8
cv=Image.fromarray(np.clip(base,0,255).astype(np.uint8)).convert("RGBA");save("S07",finish(cv,"You can't","have that.",0.3,8))
# S08 retro computer on green field, ENERGY on screen with selection box + cursor
cv=green_field().convert("RGBA");pc,scr=computer(560);d=ImageDraw.Draw(pc)
sx0,sy0,sx1,sy1=scr;cx=(sx0+sx1)/2;cy=(sy0+sy1)/2
e=text_layer("energy",F(INTER_XB,118),(20,70,30),track=-0.05);pc.alpha_composite(e,(int(cx-e.width/2),int(cy-e.height/2-20)))
bx=[cx-e.width/2+4,cy-e.height/2+4,cx+e.width/2-4,cy+e.height/2-30];d.rectangle(bx,outline=(40,40,40),width=3)
for hx,hy in [(bx[0],bx[1]),(bx[2],bx[1]),(bx[0],bx[3]),(bx[2],bx[3])]:d.rectangle([hx-8,hy-8,hx+8,hy+8],fill=(20,20,20))
s=text_layer("the right",F(INTER_L,40),(60,60,60));pc.alpha_composite(s,(int(cx-s.width/2),int(bx[3]+10)))
d.polygon([(bx[0]-6,bx[3]+6),(bx[0]-6,bx[3]+50),(bx[0]+6,bx[3]+38),(bx[0]+20,bx[3]+60),(bx[0]+28,bx[3]+56),(bx[0]+16,bx[3]+34),(bx[0]+32,bx[3]+32)],fill=(255,255,255),outline=(0,0,0))
place(cv,pc,W/2,740);star=Image.new("RGBA",(360,360),(0,0,0,0));sd=ImageDraw.Draw(star)
sd.polygon([(180+170*math.cos(math.pi/2+i*math.pi/5)*(1 if i%2==0 else 0.45),180-170*math.sin(math.pi/2+i*math.pi/5)*(1 if i%2==0 else 0.45)) for i in range(10)],fill=(40,110,30))
cv.alpha_composite(star.rotate(12,expand=True),(700,260));place(cv,pc,W/2,740)
save("S08",finish(cv,"So you've got to have the right","energy,",0.4))
# S09 dark desk: monitor with three sticky notes
cv=Image.new("RGBA",(W,H),(26,20,16,255));y,x=np.mgrid[0:H,0:W];lamp=np.exp(-(((x-760)/520)**2+((y-300)/520)**2))
cv=Image.fromarray(np.clip(np.dstack([26+lamp*120,20+lamp*86,16+lamp*52]),0,255).astype(np.uint8)).convert("RGBA")
pc,scr=computer(540,dark=True);place(cv,pc,W/2,760)
for (t,c,xx,yy,r) in [("energy",(250,214,120),W/2-215,470,-7),("vibe",(160,220,200),W/2+10,430,4),("feeling",(246,170,180),W/2+235,485,-3)]:place(cv,sticky(t,c,210),xx,yy,rot=r)
save("S09",finish(cv,"that I","feel in you.",0.45))
# S10 cutting mat: envelope + two torn photos + dashed S-curve + CONNECTION chip
cv=mat().convert("RGBA");env=Image.new("RGBA",(620,400),(0,0,0,0));ed=ImageDraw.Draw(env)
ed.rectangle([0,0,620,400],fill=(196,160,112));ed.polygon([(0,0),(310,220),(620,0)],fill=(176,140,96));ed.line([(0,400),(310,200),(620,400)],fill=(160,124,84),width=4)
place(cv,env,W/2,1060,rot=3)
a=torn_photo(frame(2.6).crop((120,160,960,1000)),330);b=torn_photo(frame(25.0).crop((120,160,960,1000)),330)
place(cv,a,W/2-230,560,rot=-8);place(cv,b,W/2+235,600,rot=7)
d=ImageDraw.Draw(cv);pts=[(W/2-230+120*math.sin(k/10*math.pi)*0+ (460*k/20),760-140*math.sin(k/20*math.pi)) for k in range(21)]
cur=[(W/2-230+ (460*k/24), 790+110*math.sin(k/24*2*math.pi)) for k in range(25)];dashed(d,cur,AMBER+(255,),w=11,dash=22,gap=14)
for (px_,py_) in (cur[0],cur[-1]):d.ellipse([px_-14,py_-14,px_+14,py_+14],fill=AMBER+(255,))
place(cv,chip("CONNECTION",F(ARCH,70),(20,20,20,255),AMBER),W/2,355,rot=-2)
save("S10",finish(cv,"and the right","connection",0.4))
# S11 wide angle footage
save("S11",finish(footage(28.4),"and it","doesn't work out.",0.3,3))
# S12 guest cut-out in front of giant ENERGY on deep amber field
y,x=np.mgrid[0:H,0:W].astype(np.float32);dd=np.sqrt(((x-W/2)/800)**2+((y-700)/1000)**2)[...,None]
cv=Image.fromarray(np.clip(np.array([214,120,46])*(1-dd)+np.array([40,16,6])*dd,0,255).astype(np.uint8)).convert("RGBA")
gt=text_layer("ENERGY",F(ANTON,330),(255,228,190));gt.putalpha(gt.getchannel("A").point(lambda v:int(v*0.85)));place(cv,gt,W/2,330,sh=False)
co=cutout(32.3,fade=(0.5,0.66),drop_light=True);place(cv,co.resize((int(W*0.86),int(H*0.86))),W/2,H*0.6,sh=False)
save("S12",finish(cv,"But if you've got the right","energy",0.55))
# S13 payoff close-up
save("S13",finish(footage(34.4,1.06),"and you're","in it.",0.35,3))
