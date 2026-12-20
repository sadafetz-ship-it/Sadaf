import json,subprocess,sys,numpy as np
VID,CUES,CAPV,OUT=sys.argv[1:5];FPS=30;S="/tmp/claude-0/s/318028508740/scratchpad/sfx/"
def load(f):
    r=subprocess.run(["ffmpeg","-v","error","-i",f,"-ac","2","-ar","48000","-f","f32le","-"],capture_output=True,check=True).stdout
    return np.frombuffer(r,np.float32).reshape(-1,2)
SND={"set":load(S+"tak_small.wav")*10**(-9/20),"bold":load(S+"tak_bold.wav")*10**(-7/20)}
dur=float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",CAPV]))
trk=np.zeros((int(dur*48000)+48000,2),np.float32)
for x in json.load(open(CUES)):
    t=x["t"]-(3/FPS if x["kind"]=="bold" else 1/FPS)+1/FPS
    k=int(max(t,0)*48000);snd=SND[x["kind"]];trk[k:k+len(snd)]+=snd[:len(trk)-k]
trk.tofile("_sfx.f32")
subprocess.run(["ffmpeg","-v","error","-y","-i",CAPV,"-i",VID,"-f","f32le","-ar","48000","-ac","2","-i","_sfx.f32",
  "-filter_complex","[1:a]aresample=48000[v];[v][2:a]amix=inputs=2:normalize=0:duration=first,alimiter=limit=0.84:level=disabled[a]",
  "-map","0:v","-map","[a]","-c:v","copy","-c:a","aac","-b:a","192k","-movflags","+faststart",OUT],check=True)
