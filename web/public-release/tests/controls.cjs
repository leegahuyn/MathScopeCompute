/* Non-browser DOM checks. AI uses a separate allowlisted link, without a provider request. */
'use strict';
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');
const { parseHTML } = require('linkedom');
const root = path.resolve(__dirname, '..');
const read = name => fs.readFileSync(path.join(root, name), 'utf8');
const tick = () => new Promise(resolve => setTimeout(resolve, 0));
const source = read('controls.js');

function setup(withM2 = false) {
  const extra = withM2 ? '<section id="mathscopeResearchM2" data-mounted="false"><select id="m2-render-mode"><option value="AUTO">Auto</option><option value="CPU">CPU</option><option value="WEBGL">WebGL</option></select></section>' : '';
  const { window, document } = parseHTML('<html data-ms-language="en" data-ms-renderer="cpu"><body>' + read('controls.html') + extra + '</body></html>');
  // Linkedom does not implement the browser HTMLSelectElement.value setter.
  for (const select of document.querySelectorAll('select')) Object.defineProperty(select, 'value', { value: select.querySelector('option')?.getAttribute('value') || '', writable: true, configurable: true });
  const $ = id => document.getElementById(id), dialog = $('ms-ai-dialog');
  dialog.showModal = function () { this.open = true; };
  dialog.close = function () { this.open = false; };
  const calls = [], opened = [], writes = [], reads = [], modes = [], m2Changes = [], languages = [];
  window.open = (...args) => { opened.push(args); };
  window.MathScopeLocale = { setLanguage(value) {
    languages.push(value);
    const language = value === 'ko' ? 'ko' : 'en';
    document.documentElement.dataset.msLanguage = language;
    document.dispatchEvent(new window.CustomEvent('mathscope:languagechange', { detail: { language } }));
  } };
  window.addEventListener('mathscope:render-mode', event => modes.push(event.detail.mode));
  $('m2-render-mode')?.addEventListener('change', event => m2Changes.push(event.target.value));
  vm.runInNewContext(source, {
    window, document, URL, Event: window.Event, CustomEvent: window.CustomEvent, MutationObserver: window.MutationObserver,
    localStorage: { setItem(key, value) { writes.push([key, value]); }, getItem(key) { reads.push(key); return null; } },
    sessionStorage: { setItem() { throw new Error('Unexpected session storage write'); } },
    fetch(...args) { calls.push(args); throw new Error('Public controls must not fetch an AI service'); }
  }, { filename: 'controls.js' });
  function change(id, value) { $(id).value = value; $(id).dispatchEvent(new window.Event('change', { bubbles: true })); }
  function linkIs(provider, language) {
    const link = $('ms-ai-launch'), url = new URL(link.getAttribute('href'));
    assert.equal(link.hidden, false);
    assert.equal(url.origin, 'https://mathscope-compute.onrender.com');
    assert.equal(url.pathname, '/v1/ai/workspace');
    assert.equal(url.username, ''); assert.equal(url.password, ''); assert.equal(url.hash, '');
    assert.deepEqual([...url.searchParams.keys()].sort(), ['lang', 'provider']);
    assert.equal(url.searchParams.get('provider'), provider); assert.equal(url.searchParams.get('lang'), language);
    assert.equal(link.getAttribute('target'), '_blank');
    const rel = new Set(link.getAttribute('rel').split(/\s+/));
    assert(rel.has('noopener')); assert(rel.has('noreferrer'));
  }
  return { window, document, dialog, $, change, linkIs, calls, opened, writes, reads, modes, m2Changes, languages };
}

(async () => {
  const a = setup();
  assert.equal(a.document.querySelector('input[type="password"]'), null);
  assert.equal(a.document.querySelector('[name="api_key"], #ms-ai-key, #ms-ai-model, #ms-ai-prompt, #ms-ai-output'), null);
  assert.equal(a.document.querySelector('#ms-ai-dialog textarea'), null);
  assert.doesNotMatch(source, /\bfetch\s*\(|\bapi_key\b|XMLHttpRequest|WebSocket|sendBeacon/);
  assert.equal(a.dialog.open, true); assert.equal(a.$('ms-ai-welcome').hidden, false);
  assert.equal(a.$('ms-ai-launch').hidden, true); assert.equal(a.$('ms-ai-launch').hasAttribute('href'), false);
  a.$('ms-ai-no').click();
  assert.equal(a.dialog.open, false); assert.equal(a.calls.length, 0); assert.equal(a.opened.length, 0); assert.equal(a.writes.length, 0);
  a.$('ms-ai-open').click(); a.$('ms-ai-yes').click();
  assert.equal(a.dialog.open, true); assert.equal(a.$('ms-ai-connection').hidden, false);
  assert.equal(a.$('ms-ai-launch').hidden, true); assert.equal(a.$('ms-ai-provider-hint').hidden, false);
  const missingProvider = new a.window.Event('click', { cancelable: true });
  a.$('ms-ai-launch').dispatchEvent(missingProvider);
  assert.equal(missingProvider.defaultPrevented, true); assert.equal(a.dialog.open, true);
  assert.equal(a.calls.length, 0); assert.equal(a.opened.length, 0);

  a.change('ms-ai-provider', 'anthropic'); a.linkIs('anthropic', 'en');
  assert.equal(a.$('ms-ai-provider-hint').hidden, true);
  assert.equal(a.dialog.open, true, 'Provider selection must not launch automatically');
  assert.equal(a.opened.length, 0); assert.equal(a.writes.length, 0, 'AI choice must not be persisted');
  a.$('ms-ai-launch').click();
  assert.equal(a.dialog.open, false); assert.equal(a.$('ms-ai-indicator').textContent, 'AI uses a separate workspace');
  assert.equal(a.calls.length, 0);
  a.$('ms-ai-open').click(); a.$('ms-ai-yes').click();
  a.change('ms-ai-provider', 'openai'); a.linkIs('openai', 'en');
  a.change('ms-welcome-language', 'ko'); a.linkIs('openai', 'ko');
  assert.equal(a.languages.at(-1), 'ko'); assert.equal(a.$('ms-ai-heading').textContent, 'AI를 사용하시겠습니까?');
  assert.equal(a.dialog.getAttribute('aria-label'), 'API 제공자 선택');
  a.change('ms-public-language', 'en'); a.linkIs('openai', 'en');

  // Unrecognized provider values must remove a previously valid destination.
  for (const provider of ['', 'https://example.invalid/', 'anthropic&api_key=forbidden', 'javascript:alert(1)']) {
    a.change('ms-ai-provider', provider);
    assert.equal(a.$('ms-ai-launch').hidden, true); assert.equal(a.$('ms-ai-launch').hasAttribute('href'), false);
    const event = new a.window.Event('click', { cancelable: true }); a.$('ms-ai-launch').dispatchEvent(event);
    assert.equal(event.defaultPrevented, true);
  }
  a.change('ms-ai-provider', 'anthropic');
  a.document.documentElement.dataset.msLanguage = 'ko&unexpected=value';
  a.document.dispatchEvent(new a.window.CustomEvent('mathscope:languagechange')); a.linkIs('anthropic', 'en');
  a.$('ms-ai-manual').click();
  assert.equal(a.dialog.open, false); assert.equal(a.$('ms-ai-indicator').textContent, 'Manual mode');
  assert.equal(a.calls.length, 0); assert.equal(a.opened.length, 0); assert.equal(a.writes.length, 0); assert.equal(a.reads.length, 0);

  const fresh = setup();
  assert.equal(fresh.dialog.open, true, 'Every new page load must ask the opening choice');
  assert.equal(fresh.$('ms-ai-welcome').hidden, false); assert.equal(fresh.$('ms-ai-provider').value, '');
  assert.equal(fresh.$('ms-ai-launch').hasAttribute('href'), false);
  const cancelled = new fresh.window.Event('cancel', { cancelable: true }); fresh.dialog.dispatchEvent(cancelled);
  assert.equal(cancelled.defaultPrevented, true); assert.equal(fresh.dialog.open, false); assert.equal(fresh.calls.length, 0);

  const m = setup(true);
  assert.equal(m.$('m2-render-mode').value, 'AUTO');
  m.$('mathscopeResearchM2').dataset.mounted = 'true'; await tick();
  assert.equal(m.$('m2-render-mode').value, 'CPU'); assert.deepEqual(m.m2Changes, ['CPU']);
  m.change('ms-public-renderer', 'webgl');
  assert.equal(m.document.documentElement.dataset.msRenderer, 'webgl'); assert.equal(m.$('m2-render-mode').value, 'WEBGL');
  assert.deepEqual(m.modes, ['webgl']); assert.deepEqual(m.writes, [['mathscope:public:renderer', 'webgl']]); assert.equal(m.calls.length, 0);
  console.log('PASS controls: opening choice on every load, No/manual paths, no credential/prompt/chat UI or fetch, explicit provider allowlist, fixed isolated-origin links, noopener/noreferrer, EN/KO query, no AI storage, and existing M2 CPU dispatch. Non-browser DOM/link checks; no live endpoint or provider verification.');
})().catch(error => { console.error(error); process.exitCode = 1; });
