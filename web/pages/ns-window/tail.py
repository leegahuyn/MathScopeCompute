"""미결 10,773개 각각의 주파수 분리와 정칙성·첫 폭발 검사. tail.md 참조."""
from pathlib import Path
from collections import Counter
import csv
from flint import arb as A
from local_check import enc,log
from post20_grid import read_csv,inputs,digest
from pav_control import constants, prefix, Evidence, test_window, PASS, UNKNOWN, OPEN

if not __debug__:
    raise RuntimeError('일반 모드에서 실행한다.')


def check(h,C,price,reached,loss_cap,high_min,q=None):
    # 직전 구간의 고주파 소산 비율 상계, s의 고주파 y 하계,
    # T까지 정칙하다고 가정할 때 y>0이고 J의 평균이 q 이상이라는 증거
    for value in (loss_cap,high_min,q):
        if value is not None and not (value.is_finite() and value>=0):
            raise ValueError('음수 또는 비유한 경계')
    smooth=loss_cap<price
    first=reached and q is not None and q>0 and q*h*high_min**2>=C**2
    if first and smooth:
        raise ValueError('정칙성과 첫 폭발 증거 충돌')
    return (PASS if smooth else UNKNOWN, PASS if first else UNKNOWN)


def audit(C):
    for j in (-100000,0,44980):
        h=A(2)**j
        price=A(1)/8
        y=3*C/h.sqrt()
        for loss,reg in [(A(1)/9,PASS),(price,UNKNOWN),(A(1),UNKNOWN)]:
            assert check(h,C,price,False,loss,y,A(1)/4)==(reg,UNKNOWN)
        assert check(h,C,price,True,price,y,A(1)/4)==(UNKNOWN,PASS)
        assert check(h,C,price,True,price,y,A(1)/10)==(UNKNOWN,UNKNOWN)
        assert check(h,C,price,True,price,y)==(UNKNOWN,UNKNOWN)
        try:
            check(h,C,price,True,A(0),y,A(1)/4)
        except ValueError:
            continue
        raise AssertionError('증거 충돌 누락')


def compute(rows,grid,bits):
    mu,V,E,c,C,H=pars=constants(bits)
    audit(C)
    u,_=prefix('0.2364')
    ev=Evidence(u,V*(1+u**2/4+A(2)**-1000))
    top=A(5806688)*10**13568
    stop=top*A('.441131')
    g=(top*8192).root(400)
    root2=A(2).sqrt()
    for j,(i,t,n) in enumerate(rows,1):
        T=g**i/8192 if grid=='exact' else A(t)
        h=T*A(2)**-n
        s=T*(1-A(2)**-n)
        assert 1<=i<=399 and n>=1 and h>0 and s>A(2)**98 and T<stop
        # s-h=T(1-2^(1-n)) >= 0, n=1에서도 정확히 처리
        assert n==1 or s>h
        base=test_window(s,h,ev,pars,stop,until=u)
        k=int((log(C/(2*E*(2*h).sqrt()))/2).floor().unique_fmpz())
        low=A(2)**(2*k)*E
        assert -20480<k<24000
        assert low <= C/(2*(2*h).sqrt()) < 4*low
        needed=2*C*(root2-1)*h.sqrt()-h*low
        price=2*mu*needed/E
        high_s=C/h.sqrt()-low
        assert 0<price<1 and high_s>0
        assert needed>A('.4748')*C*h.sqrt()
        assert high_s>A('.6464')*C/h.sqrt()
        result=check(h,C,price,base.entry_test==PASS,A(1),A(0))
        assert result==(UNKNOWN,UNKNOWN) and base.status==OPEN
        assert base.regular_test==base.blowup_test==base.entry_test==UNKNOWN
        key=(j,i,t,n,grid,k,base.entry_test,base.regular_test,base.blowup_test,
             *result,base.status)
        yield key,(log(price),log(high_s),log(2*C/h.sqrt()))


def export(rows,grid):
    prior=read_csv('pav_'+grid+'.csv')
    assert len(prior)==10777
    name='tail_'+grid+'.csv'
    cols=['original_id','i','T_display','n','grid','k','continued_to_s','regular_test',
          'blowup_test','tail_regular_test','tail_blowup_test','initial_strong_status']
    metrics=['log2_previous_tail_loss','log2_tail_y_necessary','log2_tail_y_growth']
    values=[]
    # flint의 정밀도는 전역이므로 각 실행을 마친 뒤 다음 정밀도로 간다.
    results=[list(compute(rows,grid,b)) for b in (300,600,1200)]
    with open(name,'w',encoding='utf-8',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(cols+[m+'_'+s for m in metrics for s in ('lo','hi')])
        for (k1,a),(k2,b),(k3,c) in zip(*results,strict=True):
            assert k1==k2==k3
            old=prior[k1[0]-1]
            assert all(str(val)==old[col] for col,val in zip(cols,k1,strict=True) if col in old)
            cells=[]
            for x,y,z in zip(a,b,c,strict=True):
                assert x.overlaps(y) and y.overlaps(z) and z.overlaps(x)
                cells.extend(enc(x.union(y).union(z)))
            w.writerow([*k1,*cells])
            values.append(k1[5])
    assert len(values)==10773
    print(grid,len(values),'행, k 범위',min(values),max(values),'k>=0',sum(k>=0 for k in values))
    print('두 방향 미결',len(values),'수치',len(values)*3,'쌍별 대조',len(values)*9,digest(name))
    return values


if __name__=='__main__':
    src=inputs(Path('MathScope_fixed_T_n.csv'))
    rows=[r for r in src if r[0]<400]
    assert rows==src[:-4] and set(Counter(r[0] for r in rows).values())=={27}
    k1=export(rows,'exact')
    k2=export(rows,'printed')
    assert k1==k2
