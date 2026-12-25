/* Counts visits as daily totals. No cookies and no visitor id. See /privacy/. */
(function () {
  var q = new URLSearchParams(location.search);
  try {
    if (q.get('me') === '1') localStorage.setItem('br_me', '1');
    if (q.get('me') === '0') localStorage.removeItem('br_me');
    if (localStorage.getItem('br_me')) return;
  } catch (e) {}
  if (navigator.webdriver || location.hostname !== 'brandregister.co.uk') return;

  function source() {
    var tag = (q.get('utm_source') || '').toLowerCase();
    if (/^[a-z0-9_-]{1,24}$/.test(tag)) return 'tag:' + tag;
    if (!document.referrer) return 'direct';
    var h = '';
    try { h = new URL(document.referrer).hostname; } catch (e) { return 'other site'; }
    if (/(^|\.)brandregister\.co\.uk$/.test(h) || h === 'checkout.stripe.com') return 'inside';
    if (/(^|\.)(chatgpt\.com|openai\.com|perplexity\.ai|claude\.ai|gemini\.google\.com|copilot\.microsoft\.com)$/.test(h)) return 'ai';
    if (/^(mail|outlook)\./.test(h) || h === 'com.google.android.gm') return 'email';
    if (/(^|\.)google\.[a-z.]+$/.test(h)) return 'google';
    if (/(^|\.)bing\.com$/.test(h)) return 'bing';
    if (/(^|\.)(duckduckgo\.com|yahoo\.com|ecosia\.org|search\.brave\.com)$/.test(h)) return 'other search';
    if (/(^|\.)(linkedin\.com|lnkd\.in|facebook\.com|instagram\.com|t\.co|x\.com|reddit\.com|tiktok\.com|youtube\.com)$/.test(h)) return 'social';
    return 'other site';
  }
  function hit(o) {
    try { navigator.sendBeacon('https://api.brandregister.co.uk/api/hit', JSON.stringify(o)); } catch (e) {}
  }
  hit({ e: 'view', p: location.pathname, s: source() });

  var name = location.pathname === '/start/' ? 'start' : location.pathname === '/trade-mark-search/' ? 'check' : '';
  var form = name && document.querySelector('form');
  if (form) form.addEventListener('input', function () { hit({ e: name }); }, { once: true });
})();
