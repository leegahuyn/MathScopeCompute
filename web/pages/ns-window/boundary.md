# 세 성분과 압력을 함께 보정하는 3차 전개

## 1. 처음 세 차수의 잔차 소거

$L=2\pi 2^{4096}$, $\mathcal V=(2L)^3$, $\mu=2^{-4105}$, $\chi=\theta(X)\theta(Y)\theta(Z)$이고 초기장은 $W=\operatorname{curl}(0,-\chi\cos X,-\chi\cos Y)$이다. $V$는 bulk.md의 진폭 보정을 적용한 전 공간 비교장이다. 즉 $E=e^{-\mu s}$, $A=(1-E)/\mu$이고

$$
V=\operatorname{curl}\left(0,-\chi E\operatorname{Re}(e^{i(X-A\sin Y)}b),-\chi E\cos Y\right).
$$

$V_j=\partial_s^jV(0)/j!$로 쓰면 $V_0=W$이다. $B(F,G)=(F\cdot\nabla)G$, $\mathbb P=I+\nabla(-\Delta)^{-1}\operatorname{div}$로 쓴다. $J_0=W$로 시작해 $k=0,1,2$에 대해 순서대로 다음을 계산한다.

$$
N_k=\sum_{i=0}^k B(J_i,J_{k-i}),\qquad
p_k=(-\Delta)^{-1}\operatorname{div} N_k,\qquad
J_{k+1}=\frac{\mu\Delta J_k-\mathbb P N_k}{k+1}.
$$

여기서 $N_1=B(W,J_1)+B(J_1,W)$이고 $N_2=B(W,J_2)+B(J_1,J_1)+B(J_2,W)$이다. $p_k$의 기울기는 전 공간에서 계산한다. $\xi\ne0$에서 그 푸리에 기호는 $-\xi\xi^\top/|\xi|^2$이다. 단일 원점의 기호는 $L^2$ 결과를 바꾸지 않는다.

$$
C_j=J_j-V_j,\qquad
\widetilde V=V+s C_1+s^2 C_2+s^3 C_3,\qquad
\widetilde p=p_0+s p_1+s^2 p_2.
$$

모든 $J_j,C_j$는 무발산이다. $\widetilde V(0)=W$이고 세 속도 성분을 모두 보정한다. 압력을 포함하는 잔차를 $\mathcal R=\partial_s\widetilde V+B(\widetilde V,\widetilde V)-\mu\Delta\widetilde V+\nabla\widetilde p$라 두면

$$
[s^k]\mathcal R=(k+1)J_{k+1}+N_k-\mu\Delta J_k+\nabla p_k=0
\quad (k=0,1,2).
$$

일반적으로 다음 항은 $4 V_4-\mu\Delta J_3+\sum_{i=0}^3 B(J_i,J_{3-i})$이다. 고정된 매끄러운 절단함수에 대해 $s\downarrow0$에서 잔차는 $L^2$로 $O(s^3)$이다. 이 국소 명제에는 긴 시각까지 유지되는 수치 상수가 들어 있지 않다. $J_3$에는 $\mu^3\Delta^3W/6$이 들어가며 $\Delta J_3$에는 절단함수의 9계 미분까지 나타난다. $\theta$의 1~3계 도함수 상계만으로 이 항들의 수치값과 전 공간 압력장을 복원할 수 없다.

## 2. 첫 수평 보정의 크기

$R_V=\partial_s V+B(V,V)-\mu\Delta V$라 두면 $C_1=-\mathbb P R_V(0)$이다. $L<X<L+20$, $|Y|,|Z|<L$에서 수평 성분은 $E(\theta\sin Y,\theta'\cos Y)$이고 $\theta=\theta(X)$이다. 초기의 두 잔차 성분은

$$
R_{V,1}=-\mu\theta''\sin Y+\theta\theta',\qquad
R_{V,2}=-\mu\theta'''\cos Y+(\theta\theta''-\theta'^2)\sin Y\cos Y .
$$

$f(t)=\max(0,10-|t-10|)$, $g(Y)=\mathbf1_{|Y|<L}\sin(2Y)$로 두고 $\phi=(f(X-L)g'(Y),-f'(X-L)g(Y),0)\mathbf1_{|Z|<L}$를 쓴다. $g(\pm L)=0$이고 $\phi$는 분포 의미의 무발산이다. $Y$ 방향 직교성과 $\theta'(L)=\theta'(L+10)=0$으로부터

$$
\langle C_1,\phi\rangle=-2L^2\int_L^{L+10}(\theta')^2\,dX\le-L^2/5,\qquad
\|\phi\|_2^2=16120 L^2/3.
$$

따라서 $\|(C_{1,1},C_{1,2})\|_2^2\ge3L^2/403000$이다. 기존 경계 시험에서 검출된 초기 잔차가 이 보정에 의해 정확히 소거된다. 기존 비교장에 대한 초기 잔차 하한을 새 비교장에 그대로 적용할 수 없다.

## 3. 한 번의 3차 보정이 오래 지속될 수 없는 이유

여기서는 더 일반적으로 임의의 시간 독립 $C_1,C_2,C_3$를 허용하되 $\widetilde V$가 매끄럽고 무발산이며 에너지 등식을 적용할 수 있다고 둔다. $Q=[-L,L]^3$, $S=\sqrt{\mathcal V}$, $\sigma=2^{1400}$이다. 이 논증은 **처음부터 같은 다항식을 쓰는 방식**에 국한된다. 중간 시각에 초기화하는 방식이나 열반군으로 전개한 다른 근사장에는 적용되지 않는다.

bulk.md의 $\pm6$ 파수 계산에 의해 $\|V(\sigma)\|_{L^2(Q)}/S\ge E(\sigma)\mu^3\sigma^9/10368>2^{270}$이다. 이때 $\mu^3\sigma^9=2^{285}$이다. 반면 $s_j=j\sigma/1024$ ($j=0,1,2,3$)에서는

$$
\|V(s_j)\|_{L^2(Q)}/S\le100\cdot2^{213}.
$$

실제로 $s_0=0$에서는 좌변이 1이다. 나머지 점에서는 $s_j\ge1$, $\mu s_j^3\ge1$이며 $s_j<\sigma/256$이다. 진폭식에서 $|i\sin Y|,\cos^2Y\le1$을 쓰고 각 차수의 계수 절댓값을 더하면 $100(\mu s_j^3)^3$이 상계다.

$\widetilde V-V$는 시간 3차 이하이므로 $\sigma$에서의 값은 네 시각 $s_j$의 값을 다음 가중치로 더해서 얻는다.

$$
(-177910271,\ 534252544,\ -534775296,\ 178433024).
$$

가중치 절댓값 합은 $a=1425371135<2^{32}$이다. 만일 이 네 시각과 $\sigma$ 모두에서 $\|\widetilde V\|_2/S\le2^{237}$이면 삼각부등식으로

$$
\|V(\sigma)\|_{L^2(Q)}/S
\le2^{237}+a(2^{237}+100\cdot 2^{213})<2^{270}
$$

이 되어 모순이다. 따라서 적어도 한 시각에서 $\|\widetilde V\|_2/S>2^{237}$이다.

$\widetilde r=\|\mathbb P\mathcal R\|_2$라 쓰자. 근사장 자체의 에너지 등식에 코시–슈바르츠를 적용하면 $\|\widetilde V(t)\|_2\le\|W\|_2+\int_0^t\widetilde r\,ds$이다. $\|W\|_2<2S$이므로

$$
\int_0^\sigma \widetilde r^2\,ds>\frac{2^{472}\mathcal V}{\sigma}>2^{11366}.
$$

따라서 h1.md의 비교함수처럼 $Z'\ge(1+2/\mu)\widetilde r^2+Z^3/(2\mu^3)$, $Z(0)\ge0$을 만족하는 비음수 함수는 $\sigma+\mu^3$까지 유한하게 유지될 수 없다. $\sigma$에 도달해도 그때 $Z>1$이고 이후 $(Z^{-2})'\le-1/\mu^3$이기 때문이다. 이는 선택한 비교법의 시간 한계다. 실제 해의 존재 시간이나 판정량의 극한은 이 계산만으로 알 수 없다.

## 재현

`python boundary.py --json boundary.json`으로 푸리에 사영, 압력 기호, 순서를 구분한 곱 미분, 면 위 시험식, 다항 보간의 정수 및 유리수 계산을 검사한다. 에너지 등식과 전 공간 적분의 정당화는 위 서면 논증이다. 수치 속도장을 생성하는 스크립트는 아니다.
