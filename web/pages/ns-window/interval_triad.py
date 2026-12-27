"""푸리에 삼중곱, 열흐름, 가중 횔더 및 강화한 재시작 상수를 검산한다."""
import sympy as s
from flint import arb as F, ctx

if not __debug__:
    raise RuntimeError("이 검산은 assert를 사용합니다. -O 없이 실행하세요.")


def symbolic():
    # 세 평면 방향과 세 복소 편극을 기호로 둔다. 대각합에는 켤레를 취하지 않는다.
    t = s.symbols('t0:3', real=True)
    a, b = s.symbols('a0:3'), s.symbols('b0:3')
    v = s.Matrix([0, 0, 1])
    matrices = []
    for j in range(3):
        n = s.Matrix([s.cos(t[j]), s.sin(t[j]), 0])
        p = s.Matrix([-s.sin(t[j]), s.cos(t[j]), 0])
        e = a[j]*p+b[j]*v
        matrices.append(n*e.T+e*n.T)
    tr = s.expand((matrices[0]*matrices[1]*matrices[2]).trace())
    target = sum(s.sin(sum(t)-3*t[j])*a[j]*b[(j+1)%3]*b[(j+2)%3] for j in range(3))
    assert s.expand((tr-target).rewrite(s.exp)) == 0
    # I-M* M의 행렬식. |a1|²=1-x, |b1|²=x이다.
    B, C, x = s.symbols('B C x', real=True)
    s1,s2,s3 = s.symbols('s1 s2 s3', real=True)
    m = s.Matrix([[0,s2*b[0]],[s3*b[0],s1*a[0]]])
    gram_det = s.expand((s.eye(2)-m.H*m).det())
    expected = ((1-s2**2*b[0]*s.conjugate(b[0]))*(1-s3**2*b[0]*s.conjugate(b[0]))
                -s1**2*a[0]*s.conjugate(a[0]))
    assert s.expand(gram_det-expected)==0
    det = (1-x*s.sin(B)**2)*(1-x*s.sin(C)**2) - (1-x)*s.sin(B+C)**2
    square = (s.cos(B+C)+x*s.sin(B)*s.sin(C))**2
    assert s.expand((det-square).rewrite(s.exp)) == 0
    # 6차원 적분의 한 좌표에서 미분 방향 및 열흐름 적분인자 확인
    z = s.Matrix([[1,0],[0,1],[-1,-1]])
    dirs = s.Matrix([[1,-s.Rational(1,2)],[-s.Rational(1,2),1],
                     [-s.Rational(1,2),-s.Rational(1,2)]])
    q = s.Rational(2,3)
    M = z*dirs.T
    assert M == (3*s.eye(3)-s.ones(3))/2
    assert q*(s.eye(3)-q*M) == s.Rational(2,9)*s.ones(3)
    assert (z.T*z).det() == 3
    assert s.simplify((6*s.pi/s.sqrt(3))**3/(4*s.pi)**3 - (s.sqrt(3)/2)**3) == 0
    # 반지름 적분, 푸리에 정규화, 엔스트로피의 인자
    r = s.Symbol('r', positive=True)
    assert s.integrate(4*s.pi*r**2/(1+r*r)**3, (r, 0, s.oo)) == s.pi**2/4
    coeff = (s.Rational(4,3)*(2*s.pi)**(-s.Rational(3,2)) *
             (1/(2*s.sqrt(2)))*(s.sqrt(3)/2)**3*(s.pi/2))
    assert s.simplify(coeff - s.sqrt(3)/(32*s.sqrt(s.pi))) == 0
    mu,y = s.symbols('mu y', positive=True)
    opt = 3*coeff*y**s.Rational(3,4)/(4*mu)
    poly = 2*(coeff*y**s.Rational(3,4)*r**3 - mu*r**4)
    assert s.simplify(s.diff(poly,r).subs(r, opt)) == 0
    c2 = 2**26*s.pi**2*mu**3/243
    assert s.simplify(poly.subs(r, opt)-y**3/(2*c2)) == 0
    assert s.simplify(c2/(6912*s.pi**4*mu**3) - (512/(81*s.pi))**2) == 0
    print("삼중곱·복소 행렬식·열흐름·반지름 적분·재시작 항등식 검산 통과")


def constants(bits):
    ctx.prec = bits
    pi = F.pi()
    mu = F(2)**-4105
    L = pi*F(2)**4097
    Eplus = (2*L)**3*(1+124/L)
    T = F(5806688)*10**13568
    c = (6912*pi**4*mu**3).sqrt()
    cnew = (F(2)**26*pi**2*mu**3/243).sqrt()
    gain = cnew/c
    assert gain.overlaps(512/(81*pi)) and F('2.01203') < gain < F('2.01204')
    C = F(3).sqrt()/(32*pi.sqrt())
    assert F('0.03053') < C < F('0.03054')
    assert (64*mu**3/(27*C**4)).overlaps(cnew**2)
    crit = (Eplus/(4*mu*cnew))**2
    assert T < crit and F('45097.53079')<crit.log()/F.const_log2()<F('45097.53080')
    test = 4*mu*cnew*(T/2).sqrt()/Eplus
    assert F('0.238') < test < F('0.239')
    print(f"{bits}비트   C = {C.str(18)}   c_new/c = {gain.str(18)}")
    print(f"   log₂ T_crit,new = {(crit.log()/F.const_log2()).str(18)}")
    print(f"   4 μ c_new √(T_400/2) / E_+ = {test.str(18)}")


if __name__ == '__main__':
    symbolic()
    for bits in (300, 600, 1200):
        constants(bits)
