/* azai.ca website analytics (Google Analytics). Not used in any app.
   Visitors whose device is set to a European time zone are asked first;
   Google Analytics loads only after they accept. */
(function () {
  var ID = 'G-JVRG0QG1L2';
  var KEY = 'azai-analytics-consent';
  var tz = '';
  try { tz = Intl.DateTimeFormat().resolvedOptions().timeZone || ''; } catch (e) {}
  var askFirst = /^(Europe|Atlantic\/(Reykjavik|Canary|Madeira|Faroe|Azores))\//.test(tz) || tz === 'Atlantic/Reykjavik';
  var saved = null;
  try { saved = localStorage.getItem(KEY); } catch (e) {}

  function load() {
    window.dataLayer = window.dataLayer || [];
    window.gtag = function () { window.dataLayer.push(arguments); };
    window.gtag('js', new Date());
    window.gtag('config', ID, { allow_google_signals: false, allow_ad_personalization_signals: false });
    var s = document.createElement('script');
    s.async = true;
    s.src = 'https://www.googletagmanager.com/gtag/js?id=' + ID;
    document.head.appendChild(s);
  }
  function remember(v) { try { localStorage.setItem(KEY, v); } catch (e) {} }

  if (!/^G-[A-Z0-9]+$/.test(ID) || ID === 'G-XXXXXXXXXX') return;
  if (saved === 'yes' || (!askFirst && saved !== 'no')) { load(); return; }
  if (saved === 'no') return;

  function banner() {
    var b = document.createElement('div');
    b.setAttribute('role', 'region');
    b.setAttribute('aria-label', 'Cookies');
    b.style.cssText = 'position:fixed;left:12px;right:12px;bottom:12px;z-index:9999;max-width:560px;margin:0 auto;background:#121214;color:#fff;border-radius:14px;padding:14px 16px;font:15px/1.45 -apple-system,BlinkMacSystemFont,Segoe UI,sans-serif;box-shadow:0 8px 30px rgba(0,0,0,.25);display:flex;flex-wrap:wrap;gap:10px;align-items:center';
    b.innerHTML = '<span style="flex:1 1 260px">This website uses Google Analytics cookies to count visits and see which pages are read. Our apps don\'t. <a href="/voicevault/privacy.html#website" style="color:#C9B8FF">Details</a></span>' +
      '<button type="button" data-v="no" style="background:transparent;color:#fff;border:1px solid rgba(255,255,255,.4);border-radius:999px;padding:8px 16px;font:inherit;cursor:pointer">Decline</button>' +
      '<button type="button" data-v="yes" style="background:#fff;color:#121214;border:0;border-radius:999px;padding:8px 16px;font:inherit;font-weight:600;cursor:pointer">Accept</button>';
    b.addEventListener('click', function (e) {
      var v = e.target && e.target.getAttribute && e.target.getAttribute('data-v');
      if (!v) return;
      remember(v);
      b.parentNode.removeChild(b);
      if (v === 'yes') load();
    });
    document.body.appendChild(b);
  }
  if (document.body) banner(); else document.addEventListener('DOMContentLoaded', banner);
})();
