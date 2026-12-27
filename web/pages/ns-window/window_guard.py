"""Local tests on a single Leray–Hopf trajectory. See window.md for the hypotheses.
No initial-continuation condition, fitted curve or earlier classification is used.
"""
from dataclasses import dataclass
from fractions import Fraction
from flint import arb

if not __debug__:
    raise RuntimeError('Use normal mode with assertions enabled.')

UNKNOWN='UNKNOWN'
PASS='PASS'
OPEN='UNRESOLVED'
REG='REGULAR'
SING='SINGULAR'


@dataclass(frozen=True)
class Record:
    # Bounds must be verified over the entire indicated cell or pair, on the SAME solution.
    # The first three quantities are divided by E_+. W is dimensionless.
    pair_upper: arb          # adjacent two-cell viscous dissipation
    drop_lower: arb          # closed-cell energy drop (both endpoint atoms included)
    viscous_upper: arb       # one-cell viscous dissipation
    growth_lower: arb        # lower bound on weighted signed integral W

    def validate(self):
        for x in (self.pair_upper,self.drop_lower,self.viscous_upper):
            if not (x.is_finite() and 0<=x<=1):
                raise ValueError('Energy bounds must be in [0,1]')
        if not (self.growth_lower.is_finite() and -1<=self.growth_lower<=arb(1)/2):
            raise ValueError('Invalid W bound')
        return self


# These are theorem bounds, not sample values.
UNIVERSAL=Record(arb(1),arb(0),arb(1),arb(-1)).validate()


def evaluate_cell(cost,rec,reserve):
    # Evaluate all three tests even if a different test succeeds.
    smooth=(rec.pair_upper < cost) | (1 < cost+reserve)
    defect=(rec.drop_lower > rec.viscous_upper) | (rec.drop_lower > rec.pair_upper)
    growth=rec.growth_lower >= 0
    return smooth,defect,growth


def read_record(raw):
    """Parse exact integers and rational strings. Directed enclosure via Arb."""
    if not isinstance(raw,dict) or not raw or set(raw)-set(Record.__annotations__):
        raise ValueError('Unknown or empty evidence record')
    values={}
    for k in Record.__annotations__:
        if k not in raw:
            values[k]=getattr(UNIVERSAL,k)
            continue
        v=raw[k]
        if type(v) not in (str,int):
            raise ValueError('Pass an exact number as an integer or quoted decimal/fraction')
        q=Fraction(v)
        values[k]=arb(q.numerator)/q.denominator
    return Record(**values).validate()


def examine(cost,levels=7,evidence=None,trace=None,*,reserve=0,skip_first=False):
    """Examine every (j,k). Dyadic positions expressed as integers, not T−tiny.
    An empty evidence map uses the universal bounds. trace receives one row per cell.
    """
    if not (cost.is_finite() and cost>0 and type(levels) is int and 1<=levels<=16):
        raise ValueError('Invalid cost or finite level count')
    if not (0<=reserve<1):
        raise ValueError("Invalid reserve")
    evidence={} if evidence is None else evidence
    for (j,k),v in evidence.items():
        if not (type(j) is type(k) is int and 0<=j<levels and 0<=k<2**j):
            raise ValueError('Evidence outside tested cells')
        v.validate()
    total=0
    covered=0
    defects=0
    growths=0
    width=1<<(levels-1)
    witnesses=[]
    for j in range(levels):
        count=1<<j
        price=cost/arb(count).sqrt()
        stride=width>>j
        for k in range(count):
            rec=evidence.get((j,k),UNIVERSAL)
            saved=0 if skip_first and j==0 else reserve
            r,d,g=evaluate_cell(price,rec,saved)
            total+=1
            if r:
                covered |= ((1<<stride)-1)<<(k*stride)
            if d or g:
                witnesses.append((k*stride,(k+1)*stride))
            defects+=int(d)
            growths+=int(g)
            if trace is not None:
                trace(j,k,price,rec,r,d,g,saved)
    assert total==(1<<levels)-1
    for a,b in witnesses:
        mask=(1<<(b-a))-1
        if ((covered>>a)&mask)==mask:
            raise ValueError('Incompatible smooth cover and singular witness on the same cell')
    full=covered.bit_count()==width
    outcome=REG if full else SING if witnesses else OPEN
    result=lambda b: PASS if b else UNKNOWN
    return (result(full),result(defects),result(growths),result(witnesses),outcome,
            total,covered.bit_count(),defects,growths)


def depths(cost):
    """First j>=0 where 2 / (cost sqrt(2^j)) < 2^-b, for b=1,32."""
    out=[]
    for b in (1,32):
        target=(arb(2)**(b+1)/cost)**2
        j=max(0,int((target.log()/arb.const_log2()).floor().unique_fmpz())+1)
        assert arb(2)**j>target and (j==0 or arb(2)**(j-1)<=target)
        out.append(j)
    return tuple(out)
