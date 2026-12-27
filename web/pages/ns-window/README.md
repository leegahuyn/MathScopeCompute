# MathScope 정칙성 관측기 | 10,777개 표본 검산

[공개 관측기](https://leegahuyn.github.io/MathScopeCompute/ns-window/#galerkin)에서 시각과 간격을 선택할 수 있다. 서면 연구 노트이며 외부 검토 전이다.

## 초기 모드 적분과 후기 구간의 소산·성장 재검사

[웹에서 구간 선택](https://leegahuyn.github.io/MathScopeCompute/ns-window/#all10777) · [검사 결과와 증명](flow.md) · [초기 계산](flow_core.md) · [이진 극한 판정](flow_gap.md) · [원식 표](flow_exact.csv) · [십진수 표](flow_printed.csv) · [독립 검산](flow_check.log)

전 공간 해의 초기 누적 소산량을 위아래로 제한했다. 후기 10,773개 구간에서는 열핵 적분과 에너지 추정으로 얻은 범위를 각각 검사했다. 직접수치모사로 후기 속도장을 확보한 구간은 없으며 새 정칙·비정칙 인증은 각각 0개다. 두 값을 갖는 극한 판정의 증명과 유한 단계에서 종료를 보장하지 못하는 이유를 기록했다. 기존 정칙 4개는 유지된다.

## 10,773개 구간에 직접 적용한 양방향 판정기

[공개 구간 선택기](https://leegahuyn.github.io/MathScopeCompute/ns-window/#all10777) · [검사 방법과 증명](window.md) · [판정기](window_guard.py) · [전수 실행](window.py) · [원식 결과](window_exact.csv) · [십진수 결과](window_printed.csv) · [요약](window_summary.json)

초기 강해의 연속 도달을 가정하지 않고 각 닫힌 구간 자체를 검사했다. 399개 시각과 27개 간격을 각각 7단계로 나누어 한 표본당 127개 소구간에서 점성 소산, 에너지 결손, 가중 성장률 검사를 모두 실행했다. 실제 구간 자료가 부족해 새 정칙 인증 0개, 비정칙 인증 0개, 미판정 10,773개이다. 기존에 정칙성이 확인된 4개는 별도이다.

이 폴더의 복사본에서 `python window.py`로 전체를 재검사하고 `python window.py --id 10773 --grid exact`로 선택한 표본의 내역을 볼 수 있다.

## 이전 연구 · 10,773개 구간별 고주파 검사

[증명과 재현 절차](tail.md) · [원식 10,773개](tail_exact.csv) · [십진수 10,773개](tail_printed.csv) · [양방향 검사](tail.py) · [독립 정수 검산](tail_integer.py)

각 구간에 비정칙시각이 있다면 직전 구간에서 필요한 고주파 에너지 소산 비율의 하한을 계산했다. 실제 비율이 이보다 작으면 해당 구간 전체의 정칙성을 보일 수 있다. 399개 시각에서 27개씩 모두 재검사했고 아직 10,773개 모두 미결이다.

## 평균 조건과 우선 985개 표본

[공개 판정표](https://leegahuyn.github.io/MathScopeCompute/ns-window/#all10777) · [판정과 증명](pav.md) · [초기 정칙시간 연장](pav_early.md) · [수송과 집중](pav_transport.md) · [후기 평균 조건](pav_space.md) · [판정기](pav_control.py) · [원식 CSV](pav_exact.csv) · [십진수 CSV](pav_printed.csv) · [요약](pav_summary.json)

실제 초기 강해에서 평균 조건을 시각 0.2364까지 확인했다. 우선 표본 985개 중 422개에서는 모든 Leray–Hopf 해에 대해 해당 구간 전체의 중간대역 적분을 2⁻³⁸ 미만으로 제한했다. 각 시작점까지의 누적 평균과 초기 강해의 연속 도달은 985개 모두 미결이다. 남은 10,773개를 양방향으로 다시 검사했으며 새로 구간 정칙성이나 첫 폭발이 확정된 행은 없다. 종전 4개에서 닫힌 구간 자체의 정칙성은 유지된다.

재현은 이 폴더의 복사본에서 `python -m pip install -r requirements.txt`, `python pav.py`, `python pav_bounds.py` 순으로 실행한다. [실행 기록](pav.log)과 [표에서 재계산한 상계](pav_bounds.log)를 함께 제공한다. 증명은 외부 심사와 형식 검증 전이다.

## 이전 연구 · 남은 10,773개 구간의 양방향 재검사

[구간별 관측기](https://leegahuyn.github.io/MathScopeCompute/ns-window/#all10777) · [연구 보고서](reach.md) · [초기 도달 증명](reach_early.md) · [후기 에너지 추정](reach_late.md) · [판정기](reach_guard.py) · [원식 판정표](reach_exact.csv) · [십진수 판정표](reach_printed.csv) · [요약](reach_summary.json)

초기 강해의 정칙시간 하한은 0.23이다. 첫 폭발이 있다면 시각 400의 0.441131배보다 앞선다. 미결 10,773개에서는 각각 등분했을 때의 예외 비율을 제한했고, 새 평균 조건을 시작점까지 확인한다면 985개에서 끝점을 지나 정칙해진다. 실제로 각 시작점까지 이 조건을 증명하지는 못했다. 구간 전체가 정칙인 후기 4개와 처음부터의 도달 문제를 구분한다.

이 폴더에서 `python -m pip install -r requirements.txt` 후 `python reach.py`로 이전 차수를 포함한 전수 검산을 실행한다. 보조 스칼라 제약 검사는 `python reach_orders.py`로 별도 실행한다. [실행 기록](reach.log)과 [체크섬](reach_checksums.txt)도 제공한다.

## 이전 차수의 개별 판정

[10,777행 직전 연구 보고서](decision.md) · [판정기](decision_guard.py) · [정칙시간 연장](decision_early.md) · [재시작 상수](interval_triad.md) · [원식 CSV](decision_exact.csv) · [십진수 CSV](decision_printed.csv) · [전체 결과](decision_summary.json)

유한한 첫 폭발은 마지막 시각의 0.467배보다 앞서야 한다. 마지막 네 구간에는 첫 폭발이 없고, 같은 초기자료를 갖는 모든 Leray–Hopf 해가 그 구간 자체에서 매끄럽다. 초기부터의 강해가 도달했는지는 10,777개 모두 미결이다. 초기 정칙시간 하한은 0.2035로 늘었다. 아래의 앞선 배포 자료는 당시의 판정 결과를 기록한다.

이 차수의 전체 재현은 이 폴더에서 python -m pip install -r requirements.txt 실행 후 python decision.py로 한다. 기존 검산까지 다시 실행한다.

## 10,777개 양방향 구간 검사

[전체 구간 탐색기](https://leegahuyn.github.io/MathScopeCompute/ns-window/#all10777) · [연구 보고서](post20.md) · [초기구간 증명](post20_early.md) · [재시작 증명](post20_restart.md) · [판정 코드](post20_interval.py) · [검산 요약](all10777_summary.json) · [실행 기록](post20_manifest.json)

정칙성과 첫 폭발을 구분하는 증가량의 극한을 도출하고, 양쪽의 충분조건을 독립적으로 검사한다. 정칙성 0개, 첫 폭발 0개, 미판정 10,777개다. 원식과 CSV 십진 시각을 별도로 검산했다. 실제 최대 정칙시간은 0.14665보다 길고 그때까지 부호 있는 조건 (P)가 성립한다. 후기의 (P)는 미증명이다.

Python 3.11 이상에서 이 폴더의 원본 CSV를 포함해 실행하면 이전 검산도 함께 재현된다.

~~~sh
python -m pip install -r requirements.txt
python post20.py > post20.log
~~~

## 누적 변형률 후속 연구

[누적 변형률 탐색기](https://leegahuyn.github.io/MathScopeCompute/ns-window/#strain)에서 원식과 십진수 격자의 양의 문턱 3,622개를 시각 399개로 묶어 비교한다. 전체 10,777개에서 개선 문턱이 추가로 양수가 된 두 점은 요약에 따로 기록했다. 실제 후기 정칙성 인증과 폭발 인증은 모두 0개다.

[연구 보고서](strain.md) · [초기 압력과 정칙시간](strain_pressure.md) · [국소 변형률 하한](strain_obstruction.md) · [중간 고윳값](strain_middle.md) · [검산 요약](strain_summary.json)

기본 재현 명령은 이번 변형률 검산과 115자리 Decimal 대조도 실행한다. 원본 입력 세 열을 복구해 쓰는 경우와 원본 CSV를 그대로 쓰는 경우를 구별한다. 이번 배포에는 입력 CSV와 주요 검산 로그가 포함된다.

**이전 H¹ 검산**　미판정이던 10,777개 관측점 모두에서 선택한 전 공간 H¹ 오차 비교식의 유효시간이 부족했다. 실제 판정비 상계를 1 미만으로 인증한 점은 0개다. 실제 판정비가 1 이상이라고 인증한 점도 0개다. 3차 전개는 내부에서 저차 잔차를 지우지만, 시각 2¹⁴⁰⁰까지 해가 이어진다면 그때 이미 정규화 속도 오차가 2²⁷⁰을 초과한다. 이 시각 이후에 놓인 표본은 10,453개다. 압력을 사영해 없애도 한쪽 절단면의 독립적인 잔차 하한이 남는다.

1. [3차 보정의 계수와 내부 잔차](bulk.md)
2. [전 공간 비교부등식과 인증이 멈추는 이유](h1.md)
3. [별도의 유한차원 사영과 수치 오차](galerkin.md)

## 새 국소 검산 결과

[국소 오차 탭](https://leegahuyn.github.io/MathScopeCompute/ns-window/#local)에서 각 표본의 상태와 초기 오차 상계를 비교할 수 있다.

- [전 공간 압력과 수평 성분을 포함한 3차 보정](boundary.md)은 초기 잔차의 세 계수를 지운다. 동일한 고정 다항식을 장기간 유지하는 방식의 한계를 다룬다.
- [실제 해와 선형 반복해의 균일 추정](seed_pressure.md)은 0 ≤ s < 1/30에 대한 서면 계산이다. [국소 에너지와 압력의 분할](uloc.md)은 공간 전체의 크기와 무관하게 단위 공마다 속도 오차를 제어한다.
- [판정량의 정량 비교와 후기 조건](local.md)은 닫힌 구간 0 ≤ s ≤ 1/64를 사용한다. 64번째 이론적 반복해의 단위 공 속도 오차는 2⁻¹²⁰, 부피로 정규화한 기울기 제곱 적분의 오차는 2⁻⁵⁵⁹ 미만이다. 초기 해의 기울기 제곱은 별도 전단 비교로 더 직접 추정한다.
- local_exact.csv, local_printed.csv는 각각 원식과 기존 CSV 시각에서 얻은 새 구간값이다. local_summary.json은 두 계산의 상수, 300·600비트 대조 개수, 파일 해시와 한계를 기록한다. boundary.py는 기호 검산, seed_pressure.py는 유리수 검산, local_check.py는 Arb 검산을 맡는다.
- 원래 미판정 10,777개 중 새로 실제 판정비를 인증한 것은 0개다. 첫 관측점부터 s > 2⁹⁸이다. 3,622개에서 양의 문턱을 얻었으나 필요한 누적 변형률의 상계는 미확보다. 7,155개는 이 문턱이 양수가 아니다. 미측정 값은 빈칸으로 남긴다.
- 국소 에너지와 압력의 서면 논증은 외부 검토 전이다. 구간 연산은 대입된 상수와 표본별 기준을 검산한다. 전 공간 3차원 해의 격자 계산이나 연장 검증까지 수행하지 않는다.

## 재현

Python 3.11 이상에서 이 폴더를 작업 디렉터리로 사용한다. 결과를 재생성하므로 원본을 보관하려면 복사본에서 실행한다.

~~~sh
python -m pip install -r requirements.txt
python reproduce.py
python reproduce.py --all
~~~

첫 실행은 고차 계수, 압력 상수, 두 오차 부등식의 선행조건과 새 표본 지표를 검산한다. 두 번째는 사영 계산과 별도 수치 대조도 포함한다. 모든 assert가 활성화된 일반 Python을 사용한다. GitHub에는 표시용 숫자와 정확한 시간 인덱스가 index.html 안에 있다. 원본 CSV가 없을 때는 여기서 입력 세 열을 복원하므로 입력 파일 자체의 해시는 달라진다. 오차 판정 CSV의 값과 해시는 동일하다. 원래 T₀ = 2⁻¹³, T₄₀₀ = 5.806688 × 10¹³⁵⁷⁴이며 정확 격자는 Tᵢ = T₀ (T₄₀₀ / T₀)^(i/400)이다. printed는 원본 CSV의 십진 표기를 그대로 시간으로 삼는다. n은 원본 순서이고 h = T·2⁻ⁿ, s = T−h이다. s와 T의 구간이 겹쳐도 h를 따로 저장해 소거를 피한다.

## 출력 해석

- bulk.json은 SymPy로 검사한 다항식이다. certificate_exact.csv와 certificate_printed.csv는 시각 방식별로 한 줄에 한 표본씩 기록한다. 각 지표는 2진 로그 구간이다. scaled_bulk는 내부 잔차만 e^(μs) 배 해서 부피의 제곱근으로 나눈 값이다. decay_D는 μs/ln 2다. normalized_target은 cμ/(√h·𝒱)이다. 실제 해의 상계가 없는 칸은 비어 있다.
- certificate.json은 판단을 가로막는 사유와 파일 해시를 기록한다. 두 정밀도에서 각 75,439개 구간이 겹치는지 검사하며, 표의 구간은 양쪽 계산을 모두 포함한다. 300비트와 600비트의 일치 자체로 해석학적 오차를 보장할 수 없다.
- all_*_0.csv, all_*_512.csv는 사영계에 대한 별도 정밀도 두 세트다. phase_enclosure에서는 C가 log₂(Gₙ/cμ)이고 energy_enclosure에서는 C에서 D를 빼야 한다. 여기의 D는 사영 문서의 D로, 내부 잔차의 decay_D와 다르다. edge는 다음 두 모드의 잔차다. 표본마다 두 계산의 구간이 겹치는지 audit.py가 검사한다. independent.py는 삼대각 행렬의 전체 고유모드를 직접 써서 48개 값을 따로 대조한다.
- 웹에서 저장하는 오차 검사 CSV는 두 격자 결과를 함께 포함하는 넓힌 구간이다. 사영 CSV는 화면용으로 반올림했다. 브라우저에서는 미리 계산한 결과를 조회한다. 정밀도 변경과 원자료 재생성은 위 스크립트에서 가능하다.

유한계의 수치가 작아지거나 비교식이 발산하더라도 실제 강해의 정칙성, 폭발, 모든 h에서의 극한을 결정할 수 없다. 강해가 해당 시각까지 이어졌다는 가정도 표본 검사만으로 보장되지 않는다.
