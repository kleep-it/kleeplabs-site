#!/usr/bin/env python3
"""One static page per design: d/<slug>.html (panel action 11, 24 Dec 2026). Idempotent; run last.

Each page: design title as H1, the subtitle, the 600 px image, the same store buttons as its card
(Redbubble first), other styles for travel cards, 6 "More like this" designs, a breadcrumb back to
its collection, its own title / description / og:image / canonical, BreadcrumbList + CreativeWork
JSON-LD (no prices, no offers). Card titles on the site link to these pages; all go in sitemap.xml.
"""
import datetime, glob, html, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mockups
DESC = json.load(open('/home/claude/build/desc.json')) if os.path.exists('/home/claude/build/desc.json') else {}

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


def card_id(c):
    m = re.search(r'<article class="card[^"]*"[^>]*?(?:\bid|data-x)="(w\d+)"', c)
    if m: return m.group(1)
    m = re.search(r'redbubble\.com/shop/ap/(\d+)', c)
    return 'w' + m.group(1) if m else None


def parse(c):
    did = card_id(c)
    if not did: return None
    img = re.search(r'<img(?: class="main")? src="img/d/([^".?]+)\.webp\?v=([0-9a-f]+)"[^>]*alt="([^"]*)"', c)
    if not img: return None
    q = re.search(r'<h3 class="q">(.*?)</h3>', c, re.S)
    sub = re.search(r'<p class="(?:a|vn)">(.*?)</p>', c, re.S)
    pt = re.search(r'<p class="pt">(.*?)</p>', c, re.S)
    btns = re.search(r'<div class="btns">(?:<div class="vb">)?(.*?)</div>', c, re.S)
    sws = re.findall(r'<button type="button" class="sw[^"]*"[^>]*data-l="([^"]*)" data-id="(w\d+)"[^>]*>(<img[^>]*>)</button>', c)
    return dict(id=did, slug=img.group(1), v=img.group(2), alt=html.unescape(img.group(3)),
                title=txt(q.group(1)) if q else html.unescape(img.group(3)), sub=txt(sub.group(1)) if sub else '',
                pt=txt(pt.group(1)) if pt else '', btns=btns.group(1) if btns else '',
                tags=(re.search(r'data-r="([^"]*)"', c) or [None, ''])[1].split(), sws=sws, card=c, styles=styles(c))


def styles(c):
    out = []
    vbs = re.findall(r'<div class="vb"[^>]*>(.*?)</div>', c, re.S)
    for k, b in enumerate(re.findall(r'<button type="button" class="sw[^"]*"([^>]*)>(<img[^>]*>)</button>', c)):
        a = dict(re.findall(r'(data-[\w-]+)="([^"]*)"', b[0]))
        m = re.match(r'img/d/([^".?]+)\.webp\?v=([0-9a-f]+)', a.get('data-img', ''))
        if not m: continue
        out.append(dict(slug=m.group(1), v=m.group(2), alt=html.unescape(a.get('data-alt', '')), label=html.unescape(a.get('data-l', '')),
                        id=a.get('data-id', ''), thumb=b[1], btns=vbs[k] if k < len(vbs) else ''))
    return out


FONTS = ("@font-face{font-family:'Playfair Display';font-weight:800;font-display:swap;src:url(../fonts/playfair-display-latin-800-normal.woff2) format('woff2')}"
         "@font-face{font-family:'Inter';font-weight:400;font-display:swap;src:url(../fonts/inter-latin-400-normal.woff2) format('woff2')}"
         "@font-face{font-family:'Inter';font-weight:600;font-display:swap;src:url(../fonts/inter-latin-600-normal.woff2) format('woff2')}")
CSS = (FONTS + ':root{--bg:#f4efe6;--ink:#2a221b;--muted:#6b5d4f;--accent:#b5563a;--card:#fff}'
       '*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.5 Inter,system-ui,sans-serif}'
       'a{color:var(--ink)}.top{display:flex;align-items:center;justify-content:space-between;gap:12px;padding:10px 16px;border-bottom:1px solid #e3d8c6}'
       '.logo{font:800 1.25rem "Playfair Display",serif;text-decoration:none;display:inline-flex;align-items:center;gap:8px}.logo img{width:30px;height:30px}'
       '.top nav a{margin-left:12px;font-size:.9rem;text-decoration:none}main{max-width:1000px;margin:0 auto;padding:16px}'
       '.bc{display:block;font-size:.85rem;color:var(--muted);margin:4px 0 14px}.bc a{color:var(--muted)}'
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
       '.skip{position:absolute;left:-999px}.skip:focus{left:8px;top:8px;background:#fff;padding:6px 10px;z-index:9}.top{position:relative;padding-right:64px}'
       '@media(max-width:760px){.d .pics{display:grid;grid-template-columns:3fr 2fr;gap:10px;align-items:end}.d .pics .main{width:100%;height:auto}.d .mock{margin:0;max-width:none}.d .mock figcaption{font-size:.72rem;line-height:1.3}.d{grid-template-columns:1fr;gap:16px}.g{grid-template-columns:repeat(3,minmax(0,1fr))}.top{flex-wrap:wrap}'
       '.top{padding-right:16px}.top nav{width:100%;display:flex;flex-wrap:wrap;gap:6px}.top nav a{margin:0;border:1px solid #d8ccba;border-radius:999px;padding:0 9px;min-height:42px;display:inline-flex;align-items:center;background:#fff;font-size:.8rem}.top nav{gap:5px}}'
       '.story{font-size:1rem;line-height:1.55;color:#3a312b;margin:16px 0 0;max-width:460px}.mock{margin:14px 0 0;max-width:100%}.mock img{width:100%;height:auto;border-radius:10px;display:block}.mock figcaption{font-size:.78rem;color:var(--muted);margin-top:4px}'
       '.g a span{display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden;font-weight:600;font-size:.88rem;line-height:1.3}'
       '.btn .cs{display:none}.gift{font-size:.95rem;margin:12px 0 0}.gift a{color:var(--accent);font-weight:600}'
       ':focus-visible{outline:3px solid #1f6feb;outline-offset:2px}')
GUIDES = {'retirement-gifts': ('Retirees', 'Retirement Gift', 'Retirement gifts'), 'in-law-gifts': ('In-laws', 'In-Law Gift', 'In-law gifts'),
          'japanese-learner-gifts': ('Japanese learners', 'Japanese Learner Gift', 'Japanese learner gifts'),
          'ballet-gifts': ('Ballet & dance fans', 'Ballet Gift', 'Ballet gifts'), 'sports-gifts': ('Sports fans', 'Sports Gift', 'Sports gifts'),
          'beer-gifts': ('Beer lovers', 'Beer Lover Gift', 'Beer gifts'), 'funny-european-gifts': ('Europe lovers', 'Europe Travel Gift', 'European gifts')}


def story(d):
    t = DESC.get(d['id'], '')
    if not t: return ''
    out = []
    for sen in re.split(r'(?<=[.!?])\s+', t):
        if not sen or sen.startswith(('“', '"', '«', '„')) or re.match(r'^—', sen): continue
        if re.search(r'original KleepLabs|made for dark shirts|framed like a vintage postcard|works on light and dark|A gift for', sen): continue
        if sen.startswith('Drawn as a flat'): continue
        out.append(sen)
        if len(' '.join(out)) > 150 or len(out) == 2: break
    s = ' '.join(out)
    return s if 40 <= len(s) <= 320 else ''


def fit(t, n=65):
    return t if len(t) <= n else t[:n - 1].rsplit(' ', 1)[0].rstrip(' ,;:–-') + '…'


def travel_parts(alt, slug):
    a = alt.replace(' Travel Humor, Retro Poster', ' Funny Travel Poster').replace(' Travel Humor', ' Funny Travel Poster')
    place, _, rest = a.partition(' – ')
    if not rest: return place, a, ''
    rest = rest.strip()
    if re.search(r'-\d+$', slug): rest += ' (version ' + re.search(r'-(\d+)$', slug).group(1) + ')'
    return place, rest, a


def travel_title(alt, slug, country):
    place, rest, _ = travel_parts(alt, slug)
    m = re.match(r'(.*?)(Funny Travel Poster|Travel Poster|Painting)(?:, (.*))?$', rest)
    if m:
        motif, kind, style = m.group(1).strip(), m.group(2), (m.group(3) or '').strip()
        t = f'{place} {motif} {kind}'.replace('  ', ' ') + (f' – {style}' if style else '')
    else:
        t = f'{place} – {rest}'
    if country and country.lower() not in t.lower() and len(t) + len(country) + 2 <= 52: t += f', {country}'
    return t + ' | KleepLabs' if len(t) <= 53 else fit(t)


def seo_title(d, sec_url, guide):
    t, sub = d['title'], d['sub']
    if 'card city' in d['card']:
        country = d['pt'].split(' ·')[0] if d['pt'] else ''
        return travel_title(d['alt'], d['slug'], country)
    if sec_url == 'quotes':
        q = t.strip('“”"').rstrip('.')
        author = sub.split(',')[0].strip() if sub else ''
        tail = f' – {author} Quote T-Shirt' if author else ' – Quote T-Shirt'
        return fit(q, 72 - len(tail)) + tail
    if sec_url == 'christmas':
        return fit(f'{t} – Funny Christmas T-Shirt')
    base = t if re.search(r'shirt|tee', t, re.I) else f'{t} Shirt'
    suffix = GUIDES[guide][1] if guide else 'Funny Gift'
    full = f'{base} – {sub} | {suffix}' if sub else f'{base} | {suffix}'
    return full if len(full) <= 65 else fit(f'{base} | {suffix}')


UMAMI = '<script defer src="https://cloud.umami.is/script.js" data-website-id="092a7def-827b-4f63-bf09-3014761e05bb" data-domains="kleeplabs.com"></script>'


def page(d, sec_name, sec_url, more, guide=None):
    url = f'{SITE}/d/{d["slug"]}'
    kind = 'travel poster' if 'card city' in d['card'] else 'design'
    name = seo_title(d, sec_url, guide)
    travel = 'card city' in d['card']
    if travel: d = dict(d, sub=travel_parts(d['alt'], d['slug'])[1])
    has_tp = 'teepublic.com' in d['btns']
    stores = 'Redbubble and TeePublic' if has_tp else 'Redbubble'
    bc_name, bc_url = (GUIDES[guide][2], guide) if guide else (sec_name, sec_url)
    desc = (f'{d["alt"]}. An original illustrated KleepLabs {"design" if kind == "design" else "travel design"}, '
            f'printed and shipped by {"Redbubble and TeePublic" if "teepublic.com" in d["btns"] else "Redbubble"} on T-shirts, stickers and more.')[:300]
    if travel and re.search(r'-\d+$', d['slug']): desc = desc.replace(d['alt'] + '.', f"{d['alt']} (version {re.search(r'-(\d+)$', d['slug']).group(1)}).", 1)
    btns = re.sub(r'aria-label="[^"]*"', lambda m: m.group(0), d['btns'])
    btns = btns.replace('data-umami-event="shop-click"', 'data-umami-event="shop-click" data-umami-event-via="design-page"')
    sty = ''
    others = [x for x in d.get('styles', []) if x['slug'] != d['slug']]
    if others:
        sty = ('<section class="sty"><h2>Other styles of this place</h2><ul>' +
               ''.join(f'<li><a href="{x["slug"]}">{re.sub(r'alt="[^"]*"', 'alt=""', x["thumb"].replace('src="img/', 'src="../img/'))}{e(travel_parts(x["alt"], x["slug"])[1])}</a></li>' for x in others) +
               '</ul></section>')
    mk = mockups.make(d['slug'], 'travel' if travel else 'shirt')
    mock = (f'<figure class="mock"><img src="../img/m/{d["slug"]}.webp?v={mk}" alt="Mock-up: {e(d["title"])} {"framed on a wall" if travel else "on a dark T-shirt"}" loading="lazy" width="480" height="560">'
            f'<figcaption>{"Shown framed as an example; pick poster, print or other products on Redbubble." if travel else "Shown on a dark T-shirt as an example; colours and products vary on the store."}</figcaption></figure>') if mk else ''
    st = story(d)
    st = f'<p class="story">{e(st)}</p>' if st else ''
    gift = f'<p class="gift">Gift idea for: <a href="../{guide}">{e(GUIDES[guide][0])} →</a></p>' if guide else ''
    g = ''.join(f'<a href="{m["slug"]}"><img src="../img/d/{m["slug"]}-300.webp?v={m["v"]}" alt="" loading="lazy" width="300" height="380"><span>{e(m["title"])}</span></a>' for m in more)
    ld = {"@context": "https://schema.org", "@graph": [
        {"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Home", "item": f"{SITE}/"},
            {"@type": "ListItem", "position": 2, "name": bc_name, "item": f"{SITE}/{bc_url}"},
            {"@type": "ListItem", "position": 3, "name": d['title'], "item": url}]},
        {"@type": "CreativeWork", "name": name, "url": url, "image": f"{SITE}/img/d/{d['slug']}.webp",
         "description": desc, "creator": {"@id": f"{SITE}/#org"}, "isPartOf": {"@type": "CollectionPage", "url": f"{SITE}/{sec_url}"}}]}
    TITLES[d['slug']] = d['alt']
    return f'''<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(name)}</title>
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{url}">
<meta property="og:type" content="article"><meta property="og:site_name" content="KleepLabs"><meta property="og:url" content="{url}">
<meta property="og:title" content="{e(name)}"><meta property="og:description" content="{e(desc)}">
<meta property="og:image" content="{SITE}/img/d/{d['slug']}.webp"><meta property="og:image:width" content="600"><meta property="og:image:height" content="760"><meta property="og:image:alt" content="{e(d['alt'])}">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="../favicon.ico" sizes="any"><link rel="apple-touch-icon" href="../img/apple-touch-icon.png">
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>
{UMAMI}
<style>{CSS}</style></head>
<body><a class="skip" href="#main">Skip to the design</a><header class="top" id="top" tabindex="-1"><a class="logo" href="../"><img src="../img/avatar.png?v=daruma" alt="" width="30" height="30">KleepLabs</a>
<nav aria-label="Sections"><a href="../family-gifts">Family gifts</a><a href="../quotes">Quotes</a><a href="../travel-posters">Posters</a><a href="../christmas">Christmas</a></nav></header>
<main id="main"><nav class="bc" aria-label="Breadcrumb"><a href="../">Home</a> › <a href="../{bc_url}">{e(bc_name)}</a> › <span aria-current="page">{e(d['title'])}</span></nav>
<article class="card d" id="{d['id']}"><div class="pics"><img class="main" src="../img/d/{d['slug']}.webp?v={d['v']}" alt="{e(d['alt'])}" width="600" height="760" fetchpriority="high">{mock}</div>
<div class="meta"><h1 class="q">{e(d['title'])}</h1>{f'<p class="sub">{e(d["sub"])}</p>' if d['sub'] else ''}{f'<p class="pt">{e(d["pt"])}</p>' if d['pt'] else ''}{'' if 'card city' in d['card'] else '<p class="pt">T-shirt · sticker · mug</p>'}
<div class="btns">{btns}</div>{gift}{st}
<p class="note">Printed, sold and shipped by {stores}. Pick the product, size and colour on their page; payment, shipping and returns are handled there.</p>
{sty}</div></article>
<section class="more"><h2>More like this</h2><div class="g">{g}</div></section></main>
<footer>KleepLabs · original illustrated designs · <a href="../{bc_url}">Back to {e(bc_name)}</a> · <a href="../about">About</a> · <a href="../privacy">Privacy</a> · <a href="../legal">Legal notice</a> · <a href="../tokushoho">特定商取引法</a></footer>
<script src="../fav.js?v=2" defer></script>
</body></html>
'''


TITLES = {}


def main():
    os.makedirs('d', exist_ok=True)
    designs, order = {}, []
    for f, name, url in SOURCES:
        cards = [x for x in (parse(c) for c in CARD.findall(rd(f))) if x]
        for x in cards:
            if x['id'] in designs: continue
            x['sec'] = (name, url, f); designs[x['id']] = x; order.append(x['id'])
    guide_of = {}
    for g in GUIDES:
        if os.path.exists(g + '.html'):
            for c in CARD.findall(rd(g + '.html')):
                k = card_id(c)
                if k and k not in guide_of: guide_of[k] = g
    by_sec = {}
    for i in order: by_sec.setdefault(designs[i]['sec'][1], []).append(designs[i])
    seen_slug, n = set(), 0
    for i in order:
        d = designs[i]
        if d['slug'] in seen_slug: continue
        seen_slug.add(d['slug'])
        pool = [x for x in by_sec[d['sec'][1]] if x['id'] != i and x['slug'] != d['slug']]
        def tiers(x):
            ct = [t for t in d['tags'] if t.startswith('c-')]
            if ct and set(ct) & set(x['tags']): return 0
            if d['tags'][:1] and x['tags'][:1] == d['tags'][:1]: return 1
            if set(d['tags']) & set(x['tags']): return 2
            return 3
        ranked = []
        for t in range(4):
            grp = [x for x in pool if tiers(x) == t]
            if grp:
                j = order.index(i) % len(grp); ranked += grp[j:] + grp[:j]
        more = ranked[:6]
        wr(f'd/{d["slug"]}.html', page(d, d['sec'][0], d['sec'][1], more, guide_of.get(i))); n += 1
        for x in d.get('styles', [])[1:]:
            if x['slug'] in seen_slug: continue
            seen_slug.add(x['slug'])
            v = dict(d, slug=x['slug'], v=x['v'], alt=x['alt'], sub=x['label'], label=x['label'], btns=x['btns'], id=x['id'])
            wr(f'd/{x["slug"]}.html', page(v, d['sec'][0], d['sec'][1], more, guide_of.get(i))); n += 1
    print('design pages:', n)
    slug_of = {i: designs[i]['slug'] for i in order}
    # card titles link to the design page
    for f, *_ in LINKED:
        if not os.path.exists(f): continue
        s = rd(f); o = s
        def link(m):
            c = m.group(0)
            k = card_id(c)
            if not k or k not in slug_of or 'class="dl"' in c: return c
            return re.sub(r'<h3 class="q">(.*?)</h3>', lambda h: f'<h3 class="q"><a class="dl" href="d/{slug_of[k]}">{h.group(1)}</a></h3>', c, count=1, flags=re.S)
        s = CARD.sub(link, s)
        if '.dl{' not in s and '</head>' in s:
            s = s.replace('</head>', '<style id="dp">.dl{color:inherit;text-decoration:none}.dl:hover,.dl:focus-visible{text-decoration:underline}</style></head>', 1)
        if s != o: wr(f, s)
    for f in glob.glob('d/*.html'):   # pages of designs no longer on the site
        if os.path.basename(f)[:-5] not in seen_slug: os.remove(f); print('removed', f)
    sm = rd('sitemap.xml')
    sm = re.sub(r'<url><loc>https://kleeplabs\.com/d/[^<]*</loc>.*?</url>', '', sm, flags=re.S)
    urls = ''.join(f'<url><loc>{SITE}/d/{s}</loc><lastmod>{TODAY}</lastmod><image:image><image:loc>{SITE}/img/d/{s}.webp</image:loc>'
                   f'<image:title>{e(TITLES.get(s, s))}</image:title></image:image></url>' for s in sorted(seen_slug))
    mockups.save_index()
    wr('sitemap.xml', sm.replace('</urlset>', urls + '</urlset>'))


main()
