"""Arb와 독립적으로 관측시각, 지표 및 각 판정 열을 재계산한다."""
from decimal import Decimal as D,localcontext
from hashlib import sha256
from pathlib import Path
import csv,json
from dec3622 import pi_agm

if not __debug__:
    raise RuntimeError("일반 모드에서 실행하시오.")


def rows(path):
    with open(path,encoding='utf-8-sig',newline='') as f:
        return list(csv.DictReader(f))


def check():
    pi=pi_agm()
    two=D(2)
    ln=two.ln()
    log=lambda a:a.ln()/ln
    top=D('5.806688e13574')
    mu=two**-4105
    L=pi*two**4097
    V=8*L**3
    E=V+992*L*L
    c=(6912*mu**3).sqrt()*pi**2
    C=c*512/(81*pi)
    y=two**15788
    d=(C/y)**2
    u=D('.2364')
    restart=log(u+(C/(V*(1+u*u/4+two**-1000)))**2)
    rate=60000+(log(E)-log(300*pi*pi))/2
    sub=36000+(15788-log(180*pi*pi))/2
    assert sub<rate
    lc,base,ld,Lc=log(C),log(E/mu),log(d),log(c)
    log17=log(D('.017'))
    threshold=log(D('.00217'))
    summary=json.loads(Path('pav_summary.json').read_text())
    src='MathScope_fixed_T_n.csv'
    assert summary['input_sha256']==sha256(Path(src).read_bytes()).hexdigest()
    assert D(summary['through'])==u
    sample=[(j//27,r['T'],int(r['n'])) for j,r in enumerate(rows(src)) if r['source']=='unknown']
    for g in ('exact','printed'):
        times={i:(D(t) if g=='printed' else ((top*8192).ln()*i/400).exp()/8192)
               for i,t,n in sample if n==1}
        lt={i:log(t) for i,t in times.items()}
        name='pav_'+g+'.csv'
        stats=summary['grids'][g]
        assert sha256(Path(name).read_bytes()).hexdigest()==stats['sha256']
        count=0
        target=[]
        small=[]
        for j,((i,t,n),r) in enumerate(zip(sample,rows(name),strict=True),1):
            assert (int(r['original_id']),int(r['i']),r['T_display'],int(r['n']),r['grid'])==(j,i,t,n,g)
            T=times[i]
            h=T/two**n
            s=T-h
            Ls,Lh=log(s),lt[i]-n
            assert Ls>restart
            late=s>top*D('.441131')
            priority=h<d and not late
            yn=lambda yes:'YES' if yes else 'UNKNOWN'
            assert r['priority']==('YES' if priority else 'NO')
            assert r['pav_tail_if_start']==r['prior_penetration']==yn(priority)
            assert all(r[k]=='UNKNOWN' for k in ('pav_certified_to_s','continued_to_s','continued_to_T','regular_test','blowup_test'))
            assert r['initial_strong_status']=='UNRESOLVED'
            assert r['first_blowup_in_window']==('EXCLUDED' if late else 'UNKNOWN')
            assert r['reason']==('BEFORE_START_OR_GLOBAL' if late else 'NO_ENTRY_BOUND')
            assert r['all_Leray_Hopf_on_closed_window']==('CERTIFIED_REGULAR' if late else 'UNKNOWN')
            band=Lh+rate
            assert r['band_small']==yn(band<-38)
            if band<-38:
                assert priority
                small.append(i)
            vals=dict(log2_entry_gap=Ls-restart,log2_restart_y=lc-Lh/2,
                      log2_production_y=base-2-Lh,log2_loss_fraction=2+lc+Ls/2-base,
                      log2_h_over_d=Lh-ld,log2_band_mass=band,log2_growth_y=1+lc-Lh/2,
                      log2_h=Lh,log2_s=Ls)
            if priority:
                target.append(i)
                # -ln(1-ξ) >= ξ. 이 집합에서는 주파수 상계가 항상 더 작다.
                q=Lh+sub
                R=Lh/2+15788-Lc
                assert q<(Lh-ld)/4 and q<threshold and R<log17
                assert 25+Lh<ld and 25+Lh<lt[i]-1
                vals.update(log2_pav_window=q,log2_stopped_R=R)
            else:
                for col in ('log2_pav_window','log2_stopped_R'):
                    assert r[col+'_lo']==r[col+'_hi']==''
            for key,v in vals.items():
                assert D(r[key+'_lo'])<v<D(r[key+'_hi']),(j,key,v)
                count+=1
        assert (len(target),len(set(target)),len(small),len(set(small)))==(985,399,422,300)
        assert count==stats['values']==98963
        print(g,'115자리 Decimal 대조',count,'개. 우선',len(target),'개 중 장벽 없는 국소 적분',len(small),'개')


if __name__=='__main__':
    with localcontext() as ctx:
        ctx.prec=115
        check()
