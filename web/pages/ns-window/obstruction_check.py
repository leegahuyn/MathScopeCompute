"""strain_obstruction.md의 상수와 유리수 항등식을 독립적으로 검산한다."""
from fractions import Fraction as Q
from math import comb
from flint import arb as F, ctx

if not __debug__:
    raise RuntimeError("검증을 위해 -O 없이 실행하세요.")


def rational_checks():
    n = 2048
    # f_n = (1 + cos x)^n 의 원주 평균과 그 두 배 차수의 평균
    def average(m):
        return Q(comb(2*m, m), 2**m)

    assert average(n+1) / average(n) - 1 == Q(n, n+1)
    f2 = average(2*n) / average(n)**2
    df2 = n*n*(2*average(2*n-1) - average(2*n))/average(n)**2
    assert df2 == f2*n*n/(4*n-1)
    assert f2*f2 < 4*n and df2*f2 < (2*n)**2
    assert 20*513*2 < 42000
    assert Q(1,32) - Q(2*3,512) > Q(3,8*24)
    assert Q(1,16) - Q(2*3,512) > Q(3,8*32)
    assert Q(1,32) - Q(2*3,512) > Q(3,8*32)
    assert 64*18000 < 2**21 < 2**97
    assert Q(106**2-1,4)*Q(n,n+1)**2 - Q(16*3*n*6,10**6) > 2800
    assert Q(300**2-4,48) > 1408
    assert Q(2**16,2**24) < Q(1,128)
    assert Q(2*3,512) < Q(1,64)
    return n


def check(bits, n):
    ctx.prec = bits
    two = F(2)
    pi = F.pi()
    mu, L = two**-4105, pi * two**4097
    assert 16*3*16*8**3 < 12**5*pi
    assert F(6).sqrt()/(4*pi) < F(1)/5
    assert two*F(8).sqrt()/(4*pi/3/8**3).sqrt() < 128
    assert F(4*8*8**3)/5 < 3300 and 4**4*F(3).sqrt() < 512
    assert 2*pi/L < 1 and F("0.01").exp() < 2

    def source(t):
        return 70000 + 1600*mu + 4*mu*L*(1+t)**2

    def gamma(t, h):
        root = F(1)/5
        return 42000*L**(-root)*(12*F(t)**(2*root)*F(h)**(3*root)+2*t*L**(-3*root))

    assert source(300) < 10**5
    for t, h in [(300, 1408), (106, 2800), (two**1400, 18000),
                 (1, 18000), (64*18000, 18000)]:
        assert gamma(t, h) < F("0.01")
    old = (1+300*10**5)*F("2816.01").exp()/L
    assert old < F(1)/512
    # g(r) = r/2+1 (0≤r≤1), r/2+1/r (r≥1)
    early = (1+2*10**5)*106*F("2810.01").exp()/L
    assert early < F(1)/10**6
    improved = (F(n)/(n+1))**2 * (106**2-1)/4 - 16*F(8).sqrt()*n*6*early
    assert improved > 2800
    assert pi.sqrt() < 2 and mu*64*18000 < F(1)/2
    assert 64*F(1)/48 > 1 and 64*F(1)/32 > 1
    # a ≥ 2^4129인 열시험의 최대 시간 폭과 초기·비선형 항
    a = two**4129
    assert two**20/(mu*a**2) < a
    assert 2*F(3).sqrt()/pi.sqrt() < 2
    linear = 4*(two**-10 + 2/a + 2*pi/L)
    assert linear < F(1)/128 and two**16/(mu*a) < F(1)/128
    print(f"{bits}비트   기존 오차 상계 {old.str(15)}   강화 오차 계수 {early.str(15)}")
    print(f"           반증 가정하의 적분 하한 {improved.str(15)}   열시험 초기항 상계 {linear.str(15)}")


if __name__ == "__main__":
    degree = rational_checks()
    for prec in (300, 600, 1200):
        check(prec, degree)
    print("유리수 항등식과 모든 상수 부등식 통과. 실제 후기 궤도의 수치 적분은 수행하지 않았다.")
