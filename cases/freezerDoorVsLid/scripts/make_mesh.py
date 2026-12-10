#!/usr/bin/env python3
"""The kitchen's 2-D section for one run: an orthogonal Cartesian grid one cell (0.01 m) deep, with the
freezer's solid parts taken out, written directly as a polyMesh; the t = 0 fields; and mesh_info.json.

    make_mesh.py upright|chest <case dir>

This is the study's mesh and field writer (build.py), its grid, solids, patches and fields unchanged; it no
longer writes the geometry outline (geometry.vtp, which needed pyvista) or the cell-centre arrays the study
used for its pictures. Both runs share the same x and y lines, 5-8 mm up to x 2.2 m and y 1.85 m and up to
25 mm beyond, broken at every edge of the cabinets, food, door leaf and lid.

x runs from the kitchen's back wall into the room, y up from the floor; metres.
"""
import json
import sys
from pathlib import Path

import numpy as np


def header(obj, cls):
    return f'FoamFile\n{{ version 2.0; format ascii; class {cls}; object {obj}; }}\n'


def grid(breaks):
    out = []
    for a, b, h in zip(breaks[:-1], breaks[1:], [.008 if b <= 2.20001 else .025 for b in breaks[1:]]):
        out.extend(np.linspace(a, b, int(np.ceil((b - a) / h)) + 1)[:-1])
    return np.array(out + [breaks[-1]])


x = grid(sorted(set([0, .05, .10, .11, .16, .41, .54, .64, .70, .79, .85, 1, 2.2, 4])))
yb = sorted(set([0, .10, .16, .27, .28, .45, .57, .74, .83, .86, .89, 1.03, 1.15, 1.32, 1.44, 1.64, 1.70, 1.72,
                 1.85, 2.4]))
y = []
for a, b in zip(yb[:-1], yb[1:]):
    y.extend(np.linspace(a, b, int(np.ceil((b - a) / (.008 if b <= 1.85 else .025))) + 1)[:-1])
y = np.array(y + [2.4])
nx = len(x)
ny = len(y)

# Solid in the section (x0, x1, y0, y1). Upright: the back wall, the base (with the compressor), the top wall and
# five food blocks; its wire shelves are open in 3-D and are not obstacles. Chest: its two end walls and a layer
# of food across the floor of the tub. The door leaf and the lid are air cells carrying a drag (constant/fvOptions).
SOLIDS = {
    'upright': [(.05, .11, 0, 1.72), (.11, .64, 0, .16), (.11, .64, 1.64, 1.72)]
               + [(.11, .41, a, a + .12) for a in [.16, .45, .74, 1.03, 1.32]],
    'chest': [(.10, .16, 0, .83), (.79, .85, 0, .83), (.16, .79, 0, .27)],
}


def build(kind, case):
    pm = case / 'constant/polyMesh'
    pm.mkdir(parents=True, exist_ok=True)
    (case / '0').mkdir(exist_ok=True)
    solids = SOLIDS[kind]

    def inside(X, Y, r):
        return r[0] < X < r[1] and r[2] < Y < r[3]

    ids = {}
    centers = []
    areas = []
    for j in range(ny - 1):
        for i in range(nx - 1):
            X = (x[i] + x[i + 1]) / 2
            Y = (y[j] + y[j + 1]) / 2
            if any(inside(X, Y, r) for r in solids):
                continue
            ids[i, j] = len(ids)
            centers.append((X, Y, .005))
            areas.append((x[i + 1] - x[i]) * (y[j + 1] - y[j]))
    pts = {}
    points = []

    def pt(i, j, k):
        key = (i, j, k)
        if key not in pts:
            pts[key] = len(pts)
            points.append((x[i], y[j], k * .01))
        return pts[key]

    internal = []
    patches = {k: [] for k in ['room', 'outer', 'liner', 'food', 'frontAndBack']}

    def patch(i, j, di, dj):
        # room: the kitchen's walls, floor and ceiling; liner and food: held at -18 C; outer: the cabinet's outside
        I = i + di
        J = j + dj
        if I < 0 or J < 0 or I >= nx - 1 or J >= ny - 1:
            return 'room'
        X = x[i] if di < 0 else x[i + 1] if di > 0 else (x[i] + x[i + 1]) / 2
        Y = y[j] if dj < 0 else y[j + 1] if dj > 0 else (y[j] + y[j + 1]) / 2
        eps = 1e-7
        if kind == 'upright':
            if .11 - eps <= X <= .41 + eps and any(a - eps <= Y <= a + .12 + eps for a in [.16, .45, .74, 1.03, 1.32]):
                return 'food'
            if (.11 - eps <= X <= .64 + eps and (abs(Y - .16) < eps or abs(Y - 1.64) < eps)) \
                    or (abs(X - .11) < eps and .16 < Y < 1.64):
                return 'liner'
        else:
            if abs(Y - .27) < eps and .16 - eps <= X <= .79 + eps:
                return 'food'
            if (abs(X - .16) < eps or abs(X - .79) < eps) and .27 < Y < .83:
                return 'liner'
        return 'outer'

    for (i, j), c in ids.items():
        a, b, d, e = [pt(i, j, 0), pt(i + 1, j, 0), pt(i + 1, j + 1, 0), pt(i, j + 1, 0)]
        A, B, D, E = [pt(i, j, 1), pt(i + 1, j, 1), pt(i + 1, j + 1, 1), pt(i, j + 1, 1)]
        for di, dj, f in [(-1, 0, [a, A, E, e]), (1, 0, [b, d, D, B]), (0, -1, [a, b, B, A]), (0, 1, [e, E, D, d])]:
            n = ids.get((i + di, j + dj))
            if n is not None:
                if c < n:
                    internal.append((f, c, n))
            else:
                patches[patch(i, j, di, dj)].append((f, c))
        patches['frontAndBack'].extend([([a, e, d, b], c), ([A, B, D, E], c)])
    faces = [a for a, b, c in internal]
    owner = [b for a, b, c in internal]
    nei = [c for a, b, c in internal]
    bounds = []
    for name, fs in patches.items():
        bounds.append((name, len(fs), len(faces)))
        faces.extend(a for a, b in fs)
        owner.extend(b for a, b in fs)

    def lst(name, cls, items):
        (pm / name).write_text(header(name, cls) + str(len(items)) + '\n(\n' + '\n'.join(items) + '\n)\n')

    lst('points', 'vectorField', ['(%g %g %g)' % p for p in points])
    lst('faces', 'faceList', ['4(' + ' '.join(map(str, f)) + ')' for f in faces])
    lst('owner', 'labelList', list(map(str, owner)))
    lst('neighbour', 'labelList', list(map(str, nei)))
    (pm / 'boundary').write_text(header('boundary', 'polyBoundaryMesh') + str(len(bounds)) + '\n(\n' + ''.join(
        f'{n}\n{{ type {"empty" if n == "frontAndBack" else "wall"}; nFaces {num}; startFace {start}; }}\n'
        for n, num, start in bounds) + ')\n')
    for n in ['cellZones', 'faceZones', 'pointZones']:
        lst(n, 'regIOobject', [])

    C = np.array(centers)
    area = np.array(areas)
    # the cabinet's air (cold_left and the tracer are counted over it) and the shut door leaf or lid
    cab = ((C[:, 0] > .11) & (C[:, 0] < .64) & (C[:, 1] > .16) & (C[:, 1] < 1.64)) if kind == 'upright' \
        else ((C[:, 0] > .16) & (C[:, 0] < .79) & (C[:, 1] > .27) & (C[:, 1] < .83))
    leaf = ((C[:, 0] >= .64) & (C[:, 0] < .70) & (C[:, 1] > .10) & (C[:, 1] < 1.70)) if kind == 'upright' \
        else ((C[:, 0] > .10) & (C[:, 0] < .85) & (C[:, 1] > .83) & (C[:, 1] < .89))

    def field(name, dim, val, bc):
        vector = name == 'U'
        cls = 'volVectorField' if vector else 'volScalarField'
        v = ('uniform ' + val + ';') if isinstance(val, str) \
            else ('nonuniform List<scalar>\n' + str(len(val)) + '\n(\n' + '\n'.join(map(str, val)) + '\n);')
        txt = header(name, cls) + f'dimensions {dim};\ninternalField ' + v + '\nboundaryField\n{\n'
        for n in patches:
            txt += n + '\n{ ' + ('type empty;' if n == 'frontAndBack' else bc(n)) + ' }\n'
        (case / '0' / name).write_text(txt + '}\n')

    field('U', '[0 1 -1 0 0 0 0]', '(0 0 0)', lambda n: 'type fixedValue; value uniform (0 0 0);')
    # the cabinet's air and the shut leaf or lid at -18 C, the kitchen at 21 C
    field('T', '[0 0 0 1 0 0 0]', np.where(cab | leaf, 255.15, 294.15),
          lambda n: 'type fixedValue; value uniform 255.15;' if n in ['liner', 'food'] else 'type zeroGradient;')
    # the passive tracer of the freezer's own air: 1 in the cabinet's air, 0 elsewhere (the leaf and lid too)
    field('fz', '[0 0 0 0 0 0 0]', cab.astype(float), lambda n: 'type zeroGradient;')
    field('p', '[1 -1 -2 0 0 0 0]', '101325', lambda n: 'type calculated; value uniform 101325;')
    field('p_rgh', '[1 -1 -2 0 0 0 0]', '101325', lambda n: 'type fixedFluxPressure; value uniform 101325;')
    for name, dim, v, bct in [('k', '[0 2 -2 0 0 0 0]', '1e-8', 'kqRWallFunction'),
                              ('omega', '[0 0 -1 0 0 0 0]', '1', 'omegaWallFunction'),
                              ('nut', '[0 2 -1 0 0 0 0]', '0', 'nutLowReWallFunction'),
                              ('alphat', '[1 -1 -1 0 0 0 0]', '0', 'compressible::alphatWallFunction')]:
        field(name, dim, v, lambda n, bct=bct, v=v: f'type {bct}; value uniform {v};')
    # the drag coefficient's field, recomputed every step by constant/fvOptions; written here as the shut leaf/lid
    field('dragMask', '[0 0 -1 0 0 0 0]', np.where(leaf, 1e6, 0), lambda n: 'type zeroGradient;')
    (case / (kind + '.foam')).touch()
    info = dict(cells=len(ids), cabinet_air_area_m2=float(area[cab].sum()), solids=solids, depth=.01,
                min_dx=float(np.diff(x).min()), max_dx=float(np.diff(x).max()), min_dy=float(np.diff(y).min()),
                max_dy=float(np.diff(y).max()))
    (case / 'mesh_info.json').write_text(json.dumps(info, indent=2))
    print(kind, info)


if __name__ == '__main__':
    if len(sys.argv) != 3 or sys.argv[1] not in SOLIDS:
        sys.exit('usage: make_mesh.py upright|chest <case dir>')
    build(sys.argv[1], Path(sys.argv[2]))
