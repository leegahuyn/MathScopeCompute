# 실제 해의 초기 정칙구간과 중간대역 초과적분의 연장

## 1. 결론과 범위

$\mu=2^{-4105}$, $L=2^{4097}\pi$, $\mathcal V=(2L)^3$이다. [기존 절단함수](seed_pressure.md)와 $W=\operatorname{curl}(0,-\chi\cos X,-\chi\cos Y)$를 그대로 둔다. $U$는 전 공간의 무외력 나비에–스토크스 방정식을 이 초기값에서 시작한 최대 강해이다. $A=\nabla U$의 대칭부를 $S$, 반대칭부를 $O$로 쓴다. $|\cdot|$는 프로베니우스 노름이다. $y=\|A\|_2^2$이다.

$k_0=2^{-20480}$, $K_0=2^{24000}$, $S_m=\mathbf1_{k_0<|\xi|\le K_0}(D_x)S$로 쓴다. $\alpha(t)=\|[\lambda_2(S_m)]_+\|_\infty$이고 $\lambda_2$는 세 고윳값 중 가운데 값이다. 다음 초과적분을 사용한다.

$$
\mathcal E(a,b)=\int_a^b[\alpha(t)-2/(1+t)]_+\,dt.
$$

**무조건부 결론.** $T_e=2933/20000=0.14665$로 놓으면

$$
\begin{gathered}
S_*>T_e,\qquad \sup_{0\le t\le T_e}\|A(t)\|_\infty<430,
\qquad \int_0^{T_e}\|A\|_\infty\,dt<1,\\
\left|y(t)/\mathcal V-(1+t^2/4)\right|<2^{-2020}
\qquad (0\le t\le T_e),\\
\mathcal E(0,1/10)<2^{-3700},\quad
\mathcal E(0,1/7)<0.100,\quad
\mathcal E(0,T_e)<0.229 .
\end{gathered}
$$

각 초과적분의 시작점을 $1/20$으로 바꿔도 같은 상계가 성립한다. [기존 초기 연장](strain_pressure.md)의 끝점을 넘어서는 데에는 압력 원천의 양·음 범위를 따로 잡고, 열핵을 각도별로 짝지어 소거하는 방법을 썼다. 아래에서 $[0,T_e]$ 이후의 초과적분을 제한하지 않는다. 특히 $\mathcal E(1/20,\min(S_*,T_u))\le0.401$의 증명은 남아 있다.

## 2. 고정 초기자료에서 시작하는 다섯 상계

$\gamma=2/3$으로 고정한다. 다음 다섯 수량을 순서대로 제어한다.

$$
\|U\|_\infty,\quad \|S\|_\infty,\quad \|O\|_\infty,\quad
[A]_\gamma=\sup_{x\ne y}\frac{|A(x)-A(y)|}{|x-y|^\gamma},\quad \|A\|_\infty .
$$

시각 0에서 이들 각각은 $13/8,1.28,1.28,2.56,1.61$보다 작다. 첫째와 마지막은 [초기자료 계산](seed_pressure.md)의 제곱 상계 $42/16$ 및 $662/256$에서 바로 얻는다. 나머지를 검증한다.

$a=\theta(X)$, $b=\theta(Y)$, $c=\theta(Z)$이고 $x=|a'|,y_0=|b'|,z=|c'|$로 둔다. 각 도함수의 상계는 1~3계 순서대로 $1/4,1/8,1/4$이다. $g_a=a\sin X-a'\cos X$라 하면 $a\le1-4x^2$, $|g_a|\le1$이고

$$
|g_a'|^2\le(9/8-4x^2)^2+4x^2\le(9/8-16x^2/9)^2,\qquad
|g_a''|\le\sqrt{(11/8)^2+1}<1.701.
$$

첫 부등식은 $1\ge\theta(X+8a')\ge a+4(a')^2$로부터 나온다. 마지막 두 식에는 $g_a'=(a-a'')\cos X+2a'\sin X$, $g_a''=(3a''-a)\sin X+(3a'-a''')\cos X$를 썼다. $b,c$에도 같은 상계를 적용한다.

$W=(acg_b+abc'\cos X,a'bc\cos Y,bcg_a)$를 미분한다. $v(x)=9/8-16x^2/9$라 두면 $S(0),O(0)$의 제곱 노름은 공통으로 다음 식 이하이다.

$$
\begin{aligned}
&(cx+bz)^2+(cx)^2+(bz)^2\\
&\quad+\tfrac12\big[(ac v(y_0)+ay_0z+bc/8)^2
 +(az+ab/8+bc v(x))^2+(xbz+y_0c)^2\big].
\end{aligned}
$$

대각 세 항은 $S$에만 필요하다. 비대각 세 쌍에는 두 성분 절댓값 합의 제곱의 절반을 썼다. 각 변수 $x,y_0,z$를 $[0,1/4]$에서 16등분한다. $a,b,c,v$의 상계에는 해당 상자의 왼쪽 끝을, 양수로 직접 나타나는 도함수 크기에는 오른쪽 끝을 대입한다. 4,096개 유리수 상계의 최댓값은 $230081657019705/140737488355328<1.28^2$이다.

$W$의 세 성분의 헤시안은 성분별 절댓값으로 각각 다음 행렬 이하이다.

$$
H_1=\frac1{32}\begin{pmatrix}13&11&6\\11&1+32\cdot1.701&10\\6&10&12\end{pmatrix},\quad
H_2=\frac1{32}\begin{pmatrix}8&4&1\\4&9&2\\1&2&1\end{pmatrix},\quad
H_3=\frac1{32}\begin{pmatrix}32\cdot1.701&9&9\\9&4&2\\9&2&4\end{pmatrix}.
$$

예를 들어 $|\partial_{XX}W_1|\le1/8+(1/4)(9/8)=13/32$, $|\partial_{YY}W_1|\le1.701+1/32$이다. 나머지도 위 식을 직접 두 번 미분해 얻는다. 단위벡터 $e$의 성분별 절댓값 벡터를 $u$라 하면 $|\partial_e\nabla W|^2\le u^\top(\sum H_j^2)u<2.27^2$이다. 마지막 단계는 $2.27^2 I-\sum H_j^2$의 세 선행 주행렬식이 모두 양수임을 유리수로 확인했다. 따라서 $[\nabla W]_{2/3}\le(2\cdot1.61)^{1/3}2.27^{2/3}<2.56$이다.

## 3. 압력 원천의 범위와 열핵 상수

정칙구간에서 2절의 다섯 양이 잠시 각각 $m,b,c,k,d$ 이하라고 하자. 이 절의 $k$는 횔더 반노름의 상계이다. $-\Delta p=F=\operatorname{tr}(A^2)=\partial_i\partial_j(U_i U_j)$에 대해

$$
-c^2\le |S|^2-|O|^2=F\le b^2,\quad f=(b^2+c^2)/2,
\qquad [F]_\gamma\le2dk .
$$

열핵의 미분은 평균이 0이어서 $F$에서 상수 $(b^2-c^2)/2$를 빼고 균일 상계 $f$를 쓸 수 있다. $G_v$는 공분산이 $2vI$인 가우스 열핵이다. [열핵 표현](seed_pressure.md)에 따라 압력의 미분은 해당 $G_v*F$의 미분을 $0<v<\infty$에서 적분한 것이다. $Q$를 대각합이 0인 대칭 단위 행렬, 즉 $Q=Q^\top$, $\operatorname{tr}Q=0$, $|Q|=1$이라 하자. $P_v=Q:\nabla^2 G_v$에 대해

$$
\|P_v*F\|_\infty\le
\min\{0.465 [F]_\gamma v^{-1+\gamma/2},\ 0.474 f/v,\ 1.19 m^2/v^2\}.
\tag{1}
$$

### 3.1. 작은 열 시간에서 좌표 교환

$Q$의 부호와 기저를 적절히 택해 고윳값을 $a,-p,-q$로 쓴다. $p,q\ge0$, $p+q=a\le\sqrt{2/3}$이다. 대각합이 0이므로 $P_v/G_v$는

$$
\frac{p(X_1^2-X_2^2)+q(X_1^2-X_3^2)}{4v^2}
$$

이다. 각 쌍에서 두 좌표의 부호를 보존하면서 **절댓값만 교환**하면 가우스 측도는 보존되고 제곱 차는 반전된다. 원래 합성곱과 교환한 합성곱을 평균하면 $F$의 두 값의 차를 쓸 수 있다. 이동 거리는 $\sqrt2\,||X_1|-|X_j||$이다. 두 좌표의 극좌표에서 반지름 $R$의 모멘트는 $(4v)^{1+\gamma/2}\Gamma(2+\gamma/2)$이고 각도 평균은

$$
\frac4\pi\int_0^{\pi/4}\cos(2u)(\cos u-\sin u)^\gamma du=\frac4{\pi(2+\gamma)}.
$$

따라서 $[F]_\gamma v^{-1+\gamma/2}$의 계수는 $\sqrt{2/3}\,2^{3\gamma/2}\Gamma(1+\gamma/2)/\pi<0.465$ 이하이다.

### 3.2. 중간 열 시간의 평균 절댓값

균일 구면 방향 $n$에 대해 $\|P_v\|_1=(3/(2v))\mathbb E|n^\top Q n|$이다. $z=|n_1|$은 $[0,1]$ 균일 분포이고 나머지 각도 $\phi$와 독립이다. $P=p\cos^2\phi+q\sin^2\phi$라 쓰면 이차형식은 $(a+P)z^2-P$이다. 평균이 0이므로 음의 부분을 $z$로 적분한 뒤 두 배 하여

$$
\mathbb E|n^\top Qn|=\tfrac43\mathbb E\frac{P^{3/2}}{\sqrt{P+a}}
\le\tfrac43\sqrt{\mathbb E P^2\cdot\mathbb E(P/(P+a))}.
$$

$u=a^2\in[1/2,2/3]$, $pq=u-1/2$를 쓰면 $\mathbb E P^2=(2-u)/8$, $\mathbb E(P/(P+a))=1-\sqrt{u/(3u-1/2)}$이다. 후자는 한 사분면에서 $\tan\phi$로 치환해 계산한다. 따라서 계수의 제곱은 $(2-u)(1-\sqrt{u/(3u-1/2)})/2$ 이하이다. 이 구간을 2,048등분해 감소하는 첫 인자에는 왼쪽 끝, 증가하는 둘째 인자에는 오른쪽 끝을 대입하면 모든 상계가 $0.474^2$보다 작다.

### 3.3. 큰 열 시간의 가우스 모멘트

미분 둘을 더 열핵에 옮겨 $U\otimes U$에 작용시킨다. $Z$를 표준 3차원 가우스 벡터, $r=|Z|$, $n=Z/r$라 하고 $e$를 단위벡터라 하자. $X=\sqrt{2v}Z$에서 열핵으로 나누고 $(2v)^{j/2}$를 곱한 $j$계 도함수는 부호를 제외하면 다음 두 행렬이다.

$$
\begin{aligned}
j=3\quad (\partial_e\nabla^2 G_v):\quad&
(e\cdot Z)(ZZ^\top-I)-eZ^\top-Ze^\top,\\
j=4\quad (\nabla^2 P_v):\quad&
(Z^\top QZ)(ZZ^\top-I)-2[(QZ)Z^\top+Z(QZ)^\top]+2Q.
\end{aligned}
$$

$\mathbb E_n(e\cdot n)^2=1/3$, $\mathbb E_n(n^\top Q n)^2=2/15$, $\mathbb E_n |Qn|^2=1/3$으로 제곱 노름의 구면 평균은 각각

$$
P_3(r)=(r^6-6r^4+15r^2)/3,\quad
P_4(r)=(2r^8-20r^6+86r^4-80r^2+60)/15 .
$$

예를 들어 두 번째 행렬을 $n$과 그 직교평면으로 나눴을 때 대각 첫 성분은 $(r^4-5r^2+2)n^\top Qn$, 평면으로 향하는 열은 $2(1-r^2)(I-nn^\top)Qn$이다. 나머지 블록은 $2Q_{\perp\perp}-r^2(n^\top Qn)I_2$이다.

반지름 측도 $d\nu=\sqrt{2/\pi}\,r^2e^{-r^2/2}dr$를 쓴다. $[0,12]$를 길이 $1/32$로 분할하고 꼬리 $[12,\infty)$도 하나의 구간으로 둔다. 각 구간 $J$에서 코시–슈바르츠를 적용해

$$
2^{-j/2}\sum_J\sqrt{\nu(J)\int_J P_j\,d\nu}
<\begin{cases}1.14&j=3,\\1.19&j=4.\end{cases}
$$

$L_i(x)=\int_0^x r^{2i}d\nu$는 $L_0=\operatorname{erf}(x/\sqrt2)-\sqrt{2/\pi}xe^{-x^2/2}$와 $L_i=(2i+1)L_{i-1}-\sqrt{2/\pi}x^{2i+1}e^{-x^2/2}$로 검산한다. 마지막 구간에는 $\int P_3 d\nu=20$, $\int P_4 d\nu=60$에서 유한 구간 기여를 뺀다. 이로써 (1)의 마지막 항이 증명된다.

압력 기울기에는 $\|\partial_e G_v\|_1=(\pi v)^{-1/2}$와 위 3계 상계를 쓴다. $f/\sqrt{\pi v}$와 $1.14m^2/v^{3/2}$가 같아지는 점에서 적분을 나누면

$$
\|\nabla p\|_\infty\le4\sqrt{1.14/\sqrt\pi}\,m\sqrt f<3.21m\sqrt f .
\tag{2}
$$

### 3.4. 압력 헤시안의 크기와 두 점 차이

$q_*=0.474f$, $v_1=(q_*/(0.93dk))^3$, $v_2=1.19m^2/q_*$로 둔다. 검산의 모든 단계에서 $v_1<v_2$이다. (1)을 이 두 점에서 나누어 적분하면

$$
|Q:\nabla^2 p|\le H:=q_*[4+\log(v_2/v_1)] .
\tag{3}
$$

두 점 거리 $r$에서 작은 열 시간의 차이는 $2P[F]_\gamma v^{-1+\gamma/2}$ 이하이고 $P=0.465$이다. 큰 열 시간에는 $G_{\sigma v}*P_{(1-\sigma)v}=P_v$를 이용해 첫 인자에 한 방향미분을 옮긴다. $\sigma=3/7$이면 차이는 $rT[F]_\gamma v^{-3/2+\gamma/2}$ 이하이며 $T=P/(\sqrt{\pi\sigma}(1-\sigma)^{1-\gamma/2})$이다. 두 상계가 만나는 $v=(rT/(2P))^2$에서 적분을 나눠

$$
[Q:\nabla^2 p]_\gamma
\le\frac{(4P)^{1-\gamma}(2T)^\gamma}{\gamma(1-\gamma)}[F]_\gamma
<6.15\,(2dk).
\tag{4}
$$

$Q$는 한 점 또는 두 점을 정한 뒤 선택할 수 있다. 따라서 대각합이 0인 대칭부와 내적할 때 (3), (4)의 상계에 성분 개수를 다시 곱할 필요가 없다.

## 4. 다섯 미분 부등식과 최초 접촉의 배제

$\mathcal L=\partial_t+U\cdot\nabla-\mu\Delta$라 하면

$$
\mathcal L A=-A^2-\nabla^2 p,\qquad
\mathcal L S=-S^2-O^2-\nabla^2 p,\qquad
\mathcal L\omega=S\omega,\quad \omega=\nabla\times U.
$$

$|O|=|\omega|/\sqrt2$, $\|S\|_{\rm op}\le\sqrt{2/3}|S|$이다. 대각합이 0인 대칭행렬 $V$ 및 반대칭행렬 $W'$에 대하여, $X^0=X-\operatorname{tr}(X)I/3$으로 쓸 때

$$
|(V^2)^0|=|V|^2/\sqrt6,\qquad
|((W')^2)^0|=|W'|^2/\sqrt6.
$$

각각 세 고윳값의 합이 0이라는 사실과 반대칭행렬의 표준형에서 확인된다. 특히 $|A:A^2|=|S:(S^2-O^2)|\le |S||A|^2/\sqrt6$이다.

두 점 차이에 대해 $J=A(x)-A(y)$, $\bar A=(A(x)+A(y))/2$로 쓰면

$$
J:(A(x)^2-A(y)^2)=\bar A:(JJ^\top+J^\top J).
$$

오른쪽 둘째 인자는 $2[(\operatorname{sym}J)^2-(\operatorname{skew}J)^2]$이므로 대각합 부분을 빼면 노름은 $\sqrt{2/3}|J|^2$ 이하이다. 차분비 $|J|/|x-y|^\gamma$의 수송에서는 분모 때문에 $\gamma\sqrt{2/3}b$ 이하의 증가율이 추가된다. 실제로 두 점의 속도 차를 잇는 선분의 단위방향에 사영하면 그 방향에서의 대칭 기울기만 남는다. [두 점 최대원리](seed_pressure.md)에서 쓰는 동시 평행이동 확산 $\mu\sum_i(\partial_{x_i}+\partial_{y_i})^2$은 분모를 변화시키지 않는다. 매끄럽고 감쇠하는 정칙구간에서 차분비는 대각선 및 무한대에서 0으로 간다.

따라서 다섯 노름이 $m,b,c,k,d$ 안에 있는 동안 처음 네 양의 우상미분은 (2)~(4)에 의해 순서대로

$$
R_M=3.21m\sqrt f,\quad R_B=0.409d^2+H,\quad
R_C=0.817bc,\quad R_K=(12.3d+1.37b)k
\tag{5}
$$

이하이다. $0.409>1/\sqrt6$, $0.817>\sqrt{2/3}$ 및 $1.37>(1+\gamma)\sqrt{2/3}$를 사용했다. 마지막 양 $D=\|A\|_\infty$에는 더 세밀한 식을 쓴다. $B_{\rm act}=\|S\|_\infty$라 하면

$$
\frac{d^+}{dt}D^2\le2 B_{\rm act}\bigl(d^2/\sqrt6+H\bigr)\le2 B_{\rm act}R_B .
\tag{6}
$$

이는 $A:\nabla^2p=S:\nabla^2p$라는 사실과 위의 $A:A^2$ 상계에서 직접 얻는다.

## 5. 시간 구간 전체를 검증하는 유한 계산

시작 상계를 $(M,B,C,K)=(13/8,1.28,1.28,2.56)$으로 두고 $\delta=1.61^2-1.28^2$로 고정한다. 매 단계의 시작 시각에 처음 네 노름은 이 상계 이하이고 $D^2\le B^2+\delta$라는 귀납 가정을 쓴다. 한 단계에서

$$
(m,b,c,k)=(1+16/16384)(M,B,C,K),\qquad d=\sqrt{b^2+\delta},\qquad
h=1/(16384d)
$$

로 정한다. 여기서 $h$는 이 절에서만 쓰는 비교 구간의 길이이다. 이 수들로 (3), (5)를 계산한다. [검산 코드](post20_early.py)는 각 단계에서

$$
(M,B,C,K)+h(R_M,R_B,R_C,R_K)<(m,b,c,k)
\tag{7}
$$

를 성분별로 확인한다. 시작 후 $0\le s\le h$에서 (5)의 적분으로 처음 네 양은 왼쪽 식의 $h$를 $s$로 바꾼 값 이하이다. 특히 $B_{\rm act}(s)\le B+sR_B$이다. 이를 (6)에 넣어 적분하면

$$
D^2(s)\le B^2+\delta+2\int_0^s(B+uR_B)R_B\,du=(B+sR_B)^2+\delta<d^2 .
$$

따라서 어느 하나가 확대 상계에 처음 도달할 수 없다. 이 구간에서 먼저 $S_*$에 도달한다면 $D$ 유계성과 $y'\le2Dy$, 에너지 감쇠로 $H^1$ 강해의 균일한 재시작 시간이 존재하므로 최대성에 모순이다. 끝점에서는 (7)의 왼쪽을 새 $(M,B,C,K)$로 사용한다. 이 절차는 각 구간에서 가능한 모든 실제 값을 지배한다. 미분방정식의 시점별 근삿값만을 사용하지 않는다.

시작 시각을 $t_{j-1}$, 끝을 $t_j$라 쓰고 각 단계의 $b$를 $b_j$라 하자. 다음 합은 실제 대칭 기울기의 양의 중간 고윳값에 대한 초과적분을 지배한다. 양의 중간 고윳값은 대각합이 0이므로 $|S|/\sqrt6$ 이하이다.

$$
P_n=\sum_{j=1}^n(t_j-t_{j-1})[b_j/\sqrt6-2/(1+t_j)]_+ .
$$

| 단계 | $t_n$ 하한 | $P_n$ 상계 | 해당 단계의 $d$ 상계 |
|---:|---:|---:|---:|
| 4,000 | 0.10210899 | 0 | 4.13 |
| 11,000 | 0.14367700 | 0.099671 | 44.99 |
| 16,384 | 0.14665130 | 0.228625 | 425.01 |

시간은 모두 엄격한 하한이다. 모든 단계에서 $d<430$이며 $hd=1/16384$이므로 전체 $\int D<1$이다. 양 끝점 합의 유한성이나 불일치만으로 실제 해의 폭발을 판정하지 않는다.

## 6. 실제 중간대역과 엔스트로피의 오차

저주파, 중간대역, 고주파의 구분은 [중간 고윳값의 계산](strain_middle.md)과 같다. $Z=\|\Delta U\|_2^2$, $D_3=\|\nabla\Delta U\|_2^2$로 쓰면 $Z'/2+\mu D_3\le3 D Z$이다. $Z(0)\le4\mathcal V$, $\int D<1$이므로 적분인자를 붙여 $\sup Z\le4\mathcal V e^6$, $\int D_3\le4\mathcal V e^6/(2\mu)$를 얻는다. $E_+=(1+124/L)\mathcal V$이고 $T'=0.147$은 검증 구간 길이를 위로 둥글린 상수이다. $T'$까지 정칙성을 사용하지 않는다.

각 단계 안에서 $\alpha$는 $b_j/\sqrt6$에 저주파와 고주파의 연산자 노름을 더한 값 이하이다. 푸리에 변환과 시간 코시–슈바르츠로 그 두 오차의 적분 합은

$$
\varepsilon\le\sqrt{\frac{T' k_0^3 E_+}{90\pi^2\mu}}
 +\sqrt{\frac{T'\,4\mathcal V e^6}{4\pi^2\mu K_0}}
 <2^{-3700}.
$$

첫 항은 무발산 방향 평균 $2/15$와 $\int y\le E_+/(2\mu)$에서 나온다. 둘째 항에는 $\int_{|\xi|>K_0}|\xi|^{-4}d\xi=4\pi/K_0$와 $D_3$의 적분 상계를 썼다. 양의 부분 함수가 1-립시츠이므로 $\mathcal E(0,t_n)\le P_n+\varepsilon$이다. 이로써 처음에 제시한 세 구간의 상계를 얻는다.

엔스트로피에는 [절단 전단과의 전 공간 비교](local.md)의 오차식을 적용한다. $V=\operatorname{curl}(0,-\chi\cos(X-t\sin Y),-\chi\cos Y)$를 쓰면 내부의 잔차는 점성항뿐이고 전이층의 잔차는 $4200$ 이하이다. $t<0.147<1$에서는 위상의 1~3계 공간 편미분이 여전히 1 이하이며 전이층 부피는 $31\mathcal V/L$ 이하이다. 따라서 잔차의 정규화한 $L^2$ 노름은 $24000/\sqrt L$ 이하이다. $\int D<1$로 실제 속도 오차를 $\|U-V\|_2/\sqrt{\mathcal V}\le24000T'e/\sqrt L$로 얻는다. 차 방정식의 전 공간 압력항은 무발산성으로 소거된다. $\|\Delta V\|_2/\sqrt{\mathcal V}<3000$과 $\sup Z$를 쓰고 부분적분하면

$$
\left|\frac y{\mathcal V}-1-\frac{t^2}{4}\right|
\le(3000+2e^3)\frac{24000T'e}{\sqrt L}+\frac{128^2\cdot31}{L}
<2^{-2020}.
$$

위 과정에는 공간 격자나 무한 공간의 수치 절단이 없다. 압력의 무한 꼬리는 3절에서 적분했고 시간 전진 오차는 5절의 구간별 미분 부등식에 포함된다. 유리수 검사는 2절에, Arb의 300·600·1200비트 구간 연산은 3~6절에 사용한다. 재현 명령은 `python post20_early.py`이다. 이 결과가 다루는 마지막 시각은 후기 첫 관측점보다 이르다.

## 7. 실제 중간대역 생산률의 양방향 오차

[재시작 논증](post20_restart.md)의 부호 있는 생산률을 직접 비교한다. $N=\sqrt{\mathcal V}$, $Q_L=[-L,L]^3$, $B=\mathbf1_{Q_L}S_{C}$로 쓰되 여기서 $C=(\sin Y,0,\sin(X-t\sin Y))$는 중심 전단이다. 이 절의 $B$는 행렬장이다. $0\le t\le T_e$에서

$$
q_S=-\frac4y\int\det S,\qquad P_m=-\frac4y\int\det S_m,\qquad
\beta=\frac2y\int[\lambda_2(S_m)]_+ |S|^2,\qquad p_m=\min(P_m,\beta).
$$

6절의 전 공간 속도 오차에 부분적분을 적용한다. 전이층에서는 $|\nabla V|\le128$을 쓴다. $F=S_m-S$라 하면 플랑슈렐 등식과 6절의 $Z$ 상계로

$$
\begin{aligned}
\frac{\|S-B\|_2}{N}
&\le G:=\sqrt{(3000+2e^3)\frac{24000T'e}{\sqrt L}}+128\sqrt{31/L},\\
\frac{\|F\|_2}{N}
&\le a_0:= k_0\sqrt{(1+124/L)/2}+2e^3/K_0<2^{-20480},\\
\frac{\|\nabla F\|_2}{N}&\le2e^3<41,\qquad G+a_0<2^{-1012}.
\end{aligned}
$$

$\|S\|_2<N$, $\|S\|_\infty<430$, $\|B\|_2<2N$, $\|B\|_\infty<2$이다. 대각합 0인 행렬에서 $3\det S=\operatorname{tr}S^3$이고, 대각합 안에서 곱을 순환하면 $\operatorname{tr}(S^3-B^3)=\operatorname{tr}((S-B)(S^2+SB+B^2))$이다. $\det S_C=-t\cos^2Y\cos^2(X-t\sin Y)/4$의 중심 상자 평균은 $-t/16$이다. 따라서

$$
\left|-\frac4{\mathcal V}\int\det S-\frac t4\right|
\le \frac43(430+2+4)G<2^{-1002}.
$$

$F$에는 공간 최댓값 추정을 가정하지 않는다. 소볼레프 부등식과 보간으로 $\int|F|^3/\mathcal V\le N(41a_0)^{3/2}$이다. $(S+F)^3$의 대각합을 전개하면

$$
\frac4{\mathcal V}\left|\int(\det S_m-\det S)\right|
\le4\cdot430(a_0+a_0^2)+\tfrac43 N(41a_0)^{3/2}<2^{-20468}.
$$

행렬식 부등식과 고윳값 섭동으로 $q_S\le\beta+(2/y)\int |F||S|^2\le\beta+4\cdot430a_0$이다. $y>\mathcal V/2$이므로 $P_m$과 $p_m$ 모두 $q_S$와의 차이가 $2^{-20466}$ 미만이다. 6절의 $y/\mathcal V$ 양방향 오차를 사용해

$$
\boxed{\max\left\{\left|P_m(t)-\frac{t}{4+t^2}\right|,\left|p_m(t)-\frac{t}{4+t^2}\right|\right\}<2^{-1000}
\qquad(0\le t\le T_e).}
$$

또한 [전단 고윳값 계산](strain_middle.md)에서 $[\lambda_2(B)]_+\le t/2$이다. 따라서 $\beta\le t/2+\sqrt{2/y}\|S\|_\infty\|F+S-B\|_2<t/2+2^{-1000}$. 결국 $[0,T_e]$ 전체에서 $[p_m-2/(1+t)]_+=[\beta-2/(1+t)]_+=0$이며, 이 구간의 모든 부분구간에서 (P)의 부호 있는 적분은 0 이하이다. 공간 전체의 최댓값인 $\alpha$에 같은 결론을 적용하지 않는다.
