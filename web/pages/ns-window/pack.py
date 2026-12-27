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
