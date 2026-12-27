"""SymPy identities for the cubic shear expansion in bulk.md.
Python 3.11+, sympy==1.14.0. Run python bulk.py [--json bulk.json].
No data or timed integration is used here. These identities alone give no
global-in-time error certificate for the solution on R^3.
"""
import argparse
import json
import sympy as sy

s, z, mu, A, q = sy.symbols("s z mu A q")
C = 1+z**2  # z=i sin(Y), C=cos^2(Y)
def H(f):
    return -C*sy.diff(f,z,2)-z*sy.diff(f,z)
def J(f):
    return 2*C*sy.diff(f,z)+z*f
def L(f,a):
    return H(f)+a*J(f)-a**2*C*f

def coeff_a(j):
    return (-1)**j*s**(j+1)/sy.factorial(j+1)
def coeff_a2(j):
    return (-1)**j*s**(j+2)*(2**(j+2)-2)/sy.factorial(j+2)
def Lj(f,j):
    return (H(f) if j==0 else 0)+coeff_a(j)*J(f)-coeff_a2(j)*C*f

def absolute_poly(p):
    """Enclose the modulus for |z|<=1, s>=0 by the coefficient norm."""
    return sum(abs(c)*s**m for (m,k),c in sy.Poly(p,s,z).terms())

def harmonic(f,k):
    return sy.expand(f.subs(z,(q-1/q)/2)).coeff(q,k)

def derive():
    b=[sy.S.One]
    for m in range(1,4):
        rhs=sum(Lj(b[m-1-j],j) for j in range(m))
        b.append(sy.expand(sy.integrate(sy.expand(rhs), (s,0,s))))
    B=sum(mu**j*f for j,f in enumerate(b))
    assert B.subs(s,0)==1
    assert sy.expand(b[1]-z*s**2/2+C*s**3/3)==0
    assert sy.expand(b[3].coeff(s,9)+C**3/162)==0
    residual=sy.expand(sy.diff(B,s)-mu*L(B,A))
    # Independent check using derivatives of the exact integrated phase.
    taylor=sy.series((1-sy.exp(-mu*s))/mu,mu,0,3).removeO()
    r=sy.Poly(sy.expand(residual.subs(A,taylor)),mu)
    assert all(r.nth(j)==0 for j in range(4))
    assert sy.degree(B,z)==6 and sy.degree(residual,z)==8
    for sign in [-1,1]:
        assert harmonic(B,6*sign)==-mu**3*s**9/10368
        assert harmonic(residual,8*sign)==-mu**4*A**2*s**9/41472
    # Upper bound from Taylor remainders with nonnegative arguments.
    upper=absolute_poly(H(b[3]))
    for j,f in enumerate(b):
        m=3-j
        upper+=(-1)**m*(coeff_a(m)*absolute_poly(J(f))
                          +coeff_a2(m)*absolute_poly(C*f))
    upper=sy.expand(upper)
    assert sy.degree(upper,s)==11 and all(v>=0 for v in sy.Poly(upper,s).all_coeffs())
    return b,upper

if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--json')
    args=ap.parse_args()
    b,p=derive()
    for j,f in enumerate(b):print(f'b_{j} =',sy.collect(f,s,sy.factor))
    print('P(s) =',p)
    print('PASS: initial amplitude, mu^0..3 residual coefficients, +/-6 and +/-8 harmonics')
    print('Interior only: E*mu^4*A^2*s^9/41472 <= ||R||_2/sqrt(V) <= E*mu^4*P(s)')
    if args.json:
        from pathlib import Path
        Path(args.json).write_text(json.dumps({
            'scope':'bulk only, not a global error certificate',
            'variable':'z = i*sin(Y)', 'b':[str(f) for f in b],
            'P_coefficients_ascending':[str(p.coeff(s,j)) for j in range(12)]
        },indent=2)+'\n')
