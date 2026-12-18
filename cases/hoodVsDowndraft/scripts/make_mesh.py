#!/usr/bin/env python3
"""Write one run's mesh straight as polyMesh, on the tensor grid of scripts/design.json.

    python3 scripts/make_mesh.py hood|downdraft runs/<run>

Writes <case>/constant/polyMesh/{points,faces,owner,neighbour,boundary,cellZones} and <case>/grid.npz (cell and face
centres and the masks that scripts/make_case.py and scripts/extract_results.py use), and prints the counts.

This is the study's mesh script (build_mesh_v2.py) with its grid, masks, face ordering and number formats unchanged,
without the pictures it drew and with its paths made arguments. Every cell of the grid whose centre lies outside the
solids is a hexahedron of air; a face between air and a solid, or on the room's outer box, is a boundary face:

  extract    hood: the top of the canopy's filter, z 1.775, |x| < 0.425, |y| < 0.275 (748 faces)
             downdraft: the floor of the vent's shaft, z 0.732247, |x|, |y| < 0.075 (36 faces)
  makeup     the low opening in the wall opposite the cook, y 2.6, |x| < 0.9, z < 0.2 (100 faces)
  roomWalls  the rest of the room's outer box
  solids     the island, the pan, the cook, and in hood the canopy's walls and its chimney

cellZones: panSource (the 88 cells of the 25 mm layer over the pan, z 0.95-0.975, where heat and smoke are released)
and filter (hood: the canopy's 1,496 cells z 1.725-1.775 inside its walls; downdraft: the 144 cells of the shaft).
"""
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
if len(sys.argv) != 3 or sys.argv[1] not in ('hood', 'downdraft'):
    sys.exit('usage: make_mesh.py hood|downdraft <case>')
run, case = sys.argv[1], Path(sys.argv[2])
D = json.load(open(HERE / 'design.json'))

L = [np.array(D['grid_' + a]['lines']) for a in 'xyz']; C = [(a[1:] + a[:-1]) / 2 for a in L]; N = tuple(len(a) for a in C)
X, Y, Z = np.meshgrid(*C, indexing='ij'); V = np.diff(L[0])[:, None, None] * np.diff(L[1])[None, :, None] * np.diff(L[2])[None, None, :]
def box(b): return (X > b['x'][0]) & (X < b['x'][1]) & (Y > b['y'][0]) & (Y < b['y'][1]) & (Z > b['z'][0]) & (Z < b['z'][1])
H = D['hood']; inner = dict(x=[H['x'][0] + H['wall'], H['x'][1] - H['wall']], y=[H['y'][0] + H['wall'], H['y'][1] - H['wall']], z=[H['z'][0], H['z'][1] - H['wall']])
panxy = (X - D['pan']['c'][0]) ** 2 + (Y - D['pan']['c'][1]) ** 2 < (D['pan']['d'] / 2) ** 2
base = box(D['island']) | box(D['torso']) | box(D['head']) | (panxy & (Z > .9) & (Z < .95))
br = ((X + .225) ** 2 + (Y + .55) ** 2 + (Z - 1.575) ** 2 < .3 ** 2) & (Y > -.55) & ~box(D['head']) & ~box(D['torso']) & ~box(H)
source = panxy & (Z > .95) & (Z < .975)
def header(cls, obj): return f'FoamFile\n{{\nversion 2.0;\nformat ascii;\nclass {cls};\nobject {obj};\n}}\n'
def write_list(p, cls, obj, a, fmt):
    with open(p, 'w') as f:
        f.write(header(cls, obj) + str(len(a)) + '\n(\n'); np.savetxt(f, a, fmt=fmt); f.write(')\n')
points = np.stack(np.meshgrid(*L, indexing='ij'), axis=-1).reshape(-1, 3)
pids = np.arange(len(points)).reshape(tuple(n + 1 for n in N))

solid = base.copy()
if run == 'hood': solid |= (box(H) & ~box(inner)) | box(dict(x=H['chimney_x'], y=H['chimney_y'], z=[1.8, 2.4]))
shaft = (abs(X) < .075) & (abs(Y) < .075) & (Z > D['vent_mesh']['outlet_z']) & (Z < .9)
if run == 'downdraft': solid[shaft] = False
filtermask = (box(inner) & (Z > D['filter_mesh']['filter_z'][0]) & (Z < D['filter_mesh']['filter_z'][1])) if run == 'hood' else shaft
air = ~solid; ids = np.full(N, -1, dtype=int); ids[air] = np.arange(air.sum())
mesh = case / 'constant/polyMesh'; mesh.mkdir(parents=True, exist_ok=True)
faceparts = []; owners = []; neighs = []; patchids = []; centres = []; areas = []
# positive outward normal faces; reverse when right-hand cell is owner
for axis in range(3):
    shape = list(N); shape[axis] += 1
    left = np.full(shape, -1); right = left.copy(); sl = [slice(None)] * 3; sl[axis] = slice(1, None); left[tuple(sl)] = ids; sl[axis] = slice(None, -1); right[tuple(sl)] = ids
    valid = (left >= 0) | (right >= 0); ijk = np.stack(np.where(valid), axis=1); ll = left[valid]; rr = right[valid]
    a = (axis + 1) % 3; b = (axis + 2) % 3
    offsets = np.zeros((4, 3), int); offsets[1, a] = 1; offsets[2, a] = 1; offsets[2, b] = 1; offsets[3, b] = 1
    vv = ijk[:, None, :] + offsets; faces = pids[vv[:, :, 0], vv[:, :, 1], vv[:, :, 2]]
    flip = (ll < 0) | ((rr >= 0) & (rr < ll)); faces[flip] = faces[flip][:, ::-1]
    own = np.where(flip, rr, ll); nei = np.where(flip, ll, rr); fc = points[faces].mean(axis=1)
    ar = np.diff(L[a])[ijk[:, a]] * np.diff(L[b])[ijk[:, b]]
    pp = np.full(len(faces), -1); boundary = nei < 0
    exterior = boundary & ((ijk[:, axis] == 0) | (ijk[:, axis] == N[axis])); pp[boundary] = 3; pp[exterior] = 2
    if axis == 1: pp[exterior & (abs(fc[:, 1] - 2.6) < 1e-8) & (abs(fc[:, 0]) < .9) & (fc[:, 2] < .2)] = 1
    if axis == 2:
        if run == 'hood': ex = boundary & (abs(fc[:, 2] - 1.775) < 1e-8) & (abs(fc[:, 0]) < .425) & (abs(fc[:, 1]) < .275)
        else: ex = boundary & (abs(fc[:, 2] - D['vent_mesh']['outlet_z']) < 1e-8) & (abs(fc[:, 0]) < .075) & (abs(fc[:, 1]) < .075)
        pp[ex] = 0
    faceparts.append(faces); owners.append(own); neighs.append(nei); patchids.append(pp); centres.append(fc); areas.append(ar)
faces = np.concatenate(faceparts); own = np.concatenate(owners); nei = np.concatenate(neighs); pp = np.concatenate(patchids); fc = np.concatenate(centres); ar = np.concatenate(areas)
ii = np.where(nei >= 0)[0]; ii = ii[np.lexsort((nei[ii], own[ii]))]      # internal faces in upper-triangular order
idx = np.concatenate([ii] + [np.where(pp == i)[0] for i in range(4)])
# only used vertices, remap
used, inv = np.unique(faces[idx], return_inverse=True); faces = inv.reshape(-1, 4); own = own[idx]; nei = nei[idx]; fc = fc[idx]; ar = ar[idx]; pp = pp[idx]
write_list(mesh / 'points', 'vectorField', 'points', points[used], '(%.9g %.9g %.9g)')
write_list(mesh / 'faces', 'faceList', 'faces', faces, '4(%d %d %d %d)')
write_list(mesh / 'owner', 'labelList', 'owner', own, '%d'); write_list(mesh / 'neighbour', 'labelList', 'neighbour', nei[nei >= 0], '%d')
start = int((nei >= 0).sum()); table = {}
with open(mesh / 'boundary', 'w') as f:
    f.write(header('polyBoundaryMesh', 'boundary') + '4\n(\n')
    for i, name in enumerate(['extract', 'makeup', 'roomWalls', 'solids']):
        count = int((pp == i).sum()); typ = 'patch' if i < 2 else 'wall'; f.write(f'{name}\n{{\ntype {typ};\nnFaces {count};\nstartFace {start};\n}}\n'); start += count; table[name] = dict(faces=count, area=float(ar[pp == i].sum()))
    f.write(')\n')
srcids = ids[source]
with open(mesh / 'cellZones', 'w') as f:
    f.write(header('regIOobject', 'cellZones') + '2\n(\n')
    for zn, zi in [('panSource', srcids), ('filter', ids[filtermask])]:
        f.write(zn + '\n{\ntype cellZone;\ncellLabels List<label>\n' + str(len(zi)) + '\n(\n' + '\n'.join(map(str, zi)) + '\n);\n}\n')
    f.write(')\n')
np.savez_compressed(case / 'grid.npz', air=air, ids=ids, source=source, breathing=br, shaft=shaft if run == 'downdraft' else np.zeros(N, bool), filter=filtermask, canopy=box(inner) & air, x=L[0], y=L[1], z=L[2], centres=np.stack([X[air], Y[air], Z[air]], axis=1), volumes=V[air], face_centres=fc, patch_ids=pp)
info = dict(cells=int(air.sum()), expected=D['cells'][run], volume=float(V[air].sum()), filter_cells=int(filtermask.sum()), filter_volume=float(V[filtermask].sum()), source_cells=len(srcids), source_volume=float(V[source].sum()), breathing_cells=int((br & air).sum()), breathing_volume=float(V[br & air].sum()), patches=table)
assert info['filter_cells'] == (1496 if run == 'hood' else 144); assert info['cells'] == info['expected']; assert len(srcids) == 88; assert info['breathing_cells'] == 2790
assert table['extract']['faces'] == D['filter_mesh' if run == 'hood' else 'vent_mesh']['faces']
json.dump(info, open(case / 'mesh_metrics.json', 'w'), indent=2); print(run, info, flush=True)
