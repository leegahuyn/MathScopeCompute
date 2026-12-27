"""Run after ns_galerkin.py (both grids and both working precisions).
python audit.py MathScope_fixed_T_n.csv
"""
from decimal import Decimal as D
import csv, json, math, sys
from pathlib import Path
from statistics import median
from collections import Counter
from ns_galerkin import CUTS

def read(f):
    with open(f,encoding='utf-8-sig') as src:return list(csv.DictReader(src))
rows=read(sys.argv[1])
old=[(i//27,r['T'],int(r['n'])) for i,r in enumerate(rows) if r['source']=='unknown']
assert len(old)==10777 and len(set(old))==10777
qsave=[]
allinfo={}
for grid in ('exact','printed'):
    p=read(f'all_{grid}_0.csv');v=read(f'all_{grid}_512.csv')
    assert len(p)==len(v)==10777
    print('GRID',grid)
    mid=[];qs=[];rat=[];edge=[];width=[];ok=0;down=0
    for (i,t,n),a,b in zip(old,p,v):
        for row in (a,b):
            assert int(row['T_index'])==i and int(row['n'])==n and row['T_display']==t and row['time_grid']==grid
        assert a['q']==b['q'] and a['method']==b['method']
        late=a['method']=='energy_enclosure'
        def check(k1,k2):
            x,y=D(a[k1]),D(a[k2]);u,z=D(b[k1]),D(b[k2])
            assert x<=y and u<=z and max(x,u)<=min(y,z)
            return x,y
        if late:
            lo,hi=check('log2_D_lo','log2_D_hi')
            q=int(a['q'])
            assert q>=53 and lo>q+1 and hi<q+3
            qs.append(q)
        else:
            assert i<=36;tmp=[]
        for N in CUTS:
            l,h=check(f'C_lo_{N}',f'C_hi_{N}');ok+=1
            if not late:
                width.append(h-l)
                p1,p2=check(f'edge_lo_{N}',f'edge_hi_{N}')
                if N==1024:
                    edge.append(float(p1));down+=int(h<0)
                    rat.append(2**(float(l)-float(a['C_hi_512'])))
                for x,y,mult in [(l,h,10**7),(p1,p2,10**9)]:
                    center=round((x+y)*mult/2)
                    assert x*mult>=center-1 and y*mult<=center+1
                    tmp.append(center)
        if not late:mid.append(tmp)
    if qsave:assert qsave==qs
    else:qsave=qs
    print('overlap',ok,'phase',len(mid),'late',len(qs),'below',down,'above',len(mid)-down)
    print('width log2R',max(width),'ratio 1024/512 min median max',min(rat),median(rat),max(rat))
    print('residual min',min(edge),'nonzero',sum(e>0 for e in edge))
    assert len(mid)==972 and len(qs)==9805
    allinfo[grid]=mid
print('all numeric intervals refer to the Galerkin system only')
allinfo['q']=qsave
allinfo['T']=[r['T'] for r in rows[::27]]
allinfo['levels']=[int(r['n']) for r in rows[:27]]
Path('web_data.json').write_text(json.dumps(allinfo,separators=(',',':')))
