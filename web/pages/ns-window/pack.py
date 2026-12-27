"""Losslessly combine both time conventions, then widen each exported log2 interval.
For each metric store integer a, decode as [a, a+2]/10^5. The output intentionally
covers both time conventions. Save exact n dependence of log2 h and log2 target.
"""
from decimal import Decimal as D, ROUND_FLOOR
from pathlib import Path
import json,csv
def read(path):
    with open(path,encoding='utf8') as f:return list(csv.reader(f))[1:]
summ=json.loads(Path('certificate.json').read_text())
p=json.loads(Path('web_data.json').read_text())
data=[];idx={};pairs=[]
for a,b in zip(read('certificate_exact.csv'),read('certificate_printed.csv'),strict=True):
    assert a[:3]==b[:3] and a[4]==b[4] and a[-4:]==b[-4:]
    n=int(a[2]); j=len(pairs)
    assert int(a[0])==j//27+1 and a[1]==p['T'][j//27+1] and n==p['levels'][j%27]
    arr=[]
    for k,shift in enumerate([0,n,0,0,0,0,-D(n)/2]):
        l=2*k+5
        low=(min(D(a[l]),D(b[l]))+shift)*10**5
        high=(max(D(a[l+1]),D(b[l+1]))+shift)*10**5
        v=int(low.to_integral_value(rounding=ROUND_FLOOR))
        assert v<=low<=high<=v+2 and abs(v)<2**50
        arr.append(v)
    key=tuple(arr)
    if key not in idx:
        idx[key]=len(data);data.append(arr)
    pairs.append(idx[key])
assert len(pairs)==10777
p.update(dict(d=data,ptr=pairs,meta=summ,bulk=json.loads(Path('bulk.json').read_text())))
print(len(pairs),len(data))
Path('bundle.json').write_text(json.dumps(p,separators=(',',':')))
# Reject a presentation if the compressed common intervals fail to contain
# either grid's actual new interval outputs.
s=json.loads(Path('local_summary.json').read_text())
base=s['bounds']['log2_offset_floor_200000']
for grid in ('exact','printed'):
    points=read('local_'+grid+'.csv')
    assert len(points)==len(pairs)
    for j,row in enumerate(points):
        i=j//27+1;n=p['levels'][j%27]
        assert row[:4]==[str(i),p['T'][i],str(n),grid]
        ls,lt,*_,tgt=data[pairs[j]]
        lh=lt-n*10**5
        b=base+lh-2*ls-4
        # all emitted log2 intervals in integer units of 1/200000
        boxes=[(2*ls,4),(2*lh,4),(2*ls+1200000,4),(2*tgt+n*100000,4),(b,8),None,(b+200000,8)]
        for k,item in enumerate(boxes):
            if item is None:continue
            z,w=item
            assert z<=D(row[4+2*k])*200000<=D(row[5+2*k])*200000<=z+w
        assert int(row[18])==(i>=13)
        assert int(row[19])==(b+8<0)
        assert int(row[20])==(b+8 < -200000)
        assert row[21:]==['outside_early_estimate','','unknown','unknown']
p.update({'local':s})
Path('bundle.json').write_text(json.dumps(p,separators=(',',':')))
print('PASS compressed intervals for both grids')
