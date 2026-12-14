import numpy as np, subprocess, noisereduce as nr
sr=48000
def dec(src,flt=""):
    a=subprocess.run(["ffmpeg","-v","error","-i",src,"-ac","1","-ar",str(sr)]+(["-af",flt] if flt else [])+["-f","f32le","-"],capture_output=True).stdout
    return np.frombuffer(a,np.float32).copy()
# 1) rumble/hum: steep high-pass + notch on 50/60 Hz harmonics region
a=dec("cut.wav","highpass=f=90:poles=2,highpass=f=90:poles=2")
# 2) spectral denoise: noise profile from the quietest 50 ms windows
w=int(.05*sr); r=np.array([np.sqrt((a[i:i+w]**2).mean()) for i in range(0,len(a)-w,w)])
q=np.argsort(r)[:max(8,len(r)//12)]
noise=np.concatenate([a[i*w:(i+1)*w] for i in sorted(q)])
b=nr.reduce_noise(y=a,sr=sr,y_noise=noise,stationary=True,prop_decrease=0.85,n_fft=2048,freq_mask_smooth_hz=300,time_mask_smooth_ms=60)
subprocess.run(["ffmpeg","-v","error","-y","-f","f32le","-ar",str(sr),"-ac","1","-i","-","dn.wav"],input=b.astype(np.float32).tobytes())
