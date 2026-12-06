/* Preferences only; no research state, API key, or consent is stored here. */
(() => {
  'use strict';
  const query = new URLSearchParams(location.search);
  function preference(key) { try { return localStorage.getItem(key); } catch (_) { return null; } }
  const requested = query.get('lang');
  const language = ['en', 'ko'].includes(requested) ? requested : preference('mathscope:public:language') === 'ko' ? 'ko' : 'en';
  document.documentElement.lang = language;
  document.documentElement.dataset.msLanguage = language;
  document.documentElement.dataset.msRenderer = preference('mathscope:public:renderer') === 'webgl' ? 'webgl' : 'cpu';
  if (['en', 'ko'].includes(requested)) {
    try { localStorage.setItem('mathscope:public:language', language); } catch (_) { /* optional */ }
  }
})();
