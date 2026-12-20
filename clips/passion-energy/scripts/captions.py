"""Word-by-word captions: thin setup line + bold gradient line, slide-up per word, per-word SFX.
usage: captions.py video_in words.json audio.wav out.mp4 [groups.json]"""
import json,sys,subprocess,wave,numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
VID,WORDS,AUD,OUT=sys.argv[1:5]
FPS=30;W,H=1080,1920
F_SET="/usr/share/fonts/opentype/inter/Inter-Light.otf";F_HERO="/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf"
SET_PX,HERO_PX=58,124;X0=92;BASE_HERO=1530;GAP=18          # lower third: block sits ~1380-1560 of 1920
G0,G1=(0xF5,0xF8,0xF0),(0xB7,0xCC,0x91)                     # near-white -> light tint of the chosen accent (palette C palm green #6E9A2B at 50 %), per word
# caption groups: (setup words, bold words) in spoken order
GROUPS=[("Do you think it can","change?"),("So I might","present"),("a particular","way now,"),("and then something","changes,"),
("","switches in me"),("that I can","activate"),("that","passion"),("you're looking for.",""),("You","have to,"),
("because why are you going to have","passion?"),("You might think you've got the","passion,"),("but actually you're","not in it"),
("to be","passionate about it."),("You can't","have that."),("So you've got to have the right","energy,"),("the right","vibe"),
("that, you know, there's got to be","something"),("that I","feel in you."),("Do we have the right","energy"),("and the right","connection"),
("going on","here?"),("Sometimes you","have that"),("and it","doesn't work out."),("And that's","okay as well."),
("But if you've got the right","energy"),("and you're","in it.")]
if len(sys.argv)>5: GROUPS=[tuple(g) for g in json.load(open(sys.argv[5]))]
# ---- word timings, snapped to voiced onsets
W_=[w for s in json.load(open(WORDS)) for w in s["words"]]
wv=wave.open(AUD);sr=wv.getframerate();a=np.frombuffer(wv.readframes(wv.getnframes()),np.int16).astype(float)
def db(t):s=a[int(t*sr):int((t+.01)*sr)];return 20*np.log10(np.sqrt((s**2).mean())+1) if len(s) else 0
def onset(t):
    if db(t)>=42: return t
    for k in range(40):
        if db(t+k*.01)>=42: return t+k*.01
    return t
items=[];wi=0
for gi,(st,bo) in enumerate(GROUPS):
    for kind,txt in (("set",st),("bold",bo)):
        for tok in txt.split():
            w=W_[wi];assert w["w"].strip().lower().strip(".,?")==tok.lower().strip(".,?"),(w,tok);wi+=1
            items.append(dict(g=gi,kind=kind,txt=tok,t=onset(w["s"]),e=w["e"]))
assert wi==len(W_),(wi,len(W_))
# group in/out
for gi in range(len(GROUPS)):
    ws=[x for x in items if x["g"]==gi];nxt=[x for x in items if x["g"]==gi+1]
    end=max(x["e"] for x in ws)+0.45
    out=min(end,nxt[0]["t"]-0.03) if nxt else max(x["e"] for x in ws)+0.6
    for x in ws:x["gout"]=out
# ---- layout per group
fs=ImageFont.truetype(F_SET,SET_PX)
def hero_font(txt):
    px=HERO_PX
    while True:
        f=ImageFont.truetype(F_HERO,px);w=sum(f.getlength(t) for t in txt.split())+f.getlength(" ")*0.8*(len(txt.split())-1)-0.04*px*len(txt)
        if w<=900 or px<70:return f,px
        px-=4
def word_img(tok,font,px,track,grad):
    w=int(font.getlength(tok)+abs(track)*px*len(tok)+40);h=int(px*1.5)
    m=Image.new("L",(w,h),0);d=ImageDraw.Draw(m);x=10
    for ch in tok:
        d.text((x,int(px*0.15)),ch,font=font,fill=255);x+=font.getlength(ch)+track*px
    bb=m.getbbox();m=m.crop((0,0,int(x)+10,h))
    if grad:
        g=np.linspace(0,1,m.width)[None,:,None];col=(np.array(G0)*(1-g)+np.array(G1)*g)*np.ones((h,1,1))
    else: col=np.full((h,m.width,3),250.0)
    img=Image.fromarray(np.dstack([col,np.array(m)[:,:,None]]).astype(np.uint8),"RGBA")
    return img,int(x)-10
lay={}
for gi,(st,bo) in enumerate(GROUPS):
    hf,hpx=hero_font(bo) if bo else (None,HERO_PX)
    ws=[x for x in items if x["g"]==gi];xs=X0;xb=X0
    y_set=BASE_HERO-(hpx*1.05 if bo else 0)-GAP-SET_PX*1.2 if bo else BASE_HERO-SET_PX*1.2
    for x in ws:
        if x["kind"]=="set":
            im,adv=word_img(x["txt"],fs,SET_PX,-0.01,False);x["img"]=im;x["pos"]=(xs-10,int(y_set));xs+=adv+fs.getlength(" ")
        else:
            im,adv=word_img(x["txt"],hf,hpx,-0.04,True);x["img"]=im;x["pos"]=(xb-10,int(BASE_HERO-hpx*1.05));xb+=adv+hf.getlength(" ")*0.8
# ---- animation
def eo(p):p=min(max(p,0),1);return 1-(1-p)**3
def frame_overlay(t):
    L=Image.new("RGBA",(W,H),(0,0,0,0))
    for x in items:
        lead=3/FPS if x["kind"]=="bold" else 1/FPS
        t0=x["t"]-lead
        if t<t0 or t>x["gout"]+4/FPS: continue
        p=(t-t0)/(7/FPS);e=eo(p)
        dy=(1-e)*(40 if x["kind"]=="bold" else 30)
        op=min(1,(t-t0)/(4/FPS))
        if t>x["gout"]: q=(t-x["gout"])/(4/FPS);op*=1-q;dy-=12*eo(q)
        im=x["img"]
        if x["kind"]=="bold" and p<1: im=im.filter(ImageFilter.GaussianBlur(10*(1-e)))
        if op<1: im=im.copy();im.putalpha(Image.fromarray((np.array(im.getchannel("A"))*max(op,0)).astype(np.uint8)))
        L.alpha_composite(im,(int(x["pos"][0]),int(x["pos"][1]+dy)))
    sh=Image.new("RGBA",(W,H),(0,0,0,0));sh.putalpha(L.getchannel("A").point(lambda v:int(v*0.45)).filter(ImageFilter.GaussianBlur(14)))
    out=Image.new("RGBA",(W,H),(0,0,0,0));out.alpha_composite(sh,(0,6));out.alpha_composite(L)
    return out
# ---- render
dec=subprocess.Popen(["ffmpeg","-v","error","-i",VID,"-f","rawvideo","-pix_fmt","rgb24","-"],stdout=subprocess.PIPE)
enc=subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r","30","-i","-","-c:v","libx264","-preset","slow","-crf","17","-pix_fmt","yuv420p","/tmp/claude-0/s/318028508740/scratchpad/work/_cap_v.mp4"],stdin=subprocess.PIPE)
n=0
while True:
    buf=dec.stdout.read(W*H*3)
    if len(buf)<W*H*3:break
    fr=Image.frombytes("RGB",(W,H),buf).convert("RGBA");fr.alpha_composite(frame_overlay(n/FPS));enc.stdin.write(fr.convert("RGB").tobytes());n+=1
enc.stdin.close();enc.wait()
# ---- sfx: a crisp "tak" on every word (deeper, louder tak on bold words), transient on the word's pop-in
S="/tmp/claude-0/s/318028508740/scratchpad/sfx/"
def load(f):
    r=subprocess.run(["ffmpeg","-v","error","-i",f,"-ac","2","-ar","48000","-f","f32le","-"],capture_output=True,check=True).stdout
    return np.frombuffer(r,np.float32).reshape(-1,2)
SND={"set":load(S+"tak_small.wav")*10**(-9/20),"bold":load(S+"tak_bold.wav")*10**(-7/20)}
dur=n/FPS;trk=np.zeros((int(dur*48000)+48000,2),np.float32)
for x in items:
    t=x["t"]-(3/FPS if x["kind"]=="bold" else 1/FPS)+1/FPS     # transient lands as the word pops in
    k=int(max(t,0)*48000);snd=SND[x["kind"]];trk[k:k+len(snd)]+=snd[:len(trk)-k]
trk[:].tofile("/tmp/claude-0/s/318028508740/scratchpad/work/_sfx.f32")
subprocess.run(["ffmpeg","-v","error","-y","-i","/tmp/claude-0/s/318028508740/scratchpad/work/_cap_v.mp4","-i",VID,
  "-f","f32le","-ar","48000","-ac","2","-i","/tmp/claude-0/s/318028508740/scratchpad/work/_sfx.f32",
  "-filter_complex","[1:a]aresample=48000[v];[v][2:a]amix=inputs=2:normalize=0:duration=first,alimiter=limit=0.84:level=disabled[a]",
  "-map","0:v","-map","[a]","-c:v","copy","-c:a","aac","-b:a","192k","-movflags","+faststart",OUT],check=True)
json.dump([{k:v for k,v in x.items() if k!="img"} for x in items],open(OUT+".cues.json","w"),indent=0)
print("frames",n,"words",len(items),"groups",len(GROUPS))
