# 한 변의 길이에 독립적인 국소 오차 추정

## 무엇을 제어하는가

계산 영역을 늘릴 때 오차 상수가 전체 부피에 비례하지 않도록, 모든 중심에 대한 단위 공의 $L^2$ 오차를 제어한다. 정규화된 공간 평균과는 달리 한 부분에 집중된 오차도 측정한다. 이 문서의 상수는 작은 값을 찾기보다 직접 검산하기 쉽게 골랐다.

공간은 $\mathbb R^3$이다. 비교할 구간 $[0,t]$에서 $U$를 외력이 없는 매끄러운 유한 에너지 강해, $V$를 매끄러운 무발산 비교장이라 한다. 두 장과 필요한 도함수는 아래 부분적분과 $L^2$ 사영이 가능할 만큼 감쇠한다고 둔다. 특히 $U,V$는 시간에 대해 $L^2$ 연속이고 속도와 $\nabla V$의 공간 최댓값은 이 구간에서 유계라고 한다. 압력은 전 공간의 표준 $L^2$ 사영으로 정한다. 임의의 시간 함수는 압력에서 빼도 된다.

$$
w=U-V,\quad R=\partial_sV+\operatorname{div}(V\otimes V)-\mu\Delta V,
\quad r(s)=\sup_x\|\mathbb P R(s)\|_{L^2(B_1(x))}.
$$

$\mathbb P$는 무발산장으로의 $L^2$ 직교사영이다. $(\operatorname{div}F)_i=\sum_j\partial_j F_{ij}$이고, 텐서 크기는 모든 성분의 제곱합의 제곱근이다. $B_a(x)$는 중심 $x$, 반지름 $a$인 공이다. 다음처럼 둔다.

$$
\eta_x(y)=\min(1,\max(0,2-|y-x|)),\quad
B(s)=\sup_x\|\eta_x w(s)\|_2,
$$
$$
W(s)=\|U(s)\|_\infty+\|V(s)\|_\infty,\quad
A(s)=54\mu+96 W(s)+\|\nabla V(s)\|_\infty.
$$

그러면

$$
\boxed{\sup_x\|w(t)\|_{L^2(B_1(x))}\le B(t)\le
B(0)\exp\left(\int_0^t A\right)
+\sqrt{27}\int_0^t r(s)\exp\left(\int_s^t A\right)ds.}\tag{1}
$$

$U(0)=V(0)$이면 $B(0)=0$이다. $A$에 포함된 실제 속도 상계는 별도로 증명한 범위에서만 사용할 수 있다. 이 식 자체가 장시간 속도 상계를 주지는 않는다.

## 1. 공의 크기를 바꾸는 보조 추정

$v=4\pi/3$을 단위 공 부피라 하고 $B_f=\sup_x\|f\|_{L^2(B_1(x))}$라 쓰면

$$
\int_{B_a(x)}|f|^2\le(a+1)^3 B_f^2 .
$$

실제로 각 점을 중심으로 단위 공을 하나씩 놓고 적분 순서를 바꾸면, 좌변에 $v$를 곱한 값은 $\int_{B_{a+1}(x)}\int_{B_1(z)}|f|^2\,dy\,dz$ 이하다. 특히 $B_w\le B\le\sqrt{27}B_w$이다.

## 2. 압력의 가까운 부분과 먼 부분

$\mathcal P F=(-\Delta)^{-1}\partial_i\partial_jF_{ij}$로 쓰고 반복 첨자는 합한다. 푸리에 승수 $-\xi_i\xi_j/|\xi|^2$의 행렬 크기는 1이다. 플랑슈렐 등식으로 $\|\mathcal P F\|_2\le\|F\|_2$이다. 원점 밖에서 커널은 $n=z/|z|$에 대해

$$
K(z)=\nabla^2\frac1{4\pi|z|}=\frac{3n\otimes n-I}{4\pi |z|^3},
\qquad |\partial_e K(z)|\le\frac{3\sqrt6}{4\pi |z|^4}\quad(|e|=1).
$$

마지막 부등식은 $e=\alpha n+b$, $b\perp n$으로 분해하여 얻는다. $4\pi |z|^4\partial_e K$의 제곱 크기는 $54\alpha^2+18|b|^2$이다.

$F=w\otimes U+V\otimes w$로 두면 $|F|\le W|w|$이다. 차 방정식의 압력 $\pi=\mathcal P F$는 임의의 중심 $x$에서 어떤 실수 $c_x$에 대해

$$
\|\pi-c_x\|_{L^2(B_2(x))}\le45 W B.\tag{2}
$$

먼저 $F$를 $B_8(x)$ 안팎으로 나눈다. 안쪽의 압력은 앞의 $L^2$ 부등식으로 $9^{3/2} W B=27 W B$ 이하이다. 바깥쪽 압력은 중심 $x$에서의 값을 $c_x$로 잡아 차만 취한다. $d=|z-x|\ge8$, $|y-x|<2$이면

$$
|K(y-z)-K(x-z)|\le\frac{3\sqrt6}{4\pi}d^{-4}
\int_0^2(1-u/8)^{-4}du
=\frac{3\sqrt6}{4\pi}d^{-4}\frac{296}{81}.
$$

또한 $|a-z|<1$이면 $|a-x|\ge7$, $|a-x|\le(9/8)d$이므로 단위 공에서 평균하고 적분 순서를 바꾸면

$$
\int_{d\ge8}|w(z)| d^{-4}\,dz
\le\frac{(9/8)^4}{\sqrt v}B\int_{|a-x|\ge7}|a-x|^{-4}\,da
=\frac{(9/8)^4}{\sqrt v}\frac{4\pi}{7}B .
$$

바깥쪽 압력 차의 $L^2(B_2(x))$ 노름은 따라서
$\sqrt8(3\sqrt6/7)(296/81)(9/8)^4 W B\le18 W B$이다. 이로써 (2)가 나온다. 원점의 특이부분은 안쪽 항에만 들어가며, 거기서는 커널의 절댓값 적분을 사용하지 않았다.

## 3. 국소 에너지 부등식

차 방정식은

$$
\partial_s w+(U\cdot\nabla)w+(w\cdot\nabla)V-\mu\Delta w+\nabla\pi=-\mathbb P R.
$$

$\eta_x^2 w$와 내적하고 적분한다. $e_x=\|\eta_x w\|_2^2$로 두자. 점성항의 교차항은 $\mu\|\eta_x\nabla w\|_2^2/2+2\mu\|w\|_{L^2(B_2(x))}^2$ 이하이다. 무발산성과 $|\nabla\eta_x|\le1$을 이용하면 수송 기여는 $\sqrt{27}\|U\|_\infty B^2$ 이하이고 압력 기여는 (2)에 의해 $2\|\pi-c_x\|_{L^2(B_2(x))}B\le90 W B^2$ 이하이다. 압력의 상수 부분은 $\operatorname{div}w=0$으로 사라진다. 나머지 항까지 합하면

$$
\tfrac12 e_x'+\tfrac{\mu}{2}\|\eta_x\nabla w\|_2^2
\le A B^2+\sqrt{27}r B . \tag{3}
$$

먼저 시간 적분하고 나서 중심에 대한 상한을 취한다. $B$는 $w$의 $L^2$ 연속성으로 연속이다. $H(t)=B(0)^2+2\int_0^t(AB^2+\sqrt{27}rB)$라 하면 $B^2\le H$이다. 임의의 $\varepsilon>0$에 대해 $(\sqrt{H+\varepsilon})'\le A\sqrt{H+\varepsilon}+\sqrt{27}r$이므로 적분인자를 적용하고 $\varepsilon\downarrow0$으로 보내면 (1)을 얻는다. 같은 식 (3)에서

$$
\mu\sup_x\int_0^t\int_{B_1(x)}|\nabla w|^2\,dy\,ds\le H(t)
$$

도 얻는다. 상한과 시간 적분의 순서에 주의해야 한다.

## 4. 시간 전개에서 바로 계산하는 사영 잔차

특히 $\mathbb P R=\mathbb P\operatorname{div}F_{\rm tail}$인 경우가 중요하다. 이 절의 $F_{\rm tail}$은 2절의 속도 차 텐서와 구별한다. $M_0=\|F_{\rm tail}\|_\infty$, $M_1=\|\nabla F_{\rm tail}\|_\infty$이면

$$
\boxed{r\le\sqrt v\,(14M_0+10M_1).}\tag{4}
$$

직접 발산 항의 노름은 $\sqrt{3v}M_1$ 이하이다. 남은 압력 기울기는 $\nabla\mathcal P F_{\rm tail}$이다. $\psi(z)=\min(1,\max(0,4-|z-x|))$를 곱한 안쪽 텐서는 $\|\nabla\mathcal P(\psi F_{\rm tail})\|_2\le\|\nabla(\psi F_{\rm tail})\|_2\le8\sqrt v(M_0+M_1)$을 만족한다. 바깥쪽에서는 $|y-x|<1$일 때 커널 미분의 점별 상계로

$$
3\sqrt6 M_0\int_3^\infty\frac{u^2}{(u-1)^4}du=\frac{19\sqrt6}8 M_0
$$

를 얻는다. 여기에 $\sqrt v$를 곱하고 세 항을 더하면 (4)이다.

초기장이 일치하고 $A(s)\le A_*$, $M_i(s)\le\sum_k m_{ik}s^k$이며 계수들이 비음수이면

$$
B(t)\le\sqrt{27v}\, e^{A_*t}
\sum_k(14m_{0k}+10m_{1k})\frac{t^{k+1}}{k+1}.\tag{5}
$$

따라서 시간 전개 잔차의 첫 항이 $s^p$ 차수라면 이 국소 속도 오차 상계는 고정된 상수 아래 $O(t^{p+1})$이다. 전개 계수의 공간 절단 경계 미분과 사영항이 모두 포함된 경우에만 해당한다.

## 5. 텐서 꼬리를 모를 때의 대체 상계

$\rho=\sup_x\|R\|_{L^2(B_1(x))}$, $M=\|V\|_\infty$로 둔다. $J\ge2$인 정수와 $D=2^J$에 대해

$$
r\le(18+60J)\rho+120M^2/D.\tag{6}
$$

$\operatorname{div} R=\operatorname{div}\operatorname{div}S$이고 $S=V\otimes V$이다. 중심 $x$에서 반지름 $D$까지 1, $2D$부터 0이고 사이에서는 $(1+\cos(\pi(|z-x|/D-1)))/2$인 $\zeta$를 잡는다. 그러면 $|\nabla\zeta|\le2/D$, $|\nabla^2\zeta|\le10/D^2$이다. 압력 기울기는 $\nabla(-\Delta)^{-1}$을 다음 세 항에 적용한 합이다.

$$
\operatorname{div}R
=\operatorname{div}(\zeta R)-\nabla\zeta\cdot R+(1-\zeta)\operatorname{div}\operatorname{div} S .
$$

첫 항에서 $B_2(x)$ 내의 $\zeta R$ 기여는 $L^2$ 승수 상계로 $\sqrt{27}\rho$ 이하이다. 그 바깥의 $a\le|z-x|<2a$, $a=2^k$, $1\le k\le J$인 각 껍질에서는 $|y-x|<1$이면 헤시안 커널의 작용소 노름이 $2(2/a)^3/(4\pi)$ 이하이다. 껍질의 $|R|$ 적분은 $\sqrt v(2a)^{3/2}(2a+1)^{3/2}\rho$ 이하이다. 따라서 한 껍질의 $L^2(B_1(x))$ 기여는 $(128/3)(5/4)^{3/2}\rho\le60\rho$이다.

둘째 항은 $D\le|z-x|\le2D$에서 $|y-z|\ge 3D/4$이다. 기울기 커널 $1/(4\pi|y-z|^2)$을 적용하면 노름은 $(16/3)(4/3)^2(9/8)^{3/2}\rho$ 이하이다. 여기에 원래 $R$과 첫 항의 안쪽 기여를 합친 상수는 $1+\sqrt{27}+(16/3)(4/3)^2(9/8)^{3/2}<18$이다.

셋째 항은 두 번 부분적분한다. 단위 벡터 방향으로 커널 기울기를 시험하면, 두 미분이 모두 커널에 붙을 때 2절의 $3\sqrt6/(4\pi|y-z|^4)$를 쓸 수 있다. 한 번만 붙으면 $2/(4\pi|y-z|^3)$, 둘 다 절단함수에 붙으면 $1/(4\pi|y-z|^2)$를 쓴다. $|y-z|\ge3|z-x|/4$와 구면적분으로 얻는 총 점별 상계는

$$
\left[3\sqrt6(4/3)^4+8(4/3)^3\log2+10(4/3)^2\right] M^2/D
\le56M^2/D .
$$

$56\sqrt v<120$이므로 (6)이 성립한다. $R$의 전 공간 최댓값을 쓸 수 있다면 같은 증명에서 첫 항의 안쪽은 $\sqrt{8v}\|R\|_\infty$, 그 바깥은 $16\sqrt v\log D\,\|R\|_\infty$, 둘째 항은 $(32/9)\sqrt v\|R\|_\infty$ 이하이다. 따라서

$$
r\le\sqrt v\left[(8+16\log D)\|R\|_\infty+56M^2/D\right].
$$

## 6. 무발산 수송 반복의 국소 오차

초기자료를 $W_{\rm init}$이라 쓰고 다음 반복을 생각한다.

$$
V_0=e^{\mu t\Delta}W_{\rm init},\quad
\partial_t V_k-\mu\Delta V_k=-\mathbb P((V_{k-1}\cdot\nabla)V_k),\quad
V_k(0)=W_{\rm init},\qquad k\ge1.
$$

이 절에서는 계산 구간 전체에서 실제 해와 반복장의 속도 크기가 각각 4 이하이고 $\|\nabla V_k\|_\infty\le20$이라고 둔다. $w_k=U-V_k$, $B_k=\sup_x\|\eta_x w_k\|_2$, $e_{x,k}=\|\eta_x w_k\|_2^2$로 둔다. 곱의 차를 전개하면

$$
F_k=U\otimes U-V_k\otimes V_{k-1}=w_k\otimes U + V_k\otimes w_{k-1}.
$$

따라서

$$
\partial_t w_k-\mu\Delta w_k+(U\cdot\nabla)w_k+\nabla\pi_k
=-(w_{k-1}\cdot\nabla)V_k,\qquad \pi_k=\mathcal P F_k .
$$

2절의 압력 추정을 두 텐서에 따로 적용하고 상수를 더하면 $\|\pi_k-c_x\|_{L^2(B_2(x))}\le180(B_k+B_{k-1})$이다. 3절의 에너지 추정에서 우변 수송항은 $20 B_k B_{k-1}$로 제어된다. 따라서 $\mu=2^{-4105}$에 대해

$$
\begin{aligned}
\tfrac12 e_{x,k}'+\tfrac{\mu}{2}\|\eta_x\nabla w_k\|_2^2
&\le(54\mu+4\sqrt{27}+360)B_k^2+(20+360)B_k B_{k-1}\\
&\le381B_k^2+380B_kB_{k-1}.
\end{aligned}
$$

초기 오차가 0이므로 3절과 동일하게

$$
B_k(t)\le380\int_0^t e^{381(t-s)} B_{k-1}(s)\,ds.\tag{7}
$$

$\|W_{\rm init}\|_\infty\le2$이면 열핵의 양성과 질량 1에 의해 $\|V_0\|_\infty\le2$이다. $\|\eta_x\|_2^2=4\pi(1/3+\int_1^2(2-r)^2r^2 dr)=52\pi/15$이므로 $B_0\le6\sqrt{52\pi/15}<20$이다. (7)을 반복 적용하면

$$
\boxed{B_k(t)\le 20 e^{381t}\frac{(380t)^k}{k!}.}\tag{8}
$$

실제 해에 대해서도 $\|\nabla U\|_\infty\le20$을 확보하면 한 차수를 더 얻는다. $w_0$의 열방정식 우변은 $-\mathbb P\operatorname{div}(U\otimes U)$이므로 (4)에서 $M_0\le16$, $M_1\le160$을 쓸 수 있다. 수송항이 없는 3절의 추정으로

$$
B_0(t)\le1824\sqrt{27v}\,t e^{54\mu t}<19400\,t e^{381t}\qquad(t>0).
$$

따라서 이 추가 상계가 유효한 구간에서는

$$
\boxed{B_k(t)\le19400\,e^{381t}\frac{380^k t^{k+1}}{(k+1)!}.}\tag{9}
$$

두 식은 시간, 점성 및 국소 상계에 의존하며 전체 상자의 크기는 포함하지 않는다.

## 7. 실제 판정량에 남는 차이

(1)은 단위 공의 속도 오차에 대한 상계이고 (3)은 기울기 오차의 시간 적분을 제어한다. 둘 다 특정 시각의 $\|\nabla w(s)\|_{L^2(\mathbb R^3)}$ 상계를 직접 주지 않는다. 전 공간을 무한히 많은 단위 공으로 덮고 각 공에 같은 상계를 더하면 유한한 합을 얻을 수 없다. 공간 꼬리의 가합성 및 시간에 따른 기울기 제어가 별도로 필요하다. 실제 속도의 최댓값과 강해 존재를 확인한 구간 밖으로 (1)을 연장하거나, (5)의 짧은 시간 다항식을 늦은 시각에 그대로 대입하여 정칙성을 판정할 수 없다.
