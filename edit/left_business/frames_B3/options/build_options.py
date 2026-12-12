import sys; sys.path.insert(0,'..')
from PIL import Image, ImageDraw, ImageFont, ImageOps, ImageFilter
import numpy as np, math, random
F='/usr/share/fonts/opentype/inter/'
def f(n,s): return ImageFont.truetype(F+n,s)
def anton(s): return ImageFont.truetype('/root/.fonts/Anton-Regular.ttf',s)
def ser(s): return ImageFont.truetype('/root/.fonts/InstrumentSerif-Italic.ttf',s)
def play(s,w='ExtraBold Italic'):
    t=ImageFont.truetype('/root/.fonts/PlayfairDisplay-Italic.ttf',s); t.set_variation_by_name(w); return t
hx=lambda h: tuple(int(h[i:i+2],16) for i in (1,3,5))
def mix(a,b,t): return tuple(int(a[i]*(1-t)+b[i]*t) for i in range(3))
BG,CR,DK,HI=hx("#6E7A3C"),hx("#F2EDE3"),hx("#2F3518"),hx("#B5532F")
W,H=1080,1920
def grain(im,a=7,seed=1):
    n=np.random.default_rng(seed).normal(0,a,(im.size[1],im.size[0],1))
    return Image.fromarray(np.clip(np.asarray(im.convert('RGB')).astype(float)+n,0,255).astype(np.uint8))
def vignette(im,s=0.5):
    y,x=np.ogrid[:im.size[1],:im.size[0]]; cx,cy=im.size[0]/2,im.size[1]/2
    r=np.sqrt(((x-cx)/cx)**2+((y-cy)/cy)**2); m=np.clip(1-s*(r-0.35),0.25,1)[...,None]
    return Image.fromarray((np.asarray(im.convert('RGB'))*m).astype(np.uint8))
def fitfont(fn,text,maxw,start,d):
    s=start
    while d.textlength(text,font=fn(s))>maxw and s>30: s-=4
    return fn(s)
def shadow_text(fr,draw_fn,blur=14,op=0.75):
    lay=Image.new('RGBA',(W,H),(0,0,0,0)); draw_fn(ImageDraw.Draw(lay))
    sh=Image.new('RGBA',(W,H),(0,0,0,0)); sh.putalpha(lay.filter(ImageFilter.GaussianBlur(blur)).split()[3].point(lambda v:int(v*op)))
    fr.alpha_composite(sh); fr.alpha_composite(lay)
def shadow_paste(base,obj,xy,off=(0,24),blur=30,op=130):
    sh=Image.new('RGBA',base.size,(0,0,0,0)); blk=Image.new('RGBA',obj.size,(0,0,0,255)); blk.putalpha(obj.split()[3].point(lambda v:v*op//255))
    sh.paste(blk,(xy[0]+off[0],xy[1]+off[1]),blk); base.alpha_composite(sh.filter(ImageFilter.GaussianBlur(blur))); base.alpha_composite(obj,xy)
def rounded(img,r):
    m=Image.new('L',img.size,0); ImageDraw.Draw(m).rounded_rectangle((0,0,img.width-1,img.height-1),r,fill=255); o=img.convert('RGBA'); o.putalpha(m); return o
# --- templates
def T_full(pic,title,sub,pos='bottom'):
    fr=vignette(ImageOps.fit(pic,(W,H)),0.5).convert('RGBA')
    y=1500 if pos=='bottom' else 330
    def dr(d):
        ft=fitfont(anton,title,960,200,d); d.text((W/2,y),title,font=ft,fill=CR+(255,),anchor='mm')
        d.text((W/2,y+130),sub,font=ser(78),fill=CR+(255,),anchor='mm')
    shadow_text(fr,dr); return grain(fr,8)
def T_card(pic,title,sub,idx):
    fr=Image.new('RGB',(W,H),BG); d=ImageDraw.Draw(fr)
    for x in range(0,W,108): d.line((x,0,x,H),fill=mix(BG,CR,0.12),width=2)
    for y in range(0,H,108): d.line((0,y,W,y),fill=mix(BG,CR,0.12),width=2)
    fr=fr.convert('RGBA'); d=ImageDraw.Draw(fr)
    pill=f('Inter-SemiBold.otf',30); t=f"{idx:02d} · {sub}"; tw=d.textlength(t,font=pill)
    d.rounded_rectangle((W/2-tw/2-34,250,W/2+tw/2+34,316),33,fill=HI); d.text((W/2,283),t,font=pill,fill=CR,anchor='mm')
    card=rounded(ImageOps.fit(pic,(860,1100)),46); shadow_paste(fr,card,(110,360),blur=36,op=150)
    d=ImageDraw.Draw(fr); ft=fitfont(lambda s:f('InterDisplay-ExtraBold.otf',s),title,900,150,d)
    d.text((W/2,1620),title,font=ft,fill=CR,anchor='mm')
    return grain(fr,6)
def T_paper(pic,title,sub):
    fr=Image.new('RGB',(W,H),mix(CR,BG,0.12)); d=ImageDraw.Draw(fr)
    for y in range(0,H,46): d.line((0,y,W,y),fill=mix(CR,BG,0.3),width=2)
    fr=vignette(fr,0.5).convert('RGBA'); d=ImageDraw.Draw(fr)
    d.rectangle((150,420,930,1260),fill=HI)
    ph=ImageOps.fit(pic,(700,760)).convert('RGBA'); shadow_paste(fr,ph,(190,460),blur=26,op=140)
    d=ImageDraw.Draw(fr); ft=fitfont(lambda s:f('InterDisplay-ExtraBold.otf',s),title,960,210,d)
    d.text((W/2,1440),title,font=ft,fill=mix(DK,(0,0,0),0.2),anchor='mm')
    tg=f('Inter-SemiBold.otf',40); tw=d.textlength(sub,font=tg)
    d.rectangle((W/2-tw/2-20,1570,W/2+tw/2+20,1635),fill=DK); d.text((W/2,1602),sub,font=tg,fill=CR,anchor='mm')
    return grain(fr,6)
def T_split(pic,title,sub):
    fr=Image.new('RGB',(W,H),BG).convert('RGBA'); d=ImageDraw.Draw(fr)
    ph=ImageOps.fit(pic,(W,1150)).convert('RGBA'); fr.alpha_composite(ph,(0,0))
    d.rectangle((0,1150,W,1170),fill=HI)
    ft=fitfont(anton,title,960,230,d); d.text((60,1300),title,font=ft,fill=CR,anchor='lm')
    d.text((64,1450),sub,font=ser(96),fill=mix(CR,HI,0.35),anchor='lm')
    d.rectangle((60,1580,110,1630),fill=HI)
    return grain(fr,7)
# --- fix fabricated names on phone screens
def fix_phone(img,box,avatar=None):
    im=img.copy(); d=ImageDraw.Draw(im); col=im.getpixel((box[0]-4,box[1]+5))
    d.rectangle(box,fill=col); d.text(((box[0]+box[2])/2,(box[1]+box[3])/2),"@yourhandle",font=f('Inter-SemiBold.otf',40),fill=HI,anchor='mm')
    if avatar:
        cx,cy,r=avatar; face=Image.open('../v2/speaker_reference.jpg').convert('RGB').crop((300,250,800,750)).resize((2*r,2*r))
        m=Image.new('L',(2*r,2*r),0); ImageDraw.Draw(m).ellipse((0,0,2*r-1,2*r-1),fill=255); im.paste(face,(cx-r,cy-r),m)
    return im
P=lambda n: Image.open(f'pics/{n}.jpg').convert('RGB')
A=lambda n: Image.open(f'../v2/{n}.png').convert('RGB')
pics={k:P(k) for k in ['L01B','L01C','L02B','L02C','L03B','L03C','L04B','L04C','L05B','L05C','L06B','L06C','L07B','L07C','L08B','L08C','L09B','L09C','L10B','L10C','L11B','L11C']}
pics['L10B']=fix_phone(pics['L10B'],(380,445,660,535))
pics['L11B']=fix_phone(pics['L11B'],(385,478,650,545),avatar=(512,355,108))
src={'L01':'../pics/L01.jpg','L02':'v2scene','L03':'../pics/L03.jpg','L04':None,'L05':'../v2/ai_you/L05.jpg','L06':'../v2/ai_you/L06.jpg','L07':'../v2/ai_you/L07.jpg','L08':'../v2/ai_you/L08.jpg','L09':'../v2/raw_7.png','L10':'../v2/ai_you/L10.jpg','L11':'../v2/raw_25.png'}
T={'L01':("$30,000","the business I left"),'L02':("ALL IN","low ticket digital products"),'L03':("BURNOUT","pure"),'L04':("10–12 HOURS","a day"),
   'L05':("NO WEEKENDS","fulfilling for clients"),'L06':("NO TIME","for family or friends"),'L07':("SIMPLE THINGS","gym · going out to eat"),
   'L08':("MISSING MEALS","sometimes, even"),'L09':("THE SWITCH","asap"),'L10':("DIGITAL PRODUCTS","low ticket · my audience"),'L11':("LINK IN BIO","if you're curious")}
plan={ # B, C templates for the new pictures; D = alternate layout of A's picture
 'L01':('full_bottom','split','card'),'L02':('card','split','paper'),'L03':('full_top','paper','split'),'L04':('full_bottom','split','paper'),
 'L05':('split','full_top','card'),'L06':('full_bottom','split','card'),'L07':('full_top','card','split'),'L08':('split','full_top','card'),
 'L09':('full_bottom','split','card'),'L10':('paper','full_top','card'),'L11':('card','full_bottom','split')}
def render(t,pic,title,sub,idx):
    if t=='full_bottom': return T_full(pic,title,sub,'bottom')
    if t=='full_top': return T_full(pic,title,sub,'top')
    if t=='card': return T_card(pic,title,sub,idx)
    if t=='paper': return T_paper(pic,title,sub)
    return T_split(pic,title,sub)
import os; os.makedirs('frames',exist_ok=True)
lab=f('Inter-Bold.otf',30); small=f('Inter-Medium.otf',22)
all_rows=[]
for i,k in enumerate(sorted(T)):
    title,sub=T[k]; opts={'A':A(k)}
    opts['B']=render(plan[k][0],pics[k+'B'],title,sub,i+1)
    opts['C']=render(plan[k][1],pics[k+'C'],title,sub,i+1)
    s=src[k]
    if s=='v2scene': dpic=Image.open('../v2/L02.png').convert('RGB')
    elif s is None: dpic=Image.open('../v2/L04.png').convert('RGB').crop((160,370,920,1195))
    else: dpic=Image.open(s).convert('RGB')
    opts['D']=render(plan[k][2],dpic,title,sub,i+1)
    for o,im in opts.items(): im.convert('RGB').save(f'frames/{k}_{o}.png')
    S=0.34; CW,CH=int(W*S),int(H*S); M=36; G=22
    sh=Image.new('RGB',(M*2+4*CW+3*G,M+60+CH+50),(14,14,16)); sd=ImageDraw.Draw(sh)
    sd.text((M,M),f"{k} — {title.title() if k!='L01' else title}",font=lab,fill=(240,240,235))
    for j,(o,im) in enumerate(opts.items()):
        x=M+j*(CW+G); sh.paste(im.convert('RGB').resize((CW,CH)),(x,M+60)); sd.text((x,M+60+CH+10),f"Option {o}"+(" (current)" if o=='A' else ""),font=small,fill=(200,200,195))
    sh.save(f'{k}_options.png'); all_rows.append(sh)
print('ok')
