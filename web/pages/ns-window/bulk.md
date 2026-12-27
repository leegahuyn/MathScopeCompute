# 중심 상자에서의 3차 점성 보정

공간은 전 공간이고 점성은 $\mu=2^{-4105}$이다. 중심 상자 $Q=[-L,L]^3$에서 $\chi=1$, $L=2\pi\,2^{4096}$, $\mathcal V=(2L)^3$이다. 아래 계산은 이 상자에서 일어나는 전단과 점성의 상호작용을 분리한다. 전 공간에서의 압력 효과와 전이층은 별도로 다뤄야 한다.

## 1. 근사장의 구성

$E=e^{-\mu s}$, $A=(1-E)/\mu$, $\psi=X-A\sin Y$, $z=i\sin Y$, $C=1+z^2=\cos^2Y$로 놓는다. $A'=E$이다. 진폭 다항식 $b$를 써서

$$
\widetilde U=\operatorname{curl}\big(0,-\chi E\operatorname{Re}(e^{i\psi}b),-\chi E\cos Y\big)
$$

로 정의한다. 전 공간에서 발산이 0이고 $b(0)=1$이므로 $\widetilde U(0)=W$이다. 중심 상자에서는

$$
\widetilde U=\big(E\sin Y,0,E\operatorname{Im}(e^{i\psi}b)\big).
$$

점성의 0차 극한은 $A=s$, $E=1$, $b=1$인 원래 비교장이다. 전단 위상과 기본 열감쇠는 그대로 두고 진폭을 3차까지 보정한다.

$$
\begin{aligned}
b&=1+\mu b_1+\mu^2 b_2+\mu^3 b_3,\\
b_1&=\tfrac12s^2z-\tfrac13s^3C,\\
b_2&=-\tfrac13s^3z+\tfrac1{24}s^4(23z^2+16)
-\tfrac{13}{30}s^5zC+\tfrac1{18}s^6C^2,\\
b_3&=\tfrac18s^4z-\tfrac1{30}s^5(37z^2+22)
+\tfrac1{720}s^6z(1243z^2+1104)\\
&\quad-\tfrac1{2520}s^7C(1877z^2+752)
+\tfrac7{60}s^8zC^2-\tfrac1{162}s^9C^3 .
\end{aligned}
$$

## 2. 잔차의 계수와 상계

비교 압력을 0으로 정하고 $R=\partial_s\widetilde U+(\widetilde U\cdot\nabla)\widetilde U-\mu\Delta\widetilde U$로 쓴다. $Q$ 안에서는 $R_1=R_2=0$, $R_3=E\operatorname{Im}(e^{i\psi}r)$이다. $\partial_s+E\sin Y\,\partial_X$가 위상을 소거하고, $E'$와 $\mu\partial_{XX}$가 상쇄된다. 따라서

$$
Hf=-C f_{zz}-zf_z,\qquad Jf=2Cf_z+zf,\qquad
r=b_s-\mu(Hb+A Jb-A^2Cb).
$$

$L_j$를 $H+A J-A^2 C$의 $\mu^j$ 계수라 하자. $b_0=1$에서 시작해 $\partial_s b_m=\sum_{j=0}^{m-1} L_j b_{m-1-j}$, $b_m(0)=0$을 차례로 적분하면 위의 다항식을 얻는다. 따라서 고정된 $s$에서 $r$의 $\mu^0$부터 $\mu^3$까지의 계수는 모두 0이다.

$A=s\int_0^1 e^{-\mu sv}\,dv$와 그 제곱을 이용한다. $A$와 $A^2$에서 각각 $m$개 항을 남긴 나머지의 절댓값은 다음 두 값 이하이다. $m=0$이면 원래 함수 전체에 대한 상계이다.

$$
\mu^m\frac{s^{m+1}}{(m+1)!},\qquad
\mu^m\frac{(2^{m+2}-2)s^{m+2}}{(m+2)!}.
$$

이는 $x\ge 0$에 대해 $e^{-x}$의 $m$항 전개 오차가 $x^m/m!$ 이하이며, 단위 정사각형에서 $(v+w)^m$의 적분이 $(2^{m+2}-2)/((m+1)(m+2))$인 데서 나온다. $b_j$에 $m=3-j$를 적용하고 $|z|\le1$에서 계수 절댓값을 합하면

$$
\begin{aligned}
\frac{\|R\|_{L^2(Q)}}{\sqrt{\mathcal V}}&\le E\mu^4 P(s),\\
P(s)&=\tfrac16s^4+\tfrac{391}{40}s^5+\tfrac{16547}{360}s^6+\tfrac{348193}{5040}s^7\\
&\quad+\tfrac{14569}{360}s^8+\tfrac{22153}{1890}s^9
+\tfrac{638}{405}s^{10}+\tfrac8{81}s^{11}.
\end{aligned}
$$

이 상계에는 중심 상자 바깥의 잔차가 들어가지 않는다. 특히 $\nabla\chi$에서 나오는 잔차에 위 공식을 적용할 수 없다.

## 3. 장시간 오차가 커지는 이유

$z=(e^{iY}-e^{-iY})/2$를 대입한다. $b$의 두 파수 $\pm6$의 계수는 각각 $-\mu^3 s^9/10368$이다. $r$의 $\pm8$은 $\mu A^2 Cb$에서만 나오며 각각 $-\mu^4 A^2s^9/41472$이다. $X$ 방향으로 제곱평균하면 $|b|^2/2$ 또는 $|r|^2/2$가 남아 위상이 사라진다. 이어 $Y$ 방향 직교성을 적용한다. 상자의 한 변은 주기의 정수배다. 따라서

$$
\frac{\|R\|_{L^2(Q)}}{\sqrt{\mathcal V}}\ge\frac{E\mu^4 A^2s^9}{41472},
\qquad
\frac{\|\widetilde U\|_{L^2(Q)}}{\sqrt{\mathcal V}}
\ge\frac{E\mu^3 s^9}{10368}.
$$

마지막 속도장 하한은 $\partial_X\widetilde U_3$에도 성립한다. $\sigma=2^{1400}$에서는 $\mu\sigma=2^{-2705}$라서 $E>1/2$이지만 $\mu^3\sigma^9=2^{285}$이다. 에너지 부등식을 만족하는 실제 해가 이 시각까지 존재하면 $\|U(\sigma)\|_2/\sqrt{\mathcal V}\le\sqrt{1+124/L}<2$이다. 따라서

$$
\frac{\|U(\sigma)-\widetilde U(\sigma)\|_2}{\sqrt{\mathcal V}}
\ \ge\ \frac{2^{284}}{10368}-2\ >\ 2^{270}.
$$

이는 해당 다항 근사장의 장시간 한계를 입증한다. 실제 해의 폭발이나 기울기 오차에 대한 같은 크기의 하한을 뜻하지 않는다. 시각별 유한 표본을 아무리 정밀하게 검산해도 그 자체로 $h\downarrow0$ 극한은 판정할 수 없다.

## 재현

`python bulk.py --json bulk.json`으로 계수를 다시 생성한다. SymPy가 잔차의 저차 계수 소거와 두 파수 쌍을 유리수 기호 연산으로 검사한다. 상계에 사용한 테일러 부등식과 실제 해의 에너지 부등식은 위 서면 논증에 사용했다.
