#!/usr/bin/env python3
"""Build one heater's two-region mesh: the 1.10 x 1.80 m section as one blockMesh block of 12.5 mm cells, one cell
(1 m) deep, split by inputs/heater_geometry.json's gas rectangles into a gas and a masonry region, with the grate, the
two exits, the radiation zones, the fire zone and the 25 mm firebox lining as zones; then checkMesh.

    python3 scripts/make_mesh.py contraflow|bell CASEDIR

This is the study's mesh builder for the 12.5 mm meshes the runs used, with its time ledger and the 25 mm meshes
(used only in the study's tests) left out and the logs named log.<utility>[.<region>]. What it writes into
CASEDIR's constant/, 0/ and system/ is unchanged.
"""
import json,pathlib,subprocess,sys
R=pathlib.Path(__file__).resolve().parents[1]
G=json.loads((R/'inputs/heater_geometry.json').read_text())
def header(obj,cls='dictionary'):
 return f'FoamFile\n{{\n version 2.0;\n format ascii;\n class {cls};\n object {obj};\n}}\n'
def put(case,path,text):
 p=case/path;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(header(p.name)+text)
def run(c,args):
 p=subprocess.run(args,cwd=c,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True)
 (c/('log.'+'.'.join([args[0]]+[a for a in args[1:] if not a.startswith('-')][:1]))).write_text(p.stdout)
 if p.returncode:raise RuntimeError(' '.join(args)+' failed:\n'+p.stdout[-6000:])
 return p.stdout
def box(r,pad=1e-7):
 a,b,c,d=r;return f'({a-pad} {c-pad} -0.01) ({b+pad} {d+pad} 1.01)'
def acts_zone(name,rects):
 s=''
 for j,r in enumerate(rects):s+=f'{{ name {name}; type cellSet; action {"new" if j==0 else "add"}; source boxToCell; box {box(r)}; }}\n'
 return s+f'{{name {name}; type cellZoneSet; action new; source setToCellZone; set {name};}}\n'

def mesh(heater,c,spacing=.0125):
 h=G['heaters'][heater];c=pathlib.Path(c);c.mkdir(parents=True,exist_ok=True)
 put(c,pathlib.Path('system/controlDict'),'application chtMultiRegionFoam; startFrom startTime; startTime 0; stopAt endTime; endTime 3600; deltaT .001; writeControl timeStep; writeInterval 1;')
 put(c,pathlib.Path('system/fvSchemes'),'ddtSchemes {default Euler;} gradSchemes {default Gauss linear;} divSchemes {default none;} laplacianSchemes {default Gauss linear corrected;} interpolationSchemes {default linear;} snGradSchemes {default corrected;}')
 put(c,pathlib.Path('system/fvSolution'),'solvers {}')
 verts=[(0,0,0),(1.1,0,0),(1.1,1.8,0),(0,1.8,0),(0,0,1),(1.1,0,1),(1.1,1.8,1),(0,1.8,1)]
 v='\n'.join('(%g %g %g)'%q for q in verts)
 put(c,pathlib.Path('system/blockMeshDict'),f'convertToMeters 1;\nvertices\n(\n{v}\n);\nblocks\n(\nhex (0 1 2 3 4 5 6 7) ({round(1.1/spacing)} {round(1.8/spacing)} 1) simpleGrading (1 1 1)\n);\nedges ();\nboundary\n(\nouter {{type wall; faces ((0 4 7 3) (1 2 6 5) (3 7 6 2));}}\nfloor {{type wall; faces ((0 1 5 4));}}\nfrontBack {{type empty; faces ((0 3 2 1) (4 5 6 7));}}\n);\n')
 run(c,['blockMesh'])
 actions=acts_zone('gas',list(h['gas'].values()))
 actions+=' {name masonry; type cellSet; action new; source cellToCell; set gas;}\n{name masonry; type cellSet; action invert;}\n{name masonry; type cellZoneSet; action new; source setToCellZone; set masonry;}\n'
 put(c,pathlib.Path('system/topoSetDict'),'actions (\n'+actions+');\n');run(c,['topoSet']);run(c,['splitMeshRegions','-cellZones','-overwrite'])
 segs={'grate':h['inlet']['grate'],'exit_left':h['outlet']['to_chimney_left'],'exit_right':h['outlet']['to_chimney_right']}
 for region,other in [('gas','masonry'),('masonry','gas')]:
  actions='';patches=''
  for name,r in segs.items():
   actions+=f'{{name {name}; type faceSet; action new; source patchToFace; patches ({region}_to_{other});}}\n{{name {name}; type faceSet; action subset; source boxToFace; box {box(r)};}}\n'
   patches+=f'{{name {name if region=="gas" else name+"_seal"}; patchInfo {{type {"patch" if region=="gas" else "wall"};}} constructFrom set; set {name};}}\n'
  put(c,pathlib.Path('system')/region/'topoSetDict','actions (\n'+actions+');');run(c,['topoSet','-region',region])
  put(c,pathlib.Path('system')/region/'createPatchDict','pointSync false;\npatches (\n'+patches+');');run(c,['createPatch','-region',region,'-overwrite'])
 # Grey-gas absorption coefficients (1/m), one per gas space, from Hottel's mean beam length (see the README).
 rz={'rad_firebox':(['firebox','gas_slot'],.29)}
 if heater=='contraflow':rz.update(rad_upper=(['upper_chamber'],.27),rad_channels=(['crossover_left','crossover_right','channel_left','channel_right'],.35))
 else:rz.update(rad_top=(['bell_top'],.21),rad_sides=(['bell_side_left','bell_side_right'],.39))
 actions=''.join(acts_zone(n,[h['gas'][k] for k in keys]) for n,(keys,a) in rz.items())+acts_zone('fire_zone',[h['fire_zone']])
 put(c,pathlib.Path('system/gas/topoSetDict'),'actions (\n'+actions+');');run(c,['topoSet','-region','gas'])
 # The lining is 25 mm into the four own firebox faces, excluding the slot opening.
 a,b,y0,y1=h['gas']['firebox'];w=.025
 lining=[[a-w,a,y0,y1],[b,b+w,y0,y1],[a,b,y0-w,y0],[a,.5,y1,y1+w],[.6,b,y1,y1+w]]
 put(c,pathlib.Path('system/masonry/topoSetDict'),'actions (\n'+acts_zone('lining',lining)+');');run(c,['topoSet','-region','masonry'])
 put(c,pathlib.Path('constant/regionProperties'),'regions (fluid (gas) solid (masonry));')
 out=run(c,['checkMesh','-allRegions','-allTopology','-allGeometry'])
 for stale in c.glob('0/*/cellToRegion'):stale.unlink()
 (c/'mesh_spec.json').write_text(json.dumps(dict(heater=heater,spacing_m=spacing,geometry=h,radiation_zones=rz,lining_rectangles=lining),indent=2))
 print(c,'mesh OK' if out.count('Mesh OK')>=2 else 'checkMesh: see log.checkMesh')

if __name__=='__main__':
 if len(sys.argv)!=3 or sys.argv[1] not in G['heaters']:sys.exit(__doc__)
 mesh(sys.argv[1],sys.argv[2])
