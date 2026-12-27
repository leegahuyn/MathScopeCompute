"""실제 초기 해의 3차 불변량과 압력 헤시안 구간 검산. python reach_early.py"""
from itertools import permutations, product
import json
from flint import arb as F, ctx
import decision_early as prior

if not __debug__:
    raise RuntimeError("assert가 켜져 있어야 합니다.")


def first(bits):
    ctx.prec = bits
    v = [(F(i+1)/64, 1-4*(F(i)/64)**2) for i in range(16)]
    perms = list(permutations(range(3)))
    vel = third = deriv = diff = F(0)
    for (x,a),(y,b),(z,c) in product(v,repeat=3):
        ga=((a+F(1)/8)**2+4*x*x).sqrt()
        gb=((b+F(1)/8)**2+4*y*y).sqrt()
        fa=((a+F(3)/8)**2+(3*x+F(1)/4)**2).sqrt()
        fb=((b+F(3)/8)**2+(3*y+F(1)/4)**2).sqrt()
        A=[[x*c+b*z,a*c*gb+a*y*z,a*z+a*b/8],
           [b*c/8,x*c,x*b*z],[b*c*ga,y*c,b*z]]
        H=[[[c/8+b*z*ga,x*c*gb+y*z,x*z+b/8],
            [x*c*gb+y*z,a*c*fb+a*z/8,a*z*gb+a*y/8],
            [x*z+b/8,a*z*gb+a*y/8,a/8+a*b/4]],
           [[b*c/4,c/8,b*z/8],[c/8,x*c*gb,x*z],[b*z/8,x*z,x*b/8]],
           [[b*c*fa,y*c*ga,b*z*ga],[y*c*ga,c/8,y*z],[b*z*ga,y*z,b/8]]]
        vel=vel.max(((a*c+a*b*z)**2+(x*b*c)**2+(b*c)**2).sqrt())
        third=third.max(3*sum(A[0][i]*A[1][j]*A[2][k] for i,j,k in perms))
        trgrad=[3*sum(A[0][i]*A[1][j]*H[2][k][q]+A[0][i]*H[1][j][q]*A[2][k]+
                      H[0][i][q]*A[1][j]*A[2][k] for i,j,k in perms) for q in range(3)]
        deriv=deriv.max(sum(t*t for t in trgrad).sqrt())
        for i in range(3):
            diff=diff.max(sum(h[i][p]*h[p][j] for h in H for p in range(3) for j in range(3)))
    assert vel<F("1.45")
    assert third<F(".365") and 2*third*deriv**2<F("1.081")**3
    assert F("3.22")*diff<F("2.19")**3
    return [x.str(14) for x in (vel,third,deriv,(2*third*deriv**2).root(3),(F("3.22")*diff).root(3))]


def heat(bits):
    ctx.prec=bits
    N=2048
    step=1/(F(3).sqrt()*N)
    integ=F(0)
    for i in range(N):
        a=step*i
        b=((4-3*a*a).sqrt()-a)/2 if i else F(1)
        gap=(1-a*a).sqrt()-(1-b*b).sqrt()
        integ+=step*(1-3*a*a)*((a-b)**2+gap**2).root(3)/F(6).sqrt()
    g=F(2)/3
    pa=integ*F(2)**g*((5+g)/2).gamma()/(F(3)/2).gamma()
    pd=F(2).sqrt()*(F(4)/3).gamma()/F.pi()
    joint=2*(pa*pa+pd*pd-F(3).sqrt()*pa*pd).sqrt()
    assert joint<F('.428')
    sig=F(3)/7
    T=F('.428')/(F.pi()*sig).sqrt()/(1-sig)**(1-g/2)
    H=(4*F('.428'))**(1-g)*(2*T)**g/(g*(1-g))
    assert H<F('5.64')
    assert F('1.19')*g.sqrt()<F('.972')
    assert 4*(F('1.14')*g.sqrt()/F.pi().sqrt()).sqrt()<F('2.90')
    # 확산 오차에 대한 공통 상계
    assert F(5).exp()<2**8
    L=F(2)**60*(1+F("14.3")*F(2)**20)
    assert L<F(2)**85
    assert L*(F(12).sqrt()*F(2)**(-F(4105)/2)*F(5).exp())**g < F(2)**-1200
    assert F('1.225')>(F(3)/2).sqrt() and F('2.45')>F(6).sqrt()
    return [x.str(14) for x in (pa,pd,joint,H)]


def compare(bits):
    ctx.prec=bits
    n=16384
    M=F('1.45')
    B=F('1.172')
    C=F('1.279')
    K=Ko=F('2.19')
    G=F('.675')
    L=F('1.7')
    T=F('.365')
    N=F('1.081')
    delta=F('1.609')**2-B**2
    eps=F(2)**-200
    rats=[1+F(w)/n for w in (4,12,2,15,15,25,25,50,50)]
    time=exc=F(0)
    saved=[]
    V0,Q0,P0,R0,Qw,Pw,Rw,Hw,H0,rot=map(F,(
        '2.90','.474','.428','.972','.95','1.14','1.31','15.1','5.64','.817'))
    norm_factor=(1+Hw*Hw).sqrt()
    c3=F(3).sqrt()
    c6=F(6).sqrt()
    for j in range(1,5*n+1):
        vals=(M,B,C,K,Ko,G,L,T,N)
        caps=tuple(v*w for v,w in zip(vals,rats))
        m,bw,c,kw,ko,g,l,u,v=caps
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
        rates=(V0*m*amp.sqrt(),F('.409')*d*d+H,rot*b*c,
               Hk+F('1.37')*b*k,F('1.37')*b*ko+rot*c*ks,
               2*((d**3/c3).min(u+eps)+b*H),
               F('.545')*b*l+2*((c3*d*d*k).min(v+eps)+ks*H+b*Hk),
               mag**2/2+F('1.225')*d*d*H,
               F('.545')*b*v+mag*hold+F('2.45')*d*k*H+F('1.225')*d*d*Hk)
        nxt=tuple(a+h*r for a,r in zip(vals,rates))
        assert all(w<cap for w,cap in zip(nxt,caps)), (j,[float(w/cap) for w,cap in zip(nxt,caps)])
        M,B,C,K,Ko,G,L,T,N=nxt
        time+=h
        exc+=h*(b/c6-2/(1+time)).max(F(0))
        if j%(n//2)==0 or j in (26000,26214,28000,30000,4096):
            saved.append(dict(step=j, time=time.str(15), excess=exc.str(12), gradient=d.str(10)))
            cert={4096:('.126','0'),8192:('.18348','.014'),16384:('.21024','.173'),
                  24576:('.21860','.363'),26000:('.21963','.397'),26214:('.21977','.402'),
                  28000:('.22091','.444'),30000:('.22204','.492'),32768:('.22338','.559'),
                  40960:('.22618','.758'),49152:('.22785','.960'),57344:('.22886','1.162'),
                  65536:('.22948','1.365'),73728:('.22986','1.568'),81920:('.230','1.772')}
            a,y=cert[j]
            assert time>F(a) and (exc==0 if y=='0' else exc+F(2)**-3700<F(y))
    assert time<F('.24')
    return saved


def errors(bits):
    ctx.prec=bits
    T=F('.24')
    I=F(5)
    L=F.pi()*F(2)**4097
    V=(2*L)**3
    mu=F(2)**-4105
    assert 1+3000**2+3*F(2)**80*(L**2).log()+20<F(2)**100
    assert 24000*I.exp()<2**22 and 2*(3*I).exp()<2**24
    assert 2*(2**24*2**44+2**40*31+2**24)*((I+129*T)*2).exp()<F(2)**175
    assert (7*T).exp()*2**26<2**30
    assert (15*T).exp()*(2**26+8*2**11*2**30)<2**51
    assert 3*F(2)**70*(F(2)**100+F(2)**83+F(2)**41)+F(2)**114+F(2)**94<F(2)**175
    # 중심 상자 밖 기여, 경계적분, 이차 오차와 주파수 꼬리
    assert F(2)**200/L<F(2)**-3880
    k,K=F(2)**-20480,F(2)**24000
    tail=(T*k**3*V*(1+124/L)/(90*F.pi()**2*mu)).sqrt()+(T*V*(6*I).exp()/(F.pi()**2*mu*K)).sqrt()
    assert tail<F(2)**-3700
    a=k*((1+124/L)/2).sqrt()+2*(3*I).exp()/K
    assert a<k
    assert 4*3000*(a+a*a)+F(4)/3*V.sqrt()*(2**24*a)**(F(3)/2)<F(2)**-20460
    assert 6000*((F(2)**175/L).sqrt()+128*(31/L).sqrt()+a)<F(2)**-1940
    assert 8*F(2)**-3880+F(2)**-20450<F(2)**-3800
    return (tail.log()/F.const_log2()).str(15)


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
    return dict(bits=bits, initial=first(bits), heat=heat(bits), log2_tail=errors(bits), checkpoints=compare(bits))


if __name__=='__main__':
    prior.initial_identity()
    for precision in (300,600,1200):
        print(json.dumps(verify(precision),indent=2),flush=True)
