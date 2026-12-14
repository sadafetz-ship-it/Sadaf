"""Clip audio: cut segments from the dereverbed track, EQ, downward expander between words, fixed-gain -14 LUFS."""
import subprocess, json, re, wave, numpy as np, sys
exec(open('build.py').read().split('def build_audio_graph')[0].split('# ---')[0]) if False else None
SEGS = [(84.08, 96.2), (98.5, 103.05), (103.72, 105.84), (107.54, 120.1)]
DRY, OFF = 'p_dry.wav', 80.0
EQ = ("highpass=f=75:p=2,lowpass=f=12000:p=2,equalizer=f=170:t=q:w=0.9:g=4,equalizer=f=330:t=q:w=1:g=5,"
      "equalizer=f=1500:t=q:w=1.1:g=-4,equalizer=f=3000:t=q:w=1.1:g=-5,equalizer=f=6000:t=q:w=1.4:g=-2,deesser=i=0.4,"
      "acompressor=threshold=-20dB:ratio=2:attack=10:release=150:makeup=1")
parts = ';'.join(f"[0:a]atrim=start={a-OFF:.3f}:end={b-OFF:.3f},asetpts=PTS-STARTPTS,afade=t=in:d=0.012,afade=t=out:st={b-a-0.015:.3f}:d=0.015[a{i}]" for i, (a, b) in enumerate(SEGS))
tot = sum(b - a for a, b in SEGS)
g = parts + ';' + ''.join(f'[a{i}]' for i in range(len(SEGS))) + f"concat=n={len(SEGS)}:v=0:a=1,{EQ},afade=t=out:st={tot-0.25:.3f}:d=0.25[o]"
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', DRY, '-filter_complex', g, '-map', '[o]', '-ar', '48000', '-ac', '1', 'fa_eq.wav'], check=True)
w = wave.open('fa_eq.wav'); sr = w.getframerate(); x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(float) / 32768
# downward expander: envelope (10 ms), threshold from speech level, max 14 dB cut, attack 3 ms / release 80 ms
h = int(sr * 0.01); env = np.sqrt(np.convolve(x ** 2, np.ones(h) / h, 'same')) + 1e-9
edb = 20 * np.log10(env); speech = np.percentile(edb, 80)
thr = speech - float(sys.argv[1] if len(sys.argv) > 1 else 22)
gdb = np.clip((edb - thr) * 2.0, -18, 0)            # ratio ~1:3 below threshold
a_att, a_rel = np.exp(-1 / (0.003 * sr)), np.exp(-1 / (0.08 * sr))
sm = np.empty_like(gdb); s = 0.0
for i, v in enumerate(gdb):
    c = a_att if v > s else a_rel; s = c * s + (1 - c) * v; sm[i] = s
y = x * 10 ** (sm / 20)
o = wave.open('fa_exp.wav', 'w'); o.setnchannels(1); o.setsampwidth(2); o.setframerate(sr); o.writeframes((np.clip(y, -1, 1) * 32767).astype(np.int16).tobytes())
# fixed-gain loudness to -14 LUFS (measure, then apply gain + limiter)
m = subprocess.run(['ffmpeg', '-v', 'info', '-i', 'fa_exp.wav', '-af', 'ebur128', '-f', 'null', '-'], capture_output=True, text=True).stderr
I = float(re.findall(r'I:\s+(-?[\d.]+) LUFS', m)[-1]); gain = -14 - I
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', 'fa_exp.wav', '-af', f'volume={gain:.2f}dB,alimiter=limit=0.84:level=false:attack=3:release=60', '-ar', '48000', 'clip_audio_final.wav'], check=True)
print('measured', I, 'gain', round(gain, 2))
