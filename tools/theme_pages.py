#!/usr/bin/env python3
"""Build the gift-theme pages (retirement, in-laws, Japanese learners) from family-gifts.html.

Run after site_update.py. Copies the family page shell (head styles, nav, footer, scripts),
replaces <main> with a theme page, and adds Gift guides links to the family page,
the home page and every page footer. Safe to re-run.
"""
import re, html, json, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
SITE = 'https://kleeplabs.com'
CONTACT = 'contact@kleeplabs.com'

def rd(p): return open(p, encoding='utf-8').read()
def wr(p, s): open(p, 'w', encoding='utf-8').write(s)
def esc(s): return html.escape(s, quote=True)

def slug(t):
    t = html.unescape(t).lower().replace('&', 'and')
    t = re.sub(r"[’']", '', t)
    return re.sub(r'[^a-z0-9]+', '-', t).strip('-')

# Titles fixed at Luc's request (also renamed on the stores)
TITLE_FIX = {}  # 'Retired IT Guy' -> 'Retired IT Pro' on hold: the artwork prints IT GUY

PAGES = {
 'retirement-gifts': dict(
  key='retirement', crumb='Retirement gifts',
  title='Funny Retirement Gifts by Profession | KleepLabs',
  desc='Funny retirement gifts for teachers, nurses, engineers, pilots, plumbers and 10 more jobs. Retro shirts and stickers on TeePublic and Redbubble.',
  h1='Funny Retirement Gifts for Teachers, Nurses and 13 More Professions',
  intro='Looking for a funny retirement gift that knows the job? Each retro illustration carries one line the new retiree will recognize, from “Class Dismissed” for a teacher to “No More 3 AM Calls” for a plumber.',
  jump=True, groups=None,
  faq=[
   ('What is a good funny retirement gift for a coworker?',
    'A light gift the whole team can enjoy: a shirt or sticker with a joke about their job gets a laugh at the farewell party and keeps being used long after it.'),
   ('Which professions have a retirement design?',
    'Teacher, nurse, engineer, accountant, firefighter, electrician, plumber, truck driver, chef, lawyer, pilot, dentist, banker, IT and mechanic. Missing one? Write to <a href="mailto:%s">%s</a>.' % (CONTACT, CONTACT)),
   ('Will a retirement gift arrive in time for the party?',
    'Each store shows a delivery estimate at checkout, with faster shipping where it is offered. Check that date before you order.'),
   ('Who prints and ships the order?',
    'TeePublic or Redbubble, whichever you choose. They handle payment, printing, shipping and returns.'),
  ]),
 'in-law-gifts': dict(
  key='inlaws', crumb='In-law gifts',
  title='Funny Mother-in-Law & In-Law Gifts | KleepLabs',
  desc='Funny gifts for a mother-in-law, father-in-law, son-, daughter-, brother- or sister-in-law. Gentle illustrated shirts and stickers on TeePublic and Redbubble.',
  h1='Funny Gifts for Your Mother-in-Law and the Whole In-Law Family',
  intro='Marrying into a family brings new relatives and new running jokes. These retro designs are the kind the in-law laughs at first. Good for birthdays, Mother’s or Father’s Day, the holidays, a wedding or the first family get-together.',
  jump=False,
  groups=[
   ('For whoever married in', 'For a new son- or daughter-in-law, or for you.',
    ['Warning: I Married Into This Family', "Yes, Me. I'm the In-Law They Warned You About", 'Son-in-Law of the Year', 'Approved by My Mother-in-Law (Pending Review)']),
   ('For her', 'For the mother-in-law. “According to My Son” is a gift from her son.',
    ['Certified Mother-in-Law', 'Best Mother-in-Law (According to My Son)']),
   ('For siblings-in-law, as a pair', 'Both read “Came with the Marriage, No Returns”.',
    ['Brother-in-Law', 'Sister-in-Law']),
   ('For the host before a family visit', None,
    ['Attention: The In-Laws Are Coming']),
   ('For families who already joke like this', 'Best for in-laws who tease each other already.',
    ['Daughter-in-Law', 'Father-in-Law Definition']),
  ],
  faq=[
   ('What is a funny but safe gift for my mother-in-law?',
    'One where she is the hero of the joke, such as {Certified Mother-in-Law}. It is a compliment with a wink, and it works for her birthday, Mother’s Day or Christmas.'),
   ('What can I give a new son-in-law or daughter-in-law?',
    'A design they wear about themselves, such as {Son-in-Law of the Year} or {Approved by My Mother-in-Law (Pending Review)}, welcomes them with a laugh.'),
   ('Are there matching gifts for a brother-in-law and sister-in-law?',
    'Yes: {Brother-in-Law} and {Sister-in-Law} both read “Came with the Marriage, No Returns”, so they work as a pair.'),
   ('What if I don’t know their size?',
    'Each product page has a size chart. A sticker avoids the question.'),
  ]),
 'japanese-learner-gifts': dict(
  key='japan', crumb='Japanese learner gifts',
  title='Funny Gifts for Japanese Learners: Kanji & JLPT | KleepLabs',
  desc='Funny gifts for Japanese learners: kanji, particles, keigo and JLPT jokes, plus konbini, onsen and rush-hour designs for Japan fans. Designed in Tokyo.',
  h1='Funny Gifts for People Learning Japanese (and Japan Lovers)',
  intro='Every Japanese learner knows the feeling: N1 dreams, N5 reality (expert-level hopes, beginner-level results). These Tokyo-designed jokes laugh with the learner, from “Wa? Ga? Yes.” to “Final Boss Keigo”, plus a few for anyone who has survived a rush-hour train.',
  jump=False,
  groups=[
   ('For Japanese learners', 'Just starting? Try {Studying Japanese} or {I Know 47 Kanji}. Advanced? {Final Boss Keigo}.',
    ['Studying Japanese', 'Japanese Level', 'Japanese Particles', 'Nihongo Jouzu', 'In Japanese Class', 'Final Boss Keigo', 'I Know 47 Kanji', 'My Kanji Progress']),
   ('For Japan travelers and fans', None,
    ['Sumimasen', 'Konbini Is My Love Language', 'Came for Temples', 'Rush Hour Survivor', 'Japan Trip Rules', 'Japan, Even the Toilets']),
  ],
  faq=[
   ('What is a good gift for someone learning Japanese?',
    'A joke about kanji, particles or the JLPT shows you know what they are going through, and reads as a compliment to the effort. For someone sitting the JLPT (held in July and December in Japan; once a year in some countries), it also makes a good-luck gift.'),
   ('Do I need to know Japanese to give these?',
    'No. N5 is the beginner level of the Japanese-Language Proficiency Test (JLPT) and N1 the hardest. “Nihongo jouzu” (<span lang="ja">日本語上手</span>, “your Japanese is so good”) is the compliment learners hear after saying a single word.'),
   ('How is the Japanese written on the designs?',
    'Most learner designs show the Japanese itself in kana or kanji, such as <span lang="ja">すみません</span>, <span lang="ja">日本語上手</span> and <span lang="ja">敬語</span>, with an English line beside it. Romaji in the titles uses simple keyboard spelling (arigatou, jouzu). Spot a mistake? Write to <a href="mailto:%s">%s</a> and we will fix the design.' % (CONTACT, CONTACT)),
   ('Is there anything for someone who just visited Japan?',
    'Yes: {Konbini Is My Love Language}, {Came for Temples}, {Rush Hour Survivor} and {Japan Trip Rules} are travel memories, not study jokes.'),
  ],
  foot='KleepLabs is not affiliated with the JLPT.'),
}
GUIDE_ORDER = ['retirement-gifts', 'in-law-gifts', 'japanese-learner-gifts']

CSS = ('<style>.crumb{font-size:.85rem;color:var(--muted);margin:0 0 6px}.crumb a{color:inherit}'
       '.jump{display:flex;gap:8px;overflow-x:auto;scrollbar-width:none;margin:0 0 16px;padding-bottom:2px}.jump::-webkit-scrollbar{display:none}'
       '.jump a{flex:0 0 auto;display:inline-flex;align-items:center;min-height:44px;padding:0 14px;border:1px solid #d8ccba;border-radius:999px;text-decoration:none;color:var(--ink);font-size:.9rem;white-space:nowrap}'
       '.grp{margin:26px 0 10px}.grp+.gnote{margin:-4px 0 12px;color:var(--muted);font-size:.92rem}.gnote a,.faq a{color:inherit}'
       '.faq{margin-top:34px}.faq h3{font-size:1.02rem;margin:18px 0 4px}.faq p{margin:0 0 6px;max-width:62ch}'
       '.guides{margin:28px 0 6px;display:flex;flex-wrap:wrap;gap:8px;align-items:center}.guides a{display:inline-flex;align-items:center;min-height:44px;padding:0 14px;border:1px solid #d8ccba;border-radius:999px;text-decoration:none;color:var(--ink)}'
       '.card .anc{position:absolute;top:-90px}.card{position:relative}.fnote{font-size:.85rem;color:var(--muted);margin-top:18px}'
       '.gguide{margin:-6px 0 14px;font-size:.95rem}.gguide a{font-weight:600;color:inherit}</style>')


def cards_by_key(fam):
    out = {}
    for m in re.finditer(r'<article class="card" id="(w\d+)" data-r="([a-z]+)".*?</article>', fam, re.S):
        a = m.group(0)
        t = html.unescape(re.search(r'<h3 class="q">([^<]*)</h3>', a).group(1))
        out.setdefault(m.group(2), []).append((t, a))
    return out


def prep_card(t, a, theme_word, jp=False):
    for o, n in TITLE_FIX.items():
        if t.startswith(o):
            a = a.replace(esc(o), esc(n)).replace(o, n); t = t.replace(o, n)
    s = slug(t.split(' – ')[0])
    # TeePublic first when present
    tp = re.search(r'<a class="alt-link" href="([^"]+)"[^>]*data-umami-event-store="TeePublic">or on TeePublic</a>', a)
    rb = re.search(r'<a class="btn" href="([^"]+)"[^>]*data-umami-event-store="Redbubble">Shop on Redbubble</a>', a)
    if tp and rb:
        btp, brb = tp.group(0), rb.group(0)
        new_btn = (btp.replace('class="alt-link"', 'class="btn"').replace('>or on TeePublic<', '>Shop on TeePublic<')
                   .replace('aria-label="or on TeePublic:', 'aria-label="Shop on TeePublic:'))
        new_alt = (brb.replace('class="btn"', 'class="alt-link"').replace('>Shop on Redbubble<', '>or on Redbubble<')
                   .replace('aria-label="Shop on Redbubble:', 'aria-label="or on Redbubble:'))
        a = a.replace(brb, '\0RB\0').replace(btp, new_alt).replace('\0RB\0', new_btn)
        # image link follows the primary store
        a = re.sub(r'(<a class="art" href=")[^"]+("[^>]*data-umami-event-store=")Redbubble(")',
                   lambda m: m.group(1) + tp.group(1) + m.group(2) + 'TeePublic' + m.group(3), a, count=1)
    # alt text: joke + theme
    def alt_fix(m):
        v = m.group(1)
        if theme_word.lower() not in v.lower():
            v = v + ', ' + theme_word
        if jp and 'Jouzu' in v and '日本語上手' not in v:
            v = v.replace('Nihongo Jouzu', 'Nihongo Jouzu (日本語上手)')
        return 'alt="%s"' % v
    a = re.sub(r'alt="([^"]+)"', alt_fix, a, count=1)
    a = a.replace('<div class="meta">', '<span class="anc" id="%s"></span><div class="meta">' % s, 1)
    return t, s, a


def link_names(text, idx):
    def rep(m):
        name = m.group(1)
        for t, s in idx:
            if t.startswith(name) or name in t:
                return '<a href="#%s">%s</a>' % (s, esc(name))
        raise SystemExit('FAQ name not found: ' + name)
    return re.sub(r'\{([^}]+)\}', rep, text)


def build(fam, cards, name, P):
    tw = {'retirement': 'funny retirement gift', 'inlaws': 'funny in-law gift', 'japan': 'gift for Japanese learners'}[P['key']]
    items = [prep_card(t, a, tw, P['key'] == 'japan') for t, a in cards[P['key']]]
    idx = [(t, s) for t, s, _ in items]
    url = SITE + '/' + name
    head, rest = fam.split('<main id="main">', 1)
    tail = rest.split('</main>', 1)[1]
    for a, b in [(r'<title>[^<]*</title>', '<title>%s</title>' % esc(P['title'])),
                 (r'<meta name="description" content="[^"]*">', '<meta name="description" content="%s">' % esc(P['desc'])),
                 (r'<link rel="canonical" href="[^"]*">', '<link rel="canonical" href="%s">' % url),
                 (r'<meta property="og:url" content="[^"]*">', '<meta property="og:url" content="%s">' % url),
                 (r'<meta property="og:title" content="[^"]*">', '<meta property="og:title" content="%s">' % esc(P['title'])),
                 (r'<meta property="og:description" content="[^"]*">', '<meta property="og:description" content="%s">' % esc(P['desc']))]:
        head = re.sub(a, lambda m, b=b: b, head, count=1)
    ld = {"@context": "https://schema.org", "@graph": [
        {"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Home", "item": SITE + '/'},
            {"@type": "ListItem", "position": 2, "name": "Family & hobby gifts", "item": SITE + '/family-gifts'},
            {"@type": "ListItem", "position": 3, "name": P['crumb'], "item": url}]},
        {"@type": "CollectionPage", "@id": url + '#page', "url": url, "name": P['h1'], "description": P['desc'],
         "isPartOf": {"@id": SITE + '/#site'}, "publisher": {"@id": SITE + '/#org'},
         "mainEntity": {"@type": "ItemList", "numberOfItems": len(items),
                        "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": t, "url": url + '#' + s}
                                            for i, (t, s) in enumerate(idx)]}}]}
    head = head.replace('</head>', '<script type="application/ld+json">%s</script>\n%s\n</head>' % (json.dumps(ld, ensure_ascii=False), CSS), 1)
    m = ['<section id="%s-page">' % P['key'],
         '<p class="crumb"><a href="/">Home</a> › <a href="/family-gifts">Family &amp; hobby gifts</a> › %s</p>' % esc(P['crumb']),
         '<p class="kick">Gift guide</p><h1 class="h2">%s</h1>' % esc(P['h1']),
         '<p class="intro sub">%s</p>' % esc(P['intro'])]
    if P['jump']:
        m.append('<nav class="jump" aria-label="Jump to a profession">' + ''.join(
            '<a href="#%s">%s</a>' % (s, esc(re.sub(r'^Retired ', '', t.split(' – ')[0]))) for t, s in idx) + '</nav>')
    by = {t: a for t, s, a in items}
    used = set()
    if P['groups']:
        for g, note, names in P['groups']:
            sel = []
            for nm in names:
                hit = [t for t in by if (t.startswith(nm) or nm in t) and t not in used]
                if not hit: raise SystemExit('group design not found: ' + nm)
                used.add(hit[0]); sel.append(by[hit[0]])
            m.append('<h2 class="grp">%s <span class="sc">(%d)</span></h2>' % (esc(g), len(sel)))
            if note: m.append('<p class="gnote">%s</p>' % link_names(esc(note).replace('&quot;', '"'), idx))
            m.append('<div class="grid">' + ''.join(sel) + '</div>')
        left = [t for t in by if t not in used]
        if left: raise SystemExit('designs not placed in a group: %s' % left)
    else:
        m.append('<h2 class="vh">%s designs</h2><div class="grid">' % esc(P['crumb']) + ''.join(a for _, _, a in items) + '</div>')
    m.append('<section class="faq" aria-labelledby="faqh"><h2 id="faqh" class="h3">Gift questions</h2>' + ''.join(
        '<h3>%s</h3><p>%s</p>' % (esc(q), link_names(ans, idx)) for q, ans in P['faq']) + '</section>')
    others = [n for n in GUIDE_ORDER if n != name]
    m.append('<p class="guides"><strong>More gift themes:</strong> ' + ''.join(
        '<a href="/%s">%s</a>' % (n, esc(PAGES[n]['crumb'])) for n in others) +
        '<a href="/family-gifts">All family &amp; hobby gifts</a></p>')
    if P.get('foot'): m.append('<p class="fnote">%s</p>' % esc(P['foot']))
    m.append('</section>')
    page = head + '<main id="main">' + ''.join(m) + '</main>' + tail
    page = page.replace('class=on aria-current=page', 'class=on', 1)
    wr(name + '.html', page)
    return len(items)


GUIDE_LINE = ('<p class="gguide">Gift guides: <a href="/retirement-gifts">Retirement gifts</a> · '
              '<a href="/in-law-gifts">In-law gifts</a> · <a href="/japanese-learner-gifts">Japanese learner gifts</a></p>')
FOOT_LINKS = ('<br>Gift guides: <a href="/retirement-gifts">Retirement</a> · <a href="/in-law-gifts">In-laws</a> · '
              '<a href="/japanese-learner-gifts">Japanese learners</a>')


def patch_site():
    # family page: guide links under the intro + title fix
    f = rd('family-gifts.html')
    f = re.sub(r'<p class="gguide">.*?</p>', '', f)
    f = f.replace('<div class="chips" role="group" aria-label="Filter family gifts">', GUIDE_LINE + '<div class="chips" role="group" aria-label="Filter family gifts">', 1)
    for o, n in TITLE_FIX.items(): f = f.replace(o, n)
    f = f.replace('<style>', '<style>.gguide{margin:-6px 0 14px;font-size:.95rem}.gguide a{font-weight:600;color:inherit}', 1) if '.gguide{' not in f else f
    wr('family-gifts.html', f)
    # home page: guide links after the family shelf's see-all link
    h = rd('index.html')
    h = re.sub(r'<p class="gguide">.*?</p>', '', h)
    mm = re.search(r'(See all \d+ family and hobby gift designs.*?</p>)', h, re.S)
    if mm:
        h = h.replace(mm.group(1), mm.group(1) + GUIDE_LINE, 1)
        if '.gguide{' not in h:
            h = h.replace('<style>', '<style>.gguide{margin:6px 0 14px;font-size:.95rem}.gguide a{font-weight:600;color:inherit}', 1)
        wr('index.html', h)
    else:
        print('WARN: home shelf link not found')
    # footer links on every page
    for p in os.listdir('.'):
        if p.endswith('.html'):
            s = rd(p)
            if '<footer>' in s and 'Gift guides: <a href="/retirement-gifts">Retirement</a>' not in s:
                s = re.sub(r'(<footer>.*?)(</footer>)', lambda m: m.group(1) + FOOT_LINKS + m.group(2), s, count=1, flags=re.S)
                wr(p, s)
    # search index title fix
    if os.path.exists('search.json'):
        j = rd('search.json')
        for o, n in TITLE_FIX.items(): j = j.replace(o, n)
        wr('search.json', j)
    # sitemap
    sm = rd('sitemap.xml')
    for n in GUIDE_ORDER:
        loc = '<loc>%s/%s</loc>' % (SITE, n)
        if loc not in sm:
            sm = sm.replace('</urlset>', '<url>%s</url>\n</urlset>' % loc)
    wr('sitemap.xml', sm)


if __name__ == '__main__':
    fam = rd('family-gifts.html')
    cards = cards_by_key(fam)
    for n in GUIDE_ORDER:
        print(n, build(fam, cards, n, PAGES[n]), 'designs')
    patch_site()
