"""Arb에 의존하지 않고 115자리 Decimal과 다른 식으로 전 행을 대조한다."""
from decimal import Decimal as D, localcontext
from pathlib import Path
import csv, json
from hashlib import sha256
from dec3622 import pi_agm

if not __debug__:
    raise RuntimeError('일반 Python이 필요하다.')


def rows(name):
    with open(name,encoding='utf-8-sig',newline='') as f:
        return list(csv.DictReader(f))


def audit():
    pi=pi_agm()
    two=D(2)
    ln2=two.ln()
    log=lambda a:a.ln()/ln2
    mu=two**-4105
    L=pi*two**4097
    V=(2*L)**3
    E=V+992*L**2
    c=(6912*mu**3).sqrt()*pi**2
    C=(two**26/243*mu**3).sqrt()*pi
    T4=D('5.806688e13574')
    tf=mu**5/E**2*T4
    entry=D('.2035')
    y=V*(1+entry**2/4+two**-2018)
    start=entry+(C/y)**2
    # K^5를 바로 평가하고 다항식은 전개한다.
    scale=(D(30)/7)**5*(75*pi*pi)**2
    slope=lambda v:D('.983')-D('.0294')*v+D('.0344')*v*v
    checkpoints={}
    total=D(0)
    for j in range(1,7001):
        r=D(j)/10000
        poly=D('1e-7')+D('.983')*r-D('.0147')*r*r+D('.0344')/3*r**3
        energy=((1-r).ln()*5/3).exp()
        total+=poly**4*max(slope(r),slope(r-D('1e-4')))/energy
        if j in (6500,7000):
            checkpoints[j]=(total/(2000*tf*scale),energy*E/(4*mu*C))
    t0,b0=checkpoints[6500]
    cut=T4*t0+b0**2
    assert D('.46621')<cut/T4<D('.46622')
    source=rows('MathScope_fixed_T_n.csv')
    sample=[(j//27,r['T'],int(r['n'])) for j,r in enumerate(source) if r['source']=='unknown']
    report=json.loads(Path('decision_summary.json').read_text())
    for grid in ['exact','printed']:
        name='decision_'+grid+'.csv'
        assert sha256(Path(name).read_bytes()).hexdigest()==report['grids'][grid]['sha256']
        times={i:(D(t) if grid=='printed' else (((T4*8192).ln()*i/400).exp()/8192))
               for i,t,n in sample if n==1}
        counts=0
        for k,((i,t,n),r) in enumerate(zip(sample,rows(name),strict=True),1):
            assert (int(r['original_id']),int(r['i']),r['T_display'],int(r['n']),r['grid'])==(k,i,t,n,grid)
            T=times[i]
            h=T/two**n
            s=T-h
            test=(cut-s)/h
            assert s>start and r['initial_strong_status']=='UNRESOLVED'
            assert r['continued_to_s']==r['continued_to_T']=='UNKNOWN'
            vals=dict(log2_s=log(s),log2_h=log(h),log2_entry_gap=log(s/start),
                      log2_cut_over_s=log(cut/s),log2_restart_y=log(C/h.sqrt()),
                      log2_abs_G_relative_lower=log((s-entry-(c/(y+c/h.sqrt()))**2)/h),
                      G_relative_upper_if_finite=min(test,two),G_relative_lower_if_global=D(1))
            if s>cut:
                assert i==400 and r['first_blowup_in_window']=='EXCLUDED'
                assert r['all_Leray_Hopf_on_closed_window']=='CERTIFIED_REGULAR'
                time,b=checkpoints[6500 if n<4 else 7000]
                d=time*T4
                def y_bound(v):
                    return 2*b*C/(v-d-b*b)
                val=h.sqrt()*y_bound(s)/c
                vals['R_upper_all_Leray_Hopf']=val
                vals['G_relative_lower_if_global']=1+(c/(y_bound(T)+c/h.sqrt()))**2/h
                assert (val<1)==(r['R_lt_1_for_all_Leray_Hopf']=='YES')
                assert (s/2>cut)==(r['Lambda_upper_for_all_Leray_Hopf']==str(2**32))
            else:
                assert i<400 and r['first_blowup_in_window']==r['all_Leray_Hopf_on_closed_window']=='UNKNOWN'
                assert r['R_upper_all_Leray_Hopf_lo']==r['R_upper_all_Leray_Hopf_hi']==''
            for field,x in vals.items():
                assert D(r[field+'_lo'])<x<D(r[field+'_hi']),(k,field,x)
                counts+=1
        assert counts==86220
        print(grid,'115자리 Decimal로 대조한 값',counts,'임계시각 비',f'{cut/T4:.18f}')


if __name__=='__main__':
    with localcontext() as ctx:
        ctx.prec=115
        audit()
