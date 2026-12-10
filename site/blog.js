/* South Cape Florida blog shell: the site's menu and footer around Soline's GHL blog,
   plus a light clean-up of markdown that the posting tool left as plain text. */
(function () {
  var d = document;
  var NAV = "<header class=\"cl-nav\">\n    <div class=\"cl-wrap cl-nav-in\">\n      <a href=\"/\" class=\"cl-brand\" aria-label=\"Soline Jellerson, South Cape Florida, home\">\n        <svg width=\"36\" height=\"36\" viewBox=\"0 0 24 24\" fill=\"none\" stroke=\"currentColor\" stroke-width=\"1.6\" stroke-linecap=\"round\" stroke-linejoin=\"round\" aria-hidden=\"true\"><path d=\"M3 7c3 -2 6 -2 9 0s6 2 9 0\"></path><path d=\"M3 12c3 -2 6 -2 9 0s6 2 9 0\"></path><path d=\"M3 17c3 -2 6 -2 9 0s6 2 9 0\"></path></svg>\n        <span style=\"display: flex; flex-direction: column; line-height: 1.15\">\n          <span style=\"font-family: 'Raleway', sans-serif; font-weight: 600; font-size: 20px; letter-spacing: -0.01em\">Soline Jellerson</span>\n          <span style=\"font-size: 11px; font-weight: 700; letter-spacing: .14em; text-transform: uppercase\">South Cape Florida</span>\n        </span>\n      </a>\n      <nav class=\"cl-links\" aria-label=\"Main\">\n        <a href=\"/#homes\">Listings</a>\n        <a href=\"/#fit\">Buying</a>\n        <a href=\"/#sell\">Selling</a>\n        <a href=\"/southwest-florida-real-estate\">Blog</a>\n        <a href=\"/#about\">About</a>\n        <a href=\"https://swflimmobilier.com/\" lang=\"fr\" hreflang=\"fr\">Français</a>\n      </nav>\n      <a href=\"/#contact\" class=\"cl-btn cl-navcta\" style=\"height: 46px; padding: 0 18px; background: #0B6E7F; color: #FFFFFF\">Talk to Soline</a>\n      <button type=\"button\" class=\"cl-menu-btn\" aria-label=\"Menu\" aria-expanded=\"false\"><svg width=\"22\" height=\"22\" viewBox=\"0 0 24 24\" fill=\"none\" stroke=\"currentColor\" stroke-width=\"2\" stroke-linecap=\"round\" aria-hidden=\"true\"><path d=\"M4 6l16 0\"></path><path d=\"M4 12l16 0\"></path><path d=\"M4 18l16 0\"></path></svg></button>\n    </div>\n    <div class=\"cl-wrap\">\n      <div class=\"cl-mpanel\">\n        <a href=\"/#homes\">Listings</a>\n        <a href=\"/#fit\">Buying</a>\n        <a href=\"/open-water\">Boat-time map</a>\n        <a href=\"/#sell\">Selling</a>\n        <a href=\"/southwest-florida-real-estate\">Blog</a>\n        <a href=\"/#about\">About</a>\n        <a href=\"/#contact\">Talk to Soline</a>\n        <a href=\"https://swflimmobilier.com/\" lang=\"fr\" hreflang=\"fr\">Français</a>\n      </div>\n    </div>\n  </header>";
  var FOOT = "<footer class=\"cl-dark\" style=\"padding: 72px 0 40px; background: #0F2730\">\n    <div class=\"cl-wrap\">\n      <div class=\"cl-foot\">\n        <div>\n          <p style=\"font-family: 'Raleway', sans-serif; font-size: 22px; font-weight: 600\">Soline Jellerson</p>\n          <p style=\"margin-top: 4px; font-size: 12px; font-weight: 700; letter-spacing: .14em; text-transform: uppercase; color: #C9D6DA\">South Cape Florida</p>\n          <p style=\"margin-top: 18px; color: #C9D6DA; font-size: 15px; max-width: 320px\">Helping buyers and sellers across Cape Coral, on the water and off it, in English or French.</p>\n        </div>\n        <div>\n          <p style=\"font-weight: 700; margin-bottom: 14px\">Explore</p>\n          <ul class=\"cl-flist\"><li><a href=\"/#homes\">Listings</a></li><li><a href=\"/#fit\">Buying</a></li><li><a href=\"/open-water\">Boat-time map</a></li><li><a href=\"/#sell\">Selling</a></li><li><a href=\"/southwest-florida-real-estate\">Blog</a></li><li><a href=\"/#about\">About</a></li></ul>\n        </div>\n        <div>\n          <p style=\"font-weight: 700; margin-bottom: 14px\">Contact</p>\n          <ul class=\"cl-flist\"><li><a href=\"tel:+12394129779\">(239) 412-9779</a></li><li><a href=\"mailto:soline.jellerson@gmail.com\">Email Soline</a></li><li><a href=\"https://swflimmobilier.com/\" lang=\"fr\" hreflang=\"fr\">Français</a></li></ul>\n        </div>\n        <div>\n          <p style=\"font-weight: 700; margin-bottom: 14px\">Legal</p>\n          <ul class=\"cl-flist\"><li><a href=\"/privacy\">Privacy</a></li><li><a href=\"/terms\">Terms</a></li><li><a href=\"/accessibility\">Accessibility</a></li></ul>\n        </div>\n      </div>\n      <div class=\"cl-legal\" style=\"margin-top: 56px; padding-top: 24px; border-top: 1px solid rgba(255,255,255,.14); display: flex; flex-wrap: wrap; gap: 12px 28px; align-items: center; font-size: 14px; color: #C9D6DA\">\n        <span>Soline Jellerson, REALTOR®, Premiere Plus Realty Co., (239) 412-9779, 3637 Del Prado Blvd S, Unit 201, Cape Coral, FL 33904</span>\n        <span style=\"display: inline-flex; align-items: center; gap: 8px\"><svg width=\"22\" height=\"22\" viewBox=\"0 0 24 24\" fill=\"none\" stroke=\"currentColor\" stroke-width=\"1.6\" stroke-linecap=\"round\" stroke-linejoin=\"round\" aria-hidden=\"true\"><path d=\"M3 11l9 -7l9 7\"></path><path d=\"M5 10v10h14v-10\"></path><path d=\"M9 13.5h6\"></path><path d=\"M9 16.5h6\"></path></svg>Equal Housing Opportunity</span>\n        <a href=\"https://deja-vu-marketing.com/\" style=\"margin-left: auto; font-size: 13px\">Site by Deja Vu Marketing</a>\n      </div>\n    </div>\n  </footer>";
  function each(list, fn) { Array.prototype.forEach.call(list, fn); }
  function esc(s) { return s.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;'); }

  function shell() {
    if (d.getElementById('scf-top')) return;
    var top = d.createElement('div');
    top.id = 'scf-top'; top.className = 'cl'; top.innerHTML = NAV;
    d.body.insertBefore(top, d.body.firstChild);
    var nav = top.querySelector('.cl-nav');
    if (!nav) return;
    nav.classList.add('is-solid');
    each(nav.querySelectorAll('a[href="/southwest-florida-real-estate"]'), function (a) { a.setAttribute('aria-current', 'page'); });
    var btn = nav.querySelector('.cl-menu-btn');
    if (btn) {
      btn.addEventListener('click', function () {
        var open = nav.classList.toggle('is-open');
        btn.setAttribute('aria-expanded', open ? 'true' : 'false');
      });
      each(nav.querySelectorAll('.cl-mpanel a'), function (a) {
        a.addEventListener('click', function () { nav.classList.remove('is-open'); btn.setAttribute('aria-expanded', 'false'); });
      });
    }
  }

  /* the footer comes from the head code's copy of this script (see the end): it sits below the blog,
     where nobody sees it arrive */
  function footer() {
    if (d.getElementById('scf-foot')) return;
    var foot = d.createElement('div');
    foot.id = 'scf-foot'; foot.className = 'cl'; foot.innerHTML = FOOT;
    d.body.appendChild(foot);
  }

  /* breadcrumb under the menu: Home > Blog > post title, so readers always have a plain way back */
  var BLOG = '/southwest-florida-real-estate';
  function crumbs() {
    var top = d.getElementById('scf-top');
    if (!top) return;
    var path = location.pathname.replace(/\/+$/, '') || '/';
    var items = [{ name: 'Home', url: '/' }];
    if (path.indexOf('/post/') === 0) {
      var h = d.querySelector('#__nuxt h1');
      var title = (h && h.textContent.trim()) || d.title.replace(/\s*\|[^|]*$/, '');
      items.push({ name: 'Blog', url: BLOG });
      if (title) items.push({ name: title });
    } else if (path === BLOG) {
      items.push({ name: 'Blog' });
    } else {
      items.push({ name: 'Blog', url: BLOG });
    }
    var key = JSON.stringify(items);
    var box = d.getElementById('scf-crumbs');
    if (box && box.getAttribute('data-k') === key) return;
    if (!box) {
      box = d.createElement('nav');
      box.id = 'scf-crumbs'; box.className = 'cl'; box.setAttribute('aria-label', 'Breadcrumb');
      top.parentNode.insertBefore(box, top.nextSibling);
    }
    box.setAttribute('data-k', key);
    box.innerHTML = '<div class="cl-wrap"><ol class="scf-crumbs-list">' + items.map(function (it) {
      return it.url ? '<li><a href="' + it.url + '">' + esc(it.name) + '</a></li>'
                    : '<li><span aria-current="page">' + esc(it.name) + '</span></li>';
    }).join('') + '</ol></div>';
    var ld = d.getElementById('scf-crumbs-ld');
    if (!ld) { ld = d.createElement('script'); ld.type = 'application/ld+json'; ld.id = 'scf-crumbs-ld'; d.head.appendChild(ld); }
    ld.textContent = JSON.stringify({ '@context': 'https://schema.org', '@type': 'BreadcrumbList',
      itemListElement: items.map(function (it, i) {
        return { '@type': 'ListItem', position: i + 1, name: it.name, item: location.origin + (it.url || path) };
      }) });
  }

  function tidy() {
    crumbs();
    /* the blog's search box has no label of its own */
    each(d.querySelectorAll('input.searchBar'), function (i) { if (!i.getAttribute('aria-label')) i.setAttribute('aria-label', 'Search the blog'); });
    /* the old site's header, wherever a blog page still has one */
    each(d.querySelectorAll('#__nuxt [id^="section-"]'), function (s) {
      if (s.querySelector('.nav-menu-body')) s.style.display = 'none';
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
    shell();
    footer();
    crumbs();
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
     the menu and the breadcrumb in place before anything is drawn. The copy in the blog's head code, which
     GHL adds once the page is drawn, finds them there and does the rest: the footer, then the clean-up once the
     blog has loaded. */
  if (d.readyState !== 'loading') start();
  else if (d.body) { shell(); crumbs(); }
  else d.addEventListener('DOMContentLoaded', start);
})();
