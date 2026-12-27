'use strict';

// 이 탭에서만 표본을 불러온다. 증명에 쓰이는 구간 끝점은 문자열 그대로 표시한다.
async function checkedCSV(prefix, grid, summary) {
  const [report, csv] = await Promise.all([
    summary || fetch(prefix + '_summary.json', {cache:'no-cache'}).then(r => r.json()),
    fetch(prefix + '_' + grid + '.csv', {cache:'no-cache'})
  ]);
  if (!csv.ok) throw Error();
  const stats = report.grids[grid], bytes = await csv.arrayBuffer();
  if (window.crypto?.subtle) {
    const digest = new Uint8Array(await crypto.subtle.digest('SHA-256', bytes));
    const hex = Array.from(digest, b => b.toString(16).padStart(2, '0')).join('');
    if (hex !== stats.sha256) throw Error();
  }
  return {report, stats, text: new TextDecoder().decode(bytes)};
}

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
    const {report, stats, text} = await checkedCSV('strain', grid, summary);
    const data = parse(text, grid, stats);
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

// 표본 순서는 i=1…399의 27단계와 i=400의 첫 4단계로 고정된다.
const all10777 = (() => {
  const categories = {
    ORIGINAL_POSITIVE: '기존 문턱 양수',
    IMPROVED_ONLY: '개선 문턱만 양수',
    NONPOSITIVE: '두 문턱 모두 0 이하'
  };
  const tests = {
    SUFFICIENT: '조건부로 1 미만',
    INSUFFICIENT: '상계 불충분',
    OUTSIDE_HORIZON: '적용 범위 밖'
  };
  const exclusionLabel = r => r.excluded ? '배제' : '배제 미확인';
  const interval = (r, name) => '[' + r[name+'_lo'] + ', ' + r[name+'_hi'] + ']';
  const cache = new Map();
  let summary, latestSummary, reachSummary, pavSummary, windowSummary, flowSummary;
  let current, selected, initialized = false, request = 0;
  let filter = 'ALL', pFilter = 'ALL', priorityN = 'ALL', wanted = 1;
  let filtered, groups, times, activeGroup, renderedGroup;

  // 후속 결과는 기존 충분조건과 구분하고, 원자료와 표본 번호가 일치할 때만 결합한다.
  function attachDecision(rows, latest, source) {
    const [header, ...lines] = latest.text.trim().split(/\r?\n/);
    const fields = header.split(',');
    const columns = Object.fromEntries(fields.map((key,i) => [key,i]));
    if (latest.report.input_sha256 !== source || latest.stats.rows !== rows.length ||
        lines.length !== rows.length) throw Error();
    rows.forEach((r,k) => {
      const values = lines[k].split(',');
      const get = key => values[columns[key]];
      if (values.length !== fields.length ||
          ['original_id','i','n','grid','T_display','continued_to_s','continued_to_T'].some(key => get(key) !== r[key]) ||
          get('initial_strong_status') !== r.status) throw Error();
      const last = r.i === '400';
      r.oldGap = '[' + get('log2_entry_gap_lo') + ', ' + get('log2_entry_gap_hi') + ']';
      r.excluded = get('first_blowup_in_window') === 'EXCLUDED';
      r.weakRegular = get('all_Leray_Hopf_on_closed_window') === 'CERTIFIED_REGULAR';
      r.weakR = get('R_upper_all_Leray_Hopf_hi');
      r.weakSmall = get('R_lt_1_for_all_Leray_Hopf') === 'YES';
      if (r.excluded !== last || r.weakRegular !== last ||
          (last ? !(+r.weakR > 0) : r.weakR !== '') ||
          r.weakSmall !== (last && +r.weakR < 1) || r.weakSmall !== (last && +r.n >= 4)) throw Error();
    });
  }

  // 구간 끝점은 저장된 십진 문자열을 유지한다. 서로 다른 계산에서 얻은 문턱을 섞지 않는다.
  function attachReach(rows, reach, source) {
    const [header, ...lines] = reach.text.trim().split(/\r?\n/);
    const fields = header.split(',');
    const columns = Object.fromEntries(fields.map((name,j) => [name,j]));
    const metrics = ['log2_entry_gap','log2_cut_over_s','P_budget','P_budget_T','log2_restart_y',
      'log2_production_y','log2_loss_fraction','log2_preceding_loss','log2_bridge_over_h'];
    const {input_sha256,through,cut} = reach.report;
    if (input_sha256 !== source || !(+through > 0 && +cut > 0 && +cut < 0.5) ||
        reach.stats.rows !== rows.length || lines.length !== rows.length) throw Error();
    rows.forEach((r,k) => {
      const values = lines[k].split(',');
      const get = key => values[columns[key]];
      const last = r.i === '400';
      if (values.length !== fields.length ||
          ['original_id','i','n','grid','T_display','continued_to_s','continued_to_T'].some(key => get(key) !== r[key]) ||
          get('initial_strong_status') !== r.status ||
          get('first_blowup_in_window') !== (r.excluded ? 'EXCLUDED' : 'UNKNOWN') ||
          get('all_Leray_Hopf_on_closed_window') !== (r.weakRegular ? 'CERTIFIED_REGULAR' : 'UNKNOWN')) throw Error();
      r.mesh = get('mesh_bits');
      if (!/^\d+$/.test(r.mesh) || (last ? r.mesh !== '0' : +r.mesh < 1)) throw Error();
      r.reach = {};
      for (const key of metrics) {
        const lo = get(key + '_lo'), hi = get(key + '_hi');
        if (!lo || !hi || !(+lo <= +hi)) throw Error();
        r.reach[key] = '[' + lo + ', ' + hi + ']';
      }
      r.latestR = get('R_upper_all_Leray_Hopf_hi');
      r.latestLambda = get('Lambda_upper_for_all_Leray_Hopf');
      r.bridge = get('if_Pav_to_s') === 'YES';
      if (last ? !(+r.latestR > 0 && +r.latestR < +r.weakR) : r.latestR !== '') throw Error();
      if (get('if_Pav_to_T') !== 'YES' || r.bridge !== (last || +get('log2_bridge_over_h_lo') > 0)) throw Error();
    });
    if (rows.filter(r => !r.excluded && r.bridge).length !== reach.stats.bridge) throw Error();
  }

  // 우선 대상은 이전 계산에서 s까지의 가정만으로 T 이후 연장이 따라오는 구간이다.
  // 시각 400의 네 구간은 별도의 후기 정칙성 증명이 있으므로 대상에서 제외한다.
  function attachPav(rows, pav, source) {
    const [header, ...lines] = pav.text.trim().split(/\r?\n/);
    const fields = header.split(',');
    const columns = Object.fromEntries(fields.map((name,j) => [name,j]));
    const metrics = ['log2_entry_gap','log2_restart_y','log2_production_y','log2_loss_fraction',
      'log2_h_over_d','log2_band_mass','log2_growth_y','log2_h','log2_s'];
    const priorityMetrics = ['log2_pav_window','log2_stopped_R'];
    if (pav.report.input_sha256 !== source || !(+pav.report.through > 0) ||
        pav.stats.rows !== rows.length || lines.length !== rows.length) throw Error();
    const priority = [];
    rows.forEach((r,k) => {
      const values = lines[k].split(',');
      const get = name => values[columns[name]];
      const target = r.i !== '400' && r.bridge;
      if (values.length !== fields.length ||
          ['original_id','i','n','grid','T_display','continued_to_s','continued_to_T'].some(key => get(key) !== r[key]) ||
          get('initial_strong_status') !== r.status ||
          get('first_blowup_in_window') !== (r.excluded ? 'EXCLUDED' : 'UNKNOWN') ||
          get('all_Leray_Hopf_on_closed_window') !== (r.weakRegular ? 'CERTIFIED_REGULAR' : 'UNKNOWN') ||
          get('priority') !== (target ? 'YES' : 'NO') || get('pav_certified_to_s') !== 'UNKNOWN') throw Error();
      r.pav = {certified:get('pav_certified_to_s'), entry:get('continued_to_s'), end:get('continued_to_T'),
        regular:get('regular_test'), blow:get('blowup_test'), tail:get('pav_tail_if_start'),
        prior:get('prior_penetration'), small:get('band_small') === 'YES'};
      if (get('band_small') !== (+get('log2_band_mass_hi') < -38 ? 'YES' : 'UNKNOWN') ||
          (r.pav.small && !target)) throw Error();
      if (r.pav.tail !== (target ? 'YES' : 'UNKNOWN') || r.pav.prior !== (target ? 'YES' : 'UNKNOWN')) throw Error();
      if (!target && priorityMetrics.some(name => get(name+'_lo') !== '' || get(name+'_hi') !== '')) throw Error();
      for (const name of target ? metrics.concat(priorityMetrics) : metrics) {
        const lo = get(name+'_lo'), hi = get(name+'_hi');
        if (!lo || !hi || !(+lo <= +hi)) throw Error();
        r.pav[name] = '[' + lo + ', ' + hi + ']';
      }
      if (target) {
        priority.push(r);
        r.pav.rank = priority.length;
        r.pav.csv = lines[k];
      }
    });
    if (priority.length !== 985 || priority.length !== pav.report.priority ||
        new Set(priority.map(r => r.i)).size !== 399) throw Error();
    const band = priority.filter(r => r.pav.small);
    if (band.length !== 422) throw Error();
    return {priority, band, header, report:pav.report, stats:pav.stats};
  }

  // 닫힌 구간 자체의 검사는 시각 1~399에만 적용한다. 초기 강해의 연장 검사는 별도로 보존한다.
  function forEachWindow(rows, data, source, read) {
    const [header, ...lines] = data.text.trim().split(/\r?\n/);
    const fields = header.split(',');
    const columns = Object.fromEntries(fields.map((key,k) => [key,k]));
    if (data.report.input_sha256 !== source || data.stats.rows !== 10773 ||
        lines.length !== data.stats.rows || !rows[lines.length].weakRegular) throw Error();
    lines.forEach((line,j) => {
      const values = line.split(',');
      const get = name => values[columns[name]];
      const r = rows[j];
      if (values.length !== fields.length || r.weakRegular ||
          ['original_id','i','T_display','n','grid'].some(key => get(key) !== r[key]) ||
          ['regular_test','defect_test','growth_test'].some(key => get(key) !== 'UNKNOWN') ||
          get('verdict') !== 'UNRESOLVED' || get('levels') !== '7' || get('pairs') !== '127') throw Error();
      const bounds = name => {
        const lo = get(name + '_lo'), hi = get(name + '_hi');
        if (!lo || !hi || !Number.isFinite(+lo) || !Number.isFinite(+hi) || +lo > +hi) throw Error();
        return '[' + lo + ', ' + hi + ']';
      };
      read(r, get, bounds, {
        regular:get('regular_test'), defect:get('defect_test'), growth:get('growth_test'),
        verdict:get('verdict'), levels:get('levels'), pairs:get('pairs')
      });
    });
  }

  function attachWindow(rows, data, source) {
    forEachWindow(rows, data, source, (r, get, bounds, tests) => {
      if (get('blowup_test') !== 'UNKNOWN' || get('reason') !== 'NO_LOCAL_TRACE' ||
          !/^\d+$/.test(get('depth_half')) || !/^\d+$/.test(get('depth_32')) ||
          +get('depth_32') < +get('depth_half')) throw Error();
      r.localWindow = {
        ...tests, blowup:get('blowup_test'), reason:get('reason'),
        half:get('depth_half'), depth:get('depth_32'),
        blocked:get('first_level_blocked') === 'YES', covered:get('covered_64'),
        defectHits:get('defect_hits'), growthHits:get('growth_hits'),
        log2_h:bounds('log2_h'), log2_cost:bounds('log2_cost'), log2_ratio:bounds('log2_ratio')
      };
    });
  }

  // 적분 추정에 쓰인 상수들의 이진 로그 구간을 읽고, 비어 있는 직접 측정값은 그대로 둔다.
  function attachFlow(rows, data, source) {
    if (data.stats.full_field_integrated !== 0 || data.stats.tested_cells !== data.stats.rows * 127 ||
        data.stats.binary_scale_checks !== data.stats.rows * 7) throw Error();
    forEachWindow(rows, data, source, (r, get, bounds, tests) => {
      if (get('dns_status') !== 'NOT_RESOLVED' || get('gap_levels') !== '7' ||
          get('D_measured') !== '' || get('W_measured') !== '' ||
          get('binary_lower') !== '0' || get('binary_upper') !== '1') throw Error();
      r.flow = {
        ...tests, dns:get('dns_status'), binary:'{' + get('binary_lower') + ', ' + get('binary_upper') + '}',
        saved:bounds('log2_saved'), low:bounds('log2_low_D'), margin:bounds('log2_margin'),
        cutoff:bounds('log2_R'), pad:bounds('log2_pad_saved'), cost:bounds('log2_p0')
      };
    });
  }

  async function readGrid(grid) {
    const [{report, stats, text}, latest, reach, pav, windows, flow] = await Promise.all([
      checkedCSV('all10777', grid, summary), checkedCSV('decision', grid, latestSummary),
      checkedCSV('reach', grid, reachSummary), checkedCSV('pav', grid, pavSummary),
      checkedCSV('window', grid, windowSummary), checkedCSV('flow', grid, flowSummary)
    ]);
    const [header, ...lines] = text.trim().split(/\r?\n/);
    const fields = header.split(',');
    if (lines.length !== stats.rows || stats.rows !== 10777 || stats.time_groups !== 400 ||
        stats.unresolved !== stats.rows || stats.regular !== 0 || stats.blowup !== 0) throw Error();
    const counts = {...stats.category_counts}, pCounts = {...stats.p_counts};
    const rows = lines.map((line, j) => {
      const values = line.split(',');
      if (values.length !== fields.length) throw Error();
      const r = Object.fromEntries(fields.map((name, k) => [name, values[k]]));
      if (r.grid !== grid || +r.original_id !== j+1 || +r.i !== Math.floor(j/27)+1 ||
          r.T_display !== GDB.T[r.i] || +r.n !== GDB.levels[j%27] ||
          !Object.hasOwn(categories, r.category) || !Object.hasOwn(tests, r.p_test) ||
          r.status !== 'UNRESOLVED' || r.actual_Lambda_upper !== '' ||
          [r.continued_to_s,r.actual_R_lt_1,r.continued_to_T,r.actual_limit,
           r.entry_test,r.regular_test,r.blowup_test].some(v => v !== 'UNKNOWN') ||
          !r.log2_y_critical_lo || !r.log2_y_critical_hi || !r.log2_y_blowup_lo || !r.log2_y_blowup_hi ||
          !r.log2_blowup_cost_lo || !r.log2_blowup_cost_hi ||
          (r.p_test === 'OUTSIDE_HORIZON') !== (r.i === '400') ||
          (r.log2_R_if_P_hi === '') !== (r.i === '400')) throw Error();
      counts[r.category]--;
      pCounts[r.p_test]--;
      return r;
    });
    if ([...Object.values(counts),...Object.values(pCounts)].some(v => v !== 0)) throw Error();
    attachDecision(rows, latest, report.source_sha256);
    attachReach(rows, reach, report.source_sha256);
    attachWindow(rows, windows, report.source_sha256);
    attachFlow(rows, flow, report.source_sha256);
    const result = {rows, stats, latestStats:latest.stats, reachStats:reach.stats, reach:reach.report,
      flowStats:flow.stats, flowReport:flow.report,
      windowStats:windows.stats, windowBits:windows.report.bits, pav:attachPav(rows,pav,report.source_sha256)};
    cache.set(grid, result);
    summary = report;
    latestSummary = latest.report;
    reachSummary = reach.report;
    pavSummary = pav.report;
    windowSummary = windows.report;
    flowSummary = flow.report;
    return result;
  }

  function renderSummary() {
    const stats = current.stats, pc = stats.p_counts;
    const sizes = {...stats.category_counts, ALL:stats.rows, PRIORITY:current.pav.priority.length, BAND:current.pav.band.length};
    for (const btn of $('allPane').querySelectorAll('[data-category]')) {
      const key = btn.dataset.category;
      btn.querySelector('b').textContent = count(sizes[key]) + '개';
      btn.setAttribute('aria-pressed', filter === key);
    }
    put('aCoverage', `조건 (P)가 참이면 ${count(pc.SUFFICIENT + pc.INSUFFICIENT)}개 표본에서 T를 지나 정칙해가 이어지고 극한은 0입니다. 선택한 간격에서 R < 1까지 얻는 표본은 ${count(pc.SUFFICIENT)}개입니다. 나머지 ${count(pc.INSUFFICIENT)}개는 이 상계가 충분하지 않습니다. 마지막 시각의 ${pc.OUTSIDE_HORIZON}개는 Tᵤ를 넘습니다.`);
    const time = $('aGrid').value === 'exact' ? '원식' : 'CSV 십진수';
    const report = current.flowReport;
    put('aFlowKernel', `저주파 범위를 반지름에 따라 ${report.shells}개로 나누고, 시간을 ${report.time_steps}개로 나눠 푸리에 열핵에서 얻은 상계를 적분했습니다.`);
    put('aFlowCheck', `${time} 격자에서 적분 추정에 쓰인 수치 ${count(current.flowStats.values)}개를 Arb ${report.bits.join('·')}비트로 검산했습니다. 정밀도별 구간 ${count(current.flowStats.overlaps)}쌍이 모두 겹쳤습니다.`);
    $('allPane').querySelectorAll('.pavThrough').forEach(el => el.textContent = current.pav.report.through);
    $('allPane').querySelectorAll('.reachThrough').forEach(el => el.textContent = current.reach.through);
    $('allPane').querySelectorAll('.reachCut').forEach(el => el.textContent = current.reach.cut);
    put('aBridgeCount', `앞의 ${count(current.reachStats.retested)}개 중 ${count(current.reachStats.bridge)}개는 (Pₐᵥ)을 s까지만 증명해도 T를 지나 연장됩니다. 마지막 4개는 s 도달만으로 전역 정칙입니다. 모든 ${count(stats.rows)}개에서 (Pₐᵥ)을 T까지 증명하면 T를 지나 연장됩니다.`);
    put('aCheck', `${time} 격자의 ${count(current.windowStats.rows)}개 구간에서 각 검사마다 ${count(current.windowStats.per_test)}쌍을 확인했습니다. Arb ${current.windowBits.join('·')}비트로 수치 ${count(current.windowStats.values)}개를 검산했고 정밀도별 구간 ${count(current.windowStats.overlaps)}쌍이 모두 겹쳤습니다.`);
  }

  function applyFilters() {
    renderSummary();
    const isPriority = filter === 'PRIORITY' || filter === 'BAND';
    $('aPriorityGroup').hidden = !isPriority;
    $('aPFilterGroup').hidden = isPriority;
    $('aPrioritySave').hidden = !isPriority;
    const matches = filter === 'BAND' ? current.pav.band : isPriority ? current.pav.priority :
      current.rows.filter(r => filter === 'ALL' || r.category === filter);
    if (isPriority) {
      const levels = new Map();
      for (const r of matches) levels.set(r.n, (levels.get(r.n) || 0) + 1);
      const options = Array.from(levels, ([n,total]) =>
        new Option('n = ' + count(+n) + ' · ' + count(total) + '개', n));
      $('aPriorityN').replaceChildren(new Option('전체 간격 · ' + count(matches.length) + '개', 'ALL'), ...options);
      $('aPriorityN').value = priorityN;
    }
    $('aFilter').replaceChildren(new Option('전체 · ' + count(matches.length) + '개', 'ALL'));
    for (const [code,label] of Object.entries(tests)) {
      const total = matches.filter(r => r.p_test === code).length;
      const option = new Option(label + ' · ' + count(total) + '개', code);
      option.disabled = total === 0;
      $('aFilter').add(option);
    }
    $('aFilter').value = pFilter;
    filtered = isPriority ? matches.filter(r => priorityN === 'ALL' || r.n === priorityN) :
      matches.filter(r => pFilter === 'ALL' || r.p_test === pFilter);
    groups = new Map();
    filtered.forEach((row, k) => {
      if (!groups.has(row.i)) groups.set(row.i, []);
      groups.get(row.i).push(k);
    });
    times = [...groups.keys()];
    const timeOptions = times.map(i => new Option(i + ' · ' + GDB.T[i], i));
    $('aT').replaceChildren(...timeOptions);
    $('aTR').max = Math.max(1, times.length - 1);
    $('aTR').disabled = times.length === 1;
    put('aFirst', 'i = ' + times[0]);
    put('aLast', times.length === 1 ? '' : 'i = ' + times[times.length-1]);
    put('aMatches', count(filtered.length) + '개 표본 · ' + times.length + '개 시각');
    if (isPriority) put('aPrioritySave', '선택한 ' + count(filtered.length) + '개 CSV 저장');
    show(Math.max(0, filtered.findIndex(r => +r.original_id === wanted)));
  }

  function focusResult() {
    $('aNum').scrollIntoView({block:'start'});
    $('aNum').focus({preventScroll:true});
  }

  function renderRows() {
    if (!$('aTable').open || !activeGroup) return;
    const body = $('aRows');
    if (renderedGroup === activeGroup) {
      Array.from(body.children).forEach((tr,j) => tr.classList.toggle('selected', activeGroup[j] === selected));
      return;
    }
    body.replaceChildren();
    for (const k of activeGroup) {
      const r = filtered[k], tr = body.insertRow();
      const button = document.createElement('button');
      button.textContent = count(+r.original_id);
      button.onclick = () => {
        show(k);
        focusResult();
      };
      tr.insertCell().append(button);
      for (const value of [count(+r.n), r.pav.rank ? '우선 대상' : '대상 외', interval(r,'B_plus'), tests[r.p_test], r.entry_test, r.regular_test, r.blowup_test,
        r.weakRegular ? '인증' : '미확인', r.latestR || '미확인', r.weakRegular ? '분할 없음' : r.mesh, exclusionLabel(r)]) tr.insertCell().textContent = value;
      tr.classList.toggle('selected', k === selected);
    }
    renderedGroup = activeGroup;
  }

  function show(k) {
    selected = k;
    const r = filtered[k], n = count(+r.n);
    wanted = +r.original_id;
    const group = groups.get(r.i);
    if (group !== activeGroup) {
      activeGroup = group;
      $('aN').replaceChildren(...group.map(pos => new Option('n = ' + count(+filtered[pos].n), filtered[pos].n)));
      $('aT').value = r.i;
      range('aTR', $('aT').selectedIndex);
      $('aTR').setAttribute('aria-valuetext', 'i = ' + r.i);
      put('aIndex', ($('aT').selectedIndex+1) + ' / ' + times.length);
      put('aTableTitle', `같은 시각의 간격별 표본 비교 · i = ${r.i} · ${group.length}개`);
    }
    $('aN').value = r.n;
    html('aPoint', 's = T(1 − 2<sup>−' + n + '</sup>)<br>h ≈ ' + decimal((+r.log2_h_lo + +r.log2_h_hi)/2, 5));
    $('aPrev').disabled = k === 0;
    $('aNext').disabled = k === filtered.length - 1;
    $('aId').value = r.original_id;
    put('aNum', `표본 ${count(wanted)} · i = ${r.i}, n = ${n}`);
    const flow = r.flow;
    $('aFlow').hidden = !flow;
    if (flow) {
      put('aFlowBinary', flow.binary);
      put('aFlowSaved', flow.saved);
      put('aFlowLow', flow.low);
      put('aFlowMargin', flow.margin);
      put('aFlowCutoff', flow.cutoff);
      put('aFlowPad', flow.pad);
      put('aFlowCost', flow.cost);
      put('aFlowDns', flow.dns);
      put('aFlowRegular', flow.regular);
      put('aFlowDefect', flow.defect);
      put('aFlowGrowth', flow.growth);
      put('aFlowVerdict', flow.verdict);
      put('aFlowLevels', flow.levels);
      put('aFlowPairs', flow.pairs);
    }
    const local = r.localWindow;
    $('aWindow').hidden = !local;
    $('aWindowVerdict').classList.toggle('amber', !!local);
    put('aWindowVerdict', local ? '구간 미판정 · ' + local.verdict : '[s, T] 정칙 인증 · 이전 연구');
    if (local) {
      put('aWindowLevels', local.levels);
      put('aWindowPairs', local.pairs);
      put('aWindowRegular', local.regular);
      put('aWindowDefect', local.defect);
      put('aWindowGrowth', local.growth);
      put('aWindowBlowup', local.blowup);
      put('aWindowReason', local.reason);
      put('aWindowCommand', `python window.py --id ${r.original_id} --grid ${r.grid}`);
      put('aWindowHalf', local.half);
      put('aWindowDepth', local.depth);
      $('aWindowBlocked').hidden = !local.blocked;
      put('aWindowCovered', local.covered);
      put('aWindowDefectHits', local.defectHits);
      put('aWindowGrowthHits', local.growthHits);
      put('aWindowH', local.log2_h);
      put('aWindowCost', local.log2_cost);
      put('aWindowRatio', local.log2_ratio);
    }
    put('aStatus', '미판정 · ' + r.status);
    const pav = r.pav;
    put('aPavRank', pav.rank ? '우선 대상 ' + pav.rank + ' / ' + current.pav.priority.length : '우선 대상 외');
    $('aPavRank').classList.toggle('grey', !pav.rank);
    put('aPavWhy', pav.prior === 'YES' ?
      '이 구간은 T−2²⁵h까지 (Pₐᵥ)을 입증하면 T를 지나 정칙합니다. 그 시각까지 조건이 성립하는지는 미확인입니다.' :
      r.excluded ? '시각 400의 네 구간은 별도로 첫 폭발을 배제했습니다. 초기 강해가 s에 도달하면 전역 정칙입니다.' :
      '이 구간은 s까지 (Pₐᵥ)을 가정해도 해당 재시작 길이만으로는 T 이후의 정칙성을 보일 수 없습니다.');
    put('aPavCertified', pav.certified);
    put('aPavEntry', pav.entry);
    put('aPavEnd', pav.end);
    put('aPavGap', pav.log2_entry_gap);
    put('aPavS', pav.log2_s);
    put('aPavH', pav.log2_h);
    put('aPavGrowth', pav.log2_growth_y);
    put('aPavReg', pav.regular);
    put('aPavBlow', pav.blow);
    put('aPavRestart', pav.log2_restart_y);
    put('aPavProduction', pav.log2_production_y);
    put('aPavLoss', pav.log2_loss_fraction);
    put('aPavStep', pav.log2_h_over_d);
    put('aPavBandMass', pav.log2_band_mass);
    $('aPavBand').classList.toggle('smallMass', pav.small);
    put('aBandResult', pav.small ? '∫α와 ∫|pₘ| 모두 2⁻³⁸ 미만입니다.' :
      '두 적분이 각각 2⁻³⁸ 미만인지는 이 상계로 확인할 수 없습니다.');
    $('aPavWindow').hidden = pav.tail !== 'YES';
    put('aPavIntegral', pav.log2_pav_window || '');
    put('aPavRatio', pav.log2_stopped_R || '');
    put('aExclusion', exclusionLabel(r));
    $('aExclusion').classList.toggle('grey', !r.excluded);
    put('aLatestReason', r.excluded
      ? '이 구간은 s ≥ T₄₀₀/2입니다. 첫 폭발이 있다면 네 시작점보다 모두 이릅니다. 해가 이 시작점에 도달하면 네 구간이 모두 정칙입니다.'
      : '시각 1~399의 구간입니다. 시작점 미도달, 구간 안의 첫 폭발, T를 지나 정칙인 경우가 모두 미해결입니다.');
    put('aWeakStatus', r.weakRegular ? '[s, T] 정칙 인증' : '[s, T] 정칙 여부 미확인');
    put('aWeakRatio', r.weakR ? ' · 이전 R ≤ ' + r.weakR + (r.weakSmall ? ' < 1' : ' · R < 1 미확인') : '');
    $('aMeshSplit').hidden = r.weakRegular;
    $('aMeshWhole').hidden = !r.weakRegular;
    put('aMeshBits', r.mesh);
    put('aNewestR', r.latestR ? 'R ≤ ' + r.latestR + (+r.latestR < 1 ? ' < 1' : '') : '');
    put('aNewestLambda', r.latestLambda ? '누적 변형률은 Λₛ < ' + r.latestLambda + '입니다.' : '');
    put('aGapOld', r.oldGap);
    put('aGapNew', r.reach.log2_entry_gap);
    put('aCut', r.reach.log2_cut_over_s);
    put('aPBudget', r.reach.P_budget);
    put('aPBudgetT', r.reach.P_budget_T);
    put('aBridgeResult', r.excluded ? 's에 도달하므로 전역 정칙입니다.' :
      r.bridge ? '추가 수명 하한이 h보다 커서 T를 지나 정칙하게 이어집니다.' :
      's에 도달합니다. 추가 수명 하한만으로 T를 지나는지는 알 수 없습니다.');
    put('aBridgeRatio', r.reach.log2_bridge_over_h);
    put('aPriorLoss', r.reach.log2_preceding_loss);
    put('aRestartY', r.reach.log2_restart_y);
    put('aProductionY', r.reach.log2_production_y);
    put('aLossFraction', r.reach.log2_loss_fraction);
    put('aEntry', r.entry_test);
    put('aRegular', r.regular_test);
    put('aBlowup', r.blowup_test);
    put('aCritical', interval(r, 'log2_y_critical'));
    put('aBlowupY', interval(r, 'log2_y_blowup'));
    put('aCost', interval(r, 'log2_blowup_cost'));
    put('aLambda', r.actual_Lambda_upper || 'UNKNOWN');
    put('aReached', r.continued_to_s);
    put('aRatio', r.actual_R_lt_1);
    put('aBeyond', r.continued_to_T);
    put('aLimit', r.actual_limit);
    put('aOld', interval(r, 'B'));
    put('aPlus', interval(r, 'B_plus'));
    put('aCategory', categories[r.category]);
    put('aAdvice', r.category === 'NONPOSITIVE'
      ? 'Λₛ는 음수가 될 수 없으므로 Λₛ < B⁺를 적용할 수 없습니다. 실제 R의 하한은 알 수 없습니다.'
      : '해가 s까지 정칙이고 Λₛ < B⁺이면 R < 1입니다. 실제 Λₛ가 문턱보다 작은지는 미확인입니다.');
    const outside = r.p_test === 'OUTSIDE_HORIZON';
    put('aPTime', outside ? '적용 범위 밖' : '조건부 성립');
    put('aPTest', tests[r.p_test]);
    put('aPExplanation', outside ? '마지막 관측 시각은 적용 범위 Tᵤ를 넘습니다. 이 조건으로는 정칙시간이나 판정비를 판단할 수 없습니다.' :
      r.p_test === 'SUFFICIENT' ? '조건 (P)가 참이면 T를 지나 해가 이어지고 이 간격의 판정비도 1 미만입니다.' :
      '조건 (P)가 참이면 T를 지나 해가 이어집니다. 이 간격의 상계가 1 이상이어도 실제 R의 크기는 결정되지 않습니다.');
    $('aPBound').hidden = outside;
    put('aPBound', outside ? '' : '조건부 상계 R ≤ Jₚ b · log₂(Jₚ b) ∈ ' + interval(r, 'log2_R_if_P'));
    put('aLow', r.log2_stopped_low_last_hi);
    put('aLoss', r.log2_loss_floor_lo);
    renderRows();
  }

  function locate(id, grid) {
    wanted = id;
    filter = pFilter = priorityN = 'ALL';
    $('aGrid').value = grid;
  }

  function init() {
    $('allPane').querySelectorAll('[data-category]').forEach(btn => {
      btn.onclick = () => {filter = btn.dataset.category; pFilter = priorityN = 'ALL'; applyFilters();};
    });
    $('aFilter').onchange = e => {pFilter = e.target.value; applyFilters();};
    $('aPriorityN').onchange = e => {priorityN = e.target.value; applyFilters();};
    $('aPrioritySave').onclick = () => {
      const suffix = priorityN === 'ALL' ? '' : '_n' + priorityN;
      const content = [current.pav.header,...filtered.map(r => r.pav.csv)].join('\n') + '\n';
      download('pav_' + filter.toLowerCase() + '_' + $('aGrid').value + suffix + '.csv', content);
    };
    $('aT').onchange = e => show(groups.get(e.target.value)[0]);
    $('aTR').oninput = e => show(groups.get(times[+e.target.value])[0]);
    $('aN').onchange = e => show(activeGroup[e.target.selectedIndex]);
    $('aPrev').onclick = () => show(selected - 1);
    $('aNext').onclick = () => show(selected + 1);
    $('aTable').ontoggle = renderRows;
    $('aOpenWindow').onclick = focusResult;
    $('aOpenReach').onclick = () => {
      $('aReachTitle').scrollIntoView({block:'start'});
      $('aReachTitle').focus({preventScroll:true});
    };
    $('aLastFour').onclick = () => {
      locate(10774, $('aGrid').value);
      applyFilters();
      focusResult();
    };
    $('aRead').onclick = explain;
    $('aReset').onclick = () => {locate(1, 'exact'); open();};
    $('aJump').onsubmit = e => {
      e.preventDefault();
      locate(+$('aId').value, $('aGrid').value);
      applyFilters();
    };
    $('aGrid').onchange = $('allRetry').onclick = open;
    initialized = true;
  }

  async function open() {
    if (!initialized) init();
    const grid = $('aGrid').value, token = ++request;
    $('allResults').hidden = $('allRetry').hidden = true;
    $('allLoad').hidden = false;
    put('allMessage', '전체 검산 자료를 불러오고 있습니다.');
    try {
      const data = cache.get(grid) || await readGrid(grid);
      if (token !== request) return;
      current = data;
      applyFilters();
      $('allLoad').hidden = true;
      $('allResults').hidden = false;
    } catch {
      if (token !== request) return;
      summary = latestSummary = reachSummary = pavSummary = windowSummary = flowSummary = null;
      cache.delete(grid);
      put('allMessage', '전체 검산 자료를 확인하지 못했습니다. 네트워크와 파일 버전을 확인해 주세요.');
      $('allRetry').hidden = false;
    }
  }

  function explain() {
    $('aTheory').open = true;
    $('aTheory').scrollIntoView({block:'start'});
    $('aTheory').querySelector('summary').focus({preventScroll:true});
  }
  function save() {
    ($('aGrid').value === 'exact' ? $('aExact') : $('aPrinted')).click();
  }
  return {open, explain, save, locate};
})();
