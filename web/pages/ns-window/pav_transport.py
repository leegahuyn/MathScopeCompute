"""고정해의 상대에너지와 중간대역 행렬식 잔여항의 상수를 검산한다."""
from flint import arb as A,ctx
from local_check import log

if not __debug__:
    raise RuntimeError("일반 Python이 필요하다.")


def check(bits):
    ctx.prec=bits
    mu=A(2)**-4105
    L=A(2)**4097*A.pi()
    D=A(2)**30
    eps=A(2)**-20
    area=16*D/L
    assert 12+48*D/L+64*(D/L)**2<16
    assert 71**3+3*71*70+70<2**20
    assert A(2).sqrt()+8/D<2
    assert (2+72)*4/D+24/D**2<eps
    assert 72**2+1<80**2 and 27*2**24<2**30
    assert 4+2*80<2**12
    def norm(t):
        t=A(t)
        return (4*area.sqrt()+t*(2**12*area.sqrt()+mu*2**31))*(t*t/4+t*(1+eps)).exp()
    delta=norm(70)
    k,K=A(2)**-20480,A(2)**24000
    assert delta<A(2)**-144 and norm('4.3')<A(2)**-2000
    assert delta+3*k+160/K<A(2)**-143
    assert norm('4.3')+3*k+160/K<A(2)**-1999
    ab=2*2**31*A(2)**-143
    linear=2*2*80*2**31*A(2)**-143
    assert 4*ab<A(2)**-100 and 4*linear<A(2)**-93
    assert 4*80**3*area<A(2)**-100
    assert (4*linear+3*A(2)**-100)/(1-A(2)**-100)<A(2)**-90
    assert (80*4*ab+4*linear+A(2)**-100)/(1-A(2)**-100)<A(2)**-90
    assert 2*eps/A(6).sqrt()+A(2)**-90<A(2)**-18
    u=A(1)/5
    t=A(43)/10
    def cap(t):
        return A(28)/25*(1+(5*t).log()/A(4).log())
    def primitive(t):
        return (t*(t*t+2).sqrt()/2+(t/A(2).sqrt()).asinh())/A(3).sqrt()
    rhs=cap(t)+2*((1+t)/(1+u)).log()
    gap=rhs-(primitive(t)-primitive(u))-(t-u)*A(2)**-18
    both=rhs-((4+t*t)/(4+u*u)).log()/2-70*A(2)**-90
    assert gap>A('.057') and both>5
    assert A(2)**1900*(norm('4.3')+3*k+160/K)<A(2)**-98
    assert A(2)**100*(delta+3*k+160/K)<A(2)**-42
    assert 2*A(2)**-196/(1-A(2)**-100)<A(2)**-194
    assert A(4)/3/A(6).sqrt()*(A('.05')+2**50*(A(2)**-59+5*A(2)**-194))<A('.057')
    print(bits,'비트 log₂ 속도 상대오차 상계 4.3',log(norm('4.3')).str(15),'70',log(delta).str(15))
    print('위반 시 세제곱 필요량 하계',gap.str(16),'두 항 필요량 하계',both.str(16))


if __name__=='__main__':
    for bits in (300,600,1200):
        check(bits)
