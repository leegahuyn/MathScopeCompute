"""초기 연장 검토용 항등식의 독립 기호 계산."""
import sympy as s
x,y,z,e1,e2,e3,a,b,c,d,f=s.symbols('x y z e1 e2 e3 a b c d f',real=True)
r=s.Symbol('r',positive=True)
v=s.Matrix([x,y,z])
e=s.Matrix([e1,e2,e3])
Q=s.Matrix([[a,b,c],[b,d,f],[c,f,-a-d]])
I=s.eye(3)
G=s.exp(-v.dot(v)/2)
H=s.hessian(G,tuple(v))
H3=-sum((H.diff(t)*k for t,k in zip(v,e)),s.zeros(3,3))/G
H4=s.hessian((Q*H).trace(),tuple(v))/G
p3=v.dot(e)*(v*v.T-I)-e*v.T-v*e.T
p4=v.dot(Q*v)*(v*v.T-I)-2*((Q*v)*v.T+v*(Q*v).T)+2*Q
assert (H3-p3).applyfunc(s.simplify)==s.zeros(3,3)
assert (H4-p4).applyfunc(s.simplify)==s.zeros(3,3)
def avg(P):
    R=s.S.Zero
    for ((i,j,k),coef) in s.Poly(P,x,y,z).terms():
        if (i|j|k)%2:continue
        R+=coef*s.factorial2(i-1)*s.factorial2(j-1)*s.factorial2(k-1)*r**(i+j+k)/s.factorial2(i+j+k+1)
    return R
assert s.expand(avg((p3**2).trace())-e.dot(e)*(r**6-6*r**4+15*r**2)/3)==0
assert s.expand(avg((p4**2).trace())-(Q**2).trace()*(2*r**8-20*r**6+86*r**4-80*r**2+60)/15)==0
O=s.Matrix([[0,-z,y],[z,0,-x],[-y,x,0]])
for L in [Q,O]:
    assert s.expand(((L**2-I*(L**2).trace()/3)**2).trace()-(L**2).trace()**2/6)==0
B=Q+O
assert s.expand((B*B.T+B.T*B)-2*(Q**2-O**2))==s.zeros(3)
print('가우스 3·4계 미분, 방향 평균 다항식, 행렬 노름 항등식 확인')

# 역 엔스트로피 함수, 생산항 검사, 스칼라 모형의 항등식
if not __debug__:
    raise RuntimeError("검산에는 assert가 필요합니다.")
t,h,a,mu,E,Y,Z,c,A=s.symbols('t h a mu E Y Z c A',positive=True)
Gp=1+s.diff(c**2/(Y+a)**2,Y)*2*(A-mu*Z)
assert s.factor(Gp-(1-4*c**2*(A-mu*Z)/(Y+a)**3))==0
assert s.factor(Gp.subs(A,mu*Z+Y**3/(4*c**2))-(1-Y**3/(Y+a)**3))==0
assert s.expand(E*2*(2*mu*Z-mu*Z)-2*mu*Y**2-2*mu*(E*Z-Y**2))==0
C=1/(3*s.sqrt(6)*s.pi)
CM2=6912*s.pi**4*mu**3
Z0=3*Y**3/(4*mu*CM2)
assert s.simplify(C*(Y*Z0)**s.Rational(3,4)-mu*Z0-Y**3/(4*CM2))==0
print("재시작 시간의 미분, 폭발 충분조건 및 스칼라 제약의 등식 확인")
