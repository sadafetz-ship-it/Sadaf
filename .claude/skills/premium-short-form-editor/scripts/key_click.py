#!/usr/bin/env python3
"""Per-word caption sound: a sharp keyboard click on every word (the user's chosen caption sound).

  python3 key_click.py make [OUTDIR]                 # (re)build key_click.wav, key_click_bold.wav, key_click_preview.wav
  python3 key_click.py mix VIDEO CUES OUT [--fps 30] [--db -9] [--bold-db -7] [--offset-frames 1]

CUES is either timeline.json from plan_timeline.py (captions[].words[] with in_f and hero)
or a flat list [{"t": seconds_word_starts_animating, "kind": "set"|"bold"} or {"t":..,"hero":true}].
The click lands --offset-frames after the word starts animating (its pop-in), setup words get
key_click.wav, hero/bold words the lower, heavier key_click_bold.wav. The voice keeps its level;
the mix goes through a true-peak-safe limiter (alimiter level=disabled, so it is not re-gained to 0 dBFS).
"""
import json, os, subprocess, sys, wave
import numpy as np

SR = 48000
HERE = os.path.dirname(os.path.abspath(__file__))
SFX = os.path.join(HERE, "..", "assets", "sfx")


def _bp(x, lo, hi):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR); X[(f < lo) | (f > hi)] = 0
    return np.fft.irfft(X, len(x))


def click(ping=4200, thock=420, thock_amt=0.35, n=0.04, seed=7):
    """Switch click (1 ms noise 3-12 kHz) + plastic ping + bottom-out tap and keycap thock 4 ms later."""
    rng = np.random.default_rng(seed); t = np.arange(int(n * SR)) / SR
    x = _bp(rng.standard_normal(len(t)), 3000, 12000) * np.exp(-t / 0.0009) * 1.3
    x += np.sin(2 * np.pi * ping * t) * np.exp(-t / 0.0022) * 0.5
    on = t >= 0.004; t2 = np.clip(t - 0.004, 0, None)
    x += _bp(rng.standard_normal(len(t)), 2500, 9000) * np.exp(-t2 / 0.0007) * on * 0.55
    x += np.sin(2 * np.pi * thock * t2) * np.exp(-t2 / 0.006) * on * thock_amt
    x[:6] *= np.linspace(0, 1, 6); x /= np.abs(x).max()
    return (x * 10 ** (-3 / 20)).astype(np.float32)


def _save(path, x):
    w = wave.open(path, "w"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((np.clip(x, -1, 1) * 32767).astype(np.int16).tobytes()); w.close()


def make(out=SFX):
    os.makedirs(out, exist_ok=True)
    small, big = click(), click(3400, 300, 0.6, 0.05)
    _save(os.path.join(out, "key_click.wav"), small); _save(os.path.join(out, "key_click_bold.wav"), big)
    seq = np.zeros(int(2.4 * SR), np.float32)
    for t, s in [(0.1, small), (0.26, small), (0.42, small), (0.62, big), (1.2, small), (1.33, small), (1.47, small), (1.7, big)]:
        k = int(t * SR); seq[k:k + len(s)] += s
    _save(os.path.join(out, "key_click_preview.wav"), seq); print("wrote", out)


def _load(f):
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", f, "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"],
                       capture_output=True, check=True).stdout
    return np.frombuffer(r, np.float32).reshape(-1, 2)


def _events(cues, fps):
    if isinstance(cues, dict):  # plan_timeline.py timeline
        return [(w["in_f"] / fps, bool(w.get("hero"))) for c in cues["captions"] for w in c["words"]]
    return [(c["t"], c.get("kind") == "bold" or bool(c.get("hero"))) for c in cues]


def mix(video, cues, out, fps=30.0, db=-9.0, bold_db=-7.0, offset_frames=1):
    if not os.path.exists(os.path.join(SFX, "key_click.wav")): make()
    snd = {False: _load(os.path.join(SFX, "key_click.wav")) * 10 ** (db / 20),
           True: _load(os.path.join(SFX, "key_click_bold.wav")) * 10 ** (bold_db / 20)}
    dur = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", video]))
    trk = np.zeros((int(dur * SR) + SR, 2), np.float32)
    for t, bold in _events(json.load(open(cues)), fps):
        k = int(max(t + offset_frames / fps, 0) * SR); s = snd[bold]; trk[k:k + len(s)] += s[:len(trk) - k]
    raw = out + ".sfx.f32"; trk.tofile(raw)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", video, "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", raw,
                    "-filter_complex", "[0:a]aresample=48000[v];[v][1:a]amix=inputs=2:normalize=0:duration=first,"
                    "alimiter=limit=0.84:level=disabled[a]", "-map", "0:v", "-map", "[a]", "-c:v", "copy",
                    "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", out], check=True)
    os.remove(raw); print("wrote", out)


if __name__ == "__main__":
    a = sys.argv[1:]
    if not a or a[0] not in ("make", "mix"): sys.exit(__doc__)
    if a[0] == "make": make(a[1] if len(a) > 1 else SFX)
    else:
        kw = {}; rest = a[1:]; pos = []
        i = 0
        while i < len(rest):
            if rest[i].startswith("--"):
                kw[rest[i][2:].replace("-", "_")] = float(rest[i + 1]); i += 2
            else: pos.append(rest[i]); i += 1
        if "offset_frames" in kw: kw["offset_frames"] = int(kw["offset_frames"])
        mix(*pos, **kw)
