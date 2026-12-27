# 실제 해의 상대에너지로 분리한 평균 조건의 잔여항

[고정 초기값 문제](reach.md)에서 주어진 $W$로 출발한 모든 Leray–Hopf 약해를 대상으로 한다. $[0,70]$에서 정규화한 속도의 $L^2$ 오차를 제어하고 평균 조건의 첫 위반에 필요한 공간적 집중량을 구한다. 이 추정은 $70$까지의 강해 존재를 전제하지도, 증명하지도 않는다. [검산기](pav_transport.py) · [로그](pav_transport.log)

## 1. 전 공간 비교장의 지지와 오차

$Q=[-L,L]^3$, $\mathcal V=(2L)^3$, $D=2^{30}$으로 둔다. 일변수 함수 $\zeta$를 구간 $[-L-2D,L+2D]$의 지시함수에 $[-D/2,D/2]$의 균일확률밀도를 네 번 합성곱해 만든다. $\eta=\zeta(X)\zeta(Y)\zeta(Z)$라 하자. 이는 비교장에만 사용한다. 실제 초기자료의 폭 10인 절단함수는 그대로 둔다.

$\zeta$는 $C^3$이고 $[-L,L]$에서 1이며 $[-L-4D,L+4D]$ 밖에서 0이다. $j=1,2,3$차 미분은 서로 다른 합성곱 인자를 한 번씩 미분해 $(2/D)^j$로 상계한다. 따라서 $|\nabla\eta|\le4/D$, $|\nabla^2\eta|\le12/D^2$이다. $Q$ 바깥에서 비교장 또는 초기장의 지지가 들어가는 층의 상대 부피는 $\delta=16D/L$ 이하이다.

$$
\psi=X-t\sin Y,\quad P=(0,-\cos\psi,-\cos Y),\quad
C=\operatorname{curl} P=(\sin Y,0,\sin\psi),\qquad V=\operatorname{curl}(\eta P).
$$

$V$는 무발산이며 $Q$에서 $C$와 같다. $B=(\nabla V+\nabla V^\top)/2$, $S_C$를 $C$의 변형률이라 하자. $0\le t\le70$에서 $|P|\le2$, $|\nabla P|\le72$이다. $V=\eta C+\nabla\eta\times P$를 미분하면

$$
|B-\eta S_C|\le|\nabla V-\eta\nabla C|\le (2+72)4/D+24/D^2<\epsilon=2^{-20}.
$$

따라서 $|V|\le2$, $|\nabla V|\le80$, $|B|\le\sqrt{1+t^2/2}+\epsilon$이다. $S_C$의 비대각 성분은 $\cos Y/2,\cos\psi/2,-t\cos Y\cos\psi/2$이다. 행의 절댓값 합으로 $\|B\|_{\mathrm{op}}\le1+t/2+\epsilon$이다.

$P$의 공간 3계 편미분은 $71^3+3\cdot71\cdot70+70<2^{20}$ 이하이다. 더 낮은 계수도 같은 상계를 쓸 수 있다. 곱 미분의 여덟 항과 회전의 성분 차를 적용하면 $\nabla^2 V$의 각 성분은 $2^{24}$ 이하이다. 따라서 $|\nabla^2 V|,|\Delta V|<2^{30}$이고 $|\partial_t V|\le4$이다. $\partial_t C+C\cdot\nabla C=0$이므로 잔차는

$$
\frac{\|\partial_t V+V\cdot\nabla V-\mu\Delta V\|_2}{\sqrt{\mathcal V}}
\le 2^{12}\sqrt\delta+\mu2^{31}=:R_0 .
$$

$w=U-V$, $z=\|w\|_2/\sqrt{\mathcal V}$로 둔다. $z(0)\le4\sqrt\delta$이다. 약해의 에너지 부등식과 약방정식에서 $V$를 시험함수로 쓴 교차항 식을 더한다. 공간과 시간의 매끄러운 근사로 이 시험이 정당화되며 압력은 소거된다. 수송에서 $-\int w^\top B w$만 남고 점성 소산은 음이 아닌 좌변에 남는다. 따라서

$$
z(t)^2\le z(0)^2+2\int_0^t ((1+v/2+\epsilon) z(v)^2+R_0 z(v))\,dv .
$$

우변에 양의 상수를 더한 제곱근의 미분부등식을 적분하고 그 상수를 0으로 보내면

$$
\boxed{z(t)\le(4\sqrt\delta+t R_0)e^{t^2/4+(1+\epsilon)t}
<\begin{cases}2^{-2000}&t\le4.3,\\2^{-144}&t\le70.\end{cases}}\tag{1}
$$

거의 모든 시각에서 얻은 부등식은 약연속성과 노름의 하반연속성으로 모든 시각에 성립한다. 이 비교에는 실제 전이층의 초기 오차와 시간 잔차가 모두 들어간다.


## 2. 속도 오차를 중간대역의 생산항으로 옮기기

$\Pi$는 $k<|\xi|\le K$의 푸리에 사영이다. $B$는 비교장의 전체 변형률이고 $F=S_m-B$는 $\Pi U-V$의 변형률이다. (1)에 $V$에서 누락된 주파수를 더한다. 낮은 쪽은 벡터 퍼텐셜의 $L^2$ 노름에 $k$를 곱하고 높은 쪽은 $\|\nabla V\|_2/K$로 잡으면

$$
\|\Pi U-V\|_2/\sqrt{\mathcal V}\le z+3k+160/K
<\begin{cases}2^{-1999}& t\le4.3,\\2^{-143}& t\le70.\end{cases}
$$

$\langle M,N\rangle=\mathcal V^{-1}\int M:N$이라 하자. $B,B^2$와 $F$의 내적에서 미분을 비교장 쪽으로 옮긴다. 발산의 축약계수에 2를 쓰면

$$
|\langle B,F\rangle| \le 2\cdot 2^{31}2^{-143},\qquad
|\langle B^2,F\rangle|\le 2\cdot160\cdot 2^{31}2^{-143}.
$$

이는 실제 전 공간의 적분이다. $y\ge 2\|S_m\|_2^2$이고 $Q$에는 정수 개의 주기가 들어 있다. $G=1+t^2/4$, $f=\|F\|_2^2/\mathcal V$, $Y=y/\mathcal V$라 쓰면

$$
Y\ge 2\langle B,B\rangle+4\langle B,F\rangle+2f
\ge G+2f-2^{-100}.\tag{2}
$$

특히 거의 모든 시각 $0\le t\le70$에서 기울기 에너지의 실제 하한을 얻었다. $B$의 행렬식은 중심 상자에서 평균이 $-t/16$이다. 층에서 $4\cdot80^3\delta<2^{-100}$이므로 $|-4\int\det B/\mathcal V-t/4|<2^{-100}$이다.

다음 두 항은 아직 부호가 정해지지 않은 잔여항이다.

$$
J_2=-\frac4y\int\operatorname{tr}(BF^2),\qquad
J_3=-\frac4{3y}\int\operatorname{tr}(F^3).
$$

$p_m\le-4\int\det S_m/y$에서 대각합을 전개한다. 선형항은 $-4\langle B^2,F\rangle/Y$이고 위 상계로 제어된다. 남은 항은
$$
p_m\le \frac{t}{4+t^2}+J_2+J_3+2^{-90}.\tag{3}
$$

또 $|(F^2)^0|=|F|^2/\sqrt6$이다. 여기서 위첨자 $0$은 대각합을 제거하는 연산이다. $b(t)=\sqrt{(2+t^2)/3}$로 놓으면
$$
J_2\le\frac{2f}Y (b(t)+2\epsilon/\sqrt6).
$$
따라서 상수항 $t/(4Y)$과 이차항을 함께 다룰 수 있다. $t/4\le G b(t)$이므로 (2)를 적용하면
$$
\boxed{p_m\le b(t)+2^{-18}+J_3.}\tag{4}
$$

## 3. 원래 평균 조건의 위반에 필요한 실제 잔여량

$u=1/5$이고 $B_0(t)=1.12(1+\log_4(5t))$이다. $u<t\le4.3$에서 원래의 $D(u,t)\le B_0(t)$가 깨지면 (4)에 따라

$$
\int_u^t J_3(v)\,dv>
B_0(t)+2\ln\frac{1+t}{1+u}-\int_u^t b(v)\,dv-2^{-18}(t-u)>0.057.
\tag{5}
$$

마지막 식의 가운데 함수는 오목하다. 따라서 두 끝만 검사한다. 오른쪽 끝에서 0.0571965보다 크며 $b$의 원시함수는 $(v\sqrt{v^2+2}/2+\operatorname{arsinh}(v/\sqrt2))/\sqrt3$이다. 마찬가지로 $4.3\le t\le70$에서 위반하면 (3)에 의해

$$
\int_u^t (J_2+J_3)(v)\,dv >
B_0(t)+2\ln\frac{1+t}{1+u}
-\frac12\ln\frac{4+t^2}{4+u^2}-70\cdot2^{-90}>5.71.
$$

우변은 증가한다. 이는 $t/(4+t^2)<2/(1+t)$에서 따른다.

특히 (5)가 성립하면 **다음 두 적분 중 적어도 하나가 표시된 문턱을 넘어야 한다.** $F_{>}$는 $F$ 중 $|\xi|>2^{1900}$인 성분이다.
$$
\int_u^t\frac{\int_{\{|F|>2^{50}\}}|F|^3\,dx}{y}\,dv>0.05
\quad\text{또는}\quad
\int_u^t\frac{\|F_{>}\|_2^2}{y}\,dv>2^{-59}.
$$

실제로 $2^{1900}$ 이하에서 (1)과 사영 오차로 $\|F-F_{>}\|_2/\sqrt{\mathcal V}<2^{-98}$이다. $|\operatorname{tr}(F^3)|\le |F|^3/\sqrt6$이며 작은 진폭 영역에서는 $|F|^3\le2^{50}|F|^2$이다. 두 문턱이 모두 지켜지면 플랑슈렐 직교성과 (2)에 의해 $\int_u^t J_3$는

$$
\frac4{3\sqrt6}\left(0.05+2^{50}(2^{-59}+5\cdot2^{-194})\right)<0.057
$$

이므로 모순이다. 이 결과는 전단 자체에서 벗어난 성분이 실제 해에 얼마나 집중되어야 하는지를 정량화한다. 상대에너지 상계는 이 두 적분이 작은 것까지 보이지 않는다. 따라서 위 부등식만으로 시각 4.3 또는 70의 정칙성을 인증하지 않는다.
