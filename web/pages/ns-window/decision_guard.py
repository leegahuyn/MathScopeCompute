"""기존 G 판정에 상대좌표, 증거의 수치 일관성 검사, 개선된 재시작 상수를 적용한다."""
from dataclasses import replace
from flint import arb as A, ctx
from post20_interval import Evidence, Decision, OPEN, REG, BLOW, PASS, UNKNOWN

if not __debug__:
    raise RuntimeError('일반 Python이 필요하다.')


def checked(s,h,mu,E,c,ev,*,gain=None,relative_lo=None,relative_hi=None):
    """G는 원래 c를 사용한다. relative_lo, hi는 (G*−s)/h 자체의 인증된 경계이다."""
    gain=A(1) if gain is None else gain
    for v in [s,h,E,mu,c,gain,ev.through,ev.y_through,ev.y_min,ev.y_max,
              ev.loss_max,ev.clock_lo,ev.clock_hi]:
        if v is not None and not (v.is_finite() and v>=0):
            raise ValueError('음수, 부정확한 부호, 무한대 또는 NaN')
    for v in (ev.production_ratio,relative_lo,relative_hi):
        if v is not None and not v.is_finite():
            raise ValueError('비유한 경계')
    if not (s>0 and h>0 and mu>0 and E>0 and c>0 and gain>=1):
        raise ValueError('양의 상수 및 1 이상인 재시작 개선 배수가 필요하다')
    u,Y=ev.through,ev.y_through
    d=A(0) if s is u else s-u
    a=c/h.sqrt()
    C=c*gain
    reached=d<=0 or d*Y**2<C**2
    reg=(d+h)*Y**2<C**2 or 4*mu*C*u.sqrt()>=E
    lower=(ev.clock_lo-s)/h if ev.clock_lo is not None else -s/h
    upper=(ev.clock_hi-s)/h if ev.clock_hi is not None else A(2)
    if relative_lo is not None:
        lower=lower.max(relative_lo)
    if relative_hi is not None:
        upper=upper.min(relative_hi)
    if d+h>=0:
        lower=lower.max((c**2/(Y+a)**2-d)/h)
    if lower>upper or lower>2 or upper*h+s<=0:
        raise ValueError('시간 경계가 충돌')
    reached=reached or lower>0
    if reached and upper<=0:
        raise ValueError('도달과 미도달 경계가 충돌')
    reg=reg or lower>1
    blast=reached and upper<=1
    r=UNKNOWN
    reason='TIME_BOUND' if reg or blast else 'NO_ENTRY_BOUND'
    if reached:
        lo,hi=ev.y_min, ev.y_max
        if d>=0 and d*Y**2<C**2:
            propagated=Y/(1-d*(Y/C)**2).sqrt()
            hi=propagated if hi is None else hi.min(propagated)
        if lo is not None and hi is not None and lo>hi:
            raise ValueError('재시작 상계와 y(s) 하계가 충돌')
        if lo is not None and lo>=a:
            r='NO'
        if hi is not None and hi<a:
            r='YES'
        if ev.loss_max is not None:
            # y(s)≥c/√h 에 필요한 에너지 비용. 차를 유리화해 소거를 피한다.
            cost=4*mu*C*s/((s+gain**2*h).sqrt()+gain*h.sqrt())
            if ev.loss_max<cost:
                if r=='NO':
                    raise ValueError('R의 하한과 소산 상계가 충돌')
                r='YES'
        if r=='YES' or (hi is not None and hi<gain*a):
            reg,reason=True,'RESTART'
        if 4*mu*C*s.sqrt()>=E:
            reg,reason=True,'ENERGY_EXCLUSION'
        if lo is not None and lo>=E/(4*mu*h) and ev.production_ratio is not None and ev.production_ratio>=2:
            blast,reason=True,'PRODUCTION'
        if not (reg or blast):
            reason='BOUND_INCONCLUSIVE'
    if reg and (blast or upper<=1):
        raise ValueError('정칙성과 폭발 경계가 충돌')
    if reg:
        return Decision(PASS,PASS,UNKNOWN,r,REG,reason)
    if blast:
        return Decision(PASS,UNKNOWN,PASS,'NO',BLOW,reason)
    if upper<=0:
        return Decision('NO','NO','NO',UNKNOWN,OPEN,'STOPPED_BY_START')
    return Decision(PASS if reached else UNKNOWN,UNKNOWN,UNKNOWN,r,OPEN,reason)


def selftest():
    for bits in (300,600,1200):
        ctx.prec=bits
        s,h=A(1),A(2)**-100000
        def test(ev,**args):
            return checked(s,h,A(1),A(16),A(1),ev,**args)
        u=Evidence(s,A(2)**50002)
        assert test(u,relative_hi=A(1)).status==BLOW
        assert test(u,relative_lo=A('1.5')).status==REG
        assert test(u).status==OPEN
        before=Evidence(A(0),A(16))
        assert test(before,relative_hi=A(0)).reason=='STOPPED_BY_START'
        assert test(before,relative_lo=A('.5'),relative_hi=A(1)).status==BLOW
        assert test(before,relative_lo=A(0),relative_hi=A(1)).status==OPEN
        for bad in (replace(u,y_max=A(-1)),replace(u,loss_max=A(-1)),replace(u,y_min=A(2)**50004)):
            try:
                test(bad)
            except ValueError:
                continue
            raise AssertionError('잘못된 입력을 거부하지 않았다')
        print(bits,'비트 h=2^(-100000) 양방향 및 미도달 경계 시험과 잘못된 증거 거부 통과')


if __name__=='__main__':
    selftest()
