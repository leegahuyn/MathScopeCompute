/* MathScope v0.3.1 presentation locale. Research objects and evidence stay verbatim. */
(() => {
  'use strict';
  const catalogNode = document.getElementById('ms-public-locale-catalog');
  if (!catalogNode) return;
  const catalog = JSON.parse(catalogNode.textContent);
  const normalize = value => String(value).replace(/\s+/g, ' ').trim();
  const dictionary = new Map(Object.entries(catalog).map(([key, value]) => [normalize(key), value]));
  const escapeRegex = value => value.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
  // Literal phrase matching handles labels assembled around runtime numbers/IDs.
  // Longest phrases win; source displays and user-entered text are excluded below.
  const fragments = [...dictionary.keys()].filter(key => /[가-힣]/.test(key) && key.length >= 4)
    .sort((a, b) => b.length - a.length);
  const fragmentPattern = new RegExp(fragments.map(escapeRegex).join('|'), 'g');
  const protectedSelector = [
    'script', 'style', 'pre', 'code', 'textarea', 'input', 'math', 'svg',
    '[translate="no"]', '[contenteditable]', '.monaco-editor', '.CodeMirror',
    '#v031SessionSelect', '#v031CheckpointSelect', '#v031Inspector',
    '#v031ObjectTree', '#m0-proof-status', '[data-detail-original]',
    '#v031S2Provenance', '#v031S3Result', '#v031S3SolverProvenance',
    '#v031S3CloudInfo', '#v031S4B7Raw', '#v031S5StressLog', '#v031S6Raw', '#v031S7Raw'
  ].join(',');
  const attributeProtectedSelector = protectedSelector.split(',').filter(selector => !['input', 'textarea'].includes(selector)).join(',');
  const humanAttributes = ['title', 'aria-label', 'placeholder', 'alt'];
  const textState = new WeakMap();
  const attributeState = new WeakMap();
  let language = document.documentElement.dataset.msLanguage === 'ko' ? 'ko' : 'en';
  let observer;
  let scheduled = false;
  const pending = new Set();

  function translateText(source) {
    if (language === 'ko' || !/[가-힣]/.test(source)) return source;
    const key = normalize(source);
    // Some older modules display exact JSON in a DIV rather than PRE.
    if (/^[{[]/.test(key)) {
      try { JSON.parse(key); return source; } catch (_) { /* a human label */ }
    }
    const exact = dictionary.get(key);
    if (exact !== undefined) {
      const leading = source.match(/^\s*/)[0];
      const trailing = source.match(/\s*$/)[0];
      return leading + exact + trailing;
    }
    return source.replace(fragmentPattern, match => dictionary.get(match));
  }

  function blocked(element) {
    return !element || Boolean(element.closest(protectedSelector));
  }

  function updateText(node) {
    const element = node.parentElement;
    if (blocked(element)) return;
    let state = textState.get(node);
    const current = node.nodeValue;
    if (!state || current !== state.rendered) state = { source: current, rendered: current };
    const rendered = translateText(state.source);
    if (rendered !== current) {
      // The text of a value-less OPTION is also its value. Preserve that value.
      const option = element.closest('option');
      if (option && !option.hasAttribute('value')) option.setAttribute('value', option.value);
      node.nodeValue = rendered;
    }
    state.rendered = rendered;
    textState.set(node, state);
  }

  function updateAttributes(element) {
    if (!element || element.closest(attributeProtectedSelector)) return;
    if (element.tagName === 'NAV' && element.getAttribute('aria-label') === '증거 영역' && element.closest('#ms3ip') && !element.id) {
      element.id = 'ms3ip-evidence-nav';
    }
    let states = attributeState.get(element);
    if (!states) { states = new Map(); attributeState.set(element, states); }
    for (const name of humanAttributes) {
      if (!element.hasAttribute(name)) continue;
      const current = element.getAttribute(name);
      let state = states.get(name);
      if (!state || current !== state.rendered) state = { source: current, rendered: current };
      const rendered = translateText(state.source);
      if (rendered !== current) element.setAttribute(name, rendered);
      state.rendered = rendered;
      states.set(name, state);
    }
  }

  function walk(root) {
    if (root.nodeType === Node.TEXT_NODE) { updateText(root); return; }
    if (root.nodeType !== Node.ELEMENT_NODE) return;
    updateAttributes(root);
    if (blocked(root)) return;
    const walker = document.createTreeWalker(root, NodeFilter.SHOW_ELEMENT | NodeFilter.SHOW_TEXT, {
      acceptNode(node) {
        if (node.nodeType === Node.ELEMENT_NODE && node.matches(protectedSelector)) {
          updateAttributes(node);
          return NodeFilter.FILTER_REJECT;
        }
        return NodeFilter.FILTER_ACCEPT;
      }
    });
    for (let node = walker.nextNode(); node; node = walker.nextNode()) {
      if (node.nodeType === Node.TEXT_NODE) updateText(node);
      else updateAttributes(node);
    }
  }

  function observe() {
    observer.observe(document.body, { subtree: true, childList: true, characterData: true,
      attributes: true, attributeFilter: humanAttributes });
  }

  function flush() {
    scheduled = false;
    observer.disconnect();
    const roots = [...pending]; pending.clear();
    for (const root of roots) if (root.isConnected) walk(root);
    observe();
  }

  function setLanguage(next, persist = true) {
    language = next === 'ko' ? 'ko' : 'en';
    document.documentElement.lang = language;
    document.documentElement.dataset.msLanguage = language;
    if (persist) {
      try { localStorage.setItem('mathscope:public:language', language); } catch (_) { /* optional preference */ }
      const url = new URL(location.href); url.searchParams.set('lang', language);
      history.replaceState(history.state, '', url);
    }
    observer.disconnect();
    walk(document.body);
    observe();
    document.title = language === 'ko' ? 'MathScope v0.3.1 — CPU 연구 워크스페이스' : 'MathScope v0.3.1 — CPU Research Workspace';
    document.dispatchEvent(new CustomEvent('mathscope:languagechange', { detail: { language } }));
  }

  function start() {
    // Preserve navigation before translating its accessible label. Some legacy
    // publisher fragments store their original Korean markup as escaped data.
    const evidenceNav = document.getElementById('ms3ip')?.querySelector('nav[aria-label="증거 영역"]');
    if (evidenceNav && !evidenceNav.id) evidenceNav.id = 'ms3ip-evidence-nav';
    observer = new MutationObserver(records => {
      for (const record of records) {
        if (record.type === 'childList') for (const node of record.addedNodes) pending.add(node);
        else pending.add(record.target);
      }
      if (!scheduled && pending.size) { scheduled = true; queueMicrotask(flush); }
    });
    window.MathScopeLocale = Object.freeze({ setLanguage, getLanguage: () => language });
    setLanguage(language, false);
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', start, { once: true });
  else start();
})();
