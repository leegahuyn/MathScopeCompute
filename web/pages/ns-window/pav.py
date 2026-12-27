"""초기 평균 조건과 미결 구간을 검산한다. python pav.py 또는 python pav.py --reuse-previous"""
from pathlib import Path
import argparse,os,sys,subprocess
from hashlib import sha256

if not __debug__:
    raise RuntimeError("일반 모드에서 실행하시오.")


def digest(path):
    return sha256(Path(path).read_bytes()).hexdigest()


def run(reuse):
    os.chdir(Path(__file__).resolve().parent)
    if not reuse:
        subprocess.run([sys.executable,'reach.py'],check=True)
    for manifest in ('decision_checksums.txt','reach_checksums.txt'):
        for item in Path(manifest).read_text().splitlines():
            h,name=item.split('  ')
            assert h==digest(name),name
    files=['pav.py','reach.py','reach_checksums.txt','reach_orders.py','pav_exact.csv',
           'pav_printed.csv','pav_summary.json']
    log=['기존 계산 해시 대조 통과. 수학적 범위와 조건은 pav.md 참조.\n']
    for name in ('pav_early','pav_transport','pav_space','pav_control','pav_grid','pav_decimal'):
        print('실행',name,flush=True)
        out=subprocess.run([sys.executable,name+'.py'],stdout=subprocess.PIPE,check=True).stdout
        Path(name+'.log').write_bytes(out)
        files.extend([name+'.py',name+'.log'])
        log.extend([name+'.py\n',out.decode('utf8')])
    Path('pav.log').write_text(''.join(log),encoding='utf8',newline='\n')
    Path('pav_checksums.txt').write_text(''.join(f'{digest(f)}  {f}\n' for f in files+['pav.log']))
    print('평균 조건과 양방향 검산 완료. pav.log, pav_summary.json 참조')


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--reuse-previous',action='store_true',help='체크섬이 일치하는 직전 차수 계산 재사용')
    run(p.parse_args().reuse_previous)
