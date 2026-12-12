import json, subprocess, sys
src, out = sys.argv[1], sys.argv[2]
R = [(27.02,34.00),(42.20,61.04),(61.08,76.45),(90.15,94.00)]
sil = [(32.80,33.16),(33.32,33.69),(42.54,43.52),(48.66,49.01),(49.23,50.39),(52.27,52.73),(53.24,53.60),(55.51,56.13),
       (59.22,59.65),(63.83,64.58),(66.64,67.08),(68.42,68.74),(72.33,72.89)]
pieces=[]
for a,b in R:
    s=a
    for x,y in sil:
        if a<x and y<b and y-x>0.3:
            pieces.append((s,x+0.1)); s=y-0.1
    pieces.append((s,b))
tot=sum(e-s for s,e in pieces)
for s,e in pieces: print(f"{s:6.2f} -> {e:6.2f}  ({e-s:4.2f})")
print(f"{len(pieces)} pieces, {tot:.2f} s")
fc=[]
for k,(s,e) in enumerate(pieces):
    fc.append(f"[0:v]trim=start={s:.3f}:end={e:.3f},setpts=PTS-STARTPTS[v{k}]")
    fc.append(f"[0:a]atrim=start={s:.3f}:end={e:.3f},asetpts=PTS-STARTPTS,afade=t=in:d=0.012,afade=t=out:st={e-s-0.012:.3f}:d=0.012[a{k}]")
fc.append(''.join(f"[v{k}][a{k}]" for k in range(len(pieces)))+f"concat=n={len(pieces)}:v=1:a=1[v][a]")
open(out+'.fc','w').write(';\n'.join(fc))
subprocess.run(['ffmpeg','-v','error','-y','-i',src,'-filter_complex_script',out+'.fc','-map','[v]','-map','[a]','-c:v','libx264','-crf','17',
  '-preset','slow','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-movflags','+faststart',out],check=True)
json.dump([{'start':s,'end':e} for s,e in pieces],open(out+'.edl.json','w'),indent=1)
