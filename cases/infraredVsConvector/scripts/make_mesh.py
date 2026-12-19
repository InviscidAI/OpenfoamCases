#!/usr/bin/env python3
"""Write one run's mesh straight as polyMesh (no blockMesh): one 2-D tensor grid of the 4.8 x 2.4 m section, one cell
deep in z, with the heater's solid cells taken out.

    python3 scripts/make_mesh.py convector|panel runs/<run>

Writes <case>/constant/polyMesh/{points,faces,owner,neighbour,boundary,cellZones}, <case>/mesh.npz (cell centres and
volumes, read by make_case.py), <case>/mesh_geometry.json (each patch's faces, length and face sizes, checked against
the geometry) and <case>/grid.npz (the x and y grid lines).

This is the mesh part of the study's build script (build105.py, as it stood after its spacing correction of 18 Dec
2026), unchanged but for the arguments and the output paths. The grid is the same for both runs; the convector's solid
front sheet and lid, or the panel's 5 cm body, are the only difference. The strings and number formats are the study's.
"""
import json
import sys
from pathlib import Path

import numpy as np

if len(sys.argv) != 3 or sys.argv[1] not in ('convector', 'panel'):
    sys.exit('usage: make_mesh.py convector|panel <case>')
name, c = sys.argv[1], Path(sys.argv[2])


def H(obj, cls='dictionary'): return f'FoamFile\n{{ version 2.0; format ascii; class {cls}; object {obj}; }}\n'


def grid(edges, fun):
    """Grid lines through every edge, the spacing fun(q) or finer, neighbouring cells within 1.15 of each other."""
    seg = []
    for a, b in zip(edges[:-1], edges[1:]):
        q = np.linspace(a, b, 1001); den = 1 / fun(q); s = np.r_[0, np.cumsum((den[1:] + den[:-1]) / 2 * np.diff(q))]; n = int(np.ceil(s[-1] - 1e-8))
        if a == .90 and b == .95: n = int(np.floor(s[-1]))
        seg.append((q, s, n))
    for it in range(1000):
        parts = [np.interp(np.linspace(0, s[-1], n + 1), s, q) for q, s, n in seg]; changed = False
        for k in range(len(parts) - 1):
            a = parts[k][-1] - parts[k][-2]; b = parts[k + 1][1] - parts[k + 1][0]
            if max(a / b, b / a) > 1.15 + 1e-8:
                j = k if a > b else k + 1; q, s, n = seg[j]; seg[j] = (q, s, n + 1); changed = True; break
        if not changed: break
    return np.concatenate([p[:-1] for p in parts] + [[edges[-1]]])


# 10 mm at the heaters, 15 mm normal to the inner wall, the floor, the glass and the ceiling, 25 mm elsewhere
x = grid([0, .01, .05, .088, .098, .108, .25, .31, 4.74, 4.8], lambda q: np.interp(q, [0, .25, .5, 4.5, 4.74, 4.8], [.01, .01, .025, .025, .015, .015]))
y = grid([0, .06, .10, .15, .20, .30, .53, .57, .58, .80, .90, .95, 2.10, 2.34, 2.4], lambda q: np.interp(q, [0, .06, .1, .9, .95, 2.1, 2.2, 2.24, 2.34, 2.4], [.015, .012, .01, .01, .015, .015, .025, .025, .015, .015]))
c.mkdir(parents=True, exist_ok=True)
np.savez(c / 'grid.npz', x=x, y=y)

(c / 'constant/polyMesh').mkdir(parents=True, exist_ok=True)
nx, ny = len(x) - 1, len(y) - 1; cells = {}; cent = []; vol = []
for j in range(ny):
    for i in range(nx):
        a, b = (x[i] + x[i + 1]) / 2, (y[j] + y[j + 1]) / 2
        # the convector's front sheet (x .098-.108, y .15-.53) and lid (y .57-.58); the panel's body (x 0-.05, y .2-.8)
        remove = (.098 < a < .108 and .15 < b < .53) or (0 < a < .108 and .57 < b < .58) if name == 'convector' else (0 < a < .05 and .2 < b < .8)
        if not remove: cells[i, j] = len(cent); cent.append((a, b, .5)); vol.append((x[i + 1] - x[i]) * (y[j + 1] - y[j]))


def p(i, j, k): return k * (nx + 1) * (ny + 1) + j * (nx + 1) + i


pts = [(a, b, k) for k in [0, 1] for b in y for a in x]
internal = []; patches = {n: [] for n in ['glass', 'outsideWall', 'floor', 'ceiling', 'innerWall'] + (['convFront', 'convCasing'] if name == 'convector' else ['panelFace', 'panelEdge']) + ['frontAndBack']}


def patch(i, j, side):
    if side == 'front' or side == 'back': return 'frontAndBack'
    if side == 'left' and i == 0:
        mid = (y[j] + y[j + 1]) / 2
        if name == 'convector' and .15 < mid < .57: return 'convCasing'
        return 'glass' if .95 < mid < 2.1 else 'outsideWall'
    if side == 'right' and i == nx - 1: return 'innerWall'
    if side == 'bottom' and j == 0: return 'floor'
    if side == 'top' and j == ny - 1: return 'ceiling'
    if name == 'panel': return 'panelFace' if side == 'left' else 'panelEdge'
    return 'convFront' if side == 'left' and abs(x[i] - .108) < 1e-9 and .15 < (y[j] + y[j + 1]) / 2 < .53 else 'convCasing'


for (i, j), o in cells.items():
    faces = [('left', (i - 1, j), [p(i, j, 0), p(i, j, 1), p(i, j + 1, 1), p(i, j + 1, 0)]), ('right', (i + 1, j), [p(i + 1, j, 0), p(i + 1, j + 1, 0), p(i + 1, j + 1, 1), p(i + 1, j, 1)]),
             ('bottom', (i, j - 1), [p(i, j, 0), p(i + 1, j, 0), p(i + 1, j, 1), p(i, j, 1)]), ('top', (i, j + 1), [p(i, j + 1, 0), p(i, j + 1, 1), p(i + 1, j + 1, 1), p(i + 1, j + 1, 0)]),
             ('front', None, [p(i, j, 0), p(i, j + 1, 0), p(i + 1, j + 1, 0), p(i + 1, j, 0)]), ('back', None, [p(i, j, 1), p(i + 1, j, 1), p(i + 1, j + 1, 1), p(i, j + 1, 1)])]
    for side, ij, f in faces:
        n = cells.get(ij, -1)
        if n >= 0:
            if o < n: internal.append((f, o, n))
        else: patches[patch(i, j, side)].append((f, o, -1))
allf = internal + [f for fs in patches.values() for f in fs]; used = sorted(set(v for f, o, n in allf for v in f)); mp = {p: i for i, p in enumerate(used)}; pts = np.array(pts)[used]
pm = c / 'constant/polyMesh'


def lst(obj, cls, rows): (pm / obj).write_text(H(obj, cls) + str(len(rows)) + '\n(\n' + '\n'.join(rows) + '\n)\n')


lst('points', 'vectorField', ['(' + ' '.join(map(str, p)) + ')' for p in pts]); lst('faces', 'faceList', ['4(' + ' '.join(str(mp[v]) for v in f) + ')' for f, o, n in allf]); lst('owner', 'labelList', [str(o) for f, o, n in allf]); lst('neighbour', 'labelList', [str(n) for f, o, n in internal])
start = len(internal); bd = H('boundary', 'polyBoundaryMesh') + str(len(patches)) + '\n(\n'; table = {}
for pn, fs in patches.items():
    bd += f'{pn}\n{{ type ' + ('empty' if pn == 'frontAndBack' else 'wall') + f'; nFaces {len(fs)}; startFace {start}; }}\n'; start += len(fs)
    dims = []; area = 0
    for f, o, n in fs:
        pp = pts[[mp[v] for v in f]]; ext = np.ptp(pp, axis=0); area += np.linalg.norm(np.cross(pp[1] - pp[0], pp[2] - pp[0]))
        dims.append(ext.tolist())
    table[pn] = {'faces': len(fs), 'area_m2': area, 'face_extents_min_m': np.min(dims, axis=0).tolist(), 'face_extents_max_m': np.max(dims, axis=0).tolist()}
(pm / 'boundary').write_text(bd + ')\n'); cent = np.array(cent); vol = np.array(vol)
# the convector's element: a porous zone x .01-.088, y .20-.30 inside the channel (heat source and fin resistance)
zone = np.flatnonzero((cent[:, 0] > .01) & (cent[:, 0] < .088) & (cent[:, 1] > .2) & (cent[:, 1] < .3)) if name == 'convector' else []
(pm / 'cellZones').write_text(H('cellZones', 'regIOobject') + ('1\n(\nelement\n{ type cellZone; cellLabels List<label>\n' + str(len(zone)) + '\n(\n' + '\n'.join(map(str, zone)) + '\n); }\n)\n' if len(zone) else '0\n(\n)\n'))
np.savez(c / 'mesh.npz', centres=cent, volumes=vol)
expected = {'glass': 1.15, 'outsideWall': 1.25 - (.43 if name == 'convector' else .6), 'floor': 4.8, 'ceiling': 4.8, 'innerWall': 2.4}
expected.update({'convFront': .38, 'convCasing': .38 + .01 + .108 + .108 + .01 + .01 + .42} if name == 'convector' else {'panelFace': .6, 'panelEdge': .1})
for pn, v in expected.items(): assert abs(table[pn]['area_m2'] / v - 1) < .01, (pn, table[pn], v)
table['cells'] = len(cent); table['expected_lengths_m'] = expected; table['dx_min_max_m'] = [float(np.diff(x).min()), float(np.diff(x).max())]; table['dy_min_max_m'] = [float(np.diff(y).min()), float(np.diff(y).max())]
(c / 'mesh_geometry.json').write_text(json.dumps(table, indent=2)); print(name, len(cent), table)
