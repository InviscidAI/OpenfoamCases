"""Build the pickup's mesh and its three window variants, in runs/mesh/.

    python3 scripts/build.py

A background of 0.32 m cubes over the domain (blockMesh, x -4.48 to 15.36, y -3.84 to 3.84, z 0
to 4.48 m), refined by one serial castellated snappyHexMesh: 0.16 m in a far box, 0.08 m near
the pickup, 0.04 m over the cab and round the hood, wheels and bed, and 0.02 m in a band round
each side's two windows. The pickup's solid cells (scripts/common.py, by cell centre) are removed
with topoSet and subsetMesh, the cut faces sorted into patches with createPatch, the head boxes,
rows, cab and cab-with-reveals written as cell zones and the four windows as face zones on the
cab's side (|y| = 0.80, the inner face) and on the glass line (|y| = 1.00, the outer face), each
positive into the cab. This is runs/mesh/base/, every window open.

The variants: prerun/ with all four windows shut and driverWindow/ with the three others shut,
each window shut by createBaffles turning its outer face zone into a pair of walls (the glass),
and fourWindows/, base/ as it is. Every variant has the same cells in the same order, so a field
on one is a field on the others.

The order follows the solved case's: the first patch sorting left the 96 faces of the rear bench
that face into the rear windows' reveals (0.0384 m2) in bodyExterior; they were moved to seats by
a second createPatch on base/ and on the pre-run's mesh, after the pre-run's mesh had been made
and before any heated run. Doing it in that order puts every face where the solved meshes had it.
Writes results/mesh.json and runs/mesh/base/mesh_arrays.npz (cell centres and volumes, which
prepare.py reads).
"""
from common import *
MESH=ROOT/'mesh';base=MESH/'base'
write(base/'system/controlDict',header('controlDict')+'''application rhoPimpleFoam;
startFrom startTime; startTime 0; stopAt endTime; endTime 1; deltaT 1e-5;
writeControl timeStep; writeInterval 1; writeFormat ascii; writePrecision 12; writeCompression off; runTimeModifiable false;
''')
for f in ['fvSchemes','fvSolution']:write(base/'system'/f,(TEMPLATE/'system'/f).read_text())
write(base/'system/blockMeshDict',header('blockMeshDict')+'''scale 1;
vertices
(
(-4.48 -3.84 0)
(15.36 -3.84 0)
(15.36 3.84 0)
(-4.48 3.84 0)
(-4.48 -3.84 4.48)
(15.36 -3.84 4.48)
(15.36 3.84 4.48)
(-4.48 3.84 4.48)
);
blocks (hex (0 1 2 3 4 5 6 7) (62 24 14) simpleGrading (1 1 1));
edges ();
boundary
(
inlet {type patch; faces ((0 4 7 3));}
outlet {type patch; faces ((1 2 6 5));}
sides {type patch; faces ((0 1 5 4) (3 7 6 2));}
top {type patch; faces ((4 5 6 7));}
road {type wall; faces ((0 3 2 1));}
);
mergePatchPairs ();
''')
# name, box, refinement level over the 0.32 m background (1: 0.16 m ... 4: 0.02 m)
regions=[('far',(-1.92,-2.24,0),(10.24,2.24,3.20),1),('near',(-.64,-1.44,0),(7.04,1.44,2.40),2),('cab',(1.72,-1.12,.40),(4.20,1.12,2),3),('left',(2.36,-1.12,1.20),(4.04,-.72,1.84),4),('right',(2.36,.72,1.20),(4.04,1.12,1.84),4)]
# 4 cm boxes that put the hood's sides, the wheels and the bed on whole cells: 8 cm cells cannot
# place 5.88 or 0.92 exactly
regions += [('hoodLeft',(-.08,-1.12,.32),(1.80,-.88,1.36),3),('hoodRight',(-.08,.88,.32),(1.80,1.12,1.36),3),('bed',(4.16,-1.04,.88),(5.92,1.04,1.44),3),('frontWheels',(.48,-1.04,0),(1.36,1.04,.48),3),('rearWheels',(4.16,-1.04,0),(5.04,1.04,.48),3),('lowerRear',(5.76,-1.04,.40),(5.92,1.04,.96),3)]
vec=lambda a:'('+' '.join(map(str,a))+')'
write(base/'system/snappyHexMeshDict',header('snappyHexMeshDict')+'''castellatedMesh true; snap false; addLayers false;
geometry {
'''+''.join(f'{n} {{type searchableBox; min {vec(a)}; max {vec(b)};}}\n' for n,a,b,l in regions)+'''}
castellatedMeshControls {
maxLocalCells 2000000; maxGlobalCells 2000000; minRefinementCells 0; maxLoadUnbalance .1; nCellsBetweenLevels 2;
features (); refinementSurfaces {}; resolveFeatureAngle 30;
refinementRegions {
'''+''.join(f'{n} {{mode inside; levels ((1e15 {l}));}}\n' for n,a,b,l in regions)+'''}
locationInMesh (-4 0 3); allowFreeStandingZoneFaces true;
}
snapControls'''+QUALITY)
run('blockMesh',base);run('snappyHexMesh -overwrite',base)
_,_,_,_,_,_,C,V=readmesh(base)
print('background cells',len(C),flush=True)
ids=np.where(~solids(C))[0]
write(base/'system/topoSetDict',header('topoSetDict')+'actions\n(\n{name fluid; type cellSet; action new; source labelToCell; value\n'+listfoam(ids)+';}\n);\n')
run('topoSet',base);run('subsetMesh fluid -overwrite',base)
_,_,own,nei,cf,sf,C,V=readmesh(base)
print('fluid cells',len(C),flush=True)
faces=np.arange(len(nei),len(own));c=cf[faces];n=sf[faces]/np.linalg.norm(sf[faces],axis=1)[:,None]
# a point just across each wall face, inside the removed solid, says which solid it belongs to
across=c+n*.002
pn=np.full(len(faces),'bodyExterior',dtype=object)
inside=cabin(C[own[faces]])
pn[inside]='cabinInterior';pn[dash(across)]='dashboard'
# first pass: the bench faces facing into the window reveals (air outside |y| = 0.80) stay in
# bodyExterior here, and are moved to seats below, as in the solved case
pn[seats(across)&inside]='seats';pn[occupants(across)]='occupants'
for axis,val,name in [(0,-4.48,'inlet'),(0,15.36,'outlet'),(1,-3.84,'sides'),(1,3.84,'sides'),(2,4.48,'top'),(2,0,'road')]:pn[abs(c[:,axis]-val)<1e-7]=name
entries=[]
for p in ['inlet','outlet','sides','top','road','dashboard','seats','occupants','cabinInterior','bodyExterior']:
 setfile(base,p+'Faces',faces[pn==p]);entries.append('{name '+p+'; patchInfo {type '+('patch' if p in ['inlet','outlet','sides','top'] else 'wall')+';} constructFrom set; set '+p+'Faces;}')
write(base/'system/createPatchDict',header('createPatchDict')+'pointSync false; patches\n(\n'+'\n'.join(entries)+'\n);\n');run('createPatch -overwrite',base)
_,_,own,nei,cf,sf,C,V=readmesh(base)
zones={}
for j,(a,b) in enumerate(headboxes):zones['head'+str(j+1)]=np.where(box(C,(a,b,1.44),(a+.16,b+.20,1.64)))[0]
zones['row1']=np.concatenate([zones['head1'],zones['head2']]);zones['row2']=np.concatenate([zones['head3'],zones['head4']]);zones['heads']=np.concatenate([zones['row1'],zones['row2']]);zones['cabin']=np.where(cabin(C))[0];zones['cabinWithReveals']=np.where(hotmask(C))[0]
write(base/'constant/polyMesh/cellZones',header('cellZones','regIOobject')+str(len(zones))+'\n(\n'+''.join(n+'\n{type cellZone; cellLabels List<label>\n'+listfoam(ids)+';}\n' for n,ids in zones.items())+')\n')
fzones=[];areas={}
for n,y,a,b in openings:
 for suffix,Y in [('',y*.8),('Outer',y)]:
  ids=np.where((abs(cf[:len(nei),1]-Y)<1e-7)&box(cf[:len(nei)],(a,Y-1e-6,1.28),(b,Y+1e-6,1.76))&(abs(sf[:len(nei),1])>1e-8))[0]
  flip=(sf[ids,1]*(1 if y<0 else -1)<0).astype(int)
  areas[n+suffix]=float(np.linalg.norm(sf[ids],axis=1).sum())
  fzones.append(n+suffix+'\n{type faceZone; faceLabels List<label>\n'+listfoam(ids)+'; flipMap List<bool>\n'+listfoam(flip)+';}\n')
write(base/'constant/polyMesh/faceZones',header('faceZones','regIOobject')+str(len(fzones))+'\n(\n'+''.join(fzones)+')\n')
np.savez_compressed(base/'mesh_arrays.npz',C=C,V=V)

def variant(name,shut):
 """A copy of base/ with the named windows shut by baffles on their outer face zones."""
 case=MESH/name
 if case.exists():shutil.rmtree(case)
 shutil.copytree(base/'constant',case/'constant');shutil.copytree(base/'system',case/'system')
 if shut:
  text=header('createBafflesDict')+'internalFacesOnly true; baffles\n{\n'
  for n in shut:
   cap=n[0].upper()+n[1:];text+=n+' {type faceZone; zoneName '+n+'Outer; patches {master {name glass'+cap+'_master; type wall;} slave {name glass'+cap+'_slave; type wall;}}}\n'
  write(case/'system/createBafflesDict',text+'}\n');run('createBaffles -overwrite',case)
 run('checkMesh',case)
 return case
variant('prerun',[n for n,*_ in openings])

# the second pass: the bench faces facing into the reveals, moved from bodyExterior to seats
b=re.search(r'bodyExterior\s*\{([^{}]+)\}',(base/'constant/polyMesh/boundary').read_text())[1]
start=int(re.search(r'startFace\s+(\d+)',b)[1])
ids=np.arange(start,len(own));ac=cf[ids]+sf[ids]/np.linalg.norm(sf[ids],axis=1)[:,None]*.002
offsets=ids[seats(ac)&~cabin(C[own[ids]])]-start
bench=float(np.linalg.norm(sf[offsets+start],axis=1).sum())
print('bench faces moved to seats',len(offsets),'area',bench,flush=True)
for case in [base,MESH/'prerun']:
 b=re.search(r'bodyExterior\s*\{([^{}]+)\}',(case/'constant/polyMesh/boundary').read_text())[1]
 setfile(case,'exposedBenchFaces',int(re.search(r'startFace\s+(\d+)',b)[1])+offsets)
 write(case/'system/createPatchDict',header('createPatchDict')+'''pointSync false;
patches
(
{name seats; patchInfo {type wall; } constructFrom set; set exposedBenchFaces;}
);
''')
 run('createPatch -overwrite',case,'log.createPatch.bench')
 run('checkMesh',case)
run('checkMesh -allTopology -allGeometry',base,'log.checkMesh.extended')
variant('driverWindow',[n for n,*_ in openings if n!='frontLeft'])
variant('fourWindows',[])

_,_,own,nei,cf,sf,C,V=readmesh(base)
patches={}
for n,body in re.findall(r'(\w+)\s*\{([^{}]+)\}',(base/'constant/polyMesh/boundary').read_text()):
 if 'nFaces' not in body:continue
 s=int(re.search(r'startFace\s+(\d+)',body)[1]);nn=int(re.search(r'nFaces\s+(\d+)',body)[1]);patches[n]=float(np.linalg.norm(sf[s:s+nn],axis=1).sum())
audit=dict(cells=len(C),cabin_volume=float(V[zones['cabin']].sum()),cabin_with_reveals_volume=float(V[zones['cabinWithReveals']].sum()),patch_areas=patches,opening_areas=areas,
 zones={n:dict(cells=len(ids),volume=float(V[ids].sum())) for n,ids in zones.items()},bench_faces_moved_to_seats=dict(faces=len(offsets),area_m2=bench),
 frontal_area_m2=3.264,blockage=3.264/(7.68*4.48))
write(CASE/'results/mesh.json',json.dumps(audit,indent=2)+'\n');print(json.dumps(audit,indent=2),flush=True)
