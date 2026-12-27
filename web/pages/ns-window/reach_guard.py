"""고정 문제의 도달·첫 폭발 검사와 시간 분할 인증. 증거의 정의는 reach.md 참고."""
from flint import arb as A, ctx
from decision_guard import checked, Evidence, OPEN, REG, BLOW, UNKNOWN
from post20_interval import Decision, PASS
from local_check import log

if not __debug__:
    raise RuntimeError('최적화 없이 실행해야 합니다.')


def constants(bits):
    ctx.prec=bits
    mu=A(2)**-4105
    L=A.pi()*A(2)**4097
    V=(2*L)**3
    E=V*(1+124/L)
    c=(6912*A.pi()**4*mu**3).sqrt()
    C=(2**26*A.pi()**2*mu**3/243).sqrt()
    H=A(2)**15788
    return mu,V,E,c,C,H


def budget(t):
    """이 값은 허용량이다. 실제 p_m 적분의 상계가 아니다."""
    assert t>A(1)/5
    base=A(28)/25
    if t < A(2)**620:
        return base*(1+(5*t).log()/A(4).log())
    if t >= A(2)**620:
        return base+(t.min(A(2)**A('44981.7'))/A(2)**620).log()/2
    raise ValueError('시간 분기 경계를 분리해야 한다')


def mesh(h,mu,E):
    d=A(43)/10
    q=A(2)**64*E**2/(2*d**4*mu**5*h)
    m=max(0,int(log(q).floor().unique_fmpz())+1)
    assert A(2)**m>q and (m==0 or A(2)**(m-1)<=q)
    step=h*A(2)**(-m)
    limit=d**2*(mu**3/(2*step)).sqrt()
    assert E/(2*mu*step*limit)<A(2)**(m-32)
    return m


def assess(s,h,ev,pars,stop,*,averaged_until=None,weighted_lower=None,theta=2):
    """averaged_until은 처음부터 해당 시각까지 P_av 증명이 있는 경우에만 준다.
    weighted_lower는 S_*>T 가정하에 reach.md의 가중 생산 적분에 대한 하계이다.
    stop은 유한한 첫 폭발에 한해서만 적용할 수 있는 절대시각 상계이다.
    """
    mu,V,E,c,C,H=pars
    old=checked(s,h,mu,E,c,ev,gain=C/c)
    theta=A(theta)
    if not (theta.is_finite() and theta>=1 and stop.is_finite() and stop>0):
        raise ValueError('생산 인자와 유한 폭발 상계 확인 필요')
    if weighted_lower is not None and not weighted_lower.is_finite():
        raise ValueError('생산 하계는 유한해야 한다')
    reached=old.entry_test==PASS
    reg=old.status==REG
    blast=old.status==BLOW
    reason=old.reason
    if averaged_until is not None:
        at_end=isinstance(averaged_until,str) and averaged_until=='T'
        if not at_end and not (averaged_until.is_finite() and averaged_until>A(1)/5):
            raise ValueError('연속 확인 범위 오류')
        gap=-h if at_end else A(0) if averaged_until is s else s-averaged_until
        if gap<(C/H)**2:
            reached=True
            if gap<=0 and ev.y_min is not None and ev.y_min>=H:
                raise ValueError('시작점 하계가 장벽과 충돌')
            if at_end or gap+h<(C/H)**2:
                reg=True
                reason='AVERAGED_RESTART'
            elif not (reg or blast):
                reason='AVERAGED_ENTRY'
    if reached and (old.entry_test=='NO' or (ev.clock_hi is not None and ev.clock_hi<=s)):
        raise ValueError('시작점 도달 증거 충돌')
    if reached and not reg and not blast and ev.y_max is not None and h*ev.y_max**2<C**2:
        reg,reason=True,'ENTRY_RESTART'
    if reached and stop<=s:
        reg,reason=True,'LATE_GLOBAL'
    if reached and weighted_lower is not None and ev.y_min is not None:
        if ev.y_min>0 and (2*theta*mu*h*ev.y_min/E).log()+2*weighted_lower>=0:
            blast,reason=True,'WEIGHTED_PRODUCTION'
    if reg and (blast or (ev.clock_hi is not None and ev.clock_hi<=s+h)):
        raise ValueError('정칙성과 폭발 증거 충돌')
    if blast:
        return Decision(PASS,UNKNOWN,PASS,'NO',BLOW,reason)
    if reg:
        return Decision(PASS,PASS,UNKNOWN,old.actual_R_lt_1,REG,reason)
    return Decision(PASS if reached else old.entry_test,old.regular_test,old.blowup_test,
                    old.actual_R_lt_1,OPEN,reason)


def validate(bits):
    mu,V,E,c,C,H=pars=constants(bits)
    k,K=A(2)**-20480,A(2)**24000
    rho=A(1)/4
    assert 2*(H/(2*K)).sqrt()<(1-rho)*mu
    u=A(1)/5
    Y=V*(1+u*u/4+A(2)**-2018)
    tc=A(2)**620
    cap=A(28)/25*(1+(5*tc).log()/A(4).log())
    eps=A(2)**-32
    assert (k**3*A(2)**A('44981.7')*E/(90*A.pi()**2*mu)).sqrt()<eps
    early=Y*((1+tc)/(1+u))**4*(2*cap+4*eps).exp()/H
    late=5*E*(2*A(28)/25+4*eps).exp()*rho.root(3)/(2*mu*tc*(1-A(4)**-5)*H)
    assert early<1 and late<1
    print(bits,'비트 장벽 대비 조기·후기 비율 상계',early.str(14),late.str(14),'log2 재시작',log((C/H)**2).str(16))
    # 아래는 함수를 검증하는 가상 증거다. 실제 해의 표에 포함하지 않는다.
    s=A(2)**99
    stop=A(2)**45091
    ev=Evidence(u,Y)
    ntest=0
    for n in [0,100,43000,43869,43870,50000,100000]:
        h=A(2)**(-n)
        d=assess(s,h,ev,pars,stop,averaged_until=s)
        assert d.entry_test==PASS and (d.status==REG)==(h<(C/H)**2)
        assert assess(s,h,ev,pars,stop).status==OPEN
        for theta in [1,2,3,16]:
            for w in [-1,0,1]:
                thr=E*(-2*A(w)).exp()/(2*theta*mu*h)
                for f in [A(1)/2,A(2)]:
                    y=f*thr
                    wEv=Evidence(s,y,y_min=y)
                    out=assess(s,h,wEv,pars,stop,weighted_lower=A(w),theta=theta)
                    assert (out.status==BLOW)==(f>1)
                    assert assess(s,h,wEv,pars,stop).status==OPEN
                    assert assess(s,h,Evidence(u,Y,y_min=y),pars,stop,weighted_lower=A(w),theta=theta).status==OPEN
                    ntest+=3
    high=E/mu
    for kw in [dict(theta=0),dict(weighted_lower=A('nan')),dict(weighted_lower=A(1),averaged_until=s)]:
        try:
            assess(s,A(2)**-50000,Evidence(s,high*A(2)**50000,y_min=high*A(2)**50000),pars,stop,**kw)
        except ValueError:
            continue
        raise AssertionError('모순을 허용함')
    print('가상 누적 생산 검사',ntest,'건, 장벽 연결·미도달·모순 거부 통과')


if __name__=='__main__':
    for bits in (300,600,1200):
        validate(bits)
