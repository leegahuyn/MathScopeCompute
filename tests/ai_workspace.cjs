/* Non-browser DOM and request-boundary tests. All fetches are mocked; no paid API. */
'use strict';
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');
const { createRequire } = require('node:module');
const root = path.resolve(__dirname, '..');
const requireRelease = createRequire(path.join(root, 'web/public-release/package.json'));
const { parseHTML } = requireRelease('linkedom');
const html = fs.readFileSync(path.join(root, 'app/ai_web/workspace.html'), 'utf8');
const source = fs.readFileSync(path.join(root, 'app/ai_web/workspace.js'), 'utf8');
const KEY = 'sk-unit-test-only-not-a-real-provider-key';
const tick = () => new Promise(resolve => setTimeout(resolve, 0));
const draft = text => ({ schema: 'MathScope.AIChat/1', status: 'AI_DRAFT', text, trust: { isEvidence: false, maySetFormalPass: false, mayPromoteEvidence: false } });

function setup(search = '') {
  const { window, document } = parseHTML(html);
  for (const select of document.querySelectorAll('select')) Object.defineProperty(select, 'value', { value: select.querySelector('option')?.getAttribute('value') || '', writable: true, configurable: true });
  const $ = id => document.getElementById(id);
  const calls = [], addresses = [];
  const forbidden = label => { throw new Error('Forbidden persistence or cross-window access: ' + label); };
  const context = {
    window, document, URL, URLSearchParams, TextEncoder, AbortController, setTimeout, clearTimeout,
    location: { pathname: '/v1/ai/workspace', origin: 'https://mathscope-compute.onrender.com', search },
    history: { replaceState(state, unused, address) { assert.equal(state, null); addresses.push(address); } },
    fetch(url, options) { return new Promise((resolve, reject) => calls.push({ url, options, resolve, reject })); },
  };
  for (const name of ['localStorage', 'sessionStorage', 'indexedDB', 'opener']) {
    Object.defineProperty(context, name, { get: () => forbidden(name) });
    Object.defineProperty(window, name, { configurable: true, get: () => forbidden('window.' + name) });
  }
  Object.defineProperty(document, 'cookie', { configurable: true, get: () => forbidden('cookie'), set: () => forbidden('cookie') });
  window.postMessage = () => forbidden('postMessage');
  vm.runInNewContext(source, context, { filename: 'workspace.js' });
  function change(id, value) { $(id).value = value; $(id).dispatchEvent(new window.Event('change')); }
  function submit(id) {
    const event = new window.Event('submit', { cancelable: true });
    $(id).dispatchEvent(event);
    assert.equal(event.defaultPrevented, true, 'No native form submission');
  }
  function connect(provider = 'openai', key = KEY) {
    change('provider', provider); $('model').value = 'account-model'; $('api-key').value = key; $('consent').checked = true;
    submit('connection-form');
    assert.equal($('api-key').value, '', 'Remove key from input after local setup');
    assert.equal($('connection-panel').hidden, true);
    assert.equal($('chat-panel').hidden, false);
  }
  function send(prompt = 'Explain this assumption.') { $('prompt').value = prompt; submit('chat-form'); }
  async function reply(index, body, ok = true) { calls[index].resolve({ ok, json: async () => body }); await tick(); }
  return { window, document, $, calls, addresses, change, submit, connect, send, reply };
}

(async () => {
  const a = setup('?provider=openai&lang=ko&api_key=never-retain-this&prompt=private');
  assert.equal(a.$('provider').value, 'openai');
  assert.equal(a.document.documentElement.lang, 'ko');
  assert.equal(a.$('workspace-title').textContent, '별도의 AI 작업 공간');
  assert.equal(a.calls.length, 0, 'Startup is offline');
  assert.equal(a.addresses.at(-1), '/v1/ai/workspace?provider=openai&lang=ko');
  a.change('language', 'en');
  assert.equal(a.$('workspace-title').textContent, 'Your separate AI workspace');
  assert.equal(a.calls.length, 0, 'Language choice must not connect');
  a.$('model').value = 'account-model'; a.$('api-key').value = KEY; a.$('consent').checked = false;
  a.submit('connection-form');
  assert.equal(a.$('chat-panel').hidden, true); assert.equal(a.calls.length, 0);
  a.connect();
  assert.equal(a.calls.length, 0, 'Configuration must not test a key or call a provider');
  assert.match(a.$('status').textContent, /No API request has been sent/);
  a.send();
  assert.equal(a.calls.length, 1);
  const request = a.calls[0];
  assert.equal(request.url, '/v1/ai/chat');
  assert.equal(request.options.method, 'POST');
  assert.equal(request.options.credentials, 'omit');
  assert.equal(request.options.cache, 'no-store');
  assert.equal(request.options.referrerPolicy, 'no-referrer');
  assert.deepEqual(JSON.parse(request.options.body), { provider: 'openai', model: 'account-model', api_key: KEY, prompt: 'Explain this assumption.', language: 'en', max_output_tokens: 512 });
  assert.equal(a.$('send').disabled, true);
  a.send('A duplicate must not send'); assert.equal(a.calls.length, 1);
  await a.reply(0, draft('<img src=x onerror=alert(1)> ' + KEY));
  assert.equal(a.$('answer').textContent, '<img src=x onerror=alert(1)> [redacted]');
  assert.equal(a.$('answer').querySelector('img'), null, 'Model output is inert text');
  assert.equal(a.$('send').disabled, false);
  a.$('disconnect').click();
  for (const id of ['prompt', 'api-key']) assert.equal(a.$(id).value, '');
  assert.equal(a.$('answer').textContent, ''); assert.equal(a.$('consent').checked, false);
  assert.equal(a.$('chat-panel').hidden, true); a.send('Must stay disconnected'); assert.equal(a.calls.length, 1);

  // A stale response/error/finally must never overwrite a newly configured request.
  const race = setup(); race.connect('anthropic'); race.send('Old prompt');
  race.$('disconnect').click(); assert.equal(race.calls[0].options.signal.aborted, true);
  race.connect('openai', KEY + '-new'); race.send('New prompt');
  await race.reply(0, draft('stale output'));
  assert.equal(race.$('answer').textContent, '');
  assert.equal(race.$('send').disabled, true, 'Old finally must not unlock the new request');
  await race.reply(1, draft('current output'));
  assert.equal(race.$('answer').textContent, 'current output');
  race.send('Old error'); race.$('disconnect').click(); race.connect(); race.send('Newer prompt');
  race.calls[2].reject(new Error('old failure ' + KEY)); await tick();
  assert.equal(race.$('error').textContent, ''); assert.equal(race.$('send').disabled, true);
  await race.reply(3, draft('newer output'));

  const cancelled = setup(); cancelled.connect(); cancelled.send(); cancelled.$('cancel').click();
  assert.equal(cancelled.calls[0].options.signal.aborted, true); assert.equal(cancelled.$('send').disabled, false);
  assert.match(cancelled.$('status').textContent, /may charge/);
  await cancelled.reply(0, draft('too late'));
  assert.equal(cancelled.$('answer').textContent, '');
  cancelled.send('Explicit new request');
  await cancelled.reply(1, { detail: { message: 'Provider error ' + KEY } }, false);
  assert.equal(cancelled.$('error').textContent, 'Provider error [redacted]');
  assert.equal(cancelled.calls.length, 2, 'No automatic retry');

  const boundary = setup('?provider=https://attacker.invalid&lang=zz');
  assert.equal(boundary.$('provider').value, 'anthropic'); assert.equal(boundary.document.documentElement.lang, 'en');
  boundary.connect(); boundary.send('x'.repeat(8001)); assert.equal(boundary.calls.length, 0);
  boundary.send('A real prompt');
  await boundary.reply(0, { ...draft('pretend proof'), trust: { isEvidence: true, maySetFormalPass: true, mayPromoteEvidence: true } });
  assert.equal(boundary.$('answer').textContent, '');
  assert.match(boundary.$('error').textContent, /unexpected response/);
  boundary.send('Clear on page exit'); boundary.window.dispatchEvent(new boundary.window.Event('pagehide'));
  assert.equal(boundary.calls[1].options.signal.aborted, true);
  assert.equal(boundary.$('prompt').value, ''); assert.equal(boundary.$('api-key').value, ''); assert.equal(boundary.$('consent').checked, false);
  await boundary.reply(1, draft('page has gone'));
  assert.equal(boundary.$('answer').textContent, '');
  boundary.send(); assert.equal(boundary.calls.length, 2);
  console.log('PASS isolated AI workspace: no startup/configuration request, explicit consent, EN/KO, sanitized address, same-origin request, key removed from DOM, inert draft output, stale response/error safety, cancel/disconnect/pagehide cleanup, and no storage or cross-window access. Mocked DOM/network checks only.');
})().catch(error => { console.error(error); process.exitCode = 1; });
