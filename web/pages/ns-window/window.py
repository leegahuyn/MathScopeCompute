"""Test original T,n rows. No previous verdicts or initial continuation as inputs."""
import argparse,csv,json
from pathlib import Path
from collections import Counter
from hashlib import sha256
import flint
from flint import ctx,arb as A
from window_guard import examine,depths,read_record,REG,OPEN,UNKNOWN

if not __debug__:
    raise RuntimeError('Run with assertions enabled')
ROOT=Path(__file__).resolve().parent
SOURCE=ROOT/'MathScope_fixed_T_n.csv'
BITS=(300,600,1200)
LEVELS=7
COLUMNS=('original_id','i','T_display','n','grid','regular_test','defect_test',
         'growth_test','blowup_test','verdict','reason','levels','pairs',
         'depth_half','depth_32','log2_h_lo','log2_h_hi','log2_cost_lo',
         'log2_cost_hi','log2_ratio_lo','log2_ratio_hi','first_level_blocked',
         'covered_64','defect_hits','growth_hits','reserve_exponent',
         'no_reserve_level0','drop_lower','viscous_upper','growth_lower')


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def inputs():
    if digest(SOURCE)!='60feb7395b7fdcc5ba33f325c5f322b0d74c94231ac38fd3d0968cf0487c29c8':
        raise ValueError('Input table changed. Recheck source and ID assignment')
    with SOURCE.open(encoding='utf-8-sig',newline='') as fp:
        allrows=list(csv.DictReader(fp))
    assert len(allrows)==401*27
    levels=[int(r['n']) for r in allrows[:27]]
    assert levels==sorted(set(levels)) and levels[0]==1
    subset=[]
    for m,r in enumerate(allrows):
        i,j=divmod(m,27)
        assert r['T']==allrows[i*27]['T'] and int(r['n'])==levels[j]
        if r['source']=='unknown':
            assert all(not r[k] for k in ('y','log10_y','G','log10_G','G_over_c','log2_G_over_c'))
            subset.append((len(subset)+1,i,r['T'],levels[j]))
    assert len(subset)==10777 and [(i,n) for _,i,_,n in subset[-4:]]==[(400,n) for n in (1,2,4,8)]
    rows=subset[:-4]
    assert [(i,n) for _,i,_,n in rows]==[(i,n) for i in range(1,400) for n in levels]
    return rows


def log2(x):
    return x.log()/A.const_log2()


def encode(x):
    p=10**8
    lo=int((x*p).lower().floor().unique_fmpz())-1
    hi=int((x*p).upper().ceil().unique_fmpz())+1
    assert A(lo)/p<x<A(hi)/p
    return [('-' if y<0 else '')+str(abs(y)//p)+'.'+str(abs(y)%p).zfill(8)
            for y in (lo,hi)]


def constants(bits):
    ctx.prec=bits
    mu=A(2)**-4105
    L=A.pi()*A(2)**4097
    V=(2*L)**3
    E=V*(1+124/L)
    C=(2**26*A.pi()**2*mu**3/243).sqrt()
    root=(A(5806688)*10**13568*8192).root(400)
    early=A(2)**-4107
    assert 2*mu*V*(1-A(2)**-3880)/(5*E)>early
    assert 5*(75*A.pi()**2)**(A(2)/5)/7>10
    assert 100*(A(99)/100)**(A(7)/5)*(1-A(2)**-18)>64
    return root,4*mu*C/E,early,mu**5/E**2


def run_row(row,grid,pars,evidence=None,trace=None):
    j,i,t,n=row
    root,factor,early,scale=pars
    T=root**i/8192 if grid=='exact' else A(t)
    h=T*A(2)**-n
    assert n>=1 and h>0 and T>A(2)**99 and (n==1 or T>2*h)
    price=factor*h.sqrt()
    half,small=depths(price)
    tau=scale*T/4
    assert 24/T<A(2)**-90 and 64*tau.root(5)<A(1)/100
    exponent=int(log2(64*tau.root(5)).floor().unique_fmpz())
    reserve=A(2)**exponent
    assert reserve<=64*tau.root(5)<2*reserve
    reg,defect,growth,blast,outcome,pairs,covered,dh,gh=examine(
        price,LEVELS,evidence,trace,reserve=reserve,skip_first=n==1)
    if n==1:
        assert price<early or price>early
        if evidence and (0,0) in evidence and evidence[0,0].pair_upper<=early:
            raise ValueError('Pair bound conflicts with known dissipation for n=1')
    blocked='YES' if n==1 and price<early else UNKNOWN
    reason=('NO_LOCAL_TRACE' if not evidence else 'INSUFFICIENT_BOUNDS') if outcome==OPEN else (
        'SMOOTH_COVER' if outcome==REG else 'LOCAL_SINGULAR_WITNESS')
    key=(j,i,t,n,grid,reg,defect,growth,blast,outcome,reason,LEVELS,pairs,half,small)
    extra=(blocked,covered,dh,gh,exponent,int(n==1))
    a=log2(price)
    return key,(log2(h),a,-a),extra


def run_grid(rows,grid):
    tables=[]
    for bits in BITS:
        pars=constants(bits)
        tables.append([run_row(row,grid,pars) for row in rows])
        print(grid,bits,len(rows),'rows',sum(r[0][12] for r in tables[-1]),'cells per test',flush=True)
    ctx.prec=max(BITS)
    result=[]
    path=ROOT/f'window_{grid}.csv'
    with path.open('w',encoding='utf-8',newline='') as fp:
        writer=csv.writer(fp,lineterminator='\n')
        writer.writerow(COLUMNS)
        for (k1,x,a),(k2,y,b),(k3,z,c) in zip(*tables,strict=True):
            assert k1==k2==k3 and a==b==c
            values=[]
            for m,n,o in zip(x,y,z,strict=True):
                assert m.overlaps(n) and m.overlaps(o) and n.overlaps(o)
                values.extend(encode(m.union(n).union(o)))
            record=[*k1,*values,*a,0,1,-1]
            assert len(record)==len(COLUMNS)
            writer.writerow(record)
            result.append(dict(zip(COLUMNS,record,strict=True)))
    size=len(rows)
    counts=lambda k:dict(Counter(row[k] for row in result))
    span=lambda k:[min(row[k] for row in result),max(row[k] for row in result)]
    stats=dict(rows=size,values=size*3,overlaps=size*9,sha256=digest(path),
               levels=LEVELS,per_test=sum(row['pairs'] for row in result),
               outcomes={k:counts(k) for k in (*COLUMNS[5:11],'first_level_blocked')},
               depth_half=span('depth_half'),depth_32=span('depth_32'))
    return stats,[tuple(row[c] for c in COLUMNS if not c.startswith('log2_') and c!='grid') for row in result]


def batch(rows):
    summary=dict(input_sha256=digest(SOURCE),bits=list(BITS),flint=flint.__version__,
                 scope='one Leray-Hopf solution, closed window, no initial continuation',
                 grids={})
    reference=None
    for g in ('exact','printed'):
        stats,labels=run_grid(rows,g)
        if reference is not None:
            assert reference==labels
        reference=labels
        summary['grids'][g]=stats
        print(g,json.dumps(stats,ensure_ascii=False),flush=True)
    (ROOT/'window_summary.json').write_text(json.dumps(summary,indent=2,ensure_ascii=False)+'\n')


def parse_evidence(path,grid,idx):
    def unique(pairs):
        data={}
        for key,val in pairs:
            if key in data:
                raise ValueError('Duplicate JSON key')
            data[key]=val
        return data
    x=json.loads(path.read_text(),object_pairs_hook=unique)
    if set(x)!={'grid','original_id','reference','cells'} or x['grid']!=grid or (
            type(x['original_id']) is not int or x['original_id']!=idx):
        raise ValueError('Evidence must identify this grid and row')
    if not isinstance(x['reference'],str) or not x['reference'].strip() or not x['cells']:
        raise ValueError('Missing proof reference or bounds')
    bounds={}
    for r in x['cells']:
        if set(r)!={'level','cell','bounds'}:
            raise ValueError('Expected level, cell and bounds')
        key=r['level'],r['cell']
        if key in bounds:
            raise ValueError('Duplicate cell')
        bounds[key]=read_record(r['bounds'])
    return bounds,x['reference']


def single(row,grid,path):
    pars=constants(max(BITS))
    evidence,ref=parse_evidence(path,grid,row[0]) if path else ({},'window.md')
    trace=[]
    def record(j,k,price,rec,r,d,g,reserve):
        trace.append(dict(level=j,cell=k,relative_cell=[k,k+1,2**j],
                          log2_cost=encode(log2(price)),reserve=str(reserve),
                          bounds={key:str(v) for key,v in vars(rec).items()},
                          regular=r,defect=d,growth=g))
    key,vals,extra=run_row(row,grid,pars,evidence,record)
    cols=dict(zip(COLUMNS[:15],key,strict=True))
    print(json.dumps(dict(mode='CONDITIONAL_ON_SUPPLIED_BOUNDS' if path else 'FIXED_INPUT',
                          reference=ref,**cols,subcells=trace),ensure_ascii=False,indent=2))


if __name__=='__main__':
    command=argparse.ArgumentParser(description=__doc__)
    command.add_argument('--id',type=int,help='one original ID, from 1 to 10773')
    command.add_argument('--grid',choices=['exact','printed'])
    command.add_argument('--evidence',type=Path,help='conditional, separately supplied cell bounds')
    opts=command.parse_args()
    data=inputs()
    if opts.id is None:
        if opts.grid or opts.evidence:
            command.error('Use --id for a grid or conditional run')
        batch(data)
    elif 1<=opts.id<=len(data):
        single(data[opts.id-1],opts.grid or 'exact',opts.evidence)
    else:
        command.error('The local experiment covers IDs 1 to 10773')
