# 무발산 푸리에 삼중곱을 이용한 재시작 시간의 개선

## 1. 결론

[기존 시간 구간 검사](post20.md)의 실제 강해 $U$와 정규화를 유지한다. $y=\|\nabla U\|_2^2$, $Z=\|\Delta U\|_2^2$, $S=(\nabla U+\nabla U^\top)/2$, $A=-4\int\det S$이다. 여기서는 다음 상계를 유도한다.

$$
\boxed{|A|\le C_\triangle (yZ)^{3/4},\qquad
 C_\triangle=\frac{\sqrt3}{32\sqrt\pi}.}
\tag{1}
$$

이 식은 전 공간의 무발산 $H^2$ 속도장에 대해 성립한다. 기존의 $1/(3\sqrt6\pi)$ 상계에서 두 곳을 개선한다. 첫째, 곱에 기여하는 세 주파수의 합이 0이라는 제약을 사용한다. 둘째, 열흐름으로 삼중합성곱을 제어한 뒤 그 제곱적분에 주파수 가중치를 둔다. 아래 증명에는 주기 전단 대체나 후기 생산률 가정이 없다.

이에 따라 점성 $\mu>0$에서 다음 재시작 상수를 쓸 수 있다.

$$
c_\triangle^2=\frac{2^{26}\pi^2\mu^3}{243},\qquad
\frac{c_\triangle}{c_\mu}=\frac{512}{81\pi}>2.01203,\qquad
c_\mu^2=6912\pi^4\mu^3.
$$

$S_*<\infty$라면 모든 $t<S_*$에서 $y(t)\ge c_\triangle/\sqrt{S_*-t}$이다. 이는 **첫 폭발이 있다면** 그 전에 소모해야 할 최소 에너지를 높인다. 첫 폭발의 발생을 주장하지 않는다.

## 2. 주파수 세 개의 기하

푸리에 변환은 $\widehat f(\xi)=(2\pi)^{-3/2}\int e^{-ix\cdot\xi} f(x)\,dx$이다. 복소 행렬의 크기는 성분 절댓값의 제곱합에 제곱근을 취하며, $\top$은 켤레 없는 전치, $*$는 켤레전치이다. 대각합이 0이므로 $3\det S=\operatorname{tr}(S^3)$이다. 적분에 나타나는 세 주파수를 $\xi_1+\xi_2+\xi_3=0$으로 놓으면

$$
\left|\operatorname{tr}\big(\widehat S(\xi_1)\widehat S(\xi_2)\widehat S(\xi_3)\big)\right|
\le \frac1{2\sqrt2}\prod_{i=1}^3|\widehat S(\xi_i)|.
\tag{2}
$$

한 인자가 0이면 즉시 성립한다. 나머지는 영이 아닌 주파수들로, 한 평면 안에 있다. 일직선인 경우에도 그 직선을 포함하는 평면을 택한다. 단위 법선을 $v$라 하고, 평면의 직교좌표에서

$$
n_i=\xi_i/|\xi_i|=(\cos\theta_i,\sin\theta_i,0),\qquad
p_i=(-\sin\theta_i,\cos\theta_i,0)
$$

로 둔다. 무발산성 때문에 $e_i=\widehat U(\xi_i)/|\widehat U(\xi_i)|=a_i p_i+b_i v$이며 복소수 $a_i,b_i$는 $|a_i|^2+|b_i|^2=1$을 만족한다. 따라서

$$
\widehat S(\xi_i)=\mathrm i |\widehat S(\xi_i)| T_i,\qquad
T_i=\frac{n_i e_i^\top+e_i n_i^\top}{\sqrt2}.
$$

$\phi_i=\theta_1+\theta_2+\theta_3-3\theta_i$, $s_i=\sin\phi_i$라 하자. 행렬을 곱하면

$$
2\sqrt2\,\operatorname{tr}(T_1T_2T_3)
=s_1a_1 b_2 b_3+s_2 b_1 a_2 b_3+s_3 b_1 b_2 a_3.
\tag{3}
$$

실제로 법선 성분이 홀수 번 나타나는 곱은 평면과 법선 사이를 홀수 번 교환하여 대각합이 0이다. 세 인자가 전부 평면 성분이면 평면 위의 대각합 0인 대칭 $2\times2$ 행렬 세 개의 곱이다. 처음 두 행렬의 곱은 단위행렬의 배수와 반대칭행렬의 합이어서 세 번째 행렬과 곱하면 대각합이 0이다. $a_1 b_2 b_3$의 계수에는 $(n_3\cdot n_1)(p_1\cdot n_2)+(n_3\cdot p_1)(n_1\cdot n_2)=s_1$이 남는다. 순환 치환으로 다른 두 항이 나온다.

(3)의 우변은 $[a_2,b_2]M[a_3,b_3]^\top$이고

$$
M=\begin{pmatrix}0&s_2 b_1\\s_3 b_1&s_1 a_1\end{pmatrix}.
$$

$x=|b_1|^2$, $B=\phi_2$, $D=\phi_3$라 놓으면 $\phi_1=-(B+D)$이다. $I-M^*M$의 대각항은 $1-s_3^2x$와 $1-s_2^2x-s_1^2(1-x)$로 음이 아니다. 행렬식은

$$
\begin{aligned}
\det(I-M^*M)
&=(1-s_2^2 x)(1-s_3^2 x)-s_1^2(1-x)\\
&=(\cos(B+D)+x\sin B\sin D)^2\ge0 .
\end{aligned}
$$

따라서 $\|M\|_{\mathrm{op}}\le1$이다. 켤레 없는 쌍선형식의 절댓값에도 복소 코시–슈바르츠를 적용할 수 있으므로 (3) 우변의 절댓값은 1 이하이다. 이로써 (2)가 증명된다.

## 3. 삼중합성곱 상수의 직접 증명

비음수 함수 $f\in L^{3/2}(\mathbb R^3)$에 대해

$$
\int_{\mathbb R^3\times\mathbb R^3} f(x) f(y) f(-x-y)\,dx\,dy
\le(\sqrt3/2)^3\|f\|_{3/2}^3 .
\tag{4}
$$

이는 날카로운 영(Young)의 합성곱 부등식의 한 경우이다. 여기서는 필요한 특수형을 직접 유도한다. 먼저 $f$가 유계이고 콤팩트 지지이며 영함수가 아니라고 한다. $q=2/3$, $w(t)=e^{t\Delta}(f^{3/2})$, $z_1=x,z_2=y,z_3=-x-y$로 두고

$$
\Phi(t)=\int_{\mathbb R^6} H\,dx\,dy,\qquad
 H=\prod_{j=1}^3 w(t,z_j)^q,\qquad g_j=\nabla\log w(t,z_j)
$$

로 놓는다. $t>0$에서 $w>0$이다. 다음 미분 연산자를 쓴다.

$$
D_1=\nabla_x-\tfrac12\nabla_y,\quad
D_2=\nabla_y-\tfrac12\nabla_x,\quad
D_3=-\tfrac12(\nabla_x+\nabla_y).
$$

$D_i$는 $z_i$에 대해 보통의 기울기이고 다른 두 변수에 대해서는 기울기의 $-1/2$배이다. 따라서 $D_i\cdot g_i=\Delta\log w(t,z_i)$이고 $D_i H=qH(g_i-\tfrac12\sum_{j\ne i}g_j)$이다. 열방정식과 부분적분으로

$$
\begin{aligned}
\Phi'(t)&=q\int H\sum_i\left(\Delta\log w(t,z_i)+|g_i|^2\right)\\
&=q\int H\left[(1-3q/2)\sum_i|g_i|^2+\frac q2\left|\sum_i g_i\right|^2\right]
=\frac29\int H\left|g_1+g_2+g_3\right|^2\ge0 .
\end{aligned}
$$

$0<\epsilon\le t\le R<\infty$에서 열핵의 도함수를 열핵으로 나눈 값은 지지집합과의 거리에 대해 다항식 크기로 제한된다. 양의 가중평균을 취하면 $w$의 로그 미분도 그러하고 $H$에는 가우스 감쇠가 남는다. 따라서 미분과 부분적분이 정당하다.

$t\downarrow0$일 때 르베그 점에서 열근사가 수렴하므로 파투 보조정리로 (4)의 좌변은 $\liminf_{t\downarrow0}\Phi(t)$ 이하이다. $t\to\infty$에서는 $x=\sqrt t\,X$, $y=\sqrt t\,Y$로 치환한다. $t^{3/2}w(t,\sqrt t\,X)$는 $m(4\pi)^{-3/2}e^{-|X|^2/4}$에 수렴하고 $t\ge1$에서 상수배의 $e^{-|X|^2/8}$로 지배된다. 여기서 $m=\int f^{3/2}$이다. 가우스 적분으로

$$
\lim_{t\to\infty}\Phi(t)
=\frac{m^2}{(4\pi)^3}\int_{\mathbb R^6}
 e^{-(|X|^2+|Y|^2+|X+Y|^2)/6}dX\,dY
=m^2\left(\frac{\sqrt3}2\right)^3 .
$$

각 좌표의 이차형식 행렬은 $\left(\begin{smallmatrix}2&1\\1&2\end{smallmatrix}\right)$이고 행렬식이 3이다. $m^2=\|f\|_{3/2}^3$이고 $\min(f,n)\mathbf1_{|x|\le n}$에 단조수렴을 적용하면 (4)가 일반 경우에도 성립한다.

별도 대조로 [Christ의 논문 1–2쪽 식 (1.1)–(1.3)](https://arxiv.org/pdf/1406.1210#page=1)의 $2\pi$ 주파수 정규화에서 $p=3/2$, 쌍대지수 3을 대입해도 같은 상수가 나온다. 여기서 (4)는 주파수 변수의 르베그 측도에 관한 식이며 다음 절에서 역변환 인자를 따로 쓴다.

## 4. 가중 적분과 생산 상계

$f(\xi)=|\widehat S(\xi)|$로 두면 무발산성과 플랑슈렐에 의해 $\int f^2=y/2$, $\int |\xi|^2 f^2=Z/2$이다. 임의의 $a>0$에 대해 횔더 지수 $4/3,4$를 적용한 후 제곱하면

$$
\|f\|_{3/2}^3\le
\left(\frac{ay+Z}{2}\right)^{3/2}
\left(\int_{\mathbb R^3}(a+|\xi|^2)^{-3}\,d\xi\right)^{1/2}
=\left(\frac{ay+Z}{2}\right)^{3/2}\frac{\pi}{2a^{3/4}} .
$$

$y,Z>0$이면 $a=Z/y$를 택해 $\|f\|_{3/2}^3\le(\pi/2)(yZ)^{3/4}$이다. 하나가 0이면 유한 에너지로부터 영해이다.

역변환에서 적분된 세 인자의 곱에는 $(2\pi)^{-3/2}$가 붙는다. (2), (4)를 차례로 적용하면

$$
\begin{aligned}
|A|&=\tfrac43\left|\int\operatorname{tr}(S^3)\,dx\right|\\
&\le\frac4{3(2\pi)^{3/2}}\frac1{2\sqrt2}
 \int f(\xi) f(\eta) f(-\xi-\eta)\,d\xi\,d\eta\\
&\le\frac4{3(2\pi)^{3/2}}\frac1{2\sqrt2}\left(\frac{\sqrt3}2\right)^3\frac{\pi}2(yZ)^{3/4}
=\frac{\sqrt3}{32\sqrt\pi}(yZ)^{3/4}.
\end{aligned}
$$

푸리에 곱 공식은 매끄러운 급감소장에 먼저 적용할 수 있다. 일반 $H^2$에서는 $\widehat U$를 원점에서 떨어진 매끄러운 콤팩트 지지 함수로 근사하고 무발산 사영을 적용한다. $S$의 $H^1$ 수렴으로 $L^3$ 수렴이 따르고, 주파수에서는 위의 가중 추정으로 $L^{3/2}$ 수렴이 따른다. 삼중 적분은 통상적인 영(Young)의 합성곱 부등식과 횔더 부등식에 의해 이 수렴에 연속이다. 이로써 (1)이 성립한다.

## 5. 기존 판정함수와 첫 폭발 비용

실제 강해의 Betchov 항등식에서 $y'=2(A-\mu Z)$이다. (1)에서 $r=Z^{1/4}$에 관하여 최대화한다.

$$
y'\le\max_{r\ge0}2\big(C_\triangle y^{3/4}r^3-\mu r^4\big)
=\frac{27 C_\triangle^4}{128\mu^3}y^3
=\frac{y^3}{2c_\triangle^2}.
$$

최대점은 $r=3 C_\triangle y^{3/4}/(4\mu)$이다. $(y^{-2})'\ge-1/c_\triangle^2$이고 유한 정칙구간의 끝에서 $H^1$ 노름이 균일하게 유계이면 표준 국소 강해로 연장된다. 따라서 $t<S_*$이고 $0\le h<c_\triangle^2/y(t)^2$일 때

$$
S_*>t+h,\qquad
y(t+h)\le\frac{y(t)}{\sqrt{1-hy(t)^2/c_\triangle^2}}.
$$

영해이면 시간 제한이 없다. 기존 $G(t)=t+c_\mu^2/(y(t)+a)^2$의 정의는 그대로 두어도 된다. 이 함수에

$$
G'(t)\ge 1-\left(\frac{81\pi}{512}\right)^2
 \left(\frac{y(t)}{y(t)+a}\right)^3
$$

라는 더 강한 하한이 생긴다. $\tau=S_*<\infty$이면 재시작의 대우와 에너지 등식에서

$$
y(t)\ge\frac{c_\triangle}{\sqrt{\tau-t}},\qquad
E(t)\ge E(t)-E(\tau-)\ge4\mu c_\triangle\sqrt{\tau-t},\qquad 0\le t<\tau .
$$

초기 에너지 상계만 쓴 $T_{\rm crit,new}=(E_+/(4\mu c_\triangle))^2$의 2진 로그는 $45097.53079$와 $45097.53080$ 사이이다. 이 수치만으로는 마지막 시각 $T_{400}$보다 앞서 첫 폭발이 일어나야 한다는 결론을 얻지 못한다. 이후의 시각에서 $E(t)$를 독립적으로 작게 제한할 때 더 강한 배제 검사가 가능하다.

[검산기](interval_triad.py)는 (3)과 복소 행렬의 행렬식, 열흐름 계수, 반지름 적분, 생산 상수와 최대화 항등식을 SymPy로 확인한다. 재시작 상수와 에너지 비용은 Arb 300·600·1200비트로 각각 확인한다. [실행 로그](interval_triad.log)에는 이 유한 계산의 결과를 남겼다.
