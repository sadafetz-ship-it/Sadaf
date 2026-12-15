"""Voice v3: replace the speakers' audio with the user's clear recording (a phone screen recording of the episode playing
continuously, 75 s) and keep it locked to the lips.

How the sync is made exact:
  - The edit's picture (adhd_raw_cut_nose_centred_40s_clean_audio.mp4, 1219 frames @30) is 17 pieces of the raw upload.
    For each piece we know V (its first frame in the edit) and O (source frame - edit frame), measured by matching
    frame-difference motion between the edit and the raw upload, and cut points checked on both sides.
  - The recording sits at a constant offset from the raw upload's audio: rec_t = src_t - 27.0325 s (measured by
    cross-correlation at 7 points from 28 s to 92 s: identical to 0.1 ms, so no speed drift).
  - Edit time t in piece k shows source frame (t*30 + O_k), so it gets recording audio at (t + O_k/30) - 27.0325.
    Pieces join with 8 ms equal-power crossfades.
Writes render/voice_v3.wav (48 kHz mono), loudness-matched to voice_v2 (-16 LUFS, peak <= -3 dBFS)."""
import numpy as np, subprocess, json, sys, os
R = '/home/user/Sadaf/clips/adhd_sensitivity_question/'
REC = sys.argv[1] if len(sys.argv) > 1 else None
SR = 48000; FPS = 30; N_FR = 1219; OFF = -27.0325
V = [0, 177, 187, 201, 214, 375, 388, 451, 472, 535, 634, 679, 765, 837, 879, 993, 1104, N_FR]   # edit frame where each piece starts
A = [810, 992, 1007, 1266, 1302, 1467, 1508, 1579, 1605, 1680, 1786, 1832, 1934, 2010, 2060, 2184, 2705]   # its source frame at the ORIGINAL start
V0 = [0, 177, 188, 201, 214, 375, 388, 451, 472, 535, 634, 679, 765, 834, 880, 994, 1104]                # starts A was measured against
O = [a - v for a, v in zip(A, V0)]                                                                        # source frame = edit frame + O

def load(p):
    return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'],
                                        capture_output=True, check=True).stdout, np.float32)

def build(rec):
    n = int(round(N_FR / FPS * SR)); out = np.zeros(n, np.float32); xf = int(0.008 * SR)
    for k in range(17):
        t0, t1 = V[k] / FPS, V[k + 1] / FPS
        i0, i1 = int(round(t0 * SR)), int(round(t1 * SR))
        r0 = int(round((t0 + O[k] / FPS + OFF) * SR))                    # recording sample that belongs at edit sample i0
        a, b = i0 - (xf if k else 0), min(n, i1 + (xf if k < 16 else 0))
        q0 = r0 - (i0 - a); seg = np.zeros(b - a, np.float32)                   # the recording starts 1 frame after the edit's
        s_, e_ = max(0, q0), min(len(rec), q0 + (b - a))                           # first frame: that gap stays silent
        if e_ > s_: seg[s_ - q0:e_ - q0] = rec[s_:e_]
        w = np.ones(b - a, np.float32)
        if k: w[:2 * xf] = np.sin(np.linspace(0, np.pi / 2, 2 * xf)) ** 2       # equal-power-ish fade in over the join
        if k < 16: w[-2 * xf:] = np.cos(np.linspace(0, np.pi / 2, 2 * xf)) ** 2
        out[a:b] += seg * w
    return out

if __name__ == '__main__':
    rec = load(REC)
    v = build(rec)
    tmp = R + 'render/_voice_v3_raw.wav'
    import wave
    with wave.open(tmp, 'wb') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(v, -1, 1) * 32767).astype(np.int16).tobytes())
    chain = 'highpass=f=60:poles=2,loudnorm=I=-16:TP=-3:LRA=9,aresample=48000,alimiter=limit=0.7:attack=3:release=60:level=false'
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', tmp, '-af', chain, '-ac', '1', R + 'render/voice_v3.wav'], check=True)
    os.remove(tmp)
    # the recording starts 0.176 s in (screen-recorder silence), i.e. at edit 0.209 s, mid-"But": the first 0.22 s of the
    # edit come from voice_v2 (the source's own sound, ~3 ms from the picture there), crossfaded into the recording over
    # edit 0.215-0.240 s (after the recording's abrupt first samples)
    v3 = load(R + 'render/voice_v3.wav').copy(); v2 = load(R + 'render/voice_v2.wav')
    a_, b_ = int(0.215 * SR), int(0.240 * SR); g = np.ones(len(v3), np.float32); g[:a_] = 0; g[a_:b_] = np.sin(np.linspace(0, np.pi / 2, b_ - a_)) ** 2
    v3 = v3 * g + v2[:len(v3)] * np.sqrt(1 - g ** 2) * (np.arange(len(v3)) < b_)
    with wave.open(R + 'render/voice_v3.wav', 'wb') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(v3, -1, 1) * 32767).astype(np.int16).tobytes())
    print('voice_v3.wav written', len(v) / SR, 's')
