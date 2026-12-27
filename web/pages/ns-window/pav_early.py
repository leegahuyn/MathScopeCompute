"""실제 초기 해의 소용돌이 가속도와 적분된 압력핵 구간 검산. python pav_early.py"""
import json
from flint import arb as F, ctx
import decision_early as prior

if not __debug__:
    raise RuntimeError("assert가 켜져 있어야 합니다.")


import reach_early as earlier


def kernels(bits):
    ctx.prec=bits
    L=F(1)/64
    R=F(16)
    mass=3*(F.pi()/2).sqrt()
    def moments(t):
        z=(-t*t/2).exp()
        c=mass*(t/F(2).sqrt()).erf()-(3*t+t**3)*z
        b=5*c-t**5*z
        a=7*b-t**7*z
        return a,b,c
    def upper(x,y):
        a,b,c=[l.union(u) for l,u in zip(x,y)]
        p3=((b-3*c)**2+6*c**2)/3
        p4=2*(a-5*b+2*c)**2/15+8*(c-b)**2/5+28*c**2/15+2*(4*b*c+2*b**2)/15
        return p3.upper().sqrt(),p4.upper().sqrt()
    u=L
    left=moments(u)
    # t <= L: both norms <= 8 t^5
    s3=2*L**4
    s4=8*L**3/3
    for i in range(1,24577):
        t=(F(1)/64)*F(2)**(F(i)*10/24576)
        right=moments(t)
        a,b=upper(left,right)
        s3+=a*(1/u-1/t)
        s4+=b*(1/u**2-1/t**2)/2
        left=right
        u=t
    a,b=upper(left,(35*mass,5*mass,mass))
    s3+=a/R
    s4+=b/(2*R**2)
    factor=(4/(3*F.pi())).sqrt()
    x=s3*factor/F(2).sqrt()
    y=s4*factor/2
    z=4*(x/(2*F.pi().sqrt())).sqrt()
    g=F(2)/3
    sig=F(3)/7
    ratio=1/(F.pi()*sig).sqrt()/(1-sig)**(1-g/2)
    sq=F.pi()*(1-sig)**(2-g)/4
    fix=1-g*(1-g)*(sq/(3*(3-g))-sq**2/(10*(5-g)))
    coef=4**(1-g)*(2*ratio)**g/(g*(1-g))*fix
    q=(F(1)/5).sqrt()*(1-(F(2)/35-F(1)/25)/(F(2)/5*((F(1)/2).sqrt()+(F(1)/5).sqrt())**2))*3/F(2).sqrt()
    assert coef*F('.427')<F('5.561') and coef*F('1.14')<F('14.846')
    assert F('.817')*F('1.172')*F('1.279')<F('1.225')
    assert F('.817')*(F('1.172')+F('1.279'))*F('2.19')<F('4.4')
    assert z<F('2.662') and y<F('.855') and q<F('.919')
    return [v.str(13) for v in (x,y,z,q,coef*F('.427'),coef*F('1.14'))]


def compare(bits):
    ctx.prec=bits
    n=8192
    M=F('1.45')
    B=F('1.172')
    C=F('1.279')
    K=Ko=F('2.19')
    G=F('.675')
    L=F('1.7')
    T=F('.365')
    N=F('1.081')
    J=F('1.225')
    Y=F('4.4')
    delta=F('1.609')**2-B**2
    eps=F(2)**-200
    rats=[1+F(w)/n for w in (4,12,2,15,15,25,25,50,50,20,25)]
    time=exc=F(0)
    saved=[]
    V0,Q0,P0,R0,Qw,Pw,Rw,Hw,H0,rot=map(F,(
        '2.662','.474','.427','.855','.919','1.14','1.31','14.846','5.561','.817'))
    norm_factor=(1+Hw*Hw).sqrt()
    c3=F(3).sqrt()
    c6=F(6).sqrt()
    for j in range(1,5*n+1):
        vals=(M,B,C,K,Ko,G,L,T,N,J,Y)
        caps=tuple(v*w for v,w in zip(vals,rats))
        m,bw,c,kw,ko,g,l,u,v,jj,yy=caps
        q=Qw*c
        lo=(q/(Pw*ko))**3
        hi=(Rw*m/q)**2
        assert lo<hi
        biot=q*(5+(hi/lo).log())
        b=bw.min(biot)
        d=(bw*bw+delta).sqrt().min((b*b+c*c).sqrt())
        h=1/(n*d)
        ks=kw.min(Hw*ko)
        k=kw.min(norm_factor*ko)
        assert 0<d<3000 and 0<k<F(2)**60 and m<F(2)**40
        fp=(b*b).min(g+eps)
        fm=(c*c).min(g+eps)
        amp=(fp+fm)/2
        mag=fp.max(fm)
        hold=(2*d*k).min(l+eps)
        q=Q0*amp
        lo=(q/(P0*hold))**3
        hi=R0*m*m/q
        assert lo<hi
        H=q*(4+(hi/lo).log())
        Hk=H0*hold
        assert H<F(2)**60
        rates=(V0*m*amp.sqrt(),F('.409')*d*d+H,(rot*b*c).min(jj+eps),
               Hk+F('1.37')*b*k,F('.545')*b*ko+(rot*(b*ko+c*ks)).min(yy+eps),
               2*((d**3/c3).min(u+eps)+b*H),
               F('.545')*b*l+2*((c3*d*d*k).min(v+eps)+ks*H+b*Hk),
               mag**2/2+F('1.225')*d*d*H,
               F('.545')*b*v+mag*hold+F('2.45')*d*k*H+F('1.225')*d*d*Hk,
               (mag/3+rot*H)*c,
               F('.545')*b*yy+(mag/3+rot*H)*ko+(hold/3+rot*Hk)*c)
        nxt=tuple(a+h*r for a,r in zip(vals,rates))
        assert all(w<cap for w,cap in zip(nxt,caps)), (j,[float(w/cap) for w,cap in zip(nxt,caps)])
        M,B,C,K,Ko,G,L,T,N,J,Y=nxt
        time+=h
        exc+=h*(b/c6-2/(1+time)).max(F(0))
        if j%(n//4)==0:
            saved.append(dict(step=j, time=time.str(15), excess=exc.str(12), gradient=d.str(10)))
            checks={2048:('.12641','0'),12288:('.22313','.357'),18432:('.23044','.651'),
                    24576:('.23379','.952'),40960:('.2364','1.763')}
            if j in checks:
                t,r=checks[j]
                assert time>F(t) and (exc==0 if r=='0' else exc+F(2)**-3700<F(r))
    assert time<F('.27')
    return saved


def errors(bits):
    ctx.prec=bits
    T=F('.27')
    I=F(5)
    L=F.pi()*F(2)**4097
    V=(2*L)**3
    mu=F(2)**-4105
    assert 1+3000**2+3*F(2)**80*(L**2).log()+20<F(2)**100
    assert 24000*I.exp()<2**22 and 2*(3*I).exp()<2**24
    assert 2*(2**24*2**44+2**40*31+2**24)*((I+129*T)*2).exp()<F(2)**190
    assert (7*T).exp()*2**26<2**30
    assert (15*T).exp()*(2**26+8*2**11*2**30)<2**52
    assert 3*F(2)**70*(F(2)**100+F(2)**83+F(2)**41)+F(2)**114+F(2)**94<F(2)**190
    # 중심 상자 밖 기여, 경계적분, 이차 오차와 주파수 꼬리
    assert F(2)**210/L<F(2)**-3880
    k,K=F(2)**-20480,F(2)**24000
    tail=(T*k**3*V*(1+124/L)/(90*F.pi()**2*mu)).sqrt()+(T*V*(6*I).exp()/(F.pi()**2*mu*K)).sqrt()
    assert tail<F(2)**-3700
    a=k*((1+124/L)/2).sqrt()+2*(3*I).exp()/K
    assert a<k
    assert 4*3000*(a+a*a)+F(4)/3*V.sqrt()*(2**24*a)**(F(3)/2)<F(2)**-20460
    assert 6000*((F(2)**190/L).sqrt()+128*(31/L).sqrt()+a)<F(2)**-1930
    assert 8*F(2)**-3880+F(2)**-20450<F(2)**-3800
    u,t=F(1)/5,F('.2364')
    D=((4+t*t)/(4+u*u)).log()/2-2*((1+t)/(1+u)).log()
    assert D+F(2)**-3800<F('-.057')
    return {'log2_tail': (tail.log()/F.const_log2()).str(15), 'signed_main':D.str(15)}


def verify(bits):
    ctx.prec=bits
    prior.old_heat(bits)
    a,d,b,_=map(F,prior.initial(bits))
    assert a<F('.675') and (2*a*d*d).root(3)<F('1.7') and b<F('1.172')
    assert F(662)/256<F('1.609')**2
    assert F(prior.old_initial())<F('1.279')**2
    # 확산 비교의 오차
    assert F(6).exp()<2**9 and F(12).sqrt()*F(6).exp()<2**11
    assert F(2)**85*(F(2)**(11-F(4105)/2))**(F(2)/3)<F(2)**-1200
    assert F(2)**400*F(2)**-1200<F(2)**-200
    assert F('1.225')**2>F(3)/2 and F('2.45')**2>6
    heat=earlier.heat(bits)
    assert F(heat[2])<F('.427')
    return dict(bits=bits, initial=earlier.first(bits), heat=heat, kernels=kernels(bits), errors=errors(bits), checkpoints=compare(bits))


if __name__=='__main__':
    prior.initial_identity()
    for precision in (300,600,1200):
        print(json.dumps(verify(precision),indent=2),flush=True)
