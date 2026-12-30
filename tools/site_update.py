#!/usr/bin/env python3
"""KleepLabs site updater (17 Dec 2026).

The original generator (build2.py) was lost in a workspace reset. This script
works on the published HTML in place, so it is safe to re-run:
  * Redbubble first, TeePublic second on every card, header, footer and store line
  * Christmas notice removed, Christmas section last
  * total design count in the header
  * new Redbubble works added (family gifts page, quotes, travel humour styles)
  * travel regions corrected (Asia, Latin America, Africa, Oceania no longer under Europe)
  * search.json, sitemap.xml and the pin-anchor redirect map kept in sync

Inputs (outside the repo): /home/claude/new_rows.json (new works with code, rb_id,
csv, src image) and the listing CSVs under /mnt/user-data/outputs/merch.
Usage: python3 tools/site_update.py
"""
import csv, glob, hashlib, html, json, os, re, sys, datetime
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = '/mnt/user-data/outputs'
TODAY = datetime.date.today().isoformat()
RB_SHOP = 'https://www.redbubble.com/people/KleepLabs/shop'
TP_SHOP = 'https://www.teepublic.com/user/kleeplabs'
os.chdir(ROOT)

PAGES = ['index.html', 'family-gifts.html', 'quotes.html', 'travel-posters.html',
         'travel-paintings.html', 'christmas.html', 'about.html', 'privacy.html',
         'legal.html', 'tokushoho.html', '404.html', 'favourites.html']

def rd(f): return open(f, encoding='utf-8').read()
def wr(f, s): open(f, 'w', encoding='utf-8').write(s)
def e(s): return html.escape(s, quote=True)
def slug(s, n=70):
    s = s.lower().replace('&', 'and').replace("'", '').replace('’', '')
    s = re.sub(r'[^a-z0-9]+', '-', s).strip('-')
    return s[:n].strip('-')
def tp_slug(t):
    s = t.lower().replace('&', 'and').replace("'", '').replace('’', '')
    s = s.encode('ascii', 'ignore').decode()
    return re.sub(r'[^a-z0-9]+', '-', s).strip('-')[:50].strip('-')

# ---------------------------------------------------------------- images
def card_image(src, name):
    """600x760 + 300x380 webp on the site's dark ground, like the existing cards."""
    out = f'img/d/{name}.webp'
    im = Image.open(src).convert('RGBA')
    bb = im.getchannel('A').getbbox()
    if bb: im = im.crop(bb)
    for W, H, fn in [(600, 760, out), (300, 380, f'img/d/{name}-300.webp')]:
        c = Image.new('RGB', (W, H), (27, 27, 27))
        t = im.copy(); t.thumbnail((int(W * .87), int(H * .9)), Image.LANCZOS)
        c.paste(t, ((W - t.width) // 2, (H - t.height) // 2), t)
        c.save(fn, 'WEBP', quality=82)
    v = hashlib.md5(open(out, 'rb').read()).hexdigest()[:8]
    return v

def swatch_image(src, code):
    fn = f'img/{code}-name-poster-t.webp'
    im = Image.open(src).convert('RGBA')
    bb = im.getchannel('A').getbbox()
    if bb: im = im.crop(bb)
    c = Image.new('RGB', (96, 122), (27, 27, 27))
    im.thumbnail((92, 118), Image.LANCZOS)
    c.paste(im, ((96 - im.width) // 2, (122 - im.height) // 2), im)
    c.save(fn, 'WEBP', quality=80)
    return fn

# ---------------------------------------------------------------- data
def load_csv(name):
    ps = [p for p in glob.glob(f'{OUT}/merch/**/{name}', recursive=True) if 'bak' not in p]
    ps.sort(key=lambda p: ('finished' in p, len(p)))
    return list(csv.DictReader(open(ps[0], encoding='utf-8-sig')))

RBD = json.load(open(f'{OUT}/pod/data/rb_data.json'))
UTH = json.load(open('/home/claude/u_theme.json')) if os.path.exists('/home/claude/u_theme.json') else {}
def new_items():
    rows = json.load(open('/home/claude/new_rows.json'))
    tpd = json.load(open(f'{OUT}/pod/data/tp_data.json'))
    cache, items = {}, []
    for x in rows:
        if x['csv'] not in cache: cache[x['csv']] = load_csv(x['csv'])
        L = cache[x['csv']]
        r = next((r for r in L if r['file'] == x['file']), None) or L[x['row']]
        tp = None
        if x.get('tp') == 'published' and x.get('tp_id'):
            t = (tpd.get(x['code']) or {}).get('t', {}).get('t') or r['title (Redbubble/TeePublic)']
            tp = f"https://www.teepublic.com/t-shirt/{x['tp_id']}-{tp_slug(t)}"
        title = r['title (Redbubble/TeePublic)']
        if x['kind'] == 'U' and tpd.get(x['code']):
            r = dict(r); tt = tpd[x['code']].get('t', {})
            title = tt.get('t') or title
            if tt.get('d'): r['description'] = tt['d']
        if x['kind'] == 'U' and int(x['code'][1:4]) >= 61 and RBD.get(x['code'], {}).get('title_en'):
            r = dict(r); title = RBD[x['code']]['title_en']
            if RBD[x['code']].get('description_en'): r['description'] = RBD[x['code']]['description_en']
        items.append(dict(code=x['code'], kind=x['kind'], rb=str(x['rb_id']), src=f"{OUT}/{x['src']}",
                          tp=tp, row=r, title=title))
    return items

# ---------------------------------------------------------------- markup
def btns(rbu, tpu, label, did):
    s = (f'<a class="btn" href="{rbu}" target="_blank" rel="noopener" aria-label="Shop on Redbubble: {e(label)} (opens in a new tab)" '
         f'data-umami-event="shop-click" data-umami-event-design="{did}" data-umami-event-store="Redbubble">Shop on Redbubble</a>')
    if tpu:
        s += (f'<a class="alt-link" href="{tpu}" target="_blank" rel="noopener" aria-label="or on TeePublic: {e(label)} (opens in a new tab)" '
              f'data-umami-event="shop-click" data-umami-event-design="{did}" data-umami-event-store="TeePublic">or on TeePublic</a>')
    return s

def img_tag(name, v, alt, eager=False, cls=''):
    c = f' class="{cls}"' if cls else ''
    ld = 'loading="eager" fetchpriority="high"' if eager else 'loading="lazy"'
    return (f'<img{c} src="img/d/{name}.webp?v={v}" srcset="img/d/{name}-300.webp?v={v} 300w, img/d/{name}.webp?v={v} 600w" '
            f'sizes="(max-width:600px) 46vw, 280px" alt="{e(alt)}" {ld} width="600" height="760">')

def simple_card(did, r, rbu, tpu, h3, a, alt, name, v, extra_id=True):
    idattr = f' id="{did}"' if extra_id else ''
    return (f'<article class="card"{idattr} data-r="{r}"><a class="art" href="{rbu}" target="_blank" rel="noopener" tabindex="-1" aria-hidden="true" '
            f'data-umami-event="shop-click" data-umami-event-design="{did}" data-umami-event-store="Redbubble" data-umami-event-via="image">'
            f'{img_tag(name, v, alt)}</a><div class="meta"><h3 class="q">{e(h3)}</h3><p class="a">{e(a)}</p>'
            f'<div class="btns">{btns(rbu, tpu, alt, did)}</div></div></article>')

# ---------------------------------------------------------------- global edits
def swap_buttons(s):
    pat = re.compile(r'<a class="btn" href="(https://www\.teepublic\.com[^"]*)"([^>]*)>Shop on TeePublic</a>'
                     r'<a class="alt-link" href="(https://www\.redbubble\.com[^"]*)"([^>]*)>or on Redbubble</a>')
    def f(m):
        tpu, ta, rbu, ra = m.groups()
        ra = ra.replace('aria-label="or on Redbubble:', 'aria-label="Shop on Redbubble:')
        ta = ta.replace('aria-label="Shop on TeePublic:', 'aria-label="or on TeePublic:')
        return f'<a class="btn" href="{rbu}"{ra}>Shop on Redbubble</a><a class="alt-link" href="{tpu}"{ta}>or on TeePublic</a>'
    return pat.sub(f, s)

def fix_art_links(s):
    """Point each card's picture link at its first button (now Redbubble)."""
    def f(m):
        a = m.group(0)
        b = re.search(r'<a class="btn" href="([^"]*)"[^>]*data-umami-event-design="([^"]*)" data-umami-event-store="([^"]*)"', a)
        if not b: return a
        return re.sub(r'(<a class="art" href=")[^"]*("[^>]*data-umami-event-design=")[^"]*(" data-umami-event-store=")[^"]*(")',
                      lambda k: k.group(1) + b.group(1) + k.group(2) + b.group(2) + k.group(3) + b.group(3) + k.group(4), a, count=1)
    return re.sub(r'<article\b.*?</article>', f, s, flags=re.S)

def swap_store_pairs(s):
    pat = re.compile(r'(<a [^>]*>[^<]*TeePublic[^<]*</a>)(\s*(?:and|·|,|&amp;)\s*)(<a [^>]*>[^<]*Redbubble[^<]*</a>)')
    s = pat.sub(lambda m: m.group(3) + m.group(2) + m.group(1), s)
    for a, b in [('TeePublic and Redbubble', 'Redbubble and TeePublic'),
                 ('TeePublic &amp; Redbubble', 'Redbubble &amp; TeePublic')]:
        s = s.replace(a, b)
    return s

NAV_ITEMS = [('family-gifts', 'Family &amp; hobby gifts', 'Gifts'), ('quotes', 'Quotes', 'Quotes'),
             ('travel-posters', 'Travel posters', 'Posters'), ('travel-paintings', 'Travel paintings', 'Paintings'),
             ('christmas', 'Christmas gifts', 'Xmas')]
def nav(page):
    out = []
    for href, long, short in NAV_ITEMS:
        on = ' class=on aria-current=page' if page == href else ''
        out.append(f'<a href="{href}" aria-label="{long}"{on}><span class="nl">{long}</span><span class="ns" aria-hidden="true">{short}</span></a>')
    return ''.join(out)

def page_slug(f):
    return {'index.html': 'index'}.get(f, f[:-5])

def global_edits(s, f, total):
    s = re.sub(r'<p class="xmas">.*?</p>', '', s, flags=re.S)
    s = re.sub(r'(<nav aria-label="Sections">).*?(<a href="#q" class="nsrch")',
               lambda m: m.group(1) + nav(page_slug(f)) + m.group(2), s, flags=re.S)
    tag = f'Illustrated quote T-shirts, funny family gifts and painted travel art · <b>{total} designs</b>.'
    s = re.sub(r'<p class="tag">.*?</p>', f'<p class="tag">{tag}</p>', s, count=1, flags=re.S)
    s = s.replace('KleepLabs – illustrated quote T-shirts, Christmas gifts and travel art',
                  'KleepLabs – illustrated quote T-shirts, family gifts and travel art')
    s = swap_buttons(s)
    s = fix_art_links(s)
    s = swap_store_pairs(s)
    # JS: section names for the new page
    s = s.replace("var PFX={'christmas-gifts':'gifts',", "var PFX={'family-gifts':'family','christmas-gifts':'gifts',")
    s = s.replace("var NOUN={'christmas-gifts':", "var NOUN={'family-gifts':['family gift','family gifts'],'christmas-gifts':")
    s = s.replace("var SN={'Christmas gifts':", "var SN={'Family gifts':['family gift','family gifts'],'Christmas gifts':")
    s = s.replace("PF={'christmas':'gifts',", "PF={'family-gifts':'family','christmas':'gifts',")
    return s

def update_anchor_map(s, add):
    """Head script: pin anchors -> page. add = {anchor: letter}."""
    m = re.search(r'var M=(\{.*?\}),P=\{', s)
    if not m: return s
    M = json.loads(m.group(1)); M.update(add)
    s = s[:m.start(1)] + json.dumps(M, separators=(',', ':')) + s[m.end(1):]
    s = s.replace('P={c:"christmas",', 'P={g:"family-gifts",c:"christmas",')
    s = s.replace('S={gifts:"c",', 'S={family:"g",gifts:"c",')
    s = s.replace('h.match(/^(gifts|quotes|posters|paintings|christmas-gifts)(-|$)/)',
                  'h.match(/^(family|gifts|quotes|posters|paintings|christmas-gifts)(-|$)/)')
    return s

# ---------------------------------------------------------------- travel regions
REG = {}
for c in ['hong-kong', 'india', 'indonesia', 'malaysia', 'singapore', 'south-korea', 'thailand', 'vietnam', 'china']: REG[c] = 'asia'
for c in ['argentina', 'brazil', 'chile', 'mexico', 'peru']: REG[c] = 'latam'
for c in ['egypt', 'kenya', 'morocco', 'south-africa']: REG[c] = 'africa'
REG['new-zealand'] = 'australia'
REG['canada'] = 'canada'; REG['usa'] = 'usa'; REG['united-states'] = 'usa'; REG['japan'] = 'japan'; REG['australia'] = 'australia'
REGION_LABEL = [('usa', 'USA'), ('canada', 'Canada'), ('europe', 'Europe'), ('japan', 'Japan'), ('asia', 'Asia'),
                ('latam', 'Latin America'), ('africa', 'Africa'), ('australia', 'Australia &amp; NZ')]

def fix_regions(s):
    def f(m):
        r = m.group(2).split()
        cs = [x[2:] for x in r if x.startswith('c-')]
        if cs and cs[0] in REG:
            r = [x for x in r if x not in ('europe',)]
            if REG[cs[0]] not in r: r.insert(0, REG[cs[0]])
        if 'japan' in r and 'asia' not in r: r.append('asia')
        return m.group(1) + ' '.join(r) + '"'
    return re.sub(r'(<article class="card[^"]*" id="w\d+" data-r=")([^"]*)"', f, s)

def rebuild_filters(s, noun):
    cards = re.findall(r'<article class="card[^"]*" id="w\d+" data-r="([^"]*)"', s)
    tot = len(cards)
    cnt = lambda t: sum(1 for c in cards if t in c.split())
    m = re.search(r'<div class="chips" role="group" aria-label="Filter travel[^"]*">.*?</div>', s, flags=re.S)
    if m:
        lab = re.search(r'aria-label="([^"]*)"', m.group(0)).group(1)
        b = [f'<div class="chips" role="group" aria-label="{lab}"><span class="chl">Where:</span>',
             f'<button type="button" data-f="" aria-pressed="true">All ({tot})</button>']
        for k, l in REGION_LABEL:
            n = cnt(k)
            if n: b.append(f'<button type="button" data-f="{k}" aria-pressed="false">{l} ({n})</button>')
        s = s[:m.start()] + ''.join(b) + '</div>' + s[m.end():]
    m = re.search(r'<select aria-label="Pick a US state or a country">.*?</select>', s, flags=re.S)
    if m:
        opts = re.findall(r'<option value="(us-[a-z]+|c-[a-z-]+)" data-p="[^"]*">([^<(]*?) \(\d+\)</option>', m.group(0))
        names = dict(opts)
        us = sorted([k for k in names if k.startswith('us-')], key=lambda k: names[k])
        cs = sorted([k for k in names if k.startswith('c-')], key=lambda k: names[k])
        out = ['<select aria-label="Pick a US state or a country"><option value="">State or country…</option><optgroup label="US states">']
        out += [f'<option value="{k}" data-p="usa">{names[k]} ({cnt(k)})</option>' for k in us if cnt(k)]
        out.append('</optgroup><optgroup label="Countries">')
        for k in cs:
            if not cnt(k): continue
            p = REG.get(k[2:], 'japan' if k == 'c-japan' else 'canada' if k == 'c-canada' else 'australia' if k == 'c-australia' else 'europe')
            out.append(f'<option value="{k}" data-p="{p}">{names[k]} ({cnt(k)})</option>')
        out.append('</optgroup></select>')
        s = s[:m.start()] + ''.join(out) + s[m.end():]
    s = s.replace('Vintage travel posters of US states, Europe, Japan and Australia',
                  'Vintage travel posters of US states, Canada, Europe, Asia and beyond')
    return s

# ---------------------------------------------------------------- new works
def quote_tags(code, author):
    t = {'D': 'pets funny', 'C': 'pets funny', 'F': 'family funny', 'N': 'funny', 'W': 'food funny', 'B': 'food funny'}.get(code[1], 'funny')
    if re.search(r'Austen|Swift|Barrie|Shakespeare|Twain|Wilde|Khayy|Hubbard', author): t += ' writers'
    return t

def family_tags(title, code=''):
    th = UTH.get(code[:4])
    if th in ('japan', 'ballet', 'sports', 'beer'): return th
    if th == 'france': return 'europe'
    n = int(code[1:4]) if code[1:4].isdigit() else 0
    if 35 <= n <= 41: return 'japan'
    if 42 <= n <= 48: return 'ballet'
    if 49 <= n <= 54: return 'sports'
    if 55 <= n <= 60: return 'europe'
    t = title.lower()
    if 'retired' in t: return 'retirement'
    if 'in-law' in t or 'mil ' in t or 'married into' in t: return 'inlaws'
    if 'reunion' in t or 'married' in t: return 'reunion'
    return 'parents'

def split_title(t):
    t = re.sub(r"(,| –)?\s+Funny\s+[\w' &-]*?(Gift|Shirt|Learner|Humou?r)$|,\s*[\w' &-]*?(Gift|Shirt|Learner|Humou?r)$|,\s+Funny\s+[\w' &-]+$", '', t)
    t = re.sub(r',? ?(Funny )?(Retirement|In-Law|MIL|Dad|Anniversary)? ?Gift$', '', t).strip()
    t = re.sub(r', Funny Retirement$', '', t)
    if ' – ' in t: a, b = t.split(' – ', 1)
    else: a, b = t, ''
    return a.strip(' –'), b.strip(' –')

def search_entry(did, u, sname, t, d, img, a, b, c, h, st, r):
    return {'id': did, 'u': u, 's': sname, 't': t, 'd': d, 'i': img, 'a': a, 'b': b, 'c': c, 'h': h, 'st': st, 'r': r}

def main():
    items = new_items()
    total = len(set(re.findall(r'/shop/ap/(\d{9})', ''.join(rd(p) for p in PAGES if os.path.exists(p) and p != 'family-gifts.html'))) | {i['rb'] for i in items})
    S = json.load(open('search.json'))
    have = {x['id'] for x in S}
    anchors = {}
    fam, quo, trav = [i for i in items if i['kind'] == 'U'], [i for i in items if i['kind'] == 'Q'], [i for i in items if i['kind'] == 'H']

    # ---- quotes
    q = rd('quotes.html')
    newcards = []
    for it in quo:
        did = 'w' + it['rb']
        if f'id="{did}"' in q: continue
        r = it['row']; quote, author = r['quote'].strip(), r['author'].strip()
        alt = f'{quote} – {author}'; name = slug(f'{quote} {author}')
        v = card_image(it['src'], name)
        rbu = f'https://www.redbubble.com/shop/ap/{it["rb"]}'
        tags = quote_tags(it['code'], author)
        newcards.append(simple_card(did, tags, rbu, it['tp'], f'“{quote}”', author, alt, name, v))
        anchors[did] = 'q'
        if did not in have:
            S.append(search_entry(did, 'quotes', 'Quotes', quote, author, f'img/d/{name}-300.webp?v={v}', it['title'],
                                  r['main tag'] + ' ' + r['supporting tags (14)'].replace(',', ' ') + ' ' + tags,
                                  r['description'][:220], rbu, 'Redbubble', tags))
    if newcards:
        i = q.find('<div class="grid">', q.find('id="quotes"')) + len('<div class="grid">')
        q = q[:i] + ''.join(newcards) + q[i:]
        if 'data-f="family"' not in q:
            q = q.replace('<button type="button" data-f="pets" aria-pressed="false">Cat &amp; dog lovers</button>',
                          '<button type="button" data-f="pets" aria-pressed="false">Cat &amp; dog lovers</button><button type="button" data-f="family" aria-pressed="false">Family</button>')
        q = q.replace('Lines from founders, writers, scientists and Japanese proverbs',
                      'Lines from founders, writers, scientists, old proverbs about cats, dogs and family, and Japanese proverbs')
    wr('quotes.html', q)

    # ---- travel humour styles
    t = rd('travel-posters.html')
    for it in trav:
        did = 'w' + it['rb']
        if f'id="{did}"' in t or f'data-id="{did}"' in t: continue
        r = it['row']; place, country = r['place'], r['country']
        full = it['title']; vn = full.split(' – ', 1)[1] if ' – ' in full else full
        name = slug(full); v = card_image(it['src'], name)
        sw = swatch_image(it['src'], it['code'][:4])
        rbu = f'https://www.redbubble.com/shop/ap/{it["rb"]}'
        label = f'{place} – {vn}'
        m = re.search(r'<article class="card city" id="(w\d+)" data-r="[^"]*">(?:(?!</article>).)*?<h3 class="q">' + re.escape(place) + r'</h3>.*?</article>', t, flags=re.S)
        vb = f'<div class="vb" hidden>{btns(rbu, it["tp"], label, did)}</div>'
        swb = (f'<button type="button" class="sw" data-i="{{n}}" data-img="img/d/{name}.webp?v={v}" data-srcset="img/d/{name}-300.webp?v={v} 300w, img/d/{name}.webp?v={v} 600w" '
               f'data-alt="{e(full)}" data-l="{e(vn)}" data-id="{did}" aria-label="Show style: {e(vn)}" aria-pressed="false">'
               f'<img src="{sw}?v={v}" alt="{e(label)}" loading="lazy" width="48" height="61"></button>')
        if m:
            c = m.group(0)
            n = c.count('class="vb"')
            if 'class="sws"' not in c:  # single-style card: add swatch row for the existing style
                first_img = re.search(r'<img class="main" src="([^"]*)" srcset="([^"]*)"[^>]*alt="([^"]*)"', c)
                vn0 = re.search(r'<p class="vn">([^<]*)</p>', c).group(1)
                th0 = re.search(r'src="img/d/([^".]*)\.webp', c).group(1)
                sw0 = (f'<button type="button" class="sw on" data-i="0" data-img="{first_img.group(1)}" data-srcset="{first_img.group(2)}" data-alt="{first_img.group(3)}" '
                       f'data-l="{vn0}" data-id="{m.group(1)}" aria-label="Show style: {vn0}" aria-pressed="true"><img src="img/d/{th0}-300.webp" alt="{e(place)} – {vn0}" loading="lazy" width="48" height="61"></button>')
                c = c.replace('<div class="btns">', f'<div class="sws">{sw0}</div><div class="btns">', 1)
            c = re.sub(r'(<div class="sws">.*?)(</div><div class="btns">)', lambda k: k.group(1) + swb.replace('{n}', str(n)) + k.group(2), c, count=1, flags=re.S)
            c = re.sub(r'(</div>)(</div></div></article>)$', lambda k: k.group(1) + vb + k.group(2), c)
            c = re.sub(r'(<p class="pt">[^<·]*?)(?: · \d+ styles)?(</p>)', lambda k: f'{k.group(1).rstrip()} · {n + 1} styles{k.group(2)}', c, count=1)
            anc = f'<span class="anc" id="{did}" data-i="{n}"></span>'
            c = re.sub(r'^(<article class="card city" id="w\d+" data-r="[^"]*">)', lambda k: k.group(1) + anc, c)
            t = t[:m.start()] + c + t[m.end():]
        else:  # new place card
            reg = REG.get(slug(country), 'europe')
            card = (f'<article class="card city" id="{did}" data-r="{reg} c-{slug(country)}"><a class="art" href="{rbu}" target="_blank" rel="noopener" tabindex="-1" aria-hidden="true" '
                    f'data-umami-event="shop-click" data-umami-event-design="{did}" data-umami-event-store="Redbubble" data-umami-event-via="image">{img_tag(name, v, full, cls="main")}</a>'
                    f'<div class="meta"><h3 class="q">{e(place)}</h3><p class="vn">{e(vn)}</p><p class="pt">{e(country)}</p>'
                    f'<div class="btns"><div class="vb">{btns(rbu, it["tp"], label, did)}</div></div></div></article>')
            i = t.rfind('</article>', 0, t.find('</main>')) + len('</article>')
            t = t[:i] + card + t[i:]
            if f'value="c-{slug(country)}"' not in t:
                t = t.replace('</optgroup></select>', f'<option value="c-{slug(country)}" data-p="{reg}">{e(country)} (1)</option></optgroup></select>')
        anchors[did] = 'p'
        if did not in have:
            S.append(search_entry(did, 'travel-posters', 'Travel posters', place, vn, f'img/d/{name}-300.webp?v={v}', full,
                                  r['main tag'] + ' ' + r['supporting tags (14)'].replace(',', ' ') + ' ' + country,
                                  r['description'][:220], rbu, 'Redbubble', 'c-' + slug(country)))
    t = fix_regions(t); t = rebuild_filters(t, 'travel posters')
    wr('travel-posters.html', t)
    p = fix_regions(rd('travel-paintings.html')); p = rebuild_filters(p, 'travel paintings'); wr('travel-paintings.html', p)
    for x in S:
        if x.get('r') and x['u'] in ('travel-posters', 'travel-paintings'):
            r = x['r'].split()
            cs = [y[2:] for y in r if y.startswith('c-')]
            if cs and cs[0] in REG:
                r = [y for y in r if y != 'europe']
                if REG[cs[0]] not in r: r.insert(0, REG[cs[0]])
                x['r'] = ' '.join(r)

    # ---- family gifts page (from the quotes page as template)
    cards = []
    for it in fam:
        did = 'w' + it['rb']
        r = it['row']; h3, a = split_title(it['title'])
        alt = it['title']; name = slug(it['title'])
        v = card_image(it['src'], name)
        rbu = f'https://www.redbubble.com/shop/ap/{it["rb"]}'
        tags = family_tags(it['title'], it['code'])
        cards.append((tags, simple_card(did, tags, rbu, it['tp'], h3, a, alt, name, v)))
        anchors[did] = 'g'
        if did not in have:
            S.append(search_entry(did, 'family-gifts', 'Family gifts', h3, a, f'img/d/{name}-300.webp?v={v}', alt,
                                  r['main tag'] + ' ' + r['supporting tags (14)'].replace(',', ' ') + ' gift ' + tags,
                                  r['description'][:220], rbu, 'Redbubble', tags))
    order = {'inlaws': 0, 'parents': 1, 'reunion': 2, 'retirement': 3, 'japan': 4, 'ballet': 5, 'sports': 6, 'europe': 7, 'beer': 8}
    cards.sort(key=lambda x: order[x[0]])
    tpl = rd('quotes.html')
    head_end = tpl.find('<script type="application/ld+json">{"@context": "https://schema.org", "@type": "ItemList"')
    title = 'Funny gift T-shirts for family, retirees, Japanese learners, dancers, sports fans and beer lovers – KleepLabs'
    desc = 'Funny gift T-shirts for in-laws, dads, grandparents, retirees, Japanese learners, ballet dancers, sports fans, beer lovers and Europe lovers: retro illustrations printed, sold and shipped by Redbubble and TeePublic.'
    fg = tpl[:head_end] + '</head>\n' + tpl[tpl.find('<body'):]
    fg = re.sub(r'<title>.*?</title>', f'<title>{e(title)}</title>', fg)
    fg = re.sub(r'<meta name="description" content="[^"]*">', f'<meta name="description" content="{e(desc)}">', fg)
    fg = re.sub(r'<meta property="og:title" content="[^"]*">', f'<meta property="og:title" content="{e(title)}">', fg)
    fg = re.sub(r'<meta property="og:description" content="[^"]*">', f'<meta property="og:description" content="{e(desc)}">', fg)
    fg = fg.replace('https://kleeplabs.com/quotes"', 'https://kleeplabs.com/family-gifts"')
    fg = fg.replace('data-page="quotes"', 'data-page="family-gifts"')
    fg = re.sub(r'og-quotes\.jpg\?v=[0-9a-f]+', 'og.jpg', fg).replace('KleepLabs illustrated quotes', 'KleepLabs designs')
    chips = ('<div class="chips" role="group" aria-label="Filter family gifts"><span class="chl">Show:</span>'
             '<button type="button" data-f="" aria-pressed="true">All</button>'
             '<button type="button" data-f="inlaws" aria-pressed="false">In-laws</button>'
             '<button type="button" data-f="parents" aria-pressed="false">Parents &amp; grandparents</button>'
             '<button type="button" data-f="reunion" aria-pressed="false">Family &amp; anniversaries</button>'
             '<button type="button" data-f="retirement" aria-pressed="false">Retirement</button>'
             '<button type="button" data-f="japan" aria-pressed="false">Japanese learners</button>'
             '<button type="button" data-f="ballet" aria-pressed="false">Ballet &amp; dance</button>'
             '<button type="button" data-f="sports" aria-pressed="false">Sports</button>'
             '<button type="button" data-f="europe" aria-pressed="false">Europe humour</button>'
             '<button type="button" data-f="beer" aria-pressed="false">Beer lovers</button></div>')
    main = ('<main id="main"><section id="family-gifts"><p class="kick">Family &amp; hobby gifts</p><h1 class="h2">Funny gift T-shirts for family and hobbies</h1>'
            '<p class="intro sub">For the in-laws, dads, grandparents and new retirees, Japanese learners, ballet families, sports fans, beer lovers and Europe lovers: retro illustrated designs on T-shirts, stickers and mugs, sold on Redbubble and TeePublic.</p>'
            + chips + '<p class="count"><span class="cnt" role="status" aria-live="polite"></span></p><h2 class="vh">All family and hobby gift designs</h2><div class="grid">'
            + ''.join(c for _, c in cards) + '</div>'
            f'<p class="more store">See all KleepLabs designs <a href="{RB_SHOP}" target="_blank" rel="noopener" data-umami-event="store-click" data-umami-event-section="family-gifts" data-umami-event-store="Redbubble">on Redbubble</a></p></section></main>')
    fg = fg[:fg.find('<main id="main">')] + main + fg[fg.find('</main>') + len('</main>'):]
    wr('family-gifts.html', fg)

    # ---- home: family shelf first, Christmas shelf last
    h = rd('index.html')
    if 'id="fav-family-gifts"' not in h:
        pick = lambda k, n: [x for x in cards if x[0] == k][:n]
        shelf = ('<section id="fav-family-gifts" class="shelf"><h2><a href="family-gifts">Family &amp; hobby gifts</a></h2>'
                 '<p class="intro sub">Funny gifts for in-laws, grandparents, retirees, Japanese learners, dancers and sports fans.</p><div class="grid">'
                 + ''.join(c for _, c in pick('inlaws', 2) + pick('retirement', 2) + pick('japan', 2) + pick('ballet', 1) + pick('sports', 1)).replace('<article class="card" id="', '<article class="card" data-x="') +
                 f'</div><p class="seeall"><a class="btn2" href="family-gifts">See all {len(cards)} family and hobby gift designs <span aria-hidden="true">→</span></a></p></section>')
        h = h.replace('<main id="main">', '<main id="main">' + shelf, 1)
    m = re.search(r'<section id="fav-christmas" class="shelf">.*?</section>', h, flags=re.S)
    if m:
        sec = m.group(0); h = h[:m.start()] + h[m.end():]
        h = h.replace('</main>', sec + '</main>', 1)
    nq = h.count  # noqa
    nqc = len(re.findall(r'<article class="card" id="', rd('quotes.html')))
    h = re.sub(r'See all \d+ quote designs', f'See all {nqc} quote designs', h)
    wr('index.html', h)

    # ---- global edits on every page
    for f in PAGES:
        if not os.path.exists(f): continue
        s = global_edits(rd(f), f, total)
        s = update_anchor_map(s, anchors)
        wr(f, s)

    # ---- search.json: Redbubble first
    rbmap = {}
    for f in PAGES:
        if not os.path.exists(f): continue
        for m in re.finditer(r'<a class="(?:btn|alt-link)" href="(https://www\.redbubble\.com/shop/ap/\d+)"[^>]*data-umami-event-design="([^"]*)"', rd(f)):
            rbmap.setdefault(m.group(2), m.group(1))
    for x in S:
        if x.get('st') == 'TeePublic' and x['id'] in rbmap:
            x['h'], x['st'] = rbmap[x['id']], 'Redbubble'
    json.dump(S, open('search.json', 'w'), ensure_ascii=False, separators=(',', ':'))

    # ---- sitemap
    sm = rd('sitemap.xml')
    if 'kleeplabs.com/family-gifts<' not in sm:
        sm = sm.replace('<url><loc>https://kleeplabs.com/christmas</loc>',
                        f'<url><loc>https://kleeplabs.com/family-gifts</loc><lastmod>{TODAY}</lastmod></url><url><loc>https://kleeplabs.com/christmas</loc>')
        if 'kleeplabs.com/family-gifts<' not in sm:
            sm = sm.replace('</urlset>', f'<url><loc>https://kleeplabs.com/family-gifts</loc><lastmod>{TODAY}</lastmod></url></urlset>')
    sm = re.sub(r'<lastmod>[^<]*</lastmod>', f'<lastmod>{TODAY}</lastmod>', sm)
    wr('sitemap.xml', sm)
    print('total designs', total, '| new quotes', len(quo), 'family', len(fam), 'travel', len(trav), '| search entries', len(S))

if __name__ == '__main__':
    main()

def final_pass():
    """TeePublic-only cards whose Redbubble work is now live, exact design count, sitemap images."""
    rb_live = set(json.load(open('/home/claude/rb_ids_all.json'))) if os.path.exists('/home/claude/rb_ids_all.json') else None
    pat = re.compile(r'<a class="btn" href="(https://www\.teepublic\.com[^"]*)"[^>]*aria-label="Shop on TeePublic: ([^"]*) \(opens in a new tab\)"[^>]*data-umami-event-design="w(\d{9})"[^>]*>Shop on TeePublic</a><span class="alt-none" aria-hidden="true"></span>')
    ids = set()
    for f in PAGES:
        if not os.path.exists(f): continue
        s = rd(f)
        s = pat.sub(lambda m: btns(f'https://www.redbubble.com/shop/ap/{m.group(3)}', m.group(1), html.unescape(m.group(2)), 'w' + m.group(3))
                    if (rb_live is None or m.group(3) in rb_live) else m.group(0), s)
        s = fix_art_links(s)
        wr(f, s)
        ids |= set(re.findall(r'/shop/ap/(\d{9})', s)) | set(re.findall(r'id="w(\d{9})"', s)) | set(re.findall(r'data-id="w(\d{9})"', s))
    for f in PAGES:
        if not os.path.exists(f): continue
        s = re.sub(r'<b>\d+ designs</b>', f'<b>{len(ids)} designs</b>', rd(f)); wr(f, s)
    # sitemap images for the family page
    sm = rd('sitemap.xml'); fg = rd('family-gifts.html')
    imgs = re.findall(r'src="(img/d/[^"?]+\.webp)', fg)
    blk = ''.join(f'\n<image:image><image:loc>https://kleeplabs.com/{i}</image:loc></image:image>' for i in imgs)
    sm = re.sub(r'(<url><loc>https://kleeplabs\.com/family-gifts</loc><lastmod>[^<]*</lastmod>)(?:\n<image:image>.*?</image:image>)*', lambda m: m.group(1) + blk, sm, flags=re.S)
    wr('sitemap.xml', sm)
    print('design count', len(ids))
