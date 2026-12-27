"""P_av의 공간 집중 조건, 에너지 장벽, 후기 시간 집합 상계 검산."""
import sympy as sp
from flint import arb as A, ctx
from reach_guard import constants
from reach_late import certify as late_bounds

if not __debug__:
    raise RuntimeError("검산은 최적화 없이 실행한다.")


def symbolic():
    a,b,c,d,e=sp.symbols("a b c d e",real=True)
    X=sp.Matrix([[a,b,c],[b,d,e],[c,e,-a-d]])
    T=sp.trace(X**2)
    assert sp.expand(sp.trace((X**2-sp.eye(3)*T/3)**2)-T**2/6)==0
    x,h=sp.symbols("x h",positive=True)
    # 0<x<1/sqrt(6)에서 x-2x^3 증가. x>h에서 (x-h)^(3/2)/x²의 극대점 4h.
    assert sp.diff(x-2*x**3,x)==1-6*x**2
    ratio=(x-h)**sp.Rational(3,2)/x**2
    assert sp.simplify(sp.diff(ratio,x)-(4*h-x)*(x-h)**sp.Rational(1,2)/(2*x**3))==0
    assert sp.simplify(ratio.subs(x,4*h)-3*sp.sqrt(3)/(16*sp.sqrt(h)))==0
    r,z,t=sp.symbols("r z t",positive=True)
    assert sp.simplify(sp.integrate((r**5-z**5)/(t**5-z**5)/r,(r,z,t))
                       -sp.Rational(1,5)+z**5*sp.log(t/z)/(t**5-z**5))==0
    assert sp.Rational(1,5)+sp.Rational(3,8)*(1-sp.Rational(4,7))<sp.Rational(3,8)
    phi=sp.sin(sp.pi*r/h)/r
    assert sp.simplify(sp.diff(phi,r,2)+2*sp.diff(phi,r)/r+(sp.pi/h)**2*phi)==0
    psi=sp.exp(-r/h)/r
    assert sp.simplify(sp.diff(psi,r,2)+2*sp.diff(psi,r)/r-psi/h**2)==0


def certify(bits):
    ctx.prec=bits
    mu,V,E,_,C,H=constants(bits)
    pi=A.pi()
    K=A(2)**24000
    C1=1/(A(2).root(6)*pi.root(3))
    C2=(2/pi).root(3)**2/A(3).sqrt()
    tail=C1*C2*(H/(3*K)).sqrt()/mu
    theta=A(2)/3
    rho=A(1)/4
    assert tail<A('.076') and tail+theta+rho<1
    u=A(1)/5
    tc=A(2)**620
    Tu=A(2)**A('44981.7')
    T=A(5806688)*10**13568
    eps=A(2)**-32
    gap=A(1)/20
    Y=V*(1+u*u/4+A(2)**-2018)
    B=A(28)/25
    assert A(4)/5*A(4).log()<B
    early=Y*((1+tc)/(1+u))**4*(2*(B*(1+(5*tc).log()/A(4).log())+gap)+4*eps).exp()/H
    late=5*E*rho.root(3)*(2*(B+gap)+4*eps).exp()/(2*mu*tc*(1-A(4)**-5)*H)
    assert early<A('.453') and late<A('.992')
    norm=theta/C2**2
    mass=A(27)/2*A(16)/(3*A(3).sqrt())/A(2).sqrt()*norm*norm.sqrt()
    assert norm>A('3.6519') and mass>205
    cost=4*gap*theta**3
    assert cost>A('.05925')
    # C_delta는 점성을 포함하지 않는 삼중곱 상수.
    C_delta=A(3).sqrt()/(32*pi.sqrt())
    assert (27*C_delta**4/(128*mu**3)-1/(2*C**2)).contains(0)
    D=3*Tu/4
    budget=B+(Tu/tc).log()/2
    eta=A('0.9999')
    total=(Tu+E*D.sqrt()/(2*mu*C*eta**2))/T
    assert -(1-eta).log()<10 and budget>15000
    assert total*2**54<A('1.013')
    state=late_bounds(bits)
    assert state['j']==1330 and 2*state['B']<1 and state['cut']<A('.441130034')
    def post(t):
        z=t-D/T
        assert z>A('.441130034')
        arg=(D/T).root(4)/(z-A('.441130034')).sqrt()
        assert 0<arg<1
        return -(1-arg).log()
    very_late=post(A('.441131'))
    half=post(A('.5'))
    assert very_late<A(2)**-18 and half<A(2)**-26
    return {'고주파 계수':tail,'초기 장벽비':early,'후기 장벽비':late,
            '국소 노름 계수':norm,'공간 질량 계수':mass,'시간 비용 계수':cost,
            '후기 허용량':budget,'예외 길이 / T400 × 2^54':total*2**54,
            '0.441131 이후 적분 상계':very_late,'0.5 이후 적분 상계':half}


if __name__=='__main__':
    symbolic()
    print("행렬 항등식, 행렬식과 질량 비교, 시간 가중치 및 국소화 함수 대조 통과")
    old=None
    for bits in (300,600,1200):
        new=certify(bits)
        print(bits,"비트")
        for key,value in new.items():
            print(key,value.str(16))
        if old is not None:
            assert old.keys()==new.keys() and all(old[k].overlaps(new[k]) for k in new)
            print("앞선 정밀도와 구간 중첩",len(new),"건")
        old=new
