/* KleepLabs favourites: a heart on each design, saved only in this browser.
   Each tap is counted in Umami ("heart" event) without personal data. */
(function () {
  var KEY = 'klFav';
  function load() { try { return JSON.parse(localStorage.getItem(KEY) || '[]') || []; } catch (e) { return []; } }
  function save(a) { try { localStorage.setItem(KEY, JSON.stringify(a)); return true; } catch (e) { return false; } }
  function track(id, act) { try { if (window.umami) umami.track('heart', { design: id, action: act, page: location.pathname }); } catch (e) {} }
  var favs = load();
  function has(id) { for (var i = 0; i < favs.length; i++) if (favs[i].id === id) return true; return false; }

  var css = '.card{position:relative}.meta{position:relative}.meta>.q{padding-right:36px}.fav{position:absolute;top:4px;right:2px;z-index:2;width:40px;height:40px;border-radius:50%;border:0;' +
    'background:transparent;box-shadow:none;display:flex;align-items:center;justify-content:center;cursor:pointer;padding:0;color:#b5563a}' +
    '.fav svg{width:22px;height:22px}.fav[aria-pressed="true"] path{fill:#b5563a}.fav:focus-visible{outline:3px solid #2a221b;outline-offset:2px}' +
    '.fav.pop{animation:favpop .3s ease}@keyframes favpop{50%{transform:scale(1.25)}}' +
    '.nfav{padding:0 12px!important;gap:4px}header .nfav{position:absolute;top:10px;right:10px;z-index:5;display:inline-flex;align-items:center;min-height:40px;border-radius:999px;background:rgba(255,255,255,.94);box-shadow:0 1px 6px rgba(0,0,0,.2);color:#b5563a;text-decoration:none}header .nfav.on{background:#2a221b;color:#fff}header{position:relative}.nfav .fc{font-size:.8rem;font-weight:600}.nfav .fc:empty{display:none}' +
    '.favtoast{position:fixed;left:50%;bottom:22px;transform:translateX(-50%);background:#2a221b;color:#fff;padding:10px 16px;border-radius:999px;font-size:.9rem;z-index:50;opacity:0;transition:opacity .2s;pointer-events:none}' +
    '.favtoast.on{opacity:1}.favtoast a{color:#fff}' +
    '#favlist .grid{margin-top:8px}.favempty{color:#7a6a58}';
  var st = document.createElement('style'); st.textContent = css; document.head.appendChild(st);

  var heart = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 20.5s-7.5-4.6-9.3-9.1C1.5 8.3 3.4 5 6.7 5c2 0 3.4 1.1 4.3 2.5C11.9 6.1 13.3 5 15.3 5c3.3 0 5.2 3.3 4 6.4-1.8 4.5-9.3 9.1-9.3 9.1z" fill="none" stroke="currentColor" stroke-width="2" stroke-linejoin="round"/></svg>';

  function count() {
    var els = document.querySelectorAll('.nfav .fc');
    for (var i = 0; i < els.length; i++) els[i].textContent = favs.length ? String(favs.length) : '';
  }
  var toastT;
  function toast(msg) {
    var t = document.querySelector('.favtoast');
    if (!t) { t = document.createElement('div'); t.className = 'favtoast'; t.setAttribute('role', 'status'); t.setAttribute('aria-live', 'polite'); document.body.appendChild(t); }
    t.innerHTML = msg; t.classList.add('on'); clearTimeout(toastT); toastT = setTimeout(function () { t.classList.remove('on'); }, 2200);
  }

  function info(card) {
    var art = card.querySelector('a.art'), img = card.querySelector('img'), btn = card.querySelector('.vb:not([hidden]) a.btn') || card.querySelector('a.btn');
    var id = (art && art.getAttribute('data-umami-event-design')) || card.id || '';
    var q = card.querySelector('.q'), a = card.querySelector('.a, .vn');
    return {
      id: id,
      t: q ? q.textContent : (img ? img.alt : ''),
      d: a ? a.textContent : '',
      i: img ? (img.currentSrc || img.src) : '',
      alt: img ? img.alt : '',
      h: btn ? btn.href : (art ? art.href : ''),
      s: btn ? (btn.getAttribute('data-umami-event-store') || btn.textContent.replace(/^.* on /, '')) : '',
      p: location.pathname + (card.id ? '#' + card.id : '')
    };
  }

  function setBtn(b, on, name) {
    b.setAttribute('aria-pressed', on ? 'true' : 'false');
    b.setAttribute('aria-label', (on ? 'Remove from favourites: ' : 'Add to favourites: ') + name);
  }

  function addHeart(card) {
    if (card.querySelector('.fav')) return;
    var d = info(card); if (!d.id) return;
    var b = document.createElement('button'); b.type = 'button'; b.className = 'fav'; b.innerHTML = heart; b.setAttribute('data-id', d.id);
    setBtn(b, has(d.id), d.t || d.alt);
    b.addEventListener('click', function (ev) {
      ev.preventDefault(); ev.stopPropagation();
      var cur = info(card), id = b.getAttribute('data-id');
      if (has(id)) {
        favs = favs.filter(function (x) { return x.id !== id; }); track(id, 'remove');
        toast('Removed from your favourites');
      } else {
        cur.id = id; favs.unshift(cur); track(id, 'add');
        toast('Saved to your <a href="/favourites">favourites</a> ♥');
      }
      if (!save(favs)) toast('Your browser does not allow saving favourites here');
      var all = document.querySelectorAll('.fav[data-id="' + id + '"]');
      for (var i = 0; i < all.length; i++) setBtn(all[i], has(id), cur.t || cur.alt);
      b.classList.remove('pop'); void b.offsetWidth; b.classList.add('pop');
      count(); if (document.getElementById('favlist')) render();
    });
    (card.querySelector('.meta') || card).appendChild(b);
  }

  function scan() { var c = document.querySelectorAll('article.card'); for (var i = 0; i < c.length; i++) addHeart(c[i]); }

  function navLink() {
    var nav = document.querySelector('header#top') || document.querySelector('nav[aria-label="Sections"]');
    if (!nav || document.querySelector('.nfav')) return;
    var a = document.createElement('a'); a.href = '/favourites'; a.className = 'nfav';
    a.setAttribute('aria-label', 'My favourites');
    if (location.pathname.replace(/\.html$/, '') === '/favourites') { a.className += ' on'; a.setAttribute('aria-current', 'page'); }
    a.innerHTML = heart.replace('<svg ', '<svg width="20" height="20" ') + '<span class="fc"></span>';
    nav.appendChild(a); count();
  }

  function esc(s) { return String(s || '').replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }
  function render() {
    var box = document.getElementById('favlist'); if (!box) return;
    if (!favs.length) { box.innerHTML = '<p class="favempty">No favourites yet. Tap the ♡ on any design to keep it here.</p>'; return; }
    var h = '<p class="count">' + favs.length + (favs.length === 1 ? ' design' : ' designs') + ' saved on this device.</p><div class="grid">';
    favs.forEach(function (f) {
      h += '<article class="card" data-fid="' + esc(f.id) + '"><a class="art" href="' + esc(f.h) + '" target="_blank" rel="noopener" tabindex="-1" aria-hidden="true" data-umami-event="shop-click" data-umami-event-design="' + esc(f.id) + '" data-umami-event-via="favourites">' +
        '<img src="' + esc(f.i) + '" alt="' + esc(f.alt) + '" loading="lazy" width="600" height="760"></a><div class="meta"><h3 class="q">' + esc(f.t) + '</h3>' +
        (f.d ? '<p class="a">' + esc(f.d) + '</p>' : '') + '<div class="btns"><a class="btn" href="' + esc(f.h) + '" target="_blank" rel="noopener" data-umami-event="shop-click" data-umami-event-design="' + esc(f.id) + '" data-umami-event-via="favourites">Shop' + (f.s ? ' on ' + esc(f.s) : '') + '</a>' +
        '<a class="alt-link" href="' + esc(f.p) + '">See it on the site</a></div></div></article>';
    });
    box.innerHTML = h + '</div>';
    var cards = box.querySelectorAll('article.card');
    for (var i = 0; i < cards.length; i++) {
      var c = cards[i], a = c.querySelector('a.art'); a.setAttribute('data-umami-event-design', c.getAttribute('data-fid')); addHeart(c);
    }
  }

  function init() {
    navLink(); scan(); render();
    var mo = new MutationObserver(function (m) { for (var i = 0; i < m.length; i++) if (m[i].addedNodes.length) { scan(); break; } });
    mo.observe(document.body, { childList: true, subtree: true });
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init); else init();
})();
