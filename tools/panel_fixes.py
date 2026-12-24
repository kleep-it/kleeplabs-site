#!/usr/bin/env python3
"""Website panel fixes (24 Dec 2026), applied to the published HTML in place.

Idempotent: run after tools/site_update.py, tools/theme_pages.py and tools/tp_links.py.
  1  Redbubble is the main button everywhere ("or on TeePublic" as the link); image link follows it
  2  no line about prices in the header trust lines
  3  shorter hero on phones (CSS)
  5  "Shop by recipient" row on the home page + linked guide names in the gifts intro
  6  the button names the product ("See the T-shirt on Redbubble") + a product line on shirt cards
  7  quotes "All" view: strongest storybook pieces first, beer quotes last
  8  mobile chip row: no magnifier chip, full labels, wraps instead of clipping
  9  visible home H1, current design count in the home meta, no empty subtitle lines, contrast
(4: the heart moves off the artwork, in fav.js.)
Usage: python3 tools/panel_fixes.py
"""
import glob, html, json, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
STATUS = '/mnt/user-data/outputs/pod/data/status.json'

GUIDES = [('retirement-gifts', 'Retirement'), ('in-law-gifts', 'In-laws'), ('japanese-learner-gifts', 'Japanese learners'),
          ('ballet-gifts', 'Ballet & dance'), ('sports-gifts', 'Sports fans'), ('beer-gifts', 'Beer lovers'),
          ('funny-european-gifts', 'Europe lovers')]

CSS = ('<style id="pf">'
       '@media(max-width:700px){.cover{height:96px!important;object-fit:cover;object-position:50% 72%;margin-bottom:8px!important}}'
       'h1.tag{display:block!important;font-weight:400;font-size:1.05rem;line-height:1.35;margin:0 auto 4px}'
       '@media(max-width:700px){h1.tag{font-size:.92rem;padding:0 4px}}'
       '.searching h1.tag,.searching .recip{display:none!important}'
       '.recip{display:flex;flex-wrap:wrap;gap:6px;justify-content:center;align-items:center;margin:10px auto 0;max-width:1000px}'
       '.recip .rl{font-size:.85rem;color:#5c4f42;margin-right:2px}'
       '.recip a{border:1px solid #d8ccba;border-radius:999px;padding:0 12px;min-height:36px;display:inline-flex;align-items:center;'
       'font-size:.85rem;color:var(--ink);text-decoration:none;background:#fff;white-space:nowrap}'
       '.recip a:hover{border-color:var(--ink)}'
       '@media(max-width:700px){.recip{flex-wrap:nowrap;overflow-x:auto;justify-content:flex-start;scrollbar-width:none;padding:0 24px 4px 2px;-webkit-mask-image:linear-gradient(90deg,#000 85%,transparent);mask-image:linear-gradient(90deg,#000 85%,transparent)}.recip::-webkit-scrollbar{display:none}.recip .rl{flex:none}.recip a{flex:none;min-height:40px;font-size:.8rem;padding:0 10px}.chips{-webkit-mask-image:linear-gradient(90deg,#000 85%,transparent);mask-image:linear-gradient(90deg,#000 85%,transparent);padding-right:24px}}'
       '.pt2{font-size:.78rem;color:#6b5d4f;margin:0}.ver{font-size:.8rem;margin:0;color:#5c4f42}.ver a{color:var(--ink)}.intro a{color:inherit;text-decoration-color:#b5563a;text-underline-offset:2px}'
       '@media(max-width:700px){.pg-hub .trust.full{display:none!important}.pg-hub .trust.short{display:block!important}}'
       'nav{flex-wrap:wrap;justify-content:center!important}'
       '@media(max-width:700px){nav{gap:5px!important;padding:6px 6px!important}nav a{padding:0 9px!important;font-size:.82rem!important;min-height:42px}}'
       '.dl{color:inherit!important;text-decoration:underline!important;text-decoration-color:#d8ccba!important;text-underline-offset:3px}.intro{color:#5c4f42}::placeholder{color:#76675a!important}'
       '.srch:focus-within{outline:3px solid #1f6feb;outline-offset:2px}'
       '.ga{font-size:.84rem;font-weight:600;color:#3a312b;margin:2px 0 0}.ga+.a{font-size:.78rem!important;color:#76675a!important}'
       'section+section::before{width:auto!important;max-width:220px;height:18px!important;background:url(img/avatar.png?v=daruma) center/18px no-repeat,linear-gradient(#d8cfc4,#d8cfc4) center/100% 1px no-repeat!important;opacity:1!important}'
       '.gnote,.fnote{font-size:.85rem!important;color:var(--muted)!important;font-style:normal}'
       '.srch button:focus-visible{outline:3px solid #fff;outline-offset:-5px;box-shadow:0 0 0 3px #1f6feb}'
       '@media(min-width:701px){.grp~.grid{grid-template-columns:repeat(auto-fill,minmax(200px,260px))!important;justify-content:start}}.rlk{font-size:.88rem;margin:-4px 0 12px;color:#5c4f42}.rlk a{color:var(--ink)}'
       '.sgrid h3.q{font:600 1.02rem/1.35 "Playfair Display",serif;margin:0}'
       '.btn .cs{display:none}@media(max-width:480px){.btn .cl{display:none}.btn .cs{display:inline}.btn{font-size:.88rem!important;min-height:42px}}'
       'nav.jump{position:static!important;top:auto!important;flex-wrap:nowrap!important;justify-content:flex-start!important;background:none!important;border:0!important;box-shadow:none!important;backdrop-filter:none!important;padding:0 0 2px!important;z-index:auto!important}'
       '.late{background:#fff8ec;border:1px solid #e7d3b0;border-radius:10px;padding:8px 12px;font-size:.92rem;margin:6px 0 12px;max-width:760px}'
       '</style>')

PRODUCT = {'shirt': ('T-shirt', 'T-shirt · sticker · mug'), 'travel': ('design', None)}


def card_kind(a):
    m = re.search(r'<img[^>]*alt="([^"]*)"', a)
    alt = html.unescape(m.group(1)) if m else ''
    if 'class="card city' in a or re.search(r'Travel Poster|Painting|Poster,', alt):
        return 'travel'
    return 'shirt'


def store_order(a):
    """Redbubble first: btn Redbubble, alt TeePublic, image link Redbubble."""
    tp = re.search(r'<a class="btn" href="(https://www\.teepublic\.com[^"]*)"([^>]*)>([^<]*)</a>', a)
    rb = re.search(r'<a class="alt-link" href="(https://www\.redbubble\.com[^"]*)"([^>]*)>or on Redbubble</a>', a)
    if not (tp and rb):
        return a
    lab_tp = re.search(r'aria-label="[^:]*: ([^"]*)"', tp.group(2))
    lab = lab_tp.group(1) if lab_tp else ''
    did = re.search(r'data-umami-event-design="([^"]*)"', tp.group(2)).group(1)
    new_btn = (f'<a class="btn" href="{rb.group(1)}" target="_blank" rel="noopener" aria-label="Shop on Redbubble: {lab}" '
               f'data-umami-event="shop-click" data-umami-event-design="{did}" data-umami-event-store="Redbubble">Shop on Redbubble</a>')
    new_alt = (f'<a class="alt-link" href="{tp.group(1)}" target="_blank" rel="noopener" aria-label="or on TeePublic: {lab}" '
               f'data-umami-event="shop-click" data-umami-event-design="{did}" data-umami-event-store="TeePublic">or on TeePublic</a>')
    a = a.replace(rb.group(0), '\0ALT\0').replace(tp.group(0), new_btn).replace('\0ALT\0', new_alt)
    a = re.sub(r'(<a class="art" href=")https://www\.teepublic\.com[^"]*("[^>]*data-umami-event-store=")TeePublic(")',
               lambda m: m.group(1) + rb.group(1) + m.group(2) + 'Redbubble' + m.group(3), a, count=1)
    return a


def fix_card(a):
    a = drop_styles(a)
    a = store_order(a)
    kind = card_kind(a)
    word, line = PRODUCT[kind]
    a = re.sub(r'(<a class="btn"[^>]*aria-label=")(?:Shop on|See the [\w-]+ on) (Redbubble|TeePublic):',
               lambda m: f'{m.group(1)}See the {word} on {m.group(2)}:', a)
    short = (word[0].upper() + word[1:] + ' on') if kind == 'shirt' else 'On'
    a = re.sub(r'(<a class="btn"[^>]*>)(?:<span class="bt">)?(?:Shop on |See the [\w-]+ on |<span class="cl">[^<]*</span><span class="cs">[^<]*</span> (?:on )?)(Redbubble|TeePublic)(?:</span>)?</a>',
               lambda m: f'{m.group(1)}<span class="bt"><span class="cl">See the {word} on</span><span class="cs">{short}</span> {m.group(2)}</span></a>', a)
    a = a.replace('<p class="a"></p>', '').replace('<span class="alt-none" aria-hidden="true"></span>', '')
    if line and 'class="pt2"' not in a and '<div class="btns">' in a:
        a = a.replace('<div class="btns">', f'<p class="pt2">{line}</p><div class="btns">', 1)
    return a


VARIANTS = [('w186842617', [('w186842631', '2026'), ('w186843132', '2027'), ('w186843145', '2028')]),
            ('w186841437', [('w186841450', 'UK spelling: Bonus Mum')])]


def collapse(s):
    """13: one card per design family; the other versions become links on it (old anchors kept)."""
    for keep, others in VARIANTS:
        km = re.search(r'<article class="card[^"]*"[^>]*(?:id|data-x)="' + keep + r'"[^>]*>.*?</article>', s, re.S)
        if not km: continue
        kc = km.group(0); links, ancs = [], []
        for oid, label in others:
            om = re.search(r'<article class="card[^"]*"[^>]*(?:id|data-x)="' + oid + r'"[^>]*>.*?</article>', s, re.S)
            if om:
                u = re.search(r'<a class="btn" href="([^"]+)"', om.group(0)).group(1)
                st = 'Redbubble' if 'redbubble' in u else 'TeePublic'
                links.append(f'<a href="{u}" target="_blank" rel="noopener" data-umami-event="shop-click" data-umami-event-design="{oid}" '
                             f'data-umami-event-store="{st}" data-umami-event-via="version" aria-label="{html.escape(label, quote=True)} version on {st} (opens in a new tab)">{html.escape(label)}</a>')
                ancs.append(f'<span class="anc" id="{oid}" data-x="{oid}"></span>')
                s = s.replace(om.group(0), '', 1)
        if links and 'class="ver"' not in kc:
            k2 = re.sub(r'(<article class="card[^"]*"[^>]*>)', lambda m: m.group(1) + ''.join(ancs), kc, count=1)
            k2 = k2.replace('<p class="pt2">', '<p class="ver">Also: ' + ' · '.join(links) + '</p><p class="pt2">', 1)
            s = s.replace(kc, k2, 1)
    return s


GIFT = [('founders', 'Gift for history buffs'), ('history', 'Gift for history buffs'), ('writers', 'Gift for book lovers'),
        ('laws', 'Gift for science fans'), ('science', 'Gift for science fans'), ('office', 'Gift for the office'),
        ('money', 'Gift for accountants & tax-season survivors'), ('food', 'Gift for food & drink lovers'), ('family', 'Gift for the family'),
        ('pets', 'Gift for cat & dog lovers'), ('proverbs', 'Gift for Japan lovers'), ('funny', 'Funny gift for anyone')]


def gift_angle(a):
    a = re.sub(r'<p class="ga">[^<]*</p>', '', a)
    if 'class="card city' in a or '<p class="a">' not in a: return a
    toks = (re.search(r'data-r="([^"]*)"', a) or [None, ''])[1].split()
    lab = next((l for t, l in GIFT if t in toks), None)
    if not lab: return a
    return a.replace('<p class="a">', f'<p class="ga">{html.escape(lab)}</p><p class="a">', 1)


# styles taken down (rights): removed from the travel cards, old anchors kept on the card
REMOVED = {'w186052782': 'Seattle Space Needle poster, taken down 24 Dec 2026 (rights avoid list)'}


def drop_styles(c):
    for rid in REMOVED:
        if f'data-id="{rid}"' not in c and f'id="{rid}"' not in c: continue
        sws = re.findall(r'<button type="button" class="sw[^"]*"[^>]*>.*?</button>', c, re.S)
        vbs = re.findall(r'<div class="vb"[^>]*>.*?</div>', c, re.S)
        k = next((i for i, b in enumerate(sws) if f'data-id="{rid}"' in b), None)
        if k is None:
            pos = {dict(re.findall(r'(data-[\w-]+)="([^"]*)"', b)).get('data-id'): j for j, b in enumerate(sws)}
            c = re.sub(r'<span class="anc" id="(w\d+)" data-i="\d+"></span>', lambda m: f'<span class="anc" id="{m.group(1)}" data-i="{pos[m.group(1)]}"></span>' if m.group(1) in pos else m.group(0), c)
            continue
        if len(sws) < 2: continue
        keep = [b for i, b in enumerate(sws) if i != k]
        kv = [v for i, v in enumerate(vbs) if i != k]
        for i, b in enumerate(keep):
            b = re.sub(r'data-i="\d+"', f'data-i="{i}"', b, count=1)
            b = b.replace(' class="sw on"', ' class="sw"').replace('aria-pressed="true"', 'aria-pressed="false"')
            if i == 0: b = b.replace(' class="sw"', ' class="sw on"', 1).replace('aria-pressed="false"', 'aria-pressed="true"', 1)
            keep[i] = b
        kv = [re.sub(r'<div class="vb"[^>]*>', '<div class="vb">' if i == 0 else '<div class="vb" hidden>', v, count=1) for i, v in enumerate(kv)]
        first = dict(re.findall(r'(data-[\w-]+)="([^"]*)"', keep[0]))
        new = c
        for b in sws: new = new.replace(b, '\0SW\0', 1)
        new = new.replace('\0SW\0', ''.join(keep), 1).replace('\0SW\0', '')
        for v in vbs: new = new.replace(v, '\0VB\0', 1)
        new = new.replace('\0VB\0', ''.join(kv), 1).replace('\0VB\0', '')
        # main image, id and anchors follow the first remaining style
        new = re.sub(r'(<img class="main" src=")[^"]*(" srcset=")[^"]*("[^>]*alt=")[^"]*"',
                     lambda m: m.group(1) + first.get('data-img', '') + m.group(2) + first.get('data-srcset', '') + m.group(3) + first.get('data-alt', '') + '"', new, count=1)
        new = re.sub(r'<p class="vn">[^<]*</p>', f'<p class="vn">{first.get("data-l", "")}</p>', new, count=1)
        new = re.sub(r'(<article class="card city"[^>]*\bid=")' + rid + '"', lambda m: m.group(1) + first.get('data-id', rid) + '"', new, count=1)
        new = re.sub(r'<span class="anc" id="' + rid + r'" data-i="\d+"></span>', '', new)
        pos = {dict(re.findall(r'(data-[\w-]+)="([^"]*)"', b)).get('data-id'): j for j, b in enumerate(keep)}
        new = re.sub(r'<span class="anc" id="(w\d+)" data-i="\d+"></span>', lambda m: f'<span class="anc" id="{m.group(1)}" data-i="{pos[m.group(1)]}"></span>' if m.group(1) in pos else m.group(0), new)
        new = re.sub(r'(<article class="card city"[^>]*>)', lambda m: m.group(1) + f'<span class="anc" id="{rid}" data-i="0"></span>', new, count=1)
        new = re.sub(r'(<a class="art" href=")[^"]*', lambda m: m.group(1) + re.search(r'<a class="btn" href="([^"]+)"', kv[0]).group(1), new, count=1)
        new = re.sub(r'(<p class="pt">[^<]*?·) \d+ styles?', lambda m: f'{m.group(1)} {len(keep)} styles', new, count=1)
        c = new
    return c


CARD = re.compile(r'<article class="card[^"]*"[^>]*>.*?</article>', re.S)


def quotes_order(s):
    st = json.load(open(STATUS))
    beer = {'w' + str(r['rb_id']) for r in st if r['code'].startswith('QB') and r.get('rb_id')}
    m = re.search(r'(<h2 class="vh">All quote designs</h2><div class="grid">)(.*?)(</div>\s*(?:<div class="more|<p class="more|<button|</section>))', s, re.S)
    if not m:
        print('quotes grid not found'); return s
    body = m.group(2)
    cards = CARD.findall(body)
    rest = CARD.sub('', body)
    if rest.strip():
        print('quotes grid: unexpected content kept at the end:', rest.strip()[:80])
    first_words = ['report of my death', 'death and taxes', 'object at rest', 'malice toward none', 'anything that can go wrong', 'fall seven times',
                   'dog is a gentleman', 'ask not what your cat']
    def did(c): return re.search(r'id="(w\d+)"', c).group(1)
    def text(c): return html.unescape(re.sub(r'<[^>]+>', ' ', re.search(r'<h3 class="q">(.*?)</h3>', c, re.S).group(1))).lower()
    lead, used = [], set()
    for w in first_words:
        for c in cards:
            if did(c) not in used and did(c) not in beer and w in text(c):
                lead.append(c); used.add(did(c)); break
    others = [c for c in cards if did(c) not in used and did(c) not in beer]
    groups, order = {}, []
    for c in others:
        t = (re.search(r'data-r="([^"]*)"', c).group(1).split() or ['x'])[0]
        if t not in groups: groups[t] = []; order.append(t)
        groups[t].append(c)
    mixed = []
    while any(groups.values()):
        for t in order:
            if groups[t]: mixed.append(groups[t].pop(0))
    tail = [c for c in cards if did(c) in beer]
    new = ''.join(lead + mixed + tail)
    assert len(lead + mixed + tail) == len(cards)
    return s[:m.start(2)] + new + rest + s[m.end(2):]


def page(f):
    s = open(f, encoding='utf-8').read(); o = s
    s = re.sub(r'fav\.js\?v=\d+', 'fav.js?v=2', s)
    # 2 price lines
    s = s.replace(' · prices on their pages</p>', '</p>')
    s = s.replace('Prices, payment, shipping and returns are shown on their product pages.',
                  'Payment, printing, shipping and returns are handled on their product pages.')
    # nav current state (site_update's nav rebuild no longer runs since the magnifier chip went)
    cur = {'family-gifts.html': 'family-gifts', 'quotes.html': 'quotes', 'christmas.html': 'christmas', 'travel-posters.html': 'travel-posters'}.get(f)
    sub = None
    if not cur:
        if f.startswith('travel-posters-'): sub = 'travel-posters'
        elif f.endswith('-gifts.html'): sub = 'family-gifts'
    def navfix(m):
        n = m.group(0).replace(' class=on aria-current=page', '').replace(' class=on', '')
        if cur: n = n.replace(f'<a href="{cur}" aria-label="', f'<a href="{cur}" class=on aria-current=page aria-label="', 1)
        if sub: n = n.replace(f'<a href="{sub}" aria-label="', f'<a href="{sub}" class=on aria-label="', 1)
        return n
    s = re.sub(r'<nav aria-label="Sections">.*?</nav>', navfix, s, count=1, flags=re.S)
    # 8 nav
    s = re.sub(r'<a href="#q" class="nsrch"[^>]*>.*?</a>', '', s, flags=re.S)
    s = s.replace('<span class="ns" aria-hidden="true">Gifts</span>', '<span class="ns" aria-hidden="true">Family gifts</span>')
    s = s.replace('<span class="ns" aria-hidden="true">Xmas</span>', '<span class="ns" aria-hidden="true">Christmas</span>')
    # the removed magnifier chip had a click handler; guard it (it broke the rest of the script)
    s = s.replace("document.querySelector('.nsrch').addEventListener(", "(document.querySelector('.nsrch')||document.createElement('a')).addEventListener(")
    # G: no repeated "sold on Redbubble and TeePublic" in page intros (the header says it)
    def intro(m):
        t = m.group(0)
        t = t.replace(' T-shirts, stickers and more, sold on Redbubble and TeePublic.', '')
        t = re.sub(r',? sold on Redbubble and TeePublic', '', t)
        t = t.replace(' T-shirts, stickers and wall art on Redbubble and TeePublic.', '')
        return t
    s = re.sub(r'<p class="intro sub">.*?</p>', intro, s, flags=re.S)
    # C: late-shopper line until 10 Jan 2027
    import datetime
    late = ('<p class="late">Missed the 25th? These make great New Year, birthday and &ldquo;just because&rdquo; gifts. '
            'Check delivery dates on Redbubble.</p>')
    s = re.sub(r'<p class="late">.*?</p>', '', s, flags=re.S)
    if datetime.date.today() <= datetime.date(2027, 1, 10):
        if f == 'christmas.html':
            s = re.sub(r'(<h1 class="h2">[^<]*</h1><p class="intro sub">.*?</p>)', lambda m: m.group(1) + late, s, count=1, flags=re.S)
        if f == 'index.html':
            s = re.sub(r'(<section id="fav-christmas" class="shelf"><h2>.*?</h2><p class="intro sub">.*?</p>)', lambda m: m.group(1) + late, s, count=1, flags=re.S)
    # G: family-gifts intro shorter, guide list as pills
    if f == 'family-gifts.html':
        s = re.sub(r'<p class="intro sub">For the in-laws.*?</p>', '<p class="intro sub">Retro gifts for in-laws, grandparents, retirees and hobby lovers.</p>', s, count=1, flags=re.S)
        if '<p class="gguide">' in s:
            row = ('<div class="recip"><span class="rl">Gift guides:</span>' +
                   ''.join(f'<a href="{u}" data-umami-event="recip-click" data-umami-event-guide="{u}">{html.escape(t)}</a>' for u, t in GUIDES) + '</div>')
            s = re.sub(r'<p class="gguide">.*?</p>', row, s, count=1, flags=re.S)
    s = s.replace('<h4 class="q"><a class="rt"', '<h3 class="q"><a class="rt"').replace("</a></h4><p class=\"pt\">", "</a></h3><p class=\"pt\">")
    s = re.sub(r'(?:h3\.q\.sr,)+h4\.q\{', 'h4.q{', s)
    if f.endswith('-gifts.html'):
        s = s.replace('TeePublic and Redbubble', 'Redbubble and TeePublic').replace('TeePublic or Redbubble', 'Redbubble or TeePublic')
    # M: FAQPage on the guides
    if f.endswith('-gifts.html') and f != 'family-gifts.html' and '<section class="faq"' in s:
        fq = re.search(r'<section class="faq".*?</section>', s, re.S).group(0)
        qa = re.findall(r'<h3>(.*?)</h3><p>(.*?)</p>', fq, re.S)
        ld = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
            {"@type": "Question", "name": html.unescape(re.sub(r'<[^>]+>', '', q)),
             "acceptedAnswer": {"@type": "Answer", "text": html.unescape(re.sub(r'<[^>]+>', '', a))}} for q, a in qa]}
        s = re.sub(r'<script type="application/ld\+json" id="faqld">.*?</script>', '', s, flags=re.S)
        s = s.replace('</body>', '<script type="application/ld+json" id="faqld">' + json.dumps(ld, ensure_ascii=False) + '</script></body>', 1)
    if f == 'family-gifts.html':
        s = re.sub(r'<title>[^<]*</title>', '<title>Funny Family Gift T-Shirts: In-Laws, Retirees, Hobbies | KleepLabs</title>', s, count=1)
        s = re.sub(r'(<meta property="og:title" content=")[^"]*', r'\1Funny Family Gift T-Shirts: In-Laws, Retirees, Hobbies', s, count=1)
    if f == 'index.html' and 'class="rlk"' not in s:
        s = s.replace('<p class="intro sub">Cities and landscapes with the place name in travel-poster lettering.</p>',
                      '<p class="intro sub">Cities and landscapes with the place name in travel-poster lettering.</p><p class="rlk">By region: '
                      '<a href="travel-posters-usa">USA</a> · <a href="travel-posters-canada">Canada</a> · <a href="travel-posters-europe">Europe</a> · '
                      '<a href="travel-posters-asia">Asia</a> · <a href="travel-posters-more">Australia &amp; more</a></p>', 1)
    # search results template
    s = s.replace('aria-label="Shop on \'+esc(r.st)+\': ', 'aria-label="See it on \'+esc(r.st)+\': ')
    s = s.replace('>Shop on \'+esc(r.st)+\'</a>', '>See it on \'+esc(r.st)+\'</a>')
    # cards
    s = CARD.sub(lambda m: fix_card(m.group(0)), s)
    if f in ('quotes.html', 'christmas.html') or f == 'index.html':
        def ga(m):
            c = m.group(0)
            return gift_angle(c) if f != 'index.html' or re.search(r'data-r="[^"]*\b(pets|founders|writers|laws|office|food|money|proverbs|science|history)\b', c) else c
        s = CARD.sub(ga, s)
    s = collapse(s)
    s = re.sub(r'(data-umami-event-store="(\w+)" data-umami-event-via="version")>([^<]+)</a>', lambda m: f'{m.group(1)} aria-label="{m.group(3)} version on {m.group(2)} (opens in a new tab)">{m.group(3)}</a>', s)
    # css
    if '</head>' in s and '<nav aria-label="Sections">' in s:
        s = re.sub(r'<style id="pf">.*?</style>', '', s, flags=re.S)
        s = s.replace('</head>', CSS + '</head>', 1)
    if f == 'index.html':
        # 9 visible H1
        s = re.sub(r'<h1 class="vh">[^<]*</h1><p class="tag">(.*?)</p>', r'<h1 class="tag">\1</h1>', s, flags=re.S)
        n = re.search(r'<h1 class="tag">.*?<b>(\d+) designs</b>', s, re.S)
        if n:
            s = re.sub(r'(<meta name="description" content="[^"]*?)\d+ designs\."', lambda m: f'{m.group(1)}{n.group(1)} designs."', s)
            s = re.sub(r'(<meta property="og:description" content="[^"]*?)\d+ designs\."', lambda m: f'{m.group(1)}{n.group(1)} designs."', s)
        # 5 shop by recipient
        if 'class="recip"' not in s:
            row = ('<div class="recip"><span class="rl">Shop by recipient:</span>' +
                   ''.join(f'<a href="{u}" data-umami-event="recip-click" data-umami-event-guide="{u}">{html.escape(t)}</a>' for u, t in GUIDES) +
                   '</div>')
            s = s.replace('</form>', '</form>' + row, 1)
        s = s.replace('<p class="intro sub">Funny gifts for in-laws, grandparents, retirees, Japanese learners, dancers and sports fans.</p>',
                      '<p class="intro sub">Funny gifts for <a href="in-law-gifts">in-laws</a>, grandparents, <a href="retirement-gifts">retirees</a>, '
                      '<a href="japanese-learner-gifts">Japanese learners</a>, <a href="ballet-gifts">dancers</a> and <a href="sports-gifts">sports fans</a>.</p>')
    if f == 'quotes.html':
        s = quotes_order(s)
    if s != o:
        open(f, 'w', encoding='utf-8').write(s)
        return True
    return False


changed = [f for f in sorted(glob.glob('*.html')) if page(f)]

# search index: entries of taken-down styles point to the card's remaining first style
S = json.load(open('search.json'))
alls = open('travel-posters.html', encoding='utf-8').read() + (open('parts/travel-posters.html', encoding='utf-8').read() if os.path.exists('parts/travel-posters.html') else '')
for r in S:
    if r.get('id') in REMOVED:
        m = re.search(r'<article class="card city"[^>]*>(?:<span class="anc"[^>]*></span>)*<span class="anc" id="' + r['id'] + r'"', alls)
        if not m: m = re.search(r'<article class="card city" id="(w\d+)"[^>]*><span class="anc" id="' + r['id'] + '"', alls)
        cm = re.search(r'<article class="card city" id="(w\d+)"[^>]*>(?:(?!</article>).)*?<span class="anc" id="' + r['id'] + '"', alls, re.S)
        if not cm: continue
        card = alls[cm.start():alls.find('</article>', cm.start())]
        sw = re.search(r'<button type="button" class="sw on"([^>]*)>', card)
        a = dict(re.findall(r'(data-[\w-]+)="([^"]*)"', sw.group(1))) if sw else {}
        r['i'] = a.get('data-img', r['i']).replace('.webp', '-300.webp')
        r['h'] = re.search(r'<a class="btn" href="([^"]+)"', card).group(1)
        r['b'] = r['b'].replace('Space Needle, Grey & Ochre ', '')
        r['d'] = re.sub(r'\d+ styles', f"{len(re.findall(r'class=.sw(?: on)?. ', card))} styles", r['d'])
json.dump(S, open('search.json', 'w'), ensure_ascii=False, separators=(',', ':'))
print('changed:', ', '.join(changed))
