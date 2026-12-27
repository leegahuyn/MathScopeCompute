"""실제 해의 증명된 시간 상자에서 P_av를 검사한다. pav.md 참고."""
from dataclasses import dataclass
from fractions import Fraction as Q
from flint import arb as A,ctx
from reach_guard import (constants,assess,budget,Evidence,Decision,PASS,UNKNOWN,REG,BLOW,OPEN)

if not __debug__:
    raise RuntimeError("검산에는 일반 모드가 필요하다.")

START=Q(1,5)
SWITCH=Q(2**620)
LIMIT=Q(8*2**44981,5)


def ball(q):
    return A(q.numerator)/q.denominator


@dataclass(frozen=True)
class Box:
    start: Q
    end: Q
    # 정칙 부분 전체에서 p_m(v) - 2/(1+v)에 대해 입증한 점별 상계
    excess_hi: A


def weight(t,l,r):
    """t<=LIMIT, a=t/4. [l,r]에서 (v^5−a^5)/(t^5−a^5)의 적분."""
    assert SWITCH<=t<=LIMIT and l<r<=t
    a=t/4
    l=max(l,a)
    if r<=l:
        return A(0)
    q=((r**6-l**6)/6-a**5*(r-l))/(t**5-a**5)
    assert 0<q<=r-l
    return ball(q)


def verify(boxes):
    """빠진 시각, 분기 경계의 누락, 커버되지 않은 시간을 허용하지 않는다.
    첫 미확인 상자의 왼쪽까지만 인증한다. 초과 상계 하나로 위반을 단정하지 않는다.
    """
    seen=[]
    last=START
    acc=A(0)
    for b in boxes:
        if not (isinstance(b.start,Q) and isinstance(b.end,Q) and b.start==last and
                last<b.end<=LIMIT and not (last<SWITCH<b.end) and b.excess_hi.is_finite()):
            raise ValueError('유리수 시각, 분기점 분할, 연속 덮개, 유한한 상계가 필요하다')
        step=b.excess_hi*ball(b.end-b.start)
        if last<SWITCH:
            cap=A(28)/25*(1+(5*ball(last)).log()/A(4).log())
            upper=acc+step.max(A(0))
        else:
            cap=budget(ball(last))
            upper=step.max(A(0))
            for c in seen:
                upper+=c.excess_hi.max(A(0))*weight(last,c.start,c.end)
                upper+=c.excess_hi.min(A(0))*weight(b.end,c.start,c.end)
        if not upper<=cap:
            return last
        seen.append(b)
        if b.end==SWITCH:
            # t_c에서는 새로운 우변이 불연속적으로 작아질 수 있다.
            edge=sum(c.excess_hi*weight(SWITCH,c.start,c.end) for c in seen)
            if not edge<=budget(ball(SWITCH)):
                return last
        last=b.end
        acc+=step
    return last


def prefix(through):
    t=Q(through)
    if not Q('0.23')<=t<=Q('0.2364'):
        raise ValueError('초기 시간의 직접 증명 범위 밖이다')
    # reach_early 및 pav_early의 증명에서 가져온 전 구간 포괄값.
    nodes=[START,Q(23,100)]
    if t>nodes[-1]:
        nodes.append(t)
    boxes=[]
    for a,b in zip(nodes,nodes[1:]):
        v=ball(b)
        error=A(2)**-1000
        rate=v/(4+v*v)+error-2/(1+v)
        assert rate<0
        boxes.append(Box(a,b,rate))
    assert verify(boxes)==t
    z=ball(t)
    D=((4+z*z)/(4+ball(START)**2)).log()/2-2*((1+z)/(1+ball(START))).log()
    upper=D+(z-ball(START))*A(2)**-1000
    assert upper<A('-.047')
    return z,upper


def test_window(s,h,ev,pars,stop,*,until=None,production_lo=None,
                growth_lower=None,prefix_growth=None):
    """입력은 이미 증명된 경계여야 한다. 증명 없는 숫자를 대입하면 인증이 아니다.
    growth_lower는 S_*>T를 가정한 J의 구간 평균 하계,
    prefix_growth는 모든 정칙 부분 초기구간에서 ∫J/h 의 공통 상계.
    """
    base=assess(s,h,ev,pars,stop,averaged_until=until,weighted_lower=production_lo)
    mu,V,E,c,C,H=pars
    for a in [growth_lower,prefix_growth]:
        if a is not None and not a.is_finite():
            raise ValueError('유한 성장 경계 필요')
    if prefix_growth is not None and prefix_growth<0:
        raise ValueError('길이 0인 구간이 누락된 상계')
    if base.entry_test!=PASS:
        return base
    reg=base.status==REG
    blast=base.status==BLOW
    if ev.y_max is not None and prefix_growth is not None:
        reg=reg or prefix_growth*h*ev.y_max**2<C**2
    if ev.y_min is not None and growth_lower is not None and growth_lower>0:
        blast=blast or growth_lower*h*ev.y_min**2>=C**2
    if reg and (blast or (ev.clock_hi is not None and ev.clock_hi<=s+h) or
                (growth_lower is not None and (growth_lower>1 or
                 (prefix_growth is not None and growth_lower>prefix_growth)))):
        raise ValueError('서로 양립하지 않는 성장 경계')
    if base.status!=OPEN:
        return base
    if reg:
        return Decision(PASS,PASS,UNKNOWN,base.actual_R_lt_1,REG,'PREFIX_GROWTH')
    if blast:
        return Decision(PASS,UNKNOWN,PASS,'NO',BLOW,'AVERAGE_GROWTH')
    return base


def tail(h,pars):
    mu,V,E,c,C,H=pars
    d=(C/H)**2
    assert 0<h<d
    # 1에서 작은 수를 빼지 않고 log1p를 사용한다.
    xi=(h/d).root(4)
    q=-(-xi).log1p()
    R=h.sqrt()*H/c
    return q,R


def audit(bits):
    mu,V,E,c,C,H=pars=constants(bits)
    assert ball(LIMIT)<A(2)**A('44981.7')
    zero=Box(START,SWITCH,A(0))
    gain=Box(SWITCH,2*SWITCH,A(1)/ball(SWITCH))
    fail=Box(SWITCH,2*SWITCH,A(2)/ball(SWITCH))
    assert verify([zero,gain])==2*SWITCH and verify([zero,fail])==SWITCH
    high=Box(START,SWITCH,A(20)/ball(SWITCH))
    # 앞부분이 잘려도 분기점 자체를 확인한다.
    assert verify([Box(START,SWITCH/4,A(0)),Box(SWITCH/4,SWITCH,high.excess_hi)])==SWITCH/4
    assert verify([Box(START,1+START,A(0)),Box(1+START,SWITCH,A(0)),
                   Box(SWITCH,2*SWITCH,-A(1)/ball(SWITCH)),
                   Box(2*SWITCH,3*SWITCH,A(1)/ball(SWITCH))])==3*SWITCH
    for invalid in [[gain],[zero,zero],[Box(START,2*SWITCH,A(0))],[Box(START,2*START,A('nan'))]]:
        try:
            verify(invalid)
        except ValueError:
            continue
        raise AssertionError('잘못된 포괄값을 수용했다')
    u,du=prefix('0.23')
    try:
        prefix('0.23640001')
    except ValueError:
        pass
    else:
        raise AssertionError('초기 검산의 시간 범위를 넘었다')
    stop=A(2)**45090
    s=A(2)**99
    ncases=0
    for j in (0,100,50000,100000):
        h=A(2)**-j
        y=3*C/h.sqrt()
        ev=Evidence(s,y,y_min=y,y_max=y)
        for i in range(1,21):
            b=A(i)/100
            # y(s)=3C/√h이면 임계가 1/9
            a=test_window(s,h,ev,pars,stop,growth_lower=b)
            assert (a.status==BLOW)==(i>=12)
            z=test_window(s,h,ev,pars,stop,prefix_growth=b)
            assert (z.status==REG)==(i<=11)
            early=Evidence(u,2*V,y_min=y,y_max=y)
            assert test_window(s,h,early,pars,stop,growth_lower=b,prefix_growth=b).status==OPEN
            ncases+=3
        try:
            test_window(s,h,ev,pars,stop,prefix_growth=A(0),growth_lower=A(1))
        except ValueError:
            continue
        raise AssertionError('정칙성과 폭발 경계 충돌')
    # 시간 및 소산 적분 상수
    C0=A(3).sqrt()/(32*A.pi().sqrt())
    assert (C**2*C0**4/mu**3- A(64)/27).contains(0)
    assert ((3*C0**(A(4)/3)/(4*mu))**3*C**2-1).contains(0)
    assert ((3*C0**(A(4)/3)/(2*mu))**3*C**2-8).contains(0)
    print(bits,'비트 접합·분기·음수·누락·충돌 시험 통과. 가상 성장 검사',ncases,'건')
    print('0.23에서 D(1/5,t) 상계',du.str(18))


if __name__=='__main__':
    for b in (300,600,1200):
        audit(b)
