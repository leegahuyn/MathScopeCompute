"""Audit the decision logic on abstract bounds, never inserted in the fixed-run tables."""
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from window import A, BITS, LEVELS, constants, inputs, run_row, parse_evidence
from window_guard import examine, read_record, Record, REG, SING, OPEN, UNIVERSAL


def reject(f):
    try:
        f()
    except (ValueError,TypeError):
        return
    raise AssertionError('Unexpected acceptance')


def run(bits):
    p=constants(bits)
    price=A(1)/4
    def outcome(rows):
        return examine(price,LEVELS,rows)[4]
    good=read_record(dict(pair_upper='1/64'))
    equal=read_record(dict(pair_upper='1/4'))
    high=read_record(dict(pair_upper='1/3'))
    defect=read_record(dict(drop_lower='0.4',viscous_upper='0.35'))
    zero=read_record(dict(growth_lower=0))
    assert outcome({})==OPEN
    assert outcome({(0,0):good})==REG
    for evidence in [equal,high,UNIVERSAL,read_record(dict(drop_lower='1/3',viscous_upper='1/3')),
                     read_record(dict(growth_lower='-1e-10000'))]:
        assert outcome({(0,0):evidence})==OPEN
    assert outcome({(1,0):good,(2,2):good})==OPEN
    assert outcome({(1,0):good,(2,2):good,(2,3):good})==REG
    assert outcome({(2,1):defect})==SING
    assert outcome({(6,63):zero})==SING
    reject(lambda:outcome({(1,0):good,(2,1):defect}))
    reject(lambda:outcome({(1,0):good,(1,1):good,(0,0):zero}))
    reject(lambda:outcome({(4,16):defect}))
    reject(lambda:outcome({(7,0):good}))
    reject(lambda:outcome({(1,-1):good}))
    for bad in [dict(growth_lower='1'),dict(growth_lower='-1.1'),dict(foo=1),
                dict(pair_upper=-1),dict(drop_lower=1.1),dict(viscous_upper='nan')]:
        reject(lambda:read_record(bad))
    with TemporaryDirectory() as td:
        path=Path(td)/'case.json'
        spec=dict(grid='printed',original_id=2,reference='Synthetic comparison check only',
                  cells=[dict(level=0,cell=0,bounds=dict(growth_lower=0))])
        path.write_text(json.dumps(spec))
        reject(lambda:parse_evidence(path,'exact',2))
        reject(lambda:parse_evidence(path,'printed',1))
        ev,ref=parse_evidence(path,'printed',2)
        assert run_row(inputs()[1],'printed',p,ev)[0][9]==SING
        spec['cells']*=2
        path.write_text(json.dumps(spec))
        reject(lambda:parse_evidence(path,'printed',2))
    # Cover and positive branches on every cell position and on a very small price.
    checks=0
    for exponent in [2,59,4107,72500]:
        price=A(2)**-exponent
        for level in range(LEVELS):
            for k in range(1<<level):
                key=level,k
                for case,want in ((zero,SING),(defect,SING),(UNIVERSAL,OPEN)):
                    v=examine(price,LEVELS,{key:case})
                    assert v[4]==want and v[5]==127
                    checks+=1
                cell=Record(price/16,A(0),A(1),A(-1))
                v=examine(price,LEVELS,{key:cell})
                assert v[6]==64>>level and (v[4]==REG)==(level==0)
                checks+=1
    print(bits,'bits',checks,'position and scale tests, boundary, mixed cover, conflicts, schema OK')


if __name__=='__main__':
    for bits in BITS:
        run(bits)
