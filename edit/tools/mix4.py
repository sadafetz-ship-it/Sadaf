"""Sound design v4. Effects cut from the user's reference video, cleaned harder (stronger music mask, tonal parts removed,
30 dB gate): whooshes, impacts, hits, text writing, typing, click, outro. The reference riser and pop were music notes,
so the riser and pop come from the user's own library (lib_*). Fewer cues than v3; hits sit about 0.12 s after the word
starts, because the slower letters settle later."""
import subprocess, sys, json
W = sys.argv[1]; S = f'{W}/build/sfx4'; PEAK = json.load(open(f'{S}/peaks.json'))
G = dict(lib_riser=.35, ref3_whoosh_impact=.45, ref3_swish=.38, ref3_whoosh_low=.40, ref3_impact_boom=.50, ref3_impact_boom2=.45,
         ref3_hit=.40, ref3_hit2=.40, ref3_text_write=.30, ref3_text_write2=.30, ref3_typing=.28, lib_pop=.32, ref3_click_pop=.32, ref3_outro_hit=.40)
o = 0.12
CUES = [
 (0.32,'ref3_text_write2'),(1.38+o,'lib_riser'),(1.38+o,'ref3_impact_boom'),
 (2.50,'ref3_text_write'),(3.26+o,'ref3_whoosh_impact'),
 (3.72,'ref3_swish'),(4.90+o,'ref3_hit'),
 (5.80,'ref3_whoosh_low'),(5.90,'lib_pop'),(6.10,'lib_pop'),(7.44+o,'ref3_hit2'),
 (8.38,'ref3_swish'),(8.46,'ref3_text_write2'),(9.30+o,'ref3_impact_boom2'),
 (9.82+o,'ref3_hit'),
 (10.72,'ref3_whoosh_low'),
 (11.84,'ref3_swish'),(12.68,'ref3_text_write'),(13.32+o,'lib_riser'),(13.32+o,'ref3_impact_boom2'),
 (14.30,'ref3_whoosh_impact'),(14.86+o,'ref3_hit'),
 (15.34,'ref3_swish'),(16.48+o,'ref3_impact_boom'),
 (17.10,'ref3_whoosh_low'),(18.26+o,'ref3_hit2'),
 (18.86,'ref3_swish'),(19.05,'lib_pop'),(19.35,'lib_pop'),
 (20.40,'ref3_whoosh_impact'),
 (21.28,'ref3_text_write'),(22.06+o,'lib_riser'),(22.06+o,'ref3_impact_boom2'),
 (22.40,'ref3_swish'),(23.26+o,'ref3_hit2'),
 (24.06,'ref3_whoosh_low'),(24.35,'lib_pop'),
 (24.90,'lib_pop'),(25.15,'lib_pop'),(26.04+o,'ref3_impact_boom'),
 (26.40,'ref3_swish'),(26.46,'ref3_text_write'),(26.95,'ref3_typing'),(27.12+o,'ref3_impact_boom2'),
 (27.88,'ref3_whoosh_low'),(28.10,'lib_pop'),(28.70+o,'ref3_hit'),
 (30.04,'ref3_outro_hit')]
args = ['ffmpeg','-loglevel','error','-y','-i',f'{W}/in/raw.mp4']; fl = ['[0:a]volume=0.88,aresample=48000,aformat=channel_layouts=stereo[v]']; labs = ['[v]']
for i,(t,f) in enumerate(CUES):
    args += ['-i', f'{S}/{f}.wav']; ms = int(max(0, t - PEAK[f])*1000)
    fl.append(f'[{i+1}:a]aresample=48000,volume={G[f]},adelay={ms}|{ms},aformat=channel_layouts=stereo[s{i}]'); labs.append(f'[s{i}]')
fl.append(''.join(labs)+f'amix=inputs={len(labs)}:normalize=0:duration=first,alimiter=limit=0.85:attack=2:release=40:level=false[out]')
args += ['-filter_complex', ';'.join(fl), '-map', '[out]', '-ar', '48000', f'{W}/build/mix4.wav']
subprocess.run(args, check=True); print(len(CUES),'cues')
