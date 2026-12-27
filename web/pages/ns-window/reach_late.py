"""에너지의 시간적분과 뒤아멜 열 감쇠의 결합. reach_late.md 참조."""
from flint import arb as A, ctx
from decision_energy import dim_constants

if not __debug__:
    raise RuntimeError('검산에 assert를 사용하므로 일반 Python으로 실행해야 한다.')


def levels(tau, T, K, cstar, N=2000, radial=96):
    # 지표 j는 v=j/N이다. U, H는 각각 u의 상계와 K^5 t(U_j)의 하계.
    delta=6*tau
    K5=K**5
    start=A(1)/10**7
    eps=A(1)/10**9
    assert K*delta.root(5)<start and delta*K5<eps*start**5
    U=[start]
    H=[A(0)]
    d=A(0)
    X=A(1)
    P=A('1.05')
    bins=[]
    previous=A(0)
    for k in range(radial):
        z=P*k/radial
        right=P*(k+1)/radial
        value=7*P**2*right**5/5-right**7
        assert value>previous
        bins.append((z*z,value-previous))
        previous=value
    assert (previous-2*P**7/5).contains(0)
    for j in range(4*N//5):
        v=A(j+1)/N
        x=(1-v).root(3)**5
        i=19*j//20
        ell=U[i]
        D=A(1)
        if i:
            L=7*ell*(1-v).root(3)**2/30
            theta=H[i]/ell**5
            assert theta>0
            b=L*theta
            q=14*L/(3*(1-x))
            total=A(0)
            for k,(z2,w) in enumerate(bins):
                a=-(-b*z2).expm1()/(b*z2) if k else A(1)
                p=(1+1/(1+q*z2*a).sqrt())/2
                total+=w*(eps+a*p.sqrt())**2
            D=D.max(7*P**2/5-total)
        nxt=U[j]+1/(N*D)
        assert nxt>U[j]
        H.append(H[j]+(nxt**5-U[j]**5)/X)
        U.append(nxt)
        d+=5*(ell**4).max(nxt**4/D)/(K5*N*T*x)
        X=x
        B=x/(4*cstar*T.sqrt())
        yield j+1, d, B, d+B**2, x


def certify(bits):
    ctx.prec=bits
    tau,T,K,cstar,gain=dim_constants()
    grid=list(levels(tau,T,K,cstar))
    # float은 후보의 번호만 정한다. 각 후보가 독립적인 상계다.
    j,d,B,cut,_=min(grid,key=lambda item:float(item[3]))
    assert 0<cut<A('.441131')
    rows={}
    pi=A.pi()
    C4=9/(32**4*pi**2)
    A0=((1-1/A(2).sqrt())/(30*pi*pi.sqrt())).sqrt()
    alpha=4*(A(4)/3).log()-1
    beta=A(1)/15-A(2)/5*(A(27)/256)
    assert (4*cstar**2*C4-A(256)/27).contains(0)
    assert 0<alpha<1 and 0<beta<1
    def point(z):
        valid=[]
        for k,t,b,c,_ in grid:
            if z>c:
                main=(1-alpha)*b
                valid.append((cstar*(main+(main**2+beta*(z-c)).sqrt())/(z-c),k))
        return min(valid,key=lambda item:float(item[0]))
    Yt,jt=point(A(1))
    for n in (1,2,4,8):
        h=A(2)**(-n)
        s=1-h
        Ys,js=point(s)
        row={'R':Ys*gain*h.sqrt()/cstar,'R_T':Yt*gain*h.sqrt()/cstar,
             'j':js,'Lambda':None}
        if s/2>cut:
            a=s/2
            Yscaled,ja=point(a)
            Y=Yscaled/T.sqrt()
            x,ix=min([(x,k) for k,t,_,_,x in grid if t<a],key=lambda item:float(item[0]))
            I,ji=min([(cstar**2*((a-t)/(a-c)).log(),k) for k,t,b,c,_ in grid if a>c],
                     key=lambda item:float(item[0]))
            r=A(9)/10
            f=Y*(A(1)/100 if n==4 else A(2)/100)
            Zdiv=(2*(1+Y/f).log()+C4*I/r**3)/(4-3*r)
            row.update(Lambda=2*A0*a.root(4)*Yscaled.sqrt()+((I+f*x/2)*Zdiv).sqrt()/(8*pi),
                       ja=ja,ix=ix,ji=ji,I=I)
        assert 0<row['R']<A({1:'19.396',2:'2.453',4:'.731',8:'.162'}[n])
        assert 0<row['R_T']<A({1:'1.810',2:'1.280',4:'.640',8:'.160'}[n])
        if n in (4,8):
            assert 0<row['Lambda']<{4:377,8:285}[n]
        rows[n]=row
    return {'cut':cut,'j':j,'d':d,'B':B,'rows':rows,'jt':jt}


def symbolic():
    import sympy as sp
    p,z,t=sp.symbols('p z t',positive=True)
    a=sp.Rational(27,256)
    b=sp.Rational(1,3)
    F=((p/a)**sp.Rational(1,4)-1)/p
    rho=sp.diff(F,p)
    for m,target in [(0,1),(1,4*sp.log(sp.Rational(4,3))-1),(2,sp.Rational(1,15)-2*a/5)]:
        assert sp.expand_log(sp.simplify(sp.integrate(rho*p**m,(p,a,b))-target))==0
    # D=1, B=sqrt(1-t²)일 때 2p(B−p)/(1−p²) ≤ 1−t.
    B=sp.sqrt(1-t**2)
    assert sp.simplify((1-t)*(1-p**2)-2*p*(B-p)-(1+t)*(p-B/(1+t))**2)==0
    assert sp.simplify(sp.diff(7*t**2*z**5/5-z**7,z)-7*(t**2-z**2)*z**4)==0


if __name__=='__main__':
    symbolic()
    print('밀도의 세 모멘트, 에너지 곱의 상계 및 구면 가중치 대조 완료')
    last=None
    for bits in (300,600,1200):
        out=certify(bits)
        values=[out['cut'],out['d'],out['B']]
        for item in out['rows'].values():
            values.extend(item[key] for key in ('R','R_T','Lambda','I') if item.get(key) is not None)
        if last is not None:
            assert len(values)==len(last) and all(x.overlaps(y) for x,y in zip(last,values))
            print('앞선 정밀도와 중첩',len(values),'건')
        last=values
        print(bits,'비트 유한 폭발 상계 / T400',out['cut'].str(17),
              '단계',out['j'],'시간',out['d'].str(17),'잔여',(out['B']**2).str(17))
        print('T400의 단계',out['jt'])
        for n,row in out['rows'].items():
            print('n',n,'R',row['R'].str(15),'단계',row['j'],'R_T',row['R_T'].str(15),
                  'Lambda',row['Lambda'].str(15) if row['Lambda'] is not None else '미확인',
                  '단계',row.get('ja'),row.get('ix'),row.get('ji'))
