"""Full-space boundary and local comparison audit. No PDE point values are fabricated.
Run python local_check.py MathScope_fixed_T_n.csv. Python 3.11+, python-flint 0.9.
"""
import csv, math, sys, json, hashlib, flint
from pathlib import Path
from flint import arb as F, ctx
from collections import Counter
if not __debug__:raise RuntimeError("Enable assertions")
def log(x):return x.log()/F.const_log2()
def enc(x):
    p=10**8
    l=int((x*p).lower().floor().unique_fmpz())-1
    u=int((x*p).upper().ceil().unique_fmpz())+1
    assert F(l)/p<x<F(u)/p
    def fmt(y):return ('-' if y<0 else '')+str(abs(y)//p)+'.'+str(abs(y)%p).zfill(8)
    return [fmt(l),fmt(u)]
def initial(bits):
    ctx.prec=bits
    pi=F.pi();v=4*pi/3;mu=F(2)**-4105;L=pi*F(2)**4097
    t=F(1)/64; vol=(2*L)**3
    c=(6912*pi**4*mu**3).sqrt()
    e0=vol*(1+124/L)
    # Slight inflation makes the input independent of the rounding of 1+124/L.
    rho=F(10001)/10000
    assert e0.sqrt()/vol.sqrt()<rho
    assert (1+10/L)**3 < 2 # use the expanded relative collar bound below
    assert 30+300/L+1000/L**2 < 31
    assert 1+128**2*31/L < 4
    # uloc.md, pressure kernel and cutoffs.
    assert F(8).sqrt()*3*F(6).sqrt()/7*296/81*(F(9)/8)**4<18
    assert 8+19*F(6).sqrt()/8<14 and 8+F(3).sqrt()<10
    assert F(128)/3*(F(5)/4)**F('1.5')<60
    assert 1+F(27).sqrt()+F(16)/3*(F(4)/3)**2*(F(9)/8)**F('1.5')<18
    assert 3*F(6).sqrt()*(F(4)/3)**4+8*(F(4)/3)**3*F.const_log2()+10*(F(4)/3)**2<56
    assert 56*v.sqrt()<120
    assert F(8).sqrt()+F(32)/9<8
    assert 54*mu+4*F(27).sqrt()+360<381
    assert 6*(52*pi/15).sqrt()<20 and 1824*(27*v).sqrt()<19400
    # The pressure estimate in seed_pressure.md on [0,1/64].
    F0=(8/pi)**F("0.25")
    assert F(2).sqrt()+F(10).sqrt()<F(60)/13
    assert 1+8*F0/F(2).sqrt()*(F(80)/13)/16+16*F.const_log2()/F(2).sqrt()+3*F('1.5').sqrt()<F(240)/13
    assert F('2.5')+8*F0*(1+F('1.5').sqrt())<F(330)/13
    g=1/(1-30*t)
    assert 13*g/8<4 and 13*g**(F(1)/4)/8<4
    assert 10*g**(F(11)/8)<64
    # Direct normalized enstrophy enclosure of early solution via inviscid shear.
    # max grad <=128 (comparison), L2 projection contracts; actual grad <=4.
    assert 12+32*128+mu*2048 < 4200
    assert 4200*F(31).sqrt()+mu*2048*L.sqrt()<24000
    env=24000*t*(4*t).exp()/L.sqrt()
    assert 2048*F(2).sqrt()<3000 and 2*(12*t).exp()<3
    eY=env*(3000+3)+128**2*31/L
    assert eY < F(2)**-2020
    # Verify diagnostic at a new observation T using outward intervals.
    tests={}
    for n in (36887,36888):
        h=t*F(2)**(-n);s=t-h
        r=vol*h.sqrt()/c*(1+s*s/4+F(0,F(2)**-2020))
        assert r>1 if n==36887 else r<1
        tests[str(n)]=enc(r)
    errors={}
    for k in (3,8,16,24,32,48,64,96,128):
        local=min(20*(381*t).exp()*(380*t)**k/math.factorial(k),
                  19400*t*(381*t).exp()*(380*t)**k/math.factorial(k+1))
        e=rho*(4*t)**(k+1)/math.factorial(k+1)
        y=4*(12*t).exp()*e
        if k==64:assert local<F(2)**-120 and y<F(2)**-559
        errors[k]={'log2_unit_ball_error_ceiling':enc(log(local)),
                   'log2_normalized_enstrophy_error_ceiling':enc(log(y))}
    offset=log(e0/(mu*c))
    tick=int((offset*200000).floor().unique_fmpz())
    assert tick<offset*200000<tick+1
    return (mu,vol,c,e0,offset,{'early_T':'1/64','R_at_early_T':tests,
            'log2_normalized_early_error_bound':enc(log(eY)),'iterates':errors,
            'log2_offset_floor_200000':tick})
def solve(bits,rows,grid):
    mu,V,c,e0,offset,constants=initial(bits)
    T0=F(2)**-13; Tmax=F(5806688)*10**13568; step=(Tmax/T0).log()/400
    sigma=F(2)**1400
    old=None; res=[]
    for i,txt,n in rows:
        if old!=i:
            T=F(txt) if grid=='printed' else (Tmax if i==400 else T0*(step*i).exp())
            old=i
        h=T*F(2)**-n
        s=T*(1-F(2)**-n)
        assert s>F(2)**98 and h>0
        # Continue only if the certified velocity and derivative bounds cover s.
        reachable=s<=F(1)/64
        assert not reachable and s>F(1)/30
        poly=(s>sigma+mu**3)
        assert poly or s<sigma
        # b exp(2 Lambda) is a conditional upper bound, not an observed ratio.
        b=e0*h.sqrt()/(mu*s*c)
        Lb=log(b)
        assert Lb.overlaps(offset+log(h)/2-log(s))
        assert b<1 or b>1
        assert 2*b<1 or 2*b>1
        gap=log(64*s)
        necessary=-Lb*F.const_log2()/2
        # ratio epsilon for migration over [T/2,T] with r=(1-2^-n)T'<S*
        frac=log(2*b)
        assert frac.overlaps(Lb+1)
        vals=[log(s),log(h),gap,log(c/(V*h.sqrt())),Lb,necessary,frac]
        res.append((int(poly),int(b<1),int(2*b<1),vals))
    return constants,res
def readgrid(src):
    with src.open(encoding='utf-8-sig',newline='') as f:raw=list(csv.DictReader(f))
    rows=[(k//27,r['T'],int(r['n'])) for k,r in enumerate(raw) if r['source']=='unknown']
    assert len(raw)==10827 and len(set(rows))==len(rows)==10777
    assert all(i==j//27+1 and n>0 for j,(i,t,n) in enumerate(rows))
    return rows
def main(src):
    rows=readgrid(src)
    report={'scope':'time of validity and conditional thresholds; no measured PDE point values',
      'flint':flint.__version__,'precision_bits':[300,600],'grids':{},
      'time':'h=T 2^(-n), s=T-h. Keep h as a separate variable.',
      'point_test':'Requires a strong solution to s and Lambda < -ln(b)/2, Lambda = integral of max positive strain eigenvalue on [s/2,s].',
      'window_bound':'For reachable restart times in [T/2,T], the exceptional set has length at most min(1,2b) times T/2. No endpoint classification.',
      'source_hash':hashlib.sha256(src.read_bytes()).hexdigest()}
    names='log2_s log2_h log2_s_over_early log2_target_density log2_b strain_budget log2_twob'.split()
    for grid in ('exact','printed'):
        c0,a=solve(300,rows,grid);c1,b=solve(600,rows,grid)
        assert c0==c1
        report['bounds']=c0
        out=Path('local_'+grid+'.csv');cnt=Counter()
        with out.open('w',newline='',encoding='utf8') as f:
            w=csv.writer(f)
            w.writerow(['i','T_display','n','grid']+[n+'_'+d for n in names for d in ('lo','hi')]+
                       ['cubic_obstruction','positive_strain_budget','nontrivial_window_bound','local_test','actual_ratio_upper','actual_below_one','actual_limit'])
            for key,x,y in zip(rows,a,b,strict=True):
                assert x[:3]==y[:3]
                nums=[]
                for m,n in zip(x[-1],y[-1],strict=True):
                    assert m.overlaps(n)
                    nums+=enc(m.union(n));cnt['overlaps']+=1
                w.writerow([*key,grid,*nums,*x[:3],'outside_early_estimate','','unknown','unknown'])
                cnt['points']+=1;cnt['past_cubic_obstruction']+=x[0]
                cnt['positive_budget']+=x[1];cnt['nontrivial_window']+=x[2]
        assert cnt['points']==10777 and cnt['overlaps']==75439
        report['grids'][grid]={**cnt,'certified_at_point':0,'unknown':len(rows),
             'sha256':hashlib.sha256(out.read_bytes()).hexdigest()}
    Path('local_summary.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(report,indent=2))
if __name__=='__main__':main(Path(sys.argv[1]))
