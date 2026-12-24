#!/usr/bin/env python3
"""One static page per design: d/<slug>.html (panel action 11, 24 Dec 2026). Idempotent; run last.

Each page: design title as H1, the subtitle, the 600 px image, the same store buttons as its card
(Redbubble first), other styles for travel cards, 6 "More like this" designs, a breadcrumb back to
its collection, its own title / description / og:image / canonical, BreadcrumbList + CreativeWork
JSON-LD (no prices, no offers). Card titles on the site link to these pages; all go in sitemap.xml.
"""
import datetime, glob, html, json, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
SITE = 'https://kleeplabs.com'
TODAY = datetime.date.today().isoformat()
# pages in priority order: a design shown on several pages gets the first as its home
SOURCES = [('quotes.html', 'Quotes', 'quotes'), ('family-gifts.html', 'Family & hobby gifts', 'family-gifts'),
           ('christmas.html', 'Christmas gifts', 'christmas'), ('travel-posters.html', 'Travel posters', 'travel-posters')]
LINKED = SOURCES + [(f, None, None) for f in sorted(glob.glob('*-gifts.html')) if f != 'family-gifts.html'] + \
         [('index.html', None, None), ('favourites.html', None, None)] + [(f, None, None) for f in sorted(glob.glob('travel-posters-*.html'))]
CARD = re.compile(r'<article class="card[^"]*"[^>]*>.*?</article>', re.S)


def rd(f): return open(f, encoding='utf-8').read()
def wr(f, s): open(f, 'w', encoding='utf-8').write(s)
def txt(x): return html.unescape(re.sub(r'<[^>]+>', '', x or '')).strip()
def e(x): return html.escape(x, quote=True)


def parse(c):
    m = re.search(r'<article class="card[^"]*"[^>]*?(?:\bid|data-x)="(w\d+)"', c)
    if not m: return None
    img = re.search(r'<img(?: class="main")? src="img/d/([^".?]+)\.webp\?v=([0-9a-f]+)"[^>]*alt="([^"]*)"', c)
    if not img: return None
    q = re.search(r'<h3 class="q">(.*?)</h3>', c, re.S)
    sub = re.search(r'<p class="(?:a|vn)">(.*?)</p>', c, re.S)
    pt = re.search(r'<p class="pt">(.*?)</p>', c, re.S)
    btns = re.search(r'<div class="btns">(?:<div class="vb">)?(.*?)</div>', c, re.S)
    sws = re.findall(r'<button type="button" class="sw[^"]*"[^>]*data-l="([^"]*)" data-id="(w\d+)"[^>]*>(<img[^>]*>)</button>', c)
    return dict(id=m.group(1), slug=img.group(1), v=img.group(2), alt=html.unescape(img.group(3)),
                title=txt(q.group(1)) if q else html.unescape(img.group(3)), sub=txt(sub.group(1)) if sub else '',
                pt=txt(pt.group(1)) if pt else '', btns=btns.group(1) if btns else '',
                tags=(re.search(r'data-r="([^"]*)"', c) or [None, ''])[1].split(), sws=sws, card=c)


FONTS = ("@font-face{font-family:'Playfair Display';font-weight:800;font-display:swap;src:url(../fonts/playfair-display-latin-800-normal.woff2) format('woff2')}"
         "@font-face{font-family:'Inter';font-weight:400;font-display:swap;src:url(../fonts/inter-latin-400-normal.woff2) format('woff2')}"
         "@font-face{font-family:'Inter';font-weight:600;font-display:swap;src:url(../fonts/inter-latin-600-normal.woff2) format('woff2')}")
CSS = (FONTS + ':root{--bg:#f4efe6;--ink:#2a221b;--muted:#6b5d4f;--accent:#b5563a;--card:#fff}'
       '*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.5 Inter,system-ui,sans-serif}'
       'a{color:var(--ink)}.top{display:flex;align-items:center;justify-content:space-between;gap:12px;padding:10px 16px;border-bottom:1px solid #e3d8c6}'
       '.logo{font:800 1.25rem "Playfair Display",serif;text-decoration:none;display:inline-flex;align-items:center;gap:8px}.logo img{width:30px;height:30px}'
       '.top nav a{margin-left:12px;font-size:.9rem;text-decoration:none}main{max-width:1000px;margin:0 auto;padding:16px}'
       '.bc{font-size:.85rem;color:var(--muted);margin:4px 0 14px}.bc a{color:var(--muted)}'
       '.d{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:28px;align-items:start}'
       '.d img.main{width:100%;height:auto;border-radius:12px;background:#1b1b1b;display:block}'
       'h1{font:800 clamp(1.5rem,4vw,2.2rem)/1.2 "Playfair Display",serif;margin:0 0 6px}.sub{color:var(--muted);margin:0 0 6px;font-size:1.05rem}'
       '.pt{color:var(--muted);font-size:.9rem;margin:0 0 16px}.btns{display:flex;flex-direction:column;gap:4px;max-width:360px}'
       '.btn{background:var(--accent);color:#fff;text-decoration:none;min-height:48px;display:flex;align-items:center;justify-content:center;border-radius:8px;font-weight:600}'
       '.alt-link{color:#3f5b6b;font-size:.9rem;min-height:40px;display:flex;align-items:center;justify-content:center}'
       '.note{font-size:.85rem;color:var(--muted);margin-top:14px;max-width:420px}.sty{margin-top:18px}.sty h2,.more h2{font:800 1.15rem "Playfair Display",serif;margin:0 0 8px}'
       '.sty ul{list-style:none;padding:0;margin:0;display:flex;flex-wrap:wrap;gap:8px}.sty li{font-size:.8rem;max-width:96px;text-align:center}.sty img{display:block;margin:0 auto 4px;border-radius:4px}'
       '.more{margin-top:34px}.g{display:grid;grid-template-columns:repeat(6,minmax(0,1fr));gap:12px}.g a{text-decoration:none;font-size:.85rem;line-height:1.3}'
       '.g img{width:100%;height:auto;border-radius:8px;background:#1b1b1b;display:block;margin-bottom:4px}'
       'footer{max-width:1000px;margin:30px auto;padding:16px;font-size:.85rem;color:var(--muted);border-top:1px solid #e3d8c6}'
       '@media(max-width:760px){.d{grid-template-columns:1fr;gap:16px}.g{grid-template-columns:repeat(3,minmax(0,1fr))}.top nav{display:none}}'
       ':focus-visible{outline:3px solid #1f6feb;outline-offset:2px}')
UMAMI = '<script defer src="https://cloud.umami.is/script.js" data-website-id="092a7def-827b-4f63-bf09-3014761e05bb" data-domains="kleeplabs.com"></script>'


def page(d, sec_name, sec_url, more):
    url = f'{SITE}/d/{d["slug"]}'
    kind = 'travel poster' if 'card city' in d['card'] else 'design'
    name = d['title'] + (f' – {d["sub"]}' if d['sub'] and kind != 'travel poster' else '')
    if kind == 'travel poster': name = d['alt'].split(',')[0] if ' – ' in d['alt'] else d['title']
    desc = (f'{d["alt"]}. An original illustrated KleepLabs {"design" if kind == "design" else "travel design"}, '
            f'printed and shipped by Redbubble and TeePublic on T-shirts, stickers and more.')[:300]
    btns = re.sub(r'aria-label="[^"]*"', lambda m: m.group(0), d['btns'])
    btns = btns.replace('data-umami-event="shop-click"', 'data-umami-event="shop-click" data-umami-event-via="design-page"')
    sty = ''
    if len(d['sws']) > 1:
        sty = ('<section class="sty"><h2>Other styles of this place</h2><ul>' +
               ''.join(f'<li><a href="../{sec_url}#{i}">{im.replace("src=\"img/", "src=\"../img/")}{l}</a></li>' for l, i, im in d['sws'][1:]) +
               '</ul></section>')
    g = ''.join(f'<a href="{m["slug"]}"><img src="../img/d/{m["slug"]}-300.webp?v={m["v"]}" alt="{e(m["alt"])}" loading="lazy" width="300" height="380">{e(m["title"])}</a>' for m in more)
    ld = {"@context": "https://schema.org", "@graph": [
        {"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Home", "item": f"{SITE}/"},
            {"@type": "ListItem", "position": 2, "name": sec_name, "item": f"{SITE}/{sec_url}"},
            {"@type": "ListItem", "position": 3, "name": d['title'], "item": url}]},
        {"@type": "CreativeWork", "name": name, "url": url, "image": f"{SITE}/img/d/{d['slug']}.webp",
         "description": desc, "creator": {"@id": f"{SITE}/#org"}, "isPartOf": {"@type": "CollectionPage", "url": f"{SITE}/{sec_url}"}}]}
    return f'''<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(name)} | KleepLabs</title>
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{url}">
<meta property="og:type" content="article"><meta property="og:site_name" content="KleepLabs"><meta property="og:url" content="{url}">
<meta property="og:title" content="{e(name)}"><meta property="og:description" content="{e(desc)}">
<meta property="og:image" content="{SITE}/img/d/{d['slug']}.webp"><meta property="og:image:alt" content="{e(d['alt'])}">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="../favicon.ico" sizes="any"><link rel="apple-touch-icon" href="../img/apple-touch-icon.png">
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>
{UMAMI}
<style>{CSS}</style></head>
<body><header class="top"><a class="logo" href="../"><img src="../img/avatar.png?v=daruma" alt="" width="30" height="30">KleepLabs</a>
<nav aria-label="Sections"><a href="../family-gifts">Family gifts</a><a href="../quotes">Quotes</a><a href="../travel-posters">Posters</a><a href="../christmas">Christmas</a></nav></header>
<main><p class="bc"><a href="../">Home</a> › <a href="../{sec_url}">{e(sec_name)}</a> › {e(d['title'])}</p>
<div class="d"><img class="main" src="../img/d/{d['slug']}.webp?v={d['v']}" alt="{e(d['alt'])}" width="600" height="760">
<div><h1>{e(d['title'])}</h1>{f'<p class="sub">{e(d["sub"])}</p>' if d['sub'] else ''}{f'<p class="pt">{e(d["pt"])}</p>' if d['pt'] else ''}
<div class="btns">{btns}</div>
<p class="note">Printed, sold and shipped by Redbubble and TeePublic. Pick the product, size and colour on their page; payment, shipping and returns are handled there.</p>
{sty}</div></div>
<section class="more"><h2>More like this</h2><div class="g">{g}</div></section></main>
<footer>KleepLabs · original illustrated designs · <a href="../{sec_url}">Back to {e(sec_name)}</a> · <a href="../about">About</a></footer>
</body></html>
'''


def main():
    os.makedirs('d', exist_ok=True)
    designs, order = {}, []
    for f, name, url in SOURCES:
        cards = [x for x in (parse(c) for c in CARD.findall(rd(f))) if x]
        for x in cards:
            if x['id'] in designs: continue
            x['sec'] = (name, url, f); designs[x['id']] = x; order.append(x['id'])
    by_sec = {}
    for i in order: by_sec.setdefault(designs[i]['sec'][1], []).append(designs[i])
    seen_slug, n = set(), 0
    for i in order:
        d = designs[i]
        if d['slug'] in seen_slug: continue
        seen_slug.add(d['slug'])
        pool = [x for x in by_sec[d['sec'][1]] if x['id'] != i]
        same = [x for x in pool if set(x['tags'][:1]) & set(d['tags'][:1])]
        k = pool.index(d) if d in pool else 0
        more = (same + [x for x in pool if x not in same])
        j = order.index(i) % max(1, len(more))
        more = (more[j:] + more[:j])[:6] if len(more) > 6 else more[:6]
        wr(f'd/{d["slug"]}.html', page(d, d['sec'][0], d['sec'][1], more)); n += 1
    print('design pages:', n)
    slug_of = {i: designs[i]['slug'] for i in order}
    # card titles link to the design page
    for f, *_ in LINKED:
        if not os.path.exists(f): continue
        s = rd(f); o = s
        def link(m):
            c = m.group(0)
            idm = re.search(r'<article class="card[^"]*"[^>]*?(?:\bid|data-x)="(w\d+)"', c)
            if not idm or idm.group(1) not in slug_of or 'class="dl"' in c: return c
            return re.sub(r'<h3 class="q">(.*?)</h3>', lambda h: f'<h3 class="q"><a class="dl" href="d/{slug_of[idm.group(1)]}">{h.group(1)}</a></h3>', c, count=1, flags=re.S)
        s = CARD.sub(link, s)
        if '.dl{' not in s and '</head>' in s:
            s = s.replace('</head>', '<style id="dp">.dl{color:inherit;text-decoration:none}.dl:hover,.dl:focus-visible{text-decoration:underline}</style></head>', 1)
        if s != o: wr(f, s)
    sm = rd('sitemap.xml')
    sm = re.sub(r'<url><loc>https://kleeplabs\.com/d/[^<]*</loc>.*?</url>', '', sm, flags=re.S)
    urls = ''.join(f'<url><loc>{SITE}/d/{s}</loc><lastmod>{TODAY}</lastmod></url>' for s in sorted(seen_slug))
    wr('sitemap.xml', sm.replace('</urlset>', urls + '</urlset>'))


main()
