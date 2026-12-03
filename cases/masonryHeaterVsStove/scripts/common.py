"""Shared by the setup scripts: the case folder, an OpenFOAM header and a logged command.
The study's scripts/common.py with its paths made relative to this folder and its time ledger left out."""
from pathlib import Path
import subprocess,time,json,os
R=Path(__file__).resolve().parents[1]
def hdr(n,cls='dictionary'):return f'FoamFile {{ version 2.0; format ascii; class {cls}; object {n}; }}\n'
def run(cmd,c,stage=None):
 log=c/('log.'+Path(cmd[0]).name)
 with log.open('w') as f:p=subprocess.run(cmd,cwd=c,stdout=f,stderr=subprocess.STDOUT)
 if p.returncode:raise RuntimeError(f'{cmd}: {log}')
