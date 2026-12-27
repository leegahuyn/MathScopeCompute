"""Validated propagation of Fourier envelopes, never a DNS. See flow.md."""
import csv,json
from pathlib import Path
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from flint import arb as A,ctx
import flint
from window import inputs, SOURCE, digest, log2, encode
from window_guard import Record, examine
from flow_gap import fixed_parameters, from_dissipation, decide

if not __debug__:
    raise RuntimeError('Run with assertions enabled')
ROOT=Path(__file__).resolve().parent
BITS=(192,384,768)
GRIDS=('exact','printed')
METRICS=('saved','low_D','margin','R','pad_saved','p0')
KEYS=('original_id','i','T_display','n','grid','dns_status','regular_test','defect_test',
      'growth_test','verdict','binary_lower','binary_upper','levels','pairs',
      'gap_levels','blocked0','pad_saved_used','D_measured','W_measured')
SHELLS=8
SUBSTEPS=4
PANELS=128
CELLS=tuple((j,k) for j in range(7) for k in range(2**j))


def save_step(old,end,delta,dt,K):
    """Lower bound on 1−x(end), for the specified exact step length."""
    R2=K/((end+delta).root(5)**4)
    return old + (-(-2*dt*R2).expm1())*(A(5)/7-old)


def precompute(T,scale,K):
    """Simultaneously save bounds at T/4 and T/2 in physical time."""
    t=scale*T
    delta=6*scale
    a=t*A(2)**(-PANELS)
    saved=save_step(A(0),a,delta,a,K)
    for _ in range(PANELS-2):
        saved=save_step(saved,2*a,delta,a,K)
        a*=2
    assert a.overlaps(t/4) and 64*a.root(5)<saved<A(1)/100
    next_saved=save_step(saved,t/2,delta,t/4,K)
    assert saved<next_saved<A(1)/100
    return t,delta,saved,next_saved,K/(t+delta).root(5)**4


def shell_integral(start,dt,delta,R2,saved,shells,steps):
    """Integral upper bound on 2∫Y_low. Signed Fourier coefficients are NOT measured."""
    # q is the smallest |ξ|² in the shell. Integrate u' = -q u + bound(x).
    # q=0 is the continuous limit. The solution on each segment is monotone.
    step=dt/steps
    total=A(0)
    for qfrac,weight in shells:
        q=R2*qfrac
        if qfrac==0:
            u=delta+start
            decay=A(1)
            addition=step*(1-saved)
        else:
            g=-(-q*start).expm1()
            u=delta*(1-g)+g/q
            gain=-(-q*step).expm1()
            decay=1-gain
            addition=(1-saved)*gain/q
        integral=A(0)
        for _ in range(steps):
            v=decay*u+addition
            integral+=u.max(v)**2
            u=v
        total+=weight*integral
    # R^5/(15π²) = 5/(δ+start+dt)^2.
    return 2*step*R2*total/(delta+start+dt)**2


def geometry(count):
    return [((A(k)/count)**2,5*(A((k+1)**7-k**7)/count**7)/7)
            for k in range(count)]


def evaluate(grid,bits,rows,shellcount=SHELLS,steps=SUBSTEPS):
    root,mu,C,E,V=fixed_parameters(bits)
    scale=mu**5/E**2
    K=(75*A.pi()**2).root(5)**2
    shells=geometry(shellcount)
    assert (sum(w for q,w in shells)-A(5)/7).contains(0)
    prev=0
    results=[]
    for idx,i,label,n in rows:
        if i!=prev:
            T=root**i/8192 if grid=='exact' else A(label)
            t,delta,pad,mid,R2=precompute(T,scale,K)
            prev=i
        # Do not recover h by subtracting close times.
        fraction=A(2)**-n
        h=T*fraction
        dt=t*fraction
        s=t*(1-fraction)
        saved=mid if n==1 else save_step(mid,s,delta,t*(A(1)/2-fraction),K)
        assert 0<pad<saved<A(1)/100
        low=shell_integral(s,dt,delta,R2,saved,shells,steps)
        assert 0<low<1-saved
        cost=4*mu*C*h.sqrt()/E
        margin=4*cost/(9*(cost+2*(1-saved)))
        assert 0<margin<A(1)/2 and 0<cost<1-saved
        # k>=1 pairs lie entirely after s. The first pair needs left padding.
        inside=min(A(1),(1-saved).upper())
        before=min(A(1),(1-pad).upper())
        common=Record(inside,A(0),inside,A(-1))
        padded=Record(before,A(0),inside,A(-1))
        evidence={(j,k):common if k else padded for j,k in CELLS}
        if n==1:
            evidence[0,0]=Record(A(1),A(0),inside,A(-1))
        reg,defect,growth,_,verdict,pairs,covered,dh,gh=examine(
            cost,7,evidence,reserve=pad,skip_first=n==1)
        assert pairs==127
        for j in range(7):
            # D([s−d,T]) is bounded by the normalized energy at T/4,
            # except when n=1,j=0, for which the left endpoint is zero.
            D=A(1) if j==0 and n==1 else 1-pad
            gap=from_dissipation(h*A(2)**(-j),D,mu,C,E)
            bound=decide(j,gap,growth_lower=-1,drop_lower=0,
                         viscous_upper=inside)
            assert gap.lo==0 and gap.hi==1 and bound.verdict==verdict=='UNRESOLVED'
        assert not (covered or dh or gh)
        if n==1:
            assert cost<A(2)**-4090 or cost>A(2)**-4090
        flag='YES' if n==1 and cost<A(2)**-4090 else 'UNKNOWN'
        key=(idx,i,label,n,grid,'NOT_RESOLVED',reg,defect,growth,verdict,
             0,1,7,pairs,7,flag,'EXCEPT_J0' if n==1 else 'ALL','','')
        metrics=tuple(map(log2,(saved,low,margin,R2.sqrt(),pad,cost)))
        results.append((key,metrics))
    return results


def grid_run(grid):
    rows=inputs()
    tables=[evaluate(grid,b,rows) for b in BITS]
    ctx.prec=max(BITS)
    labels=[]
    path=ROOT/f'flow_{grid}.csv'
    with path.open('w',encoding='utf-8',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow([*KEYS,*[f'log2_{name}_{s}' for name in METRICS for s in ('lo','hi')]])
        for (k,a),(l,b),(m,c) in zip(*tables,strict=True):
            assert k==l==m and len(k)==len(KEYS)
            fields=[]
            for x,y,z in zip(a,b,c,strict=True):
                assert x.overlaps(y) and y.overlaps(z) and x.overlaps(z)
                fields.extend(encode(x.union(y).union(z)))
            w.writerow([*k,*fields])
            labels.append(k[:4]+k[5:])
    n=len(rows)
    assert n==10773
    stats=dict(rows=n,sha256=digest(path),values=n*len(METRICS),overlaps=3*n*len(METRICS),
               tested_cells=n*127,binary_scale_checks=n*7,full_field_integrated=0,
               blocked0=sum(k[14]=='YES' for k in labels),
               verdicts=dict(Counter(k[8] for k in labels)))
    return stats,labels


def main():
    with ProcessPoolExecutor(max_workers=2) as pool:
        (a,x),(b,y)=pool.map(grid_run,GRIDS)
    assert x==y
    report=dict(input_sha256=digest(SOURCE),bits=list(BITS),flint=flint.__version__,
                scope='Fourier and energy enclosures only. No late DNS data.',
                shells=SHELLS,time_steps=SUBSTEPS,prehistory_panels=PANELS,
                grids={'exact':a,'printed':b})
    text=json.dumps(report,indent=2,ensure_ascii=False)+'\n'
    (ROOT/'flow_summary.json').write_text(text,encoding='utf-8')
    print(text,end='')


if __name__=='__main__':
    main()
