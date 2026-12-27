"""전체 이전 결과와 새 계산을 순서대로 재생성한다."""
from pathlib import Path
import hashlib
import json
import os
import subprocess
import sys

if not __debug__:
    raise RuntimeError('일반 Python이 필요하다.')
os.chdir(Path(__file__).resolve().parent)


def sha(name):
    return hashlib.sha256(Path(name).read_bytes()).hexdigest()


def run():
    files=['post20.py','decision_baseline.py','decision_early.py','interval_triad.py',
           'decision_energy.py','decision_guard.py','decision_probe.py','decision_grid.py',
           'decision_decimal.py']
    log=[]
    for file in files:
        print('실행',file,flush=True)
        data=subprocess.run([sys.executable,file],check=True,stdout=subprocess.PIPE).stdout
        Path(file[:-3]+'.log').write_bytes(data)
        log.append(file+'\n'+(data.decode('utf8') if file!='post20.py' else '이전 실행 내용은 post20.log에 수록.\n'))
    outcomes=json.loads(Path('decision_summary.json').read_text())['grids']
    for grid,s in outcomes.items():
        log.append(grid+' '+json.dumps(s['outcomes'],ensure_ascii=False,sort_keys=True)+'\n')
    log.append('원래 강해의 연속 도달과 임의의 Leray–Hopf 해의 구간 자체 정칙성은 별개로 집계했다.\n')
    Path('decision.log').write_text(''.join(log),encoding='utf8',newline='\n')
    paths=['MathScope_fixed_T_n.csv','requirements.txt',*files,'decision.log',
           'decision_summary.json','decision_exact.csv','decision_printed.csv',
           *(s[:-3]+'.log' for s in files),'post20_interval.py','post20_early.py',
           'post20_grid.py','local_check.py','dec3622.py']
    Path('decision_checksums.txt').write_text(''.join(f'{sha(p)}  {p}\n' for p in paths))
    print('판정 완료. decision.log, decision_summary.json 참조')


if __name__=='__main__':
    run()
