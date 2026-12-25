#!/usr/bin/env python3
"""Add 'or on TeePublic' to existing quote cards whose design is now published on TeePublic.
Idempotent. Run after site_update.py (which skips cards that already exist)."""
import json, re, glob, html, csv
OUT = '/mnt/user-data/outputs'
rows = json.load(open('/home/claude/new_rows.json'))
tpd = json.load(open(f'{OUT}/pod/data/tp_data.json'))
def tp_slug(t):
    s = t.lower().replace('&', 'and').replace("'", '').replace('’', '').encode('ascii', 'ignore').decode()
    return re.sub(r'[^a-z0-9]+', '-', s).strip('-')[:50].strip('-')
_c = {}
def title_for(x):
    t = (tpd.get(x['code']) or {}).get('t', {}).get('t')
    if t: return t
    if x['csv'] not in _c:
        ps = sorted([p for p in glob.glob(f'{OUT}/merch/**/' + x['csv'], recursive=True) if 'bak' not in p], key=lambda p: ('finished' in p, len(p)))
        _c[x['csv']] = list(csv.DictReader(open(ps[0], encoding='utf-8-sig')))
    L = _c[x['csv']]
    r = next((r for r in L if r['file'] == x['file']), None) or L[x['row']]
    return r['title (Redbubble/TeePublic)']
todo = [x for x in rows if x.get('tp') == 'published' and x.get('tp_id')]
tot = 0
for f in glob.glob('*.html'):
    s = open(f, encoding='utf-8').read(); o = s
    for x in todo:
        did = 'w' + str(x['rb_id'])
        pat = r'<article class="card[^"]*"[^>]*(?:id|data-x)="' + did + r'"[^>]*>.*?</article>'
        for m in list(re.finditer(pat, s, re.S))[::-1]:
            a = m.group(0)
            if 'teepublic.com/t-shirt' in a: continue
            t = title_for(x); url = f"https://www.teepublic.com/t-shirt/{x['tp_id']}-{tp_slug(t)}"
            link = (f'<a class="alt-link" href="{url}" target="_blank" rel="noopener" aria-label="or on TeePublic: {html.escape(t, quote=True)} (opens in a new tab)" '
                    f'data-umami-event="shop-click" data-umami-event-design="{did}" data-umami-event-store="TeePublic">or on TeePublic</a>')
            mm = re.search(r'<a class="btn"[^>]*>.*?</a>', a, re.S)
            if not mm: continue
            b = a[:mm.end()] + link + a[mm.end():]
            s = s[:m.start()] + b + s[m.end():]; tot += 1
    if s != o: open(f, 'w', encoding='utf-8').write(s)
print('tp links added', tot)
