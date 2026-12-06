/* Non-browser DOM checks. No network, provider account, or live page is used. */
'use strict';
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');
const { parseHTML } = require('linkedom');

const root = path.resolve(__dirname, '..');
const read = name => fs.readFileSync(path.join(root, name), 'utf8');
const dictionary = JSON.parse(read('locale.en.json'));
const { window, document } = parseHTML(`<!doctype html><html data-ms-language="en"><body>
  <p id="copy">로컬 저장</p><span id="dynamic">로컬 저장 · 12</span>
  <pre id="source">{"claim":"로컬 저장"}</pre>
  <div id="v031S3Result">{"result":"계산 결과"}</div>
  <div id="json-copy">{"claim":"로컬 저장","count":12}</div>
  <textarea id="editor" placeholder="로컬 저장" aria-label="원본 계산">로컬 저장</textarea>
  <input id="field" value="로컬 저장" placeholder="로컬 저장" aria-label="원본 계산" title="원본 계산" name="원본 계산" data-token="로컬 저장">
  <p id="protected" translate="no" title="로컬 저장">원본 계산</p>
  <code id="code" title="로컬 저장">원본 계산</code>
  <div id="editable" contenteditable="true" title="로컬 저장">원본 계산</div>
  <select id="options"><option>아직 표시 항목 없음</option></select>
  <button id="human-attributes" title="원본 계산" aria-label="로컬 저장" data-action="로컬 저장">로컬 저장</button>
  <img id="image" alt="로컬 저장" src="/로컬-저장.svg">
  <a id="link" href="/원본?label=로컬%20저장#원본">로컬 저장</a>
  <div id="ms3ip"><nav aria-label="증거 영역"></nav></div>
  <script id="ms-public-locale-catalog" type="application/json"></script>
</body></html>`);
const $ = id => document.getElementById(id);
$('ms-public-locale-catalog').textContent = JSON.stringify(dictionary);
const original = {
  source: $('source').textContent,
  raw: $('v031S3Result').textContent,
  json: $('json-copy').textContent,
  editor: $('editor').value,
  input: $('field').value,
  option: document.querySelector('option').value,
  href: $('link').getAttribute('href'),
  src: $('image').getAttribute('src')
};
const saved = new Map();
const languageEvents = [];
document.addEventListener('mathscope:languagechange', event => languageEvents.push(event.detail.language));
const context = {
  window, document, Node: window.Node,
  NodeFilter: { SHOW_ELEMENT: 1, SHOW_TEXT: 4, FILTER_REJECT: 2, FILTER_ACCEPT: 1 },
  MutationObserver: window.MutationObserver, CustomEvent: window.CustomEvent,
  URL, location: { href: 'https://example.test/?r1=point#research-m2' },
  history: { state: { selected: 'unchanged' }, replaceState(state, unused, url) { this.url = String(url); } },
  localStorage: { setItem(key, value) { saved.set(key, value); } },
  queueMicrotask, console
};
vm.runInNewContext(read('locale.js'), context, { filename: 'locale.js' });
const tick = () => new Promise(resolve => setTimeout(resolve, 0));

(async () => {
  await tick();
  assert.equal($('copy').textContent, 'Save locally');
  assert.equal($('dynamic').textContent, 'Save locally · 12');
  assert.equal(saved.size, 0, 'Initial locale must not create a preference write');
  for (const [id, expected] of [['source', original.source], ['v031S3Result', original.raw], ['json-copy', original.json]]) {
    assert.equal($(id).textContent, expected, 'Source and JSON records must remain byte-for-byte text');
  }
  assert.equal($('editor').value, original.editor);
  assert.equal($('field').value, original.input);
  assert.equal(document.querySelector('option').value, original.option, 'Localizing an OPTION label must preserve its implicit value');
  assert.equal($('ms3ip-evidence-nav').id, 'ms3ip-evidence-nav', 'Assign the stable navigation ID before startup localization');
  assert.equal($('ms3ip-evidence-nav').getAttribute('aria-label'), 'Evidence area');

  // Human-facing attributes may change; control values, IDs, data, and URLs may not.
  for (const id of ['field', 'editor']) {
    assert.equal($(id).getAttribute('placeholder'), 'Save locally');
    assert.equal($(id).getAttribute('aria-label'), 'Original computation');
  }
  assert.equal($('field').getAttribute('title'), 'Original computation');
  assert.equal($('human-attributes').getAttribute('title'), 'Original computation');
  assert.equal($('human-attributes').getAttribute('aria-label'), 'Save locally');
  assert.equal($('image').getAttribute('alt'), 'Save locally');
  assert.equal($('field').getAttribute('name'), '원본 계산');
  assert.equal($('field').dataset.token, '로컬 저장');
  assert.equal($('human-attributes').dataset.action, '로컬 저장');
  assert.equal($('link').getAttribute('href'), original.href);
  assert.equal($('image').getAttribute('src'), original.src);
  for (const id of ['protected', 'code', 'editable']) {
    assert.equal($(id).textContent, '원본 계산');
    assert.equal($(id).getAttribute('title'), '로컬 저장');
  }

  // Legacy runtime markup may add its original navigation after locale startup.
  const laterNav = document.createElement('nav');
  laterNav.setAttribute('aria-label', '증거 영역');
  $('ms3ip').replaceChildren(laterNav);
  await tick();
  assert.equal(laterNav.id, 'ms3ip-evidence-nav', 'Assign the stable ID to later-created navigation too');
  assert.equal(laterNav.getAttribute('aria-label'), 'Evidence area');

  window.MathScopeLocale.setLanguage('ko');
  assert.equal($('copy').textContent, '로컬 저장');
  assert.equal(laterNav.getAttribute('aria-label'), '증거 영역');
  assert.equal(laterNav.id, 'ms3ip-evidence-nav');
  assert.equal($('field').getAttribute('placeholder'), '로컬 저장');
  assert.equal($('human-attributes').getAttribute('title'), '원본 계산');
  window.MathScopeLocale.setLanguage('en');
  $('copy').textContent = '원본 계산';
  $('human-attributes').setAttribute('title', '로컬 저장');
  await tick();
  assert.equal($('copy').textContent, 'Original computation');
  assert.equal($('human-attributes').getAttribute('title'), 'Save locally');
  window.MathScopeLocale.setLanguage('ko');
  assert.equal($('copy').textContent, '원본 계산', 'Restore the latest runtime source, not an older label');
  assert.equal($('human-attributes').getAttribute('title'), '로컬 저장');
  assert.equal(saved.get('mathscope:public:language'), 'ko');
  assert.deepEqual([...saved.keys()], ['mathscope:public:language']);
  assert.match(context.history.url, /r1=point/);
  assert.match(context.history.url, /lang=ko/);
  assert.match(context.history.url, /#research-m2$/);
  assert.equal(context.history.state.selected, 'unchanged');
  assert.equal(document.documentElement.lang, 'ko');
  assert.equal(languageEvents.at(-1), 'ko');
  console.log('PASS locale: translation, live updates, human attributes, reversible language changes, protected source/editor/JSON/control data, stable navigation, and preference/URL isolation. Non-browser DOM checks.');
})().catch(error => { console.error(error); process.exitCode = 1; });
