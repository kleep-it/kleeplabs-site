"""Home page design count = the count the other hubs show (panel r5, 27 Dec 2026)."""
import re,os
os.chdir(os.path.join(os.path.dirname(__file__),'..'))
n=re.search(r'<b>(\d+) designs</b>',open('quotes.html',encoding='utf-8').read()).group(1)
s=open('index.html',encoding='utf-8').read()
s=re.sub(r'<b>\d+ designs</b>',f'<b>{n} designs</b>',s); s=re.sub(r'(\d+) designs\.">',f'{n} designs.">',s)
open('index.html','w',encoding='utf-8').write(s); l=open('llms.txt',encoding='utf-8').read(); d=len([f for f in os.listdir('d') if f.endswith('.html')])
l=re.sub(r'\(\d+ pages, all listed',f'({d} pages, all listed',l); open('llms.txt','w',encoding='utf-8').write(l)
print('home count',n,'| llms pages',d)
