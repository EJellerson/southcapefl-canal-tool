/* South Cape Florida site behaviour: nav state, reveals, boat-fit slider, area picker,
   photo strip pause, boat-time embed, lead forms. Vanilla JS, no dependencies. */
(function () {
  var d = document;
  /* The page is drawn with its styles before this script runs, so sections already on screen stay as they are;
     only what is below the fold waits to be revealed on scroll (cl-js would otherwise hide them for a blink). */
  var vh = window.innerHeight || d.documentElement.clientHeight;
  Array.prototype.forEach.call(d.querySelectorAll('.cl-rv, .cl-steps'), function (e) {
    var r = e.getBoundingClientRect();
    if (r.top < vh && r.bottom > 0) e.classList.add('is-in');
  });
  d.documentElement.classList.add('cl-js');
  var FIT = [["6′0″", 19415, 94], ["6′6″", 19381, 94], ["7′0″", 19381, 94], ["7′6″", 19381, 94], ["8′0″", 19381, 94], ["8′6″", 17638, 86], ["9′0″", 15082, 73], ["9′6″", 11963, 58], ["10′0″", 11963, 58], ["10′6″", 10649, 52], ["11′0″", 10649, 52], ["11′6″", 9760, 47], ["12′0″", 9760, 47], ["12′6″", 9760, 47], ["13′0″", 9760, 47], ["13′6″", 9760, 47], ["14′0″", 9760, 47]];
  var ZIPS = {"33904": {"median": 5, "range": "3 to 13", "nobridge": 64, "homes": "7,474"}, "33914": {"median": 25, "range": "11 to 39", "nobridge": 41, "homes": "7,282"}, "33990": {"median": 15, "range": "11 to 22", "nobridge": 36, "homes": "2,048"}, "33991": {"median": 10, "range": "7 to 12", "nobridge": 28, "homes": "475"}, "33993": {"median": 33, "range": "21 to 42", "nobridge": 33, "homes": "3,343"}};
  var TOOL_ORIGIN = 'https://ejellerson.github.io';

  function ready(fn) { if (d.readyState !== 'loading') fn(); else d.addEventListener('DOMContentLoaded', fn); }
  function each(list, fn) { Array.prototype.forEach.call(list, fn); }

  /* Each listing page here has its French page on swflimmobilier.com (listings/build_listings.py checks these
     pairs, and fr/fr.js carries them too): hreflang links both ways, and the page's Français links open it. */
  var FR_TWINS = {
    '/3303-nw-14th-st': 'https://swflimmobilier.com/3303-nw-14th-st',
    '/1150-se-36th-st': 'https://swflimmobilier.com/1150-se-36th-st',
    '/1425-nw-41st-pl': 'https://swflimmobilier.com/1425-nw-41st-pl',
    '/1621-se-19th-ln': 'https://swflimmobilier.com/1621-se-19th-ln',
    '/2237-nw-6th-st': 'https://swflimmobilier.com/2237-nw-6th-st'
  };
  (function () {
    var path = location.pathname.replace(/\/+$/, ''), fr = FR_TWINS[path];
    if (!fr) return;
    var en = 'https://southcapeflorida.com' + path;
    [['en', en], ['fr', fr], ['x-default', en]].forEach(function (alt) {
      if (d.querySelector('link[rel="alternate"][hreflang="' + alt[0] + '"]')) return;
      var l = d.createElement('link');
      l.rel = 'alternate'; l.hreflang = alt[0]; l.href = alt[1];
      d.head.appendChild(l);
    });
    ready(function () {
      each(d.querySelectorAll('a[hreflang="fr"][href="https://swflimmobilier.com/"]'), function (a) { a.href = fr; });
    });
  })();

  /* GHL's tracking script records a form as soon as its submit button is clicked, even when a required
     field is still empty, which leaves blank contacts in GHL. Keep those clicks from reaching it; the
     browser still shows its own "please fill in this field" message. Only our own forms, inside .cl. */
  window.addEventListener('click', function (e) {
    var b = e.target && e.target.closest ? e.target.closest('button[type="submit"], input[type="submit"]') : null;
    var f = b && b.form;
    if (f && !f.noValidate && f.closest('.cl') && f.checkValidity && !f.checkValidity()) e.stopPropagation();
  }, true);

  /* Boat-time gate. The map and the route are free; the boat time, bridges and clearances unlock with an
     email, remembered on this device (a polite gate, not a password). GHL's tracking script records two
     forms that share the GHL form name "boat-time-map" (one name, so one workflow filter covers both):
     the unlock (email, optional phone, the address) and the lookup log (each address checked after
     that, batched so one burst of clicks is one record). GHL's "Boat-time map leads" workflow alerts
     Soline once per new lead (not for sellers who asked for a Waterfront report); "Website leads" skips
     the /open-water page, where both forms live, and the waterfront-report form, which has its own
     workflow. */
  /* The frame can report in before this page has finished loading, so hold its messages until it has. */
  var frameMsgs = [], onFrameMsg = null;
  window.addEventListener('message', function (e) {
    if (e.origin !== TOOL_ORIGIN || !e.data) return;
    if (onFrameMsg) onFrameMsg(e); else frameMsgs.push(e);
  });
  var GATE_KEY = 'scf_bt';
  var ICON_X = '<svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M18 6l-12 12"></path><path d="M6 6l12 12"></path></svg>';
  var ICON_PIN = '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" style="flex: none; margin-top: 1px"><path d="M9 11a3 3 0 1 0 6 0a3 3 0 0 0 -6 0"></path><path d="M17.657 16.657l-4.243 4.243a2 2 0 0 1 -2.827 0l-4.244 -4.243a8 8 0 1 1 11.314 0z"></path></svg>';
  function boatGate(frame, address) {
    var root = frame.closest('.cl') || d.body, rec = read(), due = 0, last = 0, pending = null;
    function read() { try { var r = JSON.parse(localStorage.getItem(GATE_KEY)); return r && r.e ? r : null; } catch (e) { return null; } }
    function write() { try { if (rec) localStorage.setItem(GATE_KEY, JSON.stringify(rec)); else localStorage.removeItem(GATE_KEY); } catch (e) {} }
    function add(h, a, r) {
      h = (h || []).filter(function (x) { return x.a !== a; });
      h.unshift({ a: a, r: r });
      return h.slice(0, 20);
    }
    function lines(h) { return h.map(function (x) { return x.r ? x.a + ': ' + x.r : x.a; }).join('\n'); }

    /* The route link in Soline's emails (?unlock=their email) unlocks the map on whatever device opens it,
       then the email is taken back out of the address bar. */
    var SITE = 'https://southcapeflorida.com', q = new URLSearchParams(location.search);
    if (q.has('unlock')) {
      var via = (q.get('unlock') || '').replace(/ /g, '+').trim();
      if (/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(via) && !(rec && rec.e.toLowerCase() === via.toLowerCase())) { rec = { e: via, h: [] }; write(); }
      q.delete('unlock');
      try { history.replaceState(null, '', location.pathname + (q.toString() ? '?' + q.toString() : '') + location.hash); } catch (e) {}
    }
    function routeLink(a, em) { return SITE + '/open-water?address=' + encodeURIComponent(a) + '&unlock=' + encodeURIComponent(em); }

    var dlg = d.createElement('dialog');
    dlg.className = 'cl-gate';
    dlg.setAttribute('aria-labelledby', 'cl-gate-h');
    dlg.innerHTML =
      '<form name="boat-time-map" class="cl-gate-form">' +
      '<button type="button" class="cl-gate-x" aria-label="Close">' + ICON_X + '</button>' +
      '<h2 id="cl-gate-h" class="cl-gate-h">See the boat time and bridges</h2>' +
      '<p class="cl-gate-p">Add your email once, then check any Cape Coral address on this device. Soline sees which homes you check, so she can help.</p>' +
      '<p class="cl-gate-for">' + ICON_PIN + '<span id="cl-gate-for"></span></p>' +
      '<input class="cl-sr" name="boat_time_address" type="text" tabindex="-1" aria-hidden="true" autocomplete="off" readonly>' +
      '<textarea class="cl-sr" name="boat_time_homes" tabindex="-1" aria-hidden="true" readonly></textarea>' +
      '<input class="cl-sr" name="boat_time_link" type="text" tabindex="-1" aria-hidden="true" autocomplete="off" readonly>' +
      '<div><label class="cl-label" for="cl-g-email">Email</label><input id="cl-g-email" class="cl-input" name="email" type="email" autocomplete="email" required></div>' +
      '<div><label class="cl-label" for="cl-g-phone">Phone <span class="cl-opt">(optional)</span></label><input id="cl-g-phone" class="cl-input" name="phone" type="tel" autocomplete="tel"></div>' +
      '<label class="cl-check" hidden><input type="checkbox" name="sms_consent" value="yes"><span>Text me about my search. Message and data rates may apply. Reply STOP to opt out. Consent is not required to work with me.</span></label>' +
      '<button type="submit" class="cl-btn cl-gate-go">Show boat time</button>' +
      '<p class="cl-gate-fine">Free, and no spam. <a href="/privacy">Privacy policy</a></p>' +
      '</form>';
    root.appendChild(dlg);
    var form = dlg.querySelector('form'), F = form.elements, sms = dlg.querySelector('.cl-check');

    var log = d.createElement('form');
    log.setAttribute('name', 'boat-time-map');
    log.className = 'cl-sr';
    log.setAttribute('aria-hidden', 'true');
    log.innerHTML = '<input name="email" type="email" tabindex="-1" autocomplete="off">' +
      '<input name="boat_time_address" type="text" tabindex="-1" autocomplete="off">' +
      '<textarea name="boat_time_homes" tabindex="-1"></textarea>';
    root.appendChild(log);
    log.addEventListener('submit', function (e) { e.preventDefault(); });

    var status = d.createElement('p');
    status.className = 'cl-gate-status';
    status.innerHTML = 'Boat times unlocked for <b></b>. <button type="button" class="cl-gate-reset">Not you?</button>';
    frame.parentNode.insertBefore(status, frame);

    function show() {
      status.hidden = !rec;
      if (rec) status.querySelector('b').textContent = rec.e;
    }
    function send() {
      if (frame.contentWindow) frame.contentWindow.postMessage({ type: 'scf-state', gate: true, unlocked: !!rec, address: address }, TOOL_ORIGIN);
    }
    function close() { if (dlg.close) dlg.close(); else dlg.removeAttribute('open'); }
    function ask(a, r) {
      var other = read();
      if (other) { rec = other; show(); send(); note(a, r); return; }
      pending = { a: a, r: r };
      d.getElementById('cl-gate-for').textContent = a;
      F.boat_time_address.value = a;
      F.boat_time_homes.value = lines(add([], a, r));
      if (dlg.showModal) { if (!dlg.open) dlg.showModal(); } else dlg.setAttribute('open', '');
      F.email.focus();
    }
    function flush() {
      clearTimeout(due); due = 0;
      if (!rec || !rec.h || !rec.h.length) return;
      last = Date.now();
      log.elements.email.value = rec.e;
      log.elements.boat_time_address.value = rec.h[0].a;
      log.elements.boat_time_homes.value = lines(rec.h);
      if (log.requestSubmit) log.requestSubmit(); else log.dispatchEvent(new Event('submit', { cancelable: true }));
    }
    function note(a, r) {
      if (!rec || !a) return;
      rec.h = add(rec.h, a, r);
      write();
      if (!due) due = setTimeout(flush, Math.max(0, last + 5000 - Date.now()));
    }

    form.addEventListener('submit', function (e) {
      e.preventDefault();
      if (!form.checkValidity()) { if (form.reportValidity) form.reportValidity(); return; }
      rec = { e: F.email.value.trim(), p: F.phone.value.trim(), h: pending ? add([], pending.a, pending.r) : [] };
      write(); show(); send();
      last = Date.now() + 55000;   // first lookup log at least a minute after the unlock, so GHL has tagged the new lead
      if (window.dataLayer) window.dataLayer.push({ event: 'lead_form', form: 'Boat time unlock' });
      close();
    });
    F.phone.addEventListener('input', function () {
      var has = F.phone.value.trim() !== '';
      sms.hidden = !has;
      if (!has) F.sms_consent.checked = false;
    });
    dlg.querySelector('.cl-gate-x').addEventListener('click', close);
    dlg.addEventListener('click', function (e) { if (e.target === dlg) close(); });
    status.querySelector('.cl-gate-reset').addEventListener('click', function () {
      clearTimeout(due); due = 0;
      rec = null; write(); show(); send();
      form.reset(); sms.hidden = true;
    });
    /* "Find homes like this": one tap from the map once unlocked, nothing to retype. GHL form "homes-like-this"
       (email, phone, boat_time_address, homes_request); its own workflow gives Soline a task and emails the lead. */
    var KINDS = {
      gulf: { h: 'Homes like this one', p: 'Soline will send you listings with a similar ride to open water as they come on the market.', b: 'Send me homes like this' },
      fresh: { h: 'Gulf-access homes nearby', p: 'This home is on a freshwater canal. Soline will send you Gulf-access listings in this part of Cape Coral.', b: 'Send me Gulf-access homes' },
      unmapped: { h: 'Ask Soline about this home', p: 'Soline will check this home\u2019s route to open water and get back to you.', b: 'Ask Soline' }
    };
    var PRICES = ['Under $400K', '$400K to $600K', '$600K to $800K', '$800K to $1M', '$1M to $1.5M', '$1.5M to $2M', '$2M and up'];
    var hdlg = d.createElement('dialog');
    hdlg.className = 'cl-gate';
    hdlg.setAttribute('aria-labelledby', 'cl-homes-h');
    hdlg.innerHTML =
      '<form name="homes-like-this" class="cl-gate-form">' +
      '<button type="button" class="cl-gate-x" aria-label="Close">' + ICON_X + '</button>' +
      '<div class="cl-homes-ask">' +
      '<h2 id="cl-homes-h" class="cl-gate-h"></h2>' +
      '<p class="cl-gate-p" id="cl-homes-p"></p>' +
      '<p class="cl-gate-for">' + ICON_PIN + '<span><b id="cl-homes-a"></b><small id="cl-homes-r"></small></span></p>' +
      '<input class="cl-sr" name="boat_time_address" type="text" tabindex="-1" aria-hidden="true" autocomplete="off" readonly>' +
      '<textarea class="cl-sr" name="homes_request" tabindex="-1" aria-hidden="true" readonly></textarea>' +
      '<div class="cl-homes-row">' +
      '<div><label class="cl-label" for="cl-h-price">Price range <span class="cl-opt">(optional)</span></label><select id="cl-h-price" class="cl-input"><option value="">Any</option>' +
      PRICES.map(function (p) { return '<option>' + p + '</option>'; }).join('') + '</select></div>' +
      '<div><label class="cl-label" for="cl-h-beds">Bedrooms <span class="cl-opt">(optional)</span></label><select id="cl-h-beds" class="cl-input"><option value="">Any</option><option>2+</option><option>3+</option><option>4+</option><option>5+</option></select></div>' +
      '</div>' +
      '<div><label class="cl-label" for="cl-h-email">Email</label><input id="cl-h-email" class="cl-input" name="email" type="email" autocomplete="email" required></div>' +
      '<div><label class="cl-label" for="cl-h-phone">Phone <span class="cl-opt">(optional)</span></label><input id="cl-h-phone" class="cl-input" name="phone" type="tel" autocomplete="tel"></div>' +
      '<button type="submit" class="cl-btn cl-gate-go" id="cl-homes-go"></button>' +
      '</div>' +
      '<div class="cl-homes-done" hidden>' +
      '<h2 class="cl-gate-h" tabindex="-1">Done. Soline has your request.</h2>' +
      '<p class="cl-gate-p">She\u2019ll be in touch soon. Want to talk it through sooner?</p>' +
      '<a class="cl-btn cl-gate-go" href="/book">Book a free call</a>' +
      '<button type="button" class="cl-gate-back">Back to the map</button>' +
      '</div>' +
      '</form>';
    root.appendChild(hdlg);
    var hform = hdlg.querySelector('form'), H = hform.elements, hreq = null;
    function pick(id) { var el = d.getElementById(id); return el && el.value ? el.value : 'Any'; }
    function request() {
      if (!hreq) return '';
      var w = hreq.kind === 'fresh' ? 'Gulf-access homes near ' + hreq.address + ' (this one is on a freshwater canal)'
        : hreq.kind === 'unmapped' ? 'Check the route for ' + hreq.address + ' (not on the map yet)'
        : 'Homes like ' + hreq.address + (hreq.result ? ': ' + hreq.result : '');
      return w + '. Price: ' + pick('cl-h-price') + '. Bedrooms: ' + pick('cl-h-beds') + '.';
    }
    function hclose() { if (hdlg.close) hdlg.close(); else hdlg.removeAttribute('open'); }
    function homes(m) {
      var k = KINDS[m.kind] ? m.kind : 'gulf', t = KINDS[k];
      hreq = { kind: k, address: String(m.address || ''), result: String(m.result || '') };
      d.getElementById('cl-homes-h').textContent = t.h;
      d.getElementById('cl-homes-p').textContent = t.p;
      d.getElementById('cl-homes-go').textContent = t.b;
      d.getElementById('cl-homes-a').textContent = hreq.address;
      d.getElementById('cl-homes-r').textContent = hreq.result;
      H.boat_time_address.value = hreq.address;
      H.homes_request.value = request();
      if (rec) { H.email.value = rec.e; if (rec.p && !H.phone.value) H.phone.value = rec.p; }
      hdlg.querySelector('.cl-homes-ask').hidden = false;
      hdlg.querySelector('.cl-homes-done').hidden = true;
      if (hdlg.showModal) { if (!hdlg.open) hdlg.showModal(); } else hdlg.setAttribute('open', '');
      d.getElementById('cl-h-price').focus();
    }
    each(['cl-h-price', 'cl-h-beds'], function (id) {
      d.getElementById(id).addEventListener('change', function () { H.homes_request.value = request(); });
    });
    hform.addEventListener('submit', function (e) {
      e.preventDefault();
      if (!hform.checkValidity()) { if (hform.reportValidity) hform.reportValidity(); return; }
      var ph = H.phone.value.trim();
      if (rec && ph) { rec.p = ph; write(); }
      if (window.dataLayer) window.dataLayer.push({ event: 'lead_form', form: 'Homes like this' });
      hdlg.querySelector('.cl-homes-ask').hidden = true;
      var done = hdlg.querySelector('.cl-homes-done');
      done.hidden = false;
      done.querySelector('h2').focus();
    });
    hdlg.querySelector('.cl-gate-x').addEventListener('click', hclose);
    hdlg.querySelector('.cl-gate-back').addEventListener('click', hclose);
    hdlg.addEventListener('click', function (e) { if (e.target === hdlg) hclose(); });

    /* Fields computed at the moment of submitting, before GHL's tracker reads the form (window capture runs first). */
    window.addEventListener('submit', function (e) {
      if (e.target === form) F.boat_time_link.value = routeLink(F.boat_time_address.value, F.email.value.trim());
      else if (e.target === hform) H.homes_request.value = request();
    }, true);

    window.addEventListener('storage', function (e) { if (e.key === GATE_KEY) { rec = read(); show(); send(); } });
    d.addEventListener('visibilitychange', function () { if (d.visibilityState === 'hidden' && due) flush(); });
    show();
    return { send: send, ask: ask, note: note, homes: homes };
  }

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

    /* home page address box: opens the boat-time map for that address. A plain box, not a form,
       so GHL's tracking script does not turn every address into a blank contact. */
    var rin = d.getElementById('cl-addr'), rgo = d.getElementById('cl-addr-go');
    if (rin && rgo) {
      var goMap = function () {
        var v = rin.value.trim();
        if (!v) { rin.focus(); return; }
        location.href = '/open-water?address=' + encodeURIComponent(v);
      };
      rgo.addEventListener('click', goMap);
      rin.addEventListener('keydown', function (e) { if (e.key === 'Enter') { e.preventDefault(); goMap(); } });
    }

    /* boat-time tool: hand it ?address= (by message: changing the frame's src races its first load),
       size the frame to its content, and gate the answer */
    var frame = d.getElementById('scf-frame');
    if (frame) {
      var gate = boatGate(frame, new URLSearchParams(location.search).get('address') || '');
      onFrameMsg = function (e) {
        var m = e.data;
        if (e.source !== frame.contentWindow) return;
        if (m.type === 'scf-height') frame.style.height = m.height + 'px';
        else if (m.type === 'scf-ready') gate.send();
        else if (m.type === 'scf-gate') gate.ask(String(m.address || ''), String(m.result || ''));
        else if (m.type === 'scf-lookup') gate.note(String(m.address || ''), String(m.result || ''));
        else if (m.type === 'scf-homes') gate.homes(m);
      };
      each(frameMsgs.splice(0), onFrameMsg);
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

    /* Waterfront report (home page): its reply email carries the seller's own route link, so the form sends
       boat_time_address and boat_time_link like the boat-time unlock does. The link opens /open-water on the
       home, unlocked for their email. Kept current as they type and set again as the form is sent. GHL's
       "Waterfront report" workflow sends that email, alerts Soline and tags the seller "waterfront report",
       which keeps the map's buyer emails from going to them when they open the link. */
    var wr = d.getElementById('waterfront-report');
    if (wr && wr.elements.address && wr.elements.email) {
      wr.insertAdjacentHTML('beforeend',
        '<input class="cl-sr" name="boat_time_address" type="text" tabindex="-1" aria-hidden="true" autocomplete="off" readonly>' +
        '<input class="cl-sr" name="boat_time_link" type="text" tabindex="-1" aria-hidden="true" autocomplete="off" readonly>');
      var W = wr.elements;
      var wrLink = function () {
        var a = W.address.value.trim(), em = W.email.value.trim();
        W.boat_time_address.value = a;
        W.boat_time_link.value = a && em ? 'https://southcapeflorida.com/open-water?address=' + encodeURIComponent(a) + '&unlock=' + encodeURIComponent(em) : '';
      };
      W.address.addEventListener('input', wrLink);
      W.email.addEventListener('input', wrLink);
      window.addEventListener('submit', function (e) { if (e.target === wr) wrLink(); }, true);
      window.addEventListener('click', function (e) { if (e.target && e.target.closest && e.target.closest('#waterfront-report [type="submit"]')) wrLink(); }, true);
    }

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
