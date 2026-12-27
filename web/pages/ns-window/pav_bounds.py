"""두 공개 표의 수치 포괄값 자체로 985개 및 422개 공통 상계를 대조한다."""
from collections import Counter
from flint import arb as A,ctx
from post20_grid import read_csv, digest
import json
from pathlib import Path

if not __debug__:
    raise RuntimeError('검산하려면 일반 모드로 실행한다.')


def check(grid):
    tbl='pav_'+grid+'.csv'
    summary=json.loads(Path('pav_summary.json').read_text())
    assert digest(tbl)==summary['grids'][grid]['sha256']
    data=read_csv(tbl)
    old=read_csv('all10777_'+grid+'.csv')
    rows=[]
    for r,s in zip(data,old,strict=True):
        assert r['original_id']==s['original_id']
        if r['priority']=='YES':
            assert s['category']=='ORIGINAL_POSITIVE'
            rows.append(r)
        else:
            assert r['band_small']=='UNKNOWN'
    tiny=[r for r in rows if r['band_small']=='YES']
    assert len(rows)==985 and len(tiny)==422
    assert len(set(r['i'] for r in tiny))==300
    def upper(field,values):
        return max(A(r[field+'_hi']) for r in values)
    # 8자리 십진 구간을 바깥으로 반올림한 표에서 직접 계산한다.
    eta=A(2)**upper('log2_h_over_d',rows)
    w=A(2)**upper('log2_pav_window',rows)
    R=A(2)**upper('log2_stopped_R',rows)
    h=A(2)**upper('log2_h',rows)
    E=A(2)**upper('log2_band_mass',tiny)
    assert eta<A(2)**-27 and R<A('.000131')
    assert E<A(2)**-38 and 2*E+4*h<A(2)**-37
    # 주파수 상계가 세 상계의 최소인지 별도로 검산한다.
    rate=(A(2)**(15788+72000)/(180*A.pi()**2)).sqrt()
    assert h*rate<A('.00217') and w<A('.00217')
    full=h*rate/(1-eta).root(4)
    assert full<A('.00217') and 2*full+4*h<A('.00434')
    assert all(A(r['log2_s_lo'])>620 or A(r['log2_s_hi'])+1<620 for r in rows)
    assert all(A(r['log2_s_hi'])<A('44981.63') and int(r['n'])>=27 for r in rows)
    assert 1-A(2)**-27>A(2)**A('-.07')
    print(grid,'우선',len(rows),'장벽 없는 대역 적분',len(tiny),'시각 묶음',len(set(r['i'] for r in tiny)))
    print('h/d 최대 상계',eta.str(13),'R 상계',R.str(13),'시작점 도달과 장벽 미접촉하의 전체 적분 상계',full.str(13))
    print('422개 전체 대역 적분 상계',E.str(13),'n별 개수',dict(Counter(r['n'] for r in tiny)))


if __name__=='__main__':
    ctx.prec=600
    for grid in ('exact','printed'):
        check(grid)
