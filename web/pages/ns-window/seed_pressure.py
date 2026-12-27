"""Rational upper checks for the common short-time pressure envelopes."""
from fractions import Fraction as Q

def upper_root(x, m, digits=16):
    scale = 10**digits
    a = 0
    b = max(1, int(x) + 1) * scale
    while a + 1 < b:
        c = (a + b) // 2
        if Q(c, scale)**m > x:
            b = c
        else:
            a = c
    assert Q(a, scale)**m <= x < Q(b, scale)**m
    return Q(b, scale)

def atan_partial(n, count):
    return sum(Q((-1)**j, (2*j+1)*n**(2*j+1)) for j in range(count))

# Alternating series and Machin's identity.
pi_lower = 16*atan_partial(5, 18) - 4*atan_partial(239, 5)
# log(2) = 2*atanh(1/3), with a geometric tail majorant.
r = Q(1, 3)
ln2_upper = 2*(sum(r**(2*j+1)/(2*j+1) for j in range(24))
               + r**49/(49*(1-r*r)))

G = Q(13, 8)
assert Q(42, 16) < G*G
assert Q(81, 32) + Q(14, 256) == Q(662, 256) < G*G
assert 54*Q(19, 8)**2 < 25**2
assert 2*G*25 < 10**2
F = upper_root(8/pi_lower, 4)
C2 = upper_root(Q(1,2), 2)
C4 = upper_root(Q(3,2), 2)
coeff = [upper_root(2,2) + upper_root(10,2),
         1 + 8*F*C2*(10/G)/16 + 16*ln2_upper*C2 + 3*C4,
         Q(5,2) + 8*F*(1+C4)]
powers = [Q(1,4), Q(1), Q(11,8)]
print("Rational differential inequalities")
for name, c, d, e in zip("MDK", coeff, (4577, 15265, 24984), powers):
    assert c < Q(d,1000) < 30*e/G
    print(f"{name}: {float(c):.12f} (rounded) < {d}/1000 < {30*e/G}")
print("Upper envelopes (rounded upward to 6 decimal places)")
for n in (13,12,11,10,6,5):
    g = Q(2**n, 2**n-30)
    vals = [upper_root(base**8*g**int(power*8),8,6)
            for base,power in zip((G,G,10),powers)]
    print(f"s=2^-{n}", *(f"{float(x):.6f}" for x in vals))
    if n == 12:
        assert all(x < Q(d,1000) for x,d in zip(vals,(1628,1637,10102)))
print("All checks passed.")
