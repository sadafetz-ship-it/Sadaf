#!/usr/bin/env python3
"""Build the multicam vertical clip: shot list -> ffmpeg filtergraph + premium .ass captions."""
import json, re, subprocess, sys

SRC = 'src.mp4'
FPS = 30
ACCENT = '#58C4FF'  # cool electric blue: matches the studio's blue light panels

# Audio segments (source seconds) -> concatenated clip timeline
SEGS = [(84.08, 96.2), (98.5, 103.05), (103.72, 105.84), (107.54, 120.1)]
OFFS = []
o = 0
for a, b in SEGS:
    OFFS.append(o); o += b - a
TOTAL = o

# Crops in the rotated (1920x864) frame. w:h:x:y, all 9:16
CROPS = {
    'GM': (486, 864, 717, 0),    # guest medium close-up
    'GT': (380, 676, 770, 36),   # guest tight punch-in
    'HM': (486, 864, 637, 0),    # host medium close-up
    'HT': (380, 676, 710, 16),   # host tight punch-in
}
# (clip t0, t1, angle, source start, extra)
SHOTS = [
    (0.00, 2.58, 'HM', 84.08, {}),
    (2.58, 4.66, 'HT', 86.66, {}),
    (4.66, 6.32, 'GM', 150.60, {'note': 'guest listening reaction'}),
    (6.32, 7.69, 'HM', 90.40, {}),
    (7.69, 9.16, 'GM', 91.77, {}),
    (9.16, 12.12, 'GT', 93.24, {'punch': 11.10}),
    (12.12, 14.40, 'GM', 98.50, {}),
    (14.40, 15.66, 'HM', 95.95, {'note': 'host listening reaction'}),
    (15.66, 16.67, 'GT', 102.04, {}),
    (16.67, 18.79, 'GM', 103.72, {}),
    (18.79, 21.61, 'GT', 107.54, {}),
    (21.61, 23.75, 'WIDE', 73.00, {'note': 'wide two-shot'}),
    (23.75, 25.51, 'GM', 112.50, {}),
    (25.51, 26.69, 'HM', 24.80, {'note': 'host listening reaction'}),
    (26.69, 28.51, 'GT', 115.44, {}),
    (28.51, TOTAL, 'GM', 117.26, {'push': True}),
]


def zexpr(dur, punch=None, push=False):
    """zoompan z(t): settle-out 1.06 -> 1.00 over 0.5 s (cubic ease-out); optional punch / slow push."""
    t = 'on/30'
    settle = f"0.06*pow(max(0,1-{t}/0.5),3)"
    z = f"1+{settle}"
    if punch is not None:
        z += f"+0.045*gte({t},{punch:.3f})"
    if push:
        z += f"+0.07*min(1,max(0,({t}-0.5)/{max(dur-0.5,0.1):.3f}))"
    return z


RAW_WIDE = (486, 864, 1000, 0)  # vertical crop of the wide camera on the guest side


def build_video_graph_raw():
    parts, labels = [], []
    for i, (t0, t1, ang, s, ex) in enumerate(SHOTS):
        f0, f1 = round(t0 * FPS), round(t1 * FPS)
        w, h, x, y = RAW_WIDE if ang == 'WIDE' else CROPS[ang]
        parts.append(f"[0:v]trim=start={s:.3f},setpts=PTS-STARTPTS,trim=end_frame={f1 - f0},transpose=2,"
                     f"crop={w}:{h}:{x}:{y},scale=1080:1920:flags=lanczos,setsar=1,format=yuv420p[v{i}]")
        labels.append(f"[v{i}]")
    parts.append(''.join(labels) + f"concat=n={len(SHOTS)}:v=1:a=0[vout]")
    return parts


def build_video_graph():
    parts, labels = [], []
    for i, (t0, t1, ang, s, ex) in enumerate(SHOTS):
        # frame-accurate durations
        f0, f1 = round(t0 * FPS), round(t1 * FPS)
        dur = (f1 - f0) / FPS
        z = zexpr(dur, (ex['punch'] - t0) if 'punch' in ex else None, ex.get('push', False))
        head = f"[0:v]trim=start={s:.3f}:duration={dur:.4f},setpts=PTS-STARTPTS,transpose=2"
        if ang == 'WIDE':
            g = (f"{head},split[wb{i}][wf{i}];"
                 f"[wb{i}]crop=486:864:1000:0,scale=1080:1920,gblur=sigma=60,eq=brightness=-0.42:saturation=0.6:contrast=0.8[wbb{i}];"
                 f"[wf{i}]crop=1180:664:380:150,scale=1080:-2[wff{i}];[wbb{i}][wff{i}]overlay=0:(H-h)/2-60,scale=2160:3840,")
        else:
            w, h, x, y = CROPS[ang]
            g = f"{head},crop={w}:{h}:{x}:{y},scale=2160:3840:flags=lanczos,"
        g += (f"zoompan=z='{z}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s=1080x1920:fps=30,"
              f"gblur=sigma=7:enable='lt(t,0.07)',gblur=sigma=3:enable='between(t,0.07,0.14)',"
              f"trim=end_frame={f1 - f0},setpts=PTS-STARTPTS,format=yuv420p,setsar=1[v{i}]")
        parts.append(g); labels.append(f"[v{i}]")
    parts.append(''.join(labels) + f"concat=n={len(SHOTS)}:v=1:a=0[vcat]")
    parts.append("[vcat]ass=captions.ass[vout]")
    return parts


# Voice clean-up: kill 13-15 kHz whine + hiss, add body (170/330 Hz), tame harsh 1.5-3 kHz, gate room bleed, level to -14 LUFS
VOICE_CHAIN_OLD = "highpass=f=75:p=2,lowpass=f=11000:p=2,afftdn=nr=24:nf=-50:tn=1,equalizer=f=170:t=q:w=0.9:g=5,equalizer=f=330:t=q:w=1:g=7,equalizer=f=1500:t=q:w=1.1:g=-5,equalizer=f=3000:t=q:w=1.1:g=-7,equalizer=f=6000:t=q:w=1.4:g=-3,deesser=i=0.4,agate=threshold=0.015:ratio=3:range=0.06:attack=4:release=200:knee=4,acompressor=threshold=-22dB:ratio=2.5:attack=10:release=140:makeup=3,loudnorm=I=-14:TP=-1.5:LRA=7"


# v4: audio pre-dereverberated with anvuew BS-RoFormer dereverb model + late-reverb suppression (T60 0.6 s, floor -12 dB) into p_dry.wav = source 80-125 s; then tone/level only
DRY, DRY_OFF = 'p_dry.wav', 80.0
VOICE_CHAIN = ("highpass=f=75:p=2,lowpass=f=12000:p=2,"
               "equalizer=f=170:t=q:w=0.9:g=4,equalizer=f=330:t=q:w=1:g=5,"
               "equalizer=f=1500:t=q:w=1.1:g=-4,equalizer=f=3000:t=q:w=1.1:g=-5,equalizer=f=6000:t=q:w=1.4:g=-2,"
               "deesser=i=0.4,agate=threshold=0.02:ratio=2.5:range=0.18:attack=3:release=120:knee=3,acompressor=threshold=-22dB:ratio=2.5:attack=10:release=140:makeup=3,"
               "loudnorm=I=-14:TP=-1.5:LRA=7")


def build_audio_graph():
    parts, labels = [], []
    for i, (a, b) in enumerate(SEGS):
        d = b - a
        parts.append(f"[1:a]atrim=start={a - DRY_OFF:.3f}:end={b - DRY_OFF:.3f},asetpts=PTS-STARTPTS,"
                     f"afade=t=in:d=0.012,afade=t=out:st={d - 0.015:.3f}:d=0.015[a{i}]")
        labels.append(f"[a{i}]")
    parts.append(''.join(labels) + f"concat=n={len(SEGS)}:v=0:a=1,"
                 "afade=t=out:st=%.3f:d=0.25,%s,aresample=48000[aout]" % (TOTAL - 0.25, VOICE_CHAIN))
    return parts


# ---------------------------------------------------------------- captions
def load_words():
    ws = []
    for k, line in enumerate(open('final_words.txt')):
        for m in re.finditer(r"(\S+?)\(([\d.]+)-([\d.]+)\)", line.split(']', 1)[1]):
            ws.append([m.group(1), OFFS[k] + float(m.group(2)), OFFS[k] + float(m.group(3))])
    return ws


# Phrase plan: (number of words, hero text or None). Hero replaces the matching trailing words.
PLAN = [  # (words, hero text, how many trailing words the hero replaces)
    (4, None, 0),                 # What do you think
    (6, None, 0),                 # if you had your eye on
    (2, 'SOCIAL SHOPPING', 2),    # social shopping
    (6, 'NOW', 1),                # today? What that looks like now
    (5, 'SOCIAL', 1),             # in the age of social
    (2, 'WHATNOT', 1),            # with whatnot
    (3, 'TIKTOK SHOP', 2),        # and TikTok shop?
    (4, None, 0),                 # Have you seen this?
    (3, None, 0),                 # Oh my god,
    (3, None, 0),                 # if I had
    (2, 'TIKTOK SHOP NOW', 2),    # TikTok (Shop) now
    (5, None, 0),                 # it would just be on
    (2, 'ANOTHER LEVEL', 2),      # another level.
    (4, None, 0),                 # Somebody the other day
    (2, None, 0),                 # was like,
    (5, 'START', 1),              # why don't we just start
    (4, None, 0),                 # doing this TikTok thing,
    (3, None, 0),                 # and I'm like,
    (5, None, 0),                 # I don't know, I mean...
    (4, 'PRESENTER', 1),          # I've been a presenter
    (3, '20 YEARS', 2),           # for 20 years
    (2, None, 0),                 # on TV.
    (5, 'REPEATING', 1),          # You have to keep repeating
    (4, None, 0),                 # the features and benefits
    (4, None, 0),                 # over and over again
    (4, None, 0),                 # in a different capacity
    (4, None, 0),                 # in a different way.
    (4, None, 0),                 # And you have to
    (3, 'PICK & CHOOSE', 3),      # pick and choose
    (6, None, 0),                 # what those features and benefits are
    (4, None, 0),                 # and then continue to
    (5, 'ANGLES', 1),             # hit it from different angles.
    (5, None, 0),                 # And that's what I carry
    (4, 'REAL ESTATE', 2),        # now into real estate.
]
FIX = {'shop?': 'Shop?', 'mean...': 'mean…'}


def ts(t):
    t = max(0, t); cs = int(round(t * 100))
    return f"{cs // 360000}:{cs // 6000 % 60:02d}:{cs // 100 % 60:02d}.{cs % 100:02d}"


def ass_col(h):
    h = h.lstrip('#'); return f"&H00{h[4:6]}{h[2:4]}{h[0:2]}".upper()


def build_ass():
    ws = load_words()
    assert sum(p[0] for p in PLAN) == len(ws), (sum(p[0] for p in PLAN), len(ws))
    W, H = 1080, 1920
    ev = []
    head = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {W}
PlayResY: {H}
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Setup,Inter SemiBold,60,&H00FFFFFF,&H00FFFFFF,&H90000000,&H78000000,0,0,0,0,100,100,0,0,1,2.5,3,5,60,60,0,1
Style: Hero,Inter Display Black,128,{ass_col(ACCENT)},&H00FFFFFF,&H00000000,&H64000000,0,1,0,0,100,100,-1,0,1,0,5,5,40,40,0,1
Style: TitleS,Inter Medium,38,&H00FFFFFF,&H00FFFFFF,&H00000000,&H78000000,0,0,0,0,100,100,1,0,1,0,2,5,60,60,0,1
Style: TitleH,Inter Display Black,72,&H00FFFFFF,&H00FFFFFF,&H00000000,&H78000000,0,1,0,0,100,100,-1,0,1,0,3,5,60,60,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    # Hook title (top 25 %), on from frame 0, stays for the whole clip
    ev.append(f"Dialogue: 3,{ts(0)},{ts(TOTAL)},TitleS,,0,0,0,,{{\\pos(540,105)\\fad(0,250)}}20 years selling on live TV")
    ev.append(f"Dialogue: 3,{ts(0)},{ts(TOTAL)},TitleH,,0,0,0,,{{\\pos(540,175)\\fad(0,250)}}on {{\\c{ass_col(ACCENT)}}}TikTok Shop")

    Y_SETUP, Y_HERO, Y_SETUP_ALONE = 1215, 1325, 1265
    i = 0
    for pi, (n, hero, hn) in enumerate(PLAN):
        words = ws[i:i + n]; i += n
        t0 = words[0][1]
        nxt = ws[i][1] if i < len(ws) else TOTAL
        t_end = min(nxt, words[-1][2] + 0.6) if nxt - words[-1][2] > 0.6 else nxt
        if i >= len(ws): t_end = TOTAL
        setup = words[:n - hn]
        # setup line: each word steps on at its onset (alpha 70%->0, grey->white over 3 f)
        if setup:
            txt = ''
            for w, s, e in setup:
                rel = int((s - t0) * 1000)
                word = FIX.get(w, w)
                txt += (f"{{\\alpha&HB0&\\c&HA0A0A0&\\t({rel},{rel + 100},\\alpha&H00&\\c&HFFFFFF&)}}{word} ")
            y = Y_SETUP if hero else Y_SETUP_ALONE
            ev.append(f"Dialogue: 1,{ts(t0)},{ts(t_end)},Setup,,0,0,0,,{{\\pos(540,{y})\\fad(0,90)}}{txt.strip()}")
        if hero:
            hs = words[n - hn][1] - 4 / FPS  # hero leads its spoken onset by 4 f
            hs = max(hs, t0)
            ev.append(f"Dialogue: 2,{ts(hs)},{ts(t_end)},Hero,,0,0,0,,"
                      f"{{\\pos(540,{Y_HERO})\\blur14\\fscx106\\fscy106\\alpha&H60&"
                      f"\\t(0,200,0.6,\\blur0\\fscx100\\fscy100\\alpha&H00&)\\fad(0,90)}}{hero}")
    open('captions.ass', 'w').write(head + '\n'.join(ev) + '\n')
    return ws


if __name__ == '__main__':
    ws = build_ass()
    # clip-time word-by-word transcript for the deliverable
    json.dump([{'word': w, 'start': round(s, 3), 'end': round(e, 3)} for w, s, e in ws],
              open('clip_words.json', 'w'), indent=0)
    raw = '--raw' in sys.argv
    graph = ';'.join((build_video_graph_raw() if raw else build_video_graph()) + build_audio_graph())
    open('graph.txt', 'w').write(graph)
    out = [a for a in sys.argv[1:] if not a.startswith('--')][0] if len(sys.argv) > 1 else 'clip.mp4'
    cmd = ['ffmpeg', '-v', 'error', '-y', '-i', SRC, '-i', DRY, '-filter_complex_script', 'graph.txt',
           '-map', '[vout]', '-map', '[aout]', '-r', '30', '-c:v', 'libx264', '-preset', 'medium', '-crf', '17',
           '-profile:v', 'high', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', out]
    print('total', round(TOTAL, 3), 'shots', len(SHOTS))
    subprocess.run(cmd, check=True)
