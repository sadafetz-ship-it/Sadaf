"""Sound design v3: every effect is cut from the user's reference video (VID_20261201_060224_117):
voice removed with Demucs, music bed removed with REPET-SIM, each event trimmed + peak-aligned (build/sfx3/peaks.json)."""
import subprocess, sys, json
W = sys.argv[1]; S = f'{W}/build/sfx3'; PEAK = json.load(open(f'{S}/peaks.json'))
G = dict(riser=.40, riser_short=.40, whoosh_impact=.50, swish=.40, whoosh_low=.45, impact_boom=.55, impact_boom2=.50, hit=.45, hit2=.45,
         text_write=.30, text_write2=.30, typing=.30, pop=.35, click_pop=.35, outro_hit=.45)
CUES = [  # (hit time s, effect)
 (0.02,'whoosh_low'),(0.06,'text_write'),
 (0.32,'text_write2'),(1.38,'riser'),(1.40,'impact_boom'),(1.72,'click_pop'),
 (2.50,'text_write'),(3.27,'whoosh_impact'),
 (3.72,'swish'),(4.62,'text_write2'),(4.92,'hit'),
 (5.80,'whoosh_low'),(5.86,'pop'),(6.06,'pop'),(6.00,'text_write'),(7.46,'hit2'),
 (8.38,'swish'),(8.46,'text_write2'),(9.31,'impact_boom2'),
 (9.60,'text_write'),(9.84,'hit'),(10.10,'click_pop'),
 (10.72,'whoosh_low'),(10.76,'text_write2'),(10.80,'pop'),
 (11.84,'swish'),(12.68,'text_write'),(13.32,'riser_short'),(13.34,'impact_boom2'),
 (14.30,'whoosh_impact'),(14.36,'text_write2'),(14.88,'hit'),
 (15.34,'swish'),(15.38,'text_write'),(16.46,'riser'),(16.50,'impact_boom'),
 (17.10,'whoosh_low'),(17.26,'text_write2'),(18.28,'hit2'),
 (18.86,'swish'),(19.00,'pop'),(19.15,'pop'),(19.30,'pop'),(19.04,'text_write'),
 (20.40,'whoosh_impact'),(20.50,'text_write2'),(20.72,'hit'),
 (21.28,'text_write'),(22.06,'riser_short'),(22.08,'impact_boom2'),(22.26,'click_pop'),
 (22.40,'swish'),(22.46,'text_write2'),(23.28,'hit2'),
 (24.06,'whoosh_low'),(24.30,'pop'),
 (24.86,'pop'),(24.98,'pop'),(25.10,'pop'),(25.22,'pop'),(26.04,'riser_short'),(26.06,'impact_boom'),(26.26,'click_pop'),
 (26.40,'swish'),(26.46,'text_write'),(26.90,'typing'),(27.12,'impact_boom2'),(27.30,'typing'),
 (27.88,'whoosh_low'),(28.00,'pop'),(28.02,'text_write2'),(28.32,'click_pop'),(28.72,'hit'),
 (30.04,'outro_hit')]
args = ['ffmpeg','-loglevel','error','-y','-i',f'{W}/in/raw.mp4']; fl = ['[0:a]volume=0.88,aresample=48000,aformat=channel_layouts=stereo[v]']; labs = ['[v]']
for i,(t,f) in enumerate(CUES):
    args += ['-i', f'{S}/ref3_{f}.wav']; ms = int(max(0, t - PEAK['ref3_'+f])*1000)
    fl.append(f'[{i+1}:a]volume={G[f]},adelay={ms}|{ms},aformat=channel_layouts=stereo[s{i}]'); labs.append(f'[s{i}]')
fl.append(''.join(labs)+f'amix=inputs={len(labs)}:normalize=0:duration=first,alimiter=limit=0.85:attack=2:release=40:level=false[out]')
args += ['-filter_complex', ';'.join(fl), '-map', '[out]', '-ar', '48000', f'{W}/build/mix3.wav']
subprocess.run(args, check=True); print(len(CUES),'cues')
