/* Public IDE controls. AI credentials and prompts belong to a separate origin. */
(() => {
  'use strict';
  const AI_WORKSPACE = 'https://mathscope-compute.onrender.com/v1/ai/workspace';
  const byId = id => document.getElementById(id);
  const language = () => document.documentElement.dataset.msLanguage === 'ko' ? 'ko' : 'en';
  const message = (en, ko) => language() === 'ko' ? ko : en;

  function updateProviderLink() {
    const provider = byId('ms-ai-provider').value;
    const valid = ['anthropic', 'openai'].includes(provider);
    const link = byId('ms-ai-launch');
    link.hidden = !valid;
    byId('ms-ai-provider-hint').hidden = valid;
    if (!valid) { link.removeAttribute('href'); return; }
    const target = new URL(AI_WORKSPACE);
    target.searchParams.set('provider', provider);
    target.searchParams.set('lang', language());
    link.href = target.toString();
  }

  function localizeControls() {
    const lang = language();
    for (const element of document.querySelectorAll('#ms-public-bar [data-ms-en], #ms-ai-dialog [data-ms-en]')) {
      element.textContent = element.dataset[lang === 'ko' ? 'msKo' : 'msEn'];
    }
    byId('ms-public-language').value = lang;
    byId('ms-welcome-language').value = lang;
    const heading = byId('ms-ai-dialog').querySelector('section:not([hidden]) h2');
    if (heading) byId('ms-ai-dialog').setAttribute('aria-label', heading.textContent);
    updateProviderLink();
  }

  function showSection(id) {
    for (const name of ['ms-ai-welcome', 'ms-ai-connection']) byId(name).hidden = name !== id;
    byId('ms-ai-dialog').setAttribute('aria-label', byId(id).querySelector('h2').textContent);
    if (id === 'ms-ai-welcome') byId('ms-ai-dialog').setAttribute('aria-labelledby', 'ms-ai-heading');
    else byId('ms-ai-dialog').removeAttribute('aria-labelledby');
  }

  function manualMode() {
    byId('ms-ai-dialog').close();
    byId('ms-ai-indicator').textContent = message('Manual mode', '직접 사용 모드');
    byId('ms-ai-open').focus();
  }

  function syncM2Renderer() {
    const root = byId('mathscopeResearchM2'), control = byId('m2-render-mode');
    if (root?.dataset.mounted !== 'true' || !control) return false;
    const mode = document.documentElement.dataset.msRenderer === 'webgl' ? 'WEBGL' : 'CPU';
    if (control.value !== mode) { control.value = mode; control.dispatchEvent(new Event('change', { bubbles: true })); }
    return true;
  }

  function start() {
    const dialog = byId('ms-ai-dialog');
    for (const id of ['ms-public-language', 'ms-welcome-language']) byId(id).addEventListener('change', event => window.MathScopeLocale?.setLanguage(event.target.value));
    document.addEventListener('mathscope:languagechange', localizeControls);
    const renderer = byId('ms-public-renderer');
    renderer.value = document.documentElement.dataset.msRenderer === 'webgl' ? 'webgl' : 'cpu';
    renderer.addEventListener('change', () => {
      const mode = renderer.value === 'webgl' ? 'webgl' : 'cpu';
      document.documentElement.dataset.msRenderer = mode;
      try { localStorage.setItem('mathscope:public:renderer', mode); } catch (_) { /* optional */ }
      window.dispatchEvent(new CustomEvent('mathscope:render-mode', { detail: { mode } }));
      syncM2Renderer(); byId('ms-render-hint').hidden = false;
    });
    const m2 = byId('mathscopeResearchM2');
    if (m2 && !syncM2Renderer()) {
      const mounted = new MutationObserver(() => { if (syncM2Renderer()) mounted.disconnect(); });
      mounted.observe(m2, { attributes: true, attributeFilter: ['data-mounted'] });
    }
    byId('ms-ai-no').addEventListener('click', manualMode);
    byId('ms-ai-manual').addEventListener('click', manualMode);
    byId('ms-ai-yes').addEventListener('click', () => { showSection('ms-ai-connection'); byId('ms-ai-provider').focus(); });
    byId('ms-ai-provider').addEventListener('change', updateProviderLink);
    byId('ms-ai-launch').addEventListener('click', event => {
      if (!['anthropic', 'openai'].includes(byId('ms-ai-provider').value)) { event.preventDefault(); return; }
      byId('ms-ai-indicator').textContent = message('AI uses a separate workspace', 'AI는 별도 작업 화면에서 사용');
      dialog.close();
    });
    byId('ms-ai-open').addEventListener('click', () => { showSection('ms-ai-welcome'); dialog.showModal(); });
    dialog.addEventListener('cancel', event => { event.preventDefault(); manualMode(); });
    localizeControls(); showSection('ms-ai-welcome'); dialog.showModal();
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', start, { once: true });
  else start();
})();
