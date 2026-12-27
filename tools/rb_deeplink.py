"""Redbubble buttons that open the black Classic T-shirt page instead of the generic artwork page.
Used for the January ad test, campaign A (Luc OK 27 Dec 2026): the same landing as campaign B.
Add a work id -> product path here to deep-link more designs."""
import os,glob
os.chdir(os.path.join(os.path.dirname(__file__),'..'))
DEEP={
 '186680327':'/i/t-shirt/London-Squirrel-in-the-Bearskin-Travel-Humor-Retro-Poster-by-KleepLabs/186680327/lrcw',
 '186680318':'/i/t-shirt/Venice-Pigeon-Captain-Gondola-Travel-Humor-Retro-Poster-by-KleepLabs/186680318/lrcw',
}
n=0
for f in glob.glob('*.html')+glob.glob('d/*.html')+glob.glob('parts/*.html'):
    s=open(f,encoding='utf-8').read(); t=s
    for i,pth in DEEP.items():
        t=t.replace(f'href="https://www.redbubble.com/shop/ap/{i}"',f'href="https://www.redbubble.com{pth}"')
    if t!=s: open(f,'w',encoding='utf-8').write(t); n+=1
print('rb deep links:',len(DEEP),'designs,',n,'files')
