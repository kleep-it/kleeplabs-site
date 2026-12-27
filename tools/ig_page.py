"""kleeplabs.com/ig: Instagram bio-link page listing the current social plan's designs (panel change E, 26 Dec 2026).
Reads /home/claude/social/jan/plan.json if present, else keeps the existing ig.html."""
import json,re,html,os
PLAN='/home/claude/social/jan/plan.json'
if not os.path.exists(PLAN): raise SystemExit('ig: no plan, kept')
d=json.load(open(PLAN)); byn={p['n']:p for p in d['pins']}
order=[g['pin'] for g in sorted(d['ig'],key=lambda g:-g['n'])]
order+= [n for n in sorted(byn) if n not in order]
shell=open('family-gifts.html',encoding='utf-8').read()
i=shell.find('<main'); j=shell.find('</main>')+7
head,foot=shell[:i],shell[j:]
head=re.sub(r'<title>.*?</title>','<title>From our Instagram | KleepLabs</title>',head,flags=re.S)
head=re.sub(r'<meta name="description" content="[^"]*"','<meta name="description" content="The KleepLabs designs from our Instagram posts: illustrated quote T-shirts, stickers and mugs."',head)
head=re.sub(r'<link rel="canonical" href="[^"]*"','<link rel="canonical" href="https://kleeplabs.com/ig"',head)
head=re.sub(r'<meta property="og:url" content="[^"]*"','<meta property="og:url" content="https://kleeplabs.com/ig"',head)
head=re.sub(r'<meta property="og:title" content="[^"]*"','<meta property="og:title" content="From our Instagram | KleepLabs"',head)
if 'name="robots"' not in head: head=head.replace('<meta charset="utf-8">','<meta charset="utf-8"><meta name="robots" content="noindex,follow">',1)
head=re.sub(r'<script type="application/ld\+json">.*?</script>','',head,flags=re.S)
# /ig is not the family page: no current section in the menu (panel r5)
head=head.replace('class=on aria-current=page ','')
head=re.sub(r'<meta property="og:description" content="[^"]*"','<meta property="og:description" content="The KleepLabs designs from our Instagram posts: illustrated quote T-shirts, stickers and mugs."',head)
cards=[]
for n in order:
    p=byn[n]; f=f"d/{p['slug']}.html"
    if not os.path.exists(f): continue
    s=open(f,encoding='utf-8').read()
    img=re.search(r'og:image" content="https://kleeplabs\.com/([^"]+)',s).group(1)
    h1=html.unescape(re.sub('<[^>]+>','',re.search(r'<h1[^>]*>(.*?)</h1>',s,re.S).group(1))).strip()
    u=f"/d/{p['slug']}?utm_source=instagram&amp;utm_medium=social&amp;utm_campaign={d['campaign']}_ig"
    cards.append(f'<li><a href="{u}" data-umami-event="ig-card" data-umami-event-design="{p["slug"][:60]}"><img src="/{img}" alt="" loading="lazy" width="400" height="480"><span>{html.escape(h1)}</span></a></li>')
main=('<main id="main"><section id="ig"><p class="kick">From our Instagram</p><h1 class="h2">The designs from our posts</h1>'
 '<p class="intro sub">Tap a design to see it on a T-shirt, sticker or mug. Every design opens on its own page with the Redbubble button.</p>'
 '<style>#ig ul{list-style:none;padding:0;display:grid;grid-template-columns:repeat(auto-fill,minmax(160px,1fr));gap:14px}#ig li a{display:block;text-decoration:none;color:inherit}#ig img{width:100%;height:auto;border-radius:8px;background:#1c1b1e}#ig li span{display:block;font-size:.9rem;margin-top:6px;line-height:1.3}</style>'
 '<ul>'+''.join(cards)+'</ul></section></main>')
open('ig.html','w',encoding='utf-8').write(head+main+foot)
print('ig page:',len(cards),'designs')
