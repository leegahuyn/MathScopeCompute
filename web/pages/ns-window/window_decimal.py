"""독립 검산. ns-window 폴더에서 python window_decimal.py 실행.

원본 T,n,source 세 열만 읽어 두 시간 격자를 구성한다. Python 표준
라이브러리의 정수와 Decimal만 사용한다. 실제 유체해의 증거를 생성하지 않는다.
"""
import csv
from decimal import Decimal as D, localcontext, ROUND_FLOOR, ROUND_CEILING
from hashlib import sha256
import json

if not __debug__:
    raise RuntimeError("assert가 켜진 일반 모드가 필요합니다.")

SOURCE = 'MathScope_fixed_T_n.csv'
FIELDS_SHA = '0297f5f7d30a170e04b8f532d964876249a986f615d8dd087a24ee1449fbfcc6'
T400 = D('5.806688e13574')
# cost² = 2^OFFSET h / [243 π² (π+124·2^-4097)²]
OFFSET = 4 + 26 - 5*4105 - 6*4098
assert OFFSET == -45083


def read_original():
    with open(SOURCE, encoding='utf-8-sig', newline='') as f:
        src = [(r['T'], r['n'], r['source']) for r in csv.DictReader(f)]
    canonical = ''.join(','.join(r)+'\n' for r in src).encode('ascii')
    assert sha256(canonical).hexdigest() == FIELDS_SHA
    times = list(dict.fromkeys(r[0] for r in src))
    assert len(times) == 401 and len(src) == 401*27 and D(times[-1]) == T400
    assert D(times[0])*8192 == 1
    idx = {t: i for i, t in enumerate(times)}
    all_ids = [(idx[t], t, n) for t, n, kind in src if kind == 'unknown']
    assert len(all_ids) == 10777
    rows = {str(j): (i, t, n) for j, (i, t, n) in enumerate(all_ids, 1) if 1 <= i < 400}
    assert list(rows) == list(map(str, range(1, 10774)))
    return times, rows


def factor_bounds():
    # 마친 공식. 100항을 부호까지 포함해 정수 내림한다.
    # 다음 항은 양수이고 10^120배 해도 1 미만이다.
    scale = 10**120

    def atan(q):
        assert scale < 201*q**201
        p = sum(((-1)**j*scale)//((2*j+1)*q**(2*j+1)) for j in range(100))
        return p, p+101

    a, b = atan(5)
    c, d = atan(239)
    lo, hi = 16*a-4*d, 16*b-4*c
    assert 3*scale < lo < hi < 4*scale and 124*scale < (1 << 4097)
    return D(f'{243*lo**4}e-480'), D(f'{243*hi**2*(hi+1)**2}e-480')


def log2_bound(x, upper):
    # Decimal.ln은 최근접 짝수 반올림이다. 양쪽 이웃 수로 포괄한다.
    assert x > 1
    a, b = x.ln(), D(2).ln()
    if upper:
        return a.next_plus()/b.next_minus()
    return a.next_minus()/b.next_plus()


def endpoint(grid, times, rows, upper):
    with localcontext() as ctx:
        ctx.prec = 112
        ctx.rounding = ROUND_CEILING if upper else ROUND_FLOOR
        # 비용 식에서 뺄 로그는 반대쪽 경계로 구한다.
        with localcontext() as inv:
            inv.rounding = ROUND_FLOOR if upper else ROUND_CEILING
            term = log2_bound(factor_bounds()[0 if upper else 1], not upper)
        if grid == 'exact':
            step = (log2_bound(T400, upper)+13)/400
            lt = {i: i*step-13 for i in range(1, 400)}
        else:
            assert grid == 'printed'
            lt = {i: log2_bound(D(times[i]), upper) for i in range(1, 400)}
        result = {}
        for key, (i, _, n) in rows.items():
            lh = lt[i]-int(n)
            result[key] = (lh, (lh+OFFSET-term)/2)
        return result


def depth(lc, m):
    # 2/(cost·sqrt(2^j)) < 2^-m  iff j > 2(1+m-log2 cost).
    # 등호에서는 다음 정수가 필요하다. 계산에 쓰인 112자리보다 넓게 잡는다.
    with localcontext() as ctx:
        ctx.prec = 140
        bound = 2*(1+m-lc)
        j = max(0, int(bound.to_integral_value(rounding=ROUND_FLOOR))+1)
        assert bound < j and (j == 0 or j-1 <= bound)
        return j


def expected(grid, times, rows):
    lower = endpoint(grid, times, rows, False)
    upper = endpoint(grid, times, rows, True)
    for key, (i, t, n) in rows.items():
        h0, c0 = lower[key]
        h1, c1 = upper[key]
        assert h0 <= h1 and c0 <= c1 < 0
        d1, d32 = depth(c0, 1), depth(c0, 32)
        assert d1 == depth(c1, 1) and d32 == depth(c1, 32) == d1+62
        assert c1 < -4107 or c0 >= -4107
        blocked = 'YES' if n == '1' and c1 < -4107 else 'UNKNOWN'
        # copy_negate는 현재 문맥 정밀도에 따른 반올림을 하지 않는다.
        ranges = {'log2_h': (h0, h1), 'log2_cost': (c0, c1),
                  'log2_ratio': (c1.copy_negate(), c0.copy_negate())}
        yield key, (str(i), t, n, grid, str(d1), str(d32), blocked), ranges


def check(grid, times, rows):
    computed = {key: (identity, area) for key, identity, area in expected(grid, times, rows)}
    tests = ['regular_test', 'defect_test', 'growth_test', 'blowup_test']
    fields = ['i', 'T_display', 'n', 'grid', 'depth_half', 'depth_32', 'first_level_blocked']
    seen = set()
    blocked = []
    depths = []
    with open('window_'+grid+'.csv', encoding='utf-8-sig', newline='') as f:
        data = csv.DictReader(f)
        assert len(set(data.fieldnames)) == len(data.fieldnames)
        # log2(64(μ^5 T/(4E_+^2))^(1/5)) = (2 log2 p0+n-2+log2(243/π²))/5.
        # The Machin bounds used above imply the much coarser π bounds below.
        with localcontext() as ctx:
            ctx.prec=65
            correction_lo=log2_bound(D(243)/D('3.141592654')**2, False)-D('1e-59')
            correction_hi=log2_bound(D(243)/D('3.141592653')**2, True)+D('1e-59')
        for row in data:
            key = row['original_id']
            assert key in computed and key not in seen, (grid, key)
            seen.add(key)
            identity, area = computed[key]
            assert tuple(row[k] for k in fields) == identity, (grid, key, identity)
            assert all(row[k] == 'UNKNOWN' for k in tests), (grid, key)
            assert row['verdict'] == 'UNRESOLVED' and row['reason'] == 'NO_LOCAL_TRACE'
            assert row['levels'] == '7' and row['pairs'] == '127'
            for name, (lo, hi) in area.items():
                a, b = D(row[name+'_lo']), D(row[name+'_hi'])
                assert a.is_finite() and b.is_finite() and a <= lo <= hi <= b, (grid, key, name)
            base=2*D(row['log2_cost_lo'])+int(row['n'])-2
            high=2*D(row['log2_cost_hi'])+int(row['n'])-2
            exponent=int(row['reserve_exponent'])
            assert 5*exponent < base+correction_lo < high+correction_hi < 5*(exponent+1)
            assert row['no_reserve_level0']==str(int(row['n']=='1'))
            assert row['covered_64']==row['defect_hits']==row['growth_hits']=='0'
            assert (row['drop_lower'],row['viscous_upper'],row['growth_lower'])==('0','1','-1')
            depths.append(int(identity[4]))
            if identity[-1] == 'YES':
                blocked.append(int(key))
    assert seen == set(rows)
    assert sorted(blocked) == list(range(1, 27*327+1, 27))
    return {'rows': len(seen), 'enclosures': len(seen)*3, 'first_level_blocked': len(blocked),
            'depth_half': [min(depths), max(depths)], 'depth_32': [min(depths)+62, max(depths)+62]}


if __name__ == '__main__':
    source_times, source_rows = read_original()
    summary = {g: check(g, source_times, source_rows) for g in ('exact', 'printed')}
    assert summary['exact'] == summary['printed']
    print(json.dumps(summary, indent=2))
