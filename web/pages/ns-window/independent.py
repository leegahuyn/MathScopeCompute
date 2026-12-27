"""Independent rotation spot-check. Python 3.11+ and mpmath==1.3.0.

Run next to all_exact_0.csv and all_printed_0.csv, or supply them in this
order as positional arguments. No FLINT or production solver code is used.
We diagonalize the FULL path with the Dirichlet sine transform and check the
predicted log2 ratio and next-mode residual against the CSV enclosures.
This floating-point cross-check does not certify the continuum PDE.
"""
import csv
import sys
from pathlib import Path
from functools import lru_cache

from mpmath import mp

INDEX = (1, 16, 36)
LEVEL = (1, 36880)
ORDERS = (32, 64)
PHASE_DIGITS = 1500  # largest T sampled is about 10^1218
READOUT_DIGITS = 92


def parameters():
    pi = mp.pi
    M = 1 << 2600
    L, w = [mp.ldexp(pi, p + 1) for p in (4096, 1600)]
    A = L - w
    mu = mp.ldexp(mp.one, -4105)
    volume = (2*L)**3
    critical = 48*mp.sqrt(3)*pi**2*mu**mp.mpf("1.5")

    def data(i1, i2, ip, ipp):
        u = ip/i2
        v = ipp/i2
        mass = (i2**3 + 2*ip*i2**2)/2
        projected = i1**3/(2*mass)
        rate = u + (1 + 8*u + 2*u**2 + 2*v)/(1 + 2*u)
        return mass*projected**2/volume, projected, rate, 1 + 2*u/(1+2*u)

    ef, af, lf, _ = data(2*L-w, 2*L-5*w/4, pi**2/(4*w), pi**4/(4*w**3))
    eb, _, lb, g = data(
        2*A*(M-1)/M, 2*A*((3*M**3 - 4*M**2 + 1))/(3*M**3),
        2*pi**2*(M**4-1)/(15*A*M**3),
        2*pi**4*(2*M**6-7*M**2+5)/(105*A**3*M**3))
    return mu, volume/critical, ef, af, lf, eb, lb, g


@lru_cache(None)
def angles(N):
    length = 2*N+2
    return [mp.cospi(mp.mpf(m)/length) for m in range(1, length)]


def rotation(N, tau):
    # v_k=i^k u_{k+N+1}.  Then u' = i*Adjacency*u/2.
    # Compute every component by summing every Dirichlet eigenmode.
    length = 2*N+2
    phases = [mp.expj(tau*angle) for angle in angles(N)]
    with mp.workdps(READOUT_DIGITS):
        sin = [mp.sinpi(mp.mpf(l)/length) for l in range(2*length)]
        init = [phases[m-1]*sin[(N+1)*m % (2*length)]*2/length
                for m in range(1, length)]
        v = [mp.j**(j-N-1)*mp.fsum(sin[(j*m) % (2*length)]*init[m-1]
                                   for m in range(1, length))
             for j in range(1, length)]
        defect = abs(mp.fsum(abs(z)**2 for z in v)-1)
        if defect > mp.mpf("1e-83") or max(abs(z.imag) for z in v) > mp.mpf("1e-83"):
            raise ArithmeticError("full-path rotation lost normalization or reality")
        return v, defect


def check(paths):
    mp.dps = PHASE_DIGITS
    mu, vc, ef, af, lf, eb, lb, gamma = parameters()
    t0 = mp.mpf(1)/8192
    grid_ratio = mp.root(5806688*10**13568/t0, 400)
    largest = dict(C=mp.zero, edge=mp.zero, mass_defect=mp.zero)
    count = 0
    for grid, path in zip(("exact", "printed"), paths, strict=True):
        with path.open(encoding="utf-8-sig", newline="") as src:
            rows = {(int(r["T_index"]), int(r["n"])): r for r in csv.DictReader(src)
                    if int(r["T_index"]) in INDEX and int(r["n"]) in LEVEL}
        for i in INDEX:
            for n in LEVEL:
                r = rows[i, n]
                if r["time_grid"] != grid or r["method"] != "phase_enclosure":
                    raise ValueError("unexpected grid or method")
                T = t0 * grid_ratio**i if grid == "exact" else mp.mpf(r["T_display"])
                h = mp.ldexp(T, -n)
                s = T - h
                # Integrated phase, evaluated by an independent hypergeometric series.
                tau = gamma*af*s*mp.hyp1f1(1, 2, -lf*mu*s)
                for N in ORDERS:
                    v, defect = rotation(N, tau)
                    largest["mass_defect"] = max(largest["mass_defect"], defect)
                    with mp.workdps(READOUT_DIGITS):
                        fa = mp.exp(-lf*mu*s)
                        fb = mp.exp(-lb*mu*s)
                        yf = lf*ef*fa**2
                        yb = eb*fb**2*mp.fsum((lb+k*k)*abs(v[k+N])**2
                                             for k in range(-N, N+1))
                        C = mp.log(mp.sqrt(h)*vc*(yf+yb), 2)
                        scale = gamma*af*fa*fb*mp.sqrt(eb)/2
                        edge = scale*mp.sqrt(abs(v[0])**2+abs(v[-1])**2)
                        # Pure rotation omits the -mu*k^2 perturbation.
                        # Contractivity bounds its vector error by delta.
                        delta = mu*s*N**2
                        dy = eb*fb**2*2*(lb+N**2)*delta
                        dC = -mp.log1p(-dy/(yf+yb))/mp.log(2)
                        for tag, x, radius in (("C", C, dC), ("edge", edge, scale*delta)):
                            lo, hi = [mp.mpf(r[f"{tag}_{side}_{N}"]) for side in ("lo", "hi")]
                            if not (lo <= x-radius and x+radius <= hi):
                                raise AssertionError((grid, i, n, N, tag, *[mp.nstr(a, 24) for a in (lo,x,hi,radius)]))
                            largest[tag] = max(largest[tag], abs(x-(lo+hi)/2))
                            count += 1
                        print(grid, i, n, N, mp.nstr(C, 19), mp.nstr(edge, 19))
    print("PASS", count, "enclosure comparisons")
    for name, val in largest.items():
        print("max", name, "midpoint deviation" if name != "mass_defect" else "value",
              mp.nstr(val, 12))


if __name__ == "__main__":
    if len(sys.argv) not in (1, 3):
        raise SystemExit("usage: python independent.py [exact.csv printed.csv]")
    check([Path(s) for s in sys.argv[1:]] if len(sys.argv) == 3 else
          [Path(__file__).with_name(f"all_{grid}_0.csv") for grid in ("exact", "printed")])
