/* Soline Jellerson, Southwest Florida (solinesellsswfl.com): menu, hero video, area matcher, boat-time address box,
   boat time by area, the photo strip, the boat-time map (with ?area=) and its email gate, lead forms. Vanilla JS,
   no dependencies; every page reads fine without it. */
(function () {
  var d = document;
  function ready(fn) { if (d.readyState !== 'loading') fn(); else d.addEventListener('DOMContentLoaded', fn); }
  function each(list, fn) { Array.prototype.forEach.call(list, fn); }

  /* hreflang: solinesellsswfl.com and swflimmobilier.com are translations of each other, page for page. These links
     tell search engines which page is the other language's version (GHL has no setting for them). Keep the same
     block in swfl/sw.js and fr/fr.js; the French build copies it unchanged. */
  var HREFLANG = [
    ['https://solinesellsswfl.com/', 'https://swflimmobilier.com/'],
    ['https://solinesellsswfl.com/boat-time', 'https://swflimmobilier.com/temps-en-bateau'],
    ['https://solinesellsswfl.com/book', 'https://swflimmobilier.com/rendez-vous'],
    ['https://solinesellsswfl.com/privacy', 'https://swflimmobilier.com/politique-de-confidentialite'],
    ['https://solinesellsswfl.com/terms', 'https://swflimmobilier.com/mentions-legales'],
    ['https://solinesellsswfl.com/accessibility', 'https://swflimmobilier.com/accessibilite'],
    /* listing pages (listings/build_listings.py checks that each one's pair is here) */
    ['https://solinesellsswfl.com/464-willet-ave', 'https://swflimmobilier.com/464-willet-ave'],
    /* Cape Coral listings, whose English pages are on southcapeflorida.com (site/cl.js carries the same pairs) */
    ['https://southcapeflorida.com/3303-nw-14th-st', 'https://swflimmobilier.com/3303-nw-14th-st'],
    ['https://southcapeflorida.com/1150-se-36th-st', 'https://swflimmobilier.com/1150-se-36th-st'],
    ['https://southcapeflorida.com/1425-nw-41st-pl', 'https://swflimmobilier.com/1425-nw-41st-pl'],
    ['https://southcapeflorida.com/1621-se-19th-ln', 'https://swflimmobilier.com/1621-se-19th-ln'],
    ['https://southcapeflorida.com/2237-nw-6th-st', 'https://swflimmobilier.com/2237-nw-6th-st']
  ];
  (function () {
    var here = 'https://' + location.hostname.replace(/^www\./, '') + (location.pathname.replace(/\/+$/, '') || '/');
    HREFLANG.forEach(function (pair) {
      if (pair.indexOf(here) < 0) return;
      [['en', pair[0]], ['fr', pair[1]], ['x-default', pair[0]]].forEach(function (alt) {
        if (d.querySelector('link[rel="alternate"][hreflang="' + alt[0] + '"]')) return;
        var l = d.createElement('link');
        l.rel = 'alternate'; l.hreflang = alt[0]; l.href = alt[1];
        d.head.appendChild(l);
      });
    });
  })();

  /* GHL's tracking script records a form as soon as its submit button is clicked, even with a required
     field still empty, which leaves blank contacts. Keep those clicks from reaching it; the browser still
     shows its own "please fill in this field" message. Only our own forms, inside .sw. */
  window.addEventListener('click', function (e) {
    var b = e.target && e.target.closest ? e.target.closest('button[type="submit"], input[type="submit"]') : null;
    var f = b && b.form;
    if (f && !f.noValidate && f.closest('.sw') && f.checkValidity && !f.checkValidity()) e.stopPropagation();
  }, true);

  /* Boat-time gate, ported from the Cape Coral site (cl.js) with this site's own GHL form names, so its
     workflows never mix with southcapeflorida.com's. The map and the route are free; the boat time, the speed
     zones and the bridges unlock with an email, remembered on this device (a polite gate, not a password).
     GHL records two forms named "swfl-boat-time-map": the unlock (email, optional phone, the address) and the
     lookup log (each address checked after that, batched so one burst of clicks is one record).
     "swfl-homes-like-this" is the one-tap request for similar homes. */
  var TOOL_ORIGIN = 'https://ejellerson.github.io', SITE = 'https://solinesellsswfl.com';
  var frameMsgs = [], onFrameMsg = null;      /* the frame can report in before this page has loaded */
  window.addEventListener('message', function (e) {
    if (e.origin !== TOOL_ORIGIN || !e.data) return;
    if (onFrameMsg) onFrameMsg(e); else frameMsgs.push(e);
  });
  var GATE_KEY = 'sw_bt';
  var ICON_X = '<svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M18 6l-12 12"></path><path d="M6 6l12 12"></path></svg>';
  var ICON_PIN = '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" style="flex: none; margin-top: 1px"><path d="M9 11a3 3 0 1 0 6 0a3 3 0 0 0 -6 0"></path><path d="M17.657 16.657l-4.243 4.243a2 2 0 0 1 -2.827 0l-4.244 -4.243a8 8 0 1 1 11.314 0z"></path></svg>';
  function boatGate(frame, address, area) {
    var root = frame.closest('.sw') || d.body, rec = read(), due = 0, last = 0, pending = null;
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
    var q = new URLSearchParams(location.search);
    if (q.has('unlock')) {
      var via = (q.get('unlock') || '').replace(/ /g, '+').trim();
      if (/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(via) && !(rec && rec.e.toLowerCase() === via.toLowerCase())) { rec = { e: via, h: [] }; write(); }
      q.delete('unlock');
      try { history.replaceState(null, '', location.pathname + (q.toString() ? '?' + q.toString() : '') + location.hash); } catch (e) {}
    }
    function routeLink(a, em) { return SITE + '/boat-time?address=' + encodeURIComponent(a) + '&unlock=' + encodeURIComponent(em); }

    var dlg = d.createElement('dialog');
    dlg.className = 'sw-gate';
    dlg.setAttribute('aria-labelledby', 'sw-gate-h');
    dlg.innerHTML =
      '<form name="swfl-boat-time-map" class="sw-gate-form">' +
      '<button type="button" class="sw-gate-x" aria-label="Close">' + ICON_X + '</button>' +
      '<h2 id="sw-gate-h" class="sw-gate-h">See the boat time and bridges</h2>' +
      '<p class="sw-gate-p">Add your email once, then check any address on the map from this device. Soline sees which homes you check, so she can help.</p>' +
      '<p class="sw-gate-for">' + ICON_PIN + '<span id="sw-gate-for"></span></p>' +
      '<input class="sw-sr" name="boat_time_address" type="text" tabindex="-1" aria-hidden="true" autocomplete="off" readonly>' +
      '<textarea class="sw-sr" name="boat_time_homes" tabindex="-1" aria-hidden="true" readonly></textarea>' +
      '<input class="sw-sr" name="boat_time_link" type="text" tabindex="-1" aria-hidden="true" autocomplete="off" readonly>' +
      '<div><label class="sw-label" for="sw-g-email">Email</label><input id="sw-g-email" class="sw-input" name="email" type="email" autocomplete="email" required></div>' +
      '<div><label class="sw-label" for="sw-g-phone">Phone <span class="sw-opt">(optional)</span></label><input id="sw-g-phone" class="sw-input" name="phone" type="tel" autocomplete="tel"></div>' +
      '<label class="sw-check" hidden><input type="checkbox" name="sms_consent" value="yes"><span>Text me about my search. Message and data rates may apply. Reply STOP to opt out. Consent is not required to work with me.</span></label>' +
      '<button type="submit" class="sw-btn sw-gate-go">Show boat time</button>' +
      '<p class="sw-gate-fine">Free, and no spam. <a href="/privacy">Privacy policy</a></p>' +
      '</form>';
    root.appendChild(dlg);
    var form = dlg.querySelector('form'), F = form.elements, sms = dlg.querySelector('.sw-check');

    var log = d.createElement('form');
    log.setAttribute('name', 'swfl-boat-time-map');
    log.className = 'sw-sr';
    log.setAttribute('aria-hidden', 'true');
    log.innerHTML = '<input name="email" type="email" tabindex="-1" autocomplete="off">' +
      '<input name="boat_time_address" type="text" tabindex="-1" autocomplete="off">' +
      '<textarea name="boat_time_homes" tabindex="-1"></textarea>';
    root.appendChild(log);
    log.addEventListener('submit', function (e) { e.preventDefault(); });

    var status = d.createElement('p');
    status.className = 'sw-gate-status';
    status.innerHTML = 'Boat times unlocked for <b></b>. <button type="button" class="sw-gate-reset">Not you?</button>';
    frame.parentNode.insertBefore(status, frame);

    function show() {
      status.hidden = !rec;
      if (rec) status.querySelector('b').textContent = rec.e;
    }
    function send() {
      if (frame.contentWindow) frame.contentWindow.postMessage({ type: 'scf-state', gate: true, unlocked: !!rec, address: address, area: area }, TOOL_ORIGIN);
    }
    function close() { if (dlg.close) dlg.close(); else dlg.removeAttribute('open'); }
    function ask(a, r) {
      var other = read();
      if (other) { rec = other; show(); send(); note(a, r); return; }
      pending = { a: a, r: r };
      d.getElementById('sw-gate-for').textContent = a;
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
      if (window.dataLayer) window.dataLayer.push({ event: 'lead_form', form: 'Boat time unlock (SWFL)' });
      close();
    });
    F.phone.addEventListener('input', function () {
      var has = F.phone.value.trim() !== '';
      sms.hidden = !has;
      if (!has) F.sms_consent.checked = false;
    });
    dlg.querySelector('.sw-gate-x').addEventListener('click', close);
    dlg.addEventListener('click', function (e) { if (e.target === dlg) close(); });
    status.querySelector('.sw-gate-reset').addEventListener('click', function () {
      clearTimeout(due); due = 0;
      rec = null; write(); show(); send();
      form.reset(); sms.hidden = true;
    });

    /* "Find homes like this": one tap from the map once unlocked, nothing to retype */
    var KINDS = {
      gulf: { h: 'Homes like this one', p: 'Soline will send you listings with a similar run to the Gulf as they come on the market.', b: 'Send me homes like this' },
      beach: { h: 'Homes with a dock nearby', p: 'This home faces the Gulf across the beach. Soline will send you listings nearby with a boat route to the Gulf.', b: 'Send me homes with a dock' },
      unmapped: { h: 'Ask Soline about this home', p: 'Soline will check this home’s route to the Gulf and get back to you.', b: 'Ask Soline' },
      // Cape Coral homes, timed by canal to open water as on the Cape Coral map
      canal: { h: 'Homes like this one', p: 'Soline will send you listings with a similar ride to open water as they come on the market.', b: 'Send me homes like this' },
      fresh: { h: 'Gulf-access homes nearby', p: 'This home is on a freshwater canal. Soline will send you listings nearby with a boat route to open water.', b: 'Send me Gulf-access homes' }
    };
    var PRICES = ['Under $1M', '$1M to $2M', '$2M to $3M', '$3M to $5M', '$5M and up'];
    var hdlg = d.createElement('dialog');
    hdlg.className = 'sw-gate';
    hdlg.setAttribute('aria-labelledby', 'sw-homes-h');
    hdlg.innerHTML =
      '<form name="swfl-homes-like-this" class="sw-gate-form">' +
      '<button type="button" class="sw-gate-x" aria-label="Close">' + ICON_X + '</button>' +
      '<div class="sw-homes-ask">' +
      '<h2 id="sw-homes-h" class="sw-gate-h"></h2>' +
      '<p class="sw-gate-p" id="sw-homes-p"></p>' +
      '<p class="sw-gate-for">' + ICON_PIN + '<span><b id="sw-homes-a"></b><small id="sw-homes-r"></small></span></p>' +
      '<input class="sw-sr" name="boat_time_address" type="text" tabindex="-1" aria-hidden="true" autocomplete="off" readonly>' +
      '<textarea class="sw-sr" name="homes_request" tabindex="-1" aria-hidden="true" readonly></textarea>' +
      '<div class="sw-homes-row">' +
      '<div><label class="sw-label" for="sw-h-price">Price range <span class="sw-opt">(optional)</span></label><select id="sw-h-price" class="sw-input"><option value="">Any</option>' +
      PRICES.map(function (p) { return '<option>' + p + '</option>'; }).join('') + '</select></div>' +
      '<div><label class="sw-label" for="sw-h-beds">Bedrooms <span class="sw-opt">(optional)</span></label><select id="sw-h-beds" class="sw-input"><option value="">Any</option><option>2+</option><option>3+</option><option>4+</option><option>5+</option></select></div>' +
      '</div>' +
      '<div><label class="sw-label" for="sw-h-email">Email</label><input id="sw-h-email" class="sw-input" name="email" type="email" autocomplete="email" required></div>' +
      '<div><label class="sw-label" for="sw-h-phone">Phone <span class="sw-opt">(optional)</span></label><input id="sw-h-phone" class="sw-input" name="phone" type="tel" autocomplete="tel"></div>' +
      '<button type="submit" class="sw-btn sw-gate-go" id="sw-homes-go"></button>' +
      '</div>' +
      '<div class="sw-homes-done" hidden>' +
      '<h2 class="sw-gate-h" tabindex="-1">Done. Soline has your request.</h2>' +
      '<p class="sw-gate-p">She’ll be in touch soon. Want to talk it through sooner?</p>' +
      '<a class="sw-btn sw-gate-go" href="/book">Book a free call</a>' +
      '<button type="button" class="sw-gate-back">Back to the map</button>' +
      '</div>' +
      '</form>';
    root.appendChild(hdlg);
    var hform = hdlg.querySelector('form'), H = hform.elements, hreq = null;
    function pick(id) { var el = d.getElementById(id); return el && el.value ? el.value : 'Any'; }
    function request() {
      if (!hreq) return '';
      var w = hreq.kind === 'beach' ? 'Homes with a dock near ' + hreq.address + ' (this one is Gulf-front, no dock route)'
        : hreq.kind === 'unmapped' ? 'Check the route for ' + hreq.address + ' (not on the map yet)'
        : hreq.kind === 'fresh' ? 'Gulf-access homes near ' + hreq.address + ' (this one is on a freshwater canal)'
        : 'Homes like ' + hreq.address + (hreq.result ? ': ' + hreq.result : '');
      return w + '. Price: ' + pick('sw-h-price') + '. Bedrooms: ' + pick('sw-h-beds') + '.';
    }
    function hclose() { if (hdlg.close) hdlg.close(); else hdlg.removeAttribute('open'); }
    function homes(m) {
      var k = KINDS[m.kind] ? m.kind : 'gulf', t = KINDS[k];
      hreq = { kind: k, address: String(m.address || ''), result: String(m.result || '') };
      d.getElementById('sw-homes-h').textContent = t.h;
      d.getElementById('sw-homes-p').textContent = t.p;
      d.getElementById('sw-homes-go').textContent = t.b;
      d.getElementById('sw-homes-a').textContent = hreq.address;
      d.getElementById('sw-homes-r').textContent = hreq.result;
      H.boat_time_address.value = hreq.address;
      H.homes_request.value = request();
      if (rec) { H.email.value = rec.e; if (rec.p && !H.phone.value) H.phone.value = rec.p; }
      hdlg.querySelector('.sw-homes-ask').hidden = false;
      hdlg.querySelector('.sw-homes-done').hidden = true;
      if (hdlg.showModal) { if (!hdlg.open) hdlg.showModal(); } else hdlg.setAttribute('open', '');
      d.getElementById('sw-h-price').focus();
    }
    each(['sw-h-price', 'sw-h-beds'], function (id) {
      d.getElementById(id).addEventListener('change', function () { H.homes_request.value = request(); });
    });
    hform.addEventListener('submit', function (e) {
      e.preventDefault();
      if (!hform.checkValidity()) { if (hform.reportValidity) hform.reportValidity(); return; }
      var ph = H.phone.value.trim();
      if (rec && ph) { rec.p = ph; write(); }
      if (window.dataLayer) window.dataLayer.push({ event: 'lead_form', form: 'Homes like this (SWFL)' });
      hdlg.querySelector('.sw-homes-ask').hidden = true;
      var done = hdlg.querySelector('.sw-homes-done');
      done.hidden = false;
      done.querySelector('h2').focus();
    });
    hdlg.querySelector('.sw-gate-x').addEventListener('click', hclose);
    hdlg.querySelector('.sw-gate-back').addEventListener('click', hclose);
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

  /* Soline's link page (/links: her street-sign QR code and Instagram bio open it) and the open-house sign-in
     (/open-house). She edits the buttons and the open houses in a Google Sheet with two tabs published as CSV,
     named by the page's data-links-csv and data-open-house-csv. The page keeps its own list whenever the Sheet
     can't be read. Every value goes in as text, and a button only takes a web, email, phone or text link. */
  var ICON_CHEV = '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M9 6l6 6l-6 6"></path></svg>';
  function readCsv(text) {
    var rows = [], row = [], cell = '', quoted = false, i, c;
    text = String(text).replace(/^﻿/, '');
    for (i = 0; i < text.length; i++) {
      c = text.charAt(i);
      if (quoted) {
        if (c !== '"') cell += c;
        else if (text.charAt(i + 1) === '"') { cell += '"'; i++; }
        else quoted = false;
      } else if (c === '"') quoted = true;
      else if (c === ',') { row.push(cell); cell = ''; }
      else if (c === '\n' || c === '\r') {
        if (c === '\r' && text.charAt(i + 1) === '\n') i++;
        row.push(cell); rows.push(row); row = []; cell = '';
      } else cell += c;
    }
    if (cell !== '' || row.length) { row.push(cell); rows.push(row); }
    /* columns are found by their row-1 title, so Soline can reorder them: "Small line (optional)" is "small line" */
    var keys = (rows.shift() || []).map(function (h) { return h.toLowerCase().replace(/\(.*?\)/g, '').replace(/\s+/g, ' ').trim(); });
    return { keys: keys, rows: rows.map(function (r) {
      var o = {};
      keys.forEach(function (k, j) { if (k) o[k] = String(r[j] || '').trim(); });
      return o;
    }) };
  }
  /* A web address without https://, a bare email or a bare phone number still works; anything that isn't a
     web, email, phone or text link (javascript:, data:) is dropped. */
  function cleanLink(raw) {
    var s = String(raw || '').trim(), u;
    if (!s) return '';
    if (/^[^\s@\/:]+@[^\s@\/]+\.[a-z]{2,}$/i.test(s)) s = 'mailto:' + s;
    else if (/^\+?[\d\s().-]{10,}$/.test(s)) s = 'tel:' + s.replace(/[^\d+]/g, '');
    else if (/^[a-z0-9-]+(\.[a-z0-9-]+)+(\/|\?|#|$)/i.test(s)) s = 'https://' + s;
    try { u = new URL(s, location.href); } catch (e) { return ''; }
    return /^(https?|mailto|tel|sms):$/.test(u.protocol) ? u.href : '';
  }
  function shown(v) { return /^(true|yes|y|x|1)$/i.test(v || ''); }
  /* rows of a published tab, or null when it can't be read or lacks the columns (an unpublished Sheet answers
     with a web page, not CSV) */
  function sheetRows(url, need, done) {
    var ended = false, ctl = window.AbortController ? new AbortController() : null;
    function end(rows) { if (!ended) { ended = true; clearTimeout(timer); done(rows); } }
    var timer = setTimeout(function () { if (ctl) ctl.abort(); end(null); }, 8000);
    if (!url || !window.fetch) return end(null);
    fetch(url, { cache: 'no-store', signal: ctl ? ctl.signal : undefined })
      .then(function (r) { if (!r.ok) throw new Error('HTTP ' + r.status); return r.text(); })
      .then(function (text) {
        var t = readCsv(text);
        end(need.every(function (k) { return t.keys.indexOf(k) >= 0; }) ? t.rows : null);
      })['catch'](function () { end(null); });
  }
  function el(tag, cls, text) {
    var e = d.createElement(tag);
    if (cls) e.className = cls;
    if (text) e.textContent = text;
    return e;
  }
  function linkItem(text, href, small) {
    var li = d.createElement('li'), a = el('a', 'sw-lk-item'), s = d.createElement('span');
    a.href = href;
    s.appendChild(el('b', '', text));
    if (small) s.appendChild(el('small', '', small));
    a.appendChild(s);
    a.insertAdjacentHTML('beforeend', ICON_CHEV);
    li.appendChild(a);
    return li;
  }
  function action(cls, href, text) { var a = el('a', cls, text); a.href = href; return a; }
  function linkPage(root) {
    var list = root.querySelector('.sw-lk-list'), oh = root.querySelector('.sw-lk-oh'), form = root.querySelector('#swfl-open-house');
    var want = new URLSearchParams(location.search).get('home') || '';

    /* the buttons: wait up to 1.5 s for the Sheet before showing the page's own list, so a link Soline just
       took out doesn't flash up first */
    var linksUrl = root.getAttribute('data-links-csv');
    if (list && linksUrl) {
      list.classList.add('sw-lk-wait');
      var reveal = setTimeout(function () { list.classList.remove('sw-lk-wait'); }, 1500);
      sheetRows(linksUrl, ['show', 'button text', 'link'], function (rows) {
        var items = (rows || []).filter(function (r) { return shown(r.show) && r['button text'] && cleanLink(r.link); });
        if (items.length) {
          list.textContent = '';
          items.forEach(function (r) { list.appendChild(linkItem(r['button text'], cleanLink(r.link), r['small line'])); });
        }
        clearTimeout(reveal);
        list.classList.remove('sw-lk-wait');
      });
    }

    /* the sign-in: the texting box shows once a phone number is typed */
    var F = form && form.elements, pick = form && form.querySelector('.sw-oh-pick'), sel = pick && pick.querySelector('select');
    var at = root.querySelector('.sw-oh-at');
    function setHome(v) { if (F && F.open_house_address) F.open_house_address.value = v; }
    function showAt(v) { if (at && v) { at.textContent = v; at.hidden = false; } }
    if (form) {
      var sms = form.querySelector('.sw-check');
      var phone = function () {
        var has = !!F.phone.value.trim();
        sms.hidden = !has;
        if (!has) sms.querySelector('input').checked = false;
      };
      if (F.phone && sms) { F.phone.addEventListener('input', phone); phone(); }
      if (sel) sel.addEventListener('change', function () { setHome(sel.value); });
      window.addEventListener('submit', function (e) { if (e.target === form && sel && !pick.hidden) setHome(sel.value); }, true);
      if (want) { setHome(want); showAt(want); }   /* from an open-house card on /links */
    }

    /* the open houses ticked in the Sheet: cards on /links, and which home on /open-house */
    var ohUrl = root.getAttribute('data-open-house-csv');
    if (ohUrl && (oh || form)) sheetRows(ohUrl, ['show', 'address'], function (rows) {
      var homes = (rows || []).filter(function (r) { return shown(r.show) && r.address; });
      if (!homes.length) return;
      if (oh) {
        var ul = oh.querySelector('.sw-lk-ohs');
        oh.querySelector('.sw-lk-h').textContent = homes.length > 1 ? 'Open houses' : 'Open house';
        homes.forEach(function (h) {
          var li = el('li', 'sw-lk-ohc sw-dark'), acts = el('div', 'sw-lk-oh-acts'), page = cleanLink(h['listing page']);
          var street = /^([^,]+),\s*(.+)$/.exec(h.address);   /* "1150 SE 36th St, Cape Coral": the town on its own line */
          if (h.when) li.appendChild(el('p', 'sw-lk-oh-when', h.when));
          li.appendChild(el('p', 'sw-lk-oh-addr', street ? street[1] : h.address));
          if (street) li.appendChild(el('p', 'sw-lk-oh-town', street[2]));
          acts.appendChild(action('sw-btn sw-lk-sand', '/open-house?home=' + encodeURIComponent(h.address), 'Sign in'));
          acts.appendChild(action('sw-btn sw-lk-ghost', 'https://www.google.com/maps/dir/?api=1&destination=' + encodeURIComponent(h.address), 'Directions'));
          if (page) acts.appendChild(action('sw-btn sw-lk-ghost', page, 'See the home'));
          li.appendChild(acts);
          ul.appendChild(li);
        });
        oh.hidden = false;
      }
      if (form && homes.length === 1) { setHome(homes[0].address); showAt(homes[0].address); }
      else if (form && sel) {
        if (at) at.hidden = true;
        sel.appendChild(new Option('Choose the home', ''));
        homes.forEach(function (h) { sel.appendChild(new Option(h.address, h.address, false, h.address === want)); });
        sel.required = true;
        pick.hidden = false;
        setHome(sel.value);
      }
    });
  }

  ready(function () {
    var lk = d.querySelector('.sw-lk');
    if (lk) linkPage(lk);

    /* mobile menu */
    var nav = d.querySelector('.sw-nav'), menu = d.querySelector('.sw-menu-btn');
    if (nav && menu) {
      menu.addEventListener('click', function () {
        var open = nav.classList.toggle('sw-menu-open');
        menu.setAttribute('aria-expanded', open ? 'true' : 'false');
      });
      each(nav.querySelectorAll('.sw-mpanel a'), function (a) {
        a.addEventListener('click', function () { nav.classList.remove('sw-menu-open'); menu.setAttribute('aria-expanded', 'false'); });
      });
    }

    /* "Which area fits you?": the areas with the most picked tags light up */
    var match = d.getElementById('sw-match');
    if (match) {
      var chips = match.querySelectorAll('.sw-chip'), cards = match.querySelectorAll('.sw-area');
      var say = match.querySelector('.sw-mstat p'), clear = match.querySelector('.sw-clear');
      var picked = [];
      var update = function () {
        var best = 0, scores = [];
        each(cards, function (c, i) {
          var tags = c.getAttribute('data-tags').split(' ');
          scores[i] = picked.filter(function (p) { return tags.indexOf(p) >= 0; }).length;
          best = Math.max(best, scores[i]);
        });
        each(cards, function (c, i) { c.classList.toggle('sw-on', picked.length > 0 && best > 0 && scores[i] === best); });
        each(chips, function (b) { b.setAttribute('aria-pressed', picked.indexOf(b.getAttribute('data-tag')) >= 0 ? 'true' : 'false'); });
        match.classList.toggle('sw-picking', picked.length > 0);
        clear.hidden = picked.length === 0;
        var winners = [];
        each(cards, function (c, i) { if (best > 0 && scores[i] === best) winners.push(c.querySelector('h3').textContent); });
        var one = winners.length === 1;
        say.textContent = !picked.length ? 'Pick one or more to see which areas fit.'
          : best === picked.length ? (one ? winners[0] + ' has everything you picked.' : 'These areas have everything you picked.')
          : best > 0 ? (one ? 'No area has all of these. ' + winners[0] + ' comes closest.' : 'No single area has all of these. These come closest.')
          : 'No area matches that yet.';
      };
      each(chips, function (b) {
        b.addEventListener('click', function () {
          var t = b.getAttribute('data-tag'), k = picked.indexOf(t);
          if (k >= 0) picked.splice(k, 1); else picked.push(t);
          update();
        });
      });
      clear.addEventListener('click', function () { picked = []; update(); chips[0].focus(); });
      update();
    }

    /* boat-time address box: opens the map for that address. A plain box, not a form, so GHL's
       tracking script does not turn every typed address into a blank contact. */
    var rin = d.getElementById('sw-addr'), rgo = d.getElementById('sw-addr-go');
    if (rin && rgo) {
      var go = function () {
        var v = rin.value.trim();
        if (!v) { rin.focus(); return; }
        location.href = '/boat-time?address=' + encodeURIComponent(v);
      };
      rgo.addEventListener('click', go);
      rin.addEventListener('keydown', function (e) { if (e.key === 'Enter') { e.preventDefault(); go(); } });
    }

    /* home hero video: a pause button (it loops for as long as the page is open), and no autoplay
       for visitors who ask for reduced motion (the CSS shows the still photo instead) */
    var vid = d.getElementById('sw-video'), vbtn = d.getElementById('sw-vpause');
    if (vid) {
      if (window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches) { vid.removeAttribute('autoplay'); vid.pause(); }
      if (vbtn) {
        vbtn.addEventListener('click', function () {
          var paused = vbtn.classList.contains('sw-paused');
          if (paused) { var p = vid.play(); if (p && p.catch) p.catch(function () {}); } else vid.pause();
          vbtn.classList.toggle('sw-paused', !paused);
          vbtn.setAttribute('aria-label', paused ? 'Pause the video' : 'Play the video');
        });
      }
    }

    /* boat time by area: each button carries its area's numbers (area_stats.py writes them). On phones a
       dropdown built from the same buttons takes their place, so every area fits in one line. Cape Coral's
       buttons (data-canal) time the ride to open water, as on the Cape Coral map. */
    var areaBtns = d.querySelectorAll('.sw-chip[data-zip]'), areaPick = null, amap = null;

    /* ...and on a map (Dec 16), so the panel keeps its height however many areas there are. The buttons sit on a
       drawing of the coast (swfl/area_map.py) at the middle of their homes (data-x, data-y: 10 m units, y south).
       It opens on the chosen area and its neighbors (Naples), and moves like the boat-time map: drag with the mouse
       or two fingers, zoom with the buttons, a pinch or Ctrl/Cmd + scroll; one finger and plain scrolling still
       scroll the page. A label with no room beside its dot shrinks to the dot. */
    var AREA_MAP = TOOL_ORIGIN + '/southcapefl-canal-tool/swfl/assets/area-map.svg';
    function areaMap(group) {
      var pins = [], i;
      for (i = 0; i < areaBtns.length; i++) {
        var b0 = areaBtns[i];
        if (!b0.hasAttribute('data-x')) return null;
        pins.push({ b: b0, x: +b0.getAttribute('data-x'), y: +b0.getAttribute('data-y'), w: 0, h: 0 });
      }
      var el = function (tag, cls) { var e = d.createElement(tag); e.className = cls; return e; };
      var box = el('div', 'sw-amap'), stage = el('div', 'sw-amap-stage'), layer = el('div', 'sw-amap-pins'),
          ctl = el('div', 'sw-amap-ctl'), tip = el('div', 'sw-amap-tip');
      box.setAttribute('role', 'group');
      box.setAttribute('aria-label', 'Map of the areas');
      tip.setAttribute('aria-hidden', 'true');
      box.appendChild(stage); box.appendChild(layer); box.appendChild(ctl); box.appendChild(tip);
      each(pins, function (p) { p.b.classList.add('sw-apin'); layer.appendChild(p.b); });
      group.parentNode.insertBefore(box, group);
      group.parentNode.removeChild(group);

      var W = 0, H = 0, svg = null, view = { cx: 0, cy: 0, s: 0.1 }, frame = 0, tipTimer = 0;
      var MAX_S = 0.3, GAP = 12;
      /* the map's reach: the areas with a margin, trimmed to the drawing once it has loaded */
      var ext = { x0: Infinity, y0: Infinity, x1: -Infinity, y1: -Infinity };
      each(pins, function (p) {
        ext.x0 = Math.min(ext.x0, p.x - 1500); ext.x1 = Math.max(ext.x1, p.x + 1500);
        ext.y0 = Math.min(ext.y0, p.y - 1500); ext.y1 = Math.max(ext.y1, p.y + 1500);
      });
      var minS = function () { return H / (ext.y1 - ext.y0); };   /* never taller than the drawing; it is wide enough */
      var clampS = function (s) { return Math.max(minS(), Math.min(MAX_S, s)); };
      function clampView() {
        var hw = W / 2 / view.s, hh = H / 2 / view.s;
        view.cx = hw * 2 >= ext.x1 - ext.x0 ? (ext.x0 + ext.x1) / 2 : Math.max(ext.x0 + hw, Math.min(ext.x1 - hw, view.cx));
        view.cy = hh * 2 >= ext.y1 - ext.y0 ? (ext.y0 + ext.y1) / 2 : Math.max(ext.y0 + hh, Math.min(ext.y1 - hh, view.cy));
      }
      /* show these areas, leaving room for the labels, which sit to the right of their dots when they can */
      function fit(list) {
        var x0 = Infinity, x1 = -Infinity, y0 = Infinity, y1 = -Infinity, L = 40, R = 150, T = 34, B = 64;
        each(list, function (p) { x0 = Math.min(x0, p.x); x1 = Math.max(x1, p.x); y0 = Math.min(y0, p.y); y1 = Math.max(y1, p.y); });
        view.s = clampS(Math.min((W - L - R) / Math.max(x1 - x0, 1), (H - T - B) / Math.max(y1 - y0, 1)));
        view.cx = x0 - L / view.s + W / 2 / view.s;
        view.cy = (y0 + y1) / 2;
        clampView(); draw();
      }
      function hint(text) {
        tip.textContent = text; tip.classList.add('sw-on');
        clearTimeout(tipTimer); tipTimer = setTimeout(function () { tip.classList.remove('sw-on'); }, 1600);
      }
      function zoomAt(px, py, f) {
        var mx = view.cx + (px - W / 2) / view.s, my = view.cy + (py - H / 2) / view.s, s = clampS(view.s * f);
        view.cx = mx - (px - W / 2) / s; view.cy = my - (py - H / 2) / s; view.s = s;
        clampView(); draw();
      }
      function measure() {
        W = box.clientWidth; H = box.clientHeight;
        each(pins, function (p) {
          p.b.classList.remove('sw-apin--dot', 'sw-apin--off');
          p.w = p.b.offsetWidth; p.h = p.b.offsetHeight;
        });
      }
      function draw() { if (!frame) frame = requestAnimationFrame(render); }
      function render() {
        frame = 0;
        if (!W || !H) return;
        var vx = view.cx - W / 2 / view.s, vy = view.cy - H / 2 / view.s, s = view.s;
        if (svg) svg.setAttribute('viewBox', vx + ' ' + vy + ' ' + W / s + ' ' + H / s);
        /* what labels may not cover: the zoom buttons and every dot */
        var c = ctl.getBoundingClientRect(), m = box.getBoundingClientRect();
        var taken = [[c.left - m.left - 4, c.top - m.top - 4, c.width + 8, c.height + 8]];
        each(pins, function (p) {
          p.px = (p.x - vx) * s; p.py = (p.y - vy) * s;
          var cr = taken[0];   /* a dot under the zoom buttons waits until the map moves */
          p.on = p.px > -8 && p.px < W + 8 && p.py > -8 && p.py < H + 8 &&
            !(p.px > cr[0] - 8 && p.px < cr[0] + cr[2] + 8 && p.py > cr[1] - 8 && p.py < cr[1] + cr[3] + 8);
          if (p.on) taken.push([p.px - 8, p.py - 8, 16, 16]);
        });
        var free = function (r, own) {
          if (r[0] < 4 || r[1] < 4 || r[0] + r[2] > W - 4 || r[1] + r[3] > H - 4) return false;
          for (var k = 0; k < taken.length; k++) {
            var t = taken[k];
            if (t === own) continue;
            if (r[0] < t[0] + t[2] && t[0] < r[0] + r[2] && r[1] < t[1] + t[3] && t[1] < r[1] + r[3]) return false;
          }
          return true;
        };
        /* the chosen area labels first, then the rest in the page's order */
        var order = pins.slice().sort(function (a, b) {
          return (b.b.getAttribute('aria-pressed') === 'true') - (a.b.getAttribute('aria-pressed') === 'true');
        });
        each(order, function (p) {
          var b = p.b, dot = null, k, chosen = b.getAttribute('aria-pressed') === 'true';
          b.classList.toggle('sw-apin--off', !p.on);
          if (!p.on) return;
          for (k = 1; k < taken.length; k++) if (taken[k][0] === p.px - 8 && taken[k][1] === p.py - 8) { dot = taken[k]; break; }
          var sides = [['r', p.px + GAP, p.py - p.h / 2], ['l', p.px - GAP - p.w, p.py - p.h / 2],
                       ['t', p.px - p.w / 2, p.py - GAP - p.h], ['b', p.px - p.w / 2, p.py + GAP]];
          for (k = 0; k < sides.length; k++) {
            var r = [sides[k][1], sides[k][2], p.w, p.h];
            /* the chosen area always shows its name; the others make room for it */
            if (chosen ? r[0] >= 4 && r[1] >= 4 && r[0] + r[2] <= W - 4 && r[1] + r[3] <= H - 4 : free(r, dot)) {
              taken.push(r);
              b.classList.remove('sw-apin--dot');
              b.setAttribute('data-side', sides[k][0]);
              b.style.left = r[0] + 'px'; b.style.top = r[1] + 'px';
              return;
            }
          }
          b.classList.add('sw-apin--dot');
          b.removeAttribute('data-side');
          b.style.left = (p.px - 12) + 'px'; b.style.top = (p.py - 12) + 'px';
        });
      }

      var zin = el('button', 'sw-amap-btn'), zout = el('button', 'sw-amap-btn'), all = el('button', 'sw-amap-btn sw-amap-all');
      zin.type = zout.type = all.type = 'button';
      all.textContent = 'All areas';
      zout.textContent = '\u2212'; zout.setAttribute('aria-label', 'Zoom out');
      zin.textContent = '+'; zin.setAttribute('aria-label', 'Zoom in');
      ctl.appendChild(all); ctl.appendChild(zout); ctl.appendChild(zin);
      zin.addEventListener('click', function () { zoomAt(W / 2, H / 2, 1.6); });
      zout.addEventListener('click', function () { zoomAt(W / 2, H / 2, 1 / 1.6); });
      all.addEventListener('click', function () { fit(pins); });

      /* mouse: drag to move; a drag is never a click on the area under it */
      var drag = null, dragged = false;
      box.addEventListener('mousedown', function (e) {
        if (e.button !== 0 || ctl.contains(e.target)) return;
        drag = { x: e.clientX, y: e.clientY, cx: view.cx, cy: view.cy, moved: false };
      });
      window.addEventListener('mousemove', function (e) {
        if (!drag) return;
        var dx = e.clientX - drag.x, dy = e.clientY - drag.y;
        if (!drag.moved && Math.abs(dx) + Math.abs(dy) < 5) return;
        if (!drag.moved) { drag.moved = true; box.classList.add('sw-amap-drag'); }
        e.preventDefault();
        view.cx = drag.cx - dx / view.s; view.cy = drag.cy - dy / view.s; clampView(); draw();
      });
      window.addEventListener('mouseup', function () {
        if (!drag) return;
        dragged = drag.moved; drag = null; box.classList.remove('sw-amap-drag');
        setTimeout(function () { dragged = false; }, 0);
      });
      box.addEventListener('click', function (e) { if (dragged) { e.stopPropagation(); e.preventDefault(); } }, true);
      box.addEventListener('wheel', function (e) {
        if (!(e.ctrlKey || e.metaKey)) { hint(/Mac|iP/.test(navigator.platform) ? 'Hold \u2318 and scroll to zoom' : 'Hold Ctrl and scroll to zoom'); return; }
        e.preventDefault();
        var r = box.getBoundingClientRect();
        zoomAt(e.clientX - r.left, e.clientY - r.top, Math.exp(-e.deltaY * 0.0022));
      }, { passive: false });

      /* touch: one finger scrolls the page; two move and pinch the map */
      var pinch = null, swipe = null;
      var tpos = function (t) { var r = box.getBoundingClientRect(); return [t.clientX - r.left, t.clientY - r.top]; };
      box.addEventListener('touchstart', function (e) {
        if (e.touches.length === 2) {
          e.preventDefault();
          var a = tpos(e.touches[0]), c2 = tpos(e.touches[1]), mx = (a[0] + c2[0]) / 2, my = (a[1] + c2[1]) / 2;
          pinch = { d: Math.hypot(a[0] - c2[0], a[1] - c2[1]) || 1, s: view.s,
                    wx: view.cx + (mx - W / 2) / view.s, wy: view.cy + (my - H / 2) / view.s };
          swipe = null;
        } else if (e.touches.length === 1) {
          var q = tpos(e.touches[0]); swipe = { x: q[0], y: q[1], told: false };
        }
      }, { passive: false });
      box.addEventListener('touchmove', function (e) {
        if (pinch && e.touches.length === 2) {
          e.preventDefault();
          var a = tpos(e.touches[0]), c2 = tpos(e.touches[1]), mx = (a[0] + c2[0]) / 2, my = (a[1] + c2[1]) / 2;
          view.s = clampS(pinch.s * Math.hypot(a[0] - c2[0], a[1] - c2[1]) / pinch.d);
          view.cx = pinch.wx - (mx - W / 2) / view.s; view.cy = pinch.wy - (my - H / 2) / view.s;
          clampView(); draw();
        } else if (swipe && e.touches.length === 1 && !swipe.told) {
          var q = tpos(e.touches[0]), dx = Math.abs(q[0] - swipe.x), dy = Math.abs(q[1] - swipe.y);
          if (dx > 12 && dx > dy) { swipe.told = true; hint('Use two fingers to move the map'); }
        }
      }, { passive: false });
      box.addEventListener('touchend', function (e) { if (e.touches.length < 2) pinch = null; if (!e.touches.length) swipe = null; });
      box.addEventListener('gesturestart', function (e) { e.preventDefault(); });

      /* a keyboard visitor tabbing to an area off the map brings it into view */
      each(pins, function (p) {
        p.b.addEventListener('focus', function () { if (!p.on) { view.cx = p.x; view.cy = p.y; clampView(); draw(); } });
      });

      /* the first view, once the map has a size (phones keep the dropdown and hide the map) */
      var started = false;
      function start() {
        measure();
        if (started || !W || !H) return;
        started = true;
        var first = pins[0];
        each(pins, function (p) { if (p.b.getAttribute('aria-pressed') === 'true') first = p; });
        fit(pins.filter(function (p) { return Math.hypot(p.x - first.x, p.y - first.y) < 1900; }));
      }
      start();
      if (d.fonts && d.fonts.ready) d.fonts.ready.then(function () { if (started) { measure(); draw(); } });
      if (window.ResizeObserver) new ResizeObserver(function () {
        if (!started) start();
        else if (box.clientWidth !== W || box.clientHeight !== H) { measure(); if (W && H) { clampView(); draw(); } }
      }).observe(box);

      /* the drawing of the coast loads once the panel is near */
      var load = function () {
        if (load.done) return; load.done = true;
        fetch(AREA_MAP).then(function (r) { if (!r.ok) throw r; return r.text(); }).then(function (text) {
          stage.innerHTML = text;
          svg = stage.querySelector('svg');
          var vb = svg && (svg.getAttribute('viewBox') || '').split(' ').map(Number);
          if (vb && vb.length === 4) {
            ext.x0 = Math.max(ext.x0, vb[0]); ext.y0 = Math.max(ext.y0, vb[1]);
            ext.x1 = Math.min(ext.x1, vb[0] + vb[2]); ext.y1 = Math.min(ext.y1, vb[1] + vb[3]);
          }
          clampView(); draw();
        }).catch(function () {});
      };
      if ('IntersectionObserver' in window) {
        new IntersectionObserver(function (es) { if (es[0].isIntersecting) load(); }, { rootMargin: '600px 0px' }).observe(box);
      } else load();

      return {
        /* the dropdown's pick: keep it on the map */
        show: function (b) {
          if (!started) return;
          for (var k = 0; k < pins.length; k++) if (pins[k].b === b && !pins[k].on) { view.cx = pins[k].x; view.cy = pins[k].y; clampView(); }
          draw();
        }
      };
    }
    function showArea(b) {
      var g = function (k) { return b.getAttribute('data-' + k); };
      var set = function (id, text) { var el = d.getElementById(id); if (el) el.textContent = text; };
      var canal = b.hasAttribute('data-canal');
      each(areaBtns, function (o, k) {
        o.setAttribute('aria-pressed', o === b ? 'true' : 'false');
        if (o === b && areaPick) areaPick.value = String(k);
      });
      set('sw-a-median', g('median') + ' min');
      set('sw-a-median-l', canal ? 'Typical ride to open water' : 'Typical ride to the Gulf');
      set('sw-a-range', g('range'));
      set('sw-a-nobridge', g('nobridge') + '%');
      set('sw-a-pass', g('pass'));
      set('sw-a-pass-l', canal ? 'Where most homes reach open water' : 'Where most homes reach the Gulf');
      set('sw-a-note', g('homes') + ' waterfront addresses in ' + g('zip') + ': ' + g('where') + '.' +
        (canal ? ' Times at 8 mph along the canals to open water.' : ' Times at 25 mph in open water.'));
      if (amap) amap.show(b);
    }
    each(areaBtns, function (b) { b.addEventListener('click', function () { showArea(b); }); });
    var bya = d.querySelector('.sw-bya'), areaChips = bya && bya.querySelector('.sw-chips');
    if (areaChips && areaBtns.length) {
      areaPick = d.createElement('select');
      areaPick.className = 'sw-input sw-a-pick';
      areaPick.setAttribute('aria-labelledby', 'sw-bya-h');
      each(areaBtns, function (b, k) {   // by position: two areas can share a ZIP (Matlacha and NW Cape Coral)
        var o = d.createElement('option');
        o.value = String(k);
        o.textContent = b.firstChild.textContent.trim() + ' (' + b.getAttribute('data-zip') + ')';
        o.selected = b.getAttribute('aria-pressed') === 'true';
        areaPick.appendChild(o);
      });
      areaPick.addEventListener('change', function () { showArea(areaBtns[+areaPick.value]); });
      areaChips.parentNode.insertBefore(areaPick, areaChips);
      bya.classList.add('sw-bya-js');
      amap = areaMap(areaChips);
    }

    /* life on the water: the photo strip scrolls sideways (trackpad, shift + wheel, touch, arrow keys once
       focused, or drag with the mouse). Until the visitor scrolls it, it drifts slowly, pausing while hovered or
       focused; it never drifts for visitors who ask for reduced motion. The photos are listed twice, so the drift
       loops without a jump. */
    var strip = d.querySelector('.sw-strip');
    if (strip) {
      var drifting = !(window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches);
      var held = false, onScreen = true, last = 0, carry = 0, dragX = null, dragLeft = 0;
      var stopDrift = function () { drifting = false; };
      if ('IntersectionObserver' in window) {
        new IntersectionObserver(function (es) {
          onScreen = es[0].isIntersecting;
          /* load every photo once the strip is near, so a fast scroll never meets a blank */
          if (onScreen) each(strip.querySelectorAll('img[loading="lazy"]'), function (im) { im.loading = 'eager'; });
        }, { rootMargin: '400px 0px' }).observe(strip);
      }
      strip.addEventListener('wheel', function (e) { if (e.shiftKey || Math.abs(e.deltaX) > Math.abs(e.deltaY)) stopDrift(); }, { passive: true });
      strip.addEventListener('touchstart', stopDrift, { passive: true });
      strip.addEventListener('keydown', stopDrift);
      strip.addEventListener('mouseenter', function () { held = true; });
      strip.addEventListener('mouseleave', function () { held = false; });
      strip.addEventListener('focusin', function () { held = true; });
      strip.addEventListener('focusout', function () { held = false; });
      strip.addEventListener('pointerdown', function (e) {
        if (e.pointerType !== 'mouse' || e.button !== 0) return;
        stopDrift(); dragX = e.clientX; dragLeft = strip.scrollLeft;
        strip.classList.add('sw-dragging');
        if (strip.setPointerCapture) strip.setPointerCapture(e.pointerId);
      });
      strip.addEventListener('pointermove', function (e) { if (dragX !== null) strip.scrollLeft = dragLeft - (e.clientX - dragX); });
      var endDrag = function () { dragX = null; strip.classList.remove('sw-dragging'); };
      strip.addEventListener('pointerup', endDrag);
      strip.addEventListener('pointercancel', endDrag);
      var tick = function (t) {
        if (!drifting) return;
        if (last && !held && onScreen) {
          carry += (t - last) * 0.03;   /* 30 px a second */
          var px = Math.floor(carry);
          if (px) {
            carry -= px; strip.scrollLeft += px;
            var half = strip.scrollWidth / 2;
            if (strip.scrollLeft >= half) strip.scrollLeft -= half;
          }
        }
        last = t;
        requestAnimationFrame(tick);
      };
      if (drifting) requestAnimationFrame(tick);
    }

    /* boat-time map: hand it ?address= (by message: changing the frame's src races its first load),
       size the frame to its content, and gate the answer */
    var frame = d.getElementById('scf-frame');
    if (frame) {
      var q = new URLSearchParams(location.search), area = q.get('area') || '';
      /* ?area= (from the home page's area names) opens the map on that area */
      var AREA_NAMES = { 'naples': 'Naples', 'marco-island': 'Marco Island', 'goodland': 'Goodland', 'bonita-springs': 'Bonita Springs',
        'estero': 'Estero', 'fort-myers': 'Fort Myers', 'fort-myers-beach': 'Fort Myers Beach', 'sanibel': 'Sanibel or Captiva',
        'north-fort-myers': 'North Fort Myers', 'pine-island': 'Pine Island or Matlacha', 'boca-grande': 'Boca Grande',
        'cape-coral': 'Cape Coral' };
      var h1 = d.querySelector('.sw-sub .sw-h1');
      // Cape Coral's times run to open water, as on the Cape Coral map
      if (AREA_NAMES[area] && h1) h1.textContent = area === 'cape-coral' ? 'How far is open water from your Cape Coral dock?'
        : 'How far is the Gulf from your ' + AREA_NAMES[area] + ' dock?';
      var gate = boatGate(frame, q.get('address') || '', AREA_NAMES[area] ? area : '');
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
    var params = new URLSearchParams(location.search), msg = d.getElementById('sw-m');
    if (msg && params.get('address') && !msg.value) {
      var line = 'I’d like to talk about ' + params.get('address');
      if (params.get('minutes')) line += ' (' + params.get('minutes') + (params.get('water') === 'canal'
        ? ' min to open water' + (params.get('exit') ? ', ' + params.get('exit') : '')
        : ' min to the Gulf' + (params.get('exit') ? ' through ' + params.get('exit') : '')) + ')';
      msg.value = line + '.';
    }

    /* listing pages: the photo row's arrows move one photo at a time (touch, trackpad and the arrow keys scroll it
       natively), and the boat route draws itself once its map is on screen. No motion for visitors who ask for less. */
    var still = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
    each(d.querySelectorAll('[data-gal]'), function (g) {
      var track = g.querySelector('.sw-gal-track'), prev = g.querySelector('.sw-gal-prev'), next = g.querySelector('.sw-gal-next');
      if (!track || !prev || !next) return;
      var sync = function () {
        prev.disabled = track.scrollLeft <= 2;
        next.disabled = track.scrollLeft >= track.scrollWidth - track.clientWidth - 2;
      };
      var step = function (dir) {
        var img = track.querySelector('img');
        track.scrollBy({ left: dir * ((img ? img.getBoundingClientRect().width : 600) + 12), behavior: still ? 'auto' : 'smooth' });
      };
      prev.addEventListener('click', function () { step(-1); });
      next.addEventListener('click', function () { step(1); });
      track.addEventListener('scroll', sync, { passive: true });
      window.addEventListener('resize', sync);
      sync();
    });
    var lmap = d.querySelector('.sw-lmap');
    if (lmap && !still && 'IntersectionObserver' in window) {
      lmap.classList.add('sw-armed');
      var seen = new IntersectionObserver(function (es) {
        if (es[0].isIntersecting) { lmap.classList.add('sw-in'); seen.disconnect(); }
      }, { threshold: 0.35 });
      seen.observe(lmap);
    }

    /* lead forms: GHL's tracking script records the submission; the thank-you shows in place */
    each(d.querySelectorAll('form.sw-lead'), function (f) {
      f.addEventListener('submit', function (ev) {
        ev.preventDefault();
        if (f.checkValidity && !f.checkValidity()) { if (f.reportValidity) f.reportValidity(); return; }
        if (window.dataLayer) window.dataLayer.push({ event: 'lead_form', form: f.getAttribute('name') });
        setTimeout(function () {
          f.classList.add('sw-sent');
          var ok = f.querySelector('.sw-ok');
          if (ok) { ok.setAttribute('tabindex', '-1'); ok.focus(); }
        }, 350);
      });
    });
  });
})();
