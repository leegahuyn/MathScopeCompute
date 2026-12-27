"""Reproduce the static page data from the grid in index.html or the original CSV."""
import csv,json,sys,subprocess
from pathlib import Path
from os import chdir
chdir(Path(__file__).resolve().parent)
src=Path('MathScope_fixed_T_n.csv')
if not src.exists():
    db=json.loads(Path('index.html').read_text(encoding='utf8').split('const GDB=',1)[1].split(';\n',1)[0])
    src=Path('grid_only.csv')
    with src.open('w',newline='') as f:
        w=csv.writer(f);w.writerow(['T','n','source'])
        for i,T in enumerate(db['T']):
            for j,n in enumerate(db['levels']):
                w.writerow([T,n,'unknown' if 0<i<400 or i==400 and j<4 else 'excluded'])
def run(*args):
    subprocess.run([sys.executable,*args],check=True)
run('bulk.py','--json','bulk.json')
run('certificate.py',src)
run('boundary.py','--json','boundary.json')
run('seed_pressure.py')
run('local_check.py',src)
def logged(logname, *args):
    data=subprocess.run([sys.executable,*args],check=True,stdout=subprocess.PIPE).stdout
    Path(logname).write_bytes(data)
    print(data.decode("utf-8"),end="")
logged("pressure.log", "strain_pressure.py")
logged("obstruction.log", "obstruction_check.py")
logged("strain.log", "strain_check.py", src)
logged("dec.log", "dec3622.py", ".", src)
if '--all' in sys.argv:
    for grid in ['exact','printed']:
        for e in [0,512]:
            run('ns_galerkin.py',src,'--grid',grid,'--extra',str(e),'--out',f'all_{grid}_{e}.csv')
    run('audit.py',src)
    run('independent.py')
    run('pack.py')
