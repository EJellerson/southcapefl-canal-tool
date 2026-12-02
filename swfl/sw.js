/* Soline Jellerson, Southwest Florida (solinesellsswfl.com): menu, area matcher, boat-time address box,
   lead forms. Vanilla JS, no dependencies; every page reads fine without it. */
(function () {
  var d = document;
  function ready(fn) { if (d.readyState !== 'loading') fn(); else d.addEventListener('DOMContentLoaded', fn); }
  function each(list, fn) { Array.prototype.forEach.call(list, fn); }

  /* GHL's tracking script records a form as soon as its submit button is clicked, even with a required
     field still empty, which leaves blank contacts. Keep those clicks from reaching it; the browser still
     shows its own "please fill in this field" message. Only our own forms, inside .sw. */
  window.addEventListener('click', function (e) {
    var b = e.target && e.target.closest ? e.target.closest('button[type="submit"], input[type="submit"]') : null;
    var f = b && b.form;
    if (f && !f.noValidate && f.closest('.sw') && f.checkValidity && !f.checkValidity()) e.stopPropagation();
  }, true);

  ready(function () {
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

    /* "Which coast fits you?": the areas with the most picked tags light up */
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

    /* contact form: prefill from the boat-time tool's "talk to Soline" link */
    var params = new URLSearchParams(location.search), msg = d.getElementById('sw-m');
    if (msg && params.get('address') && !msg.value) {
      var line = 'I’d like to talk about ' + params.get('address');
      if (params.get('minutes')) line += ' (' + params.get('minutes') + ' min to the Gulf' + (params.get('exit') ? ' through ' + params.get('exit') : '') + ')';
      msg.value = line + '.';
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
