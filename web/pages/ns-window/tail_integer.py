"""표준 라이브러리와 정수 연산으로 두 격자의 모든 행과 최대 지수 k를 검산한다.

ns-window 폴더에서 python tail_integer.py 실행.
입력은 MathScope_fixed_T_n.csv, tail_exact.csv, tail_printed.csv이다.
"""
import csv
from hashlib import sha256
import json

if not __debug__:
    raise RuntimeError("검산에는 assert가 켜진 일반 모드가 필요합니다.")

BITS = 128
S = 1 << BITS
T400 = 5806688 * 10**13568
# L=2^4097 π, E_+=8 L²(L+124), C²=2^(26-3·4105) π²/243.
# 8h E_+² 2^(4k) <= C²  iff  2^(SHIFT+4k-n) A(T) <= 1,
# A(T) = 243 T π² (π+124·2^-4097)².
SHIFT = 9 + 6 * 4097 + 3 * 4105 - 26
assert SHIFT == 36880


def atan_bounds(q):
    """S atan(1/q)의 교대급수 40항을 항별로 내린다. 나머지는 0 이상 1 미만."""
    assert q >= 5 and S < 81 * q**81
    lo = sum((S if j % 2 == 0 else -S) // ((2*j+1) * q**(2*j+1))
             for j in range(40))
    return lo, lo + 41


def factors():
    # 마친 공식 π=16 arctan(1/5)-4 arctan(1/239).
    a, b = atan_bounds(5)
    c, d = atan_bounds(239)
    p, q = 16*a - 4*d, 16*b - 4*c
    assert 3*S < p < q < 4*S and 124*S < 1 << 4097
    # A(T)/T의 하한과 상한, 공통 분모는 S^4.
    return 243 * p**4, 243 * q**2 * (q+1)**2


def grid_root():
    # g/S <= (2^13 T400)^(1/400) < (g+1)/S.
    target = T400 << (13 + 400*BITS)
    lo, hi = 0, 1 << ((target.bit_length()+399)//400)
    while lo+1 < hi:
        mid = (lo+hi)//2
        if mid**400 <= target:
            lo = mid
        else:
            hi = mid
    assert lo**400 <= target < (lo+1)**400
    return lo


def printed_time(text):
    # i>=1의 원본 십진 표기는 모두 정수이다. 유효숫자만 파싱한다.
    m, exp = text.lower().split('e')
    a, _, b = m.partition('.')
    scale = int(exp)-len(b)
    assert scale >= 0 and (a+b).isdigit()
    return int(a+b)*10**scale


def source_rows():
    with open('MathScope_fixed_T_n.csv', newline='', encoding='utf-8-sig') as f:
        rows = [(r['T'], r['n'], r['source']) for r in csv.DictReader(f)]
    fields = ''.join(','.join(r)+'\n' for r in rows).encode('ascii')
    assert sha256(fields).hexdigest() == '0297f5f7d30a170e04b8f532d964876249a986f615d8dd087a24ee1449fbfcc6'
    times = list(dict.fromkeys(r[0] for r in rows))
    assert len(rows) == 401*27 and len(times) == 401
    assert printed_time(times[-1]) == T400
    unknown = [(t, n) for t, n, status in rows if status == 'unknown']
    assert len(unknown) == 10777
    assert unknown[10773:] == [(times[400], n) for n in ('1', '2', '4', '8')]
    return times, unknown[:10773]


def cutoffs(times):
    # T_i의 두 격자 각각에서 J=ceil(log2 A(T_i))를 정수 비교로 인증한다.
    # 하한이 2^(J-1)보다 크고 상한이 2^J 이하여야 한다.
    g = grid_root()
    a, b = factors()
    lower = upper = 1
    result = {'exact': {}, 'printed': {}}
    for i in range(1, 400):
        lower *= g
        upper *= g+1
        t = printed_time(times[i])
        for grid, l, r, shift in (('exact', lower, upper, 13+i*BITS),
                                   ('printed', t, t, 0)):
            low, high = a*l, b*r
            exponent = (high-1).bit_length()
            assert 1 << (exponent-1) < low <= high <= 1 << exponent, (grid, i)
            result[grid][i] = exponent - shift - 4*BITS
    return result


def expected_rows():
    times, rows = source_rows()
    bounds = cutoffs(times)
    for grid, cut in bounds.items():
        expected = {}
        for row_id, (t, n) in enumerate(rows, 1):
            i = 1 + (row_id-1)//27
            assert t == times[i] and 1 <= i <= 399
            # 4k <= n-SHIFT-J 이므로 음수에서도 내림 나눗셈을 쓴다.
            limit = int(n)-SHIFT-cut[i]
            k = limit//4
            assert 4*k <= limit < 4*(k+1)
            expected[str(row_id)] = (str(i), t, n, grid, str(k))
        yield grid, expected


def check():
    verified = {}
    for grid, expected in expected_rows():
        path = 'tail_'+grid+'.csv'
        seen = set()
        values = []
        with open(path, newline='', encoding='utf-8-sig') as f:
            data = csv.DictReader(f)
            names = ('i', 'T_display', 'n', 'grid', 'k')
            assert len(set(data.fieldnames)) == len(data.fieldnames)
            assert set(('original_id',)+names) <= set(data.fieldnames)
            for r in data:
                key = r['original_id']
                assert key in expected and key not in seen, (grid, key)
                actual = tuple(r[name] for name in names)
                assert actual == expected[key], (grid, key, actual, expected[key])
                seen.add(key)
                values.append(int(r['k']))
        assert seen == set(expected) and len(seen) == 10773
        verified[grid] = dict(rows=len(seen), min_k=min(values), max_k=max(values),
                              negative=sum(k < 0 for k in values),
                              zero=values.count(0), positive=sum(k > 0 for k in values))
        if grid == 'exact':
            exact = expected
        else:
            assert all(row[-1] == exact[key][-1] for key, row in expected.items())
    print(json.dumps(dict(bits=BITS, same_k=True, verified=verified), indent=2))


if __name__ == '__main__':
    check()
