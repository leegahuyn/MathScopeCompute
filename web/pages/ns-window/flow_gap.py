"""구간의 이진 극한값과 유한 단계 증거 검사. 증명 및 입력 단위는 flow_gap.md 참조."""
import argparse
from dataclasses import dataclass
from fractions import Fraction as Q
import json
from pathlib import Path
import sys

from flint import arb as A, ctx

if not __debug__:
    raise RuntimeError("검산에는 일반 Python이 필요하다.")

REG = "REGULAR"
SING = "SINGULAR"
OPEN = "UNRESOLVED"


def rational(x):
    if type(x) not in (int, str, Q):
        raise ValueError("정수 또는 따옴표로 감싼 유리수·십진수가 필요하다.")
    return Q(x)


def number(x):
    if not isinstance(x, A):
        q = rational(x)
        x = A(q.numerator) / q.denominator
    if not x.is_finite():
        raise ValueError("유한한 수가 필요하다.")
    return x


def level_index(j):
    if type(j) is not int or j < 0:
        raise ValueError("단계는 음이 아닌 정수여야 한다.")
    return j


def positive(x):
    x = number(x)
    if not x > 0:
        raise ValueError("양수임을 보장할 수 없다.")
    return x


def nonnegative(x):
    x = number(x)
    if not x >= 0:
        raise ValueError("음이 아님을 보장할 수 없다.")
    return x


def unit(x):
    x = nonnegative(x)
    if not x <= 1:
        raise ValueError("0부터 1 사이의 수가 필요하다.")
    return x


def clip(x):
    # 구간을 [0,1]에 포화하는 단조함수.
    return x.max(A(0)).min(A(1))


def psi(x):
    return clip(2*x - 1)


@dataclass(frozen=True)
class Gap:
    """b_j의 외향 하한·상한. lo와 hi는 각각 Arb 끝점이다."""
    lo: A
    hi: A

    def __post_init__(self):
        lo, hi = unit(self.lo).lower(), unit(self.hi).upper()
        if lo > hi:
            raise ValueError("상계가 하계보다 작다.")
        object.__setattr__(self, "lo", lo)
        object.__setattr__(self, "hi", hi)

    def intersect(self, other):
        return Gap(max(self.lo, other.lo), min(self.hi, other.hi))


def saturated(lo, hi):
    # 바깥쪽 끝점만 취한 다음 이미 알려진 0≤b_j≤1을 반영한다.
    return Gap(max(A(0), min(A(1), lo.lower())),
               max(A(0), min(A(1), hi.upper())))


def from_dissipation(d, D_upper, mu, C, E_plus):
    """D([s−d,T])의 상계 → Gap(0, min(1,D_upper E_plus/(2μC√d)))."""
    d, mu, C, E_plus = map(positive, (d, mu, C, E_plus))
    D_upper = nonnegative(D_upper)
    # 1을 넘어가는 느슨한 상계도 에너지 부등식으로 먼저 줄인다.
    top = min(A(1), D_upper.upper())*E_plus/(2*mu*C*d.sqrt())
    return Gap(0, min(A(1), top.upper()))


def from_cells(d, level, C, cells, *, l1_error=None):
    """[s−d,T]의 길이 비율 합이 1인 유한 분할. 모든 y 및 L¹ 오차는 물리 단위."""
    d, C = positive(d), positive(C)
    size = 1 + A(2)**level_index(level)
    scale = d.sqrt()/C
    if not isinstance(cells, (list, tuple)) or not cells:
        raise ValueError("비어 있지 않은 분할이 필요하다.")
    approximate = l1_error is not None
    error = nonnegative(l1_error) if approximate else A(0)
    total, low, high = Q(0), A(0), A(0)
    for rec in cells:
        if not isinstance(rec, dict) or not {"width", "kind"} <= rec.keys():
            raise ValueError("width와 kind를 포함하는 칸이 필요하다.")
        w = rational(rec["width"])
        if w <= 0:
            raise ValueError("길이 비율은 양수여야 한다.")
        kind = rec["kind"]
        if (kind == "approx") != approximate:
            raise ValueError("모든 근사 칸에 대한 L¹ 오차 하나가 필요하다.")
        if kind == "approx" and set(rec)=={"width", "kind", "value"}:
            z = psi(scale*number(rec["value"]))
            left, right = z.lower(), z.upper()
        elif kind in ("mean", "uniform") and (
            set(rec)=={"width", "kind", "lo", "hi"} or
            (kind=="mean" and set(rec)=={"width", "kind", "lo", "hi", "cap"})):
            lo, hi = nonnegative(rec["lo"]), nonnegative(rec["hi"])
            if lo > hi:
                raise ValueError("칸의 하한과 상한이 뒤집혔다.")
            if kind == "uniform":
                left, right = psi(scale*lo).lower(), psi(scale*hi).upper()
            else:
                # 평균만으로 ψ(평균)를 대입하지 않는다. 0≤ψ(x)≤min(1,x).
                left = A(0)
                if "cap" in rec:
                    cap = nonnegative(rec["cap"])
                    if lo > cap:
                        raise ValueError("점별 상계와 평균 하계가 양립하지 않는다.")
                    hi = hi.min(cap)
                    den = (2*scale*cap-1).max(A(1))
                    left = ((2*scale*lo-1).max(A(0))/den).lower()
                    right = clip(scale*hi).min(psi(scale*cap)).upper()
                else:
                    right = clip(scale*hi).upper()
        else:
            raise ValueError("칸 종류 또는 필드가 잘못되었다.")
        total += w
        weight = number(w)
        low += weight*left
        high += weight*right
    if total != 1:
        raise ValueError("길이 비율 합은 정확히 1이어야 한다.")
    radius = 2*error/(C*d.sqrt())
    return saturated(size*low-radius, size*high+radius)


def zero_from(level, gap):
    """b_j<1에서 이후 b_k=0인 첫 보장 단계의 한 상계."""
    j = level_index(level)
    if not gap.hi < 1:
        return None
    if gap.hi == 0:
        return j
    target = (1-gap.hi)/16
    if not target > 0:
        raise ValueError("정밀도를 높여야 한다.")
    # 양의 정확한 이진 끝점 a·2^e의 log2 내림.
    a, e = target.lower().man_exp()
    k = 1-int(e)-int(a).bit_length()
    assert A(2)**(-k) <= target and k >= 4
    return j+k


@dataclass(frozen=True)
class Result:
    verdict: str
    reasons: tuple
    zero_from: int | None


def decide(level, gap, *, modulus=None, growth_lower=None,
           drop_lower=None, viscous_upper=None):
    """모든 입력은 같은 해, 같은 닫힌 구간에 대한 별도 증명이 있어야 한다."""
    level_index(level)
    if not isinstance(gap, Gap):
        raise ValueError("검증된 Gap 상하계가 필요하다.")
    smooth, singular = [], []
    if gap.hi < 1:
        smooth.append("GAP_LT_ONE")
    if modulus is not None:
        if not isinstance(modulus, dict) or set(modulus)!={"start", "error"}:
            raise ValueError("수렴률의 start와 error가 필요하다.")
        start, error = level_index(modulus["start"]), unit(modulus["error"])
        if level >= start:
            if gap.lo > error:
                singular.append("MODULUS_EXCLUDES_ZERO")
            if gap.hi < 1-error:
                smooth.append("MODULUS_EXCLUDES_ONE")
    if growth_lower is not None:
        growth = number(growth_lower)
        if not -1 <= growth <= A(1)/2:
            raise ValueError("W의 하계는 −1부터 1/2까지 사용한다.")
        if growth >= 0:
            singular.append("SIGNED_GROWTH")
    if (drop_lower is None) != (viscous_upper is None):
        raise ValueError("에너지 감소 하계와 실제 구간 소산 상계는 함께 넣는다.")
    if drop_lower is not None and unit(drop_lower) > unit(viscous_upper):
        singular.append("POSITIVE_DEFECT")
    if smooth and singular:
        raise ValueError("같은 구간의 정칙·비정칙 증거가 충돌한다.")
    return Result(REG if smooth else SING if singular else OPEN,
                  tuple(smooth+singular), zero_from(level, gap))


def fixed_parameters(bits):
    ctx.prec = bits
    mu = A(2)**-4105
    L = A.pi()*A(2)**4097
    V = (2*L)**3
    E = (1+124/L)*V
    C = (2**26*A.pi()**2*mu**3/243).sqrt()
    root = (A(5806688)*10**13568*8192).root(400)
    return root, mu, C, E, V


def width(row, grid, root):
    _, i, printed, n = row
    if grid not in ("exact", "printed"):
        raise ValueError("격자 이름이 잘못되었다.")
    T = root**i/8192 if grid=="exact" else A(printed)
    h = T*A(2)**-n
    assert n>=1 and h>0
    return h


def unique(pairs):
    out = {}
    for key,value in pairs:
        if key in out:
            raise ValueError("중복 JSON 키")
        out[key] = value
    return out


def single(row, grid, level, path):
    root,mu,C,E,V = fixed_parameters(1200)
    h = width(row, grid, root)
    d = h*A(2)**-level_index(level)
    raw = {}
    if path is not None:
        data = sys.stdin.read() if path=="-" else Path(path).read_text(encoding="utf8")
        raw = json.loads(data,object_pairs_hook=unique)
        required = {"grid","original_id","level","reference"}
        optional = {"cells","l1_error","D_upper","modulus","growth_lower","drop_lower","viscous_upper"}
        if (not isinstance(raw,dict) or not required <= raw.keys() or raw.keys()-required-optional or
                not raw.keys() & optional or raw["grid"] != grid or
                type(raw["original_id"]) is not int or raw["original_id"]!=row[0] or
                level_index(raw["level"])!=level or not isinstance(raw["reference"],str) or
                not raw["reference"].strip()):
            raise ValueError("격자·표본·단계·근거 또는 상하계 필드 확인 필요")
        if any(v is None for v in raw.values()):
            raise ValueError("비어 있는 근거 필드는 사용할 수 없다.")
        if "l1_error" in raw and "cells" not in raw:
            raise ValueError("근사 칸과 수치 오차가 필요하다.")
    gap = from_dissipation(d,raw.get("D_upper",1),mu,C,E)
    if row[3]==1 and level==0:
        # [s−d,T]=[0,T]. flow_core.md의 [0,70] 하계를 더한다.
        assert d>70 and d.sqrt()*V/2>C
        gap = gap.intersect(Gap((70/d).lower(),1))
    if "cells" in raw:
        gap = gap.intersect(from_cells(d,level,C,raw["cells"],l1_error=raw.get("l1_error")))
    kw = {key:raw[key] for key in ("modulus","growth_lower","drop_lower","viscous_upper") if key in raw}
    outcome = decide(level,gap,**kw)
    return dict(mode="CONDITIONAL_ON_SUPPLIED_BOUNDS" if path else "FIXED_INPUT",
                grid=grid,original_id=row[0],level=level,reference=raw.get("reference","flow_gap.md"),
                d=d.str(24),lo=gap.lo.str(24),hi=gap.hi.str(24),
                verdict=outcome.verdict,reasons=outcome.reasons,zero_from=outcome.zero_from)


def self_test(bits):
    """해의 관측값과 분리한 유리수 칸, 구간 경계, 잘못된 입력 시험."""
    ctx.prec = bits
    records = 0
    def ps(x):
        return min(Q(1), max(Q(0), 2*x-1))

    # d=C=1, [s−d,T] 위의 두 칸 길이는 1:2.
    # 실제 값 x,z, 각 칸 상하계 및 근사 오차를 유리수로 만든다.
    for j in (0,1,4):
        size = 1+(1<<j)
        for i in range(17):
            for k in range(17):
                x,z = Q(i,8), Q(k,8)
                expected = min(Q(1),size*(ps(x)+2*ps(z))/3)
                weights = [Q(1,3),Q(2,3)]
                values = [x,z]
                exact = [dict(kind="uniform",width=w,lo=v,hi=v)
                         for w,v in zip(weights,values)]
                mean = [dict(kind="mean",width=1,lo=(x+2*z)/3,hi=(x+2*z)/3)]
                capped = [dict(mean[0],cap=max(x,z))]
                approx = [dict(kind="approx",width=w,value=v+Q(1,32))
                          for w,v in zip(weights,values)]
                estimates = (from_cells(1,j,1,exact),
                             from_cells(1,j,1,mean),
                             from_cells(1,j,1,capped),
                             from_cells(1,j,1,approx,l1_error=Q(size,32)))
                for interval in estimates:
                    assert not interval.lo > number(expected)
                    assert not interval.hi < number(expected)
                    records += 1
                assert estimates[0].hi-estimates[0].lo < A(2)**(-bits+20)
                assert (decide(j,estimates[0]).verdict==REG)==(expected<1)
                assert estimates[2].lo >= estimates[1].lo
    # 같은 평균에도 함수 모양이 다르면 적분값이 다르다.
    mean = from_cells(1,0,1,[dict(kind="mean",width=1,lo="1/2",hi="1/2")])
    assert mean == Gap(0,1)
    assert from_cells(1,0,1,[dict(kind="mean",width=1,lo="1/2",hi="1/2",cap="1/2")])==Gap(0,0)
    assert from_dissipation(1,"1/4",1,1,2)==Gap(0,"1/4")
    assert from_dissipation(1,1,1,1,2)==Gap(0,1)
    assert zero_from(3,Gap(0,"15/16"))==11
    assert zero_from(3,Gap(0,1)) is None
    u=Gap(0,1)
    mod={"start":6,"error":"1/4"}
    assert decide(6,Gap("7/8",1),modulus=mod).verdict==SING
    assert decide(5,Gap("7/8",1),modulus=mod).verdict==OPEN
    assert decide(6,Gap(0,"1/8"),modulus=mod).verdict==REG
    assert decide(6,Gap("1/4",1),modulus=mod).verdict==OPEN
    assert decide(6,u,growth_lower=0).verdict==SING
    assert decide(6,u,growth_lower="-1/4").verdict==OPEN
    assert decide(6,u,drop_lower="3/4",viscous_upper="1/2").verdict==SING
    assert decide(6,u,drop_lower="1/2",viscous_upper="1/2").verdict==OPEN
    # 경계 1을 가로지르는 ± 불확실성을 정칙으로 판정하지 않는다.
    assert decide(0,from_dissipation(1,A(1,A(2)**-6),1,1,2)).verdict==OPEN
    failures = [
        lambda: from_cells(1,0,1,[dict(width="2/3",kind="uniform",lo=0,hi=1)]),
        lambda: from_cells(1,0,1,[dict(width=1,kind="mean",lo=2,hi=3,cap=1)]),
        lambda: from_cells(1,0,1,[dict(width=1,kind="approx",value=2)]),
        lambda: from_cells(1,0,1,[dict(width=1,kind="uniform",lo=2,hi=1)]),
        lambda: from_cells(1,0,1,[dict(width=1,kind="uniform",lo=0,hi=1)],l1_error=0),
        lambda: from_dissipation(1,-1,1,1,1),
        lambda: from_dissipation(1,0.5,1,1,1),
        lambda: from_dissipation(0,1,1,1,1),
        lambda: decide(-1,u), lambda: decide(True,u),
        lambda: decide(0,u,drop_lower=1),
        lambda: decide(0,u,growth_lower="3/4"),
        lambda: decide(0,Gap(0,"1/2"),growth_lower=0),
        lambda: decide(6,Gap("2/3","3/4"),modulus=mod),
        lambda: Gap("3/4",1).intersect(Gap(0,"1/2")),
        lambda: json.loads('{"x":1,"x":2}',object_pairs_hook=unique),
    ]
    for case in failures:
        try:
            case()
        except ValueError:
            continue
        raise AssertionError("거절할 입력이 통과했다.")
    print(bits,"비트 합성 칸 적분 포함 대조",records,"건, 잘못된 입력 거절",len(failures),"건")
    print("수렴률 적용·미적용, 양 끝 문턱, 부호 적분 및 에너지 결손 검사 통과")


def actual_control(bits):
    """기존 [0,1/5] 포괄로 고정해의 [1/10,1/5]를 별도 적분한다."""
    _,mu,C,E,V = fixed_parameters(bits)
    h = A(1)/10
    err = A(2)**-3880
    lo, hi = A("0.99")*V, A("1.02")*V
    assert 1-err>A("0.99") and 1+h**2+err<A("1.02")
    cells = [dict(kind="uniform",width=1,lo=lo,hi=hi)]
    assert (h*A(2)**-36888).sqrt()*lo > C
    assert (h*A(2)**-36891).sqrt()*hi < C/2
    values = []
    for j in (0,36888,36889,36890,36891,100000):
        d = h*A(2)**-j
        result = from_cells(d,j,C,cells)
        assert result == (Gap(1,1) if j<=36890 else Gap(0,0))
        assert decide(j,result).verdict == (OPEN if j<=36890 else REG)
        if j in (36889,36890):
            assert d.sqrt()*lo>C/2 and d.sqrt()*hi<C
            # T=2h, s=h.  (T^3−(s−d)^3)/(h+d)=7h²−4hd+d²
            avg = 1+(7*h*h-4*h*d+d*d)/12+A(0,err)
            integral = (h+d)*(2*d.sqrt()*V*avg/C-1)
            assert d<integral<h+d
            values.append(integral)
            print(bits,"비트 대조 구간 단계",j,"바깥 포화 전 ∫ψ dr",integral.str(18))
    print("별도 실제 해 [1/10,1/5] 0~36890단계 b=1, 36891단계부터 b=0")
    return values


def audit(rows, grids):
    # 판정표를 읽지 않고 고정된 T,n에서 소산 상계만으로 얻는 범위를 검사한다.
    for grid in grids:
        previous = None
        for bits in (300,600,1200):
            root,mu,C,E,V = fixed_parameters(bits)
            current = []
            positives = 0
            levels = (0,1,6,32,100000)
            for row in rows:
                h = width(row,grid,root)
                ratio = E/(2*mu*C*h.sqrt())
                assert ratio>2 and 4*mu*C*(2*h).sqrt()<E
                for j in levels:
                    d = h*A(2)**-j
                    b = from_dissipation(d,1,mu,C,E)
                    assert b==Gap(0,1)
                    if j==0 and row[3]==1:
                        assert d>70 and d.sqrt()*V/2>C
                        b = b.intersect(Gap((70/d).lower(),1))
                        assert 0<b.lo<1
                        positives += 1
                    assert decide(j,b).verdict==OPEN
                current.append(ratio)
            assert positives==399
            if previous is not None:
                assert all(x.overlaps(y) for x,y in zip(previous,current,strict=True))
            previous=current
            print(grid,bits,"비트, 구간",len(rows),"개, 단계",levels,"소산 경계 대입",len(rows)*len(levels),"건")
        print("0단계 E+/(2μC√h) 최솟값",min(current,key=lambda x:x.lower()).str(16),
              "최댓값",max(current,key=lambda x:x.upper()).str(16))
        print("0단계 초기 기여의 양의 하계",positives,"개, 정칙 0개, 비정칙 0개, 미판정",len(rows),"개")


if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--grid",choices=("exact","printed"))
    cli.add_argument("--id",type=int,help="원본 표본 번호 1~10773")
    cli.add_argument("--level",type=int,default=0,help="격자 단계 j")
    cli.add_argument("--evidence",help="조건부 근거 JSON 파일 또는 표준입력 -")
    cli.add_argument("--test-only",action="store_true",help="고정 자료 없이 산술·분기만 점검")
    args=cli.parse_args()
    if args.test_only:
        if args.id is not None or args.grid or args.evidence or args.level:
            cli.error("--test-only는 단독으로 실행한다.")
        for bits in (300,600,1200):
            self_test(bits)
    else:
        from window import inputs
        rows=inputs()
        if args.id is None:
            if args.evidence or args.level:
                cli.error("개별 증거나 단계를 지정하려면 --id가 필요하다.")
            ctrl = []
            for bits in (300,600,1200):
                self_test(bits)
                vals = actual_control(bits)
                if ctrl:
                    assert all(x.overlaps(y) for x,y in zip(ctrl,vals,strict=True))
                ctrl=vals
            audit(rows,[args.grid] if args.grid else ["exact","printed"])
        elif not (1<=args.id<=len(rows)) or args.level<0:
            cli.error("표본 번호 또는 단계가 범위를 벗어났다.")
        else:
            print(json.dumps(single(rows[args.id-1],args.grid or "exact",args.level,args.evidence),
                             ensure_ascii=False,indent=2))
