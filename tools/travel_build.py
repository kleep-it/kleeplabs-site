#!/usr/bin/env python3
"""Travel pages after the 24 Dec 2026 panel (actions 10 and 12). Idempotent; run after panel_fixes.py.

12  Paintings folded into the poster cards: each painting style becomes an extra style of the poster
    card for the same place (places with no poster get their painting card). travel-paintings.html
    stays online for old pins but is noindex, canonical to travel-posters, out of the nav and sitemap.
10  Region pages travel-posters-<region>.html (USA, Canada, Europe, Asia, Australia & more), the big
    ItemList JSON-LD moved from <head> to the end of <body> and capped at 50 items.
"""
import html, json, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
SITE = 'https://kleeplabs.com'
CARD = re.compile(r'<article class="card city"[^>]*>.*?</article>', re.S)
REGIONS = [('usa', 'USA', ['usa'], 'Vintage travel posters of US states and national parks',
            'Vintage-style travel posters of US states, cities and national parks, from Maine to Hawaii. Illustrated T-shirts, stickers and prints on Redbubble and TeePublic.'),
           ('canada', 'Canada', ['canada'], 'Vintage travel posters of Canada',
            'Vintage-style travel posters of Canadian provinces, cities and national parks. Illustrated T-shirts, stickers and prints on Redbubble and TeePublic.'),
           ('europe', 'Europe', ['europe'], 'Vintage travel posters of European cities',
            'Vintage-style travel posters and paintings of European cities: Paris, Rome, Barcelona, Amsterdam, Prague and more. On Redbubble and TeePublic.'),
           ('asia', 'Asia', ['japan', 'asia'], 'Vintage travel posters of Japan and Asia',
            'Vintage-style travel posters of Kyoto, Tokyo, Nara and other places in Japan and Asia. On Redbubble and TeePublic.'),
           ('more', 'Australia & more', ['australia', 'latam', 'africa'], 'Vintage travel posters of Australia, Latin America and Africa',
            'Vintage-style travel posters of Australia, New Zealand, Latin America and Africa. On Redbubble and TeePublic.')]


def rd(f): return open(f, encoding='utf-8').read()
def wr(f, s): open(f, 'w', encoding='utf-8').write(s)
def h3(c): return html.unescape(re.search(r'<h3 class="q">(.*?)</h3>', c, re.S).group(1)).strip()
def dr(c): return re.search(r'data-r="([^"]*)"', c).group(1)
def cid(c): return re.search(r'<article[^>]*\bid="(w\d+)"', c).group(1)


def fold(posters, paintings):
    pcards = CARD.findall(paintings)
    qcards = CARD.findall(posters)
    byk = {}
    for q in qcards: byk.setdefault((h3(q), dr(q)), q)
    added, merged = [], 0
    for p in pcards:
        pid = cid(p)
        if f'id="{pid}"' in posters: continue          # already folded
        key = (h3(p), dr(p))
        q = byk.get(key)
        if not q:
            added.append(p); continue
        q2 = q
        n = len(re.findall(r'<button type="button" class="sw', q))
        sws = re.findall(r'<button type="button" class="sw[^"]*".*?</button>', p, re.S)
        if not sws:
            im = re.search(r'<img class="main" src="([^"]+)" srcset="([^"]+)"[^>]*alt="([^"]*)"', p)
            vn = re.search(r'<p class="vn">(.*?)</p>', p, re.S)
            if im:
                thumb = im.group(1).replace('.webp', '-300.webp')
                lab = vn.group(1) if vn else 'Painting'
                sws = [f'<button type="button" class="sw" data-i="0" data-img="{im.group(1)}" data-srcset="{im.group(2)}" data-alt="{im.group(3)}" '
                       f'data-l="{lab}" data-id="{pid}" aria-label="Show style: {lab}" aria-pressed="false"><img src="{thumb}" alt="{im.group(3)}" loading="lazy" width="48" height="61"></button>']
        vbs = re.findall(r'<div class="vb"[^>]*>.*?</div>', p, re.S)
        ancs = [f'<span class="anc" id="{pid}" data-i="{n}"></span>'] + [
            f'<span class="anc" id="{a}" data-i="{n + int(i)}"></span>' for a, i in re.findall(r'<span class="anc" id="(w\d+)" data-i="(\d+)"></span>', p)]
        new_sw = []
        for k, b in enumerate(sws):
            b = b.replace(' class="sw on"', ' class="sw"').replace('aria-pressed="true"', 'aria-pressed="false"')
            b = re.sub(r'data-i="\d+"', f'data-i="{n + k}"', b, count=1)
            b = re.sub(r'data-l="([^"]*)"', lambda m: f'data-l="Painting · {m.group(1)}"', b, count=1)
            b = b.replace('aria-label="Show style: ', 'aria-label="Show painting style: ')
            new_sw.append(b)
        new_vb = [re.sub(r'<div class="vb"[^>]*>', '<div class="vb" hidden>', v, count=1) for v in vbs]
        q2 = re.sub(r'(<article class="card city"[^>]*>)', lambda m: m.group(1) + ''.join(ancs), q2, count=1)
        q2 = re.sub(r'(<div class="sws">.*?)(</div>)', lambda m: m.group(1) + ''.join(new_sw) + m.group(2), q2, count=1, flags=re.S)
        i = q2.rfind('</div></div></article>')
        q2 = q2[:i] + ''.join(new_vb) + q2[i:]
        tot = n + len(sws)
        q2 = re.sub(r'(<p class="pt">[^<]*?·) \d+ styles?</p>', lambda m: f'{m.group(1)} {tot} styles' + (f' · {len(sws)} painted' if sws else '') + '</p>', q2, count=1)
        posters = posters.replace(q, q2, 1); byk[key] = q2; merged += 1
    if added:
        i = posters.find('</article></div><p class="more store">')
        posters = posters[:i + 10] + ''.join(added) + posters[i + 10:]
    return posters, merged, len(added)


def recount(s):
    cards = CARD.findall(s)
    toks = {}
    for c in cards:
        for t in dr(c).split(): toks[t] = toks.get(t, 0) + 1
    s = re.sub(r'(<button type="button" data-f="" aria-pressed="[^"]*">All) \(\d+\)', lambda m: f'{m.group(1)} ({len(cards)})', s)
    s = re.sub(r'(<button type="button" data-f="([\w-]+)" aria-pressed="[^"]*">[^<(]*?) \(\d+\)',
               lambda m: f'{m.group(1)} ({toks.get(m.group(2), 0)})', s)
    s = re.sub(r'(<option value="([\w-]+)"[^>]*>[^<(]*?) \(\d+\)', lambda m: f'{m.group(1)} ({toks.get(m.group(2), 0)})', s)
    s = re.sub(r'(<option value="[\w-]+"[^>]*>[^<(]*? \(0\)</option>)', '', s)
    return s


def move_ld(s, cap=50):
    m = re.search(r'<script type="application/ld\+json">(\{"@context": "https://schema.org", "@type": "ItemList".*?)</script>', s, re.S)
    if not m: return s
    if '"name": "KleepLabs travel posters –' in m.group(1): return s
    d = json.loads(m.group(1))
    slug = {cid(c): re.search(r'src="img/d/([^".?]+)\.webp', c).group(1) for c in CARD.findall(s)}
    valid = set(re.findall(r'img/d/([^".?]+)\.webp', ''.join(CARD.findall(s))))
    items = []
    for it in d['itemListElement']:
        u = it.get('url', '')
        k = u.split('#')[-1] if '#' in u else None
        if k in REMOVED_IDS: continue
        if '/d/' in u and u.rsplit('/', 1)[1] not in valid: continue
        if k in slug: it = dict(it, url=f'{SITE}/d/{slug[k]}')
        items.append(it)
    d['itemListElement'] = [dict(x, position=i + 1) for i, x in enumerate(items[:cap])]; d['numberOfItems'] = len(d['itemListElement'])
    s = s.replace(m.group(0), '')
    return s.replace('</body>', '<script type="application/ld+json">' + json.dumps(d, ensure_ascii=False) + '</script></body>', 1)


def region_links(cur):
    a = ['<a href="travel-posters"' + (' aria-current="page"' if cur is None else '') + '>All</a>']
    for slug, name, *_ in REGIONS:
        a.append(f'<a href="travel-posters-{slug}"' + (' aria-current="page"' if cur == slug else '') + f'>{html.escape(name)}</a>')
    return '<p class="rlinks"><span>Region pages:</span> ' + ' · '.join(a) + '</p>'


REMOVED_IDS = {'w186052782'}   # taken down 24 Dec 2026 (Space Needle)

RLINK = {'usa': 'travel-posters-usa', 'canada': 'travel-posters-canada', 'europe': 'travel-posters-europe', 'japan': 'travel-posters-asia',
         'asia': 'travel-posters-asia', 'australia': 'travel-posters-more', 'latam': 'travel-posters-more', 'africa': 'travel-posters-more'}


def hub_chips(s):
    """Main hub: region chips are links to the region pages (one region control instead of three)."""
    s = re.sub(r'<p class="rlinks">.*?</p>', '', s, flags=re.S)
    MERGE = {'usa': ('usa', 'USA'), 'canada': ('canada', 'Canada'), 'europe': ('europe', 'Europe'), 'asia': ('asia japan', 'Asia'),
             'australia': ('australia latam africa', 'Australia &amp; more')}
    def ch(m):
        f, lab = m.group(1), m.group(2)
        if f in MERGE: return f'<a class="chipl" data-r="{MERGE[f][0]}" href="{RLINK[f]}">{MERGE[f][1]} (0)</a>'
        if f in RLINK: return ''
        return m.group(0)
    s = re.sub(r'<button type="button" data-f="([\w-]+)" aria-pressed="[^"]*">([^<]*)</button>', ch, s)
    toks = {}
    for c in CARD.findall(s):
        for t in dr(c).split(): toks[t] = toks.get(t, 0) + 1
    cards = CARD.findall(s)
    def cnt(rs): return sum(1 for c in cards if set(dr(c).split()) & set(rs.split()))
    return re.sub(r'(<a class="chipl" data-r="([\w -]+)" href="[^"]+">[^<(]*?) \(\d+\)</a>', lambda m: f'{m.group(1)} ({cnt(m.group(2))})</a>', s)


def top_country_chips(s, toks, n=6):
    """Region pages: chips = All + the region's top countries / states."""
    cards = CARD.findall(s)
    cnt = {}
    for c in cards:
        for t in dr(c).split():
            if t.startswith(('c-', 'us-')): cnt[t] = cnt.get(t, 0) + 1
    names = dict(re.findall(r'<option value="([\w-]+)"[^>]*>([^<(]*?) \(\d+\)</option>', s))
    top = [t for t, _ in sorted(cnt.items(), key=lambda x: -x[1]) if t in names][:n]
    chips = ''.join(f'<button type="button" data-f="{t}" aria-pressed="false">{names[t].strip()} ({cnt[t]})</button>' for t in top)
    return re.sub(r'(<button type="button" data-f="" aria-pressed="[^"]*">All \(\d+\)</button>)(.*?)(</div>)',
                  lambda m: m.group(1) + chips + m.group(3), s, count=1, flags=re.S)


RCSS = ('<style id="tb">.rlinks{font-size:.88rem;color:#5c4f42;margin:4px 0 10px}.rlinks a{color:var(--ink);font-weight:600}'
        '.rlinks a[aria-current]{text-decoration:none;color:#b5563a}.chips a.chipl{flex:none;display:inline-flex;align-items:center;min-height:42px;padding:0 14px;border:1px solid #d8ccba;border-radius:999px;background:#fff;color:var(--ink);text-decoration:none;font-size:.9rem;white-space:nowrap}.chips a.chipl::after{content:"\\203A";margin-left:6px;color:#b5563a}a.chipl:hover{border-color:var(--ink)}</style>')


def region_page(base, slug, name, toks, title, desc):
    s = base
    s = re.sub(r'<a class="chipl"[^>]*>[^<]*</a>', '', s)
    if 'class="rlinks"' not in s:
        s = s.replace('<h2 class="vh">All travel posters</h2>', '<p class="rlinks"></p><h2 class="vh">All travel posters</h2>', 1)
    keep = [c for c in CARD.findall(s) if set(dr(c).split()) & set(toks)]
    m = re.search(r'(<h2 class="vh">All travel posters</h2><div class="grid">)(.*?)(</div><p class="more store">)', s, re.S)
    s = s[:m.start(2)] + ''.join(keep) + s[m.end(2):]
    url = f'{SITE}/travel-posters-{slug}'
    s = re.sub(r'<title>[^<]*</title>', f'<title>{html.escape(title)} | KleepLabs</title>', s, count=1)
    s = re.sub(r'(<meta name="description" content=")[^"]*', lambda x: x.group(1) + html.escape(desc), s, count=1)
    s = re.sub(r'(<meta property="og:description" content=")[^"]*', lambda x: x.group(1) + html.escape(desc), s, count=1)
    s = re.sub(r'(<meta property="og:title" content=")[^"]*', lambda x: x.group(1) + html.escape(title), s, count=1)
    s = re.sub(r'(<link rel="canonical" href=")[^"]*', lambda x: x.group(1) + url, s, count=1)
    s = re.sub(r'(<meta property="og:url" content=")[^"]*', lambda x: x.group(1) + url, s, count=1)
    s = re.sub(r'<h1 class="h2">[^<]*</h1>', f'<h1 class="h2">{html.escape(title)}</h1>', s, count=1)
    # chips: only this region's chips stay (plus All)
    def chip(mm):
        f = mm.group(2)
        return mm.group(0) if (f == '' or f in toks) else ''
    s = re.sub(r'<button type="button" data-f="(?P<x>[\w-]*)"[^>]*>.*?</button>',
               lambda mm: mm.group(0) if (mm.group('x') == '' or (mm.group('x') in toks and len(toks) > 1)) else '', s)
    s = re.sub(r'<option value="[\w-]+" data-p="([\w-]+)"[^>]*>[^<]*</option>', lambda mm: mm.group(0) if mm.group(1) in toks else '', s)
    s = re.sub(r'<optgroup label="[^"]*"></optgroup>', '', s)
    s = recount(s)
    s = top_country_chips(s, toks)
    s = re.sub(r'(<a href="travel-posters") class=on aria-current=page', r'\1 class=on', s, count=1)
    s = re.sub(r'<p class="rlinks">.*?</p>', region_links(slug), s, count=1, flags=re.S)
    # the ItemList lists only this region's first 50 designs
    ids = [re.search(r'src="img/d/([^".?]+)\.webp', c).group(1) for c in keep][:50]
    s = re.sub(r'<script type="application/ld\+json">\{"@context": "https://schema.org", "@type": "ItemList".*?</script>', '', s, flags=re.S)
    items = [{"@type": "ListItem", "position": i + 1, "url": f"{SITE}/d/{x}"} for i, x in enumerate(ids)]
    ld = {"@context": "https://schema.org", "@type": "ItemList", "name": f"KleepLabs travel posters – {name}", "numberOfItems": len(items), "itemListElement": items}
    s = s.replace('</body>', '<script type="application/ld+json">' + json.dumps(ld, ensure_ascii=False) + '</script></body>', 1)
    return s, len(keep)


def main():
    posters, paintings = rd('travel-posters.html'), rd('travel-paintings.html')
    posters, merged, added = fold(posters, paintings)
    posters = recount(posters)
    posters = move_ld(posters)
    posters = re.sub(r'<style id="tb">.*?</style>', '', posters, flags=re.S).replace('</head>', RCSS + '</head>', 1)
    if 'class="rlinks"' not in posters:
        posters = posters.replace('<h2 class="vh">All travel posters</h2>', region_links(None) + '<h2 class="vh">All travel posters</h2>', 1)
    wr('travel-posters.html', posters)
    print(f'paintings folded into {merged} poster cards, {added} painting-only cards added')
    sm = rd('sitemap.xml')
    for slug, name, toks, title, desc in REGIONS:
        s, n = region_page(posters, slug, name, toks, title, desc)
        wr(f'travel-posters-{slug}.html', s); print(f'travel-posters-{slug}: {n} places, {len(s)//1024} KB')
        loc = f'<url><loc>{SITE}/travel-posters-{slug}</loc>'
        if loc not in sm:
            sm = sm.replace('</urlset>', f'{loc}<lastmod>{__import__("datetime").date.today()}</lastmod></url></urlset>')
    wr('travel-posters.html', hub_chips(posters))
    # paintings page: kept for old pins, not indexed, canonical to posters, out of the sitemap
    p = rd('travel-paintings.html')
    if 'name="robots"' not in p:
        p = p.replace('</head>', '<meta name="robots" content="noindex,follow"></head>', 1)
    p = re.sub(r'(<link rel="canonical" href=")[^"]*', lambda x: x.group(1) + f'{SITE}/travel-posters', p, count=1)
    wr('travel-paintings.html', p)
    sm = re.sub(r'<url><loc>[^<]*/travel-paintings</loc>.*?</url>', '', sm, flags=re.S)
    wr('sitemap.xml', sm)
    # nav: no Paintings chip; home shelf of paintings goes (same places as the posters)
    import glob
    for f in glob.glob('*.html'):
        s = rd(f); o = s
        s = re.sub(r'<a href="travel-paintings"[^>]*aria-label="Travel paintings"[^>]*>.*?</a>', '', s, flags=re.S)
        if f == 'index.html':
            s = re.sub(r'<section id="fav-travel-paintings" class="shelf">.*?</section>', '', s, flags=re.S)
        if s != o: wr(f, s)


main()
