"""R^3 divergence-free Galerkin calculation on the MathScope 401-by-27 grid.
Python 3.11+, pip install python-flint==0.9.0
python ns_galerkin.py MathScope_fixed_T_n.csv --grid exact --out result.csv
python ns_galerkin.py MathScope_fixed_T_n.csv --grid printed --out printed.csv

No assertion about the pointwise error of the full PDE after time zero.
exact uses T_i=T0*(Tmax/T0)^(i/400). printed treats each exported T as exact.
The timestamps distinguish these grids even when their decimal displays agree.
"""
import csv, sys, math, argparse, time
from collections import Counter
from functools import lru_cache
from pathlib import Path
from flint import arb as F, arb_mat, ctx

CUTS=(32,64,128,256,512,1024)
TWO=F(2)
ctx.prec=7400
pi=F.pi()
mu=TWO**(-4105)
L=2*pi*TWO**4096
w=2*pi*TWO**1600
A=L-w
V=(2*L)**3
c=(6912*pi**4*mu**3).sqrt()
M=TWO**2600
tmin=TWO**(-13)
tmax=F(5806688)*10**13568

def moments(unit,f1,f2,d1,d2):
    """1D means of window, square and squared derivatives. Energy divided by V."""
    m=d1/f2
    g=d2/f2
    lam=(1+9*m+4*m*m+2*g)/(1+2*m)
    mass=unit**3*f2**3*(1+2*m)/2
    coeff=(f1/f2)**3/(1+2*m)
    return mass*coeff**2,coeff,lam,(1+4*m)/(1+2*m)

Ea,a0,la,_=moments(F(1),1-w/(2*L),1-5*w/(8*L),pi**2/(8*w*L),pi**4/(8*w**3*L))
Eb,b0,lb,gamma=moments(A/L,1-1/M,1-4/(3*M)+1/(3*M**3),
     (pi/A)**2*(M**4-1)/(15*M**3),
     (pi/A)**4*(M**2-1)*(2*M**4+2*M**2-5)/(105*M**3))
assert 1<la<lb<2 and lb-la>TWO**-5600
assert F('0.49')<Ea<1 and F('0.49')<Eb<1
assert gamma*a0<2
# Initial errors. On the support of PW the actual W satisfies -Delta W=W.
errL=1+124/L-Ea-Eb
errGrad=1+3100/L-Ea-Eb+(la-1)*Ea+(lb-1)*Eb
assert 0<errL<errGrad<(F('1.44')*TWO**-1248)**2
assert la*Ea>F('0.49') and la*Ea+(lb+max(CUTS)**2)*Eb<2**21

@lru_cache(None)
def spectrum(N,precision,work):
    """Dirichlet path matrix: signed modes k=-N,...,N, b(0)/b0=e0.
    Using parity, only N/2 distinct phases are needed. The k=0 entry
    contributes no k^2. Subtracting 1 accounts for the middle node.
    """
    save=ctx.prec
    ctx.prec=precision
    P=N+1
    freq=[(F(2*m+1)/(2*P)).cos_pi() for m in range(N//2)]
    ctx.prec=work
    cs=[(F(j)/(2*P)).cos_pi() for j in range(4*P)]
    mats=[arb_mat([[cs[k*(2*m+1)%(4*P)]*2*k/P for m in range(N//2)]
                    for k in range(i,N+1,2)]) for i in (1,2)]
    ctx.prec=save
    return freq,mats

def rotation(N,tau,precision,work):
    """Enclose sum k^2 |v_k|^2 of the exact skew rotation."""
    freq,mats=spectrum(N,precision,work)
    ctx.prec=precision
    phases=[(tau*z).sin_cos() for z in freq]
    ctx.prec=work
    val=F(0)
    for parity,mat in enumerate(mats):
        u=mat*arb_mat([[x[parity]-parity] for x in phases])
        val+=(u.transpose()*u)[0,0]
    assert val.is_finite() and val.rad()<TWO**-80
    return 2*val,abs(u[N//2-1,0]/N)

def log2(x):return x.log()/F.const_log2()

def dec(x,side):
    """Decimal rational endpoint, checked against the ball after conversion."""
    v=float(x.lower() if side<0 else x.upper())
    direction=-math.inf if side<0 else math.inf
    for _ in range(5):
        v=math.nextafter(v,direction)
        d=repr(v)
        if (F(d)<x if side<0 else F(d)>x):return d
    raise ArithmeticError('unable to enclose endpoint')

def serial(x):
    return [dec(x,-1),dec(x,1)]

def exact_time(i):
    return tmax if i==400 else (tmin if not i else tmin*((tmax/tmin).log()*(F(i)/400)).exp())

def calculate(i,printed,levels,grid='exact',extra=0,cuts=CUTS):
    ctx.prec=7400
    T=exact_time(i) if grid=='exact' else F(printed)
    lT=log2(T)
    precision=max(320,int(float(lT))+240)+extra
    work=300+extra//4
    # Large T: integrate the modal energy inequalities directly.
    # Small mu*T: integrate the full shear phase, then include viscosity by
    # contractivity of the remaining propagator with generator -mu diag(k^2).
    for n in levels:
        ctx.prec=300
        h=T*TWO**(-n)
        hr=log2(h)/2 + log2(V/c)
        s=T-h
        ms=mu*s
        base=[i,printed,n,grid]
        if ms>2**53:
            # la < lb, D=2 mu la s/log(2).  log2(G_N/c)=-D+C_N.
            # Keep D and C separate to avoid erasing a bounded additive term.
            D=2*la*ms/F.const_log2()
            logD=log2(D)
            q=int(log2(ms).floor().unique_fmpz())
            assert ms>=TWO**q and ms<TWO**(q+1)
            assert hr+21<D-TWO**q
            row=base+['energy_enclosure',q]+serial(logD)
            for N in cuts:
                lo=hr+log2(la*Ea)
                if q>=5605:
                    hi=hr+log2(la*Ea+(lb+N*N)*Eb*F(-64).exp())
                else:
                    hi=hr+log2(la*Ea+(lb+N*N)*Eb)
                row.extend([dec(lo,-1),dec(hi,1),'',''])
            yield row
        else:
            assert ms<TWO**(-58)
            ctx.prec=precision
            s=T*(1-TWO**(-n))
            tau=-gamma*a0*(-mu*la*s).expm1()/(mu*la)
            assert tau.rad()<TWO**-180
            ctx.prec=work
            ya=la*Ea*(-2*la*ms).exp()
            eb=Eb*(-2*lb*ms).exp()
            row=base+['phase_enclosure','','','']
            for N in cuts:
                angular,edge=rotation(N,tau,precision,work)
                # |v-v_rot| <= mu*N^2*s and norms <=1. Operator norm of diag(k²) = N².
                # The full energy includes lb as well, use lb+N² in the bound.
                loss=2*ms*N*N*(lb+N*N)
                y=ya+eb*(lb+angular+F(0,loss.abs_upper()))
                assert y>0 and y<2**21
                ratio=hr+log2(y)
                row.extend(serial(ratio))
                # Weak residual measured against the next two divergence-free basis vectors.
                d=gamma*a0*(-la*ms).exp()*(eb/2).sqrt()*(edge+F(0,(ms*N*N).abs_upper()))
                row.extend([max(0.0,float(dec(d,-1))),dec(d,1)])
            yield row

def run():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('csv')
    p.add_argument('--grid',choices=['exact','printed'],default='exact')
    p.add_argument('--out',default='result.csv')
    p.add_argument('--extra',type=int,default=0,choices=[0,256,512])
    p.add_argument('--stop',type=int,default=400)
    a=p.parse_args()
    if Path(a.csv).resolve()==Path(a.out).resolve():raise ValueError('Use different input and output paths.')
    with open(a.csv,encoding='utf-8-sig') as src: rows=list(csv.DictReader(src))
    assert len(rows)==10827
    cnt=Counter();start=time.time()
    with open(a.out,'w',newline='') as out:
        f=csv.writer(out)
        f.writerow(['T_index','T_display','n','time_grid','method','q','log2_D_lo','log2_D_hi']+
              [f'{metric}_{N}' for N in CUTS for metric in ('C_lo','C_hi','edge_lo','edge_hi')])
        for i in range(1,a.stop+1):
            batch=rows[27*i:27*(i+1)]
            assert len(set(r['T'] for r in batch))==1
            levels=[int(r['n']) for r in batch if r['source']=='unknown']
            assert len(levels)==(4 if i==400 else 27)
            for row in calculate(i,batch[0]['T'],levels,a.grid,a.extra):
                f.writerow(row)
                cnt[row[4]]+=1
            if i<=36 or i%50==0:
                out.flush();print(i,dict(cnt),round(time.time()-start,2),flush=True)
    if a.stop==400:assert cnt=={'phase_enclosure':972,'energy_enclosure':9805}
if __name__=='__main__':run()
