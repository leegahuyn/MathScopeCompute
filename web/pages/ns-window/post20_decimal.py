"""표준 라이브러리 115자리 독립 검산. 구간 연산과 구별한다."""
import csv
from collections import Counter
from decimal import localcontext, Decimal as D
from hashlib import sha256
import json
from pathlib import Path

if not __debug__:
    raise RuntimeError("assert를 켜십시오.")


def sha(path):
    return sha256(Path(path).read_bytes()).hexdigest()


def csv_rows(path):
    with open(path,encoding="utf-8-sig",newline="") as f:
        return list(csv.DictReader(f))


def atan_inv(n):
    x=1/D(n)
    term=x
    total=x
    for j in range(1,120):
        term *= -(x*x)
        total += term/(2*j+1)
    assert abs(term)<D('1e-125')
    return total


def audit():
    raw='MathScope_fixed_T_n.csv'
    report=json.loads(Path("all10777_summary.json").read_text())
    payload="all10777_data.json"
    assert sha(raw)==report["source_sha256"] and sha(payload)==report["data_sha256"]
    reference=json.loads(Path(payload).read_text())
    assert set(reference)=={'exact','printed'}
    src=csv_rows(raw)
    assert len(src)==10827
    idx=[(j//27,r['T'],int(r['n'])) for j,r in enumerate(src) if r['source']=='unknown']
    assert len(set(idx))==len(idx)==10777
    assert Counter(i for i,_,_ in idx)=={i:27 if i<400 else 4 for i in range(1,401)}
    ln2=D(2).ln()
    pi=16*atan_inv(5)-4*atan_inv(239)
    def log(x):
        return D(x).ln()/ln2
    mu=-4105
    energy=3*(4098+log(pi))+log(1+D(124)/(pi*D(2)**4097))
    c=(log(6912)+4*log(pi)+3*mu)/2
    offset=energy-mu-c
    axis=(log(5806688)+13568*log(10)+13)/400
    J=log(D(2560)/1023)+99*log('.99')+(2+D(2)**(-30))/ln2
    low_offset=-61440+energy-log(180)-2*log(pi)-mu
    by_n={}
    for n in set(n for i,t,n in idx):
        x=D(2)**-n
        by_n[n]=log(1-x),log(1-x.sqrt())
    for grid,rows in reference.items():
        name='all10777_'+grid+'.csv'
        summary=report['grids'][grid]
        assert sha(name)==summary['sha256'] and csv_rows(name)==rows
        assert len(rows)==summary["rows"]==10777
        times={i: -13+i*axis if grid=='exact' else log(t)
               for i,t,n in idx if n==1}
        assert len(times)==400 and times[399]<D('44981.7')<times[400]
        cats,ps,states=Counter(),Counter(),Counter()
        count=0
        for j,((i,t,n),r) in enumerate(zip(idx,rows,strict=True),1):
            assert (int(r['original_id']),int(r['i']),r['T_display'],int(r['n']),r['grid'])==(j,i,t,n,grid)
            s=times[i]+by_n[n][0]
            h=times[i]-n
            lb=offset+h/2-s
            B=-lb*ln2/2
            vals=dict(log2_s=s,log2_h=h,B=B,B_plus=B+D('.5'),
                      log2_loss_floor=2-offset+times[i]/2+by_n[n][1],
                      log2_stopped_low_last=(s+low_offset)/2, log2_y_critical=c-h/2,
                      log2_y_blowup=energy-2-mu-h, log2_blowup_cost=2-offset+s/2)
            if i<400:
                vals['log2_R_if_P']=J+lb
                verdict='SUFFICIENT' if J+lb<0 else 'INSUFFICIENT'
            else:
                assert not r['log2_R_if_P_lo'] and not r['log2_R_if_P_hi']
                verdict='OUTSIDE_HORIZON'
            cat='ORIGINAL_POSITIVE' if B>0 else 'IMPROVED_ONLY' if B>D('-.5') else 'NONPOSITIVE'
            assert (cat,verdict)==(r['category'],r['p_test'])
            for key,value in vals.items():
                lo,hi=D(r[key+'_lo']),D(r[key+'_hi'])
                assert lo<value<hi and hi-lo<=D('4e-8'),(grid,j,key,lo,value,hi)
                count+=1
            # 초기 보장시간이 s보다 짧고 전체 에너지 예산과 비교한 폭발 비용이 1보다 작다.
            assert s>98 and vals['log2_blowup_cost']<0
            assert not r['actual_Lambda_upper'] and r['reason']=='NO_ENTRY_BOUND'
            assert all(r[k]=='UNKNOWN' for k in ('entry_test','regular_test','blowup_test',
                         'continued_to_s','actual_R_lt_1','continued_to_T','actual_limit'))
            ps[verdict]+=1
            cats[cat]+=1
            states[r['status']]+=1
        assert ps==summary['p_counts'] and cats==summary['category_counts']
        assert states=={'UNRESOLVED':10777}
        assert count==summary['overlap_pairs']==107766
        print(grid, 'Decimal 115자리',count,'지표 대조 통과. CSV·JSON 일치.',dict(ps))


if __name__=='__main__':
    with localcontext() as context:
        context.prec=115
        audit()
