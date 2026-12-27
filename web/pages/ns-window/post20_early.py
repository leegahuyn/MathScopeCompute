"""초기 구간의 변형률을 실제 전 공간 방정식에서 상계한다.

일반 실행: python post20_early.py
모든 구간은 이론적 상계함수에 대한 구간이다. 공간 격자 근사해를 사용하지 않는다.
"""
import json
from fractions import Fraction as Q
from itertools import product
from flint import arb as F, ctx
import sympy as sp

if not __debug__:
    raise RuntimeError('assert 검사를 끄지 마십시오.')


def initial():
    """절단 도함수의 16^3개 상자와 헤시안 상계. 유리수만 사용한다."""
    assert Q(662,256) < Q(161,100)**2
    assert Q(42,16) < Q(13,8)**2
    N=16
    peak=Q(0)
    bins=[]
    for j in range(N):
        lo=Q(j,4*N)
        hi=Q(j+1,4*N)
        bins.append((hi,1-4*lo**2, Q(9,8)-Q(16,9)*lo**2))
    for (x,a,g1),(y,b,g2),(z,c,_) in product(bins, repeat=3):
        off12=a*c*g2+a*y*z+b*c/8
        off13=a*z+a*b/8+b*c*g1
        off23=x*b*z+y*c
        val=(off12**2+off13**2+off23**2)/2+(c*x+b*z)**2+(c*x)**2+(b*z)**2
        peak=max(val,peak)
    assert peak<Q(32,25)**2
    # |g''| <= 1.701
    assert Q(11,8)**2+1<Q(1701,1000)**2
    mat1=sp.Matrix([[13,11,6],[11,1+32*sp.Rational(1701,1000),10],[6,10,12]])/32
    mat2=sp.Matrix([[8,4,1],[4,9,2],[1,2,1]])/32
    mat3=sp.Matrix([[32*sp.Rational(1701,1000),9,9],[9,4,2],[9,2,4]])/32
    G=mat1**2+mat2**2+mat3**2
    R=(sp.Rational(227,100)**2)*sp.eye(3)-G
    assert all(R[:i,:i].det()>0 for i in (1,2,3))
    assert 2*Q(161,100)*Q(227,100)**2<Q(64,25)**3
    return str(peak)


def heat(bits):
    ctx.prec=bits
    pi=F.pi()
    gamma=F(2)/3
    # 열핵에서 자취가 0인 대칭행렬로 수축한 2차항
    P=(F(2)/3).sqrt()*2*(F(4)/3).gamma()/pi
    assert P<F('.465')
    # u=양의 단독 고윳값 제곱. 두 인자는 각각 감소, 증가한다.
    for j in range(2048):
        lo=F(1)/2+F(j)/(6*2048)
        hi=F(1)/2+F(j+1)/(6*2048)
        assert (2-lo)/2*(1-(hi/(3*hi-F(1)/2)).sqrt()) < F('.474')**2
    # 세 번째, 네 번째 도함수의 원거리 적분
    prev=(F(0), F(0), F(0))
    total3=total4=F(0)
    for j in range(1,386):
        if j==385:
            now=(F(1), F(20), F(60))
        else:
            x=F(j)/32
            a=(2/pi).sqrt()*(-x*x/2).exp()
            u=[(x/F(2).sqrt()).erf()-x*a]
            for i in range(1,5):
                u.append((2*i+1)*u[-1]-x**(2*i+1)*a)
            now=(u[0], (u[3]-6*u[2]+15*u[1])/3,
                 (2*u[4]-20*u[3]+86*u[2]-80*u[1]+60*u[0])/15)
        m,p,q=(a-b for a,b in zip(now,prev))
        assert m>0 and p>0 and q>0
        total3+=(m*p).sqrt()
        total4+=(m*q).sqrt()
        prev=now
    assert total3/F(8).sqrt() < F('1.14')
    assert total4/4 < F('1.19')
    assert 4*(F('1.14')/pi.sqrt()).sqrt()<F('3.21')
    # 횔더 부등식
    sigma=F(3)/7
    T=F('.465')/(pi*sigma).sqrt()/(1-sigma)**(1-gamma/2)
    H=(4*F('.465'))**(1-gamma)*(2*T)**gamma/(gamma*(1-gamma))
    assert H<F('6.15')
    assert (F(2)/3).sqrt()<F('.817') and 1/F(6).sqrt()<F('.409')
    assert (F(2)/3).sqrt()*(1+gamma)<F('1.37')
    return [x.str(14) for x in (P,total3/F(8).sqrt(),total4/4,H)]


def comparison(bits):
    """매 단계 네 개의 엄격한 비교식으로 닫힌 시간구간을 검증한다."""
    ctx.prec=bits
    dt_scale=16384
    r=1+F(16)/dt_scale
    M=F(13)/8
    B=C=F('1.28')
    K=F('2.56')
    delta=F('1.61')**2-B**2
    t=excess=F(0)
    snapshots=[]
    for j in range(1,dt_scale+1):
        m,b,c,k=r*M,r*B,r*C,r*K
        d=(b**2+delta).sqrt()
        h=1/(dt_scale*d)
        f=(b*b+c*c)/2
        q=F('.474')*f
        aa=(q/(F('.93')*d*k))**3
        bb=F('1.19')*m*m/q
        assert aa<bb
        H=q*(4+(bb/aa).log())
        rates=(F('3.21')*m*f.sqrt(),
               F('.409')*d*d+H,
               F('.817')*b*c,
               (F('12.3')*d+F('1.37')*b)*k)
        limits=(m,b,c,k)
        values=(M,B,C,K)
        nxt=tuple(u+h*v for u,v in zip(values,rates))
        assert all(w<cap for w,cap in zip(nxt,limits))
        M,B,C,K=nxt
        assert d<430 and b<430
        t+=h
        v=b/F(6).sqrt()-2/(1+t)
        assert v>0 or v<0
        if v>0:
            excess+=h*v
        if j in (4000,11000,16384):
            snapshots.append(dict(step=j,time=t.str(15),
                    excess=excess.str(15),gradient_cap=d.str(12)))
            if j==4000:
                assert t>F(1)/10 and excess==0
            if j==11000:
                assert t>F(1)/7 and excess+F(2)**-3700<F('.100')
            if j==16384:
                assert F('.14665')<t<F('.147')
                assert excess+F(2)**-3700<F('.229')
    # t=.147은 계산 구간보다 길게 잡은 상수 검사용 시각
    t=F('.147')
    pi=F.pi()
    mu=F(2)**-4105
    L=pi*F(2)**4097
    V=(2*L)**3
    E=V*(1+124/L)
    k,K=F(2)**-20480,F(2)**24000
    tail=(t*k**3*E/(90*pi**2*mu)).sqrt()+(t*4*V*F(6).exp()/(4*pi**2*mu*K)).sqrt()
    assert tail<F(2)**-3700
    err=(3000+2*F(3).exp())*24000*t*F(1).exp()/L.sqrt()+128**2*31/L
    assert err<F(2)**-2020
    # 7절. 실제 해의 부호 있는 생산률 비교
    N=V.sqrt()
    G=((3000+2*F(3).exp())*24000*t*F(1).exp()/L.sqrt()).sqrt()+128*(31/L).sqrt()
    a0=k*((1+124/L)/2).sqrt()+2*F(3).exp()/K
    assert G+a0<F(2)**-1012 and a0<F(2)**-20480 and 2*F(3).exp()<41
    assert F(4)/3*436*G<F(2)**-1002
    tail_det=4*430*(a0+a0*a0)+F(4)/3*N*(41*a0)**(F(3)/2)
    assert tail_det<F(2)**-20468
    assert 4*430*a0<F(2)**-20466
    assert 2*(F(2)**-1002+err)+F(2)**-20466<F(2)**-1000
    assert 860*(G+a0)<F(2)**-1000 and t/2+F(2)**-1000<2/(1+t)
    return dict(steps=snapshots, log2_tail=(tail.log()/F.const_log2()).str(14),
        log2_error=(err.log()/F.const_log2()).str(14))


def main():
    print('초기 변형률·회전 행렬 노름의 제곱에 대한 상계',initial())
    for bits in (300,600,1200):
        print(json.dumps(dict(bits=bits, heat=heat(bits), **comparison(bits)), indent=2))


if __name__=='__main__':
    main()
