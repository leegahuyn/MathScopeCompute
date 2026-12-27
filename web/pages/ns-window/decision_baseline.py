"""이전 양방향 판정표의 스칼라 계산을 독립적으로 대조한다."""
import csv, json
from collections import Counter
from decimal import Decimal
from flint import arb as A, ctx

def read_csv(name):
    with open(name,encoding='utf-8-sig',newline='') as f:
        return list(csv.DictReader(f))
raw=read_csv('MathScope_fixed_T_n.csv')
ts=sorted({r['T'] for r in raw},key=Decimal)
assert len(ts)==401
tindex={t:k for k,t in enumerate(ts)}
samples=[(tindex[r['T']],r['T'],int(r['n'])) for r in raw if r['source']=='unknown']
assert len(samples)==len(set(samples))==10777
assert min(n for _,_,n in samples)>=1
assert max(Counter(i for i,_,_ in samples).values())==27
assert len({i for i,_,_ in samples})==400
def times(name):
    # Alternative interpolation using logarithms, not the 400-th root
    left=A(2)**-13
    right=A('5.806688e13574')
    step=(right/left).log()/400
    tt=[A(t) if name=='printed' else left*(i*step).exp() for i,t in enumerate(ts)]
    assert all(a<b/2 for a,b in zip(tt,tt[1:]))
    return tt

def precision(name,bits):
    ctx.prec=bits
    tt=times(name)
    overlap=0
    for i,_,n in samples:
        T=tt[i]
        x=A(2)**-n
        s=T*(1-x)
        h=T*x
        assert s>A(2)**98 and h>0
        assert not T<s and (s+h).overlaps(T)
        if not T>s:
            overlap+=1
            assert (T-s).contains(0)
    return overlap

def validate(name,bits=1500):
    ctx.prec=bits
    tt=times(name)
    rows=read_csv(f'all10777_{name}.csv')
    pi=A.pi()
    l2=A(2).log()
    log2=lambda z:z.log()/l2
    mu=A(2)**-4105
    V=pi**3*A(2)**12294
    E=V+124*8*(pi*A(2)**4097)**2
    c=48*A(3).sqrt()*pi**2*mu*mu.sqrt()
    k=A(2)**-20480
    t0=A('0.14665')
    y0=V*(1+(t0/2)**2+A(2)**-2020)
    restart=t0+(c/y0)**2
    assert restart < 1
    logJ=(A(5)/2).log()+2+A(2)**-30+99*A('0.99').log()-(1-A(2)**-10).log()
    status=Counter()
    category=Counter()
    ptest=Counter()
    vals=0
    for j,((i,txt,n),row) in enumerate(zip(samples,rows,strict=True),1):
        assert (j,i,txt,n,name)==(int(row['original_id']),int(row['i']),row['T_display'],int(row['n']),row['grid'])
        T=tt[i]
        h=T/(A(2)**n)
        s=T-h
        assert s>=T/3 and h>0 and s>A(2)**98
        a=c/h.sqrt()
        Glo=t0+(c/(y0+a))**2
        # The only available lower bound on S* is below 1. G*'s default upper
        # bound is T+h, strictly greater than T since h>0, without subtracting.
        assert Glo<1 and restart<s and Glo<s
        assert (s-t0)*y0**2>c**2
        assert (4*mu*c)**2*s<E**2
        assert row['actual_Lambda_upper']==''
        for col in ('entry_test','regular_test','blowup_test','continued_to_s','actual_R_lt_1','continued_to_T','actual_limit'):
            assert row[col]=='UNKNOWN',(j,col,row[col])
        assert (row['status'],row['reason'])==('UNRESOLVED','NO_ENTRY_BOUND')
        status[row['status']]+=1
        B=((mu*c*s/E).log()-h.log()/2)/2
        Bp=B+A('0.5')
        assert (B>0 or B<0) and (Bp>0 or Bp<0)
        cls='ORIGINAL_POSITIVE' if B>0 else 'IMPROVED_ONLY' if Bp>0 else 'NONPOSITIVE'
        assert cls==row['category']
        category[cls]+=1
        if log2(T)<A('44981.7'):
            p=(logJ-2*B)/l2
            assert p<0 or p>0
            test='SUFFICIENT' if p<0 else 'INSUFFICIENT'
        else:
            assert log2(s)>A('44981.7') and i==400
            test='OUTSIDE_HORIZON'
            p=None
        assert test==row['p_test']
        ptest[test]+=1
        # Rationalized loss, avoiding a small subtraction.
        loss=4*mu*c*s/(E*(T.sqrt()+h.sqrt()))
        low=log2(k**3*s*E/(180*mu*pi**2))/2
        calculations=dict(log2_s=log2(s),log2_h=log2(T)-n,B=B,B_plus=Bp,
            log2_R_if_P=p,log2_loss_floor=log2(loss),log2_stopped_low_last=low,
            log2_y_critical=log2(c)-log2(h)/2,
            log2_y_blowup=log2(E/(4*mu))-log2(h),
            log2_blowup_cost=log2(4*mu*c/E)+log2(s)/2)
        for col,x in calculations.items():
            lo,hi=row[col+'_lo'],row[col+'_hi']
            if x is None:
                assert lo==hi==''
            else:
                assert A(lo)<x<A(hi),(j,col,lo,hi,x)
                vals+=1
    assert vals==107766
    return dict(verified_intervals=vals,bits=bits,results=status,categories=category,p_tests=ptest)

for name in ('exact','printed'):
    overlap={b:precision(name,b) for b in (300,600,1200)}
    print(name,'T-s contains zero (original precision):',overlap,flush=True)
    print(name,json.dumps(validate(name)),flush=True)
