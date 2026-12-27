# 중간 고윳값으로 본 실제 전 공간 해

이 글의 $U$는 $W=\operatorname{curl}(0,-\chi\cos X,-\chi\cos Y)$에서 출발한 최대 강해이다. $S_*$ 이전의 닫힌 구간에서만 미분과 부분적분을 사용한다. $T_u=2^{44981.7}$, $T_\circ=\min(S_*,T_u)$로 두고 열린 끝점까지의 비음수 적분은 그 이전의 적분들의 상한으로 읽는다.

**실제 해에 대해 얻은 결과**는 초기 $1/29$까지의 중간대역 초과적분 $<2^{-3700}$, $1/20$까지의 중간대역 초과적분 $<0.099$, $1/20$까지 아래 가중량의 초과적분 $0$, 정칙구간에서 멈춘 저주파 기여 $<2^{-32}$이다. **남은 조건**은 후기의 중간 고윳값 제어이다. 이 조건에서 따라오는 정칙성이나 $R$의 상계를 실제 해의 인증값으로 기록하지 않는다.

## 1. 주파수와 생산항의 정규화

$$
\mu=2^{-4105},\quad L=2^{4097}\pi,\quad \mathcal V=(2L)^3,\quad
E_+=(1+124/L)\mathcal V,\quad
k=2^{-20480},\ K=2^{24000},\ H=2^{15600}.
$$

$E=\|U\|_2^2$, $y=\|\nabla U\|_2^2$, $Z=\|\Delta U\|_2^2$, $D_3=\|\nabla\Delta U\|_2^2$이다. $S=(\nabla U+\nabla U^\top)/2$이고 $|S|$는 프로베니우스 노름이다. $\lambda_1\le\lambda_2\le\lambda_3$ 순으로 쓴다. 무발산성과 플랑슈렐 등식으로

$$
\|S\|_2^2=y/2,\qquad \|\nabla S\|_2^2=Z/2,\qquad
E'=-2\mu y.
$$

$Q=[-L,L]^3$ 안에서 $E(0)$와 $y(0)$의 기여는 각각 $\mathcal V$이다. 바깥 전이층의 부피는 $31\mathcal V/L$ 이하이고 [초기 미분 상계](seed_pressure.md)로 $|W|,|\nabla W|\le13/8$이다. 따라서 $E(0),y(0)\le E_+$. [초기 자료의 라플라시안 추정](local.md)으로 $Z(0)\le4\mathcal V$도 성립한다.

푸리에 변환은 $(2\pi)^{-3/2}$ 정규화를 쓴다. $S_\ell,S_m,S_h$는 각각 $|\xi|\le k$, $k<|\xi|\le K$, $K<|\xi|$의 지시함수로 자른 장이다. $\ell(t)=\|S_\ell(t)\|_{\mathrm{op},\infty}$, $\alpha(t)=\|[\lambda_2(S_m(t))]_+\|_\infty$로 둔다. 단위벡터 $e$에 대해 $e^\top\widehat S e=i(e\cdot\xi)(e\cdot\widehat U)$이고 $n=\xi/|\xi|$이면

$$
|e\cdot\widehat U|\le\sqrt{1-(e\cdot n)^2}\,|\widehat U|,\qquad
\frac1{4\pi}\int_{\mathbb S^2}(e\cdot n)^2(1-(e\cdot n)^2)\,dn=1/3-1/5=2/15.
$$

역변환에 코시–슈바르츠를 쓰고 모든 $e$에 대해 상한을 취한다. $|\xi|\le k$의 반지름 적분은 $\int_0^k r^2dr=k^3/3$이다. 길이 $d$인 정칙구간 $I$에서

$$
\ell\le\sqrt{k^3y/(45\pi^2)},\qquad
\int_I\ell\le\sqrt{\frac{k^3d E_+}{90\pi^2\mu}}.
\tag{1}
$$

따라서 $d\le T_u$이면 이 적분은 $2^{-32}$ 미만이다. 같은 증명으로 $\int_0^{T_\circ}\alpha\le\sqrt{K^3 T_u E_+/(90\pi^2\mu)}<2^{66688}$도 성립한다. 고정된 유한 대역의 적분이 유한하다는 사실만으로는 장벽 $H$ 아래에 머물 수 없다.

고주파 항에는 공간 횔더 부등식, 보간과 $\|F\|_6\le\|\nabla F\|_2$를 쓴다. 마지막 부등식은 [소볼레프 상수의 확인](h1.md)과 $|\nabla |F||\le |\nabla F|$에서 따른다. $\|S_h\|_2\le K^{-1}\sqrt{Z/2}$이므로

$$
\begin{aligned}
2\int |S_h||S|^2
&\le 2\|S_h\|_3\|S\|_2\|S\|_6\\
&\le 2(\|S_h\|_2\|S_h\|_6)^{1/2}\sqrt{y/2}\sqrt{Z/2}
\le \sqrt{y/(2K)}\,Z .
\end{aligned}
\tag{2}
$$

$y\le H$인 동안 계수는 $2^{-95.5}\mu<\mu/100$으로 상계된다. (2)는 생산항에 대한 부등식이다. 이 식으로 고주파의 공간 최댓값을 상계할 수는 없다.

## 2. Betchov 항등식과 중간 고윳값

$A=\nabla U=S+\Omega$, $\omega=\nabla\times U$라 쓰면 $\Omega^2=(\omega\omega^\top-|\omega|^2I)/4$이다. 야코비안의 행렬식은 여인수 행렬의 행별 발산이 0이라는 항등식으로 발산형이 되므로 $\int\det A=0$이다. 실제로 $3\det A=\sum_{ij}\partial_j(U_i\operatorname{cof}(A)_{ij})$이다. 경계항은 공간 절단 뒤 $U\in L^2$, $A\in L^4$로 보낸다. 대각합이 0인 $3\times3$ 행렬에서는 $\operatorname{tr}A^3=3\det A$이므로

$$
0=\int\operatorname{tr}(S+\Omega)^3
=3\int\det S+\tfrac34\int\omega^\top S\omega,
\qquad \tfrac12 y'=-\mu Z-4\int\det S.
\tag{3}
$$

$\lambda_2=m$, $\lambda_3=c$, $\lambda_1=-m-c$이면 $-4\det S=2m|S|^2-4m^3$. $m\le0$일 때 $\det S\ge0$이고, $m>0$일 때 마지막 항은 음수이다. 따라서 $-4\det S\le2[m]_+|S|^2$이다.

다음 가중평균은 $y=0$이면 0으로 정한다.

$$
\beta(t)=\frac{2}{y(t)}\int_{\mathbb R^3}[\lambda_2(S_m)]_+ |S|^2\,dx,
\qquad 0\le \beta\le\alpha.
$$

고윳값 섭동 부등식으로 $[\lambda_2(S)]_+\le[\lambda_2(S_m)]_++\ell+|S_h|$이다. (2)와 (3)으로 $\rho=99/100$, $g=\beta+\ell$에 대해

$$
\tfrac12 y'\le g y-\rho\mu Z\qquad (y\le H).
\tag{4}
$$

공간의 작은 부분에서 큰 고윳값이 발생해도 그곳에 $|S|^2$ 질량이 적다면 $\beta$에 미치는 영향은 작다. $\beta$는 실제 전 공간의 $S$와 그 중간대역을 모두 요구한다.

## 3. 전단의 정확한 중간 고윳값

$C=(\sin Y,0,\sin(X-t\sin Y))$, $a=\cos Y/2$, $d=\cos(X-t\sin Y)/2$라 하자. 여기서 $a,d$는 각각 코사인 값의 절반이다.

$$
S_C=\begin{pmatrix}0&a&d\\ a&0&-2tad\\ d&-2tad&0\end{pmatrix}
=B S_0 B,\qquad
B=\operatorname{diag}(1,2a,2d),\quad S_0=S_C\big|_{a=d=1/2}.
$$

$B$는 수축행렬이다. $B S_0 B$의 중간 고윳값이 양수이면 상위 두 고유공간이 이루는 평면에서 $B$는 단사이다. 그 평면의 상에서 $S_0$의 레일리 몫은 원래의 중간 고윳값 이상이다. 최소·최대 원리에 의해 양의 중간 고윳값의 최댓값은 $a=d=1/2$에서 얻는다. 그 값은 $X=Y=0$에서 실제로 실현된다. $S_0$의 특성다항식은 $(x-t/2)(x^2+tx/2-1/2)$이므로

$$
\sup_x[\lambda_2(S_C)]_+
=f(t):=\min\{t/2,(\sqrt{t^2+8}-t)/4\}
\le \min\{1/2,1/t\}\le\frac{2}{1+t}.
\tag{5}
$$

$t=0$에서는 $f(0)=0$이다. 두 가지 식은 $t=1$에서 교대하고 두 번째 식은 $2/(\sqrt{t^2+8}+t)$이다. $C$의 무한한 전 공간 에너지를 실제 해의 에너지로 사용하지 않는다.

## 4. 실제 해의 초기 초과적분

$t_0=1/20$, $t_1=1/29$로 둔다. [초기 연장](strain_pressure.md)의 실제 해 상계에서 이 구간의 $D=\|\nabla U\|_\infty$에 대해 $D\le2353$, $I=\int_0^{t_0}D\le1/2$을 쓴다. $[0,t_1]$에서는 $D\le4.69$도 성립한다. $\Delta$를 방정식에 적용한 뒤 $\Delta U$와 내적하면 압력과 순수 수송항은 사라지고 $(\Delta U\cdot\nabla)U$와 $2\sum_j(\partial_j U\cdot\nabla)\partial_j U$가 남는다. $\|\nabla^2 U\|_2^2=Z$이므로

$$
\tfrac12 Z'+\mu D_3\le3DZ,\qquad
\sup_{[0,t_0]}Z\le4\mathcal V e^{6I},\qquad
\int_0^{t_0}D_3\le\frac{4\mathcal V e^{6I}}{2\mu}.
$$

마지막 부등식에는 적분인자 $e^{-6\int_0^t D}$를 썼다. 역변환에서 $|\xi|^{-2}$의 제곱적분 $4\pi/K$를 쓰면 $\|S_h\|_{\mathrm{op},\infty}\le\sqrt{D_3/(2\pi^2K)}$. 또한 대각합이 0인 대칭행렬의 양의 중간 고윳값은 $|S|/\sqrt6$ 이하이다. 양의 두 고윳값이 각각 $m$ 이상이면 남은 하나는 $-2m$ 이하이기 때문이다. [초기 연장](strain_pressure.md)의 시간 변환을 $t(z)$, 기울기 포락선을 $D_b(t)$로 쓰고 $t_a=t(0.09)$라 둔다. 그 글의 로그 포락선 미분이 $10.78$ 이상이므로

$$
1/29<t_a\le\frac{1-e^{-10.78\cdot0.09}}{(13/8)\cdot10.78}<0.03545<1/25.
$$

$t\le t_a$이면 $D/\sqrt6\le4.69/\sqrt6<25/13\le2/(1+t)$이다. 따라서 섭동 부등식과 (1)에 의해

$$
\int_0^{t_1}\left[\alpha(t)-\frac2{1+t}\right]_+dt\le \int_0^{t_a}\left[\alpha(t)-\frac2{1+t}\right]_+dt
\le\sqrt{\frac{k^3 t_0 E_+}{90\pi^2\mu}}
+\sqrt{\frac{t_0\,4\mathcal V e^{6I}}{4\pi^2\mu K}}
<2^{-3700}.
\tag{6}
$$

$t(0.4)>t_0$이므로 $\int_{t_a}^{t_0} D_b\,dt<0.4-0.09=0.31$이다. (6)의 저주파와 고주파 오차는 이미 $[0,t_0]$ 전체를 포함한다. 따라서 $[0,t_0]$의 초과적분의 상계는 $0.31/\sqrt6+2^{-3700}<0.127$이다. 여기에 기준함수와 포락선의 공통 하한을 쓰면 더 줄일 수 있다. $D_b$는 증가하고 $D_b(t_a)/\sqrt6>1.9$이다. $2/(1+t_0)>1.9$이므로 $t_a\le t\le t_0$에서 $[D_b/\sqrt6-2/(1+t)]_+\le D_b/\sqrt6-1.9$이다. 결국

$$
\int_0^{t_0}[\alpha(t)-2/(1+t)]_+dt
\le \frac{0.31}{\sqrt6}-1.9(0.05-0.03545)+2^{-3700}<0.099.
$$

이 추정은 날카로운 구형 푸리에 절단이 $L^\infty$ 노름을 보존한다고 가정하지 않는다.

### 절단 경계와 압력 헤시안의 영향

초기 구간 $[0,t_0]$에서 $V=\operatorname{curl}(0,-\chi\cos(X-t\sin Y),-\chi\cos Y)$, $w=U-V$, $N=\sqrt{\mathcal V}$라 둔다. $Q$에서는 $V=C$이다. 그 안의 잔차는 $-\mu\Delta C$이며 크기는 $4\mu(1+t)^2$ 이하이다. 전이층에서는 위상의 1~3계 공간 미분이 모두 1 이하이다. 코사인에 합성한 뒤 그 도함수는 차례로 $1,2,5$ 이하이고 $\chi$의 3계까지의 각 미분은 1 이하이다. 곱의 미분으로 $|V|\le32$, $|\nabla V|\le128$, $|\Delta V|\le2048$, $|\partial_t V|\le12$를 얻는다. 따라서 전이층 잔차는 $4200$ 이하이며

$$
\|\partial_t V+(V\cdot\nabla)V-\mu\Delta V\|_2/N
\le 4\mu(1+t_0)^2+4200\sqrt{31/L}<24000/\sqrt L.
$$

비선형 차를 $(V\cdot\nabla)w+(w\cdot\nabla)U$로 분리한다. 첫 수송항과 압력은 전 공간 에너지 적분에서 0이고 두 번째 항의 기여는 $D\|w\|_2^2$ 이하이다. $\|\Delta V\|_2/N\le3000$과 부분적분을 이용하면

$$
\frac{\|w\|_2}{N}\le \frac{24000 t_0 e^I}{\sqrt L},\quad
\frac{\|\nabla w\|_2}{N}
\le G:=\sqrt{(3000+2e^{3I})\frac{24000 t_0 e^I}{\sqrt L}}<2^{-1013}.
$$

$-\Delta p=\operatorname{tr}((\nabla U)^2)$이고 $\operatorname{tr}((\nabla C)^2)=0$이다. 전 공간 압력 헤시안의 푸리에 승수는 우변 스칼라에 대해 프로베니우스 노름이 1이다. $D\le2353$을 대입하면

$$
\frac{\|\nabla^2 p\|_2}{N}
\le (2353+128)G+128^2\sqrt{31/L}<2^{-1000}.
$$

여기에는 전이층이 만드는 비국소 압력이 포함된다. $N$으로 정규화한 전 공간 $L^2$ 추정이므로 경계 근처 한 점에서의 압력 헤시안이 작다는 결론은 나오지 않는다. 고정된 국소 영역에서는 $U$의 에너지 유출도 있다. 예컨대 $0\le\eta\le1$인 매끄러운 콤팩트 지지 함수에 대해서는

$$
\tfrac12\frac d{dt}\int\eta |U|^2+\mu\int\eta|\nabla U|^2
=\int(\tfrac12|U|^2+p)U\cdot\nabla\eta+\tfrac\mu2\int |U|^2\Delta\eta.
$$

$\|p\|_2\le\|U\|_\infty\sqrt{E}$이므로 우변의 절댓값은 $E_+(3\|U\|_\infty\|\nabla\eta\|_\infty+\mu\|\Delta\eta\|_\infty)/2$ 이하이다. 이 구간에서는 $\|U\|_\infty\le(13/8)e^{4.58/2}<17$을 쓸 수 있다. 후기의 압력 분할과 중심 오차는 [국소 에너지 논증](strain_obstruction.md)을 참조한다.

끝으로 $\|\nabla V\|_{L^2(Q)}^2/\mathcal V=1+t^2/4$이므로 $y\ge(1-G)^2\mathcal V>\mathcal V/2$. 저주파의 $L^2$ 노름에는 $k\sqrt{E_+/2}$, 고주파에는 $\sqrt{Z/2}/K$를 쓴다. 이에 따라

$$
\|S_m-\mathbf1_Q S_C\|_2/N
\le G+128\sqrt{31/L}+k\sqrt{(1+124/L)/2}+2e^{3I}/K
<2^{-1013}.
$$

섭동 부등식과 $\|\,|S|^2\|_2\le D\sqrt{y/2}$를 함께 적용하면

$$
\beta\le f(t)+\sqrt{2/y}\,D\|S_m-\mathbf1_Q S_C\|_2
< f(t)+2^{-1000}<2/(1+t)\qquad(0\le t\le t_0).
\tag{7}
$$

따라서 실제 해에서 이 구간의 가중 초과적분은 정확히 0이다. 초기의 공간 절단 오차가 작더라도 $e^{\int D}$의 후기 증폭이나 재시작 때의 기울기 오차를 제어하지 못하면 (7)을 그대로 이어 붙일 수 없다.

## 5. 제시된 조건의 검증과 더 약한 충분조건

먼저 **미증명 전제**

$$
\int_0^{T_\circ}[\alpha(t)-2/(1+t)]_+\,dt<1/2
\tag{D}
$$

를 가정한다. $y\le H$인 구간에서 (4)를 적분하고 $1+2\cdot2^{-32}<1.02$를 쓰면

$$
y(t)\le e^{1.02}\left(\frac{1+t}{1+r}\right)^4y(r),\qquad 0\le r\le t.
$$

$r=0$을 넣거나, 반대로 $y(r)$의 하한을 $r$에 대해 적분해 $\int_0^t y\le E_+/(2\mu)$와 $\int_0^t ((1+r)/(1+t))^4dr\ge t/5$를 쓰면

$$
y(t)\le e^{1.02}E_+\min\{(1+t)^4,5/(2\mu t)\}.
\tag{8}
$$

$t\le 2^{821}$에서는 첫 항, 이후에는 둘째 항이 $H$ 미만의 상계를 준다. 따라서 연속인 $y$가 처음으로 $H$에 닿는 시각은 존재하지 않는다. $S_*\le T_u$라면 $E+y$의 균일 유계성과 $H^1$ 강해의 국소 재시작으로 $S_*$를 지나 연장되므로 모순이다. 이때 $S_*>T_u$이고, $s=T-h$, $c_\mu=\sqrt{6912\pi^4\mu^3}$, $b=E_+\sqrt h/(\mu c_\mu s)$를 쓰면 두 격자의 양의 문턱 표본 각각에서

$$
R=\sqrt h\,y(s)/c_\mu\le (5/2)e^{1.02}b<0.845.
$$

### 점성 소산을 남겨 두는 적분

(4)와 $EZ\ge y^2$로 $q_\rho=y/E^\rho$에 대해 $q_\rho'\le2gq_\rho$이다. 에너지가 0이 되면 이후 영해이므로 양의 에너지인 경우만 계산한다. $0\le a<t$에서
$J_{a,t}=\int_a^t\exp(-2\int_r^t g)dr$라 두자. $q_\rho(r)\ge q_\rho(t)\exp(-2\int_r^t g)$와 $(E^{1-\rho})'=-2\mu(1-\rho)q_\rho$로부터 $x=E(t)/E(a)$에 대해

$$
y(t)\le\frac{E(a)}{2\mu J_{a,t}}
\frac{x^\rho(1-x^{1-\rho})}{1-\rho}
\le\frac{E_+}{2\mu J_{a,t}}\rho^{99}.
\tag{9}
$$

마지막 함수의 최댓값은 $x^{1-\rho}=\rho$에서 얻는다. $\int_a^t[\beta-2/(1+r)]_+dr\le\delta$이면

$$
J_{a,t}\ge e^{-2\delta-2^{-31}}\int_a^t\left(\frac{1+r}{1+t}\right)^4dr
\ge e^{-2\delta-2^{-31}}\frac{t}{5}(1-(a/t)^5).
\tag{10}
$$

마지막 부등식은 $(1+r)/(1+t)\ge r/t$에서 나온다. (D)에서는 $a=0,\delta=1/2$를 써서 같은 표본에서 $R\le(5/2)b e^{1+2^{-31}}\rho^{99}<0.307$까지 얻는다.

### 시간 구간마다 적용하는 더 약한 충분조건

다음은 (D)가 함의하는 더 약한 **미증명 전제**이다.

$$
\forall\,0<t<T_\circ,\qquad
\int_{2^{-64}t}^{t}[\beta(r)-2/(1+r)]_+\,dr\le1.
\tag{W}
$$

$\tau=2^{810}$, $J_*=(5/2)e^{2+2^{-31}}\rho^{99}/(1-2^{-320})$로 둔다. $t\le\tau$이면 $2^{-64\cdot13}t<1/32$이다. (7)과 끝점을 차례로 $2^{-64}$배 한 최대 13개 구간에서 (W)를 더해 초기부터의 가중 초과적분을 13 이하로 얻는다. 첫 $H$ 도달 전까지 (4), (9), (10)에 의해

$$
\begin{aligned}
t\le\tau&:\quad y(t)\le E_+ e^{26+2^{-31}}(1+\tau)^4<H,\\
0<t<T_\circ&:\quad y(t)\le J_*E_+/(\mu t).
\end{aligned}
$$

둘째 줄에서 $a=2^{-64}t$, $\delta=1$을 썼다. $J_*E_+/(\mu\tau)<H$이므로 $t\ge\tau$에서도 장벽에 닿지 못한다. (8)과 같은 최초 도달 및 재시작 논증으로 $S_*>T_u$, $R\le J_*b<0.833$을 얻는다. $T\le T_u$이면 $y$의 유계성으로 $\lim_{h\downarrow0}\sqrt h\,y(T-h)=0$이다. (W)는 시간구간 전체를 다루는 가정이며 399개 시각의 점검만으로 확인할 수 없다.

## 6. 조건에서 따라오는 전체 변형률의 유한 상계

(2)와 구별되는 고주파 추정이 필요하다. (W) 아래에서는 $2^{-64\cdot704}T_u<1/32$이므로 (7)과 (W)에서

$$
\int_0^{T_u} g\le2\ln(1+T_u)+704+2^{-32}<2^{16}.
$$

앞 절의 결과로 $(t+\tau)y(t)\le2\tau H$이다. (4)에 $t+\tau$를 곱해 시간 적분하고 $c_0=(\tau+T_u)^{-2}$라 두면

$$
G_Z:=\int_0^{T_u}(t+\tau)(Z+c_0)dt
\le1+\frac{\tau E_+/2+E_+/(4\mu)+2\tau H\,2^{16}}{\rho\mu}<2^{20533}.
$$

4절의 라플라시안 에너지식에서 이번에는 $D$ 대신 공간 횔더를 쓴다. $\|F\|_4^2\le\|F\|_2^{1/2}\|F\|_6^{3/2}$를 $F=\Delta U,\nabla^2 U$에 각각 적용한다. 두 $L^2$ 노름은 모두 $\sqrt Z$이고 그 기울기의 $L^2$ 노름은 $\sqrt{D_3}$이다. 따라서

$$
\tfrac12 Z'+\mu D_3\le3\sqrt y\,Z^{1/4}D_3^{3/4}
\le\tfrac{3\mu}4 D_3+\frac{81}{4\mu^3}y^2 Z.
$$

$Z+c_0$로 나누어 적분한다. $\int y^2\le HE_+/(2\mu)$이므로

$$
A_3:=\int_0^{T_u}\frac{D_3}{Z+c_0}dt
\le\frac2\mu\ln(1+4\mathcal V/c_0)+\frac{81 HE_+}{2\mu^5}<2^{48430}.
$$

임의의 반지름 $N_0>0$에서 푸리에 공간을 나눈다. (1)과 같은 각도 평균을 쓰되 내부에서 $|\xi|^2|\widehat U|$, 외부에서 $|\xi|^3|\widehat U|$에 코시–슈바르츠를 쓴다. 남는 반지름 적분은 각각 $N_0,1/N_0$이므로

$$
\|S\|_{\mathrm{op},\infty}
\le\frac{\sqrt{N_0 Z}+\sqrt{D_3/N_0}}{\sqrt{15\pi^2}}
\quad\Longrightarrow\quad
\|S\|_{\mathrm{op},\infty}\le\frac{2(Z D_3)^{1/4}}{\sqrt{15\pi^2}}.
$$

최적화에 $N_0=\sqrt{D_3/Z}$를 썼고 영해는 별도로 처리한다. $Z\le Z+c_0$를 쓰고 시간 횔더 지수 $4,2,4$로 $[D_3/(Z+c_0)]^{1/4}$, $[(t+\tau)(Z+c_0)]^{1/2}$, $(t+\tau)^{-1/2}$을 적분하면

$$
\boxed{\Lambda_s\le\int_0^{T_u}\|S\|_{\mathrm{op},\infty}\,dt
\le\frac{2}{\sqrt{15\pi^2}}\left(\frac{A_3 G_Z^2}{\tau}\right)^{1/4}<2^{22170}.}
$$

이 상계는 (W)가 성립할 때에만 쓸 수 있으며 실제 표본의 개선 문턱보다 훨씬 크다. 이 경우에 $R<1$을 주는 근거는 (9)와 (10)이다. $s$에 도달했다는 사실이나 후기의 (W)를 독립적으로 입증하지 못했으므로 실제 표본의 $\Lambda_s$ 인증란은 비워 둔다.

## 7. 양의 부분을 취하지 않고 남기는 생산항

시간의 일부에서 압축 방향이 바뀌면 행렬식의 공간 적분이 상쇄될 수 있다. 이 상쇄를 버리지 않는 별도 환원을 준다. 이 절도 후기 전제의 증명은 아니다. 중간대역만 사용한 생산률과 앞서 정의한 가중평균의 작은 쪽을 취한다.

$$
P_m=-\frac4y\int\det S_m,\qquad p_m=\min\{P_m,\beta\}.
$$

여기서 $p_m$은 압력 기호와 별개이고 $y=0$이면 두 양을 0으로 정한다. $X=S$, $Y=S_m$일 때 대각합이 0이고 대각합의 순환성이 있으므로

$$
3(\det X-\det Y)=\operatorname{tr}\big((X-Y)(X^2+XY+Y^2)\big).
$$

$X-Y=S_\ell+S_h$이다. $B,C\in\{X,Y\}$일 때
$|\operatorname{tr}(S_\ell BC)|\le\ell |B||C|$이고 $\|B\|_2,\|C\|_2\le\sqrt{y/2}$. 고주파에는 (2)와 같이 $\|S_h\|_3\|B\|_2\|C\|_6$을 쓰며 $\|\nabla C\|_2\le\sqrt{Z/2}$이다. 세 곱을 합하면

$$
\left|-4\int\det S+4\int\det S_m\right|
\le2\ell y+2\sqrt{y/(2K)}\,Z.
$$

새 장벽 $H'=2^{15775}$ 아래에서는 $2\sqrt{H'/(2K)}=2^{-7}\mu<\mu/100$. 2절의 $\beta$ 추정에도 같은 장벽을 쓸 수 있다. 두 추정의 작은 쪽을 택하면

$$
\tfrac12 y'\le(p_m+2\ell)y-\rho\mu Z\qquad(y\le H').
$$

따라서 (9)는 $g=p_m+2\ell$에 대해서도 성립한다. 그 유도에 $g\ge0$은 필요 없다. 다음 부등식을 검토하자.

$$
\boxed{\quad \int_r^t \left(p_m(u)-\frac{2}{1+u}\right)du\le 1
\quad(0<t<T_\circ,\ t/4\le r\le t). \quad}
\tag{P}
$$

(W)는 (P)를 함의한다. (P)는 $r=t/4$ 하나만 검사하면 되는 조건이 아니다. (7) 때문에 $t\le1/20$에서는 좌변이 0 이하이다. 이어서 $t_c=2^{634}$까지는 $4^{-320}t_c<1/20$이므로 최대 320회 구간을 나누어 (P)를 더한다. 장벽 이전에

$$
y(t)\le E_+e^{640+4\cdot2^{-32}}(1+t_c)^4<H'\quad(t\le t_c).
$$

또한 모든 $t$에 대해 (9)의 $a=t/4$를 택한다. 각 $r\in[a,t]$에서 (P)와 (1)로 지수의 하한을 구해 (10)과 같이 적분하면

$$
y(t)\le J_P E_+/(\mu t),\qquad
J_P=\frac{5e^{2+4\cdot2^{-32}}\rho^{99}}{2(1-4^{-5})}.
$$

$J_P E_+/(\mu t_c)<H'$이므로 최초 도달 귀류법이 성립한다. 결과적으로 **(P)가 참이면** $S_*>T_u$이고 해당 3,622개 표본 모두에서 $R\le J_P b<0.834$이다. 역으로 하나라도 이 결론을 위반한다면 $1/20$ 이후에 끝나는 어떤 구간에서 (P)가 깨져야 한다. $T_u$ 전체까지 $\Lambda_s$에 대한 6절의 같은 상수를 주장하려면 그 절의 가정 (W)를 유지한다.

이 환원은 중간대역의 부호 있는 행렬식과 국소화된 시간 구간을 사용한다. 에너지 소산과 (1)만으로는 이 적분의 상계 1을 얻지 못했다. 특히 큰 크기의 양의 생산이 연속된 짧은 구간을 어떻게 배제할지가 남아 있다.
