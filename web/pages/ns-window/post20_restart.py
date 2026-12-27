"""실제 강해의 국소 재시작 상수와 움직이는 관측시각 예외집합 상계를 검산한다."""
import csv
import sys
from collections import Counter
from fractions import Fraction
from pathlib import Path

from flint import arb, ctx
import sympy as sp

if not __debug__:
    raise RuntimeError("검산에는 assert가 필요합니다. -O 없이 실행하세요.")


def algebra():
    """각도 평균, 열반군 제곱적분의 부분적분과 적분인자를 기호로 확인한다."""
    x = sp.Symbol("x", positive=True)
    assert sp.integrate(x**2 - x**4, (x, 0, 1)) == sp.Rational(2, 15)
    g = (1-sp.exp(-x*x))**2
    assert sp.simplify(sp.diff(-g/x, x) + 4*(sp.exp(-x*x)-sp.exp(-2*x*x)) - g/x**2) == 0
    assert sp.limit(g/x, x, 0) == sp.limit(g/x, x, sp.oo) == 0
    a, b = sp.symbols("a b", real=True)
    assert sp.expand((a*a+b*b+(a+b)**2)**3-54*(a*b*(a+b))**2
                     -2*(a-b)**2*(2*a+b)**2*(a+2*b)**2) == 0
    y, Z, c, mu = sp.symbols("y Z c mu", positive=True)
    p = c*y**(-sp.Rational(1, 4))*Z**sp.Rational(3, 4)
    yp = 2*y*p-2*mu*Z
    assert sp.simplify(sp.diff(y**sp.Rational(2, 3), y)*yp
                       - 4*p*y**sp.Rational(2, 3)/3
                       + 4*mu*(p/c)**sp.Rational(4, 3)/3) == 0
    assert Fraction(3, 4)**3 * 6912 == (3**2*6)**2


def constants(bits):
    ctx.prec = bits
    F, pi = arb, arb.pi()
    q = F(1)/4
    dstar = (6912*pi**4)**q
    c = 1/(3*F(6).sqrt()*pi)
    C1 = 1/(F(2)**(F(1)/6) * pi**(F(1)/3))
    C2 = (2/pi)**(F(2)/3) / F(3).sqrt()
    assert (C1**3/(3*F(3).sqrt())).overlaps(c)
    assert (c*(3*q)**(3*q)*dstar).contains(1)
    A = ((1-1/F(2).sqrt())/(30*pi*pi.sqrt())).sqrt()
    N = 1/(3*pi).sqrt() + C1*C2/F(3).sqrt()
    print(f"{bits}비트   D* {dstar.str(16)}   열반군 상수 {A.str(16)}   비선형 상수 {N.str(16)}")
    for d0, w0, bound in (('4.3', '0.633', '0.400'), ('7.15', '0.752', '0.992')):
        d, w = F(d0), F(w0)
        assert 0 < d < dstar
        Y = 1/(1-(d/dstar)**4).sqrt()
        W = F(1)/2 + c*d*(Y*w)**(3*q)
        assert W < w
        result = A*(d+N*d*d*Y**q*w**(3*q)/F(2)**q)
        assert result < F(bound)
        w_limit, bound_limit = {
            '4.3': ('0.632208', '0.399892'), '7.15': ('0.750471', '0.991340')
        }[d0]
        assert W < F(w_limit) and result < F(bound_limit)
        print(f"  d={d0}   장벽 우변 {W.str(15)}   α 적분 상계 {result.str(15)}")
    assert F(18) < dstar
    direct = -(1-18/dstar).log()
    assert direct < F('0.989881')
    print(f"  d=18   |p_m| 적분 상계 {direct.str(15)}")
    return dstar


def grid(rows, grid_name, bits, dstar):
    """원식과 출력 시각을 각기 계산한다. 도달 여부는 입력하거나 추정하지 않는다."""
    ctx.prec = bits
    F, pi = arb, arb.pi()
    mu = F(2)**-4105
    L = pi*F(2)**4097
    Eplus = (1+124/L)*(2*L)**3
    T0 = F(2)**-13
    Tend = F(5806688)*10**13568
    step = (Tend/T0).log()/400
    thresholds = [F(1), F(1)/10, F(2)**-32]
    tests = [('alpha_0.401', F('4.3')), ('alpha_1', F('7.15')), ('production_1', F(18))]
    accepted = Counter()
    maxima = {key: F(0) for key, _ in tests}
    times = {}
    exceptions = []
    seen = set()
    signed = []
    count = 0
    for j, row in enumerate(rows):
        if row["source"] != "unknown":
            continue
        i, n = j//27, int(row["n"])
        if i not in times:
            times[i] = F(row["T"]) if grid_name == "printed" else (
                Tend if i == 400 else T0*(step*i).exp())
        T = times[i]
        x = F(2)**-n
        b = Eplus*(T*x).sqrt()/(dstar**2*mu**2*mu.sqrt()*T*(1-x))
        assert b < 1 or b > 1
        if b > 1:
            continue
        count += 1
        signs = []
        for key, d in tests:
            value = b*(dstar/d)**2
            assert value < maxima[key] or value > maxima[key]
            if value > maxima[key]:
                maxima[key] = value
            for k, limit in enumerate(thresholds):
                assert value < limit or value > limit
                good = bool(value < limit)
                signs.append(good)
                if good:
                    accepted[key, k] += 1
                    if i not in seen:
                        accepted[key, k, "first"] += 1
                if key == "alpha_0.401" and k == 0 and not good:
                    exceptions.append((i, n))
        seen.add(i)
        signed.append((i, n, *signs))
    assert len(rows) == 10827 and len(times) == 400
    assert count == 3622 and len(seen) == 399
    assert maxima["production_1"] < F('0.309')
    assert exceptions == [(382, 2048), (399, 128)]
    print(f"{grid_name}   α=0.401에서 비율 1보다 작은 상계가 없는 (i,n) {exceptions}")
    for key, _ in tests:
        each = tuple(accepted[key, k] for k in range(3))
        assert each == {
            'alpha_0.401': (3620,3620,3614),
            'alpha_1': (3621,3620,3614),
            'production_1': (3622,3620,3614)
        }[key]
        first = tuple(accepted[key, k, 'first'] for k in range(3))
        print(f"  {key}   최대 원계수 {maxima[key].str(15)}   1, 0.1, 2^-32 미만 {each}   최소 n {first}")
    return signed


if __name__ == "__main__":
    path = Path(sys.argv[1]) if len(sys.argv)>1 else Path("MathScope_fixed_T_n.csv")
    with path.open(encoding="utf-8-sig", newline="") as file:
        data = list(csv.DictReader(file))
    assert all(row['T'] == data[27*(j//27)]['T'] for j, row in enumerate(data))
    levels = [int(row['n']) for row in data[:27]]
    assert levels == sorted(set(levels)) and len(levels) == 27
    assert all(int(row['n']) == levels[j%27] for j, row in enumerate(data))
    assert sum(row["source"] == "unknown" for row in data) == 10777
    algebra()
    baseline = None
    for bits in (300, 600, 1200):
        Dstar = constants(bits)
        for mode in ('exact', 'printed'):
            signs = grid(data, mode, bits, Dstar)
            if baseline is None:
                baseline = signs
            assert signs == baseline
    print("구간 부등식 및 분류 대조 통과. 움직이는 시각의 길이 추정만 검증했으며 실제 표본의 도달 여부는 미확인.")
