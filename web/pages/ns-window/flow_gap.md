# 단계마다 유계 적분 하나를 쓰는 구간 판정

[검산 코드](flow_gap.py) · [실행 로그](flow_gap.log) · [기존 소산 및 비정칙 검사](window.md)

고정 초기값의 임의의 Leray–Hopf 해 하나와 양 끝을 포함한 $I=[s,T]$를 택한다. $h=T2^{-n}$, $s=T-h$, $n\ge1$이다. 구간 전체가 정칙이면 0, 비정칙시각이 하나라도 있으면 1인 극한값을 구성한다. 각 단계에서는 길이 $h2^{-j}$인 모든 작은 칸을 따로 순회할 필요가 없다.

**유한 계산의 결과.** 기존 포괄을 가진 실제 해의 대조 구간 $[1/10,1/5]$에서는 0단계부터 36,890단계까지 값이 정확히 1이지만 36,891단계부터 정확히 0이다. [표본 원본](MathScope_fixed_T_n.csv)의 10,773개 구간에는 이 정도의 해 자료가 없다. 원식·십진수 격자 각각에서 이 글의 입력으로는 정칙 0건, 비정칙 0건, 미판정 10,773건이다. 극한에 두 값만 가능하다는 정리와 모든 입력에 대해 유한 시간에 종료하는 판정법은 구별해야 한다.

## 1. 이진값의 증명

[정규화와 재시작](window.md)에서 $y=\|\nabla U\|_2^2$, $\mu=2^{-4105}$, $C^2=2^{26}\pi^2\mu^3/243$이다. $y$는 거의 모든 시각에 정의되며 영측집합에서의 값을 정할 필요는 없다. 비음수 $x$에 대해

$$
\psi(x)=\min(1,\max(0,2x-1)),\qquad d=d_j=h2^{-j},
$$

$$
b_j=\min\left(1,\frac1d\int_{s-d}^{T}
\psi\left(\frac{\sqrt d\,y(r)}C\right)dr\right).
\tag{1}
$$

$x<0$에서도 같은 식으로 0을 준다. $s\ge h$이고 $s-d$의 왼쪽 여유가 단계마다 줄어들므로 왼끝 $s$를 놓치지 않으면서 $s$ 직전의 다른 비정칙시각을 영구히 포함하지 않는다.

**비정칙인 경우.** $\sigma\in[s,T]$가 비정칙이면 거의 모든 $r\in(\sigma-d,\sigma)$에 대해 $y(r)\ge C/\sqrt{\sigma-r}$이다. 그렇지 않으면 그러한 좋은 시각의 $H^1$ 자료에서 강해를 재시작하여 $\sigma$를 지나며, 약강 유일성으로 주어진 약해도 그 근방에서 정칙이 된다. 이는 [삼중곱 부등식](interval_triad.md)과 [약강 유일성](decision.md) 6절의 귀결이다. 따라서 길이 $d$ 전체에서 피적분함수가 거의 어디서나 1이고 $b_j=1$이다. $\sigma=s,T$도 포함한다.

**정칙인 경우.** 정칙시각은 열린집합을 이루므로 콤팩트성으로 어떤 $\delta>0$과 $M<\infty$에 대해 $[s-\delta,T]$에서 $y\le M$이다. $d\le\delta$이고 $\sqrt d M/C\le1/2$이면 적분은 0이다. 따라서

$$
\boxed{\quad b_\infty=\inf_{j\ge0} b_j=\lim_{j\to\infty} b_j
=\begin{cases}0,&[s,T]\text{ 전체 정칙},\\1,&[s,T]\text{ 안에 비정칙시각 존재}.\end{cases}\quad}
$$

수열의 단조성은 쓰지 않았다. 초기 강해가 $s$까지 이어졌는지, 비정칙시각이 최초 폭발인지에 대한 판정은 포함하지 않는다.

### 한 단계의 여유를 이후 모든 단계로 옮기기

인증된 $b_j\le\eta<1$이 있으면 $I$는 정칙이다. 더 정량적으로 $z\in I$의 직전 길이 $d$에서 $\psi$의 평균이 $\eta$ 이하이므로 좋은 시각 $r\in(z-d,z)$를

$$
y(r)\le \alpha C/\sqrt d,\qquad \alpha=(1+\eta)/2<1
$$

로 택할 수 있다. 평균의 상계보다 거의 어디서나 엄격하게 크면 적분이 그 상계를 초과하기 때문이다. 재시작 미분부등식 $y'\le y^3/(2C^2)$으로

$$
y(z)\le \frac{C\alpha}{\sqrt{d(1-\alpha^2)}}.
$$

또 $z\in[s-(1-\eta)d/2,T]$이면 $(z-d,z)\cap[s-d,T]$의 길이는 $(1+\eta)d/2$ 이상이다. 그 위 평균의 상계는 $2\eta/(1+\eta)$이고 같은 계산에서 $\alpha$를 $\alpha'=(1+3\eta)/(2+2\eta)$로 바꾸면 된다. $1-(\alpha')^2\ge(1-\eta)/4$이므로 이 넓은 구간에서 $y\le 2C/\sqrt{d(1-\eta)}$이다. 따라서

$$
2^{-k}\le(1-\eta)/16\quad\Longrightarrow\quad b_{j+k}=0 .
\tag{2}
$$

코드의 **zero_from**은 이 식을 적용한 보장 단계다. 이미 $b_j=0$이면 적분구간과 $\psi$의 단조성으로 이후에도 0이므로 $j$ 자체를 반환한다.

## 2. 유한한 해 자료로 적분을 감싸는 방법

(1)의 구간 전체를 연속된 칸으로 나누고 각 칸의 길이 비율을 $w_i$라 하자. 합은 정확히 1이고 적분을 $d$로 나눈 계수는 $(1+2^j)\sum_i w_i\,\operatorname{avg}_i \psi(x)$이다. 여기서 $x=\sqrt d\,y/C$이다. 위치를 $T$에서 아주 작은 수를 빼서 복원하지 않는다.

* **uniform**은 칸 전체의 거의 모든 시각에 적용되는 $y$의 하한과 상한을 받는다. 양 끝에 $\psi$를 적용한다.
* **mean**은 칸 평균의 하한과 상한을 받는다. 평균 상계만 있으면 $0\le\operatorname{avg}\psi(x)\le\min(1,\operatorname{avg} x)$를 쓴다. 추가로 $x\le M$인 점별 상계가 있으면 아래 식도 사용한다. 실제 입력 cap은 $y$의 점별 상계다.

$$
\frac{[2\operatorname{avg}x-1]_+}{\max(1,2M-1)}
\le \operatorname{avg}\psi(x)\le\psi(M).
$$

왼쪽은 $0\le x\le M$에서의 점별 비교 후 양의 부분의 볼록성으로 따른다. 평균 자체에 $\psi$를 적용하면 틀릴 수 있다. 예를 들어 $x$가 항상 $1/2$이면 평균 피적분값은 0이지만, 같은 길이로 0과 1을 번갈아 취하면 $1/2$이다.

* **approx**는 칸마다 상수인 근사 $\widetilde y$와 전체 구간의 입증된 절대오차 $e\ge\int_{s-d}^T |y-\widetilde y|\,dr$를 받는다. $\psi$가 2-립시츠이고 마지막 포화 함수가 1-립시츠이므로

$$
|b_j(y)-b_j(\widetilde y)|\le\frac{2e}{C\sqrt d}.
$$

점 표본만 주어지고 그 사이의 오차가 빠져 있으면 이 증거가 되지 않는다. 모든 칸은 같은 해에 관한 것이어야 한다.

### 정규화된 소산량만 있는 경우

$E_+=(1+124/L)(2L)^3$, $L=\pi2^{4097}$로 두고 $D([s-d,T])=(2\mu/E_+)\int_{s-d}^T y\le D_+$라 하자. $\psi(x)\le x$와 에너지 부등식에서

$$
0\le b_j\le\min\left(1,\frac{\min(1,D_+)E_+}{2\mu C\sqrt d}\right).
\tag{3}
$$

$D_+$가 하계가 되지는 않는다. [기존 정칙성 검사 R](window.md)은 비정칙시각 바로 앞의 $1/\sqrt{\sigma-r}$을 적분하므로 소산 하나만 쓸 때 더 강한 계수를 준다. (3)의 용도는 다른 형태의 적분 상하계와 교차시키는 것이다.

### 추가 증거가 있으면 두 방향 비교가 가능한 경우

어떤 $N,\varepsilon$에 대해 모든 $j\ge N$에서 $|b_j-b_\infty|\le\varepsilon$을 **별도로 증명한 경우**를 생각하자. $j\ge N$이고 $b_j$의 인증 구간이 $[\ell_j,u_j]$이면 $\ell_j>\varepsilon$은 비정칙, $u_j<1-\varepsilon$은 정칙을 보장한다. 예컨대 $\varepsilon=1/4$이고 수치 구간의 폭이 $1/4$ 이하라면 반드시 두 경우 중 하나가 판정된다. 어느 단계에서든 $u_j<1$이면 이 수렴률 없이도 정칙이다. 수렴률의 존재는 1절에서 따르지만 $N$의 수치 상계가 제공되지는 않는다.

[기존 B1·B2](window.md)도 함께 쓸 수 있다. 이 두 증거의 구간은 왼쪽 여유를 포함하지 않는 **원래 $[s,T]$**이다. 닫힌 구간의 정규화 에너지 감소 하계가 해당 구간의 정규화 소산 상계를 엄격하게 넘거나, $[s,T]$에서 정의한 부호 있는 성장 적분 $W$의 인증 하계가 0 이상이면 비정칙이다. 동일한 구간에서 두 결론을 동시에 강제하는 입력은 거절한다.

## 3. 고정해에서 실제로 계산한 적분

### 이미 정칙성이 알려진 대조 구간

$h=s=1/10$, $T=1/5$로 둔다. 이 구간은 10,773개에 포함되지 않는다. [이미 증명한 포괄](reach_early.md) $|y/\mathcal V-1-r^2/4|<2^{-3880}$, $\mathcal V=(2L)^3$로 $0\le r\le1/5$에서 $0.99\mathcal V\le y\le1.02\mathcal V$이다. 새 초기 연장 가정은 없다.

* $j\le36888$이면 $\sqrt d\,y/C\ge1$이다. 길이 $h+d$가 모두 기여하므로 $b_j=1$이다.
* $j=36889,36890$이면 $1/2<\sqrt d\,y/C<1$이다. 이때 (1)의 피적분함수가 선형이므로 실제 적분은 다음 범위에 있다.

$$
\int_{s-d}^T\psi\,dr=(h+d)
\left[\frac{2\sqrt d\,\mathcal V}C
\left(1+\frac{7h^2-4hd+d^2}{12}+\epsilon\right)-1\right],
\qquad |\epsilon|\le2^{-3880}.
$$

각각 약 $0.0529251544930529021$, $0.00813441375603813345$로 모두 $d$보다 크다. 따라서 두 단계에서도 $b_j=1$이다.
* $j\ge36891$이면 $\sqrt d\,y/C\le1/2$라서 $b_j=0$이다.

**이 실제 정칙해에서 연속 36,891개 단계가 정확히 1이다.** 이 현상은 수치 오차를 줄여도 사라지지 않는다.

### 10,773개에 대입한 범위

[입력 검사](window.py)의 원식과 십진수 표를 개별로 읽고 $j=0,1,6,32,100000$에서 (3)에 $D_+=1$을 대입했다. 한 격자와 한 정밀도당 53,865회다. $j=0$일 때 $E_+/(2\mu C\sqrt h)$의 격자별 최솟값조차 $7.90\cdot10^{17}$보다 크고 이 계수는 $2^{j/2}$배씩 커진다. 따라서 이 자료의 상계는 모든 단계에서 1이다. 이는 $b_j=1$을 주장하는 결과가 아니다.

$n=1,j=0$인 399개에서는 $[s-d,T]=[0,T]$이므로 [초기 전 공간 추정](flow_core.md)에서 얻은 $[0,70]$의 하계 $y\ge\mathcal V/2$와 $\sqrt d\,\mathcal V/2>C$를 써서 실제 적분에 적어도 $70$이 기여함을 확인했다. 이 경우 $b_0\ge 70/d$이다. 이 범위도 극한값을 가르지 못한다. 추가 자료를 넣지 않은 10,773개에는 검증되지 않은 $y$ 근사나 수렴률을 부여하지 않았다.

## 4. 유한 해상도의 비균일성

유한한 마지막 단계 $N$을 정하고 $0<\delta<d_N$을 고른다. $(\delta/2,\delta)$에 지지된 매끄러운 확률밀도 $\rho$에 대해 $f(z)=\int\max(z,v)\rho(v)\,dv$로 둔다. $[s-h,T)$에서 다음 두 **스칼라 함수**를 비교한다.

$$
y_1(r)=C/\sqrt{T-r},\qquad y_2(r)=C/\sqrt{f(T-r)}.
$$

$0\le f'\le1$이므로 둘 다 $y'\le y^3/(2C^2)$를 만족한다. $f(z)\ge z$이므로 두 함수의 소산 $2\mu\int y$는 $4\mu C\sqrt{2h}$ 이하이다. 검산 대상의 모든 행에서 이 비용은 $E_+$보다 작다. 첫 함수는 $T$에서 발산하며 둘째는 매끄럽다. 그러나 $j\le N$일 때 $T-d_j<r<T$이면 $f(T-r)\le d_j$이다. 따라서 두 함수 모두 그 단계의 $b_j$가 전부 1이다.

이 예는 동일한 초기자료의 두 Navier–Stokes 해를 구성하지 않는다. 소산 예산과 스칼라 미분부등식 및 임의의 유한 단계까지의 포화값만으로는 비정칙성이나 공통 수렴 단계를 추론할 수 없다는 사실을 보인다.

## 5. 사용법

~~~sh
python -m pip install -r requirements.txt
python flow_gap.py > flow_gap.log
python flow_gap.py --test-only
python flow_gap.py --grid exact --id 1 --level 0
python flow_gap.py --grid printed --id 10773 --level 1 --evidence bounds.json
~~~

전체 검산은 [원본](MathScope_fixed_T_n.csv)과 [window.py](window.py)의 입력 함수를 사용한다. 산술 시험만 실행하는 --test-only에는 Python 3.10 이상과 python-flint가 필요하다. [실행 로그](flow_gap.log)는 300·600·1200비트 각각에서 두 칸으로 구성한 3,468개 적분 포괄과 잘못된 입력 16개에 대한 거절, 판정 경계 및 위 대조 계산을 포함한다.

개별 계산은 --evidence - 로 표준입력을 읽을 수 있다. 다음은 실행 형식을 확인하는 **가상 입력**이다. 이 예의 근사값이나 오차가 해당 해에 실제로 입증되었다는 뜻은 없다.

~~~json
{
  "grid": "printed",
  "original_id": 10773,
  "level": 1,
  "reference": "형식 시험용 가상 자료",
  "cells": [
    {"kind": "approx", "width": "1/3", "value": 1},
    {"kind": "approx", "width": "2/3", "value": 0}
  ],
  "l1_error": "1e-50000"
}
~~~

정수가 아닌 수치에는 따옴표로 감싼 유리수나 십진수를 쓴다. cells는 왼쪽부터 연속된 칸을 나타내며 width의 합이 정확히 1이어야 한다. 모든 칸이 approx인 경우 전체 l1_error가 필수다. 그 대신 아래와 같이 uniform 및 mean을 혼용할 수 있다.

~~~json
{
  "grid": "printed",
  "original_id": 10773,
  "level": 1,
  "reference": "형식 시험용 가상 자료",
  "cells": [
    {"kind": "uniform", "width": "1/4", "lo": 0, "hi": "1e3000"},
    {"kind": "mean", "width": "3/4", "lo": 0, "hi": "1e3000", "cap": "1e3100"}
  ],
  "D_upper": 1,
  "growth_lower": -1,
  "drop_lower": 0,
  "viscous_upper": 1
}
~~~

| 선택 입력 | 적용 범위 |
|---|---|
| D_upper | 왼쪽 여유를 포함한 $[s-d,T]$의 정규화 소산 상계 |
| modulus | 예를 들어 {"start":6,"error":"1/4"}는 모든 $j\ge6$에서 오차 $1/4$ 이하라는 **입증된** 수렴률 |
| growth_lower | 원래 $[s,T]$에서 $W$의 하계 |
| drop_lower, viscous_upper | 원래 $[s,T]$에서 정규화 에너지 감소 하계와 소산 상계. 함께 입력한다 |

외부 근거가 있으면 결과에는 CONDITIONAL_ON_SUPPLIED_BOUNDS가 표시된다. 형식과 구간연산을 검증하며 입력의 해석학적 진위나 동일한 해에 관한 것인지는 사용한 증명으로 확인해야 한다. JSON의 lo, hi는 각각 하한과 상한을 감싼 Arb 출력이다. 판정은 출력용 자릿수로 반올림하기 전에 수행한다.

### Python에서 직접 호출

~~~python
from flow_gap import from_dissipation, from_cells, decide

gap = from_dissipation(d, D_upper, mu, C, E_plus)
extra = from_cells(d, j, C, cells, l1_error=e)
result = decide(j, gap.intersect(extra))
print(result.verdict, result.reasons, result.zero_from)
~~~

위의 e는 근사 칸을 쓸 때만 전달한다. 별도 적분 포괄이 없다면 decide(j, gap)으로 충분하다. 두 종류의 입력은 동일한 $j,d$를 사용해야 한다. 결과의 REGULAR와 SINGULAR는 위에서 정의한 닫힌 구간의 판정이다. UNRESOLVED는 주어진 유한 증거만으로 두 경우를 구별할 수 없다는 뜻이다.
