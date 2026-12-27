"""원본에서 각 구간을 구성해 실제 검사와 조건부 검사를 분리한다."""
import csv,json,flint
from collections import Counter
from pathlib import Path
from flint import arb as A,ctx
from post20_grid import inputs,read_csv,digest
from local_check import log,enc
from decision_grid import BASE as OLD
from reach_guard import constants,mesh,budget,assess,Evidence,PASS,OPEN,UNKNOWN,REG,BLOW
from reach_late import certify

if not __debug__:
    raise RuntimeError('일반 모드에서 실행하시오.')

THROUGH='0.23'
CUT='0.441131'
BASE=OLD+('mesh_bits','regular_test','blowup_test','if_Pav_to_s','if_Pav_to_T','production_test')
METRICS=('log2_s','log2_h','log2_entry_gap','log2_cut_over_s','log2_restart_y',
         'log2_loss_fraction','log2_production_y','P_budget','P_budget_T',
         'log2_preceding_loss','log2_bridge_over_h','R_upper_all_Leray_Hopf')


def setup(bits):
    pars=constants(bits)
    late=certify(bits)
    assert late['cut']<A(CUT)<A('.467')
    return pars,late


def compute(rows,grid,bits,info):
    ctx.prec=bits
    pars,late=info
    mu,V,E,c,C,H=pars
    u=A(THROUGH)
    assert u>A('.2035')
    proof=Evidence(u,2*V)
    restart=u+(C/proof.y_through)**2
    top=A(5806688)*10**13568
    stop=late['cut']*top
    ratio=(top*8192).root(400)
    data=[]
    prior=A(0)
    for j,(i,txt,n) in enumerate(rows,1):
        if n==1:
            T=A(txt) if grid=='printed' else top if i==400 else ratio**i/8192
            assert T/2>prior
            prior=T
        h=T*A(2)**-n
        s=T*(1-A(2)**-n)
        assert h>0 and s>A(2)**98 and n>=1
        # 실제 고정해에서 검증한 구간만 전달한다. 뒤의 두 호출은 가정 아래의 검사다.
        d=assess(s,h,proof,pars,stop,averaged_until=u)
        by_start=assess(s,h,proof,pars,stop,averaged_until=s)
        by_end=assess(s,h,proof,pars,stop,averaged_until='T')
        assert by_end.status==REG and by_start.entry_test==PASS
        excluded=stop<s
        assert excluded or T<stop
        local=event=ratio_test=UNKNOWN
        lam=''
        ra=None
        if excluded:
            if d.status==BLOW:
                raise ValueError('폭발과 배제가 충돌한다')
            event='EXCLUDED'
            local=REG
            assert T.overlaps(top) and i==400
            out=late['rows'][n]
            ra=out['R']
            assert ra>0 and (ra<1 or ra>1)
            if ra<1:
                ratio_test='YES'
            if out['Lambda'] is not None:
                lam=str(int(out['Lambda'].ceil().unique_fmpz()))
            m=0
        else:
            m=mesh(h,mu,E)
            assert m>32 and (by_start.status==REG)==(h<(C/H)**2)
        reason='BEFORE_START_OR_GLOBAL' if excluded and d.status==OPEN else d.reason
        entry='YES' if d.entry_test==PASS else d.entry_test
        end='YES' if d.status==REG else 'NO' if d.status==BLOW or d.reason=='STOPPED_BY_START' else UNKNOWN
        key=(j,i,txt,n,grid,entry,end,d.status,event,local,ratio_test,lam,reason,m,
             d.regular_test,d.blowup_test,'YES' if by_start.status==REG else UNKNOWN,
             'YES' if by_end.status==REG else UNKNOWN,UNKNOWN if proof.y_min is None else d.blowup_test)
        vals=(log(s),log(h),log(s/restart),log(stop/s),log(C/h.sqrt()),
              log(4*mu*C*s.sqrt()/E),log(E/(4*mu*h)),budget(s),budget(T),
              log(4*mu*C*h.sqrt()*(A(2).sqrt()-1)/E),log((C/H)**2/h),ra)
        data.append((key,vals))
    return data


def run(grid,rows,info):
    tables=[compute(rows,grid,bits,a) for bits,a in info.items()]
    ctx.prec=1200
    previous=read_csv('decision_'+grid+'.csv')
    count=0
    stats={k:Counter() for k in BASE[5:11]+BASE[14:]}
    labels=[]
    exponents=[]
    bridge=[]
    output=Path('reach_'+grid+'.csv')
    with output.open('w',encoding='utf8',newline='') as f:
        out=csv.writer(f,lineterminator='\n')
        out.writerow(list(BASE)+[k+'_'+s for k in METRICS for s in ('lo','hi')])
        for (key,x),(key2,y),(key3,z),old in zip(*tables,previous,strict=True):
            assert key==key2==key3
            assert tuple(str(v) for v in key[:5])==tuple(old[k] for k in BASE[:5])
            assert len(key)==len(BASE)
            row=dict(zip(BASE,key,strict=True))
            if old['first_blowup_in_window']==UNKNOWN:
                exponents.append(row['mesh_bits'])
                if row['if_Pav_to_s']=='YES':
                    bridge.append(row['original_id'])
            else:
                assert old['first_blowup_in_window']==row['first_blowup_in_window']=='EXCLUDED'
                assert x[-1]<A(old['R_upper_all_Leray_Hopf_lo'])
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
    assert len(exponents)==10773 and count==10777*11+4
    return labels,dict(rows=len(rows),values=count,overlaps=3*count,
                       sha256=digest(output),outcomes=stats,retested=len(exponents),
                       mesh_range=[min(exponents),max(exponents)],bridge=len(bridge),
                       bridge_first=bridge[:3],bridge_last=bridge[-3:])


if __name__=='__main__':
    src=Path('MathScope_fixed_T_n.csv')
    rows=inputs(src)
    summary=dict(input_sha256=digest(src),bits=[300,600,1200],flint=flint.__version__,grids={})
    summary.update(through=THROUGH,cut=CUT)
    info={bits:setup(bits) for bits in summary['bits']}
    first=None
    for grid in ('exact','printed'):
        keys,report=run(grid,rows,info)
        if first is None:
            first=keys
        else:
            assert first==keys
        summary['grids'][grid]=report
        print(grid,json.dumps(report,ensure_ascii=False),flush=True)
    Path('reach_summary.json').write_text(json.dumps(summary,indent=2,ensure_ascii=False)+'\n')
