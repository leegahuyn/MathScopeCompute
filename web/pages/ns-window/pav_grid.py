"""우선 985개, 나머지 미결 표본, 후기 대조군의 순서로 두 격자를 검산한다."""
import csv, json, flint
from collections import Counter
from pathlib import Path
from flint import arb as A,ctx
from post20_grid import inputs,read_csv,digest
from local_check import log,enc
from pav_control import constants,prefix,test_window,tail,Evidence,REG,BLOW,UNKNOWN,PASS,ball,LIMIT

if not __debug__:
    raise RuntimeError("일반 모드로 실행한다.")

THROUGH='0.2364'
BASE=('original_id','i','T_display','n','grid','priority','continued_to_s','continued_to_T',
      'initial_strong_status','first_blowup_in_window','all_Leray_Hopf_on_closed_window',
      'pav_certified_to_s','regular_test','blowup_test','band_small','pav_tail_if_start',
      'prior_penetration','reason')
METRICS=('log2_entry_gap','log2_restart_y','log2_production_y','log2_loss_fraction',
         'log2_h_over_d','log2_band_mass','log2_growth_y','log2_h','log2_s','log2_pav_window','log2_stopped_R')


def compute(rows,grid,bits,order):
    mu,V,E,c,C,H=pars=constants(bits)
    u,Du=prefix(THROUGH)
    ev=Evidence(u,V*(1+u*u/4+A(2)**-1000))
    restart=u+(C/ev.y_through)**2
    top=A(5806688)*10**13568
    stop=A('.441131')*top
    ratio=(top*8192).root(400)
    d=(C/H)**2
    K=A(2)**24000
    pi=A.pi()
    rate_E=(E*K**5/(300*pi**2)).sqrt()
    rate_H=(H*K**3/(180*pi**2)).sqrt()
    data={}
    for j in order:
        i,txt,n=rows[j-1]
        T=A(txt) if grid=='printed' else top if i==400 else ratio**i/8192
        h=T*A(2)**-n
        s=T*(1-A(2)**-n)
        assert h>0 and s>A(2)**98 and ((T<ball(LIMIT) and T<stop) or s>stop)
        result=test_window(s,h,ev,pars,stop,until=u)
        excluded=s>stop
        if excluded and result.status==BLOW:
            raise ValueError('후기 정칙성과 폭발 판정의 충돌')
        assert h<d or h>d
        priority=not excluded and h<d
        mass=h*rate_E
        assert mass<A(2)**-38 or mass>A(2)**-38
        small=mass<A(2)**-38
        if small:
            assert priority and 2*h*(rate_E+2)<A(2)**-37
        q=R=None
        can_bridge=can_tail=False
        if priority:
            q0,R=tail(h,pars)
            q=q0.min(h*rate_H).min(mass)
            # 실제 입증 범위에 섞지 않고 독립적으로 조건부 검사한다.
            can_bridge=(A(2)**25*h<d and A(2)**25*h<T/2)
            can_tail=(R<A('.017') and q<A('.0081'))
            assert q>0 and q<A('.00217') and q0<A('.0081') and R>0
            assert 2*(rate_H+2)*h<A('.00434')
            assert can_bridge and can_tail and test_window(s,h,ev,pars,stop,until=s).status==REG
        yn=lambda b:'YES' if b else UNKNOWN
        key=(j,i,txt,n,grid,'YES' if priority else 'NO',
             'YES' if result.entry_test==PASS else result.entry_test,
             'YES' if result.status==REG else 'NO' if result.status==BLOW else UNKNOWN,
             result.status,'EXCLUDED' if excluded else UNKNOWN,REG if excluded else UNKNOWN,
             yn(s<u),result.regular_test,result.blowup_test,yn(small),yn(can_tail),yn(can_bridge),
             'BEFORE_START_OR_GLOBAL' if excluded else result.reason)
        vals=(log(s/restart),log(C/h.sqrt()),log(E/(4*mu*h)),log(4*mu*C*s.sqrt()/E),
              log(h/d),log(mass),log(2*C/h.sqrt()),log(h),log(s),
              log(q) if priority else None,log(R) if priority else None)
        data[j]=(key,vals)
    return data


def run(rows,grid):
    prev=read_csv('reach_'+grid+'.csv')
    assert len(prev)==len(rows)==10777
    order=sorted(range(1,len(rows)+1),key=lambda j:(
        int(prev[j-1]['i'])==400,prev[j-1]['if_Pav_to_s']!='YES',j))
    tables=[compute(rows,grid,b,order) for b in (300,600,1200)]
    ctx.prec=1200
    stats={k:Counter() for k in BASE[5:]}
    path=Path('pav_'+grid+'.csv')
    targets=[]
    small=[]
    labels=[]
    count=0
    with path.open('w',encoding='utf8',newline='') as f:
        out=csv.writer(f,lineterminator='\n')
        out.writerow(list(BASE)+[k+'_'+s for k in METRICS for s in ('lo','hi')])
        for j,old in enumerate(prev,1):
            (key,x),(key2,y),(key3,z)=(table[j] for table in tables)
            assert key==key2==key3
            row=dict(zip(BASE,key,strict=True))
            assert all(str(row[k])==old[k] for k in BASE[:5])
            assert (row['priority']=='YES')==(old['if_Pav_to_s']=='YES' and row['i']<400)
            if row['priority']=='YES':
                targets.append(j)
            if row['band_small']=='YES':
                small.append(j)
            for k in stats:
                stats[k][row[k]]+=1
            labels.append(key[:4]+key[5:])
            vals=[]
            for k,a,b,c in zip(METRICS,x,y,z,strict=True):
                if a is None:
                    assert b is c is None and k in METRICS[-2:] and row['priority']=='NO'
                    vals+=['','']
                else:
                    assert a.overlaps(b) and b.overlaps(c) and a.overlaps(c)
                    vals.extend(enc(a.union(b).union(c)))
                    count+=1
            out.writerow([*key,*vals])
    assert targets==order[:985] and order[-4:]==list(range(10774,10778))
    assert len(small)==422 and set(small)<=set(targets)
    assert count==len(rows)*9+2*len(targets)
    subset=lambda ids:dict(rows=len(ids),times=len({rows[j-1][0] for j in ids}),
                          first=ids[:3],last=ids[-3:])
    return labels,dict(rows=len(rows),retested=len(rows)-4,values=count,overlaps=3*count,
                       priority=subset(targets),small=subset(small),sha256=digest(path),outcomes=stats)


if __name__=='__main__':
    src=Path('MathScope_fixed_T_n.csv')
    rows=inputs(src)
    summary=dict(input_sha256=digest(src),bits=[300,600,1200],flint=flint.__version__,
                 through=THROUGH,priority=985,grids={})
    first=None
    for grid in ('exact','printed'):
        keys,report=run(rows,grid)
        if first is None:
            first=keys
        else:
            assert first==keys
        summary['grids'][grid]=report
        print(grid,json.dumps(report,ensure_ascii=False),flush=True)
    Path('pav_summary.json').write_text(json.dumps(summary,indent=2,ensure_ascii=False)+'\n')
