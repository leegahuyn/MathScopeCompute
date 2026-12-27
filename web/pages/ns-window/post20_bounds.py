"""전 대역 뒤아멜 추정과 구간 사이의 공통 제약을 검증한다."""
from collections import Counter,defaultdict
import csv
from flint import arb as F, ctx
from local_check import log

if not __debug__:
    raise RuntimeError("검산에는 assert가 필요합니다.")


def check(bits):
    ctx.prec=bits
    pi=F.pi()
    two=F(2)
    mu=two**-4105
    L=pi*two**4097
    V=(2*L)**3
    E=V*(1+124/L)
    c=(6912*pi**4*mu**3).sqrt()
    T=F(5806688)*10**13568
    N=two**24000
    lin=(N*E).sqrt()/(4*two.sqrt()*pi*mu)
    nonlin=N*E/(16*pi**2*mu**2)
    assert two**44501<lin+nonlin<two**44502
    assert (N*E).sqrt()/(4*two.sqrt()*pi*mu) > 1
    # E(u) ≤ μ²/K 이면 이후 α 상계가 0.063 미만
    assert 1/(4*two.sqrt()*pi)+1/(16*pi**2)<F('.063')
    # 유한 폭발시각의 상계와 모든 시간 순서 유형에 대한 스칼라 증인
    crit=(E/(4*mu*c))**2
    ratio=4*mu*c*T.sqrt()/E
    assert F('.167')<ratio<F('.168')
    assert two**45099<crit<two**45100
    assert (1-4*mu)*V>F('.99')*E and 4*mu*V<E/1000
    assert c<V/2 and 4*mu*c*T.sqrt()<E*F('.168')
    assert F('.99')-F('.168')-F('.001')>F('.75')
    assert 3*E/4>4*mu*c*T.sqrt()/3
    # t≥Tu에서 길이 Tu/2의 구간에 부호 조건을 따로 가정할 때 쓰는 상수
    Tu=two**F('44981.7')
    rho=F(99)/100
    J=5*(2+4*two**-32).exp()*rho**99/(2*(1-F(4)**-5))
    assert 2*J*E/(mu*Tu)<two**15775
    print(bits,"비트 log₂ 중간대역 누적 상계",log(lin+nonlin).str(16),
          "log₂ 유한 폭발시각 상계",log(crit).str(16),
          "마지막 T의 에너지 비용 비",ratio.str(14))
    for mode in ("exact","printed"):
        groups=defaultdict(list)
        with open('all10777_'+mode+'.csv',encoding='utf8',newline='') as f:
            for row in csv.DictReader(f):
                groups[int(row['i'])].append((int(row['n']),row['T_display']))
        assert sorted(groups)==list(range(1,401))
        assert Counter(map(len,groups.values()))=={27:399,4:1}
        t0=two**-13
        mult=(T/t0).root(400)
        prev=t0
        signatures=1
        for i,group in groups.items():
            tt=F(group[0][1]) if mode=='printed' else t0*mult**i
            assert tt/2>prev+2
            if i==400:
                from decimal import Decimal
                assert Decimal(group[0][1])==Decimal("5.806688e13574")
            else:
                assert tt<T and F(group[0][1])<T
            assert all(s==group[0][1] for _,s in group)
            ns=[n for n,_ in group]
            assert ns[0]==1 and ns==sorted(set(ns))
            # τ=T(1−3·2^(-n)/4)는 시작점 n 뒤, 다음 시작점 전이다.
            for n in ns:
                assert (two**(-n-1)) < 3*two**(-n-2) < two**(-n)
            signatures+=len(group)+1
            prev=tt
        assert signatures==11178 and prev.overlaps(T)
        print(mode,len(groups),"묶음, 첫 폭발 포함 표본 수 상한",max(map(len,groups.values())),
              "시간 순서에 따른 전체 경우의 수",signatures)


if __name__=='__main__':
    for bits in (300,600,1200):
        check(bits)
