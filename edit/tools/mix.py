import subprocess, sys
W = sys.argv[1]; S = f'{W}/build/sfx'
PEAK = dict(ref_riser=1.06, whoosh_air=.72, whoosh_rev=.30, impact=.04, pop_media=.12, pop_ui=.28, ref2_g_drop=.22, ref_click=.08,
            dissolve=.11, paper_slide=.35, ref_ding=.13, ref_light_reveal=.02, ref_typing_b=.11)
# (hit time s, file, gain, max length s)
CUES = [(0.12,'ref_click',.5,None),(0.26,'dissolve',.5,None),
 (1.48,'ref_riser',.45,1.06),(1.48,'whoosh_air',.5,None),(1.48,'impact',.75,.6),
 (3.36,'ref2_g_drop',.7,None),
 (3.72,'paper_slide',.55,None),(5.00,'impact',.6,.6),
 (5.85,'pop_media',.55,None),(6.05,'pop_media',.55,None),(7.50,'pop_media',.6,None),
 (9.40,'impact',.7,.6),(9.92,'ref2_g_drop',.6,None),
 (10.74,'dissolve',.5,None),(11.20,'ref_click',.5,None),
 (12.00,'whoosh_rev',.55,None),(12.15,'paper_slide',.4,None),(12.45,'paper_slide',.35,None),(13.42,'pop_media',.6,None),
 (14.30,'whoosh_air',.55,None),
 (15.36,'ref_light_reveal',.4,None),(16.58,'impact',.5,.6),
 (17.12,'whoosh_air',.5,None),(18.36,'impact',.45,.6),
 (18.88,'whoosh_air',.5,None),
 (20.45,'pop_ui',.45,None),(20.60,'pop_ui',.45,None),(20.75,'pop_ui',.45,None),
 (22.16,'ref_riser',.4,1.06),(22.16,'impact',.6,.6),(22.30,'ref_ding',.45,None),
 (23.36,'whoosh_air',.5,None),
 (24.06,'paper_slide',.45,None),(24.40,'pop_ui',.45,None),
 (24.85,'pop_ui',.35,None),(24.95,'pop_ui',.35,None),(25.05,'pop_ui',.35,None),(25.15,'pop_ui',.35,None),(26.14,'ref2_g_drop',.6,None),
 (27.22,'ref_riser',.4,1.06),(27.22,'whoosh_air',.45,None),(27.22,'impact',.7,.6),(27.35,'ref_typing_b',.18,.5),
 (28.00,'pop_ui',.45,None),(28.80,'ref_ding',.45,None)]
args = ['ffmpeg','-loglevel','error','-y','-i',f'{W}/in/raw.mp4']; fl = ['[0:a]volume=0.88[v]']; labs = ['[v]']
for i,(t,f,g,ln) in enumerate(CUES):
    args += ['-i', f'{S}/{f}.wav']; st = max(0, t - PEAK[f]); ms = int(st*1000)
    trim = f'atrim=0:{ln},' if ln else ''
    fl.append(f'[{i+1}:a]{trim}afade=t=out:st={(ln or 3)-0.05}:d=0.05,volume={g},adelay={ms}|{ms},aformat=channel_layouts=stereo[s{i}]'); labs.append(f'[s{i}]')
fl.append(''.join(labs)+f'amix=inputs={len(labs)}:normalize=0:duration=first,alimiter=limit=0.85:attack=2:release=40:level=false[out]')
args += ['-filter_complex', ';'.join(fl), '-map', '[out]', '-ar', '48000', f'{W}/build/mix.wav']
subprocess.run(args, check=True); print(len(CUES),'cues')
