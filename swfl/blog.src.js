/* solinesellsswfl.com blog shell: the site's header and footer around Soline's GHL blog (blog home at /blog,
   posts at /post/<slug>), a breadcrumb, a light clean-up of markdown left as plain text, and on the blog home
   her guides grouped by topic.
   Source file: build_pages.py fills in the header and footer from home.html and writes blog.js. */
(function () {
  var d = document;
  var HEADER = __HEADER__;
  var FOOTER = __FOOTER__;
  var BLOG = '/blog';

  /* the 38 posts written before this site had its own blog, grouped by topic, newest first in each group. They
     moved here from southcapeflorida.com on Dec 15, 2026, except CAPE_ONLY, which stay there. fr/blog/build_blog.py
     reads this list (the French posts 01 to 38 are numbered in its order): keep its entries and their order. */
  var ARCHIVE = [
    ['Flood zones, insurance and storms', [
      ['how-swfl-buyers-can-evaluate-insurance-roof-age-wind-credits-and-deductibles-before-choosi', 'Insurance, roof age, wind credits and deductibles'],
      ['how-swfl-buyers-can-compare-flood-risk-elevation-and-post-ian-repairs-before-making-an-off', 'Comparing flood risk, elevation and post-Ian repairs'],
      ['wind-mitigation-and-roof-age-strategy-in-naples-bonita-springs-fort-myers-and-cape-coral-h', 'Wind mitigation, 4-point inspections and insurability'],
      ['flood-zones-insurance-in-naples-bonita-springs-fort-myers-and-cape-coral-2026-how-to-read', 'Flood zones and insurance: reading FEMA maps before you buy or sell'],
      ['flood-zones-and-storm-surge-reality-check-in-naples-bonita-springs-fort-myers-and-cape-cor', 'Flood zones and storm surge: a reality check'],
      ['wind-mitigation-and-roof-age-strategy-in-swfl-how-naples-bonita-springs-fort-myers-and-cap', 'Wind mitigation and roof age: lowering premiums with inspections and credits'],
      ['flood-zones-and-insurance-in-swfl-how-naples-bonita-springs-fort-myers-and-cape-coral-buye', 'Verifying FEMA maps, elevation certificates and real insurance quotes'],
      ['2026-hurricane-season-prep-for-swfl-homeowners-smart-budget-friendly-upgrades-that-lower-r', 'Hurricane season prep: budget-friendly upgrades that lower risk'],
      ['how-to-compare-hurricane-insurance-flood-zones-and-hoa-reserves-in-naples-bonita-springs-f', 'Hurricane insurance, flood zones and HOA reserves, compared']
    ]],
    ['HOAs, condos and monthly costs', [
      ['swfl-condo-buying-spot-assessment-risks-and-financing-hurdles-before-you-offer', 'Condo buying: assessment risks and financing hurdles'],
      ['buying-in-swfl-in-2026-budgeting-for-property-taxes-cdd-fees-and-utility-assessments', 'Budgeting for property taxes, CDD fees and utility assessments'],
      ['how-swfl-buyers-can-evaluate-hoa-financial-health-and-special-assessment-risk-in-2026', 'HOA financial health and special-assessment risk'],
      ['pricing-swfl-condos-realistically-in-2026-what-buyers-and-sellers-need-to-know', 'Pricing condos realistically'],
      ['seasonal-rental-restrictions-in-naples-bonita-springs-fort-myers-and-cape-coral-what-buyer', 'Seasonal rental restrictions, area by area'],
      ['septic-vs-sewer-in-naples-bonita-springs-fort-myers-and-cape-coral-what-youre-really-buyin', 'Septic vs. sewer: what you are really buying'],
      ['hoa-and-condo-special-assessments-in-naples-bonita-springs-fort-myers-and-cape-coral-red-f', 'HOA and condo special assessments: red flags'],
      ['condo-buying-in-swfl-in-2026-how-to-vet-association-financials-reserve-studies-and-special', 'Vetting condo association financials and reserve studies'],
      ['hoa-vs-cdd-fees-in-swfl-how-to-compare-true-monthly-costs-in-naples-bonita-springs-fort-my', 'HOA vs. CDD fees: comparing true monthly costs'],
      ['how-to-evaluate-hoa-and-condo-association-financial-health-in-swfl-before-you-buy-or-list', 'Evaluating an HOA or condo association before you buy or list']
    ]],
    ['Pricing and negotiating', [
      ['how-swfl-sellers-can-use-a-neighborhood-level-competing-listing-audit-to-price-and-market', 'Pricing with a neighborhood-level audit of competing listings'],
      ['negotiating-smart-in-swfl-repair-credits-closing-cost-concessions-and-rate-buydowns-in-202', 'Negotiating repair credits, closing costs and rate buydowns'],
      ['price-reduction-property-improvements-or-a-relaunch-a-swfl-sellers-guide-for-2026', 'Price cut, improvements or a relaunch? A seller’s guide'],
      ['buyer-concessions-in-swfls-slower-2026-market-how-to-ask-for-rate-buydowns-closing-cost-cr', 'Asking for buyer concessions in a slower market'],
      ['why-swfl-homes-are-taking-longer-to-sell-in-2026and-10-showing-readiness-fixes-that-help-y', 'Why homes take longer to sell, and 10 showing-readiness fixes'],
      ['seller-concessions-in-2026-swfl-how-naples-bonita-springs-fort-myers-and-cape-coral-buyers', 'Seller concessions without over-discounting'],
      ['swfl-price-cuts-in-2026-how-naples-bonita-springs-fort-myers-and-cape-coral-sellers-can-us', 'Price cuts: comps, concessions and list-price psychology'],
      ['naples-vs-bonita-springs-vs-fort-myers-vs-cape-coral-in-2026-how-to-read-days-on-market-pr', 'Naples vs. Bonita Springs vs. Fort Myers vs. Cape Coral: timing an offer'],
      ['buyer-friendly-swfl-in-2026-how-to-negotiate-price-cuts-seller-paid-closing-costs-and-rate', 'Negotiating price cuts and seller-paid closing costs'],
      ['how-to-use-higher-inventory-and-longer-days-on-market-in-swfl-to-negotiate-without-losing', 'Negotiating when homes sit longer']
    ]],
    ['Waterfront, inspections and new builds', [
      ['comparing-cape-coral-off-water-homes-boat-trailer-storage-ramp-access-and-costs', 'Cape Coral off-water homes: boat-trailer storage and ramps'],
      ['waterfront-buying-in-swfl-verify-the-seawall-dock-bridges-and-gulf-route-before-you-offer', 'Waterfront buying: the seawall, dock, bridges and Gulf route'],
      ['before-you-count-on-winter-rental-income-a-swfl-seasonal-home-buyers-checklist', 'Before you count on winter rental income: a checklist'],
      ['new-construction-vs-resale-in-naples-bonita-springs-fort-myers-and-cape-coral-how-to-compa', 'New construction vs. resale: incentives, fees and warranty gaps'],
      ['how-to-choose-the-right-inspection-addons-in-swfl-so-you-can-price-repairs-accurately', 'Choosing the right inspection add-ons'],
      ['how-to-spot-and-budget-for-seawall-dock-and-canal-dredging-maintenance-when-buying-or-sell', 'Budgeting for seawall, dock and canal dredging upkeep']
    ]],
    ['New places to know', [
      ['halcyon-residences-naples-what-this-new-luxury-address-signals-for-swfl-buyers-sellers-in', 'Halcyon Residences, Naples: what the new address signals'],
      ['bimini-square-on-cape-coral-parkway-what-a-new-mixed-use-hub-could-mean-for-home-values-wa', 'Bimini Square: what it could mean for nearby home values'],
      ['bimini-square-in-cape-coral-a-new-waterfront-hub-on-cape-coral-parkway', 'Bimini Square, a new waterfront hub on Cape Coral Parkway']
    ]]
  ];
  var CAPE_ONLY = ['comparing-cape-coral-off-water-homes-boat-trailer-storage-ramp-access-and-costs',
    'bimini-square-on-cape-coral-parkway-what-a-new-mixed-use-hub-could-mean-for-home-values-wa',
    'bimini-square-in-cape-coral-a-new-waterfront-hub-on-cape-coral-parkway'];

  /* later guides: a group named like one above adds to it, a new group goes first; a post listed here leaves
     its place in ARCHIVE */
  var MORE = [
    ['Areas and neighborhoods', [
      ['best-neighborhoods-in-naples-florida', 'The best neighborhoods in Naples'],
      ['best-neighborhoods-on-marco-island', 'The best neighborhoods on Marco Island'],
      ['a-perfect-day-on-fifth-avenue-south-naples', 'A perfect day on Fifth Avenue South'],
      ['halcyon-residences-naples-what-this-new-luxury-address-signals-for-swfl-buyers-sellers-in', 'Halcyon Residences, Naples: what the new address signals'],
      ['best-schools-in-naples-florida', 'The best schools in Naples'],
      ['fort-myers-schools-guide-for-families', 'Fort Myers schools: a guide for families']
    ]],
    ['Pricing and negotiating', [
      ['fort-myers-sellers-verify-your-enclosed-lanai-before-counting-it-as-living-area', 'Enclosed lanais: check before counting them as living area']
    ]]
  ];

  function topics() {
    var skip = {}, out = [], byName = {};
    CAPE_ONLY.forEach(function (x) { skip[x] = 1; });
    MORE.forEach(function (g) { g[1].forEach(function (p) { skip[p[0]] = 1; }); });
    ARCHIVE.forEach(function (g) {
      var items = g[1].filter(function (p) { return !skip[p[0]]; });
      byName[g[0]] = [g[0], items];
      out.push(byName[g[0]]);
    });
    MORE.slice().reverse().forEach(function (g) {
      if (byName[g[0]]) byName[g[0]][1] = byName[g[0]][1].concat(g[1]);
      else out.unshift([g[0], g[1]]);
    });
    return out.filter(function (g) { return g[1].length; });
  }

  function each(list, fn) { Array.prototype.forEach.call(list, fn); }
  function esc(s) { return String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;'); }
  function path() { return location.pathname.replace(/\/+$/, '') || '/'; }

  function shell() {
    if (d.getElementById('sw-blog-top')) return;
    var top = d.createElement('div');
    top.id = 'sw-blog-top'; top.className = 'sw'; top.innerHTML = HEADER;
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
    foot.id = 'sw-blog-foot'; foot.className = 'sw'; foot.innerHTML = FOOTER;
    d.body.appendChild(foot);
  }

  /* breadcrumb under the header: Home > Blog > post title, with the same trail as structured data */
  function crumbs() {
    var top = d.getElementById('sw-blog-top');
    if (!top) return;
    var p = path(), items = [{ name: 'Home', url: '/' }];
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
      box.id = 'sw-crumbs'; box.className = 'sw'; box.setAttribute('aria-label', 'Breadcrumb');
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
    box.id = 'sw-blog-intro'; box.className = 'sw';
    box.innerHTML = '<section class="sw-blog-intro"><div class="sw-wrap">' +
      '<h1 class="sw-h1">Southwest Florida waterfront blog</h1>' +
      '<p class="sw-lead" style="margin-top: 18px">Area comparisons and waterfront guides for Naples, Marco Island, ' +
      'Bonita Springs, Fort Myers and Sanibel.</p>' +
      '<p class="sw-blog-empty-note">New guides are on their way. Soline’s guides by topic are below.</p>' +
      '</div></section>';
    crumbs.parentNode.insertBefore(box, crumbs.nextSibling);
  }

  /* blog home with no posts yet: hide GHL's empty pagination and show the note instead */
  function empty() {
    var root = d.getElementById('__nuxt');
    var none = path() === BLOG && !!root && !root.querySelector('a[href*="/post/"]');
    d.documentElement.classList.toggle('sw-blog-is-empty', none);
  }

  /* blog home only: Soline's guides grouped by topic, below GHL's list of the newest posts */
  function archive() {
    var foot = d.getElementById('sw-blog-foot');
    if (path() !== BLOG || !foot || d.getElementById('sw-arch')) return;
    var cols = topics().map(function (g) {
      return '<div class="sw-arch-col"><h3>' + esc(g[0]) + '</h3><ul>' + g[1].map(function (p) {
        return '<li><a href="/post/' + p[0] + '">' + esc(p[1]) + '</a></li>';
      }).join('') + '</ul></div>';
    }).join('');
    var box = d.createElement('div');
    box.id = 'sw-arch'; box.className = 'sw';
    box.innerHTML = '<section class="sw-arch" aria-labelledby="sw-arch-h"><div class="sw-wrap">' +
      '<h2 class="sw-h2" id="sw-arch-h">Guides by topic</h2>' +
      '<p class="sw-lead" style="margin-top: 18px">Soline’s in-depth guides, grouped by topic. Most of them compare ' +
      'Naples, Bonita Springs, Fort Myers and Cape Coral side by side.</p>' +
      '<div class="sw-arch-grid">' + cols + '</div></div></section>';
    foot.parentNode.insertBefore(box, foot);
  }

  function tidy() {
    crumbs();
    intro();
    empty();
    /* the blog's search box has no label of its own */
    each(d.querySelectorAll('input.searchBar'), function (i) { if (!i.getAttribute('aria-label')) i.setAttribute('aria-label', 'Search the blog'); });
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
    intro();
    archive();
    /* let the blog finish loading before touching its content, then follow page changes */
    setTimeout(tidy, 600);
    var root = d.getElementById('__nuxt');
    if (root && 'MutationObserver' in window) {
      var t;
      new MutationObserver(function () { clearTimeout(t); t = setTimeout(function () { tidy(); archive(); }, 250); })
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
