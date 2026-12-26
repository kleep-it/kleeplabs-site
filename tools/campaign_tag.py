"""Panel change D (26 Dec 2026): tag shop-click events with the visit's utm_campaign.
Idempotent: inserts one small script after the Umami tag on every page."""
import glob,re
TAG='<script id="kcamp">'
JS=TAG+"""(function(){try{var q=new URLSearchParams(location.search),c=q.get('utm_campaign'),s=q.get('utm_source');if(c){sessionStorage.setItem('kc',c);if(s)sessionStorage.setItem('ks',s)}c=sessionStorage.getItem('kc');s=sessionStorage.getItem('ks');if(!c)return;function t(){document.querySelectorAll('[data-umami-event="shop-click"]').forEach(function(a){a.setAttribute('data-umami-event-campaign',c);if(s)a.setAttribute('data-umami-event-source',s)})}if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',t);else t();var r=0;new MutationObserver(function(){if(!r){r=1;requestAnimationFrame(function(){r=0;t()})}}).observe(document.documentElement,{childList:true,subtree:true})}catch(e){}})();</script>"""
n=0
for f in glob.glob('*.html')+glob.glob('d/*.html'):
    s=open(f,encoding='utf-8').read()
    if 'cloud.umami.is/script.js' not in s: continue
    s2=re.sub(r'<script id="kcamp">.*?</script>','',s,flags=re.S)
    s2=re.sub(r'(<script defer src="https://cloud\.umami\.is/script\.js"[^>]*></script>)',lambda m:m.group(1)+JS,s2,count=1)
    if s2!=s: open(f,'w',encoding='utf-8').write(s2); n+=1
print('campaign tag on',n,'pages')
