import json, sys
W = sys.argv[1]; SB = json.load(open(f'{W}/tools/sb_v22.json'))
def board(rows, out, part):
    cards = ''
    for r in rows:
        badge = ('<span class="nw">' + ('UPDATED' if r.get('curved') else 'CIRCLED STYLE') + '</span>' if (r['circled'] or r.get('curved')) else ('<span class="nw" style="background:#9ad">NEW</span>' if r['new'] else ''))
        cards += f'''<div class="c"><img src="file://{W}/frames/{r['img']}_gsunset.png" class="{'ni' if (r['circled'] or r.get('curved')) else ''}"><div class="t"><b>S{r['s']:02d}</b> · {r['range']} · <i>{r['mode']}</i> {badge}</div>
        <div class="w">“{r['words']}”</div><div class="m">{r['motion']}</div><div class="s">♪ {r['sfx']}</div></div>'''
    html = f'''<!doctype html><html><head><meta charset="utf-8"><style>
    body{{margin:0;background:#0E0720;color:#EEE7FF;font-family:Inter;width:{len(rows)*400+40}px;padding:24px 20px}}
    h1{{font:600 30px 'Inter Display';margin:0 0 4px}} .sub{{color:#FFB36B;font-size:17px;margin-bottom:18px}}
    .g{{display:flex;gap:16px}} .c{{width:384px}} img{{width:384px;height:683px;border-radius:14px;display:block;border:1px solid #3A2670}} img.ni{{border:3px solid #FFD000}}
    .t{{font-size:17px;margin:10px 0 4px;color:#FFB36B}} .t b{{color:#fff}} .w{{font:600 19px 'Inter Display';margin-bottom:6px}}
    .nw{{background:#FFD000;color:#141005;font:800 13px Inter;padding:2px 8px;border-radius:6px;margin-left:4px}}
    .m{{font-size:15px;line-height:1.38;color:#E6DCCF}} .s{{font-size:14px;color:#FF9FD5;margin-top:6px}}</style></head><body>
    <h1>“Sound design” reel: storyboard v22 · Life style, Trial-edit glass, Scripts words ({part}/3)</h1><div class="sub">9:16 · 30 fps · Tempting-style script + Inter · sunset blend · 21 beats · circled styles + v10 updates (yellow border) · not built yet, awaiting approval</div>
    <div class="g">{cards}</div></body></html>'''
    open(f'{W}/frames/{out}.html', 'w').write(html)
board(SB[:7], 'board_v22_1', 1); board(SB[7:14], 'board_v22_2', 2); board(SB[14:], 'board_v22_3', 3)
