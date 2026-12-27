'use strict';

// 이 탭에서만 표본을 불러온다. 증명에 쓰이는 구간 끝점은 문자열 그대로 표시한다.
const strain = (() => {
  const status = {
    CERTIFIED_REGULAR: '정칙성 인증',
    CONDITIONAL: '조건부 판정',
    INSUFFICIENT_BOUND: '상계 불충분',
    UNRESOLVED: '미판정',
    CERTIFIED_BLOWUP: '폭발 인증'
  };
  const interval = (row, key) => `[${row[key + '_lo']}, ${row[key + '_hi']}]`;
  const cached = new Map();
  let current, loading = false, initialized = false, index = 0;
  let summary;

  // strain_check.py가 만드는 숫자·코드 전용 CSV. 인용 부호나 쉼표를 포함한 열은 없다.
  function parse(text, grid, stats) {
    const [header, ...lines] = text.trim().split(/\r?\n/);
    const fields = header.split(',');
    if (lines.length !== stats.rows || stats.rows !== 3622 || stats.time_groups !== 399 ||
        stats.overlap_pairs !== stats.rows * 12 || stats.unknown !== stats.rows) throw Error();
    const groups = new Map();
    const rows = lines.map((line, j) => {
      const values = line.split(',');
      if (fields.length !== values.length) throw Error();
      const row = Object.fromEntries(fields.map((name, k) => [name, values[k]]));
      const i = +row.i, n = +row.n, id = +row.original_id - 1;
      if (row.grid !== grid || +row.positive_id !== j+1 || !Object.hasOwn(status, row.status) ||
          i < 1 || i > 399 || GDB.T[i] !== row.T_display ||
          Math.floor(id / 27) + 1 !== i || GDB.levels[id % 27] !== n ||
          !(+row.B_lo > 0 && +row.B_plus_hi > +row.B_lo && +row.B_plus_hi < 2**15)) throw Error();
      if (!groups.has(i)) groups.set(i, []);
      const set = groups.get(i);
      if (set.length && +set[set.length-1].n >= n) throw Error();
      set.push(row);
      return row;
    });
    if (groups.size !== stats.time_groups) throw Error();
    for (const set of groups.values()) {
      if (set.some(r => +r.group_size !== set.length || r.group_first_n !== set[0].n)) throw Error();
    }
    return {grid, stats, groups, rows};
  }

  async function fetchGrid(grid) {
    const [report, csv] = await Promise.all([
      summary || fetch('strain_summary.json', {cache:'no-cache'}).then(r => r.json()),
      fetch('strain_' + grid + '.csv', {cache:'no-cache'})
    ]);
    if (!csv.ok) throw Error();
    const stats = report.grids[grid], bytes = await csv.arrayBuffer();
    if (window.crypto?.subtle) {
      const digest = new Uint8Array(await crypto.subtle.digest('SHA-256', bytes));
      const hex = Array.from(digest, b => b.toString(16).padStart(2, '0')).join('');
      if (hex !== stats.sha256) throw Error();
    }
    const data = parse(new TextDecoder().decode(bytes), grid, stats);
    summary = report;
    cached.set(grid, data);
    return data;
  }

  function renderReport() {
    const {stats} = current;
    const codes = $('sCodes');
    codes.replaceChildren();
    for (const [code, text] of Object.entries(status)) {
      const term = document.createElement('dt'), desc = document.createElement('dd');
      term.textContent = code;
      desc.textContent = text + ' · ' + count(summary.status_counts[code]) + '개';
      codes.append(term, desc);
    }
    const list = $('sExtras');
    list.replaceChildren();
    for (const row of stats.additional_positive_B_plus) {
      const item = document.createElement('li');
      item.textContent = `i = ${row.i}, n = ${count(row.n)} · B⁺ ∈ [${row.B_plus.join(', ')}] · ${status[row.status]}`;
      list.append(item);
    }
    put('sComparison', `초기 누적 하한을 1,408에서 2,800으로 높이면 초기 누적량 방식의 충분조건이 배제되는 표본이 ${count(stats.prefix_test_excluded)}개에서 ${count(stats.prefix_test_excluded_2800)}개로 늘어납니다. 공간 재배열 필요조건을 얻은 표본은 기존 ${stats.collar_test}개, 짧은 구간에서 ${stats.collar_test_short}개, 점성 전단으로 재시작하면 ${stats.collar_test_viscous}개입니다. 열방정식 시험은 ${count(stats.heat_test)}개에 적용되며 점성 전단 재시작과 ${count(stats.heat_viscous_intersection)}개가 겹칩니다.`);
  }

  // 막대 높이와 h의 근삿값에만 부동소수점을 사용한다.
  function scaleTicks() {
    const ticks = $('sTicks');
    ticks.classList.toggle('tight', ticks.clientWidth < 54 * ticks.childElementCount);
  }

  function groupControls(group) {
    $('sN').replaceChildren();
    $('sBars').replaceChildren();
    $('sTicks').replaceChildren();
    $('sNR').max = group.length - 1;
    for (const [j, r] of group.entries()) {
      const n = count(+r.n);
      $('sN').add(new Option('n = ' + n + (j ? '' : ' · 최소'), r.n));
      const bar = document.createElement('button');
      const layer = document.createElement('i');
      layer.style.height = 100 * Math.log2((+r.B_plus_lo + +r.B_plus_hi) / 2) / 15 + '%';
      bar.append(layer);
      bar.title = `n = ${n} · B⁺ ∈ ${interval(r, 'B_plus')}`;
      bar.setAttribute('aria-label', bar.title);
      bar.onclick = () => show(+r.positive_id - 1);
      $('sBars').append(bar);
      const tick = document.createElement('span');
      tick.textContent = n;
      $('sTicks').append(tick);
    }
    scaleTicks();
    put('sFirst', '최소 n = ' + count(+group[0].n));
    put('sReduction', `이 단계에서 s까지 도달한 뒤 R < 1을 인증하면 같은 T의 ${group.length}개 표본이 모두 판정됩니다.`);
  }

  function show(pos) {
    index = pos;
    const r = current.rows[index], group = current.groups.get(+r.i), j = group.indexOf(r);
    const n = count(+r.n);
    const groupKey = current.grid + ':' + r.i;
    if ($('sN').dataset.group !== groupKey) {
      groupControls(group);
      $('sN').dataset.group = groupKey;
    }
    $('sT').value = r.i;
    range('sTR', +r.i);
    put('sIndex', r.i + ' / 399');
    $('sN').value = r.n;
    range('sNR', j);
    $('sNR').setAttribute('aria-valuetext', 'n = ' + n);
    put('sSteps', (j+1) + ' / ' + group.length + ' 단계');
    html('sH', 'h ≈ ' + decimal((+r.log2_h_lo + +r.log2_h_hi)/2, 5));
    put('sNum', `표본 ${count(+r.positive_id)} / 3,622 · 미판정 목록 ${count(+r.original_id)}번`);
    html('sPoint', `s = T(1 − 2<sup>−${n}</sup>)`);
    $('sPrev').disabled = index === 0;
    $('sNext').disabled = index === current.rows.length - 1;
    $('sLead').disabled = j === 0;
    put('sBadge', status[r.status] + ' · ' + r.status);
    put('sOld', interval(r, 'B'));
    put('sPlus', interval(r, 'B_plus'));
    put('sLambda', r.actual_Lambda_upper || 'UNKNOWN');
    put('sReached', r.continued_to_s || 'UNKNOWN');
    put('sRatio', r.actual_R_lt_1 || 'UNKNOWN');
    put('sBeyond', r.continued_to_T || 'UNKNOWN');
    put('sLimit', r.actual_limit || 'UNKNOWN');
    put('sSelected', `i = ${r.i} · n = ${n}`);
    Array.from($('sBars').children).forEach((bar, k) => {
      bar.setAttribute('aria-pressed', k === j);
      $('sTicks').children[k].classList.toggle('chosen', k === j);
    });
    put('sLow', r.log2_stopped_low_last_hi);
    put('sCond', r.log2_conditional_R_hi);
    const label = current.grid === 'exact' ? '원식' : 'CSV 십진수';
    put('sPrecisionTitle', `${label} 격자 · i = ${r.i} · n = ${n}`);
    put('s300', interval(r, 'B_plus_300'));
    put('s600', interval(r, 'B_plus_600'));
    put('sCheck', `이 표본의 12개 지표에서 두 구간이 각각 겹쳤습니다. ${label} 격자 전체에서 ${count(current.stats.overlap_pairs)}쌍이 겹쳤습니다. 이는 스칼라 계산의 대조 결과입니다.`);
    put('sGroupBound', `중간 주파수 조건이 참일 때, 최소 n에서 얻은 상계를 이 단계로 옮기면 R ≤ 2^(${r.log2_group_R_if_band_hi})입니다.`);
    const excluded = r.prefix_test_excluded === '1' ? '1,408 하한으로 이 충분조건을 배제합니다.' :
      r.prefix_test_excluded_2800 === '1' ? '강화된 2,800 하한으로 이 충분조건을 배제합니다.' :
      '이 하한만으로 초기 누적량 방식의 충분조건을 배제할 수 없습니다.';
    put('sPrefix', `초기부터 s까지의 문턱은 ${interval(r, 'B_prefix')}에 속합니다. ${excluded} 후기 Λₛ의 판정과는 별개입니다.`);
    const method = r.collar_test === '1' ? '기존 국소 추정' :
      r.collar_test_short === '1' ? '짧은 구간의 추정' :
      r.collar_test_viscous === '1' ? '점성 전단 재시작' : '';
    put('sCollar', method ? `s에 도달하고 Λₛ < B⁺이면 ${method}으로 s/2에 공간 재배열이 필요함을 보입니다.` :
      '이 표본에서는 세 추정으로 공간 재배열의 필요조건을 얻지 못했습니다.');
    put('sHeat', r.heat_test === '1'
      ? '별도의 열방정식 시험에서 s/2까지 도달하면 z(s/2) > 1/512입니다. 이 결론은 후기 Λₛ의 상계와 무관합니다.'
      : '이 표본은 열방정식 시험의 적용 범위 s ≥ 2⁴¹³⁰ 밖에 있습니다.');
  }

  async function open() {
    if (loading) return;
    if (!initialized) {
      for (let i=1; i<=399; i++) $('sT').add(new Option(i + ' · ' + GDB.T[i], i));
      const selectTime = i => show(+current.groups.get(i)[0].positive_id - 1);
      pick('sTP', [1,100,200,300,399].map(i => [String(i), i]), selectTime);
      $('sT').onchange = $('sTR').oninput = e => selectTime(+e.target.value);
      $('sN').onchange = () => show(+current.groups.get(+$('sT').value)[$('sN').selectedIndex].positive_id - 1);
      $('sNR').oninput = e => show(+current.groups.get(+$('sT').value)[+e.target.value].positive_id - 1);
      $('sLead').onclick = () => selectTime(+$('sT').value);
      $('sPrev').onclick = () => show(index-1);
      $('sNext').onclick = () => show(index+1);
      $('sReset').onclick = () => { index=0; $('sGrid').value='exact'; open(); };
      $('sGrid').onchange = open;
      $('strainRetry').onclick = open;
      new ResizeObserver(scaleTicks).observe($('sTicks'));
      initialized = true;
    }
    const grid = $('sGrid').value;
    loading = true;
    $('strainRetry').hidden = true;
    put('strainMessage', '검산 자료를 불러오고 있습니다.');
    $('strainLoad').hidden = false;
    $('strainBoard').hidden = $('sPrecision').hidden = true;
    try {
      current = cached.get(grid) || await fetchGrid(grid);
      renderReport();
      show(index);
      $('strainLoad').hidden = true;
      $('strainBoard').hidden = $('sPrecision').hidden = false;
      scaleTicks();
    } catch {
      summary = null;
      cached.delete(grid);
      put('strainMessage', '검산 자료를 읽거나 확인하지 못했습니다. 네트워크와 파일 버전을 확인해 주세요.');
      $('strainRetry').hidden = false;
    } finally {
      loading = false;
    }
  }

  function explain() {
    $('sTheory').open = true;
    $('sTheory').scrollIntoView({block:'start'});
    $('sTheory').querySelector('summary').focus({preventScroll:true});
  }
  function save() {
    ($('sGrid').value === 'exact' ? $('sExact') : $('sPrinted')).click();
  }
  return {open, explain, save};
})();
