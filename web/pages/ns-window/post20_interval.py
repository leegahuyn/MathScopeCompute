"""정칙성과 첫 폭발을 같은 시간 구간에서 검사한다. 외부 증거는 해석적으로 검증된 경계만 허용한다."""
from dataclasses import dataclass
from flint import arb as F, ctx

if not __debug__:
    raise RuntimeError("assert 검사를 켜야 합니다.")

PASS, UNKNOWN = 'PASS', 'UNKNOWN'
REG, BLOW, OPEN = 'CERTIFIED_REGULAR', 'CERTIFIED_BLOWUP', 'UNRESOLVED'


@dataclass(frozen=True)
class Evidence:
    # S_* > through. y_through 는 해당 시각 y의 상계다.
    through: F
    y_through: F
    # s 도달이 별도로 입증된 경우에만 활용하는 y(s)의 하한과 상한
    y_min: F | None = None
    y_max: F | None = None
    # s부터 min(S_*,T) 직전까지 -4∫det S >= production_ratio * μZ
    production_ratio: F | None = None
    # 실제 E(0)−E(s)의 상계
    loss_max: F | None = None
    # 멈춘 G 극한의 절대시각 하한 / 상한. 미확인 경계는 None으로 둔다.
    clock_lo: F | None = None
    clock_hi: F | None = None


@dataclass(frozen=True)
class Decision:
    entry_test: str
    regular_test: str
    blowup_test: str
    actual_R_lt_1: str
    status: str
    reason: str

    def fields(self):
        end = 'YES' if self.status == REG else 'NO' if self.status == BLOW else UNKNOWN
        return (self.entry_test, self.regular_test, self.blowup_test,
                'YES' if self.entry_test == PASS else UNKNOWN, self.actual_R_lt_1,
                end, 'ZERO' if self.status == REG else UNKNOWN, self.status, self.reason)


def increment(dt, y, production, viscous, a, c):
    """정칙 부분구간 전체의 Arb 포괄값으로 ∫G' 구간을 만든다. 점별 표본은 허용하지 않는다."""
    assert dt > 0 and a > 0 and c > 0 and y >= 0 and viscous.upper() >= 0
    # 포괄 구간의 하단은 반올림으로 0보다 작을 수 있다.
    rate = 1-4*c**2*(production-viscous.max(F(0)))/(y+a)**3
    if rate < 0:
        raise ValueError("Miller 부등식과 양립하지 않는 입력")
    return dt * rate.max(F(0))


def clock_from_boxes(y_initial, boxes, a, c):
    """0부터 연속인 시간 분할의 G 적분. stopped=True이면 첫 특이점 뒤 G' 연장값 0도 허용한다.

    각 상자는 (길이, y, -4∫det S, μZ, stopped)이다. G*의 상계에는 T까지의 포괄이 필요하다.
    """
    assert y_initial >= 0 and a > 0 and c > 0
    total=c**2/(y_initial+a)**2
    for dt,y,production,viscous,stopped in boxes:
        step=increment(dt,y,production,viscous,a,c)
        total += step.union(F(0)) if stopped else step
    return total


def decide(s, h, mu, E, c, proof):
    """T=s+h. 두 항을 따로 보관하여 h가 매우 작아도 R 판정의 유효숫자를 유지한다."""
    assert s>0 and h>0 and mu>0 and E>0 and c>0
    a = c/h.sqrt()
    b = E/(4*mu*h)
    r_cost = 4*mu*c*h.sqrt() * (s/h) / ((1+s/h).sqrt()+1)
    t_cost = 4*mu*c*s.sqrt()
    u, y0 = proof.through, proof.y_through
    assert u >= 0 and y0 >= 0
    # G의 단조성과 Miller 수명. u가 T 뒤일 경우는 직접 처리한다.
    g0 = u+c**2/(y0+a)**2
    delta = F(0) if s is u else s-u
    entry = delta<=0 or delta*y0**2 < c**2
    via_miller = delta+h<=0 or (delta+h)*y0**2 < c**2
    g_lo = proof.clock_lo
    if g_lo is None:
        g_lo = g0 if delta+h>=0 else F(0)
    g_hi = proof.clock_hi if proof.clock_hi is not None else s+2*h
    if g_lo>g_hi or (delta+h>=0 and g0>g_hi) or (entry and g_hi<=s):
        raise ValueError("서로 모순되는 시간 경계")
    entry = entry or g_lo>s
    regular = via_miller or g_lo-s>h
    blowup = entry and g_hi-s<=h
    reason = 'TIME_BOUND' if regular or blowup else 'NO_ENTRY_BOUND'
    if not entry and g_hi<=s:
        reason = 'STOPPED_BY_START'
    r = UNKNOWN
    if entry:
        lo, hi = proof.y_min, proof.y_max
        if lo is not None and hi is not None and lo>hi:
            raise ValueError("y의 하한이 상한보다 크다")
        if lo is not None and lo>=a:
            r = 'NO'
        if (hi is not None and hi<a) or (proof.loss_max is not None and proof.loss_max<r_cost):
            if r=='NO':
                raise ValueError("R의 경계가 모순된다")
            regular, r, reason = True, 'YES', 'MILLER'
        if t_cost>E:
            regular, reason = True, 'ENERGY_EXCLUSION'
        if (lo is not None and lo>=b and proof.production_ratio is not None
                and proof.production_ratio>=2):
            blowup, reason = True, 'PRODUCTION'
        if not (regular or blowup):
            reason = 'BOUND_INCONCLUSIVE'
    if regular and (blowup or g_hi-s<=h):
        raise ValueError("정칙성과 폭발 증거가 충돌한다")
    if blowup:
        assert entry and r != 'YES'
        r = 'NO'
    return Decision(PASS if entry or regular else UNKNOWN, PASS if regular else UNKNOWN,
                    PASS if blowup else UNKNOWN, r, REG if regular else BLOW if blowup else OPEN, reason)


def fixed_prefix():
    """post20_early.md가 증명하는 유일한 기본 입력. 후기 추측은 전달하지 않는다."""
    V=(F.pi()*F(2)**4098)**3
    t=F(2933)/20000
    return Evidence(t,V*(1+t*t/4+F(2)**-2020))


def checks(bits):
    ctx.prec=bits
    mu=F(2)**-4105
    E=(F.pi()*F(2)**4098)**3 * (1+124/(F.pi()*F(2)**4097))
    c=(6912*F.pi()**4*mu**3).sqrt()
    # 실제 해. 큰 R과 정칙성이 양립하는 초기 시각, 작은 R을 쓰는 별도 재시작
    f=fixed_prefix()
    assert decide(F(1)/20,F(1)/20,mu,E,c,f).status==REG
    lo=(F.pi()*F(2)**4098)**3
    assert decide(f.through,F(2)**-40000,mu,E,c,
                  Evidence(f.through,f.y_through,lo,f.y_through)).actual_R_lt_1=='YES'
    # 실제 초기 [0,1/10]의 연속 구간 자료로 G를 한 번 적분한다.
    # |q_S(t)−t/(4+t²)| < 2^−1000, Z ≤ 4 V exp(6), y/V = 1+t²/4 ± 2^−2020.
    e=F(2)**-1000
    Y=lo*(F('.99').union(F('1.01')))
    q=(-e).union(F(1)/40+e)
    box=(F(1)/10,Y,q*Y,(4*lo*F(6).exp()*mu).union(F(0)),False)
    G=clock_from_boxes(Y,[box],c/(F(1)/20).sqrt(),c)
    assert G>F('.09999') and G<F('.10001')
    # 아래는 분기 단위시험용 숫자이며 실제 나비에-스토크스 해의 증거가 아니다.
    s,h=F(2),F(1)
    unit=F(1)
    def test(**kw):
        return decide(s,h,unit,F(16),unit,Evidence(s,F(10),**kw))
    assert test(y_max=F(1)).status==OPEN
    assert test(y_min=F(6)).status==OPEN
    assert test(y_max=F('.99')).status==REG
    assert test(y_min=F(4),production_ratio=F(2)).status==BLOW
    assert test(y_min=F(4),production_ratio=F('1.99')).status==OPEN
    assert test(clock_lo=F('3.01')).status==REG
    assert test(clock_hi=F(3)).status==BLOW
    assert test(clock_hi=F('3.01')).status==OPEN
    assert test(loss_max=F(1)).actual_R_lt_1=='YES'
    assert decide(s,h,unit,F(16),unit,Evidence(F(0),F(10),clock_hi=F(1))).status==OPEN
    assert increment(unit,unit,F(2),unit,unit,unit)==F('.5')
    G=clock_from_boxes(unit,[(unit,unit,F(2),unit,True)],unit,unit)
    assert G.contains(F('.25')) and G.contains(F('.75'))
    for incompatible in [dict(y_min=F(4),y_max=unit),dict(y_max=F('.75'),clock_hi=F(3))]:
        try:
            test(**incompatible)
        except ValueError:
            continue
        raise AssertionError("모순된 증거가 거부되지 않았다")
    print(bits, "비트 실제 초기 2건 및 인공 분기·경계·충돌 시험 통과")


if __name__=='__main__':
    for bits in (300,600,1200):
        checks(bits)
