"""Sound design v9: riser, impact and whoosh from the user's two tutorial clips (VID_20261205_094730_2/_3), used the way
the speaker says:
  1. riser - right before the cut, building tension; it ends exactly on the cut
  2. impact - the big boom right on the cut, the payoff of the riser
  3. whoosh - whenever anything moves on screen
Text writing and typing stay from the earlier reference. Old hits/booms off the cuts are gone (impacts only on cuts)."""
import subprocess, sys, json
W = sys.argv[1]; S = f'{W}/build/sfx5'; PEAK = json.load(open(f'{S}/peaks.json'))
VOICE = float(sys.argv[2]) if len(sys.argv) > 2 else 0.88; OUT = sys.argv[3] if len(sys.argv) > 3 else f'{W}/build/mix9.wav'
LIMIT = ',alimiter=limit=0.85:attack=2:release=40:level=false' if VOICE > 0 else ''
G = dict(ref5_riser=.30, ref5_impact=.42, ref5_whoosh=.30, ref3_text_write=.30, ref3_text_write2=.30, ref3_typing=.28,
         g_scan=.34, g_impact=.42)
CUES = []
# intro effect sounds, cut from the green reference's first second: a bright digital scan sweeps through the
# bracket lock-on and comets, then a bassy slam lands on the glow burst / ONE THING (word "one" at 1.38 s)
CUES += [(0.08, 'g_scan', None), (1.38, 'g_impact', None)]
# riser -> impact on the big cuts (riser's end and the impact's hit both land on the cut frame)
# riser -> impact kept only on the 4 biggest cuts (fewer, so they stay special)
for cut in [5.80, 11.84, 20.40, 27.88]:
    CUES += [(cut, 'ref5_riser', None), (cut, 'ref5_impact', None)]
# whoosh only on the clearest asset entrances (6, down from 16)
for t, g in [(6.00, .30),   # S05 cards slide in
             (12.78, .26),  # S09 calendar pages fly in
             (14.55, .30),  # S10 gold cards from the corners
             (17.35, .30),  # S12 "it's a whole new world" board emerges
             (20.65, .30),  # S14 headphones + mic emerge
             (24.24, .26),  # S17 phone in the glass circle
             (26.99, .28)]: # S19 comment card
    CUES.append((t, 'ref5_whoosh', g))
CUES += [(t, f, None) for t, f in [(0.32,'ref3_text_write2'),(2.50,'ref3_text_write'),(8.46,'ref3_text_write2'),
         (12.68,'ref3_text_write'),(21.28,'ref3_text_write'),(26.46,'ref3_text_write'),(26.95,'ref3_typing')]]
args = ['ffmpeg','-loglevel','error','-y','-i',f'{W}/in/raw.mp4']; fl = [f'[0:a]volume={VOICE},aresample=48000,aformat=channel_layouts=stereo[v]']; labs = ['[v]']
for i,(t,f,g) in enumerate(CUES):
    args += ['-i', f'{S}/{f}.wav']; ms = int(max(0, t - PEAK[f])*1000)
    fl.append(f'[{i+1}:a]aresample=48000,volume={g if g is not None else G[f]},adelay={ms}|{ms},aformat=channel_layouts=stereo[s{i}]'); labs.append(f'[s{i}]')
fl.append(''.join(labs)+f'amix=inputs={len(labs)}:normalize=0:duration=first{LIMIT}[out]')
args += ['-filter_complex', ';'.join(fl), '-map', '[out]', '-ar', '48000', OUT]
subprocess.run(args, check=True); print(len(CUES),'cues')
