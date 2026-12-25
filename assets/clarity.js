/* Asks before loading Microsoft Clarity. Nothing loads and no cookie is set unless the visitor allows it.
   Never runs on pages with a form or an order. See /privacy/. */
(function () {
  var PROJECT = 'zyfmf94sx1', KEY = 'br_consent', YEAR = 31536000000;
  var path = location.pathname;
  if (/^\/(start|trade-mark-search|contact|paid|thanks)(\/|$)/.test(path)) return;

  function read() {
    try {
      var v = JSON.parse(localStorage.getItem(KEY) || 'null');
      return v && Date.now() - v.at < YEAR ? v.ok : null;
    } catch (e) { return null; }
  }
  function save(ok) { try { localStorage.setItem(KEY, JSON.stringify({ ok: ok, at: Date.now() })); } catch (e) {} }

  function load() {
    if (window.clarity || location.hostname !== 'brandregister.co.uk') return;
    (function (c, l, a, r, i, t, y) {
      c[a] = c[a] || function () { (c[a].q = c[a].q || []).push(arguments); };
      t = l.createElement(r); t.async = 1; t.src = 'https://www.clarity.ms/tag/' + i;
      y = l.getElementsByTagName(r)[0]; y.parentNode.insertBefore(t, y);
    })(window, document, 'clarity', 'script', PROJECT);
    window.clarity('consentv2', { ad_Storage: 'denied', analytics_Storage: 'granted' });
  }

  function forget() {
    var host = location.hostname;
    ['_clck', '_clsk'].forEach(function (n) {
      ['', ';domain=' + host, ';domain=.' + host].forEach(function (d) {
        document.cookie = n + '=;path=/;max-age=0' + d;
      });
    });
  }

  function ask() {
    if (document.getElementById('br-consent')) return;
    var bar = document.createElement('div');
    bar.id = 'br-consent';
    bar.setAttribute('role', 'region');
    bar.setAttribute('aria-label', 'Cookie choice');
    bar.innerHTML = '<style>#br-consent{position:fixed;left:0;right:0;bottom:0;z-index:50;background:#fff;color:#231d3a;border-top:2px solid #1a1433;padding:12px 16px;font-size:15px;line-height:1.45}'
      + '#br-consent .in{max-width:1000px;margin:0 auto;display:flex;flex-wrap:wrap;gap:10px 20px;align-items:center;justify-content:space-between}'
      + '#br-consent p{margin:0;flex:1 1 320px}#br-consent .b{display:flex;gap:10px}'
      + '#br-consent button{font:inherit;font-weight:700;background:#fff;color:#1a1433;border:2px solid #1a1433;border-radius:12px;padding:9px 18px;cursor:pointer}</style>'
      + '<div class="in"><p>May we use cookies to see how people use this site? Text is hidden from us and it never runs on our forms. <a href="/privacy/">Privacy policy</a></p>'
      + '<div class="b"><button type="button" data-ok="0">No thanks</button><button type="button" data-ok="1">Allow</button></div></div>';
    bar.addEventListener('click', function (e) {
      var ok = e.target.getAttribute && e.target.getAttribute('data-ok');
      if (ok === null || ok === undefined) return;
      save(ok === '1');
      document.body.style.paddingBottom = '';
      bar.remove();
      if (ok === '1') load();
      else if (window.clarity) { forget(); location.reload(); } else forget();
    });
    document.body.appendChild(bar);
    document.body.style.paddingBottom = bar.offsetHeight + 'px';
  }

  var change = document.getElementById('br-cookie-change');
  if (change) change.addEventListener('click', ask);

  try { if (localStorage.getItem('br_me')) return; } catch (e) {}
  var choice = read();
  if (choice === true) load();
  else if (choice === null && navigator.globalPrivacyControl !== true) ask();
})();
