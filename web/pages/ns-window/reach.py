"""python reach.py로 전체 의존 계산을 다시 실행한다. 약식 실행은 --reuse-previous."""
import argparse
import subprocess
import os
import sys
from pathlib import Path
from hashlib import sha256

if not __debug__:
    raise RuntimeError('최적화 옵션 없이 실행하시오.')


def digest(path):
    return sha256(Path(path).read_bytes()).hexdigest()


def run(reuse):
    os.chdir(Path(__file__).resolve().parent)
    if not reuse:
        subprocess.run([sys.executable,'decision.py'],check=True)
    for item in Path('decision_checksums.txt').read_text().splitlines():
        h,name=item.split('  ')
        assert h==digest(name),name
    files=['decision.py','decision_checksums.txt','post20_restart.py','decision_exact.csv',
           'decision_printed.csv','reach.py','reach_exact.csv','reach_printed.csv','reach_summary.json']
    log=['이전 검산의 체크섬 일치. 수학적 결론은 reach.md 참조.\n']
    for name in ('reach_early','reach_late','reach_guard','reach_grid','reach_decimal'):
        print('실행',name,flush=True)
        out=subprocess.run([sys.executable,name+'.py'],stdout=subprocess.PIPE,check=True).stdout
        Path(name+'.log').write_bytes(out)
        files.extend([name+'.py',name+'.log'])
        log.extend([name+'.py\n',out.decode('utf8')])
    Path('reach.log').write_text(''.join(log),encoding='utf8',newline='\n')
    Path('reach_checksums.txt').write_text(''.join(f'{digest(f)}  {f}\n' for f in files+['reach.log']))
    print('모든 계산 완료. reach.log와 reach_summary.json 참조')


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--reuse-previous',action='store_true',help='검산한 직전 차수 계산 재사용')
    run(p.parse_args().reuse_previous)
