"""Word-by-word captions over the raw cut, in the user's reference style, plus per-word sound.

Look (from the reference "there's a / weird dynamic."):
  setup line : Inter Display Light, small, off-white, left-aligned
  hero line  : Inter Display ExtraBold, big, each word filled with a white -> ice-blue gradient (#F2F5FB -> #AFC6E8)
  placement  : lower third only (block kept between y=1290 and y=1640 of 1920), left margin 96 px
Motion (the ADHD edit's slide-up): each word starts 6 f before it is spoken and slides up into place
  setup 46 px over 14 f with a back-out pop 88 -> 100 %; hero 70 px over 18 f, pop 62 -> 108 -> 100 % + blur 9 -> 0.
  A caption is replaced (never stacked) when the next one starts; 3 f fade out.
Sound (the ADHD edit's recipe): setup words -> soft "bloop" blip (1 kHz -> 180 Hz, -21 dB);
  first hero word of a caption -> pop_ui (-10 dB, peak on the word); later hero words -> deeper blip (-18 dB).
Usage: python3 captions.py raw_cut.mp4 raw_transcript.json captions_plan.json out.mp4"""
import json, math, subprocess, sys, numpy as np, soundfile as sf
from PIL import Image, ImageDraw, ImageFont, ImageFilter
HERE_ = __file__.rsplit("/", 1)[0] if "/" in __file__ else "."
src, tr_p, plan_p, out = sys.argv[1:5] if __name__ == "__main__" else (HERE_ + "/raw_cut.mp4", HERE_ + "/raw_transcript.json", HERE_ + "/captions_plan.json", None)
W, H, FPS = 1080, 1920, 30; F = 1 / FPS
HERE = __file__.rsplit("/", 1)[0] if "/" in __file__ else "."
F_SET = HERE + "/assets/fonts/InterDisplay-Light.otf"; F_HERO = HERE + "/assets/fonts/InterDisplay-ExtraBold.otf"
SET_SIZE, HERO_SIZE, MARGIN, MAXW = 50, 118, 96, 1080 - 2 * 96
HERO_BASE_Y = 1560            # hero line baseline
G0, G1 = (242, 245, 251), (175, 198, 232)
SET_COL = (236, 236, 240)

clamp = lambda x: max(0.0, min(1.0, x))
def back_out(x, k=1.9): x = clamp(x) - 1; return 1 + (k + 1) * x ** 3 + k * x ** 2
def e_out(x): return 1 - (1 - clamp(x)) ** 3

# ---- words and captions
words = [w for s in json.load(open(tr_p))["segments"] for w in s["words"]]
norm = lambda s: "".join(c for c in s.lower() if c.isalnum() or c == "$")
plan = json.load(open(plan_p))["captions"]; caps = []; wi = 0
for c in plan:
    items = []
    for kind in ("setup", "hero"):
        for tok in c[kind].split():
            if wi >= len(words) or norm(words[wi]["word"]) != norm(tok):
                raise SystemExit(f"plan word '{tok}' != transcript '{words[wi]['word'] if wi < len(words) else 'END'}' (#{wi})")
            items.append((kind, tok, words[wi]["start"], words[wi]["end"])); wi += 1
    caps.append(items)
assert wi == len(words), f"plan covers {wi} of {len(words)} words"

# ---- word sprites
def sprite(text, kind, size):
    font = ImageFont.truetype(F_HERO if kind == "hero" else F_SET, size)
    l, t, r, b = font.getbbox(text); pad = 24
    w, h = r - l + 2 * pad, b - t + 2 * pad
    mask = Image.new("L", (w, h), 0); ImageDraw.Draw(mask).text((pad - l, pad - t), text, font=font, fill=255)
    if kind == "hero":
        g = np.linspace(0, 1, w)[None, :, None]
        fill = (np.array(G0) * (1 - g) + np.array(G1) * g).repeat(h, 0).astype(np.uint8)
        col = Image.fromarray(fill, "RGB")
    else:
        col = Image.new("RGB", (w, h), SET_COL)
    txt = col.convert("RGBA"); txt.putalpha(mask)
    sh = Image.new("RGBA", (w, h), (0, 0, 0, 0)); sh.putalpha(mask.point(lambda v: int(v * 0.55)))
    sh = sh.filter(ImageFilter.GaussianBlur(9 if kind == "hero" else 6))
    out_ = Image.new("RGBA", (w, h), (0, 0, 0, 0)); out_.alpha_composite(sh, (0, 4)); out_.alpha_composite(txt)
    return out_, pad - l, pad - t, font.getlength(text), font

layout = []   # per caption: list of dict(sprite, x, y, t_on, kind, first_hero)
for items in caps:
    hero_toks = [t for k, t, *_ in items if k == "hero"]
    size = HERO_SIZE
    while True:
        f = ImageFont.truetype(F_HERO, size)
        if f.getlength(" ".join(hero_toks)) <= MAXW or size <= 64: break
        size -= 4
    asc_h = ImageFont.truetype(F_HERO, size).getmetrics()[0]
    hero_top = HERO_BASE_Y - asc_h
    set_font = ImageFont.truetype(F_SET, SET_SIZE); set_asc = set_font.getmetrics()[0]
    set_base = hero_top + int(size * 0.20) - 6          # setup line sits tight above the hero cap height
    row = []; x = {"setup": MARGIN, "hero": MARGIN}; first = True
    for kind, tok, t0, t1 in items:
        sz = size if kind == "hero" else SET_SIZE
        spr, ox, oy, adv, font = sprite(tok, kind, sz)
        base = HERO_BASE_Y if kind == "hero" else set_base
        asc = font.getmetrics()[0]
        row.append(dict(img=spr, x=x[kind] - ox, y=base - asc - oy, t=t0, kind=kind,
                        first=(kind == "hero" and first)))
        if kind == "hero": first = False
        x[kind] += adv + font.getlength(" ") * (0.85 if kind == "hero" else 0.95)
    layout.append(row)
top = min(w["y"] for r in layout for w in r); bot = max(w["y"] + w["img"].height for r in layout for w in r)
print(f"caption block spans y {top}..{bot} (lower third starts at {H*2//3})")

# caption visibility windows
win = []
for i, r in enumerate(layout):
    st = r[0]["t"] - 6 * F
    nxt = layout[i + 1][0]["t"] - 6 * F if i + 1 < len(layout) else 1e9
    last_end = caps[i][-1][3]
    end = min(nxt, max(last_end + 0.6, min(nxt, last_end + 0.6)))
    if i + 1 == len(layout): end = 1e9
    win.append((st, end))

# bottom scrim so white type reads over the light blazer
scrim = np.zeros((H, W, 1), np.float32)
ys = np.arange(H)[:, None, None]; scrim[:] = (np.clip((ys - 1180) / (1920 - 1180), 0, 1) ** 1.4) * 0.55

def overlay(t, only=None):
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    for (st, end), row in zip(win, layout):
        if not (st <= t < end + 3 * F): continue
        fade = 1 - clamp((t - end) / (3 * F)) if t >= end else 1.0
        for w in row:
            ws = w["t"] - 6 * F
            if t < ws or (only and w["kind"] != only): continue
            hero = w["kind"] == "hero"; frames = 18 if hero else 14
            p = e_out((t - ws) / (frames * F)); q = clamp((t - ws) / ((10 if hero else 8) * F)); bo = back_out(q)
            sc = (0.62 + 0.38 * bo) if hero else (0.88 + 0.12 * bo)
            a = min(1.0, p * (1.8 if hero else 1.3)) * fade
            rise = (70 if hero else 46) * (1 - p)
            img = w["img"]
            if abs(sc - 1) > 0.002:
                img = img.resize((max(1, int(img.width * sc)), max(1, int(img.height * sc))), Image.LANCZOS)
            if hero and q < 1:
                img = img.filter(ImageFilter.GaussianBlur(9 * (1 - e_out(q))))
            if a < 1: img = img.copy(); img.putalpha(img.getchannel("A").point(lambda v, a=a: int(v * a)))
            cx = w["x"] + w["img"].width / 2; cy = w["y"] + w["img"].height / 2 + rise
            im.alpha_composite(img, (int(round(cx - img.width / 2)), int(round(cy - img.height / 2))))
    return im

def main():
    # ---- video pass
    TMP = "/tmp/claude-0/s/498009736974/scratchpad/"
    n = int(round(float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", src])) * FPS))
    dec = subprocess.Popen(["ffmpeg", "-v", "error", "-i", src, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                            "-c:v", "libx264", "-crf", "15", "-preset", "slow", "-pix_fmt", "yuv420p", TMP + "cap_video.mp4"], stdin=subprocess.PIPE)
    fi = 0
    while True:
        buf = dec.stdout.read(W * H * 3)
        if len(buf) < W * H * 3: break
        fr = np.frombuffer(buf, np.uint8).reshape(H, W, 3).astype(np.float32)
        fr = fr * (1 - scrim)
        ov = np.asarray(overlay(fi / FPS), np.float32); a = ov[..., 3:4] / 255
        fr = fr * (1 - a) + ov[..., :3] * a
        enc.stdin.write(fr.clip(0, 255).astype(np.uint8).tobytes()); fi += 1
    enc.stdin.close(); enc.wait(); dec.wait()

    # ---- sound pass
    SR = 48000
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", src, "-f", "f32le", "-ac", "2", "-ar", str(SR), "-"], capture_output=True, check=True).stdout
    mix = np.frombuffer(raw, np.float32).reshape(-1, 2).copy()
    def blip(f0=1000, f1=180, d=0.09, seed=0):
        n_ = int(SR * d); t = np.arange(n_) / SR; sw = 0.06
        f = f1 + (f0 - f1) * np.exp(-t / (sw / 3.2)); ph = 2 * np.pi * np.cumsum(f) / SR
        env = np.minimum(1, t / 0.0015) * np.exp(-t / 0.026)
        body = (np.sin(ph) + 0.22 * np.sin(2 * ph)) * env
        nz = np.random.default_rng(seed).normal(0, 1, n_); nz = nz - np.convolve(nz, np.ones(6) / 6, "same"); nz = np.convolve(nz, np.ones(2) / 2, "same")
        x = body + nz * np.exp(-t / 0.0018) * 0.35; x[-int(.01 * SR):] *= np.linspace(1, 0, int(.01 * SR)); x /= np.abs(x).max()
        return np.stack([x, x], 1).astype(np.float32)
    pop, psr = sf.read(HERE + "/assets/sfx/pop_ui.wav", dtype="float32")
    pop = pop if pop.ndim == 2 else np.stack([pop, pop], 1); pop /= np.abs(pop).max()
    S = {f"blip{k}": blip(1000 * (0.97 + 0.015 * k), 180 * (0.97 + 0.015 * k), seed=k) for k in range(5)}
    S["blip_h"] = blip(900, 150, 0.11, seed=9); S["pop_ui"] = pop
    cues = []; k = 0
    for row in layout:
        for w in row:
            hit = w["t"] - 2 * F                                  # the pop peaks ~4 f after the word starts moving
            if w["kind"] == "setup": cues.append((f"blip{k % 5}", hit, -21.0)); k += 1
            elif w["first"]: cues.append(("pop_ui", hit - 0.283, -10.0))
            else: cues.append(("blip_h", hit, -18.0))
    cues.sort(key=lambda c: c[1]); kept = []; last = -9
    for c in cues:   # thin out word sounds that would machine-gun (< 90 ms apart)
        ref = c[1] + (0.283 if c[0] == "pop_ui" else 0)
        if ref - last >= 0.09: kept.append(c); last = ref
    for name, t, db in kept:
        s = S[name]; i0 = int(max(0, t) * SR); seg = s[: max(0, min(len(s), len(mix) - i0))]
        mix[i0:i0 + len(seg)] += seg * 10 ** (db / 20)
    pk = np.abs(mix).max(); lim = 10 ** (-1.5 / 20)
    if pk > lim: mix = np.tanh(mix / lim * 0.9) * lim / np.tanh(0.9) if pk > 1.2 * lim else mix * lim / pk
    sf.write(TMP + "cap_mix.wav", mix, SR)
    json.dump([{"sound": n_, "t": round(t, 3), "gain_db": d} for n_, t, d in kept], open(HERE + "/caption_sfx_cues.json", "w"), indent=0)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", TMP + "cap_video.mp4", "-i", TMP + "cap_mix.wav", "-map", "0:v", "-map", "1:a",
                    "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", out], check=True)
    print("frames", fi, "| word sounds", len(kept), "of", len(cues))

if __name__ == "__main__":
    main()
