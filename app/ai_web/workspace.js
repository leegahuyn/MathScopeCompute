/* Isolated, opt-in BYOK page. No research state or persistent credential store. */
(() => {
  'use strict';
  const API = '/v1/ai/chat';
  const byId = id => document.getElementById(id);
  const query = new URLSearchParams(location.search);
  let language = query.get('lang') === 'ko' ? 'ko' : 'en';
  let connection = null;
  let activeRequest = null;
  let generation = 0;
  const message = (en, ko) => language === 'ko' ? ko : en;

  function cleanAddress() {
    const address = new URL(location.pathname, location.origin);
    address.searchParams.set('provider', byId('provider').value === 'openai' ? 'openai' : 'anthropic');
    address.searchParams.set('lang', language);
    history.replaceState(null, '', address.pathname + address.search);
  }

  function localize() {
    document.documentElement.lang = language;
    document.title = message('MathScope — Optional AI Workspace', 'MathScope — 선택형 AI 작업 공간');
    byId('language').value = language;
    for (const element of document.querySelectorAll('[data-en]')) element.textContent = element.dataset[language];
    for (const element of document.querySelectorAll('[data-placeholder-en]')) element.placeholder = element.dataset[language === 'ko' ? 'placeholderKo' : 'placeholderEn'];
    if (connection) byId('connection-summary').textContent = (connection.provider === 'anthropic' ? 'Anthropic / Claude API' : 'OpenAI API') + ' · ' + connection.model;
    cleanAddress();
  }

  function clearConnection(focus = false) {
    generation++;
    activeRequest?.abort(); activeRequest = null; connection = null;
    byId('api-key').value = '';
    byId('consent').checked = false;
    byId('prompt').value = '';
    byId('answer').textContent = '';
    byId('answer-panel').hidden = true;
    byId('connection-summary').textContent = '';
    byId('status').textContent = '';
    byId('error').textContent = '';
    byId('send').disabled = false;
    byId('cancel').hidden = true;
    byId('chat-panel').hidden = true;
    byId('connection-panel').hidden = false;
    if (focus) byId('api-key').focus();
  }

  function configure(event) {
    event.preventDefault();
    const provider = byId('provider').value;
    const model = byId('model').value.trim();
    const key = byId('api-key').value.trim();
    const valid = ['anthropic', 'openai'].includes(provider)
      && /^[A-Za-z0-9][A-Za-z0-9._:-]{0,127}$/.test(model)
      && /^[\x21-\x7e]{20,512}$/.test(key) && byId('consent').checked;
    if (!valid) {
      byId('error').textContent = message('Choose a provider, enter a valid model ID and API key, and review the transmission and billing notice.', '제공자와 올바른 모델 ID·API 키를 입력하고 정보 전달 및 요금 안내를 확인하세요.');
      return;
    }
    generation++;
    connection = Object.freeze({ provider, model, key });
    byId('api-key').value = '';
    byId('error').textContent = '';
    byId('connection-panel').hidden = true;
    byId('chat-panel').hidden = false;
    byId('status').textContent = message('Settings ready. Your credentials have not been tested. No API request has been sent.', '설정을 준비했습니다. 키는 아직 확인하지 않았으며 API 요청을 보내지 않았습니다.');
    localize(); byId('prompt').focus();
  }

  function stopWaiting() {
    if (!activeRequest) return;
    generation++; activeRequest.abort(); activeRequest = null;
    byId('send').disabled = false;
    byId('cancel').hidden = true;
    byId('status').textContent = message('Stopped waiting. The provider may already have received the request and may charge for work started.', '응답 대기를 중단했습니다. 제공자가 이미 요청을 받았다면 시작한 작업에 요금이 발생할 수 있습니다.');
  }

  async function sendPrompt(event) {
    event.preventDefault();
    if (!connection || activeRequest) return;
    const prompt = byId('prompt').value.trim();
    const budget = Number(byId('output-budget').value);
    if (!prompt || prompt.length > 8000 || ![512, 1024].includes(budget)) {
      byId('error').textContent = message('Enter up to 8,000 characters and choose a supported output budget.', '최대 8,000자로 질문을 입력하고 지원되는 출력 한도를 선택하세요.');
      return;
    }
    const selected = connection;
    const body = JSON.stringify({ provider: selected.provider, model: selected.model, api_key: selected.key, prompt, language, max_output_tokens: budget });
    if (new TextEncoder().encode(body).byteLength > 32768) {
      byId('error').textContent = message('This request is too large. Shorten the prompt.', '요청 크기가 너무 큽니다. 질문을 줄이세요.');
      return;
    }
    const controller = new AbortController(); activeRequest = controller;
    const ticket = ++generation;
    const stillCurrent = () => generation === ticket && connection === selected && activeRequest === controller;
    const timer = setTimeout(() => controller.abort(), 45000);
    byId('send').disabled = true; byId('cancel').hidden = false;
    byId('error').textContent = '';
    byId('answer').textContent = ''; byId('answer-panel').hidden = true;
    byId('status').textContent = message('Waiting for the provider you selected…', '선택한 제공자의 응답을 기다리는 중…');
    try {
      const response = await fetch(API, { method: 'POST', credentials: 'omit', cache: 'no-store', referrerPolicy: 'no-referrer', headers: { 'Content-Type': 'application/json' }, signal: controller.signal, body });
      const data = await response.json().catch(() => null);
      if (!stillCurrent()) return;
      if (!response.ok) {
        const detail = data?.detail?.message;
        const safe = typeof detail === 'string' && detail.length < 600 ? detail.replaceAll(selected.key, '[redacted]') : message('The AI request failed. Check your API account and model access.', 'AI 요청에 실패했습니다. API 계정과 모델 권한을 확인하세요.');
        throw new Error(safe);
      }
      if (data?.schema !== 'MathScope.AIChat/1' || data.status !== 'AI_DRAFT' || typeof data.text !== 'string'
          || data?.trust?.isEvidence !== false || data?.trust?.maySetFormalPass !== false || data?.trust?.mayPromoteEvidence !== false) {
        throw new Error(message('The gateway returned an unexpected response.', '게이트웨이의 응답 형식이 올바르지 않습니다.'));
      }
      byId('answer').textContent = data.text.replaceAll(selected.key, '[redacted]');
      byId('answer-panel').hidden = false;
      byId('status').textContent = message('AI draft · unverified. No research session or evidence was changed.', 'AI 초안 · 미검증. 연구 세션이나 증거를 변경하지 않았습니다.') + (data.truncated ? message(' The output was truncated.', ' 출력 일부가 잘렸습니다.') : '');
    } catch (error) {
      if (!stillCurrent()) return;
      byId('error').textContent = error.name === 'AbortError'
        ? message('The request timed out. The provider may charge for work already started. No retry was sent.', '요청 시간이 초과되었습니다. 제공자가 이미 시작한 작업에는 요금이 발생할 수 있습니다. 재시도 요청은 보내지 않았습니다.')
        : String(error.message).replaceAll(selected.key, '[redacted]').slice(0, 600);
      byId('status').textContent = message('No answer received.', '답변을 받지 못했습니다.');
    } finally {
      clearTimeout(timer);
      if (stillCurrent()) { activeRequest = null; byId('send').disabled = false; byId('cancel').hidden = true; }
    }
  }

  byId('provider').value = query.get('provider') === 'openai' ? 'openai' : 'anthropic';
  byId('language').addEventListener('change', event => { language = event.target.value === 'ko' ? 'ko' : 'en'; localize(); });
  byId('provider').addEventListener('change', cleanAddress);
  byId('connection-form').addEventListener('submit', configure);
  byId('chat-form').addEventListener('submit', sendPrompt);
  byId('disconnect').addEventListener('click', () => clearConnection(true));
  byId('cancel').addEventListener('click', stopWaiting);
  window.addEventListener('pagehide', () => clearConnection(false));
  localize();
})();
