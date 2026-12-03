"""Paths, the pickup's geometry on the 4 cm lattice, an ASCII mesh reader and small helpers.

Every solid is chosen by cell centre, so the functions below take an (n, 3) array of cell
centres and return a mask. x runs rearward from the front bumper, y towards the passenger side
(the driver sits at -y), z up from the road; metres. The pickup is held still and the air and
the road move past it at +x, 31.29 m/s (70 mph).
"""
from pathlib import Path
import numpy as np,re,subprocess,time,json,os,sys,shutil
CASE=Path(__file__).resolve().parents[1]
TEMPLATE=CASE/'template'
SCRIPTS=CASE/'scripts'
ROOT=CASE/'runs'
RUNS=['prerun','driverWindow','fourWindows']
SPEED=31.29                 # m/s, 70 mph
T_OUT,T_CAB=310.93,321.85   # K: 100 F outside, the cab's air at 119.66 F when the windows open
T_DASH,T_SEAT=346.95,327.05 # K: 164.8 F and 129.0 F, held for the whole run
# Any prefix for the OpenFOAM utilities, e.g. UTILITY_PREFIX="taskset -c 3 nice -n 19".
PREFIX=os.environ.get('UTILITY_PREFIX','')
# snappyHexMeshDict's snapping, layer and quality controls. Castellation only is used, so only the
# quality controls act.
QUALITY=''' {nSmoothPatch 3; tolerance 1.5; nSolveIter 30; nRelaxIter 5; nFeatureSnapIter 10; implicitFeatureSnap true; explicitFeatureSnap false; multiRegionFeatureSnap true;}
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
  r=subprocess.run((PREFIX+' '+cmd).strip(),shell=True,cwd=case,stdout=f,stderr=subprocess.STDOUT,executable='/bin/bash')
 ROOT.mkdir(exist_ok=True)
 with (ROOT/'timing.jsonl').open('a') as f:f.write(json.dumps(dict(cmd=cmd,case=str(case.relative_to(CASE)),seconds=time.time()-start,code=r.returncode))+'\n')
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
def listfoam(a):return str(len(a))+'\n(\n'+'\n'.join(map(str,a))+'\n)\n'
def setfile(case,name,ids,cls='faceSet'):
 write(Path(case)/'constant/polyMesh/sets'/name,header(name,cls)+listfoam(ids))

def box(c,lo,hi):return ((c>np.array(lo)-1e-7)&(c<np.array(hi)+1e-7)).all(axis=1)
def cabin(c,width=.80):
 """The cab's air: x 1.96-4.04, |y| <= 0.80, z 0.48-1.84, behind the windscreen's inner face
 through (1.84, 1.28) and (2.60, 1.92)."""
 x,y,z=c.T
 return box(c,(1.96,-width,.48),(4.04,width,1.84))&(x>=1.84+(z-1.28)*.76/.64-1e-8)
# The four side windows: name, the outer face's y, and x from-to; all z 1.28-1.76. The glass sits
# in the outer face (|y| = 1.00); the inner face is |y| = 0.80, the cab's side.
openings=[('frontLeft',-1.,2.44,3.20),('rearLeft',-1.,3.32,3.96),('frontRight',1.,2.44,3.20),('rearRight',1.,3.32,3.96)]
def reveals(c):
 """The air in the window openings across the door's 0.20 m thickness, |y| 0.80-1.00."""
 m=np.zeros(len(c),bool)
 for _,y,a,b in openings:m|=box(c,(a,min(y,y*.8),1.28),(b,max(y,y*.8),1.76))
 return m
def hotmask(c):return cabin(c)|reveals(c)
# The seats: two front buckets, each a cushion, a back and a headrest, and a three-seat rear bench
# with three headrests.
seatboxes=[]
for a,b in [(.12,.72),(-.72,-.12)]:seatboxes += [((2.44,a,.48),(2.92,b,.80)),((2.92,a,.48),(3.08,b,1.44))]
for a,b in [(.30,.54),(-.54,-.30)]:seatboxes += [((2.96,a,1.44),(3.04,b,1.64))]
seatboxes += [((3.36,-.80,.48),(3.80,.80,.80)),((3.80,-.80,.48),(4.04,.80,1.40))]
for a,b in [(-.56,-.32),(-.12,.12),(.32,.56)]:seatboxes += [((3.84,a,1.40),(3.92,b,1.60))]
# Four seated people as blocks: torso, head, thighs and shins, front row then rear row, each on
# its seat at |y| 0.22-0.62 (heads 0.34-0.50).
people=[]
for t0,t1,h0,h1,th0,th1,s0,s1 in [(2.68,2.92,2.72,2.92,2.44,2.68,2.28,2.44),(3.56,3.80,3.60,3.80,3.36,3.56,3.20,3.36)]:
 for sign in [-1,1]:
  a,b=sorted([sign*.22,sign*.62]);ha,hb=sorted([sign*.34,sign*.50])
  people += [((t0,a,.80),(t1,b,1.40)),((h0,ha,1.40),(h1,hb,1.64)),((th0,a,.80),(th1,b,.96)),((s0,a,.48),(s1,b,.88))]
def seats(c):return np.logical_or.reduce([box(c,*b) for b in seatboxes])
def occupants(c):return np.logical_or.reduce([box(c,*b) for b in people])
def dash(c):return box(c,(1.96,-.80,.96),(2.44,.80,1.32))
def solids(c):
 """The pickup's solid cells: the body from the bumper to the tailgate (x 0-5.88, |y| <= 1,
 z 0.40-0.92), the hood and cab (to x 4.20, z 1.28), the cab's upper body with the raked
 windscreen (z 1.28-1.92), the open bed's side walls, front wall and tailgate (x 4.28-5.88, to
 z 1.40), four wheels as boxes standing on the road, less the cab's air and the window reveals;
 and inside, the dashboard, the seats and the four people."""
 x,y,z=c.T
 body=box(c,(0,-1,.40),(5.88,1,.92))|box(c,(0,-1,.92),(4.20,1,1.28))
 green=box(c,(1.76,-1,1.28),(4.20,1,1.92))&(x>=1.76+(z-1.28)*.76/.64)
 body|=green
 for lo,hi in [((4.28,.92,.92),(5.88,1,1.40)),((4.28,-1,.92),(5.88,-.92,1.40)),((4.28,-1,.92),(4.36,1,1.40)),((5.80,-1,.92),(5.88,1,1.40))]:body|=box(c,lo,hi)
 for a,b in [(.56,1.28),(4.24,4.96)]:
  for ya,yb in [(.72,1),(-1,-.72)]:body|=box(c,(a,ya,0),(b,yb,.40))
 body &= ~hotmask(c)
 return body|dash(c)|seats(c)|occupants(c)
# The head boxes, in front of each occupant's face: x from, y from; each 0.16 x 0.20 x 0.20 m,
# z 1.44-1.64. head1 the driver, head2 the front passenger, head3 behind the driver, head4
# behind the passenger.
headboxes=[(2.56,-.52),(2.56,.32),(3.44,-.52),(3.44,.32)]
