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

import unicodedata
def slug(t):
    t = unicodedata.normalize('NFKD', html.unescape(t)).encode('ascii', 'ignore').decode().lower().replace('&', 'and')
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
PAGES.update({
 'ballet-gifts': dict(
  key='ballet', crumb='Ballet gifts',
  title='Funny Ballet Gifts for Dancers & Ballet Parents | KleepLabs',
  desc='Funny ballet gifts for dancers, ballet moms and dads, recital grandparents and ballet teachers. Illustrated shirts and stickers on TeePublic and Redbubble.',
  h1='Funny Ballet Gifts for Dancers and Their Biggest Fans',
  intro='Ballet life runs on buns, barres and very long recitals. These retro designs are for the dancer who always has to stretch, the parent holding the hairpins and the grandparents already crying in the front row.',
  jump=False,
  groups=[
   ('For the dancer', 'Stretching, barre and coffee, in that order.', ["I Can't, I Have to Stretch", 'Coffee First', 'Pointe Taken', 'Plié Now', "I Can't, I Have a Barre Lesson", 'Ballet Life', 'Adult Ballerina', 'Adult Ballet', 'Ballet Is the Best Workout']),
   ('For ballet parents and grandparents', 'For the bun experts, drivers and front-row criers.', ['Ballet Recital', 'Ballet Mom Definition', 'Ballet Dad', 'Ballet Grandma', 'Ballet Grandpa']),
   ('For little dancers', 'Each product page shows which sizes are offered.', ['Tutu Cute to Care', 'Little Ballerina']),
   ('For the ballet teacher and Nutcracker season', 'For the teacher who runs the barre, and everyone who survives Nutcracker season.', ['Ballet Teacher', 'Nutcracker Season Survivor']),
  ],
  extra='Also for dancers: <a href="/sports-gifts#figure-skating">Figure Skating – Ballet with Knives</a>, on the sports page.',
  faq=[
   ('What is a good gift for a ballet dancer?', 'A joke about their real routine: {I Can\'t, I Have to Stretch}, {Coffee First, Then First Position} or {Pointe Taken}.'),
   ('What can I give a ballet mom or dad?', 'A design about the backstage job, such as {Ballet Mom Definition} or {Ballet Dad}.'),
   ('Is there a matching gift for ballet grandparents?', 'Yes: {Ballet Grandma} and {Ballet Grandpa} both read “Front Row Seat, Tissues Ready”, so they work as a pair.'),
   ('What is a good recital gift?', '{Ballet Recital – 3 Hours of Show for 4 Minutes of My Dancer} for the family in the audience. For young dancers, {Tutu Cute to Care} or {Little Ballerina, Big Dreams}; each product page shows which sizes are offered.'),
  ]),
 'sports-gifts': dict(
  key='sports', crumb='Sports gifts',
  title='Funny Sports Gifts for Hockey & Soccer Parents | KleepLabs',
  desc='Funny gifts for soccer and ice hockey parents, rugby and pickleball players, golfers, skiers and sailors. Shirts and stickers on TeePublic and Redbubble.',
  h1='Funny Sports Gifts for Players, Fans and Sideline Parents',
  intro='Every sport has its running joke: the offside rule nobody understands, the ice rink that became a second home, the golf round that is four hours of hope. These retro designs put that joke on a shirt.',
  jump=False, gjump='Jump to a sport',
  groups=[
   ('Soccer', 'For the parent who yells offside anyway.', ['Soccer Dad', 'Soccer Mom', "It's Called Football"], 'Soccer'),
   ('Ice hockey and skating', 'For rink parents and the hockey-versus-skating debate.', ['Hockey Mom', 'Hockey Dad', 'Hockey – Figure Skating', 'Figure Skating'], 'Ice hockey and skating'),
   ('Rugby', 'Hard hits, warm hearts.', ['Rugby – Football for People', 'Rugby – 80 Minutes'], 'Rugby'),
   ('Racket sports and golf', 'For new knees and old swings.', ['Pickleball', 'Padel', 'Golf'], 'Racket sports and golf'),
   ('Cycling', 'For riders who plan the route around the café.', ['Cyclist'], 'Cycling'),
   ('On the snow and the water', 'Lift lines, calm days and one very fast walrus.', ['Skiers Sit on Lifts', 'Sail Power', "Real Sailors Don't Need an Engine", 'Why Wait for Wind'], 'Snow and water'),
  ],
  extra='More for dancers: <a href="/ballet-gifts">Ballet gifts</a>, from ballet moms to Nutcracker season.',
  faq=[
   ('What is a funny gift for a soccer or hockey parent?', '{Soccer Mom} or {Soccer Dad} for the parent who yells “offside” anyway; {Hockey Mom} or {Hockey Dad} for the ones who live at the rink.'),
   ('Is there a gift for someone who switched sports?', 'Yes: {Pickleball} is for tennis players whose knees asked for a change, and {Padel} for those who prefer company.'),
   ('Which designs suit a friendly rivalry?', 'Hockey versus figure skating ({Hockey – Figure Skating with Consequences}, {Figure Skating – Ballet with Knives}), sailors versus motorboats ({Real Sailors Don\'t Need an Engine}, {Why Wait for Wind}), skiers versus snowboarders ({Skiers Sit on Lifts}) and soccer versus “football” ({It\'s Called Football}).'),
   ('Is there something for golfers and skiers?', '{Golf, Four Hours of Hope, One Good Shot} for the weekend golfer, and {Skiers Sit on Lifts, Not on the Snow} for the skier who has opinions about snowboarders.'),
  ]),
 'beer-gifts': dict(
  key='beer', crumb='Beer gifts',
  title='Funny Beer Gifts for Craft Beer Lovers & Dads | KleepLabs',
  desc='Funny gifts for beer lovers: craft beer tasting jokes, Belgian beer, a dad-to-be shirt and cheers in 8 languages. On TeePublic and Redbubble.',
  h1='Funny Gifts for Beer Lovers and Craft Beer Fans',
  intro='For the friend who swirls, sniffs and judges every glass, and the one who just wants a cold beer with a good dog nearby. These retro designs joke about tasting notes, Belgian beer and the in-laws’ long visit.',
  subintro='Beer-themed gifts, meant for adults of legal drinking age.',
  jump=False,
  groups=[
   ('For craft beer fans', 'For the swirl, the sniff and the verdict.', ['Craft Beer', 'Tasting Notes', 'Beer Recipe', 'Belgian Beer', 'Pale Ale']),
   ('For dads and family', 'More in-law jokes on the <a href="/in-law-gifts">in-law gifts</a> page.', ['Will Trade Dad Jokes', 'Dad-to-Be', 'Beer – Because the In-Laws']),
   ('For travelers and easy weekends', 'More European humor on the <a href="/funny-european-gifts">European gifts</a> page.', ['I Can Say Cheers', 'Weekend Plan']),
   ('For brewers, pubs and lazy days', 'Homebrewing, the after-match pint, stout by the fire and a day on the lake.', ['Homebrewer', 'Rugby and Beer', 'Stout and Proud', 'Fishing – Mostly']),
  ],
  faq=[
   ('What is a good gift for a craft beer lover?', 'A joke about how they taste beer, such as {Craft Beer} or {Tasting Notes}, or about brewing, such as {Beer Recipe}.'),
   ('Is there a beer gift for a dad-to-be?', '{Dad-to-Be – I\'m Drinking for Two} jokes that the father drinks for both while the baby is on the way. {Will Trade Dad Jokes for Beer} is for the years after.'),
   ('Why can’t I find these designs in store search?', 'We mark our alcohol designs as mature content on both stores, so store search can hide them unless mature content is switched on. The buttons on this page go straight to each design.'),
   ('Who prints and ships the order?', 'TeePublic or Redbubble, whichever you choose. They handle payment, printing, shipping and returns.'),
  ],
  foot='Beer-themed gifts are meant for adults of legal drinking age.'),
 'funny-european-gifts': dict(
  key='europe', crumb='European gifts',
  title='Funny European Gifts: French, Italian & More | KleepLabs',
  desc='Funny European gifts: French cheese and grumbling, Italian nonnas, German punctuality, Spanish dinner times, Dutch honesty. On TeePublic and Redbubble.',
  h1='Funny Gifts About French, Italian and Other European Habits',
  intro='Every country has a habit its neighbors tease it about, and its own people laugh at it loudest. These retro designs celebrate French cheese, Italian grandmas, German punctuality, Spanish dinner at 10, Dutch honesty and the British “sorry”.',
  jump=False, gjump='Jump to a country',
  groups=[
   ('France', 'Apéro: the French pre-dinner drink and nibbles.', ['Je Râle', 'Apéro Definition', "Doctor's Orders", 'In Fromage We Trust', 'Bonjour First', 'French Uniform', 'French Fast Food'], 'France'),
   ('Italy', 'Second helpings are not optional.', ['Ananas Sulla Pizza', 'Italian Grandma', 'Italian Hand Gestures'], 'Italy'),
   ('Germany, Spain, the Netherlands and Britain', 'Early trains, late dinners, honest opinions and polite apologies.', ['German Time', 'Spanish Time', 'Dutch', 'British Sorry', 'Tea First'], 'Germany, Spain, NL, UK'),
  ],
  faq=[
   ('Will a French or Italian friend find these funny?', 'That’s the idea: each is a joke people in that country already make about themselves, written with affection.'),
   ('What is a good gift for someone moving to France?', '{Bonjour First, Always}, the first rule of every French shop, or {Je Râle Donc Je Suis}, roughly “I complain, therefore I am”.'),
   ('Is there a gift for an Italian family?', '{Italian Grandma} for the nonna who feeds everyone, and {Ananas Sulla Pizza? No.} for anyone who has watched an Italian react to pineapple on pizza.'),
   ('Which designs use another language?', '{Je Râle Donc Je Suis}, {Apéro Definition} and {Bonjour First, Always} use French words, {In Fromage We Trust} mixes French and English, and {Ananas Sulla Pizza? No.} is Italian.'),
  ]),
})
ALT_TR = {}  # alt text already carries the translations
GUIDE_ORDER = ['retirement-gifts', 'in-law-gifts', 'japanese-learner-gifts', 'ballet-gifts', 'sports-gifts', 'beer-gifts', 'funny-european-gifts']

CSS = ('<style>.crumb{font-size:.85rem;color:var(--muted);margin:0 0 6px}.crumb a{color:inherit}'
       '.jump{display:flex;gap:8px;overflow-x:auto;scrollbar-width:none;margin:0 0 16px;padding-bottom:2px}.jump::-webkit-scrollbar{display:none}'
       '.jump a{flex:0 0 auto;display:inline-flex;align-items:center;min-height:44px;padding:0 14px;border:1px solid #d8ccba;border-radius:999px;text-decoration:none;color:var(--ink);font-size:.9rem;white-space:nowrap}'
       '.grp{margin:26px 0 10px}.grp+.gnote{margin:-4px 0 12px;color:var(--muted);font-size:.92rem}.gnote a,.faq a{color:inherit}'
       '.faq{margin-top:34px}.faq h3{font-size:1.02rem;margin:18px 0 4px}.faq p{margin:0 0 6px;max-width:62ch}'
       '.guides{margin:28px 0 6px;display:flex;flex-wrap:wrap;gap:8px;align-items:center}.guides a.cur{background:var(--ink);color:var(--bg)}.guides a{display:inline-flex;align-items:center;min-height:44px;padding:0 14px;border:1px solid #d8ccba;border-radius:999px;text-decoration:none;color:var(--ink)}'
       '.card .anc{position:absolute;top:-90px}.card{position:relative}.fnote{font-size:.85rem;color:var(--muted);margin-top:18px}'
       '.gguide{margin:-6px 0 14px;font-size:.95rem}.gguide a{font-weight:600;color:inherit}</style>')


def cards_by_key(fam):
    out = {}
    for m in re.finditer(r'<article class="card" id="(w\d+)" data-r="([a-z]+)".*?</article>', fam, re.S):
        a = m.group(0)
        t = html.unescape(re.search(r'<h3 class="q">([^<]*)</h3>', a).group(1))
        sub = re.search(r'<p class="a">([^<]*)</p>', a)
        if sub and sub.group(1).strip(): t = t + ' – ' + html.unescape(sub.group(1))
        out.setdefault(m.group(2), []).append((t, a))
    return out


USED_ANC = set()
TP_FIRST = False


def prep_card(t, a, theme_word, jp=False):
    for o, n in TITLE_FIX.items():
        if t.startswith(o):
            a = a.replace(esc(o), esc(n)).replace(o, n); t = t.replace(o, n)
    s = slug(t.split(' – ')[0])
    if s in USED_ANC: s = slug(t)[:60].rstrip('-')
    USED_ANC.add(s)
    # TeePublic first when present (off since 24 Dec 2026: Luc wants Redbubble first everywhere)
    tp = re.search(r'<a class="alt-link" href="([^"]+)"[^>]*data-umami-event-store="TeePublic">or on TeePublic</a>', a)
    rb = re.search(r'<a class="btn" href="([^"]+)"[^>]*data-umami-event-store="Redbubble">Shop on Redbubble</a>', a)
    if TP_FIRST and tp and rb:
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
        for k, tr in ALT_TR.items():
            if k in v and tr not in v: v = v.replace(k, '%s (%s)' % (k, tr), 1)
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
    tw = {'retirement': 'funny retirement gift', 'inlaws': 'funny in-law gift', 'japan': 'gift for Japanese learners',
          'ballet': 'funny ballet gift', 'sports': 'funny sports gift', 'beer': 'funny beer gift', 'europe': 'funny European gift'}[P['key']]
    USED_ANC.clear()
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
    if P.get('subintro'): m.append('<p class="gnote">%s</p>' % esc(P['subintro']))
    if P.get('gjump') and P['groups']:
        m.append('<nav class="jump" aria-label="%s">' % esc(P['gjump']) + ''.join(
            '<a href="#g-%s">%s</a>' % (slug(g[0]), esc(g[3] if len(g) > 3 else g[0])) for g in P['groups']) + '</nav>')
    if P['jump']:
        m.append('<nav class="jump" aria-label="Jump to a profession">' + ''.join(
            '<a href="#%s">%s</a>' % (s, esc(re.sub(r'^Retired ', '', t.split(' – ')[0]))) for t, s in idx) + '</nav>')
    by = {t: a for t, s, a in items}
    used = set()
    if P['groups']:
        for grp in P['groups']:
            g, note, names = grp[0], grp[1], grp[2]
            sel = []
            for nm in names:
                hit = [t for t in by if (t.startswith(nm) or nm in t) and t not in used]
                if not hit: raise SystemExit('group design not found: ' + nm)
                used.add(hit[0]); sel.append(by[hit[0]])
            m.append('<h2 class="grp" id="g-%s">%s <span class="sc">(%d)</span></h2>' % (slug(g), esc(g), len(sel)))
            if note: m.append('<p class="gnote">%s</p>' % link_names(note if '<a ' in note else esc(note).replace('&quot;', '"'), idx))
            m.append('<div class="grid">' + ''.join(sel) + '</div>')
        left = [t for t in by if t not in used]
        if left: raise SystemExit('designs not placed in a group: %s' % left)
        if P.get('extra'): m.append('<p class="gnote">%s</p>' % P['extra'])
    else:
        m.append('<h2 class="vh">%s designs</h2><div class="grid">' % esc(P['crumb']) + ''.join(a for _, _, a in items) + '</div>')
    m.append('<section class="faq" aria-labelledby="faqh"><h2 id="faqh" class="h3">Gift questions</h2>' + ''.join(
        '<h3>%s</h3><p>%s</p>' % (esc(q), link_names(ans, idx)) for q, ans in P['faq']) + '</section>')
    m.append('<p class="guides"><strong>Gift guides:</strong> ' + ''.join(
        ('<a href="/%s" aria-current="page" class="cur">%s</a>' if n == name else '<a href="/%s">%s</a>') % (n, esc(PAGES[n]['crumb'])) for n in GUIDE_ORDER) +
        '<a href="/family-gifts">All family &amp; hobby gifts</a></p>')
    if P.get('foot'): m.append('<p class="fnote">%s</p>' % esc(P['foot']))
    m.append('</section>')
    page = head + '<main id="main">' + ''.join(m) + '</main>' + tail
    page = page.replace('class=on aria-current=page', 'class=on', 1)
    wr(name + '.html', page)
    return len(items)


SHORT = {'retirement-gifts': 'Retirement', 'in-law-gifts': 'In-laws', 'japanese-learner-gifts': 'Japanese learners',
         'ballet-gifts': 'Ballet', 'sports-gifts': 'Sports', 'beer-gifts': 'Beer', 'funny-european-gifts': 'Europe'}
GUIDE_LINE = '<p class="gguide">Gift guides: ' + ' · '.join('<a href="/%s">%s</a>' % (n, esc(PAGES[n]['crumb'])) for n in GUIDE_ORDER) + '</p>'
FOOT_LINKS = '<span class="fguides"><br>Gift guides: ' + ' · '.join('<a href="/%s">%s</a>' % (n, SHORT[n]) for n in GUIDE_ORDER) + '</span>'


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
            if '<footer>' in s:
                s = re.sub(r'<span class="fguides">.*?</span>', '', s, flags=re.S)
                s = re.sub(r'<br>Gift guides: <a href="/retirement-gifts">Retirement</a>.*?Japanese learners</a>', '', s, flags=re.S)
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
