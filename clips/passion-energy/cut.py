import subprocess,sys,json
SRC=sys.argv[1];OUT=sys.argv[2]
F=lambda t: round(t*30)/30
# crop presets in the un-rotated 1600x720 frame: (x,y,w,h) or 'wide'
C={"host_med":(590,0,405,720),"host_cu":(620,0,340,604),
   "guest_med":(630,0,405,720),"guest_cu":(662,40,340,604),"wide":"wide"}
# segments (src in, src out) with shots inside each: (shot start, crop)
SEG=[
 (49.53,66.88,[(49.53,"host_med"),(54.47,"host_cu"),(60.733,"guest_med"),(63.10,"guest_cu")]),
 (68.27,72.05,[(68.27,"guest_med")]),
 (72.45,75.14,[(72.45,"guest_cu")]),
 (83.85,91.86,[(83.85,"guest_med"),(86.267,"wide"),(91.367,"guest_cu")]),
 (93.70,95.52,[(93.70,"guest_med")]),
 (97.16,98.50,[(97.16,"guest_cu")]),
]
fc=[];vl=[];al=[];n=0
for si,(a,b,shots) in enumerate(SEG):
    a,b=F(a),F(b)
    fc.append(f"[0:a]atrim={a}:{b},asetpts=PTS-STARTPTS,afade=t=in:d=0.012,afade=t=out:st={b-a-0.015:.3f}:d=0.015[a{si}]");al.append(f"[a{si}]")
    for k,(s,c) in enumerate(shots):
        s=max(F(s),a); e=F(shots[k+1][0]) if k+1<len(shots) else b
        settle="scale=w='max(1080,2*round(540*(1.045-0.045*(1-pow(1-min(1,t/0.7),3)))))':h=-2:eval=frame:flags=lanczos,crop=1080:1920,setsar=1"
        if c=="wide":
            g=(f"[0:v]trim={s}:{e},setpts=PTS-STARTPTS,crop=1280:720:160:0,split[w1][w2];"
               f"[w1]scale=-2:1920,crop=1080:1920,gblur=sigma=40,eq=brightness=-0.12[bg{n}];"
               f"[w2]scale=1242:-2:flags=lanczos,crop=1080:ih[fg{n}];[bg{n}][fg{n}]overlay=0:(H-h)/2,{settle}[v{n}]")
        else:
            x,y,w,h=C[c]
            g=f"[0:v]trim={s}:{e},setpts=PTS-STARTPTS,crop={w}:{h}:{x}:{y},scale=1080:1920:flags=lanczos,{settle},unsharp=5:5:0.6[v{n}]"
        fc.append(g);vl.append(f"[v{n}]");n+=1
fc.append("".join(vl)+f"concat=n={n}:v=1:a=0,fps=30,format=yuv420p[vo]")
fc.append("".join(al)+f"concat=n={len(al)}:v=0:a=1,loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000[ao]")
cmd=["ffmpeg","-v","error","-y","-noautorotate","-i",SRC,"-filter_complex",";".join(fc),"-map","[vo]","-map","[ao]",
     "-c:v","libx264","-preset","slow","-crf","17","-profile:v","high","-c:a","aac","-b:a","192k","-movflags","+faststart",OUT]
subprocess.run(cmd,check=True)
