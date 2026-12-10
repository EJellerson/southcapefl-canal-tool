/* swflimmobilier.com blog shell: the French site's header and footer around Soline's French GHL blog (blog home at
   /blog, posts at /post/<slug>), a breadcrumb, the blog's own labels in French, and a light clean-up of markdown left
   as plain text.
   Source file: build_fr.py fills in the header and footer from home.html and writes blog.js. */
(function () {
  var d = document;
  var HEADER = __HEADER__;
  var FOOTER = __FOOTER__;
  var BLOG = '/blog';

  /* labels GHL's blog template writes in English */
  var LABELS = {
    'Read more': 'Lire la suite',
    'Read More': 'Lire la suite',
    'Previous': 'Précédent',
    'Next': 'Suivant',
    'Back to top': 'Haut de page',
    'Back to Blog': 'Retour au blog',
    'Recent Posts': 'Articles récents',
    'Categories': 'Catégories',
    'No posts found': 'Aucun article trouvé'
  };
  var MONTHS = { January: 'janvier', February: 'février', March: 'mars', April: 'avril', May: 'mai', June: 'juin',
    July: 'juillet', August: 'août', September: 'septembre', October: 'octobre', November: 'novembre', December: 'décembre' };

  function each(list, fn) { Array.prototype.forEach.call(list, fn); }
  function esc(s) { return String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;'); }
  function path() { return location.pathname.replace(/\/+$/, '') || '/'; }

  function shell() {
    if (d.getElementById('sw-blog-top')) return;
    d.documentElement.setAttribute('lang', 'fr');
    var top = d.createElement('div');
    top.id = 'sw-blog-top'; top.className = 'sw sw-fr'; top.setAttribute('lang', 'fr'); top.innerHTML = HEADER;
    d.body.insertBefore(top, d.body.firstChild);
    var nav = top.querySelector('.sw-nav'), btn = top.querySelector('.sw-menu-btn');
    each(top.querySelectorAll('a[href="' + BLOG + '"]'), function (a) { a.setAttribute('aria-current', 'page'); });
    if (nav && btn) {
      btn.addEventListener('click', function () {
        var open = nav.classList.toggle('sw-menu-open');
        btn.setAttribute('aria-expanded', open ? 'true' : 'false');
      });
      each(nav.querySelectorAll('.sw-mpanel a'), function (a) {
        a.addEventListener('click', function () { nav.classList.remove('sw-menu-open'); btn.setAttribute('aria-expanded', 'false'); });
      });
    }
  }

  /* the footer comes from the head code's copy of this script (see the end): it sits below the blog,
     where nobody sees it arrive */
  function footer() {
    if (d.getElementById('sw-blog-foot')) return;
    var foot = d.createElement('div');
    foot.id = 'sw-blog-foot'; foot.className = 'sw sw-fr'; foot.setAttribute('lang', 'fr'); foot.innerHTML = FOOTER;
    d.body.appendChild(foot);
  }

  /* breadcrumb under the header: Accueil > Blog > post title, with the same trail as structured data */
  function crumbs() {
    var top = d.getElementById('sw-blog-top');
    if (!top) return;
    var p = path(), items = [{ name: 'Accueil', url: '/' }];
    if (p.indexOf('/post/') === 0) {
      var h = d.querySelector('#__nuxt h1');
      var title = (h && h.textContent.trim()) || d.title.replace(/\s*\|[^|]*$/, '');
      items.push({ name: 'Blog', url: BLOG });
      if (title) items.push({ name: title });
    } else if (p === BLOG) {
      items.push({ name: 'Blog' });
    } else {
      items.push({ name: 'Blog', url: BLOG });
    }
    var key = JSON.stringify(items);
    var box = d.getElementById('sw-crumbs');
    if (box && box.getAttribute('data-k') === key) return;
    if (!box) {
      box = d.createElement('nav');
      box.id = 'sw-crumbs'; box.className = 'sw sw-fr'; box.setAttribute('aria-label', 'Fil d’Ariane');
      top.parentNode.insertBefore(box, top.nextSibling);
    }
    box.setAttribute('data-k', key);
    box.innerHTML = '<div class="sw-wrap"><ol class="sw-crumbs-list">' + items.map(function (it) {
      return it.url ? '<li><a href="' + it.url + '">' + esc(it.name) + '</a></li>'
                    : '<li><span aria-current="page">' + esc(it.name) + '</span></li>';
    }).join('') + '</ol></div>';
    var ld = d.getElementById('sw-crumbs-ld');
    if (!ld) { ld = d.createElement('script'); ld.type = 'application/ld+json'; ld.id = 'sw-crumbs-ld'; d.head.appendChild(ld); }
    ld.textContent = JSON.stringify({ '@context': 'https://schema.org', '@type': 'BreadcrumbList',
      itemListElement: items.map(function (it, i) {
        return { '@type': 'ListItem', position: i + 1, name: it.name, item: location.origin + (it.url || p) };
      }) });
  }

  /* blog home only: a heading and a line on what the blog covers (GHL's blog home template has neither) */
  function intro() {
    var crumbs = d.getElementById('sw-crumbs');
    if (path() !== BLOG || !crumbs || d.getElementById('sw-blog-intro')) return;
    var box = d.createElement('div');
    box.id = 'sw-blog-intro'; box.className = 'sw sw-fr';
    box.innerHTML = '<section class="sw-blog-intro"><div class="sw-wrap">' +
      '<h1 class="sw-h1">Le blog immobilier du Sud-Ouest de la Floride</h1>' +
      '<p class="sw-lead" style="margin-top: 18px">Des guides en français pour acheter ou vendre au bord de l’eau à ' +
      'Naples, Marco Island, Bonita Springs, Fort Myers et Cape Coral : assurance et inondations, copropriétés, prix, ' +
      'quartiers et démarches pour les acheteurs étrangers.</p>' +
      '<p class="sw-blog-empty-note">Les premiers articles arrivent bientôt.</p>' +
      '</div></section>';
    crumbs.parentNode.insertBefore(box, crumbs.nextSibling);
  }

  /* blog home with no posts yet: hide GHL's empty pagination and show the note instead */
  function empty() {
    var root = d.getElementById('__nuxt');
    var none = path() === BLOG && !!root && !root.querySelector('a[href*="/post/"]');
    d.documentElement.classList.toggle('sw-blog-is-empty', none);
  }

  /* the blog template's own words, and its English dates ("December 04, 2026" becomes "4 décembre 2026") */
  function labels() {
    var root = d.getElementById('__nuxt');
    if (!root) return;
    var walker = d.createTreeWalker(root, NodeFilter.SHOW_TEXT, null), n, hits = [];
    while ((n = walker.nextNode())) {
      if (n.parentNode && /^(SCRIPT|STYLE)$/.test(n.parentNode.nodeName)) continue;
      if (n.parentNode && n.parentNode.closest && n.parentNode.closest('#blogPostContent, .c-blog-content')) continue;
      hits.push(n);
    }
    hits.forEach(function (t) {
      var s = t.nodeValue, k = s.trim();
      if (LABELS[k]) { t.nodeValue = s.replace(k, LABELS[k]); return; }
      var m = k.match(/^(January|February|March|April|May|June|July|August|September|October|November|December) (\d{1,2}), (\d{4})$/);
      if (m) { t.nodeValue = s.replace(k, (+m[2]) + ' ' + MONTHS[m[1]] + ' ' + m[3]); return; }
      if (/^Published on:/.test(k)) t.nodeValue = s.replace('Published on:', 'Publié le');
    });
  }

  function tidy() {
    d.documentElement.setAttribute('lang', 'fr');
    crumbs();
    intro();
    empty();
    labels();
    /* the blog's search box has no label of its own */
    each(d.querySelectorAll('input.searchBar'), function (i) {
      if (!i.getAttribute('aria-label')) i.setAttribute('aria-label', 'Rechercher dans le blog');
      if (/search/i.test(i.getAttribute('placeholder') || '')) i.setAttribute('placeholder', 'Rechercher');
    });
    /* posts saved without a publish date show "Invalid Date" under the title */
    each(d.querySelectorAll('.c-blog-content span, .c-blog-content p, .c-blog-content div'), function (e) {
      if (!e.children.length && e.textContent.trim() === 'Invalid Date') e.style.display = 'none';
    });
    /* card excerpts: drop markdown heading marks and emphasis stars */
    each(d.querySelectorAll('.blog-description'), function (p) {
      var t = p.textContent, c = t.replace(/^\s*#{1,6}\s+/, '').replace(/\*\*([^*]+)\*\*/g, '$1').replace(/(^|\s)\*([^*\s][^*]*?)\*(?=[\s.,;:!?)]|$)/g, '$1$2');
      if (c !== t) p.textContent = c;
    });
    /* post body: render leftover markdown links, bold and italics */
    each(d.querySelectorAll('.c-blog-content p, .c-blog-content li'), function (p) {
      if (p.children.length) return;
      var t = p.textContent;
      if (!/\]\(https?:|\*\*|(^|\s)\*[^*\s]/.test(t)) return;
      p.innerHTML = esc(t)
        .replace(/\[([^\]]+)\]\((https?:\/\/[^\s)]+)\)/g, '<a href="$2" rel="noopener">$1</a>')
        .replace(/\*\*([^*]+)\*\*/g, '<strong>$1</strong>')
        .replace(/(^|\s|\()\*([^*\s][^*]*?)\*(?=[\s.,;:!?)]|$)/g, '$1<em>$2</em>');
    });
  }

  function start() {
    /* GHL sets lang="en" on the page as it starts; this copy runs after that, so the page is French again */
    d.documentElement.setAttribute('lang', 'fr');
    shell();
    footer();
    crumbs();
    intro();
    /* let the blog finish loading before touching its content, then follow page changes */
    setTimeout(tidy, 600);
    var root = d.getElementById('__nuxt');
    if (root && 'MutationObserver' in window) {
      var t;
      new MutationObserver(function () { clearTimeout(t); t = setTimeout(tidy, 250); })
        .observe(root, { childList: true, subtree: true });
    }
  }
  /* This script runs twice on a blog page. The copy at the top of the page itself (blog-top.html, in a Custom
     Code element on the blog's Blog Home and Blog Post pages) runs while the page is still loading: it puts
     the header, the breadcrumb and the blog home's heading in place before anything is drawn. The copy in the blog's head code, which
     GHL adds once the page is drawn, finds them there and does the rest: the footer, then the clean-up once the
     blog has loaded. */
  if (d.readyState !== 'loading') start();
  else if (d.body) { shell(); crumbs(); intro(); }
  else d.addEventListener('DOMContentLoaded', start);
})();
