#!/usr/bin/env python3
"""Give every sitemap URL its real last-changed date (27 Dec 2026).

Runs last in build.sh. For each <loc>, hashes the page file; if the hash changed
since the previous build, lastmod = today, otherwise the stored date is kept.
State lives in tools/lastmod_state.json (committed). First run seeds dates from git:
design pages get the date they were first added, other pages their last commit date.
"""
import hashlib, json, os, re, subprocess, datetime

os.chdir(os.path.join(os.path.dirname(__file__), '..'))
SITE = 'https://kleeplabs.com'
TODAY = datetime.date.today().isoformat()
STATE = 'tools/lastmod_state.json'


def page_file(loc):
    p = loc[len(SITE):].strip('/')
    if not p:
        return 'index.html'
    return p if p.endswith('.html') else p + '.html'


def git_date(f, first=False):
    args = ['git', 'log', '--format=%cs', '--', f]
    if first:
        args.insert(2, '--diff-filter=A')
    out = subprocess.run(args, capture_output=True, text=True).stdout.split()
    if not out:
        return TODAY
    return out[-1] if first else out[0]


state = json.load(open(STATE)) if os.path.exists(STATE) else {}
seed = not state
sm = open('sitemap.xml', encoding='utf-8').read()
new_state, changed = {}, 0


def fix(m):
    global changed
    loc = m.group(1)
    f = page_file(loc)
    if not os.path.exists(f):
        return m.group(0)
    body = open(f, encoding='utf-8').read()
    # the 'More like this' strip reshuffles whenever designs are added: not a real change
    body = re.sub(r'<section class="more">.*?</section>', '', body, flags=re.S)
    # template CSS/JS changes are not content changes
    body = re.sub(r'<(style|script)\b.*?</\1>', '', body, flags=re.S)
    h = hashlib.sha1(body.encode()).hexdigest()
    old = state.get(loc)
    if old and old[0] == h:
        date = old[1]
    elif seed:
        dirty = subprocess.run(['git', 'diff', '--quiet', '--', f]).returncode != 0
        date = TODAY if (dirty and not f.startswith('d/')) else git_date(f, first=f.startswith('d/'))
    else:
        date = TODAY
        changed += 1
    new_state[loc] = [h, date]
    return f'<loc>{loc}</loc><lastmod>{date}</lastmod>'


sm = re.sub(r'<loc>(https://kleeplabs\.com[^<]*)</loc><lastmod>[^<]*</lastmod>', fix, sm)
open('sitemap.xml', 'w', encoding='utf-8').write(sm)
json.dump(new_state, open(STATE, 'w'), indent=0, sort_keys=True)
print(f'lastmod: {len(new_state)} urls, {changed} changed today' + (' (seeded from git)' if seed else ''))
