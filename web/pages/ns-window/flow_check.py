"""Independent Decimal check. No flint, flow.py, window.py or stored intermediate values."""
from decimal import Decimal as D, getcontext
from pathlib import Path
import csv
import json
import hashlib

if not __debug__:
    raise RuntimeError("Enable assertions.")
getcontext().prec = 72
root = Path(__file__).resolve().parent
pi = D('3.141592653589793238462643383279502884197169399375105820974944592307816406286')
two = D(2)
ln2 = two.ln()
mu = two**-4105
L = two**4097*pi
E = (2*L)**3*(1+124/L)
C = (two**26*pi**2*mu**3/243).sqrt()
scale = mu**5/E**2
delta = 6*scale
log_span = (D('5.806688e13574')*8192).ln()
r_const = (75*pi**2)**D('0.2')


def phi(z):
    """Evaluate (1-exp(-z))/z near zero, including z=0."""
    assert 0 <= z < D('0.00001')
    if z < D('1e-45'):
        return D(1)
    if z < D('1e-22'):
        return 1-z/2
    return (1-(-z).exp())/z


def radius(t):
    return r_const / (t+delta)**D('0.4')


def saved(total):
    # Product of panel contraction factors computed as one exponential.
    return 5*total*phi(total)/7


def prepare(t):
    ends = [t/two**j for j in range(128, 0, -1)]
    pieces = [2*(b-a)*radius(b)**2 for a,b in zip([0]+ends[:-1],ends,strict=True)]
    return saved(sum(pieces[:-1])), sum(pieces), radius(t)


def low_integral(s,dt,R,S):
    # Independently use the closed-form solution at each endpoint.
    total = D(0)
    for k in range(8):
        a,b = D(k)/8,D(k+1)/8
        q = (a*R)**2
        v0 = delta*(-q*s).exp()+s*phi(q*s)
        vals = []
        for j in range(5):
            t = j*dt/4
            vals.append(v0*(-q*t).exp()+(1-S)*t*phi(q*t))
        total += (b**7-a**7)*sum(max(x,y)**2 for x,y in zip(vals,vals[1:]))
    return 2*dt/4*R**7*total/(105*pi**2)


def check(grid,source,stats):
    path = root/f'flow_{grid}.csv'
    assert hashlib.sha256(path.read_bytes()).hexdigest()==stats['sha256']
    blocked = checks = prev = 0
    with path.open() as fp:
        for idx,(r,u) in enumerate(zip(csv.DictReader(fp),source,strict=True),1):
            i = (idx-1)//27+1
            n = int(u['n'])
            assert (int(r['original_id']),int(r['i']),int(r['n']),r['grid'],r['T_display'])==(idx,i,n,grid,u['T'])
            if prev!=i:
                T = (log_span*i/400).exp()/8192 if grid=='exact' else D(u['T'])
                assert T/2 > two**98
                t = T*scale
                pad,half_exp,R = prepare(t)
                prev = i
            f = two**(-n)
            dt = t*f
            s = (1-f)*t
            S = saved(half_exp + 2*(t/2-dt)*radius(s)**2)
            low = low_integral(s,dt,R,S)
            p = 4*mu*C*(T*f).sqrt()/E
            M = 4/(9*(1+2*(1-S)/p))
            assert 0 < pad < S < D('0.01') and 0 < low < 1-S and 0 < p < 1-S
            assert r['pad_saved_used']==('EXCEPT_J0' if n==1 else 'ALL')
            for name,value in dict(saved=S,low_D=low,margin=M,R=R,pad_saved=pad,p0=p).items():
                a,b = (D(r[f'log2_{name}_{side}']) for side in ['lo','hi'])
                assert a < value.ln()/ln2 < b and b-a<=D('4e-8'), (idx,name)
                checks += 1
            hit = n==1 and p<two**-4090
            assert r['blocked0']==('YES' if hit else 'UNKNOWN')
            blocked += hit
            for j in range(7):
                assert p/two**(D(j)/2) < 1-S
                assert 2*(1-pad)*two**(D(j)/2)/p > 1
            assert all(r[k]=='UNKNOWN' for k in ('regular_test','growth_test','defect_test'))
            assert (r['binary_lower'],r['binary_upper'],r['levels'],r['pairs'],r['gap_levels'])==('0','1','7','127','7')
            assert r['verdict']=='UNRESOLVED' and r['dns_status']=='NOT_RESOLVED'
            assert r['D_measured']==r['W_measured']==''
    assert blocked==stats['blocked0']==327 and checks==stats['values']==64638
    print(grid, 'PASS',len(source),'rows,',checks,'log2 enclosures,',blocked,'blocked j=0')


if __name__=='__main__':
    raw = root/'MathScope_fixed_T_n.csv'
    report = json.loads((root/'flow_summary.json').read_text())
    assert hashlib.sha256(raw.read_bytes()).hexdigest()==report['input_sha256']
    with raw.open(encoding='utf-8-sig') as f:
        data = [r for r in csv.DictReader(f) if r['source']=='unknown']
    assert len(data)==10777
    for grid in ('exact','printed'):
        check(grid,data[:-4],report['grids'][grid])
    print('PASS 72-digit independent Decimal checks. Numerical cross-check only.')
