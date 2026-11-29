#!/usr/bin/env python3
"""Thumbnail check sheet: how a 1280x720 thumbnail really looks in the feed.
Usage: python3 -I thumb_check.py OUT.jpg "Video title" THUMB1.jpg [THUMB2.jpg ...]
Rows per thumbnail: (1) mobile feed card 360 px wide with duration badge + title, light and dark theme,
(2) small sidebar size 168x94, (3) grayscale (contrast check), (4) badge zone overlay (bottom-right area the duration badge covers).
"""
import sys, subprocess, os, tempfile
out, title, *thumbs = sys.argv[1:]
tmp = tempfile.mkdtemp()
esc = lambda s: s.replace("'", "’").replace(':', '\\:')
rows = []
for i, t in enumerate(thumbs):
    name = os.path.splitext(os.path.basename(t))[0]
    r = f'{tmp}/row{i}.png'
    # feed card: thumb 360x202 + duration badge + title under it, on light (#fff) and dark (#0f0f0f) backgrounds
    vf = (
      "[0]scale=360:202,drawbox=x=310:y=176:w=44:h=20:color=black@0.8:t=fill,"
      "drawtext=text='0\\:39':x=316:y=179:fontsize=15:fontcolor=white[th];"
      f"color=c=white:s=380x290[lb];[lb][th]overlay=10:10,drawtext=text='{esc(title)}':x=10:y=224:fontsize=17:fontcolor=0x0f0f0f,"
      "drawtext=text='The Playbook · 12K views':x=10:y=252:fontsize=14:fontcolor=0x606060[light];"
      "[0]scale=360:202,drawbox=x=310:y=176:w=44:h=20:color=black@0.8:t=fill,drawtext=text='0\\:39':x=316:y=179:fontsize=15:fontcolor=white[th2];"
      f"color=c=0x0f0f0f:s=380x290[db];[db][th2]overlay=10:10,drawtext=text='{esc(title)}':x=10:y=224:fontsize=17:fontcolor=0xf1f1f1,"
      "drawtext=text='The Playbook · 12K views':x=10:y=252:fontsize=14:fontcolor=0xaaaaaa[dark];"
      "[0]scale=168:94,pad=380:290:106:98:color=0x202020,drawtext=text='168x94 sidebar':x=110:y=200:fontsize=16:fontcolor=white[small];"
      "[0]scale=360:202,format=gray,format=rgb24,pad=380:290:10:10:color=0x202020,drawtext=text='grayscale':x=12:y=224:fontsize=16:fontcolor=white[gray];"
      "[0]scale=360:202,drawbox=x=270:y=150:w=90:h=52:color=red@0.45:t=fill,pad=380:290:10:10:color=0x202020,"
      "drawtext=text='badge zone (keep clear)':x=12:y=224:fontsize=16:fontcolor=white[zone];"
      f"[light][dark][small][gray][zone]hstack=5,pad=iw:ih+34:0:34:color=0x202020,drawtext=text='{esc(name)}':x=12:y=8:fontsize=20:fontcolor=0xE6FF4F"
    )
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', t, '-filter_complex', vf, '-frames:v', '1', r], check=True)
    rows.append(r)
args = sum([['-i', r] for r in rows], [])
subprocess.run(['ffmpeg', '-v', 'error', '-y', *args, '-filter_complex', ''.join(f'[{i}]' for i in range(len(rows))) + f'vstack={len(rows)}' if len(rows) > 1 else 'null', '-q:v', '3', out], check=True)
print('check sheet →', out)
