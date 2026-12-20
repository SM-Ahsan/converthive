/* Cookie consent + optional Google Analytics / AdSense loader.
   Nothing from Google is loaded until the visitor opts in. The choice is stored in localStorage ("ch-consent"). */
(function () {
  'use strict';
  var C = window.CH_CFG || {}, KEY = 'ch-consent', D = document;
  var loaded = { ga: false, ads: false };
  window.dataLayer = window.dataLayer || [];
  function gtag() { window.dataLayer.push(arguments); }
  window.gtag = window.gtag || gtag;
  gtag('consent', 'default', { ad_storage: 'denied', ad_user_data: 'denied', ad_personalization: 'denied', analytics_storage: 'denied' });

  function read() { try { var v = JSON.parse(localStorage.getItem(KEY)); return v && v.v === 1 ? v : null; } catch (e) { return null; } }
  function save(a, d) { var v = { v: 1, analytics: !!a, ads: !!d, t: Date.now() }; try { localStorage.setItem(KEY, JSON.stringify(v)); } catch (e) { /* storage blocked */ } return v; }
  function addScript(src, attrs) { var s = D.createElement('script'); s.async = true; s.src = src; for (var k in (attrs || {})) s.setAttribute(k, attrs[k]); D.head.appendChild(s); }
  function wipe(prefixes) {
    D.cookie.split(';').forEach(function (c) {
      var n = c.split('=')[0].trim();
      if (prefixes.some(function (p) { return n.indexOf(p) === 0; })) {
        [location.hostname, '.' + location.hostname, ''].forEach(function (dom) { D.cookie = n + '=; expires=Thu, 01 Jan 1970 00:00:00 GMT; path=/' + (dom ? '; domain=' + dom : ''); });
      }
    });
  }
  function apply(v, prev) {
    if (v.analytics && C.ga && !loaded.ga) {
      loaded.ga = true;
      addScript('https://www.googletagmanager.com/gtag/js?id=' + encodeURIComponent(C.ga));
      gtag('js', new Date());
      gtag('consent', 'update', { analytics_storage: 'granted' });
      gtag('config', C.ga, { anonymize_ip: true });
    }
    if (v.ads && C.ads && !loaded.ads) {
      loaded.ads = true;
      gtag('consent', 'update', { ad_storage: 'granted', ad_user_data: 'granted', ad_personalization: 'granted' });
      addScript('https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=' + encodeURIComponent(C.ads), { crossorigin: 'anonymous' });
    }
    if (prev && prev.analytics && !v.analytics) { gtag('consent', 'update', { analytics_storage: 'denied' }); wipe(['_ga', '_gid', '_gat']); }
    if (prev && prev.ads && !v.ads) { gtag('consent', 'update', { ad_storage: 'denied', ad_user_data: 'denied', ad_personalization: 'denied' }); wipe(['__gads', '__gpi', 'IDE', 'DSID']); }
  }
  window.chTrack = function (name, params) { if (loaded.ga) { try { gtag('event', name, params || {}); } catch (e) { /* ignore */ } } };

  var cur = read();
  if (cur) apply(cur, null);

  var banner = null, modal = null, lastFocus = null;
  function el(html) { var t = D.createElement('div'); t.innerHTML = html.trim(); return t.firstChild; }
  function closeAll() { if (banner) { banner.remove(); banner = null; } if (modal) { modal.remove(); modal = null; D.removeEventListener('keydown', onKey); if (lastFocus && lastFocus.focus) lastFocus.focus(); } }
  function decide(a, d) { var prev = read(); var v = save(a, d); cur = v; apply(v, prev); closeAll(); }
  function onKey(e) { if (e.key === 'Escape' && modal) closeAll(); }

  function showBanner() {
    if (banner || modal) return;
    banner = el('<div class="cc-banner" role="dialog" aria-live="polite" aria-label="Cookie consent">' +
      '<div class="cc-text"><strong>We value your privacy</strong><p>Your files never leave your device. With your permission we also use cookies for anonymous usage statistics and to show ads that keep this site free. You can change your mind any time. <a href="' + (C.base || '') + '/privacy/#cookies">Cookie details</a></p></div>' +
      '<div class="cc-actions"><button type="button" class="btn primary" data-cc="all">Accept all</button><button type="button" class="btn" data-cc="none">Reject non-essential</button><button type="button" class="btn cc-link" data-cc="prefs">Customize</button></div></div>');
    D.body.appendChild(banner);
    banner.addEventListener('click', function (e) {
      var b = e.target.closest('[data-cc]'); if (!b) return;
      var k = b.getAttribute('data-cc');
      if (k === 'all') decide(true, true); else if (k === 'none') decide(false, false); else openPrefs();
    });
  }
  function openPrefs() {
    lastFocus = D.activeElement;
    if (banner) { banner.remove(); banner = null; }
    if (modal) return;
    var v = read() || { analytics: false, ads: false };
    modal = el('<div class="cc-overlay"><div class="cc-modal" role="dialog" aria-modal="true" aria-labelledby="cc-t">' +
      '<h2 id="cc-t">Cookie settings</h2>' +
      '<div class="cc-row"><div><b>Necessary</b><p>Remembers your light/dark theme and this choice. Always on.</p></div><input type="checkbox" checked disabled aria-label="Necessary, always on"></div>' +
      '<div class="cc-row"><div><b>Analytics</b><p>Google Analytics shows us which tools are used, so we can improve them. IP addresses are anonymised.</p></div><input type="checkbox" id="cc-a" ' + (v.analytics ? 'checked' : '') + ' aria-label="Analytics cookies"></div>' +
      '<div class="cc-row"><div><b>Advertising</b><p>Google AdSense shows ads that pay for this free site, and may use cookies to personalise them.</p></div><input type="checkbox" id="cc-d" ' + (v.ads ? 'checked' : '') + ' aria-label="Advertising cookies"></div>' +
      '<div class="cc-actions"><button type="button" class="btn primary" data-cc="save">Save choices</button><button type="button" class="btn" data-cc="all">Accept all</button><button type="button" class="btn" data-cc="none">Reject non-essential</button></div></div></div>');
    D.body.appendChild(modal);
    D.addEventListener('keydown', onKey);
    var first = modal.querySelector('#cc-a'); if (first) first.focus();
    modal.addEventListener('click', function (e) {
      if (e.target === modal) { closeAll(); if (!read()) showBanner(); return; }
      var b = e.target.closest('[data-cc]'); if (!b) return;
      var k = b.getAttribute('data-cc');
      if (k === 'all') decide(true, true); else if (k === 'none') decide(false, false);
      else decide(modal.querySelector('#cc-a').checked, modal.querySelector('#cc-d').checked);
    });
  }
  window.CHConsent = { open: openPrefs };
  D.addEventListener('click', function (e) { var b = e.target.closest('[data-cookie-settings]'); if (b) { e.preventDefault(); openPrefs(); } });
  function init() { if (!cur) showBanner(); }
  if (D.readyState === 'loading') D.addEventListener('DOMContentLoaded', init); else init();
})();
