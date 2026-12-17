"""Sound design: cleaned voice + SFX from assets/sfx, placed on the storyboard's cues (word onsets from words.json).
SFX sit 14-22 dB under the voice; a soft limiter keeps the peak at -1.5 dBFS."""
import json, subprocess, numpy as np, io, wave
R='/home/user/Sadaf/clips/adhd_sensitivity_question/'; SR=48000
def load(path):
    raw=subprocess.run(['ffmpeg','-v','error','-i',path,'-f','f32le','-ac','2','-ar',str(SR),'-'],capture_output=True,check=True).stdout
    return np.frombuffer(raw,np.float32).reshape(-1,2).copy()
voice=load(R+'render/voice_v3.wav'); mix=voice.copy()   # v3: the user's clear recording, spliced to the picture's source frames (replace_voice.py)
W=json.load(open(R+'render/words.json'))
def at(tok,after):
    for w in W:
        if w['s']>=after-0.05 and w['w'].lower().strip('.,')==tok: return w['s']
    raise KeyError(tok)
def thump(f=55,d=0.35):
    t=np.arange(int(SR*d))/SR; s=np.sin(2*np.pi*f*t*(1-0.3*t/d))*np.exp(-t*9); return np.stack([s,s],1).astype(np.float32)
S={n:load(R+f'assets/sfx/{n}.wav') for n in ['gears','whoosh_air','paper_slide','pop_ui','ref_ding','ref_click','double_click','dissolve','pop_media']}
S['thump']=thump(); S['thump_hi']=thump(80,0.25); S['sub']=thump(46,0.6)
def riser(d=0.75):
    # filtered noise sweeping up into the hard cut out of a caption block (reference: whoosh rising into the cut)
    n=int(SR*d); t=np.arange(n)/SR; x=np.random.default_rng(1).normal(0,1,n)
    fc=300*(4500/300)**(t/d); a=1-np.exp(-2*np.pi*fc/SR); y=np.zeros(n); z=0.0
    for i in range(n): z+=a[i]*(x[i]-z); y[i]=z
    lo=np.convolve(y,np.ones(40)/40,'same'); y=y-lo*0.6
    env=(t/d)**2.2; env[-int(0.012*SR):]*=np.linspace(1,0,int(0.012*SR))
    tone=0.25*np.sin(2*np.pi*np.cumsum(180*(5**(t/d)))/SR)*env
    s=(y/np.abs(y).max()*env+tone); s/=np.abs(s).max(); return np.stack([s,s*0.96],1).astype(np.float32)
S['riser']=riser()
def blip(f0=1000,f1=180,d=0.09,seed=0):
    # per-word text sound measured from the user's reel: a tiny 2-6 kHz click, then a quick pitch drop
    # ~1 kHz -> ~180 Hz over ~60 ms ("bloop"), lands as the word appears
    n=int(SR*d); t=np.arange(n)/SR; sw=0.06
    f=f1+(f0-f1)*np.exp(-t/(sw/3.2)); ph=2*np.pi*np.cumsum(f)/SR
    env=np.minimum(1,t/0.0015)*np.exp(-t/0.026)
    body=(np.sin(ph)+0.22*np.sin(2*ph))*env
    rng=np.random.default_rng(seed); nz=rng.normal(0,1,n)
    nz=nz-np.convolve(nz,np.ones(6)/6,'same'); nz=np.convolve(nz,np.ones(2)/2,'same')   # band-ish 2-6 kHz
    click=nz*np.exp(-t/0.0018)*0.35
    x=body+click; x[-int(.01*SR):]*=np.linspace(1,0,int(.01*SR)); x/=np.abs(x).max()
    return np.stack([x,x],1).astype(np.float32)
def dash_draw(d=0.36,rate=26.0):
    # frame 7 connector drawing on: soft airy noise pulsed at the dash rate, swelling then easing out like the line (eio over 10 f)
    n=int(SR*d); t=np.arange(n)/SR; x=np.random.default_rng(7).normal(0,1,n)
    x=x-np.convolve(x,np.ones(8)/8,'same'); x=np.convolve(x,np.ones(3)/3,'same')
    puls=0.55+0.45*(np.sin(2*np.pi*rate*t)>0)
    env=np.sin(np.pi*np.clip(t/d,0,1))**1.5
    y=x*puls*env; y/=np.abs(y).max(); return np.stack([y,y*0.92],1).astype(np.float32)
S['dash_draw']=dash_draw()
for k in range(5): S[f'blip{k}']=blip(1000*(0.97+0.015*k),180*(0.97+0.015*k),seed=k)   # tiny variation word to word
S['blip_h']=blip(900,150,0.11,seed=9)                                                     # hero line: a touch lower/fuller
LOCK_ENDS=json.load(open(R+'render/lock_ends.json'))
# ---- sound design v3: the 30 effects extracted from the blue reference video, placed by its rules
# (plain caption words get no sound; lockup starts get a click/swish; hard-hitting hero words get an impact;
#  badges/stamps get click+boom; cards/UI get a tonal pop in and a thump/swish out; small follow-ups get a tick).
# Levels copy the reference's balance: each file is peak-normalised to -1 dBFS, so its gain is
# (its peak in the reference) + (our voice RMS - the reference voice RMS = +1.4 dB) + 1 dB.
RB=R+'assets/sfx/ref_blue/'; IDX={m['file'][:2]:m for m in json.load(open(RB+'index.json'))}
def rb(num): return IDX[num]['file'][:-4]
for num,m in IDX.items(): S[m['file'][:-4]]=load(RB+m['file'])
def cue(num,t,trim=0.0): return (rb(num),t,IDX[num]['peak_in_reference_dBFS']+1.4+1+trim)
F_=1/30
C11=json.load(open(R+'render/chart11_cues.json'))
def paper_flip(seed,d=0.82,land=18/30):
    # paper turning over: a fluttering high rustle with crinkles that builds while the sheet turns,
    # then a soft papery flap (low-passed noise + a light 140 Hz body) as it lands on the surface
    rng=np.random.default_rng(seed); n=int(SR*d); t=np.arange(n)/SR
    nz=rng.normal(0,1,n); hp=np.diff(nz,prepend=0); hp=np.convolve(hp,np.ones(3)/3,'same')
    imp=(rng.random(n)<0.006)*rng.uniform(0.5,1.5,n); crk=np.convolve(imp,np.exp(-np.arange(int(.004*SR))/(.0008*SR)),'same')
    env=np.where(t<land,(t/land)**1.6,np.exp(-(t-land)/0.028))
    flutter=0.55+0.45*np.sin(2*np.pi*(7+6*t/land)*t)
    rustle=hp*(0.45+2.2*crk)*env*flutter
    lo=np.convolve(rng.normal(0,1,n),np.ones(26)/26,'same')*5
    flap=np.where(t>=land,lo*np.exp(-(t-land)/0.03),0)+np.where(t>=land,0.6*np.sin(2*np.pi*140*(t-land))*np.exp(-(t-land)/0.045),0)
    x=rustle/np.abs(rustle).max()*0.8+flap/np.abs(flap).max()*1.0
    x[:int(.005*SR)]*=np.linspace(0,1,int(.005*SR)); x[-int(.02*SR):]*=np.linspace(1,0,int(.02*SR)); x/=np.abs(x).max()
    r=np.roll(x,int(.0004*SR)); return np.stack([x,r],1).astype(np.float32)
FLIPS=json.load(open(R+'render/paper_flips.json'))
for k,tf in enumerate(FLIPS): S[f'paper{k}']=paper_flip(20+k)
# page turn-over from the top-left corner (4, 10, 13): sheet lands face-down for 5 f, then the page peels over 20 f;
# the same paper synth, stretched so the rustle builds across the peel and the soft flap lands as the page clears (25 f)
CURLS=json.load(open(R+'render/paper_curls.json'))
cues=[
 cue('01',0.00),                                              # 1: opening title swish-pop
 cue('08',1.62),                                              #    last word of "the tie." lands: sparkle tick
 cue('02',2.28),cue('07',2.35),                               # 2a: whoosh into the Venn, circles draw (low-mid swell)
 cue('24',at('adhd',2.5)+0.28),cue('12',3.787),               #    lens "?" pops (UI pop), second flick (small tick)
 cue('05',3.90),                                              # 3: hard cut back to the head: low thud
 # 4: the torn paper turns over onto the wood -> paper flip (added below)
 cue('01',9.58),cue('11',at('link',9.6)),                     # 2b: swish into the callback, glow on "link" (UI bloop)
 cue('04',12.90),                                             # 5: riser as the hourglass rises out of the clouds
 cue('21',14.32),                                             #    "a long time" lands: tick
 cue('28',15.48),cue('17',at('classified',15.5)-0.05),        # 6: swish out, dialog card pops in (click + pop)
 cue('03',at('way',17.0)),                                    #    "Done" button press: high tick
 cue('28',18.38),                                             # 7: dialog leaves
 cue('18',at('attention',18.4)-0.1),cue('18',at('deficit',18.4)-0.1),
 cue('13',at('hyperactivity',18.4)-0.1),cue('19',at('disorder',18.4)-0.1),   #    pieces lock in; last one completes the word: badge pop
 *[('dash_draw',at(w_,18.4)-F_,-20.0) for w_ in ('attention','deficit','hyperactivity','disorder')],  # 7: dashed connectors draw out to the full words
 cue('05',21.00),cue('14',21.633),                            # 8: cut to head, "dumb." hits: impact
 cue('01',22.60),cue('08',22.53+33*F_),cue('09',22.53+40*F_), # 9a: speaker rises (swish), halo flicks (sparkle ticks)
 cue('13',24.98),                                             #    "those symptoms." lands: tick
 cue('07',25.90),                                          # 9b: low-mid swell into the orbs, "attention deficit." impact (a touch softer)
 ('dissolve',28.20-0.11+2*F_,-9.0),                          # 10: the CRT switches on at the cut (skill: clean digital)
 # 11: sounds from the video-motion-study skill (house_style §8 + sfx INDEX): the cut stays clean (no whoosh/pop on the
 #     screen change), the graph moving gets gears.wav (bars rise in, then Drawing rises / Chores drops on "hyperfocus"),
 #     each chart tag gets pop_ui at vol 0.5 x master 0.62. Start = cue - the file's peak so the hit lands on the frame.
 ('gears',C11['bars_in'][0]+0.05-0.10,-6.0),('gears',C11['swap']-0.10,-4.5),
 ('pop_ui',C11['tags'][0]-0.28,-7.2),('pop_ui',C11['tags'][1]-0.28,-7.2),
 cue('25',32.62),cue('08',35.98),                             # 12: chart leaves (low thump), "hyperactive." sparkle
 cue('02',36.63),                                             # 13: whoosh in
 # 13: three sticky notes turn over, one per word -> paper flips (added below)
 cue('29',39.55),                                             # 14: sub drop under the last line
]
# ---- v4 animation sounds, from the video-motion-study skill's library (assets/sfx/INDEX.md: start = cue - file peak)
PS=0.35                                                       # paper_slide.wav peak
cues+=[('paper_slide',tf+9*F_-PS,-8.0) for tf in FLIPS]       # 9b: the green sign whips over (peak mid-turn)
cues+=[('paper_slide',tf+(6+14)*F_-PS,-8.0) for tf in CURLS]  # 4: page turn-over, peak as the fold crosses the middle
S['ref2_g_drop']=load(R+'assets/sfx/ref2_g_drop.wav')
STICKS=json.load(open(R+'render/sticky_sticks.json'))
cues+=[('ref2_g_drop',tf+7*F_-0.22,-8.0) for tf in STICKS]    # 10, 13: sticky note sticks on (skill: objects dropping in), hit on top-edge contact
SL12=json.load(open(R+'render/slash12.json'))
cues+=[('paper_slide',32.62+5*F_-PS,-8.0),('gears',SL12-0.10,-8.0)]   # 12: torn photo slides in; red dashed slash strikes HYPERACTIVE
V4=json.load(open(R+'render/sfx_v4_cues.json'))
for tc,n_,fl in V4['canvas']:
    if n_=='3': cues.append(('pop_media',tc+3*F_-0.12,-9.0))  # 3: yellow label box pops in
for ta,n_,kind in V4['extras']:
    if kind=='wipe': cues.append(('gears',ta-0.10,-9.0))      # 4: red dashed strike draws on
    if kind=='breathe': cues.append(('pop_ui',ta+3*F_-0.28,-8.0))   # 10: corner brackets pop
# captions (the user asked for word sounds now): setup words get the soft per-word blip measured from their reel,
# hero words get pop_ui; a word sound is skipped when another hit already lands within 0.15 s
taken=[t for _,t,_ in cues]
def free(t): return all(abs(t-x)>0.15 for x in taken)
for k,t in enumerate(sorted(V4['setup'])):
    if free(t): cues.append((f'blip{k%5}',t,-21.0)); taken.append(t)
seen=set()
for t,n_ in sorted(V4['hero']):                               # first hero word of a caption: pop_ui; the rest: the deeper hero blip
    if not free(t-0.1): seen.add(n_); continue
    if n_ in seen: cues.append(('blip_h',t,-18.0))
    else: cues.append(('pop_ui',t-0.28,-10.0)); seen.add(n_)
    taken.append(t-0.1)
import os
OUT_WAV='render/mix.wav'
if os.environ.get('MIX_V5'):
    # v5 motion pass (reference 15): a sound on every new graphic transition, skipped where a v4 hit already sits
    OUT_WAV='render/mix_v5.wav'
    hits=[t for n_,t,_ in cues if not n_.startswith('blip')]
    def near(t): return any(abs(t-x)<0.2 for x in hits)
    TR=json.load(open(R+'render/transitions_v5.json'))
    w_=S['whoosh_air'][int(0.35*SR):int(1.25*SR)].copy()                 # trimmed whoosh, peak 0.37 s in
    w_[:int(0.02*SR)]*=np.linspace(0,1,int(0.02*SR))[:,None]; w_[-int(0.25*SR):]*=np.linspace(1,0,int(0.25*SR))[:,None]
    S['whoosh_cut']=w_; WP=0.37
    S['typing']=load(R+'assets/sfx/ref_typing_b.wav')
    for c,kind in TR.items():
        t=int(c)*F_
        if kind in ('whip','whipv','roll'):                          # v6: whooshes up front (they were ~28 dB down, inaudible)
            cues.append(('whoosh_cut',t-WP,-7.0))
        elif kind=='invert1':
            cues+=[('double_click',t-0.01,-14.0),('thump_hi',t,-12.0)]
        elif kind=='invert3':
            if not near(t): cues.append((rb('15'),t-0.02,IDX['15']['peak_in_reference_dBFS']+0.5))
        elif kind in ('flash','flash2'):
            cues+=[('ref_click',t-0.01,-15.0),('whoosh_cut',t-WP,-15.0)]
        elif kind=='glitch':
            cues+=[('riser',t-0.75,-14.0),('double_click',t-2*F_,-12.0),('thump_hi',t,-13.0)]
        elif kind in ('invert1','invert3'):
            cues.append(('whoosh_cut',t-WP,-13.0))
    # 12 hyperactive (ref NVIDIA board): typing, arc, re-frame swish, big whoosh on the whip down, thud as HYPER lands
    HY=json.load(open(R+'render/hyper12.json'))
    cues+=[('typing',wt+4*F_,-20.0) for wt in HY['type'][::2]]
    cues+=[('dash_draw',HY['arc']*F_,-20.0),('whoosh_cut',HY['reframe']*F_-WP,-13.0),
           ('whoosh_cut',(HY['whip']+HY.get('whipn',8)/2)*F_-WP,-6.0),('thump',HY['hero']+6*F_,-7.0),
           ('whoosh_cut',(HY['f_in']+5)*F_-WP,-12.0)]
    cues.append((rb('28'),(1219-8)*F_,IDX['28']['peak_in_reference_dBFS']-2.0))   # end: scale-down fade
for name,t,db in cues:
    s=S[name]*10**(db/20); i=int(t*SR); j=min(len(mix),i+len(s)); mix[i:j]+=s[:j-i]
pk=np.abs(mix).max(); lim=10**(-1.5/20)
mix=np.where(np.abs(mix)>lim*0.8, np.sign(mix)*(lim*0.8+(lim*0.2)*np.tanh((np.abs(mix)-lim*0.8)/(lim*0.2))), mix)
print('peak before',20*np.log10(pk),'after',20*np.log10(np.abs(mix).max()), 'cues',len(cues))
pcm=(np.clip(mix,-1,1)*32767).astype(np.int16)
with wave.open(R+OUT_WAV,'wb') as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
