"""Arb verification of strain tests for the original positive budgets.
Run python strain_check.py MathScope_fixed_T_n.csv after local_check.py.
No terminal strain is sampled. Stopped integral estimates only use the regular arc.
"""
import csv, json, sys, hashlib, flint
import sympy as sp
from pathlib import Path
from collections import Counter
from flint import arb as F, ctx
from local_check import log, enc, readgrid
from strain_band import bounds, implications

if not __debug__:
    raise RuntimeError("Assertions required")
names = ('log2_s log2_h B B_plus log2_mean_target log2_mean_plus '
         'B_prefix log2_stopped_low_full log2_stopped_low_last '
         'log2_conditional_R log2_dist_floor log2_collar').split()
def precise(x):
    """각 정밀도에서 별도로 계산한 구간을 바깥으로 반올림한다."""
    p = 10**16
    a = int((x*p).lower().floor().unique_fmpz()) - 1
    b = int((x*p).upper().ceil().unique_fmpz()) + 1
    assert 0 < F(a)/p < x < F(b)/p
    return [f"{z//p}.{z%p:016d}" for z in (a,b)]


def identities():
    # 기호 계산은 행렬과 스칼라 항등식만 확인한다.
    a,d,t,u,v,r,x = sp.symbols('a d t u v r x', positive=True)
    shear = sp.Matrix([[0,a,d],[a,0,-2*t*a*d],[d,-2*t*a*d,0]])
    assert sp.expand(shear.det()+4*t*a*a*d*d)==0
    assert sp.expand((shear-sp.eye(3)/t).det()*t**3 + (1-t*t*(a*a+d*d)))==0
    corner=shear.subs({a:sp.Rational(1,2),d:sp.Rational(1,2)})
    assert sp.expand((x*sp.eye(3)-corner).det()-(x-t/2)*(x*x+t*x/2-sp.Rational(1,2)))==0
    # 고윳값이 -(u+v), u, v인 경우
    assert sp.expand(2*u*((u+v)**2+u**2+v**2)-4*(u+v)*u*v)==4*u**3
    assert sp.integrate((x**2-x**4),(x,0,1))==sp.Rational(2,15)
    assert sp.factor(1-r**2*x/(1-r**2*(1-x))-(1-r**2)/(1-r**2*(1-x)))==0
    assert 4*1728==6912


def constants(bits):
    ctx.prec=bits
    pi=F.pi()
    mu=F(2)**-4105
    L=pi*F(2)**4097
    vol=(2*L)**3
    E=vol*(1+124/L)
    c=(6912*pi**4*mu**3).sqrt()
    k,K=F(2)**-20480,F(2)**24000
    H=F(2)**15600
    eps=F(2)**-32
    q0=1+F(13)**2*31/(64*L)
    assert (F(13)/8)**2*31 < 124
    # Common comparison on both grids through time T_399.
    A=(F(102)/100).exp()
    assert 1+2*eps<F(102)/100
    assert A*E*(1+F(2)**821)**4 < H
    assert 5*A*E/(2*mu*F(2)**821)<H
    assert (H/(2*K)).sqrt()<mu/2
    assert F(16)/(27*pi**4)<1 # (sharp homogeneous Sobolev constant)^6
    # Early estimates of actual strain from the existing pressure note
    Tu=F(2)**F("44981.7")
    assert (k**3*Tu*E/(90*pi**2*mu)).sqrt()<eps
    assert 16*3*16*8**3<12**5*pi
    assert F(6).sqrt()/(4*pi)<F(1)/5
    assert 2*F(8).sqrt()/(4*pi/3/8**3).sqrt()<128 and F(4*8*512)/5<3300
    assert 4**4*F(3).sqrt()<512 and 20*513*2<42000
    assert F(8).sqrt()/512<F(1)/128 and 2*pi/L<1
    first=F(13)/240*F(16).log()
    half=F(13)/240*(F(17)/2).log()
    assert first<F('0.151') and half<F('0.116')
    # Localized relative energy test in strain_obstruction.md
    u=F(300); limit=F(1408)
    def src(x):return 70000+1600*mu+4*mu*L*(1+x)**2
    def collar(x):return (1+x*src(x))/L
    def exp_cost(x,B):
        return F(42000)/(L**(F(1)/5))*(12*x**(F(2)/5)*B**(F(3)/5)+2*x/(L**(F(3)/5)))
    assert src(u)<10**5 and exp_cost(u,limit)<F('0.01')
    assert exp_cost(F(2)**1400,F(18000))<F('0.01')
    assert F('0.01').exp()<2
    assert (1+u*10**5)/L*(2*limit+F('0.01')).exp()<F(1)/512
    assert (u*u-4)/48>limit
    return mu,L,E,c,k,q0,A,collar,{'prefix_1_32':enc(first),'last_half_1_32':enc(half),
             'localized_log2_error_ceiling':enc(log((1+u*10**5)/L)+ (2*limit+F('0.01'))/F.const_log2()),
             'high_absorption_log2_fraction':enc(log((H/(2*K)).sqrt()/mu))}
def solve(rows,grid,bits):
    mu,L,E,c,k,q0,A,collar,recs=constants(bits)
    pi=F.pi()
    t0=F(2)**-13; end=F(5806688)*10**13568; step=(end/t0).log()/400
    saved={}
    additional=[]
    ans=[]
    for j,(i,txt,n) in enumerate(rows):
        if i not in saved:
            saved[i]=F(txt) if grid=='printed' else (end if i==400 else t0*(i*step).exp())
        T=saved[i];x=F(2)**(-n);h=T*x;s=T*(1-x)
        b=E*h.sqrt()/(mu*c*s)
        assert b>1 or b<1
        if b>1:
            assert b < F(1).exp() or b > F(1).exp()
            if b < F(1).exp():
                additional.append(dict(i=i,n=n,B_plus=enc((1-b.log())/2),status="UNRESOLVED"))
            continue
        B=-b.log()/2; J=B+F(1)/2
        assert 1<B<J<18000 and s>F(2)**99 and s**2/64>J
        assert (b*(2*J-1).exp()).contains(1)
        assert 2*mu*s*q0<1 or 2*mu*s*q0>1
        z=q0 if 2*mu*s*q0<1 else 1/(2*mu*s)
        P=-(E*h.sqrt()*z/c).log()/2+mu*s*z
        assert P<1408 or P>1408
        low=(k**3*s*E/(90*pi**2*mu)).sqrt()
        assert low < F(2)**-32
        ratio=5*A*b/2
        assert ratio<F('0.845')
        assert s<F(2)**1400 or s>F(2)**1400
        D=collar(s)
        floor=b/((F(1)).exp()*2048)
        assert D<floor or D>floor
        sign=int(s<F(2)**1400 and D<floor)
        # 기존 후보와 강화한 세 검사를 모두 보존한다.
        assert P<2800 or P>2800
        delta=64*J/s
        assert 0 < delta < 1 and 64*J<s/2
        short=(1+delta*(70000+1600*mu+4*mu*L*(1+s)**2))/L
        viscous=(1+64*J*(70000+1600*mu))/L
        assert short<floor or short>floor
        assert viscous<floor or viscous>floor
        assert sign <= int(short<floor) <= int(viscous<floor)
        assert s>F(2)**4130 or s<F(2)**4130
        extras=(int(P<2800), int(short<floor), int(viscous<floor), int(s>F(2)**4130))
        metrics=[log(s),log(h),B,J,log(2*B/s),log(2*J/s),P,log(low),log(low)-F(1)/2,
                 log(ratio),log(floor),log(D)]
        ans.append(((j+1,i,txt,n,int(P<1408),sign,*extras),metrics))
    assert len(ans)==3622
    lim=(k**3*saved[399]*E/(90*pi**2*mu)).sqrt()
    assert lim<F(2)**-32 and saved[399]<F(2)**F("44981.7")
    assert [(d['i'],d['n']) for d in additional] == [(391,1024),(400,8)]
    recs.update(implications((-2*min(x[2] for key,x in ans)).exp()))
    recs['additional_positive_B_plus']=additional
    recs['log2_low_T399']=enc(log(lim))
    recs['max_R_if_band_test']=enc(F(2)**max(x[9] for key,x in ans))
    return ans,recs
def main(src):
    identities()
    rows=readgrid(src)
    with src.open(encoding="utf-8-sig", newline="") as f:
        raw=list(csv.DictReader(f))
    levels=[int(r["n"]) for r in raw[:27]]
    assert levels==sorted(set(levels)) and len(levels)==27
    for j,r in enumerate(raw):
        i,m=divmod(j,27)
        assert r["T"]==raw[27*i]["T"] and int(r["n"])==levels[m]
        assert (r["source"]=="unknown")==(0<i<400 or (i==400 and m<4))
    data={}
    summary=dict(precision_bits=[300,600],flint=flint.__version__,grids={},
        source_hash=hashlib.sha256(src.read_bytes()).hexdigest(),
        scope='후기 실제 해의 도달과 변형률 상계는 미확인이다. 두 격자는 동일한 표본의 서로 다른 시간 정의이다.',
        assertion_tested='격자별 10,777개 부호 검사와 3,622개 양의 기존 문턱에 대한 12개 스칼라 구간 대조 및 필요조건 검사',
        original_unknown=len(rows),remaining_unknown=len(rows),metrics=names,
        status_counts=dict(CERTIFIED_REGULAR=0, CONDITIONAL=0, INSUFFICIENT_BOUND=0,
                           UNRESOLVED=3622, CERTIFIED_BLOWUP=0),
        convention='B = -ln(b)/2, B_plus = B + 1/2. B_prefix는 초기부터의 별도 검사이다. 거리의 필요조건은 s에 도달하고 Λ_s < B_plus일 때 적용한다.',
        low_mode='|ξ| ≤ 2^-20480, 최대 정칙구간 안에서 적분한다. 조건부 R에는 strain.md의 미해결 부등식이 필요하다.')
    constants_by_precision=[bounds(p) for p in (300,600,1200)]
    assert constants_by_precision[0]==constants_by_precision[1]==constants_by_precision[2]
    summary['band_constants']=constants_by_precision[0]
    summary['early_bounds']={'S_star_strict_lower':'1/20','alpha_excess_upper_to_1_20':'0.099',
        'alpha_excess_upper_to_1_29':'2^-3700','beta_excess_to_1_20':'0',
        'prefix_strict_lower_before_min_106_S_star':2800}
    allkeys=[]
    for grid in ('exact','printed'):
        a,ca=solve(rows,grid,300);b,cb=solve(rows,grid,600)
        assert ca==cb
        with open('local_'+grid+'.csv',encoding='utf8') as f:
            previous=list(csv.DictReader(f))
        assert [i+1 for i,r in enumerate(previous) if r['positive_strain_budget']=='1']==[key[0] for key,_ in a]
        counts=Counter(k[1] for k,x in a)
        assert set(counts)==set(range(1,400))
        source=Path('strain_'+grid+'.csv')
        first={};last={}; keys=[]
        with source.open('w',newline='',encoding='utf8') as f:
            w=csv.writer(f)
            w.writerow(['positive_id','original_id','i','T_display','n','prefix_test_excluded','collar_test',
                        'group_first_n','group_size','grid']+[name+'_'+q for name in names for q in ('lo','hi')]+
                       ['actual_Lambda_upper','continued_to_s','actual_R_lt_1','actual_limit',
                        'continued_to_T','B_plus_300_lo','B_plus_300_hi','B_plus_600_lo','B_plus_600_hi',
                        'prefix_test_excluded_2800','collar_test_short','collar_test_viscous','heat_test',
                        'log2_group_R_if_band_lo','log2_group_R_if_band_hi','status'])
            for m,((ka,xa),(kb,xb)) in enumerate(zip(a,b,strict=True)):
                assert ka==kb
                j,i,txt,n,exc,obs,*extra=ka
                if i in last:assert n>last[i][0] and xa[2]>last[i][1] and xa[3]>last[i][2]
                first.setdefault(i,n);last[i]=n,xa[2],xa[3]
                assert F(previous[j-1]['strain_budget_lo'])<xa[2]<F(previous[j-1]['strain_budget_hi'])
                nums=[]
                for u,v in zip(xa,xb,strict=True):
                    assert u.overlaps(v)
                    nums.extend(enc(u.union(v)))
                keys.append(ka)
                # 같은 T의 첫 n에서 얻은 조건부 상계만을 사용한 Miller 전파 예시.
                # 실제 판정과 분리하며 h'/h는 두 큰 시각을 빼지 않고 계산한다.
                if first[i]==n:
                    r=F(2)**xb[9]
                    assert 0<r<F('0.845')
                q=F(2)**(first[i]-n)
                grouped=r*(q/(1-r*r*(1-q))).sqrt()
                assert 0<grouped<F('0.845')
                w.writerow([m+1,*ka[:6],first[i],counts[i],grid,*nums,'','UNKNOWN','UNKNOWN','UNKNOWN',
                            'UNKNOWN',*precise(xa[3]),*precise(xb[3]),*extra,*enc(log(grouped)),'UNRESOLVED'])
        allkeys.append(keys)
        assert len(first)==399 and len(names)==12
        assert sum(k[4] for k in keys)==573 and sum(k[5] for k in keys)==24
        with source.open(encoding='utf8', newline='') as f:
            data[grid]=list(csv.DictReader(f))
        assert len(data[grid])==len(a)
        enhanced=[sum(key[j] for key in keys) for j in (6,7,8)]
        assert enhanced == [1099,57,599], enhanced
        heat=[k for k in keys if k[9]]
        intersection=sum(k[8] for k in heat)
        assert (len(heat),len({k[1] for k in heat}),intersection)==(3406,363,499)
        summary['grids'][grid]={'rows':len(a),'overlap_pairs':len(a)*len(names),
          'prefix_test_excluded':sum(k[4] for k in keys),'collar_test':sum(k[5] for k in keys),
          'prefix_test_excluded_2800':enhanced[0], 'collar_test_short':enhanced[1], 'collar_test_viscous':enhanced[2],
          'heat_test':len(heat), 'heat_time_groups':363, 'heat_viscous_intersection':intersection,
          'time_groups':len(first),'newly_certified_actual_points':0,'unknown':len(a),
          **ca,'sha256':hashlib.sha256(source.read_bytes()).hexdigest()}
    assert allkeys[0]==allkeys[1]
    full=Path('strain_data.json')
    with full.open('w',encoding='utf8',newline='\n') as out:
        out.write('{\n')
        for idx,(key,records) in enumerate(data.items()):
            if idx:
                out.write(',\n')
            out.write(json.dumps(key)+': [\n')
            out.write(',\n'.join(json.dumps(r,separators=(',',':')) for r in records))
            out.write('\n]')
        out.write('\n}\n')
    assert json.loads(full.read_text(encoding='utf8'))==data
    summary['data_sha256']=hashlib.sha256(full.read_bytes()).hexdigest()
    result=json.dumps(summary,indent=2,ensure_ascii=False)+'\n'
    Path('strain_summary.json').write_text(result, encoding='utf8', newline='\n')
    print(result,end='')
if __name__=='__main__':main(Path(sys.argv[1]))
