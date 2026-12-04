"""Sound design v4. Effects cut from the user's reference video, cleaned harder (stronger music mask, tonal parts removed,
30 dB gate): whooshes, impacts, hits, text writing, typing, click, outro. The reference riser and pop were music notes,
so the riser and pop come from the user's own library (lib_*). Fewer cues than v3; hits sit about 0.12 s after the word
starts, because the slower letters settle later."""
import subprocess, sys, json
W = sys.argv[1]; S = f'{W}/build/sfx4'; PEAK = json.load(open(f'{S}/peaks.json'))
G = dict(lib_riser=.35, ref3_whoosh_impact=.45, ref3_swish=.38, ref3_whoosh_low=.40, ref3_impact_boom=.50, ref3_impact_boom2=.45,
         ref3_hit=.40, ref3_hit2=.40, ref3_text_write=.30, ref3_text_write2=.30, ref3_typing=.28, lib_pop=.32, ref3_click_pop=.32, ref3_outro_hit=.40)
o = 0.12
def combo(arrive, impact, whoosh='ref3_whoosh_low', k=1.0):
    """asset arrives: riser builds into the settle, whoosh peaks mid-motion, impact on the settle (arrive + 0.43 s)"""
    hit = arrive + 0.43
    return [(hit, 'lib_riser', .28*k), (arrive + 0.18, whoosh, .42*k), (hit, impact, .45*k)]
CUES = [(t, f, None) for t, f in [
 (0.32,'ref3_text_write2'),(1.38+o,'lib_riser'),(1.38+o,'ref3_impact_boom'),
 (2.50,'ref3_text_write'),(3.26+o,'ref3_whoosh_impact'),
 (3.72,'ref3_swish'),(4.90+o,'ref3_hit'),
 (8.38,'ref3_swish'),(8.46,'ref3_text_write2'),(9.30+o,'ref3_impact_boom2'),
 (9.82+o,'ref3_hit'),
 (10.72,'ref3_whoosh_low'),
 (11.84,'ref3_swish'),(12.68,'ref3_text_write'),
 (15.34,'ref3_swish'),(16.48+o,'ref3_impact_boom'),
 (21.28,'ref3_text_write'),(22.06+o,'lib_riser'),(22.06+o,'ref3_impact_boom2'),
 (22.40,'ref3_swish'),(23.26+o,'ref3_hit2'),
 (26.04+o,'ref3_impact_boom'),
 (26.40,'ref3_swish'),(26.46,'ref3_text_write'),(26.95,'ref3_typing'),
 (28.70+o,'ref3_hit'),
 (30.04,'ref3_outro_hit')]]
# assets coming in: riser + whoosh + impact
CUES += combo(5.82, 'ref3_impact_boom2')                         # S05 Clients + Better videos cards
CUES += combo(7.20, 'ref3_hit2', 'ref3_swish')                    # S05 Opportunities card (+ word "opportunities")
CUES += combo(12.60, 'ref3_hit', 'ref3_swish', .8)                # S09 calendar pages fly in
CUES += combo(13.01, 'ref3_impact_boom2')                         # S09 calendar card + WEEKS (13.44)
CUES += combo(14.30, 'ref3_impact_boom', 'ref3_whoosh_impact')    # S10 gold cards from the corners
CUES += combo(17.10, 'ref3_impact_boom')                          # S12 globe + speaker
CUES += combo(18.90, 'ref3_hit2', 'ref3_swish', .8)               # S13 paper tags
CUES += combo(20.40, 'ref3_impact_boom', 'ref3_whoosh_impact')    # S14 headphones + mic
CUES += combo(21.26, 'ref3_hit')                                  # S15 level-up glass card
CUES += combo(24.06, 'ref3_impact_boom2')                         # S17 phone in the glass circle
CUES += combo(24.82, 'ref3_hit2')                                 # S18 glass circle + chips
CUES += combo(26.81, 'ref3_impact_boom2', 'ref3_swish')           # S19 comment card + EFFECTS (27.24)
CUES += combo(27.88, 'ref3_hit')                                  # S20 message card
args = ['ffmpeg','-loglevel','error','-y','-i',f'{W}/in/raw.mp4']; fl = ['[0:a]volume=0.88,aresample=48000,aformat=channel_layouts=stereo[v]']; labs = ['[v]']
for i,(t,f,g) in enumerate(CUES):
    args += ['-i', f'{S}/{f}.wav']; ms = int(max(0, t - PEAK[f])*1000)
    fl.append(f'[{i+1}:a]aresample=48000,volume={g if g is not None else G[f]},adelay={ms}|{ms},aformat=channel_layouts=stereo[s{i}]'); labs.append(f'[s{i}]')
fl.append(''.join(labs)+f'amix=inputs={len(labs)}:normalize=0:duration=first,alimiter=limit=0.85:attack=2:release=40:level=false[out]')
args += ['-filter_complex', ';'.join(fl), '-map', '[out]', '-ar', '48000', f'{W}/build/mix5.wav']
subprocess.run(args, check=True); print(len(CUES),'cues')
