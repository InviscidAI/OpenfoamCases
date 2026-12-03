"""Paths, the car's geometry on the 4 cm lattice, an ASCII mesh reader, the door's two angle laws
and small helpers.

Every solid is chosen by cell centre, so the functions below take an (n, 3) array of cell
centres and return a mask. x runs rearward from the front bumper, y towards the passenger side
(the driver sits at -y), z up from the ground; metres.
"""
from pathlib import Path
import numpy as np,re,subprocess,time,json,os,sys,shutil
CASE=Path(__file__).resolve().parents[1]
TEMPLATE=CASE/'template'
SCRIPTS=CASE/'scripts'
ROOT=CASE/'runs'
RUNS=['evenSwing','fastSlow']
# snappyHexMeshDict's snapping, layer and quality controls, as weldingFumeExtraction's (case 77).
# Castellation only is used here, so only the quality controls act.
QUALITY='''snapControls {nSmoothPatch 3; tolerance 1.5; nSolveIter 30; nRelaxIter 5; nFeatureSnapIter 10; implicitFeatureSnap true; explicitFeatureSnap false; multiRegionFeatureSnap true;}
addLayersControls {}
meshQualityControls {maxNonOrtho 65; maxBoundarySkewness 20; maxInternalSkewness 4; maxConcave 80; minVol 1e-13; minTetQuality 1e-15; minArea -1; minTwist 0.02; minDeterminant 0.001; minFaceWeight 0.02; minVolRatio 0.01; minTriangleTwist -1; nSmoothScale 4; errorReduction 0.75;}
writeFlags (scalarLevels);
mergeTolerance 1e-6;
'''
def header(obj,cls='dictionary'):
 return f'FoamFile {{version 2.0; format ascii; class {cls}; object {obj};}}\n'
def write(p,s):
 p=Path(p);p.parent.mkdir(parents=True,exist_ok=True);p.write_text(s)
def run(cmd,case,log=None):
 case=Path(case);start=time.time();log=log or 'log.'+cmd.split()[0]
 print(str(case),cmd,flush=True)
 with (case/log).open('w') as f:
  r=subprocess.run(cmd,shell=True,cwd=case,stdout=f,stderr=subprocess.STDOUT,executable='/bin/bash')
 ROOT.mkdir(exist_ok=True)
 with (ROOT/'timing.jsonl').open('a') as f:f.write(json.dumps(dict(cmd=cmd,case=str(case),seconds=time.time()-start,code=r.returncode))+'\n')
 if r.returncode:raise RuntimeError((case/log).read_text()[-4000:])
def content(p):
 s=Path(p).read_text();m=re.search(r'\n\s*\d+\s*\n\s*\(',s);return s[m.end():s.rfind(')')]
def readmesh(case):
 """Points, faces, owner, neighbour, face centres and area vectors, cell centres and volumes."""
 p=Path(case)/'constant/polyMesh'
 pts=np.fromstring(content(p/'points').replace('(',' ').replace(')',' '),sep=' ').reshape(-1,3)
 faces=[np.fromstring(x,sep=' ',dtype=int) for x in re.findall(r'\d+\(([^()]*)\)',content(p/'faces'))]
 own=np.fromstring(content(p/'owner'),sep=' ',dtype=int);nei=np.fromstring(content(p/'neighbour'),sep=' ',dtype=int)
 cf=np.array([pts[f].mean(axis=0) for f in faces])
 # the faces are axis-aligned polygons (split faces at the refinement steps have more than four
 # points), so the area vector is the shoelace sum
 sf=np.array([np.cross(pts[f],np.roll(pts[f],-1,axis=0)).sum(axis=0)/2 for f in faces])
 nc=max(own.max(),nei.max())+1;C=np.zeros((nc,3));count=np.zeros(nc)
 np.add.at(C,own,cf);np.add.at(count,own,1);np.add.at(C,nei,cf[:len(nei)]);np.add.at(count,nei,1);C/=count[:,None]
 V=np.zeros(nc);d=np.einsum('ij,ij->i',cf,sf)/3;np.add.at(V,own,d);np.add.at(V,nei,-d[:len(nei)])
 return pts,faces,own,nei,cf,sf,C,V

def box(c,lo,hi):return ((c>np.array(lo)-1e-7)&(c<np.array(hi)+1e-7)).all(axis=1)
def cabin(c,width=.68):
 """The cabin's air: x 1.20-4.12, |y| <= width, z 0.24-1.36, behind the windscreen's inner face
 through (1.20, 0.96) and (2.04, 1.44) and in front of the hatch's inner face through (3.88, 1.44)
 and (4.20, 1.00). width 0.78 takes in the inner half of the side walls, for the hot start."""
 x,y,z=c.T
 return box(c,(1.20,-width,.24),(4.12,width,1.36)) & (x>=1.20+(z-.96)*.84/.48-1e-8)&(x<=4.20-(z-1)*.32/.44+1e-8)
# The seats: two front buckets, each a cushion, a back and a headrest, and a three-seat rear bench
# with three headrests.
seatboxes=[]
for a,b in [(.12,.60),(-.60,-.12)]:
 seatboxes += [((1.96,a,.24),(2.44,b,.48)),((2.44,a,.24),(2.60,b,1.04))]
for a,b in [(.24,.48),(-.48,-.24)]:seatboxes += [((2.48,a,1.04),(2.56,b,1.24))]
seatboxes += [((2.84,-.68,.24),(3.28,.68,.48)),((3.28,-.68,.24),(3.44,.68,1.00))]
for a,b in [(-.52,-.28),(-.12,.12),(.28,.52)]:seatboxes += [((3.32,a,1),(3.40,b,1.16))]
def seats(c):return np.logical_or.reduce([box(c,*b) for b in seatboxes])
def dash(c):return box(c,(1.20,-.68,.64),(1.64,.68,.96))
def solids(c):
 """The car's solid cells, the same for both runs: the body round the cabin, less the rear-left
 window and the front passenger door's aperture, the dashboard, the seats and the cargo floor
 behind the rear seat (no parcel shelf)."""
 x,y,z=c.T
 body=box(c,(0,-.88,.16),(4.28,.88,1.44))
 body &= ~((z>.96)&(x<1.12+(z-.96)*.84/.48))   # the hood and the raked windscreen
 body &= ~((z>1)&(x>4.28-(z-1)*.32/.44))       # the near-vertical hatch
 body &= ~cabin(c)
 body &= ~(box(c,(2.80,-.88,1.04),(3.36,-.68,1.32))|box(c,(1.68,.68,.24),(2.68,.88,1.32)))
 return body|dash(c)|seats(c)|box(c,(3.44,-.68,.24),(4.12,.68,.52))
def listfoam(a):return str(len(a))+'\n(\n'+'\n'.join(map(str,a))+'\n)\n'
def setfile(case,name,ids,cls='faceSet'):
 write(Path(case)/'constant/polyMesh/sets'/name,header(name,cls)+listfoam(ids))

# The door's two angle laws, 25 swings of 2.4 s to A = 65 degrees from t = 0 to 60 s, every swing
# starting and ending shut. law() is the Python form; motion() writes the same law as C++ for
# the door's coded source and the monitor.
A=np.deg2rad(65)
def law(t,name):
 """theta (rad) and theta' (rad/s) at time t for evenSwing or fastSlow."""
 t=np.asarray(t,dtype=float);u=np.maximum(t,0)%2.4
 if name=='evenSwing':theta=A/2*(1-np.cos(2*np.pi*u/2.4));w=A*np.pi/2.4*np.sin(2*np.pi*u/2.4)
 else:
  theta=np.where(u<.4,A/2*(1-np.cos(np.pi*u/.4)),np.where(u<.8,A,A/2*(1+np.cos(np.pi*(u-.8)/1.6))))
  w=np.where(u<.4,A/2*np.pi/.4*np.sin(np.pi*u/.4),np.where(u<.8,0,-A/2*np.pi/1.6*np.sin(np.pi*(u-.8)/1.6)))
 return np.where((t>=0)&(t<=60),theta,0),np.where((t>=0)&(t<=60),w,0)
def motion(name,hold='d.get<bool>("hold")'):
 expr='scalar tau=fmod(max(t,scalar(0)),scalar(2.4));\n if(!HOLD && t<=60.0){\n const scalar A=65*pi/180;\n LAW\n }\n'
 if name=='evenSwing':v='theta=A/2*(1-cos(2*pi*tau/2.4));w=A/2*2*pi/2.4*sin(2*pi*tau/2.4);'
 else:v='if(tau<.4){theta=A/2*(1-cos(pi*tau/.4));w=A/2*pi/.4*sin(pi*tau/.4);}else if(tau<.8){theta=A;}else{theta=A/2*(1+cos(pi*(tau-.8)/1.6));w=-A/2*pi/1.6*sin(pi*(tau-.8)/1.6);}'
 return expr.replace('HOLD',hold).replace('LAW',v)
