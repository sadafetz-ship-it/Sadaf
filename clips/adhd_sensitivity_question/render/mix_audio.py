"""Sound design: cleaned voice + SFX from assets/sfx, placed on the storyboard's cues (word onsets from words.json).
SFX sit 14-22 dB under the voice; a soft limiter keeps the peak at -1.5 dBFS."""
import json, subprocess, numpy as np, io, wave
R='/home/user/Sadaf/clips/adhd_sensitivity_question/'; SR=48000
def load(path):
    raw=subprocess.run(['ffmpeg','-v','error','-i',path,'-f','f32le','-ac','2','-ar',str(SR),'-'],capture_output=True,check=True).stdout
    return np.frombuffer(raw,np.float32).reshape(-1,2).copy()
voice=load(R+'adhd_raw_cut_nose_centred_40s_clean_audio.mp4'); mix=voice.copy()
W=json.load(open(R+'render/words.json'))
def at(tok,after):
    for w in W:
        if w['s']>=after-0.05 and w['w'].lower().strip('.,')==tok: return w['s']
    raise KeyError(tok)
def thump(f=55,d=0.35):
    t=np.arange(int(SR*d))/SR; s=np.sin(2*np.pi*f*t*(1-0.3*t/d))*np.exp(-t*9); return np.stack([s,s],1).astype(np.float32)
S={n:load(R+f'assets/sfx/{n}.wav') for n in ['whoosh_air','paper_slide','pop_ui','ref_ding','ref_click','double_click','dissolve','pop_media']}
S['thump']=thump(); S['thump_hi']=thump(80,0.25)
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
for name,t,db in cues:
    s=S[name]*10**(db/20); i=int(t*SR); j=min(len(mix),i+len(s)); mix[i:j]+=s[:j-i]
pk=np.abs(mix).max(); lim=10**(-1.5/20)
mix=np.where(np.abs(mix)>lim*0.8, np.sign(mix)*(lim*0.8+(lim*0.2)*np.tanh((np.abs(mix)-lim*0.8)/(lim*0.2))), mix)
print('peak before',20*np.log10(pk),'after',20*np.log10(np.abs(mix).max()), 'cues',len(cues))
pcm=(np.clip(mix,-1,1)*32767).astype(np.int16)
with wave.open(R+'render/mix.wav','wb') as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
