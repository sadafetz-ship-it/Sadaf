"""Places real CC0 sound effects (Freesound, via Openverse) on the edit timeline."""
import numpy as np, wave
SR=48000; DUR=64.43
def load(n):
    w=wave.open(f'lib/{n}.wav');x=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(float)/32768
    i=np.where(np.abs(x)>np.abs(x).max()*0.02)[0][0]; x=x[max(0,i-48):]          # trim leading silence
    return x/np.abs(x).max()
S={'whoosh':load('whoosh_0'),'pop':load('pop_2'),'click':load('click_1'),'tick':load('click_2'),'ding':load('ding_0'),'strike':load('whoosh_2')}
out=np.zeros(int(SR*(DUR+2)))
def put(t,name,db):
    x=S[name]*10**(db/20); i=int(t*SR); out[i:i+len(x)]+=x
# graphics cutting in: soft swipe, a touch early so it peaks on the cut
for t in (4.34,11.02,15.06,21.34,32.63,38.60,47.69,53.61,59.31): put(t-0.08,'whoosh',-29)
# cards / boxes / labels / pills popping in
for t in (4.36,5.72,6.86,15.10,15.50,16.12,19.58,38.66,51.49,62.97): put(t,'pop',-27)
put(7.28,'strike',-24)
# highlights and list items
for t in (12.56,18.20,34.00,35.78,37.08,39.85,40.93): put(t,'click',-27)
# counters: fast ticks while numbers roll up
for t0,d in ((23.66,.5),(26.22,.5),(30.12,.5),(54.65,1.0),(59.59,1.0)):
    k=0.0
    while k<d: put(t0+k,'tick',-31+(-4*k/d)); k+=0.055
for t in (55.74,60.69): put(t,'click',-24)        # green marker lands
put(31.26,'ding',-27)                              # "$0 paid ads"
# added for storyboard v5–v9 elements
for t in (7.92,9.40,23.40): put(t-0.06,'whoosh',-28)           # b-roll in / back to Clay / b-roll -> result card
for t in (11.30,): put(t-0.05,'whoosh',-28)                     # second card flies in
for t in (11.90,8.62,22.40,23.48): put(t,'pop',-27)             # Review Harvest chip, b-roll label chips, MaidMe decode
for t in (2.42,14.50,46.93): put(t-0.05,'whoosh',-29)           # big-word blur-ins
for t in (19.10,19.20,19.30): put(t,'tick',-30)                 # orbit chips cascade
put(17.30,'click',-24)                                          # cursor clicks 'More customers'
put(31.70,'click',-26)                                          # selection box on $0
put(63.25,'whoosh',-31)                                         # circle draws on

# ======================= emotional layer (storyboard v9 cue sheet) =======================
def load2(n):
    w=wave.open(f'lib2/{n}.wav');x=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(float)/32768
    return x/np.abs(x).max()
E={n:load2(n) for n in ('impact_0','impact_1','impact_2','subdrop_0','shimmer_0','shimmer_1','cash_0','cash_1','heartbeat_0','revwhoosh_0','revwhoosh_1','rewind_0')}
def peak(x): return int(np.argmax(np.abs(x)))
def hit(t,name,db,align='peak',length=None,fade=0.25):
    """place a recorded sound so its loudest moment (or its start) lands on t"""
    x=E[name].copy()
    if length: n=int(length*SR); x=x[:n]; f=int(fade*SR); x[-f:]*=np.linspace(1,0,f)
    off=peak(x) if align=='peak' else 0
    i=int(t*SR)-off
    if i<0: x=x[-i:]; i=0
    out[i:i+len(x)]+=x[:len(out)-i]*10**(db/20)
def riser(t_end,dur,db):
    """synth riser: band-limited noise sweeping up + rising tone, ending on t_end"""
    n=int(dur*SR); tt=np.arange(n)/SR; prog=tt/dur
    noise=np.random.default_rng(3).normal(0,1,n)
    X=np.fft.rfft(noise); f=np.fft.rfftfreq(n,1/SR); X[(f<250)|(f>9000)]=0; noise=np.fft.irfft(X,n)
    # time-varying brightness: crossfade a dull and a bright copy
    bright=np.diff(noise,prepend=0)*6
    sig=noise*(1-prog)+bright*prog
    fr=180*(2**(prog*2.3)); tone=np.sin(2*np.pi*np.cumsum(fr)/SR)*0.35
    env=prog**2.2
    x=(sig/np.abs(sig).max()*0.8+tone)*env
    x/=np.abs(x).max(); i=int(t_end*SR)-n
    out[i:i+n]+=x*10**(db/20)

# hook: reverse swell into ZERO + impact + sub
hit(2.42,'revwhoosh_1',-24); hit(2.42,'impact_1',-19,length=2.2); hit(2.46,'subdrop_0',-21,align='start',length=1.4)
# rejection thud under the strike
hit(7.30,'impact_2',-25,length=1.6)
# montage cuts
for t in (8.45,8.97): put(t-0.06,'whoosh',-31)
# insight: 'already pay for'
hit(9.95,'shimmer_0',-31,align='start',length=2.0)
# approval: check badge on 'Google'
hit(12.58,'shimmer_1',-14,align='start',length=1.2)
# FASTER: short riser into a soft impact
riser(14.50,0.7,-27); hit(14.50,'impact_0',-23,length=1.6)
# satisfaction: click on 'More customers'
hit(17.32,'shimmer_1',-16,align='start',length=1.0)
# proof: result card lands, payoff on $0
hit(23.42,'impact_0',-26,length=1.4); hit(31.28,'subdrop_0',-26,align='start',length=1.2)
# curiosity: 'later in this video'
hit(38.62,'rewind_0',-24,align='start',length=1.15,fade=0.3)
# tension: honesty about the timeline (heartbeat rising), low hit on TIMELINE, sub on 'not easy'
for t,db in ((45.15,-26),(46.05,-23),(47.69,-21),(48.60,-23),(49.50,-26)): hit(t,'heartbeat_0',db)
hit(46.93,'impact_2',-21,length=1.8); hit(49.73,'subdrop_0',-24,align='start',length=1.3)
# release: intro badge swell + shimmer on the name
hit(50.25,'revwhoosh_0',-27); hit(51.45,'shimmer_0',-30,align='start',length=1.8)
# build -> wow: $60,498.87 lands
riser(55.74,1.1,-23); hit(55.74,'impact_1',-16,length=2.0); hit(55.80,'cash_0',-18)
# momentum: $40,184.90
riser(60.69,0.9,-25); hit(60.75,'cash_1',-20)
# triumph: 'On pace for $75K+'
hit(62.97,'impact_0',-20,length=1.8); hit(63.00,'shimmer_0',-24,align='start',length=1.45)

# ======================= glow + pixel layer (user's 'CLIENTS/2026/WELL' reference) =======================
rngb=np.random.default_rng(11)
def addsig(t,x,db):
    i=int(t*SR); out[i:i+len(x)]+=x[:max(0,len(out)-i)]*10**(db/20)
def blip(t,db,f0=None):
    """digital pixel blip: short square-ish tone, fast decay, slight pitch drop"""
    f0=f0 or rngb.uniform(1400,2600); n=int(0.045*SR); tt=np.arange(n)/SR
    ph=2*np.pi*np.cumsum(f0*(1-0.25*tt/tt[-1]))/SR
    x=np.sign(np.sin(ph))*0.6+np.sin(2*ph)*0.3; x*=np.exp(-tt/0.012); addsig(t,x,db)
def zap(t,db):
    """neon light-up: filtered sawtooth buzz with flicker, ~0.28 s"""
    n=int(0.28*SR); tt=np.arange(n)/SR
    saw=2*((tt*118)%1)-1; buzz=saw+0.5*(2*((tt*236)%1)-1)
    flick=(0.55+0.45*np.sign(np.sin(2*np.pi*31*tt)))*np.exp(-tt/0.11)
    X=np.fft.rfft(buzz*flick); fr=np.fft.rfftfreq(n,1/SR); X[fr>3500]*=0.15; x=np.fft.irfft(X,n)
    addsig(t,x/np.abs(x).max(),db)
def thump(t,db):
    n=int(0.16*SR); tt=np.arange(n)/SR; x=np.sin(2*np.pi*np.cumsum(90*np.exp(-tt/0.05)+45)/SR)*np.exp(-tt/0.045); addsig(t,x,db)
def blips(t0,t1,count,db):
    for k in range(count): blip(t0+(t1-t0)*k/max(1,count-1),db+rngb.uniform(-3,0))

# big neon words: zap on light-up, pixel blips as clusters cascade, swish with the light arc
for w,db in ((2.42,-27),(14.50,-27),(46.93,-30)):
    zap(w-0.02,db); blips(w-0.08,w+0.22,5,-30); put(w+0.35,'strike',-32)
# IN 2026: flare whoosh, rapid assembly blips, thump + pop when the glowing pill lands
put(2.94,'whoosh',-29); blips(3.06,3.42,8,-28); thump(3.44,-22); put(3.44,'pop',-28)
# LATER IN THIS VIDEO: thump + pixels + arc swish
thump(38.66,-24); blips(38.70,38.95,4,-31); put(38.78,'strike',-32)
# green panel pixels, text-card pixels (quiet)
blips(9.95,10.15,3,-33); blips(47.75,48.0,4,-33)

# exact-reference additions: cards fanning in (soft swishes), card glints, 2026 pixel assembly, brush pill
for k in range(4): put(3.30+k*0.1-0.04,'whoosh',-33)
blips(3.10,3.45,9,-29)
put(9.90-0.05,'whoosh',-30)
out=out[:int(SR*DUR)]
print("peak dBFS",round(20*np.log10(np.abs(out).max()),1))
w=wave.open('sfx.wav','wb');w.setnchannels(1);w.setsampwidth(2);w.setframerate(SR);w.writeframes((np.clip(out,-1,1)*32767).astype(np.int16).tobytes());w.close()
