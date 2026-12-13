"""Pictorial storyboard v2: scenes chosen with the premium-short-form-editor decision order and rhythm rules.
Everything is built from the footage, speaker cut-outs and the house style (Inter Light + Inter ExtraBold gradient,
amber accent, light paper + rough cloth + halftone). No reference images, no reference-derived plates."""
import sys, os, json, math
sys.path.insert(0, os.path.dirname(__file__))
from sb_lib import *

INKA=INK+(255,)
def P(): return paper_bg()
def lab(d,x,y,t,size=30,col=INK,font=None,anchor='la',track=0.12):
    f=ImageFont.truetype(font or BOLD,size); t=t.upper(); tr=size*track
    if anchor=='ma': x=x-tw(d,t,f,tr)/2
    tdraw(d,x,y,t,f,col,tr)
def chip(im,x,y,text,dark=True,size=52):
    d=ImageDraw.Draw(im); f=ImageFont.truetype(BOLD,size); w=d.textlength(text,font=f)+size*1.2; h=size*1.7
    sh=Image.new('RGBA',im.size,(0,0,0,0)); ImageDraw.Draw(sh).rounded_rectangle([x,y+8,x+w,y+h+8],radius=h/2,fill=(0,0,0,90)); im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(10)))
    d=ImageDraw.Draw(im); d.rounded_rectangle([x,y,x+w,y+h],radius=h/2,fill=INK if dark else (245,167,58)); d.text((x+size*0.6,y+size*0.3),text,font=f,fill=(255,255,255) if dark else INK)
def dotgrid(im,box,sp=12,col=(29,25,20,22)):
    d=ImageDraw.Draw(im); x0,y0,x1,y1=box
    for y in range(y0,y1,sp):
        for x in range(x0,x1,sp): d.ellipse([x-1.3,y-1.3,x+1.3,y+1.3],fill=col)
def aa(fn,scale=2):
    """draw vector graphics at 2x then downsample for smooth strokes"""
    big=Image.new('RGBA',(W*scale,H*scale),(0,0,0,0)); fn(ImageDraw.Draw(big),scale); return big.resize((W,H),Image.LANCZOS)
def venn(im,state):
    cx,cy,r,off=W/2,860,300,190
    def g(d,s):
        for i,(x,lbl) in enumerate([(cx-off,'sensitivity'),(cx+off,'ADHD')]):
            if state>=i+1: d.ellipse([(x-r)*s,(cy-r)*s,(x+r)*s,(cy+r)*s],outline=DEEP+(255,),width=5*s)
    lens=Image.new('L',im.size,0); ld=ImageDraw.Draw(lens)
    if state>=3:
        a=Image.new('L',im.size,0); ImageDraw.Draw(a).ellipse([cx-off-r,cy-r,cx-off+r,cy+r],fill=255)
        b=Image.new('L',im.size,0); ImageDraw.Draw(b).ellipse([cx+off-r,cy-r,cx+off+r,cy+r],fill=255)
        lens=Image.fromarray(np.minimum(np.array(a),np.array(b)))
        fill=Image.new('RGBA',im.size,(245,167,58,70)); fill.putalpha(lens.point(lambda v:v*70//255)); im.alpha_composite(fill)
        hat=Image.new('RGBA',im.size,(0,0,0,0)); hd=ImageDraw.Draw(hat)
        for k in range(-H,W+H,22): hd.line([(k,0),(k+H,H)],fill=DEEP+(110,),width=2)
        m=np.array(lens); ha=np.array(hat); ha[...,3]=np.minimum(ha[...,3],m); im.alpha_composite(Image.fromarray(ha))
    if state>=4:
        c=halftone(cut('cutout_l3_guest_a.png',560),col=INK,pitch=9); m=np.array(lens.crop((0,0,W,H)))
        layer=Image.new('RGBA',im.size,(0,0,0,0)); layer.alpha_composite(c,(int(cx-c.width/2),int(cy-r+40)))
        la=np.array(layer); la[...,3]=np.minimum(la[...,3],m); im.alpha_composite(Image.fromarray(la))
    im.alpha_composite(aa(g)); d=ImageDraw.Draw(im)
    if state>=1: lab(d,cx-off-120,cy+r+34,'sensitivity',40,INK,anchor='ma')
    if state>=2: lab(d,cx+off+120,cy+r+34,'ADHD',40,INK,anchor='ma')
    if state==3: d.text((cx-30,cy-75),"?",font=ImageFont.truetype(XB,150),fill=DEEP)
    if state>=3: d.ellipse([cx-10,cy-r+30-10,cx+10,cy-r+30+10],fill=(245,167,58))
def people(im,lit,chips_):
    cols,rows=6,6; x0,y0,gx,gy=170,430,148,150
    def g(d,s):
        for j in range(rows):
            for i in range(cols):
                k=j*cols+i; x=x0+i*gx; y=y0+j*gy; on=k in lit
                col=DEEP+(255,) if on else INK+(55,)
                d.ellipse([(x-20)*s,(y-48)*s,(x+20)*s,(y-8)*s],fill=col); d.rounded_rectangle([(x-38)*s,y*s,(x+38)*s,(y+62)*s],radius=30*s,fill=col)
    im.alpha_composite(aa(g))
    for (x,y,t) in chips_: chip(im,x,y,t)
def dial(im,v):
    cx,cy,R=W/2,1060,380
    def g(d,s):
        d.arc([(cx-R)*s,(cy-R)*s,(cx+R)*s,(cy+R)*s],180,360,fill=INK+(255,),width=4*s)
        d.arc([(cx-R+40)*s,(cy-R+40)*s,(cx+R-40)*s,(cy+R-40)*s],180,180+180*v,fill=DEEP+(255,),width=26*s)
        for k in range(0,21):
            a=math.pi*(1-k/20); r1=R-(28 if k%5 else 46)
            d.line([((cx+math.cos(a)*R)*s,(cy-math.sin(a)*R)*s),((cx+math.cos(a)*r1)*s,(cy-math.sin(a)*r1)*s)],fill=INK+(255,),width=3*s)
        a=math.pi*(1-v); d.line([(cx*s,cy*s),((cx+math.cos(a)*(R-70))*s,(cy-math.sin(a)*(R-70))*s)],fill=INK+(255,),width=8*s)
        d.ellipse([(cx-22)*s,(cy-22)*s,(cx+22)*s,(cy+22)*s],fill=(245,167,58,255))
    im.alpha_composite(aa(g)); d=ImageDraw.Draw(im)
    lab(d,cx-R,cy+34,'deficit',40,anchor='ma'); lab(d,cx+R,cy+34,'excess',40,anchor='ma'); lab(d,cx,cy+110,'attention',40,anchor='ma')
def index_card(im,stamp):
    x0,y0,x1,y1=130,560,950,1110
    sh=Image.new('RGBA',im.size,(0,0,0,0)); ImageDraw.Draw(sh).rectangle([x0+10,y0+24,x1+10,y1+24],fill=(0,0,0,90)); im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(18)))
    card=Image.new('RGBA',(x1-x0,y1-y0),(250,246,238,255)); cd=ImageDraw.Draw(card)
    cd.line([(0,110),(x1-x0,110)],fill=(200,80,70,200),width=3)
    for y in range(170,y1-y0,60): cd.line([(0,y),(x1-x0,y)],fill=(120,150,190,90),width=2)
    cd.ellipse([(x1-x0)/2-18,y1-y0-60,(x1-x0)/2+18,y1-y0-24],fill=(225,218,205))
    f=ImageFont.truetype(VT,64); cd.text((40,30),"CLASS: 616.85",font=f,fill=INK); cd.text((40,130),"ADHD",font=ImageFont.truetype(XB,96),fill=INK)
    cd.text((40,262),"Attention Deficit /",font=ImageFont.truetype(VT,56),fill=INK); cd.text((40,322),"Hyperactivity Disorder",font=ImageFont.truetype(VT,56),fill=INK)
    card=textured(Image.new('RGB',im.size)).crop((0,0,1,1)) if False else card
    im.alpha_composite(card.rotate(-2,expand=True,resample=Image.BICUBIC),(x0-10,y0-10))
    if stamp:
        st=Image.new('RGBA',(620,200),(0,0,0,0)); sd=ImageDraw.Draw(st); sd.rounded_rectangle([6,6,614,194],radius=14,outline=DEEP+(230,),width=10)
        sd.text((40,28),"MISFILED",font=ImageFont.truetype(XB,124),fill=DEEP+(230,))
        a=np.array(st); n=np.random.default_rng(3).random(a.shape[:2]); a[...,3]=(a[...,3]*(n>0.18)).astype(np.uint8); st=Image.fromarray(a).rotate(12,expand=True,resample=Image.BICUBIC)
        im.alpha_composite(st,(250,760))
def acronym(im,k):
    d=ImageDraw.Draw(im); y=430; words=["Attention","Deficit","Hyperactivity","Disorder"]
    for i,w in enumerate(words):
        fB=ImageFont.truetype(XB,170); fL=ImageFont.truetype(LIGHT,120)
        x=150; tdraw(d,x,y,w[0],fB,INK,-6); x+=d.textlength(w[0],font=fB)+4
        if i<k: tdraw(d,x,y+42,w[1:],fL,INK,-3)
        y+=215
def stack(im,n):
    words=[("misleading.",150),("confusing.",150),("dumb.",230)]; y=470
    for i,(w,sz) in enumerate(words[:n]):
        d=ImageDraw.Draw(im); f=ImageFont.truetype(XB,sz); tr=-0.04*sz; x0=(W-tw(d,w,f,tr))/2
        m=Image.new('L',im.size,0); tdraw(ImageDraw.Draw(m),x0,y,w,f,255,tr)
        t=np.clip((np.arange(W)-x0)/tw(d,w,f,tr),0,1)[None,:,None]**1.2; g=np.broadcast_to((1-t)*np.array(INK)+t*np.array(DEEP),(H,W,3)).astype(np.uint8)
        fl=Image.fromarray(g).convert('RGBA'); fl.putalpha(m); im.alpha_composite(fl); y+=sz+70
def head(t,setup,hero,y=1150,punch=1.0):
    im=vignette(frame(t))
    if punch!=1.0: im=im.resize((int(W*punch),int(H*punch)),Image.LANCZOS).crop((int(W*(punch-1)/2),int(H*(punch-1)/2),int(W*(punch-1)/2)+W,int(H*(punch-1)/2)+H))
    return caption(im,setup,hero,y=y) if hero else im

B=[]
def beat(n,t0,t1,kind,why,line,motion,sfx,fn,frame_at=None): B.append(dict(n=n,t0=t0,t1=t1,kind=kind,why=why,line=line,motion=motion,sfx=sfx,fn=fn,at=frame_at))

beat('1',0.00,2.30,'HEAD-HERO','open: caption on frame 0, hero = the tie',"l1 \"But I've never heard of the tie…\"",
     'guest reaction 0.55 s, then host close-up; settle 106 to 100 %; hero blurs in 4 f early','soft whoosh in',lambda: head(1.2,"but i've never heard of","the tie."),0.0)
beat('2a',2.30,3.90,'DATA · Venn (builds)','a comparison of two things = DATA; first insert by 2.3 s',"l1 \"…between sensitivity and ADHD.\"",
     'circle 1 draws on "sensitivity" (12 f), circle 2 on "ADHD", lens hatches with "?"','pencil-draw swish x2, soft tick',lambda:(lambda im:(venn(im,3),caption(im,"between sensitivity","and ADHD.",y=1460,light=True))[1])(P()),2.3)
beat('3',3.90,6.96,'HEAD-HERO','emotional claim, the face carries it',"l2 \"I feel like this is not being talked about enough.\"",
     'host close-up, cut to guest at 5.88 s on "about"; caption carries over the cut','—',lambda: head(4.8,"this is not being","talked about."),3.9)
beat('4',6.96,9.60,'HEAD','setup sentence, no single strong word',"l3 \"So I think the most logical place to start…\"",
     'guest medium; settle 104 to 100 %; one-line running caption','—',lambda: head(8.2,"the most logical","place to start."),6.96)
beat('2b',9.60,12.90,'DATA · Venn (callback)','same idea returns: the diagram rebuilds and completes',"l3 \"…the link between ADHD and sensitivity,\"",
     'Venn rebuilds in 8 f, lens fills; halftone guest appears inside the overlap; amber marker dot pops on "link"','glow ding on "link"',lambda:(lambda im:(venn(im,4),caption(im,"the link between","ADHD and sensitivity.",y=1460,light=True))[1])(P()),11.0)
beat('5',12.90,15.50,'HEAD','connective tissue before the claim',"l4 \"is that ADHD for a long time has just…\"",
     'guest medium; zoom punch +3 % on "long"','—',lambda: head(14.2,"for a long time,","ADHD has just…"),12.9)
beat('6',15.50,18.40,'UI · catalogue card','a classification = a filing system; mock-up of the record',"l4 \"…not been classified in a correct way.\"",
     'index card drops in with strong settle (-10 %); MISFILED stamp slams on "correct" (scale 1.4 to 1, 3 f) + 2 f shake','card slide, rubber-stamp thump',lambda:(lambda im:(index_card(im,True),caption(im,"not classified in a","correct way.",y=1330,light=True))[1])(P()),17.2)
beat('7',18.40,20.60,'LIST · acronym','a list of 4 spoken words, one per word',"l5 \"ADHD, Attention Deficit Hyperactivity Disorder,\"",
     'A D H D sit as big initials; each word unrolls from its initial on its spoken onset (clip-path wipe 5 f)','4 x type clack',lambda:(lambda im:(acronym(im,4))) (P()) or None,20.3)
beat('8',20.60,22.53,'HEAD-HERO','emotional peak, punchline on the face',"l5–l6 \"…name is dumb, I hate it.\"",
     'guest medium; zoom punch +4 % on "dumb" (2 f in / 8 f out); second lockup "I hate it." at 21.93 s','low thump on "dumb"',lambda: head(20.9,"the name is","dumb.",punch=1.04),20.9)
beat('9a',22.53,25.90,'DATA · people grid','claim about many people; no crowd footage, so an icon array (DATA) proves it',"l7 \"I mean, like not everybody presents with those symptoms,\"",
     '36 figures fade up in a 1-2 f stagger; on "not everybody" most dim, a few stay lit','soft pops in a run',lambda:(lambda im:(dotgrid(im,(60,330,1020,1360)),people(im,{1,4,9,14,20,27,33},[]),caption(im,"not everybody presents with","those symptoms.",y=1460,light=True))[2])(P()),24.5)
beat('9b',25.90,28.20,'DATA · people grid (builds)','same diagram keeps building, one element per clause',"l8 \"like not everyone exhibits attention deficit.\"",
     'a chip "attention deficit" pops (0 to 110 to 100 %, 6 f) and only 3 figures stay lit','chip pop',lambda:(lambda im:(dotgrid(im,(60,330,1020,1360)),people(im,{4,20,33},[(290,215,'attention deficit')]),caption(im,"not everyone exhibits","attention deficit.",y=1460,light=True))[2])(P()),27.5)
beat('10',28.20,30.60,'HEAD-HERO','contrast word: excess vs deficit',"l9 \"Sometimes people have attention excess…\"",
     'wide shot pushed 1.2x; slow push-in to 108 % through the line','—',lambda: head(29.4,"sometimes people have","attention excess.",y=1380),29.4)
beat('11',30.60,32.62,'DATA · gauge','a measurable scale: deficit to excess',"l9 \"…and hyperfocus in certain areas.\"",
     'needle swings from deficit to excess (overshoot + settle, 14 f); arc fills; chip "hyperfocus" pops','needle whirr + click',lambda:(lambda im:(dial(im,0.93),chip(im,640,560,'hyperfocus'),caption(im,"and hyperfocus in","certain areas.",y=1360,light=True))[2])(P()),31.5)
beat('12',32.62,36.65,'HEAD + HEAD-HERO','host reaction, then guest; hero = hyperactive',"l10 \"Sometimes people don't present as classically hyperactive.\"",
     'host reaction 1 s (setup line only), cut to guest at 33.68 s; hero blurs in on "hyperactive"','—',lambda: head(35.2,"don't present as classically","hyperactive."),35.2)
beat('13',36.65,39.00,'TYPE-CARD','punchline in three beats, the words are the image',"l11 \"It's just a misleading, confusing dumb name,\"",
     'three words stamp in on their spoken frames (blur 10 to 0, 4 f), "dumb." biggest with a 2 % punch','3 x stamp',lambda:(lambda im:(stack(im,3),im)[1])(P()),38.8)
beat('14',39.00,40.48,'HEAD-HERO · END','end on the payoff word',"l12 \"and I hate it.\"",
     'guest medium; hero lands on "hate it." and holds 10 f; last frame holds','end pop',lambda: head(39.9,"and I","hate it."),39.9)

os.makedirs(OUT+'frames',exist_ok=True)
for b in B:
    im=b['fn'](); 
    if im is None: im=P(); acronym(im,4)
    b['img']=im; im.convert('RGB').save(OUT+f"frames/{b['n']}.jpg",quality=88)
# rhythm check
aroll=sum(b['t1']-b['t0'] for b in B if b['kind'].startswith('HEAD')); total=B[-1]['t1']
runs=[];cur=0
for b in B:
    if b['kind'].startswith('HEAD'): cur+=b['t1']-b['t0']
    else: runs.append(cur); cur=0
runs.append(cur)
stats=dict(aroll_share=round(aroll/total,3),first_cutaway=[b['t0'] for b in B if not b['kind'].startswith('HEAD')][0],longest_head_run=round(max(runs),2),
           median_shot=float(np.median([b['t1']-b['t0'] for b in B])))
json.dump(dict(stats=stats,beats=[{k:v for k,v in b.items() if k not in('fn','img')} for b in B]),open(OUT+'storyboard.json','w'),indent=1); print(stats)
# sheets
pw,ph=360,640; cap_h=330; pad=24; per=6
LF=ImageFont.truetype(BOLD,22); SF=ImageFont.truetype(LIGHT,19)
def wrap(d,t,f,w):
    out=[];line=''
    for word in t.split():
        if d.textlength((line+' '+word).strip(),font=f)>w: out.append(line); line=word
        else: line=(line+' '+word).strip()
    return out+[line]
pages=[B[i:i+per*2] for i in range(0,len(B),per*2)]
for pi,pg in enumerate(pages):
    rows=(len(pg)+per-1)//per; sheet=Image.new('RGB',(pad+per*(pw+pad),130+rows*(ph+cap_h+pad)),'#141210'); d=ImageDraw.Draw(sheet)
    d.text((pad,20),f"ADHD sensitivity clip · storyboard v2 (premium-short-form-editor rules) · page {pi+1}/{len(pages)}",font=ImageFont.truetype(BOLD,32),fill='#F1EADF')
    d.text((pad,66),f"A-roll {stats['aroll_share']*100:.0f} % (target 50–60) · first cutaway {stats['first_cutaway']:.1f} s (max 2.5) · longest talking-head run {stats['longest_head_run']:.1f} s (<6) · median scene {stats['median_shot']:.1f} s",font=ImageFont.truetype(LIGHT,24),fill='#CFC7BD')
    for j,b in enumerate(pg):
        x=pad+(j%per)*(pw+pad); y=130+(j//per)*(ph+cap_h+pad)
        sheet.paste(b['img'].convert('RGB').resize((pw,ph),Image.LANCZOS),(x,y))
        insert=not b['kind'].startswith('HEAD'); d.rectangle([x,y,x+70,y+34],fill='#F5A73A' if insert else '#F1EADF'); d.text((x+10,y+4),b['n'],font=LF,fill='#141210')
        yy=y+ph+10; d.text((x,yy),f"{b['t0']:.2f}–{b['t1']:.2f} s · {b['t1']-b['t0']:.1f} s",font=LF,fill='#F5C27A'); yy+=30
        d.text((x,yy),b['kind'],font=LF,fill='#F1EADF'); yy+=30
        for lab_,txt,col in [('',b['line'],'#E6DED3'),('Why: ',b['why'],'#9C948A'),('Motion: ',b['motion'],'#CFC7BD'),('SFX: ',b['sfx'],'#CFC7BD')]:
            for ln in wrap(d,lab_+txt,SF,pw)[:4]: d.text((x,yy),ln,font=SF,fill=col); yy+=23
            yy+=5
    sheet.save(OUT+f'storyboard_page{pi+1}.jpg',quality=90)
print(len(B),'beats',len(pages),'pages')
