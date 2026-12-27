"""두 시간 정의에서 강해의 도달과 개별 구간의 정칙성을 구분하여 전수 판정한다."""
from collections import Counter
import csv
import json
from pathlib import Path
import flint
from flint import arb as A,ctx
from decision_energy import certify,at_last
from decision_guard import checked,Evidence,UNKNOWN,REG,BLOW,OPEN
from local_check import log,enc
from post20_grid import inputs,read_csv,digest

if not __debug__:
    raise RuntimeError('일반 Python이 필요하다.')

BASE=('original_id','i','T_display','n','grid','continued_to_s','continued_to_T',
      'initial_strong_status','first_blowup_in_window','all_Leray_Hopf_on_closed_window',
      'R_lt_1_for_all_Leray_Hopf','Lambda_upper_for_all_Leray_Hopf','reason')
METRICS=('log2_s','log2_h','log2_entry_gap','log2_cut_over_s','log2_restart_y',
         'log2_abs_G_relative_lower','G_relative_upper_if_finite','G_relative_lower_if_global',
         'R_upper_all_Leray_Hopf')


def compute(rows,grid,bits):
    times,cut,gain=certify(bits)
    pi=A.pi()
    V=(A(2)**4098*pi)**3
    E=V*(1+124/(A(2)**4097*pi))
    mu=A(2)**-4105
    c=(6912*pi**4*mu**3).sqrt()
    u=A(407)/2000
    proof=Evidence(u,V*(1+u**2/4+A(2)**-2018))
    restart=u+(c*gain/proof.y_through)**2
    top=A(5806688)*10**13568
    stop=cut*top
    ratio=(top*8192).root(400)
    data=[]
    for j,(i,txt,n) in enumerate(rows,1):
        T=A(txt) if grid=='printed' else top if i==400 else ratio**i/8192
        h=T*A(2)**-n
        s=T*(1-A(2)**-n)
        assert h>0 and s>A(2)**98
        d=checked(s,h,mu,E,c,proof,gain=gain)
        N=(u+c**2/(proof.y_through+c/h.sqrt())**2-s)/h
        assert N<0
        excluded=stop<s
        assert excluded or stop>s
        finite=((stop-s)/h).min(A(2))
        global_floor=A(1)
        ra=None
        local=event=ratio_test=UNKNOWN
        lam=''
        if excluded:
            assert i==400 and T.overlaps(top) and finite<0
            if d.status==BLOW:
                raise ValueError('폭발 증거 충돌')
            event='EXCLUDED'
            local='CERTIFIED_REGULAR'
            ra,rt=at_last(n,times,gain)
            global_floor=1+1/(1+rt)**2
            assert global_floor>1 and (ra<1 or ra>1)
            if ra<1:
                ratio_test='YES'
            if s/2>stop:
                assert n in (4,8)
                lam=str(2**32)
            reason='BEFORE_START_OR_GLOBAL' if d.status==OPEN else d.reason
        else:
            assert i<400 and T<stop and finite>1
            reason=d.reason
        entry='YES' if d.entry_test=='PASS' else d.entry_test
        end='YES' if d.status==REG else 'NO' if d.status==BLOW or d.reason=='STOPPED_BY_START' else UNKNOWN
        key=(j,i,txt,n,grid,entry,end,d.status,event,local,ratio_test,lam,reason)
        vals=(log(s),log(h),log(s/restart),log(stop/s),log(c*gain/h.sqrt()),
              log(-N),finite,global_floor,ra)
        data.append((key,vals))
    return data


def run(grid,rows):
    tables=[compute(rows,grid,bits) for bits in (300,600,1200)]
    ctx.prec=1200
    previous=read_csv('all10777_'+grid+'.csv')
    count=0
    stats={k:Counter() for k in BASE[5:11]}
    labels=[]
    output=Path('decision_'+grid+'.csv')
    with output.open('w',encoding='utf8',newline='') as f:
        out=csv.writer(f,lineterminator='\n')
        out.writerow(list(BASE)+[k+'_'+s for k in METRICS for s in ('lo','hi')])
        for (key,x),(key2,y),(key3,z),old in zip(*tables,previous,strict=True):
            assert key==key2==key3
            assert tuple(str(v) for v in key[:5])==tuple(old[k] for k in BASE[:5])
            assert len(key)==len(BASE)
            row=dict(zip(BASE,key,strict=True))
            for k in stats:
                stats[k][row[k]]+=1
            labels.append(key[:4]+key[5:])
            outvals=[]
            for k,a,b,c in zip(METRICS,x,y,z,strict=True):
                if a is None:
                    assert b is c is None and k=='R_upper_all_Leray_Hopf' and key[1]<400
                    outvals+=['','']
                else:
                    assert a.overlaps(b) and b.overlaps(c) and a.overlaps(c)
                    outvals.extend(enc(a.union(b).union(c)))
                    count+=1
            out.writerow([*key,*outvals])
    assert count==10777*8+4
    return labels,dict(rows=len(rows),values=count,overlaps=3*count,
                       sha256=digest(output),outcomes=stats)


if __name__=='__main__':
    src=Path('MathScope_fixed_T_n.csv')
    rows=inputs(src)
    summary=dict(input_sha256=digest(src),bits=[300,600,1200],flint=flint.__version__,grids={})
    first=None
    for grid in ('exact','printed'):
        keys,report=run(grid,rows)
        if first is None:
            first=keys
        else:
            assert first==keys
        summary['grids'][grid]=report
        print(grid,json.dumps(report,ensure_ascii=False),flush=True)
    Path('decision_summary.json').write_text(json.dumps(summary,indent=2,ensure_ascii=False)+'\n')
