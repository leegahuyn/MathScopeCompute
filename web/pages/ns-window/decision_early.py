"""실제 해의 407/2000 연장. python decision_early.py
기존 열핵과 초기 상계는 post20_early.py와 함께 검증한다.
"""
import json
from post20_early import initial as old_initial, heat as old_heat

if not __debug__:
    raise RuntimeError("assert를 켜고 실행해야 합니다.")
from flint import arb as F,ctx
from itertools import product

def initial(prec):
    ctx.prec=prec
    N=16
    intervals = [(F(j+1)/(4*N),1-4*(F(j)/(4*N))**2) for j in range(N)]
    one8=F(1)/8
    one4=F(1)/4
    two3=F(2)/3
    def liprow(Q):
        r,s,t=Q
        return r.max(t)+s
    def lipmix(M):
        return sum(v*v for v in M).sqrt()
    def angle(Q):
        r,s,t=Q
        return ((r+t)**2+4*s*s).sqrt()
    def eigen(r,s,t):
        return (r+t+((r-t)**2+4*s*s).sqrt())/2
    def matrices(a,b,c,x,y,z,u,v,w):
        X=(b**2*z**2*a**2,b**2*(z**2*a*x+a*c*w*x),b**2*(z**2*x**2+a*c*w*(a+u)))
        Y=(c**2*x**2*b**2,c**2*(x**2*b*y+a*u*b*y),c**2*(x**2*y**2+a*u*b*(b+v)))
        M=(b*b*c*z*a*x,b*b*c*z*(a*a+x*x+a*u),b*c*z*y*(a*a+2*x*x+2*a*u))
        return X,Y,M
    # 각도·도함수의 변화율은 모두 음이 아닌 계수의 다항식으로 계산한다.
    import sympy as sp
    A=sp.symbols('a b c x y z u v w')
    def bound(expr,j):
        return (expr.diff(A[j])*A[j+3]+expr.diff(A[j+3])*A[j+6]+expr.diff(A[j+6])/4)
    jac=[sp.lambdify(A,[[bound(p,j) for p in mat] for mat in matrices(*A)],modules="math")
         for j in range(3)]
    F0=G0=B0=F(0)
    for (x,a),(y,b),(z,c) in product(intervals,repeat=3):
        args=(a,b,c,x,y,z,one8,one8,one8)
        X,Y,M=matrices(*args)
        mx=eigen(X[0]+M[0]/2,X[1],X[2]+(M[1]+M[2])/2)
        my=eigen(Y[0]+(M[0]+M[1])/2,Y[1],Y[2]+M[2]/2)
        F0=F0.max(2*(mx+my))
        g=[]
        for j in range(3):
            U,V,R=jac[j](*args)
            h=liprow(U)+liprow(V)+lipmix(R)
            if j<2:h+=angle((X,Y)[j])+lipmix(M)
            g.append(h)
        G0=G0.max(2*lipmix(g))
        for u in (-one8,one8):
            h12=c*((a*(b+one8)+u*b)**2+4*a*a*y*y).sqrt()+a*y*z
            h13=a*z+b*((a*one8+c*(a-u))**2+4*c*c*x*x).sqrt()
            h23=x*b*z+y*c
            B0=B0.max(((c*x+b*z)**2+(c*x)**2+(b*z)**2+(h12*h12+h13*h13+h23*h23)/2).sqrt())
    assert F0<F('.68') and (2*F0)**(F(1)/3)*G0**two3<F('1.71') and B0<F('1.18')
    assert F('1.14')>(F(6).sqrt()*F('.465'))
    P=F('1.14')
    gamma=F(2)/3
    sigma=F(3)/7
    T=P/(F.pi()*sigma).sqrt()/(1-sigma)**(1-gamma/2)
    H=(4*P)**(1-gamma)*(2*T)**gamma/(gamma*(1-gamma))
    assert H<F('15.1')
    assert F(3)/2*(F(2)/5).sqrt()<F('.95')
    assert 4/(3*F.pi()).sqrt()<F('1.31')
    assert F(2)/3*(F(2)/3).sqrt()<F('.545')
    # 역방향 확산 경로의 분산 및 횔더 오차 한계
    Kmax=F(2)**60
    dmax=F(2)**20
    mu=F(2)**-4105
    A=Kmax*(1+(2+2*F('6.15'))*dmax)
    r=(12*mu).sqrt()*F(4).exp()
    assert A**2*r**(2*gamma)<F(2)**-200
    assert 2*A**2*(r*F(4).exp())**gamma < F(2)**-200
    return [q.str(14) for q in (F0,G0,B0,H)]

def initial_identity():
    """초기 압력 원천의 두 이차형식과 혼합항을 검증한다."""
    import sympy as sp
    a,b,c,x,y,z,u,v,w,h,l,i,j=sp.symbols("a b c x y z u v w h l i j")
    ga=a*h-x*l
    gb=b*i-y*j
    sa=(a-u)*l+2*x*h
    sb=(b-v)*j+2*y*i
    A=sp.Matrix([[x*c*gb-b*z*ga,a*c*sb+a*y*z*l,a*z*gb+a*b*w*l],
                 [u*b*c*j,-x*c*gb,x*b*z*j],[b*c*sa,y*c*ga,b*z*ga]])
    XX=b*b*(z*z*ga**2+a*c*w*l*sa)
    YY=c*c*(x*x*gb**2+a*u*b*j*sb)
    MIX=b*c*z*(b*a*x*i*h+b*(a*a+x*x-a*u)*i*l-y*(a*a+2*x*x-2*a*u)*j*l)
    assert sp.expand((A*A).trace()-2*(XX+YY+MIX))==0

def comparison(bits):
    ctx.prec=bits
    n=8192
    M=F(13)/8
    B=F('1.18')
    C=F('1.28')
    K=Ko=F('2.56')
    G=F('.68')
    L=F('1.71')
    delta=F('1.61')**2-B**2
    eps=F(2)**-200
    rat=1+F(32)/n
    time=exc=F(0)
    saved=[]
    # 차례로 압력 기울기, 2차 열핵, 4차 열핵, 비오–사바르의 상계
    V0,Q0,P0,R0,Qw,Pw,Rw,Hw,H0,rot=map(F,(
        '3.21','.474','.465','1.19','.95','1.14','1.31','15.1','6.15','.817'))
    norm_factor=(1+Hw*Hw).sqrt()
    c3=F(3).sqrt()
    c6=F(6).sqrt()
    for j in range(1,3*n+1):
        # 현재 단계의 확대 상계
        m,bw,c,kw,ko,g,l=(v*rat for v in (M,B,C,K,Ko,G,L))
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
        assert 0<d<430 and 0<k<F(2)**60
        amp=((b*b).min(g+eps)+(c*c).min(g+eps))/2
        hold=(2*d*k).min(l+eps)
        q=Q0*amp
        lo=(q/(P0*hold))**3
        hi=R0*m*m/q
        assert lo<hi
        H=q*(4+(hi/lo).log())
        Hk=H0*hold
        rates=(V0*m*amp.sqrt(),
               F('.409')*d*d+H,
               rot*b*c,
               Hk+F('1.37')*b*k,
               F('1.37')*b*ko+rot*c*ks,
               2*(d**3/c3+b*H),
               F('.545')*b*l+2*(c3*d*d*k+k*H+b*Hk))
        nxt=tuple(u+h*r for u,r in zip((M,B,C,K,Ko,G,L),rates))
        assert all(w<cap for w,cap in zip(nxt,(m,bw,c,kw,ko,g,l)))
        M,B,C,K,Ko,G,L=nxt
        time+=h
        exc+=h*(b/c6-2/(1+time)).max(F(0))
        if j in (2048,8192,12288,16384,24576):
            saved.append(dict(step=j, time=time.str(15), excess=exc.str(12), gradient=d.str(10)))
            if j==2048:
                assert time>F('.11962') and exc==0
            if j==8192:
                assert time>F('.18711') and exc+F(2)**-3700<F('.193')
            if j==12288:
                assert time>F('.1949') and exc+F(2)**-3700<F('.384')
            if j==16384:
                assert time>F('.19935') and exc+F(2)**-3700<F('.580')
            if j==24576:
                assert F('.2035')<time<F('.204') and exc+F(2)**-3700<F('.981')
    return saved


def tails(bits):
    """계산 구간보다 조금 큰 길이만 오차식에 사용한다."""
    ctx.prec=bits
    t=F('.204')
    I=F(3)
    mu=F(2)**-4105
    L=F.pi()*F(2)**4097
    V=(2*L)**3
    E=V*(1+124/L)
    k=F(2)**-20480
    K=F(2)**24000
    tail=(t*k**3*E/(90*F.pi()**2*mu)).sqrt()+(t*V*(6*I).exp()/(F.pi()**2*mu*K)).sqrt()
    gap=(3000+2*(3*I).exp())*24000*t*I.exp()/L.sqrt()
    err=gap+128**2*31/L
    assert tail<F(2)**-3700 and err<F(2)**-2018
    assert 1+t*t/4+err<2 and 1-err>F(1)/2
    a=k*((1+124/L)/2).sqrt()+2*(3*I).exp()/K
    G=gap.sqrt()+128*(31/L).sqrt()
    assert G+a<F(2)**-1008 and a<F(2)**-20480 and 2*(3*I).exp()<16300
    p=F(4)/3*436*G
    high=4*430*(a+a*a)+F(4)/3*V.sqrt()*(16300*a)**(F(3)/2)
    assert 2*(p+err)+2*high+4*430*a<F(2)**-996
    assert 860*(G+a)<F(2)**-996
    return dict(log2_tail=(tail.log()/F.const_log2()).str(14),
                log2_error=(err.log()/F.const_log2()).str(14))


if __name__=='__main__':
    initial_identity()
    old_initial()
    for bits in (300,600,1200):
        old_heat(bits)
        print(json.dumps(dict(bits=bits, upper=initial(bits),
                              steps=comparison(bits), **tails(bits)), indent=2))
