#!/usr/bin/env python3
"""Write one house's case around its mesh and give it its starting radiation.

    python3 scripts/make_case.py masonry|stove MESHDIR RUNDIR [nProcs]

What the study did for each house, in its order (scripts/prepare88.py's prepare, flow_setup and
outdoor_radiation, then preproduction88.py), with the files that do not depend on the mesh taken
from template/ (the solved runs' own 0/, constant/ and system/ files):

  1. template/common and template/<house> into RUNDIR, and the mesh from MESHDIR;
  2. 0/p and 0/p_rgh, the air at rest at 289.15 K in hydrostatic balance from the outdoor air's
     268.15 K column at y = 0.05 m, and the door band's total pressure the outdoor column's at each
     face's height (prepare88.py, unchanged);
  3. system/heaterBC from scripts/heater_code.txt (flow_setup, unchanged): the heater's lumped
     surface starting at 304.5 K (masonry) or 291.2 K (stove), its store 27,000 or 12,000 J/K, its
     power from inputs/heater_output.csv (column 2 masonry, 3 stove). The CSV's absolute path is
     written in at set-up, as the study wrote its own;
  4. the starting radiation (preproduction88.py): in MESHDIR/../radSeed_<house> every room surface
     held at 289.15 K, the door band at 268.15 K and the heater at its starting temperature,
     radiation alone solved by src/radCheck (radCheck88) until every patch's power changes by less
     than 0.2% of the heater's; its 64 ray fields, G, qr and qin become RUNDIR/0, and the door band's
     rays are told to see the outdoor temperature Tout (outdoor_radiation);
  5. the planes and surfaces at t = 0 (initial_planes88.py) and decomposePar (collated).
"""
from common import *
import numpy as np,re,shutil,sys

NAMES=['heater','intake','windows','doors','frontGap','walls','floor','ceiling','sofa','table','counter']
def nonuniform(a):return 'nonuniform List<scalar>\n'+str(len(a))+'\n(\n'+'\n'.join('%.15g'%x for x in a)+'\n)'
DIMS={'p':'1 -1 -2 0 0 0 0','p_rgh':'1 -1 -2 0 0 0 0'}

def pressure(kind,c,ambient=289.15):
 # prepare88.py's p and p_rgh
 ar=np.load(c/'mesh.npz')
 C=ar['C'];fc=ar['face_centres'];bd=(c/'constant/polyMesh/boundary').read_text();pb={n:tuple(map(int,re.search(n+r'\s*\{[^}]*nFaces\s+(\d+);\s*startFace\s+(\d+)',bd).groups())) for n in NAMES}
 pout=lambda y:1e5*np.exp(-9.81*y/(287.1*268.15))
 p=pout(.05)*np.exp(-9.81*(C[:,1]-.05)/(287.1*ambient));rho=p/((8314.46261815324/28.96)*ambient)
 for n in ['p','p_rgh']:
  txt=hdr(n,'volScalarField')+f'dimensions [{DIMS[n]}];\ninternalField '+nonuniform(p if n=='p' else p+rho*9.81*C[:,1])+';\nboundaryField {\n'
  for w in NAMES:
   if n=='p':bc='type calculated; value uniform 1e5;'
   elif n=='p_rgh':bc='type fixedFluxPressure; value uniform 1e5;'
   if n=='p_rgh' and w=='frontGap':
    nf,st=pb[w];bc='type prghTotalPressure; p0 '+nonuniform(pout(fc[st:st+nf,1]))+'; value uniform 1e5;'
   txt+=w+' { '+bc+' }\n'
  (c/'0'/n).write_text(txt+'}\n')

def heater(kind,c,held=False):
 # flow_setup's heater condition
 Ts=304.5 if kind=='masonry' else 291.2
 s=(R/'scripts/heater_code.txt').read_text()
 for key,value in {'TS':Ts,'NAME':kind+('_held' if held else '_lumped')+str(Ts).replace('.','p'),'CSV':R/'inputs/heater_output.csv','COL':'ma' if kind=='masonry' else 'sw','CAP':27000 if kind=='masonry' else 12000,'HELD':'true' if held else 'false'}.items():s=s.replace('@'+key+'@',str(value))
 (c/'system/heaterBC').write_text(s)

def seed(kind,c,s,ambient=289.15):
 # prepare88.py's 'rad' mode and preproduction88.py's production seed: every surface fixed, the gap at the outdoor 268.15 K
 Ts=304.5 if kind=='masonry' else 291.2
 if s.exists():shutil.rmtree(s)
 for part in ['constant','system']:shutil.copytree(c/part,s/part,ignore=shutil.ignore_patterns('fvOptions','functions','heaterBC','initialSurfaces'))
 (s/'0').mkdir()
 t=hdr('T','volScalarField')+'dimensions [0 0 0 1 0 0 0];\ninternalField uniform '+str(ambient)+';\nboundaryField {\n'
 for w in NAMES:t+=w+' { '+(f'type fixedValue; value uniform {Ts};' if w=='heater' else 'type fixedValue; value uniform 268.15;' if w=='frontGap' else f'type fixedValue; value uniform {ambient};')+' }\n'
 (s/'0/T').write_text(t+'}\n')
 for n,v in [('G',str(4*5.670374419e-8*ambient**4)),('qr','0')]:
  (s/'0'/n).write_text(hdr(n,'volScalarField')+'dimensions [1 0 -3 0 0 0 0];\ninternalField uniform '+v+';\nboundaryField {\n'+''.join(w+' { type calculated; value uniform '+v+'; }\n' for w in NAMES)+'}\n')
 (s/'0/IDefault').write_text((c/'0/IDefault').read_text().replace('\n T Tout;',''))
 p=s/'system/controlDict';p.write_text(p.read_text().replace('maxCo 2;','maxCo 1;').replace('functions { #include "functions" }','functions {}'))
 p=s/'system/fvSolution';p.write_text(p.read_text().replace('nOuterCorrectors 1','nOuterCorrectors 2'))
 p=s/'constant/radiationProperties';p.write_text(re.sub(r'solverFreq \d+','solverFreq 40',p.read_text()))
 run(['radCheck88'],s)
 log=(s/'log.radCheck88').read_text();assert 'RAD88 converged 1' in log,s
 for f in (c/'0').glob('ILambda_*'):f.unlink()
 for f in (s/'0').iterdir():
  if f.name.startswith(('ILambda_','qr','G','qin')):shutil.copy(f,c/'0'/f.name)
 # Reapply T=Tout to the gap's rays (outdoor_radiation).
 for f in (c/'0').glob('ILambda_*'):
  data=f.read_bytes();data=re.sub(rb'(frontGap\s*\{\s*type\s+greyDiffusiveRadiation;)',rb'\1\n T Tout;',data);f.write_bytes(data)
 print(kind,'starting radiation:',[l for l in log.splitlines() if l.startswith('RAD88 patch heater')][0],flush=True)

def main(kind,m,c,nproc=8):
 m=Path(m).resolve();c=Path(c).resolve();c.mkdir(parents=True,exist_ok=True)
 for part in ['0','constant','system']:
  for src in [R/'template/common'/part,R/'template'/kind/part]:
   if src.exists():shutil.copytree(src,c/part,dirs_exist_ok=True)
 shutil.copytree(m/'constant/polyMesh',c/'constant/polyMesh',dirs_exist_ok=True);shutil.copy(m/'mesh.npz',c/'mesh.npz')
 pressure(kind,c);heater(kind,c)
 seed(kind,c,c.parent/('radSeed_'+kind))
 p=c/'system/decomposeParDict';p.write_text(re.sub(r'numberOfSubdomains \d+;',f'numberOfSubdomains {nproc};',p.read_text()))
 (c/'case.foam').touch()
 # initial_planes88.py: the planes and patches at t = 0, as the solved runs have them
 run(['postProcess','-dict','system/initialSurfaces','-time','0','-fields','(T U qr)'],c)
 run(['decomposePar','-fileHandler','collated'],c)

if __name__=='__main__':
 if len(sys.argv)<4 or sys.argv[1] not in ('masonry','stove'):sys.exit('usage: make_case.py masonry|stove MESHDIR RUNDIR [nProcs]')
 main(sys.argv[1],sys.argv[2],sys.argv[3],int(sys.argv[4]) if len(sys.argv)>4 else 8)
