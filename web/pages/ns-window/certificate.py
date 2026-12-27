"""Check necessary prerequisites of ONE scalar H¹ certificate at all original unknown samples.
Run python bulk.py --json bulk.json, then python certificate.py MathScope_fixed_T_n.csv
No PDE verdict is inferred from breakdown of this upper comparison.
"""
import csv, sys, json, hashlib, math
from pathlib import Path
from collections import Counter
from fractions import Fraction
import flint
from flint import arb as F, ctx
from bulk import derive, s as symbol_s
if not __debug__: raise RuntimeError("Assertions must be enabled")
def log(x):return x.log()/F.const_log2()
def enc(x):
    # Print integer units of 10^-8 dex (log2). Check that the emitted rationals
    # enclose the entire Arb ball. No floating-point in pass/fail comparisons.
    lo=int((x*10**8).lower().floor().unique_fmpz())-1
    hi=int((x*10**8).upper().ceil().unique_fmpz())+1
    assert F(lo)/10**8<x<F(hi)/10**8
    def fmt(y):return ('-' if y<0 else '')+str(abs(y)//10**8)+'.'+str(abs(y)%10**8).zfill(8)
    return fmt(lo),fmt(hi)
def arb_rational(t):
    a=Fraction(t);return F(a.numerator)/a.denominator
def get_constants():
    L=F(2)**4097*F.pi(); mu=F(2)**-4105; V=(2*L)**3
    c=(6912*F.pi()**4*mu**3).sqrt()
    assert F(3)/(16*403000) > F(4)/2**24
    # See h1.md. The residual is projected, NOT just the unprojected force.
    floor=(2*L)**2/F(2)**24
    b=(1+2/mu)*floor
    tau=1/b+mu**3
    assert 0<tau<F(2)**-12281<1
    assert F(1)-mu>F('0.5')  # exp(-mu s) >= 1-mu for s in [0,1]
    sigma=F(2)**1400
    assert (1-mu*sigma)*(mu*sigma**3)**3/10368-(1+124/L).sqrt()>F(2)**270
    # Separate intrinsic obstruction even if the collar residual were eliminated,
    # for an approximation that keeps exactly the same bulk on [1,2].
    inner=V*mu**7/2**50
    assert 41472*4 < 2**18 and 4*48**2*2**36 < 2**50
    assert log(inner)>-16500 and inner*F(32768).exp()>1
    return L,mu,V,c,b,tau,sigma
def solve(rows,bits,grid,poly):
    ctx.prec=bits
    L,mu,V,c,b,tau,sigma=get_constants()
    x0=F(2)**-13; x1=F(5806688)*10**13568
    logstep=(x1/x0).log()/400
    p=[arb_rational(a) for a in poly]
    constants={'log2_projected_residual_squared_floor':enc(log((2*L)**2/2**24)),
               'log2_b':enc(log(b)), 'log2_tau':enc(log(tau)),
               'tau_exp2_strict_upper':-12281,'bulk_comparison_time_strict_upper':32771}
    rec=[];T=None;old=-1
    for i,txt,n in rows:
        if old!=i:
            old=i
            T=(x1 if i==400 else x0*(logstep*i).exp()) if grid=='exact' else F(txt)
        h=T*F(2)**(-n); s=T*(1-F(2)**(-n))
        assert s>tau and s>32771 and s>F(2)**98 and h>0
        # h is always carried separately. Even if s and T overlap as balls,
        # no subtraction is used to recover h.
        scale=mu*s**3
        assert scale>1 or scale<1
        assert (scale>1)==(s>sigma)==(i>=13)
        P=p[-1]
        for a in p[-2::-1]:P=P*s+a
        u=mu*s
        if u>1024:
            # 0 < exp(-u) < 2^-1024. No underflow or equality to zero.
            A=(F(1)+F(0,F(2)**(-1024)))/mu
        else:A=-(-u).expm1()/mu
        lo=mu**4*A**2*s**9/41472
        hi=mu**4*P
        assert 0<lo<hi
        # (xlo,xhi) bound the normalized bulk residual AFTER dividing by E=e^-u.
        # log2 Rcrit_y is log2(c/sqrt(h)/V), target for the actual y/V.
        vals=[log(s),log(h),log(scale),log(lo),log(hi),log(u/F.const_log2()),log(c/V)-log(h)/2]
        # No point can be certified by this comparison. If another data set is
        # used the assertions fail instead of silently classifying other points.
        rec.append((i,txt,n,int(s>sigma),vals))
    return constants,rec

def run():
    src=Path(sys.argv[1]);rows=[]
    with src.open(encoding='utf-8-sig') as f:raw=list(csv.DictReader(f))
    for k,r in enumerate(raw):
        if r['source']=='unknown':rows.append((k//27,r['T'],int(r['n'])))
    assert len(raw)==10827 and len(rows)==len(set(rows))==10777
    assert all(0<i<=400 and n>0 for i,_,n in rows)
    poly=json.loads(Path('bulk.json').read_text())['P_coefficients_ascending']
    _,p=derive()
    assert all(str(p.coeff(symbol_s,j))==a for j,a in enumerate(poly)) and len(poly)==12
    names='log2_s log2_h log2_mu_s3 log2_scaled_bulk_floor log2_scaled_bulk_ceiling log2_decay_D log2_normalized_target'.split()
    manifest={'kind':'test obstruction, not a PDE certificate','input_sha256':hashlib.sha256(src.read_bytes()).hexdigest(),
      'python_flint':flint.__version__,'precisions_bits':[300,600],'rows_per_grid':len(rows),
      'ratio_definition':'sqrt(h)*||grad U(s)||_2^2 / sqrt(6912*pi^4*mu^3)',
      'scaled_bulk':'exp(mu*s)*||R||_{L2(cube)}/sqrt(V), unprojected p=0. log2 physical normalized bounds = scaled log2 bounds - 2^log2_decay_D.',
      'scope':'The scalar H1 comparison cannot reach the sample. Neither the actual upper ratio nor the limit has been certified. Blank means unavailable.',
      'grids':{}}
    for grid in ['exact','printed']:
        a,r=solve(rows,300,grid,poly);d,v=solve(rows,600,grid,poly)
        assert a==d
        counts=Counter(); out=Path('certificate_'+grid+'.csv')
        with out.open('w',newline='') as f:
            w=csv.writer(f)
            w.writerow(['i','T_display','n','grid','past_sigma']+[name+'_'+z for name in names for z in ['lo','hi']]+['H1_test','actual_ratio_upper','actual_below_one','actual_limit'])
            for one,two in zip(r,v,strict=True):
                assert one[:4]==two[:4]
                i,txt,n,flag,values=one
                cols=[]
                for x,y in zip(values,two[-1],strict=True):
                    assert x.overlaps(y)
                    cols.extend(enc(x.union(y)));counts['overlapping_pairs']+=1
                w.writerow([i,txt,n,grid,flag,*cols,'comparison_ends_before_s','','unknown','unknown'])
                counts['blocked']+=1;counts['past_sigma']+=flag
        assert counts['overlapping_pairs']==75439 and counts['past_sigma']==10453 and counts['blocked']==10777
        manifest['grids'][grid]={**a,**counts,'certified_below_one':0,'certified_at_or_above_one':0,
          'sha256':hashlib.sha256(out.read_bytes()).hexdigest()}
    Path('certificate.json').write_text(json.dumps(manifest,indent=2)+'\n')
    print(json.dumps(manifest,indent=2))
if __name__=='__main__':run()
