import json, sys, urllib.parse, subprocess, re, time
UA = "StoryboardPreview/1.0 (https://example.org; generic)"
out = {}
for q in sys.argv[1:]:
    url = "https://commons.wikimedia.org/w/api.php?" + urllib.parse.urlencode(dict(action='query', generator='search', gsrsearch=q + ' filetype:bitmap', gsrnamespace=6, gsrlimit=8, prop='imageinfo', iiprop='url|extmetadata|size', iiurlwidth=1280, format='json'))
    r = subprocess.run(['curl', '-s', '-m', '40', '-A', UA, url], capture_output=True, text=True).stdout
    try: pages = json.loads(r)['query']['pages'].values()
    except Exception: print('==', q, 'FAILED', r[:120]); time.sleep(20); continue
    print('==', q)
    for p in pages:
        ii = p['imageinfo'][0]; m = ii.get('extmetadata', {})
        lic = m.get('LicenseShortName', {}).get('value', '?'); art = re.sub('<[^>]+>', '', m.get('Artist', {}).get('value', '?'))[:40]
        print(f"  {lic:14s} {ii['width']}x{ii['height']} {p['title'][5:70]} | {art}")
        out.setdefault(q, []).append(dict(title=p['title'], lic=lic, artist=art, thumb=ii.get('thumburl'), page=ii.get('descriptionurl'), w=ii['width'], h=ii['height']))
    time.sleep(20)
json.dump(out, open('commons.json', 'w'), indent=1)
