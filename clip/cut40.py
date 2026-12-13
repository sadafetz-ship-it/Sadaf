import re, subprocess
FPS = 30
R = [(0, 449), (594, 1101), (1264, 1390), (1707, 1891)]   # output frames of the 63 s clip, end exclusive
def t2s(t): h, m, s = t.split(":"); return int(h)*3600 + int(m)*60 + float(s)
def ts(t): cs = int(round(max(t, 0)*100)); return f"{cs//360000}:{cs//6000%60:02d}:{cs//100%60:02d}.{cs%100:02d}"
# --- retime captions
src = open("captions_satoshi.ass").read().splitlines()
out = []; off = 0.0; ranges = []
for a, b in R: ranges.append((a/FPS, b/FPS, off)); off += (b - a)/FPS
for ln in src:
    if not ln.startswith("Dialogue"): out.append(ln); continue
    p = ln.split(",", 9); st, en = t2s(p[1]), t2s(p[2])
    for a, b, o in ranges:
        if en <= a + 0.02 or st >= b - 0.02: continue
        if st < a - 0.15: continue                     # phrase started before this piece: belongs to dropped part
        d = max(0.0, a - st); ns = max(st, a) - a + o; ne = min(en, b) - a + o
        txt = p[9]
        if d: txt = re.sub(r"\\t\((\d+),(\d+)", lambda m: f"\\t({max(0,int(m[1])-int(d*1000))},{max(1,int(m[2])-int(d*1000))}", txt)
        p2 = p[:]; p2[1], p2[2], p2[9] = ts(ns), ts(ne), txt
        out.append(",".join(p2)); break
open("captions_40.ass", "w").write("\n".join(out) + "\n")
# --- cut
vf = "".join(f"[0:v]trim=start_frame={a}:end_frame={b},setpts=PTS-STARTPTS[v{i}];" for i, (a, b) in enumerate(R))
af = "".join(f"[1:a]atrim=start={a/FPS:.5f}:end={b/FPS:.5f},asetpts=PTS-STARTPTS,afade=t=in:d=0.008,afade=t=out:st={(b-a)/FPS-0.012:.4f}:d=0.012[a{i}];" for i, (a, b) in enumerate(R))
cat = "".join(f"[v{i}][a{i}]" for i in range(len(R))) + f"concat=n={len(R)}:v=1:a=1[v][a]"
O = "/home/user/Sadaf/clip/"
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", "clean_track.mp4", "-i", "audio_hq.m4a", "-filter_complex", vf + af + cat,
                "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-preset", "slow", "-crf", "14", "-tune", "film", "-profile:v", "high",
                "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "320k", "-ar", "48000", "-movflags", "+faststart", O + "clip_40s.mp4"], check=True)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", O + "clip_40s.mp4", "-vf",
                "ass=captions_40.ass:fontsdir=/tmp/claude-0/s/379116401015/scratchpad/fonts/sat", "-c:v", "libx264", "-preset", "slow",
                "-crf", "14", "-tune", "film", "-profile:v", "high", "-pix_fmt", "yuv420p", "-c:a", "copy", "-movflags", "+faststart",
                O + "clip_40s_captions.mp4"], check=True)
print("total", off)
