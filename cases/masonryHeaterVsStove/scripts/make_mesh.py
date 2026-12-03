#!/usr/bin/env python3
"""Build one house's mesh: the solids' STL, blockMesh, a castellated snappyHexMesh, the patch split
and checkMesh.

    python3 scripts/make_mesh.py masonry|stove MESHDIR

This is the study's scripts/mesh88.py. Its first lines built system/ from closedRegister's mesh
dictionaries (a 12.0 x 7.0 m block of 60 x 12 x 35 cells, a heater box and a floor band refined one
level, locationInMesh (1 1.2 1)); template/mesh/system holds the dictionaries it wrote, the same for
both houses, and is copied instead. The STL, the patch split (audit) and the checks are mesh88.py's,
with the mesh report written into MESHDIR instead of the study's results/ and the unused
reduced-refinement branch removed. The split stops if any patch's area is more than 1% off its box.
"""
from common import *
import numpy as np,re,shutil,sys

def mesh(kind,c):
 c=Path(c);shutil.copytree(R/'template/mesh/system',c/'system',dirs_exist_ok=True);(c/'constant/triSurface').mkdir(parents=True,exist_ok=True)
 heater=(5.5,0,3.1,6.5,1.9,3.9) if kind=='masonry' else (5.8,0,3.2,6.2,.9,3.8)
 boxes=[heater,(2,0,2.4,3,.4,4.6),(2,.4,2.4,2.2,.8,4.6),(8,.6,3,9.4,.8,4),(11.4,0,1,12,.8,6)]
 # Exact union boundary from a coordinate lattice. Extend floor-contact boxes slightly below room.
 b2=[(a,-.2 if b==0 else b,d,e,f,g) for a,b,d,e,f,g in boxes]
 axes=[sorted(set([b[i] for b in b2]+[b[i+3] for b in b2])) for i in range(3)]
 occ=set()
 import itertools
 for ijk in itertools.product(*[range(len(a)-1) for a in axes]):
  pt=[(axes[d][i]+axes[d][i+1])/2 for d,i in enumerate(ijk)]
  if any(all(b[d]<pt[d]<b[d+3] for d in range(3)) for b in b2):occ.add(ijk)
 text=['solid solids']
 for ijk in sorted(occ):
  for d in range(3):
   for side in [-1,1]:
    nb=list(ijk);nb[d]+=side
    if tuple(nb) in occ:continue
    others=[j for j in range(3) if j!=d];q=[]
    for u,v in [(0,0),(1,0),(1,1),(0,1)]:
     p=[0.]*3;p[d]=axes[d][ijk[d]+(side==1)];p[others[0]]=axes[others[0]][ijk[others[0]]+u];p[others[1]]=axes[others[1]][ijk[others[1]]+v];q.append(np.array(p))
    if np.cross(q[1]-q[0],q[2]-q[0])[d]*side<0:q=q[::-1]
    for ids in [(0,1,2),(0,2,3)]:text+=['facet normal 0 0 0','outer loop']+['vertex '+' '.join(map(str,q[i])) for i in ids]+['endloop','endfacet']
 text+=['endsolid solids'];(c/'constant/triSurface/solids.stl').write_text('\n'.join(text))
 run(['blockMesh'],c);run(['snappyHexMesh','-overwrite'],c)
 audit(kind,c,heater)
 run(['checkMesh','-allGeometry','-allTopology'],c);shutil.copy(c/'log.checkMesh',c/'log.checkMesh.extended');run(['checkMesh'],c,'standard check '+kind);assert 'Mesh OK.' in (c/'log.checkMesh').read_text()

def audit(kind,c,heater):
 m=c/'constant/polyMesh'
 def body(n):
  s=(m/n).read_text();s=s[s.index('}',s.index('FoamFile'))+1:];return s[s.index('(')+1:s.rindex(')')]
 pts=np.array([np.fromstring(x,sep=' ') for x in re.findall(r'\(([^()]+)\)',body('points'))]);faces=[np.fromstring(x,sep=' ',dtype=int) for x in re.findall(r'\d+\s*\(([^()]*)\)',body('faces'))];owner=np.fromstring(body('owner'),sep=' ',dtype=int);nei=np.fromstring(body('neighbour'),sep=' ',dtype=int);ni=len(nei)
 fc=np.array([pts[f].mean(axis=0) for f in faces]);sf=np.array([np.cross(pts[f],np.roll(pts[f],-1,axis=0)).sum(axis=0)/2 for f in faces]);areas=np.linalg.norm(sf,axis=1)
 names=['heater','intake','windows','doors','frontGap','walls','floor','ceiling','sofa','table','counter'];patches={n:[] for n in names}
 for i in range(ni,len(faces)):
  x,y,z=fc[i];n=None;eq=lambda a,b:abs(a-b)<1e-6
  if eq(y,0):n='floor'
  elif eq(y,2.4):n='ceiling'
  elif eq(x,0) or eq(x,12) or eq(z,0) or eq(z,7):
   n='walls'
   if eq(x,0) and 1.6<z<5.4 and .8<y<2.2:n='windows'
   if (eq(z,0) and (2<x<4 or 8<x<10) or eq(z,7) and (2<x<4 or 8<x<9.2)) and 1<y<2.2:n='windows'
   if eq(z,0) and 6.6<x<7.6 and .1<y<2 or eq(x,12) and 6.2<z<7 and 0<y<2:n='doors'
   if eq(z,0) and 6.6<x<7.6 and y<.1:n='frontGap'
  elif 1.99<x<3.01 and 2.39<z<4.61:n='sofa'
  elif 7.99<x<9.41 and 2.99<z<4.01:n='table'
  elif x>11.39:n='counter'
  else:
   n='heater'
   if eq(x,heater[0]) and 3.4<z<3.6 and .4<y<.6:n='intake'
  patches[n].append(i)
 idx=list(range(ni));out=[];start=ni;report={}
 expected={'heater':7.6 if kind=='masonry' else 2.,'intake':.04,'windows':13.96,'doors':3.5,'frontGap':.1,'floor':84-(.8 if kind=='masonry' else .24)-2.2-3,'ceiling':84,'sofa':5.88,'table':3.84,'counter':12.56}
 # sofa union exposed: seat top1.76 + back top .44 + front .88 + back1.76 + ends .96 =5.8; calculated analytically below
 expected['sofa']=6.68
 expected['table']=2*1.4+2*.2*(1.4+1) #3.76
 expected['counter']=.6*5+5*.8+2*.6*.8 #7.96 (back at exterior removed)
 # exterior walls after counter removes4 m2
 expected['walls']=2*(12+7)*2.4-13.96-3.5-.1-4
 for n,ids in patches.items():
  aa=areas[ids];report[n]=dict(faces=len(ids),area_m2=float(aa.sum()),expected_m2=expected[n],cell_face_sizes_m=sorted(set(np.round(np.sqrt(aa),7))))
  out.append(f'{n}\n{{\n type '+('patch' if n in ['intake','frontGap'] else 'wall')+f';\n nFaces {len(ids)};\n startFace {start};\n}}\n');idx+=ids;start+=len(ids)
 (m/'faces').write_text(hdr('faces','faceList')+str(len(idx))+'\n(\n'+'\n'.join(str(len(faces[i]))+'('+' '.join(map(str,faces[i]))+')' for i in idx)+'\n)\n');(m/'owner').write_text(hdr('owner','labelList')+str(len(idx))+'\n(\n'+'\n'.join(map(str,owner[idx]))+'\n)\n');(m/'boundary').write_text(hdr('boundary','polyBoundaryMesh')+str(len(out))+'\n(\n'+''.join(out)+')\n')
 N=max(owner.max(),nei.max())+1;lo=np.full((N,3),np.inf);hi=-lo.copy()
 for j,i in enumerate(idx):
  a=pts[faces[i]].min(axis=0);b=pts[faces[i]].max(axis=0);o=owner[i];lo[o]=np.minimum(lo[o],a);hi[o]=np.maximum(hi[o],b)
  if j<ni:o=nei[j];lo[o]=np.minimum(lo[o],a);hi[o]=np.maximum(hi[o],b)
 C=(lo+hi)/2;size=hi-lo;V=np.zeros(N);v=(sf*fc).sum(axis=1)/3;np.add.at(V,owner,v);np.add.at(V,nei,-v[:ni]);assert np.allclose(V,np.prod(size,axis=1))
 np.savez_compressed(c/'mesh.npz',C=C,V=V,size=size,face_centres=fc[idx],Sf=sf[idx],owner=owner[idx],neighbour=nei)
 (c/'mesh.json').write_text(json.dumps(dict(cells=int(N),volume_m3=float(V.sum()),patches=report),indent=2))
 print(kind,N,V.sum(),json.dumps(report,indent=2),flush=True)
 for n,p in report.items():assert abs(p['area_m2']/p['expected_m2']-1)<.01,(n,p)
if __name__=='__main__':
 kind,c=sys.argv[1],sys.argv[2]
 if kind not in ('masonry','stove'):sys.exit('usage: make_mesh.py masonry|stove MESHDIR')
 mesh(kind,c)
