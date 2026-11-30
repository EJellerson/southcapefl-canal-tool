/* South Cape Florida site behaviour: nav state, reveals, boat-fit slider, area picker,
   photo strip pause, boat-time embed, lead forms. Vanilla JS, no dependencies. */
(function () {
  var d = document;
  d.documentElement.classList.add('cl-js');
  var FIT = [["6′0″", 19415, 94], ["6′6″", 19381, 94], ["7′0″", 19381, 94], ["7′6″", 19381, 94], ["8′0″", 19381, 94], ["8′6″", 17638, 86], ["9′0″", 15082, 73], ["9′6″", 11963, 58], ["10′0″", 11963, 58], ["10′6″", 10649, 52], ["11′0″", 10649, 52], ["11′6″", 9760, 47], ["12′0″", 9760, 47], ["12′6″", 9760, 47], ["13′0″", 9760, 47], ["13′6″", 9760, 47], ["14′0″", 9760, 47]];
  var ZIPS = {"33904": {"median": 7, "range": "4 to 15", "nobridge": 64, "homes": "7,474"}, "33914": {"median": 31, "range": "14 to 47", "nobridge": 41, "homes": "7,282"}, "33990": {"median": 18, "range": "14 to 27", "nobridge": 36, "homes": "2,048"}, "33991": {"median": 12, "range": "9 to 14", "nobridge": 28, "homes": "475"}, "33993": {"median": 41, "range": "26 to 52", "nobridge": 33, "homes": "3,343"}};
  var TOOL_ORIGIN = 'https://ejellerson.github.io';

  function ready(fn) { if (d.readyState !== 'loading') fn(); else d.addEventListener('DOMContentLoaded', fn); }
  function each(list, fn) { Array.prototype.forEach.call(list, fn); }

  ready(function () {
    var reduce = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
    var hasIO = 'IntersectionObserver' in window;

    /* nav: transparent over the hero, solid everywhere else */
    var nav = d.querySelector('.cl-nav');
    var hero = d.querySelector('.cl-hero');
    if (nav) {
      if (!hero || !hasIO) {
        nav.classList.add('is-solid');
      } else {
        var mark = d.createElement('div');
        mark.setAttribute('aria-hidden', 'true');
        mark.style.cssText = 'position:absolute;top:0;left:0;width:1px;height:140px;pointer-events:none';
        hero.appendChild(mark);
        new IntersectionObserver(function (es) {
          nav.classList.toggle('is-solid', !es[0].isIntersecting);
        }).observe(mark);
      }
      var btn = nav.querySelector('.cl-menu-btn');
      if (btn) {
        btn.addEventListener('click', function () {
          var open = nav.classList.toggle('is-open');
          btn.setAttribute('aria-expanded', open ? 'true' : 'false');
        });
        each(nav.querySelectorAll('.cl-mpanel a'), function (a) {
          a.addEventListener('click', function () {
            nav.classList.remove('is-open');
            btn.setAttribute('aria-expanded', 'false');
          });
        });
      }
    }

    /* reveal on scroll */
    var rv = d.querySelectorAll('.cl-rv, .cl-steps');
    if (reduce || !hasIO) {
      each(rv, function (e) { e.classList.add('is-in'); });
    } else {
      var io = new IntersectionObserver(function (es) {
        es.forEach(function (e) {
          if (e.isIntersecting) { e.target.classList.add('is-in'); io.unobserve(e.target); }
        });
      }, { rootMargin: '0px 0px -10% 0px', threshold: 0.06 });
      each(rv, function (e) { io.observe(e); });
    }

    /* will your boat fit? pick a kind of boat, or open the slider for an exact height */
    var fitBox = d.getElementById('fit');
    if (fitBox) {
      var range = d.getElementById('cl-h'), lab = d.getElementById('cl-fit-label'),
          pctEl = d.getElementById('cl-fit-pct'), txt = d.getElementById('cl-fit-text'),
          waf = d.getElementById('cl-waffle'), cap = d.getElementById('cl-waffle-cap'),
          cta = d.getElementById('cl-fit-cta'), tiers = fitBox.querySelectorAll('.cl-tier[data-tier]');
      var SOLID = '#ECD6B4', RING = 'inset 0 0 0 2px #ECD6B4', DIM = 'rgba(255,255,255,0.14)';
      var CAP = 'Each dot is 1% of Gulf-access homes.';
      /* lo/hi index into FIT; idx is where the slider sits; opt is the matching choice in the alerts form */
      var TIERS = {
        small: { lo: 4, hi: 4, idx: 4, opt: 0,
                 text: 'of Gulf-access homes have a route a small boat clears, up to ' + FIT[4][0] + ' above the water.' },
        ttop: { lo: 7, hi: 6, idx: 6, opt: 1,
                text: 'of Gulf-access homes have a route a T-top or hardtop clears. Between ' + FIT[6][0] + ' and ' + FIT[7][0] + ', every few inches counts, so measure the boat.',
                cap: CAP + ' Outlined dots clear ' + FIT[6][0] + ' but not ' + FIT[7][0] + '.' },
        tall: { lo: 16, hi: 16, idx: 11, opt: 2,
                text: 'of Gulf-access homes have no bridge between the dock and open water, the only ones a mast or flybridge can use.' }
      };
      var current = 'ttop';
      var paint = function (lo, hi) {
        each(waf.children, function (dot, k) {
          dot.style.background = k < lo ? SOLID : (k < hi ? 'transparent' : DIM);
          dot.style.boxShadow = k >= lo && k < hi ? RING : 'none';
        });
        waf.setAttribute('aria-label', (lo === hi ? lo : lo + ' to ' + hi) + ' of 100 dots filled');
      };
      var press = function (name) {
        each(tiers, function (b) { b.setAttribute('aria-pressed', b.getAttribute('data-tier') === name ? 'true' : 'false'); });
      };
      var setRange = function (i) {
        if (!range) return;
        range.value = i;
        lab.textContent = FIT[i][0];
        range.setAttribute('aria-valuetext', FIT[i][0]);
      };
      var showTier = function (name) {
        var t = TIERS[name];
        if (!t) return;
        var lo = FIT[t.lo][2], hi = FIT[t.hi][2];
        current = name;
        pctEl.textContent = lo === hi ? lo + '%' : lo + ' to ' + hi + '%';
        txt.textContent = t.text;
        cap.textContent = t.cap || CAP;
        paint(lo, hi);
        press(name);
        setRange(t.idx);
      };
      each(tiers, function (b) {
        b.addEventListener('click', function () { showTier(b.getAttribute('data-tier')); });
      });
      if (range) {
        var exact = function () {
          var i = Number(range.value), r = FIT[i] || FIT[6];
          setRange(FIT[i] ? i : 6);
          current = i <= 4 ? 'small' : (i <= 10 ? 'ttop' : 'tall');
          pctEl.textContent = r[2] + '%';
          txt.textContent = 'of Gulf-access homes have a route a boat ' + r[0] + ' above the water clears.';
          cap.textContent = CAP;
          paint(r[2], r[2]);
          press('');
        };
        range.addEventListener('input', exact);
        range.addEventListener('change', exact);
      }
      /* carry the choice into the alerts form */
      if (cta) cta.addEventListener('click', function () {
        var sel = d.getElementById('cl-a-boat');
        if (sel && TIERS[current]) sel.selectedIndex = TIERS[current].opt;
      });
    }

    /* boat time by area */
    var pills = d.querySelectorAll('.cl-pill[data-zip]');
    each(pills, function (b) {
      b.addEventListener('click', function () {
        var z = ZIPS[b.getAttribute('data-zip')];
        if (!z) return;
        each(pills, function (o) {
          var on = o === b;
          o.setAttribute('aria-pressed', on ? 'true' : 'false');
          o.style.background = on ? '#0B6E7F' : '#FFFFFF';
          o.style.color = on ? '#FFFFFF' : '#0F2730';
          o.style.borderColor = on ? '#0B6E7F' : '#C9D5D9';
        });
        d.getElementById('cl-a-median').textContent = z.median + ' min';
        d.getElementById('cl-a-range').textContent = z.range;
        d.getElementById('cl-a-nobridge').textContent = z.nobridge + '%';
        d.getElementById('cl-a-homes').textContent = z.homes;
      });
    });

    /* photo strip pause */
    var pause = d.getElementById('cl-pause'), track = d.querySelector('.cl-track');
    if (pause && track) {
      pause.addEventListener('click', function () {
        var paused = track.style.animationPlayState === 'paused';
        track.style.animationPlayState = paused ? 'running' : 'paused';
        pause.textContent = paused ? 'Pause photos' : 'Play photos';
        pause.setAttribute('aria-pressed', paused ? 'false' : 'true');
      });
    }

    /* boat-time tool: pass ?address= through and size the frame to its content */
    var frame = d.getElementById('scf-frame');
    if (frame) {
      var addr = new URLSearchParams(location.search).get('address');
      if (addr) {
        var u = new URL(frame.getAttribute('src'));
        u.searchParams.set('address', addr);
        frame.setAttribute('src', u.toString());
      }
      window.addEventListener('message', function (e) {
        if (e.origin === TOOL_ORIGIN && e.data && e.data.type === 'scf-height') {
          frame.style.height = e.data.height + 'px';
        }
      });
    }

    /* contact form: prefill from the boat-time tool's "talk to Soline" link */
    var params = new URLSearchParams(location.search);
    var msg = d.getElementById('cl-m');
    if (msg && params.get('address') && !msg.value) {
      var line = 'I’d like to talk about ' + params.get('address');
      if (params.get('minutes')) line += ' (' + params.get('minutes') + ' min to ' + (params.get('exit') || 'open water') + ')';
      msg.value = line + '.';
    }

    /* listing photo galleries */
    each(d.querySelectorAll('[data-gal]'), function (g) {
      var track = g.querySelector('.cl-gal-track');
      var step = function (dir) {
        var img = track.querySelector('img');
        track.scrollBy({ left: dir * ((img ? img.clientWidth : 600) + 12), behavior: reduce ? 'auto' : 'smooth' });
      };
      var p = g.querySelector('.cl-gal-prev'), n = g.querySelector('.cl-gal-next');
      if (p) p.addEventListener('click', function () { step(-1); });
      if (n) n.addEventListener('click', function () { step(1); });
    });

    /* lead forms: GHL's tracking script records the submission; we show the thank-you in place */
    each(d.querySelectorAll('form.cl-lead'), function (f) {
      f.addEventListener('submit', function (ev) {
        ev.preventDefault();
        if (f.checkValidity && !f.checkValidity()) { if (f.reportValidity) f.reportValidity(); return; }
        if (window.dataLayer) window.dataLayer.push({ event: 'lead_form', form: f.getAttribute('name') });
        setTimeout(function () {
          f.classList.add('cl-sent');
          var ok = f.querySelector('.cl-ok');
          if (ok) { ok.setAttribute('tabindex', '-1'); ok.focus(); }
        }, 350);
      });
    });
  });
})();
