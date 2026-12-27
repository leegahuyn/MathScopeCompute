"""초기 자료의 스칼라 제약과 후기 이산 경계만 남길 때 가능한 시간 순서. PDE 판정과 구분한다."""
from pathlib import Path
from flint import arb as A
from reach_guard import constants
from reach_late import levels
from decision_energy import dim_constants
from post20_grid import inputs

if not __debug__:
    raise RuntimeError('일반 Python이 필요하다.')


def test(bits):
    mu,V,E,_,C,H=constants(bits)
    tau,T,K,cstar,_=dim_constants()
    _,d,_,_,_=next(levels(tau,T,K,cstar))
    top=A(5806688)*10**13568
    assert d>A(2)**-54 and 0<4*mu*C*top.sqrt()<A('.337')*E
    assert V-4*mu*V>A('.99')*E and C<V/2
    assert mu*V/E*(d*top-1)>100 and 4*mu*V<E/100
    assert (A(1)/5).root(3)**5>A('.01')
    assert E*mu*V/(4*C*C)>10
    ratio=(top*8192).root(400)
    sample=inputs(Path('MathScope_fixed_T_n.csv'))
    for grid in ['exact','printed']:
        groups=windows=0
        prev=A(0)
        for i,t,n in sample:
            if n==1:
                this=A(t) if grid=='printed' else ratio**i/8192 if i<400 else top
                assert prev+3<this/2
                assert prev+3<d*top
                groups+=1
                prev=this
                last=0
            if i==400:
                assert this.overlaps(top)
                continue
            assert this<top*A(2)**-112
            # 거리 (T−σ)/T를 써서 상대 오차가 축적되지 않도록 한다.
            gap=A(2)**(-n)
            point=3*gap/4
            assert gap/2<point<gap and n>last and this*(1-point)>2
            last=n
            windows+=1
        assert (groups,windows)==(400,10773)
        print(bits,grid,'비트별 검산. 시작 전 공백',groups,'중첩 깊이',windows,
              '전역 1 합계',groups+windows+1,'개. 스칼라 제약에만 해당.')


if __name__=='__main__':
    for bits in (300,600,1200):
        test(bits)
