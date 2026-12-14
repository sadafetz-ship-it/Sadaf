"""Voice v2: remove the 54 ms slap-back echo in the source recording, then a gentle clean-up that keeps the
speaker's own tone (no tone EQ, light compression) -> render/voice_v2.wav (48 kHz mono, -14 LUFS)."""
import numpy as np, subprocess, wave, os
from deecho import ld, whiten, apply, score, sr
from numpy.fft import rfft, irfft
R='/home/user/Sadaf/clips/adhd_sensitivity_question/'
x=ld(R+'adhd_raw_cut_nose_centred_40s.mp4')
# echo kernel from the whitened autocorrelation, 40-125 ms, only taps 10 sigma above the floor, 55 % strength
e=whiten(x); N=len(e); ac=irfft(np.abs(rfft(e,2*N))**2)[:int(.26*sr)]; ac/=ac[0]
sig=np.std(ac[int(.15*sr):int(.25*sr)]); h=np.zeros(int(.125*sr)+1); i0=int(.04*sr)
seg=ac[i0:len(h)]; h[i0:]=seg*(np.abs(seg)>10*sig)
y=apply(x,h,0.55); y*=np.sqrt((x**2).sum()/(y**2).sum())
print('echo score before/after', score(x), score(y))
tmp=R+'render/_deecho.wav'
with wave.open(tmp,'wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes((np.clip(y,-1,1)*32767).astype(np.int16).tobytes())
chain=','.join(['highpass=f=70:poles=2',                 # rumble only
                'afftdn=nr=10:nf=-60:tn=1',               # light hiss reduction
                'deesser=i=0.4:m=0.5:f=0.5',              # soft de-ess
                'acompressor=threshold=-22dB:ratio=1.8:attack=15:release=220',
                'loudnorm=I=-16:TP=-4:LRA=9','aresample=48000','volume=5dB','alimiter=limit=0.84:attack=3:release=60:level=false'])
subprocess.run(['ffmpeg','-y','-v','error','-i',tmp,'-af',chain,'-ac','1',R+'render/voice_v2.wav'],check=True)
os.remove(tmp); print('voice_v2.wav written')
