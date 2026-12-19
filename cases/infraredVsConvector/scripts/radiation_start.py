#!/usr/bin/env python3
"""The start's radiation field: one radiation solve with every wall held at its start temperature.

    python3 scripts/radiation_start.py runs/<run> [nProcs]

The study's stages105.py radiation(): copies the run to <run>/radiation_start (0/, constant/, system/), holds every
wall's T fixed at its Tinit (layerdata.json), drops the heat source and the element's resistance, converges fvDOM
harder (maxIter 3 -> 60, tolerance 1e-3 -> 1e-5), solves one 0.001 s step and copies the G, qr and ILambda_* it
writes into the run's 0/ with location "0". The air does not move in one millisecond; the point is the radiation.
"""
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

if len(sys.argv) not in (2, 3): sys.exit('usage: radiation_start.py <run> [nProcs]')
run = Path(sys.argv[1]).resolve(); nproc = int(sys.argv[2]) if len(sys.argv) == 3 else 2
c = run / 'radiation_start'
if c.exists(): sys.exit(f'{c} exists; remove it first')
c.mkdir()
for d in ('0', 'constant', 'system'): shutil.copytree(run / d, c / d)
shutil.copyfile(run / 'layerdata.json', c / 'layerdata.json')

p = c / 'system/controlDict'; s = p.read_text().split('functions')[0]
s = re.sub(r'endTime\s+[^;]+;', 'endTime .001;', s); s = re.sub(r'writeInterval\s+[^;]+;', 'writeInterval 1;', s)
s = s.replace('writeControl adjustableRunTime;', 'writeControl timeStep;').replace('adjustTimeStep yes;', 'adjustTimeStep no;')
p.write_text(s + 'functions\n{\n\n}\n')
s = (c / '0/T').read_text()
for w, d in json.loads((c / 'layerdata.json').read_text()).items():
    s = re.sub(r'\b' + w + r'\s*\{[^}]+\}', f'{w} {{type fixedValue; value uniform {d["Tinit"]};}}', s)
(c / '0/T').write_text(s)
(c / 'constant/fvOptions').write_text('FoamFile {version 2.0; format ascii; class dictionary; object fvOptions;}\n')
rp = c / 'constant/radiationProperties'
rp.write_text(rp.read_text().replace('maxIter 3', 'maxIter 60').replace('tolerance 1e-3', 'tolerance 1e-5'))


def run_(args, log):
    with open(c / log, 'w') as f:
        if subprocess.run(args, cwd=c, stdout=f, stderr=subprocess.STDOUT).returncode: sys.exit(f'{c}/{log} failed')


if nproc > 1:
    run_(['foamDictionary', '-entry', 'numberOfSubdomains', '-set', str(nproc), 'system/decomposeParDict'], 'log.foamDictionary')
    run_(['decomposePar', '-force', '-fileHandler', 'collated'], 'log.decomposePar')
    run_(['mpirun', '-np', str(nproc), 'buoyantPimpleFoam', '-parallel', '-fileHandler', 'collated'], 'log.buoyantPimpleFoam')
    run_(['reconstructPar', '-latestTime', '-fileHandler', 'collated'], 'log.reconstructPar')
else:
    run_(['buoyantPimpleFoam'], 'log.buoyantPimpleFoam')
latest = max((q for q in c.iterdir() if q.is_dir() and re.fullmatch(r'[\d.]+', q.name) and q.name != '0'), key=lambda q: float(q.name))
n = 0
for f in latest.iterdir():
    if f.name.startswith(('G', 'qr', 'ILambda')):
        import gzip
        data = gzip.open(f, 'rb').read() if f.suffix == '.gz' else f.read_bytes()
        (run / '0' / f.name.removesuffix('.gz')).write_bytes(re.sub(rb'location\s+"[^"]+";', b'location "0";', data)); n += 1
print(f'radiation start: {n} fields from {latest.name} s into {run}/0')
