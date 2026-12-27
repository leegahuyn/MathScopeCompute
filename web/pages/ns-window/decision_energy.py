"""저주파 에너지 감쇠로 얻는 유한 폭발시각 상계와 도달 시의 R 경계를 검산한다."""
from flint import arb as A, ctx
import sympy as sp
from fractions import Fraction as Q

if not __debug__:
    raise RuntimeError('일반 Python이 필요하다.')


def symbolic():
    z=sp.symbols('z',positive=True)
    for m,ratio in [(0,sp.Rational(2,5)),(2,sp.Rational(2,9)),(4,sp.Rational(49,594))]:
        weight=[1,1,sp.Rational(7,12)][m//2]
        assert 7*weight*sp.integrate((1-z*z)*z**(4+m),(z,0,1))==ratio
    assert sp.integrate(z**2-z**4,(z,0,1))==sp.Rational(2,15)
    assert (1-Q(7,10))**2 > (1-Q(4,5)*Q(7,10))**3
    assert Q(7,30)*Q(71,100)<Q(1,6)
    assert Q(999,1000)**2*(Q(2,9)-Q(49,594*6))>Q(1,5)
    assert 1-Q(43,1000)*Q(7,20)-Q(17,1000)>Q(967,1000)
    assert Q(967,1000)**4*Q(975,1000)>Q(96,100)**4
    assert Q(14,3)*Q(7,30)*Q(3,5)*Q(96,100)*Q(999,1000)*Q(11,12)>Q(9,16)
    assert Q(2,9)*Q(1,10)*(Q(999,1000)*Q(11,12))**2>Q(18,1000)
    assert Q(17,1000)+(Q(43,1000)-Q(4,5)*Q(17,1000))**2/(4*Q(4,5)*Q(43,1000))<Q(25,1000)
    assert Q(975,1000)*Q(18,1000)>Q(17,1000)
    assert Q(7,150)*Q(96,100)*Q(975,1000)>Q(43,1000)
    x,q,b=sp.symbols('x q b',positive=True)
    assert sp.simplify(sp.diff(x**4/(1+q*x),x)-x**3*(4+3*q*x)/(1+q*x)**2)==0
    assert sp.simplify((b+(x-b*b)/(2*b))**2-((x-b*b)/(2*b))**2-x)==0


def cap(v):
    return v+A(1)/10**7-A(17)/1000*(v-2*v**2/5)-A(43)/1000*(v**2/2-A(4)*v**3/15)


def slope(v):
    return 1-(17+43*v)/1000*(1-4*v/5)


def dim_constants():
    pi=A.pi()
    mu=A(2)**-4105
    L=pi*A(2)**4097
    E=(2*L)**3*(1+124/L)
    tau=mu**5/E**2
    T=tau*A(5806688)*10**13568
    k=A(30)/7*(75*pi**2)**(A(2)/5)
    gain=512/(81*pi)
    cstar=(6912*pi**4).sqrt()*gain
    return tau,T,k,cstar,gain


def certify(bits):
    ctx.prec=bits
    tau,T,k,cstar,gain=dim_constants()
    delta=6*tau
    assert 2*(1+10/(A.pi()*A(2)**4097))**3 < A('2.01')
    assert A('2.01') < 6*(A(2)/15).sqrt()
    assert k*delta.root(5)<A(1)/10**7
    assert k**5*delta*10**40<A(1)/1000
    assert cap(A('.70'))<A('.71')
    assert 4*cstar*T.sqrt()>A('.33')
    assert A('0.00000000259')<T<A('0.00000000260')
    times={}
    total=A(0)
    N=10000
    for j in range(7000):
        l=A(j)/N
        r=A(j+1)/N
        m=slope(l).max(slope(r))
        assert m>0
        total+=5*cap(r)**4*m/(k**5*(1-r)**(A(5)/3)*N*T)
        if j+1 in (6500,7000):
            B=(1-r)**(A(5)/3)/(4*cstar*T.sqrt())
            times[j+1]=(total,B)
    assert times[6500][0]<A('.213') and times[7000][0]<A('.371')
    cut=times[6500][0]+times[6500][1]**2
    assert cut<A('.467')
    for n in (4,8):
        s=1-A(2)**(-n)
        assert s/2>cut
        bound=2*times[6500][1]*cstar/(s/2-cut)
        assert (s/2)*bound**2/2**32 < A('4.3')**4
    for n,limit in [(1,71),(2,4),(4,1),(8,A('.22'))]:
        r,end=at_last(n,times,gain)
        assert 0<r<limit and 0<end
    return times,cut,gain


def at_last(n,times,gain):
    h=A(2)**(-n)
    t,B=times[6500 if n in (1,2) else 7000]
    assert 1-h-t>B*B
    factor=2*gain*B*h.sqrt()
    return factor/(1-h-t-B**2),factor/(1-t-B**2)


if __name__=='__main__':
    symbolic()
    print("각도, 반지름, 다항 비교 및 역방향 에너지 부등식 확인")
    for bits in (300,600,1200):
        times,cut,gain=certify(bits)
        print(bits,"비트 유한 첫 폭발의 상계 / T400",cut.str(16))
        for j,(t,B) in times.items():
            print("단계",j,"도달 시각의 상계 / T400",t.str(16),"잔여 시간의 상계 / T400",(B**2).str(16))
        for n in (1,2,4,8):
            rs,rt=at_last(n,times,gain)
            print("n",n,"도달 시 R 상계",rs.str(14),"정칙일 때 (G*−s)/h 하계",(1+1/(1+rt)**2).str(15))
