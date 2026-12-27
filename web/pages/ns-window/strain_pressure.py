"""초기 강해의 1/20 연장. 적분은 감소함수의 오른끝 합으로 하한을 구한다."""
from fractions import Fraction
from flint import arb, ctx
import sympy as sym

if not __debug__:
    raise RuntimeError("최적화 옵션 없이 검산해야 합니다.")


def algebra():
    a,b,c,d,e,x,y,z = sym.symbols("a b c d e x y z")
    S = sym.Matrix([[a,b,c],[b,d,e],[c,e,-a-d]])
    w = sym.Matrix([x,y,z])
    O = sym.Matrix([[0,-z,y],[z,0,-x],[-y,x,0]])
    A = S+O
    assert sym.expand((A.T*A*A).trace()-(S**3).trace()+w.dot(S*w))==0
    assert sym.expand((S**3).trace()-3*S.det())==0
    assert sym.expand(6*S.det()**2*9-(S*S).trace()**3).subs({b:0,c:0,e:0}).expand() == (
        -2*(a-d)**2*(2*a+d)**2*(a+2*d)**2).expand()
    assert Fraction(3,10)<Fraction(548,1000)**2


def check(bits):
    ctx.prec=bits
    F=arb
    pi=F.pi()
    c=F('0.548')
    C2=1/F(2).sqrt()
    C4=(F(3)/2).sqrt()
    G=(8/pi)**(F(1)/4)
    d0=F(13)/8
    a,b=F('0.306'),F('6.7')
    B=F('10.78')
    m,k=F('4.58'),F(25)
    lin=(k+m/2)*2/3
    assert F(2).sqrt()+F(10).sqrt()<m
    assert F(5)/2+8*G*(1+C4)<k
    assert B<lin and a**4 < b*(10/d0)**4
    base=1/F(6).sqrt()+8*G*C2*a+c*(b/a**4).log()+3*C4/b+4*c*(10/d0).log()
    assert base<F('10.765')<B
    def f(u):
        return lin*u+(B-lin)*(-(-6*c*u).expm1())/(6*c)
    # Δu=1/20000, 감쇠 적분의 유리수 분할점
    total=F(0)
    for j in range(1,10001):
        u=F(j)/20000
        fu=f(u)
        total+=(-fu).exp()/(20000*d0)
        if j in (1600,1800,8000,10000):
            if j==1600:
                assert total>F(1)/32 and d0*fu.exp()<F('4.14')
                assert d0*(m*u).exp()<4
            if j==1800:
                assert (1-(-B*u).exp())/(B*d0)<F('0.03545')
                assert F('1.9')<d0*fu.exp()/F(6).sqrt()
                assert F('.31')/F(6).sqrt()-F('1.9')*(F('.05')-F('.03545'))+F(2)**-3700<F('.099')
                assert total>F(1)/29 and total+1/(20000*d0)<F(1)/25
                assert d0*fu.exp()<F('4.69') and F('4.69')/F(6).sqrt()<F(50)/26
            if j==8000:
                assert total>F('0.050041') and d0*fu.exp()<452
            if j==10000:
                assert total>F(1)/20 and d0*fu.exp()<2353
            print(f'{bits}비트  z={j}/20000  시간 하한의 구간 {total.str(18)}  기울기 포락선 {str((d0*fu.exp()).str(15))}')
    # 연장 구간에서 실제 해와 절단 전단의 정규화 엔스트로피 오차
    L=pi*F(2)**4097
    mu=F(2)**-4105
    V=(2*L)**3
    t=F(1)/20
    assert 12+32*128+mu*2048 < 4200
    assert 4200*F(31).sqrt()+mu*2048*L.sqrt()<24000
    err=(3000+2*F("1.5").exp())*24000*t*F("0.5").exp()/L.sqrt()+128**2*31/L
    assert err<F(2)**-2020
    for n in (36889,36890):
        h=t*F(2)**-n
        R=V*h.sqrt()*(1+(t-h)**2/4+F(0,F(2)**-2020))/(6912*pi**4*mu**3).sqrt()
        lo,hi=(('1.08221694','1.08221695') if n==36889 else ('0.76524293','0.76524295'))
        assert F(lo)<R<F(hi)
        print(f"T=1/20, n={n}, R ∈ [{lo}, {hi}]")
    print('초기 계수' ,base.str(15),' < 10.78')


if __name__=='__main__':
    algebra()
    for prec in (300,600,1200):
        check(prec)
