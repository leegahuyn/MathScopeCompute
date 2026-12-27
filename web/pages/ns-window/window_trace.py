"""Generate every tested position as a compact gzip CSV after running window.py."""
import csv,gzip,io,sys
from pathlib import Path
from window import ROOT, BITS, constants, inputs, run_row, encode, log2, COLUMNS

if not __debug__:
    raise RuntimeError('Run without -O')


def generate(grid,directory):
    params=constants(max(BITS))
    rows=inputs()
    with (ROOT/f'window_{grid}.csv').open(newline='') as fp:
        baseline=list(csv.DictReader(fp))
    path=directory/f'cells_{grid}.csv.gz'
    count=0
    with path.open('wb') as dest, gzip.GzipFile(filename='',fileobj=dest,mode='wb',mtime=0,compresslevel=4) as gz:
        with io.TextIOWrapper(gz,encoding='ascii',newline='') as text:
            w=csv.writer(text,lineterminator='\n')
            w.writerow(['original_id','level','cell','log2_cost_lo','log2_cost_hi',
                        'reserve_exponent','regular_pass','defect_pass','growth_pass'])
            for row,prev in zip(rows,baseline,strict=True):
                prices={}
                def trace(j,k,price,record,regular,defect,growth,reserve):
                    nonlocal count
                    if j not in prices:
                        prices[j]=encode(log2(price))
                    assert int(prev['original_id'])==row[0]
                    reserve_power=prev['reserve_exponent'] if reserve else ''
                    w.writerow([row[0],j,k,*prices[j],reserve_power,int(regular),int(defect),int(growth)])
                    count+=1
                key,_,extra=run_row(row,grid,params,trace=trace)
                assert [str(x) for x in key]==[prev[k] for k in COLUMNS[:15]]
                assert [str(x) for x in extra]==[prev[k] for k in COLUMNS[21:27]]
    assert count==10773*127
    with gzip.open(path,'rt',newline='') as f:
        c=csv.reader(f)
        next(c)
        for p,(idx,j,k,lo,hi,saved,r,d,g) in enumerate(c):
            assert int(idx)==1+p//127
            step=p%127+1
            assert int(j)==step.bit_length()-1 and int(k)==step-2**int(j)
            assert (r,d,g)==('0','0','0')
        assert p+1==count
    print(grid,count,'rows verified',path.name,flush=True)


if __name__=='__main__':
    destination=Path(sys.argv[1]) if len(sys.argv)>1 else Path.cwd()
    destination.mkdir(exist_ok=True,parents=True)
    for grid in ('exact','printed'):
        generate(grid,destination)
