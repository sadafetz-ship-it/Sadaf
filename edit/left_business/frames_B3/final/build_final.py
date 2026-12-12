import os, shutil
os.chdir(os.path.dirname(os.path.abspath(__file__))+'/../options')
src=open('build_options.py').read(); exec(src[:src.index('# --- fix fabricated')])
from scipy import ndimage
P=lambda n: Image.open(f'pics/{n}.jpg').convert('RGB')
from PIL import ImageEnhance, ImageChops
OUT='../final'
# unchanged picks
for k,o in [('L01','B'),('L03','B'),('L04','B'),('L05','A'),('L06','B'),('L07','B'),('L09','D'),('L10','A')]:
    shutil.copy(f'frames/{k}_{o}.png',f'{OUT}/{k}.png')
# L02 B with a dark background
def T_card_dark(pic,title,sub,idx):
    D0=(20,22,14); fr=Image.new('RGB',(W,H),D0); d=ImageDraw.Draw(fr)
    for x in range(0,W,108): d.line((x,0,x,H),fill=mix(D0,CR,0.06),width=2)
    for y in range(0,H,108): d.line((0,y,W,y),fill=mix(D0,CR,0.06),width=2)
    fr=vignette(fr,0.4).convert('RGBA'); d=ImageDraw.Draw(fr)
    pill=f('Inter-SemiBold.otf',30); t=f"{idx:02d} · {sub}"; tw=d.textlength(t,font=pill)
    d.rounded_rectangle((W/2-tw/2-34,250,W/2+tw/2+34,316),33,fill=HI); d.text((W/2,283),t,font=pill,fill=CR,anchor='mm')
    card=rounded(ImageOps.fit(pic,(860,1100)),46); shadow_paste(fr,card,(110,360),blur=40,op=220)
    d=ImageDraw.Draw(fr); ft=fitfont(lambda s:f('InterDisplay-ExtraBold.otf',s),title,900,150,d)
    d.text((W/2,1620),title,font=ft,fill=CR,anchor='mm')
    return grain(fr,6)
T_card_dark(P('L02B'),"ALL IN","low ticket digital products",2).save(f'{OUT}/L02.png')
# L08: picture B inside D's card layout
T_card(P('L08B'),"MISSING MEALS","sometimes, even",8).save(f'{OUT}/L08.png')
# L11: exactly like the "25 Year-old" reference
def speaker(t):
    im=Image.open(f'../v2/seg_{t}.png').convert('RGBA'); a=np.asarray(im)[:,:,3]
    lab_,n=ndimage.label(a>40)
    if n>1:
        sizes=ndimage.sum(np.ones_like(a),lab_,range(1,n+1)); keep=lab_==(1+int(np.argmax(sizes)))
        a=np.where(ndimage.binary_dilation(keep,iterations=3),a,0).astype(np.uint8)
    im.putalpha(Image.fromarray(a)); return im.crop(im.getbbox())
yy=np.linspace(0,1,H)[:,None]; xx=np.linspace(-1,1,W)[None,:]
lum=200+28*np.exp(-((yy-0.5)/0.45)**2)*np.exp(-(xx/0.9)**2)-30*(1-np.exp(-((yy-0.5)/0.55)**2))
paper=np.repeat(np.clip(lum,0,255)[...,None],3,2).astype(np.uint8)
fr=Image.fromarray(paper); d=ImageDraw.Draw(fr)
for y in range(18,H,38): d.line((0,y,W,y),fill=(165,165,165),width=2); d.line((0,y+2,W,y+2),fill=(232,232,232),width=1)
fr=grain(fr,9,seed=3).convert('RGBA')
sq=(270,696,810,1052)
glow=Image.new('RGBA',(W,H),(0,0,0,0)); ImageDraw.Draw(glow).rectangle((sq[0]-6,sq[1]-6,sq[2]+6,sq[3]+6),fill=(200,90,80,120)); fr.alpha_composite(glow.filter(ImageFilter.GaussianBlur(14)))
sh=Image.new('RGBA',(W,H),(0,0,0,0)); ImageDraw.Draw(sh).rectangle((sq[0]+10,sq[1]+20,sq[2]+10,sq[3]+30),fill=(0,0,0,140)); fr.alpha_composite(sh.filter(ImageFilter.GaussianBlur(22)))
d=ImageDraw.Draw(fr); d.rectangle(sq,fill=(92,8,0)); d.rectangle(sq,outline=(225,200,195),width=2)
sp=speaker('15.5'); s=1.14; sp=sp.resize((int(sp.width*s),int(sp.height*s)),Image.LANCZOS)  # head centred, chin at the square's top edge like the reference
g=ImageEnhance.Contrast(ImageOps.grayscale(sp.convert('RGB'))).enhance(1.35); g=ImageEnhance.Brightness(g).enhance(1.15).convert('RGBA'); g.putalpha(sp.split()[3])
lay=Image.new('RGBA',(W,H),(0,0,0,0)); bb=Image.open('../v2/seg_15.5.png').getbbox(); lay.alpha_composite(g,(int(540-(300-bb[0])*s),int(336-(209-bb[1])*s)))
clip=Image.new('L',(W,H),0); cd=ImageDraw.Draw(clip); cd.rectangle(sq,fill=255); cd.rectangle((0,0,W,sq[1]),fill=255)
lay.putalpha(ImageChops.multiply(lay.split()[3],clip))
shl=Image.new('RGBA',(W,H),(0,0,0,0)); shl.putalpha(lay.split()[3].point(lambda v:v*90//255)); fr.alpha_composite(shl.filter(ImageFilter.GaussianBlur(18)),(10,18))
fr.alpha_composite(lay)
txt=Image.new('RGBA',(W,H),(0,0,0,0)); td=ImageDraw.Draw(txt)
big=f('Inter-SemiBoldItalic.otf',360)
td.text((W/2,1290),"LINK",font=big,fill=(62,58,58,235),anchor='mm')
tg=f('Inter-MediumItalic.otf',44); tb=td.textbbox((0,0),"in bio",font=tg)
tb2=td.textbbox((W/2,1290),'LINK',font=big,anchor='mm'); tx,ty=tb2[2]-tb[2]-30,tb2[1]-8; td.rectangle((tx-14,ty-6,tx+tb[2]+14,ty+tb[3]+10),fill=(40,38,38,255)); td.text((tx,ty),"in bio",font=tg,fill=(235,235,235,255))
fr.alpha_composite(txt)
fr=vignette(fr,0.35); fr.save(f'{OUT}/L11.png')
# sheet
S=0.3; CW,CH=int(W*S),int(H*S); M=40; G=24; cols=6
sheet=Image.new('RGB',(M*2+cols*CW+(cols-1)*G, M+70+2*(CH+60)+M),(14,14,16)); sd=ImageDraw.Draw(sheet)
sd.text((M,M),"Final picks — B3 olive + rust",font=f('Inter-Bold.otf',34),fill=(240,240,235))
picks={'L01':'B','L02':'B dark','L03':'B','L04':'B','L05':'A','L06':'B','L07':'B','L08':'B pic, D box','L09':'D','L10':'A','L11':'ref'}
for n,k in enumerate(sorted(picks)):
    x=M+(n%cols)*(CW+G); y=M+70+(n//cols)*(CH+60)
    sheet.paste(Image.open(f'{OUT}/{k}.png').convert('RGB').resize((CW,CH)),(x,y)); sd.text((x,y+CH+12),f"{k} · {picks[k]}",font=f('Inter-SemiBold.otf',24),fill=(220,220,215))
sheet.save(f'{OUT}/final_frames.png'); print('ok')
