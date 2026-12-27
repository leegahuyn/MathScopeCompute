"""전체 10,777개에 대한 산술 검사. 해의 값을 추정치로 채우지 않는다."""
from collections import Counter
import csv
import hashlib
import json
from pathlib import Path
import sys
import flint
from flint import arb as F, ctx
from local_check import enc, log
from post20_interval import decide, fixed_prefix, Evidence, REG, BLOW, OPEN, PASS

if not __debug__:
    raise RuntimeError('일반 모드의 Python이 필요하다.')

METRICS = ('log2_s', 'log2_h', 'B', 'B_plus', 'log2_R_if_P', 'log2_loss_floor',
           'log2_stopped_low_last', 'log2_y_critical', 'log2_y_blowup', 'log2_blowup_cost')
BASE = ['original_id', 'i', 'T_display', 'n', 'grid', 'category', 'p_test',
        'actual_Lambda_upper', 'entry_test', 'regular_test', 'blowup_test', 'continued_to_s', 'actual_R_lt_1', 'continued_to_T',
        'actual_limit', 'status', 'reason']
EXPECTED = {'ORIGINAL_POSITIVE':3622, 'IMPROVED_ONLY':2, 'NONPOSITIVE':7153}
P_COUNTS = {'SUFFICIENT':3622, 'INSUFFICIENT':7151, 'OUTSIDE_HORIZON':4}


def read_csv(path):
    with Path(path).open(encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def inputs(source):
    raw = read_csv(source)
    assert len(raw) == 401*27
    levels = [int(row['n']) for row in raw[:27]]
    assert levels == sorted(set(levels)) and levels[0] == 1
    rows = []
    times = set()
    for m,row in enumerate(raw):
        i,j = divmod(m,27)
        assert int(row['n']) == levels[j] and row['T'] == raw[27*i]['T']
        if j == 0:
            assert row['T'] not in times
            times.add(row['T'])
        included = 1 <= i < 400 or (i == 400 and j < 4)
        assert included == (row['source'] == 'unknown')
        if included:
            rows.append((i,row['T'],levels[j]))
    assert len(rows) == len(set(rows)) == 10777
    return rows


def solve(rows, grid, bits):
    ctx.prec=bits
    pi=F.pi()
    two=F(2)
    mu=two**-4105
    L=pi*two**4097
    E=(2*L)**3*(1+124/L)
    c=(6912*pi**4*mu**3).sqrt()
    k=two**-20480
    eps=two**-32
    rho=F(99)/100
    J=5*(2+4*eps).exp()*rho**99/(2*(1-F(4)**-5))
    horizon=two**F('44981.7')
    start=two**-13
    end=F(5806688)*10**13568
    # 원식의 400제곱근과 CSV의 십진 문자열을 독립적으로 읽는다.
    ratio=(end/start).root(400)
    prefix=fixed_prefix()
    result=[]
    times={}
    for j,(i,txt,n) in enumerate(rows,1):
        if i not in times:
            T = (F(txt) if grid=='printed' else
                 (end if i==400 else start*ratio**i))
            assert T>times.get(i-1,start)
            times[i]=T
        T=times[i]
        x=two**(-n)
        s=T*(1-x)
        h=T*x
        assert s>two**98 and h>0
        b=E*h.sqrt()/(mu*c*s)
        B=-b.log()/2
        plus=B+F(1)/2
        assert B>0 or B<0
        assert plus>0 or plus<0
        category=('ORIGINAL_POSITIVE' if B>0 else
                  'IMPROVED_ONLY' if plus>0 else 'NONPOSITIVE')
        if T<horizon:
            assert i<=399
            p_bound=log(J*b)
            assert p_bound<0 or p_bound>0
            p_test='SUFFICIENT' if p_bound<0 else 'INSUFFICIENT'
            if p_test=='SUFFICIENT':
                assert J*b<F('.834')
        else:
            assert i==400 and s>horizon
            p_bound=None
            p_test='OUTSIDE_HORIZON'
        # R >= 1 이면서 s에 도달한 경우의 필요조건
        loss=4*mu*c*T.sqrt()*(1-x.sqrt())/E
        assert 0<loss<1
        low=(k**3*s*E/(180*pi**2*mu)).sqrt()
        decision=decide(s,h,mu,E,c,prefix)
        # (P)를 실제 해의 증거와 분리한 가정하의 분기 시험
        if T<horizon:
            if_P=decide(s,h,mu,E,c,Evidence(horizon,F(2)**15775,y_max=J*E/(mu*s)))
            assert if_P.status==REG
            assert (if_P.actual_R_lt_1=='YES')==(p_test=='SUFFICIENT')
        cost=4*mu*c*s.sqrt()/E
        assert loss<cost or n>bits  # h/T가 너무 작으면 두 구간이 겹친다.
        assert cost<1
        values=[log(s),log(h),B,plus,p_bound,log(loss),log(low),
                log(c/h.sqrt()),log(E/(4*mu*h)),log(cost)]
        assert len(values)==len(METRICS)
        key=(j,i,txt,n,grid,category,p_test,decision)
        result.append((key,values))
    assert len(times)==400 and times[399]<horizon<times[400]
    return result


def export(grid, rows):
    results=[solve(rows,grid,prec) for prec in (300,600,1200)]
    ctx.prec=1200
    path=Path('all10777_'+grid+'.csv')
    prior=read_csv('local_'+grid+'.csv')
    previous=read_csv('strain_'+grid+'.csv')
    pos=[]
    cats=Counter()
    ptests=Counter()
    states=Counter()
    reasons=Counter()
    reached=0
    pairs=0
    extra=[]
    keys=[]
    with path.open('w',encoding='utf8',newline='') as out:
        writer=csv.writer(out)
        writer.writerow(BASE+[m+'_'+side for m in METRICS for side in ('lo','hi')])
        for (a,v),(b,w),(d,z),old in zip(*results,prior,strict=True):
            assert a==b==d
            j,i,txt,n,_,category,p_test,decision=a
            states[decision.status]+=1
            reasons[decision.reason]+=1
            reached+=decision.entry_test==PASS
            assert (int(old['i']),old['T_display'],int(old['n']),old['grid'])==(i,txt,n,grid)
            assert F(old['strain_budget_lo'])<z[2]<F(old['strain_budget_hi'])
            assert (old['positive_strain_budget']=='1')==(category=='ORIGINAL_POSITIVE')
            keys.append((j,i,n,category,p_test))
            cats[category]+=1
            ptests[p_test]+=1
            if category=='ORIGINAL_POSITIVE':
                pos.append(j)
            if category=='IMPROVED_ONLY':
                extra.append((i,n))
            numbers=[]
            for name,u1,u2,u3 in zip(METRICS,v,w,z,strict=True):
                if u1 is None:
                    assert name=='log2_R_if_P' and i==400 and u2 is u3 is None
                    numbers.extend(['',''])
                    continue
                assert u1.overlaps(u2) and u1.overlaps(u3) and u2.overlaps(u3)
                numbers.extend(enc(u1.union(u2).union(u3)))
                pairs+=1
            writer.writerow([*a[:-1],'',*decision.fields(),*numbers])
    assert pos==[int(r['original_id']) for r in previous]
    assert extra==[(391,1024),(400,8)]
    assert pairs==len(METRICS)*len(rows)-4
    assert cats==EXPECTED and ptests==P_COUNTS
    assert [r[0] for r in keys if r[-1]=='SUFFICIENT']==pos
    return keys,dict(rows=len(rows),time_groups=400,category_counts=dict(cats),p_counts=dict(ptests),
                     overlap_pairs=pairs, precision_pairs=3*pairs,
                     regular=states[REG], blowup=states[BLOW], unresolved=states[OPEN],
                     reason_counts=dict(reasons), reached_s=reached,
                     regular_if_P=sum(ptests[k] for k in ('SUFFICIENT','INSUFFICIENT')), sha256=digest(path))


def run(src):
    rows=inputs(src)
    report=dict(source_sha256=digest(src),precision_bits=[300,600,1200],flint=flint.__version__,
                metrics=METRICS,grids={},scope='초기 증명과 양방향 구간 검사. (P) 가정 아래의 결과는 실제 판정과 분리한다.')
    payload=Path('all10777_data.json')
    previous=None
    with payload.open('w',encoding='utf8',newline='\n') as out:
        out.write('{\n')
        for grid in ('exact','printed'):
            keys,stats=export(grid,rows)
            if previous is not None:
                assert keys==previous
                out.write(',\n')
            previous=keys
            report['grids'][grid]=stats
            data=read_csv('all10777_'+grid+'.csv')
            assert len(data)==len(rows) and all(r['status']=='UNRESOLVED' and not r['actual_Lambda_upper'] for r in data)
            out.write(json.dumps(grid)+': [\n')
            out.write(',\n'.join(json.dumps(r,separators=(',',':')) for r in data))
            out.write('\n]')
        out.write('\n}\n')
    report['data_sha256']=digest(payload)
    return report


if __name__=='__main__':
    report=run(Path(sys.argv[1]) if len(sys.argv)>1 else Path('MathScope_fixed_T_n.csv'))
    data=json.dumps(report,ensure_ascii=False,indent=2)+'\n'
    Path('all10777_summary.json').write_text(data,encoding='utf8',newline='\n')
    print(data,end='')
