# 절단 전단과 실제 해의 거리 및 누적 변형률의 하한

## 1. 실제 초기자료와 결론

[기존 국소 검산](local.md)의 고정 초기자료를 사용한다. $L=2^{4097}\pi$, $\mu=2^{-4105}$, $Q=[-L,L]^3$, $\mathcal V=(2L)^3$이고 $\chi=\theta(X)\theta(Y)\theta(Z)$이다. $W=\operatorname{curl}(0,-\chi\cos X,-\chi\cos Y)$는 $Q$에서 $(\sin Y,0,\sin X)$이다. 따라서 $\int_Q|W|^2=\mathcal V$이다. 두께 10인 전이층의 부피는 $31\mathcal V/L$보다 작다. $0\le\theta\le1$, $|\theta'|\le 1/4$로부터 각 성분의 크기는 차례로 $3/2,1/4,5/4$ 이하이므로 $|W|^2<4$이다. 이로써 $\|W\|_2^2\le E_+=(1+124/L)\mathcal V<2\mathcal V$이다.

$U$는 이 초기자료로 시작한 전 공간 무외력 강해이며 최대 정칙시간은 $S_*$이다. $0\le a\le t<S_*$에서

$$
S_U=\tfrac12(\nabla U+\nabla U^\top),\qquad
\lambda(r)=\|[\lambda_{\max}(S_U(r))]_+\|_\infty,\qquad
A(a,t)=\int_a^t\lambda(r)\,dr
$$

로 둔다. $\operatorname{tr}S_U=0$이므로 모든 고윳값은 $[-2\lambda,\lambda]$ 안에 있다. 서로 다른 좌표 $i,j$에서는 $2|(S_U)_{ij}|\le3\lambda$이다. 단위벡터 $(e_i\pm e_j)/\sqrt 2$에 대한 이차형식의 차를 취하면 된다.

**무조건부 결론**은 다음과 같다.

$$
\exists\,0<r<\min\{106,S_*\}\quad A(0,r)>2800.
$$

먼저 인계본의 $300,1408$ 논증과 24개 표본의 조건을 2–7절에서 확인한다. 이어 8절에서 수송장을 바꾸고 집중 시험함수로 더 큰 하한을 얻는다. 9–10절에서는 짧은 비교, 점성 전단으로의 재시작 및 열방정식 시험을 통해 후기의 공간적 차이를 검토한다. 표본 수는 각 시간 격자에서 따로 센다. 이 문서는 외부 동료 심사 전의 서면 증명이다. [상수 검산](obstruction_check.py)과 [표본 집계](strain_check.py)를 구분한다.

$A(0,r)$의 하한은 $S_*>106$을 보장하지 않는다. 모든 관심 표본에서 $s/2>300$이다. 그러므로 이 하한으로 후기 $\Lambda_s=A(s/2,s)$를 판정할 수 없다.

## 2. 속도의 점별 상계

$M=\|U(r)\|_\infty$라 하자. $|U(r,x)|=m>0$인 점을 잡는다. 단위벡터 $\omega$가 $U(r,x)\cdot\omega\ge m/2$를 만족하면

$$
U(r,x+\ell\omega)\cdot\omega
\ge m/2-2\lambda\ell\ge m/4
\qquad(0\le \ell\le m/(8\lambda)).
$$

이 방향들의 단위구면 넓이는 $\pi$이다. 이 부채꼴 안에서 속도 제곱을 적분하고 에너지 감쇠를 적용하면

$$
\frac{\pi m^5}{3\cdot16\cdot8^3\lambda^3}
\le\|U(r)\|_2^2\le 16L^3 .
$$

$\lambda=0$이면 임의로 긴 부채꼴을 쓸 수 있으므로 $M=0$이다. 따라서 언제나

$$
M\le 12 L^{3/5}\lambda^{3/5}
$$

이다. 여기서는 $16\cdot3\cdot16\cdot8^3<12^5\pi$를 사용했다.

## 3. 압력의 공간 분해

중심 상자에서만 비교하는 장을

$$
C(r,x)=(\sin Y,0,\sin(X-r\sin Y)),\qquad
w=U-C,\qquad
\eta(x)=\min\{1,2(1-|x|_\infty/L)_+\}
$$

로 둔다. $\eta$는 $Q'=[-L/2,L/2]^3$에서 1이고 $\|\nabla\eta\|_\infty\le2/L$이다. $C$는 비압축성이며 $\partial_r C+(C\cdot\nabla)C=0$, $|C|\le\sqrt2$, $|\Delta C|\le4(1+r)^2$이다. 다음 노름을 쓴다.

$$
z=\|\eta^5w\|_{L^2(Q)}/\sqrt{\mathcal V},\qquad
D=\|\eta^4w\|_{L^2(Q)}/\sqrt{\mathcal V},\qquad
P=\|\eta^4p\|_{L^2(Q)}/\sqrt{\mathcal V}.
$$

압력은 전 공간의 $L^2$ 대표 $p=\mathcal T(U\otimes U)$로 택한다. 여기서 $\mathcal T F=(-\Delta)^{-1}\partial_i\partial_jF_{ij}$이고 반복 지표는 합한다. 푸리에 승수의 프로베니우스 노름은 1이어서 $\|\mathcal T F\|_2\le\|F\|_2$이다. 원점 밖에서 핵의 프로베니우스 노름은 $\sqrt6/(4\pi|x|^3)<1/(5|x|^3)$이다. 원점의 분포항은 아래 원거리 추정에 기여하지 않는다.

$H=\mathbf1_Q C\otimes C$와 $F=U\otimes U-H$로 분리한다. $\|\mathcal T H\|_2\le2\sqrt{\mathcal V}$, $\|F\|_1\le4\mathcal V$이다. $Q$의 내부에서 $\partial_i\partial_j(C_iC_j)=0$이므로 $\mathcal T H$는 그곳에서 조화함수다.

$d=2^{-k}$, $k=0,1,\ldots$에 대해 층 $E_d=\{d/2<\eta\le d\}$와 인접 영역 $N_d=\{d/4<\eta\le2d\}$를 둔다. $x\in E_d$이면 반지름 $dL/8$인 열린 공은 $N_d$ 안에 있다. 따라서 다음 세 추정이 성립한다.

1. 조화함수의 평균값 성질과 코시–슈바르츠에 의해 $|\mathcal T H(x)|\le2\sqrt{\mathcal V}/\sqrt{(4\pi/3)(dL/8)^3}\le128d^{-3/2}$이다.
2. 원거리에서는 $|\mathcal T(\mathbf1_{N_d^c}F)(x)|\le(4\mathcal V/5)(8/(dL))^3<3300 d^{-3}$이다.
3. 인접 영역에서는 $\|\mathbf1_{E_d}\eta^4\mathcal T(\mathbf1_{N_d}F)\|_2\le d^4(M+2)\|\mathbf1_{N_d}w\|_2\le4^4(M+2)\|\mathbf1_{N_d}\eta^4w\|_2$이다.

처음 두 항의 합에 $\eta^4$를 곱하면 점별로 3500 이하이다. 세 번째 항은 $E_d$가 서로소이고 $N_d$가 기껏해야 3겹으로 겹치므로 제곱합으로 처리한다. 따라서

$$
P\le3500+512(M+2)D .
$$

## 4. 국소 오차 부등식

$Q$의 내부에서 성립하는 차 방정식은

$$
\partial_r w+(C\cdot\nabla)w+(w\cdot\nabla)U+\nabla p
=\mu\Delta w+\mu\Delta C .
$$

$\eta^{10}w$를 곱하고 $\mathcal V$로 나눈다. 무발산 조건과 영 경계값을 이용해 부분적분한다. 가중함수는 립시츠이고 $\eta^{10}w$의 경계 흔적은 0이므로 약한 미분으로 충분하다. 수송항은 $20zD/L$, 압력항은 $20zP/L$로 지배된다. 점성항에는 $\int\eta^{10}w\cdot\Delta w=-\|\nabla(\eta^5 w)\|_2^2+\int|\nabla\eta^5|^2|w|^2$를 쓴다. 따라서

$$
\tfrac12(z^2)'\le2\lambda z^2+
\frac{20}{L}z(D+P)+\frac{100\mu}{L^2}D^2+4\mu(1+r)^2 z .
$$

$Z=\sqrt{z^2+L^{-2}}$라 둔다. 이 문서의 보조량 $Z$는 [주 정리](strain.md)의 $\|\Delta U\|_2^2$와 별개이다. 에너지 감쇠로 $\|w\|_{L^2(Q)}/\sqrt{\mathcal V}<4$이다. 횔더 부등식에 의해 $D\le4$이고 $D\le4^{1/5}z^{4/5}\le 2L^{1/5}Z$이다. $Z$로 나누고 3절의 압력 평가를 넣으면, 고정된 $t$에 대해 $a\le r\le t$에서

$$
Z'(r)\le
\left(2\lambda(r)+42000L^{-4/5}(M(r)+2)\right)Z(r)
+\frac{F_t}{L},\qquad
F_t=70000+1600\mu+4\mu L(1+t)^2.
$$

여기서 $20(1+512)\cdot2<42000$을 사용했다. 2절의 속도 상계와 시간 횔더 부등식으로

$$
\Gamma(t,H)=42000 L^{-1/5}
\left(12t^{2/5}H^{3/5}+2tL^{-3/5}\right)
$$

를 정의하면 $A(a,t)\le H$일 때 모든 $a\le r\le t$에 대해

$$
z(r)\le
\exp(2H+\Gamma(t,H))
\left(z(a)+\frac{1+t F_t}{L}\right).
\tag{1}
$$

초기부터 비교할 때는 $z(0)=0$이다. 실제로 $M$의 시간 적분에는 구간 길이만 등장하므로 (1)의 $\Gamma(t,H)$와 $1+tF_t$를 각각 $\Gamma(t-a,H)$와 $1+(t-a)F_t$로 바꾸어도 성립한다. 여기서 $F_t$ 자체는 절대시각으로 평가해야 한다.

## 5. 전단을 검출하는 시험함수

$r\ge2$라 하고 $\psi=X-r\sin Y$라 둔다. $Q'$에서

$$
\alpha(v)=\cos^2(\pi v/L),\qquad
\Psi=\alpha(X)\alpha(Y)\alpha(Z)\cos Y\cos\psi
$$

를 쓴다. $\Psi$의 경계값은 0이다. $\mathcal V'=\mathcal V/8$이라 하자. $L/(2\pi)=2^{4096}$이므로 $\alpha(v)$와 $\cos(2v+\gamma)$의 곱은 길이 $L$인 구간에서 적분하면 0이다. $X,Y,Z$ 순으로 적분하면

$$
\frac1{\mathcal V'}\int_{Q'} \Psi(\partial_Y C_3+\partial_Z C_2)
=-r\cdot\frac14\cdot\frac14\cdot\frac12
=-\frac r{32}.
$$

한편 $\int_{Q'}|\Psi|\le\mathcal V'/8$이고
$|(\partial_Y\Psi,\partial_Z\Psi)|\le1+r+2\pi/L\le2r$이다.
따라서 부분적분과 $2|(S_U)_{23}|\le3\lambda$를 이용하면

$$
\frac r{32}\le \frac{3\lambda(r)}8
+2r\frac{\|w\|_{L^2(Q')}}{\sqrt{\mathcal V'}}
\le \frac{3\lambda(r)}8+2r\sqrt8\,z(r).
$$

특히 $z(r)\le1/512$이면 $\sqrt8\,z(r)<1/128$이므로 $\lambda(r)\ge r/24$이다.

## 6. 초기 누적 변형률의 하한

$S_*>300$이고 $A(0,300)\le1408$이라고 가정한다. 상수만 비교하면

$$
F_{300}<10^5,\qquad \Gamma(300,1408)<0.01,\qquad
\frac{(1+300\cdot10^5)e^{2816+0.01}}{L}<\frac1{512}.
$$

식 (1)에 의해 $[0,300]$에서 $z<1/512$이다. 5절의 하한을 적분하면

$$
A(0,300)\ge\int_2^{300}\frac r{24}\,dr
=\frac{300^2-4}{48}>1408
$$

이므로 모순이다. $S_*>300$ 자체를 여기서 도출한 것은 아니다.

## 7. 후기 문턱을 만족하려면 중간 시각에 필요한 변화

$0<b<1$, $B=(1-\ln b)/2$, $2^{98}<s\le2^{1400}$, $B\le18000$을 가정한다. $b$는 [기존 표본의 계수](local.md)이다. $s<S_*$일 때 $\Lambda_s<B$라면 반드시

$$
z(s/2)>\frac{b}{1024e}-\frac{1+s F_s}{L}.
\tag{2}
$$

실제로 $\Gamma(2^{1400},18000)<0.01$이다. $e^{-2B}=b/e$이고 식 (2)가 거짓이면 (1)에서 $a=s/2$, $t=s$, $H=B$를 택해 $z(r)\le e^{0.01}/1024<1/512$를 얻는다. 따라서 $\Lambda_s\ge\int_{s/2}^s r/24\,dr=s^2/64>18000$이어서 모순이다. 특히 $(1+s F_s)/L<b/(2048e)$이면 $z(s/2)>b/(2048e)$이 필요하다.

이 마지막 결과는 후기 변형률을 작게 만들려면 관측 시작 시각에 이미 전단 비교장과의 차이가 어느 정도 커야 한다는 필요조건이다. 실제 차이의 크기나 $\Lambda_s$의 상계를 주지 않는다. 전단에서 벗어나는 것 자체도 특이점의 증거가 아니다.

## 8. 수송장 변경과 집중 시험으로 초기 하한 강화

### 8.1. 비교장의 고윳값으로 국소 오차 증폭 제어

일단 $S_*>106$, $A(0,106)\le2800$이라 가정한다. 같은 차 방정식에서 비선형항의 전개 순서를 바꾼다.

$$
\partial_r w+(U\cdot\nabla)w+(w\cdot\nabla)C+\nabla p
=\mu\Delta w+\mu\Delta C .
$$

$S_C$의 대각항은 0이다. 첫째 행의 나머지 두 성분으로 만든 벡터의 길이는 $1/\sqrt2$ 이하이고 아래 $2\times2$ 주대각 블록의 연산자 노름은 $r/2$ 이하이다. 따라서 $|v^\top S_C v|$는 $(|v_1|,|(v_2,v_3)|)$에 행렬 $\left(\begin{smallmatrix}0&1/\sqrt2\\1/\sqrt2&r/2\end{smallmatrix}\right)$을 적용한 이차형식 이하이다. 이 행렬의 최대 고윳값에서

$$
\|S_C\|_{\rm op,\infty}\le\frac{r+\sqrt{r^2+8}}4
\le g(r)=\begin{cases}
 r/2+1 & 0\le r\le1,\\
 r/2+1/r & r>1
\end{cases}
$$

을 얻는다. 가중 에너지에서 수송 유출항은 $10M zD/L$ 이하로 바뀐다. 3절 압력 평가와 합하면 $D$가 곱해진 계수는 여전히 $20\cdot513(M+2)/L$ 이하이다. 4절과 같은 정규화 후

$$
Z'\le (g+\gamma)Z+10^5/L,\qquad
\gamma=42000 L^{-4/5}(M+2),\qquad
\int_0^{106}\gamma\le\Gamma(106,2800)<0.01 .
$$

$G(r)=\int_0^r g$라 하자. $G(r)\ge r^2/4$, $G(r)\le r^2/4+1+\ln106$이고 $\int_0^{106}e^{-G(r)}dr\le\sqrt\pi<2$이다. $Z(0)=1/L$이므로 적분인자를 쓰면

$$
z(r)\le c_0 e^{(r^2-106^2)/4},\qquad
c_0=\frac{(1+2\cdot10^5)\,106\,e^{2810.01}}{L}<10^{-6}.
\tag{3}
$$

이 오차식은 앞의 반증 가정 아래에서만 쓴다.

### 8.2. 두 위상에 집중한 레일리 몫

원 위의 정규화 평균을 $\langle\cdot\rangle$라 쓰고 $N=2048$로 둔다.

$$
m_j=\langle(1+\cos u)^j\rangle=2^{-j}\binom{2j}{j},\qquad
f(u)=(1+\cos u)^N/m_N .
$$

이 비음수 삼각다항식은 $\langle f\rangle=1$이고 $\langle f\cos u\rangle=m_{N+1}/m_N-1=N/(N+1)$이다. 이항계수의 유리수 비교와 $\sin^2 u=2(1+\cos u)-(1+\cos u)^2$로

$$
D_0=\langle f^2\rangle=m_{2N}/m_N^2<2\sqrt N,\qquad
D_1=\langle (f')^2\rangle=\frac{N^2}{4N-1}D_0,\qquad
\sqrt{D_0D_1}<2N
$$

을 얻는다. $Q'$에서 $\rho=\alpha(X)\alpha(Y)\alpha(Z)$, $\Phi=\rho f(Y) f(\psi)$, $v=(0,1,-1)/\sqrt2$로 둔다. $X$를 먼저 적분하면 위상 이동 $-r\sin Y$와 무관하게 각 평균이 정확히 분리된다. 실제로 길이 $L$의 구간에서 $\alpha$를 곱한 정수 주파수 삼각다항식의 평균은 그 상수항의 절반이다. 따라서

$$
\frac{1}{\mathcal V'}\int_{Q'}\Phi=\frac18,\qquad
v^\top S_C v=\frac r2\cos Y\cos\psi,\qquad
\frac{1}{\mathcal V'}\int_{Q'}\Phi v^\top S_C v
=\frac r{16}\left(\frac N{N+1}\right)^2.
$$

곱의 미분에서 $\partial_Y f(\psi)=-r\cos Y f'(\psi)$를 쓴다. $\rho$에 미분이 떨어진 항은 $2\pi D_0/L$ 이하이고 두 위상에 미분이 떨어진 항의 합은 $(1+r)\sqrt{D_0D_1}$ 이하이다. 두 수치는 모두 $L^2$ 노름을 $\sqrt{\mathcal V'}$로 나눈 값의 상계이다. 가중치를 버린 두 변수의 제곱평균도 $X$를 먼저 적분하여 분리한다. 이로써

$$
\|(v\cdot\nabla)\Phi\|_2/\sqrt{\mathcal V'}\le 2N(r+2).
$$

$\Phi\ge0$이고 $v^\top S_w v=(v\cdot\nabla)(w\cdot v)$이다. 부분적분과 $\|w\|_{L^2(Q')}/\sqrt{\mathcal V'}\le\sqrt8\,z$를 적용하면

$$
\lambda(r)\ge\frac r2\left(\frac N{N+1}\right)^2
-16\sqrt8\,N(r+2)z(r).
$$

$1\le r\le106$에서 $r+2\le3r$이므로 (3)으로부터 $\int_1^{106}(r+2)z(r)dr\le6c_0$이다. 따라서

$$
A(0,106)\ge \left(\frac N{N+1}\right)^2\frac{106^2-1}4
-16\sqrt8\,N\cdot6c_0>2800
$$

이므로 최초 가정에 모순이다. 오차를 최종 시각의 최댓값으로 전 구간에 일괄 대입하지 않고 시간에 따라 적분한 점이 중요하다.

### 8.3. 최대 정칙시간의 두 경우

$S_*>106$이면 방금 얻은 부등식과 연속성으로 $r<106$을 택할 수 있다. $S_*\le106$이면 모든 $r<S_*$에서 $A(0,r)\le2800$이라 가정하자. 소용돌이 에너지로 $\|\nabla U(r)\|_2^2\le\|\nabla W\|_2^2 e^{5600}$이다. 에너지도 유계여서 $H^1$ 국소 강해의 재시작 시간에 양의 공통 하한이 생긴다. 예를 들어 [Miller의 명제 2.9](https://arxiv.org/pdf/1909.09125)에 이 상계를 적용한다. $S_*$보다 조금 앞서 시작하면 $S_*$를 지나 연장되므로 최대성에 모순이다. 두 경우 모두 $A(0,r)>2800$인 정칙 시각이 존재하며 연속성으로 그보다 이른 시각에 1408도 지난다.

이에 따라 후기까지 도달하는 경우 $A(0,s)<B_{\rm prefix}$라는 [특정 충분조건](strain.md)을 적용할 수 없는 표본이 기존 하한 1408에서 573개, 강화 하한 2800에서 **1,099개**이다. 이 두 집합은 포함관계에 있다. 이는 실제 정칙 여부를 가르지 않는다.

## 9. 후기 재시작으로 얻는 공간 변화의 필요조건

이 절에서는 $a=s/2$, $J=B_+=(1-\ln b)/2$, $0<b<1$, $2^{98}<s$, $J\le18000$이다. **$s<S_*$이고 $\Lambda_s<J$일 때** 어떤 공간 변화가 필요한지 묻는다. 7절의 $B$는 이 절의 $J$이다.

### 9.1. 짧은 구간

$\delta=64J/s<1$이면 $a+\delta<s$이고 $\Gamma(\delta,J)<0.01$이다. 4절 식 (1)을 $[a,a+\delta]$에 적용하되 잔차의 절대시각은 $s$로 상계한다. 만일 $z(a)+(1+\delta F_s)/L\le b/(1024e)$라면 이 구간에서 $z<1/512$이다. 5절에 의해

$$
\Lambda_s\ge\int_a^{a+\delta}\frac{r}{24}dr\ge \frac{s\delta}{48}>J
$$

가 되어 모순이다. 따라서

$$
D_{\rm short}=\frac{1+\delta F_s}{L}<\frac{b}{2048e}
\quad\Longrightarrow\quad z(a)>\frac{b}{2048e}.
$$

이 부등식의 왼쪽을 확인한 표본은 **57개**이며 7절의 24개를 포함한다.

### 9.2. 점성 전단을 다시 시작하여 수평 성분 검출

$\tau=r-a$로 두고 다음 주기 비교장을 정의한다.

$$
V(\tau)=(e^{-\mu\tau}\sin Y,0,v(\tau,X,Y)),\qquad
\partial_\tau v+e^{-\mu\tau}\sin Y\,\partial_X v
=\mu(\partial_X^2+\partial_Y^2)v,\qquad
v(0)=\sin(X-a\sin Y).
$$

매끄러운 주기 계수의 선형 포물형 문제이므로 매끄러운 전역 주기해가 있고 최대원리로 $|v|\le1$이다. 직접 대입하면 $V$는 압력 0인 점성 방정식을 만족하고 $V(0)=C(a)$이다. $V$의 전 공간 에너지를 쓰지 않는다. $|V|\le\sqrt2$이고 $\partial_i\partial_j(V_iV_j)=0$이므로 3절 압력 분해의 모든 상수가 유지된다.

$\widetilde z(r)=\|\eta^5(U(r)-V(r-a))\|_{L^2(Q)}/\sqrt{\mathcal V}$로 둔다. 4절에서 비교장의 수송항과 $\nabla U$가 들어간 차 방정식을 사용하면 점성 잔차가 소거된다. $d=64J<s/2$에서 $\Gamma(d,J)<0.01$이므로 $a\le r\le a+d$에서

$$
\widetilde z(r)\le e^{2J+0.01}\big(z(a)+D_{\rm visc}\big),\qquad
D_{\rm visc}=\frac{1+64J(70000+1600\mu)}{L}.
$$

$\Psi_1=\rho\cos Y$를 $\partial_Y V_1+\partial_X V_2$에 곱해 $Q'$에서 적분하고 $\mathcal V'$로 나누면 $e^{-\mu\tau}/16$이다. $\int|\Psi_1|\le\mathcal V'/8$이고 $|(\partial_Y,\partial_X)\Psi_1|\le2$이다. $\mu d<1/2$이므로 5절과 같은 부분적분으로

$$
\frac1{32}\le\frac{e^{-\mu\tau}}{16}
\le\frac{3\lambda(r)}8+2\sqrt8\,\widetilde z(r).
$$

만일 $z(a)+D_{\rm visc}\le b/(1024e)$이면 $\widetilde z<1/512$이고 $\lambda(r)\ge1/32$이다. 그러면 $\Lambda_s\ge d/32=2J$여서 모순이다. 결론은

$$
D_{\rm visc}<\frac{b}{2048e}\quad\Longrightarrow\quad z(a)>\frac{b}{2048e}.
$$

해당 표본이 **599개**이고 57개를 모두 포함한다. 이 재시작의 목적은 비교장과의 거리 하한을 구하는 것이다. $v$의 고주파까지 실제 $U$가 추적한다는 가정은 없다.

### 9.3. 후기의 시간 길이

고정 비교장 $C(r)$의 첫째 성분에는 위 감쇠 인자가 없다. 같은 시험을 직접 적용하면 $z(r)\le1/512$일 때 $\lambda(r)\ge1/32$이다. 더욱이 5절의 세 번째 성분으로 $\lambda(r)\ge r/24$이다. 이로써 모든 3,622개 표본에서

$$
\big|\{r\in[s/2,s]:z(r)\le 1/512\}\big|
\le\frac{48\Lambda_s}{s}<\frac{48J}{s}.
$$

여기서 $|\cdot|$는 시간 길이이다. $\Lambda_s<J$가 성립하려면 후기 구간의 길이 중 $96J/s^2$ 미만에서만 이러한 근접이 가능하다. 길이 추정만으로 특정 시각의 거리를 알 수는 없다.

## 10. 후기 변형률 가정이 필요 없는 열방정식 시험

이번에는 $a=s/2\ge2^{4129}$이고 **$a<S_*$만** 가정한다. 다음은 $s$까지의 연장 및 $\Lambda_s$와 독립적이다.

$$
\boxed{z(a)>1/512.}
$$

$\rho$를 $Q'$ 밖에서 0으로 연장하고 $\psi=X-a\sin Y$로 둔다. 다음 시험함수는 분포 의미의 무발산 벡터장이다.

$$
g=\operatorname{curl}(0,-\rho\cos^2Y\cos\psi,0)
=(\rho_Z\cos^2Y\cos\psi,0,\rho\cos^2Y\sin\psi-\rho_X\cos^2Y\cos\psi).
$$

$\|g\|_\infty\le 2$이고 $\langle C(a),g\rangle/\mathcal V'=1/32$이다. 첫째 성분은 $Z$ 적분에서 사라지고 셋째 성분 중 $\rho_X$ 항은 $X$의 주파수 직교성으로 없어진다. 남은 $\rho\cos^2Y\sin^2\psi$의 정규화 적분은 $1/4\cdot1/4\cdot1/2$이다. 또한 $\partial_Y\cos\psi=a\cos Y\sin\psi$에서

$$
g=a^{-1}\partial_Y G+a^{-1}H+R_g,\qquad
G=e_3\rho\cos Y\cos\psi,\qquad
H=-e_3\,\partial_Y(\rho\cos Y)\cos\psi
$$

를 얻는다. $R_g$에는 $\rho_Z$와 $\rho_X$가 들어간 두 항만 남는다. $G,H,R_g$의 $L^2$ 노름을 $\sqrt{\mathcal V'}$로 나눈 값은 각각 $1,2,2\pi/L$ 이하이다.

$P_\sigma=e^{\mu\sigma\Delta}$를 전 공간 열반군으로 두고 $\ell=2^{20}/(\mu a^2)<a$로 잡는다. 정칙구간 $[a-\ell,a]$에서 역방향으로 놓은 시험함수 $P_{a-r}g$를 쓰면

$$
\langle U(a),g\rangle=\langle U(a-\ell),P_\ell g\rangle+
\int_0^\ell\!\langle U(a-\sigma)\otimes U(a-\sigma),\nabla P_\sigma g\rangle\,d\sigma.
$$

이는 강해의 뒤아멜(Duhamel) 공식과 같은 등식이다. 열반군이 무발산을 보존하므로 압력항은 정확히 사라진다. 끝점은 $L^2$ 연속성과 아래의 적분 가능한 지배함수로 정당화된다. $\|U\|_2/\sqrt{\mathcal V'}\le4$이다. 푸리에 승수에서 $\|\partial_Y P_\ell\|_{2\to2}\le(\mu\ell)^{-1/2}$이므로 첫 항의 절댓값을 $\mathcal V'$로 나누면

$$
4\left(\frac{1}{a\sqrt{\mu\ell}}+\frac2a+\frac{2\pi}{L}\right)
=4\left(2^{-10}+\frac2a+\frac{2\pi}{L}\right)<\frac1{128}
$$

이하이다. 열핵의 각 좌표 편미분의 $L^1$ 노름은 $(\pi\mu\sigma)^{-1/2}$이다. 따라서 행렬의 프로베니우스 노름으로
$\|\nabla P_\sigma g\|_\infty\le 2\sqrt{3/\pi}/\sqrt{\mu\sigma}\le 2/\sqrt{\mu\sigma}$이다. 비선형항의 정규화된 절댓값도 에너지로부터

$$
16\int_0^\ell\frac2{\sqrt{\mu\sigma}}d\sigma
=64\sqrt{\ell/\mu}=\frac{2^{16}}{\mu a}\le2^{-8}<\frac1{128}
$$

이하이다. 이로써

$$
\frac1{64}<\frac{|\langle U(a)-C(a),g\rangle|}{\mathcal V'}
\le 2\sqrt8\,z(a)
$$

가 되어 주장한 하한이 따른다. 시간 조건 $s\ge2^{4130}$을 만족하는 표본은 **3,406개, 363개 관측 시각**이다. 9.2절의 599개와 겹치는 표본은 499개이다. 여기서 입증한 것은 해당 중간 시각에 도달할 경우 중심 전단의 빠른 진동을 그대로 유지할 수 없다는 사실이다. $a$까지의 도달, 정칙성 연장, 전 공간 변형률 상계는 별도 문제로 남는다.

## 재현

같은 디렉터리에서 `python obstruction_check.py`를 실행하면 8절의 이항계수 항등식은 유리수로, 지수·원주율을 포함한 상수는 Arb 300·600·1200비트로 확인한다. 표본별 조건의 참과 거짓은 [전체 검산](strain_check.py)에서 원식 시각과 출력 시각별로 재계산한다. 계산이 담당하는 부분은 상수와 격자 조건이다. 국소 압력 분해와 실제 해에 관한 논리는 위의 서면 증명으로 검토해야 한다.
