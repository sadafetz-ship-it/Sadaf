"""Sound design: cleaned voice + SFX from assets/sfx, placed on the storyboard's cues (word onsets from words.json).
SFX sit 14-22 dB under the voice; a soft limiter keeps the peak at -1.5 dBFS."""
import json, subprocess, numpy as np, io, wave
R='/home/user/Sadaf/clips/adhd_sensitivity_question/'; SR=48000
def load(path):
    raw=subprocess.run(['ffmpeg','-v','error','-i',path,'-f','f32le','-ac','2','-ar',str(SR),'-'],capture_output=True,check=True).stdout
    return np.frombuffer(raw,np.float32).reshape(-1,2).copy()
voice=load(R+'render/voice_v2.wav'); mix=voice.copy()   # v2: echo removed, natural tone (clean_voice.py)
W=json.load(open(R+'render/words.json'))
def at(tok,after):
    for w in W:
        if w['s']>=after-0.05 and w['w'].lower().strip('.,')==tok: return w['s']
    raise KeyError(tok)
def thump(f=55,d=0.35):
    t=np.arange(int(SR*d))/SR; s=np.sin(2*np.pi*f*t*(1-0.3*t/d))*np.exp(-t*9); return np.stack([s,s],1).astype(np.float32)
S={n:load(R+f'assets/sfx/{n}.wav') for n in ['whoosh_air','paper_slide','pop_ui','ref_ding','ref_click','double_click','dissolve','pop_media']}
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
for k in range(5): S[f'blip{k}']=blip(1000*(0.97+0.015*k),180*(0.97+0.015*k),seed=k)   # tiny variation word to word
S['blip_h']=blip(900,150,0.11,seed=9)                                                     # hero line: a touch lower/fuller
LOCK_ENDS=json.load(open(R+'render/lock_ends.json'))
cues=[  # (sound, time s, gain dB) -- times follow the storyboard v3 motion notes
 ('whoosh_air',0.00,-22),
 ('paper_slide',2.28,-20),('pop_ui',at('adhd',2.5)+0.28,-20),                 # 2a: Venn draws, "?" lens
 ('dissolve',9.58,-20),('whoosh_air',12.85,-21),('ref_ding',at('link',9.6),-18),                        # 2b: callback, glow ding on "link"
 ('ref_ding',at('classified',15.5)-0.05,-17),('ref_click',at('way',17.0),-14), # 6: error ding on the pop-up, Done click
 ('ref_click',at('attention',18.4)-0.05,-16),('ref_click',at('deficit',18.4)-0.05,-16),
 ('ref_click',at('hyperactivity',18.4)-0.05,-16),('ref_click',at('disorder',18.4)-0.05,-16),   # 7: puzzle clicks
 ('thump',at('tom',20.6),-10),                                                 # 8: low thump on "dumb"
 ('whoosh_air',22.45,-21),                                                     # 9a
 ('dissolve',25.85,-19),                                                       # 9b
 ('paper_slide',30.58,-21),('pop_ui',at('hyperfocus',30.6)-0.05,-18),          # 11: chart draws, tag drops
 ('thump_hi',at('misleading',37.0)-0.05,-13),('thump_hi',at('confusing',37.0)-0.05,-13),('thump',39.14,-11),  # 13: three stamps
 ('pop_media',at('it',40.0)+0.1,-20),                                          # 14: end pop
]
# text sounds from the reference: soft tick when a caption block starts, riser into each hard cut out of a block
# per-word text sound from the user's reel: one blip on every caption word as it appears (replaces the block-start tick)
WA=[tuple(w) for w in json.load(open(R+'render/word_appear.json'))]
WA+=[(30.6+15/30,'w')]+[(30.6+(18+4*i)/30+3/30,'w') for i in range(4)]      # 11: ATTENTION title + the four labels sliding up
last=-1
for k,(t,kind) in enumerate(sorted(WA)):
    t=max(0.0,t)
    if t-last<0.07: continue                      # two words landing together get one blip
    cues.append(('blip_h' if kind=='h' else f'blip{k%5}',t,-9 if kind=='h' else -11)); last=t
# removed at the user's request (the rising tone read as an unwanted frequency): for te in LOCK_ENDS: cues.append(('riser',te-len(S['riser'])/SR,-25))
cues+=[('sub',at('classified',15.5)-0.02,-14),                                    # dialog lands
       ('pop_ui',3.587+0.2,-24),                                                  # 2a second lens flick
       ('whoosh_air',22.6,-22),('ref_ding',22.53+33/30,-24),('ref_ding',22.53+40/30,-26),   # 9a rise, halo flicks
       ('pop_ui',30.6+34/30,-17),('sub',30.6+34/30,-16),('pop_ui',30.6+39/30,-20)] # 11 boxes land
cues=[c for c in cues if not (c[0]=='pop_ui' and abs(c[1]-(at('hyperfocus',30.6)-0.05))<0.01)]
for name,t,db in cues:
    s=S[name]*10**(db/20); i=int(t*SR); j=min(len(mix),i+len(s)); mix[i:j]+=s[:j-i]
pk=np.abs(mix).max(); lim=10**(-1.5/20)
mix=np.where(np.abs(mix)>lim*0.8, np.sign(mix)*(lim*0.8+(lim*0.2)*np.tanh((np.abs(mix)-lim*0.8)/(lim*0.2))), mix)
print('peak before',20*np.log10(pk),'after',20*np.log10(np.abs(mix).max()), 'cues',len(cues))
pcm=(np.clip(mix,-1,1)*32767).astype(np.int16)
with wave.open(R+'render/mix.wav','wb') as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
