import numpy as np,subprocess,sys,wave
from numpy.fft import rfft,irfft
from scipy.linalg import solve_toeplitz
from scipy.signal import lfilter
sr=48000
def ld(f):
    b=subprocess.run(['ffmpeg','-v','error','-i',f,'-ac','1','-ar',str(sr),'-f','s16le','-'],capture_output=True).stdout
    return np.frombuffer(b,np.int16)/32768
def whiten(x,order=32,blk=4096):
    e=np.zeros_like(x)
    for s in range(0,len(x),blk):
        seg=x[max(0,s-blk):s+2*blk]
        if len(seg)<order*4: break
        w=seg*np.hanning(len(seg)); r=np.correlate(w,w,'full')[len(w)-1:len(w)+order+1]
        if r[0]<1e-9: continue
        r=r.copy(); r[0]*=1.0001; a=solve_toeplitz(r[:order],r[1:order+1])
        b=x[max(0,s-order):s+blk]; res=lfilter(np.r_[1,-a],[1],b)
        e[s:s+blk]=res[len(b)-min(blk,len(x)-s):]
    return e
def kernel(x,lo=40,hi=125):
    e=whiten(x);N=len(e);E=rfft(e,2*N);ac=irfft(np.abs(E)**2)[:int(260*sr/1000)];ac/=ac[0]
    sig=np.std(ac[int(150*sr/1000):int(250*sr/1000)])
    h=np.zeros(int(hi*sr/1000)+1);seg=ac[int(lo*sr/1000):len(h)]
    keep=np.abs(seg)>4*sig; h[int(lo*sr/1000):]=seg*keep
    return h,ac,sig
def apply(x,h,k=1.0):
    N=len(x);L=N+len(h)*4;X=rfft(x,L);H=rfft(np.r_[0*h[:1],h[1:]]*k,L)
    return irfft(X/(1+H),L)[:N]
def score(x):
    e=whiten(x);N=len(e);E=rfft(e,2*N);ac=irfft(np.abs(E)**2)[:int(260*sr/1000)];ac/=ac[0]
    sig=np.std(ac[int(150*sr/1000):int(250*sr/1000)]);lag=np.arange(len(ac))/sr*1000
    return np.max(np.abs(ac[(lag>45)&(lag<65)]))/sig,np.max(np.abs(ac[(lag>100)&(lag<115)]))/sig
if __name__=='__main__':
    x=ld(sys.argv[1]);print('before',score(x))
    y=x.copy()
    for it in range(3):
        h,ac,sig=kernel(y);print('iter',it,'taps',int((h!=0).sum()),'sum|h| %.3f'%np.abs(h).sum())
        y=apply(y,h);print('  after',score(y))
    y*=np.sqrt((x**2).sum()/(y**2).sum())
    pcm=(np.clip(y,-1,1)*32767).astype(np.int16)
    with wave.open(sys.argv[2],'wb') as w: w.setnchannels(1);w.setsampwidth(2);w.setframerate(sr);w.writeframes(pcm.tobytes())
