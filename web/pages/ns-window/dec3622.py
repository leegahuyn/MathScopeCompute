#!/usr/bin/env python3
"""Independent Decimal check for the original 3,622 positive-budget samples.

Usage: python3 dec3622.py [directory containing MathScope_fixed_T_n.csv,
local_exact.csv, local_printed.csv, strain_exact.csv, strain_printed.csv] [optional path to MathScope_fixed_T_n.csv]. Python 3.11+, no third-party library.
All operations here are for cross-checks only. This is not interval arithmetic.
No PDE values or existence at the observation times are inferred.
"""
from collections import Counter
from decimal import Decimal as D, localcontext
from pathlib import Path
import csv
import sys

if not __debug__:
    raise RuntimeError("Assertions must be enabled")


def pi_agm():
    a, b, t, p = D(1), D(1)/D(2).sqrt(), D('0.25'), D(1)
    for _ in range(9):
        nxt = (a+b)/2
        t -= p*(a-nxt)**2
        a,b,p = nxt,(a*b).sqrt(),p*2
    assert abs(a-b) < D('1e-106')
    return (a+b)**2/(4*t)


def read_csv(path):
    with path.open('r', encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))


def show(key, x):
    i,n = key
    print(f" i={i}, n={n}, threshold={x[0]:.19f}, mean={x[1]:.19E}, s~{x[2]:.16E}, h~{x[3]:.16E}")


def audit(src, grid, rows):
    pi = pi_agm()
    two = D(2)
    ln2 = two.ln()
    L = pi*two**4097
    # Algebraic reduction without square roots: b^2 = C q / (T (1-q)^2).
    C = two**(6*4098+5*4105)*pi**2*(1+124/L)**2/6912
    start = two**-13
    end = D("5.806688e13574")
    ratio = (end/start)**D('0.0025')
    target = read_csv(src / f"local_{grid}.csv")
    assert len(target)==len(rows)==10777
    qmap = {n:two**-n for _,_,n in rows}
    times = {i:start*ratio**i if grid=='exact' else D(t) for i,t,n in rows}
    assert abs(times[400]/end-1)<D("1e-106")
    pos = {}
    extra = []
    for (i,txt,n), r in zip(rows,target,strict=True):
        assert (i,txt,n,grid) == (int(r['i']),r['T_display'],int(r['n']),r['grid'])
        q = qmap[n]
        T = times[i]
        b2 = C*q/(T*(1-q)**2)
        assert (b2<1) == (r['positive_strain_budget']=='1')
        assert (b2<D("0.25")) == (r['nontrivial_window_bound']=='1')
        assert not r['actual_ratio_upper'] and r['actual_below_one']==r['actual_limit']=='unknown'
        if b2>=1:
            assert D(r['strain_budget_hi']) < 0
            if b2<D(2).exp():
                extra.append((i,n))
            continue
        # h is retained separately. Do not recover h by subtracting s from T.
        h = T*q
        s = T*(1-q)
        budget = -b2.ln()/4
        mean = 2*budget/s
        assert budget>0 and mean>0 and (i,n) not in pos
        for name, val in [
                ('strain_budget',budget), ('log2_b',-2*budget/ln2),
                ('log2_s',s.ln()/ln2), ('log2_h', h.ln()/ln2)]:
            assert D(r[name+'_lo']) < val < D(r[name+'_hi']), (grid,i,n,name,val)
        # Check the mean threshold solves b^2 exp(2 mean s) = 1.
        assert abs((2*mean*s).exp()*b2-1)<D("1e-102")
        pos[i,n] = (budget,mean,s,h)
    assert extra==[(391,1024),(400,8)]
    by_t,by_n = Counter(i for i,n in pos),Counter(n for i,n in pos)
    assert len(pos)==3622 and set(by_t)==set(range(1,400))
    print(grid,'PASS: 10,777 signs, 3,622 x 4 enclosures and average identities.')
    print('counts by n', dict(sorted(by_n.items())))
    print('observations with k positive n values', dict(sorted(Counter(by_t.values()).items())))
    for n,count in by_n.items():
        assert [i for i,k in pos if k==n] == list(range(400-count,400))
    print('first'); show(next(iter(pos)), next(iter(pos.values())))
    for j,name in enumerate(['budget','mean']):
        for op in (min,max):
            key = op(pos,key=lambda k:pos[k][j])
            print(op.__name__,name,end=''); show(key,pos[key])
    for i in by_t:
        ordered = [pos[k] for k in sorted(k for k in pos if k[0]==i)]
        assert all(a[0]<b[0] and a[1]<b[1] for a,b in zip(ordered,ordered[1:]))
    return pos


def check_strain(src, grid, pos):
    """Arb 또는 기존 검산기에서 상수와 함수를 가져오지 않는다."""
    rows = read_csv(src / f'strain_{grid}.csv')
    assert len(rows) == len(pos) == 3622
    two,pi = D(2),pi_agm()
    ln2=two.ln()
    L=pi*two**4097
    E=(2*L)**3*(1+124/L)
    mu=two**-4105
    cap=1+D(31*169)/(64*L)
    one=D(1)
    floor_shift=1+11*ln2
    offset=E.ln()-(D(6912)*pi**4*mu**3).ln()/2
    lc=(E/(90*pi**2*mu)).ln()-61440*ln2
    totals=Counter()
    first={}
    for j,(row,((i,n),(B,mean,s,h))) in enumerate(zip(rows,pos.items(),strict=True),1):
        assert (int(row['positive_id']), int(row['i']), int(row['n']), row['grid']) == (j,i,n,grid)
        assert not row['actual_Lambda_upper'] and row['status']=='UNRESOLVED'
        assert all(row[key]=='UNKNOWN' for key in ('continued_to_s','continued_to_T','actual_R_lt_1','actual_limit'))
        J=B+one/2
        ls,lh=s.ln(),h.ln()
        z=min(cap,one/(2*mu*s))
        P=mu*s*z-(offset+lh/2+z.ln())/2
        l_low=(ls+lc)/2
        l_ratio=D('2.5').ln()+D('1.02')-2*B
        l_floor=-2*B-floor_shift
        visc=70000+1600*mu
        source=visc+4*mu*L*(1+s)**2
        full=(1+s*source)/L
        values={
            'log2_s':ls/ln2, 'log2_h':lh/ln2, 'B':B, 'B_plus':J,
            'log2_mean_target':mean.ln()/ln2, 'log2_mean_plus':(2*J/s).ln()/ln2,
            'B_prefix':P, 'log2_stopped_low_full':l_low/ln2,
            'log2_stopped_low_last':l_low/ln2-one/2,
            'log2_conditional_R':l_ratio/ln2,'log2_dist_floor':l_floor/ln2,
            'log2_collar':full.ln()/ln2}
        assert len(values)==12
        first_n,log_r=first.setdefault(i,(n,l_ratio))
        assert first_n==int(row['group_first_n']) and log_r<0
        q=two**(first_n-n)
        grouped=log_r+((first_n-n)*ln2-(1-(2*log_r).exp()*(1-q)).ln())/2
        values.update(B_plus_300=J,B_plus_600=J,log2_group_R_if_band=grouped/ln2)
        for name,val in values.items():
            assert D(row[name+'_lo'])<val<D(row[name+'_hi']), (grid,i,n,name,val)
        flags=[('prefix_test_excluded',P<1408),('prefix_test_excluded_2800',P<2800),
               ('collar_test',s<two**1400 and full.ln()<l_floor),
               ('collar_test_short',((1+64*J*source/s)/L).ln()<l_floor),
               ('collar_test_viscous',((1+64*J*visc)/L).ln()<l_floor),
               ('heat_test',s>=two**4130)]
        for key,condition in flags:
            assert int(row[key])==condition, (grid,i,n,key)
            totals[key]+=int(condition)
    assert len(first)==399
    counts=list(totals.values())
    assert counts==[573,1099,24,57,599,3406]
    print(grid,'115자리 Decimal 대조 통과. 지표 12개 × 3,622행, 별도 문턱 두 열 및 Miller 전파, 여섯 조건',counts)


def main(src):
    input_csv = Path(sys.argv[2]) if len(sys.argv)>2 else src/'MathScope_fixed_T_n.csv'
    grid = read_csv(input_csv)
    assert len(grid)==10827
    rows=[(k//27,r['T'],int(r['n'])) for k,r in enumerate(grid) if r['source']=='unknown']
    assert len({(i,n) for i,t,n in rows})==len(rows)==10777
    with localcontext() as ctx:
        ctx.prec = 115
        exact = audit(src,'exact',rows)
        printed = audit(src,'printed',rows)
        assert exact.keys()==printed.keys()
        check_strain(src,'exact',exact)
        check_strain(src,'printed',printed)
        db = max(abs(v[0]-printed[k][0]) for k,v in exact.items())
        dm = max(abs(v[1]/printed[k][1]-1) for k,v in exact.items())
        print(f"Grid drift: absolute threshold {db:.10E}, relative mean {dm:.10E}")
        assert db < min(v[0] for v in exact.values()) and dm < 1
        for k,v in exact.items():
            alt=printed[k]
            assert abs(v[0]-alt[0]-(v[2]/alt[2]).ln()/4) < D('1e-105')
            assert abs((v[1]/alt[1])-(v[0]/alt[0])*(alt[2]/v[2])) < D('1e-105')
        print("두 격자의 양의 문턱 표본은 같다. 후기 변형률과 도달 여부는 미확인이다.")


if __name__=='__main__':
    main(Path(sys.argv[1]) if len(sys.argv)>1 else Path('.'))
