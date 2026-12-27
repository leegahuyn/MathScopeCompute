"""중간 주파수에 관한 서면 추정의 수치 상수. 해의 미지량을 대입하지 않는다."""
from flint import arb as F, ctx
from local_check import enc, log


def bounds(bits):
    ctx.prec=bits
    pi=F.pi()
    mu=F(2)**-4105
    L=pi*F(2)**4097
    V=(2*L)**3
    E=V*(1+124/L)
    k,K=F(2)**-20480,F(2)**24000
    H=F(2)**15600
    T=F(2)**F('44981.7')
    t,I=F(1)/20,F(1)/2
    rho=F(99)/100
    eps=F(2)**-32
    assert (K**3*T*E/(90*pi**2*mu)).sqrt()<F(2)**66688
    assert (H/(2*K)).sqrt()<(1-rho)*mu
    low=(k**3*t*E/(90*pi**2*mu)).sqrt()
    tail=(t*4*V*(6*I).exp()/(4*pi**2*mu*K)).sqrt()
    assert low+tail<F(2)**-3700
    assert F(13)/8*(F('4.58')/2).exp()<17
    G=((3000+2*(3*I).exp())*24000*t*I.exp()/L.sqrt()).sqrt()
    assert G<F(2)**-1013
    assert (2353+128)*G+128**2*(31/L).sqrt()<F(2)**-1000
    assert G+128*(31/L).sqrt()+k*((1+124/L)/2).sqrt()+2*(3*I).exp()/K<F(2)**-1013
    assert 2*2353*F(2)**-1013<F(2)**-1000
    # (D), (W) 및 부호를 살린 조건 (P)의 함의
    tau=F(2)**810
    J=5*(2+2*eps).exp()*rho**99/(2*(1-F(2)**-320))
    assert E*(26+2*eps).exp()*(1+tau)**4<H
    assert E*J/(mu*tau)<H
    assert 2*(1+T).log()+704+eps<2**16
    assert tau*F(2)**(-64*13)<F(1)/32 and T*F(2)**(-64*704)<F(1)/32
    A=2/mu*(1+4*V*(tau+T)**2).log()+81*H*E/(2*mu**5)
    GZ=1+(tau*E/2+E/(4*mu)+2*tau*H*2**16)/(rho*mu)
    assert A<F(2)**48430 and GZ<F(2)**20533
    assert 2/(15*pi**2).sqrt()*(F(2)**(48430+2*20533)/tau)**(F(1)/4)<F(2)**22170
    barrier=F(2)**15775
    cut=F(2)**634
    assert 2*(barrier/(2*K)).sqrt()<(1-rho)*mu
    assert cut/4**320<t
    assert E*(640+4*eps).exp()*(1+cut)**4<barrier
    signed=5*(2+4*eps).exp()*rho**99/(2*(1-F(4)**-5))
    assert E*signed/(mu*cut)<barrier
    return {'log2_early_band_error':enc(log(low+tail)),
            'log2_early_gradient_error':enc(log(G)),
            'log2_conditional_A3':enc(log(A)),
            'log2_conditional_GZ':enc(log(GZ))}


def implications(bmax):
    rho=F(99)/100
    eps=F(2)**-32
    d=5*(1+2*eps).exp()*rho**99/2
    w=d*F(1).exp()/(1-F(2)**-320)
    signed=d*(1+2*eps).exp()/(1-F(4)**-5)
    assert bmax*d<F('.307') and bmax*w<F('.833') and bmax*signed<F('.834')
    return {'max_R_if_D_refined':enc(bmax*d),'max_R_if_W':enc(bmax*w),
            'max_R_if_P':enc(bmax*signed)}


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('최적화 옵션 없이 실행하세요.')
    cases=[bounds(p) for p in (300,600,1200)]
    assert cases[0]==cases[1]==cases[2]
    print('중간대역 상수 300·600·1200비트 검산 통과', cases[0])
