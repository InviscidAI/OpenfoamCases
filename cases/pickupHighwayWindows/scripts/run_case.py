"""Write, decompose and solve one run in runs/<run>/.

    python3 scripts/run_case.py prerun [--ranks 16] [--end 3] [--source DIR]
    python3 scripts/run_case.py driverWindow|fourWindows [--ranks 8] [--end 8] [--scheme Euler|backward]
    python3 scripts/run_case.py <run> ... [--steps N] [--setup-only]

The pre-run writes runs/prerun/ on runs/mesh/prerun/, solves it from uniform flow outside the
closed cab (or from --source, another run's time directory) to --end, and reconstructs its last
write. driverWindow and fourWindows read that last write: each writes runs/<run>/ on its mesh,
writes its t = 0 planes and solves from the windows' opening to --end. --scheme sets the time
scheme; by default Euler for driverWindow and backward for fourWindows and the pre-run, as they
were solved. --steps N stops the solve with a write after N time steps (for a quick test).
Each run is decomposed by scotch into uncollated processor*/ directories. Extra arguments for
mpirun, such as "--cpu-set 0-7 --bind-to core", can be given in the environment variable
MPIRUN_ARGS. The finished planes are gzipped as the solve goes (OpenFOAM v2512's VTK writer
ignores its own compression option).
"""
from prepare import *
import argparse

def compress_planes(case,force=False):
 for path in (case/'postProcessing').rglob('*.vtp'):
  if force or time.time()-path.stat().st_mtime>5:
   target=path.with_suffix(path.suffix+'.gz');target.write_bytes(gzip.compress(path.read_bytes(),compresslevel=1));path.unlink()
def latest(case):
 times=[p for p in Path(case).iterdir() if p.is_dir() and re.fullmatch(r'[0-9.e+-]+',p.name) and float(p.name)>0]
 if not times:raise RuntimeError('no write after t = 0 in '+str(case))
 return max(times,key=lambda p:float(p.name))

p=argparse.ArgumentParser();p.add_argument('run',choices=RUNS);p.add_argument('--ranks',type=int);p.add_argument('--end',type=float)
p.add_argument('--scheme',choices=['Euler','backward']);p.add_argument('--source');p.add_argument('--steps',type=int,default=0);p.add_argument('--setup-only',action='store_true');a=p.parse_args()
pre=a.run=='prerun'
ranks=a.ranks or (16 if pre else 8);end=a.end or (3.0 if pre else 8.0)
scheme=a.scheme or ('Euler' if a.run=='driverWindow' else 'backward')
case=ROOT/a.run
if case.exists():raise RuntimeError('Refusing to overwrite '+str(case)+'; remove it or ./Allclean first')
if pre:source=a.source
else:
 source=a.source or latest(ROOT/'prerun')
 print('outside flow from',source,flush=True)
configure(a.run,case,end,source=source,scheme=scheme,steps=a.steps)
if not pre:run('postProcess -dict system/initialSurfaces -time 0',case,'log.postProcess.initial');compress_planes(case,True)
write(case/'system/decomposeParDict',header('decomposeParDict')+f'numberOfSubdomains {ranks}; method scotch;\n')
run('decomposePar -force',case)
if a.setup_only:print('set up, not solved:',case);sys.exit(0)
cmd=f'mpirun -np {ranks} {os.environ.get("MPIRUN_ARGS","")} rhoPimpleFoam -parallel'
t=time.monotonic();log=case/'log.rhoPimpleFoam'
print('launch',cmd,'case',case,'scheme',scheme,flush=True)
with open(log,'w') as f:
 proc=subprocess.Popen(cmd,shell=True,cwd=case,stdout=f,stderr=subprocess.STDOUT)
 while True:
  try:proc.wait(timeout=30);break
  except subprocess.TimeoutExpired:
   compress_planes(case)
   with open(log,'rb') as g:
    g.seek(max(0,log.stat().st_size-20000));times=re.findall(rb'\nTime = (\S+)',g.read())
   print('progress',a.run,'flow_s',times[-1].decode() if times else 'startup',flush=True)
compress_planes(case,True);wall=time.monotonic()-t
with open(ROOT/'timing.jsonl','a') as f:f.write(json.dumps(dict(stage='solve',case=a.run,wall_s=wall,exit=proc.returncode,ranks=ranks,scheme=scheme))+'\n')
print('solver ended',proc.returncode,'wall_s',round(wall),'case',case,flush=True)
if proc.returncode:raise RuntimeError('solver error, see '+str(log))
if pre:
 run('reconstructPar -latestTime',case)
 print('pre-run last write',latest(case),flush=True)
