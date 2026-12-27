# 고정 초기장의 전 공간 사영 검사

고정장에서 출발하는 별도 유한계의 수치 민감도를 검사한다. [3차 근사장](bulk.md)과는 독립이다. 전 공간의 고정해를 이 유한계로 대체해 정칙성을 판정할 수 없다.

## 사영 기저

$L=2\pi\,2^{4096}$, $w=2\pi\,2^{1600}$, $A=L-w$, $M=2^{2600}$, $\mathcal V=(2L)^3$이다. 여기서 $A$는 길이이다. $f$는 $|x|\le A$에서 1이고 $A<|x|\le L$에서 $(1+\cos(\pi(|x|-A)/w))/2$, 나머지에서 0이다. 다음 창함수는 $|x|<A$에서 정의하고 양 끝과 바깥에서 0으로 둔다.

$$
B(x)=1-\left(\frac{\sin(M\theta/2)}{M\sin(\theta/2)}\right)^2,\qquad
\theta=\pi(1+x/A).
$$

$P_g=g(X)g(Y)g(Z)$라 두고 $|k|\le N$에 대해

$$
\phi=\operatorname{curl}(0,0,-P_f\cos Y),\qquad
\psi_k=\operatorname{curl}(0,-P_B\cos(X+kY),0)
$$

를 쓴다. 각 창의 경계에서 함수와 1계 미분이 사라지므로 무발산 $H^1$ 기저이다. 기저의 지지에서 $W=(\sin Y,0,\sin X)$이다. $\psi_k$의 지지에서 $\phi=(\sin Y,0,0)$이므로 서로 직교하고 $(\psi_k\cdot\nabla)\phi=0$이다. $B$의 주파수는 $(M-1)\pi/A$ 이하이며 $3(M-1)<A/\pi$이다. 따라서 $X$에 관해 세 $\psi$의 곱과 미분을 포함한 삼중항은 주파수 0을 가지지 않는다. 두 항을 곱할 때는 서로 다른 $k$ 역시 $Y$에서 직교한다. 같은 이유로 $\phi$의 자기 수송을 $\psi_k$에 시험한 값이 0이다. $\phi$ 단독 항의 제곱적분에서는 전이층 너비가 $2\pi$의 정수배여서 $2Y$ 진동과 저차 코사인 창의 교차 적분이 0이다.

## 계수와 시간 발전

$g=f,B$ 각각의 지지 길이를 $2d$라 쓰고, 한 축의 해당 구간 평균을 괄호로 쓴다. $m=\langle(g')^2\rangle/\langle g^2\rangle,\ p=\langle(g'')^2\rangle/\langle g^2\rangle$로 둔다.

$$
\begin{aligned}
\lambda_g&=(1+9m+4m^2+2p)/(1+2m),\qquad
\gamma=(1+4m_B)/(1+2m_B),\\
c_g&=(\langle g\rangle/\langle g^2\rangle)^3/(1+2m),\\
E_g&=(d/L)^3\langle g^2\rangle^3(1+2m)c_g^2/2.
\end{aligned}
$$

$B$의 제곱사인 비는 $M^{-2}\sum_{|l|<M}(M-|l|)e^{il\theta}$로 전개된다. 따라서 각 평균은 유한 거듭제곱 합으로 계산된다. 예를 들어 $\langle(B')^2\rangle=(\pi/A)^2(M^4-1)/(15M^3)$이다. 회전장에 대해 두 성분을 제곱해 더하면 기저 질량은 $\mathcal V E_g/c_g^2$이고 기울기 제곱 적분은 이 질량에 $\lambda_g+k^2$를 곱한 값이다. 수평 기저에서는 $k=0$이다. $\sin Y\,\partial_X$와 수직 기저의 내적은 $X$ 미분의 창 교차항을 부분적분하면 질량의 $\pm\gamma/2$배가 된다.

$U_N=a\phi+\sum b_k\psi_k$로 두면 $a(0)=c_f,\ b_k(0)=c_B\mathbf1_{k=0}$이다. 사영 방정식은

$$
a'=-\mu\lambda_f a,\quad
b_k'=\tfrac12 a\gamma(b_{k+1}-b_{k-1})-\mu(\lambda_B+k^2)b_k,
\qquad b_{\pm(N+1)}=0.
$$

초기부터 공간 절단 오차가 있다. $0\le\theta_{\rm cut}\le1$이고 절단 폭 10, 1·2계 도함수 상계가 $1/4,1/8$인 원고의 $W$를 사용한다. 경계층의 상대 부피는 $31/L$ 이하, 그곳에서 $|W|\le2, |\nabla W|\le10$이다. 중심에서 $-\Delta W=W$이므로 $\langle\nabla W,\nabla U_N(0)\rangle=\|U_N(0)\|_2^2$이다. 따라서 정규화한 초기 $L^2$ 오차 제곱과 기울기 오차 제곱은 각각 다음 두 값 이하이다.

$$
1+124/L-E_f-E_B,\quad
1+3100/L-E_f-E_B+(\lambda_f-1)E_f+(\lambda_B-1)E_B.
$$

두 값은 $(1.44\cdot2^{-1248})^2$ 미만이다. 이 초기 상계가 후기까지 지속된다는 주장은 없다.

## 수치 판독

$v=e^{\lambda_B\mu s}b/c_B$라 쓰면 정규화 기울기 제곱은

$$
Y_N=\lambda_f E_f e^{-2\lambda_f\mu s}
+E_B e^{-2\lambda_B\mu s}\sum_{k=-N}^N(\lambda_B+k^2)|v_k|^2 .
$$

첫 972개 표본은 $\mu s<2^{-58}$이다. $\tau=\gamma c_f(1-e^{-\lambda_f\mu s})/(\lambda_f\mu)$를 써서 점성의 $k^2$항만 제거한 회전을 지수행렬로 평가한다. 삼대각 반대칭 행렬을 대각화하면 고유값은 $i\cos(m\pi/(2N+2))$, $m=1,\ldots,2N+1$이다. 양과 음의 파수를 모두 합산한다. 수축성과 뒤아멜 공식에서 $\|v-v_{\rm rot}\|_2\le \mu sN^2$를 얻고 가중 제곱합에 $2\mu sN^2(\lambda_B+N^2)$의 오차를 더한다. 다음 두 기저에 대한 정규화 잔차는 $\gamma |a|\sqrt{E_B/2} e^{-\lambda_B\mu s}|v_N|$이다. 이것은 전체 절단 오차의 상계가 아니다.

나머지 9,805개에서는 $\mu s>2^{53}$이다. $R_N=\sqrt h\,\mathcal V Y_N/c_\mu$, $D=2\lambda_f\mu s/\ln2$로 쓰면 $\log_2 R_N=-D+C_N$이다. $C_N$은 $\log_2(\sqrt h\,\mathcal V /c_\mu)$에 아래 범위의 값을 더한다.

$$
\left[\log_2(\lambda_fE_f),\ \log_2(\lambda_fE_f+(\lambda_B+N^2)E_B e^{-2(\lambda_B-\lambda_f)\mu s})\right].
$$

$q=\lfloor\log_2(\mu s)\rfloor$이다. $\lambda_B-\lambda_f>2^{-5600}$이므로 위 지수항을 $q\ge5605$에서는 $e^{-64}$로, 그 외에는 1로 상계한다. 모든 후기 표본에서 $0<R_N<2^{-2^q}$를 확인한다. 결괏값을 0으로 저장하지 않는다.

## 적용 범위

시각 원식에서 $N=512$에서 1,024로 올릴 때 초기 972개 표본의 판정비 비율은 약 3.276~4.897이다. 중앙값은 약 3.997이다. 이 수치는 높은 차수에서도 결과가 민감하다는 뜻이다. 두 값의 비가 $r>1$이고 실제 값이 양수이면 그 둘 중 적어도 하나의 상대오차는 $(r-1)/(r+1)$ 이상이다. 어느 쪽이 더 정확한지는 여기서 결정할 수 없다. 기저에 없는 반작용과 일반적인 3차원 재배열은 $N$만 늘려도 복원되지 않는다.
