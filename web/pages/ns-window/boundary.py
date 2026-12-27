"""Verify the boundary pressure Taylor jets and interpolation in boundary.md.
Python 3.11+, SymPy 1.14.0. Run python boundary.py [--json boundary.json].
These are symbolic identities and a necessary obstruction for one ansatz.
No numerical R^3 trajectory or pointwise continuation proof is produced.
"""
import argparse
import json
from pathlib import Path
import sympy as S

if not __debug__:
    raise RuntimeError("Run with assertions enabled.")

def jets():
    # General nonzero Fourier frequency. Real coordinate indeterminates.
    xi=S.Matrix(S.symbols('x y z',real=True))
    mu=S.Symbol('mu',positive=True)
    d=xi.dot(xi)
    P=S.eye(3)-xi*xi.T/d
    def zero(M): return all(S.cancel(m)==0 for m in M)
    assert zero(P*P-P) and zero(xi.T*P)
    # N_j may be arbitrary. In the application they are computed by the
    # bilinear rule below, not by Fourier pointwise multiplication.
    W=xi.cross(S.Matrix(S.symbols('w:3')))
    J=[W]
    R=[]
    for j in range(3):
        N=S.Matrix(S.symbols(f'n{j}_0:3'))
        pressure=S.I*xi.dot(N)/d
        J.append(((-mu*d*J[j]-P*N)/(j+1)).applyfunc(S.cancel))
        assert S.cancel(xi.dot(J[-1]))==0
        r=((j+1)*J[j+1]+mu*d*J[j]+N+S.I*xi*pressure)
        assert zero(r)
        R.append([int(S.cancel(e)) for e in r])
    # Check the ordered bilinear products component by component.
    t=S.Symbol('s')
    A=[S.Matrix(S.symbols(f'A{j}_0:3')) for j in range(4)]
    V=[A[0]]+[S.Matrix(S.symbols(f'V{j}_0:3')) for j in range(1,5)]
    F=sum((t**j*v for j,v in enumerate(V)),S.zeros(3,1))
    F+=sum((t**j*(A[j]-V[j]) for j in (1,2,3)),S.zeros(3,1))
    F=F.applyfunc(S.expand)
    G=[S.Matrix(3,3,S.symbols(f'g{j}_0:9')) for j in range(4)]
    # G[j] is the Jacobian of the j-th coefficient, so B(a,b)=Db a.
    adv=(sum((t**j*g for j,g in enumerate(G)),S.zeros(3))*F).applyfunc(S.expand)
    counts=[]
    for k in range(4):
        Nk=sum((G[k-j]*A[j] for j in range(k+1)),S.zeros(3,1))
        assert zero(adv.applyfunc(lambda e:e.coeff(t,k))-Nk)
        assert zero(F.diff(t).applyfunc(lambda e:e.coeff(t,k))-
                    (k+1)*(A[k+1] if k<3 else V[4]))
        counts.append(k+1)
    return {'pressure_corrected_residual_s0_s1_s2':R,
            'ordered_products_s0_to_s3':counts}

def probe():
    x,y=S.symbols('x y',real=True)
    m=S.Symbol('mu',positive=True)
    f=S.Function('theta')(x)
    V=S.Matrix([f*S.sin(y),f.diff(x)*S.cos(y)])
    assert S.simplify(V[0].diff(x)+V[1].diff(y))==0
    R=-m*(V+V.diff(x,2)+V.diff(y,2))+V.jacobian([x,y])*V
    G=f*f.diff(x,2)-f.diff(x)**2
    R0=S.Matrix([-m*f.diff(x,2)*S.sin(y)+f*f.diff(x),
                 -m*f.diff(x,3)*S.cos(y)+G*S.sin(y)*S.cos(y)])
    assert all(S.trigsimp(v)==0 for v in R-R0)
    assert S.simplify(G-(f*f.diff(x)).diff(x)+2*f.diff(x)**2)==0
    def mean(t):return S.simplify(S.integrate(t,(y,0,2*S.pi))/(2*S.pi))
    assert mean(2*R0[0]*S.cos(2*y))==0
    assert S.simplify(mean(-R0[1]*S.sin(2*y))+G/4)==0
    f2=2*S.integrate(x**2,(x,0,10))
    df2=2*S.integrate(1,(x,0,10))
    norm=4*(mean(4*S.cos(2*y)**2)*f2+mean(S.sin(2*y)**2)*df2)
    assert norm==S.Rational(16120,3)
    lower=(S.Rational(2,10))**2/norm
    assert lower==S.Rational(3,403000)
    return {'probe_norm_squared_over_L_squared':str(norm),
            'C1_horizontal_squared_over_L_squared_lower':str(lower),
            'corrected_probe_at_zero':0}

def interpolation():
    # W=V(0). The bounds for V at the remaining nodes use the amplitude
    # of bulk.md and the highest Y harmonics. Recompute coefficient norms
    # locally to keep this script independent of bundle layout.
    q=S.Rational
    b1=q(1,2)+q(1,3)
    b2=q(1,3)+q(39,24)+q(13,30)+q(1,18)
    b3=q(1,8)+q(59,30)+q(2347,720)+q(2629,2520)+q(7,60)+q(1,162)
    assert 2+b1+b2+b3<100
    mu=S.Integer(2)**(-4105)
    sigma=2**1400
    assert mu*(sigma//1024)**3>1
    assert 100*(mu*(sigma//256)**3)**3==100*2**213
    assert (1-mu*sigma)*(mu*sigma**3)**3/10368>2**270
    weights=[S.prod(q(1024-i,j-i) for i in range(4) if i!=j) for j in range(4)]
    assert all(sum(v*j**k for j,v in enumerate(weights))==1024**k for k in range(4))
    a=sum(abs(v) for v in weights)
    assert a<2**32
    assert 2**237+a*(2**237+100*2**213)<2**270
    assert 2**237-2>2**236
    assert 2**12294*2**472//sigma>1
    return {'weights':list(map(int,weights)),'sum_absolute_weights':int(a),
            'sigma_exponent':1400,'some_node_normalized_L2_strict_lower_exp2':237,
            'projected_residual_integral_sq_strict_lower_exp2':12294+472-1400}

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--json')
    args=parser.parse_args()
    info={'scope':'Taylor correction only, no PDE verdict',
          'jets':jets(),'probe':probe(),'interpolation':interpolation()}
    out=json.dumps(info,indent=2)
    print(out)
    if args.json:Path(args.json).write_text(out+'\n',encoding='utf-8')
