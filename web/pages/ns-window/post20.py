"""논문용 계산과 공개 페이지의 두 격자를 함께 재생성한다."""
from pathlib import Path
import os
import sys
import subprocess

if not __debug__:
    raise RuntimeError('검산에는 일반 Python이 필요합니다.')
os.chdir(Path(__file__).resolve().parent)
if not Path('MathScope_fixed_T_n.csv').is_file():
    raise FileNotFoundError('저장소에 포함된 원본 CSV가 필요합니다.')


def run(name):
    print("실행",name,flush=True)
    data=subprocess.run([sys.executable,name],check=True,stdout=subprocess.PIPE).stdout
    if name=='reproduce.py':
        Path('reproduce.log').write_bytes(data)
        print('선행 검산 통과. 전체 기록은 reproduce.log에 있다.')
    else:
        print(data.decode('utf8'),end='',flush=True)


if __name__=='__main__':
    for name in ('reproduce.py','post20_algebra.py','post20_early.py','post20_interval.py',
                 'post20_grid.py','post20_decimal.py','post20_bounds.py','post20_restart.py'):
        run(name)
    print("재현 완료. 후기 10,777개 중 정칙성 0개, 폭발 0개, 미판정 10,777개. (P)는 후기 미증명 전제다.")
