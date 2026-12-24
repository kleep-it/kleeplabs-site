#!/usr/bin/env python3
"""Lighter travel pages (panel round 2, item E).

split   : travel-posters*.html keep their first 24 cards in the HTML; the other cards go to
          parts/<page>.html and load on demand (Show more, a chip, the picker, the search, or a
          pin to a card that is further down). Run LAST in the build.
unsplit : put the cards back into the pages. Run FIRST in the build, so every other script sees
          the full pages.
Usage: python3 tools/split_pages.py split|unsplit
"""
import glob, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
KEEP = 24
CARD = re.compile(r'<article class="card city"[^>]*>.*?</article>', re.S)
GRID = re.compile(r'(<h2 class="vh">All travel posters</h2><div class="grid">)(.*?)(</div><p class="more store">)', re.S)
MARK = '<!--split-->'
AZ_MARK, AZ_END = '<!--az-->', '<!--/az-->'
AZCSS = '<style id="azcss">.az{margin:18px 0;font-size:.88rem;color:#5c4f42}.az summary{cursor:pointer;font-weight:600;min-height:40px;display:flex;align-items:center}.az a{color:var(--ink)}</style>'


def loader(part, total):
    return (MARK + '<script id="lazyrest">(function(){var U="' + part + '",T=' + str(total) + ',K=' + str(KEEP) +
            ',done=false,busy=null,sec=document.getElementById("travel-posters");if(!sec)return;'
            'function load(){if(done)return Promise.resolve();if(busy)return busy;var mb=sec.querySelector(".more24");if(mb){mb.textContent="Loading…";mb.setAttribute("aria-busy","true")}busy=fetch(U).then(function(r){return r.text()}).then(function(h){if(mb)mb.removeAttribute("aria-busy");'
            'sec.querySelector(".grid").insertAdjacentHTML("beforeend",h);done=true}).catch(function(){busy=null;if(mb){mb.removeAttribute("aria-busy");mb.textContent="Could not load more \u2013 tap to try again"}});return busy}'
            'function fix(){if(done||sec.__f)return;var ct=sec.querySelector(".count .cnt")||sec.querySelector(".count");'
            'if(ct)ct.textContent="Showing "+K+" of "+T+" travel posters";var mb=sec.querySelector(".more24");if(!mb){mb=document.createElement("button");'
            'mb.type="button";mb.className="more24";sec.querySelector(".grid").insertAdjacentElement("afterend",mb)}'
            'mb.textContent="Show 24 more ("+(T-K)+" left)";mb.hidden=false}fix();'
            'document.addEventListener("click",function(e){if(done)return;var t=e.target.closest&&e.target.closest("#travel-posters .chips button,#travel-posters .more24");'
            'if(!t)return;e.preventDefault();e.stopImmediatePropagation();load().then(function(){t.click()})},true);'
            'document.addEventListener("change",function(e){if(done)return;var t=e.target.closest&&e.target.closest("#travel-posters .pickrow select");'
            'if(!t)return;e.stopImmediatePropagation();load().then(function(){t.dispatchEvent(new Event("change",{bubbles:true}))})},true);'
            'function hash(){var h=location.hash.slice(1);if(done||!h)return;if(/^w\\d+$|^x\\d+$/.test(h)&&!document.getElementById(h)&&!document.getElementById("w"+h.slice(1))||/^posters-/.test(h))'
            'load().then(function(){window.dispatchEvent(new HashChangeEvent("hashchange"))})}'
            'window.addEventListener("hashchange",hash);hash();'
            'var q=document.querySelector(".srch input");if(q)q.addEventListener("focus",load,{once:true})})();</script>')


def split():
    os.makedirs('parts', exist_ok=True)
    for f in sorted(glob.glob('travel-posters*.html')):
        s = open(f, encoding='utf-8').read()
        if MARK in s: continue
        m = GRID.search(s)
        if not m: print('no grid', f); continue
        cards = CARD.findall(m.group(2))
        if len(cards) <= KEEP + 6: continue
        rest = m.group(2)
        head = ''.join(cards[:KEEP])
        assert CARD.sub('', rest).strip() == '', f
        part = 'parts/' + f
        open(part, 'w', encoding='utf-8').write(''.join(cards[KEEP:]))
        az = sorted({(re.sub(r'<[^>]+>', '', re.search(r'<h3 class="q">(.*?)</h3>', c, re.S).group(1)).strip(),
                      re.search(r'src="img/d/([^".?]+)\.webp', c).group(1)) for c in cards}, key=lambda x: x[0].lower())
        seen, links = set(), []
        for name, slug in az:
            if name in seen: continue
            seen.add(name); links.append(f'<a href="d/{slug}">{name}</a>')
        azh = (f'<details class="az"><summary>All {len(links)} places, A–Z</summary><p>' + ' · '.join(links) + '</p></details>')
        s = s[:m.start(2)] + head + s[m.end(2):]
        s = s.replace('</div><p class="more store">', '</div>' + AZ_MARK + azh + AZ_END + '<p class="more store">', 1)
        s = s.replace('</body>', loader(part, len(cards)) + '</body>', 1)
        if 'id="azcss"' not in s: s = s.replace('</head>', AZCSS + '</head>', 1)
        open(f, 'w', encoding='utf-8').write(s)
        print(f'{f}: {KEEP} of {len(cards)} cards inline, {len(s)//1024} KB')


def unsplit():
    for f in sorted(glob.glob('travel-posters*.html')):
        s = open(f, encoding='utf-8').read()
        if MARK not in s: continue
        part = 'parts/' + f
        rest = open(part, encoding='utf-8').read()
        s = re.sub(re.escape(AZ_MARK) + r'.*?' + re.escape(AZ_END), '', s, flags=re.S)
        m = GRID.search(s)
        s = s[:m.end(2)] + rest + s[m.end(2):]
        s = re.sub(re.escape(MARK) + r'<script id="lazyrest">.*?</script>', '', s, flags=re.S)
        s = re.sub(re.escape(AZ_MARK) + r'.*?' + re.escape(AZ_END), '', s, flags=re.S)
        open(f, 'w', encoding='utf-8').write(s)
        print('unsplit', f)


{'split': split, 'unsplit': unsplit}[sys.argv[1]]()
