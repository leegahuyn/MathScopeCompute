"""Arb 없이 후기 비교 재귀, 두 격자의 판정과 모든 실수 열을 Decimal로 대조한다."""
from decimal import Decimal as D,localcontext
from hashlib import sha256
from pathlib import Path
import csv,json
from dec3622 import pi_agm

if not __debug__:
    raise RuntimeError('일반 모드에서 실행하시오.')


def late(pi,tf,C0):
    # 비교 재귀를 독립적으로 구현한다. 차분 오차를 줄이기 위해 115자리로 계산한다.
    M=2000
    R=D('1.05')
    K5=(D(30)/7)**5*(75*pi**2)**2
    G=lambda z:7*R**2*z**5/5-z**7
    edges=[R*j/96 for j in range(97)]
    radial=[(p*p,G(q)-G(p)) for p,q in zip(edges[1:],edges[2:])]
    U=[D('1e-7')]
    H=[D(0)]
    state=[]
    d=D(0)
    prev=D(1)
    floor=D('1e-9')
    for j in range(1,1601):
        v=D(j)/M
        r=((1-v).ln()/3).exp()
        X=r**5
        i=(19*j-19)//20
        a=U[i]
        rate=D(1)
        if i>0:
            lam=7*a*r*r/30
            B=H[i]/a**5
            agg=G(edges[1])*(1+floor)**2
            for z2,weight in radial:
                z=lam*z2
                decay=(1-(-z*B).exp())/B
                phase=(1+(3*(1-X)/(3*(1-X)+14*decay)).sqrt())/2
                agg+=weight*(floor+decay*phase.sqrt()/z)**2
            rate=max(rate,7*R**2/5-agg)
        b=U[-1]+1/(M*rate)
        H.append(H[-1]+(b**5-U[-1]**5)/prev)
        U.append(b)
        d+=max(a**4,b**4/rate)*5/(K5*M*tf*X)
        J=X/(4*C0*tf.sqrt())
        state.append((d+J*J,J,d,X))
        prev=X
    cut=min(state)[0]
    assert D('.4411300336611352')<cut<D('.4411300336611353')
    def Y(z):
        p=2-4*(D(4)/3).ln()
        b=D(1)/15-D(27)/640
        return min(C0*b/(((p*J)**2+b*(z-u)).sqrt()-p*J) for u,J,_,_ in state if z>u)
    def lam(a):
        I=C0**2*min(((a-t)/(a-u)).ln() for u,_,t,_ in state if u<a)
        x=min(X for _,_,t,X in state if t<a)
        y=Y(a)
        f=y/tf.sqrt()/(100 if a==D(15)/32 else 50)
        Z=(2*(1+y/(tf.sqrt()*f)).ln()+9*I/(32**4*pi**2*D('.729')))/D('1.3')
        A0=((1-D('.5').sqrt())/(30*pi*pi.sqrt())).sqrt()
        return 2*A0*(a.sqrt()*y).sqrt()+((I+f*x/2)*Z).sqrt()/(8*pi)
    results={}
    for n in (1,2,4,8):
        t=1-D(2)**-n
        results[n]=(Y(t),lam(t/2) if t/2>cut else None)
    return cut,results


def rows(name):
    with open(name,encoding='utf-8-sig',newline='') as f:
        return list(csv.DictReader(f))


def audit():
    pi=pi_agm()
    two=D(2)
    ln=two.ln()
    log=lambda p:p.ln()/ln
    mu=two**-4105
    L=pi*two**4097
    V=8*L**3
    E=V+992*L**2
    c=(6912*mu**3).sqrt()*pi**2
    C0=two**13*pi/D(243).sqrt()
    C=C0*mu*mu.sqrt()
    top=D('5.806688e13574')
    tf=top*mu**5/E**2
    cut,last=late(pi,tf,C0)
    print('후기 에너지 비교 상계',f'{cut:.22f}',flush=True)
    horizon=D('44981.7')
    lg5=log(D(5))
    H=two**15788
    reach=D('.23')+(C/(2*V))**2
    span=(C/H)**2
    def cap(t):
        if t<620:
            return D('1.12')*(1+(t+lg5)/2)
        return D('1.12')+ln*(min(t,horizon)-620)/2
    report=json.loads(Path('reach_summary.json').read_text())
    src='MathScope_fixed_T_n.csv'
    assert sha256(Path(src).read_bytes()).hexdigest()==report['input_sha256']
    sample=[(k//27,r['T'],int(r['n'])) for k,r in enumerate(rows(src)) if r['source']=='unknown']
    for grid in ('exact','printed'):
        name='reach_'+grid+'.csv'
        stats=report['grids'][grid]
        assert sha256(Path(name).read_bytes()).hexdigest()==stats['sha256']
        times={i:(D(t) if grid=='printed' else ((top*8192).ln()*i/400).exp()/8192)
               for i,t,n in sample if n==1}
        lt={i:log(t) for i,t in times.items()}
        A,B=log(C),log(E/mu)
        gap,lim,fraction=log(reach),log(cut*top),log(1+two.sqrt())
        count=active=bridge=0
        for k,((i,t,n),r) in enumerate(zip(sample,rows(name),strict=True),1):
            assert (int(r['original_id']),int(r['i']),r['T_display'],int(r['n']),r['grid'])==(k,i,t,n,grid)
            T=times[i]
            h=T/two**n
            s=T-h
            excluded=s/top>cut
            assert s>reach and r['initial_strong_status']=='UNRESOLVED'
            assert all(r[a]=='UNKNOWN' for a in ('continued_to_s','continued_to_T','regular_test','blowup_test','production_test'))
            assert r['if_Pav_to_T']=='YES' and r['if_Pav_to_s']==('YES' if excluded or h<span else 'UNKNOWN')
            Ls,Lh=log(s),lt[i]-n
            vals=dict(log2_s=Ls,log2_h=Lh,log2_entry_gap=Ls-gap,
                      log2_cut_over_s=lim-Ls,log2_restart_y=A-Lh/2,
                      log2_loss_fraction=2+A+Ls/2-B,log2_production_y=B-2-Lh,
                      P_budget=cap(Ls),P_budget_T=cap(lt[i]),
                      log2_preceding_loss=2+A+Lh/2-B-fraction,
                      log2_bridge_over_h=2*(A-15788)-Lh)
            if excluded:
                assert i==400 and r['first_blowup_in_window']=='EXCLUDED'
                assert r['all_Leray_Hopf_on_closed_window']=='CERTIFIED_REGULAR' and r['mesh_bits']=='0'
                y,l=last[n]
                z=y*mu*mu.sqrt()/(c*(two**n).sqrt())
                vals['R_upper_all_Leray_Hopf']=z
                assert r['R_lt_1_for_all_Leray_Hopf']==('YES' if z<1 else 'UNKNOWN')
                assert r['Lambda_upper_for_all_Leray_Hopf']==(str(int(l)+1) if l else '')
            else:
                active+=1
                bridge+=int(h<span)
                assert i<400 and r['first_blowup_in_window']==r['all_Leray_Hopf_on_closed_window']=='UNKNOWN'
                assert r['R_upper_all_Leray_Hopf_lo']==r['R_upper_all_Leray_Hopf_hi']==r['Lambda_upper_for_all_Leray_Hopf']==''
                assert r['R_lt_1_for_all_Leray_Hopf']=='UNKNOWN'
                m=int(r['mesh_bits'])
                F=E/(D('4.3')**2*(2*mu**5*h).sqrt())
                assert (two**(m-1)).sqrt()<=two**32*F<(two**m).sqrt()
            for field,x in vals.items():
                assert D(r[field+'_lo'])<x<D(r[field+'_hi']),(k,field,x)
                count+=1
        assert count==stats['values'] and active==stats['retested'] and bridge==stats['bridge']
        print(grid,'115자리 대조',count,'개, 미결 재검사',active,'개, 시작점까지의 평균 조건으로 연결',bridge,'개',flush=True)


if __name__=='__main__':
    with localcontext() as ctx:
        ctx.prec=115
        audit()
