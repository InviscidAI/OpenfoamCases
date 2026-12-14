#!/usr/bin/env python3
"""One run's mesh, written straight as an OpenFOAM polyMesh: a tensor grid of quads over the section with a body-fitted
gmsh patch round the window, one cell (0.01 m) deep.

    python3 scripts/make_mesh.py shut|tilted <case>

writes <case>/constant/polyMesh/{points, faces, owner, neighbour, boundary}. No blockMesh: the cells are built here.

x runs from the range wall (0) into the room (to the outside wall's room face at 8.0), through the outside wall
(8.0-8.3) and across a small space of outdoor air (8.3-8.6); y from the floor (0) to the ceiling (2.44 m).

- Away from the window (outside the box x 7.6-8.6, y 0.8-2.2) both runs share the same tensor grid: its lines are
  the solids' edges, the bands' edges and the boxes' edges (XS, YS), each interval split uniformly, 1 cm in the
  intervals inside a fine range (FINE_X, FINE_Y: the range, pan and hood, the table and chair, the wall's last 5 cm
  and the outside wall, the first 5 cm over the floor, the seat, the table top, the head's height, the hood's edges
  and the window's head) and at most 25 mm elsewhere. A cell is air if its centre is in the room, in the leak band
  through the wall (y 0-0.04) or outdoors, and not inside a solid (SOLIDS). 55,528 cells in both runs.
- Inside the window's box gmsh meshes the air polygons with recombined quads (Mesh.Algorithm 6, RecombineAll), every
  curve split at the tensor grid's own lines where it meets the box's edges and into 1 cm pieces elsewhere. shut: the
  room's corner by the glass and the outdoor strip; the glass is the room face x = 8.0, y 0.9-2.1, and the wall is
  solid. tilted: the sash a solid 0.08 m deep, hinged at the sill (corners (8, 0.90), (7.92, 0.90), (7.78, 2.09),
  (7.86, 2.09)), the wedge between it and the wall closed at the hinge and open over the sash's top, the window's band
  through the wall at y 1.33-2.10 and the 1 cm strip at the window head; the cells in the wedge's lowest 6 cm by the
  hinge are split into triangles (each edge to the cell's centre).
- Patches, from the face centres: frontBack (empty), duct (the hood's collar, y 1.80, x 0.08-0.26) and outdoor
  (x 8.6) are patches; hood, pan, range, cabinet, sofa, table, chair, rangeWall, floor, ceiling, glass, outsideWall,
  bandWalls, outdoorWalls and, in tilted, sashOuter and frame are walls.

61,064 cells shut, 62,690 tilted. This is the study's mesh script (its build_mesh.py), the grid and the gmsh calls
unchanged and the pictures it drew left out; with gmsh 4.15.2 it writes both solved meshes' points, faces, owner,
neighbour and boundary byte for byte. gmsh's output can change with its version.
"""
import math
import sys
from collections import defaultdict
from pathlib import Path

import gmsh
import numpy as np

SOLIDS = [(0, 0, .65, .91), (.35, .91, .61, .96), (.43, 1.67, .45, 1.82), (0, 1.8, .45, 1.82), (0, 1.82, .33, 2.44),
          (5.2, .15, 5.4, .85), (5.4, .15, 6.15, .45), (2.4, .72, 3.3, .76), (3.42, .42, 3.86, .46),
          (3.86, .46, 3.9, .90)]
# range, pan, hood's lip, hood's top, cabinet, sofa back, sofa seat, table top, chair seat, chair back
XS = [0, .08, .26, .33, .35, .43, .45, .61, .65, .71, .75, 1, 2.35, 2.4, 3.3, 3.35, 3.42, 3.86, 3.9, 3.95, 5.2, 5.4,
      6.15, 7.6, 7.95, 8, 8.3, 8.6]
YS = [0, .04, .05, .15, .42, .45, .46, .67, .72, .76, .8, .81, .85, .86, .9, .91, .94, .96, .99, 1.06, 1.2, 1.33,
      1.5, 1.62, 1.67, 1.8, 1.82, 1.87, 2.09, 2.1, 2.2, 2.44]
FINE_X = [(0, .75), (2.4, 3.3), (3.42, 3.9), (7.95, 8.3)]
FINE_Y = [(0, .05), (.42, .46), (.72, .76), (.85, 1.06), (1.62, 1.87), (2.09, 2.1)]
DEPTH = .01


def grid(vals, fine):
    out = []
    for a, b in zip(vals[:-1], vals[1:]):
        h = .01 if any(a >= u - 1e-9 and b <= v + 1e-9 for u, v in fine) else .025
        n = max(1, round((b - a) / h) if h == .01 else math.ceil((b - a) / h - 1e-8))
        out.extend(np.linspace(a, b, n + 1)[:-1])
    return np.r_[out, vals[-1]]


X = grid(XS, FINE_X)
Y = grid(YS, FINE_Y)


def local(run):
    """The window box's air polygons, meshed by gmsh; returns the cells as arrays of (x, y) corners."""
    gmsh.initialize()
    gmsh.option.setNumber('General.Terminal', 0)
    gmsh.model.add(run)
    g = gmsh.model.geo
    pts, lines = {}, {}

    def point(p):
        k = tuple(round(float(v), 12) for v in p)
        if k not in pts:
            pts[k] = g.addPoint(*k, 0, .01 if 7.77 < k[0] < 8.31 else .025)
        return pts[k]

    def edge(a, b):
        a = point(a)
        b = point(b)
        k = tuple(sorted((a, b)))
        if k not in lines:
            lines[k] = (g.addLine(a, b), a, b)
        tag, aa, bb = lines[k]
        return tag if aa == a else -tag

    def poly(v):
        edges = []
        for a, b in zip(v, v[1:] + v[:1]):
            a = np.array(a)
            b = np.array(b)
            if abs(a[0] - b[0]) < 1e-9 and any(abs(a[0] - q) < 1e-9 for q in [7.6, 8.3, 8.6]):
                vals = [q for q in Y if min(a[1], b[1]) + 1e-9 < q < max(a[1], b[1]) - 1e-9]
                vals = sorted(vals, reverse=b[1] < a[1])
                seq = [a] + [np.array([a[0], q]) for q in vals] + [b]
            elif abs(a[1] - b[1]) < 1e-9 and any(abs(a[1] - q) < 1e-9 for q in [.8, 2.2]):
                vals = [q for q in X if min(a[0], b[0]) + 1e-9 < q < max(a[0], b[0]) - 1e-9]
                vals = sorted(vals, reverse=b[0] < a[0])
                seq = [a] + [np.array([q, a[1]]) for q in vals] + [b]
            else:
                n = max(1, round(np.linalg.norm(b - a) / .01))
                seq = list(np.linspace(a, b, n + 1))
            edges.extend(edge(aa, bb) for aa, bb in zip(seq[:-1], seq[1:]))
        return g.addPlaneSurface([g.addCurveLoop(edges)])

    if run == 'shut':
        poly([(7.6, .8), (8, .8), (8, .9), (8, 2.1), (8, 2.2), (7.6, 2.2)])
        poly([(8.3, .8), (8.6, .8), (8.6, 2.2), (8.3, 2.2)])
    else:
        # the room round the sash, the wedge, the band, the head strip and the outdoor strip; shared edges split alike
        poly([(7.6, .8), (8, .8), (8, .9), (7.92, .9), (7.78, 2.09), (7.86, 2.09), (8, 2.09), (8, 2.1), (8, 2.2),
              (7.6, 2.2)])
        poly([(8, .9), (8, 1.33), (8, 2.09), (7.86, 2.09)])
        poly([(8, 1.33), (8.3, 1.33), (8.3, 2.09), (8, 2.09)])
        poly([(8, 2.09), (8.3, 2.09), (8.3, 2.1), (8, 2.1)])
        poly([(8.3, .8), (8.6, .8), (8.6, 2.2), (8.3, 2.2), (8.3, 2.1), (8.3, 2.09), (8.3, 1.33)])
    g.synchronize()
    for tag, _, _ in lines.values():
        gmsh.model.mesh.setTransfiniteCurve(tag, 2)
    gmsh.option.setNumber('Mesh.MeshSizeMin', .01)
    gmsh.option.setNumber('Mesh.MeshSizeMax', .025)
    gmsh.option.setNumber('Mesh.Algorithm', 6)
    gmsh.option.setNumber('Mesh.RecombineAll', 1)
    gmsh.model.mesh.generate(2)
    nt, co, _ = gmsh.model.mesh.getNodes()
    lookup = {int(t): p[:2] for t, p in zip(nt, np.array(co).reshape(-1, 3))}
    polys = []
    types, tags, nodes = gmsh.model.mesh.getElements(2)
    for ty, nn in zip(types, nodes):
        k = gmsh.model.mesh.getElementProperties(ty)[3]
        for ids in np.array(nn).reshape(-1, k):
            polys.append(np.array([lookup[int(i)] for i in ids]))
    gmsh.finalize()
    return polys


def hdr(o, cl):
    return f'FoamFile\n{{version 2.0; format ascii; class {cl}; object {o};}}\n'


def near(a, b):
    return abs(a - b) < 1e-7


def inside(x, y, b):
    return b[0] - 1e-8 <= x <= b[2] + 1e-8 and b[1] - 1e-8 <= y <= b[3] + 1e-8


def build(run, case):
    polys = []
    for a, b in zip(X[:-1], X[1:]):
        for u, v in zip(Y[:-1], Y[1:]):
            xx = (a + b) / 2
            yy = (u + v) / 2
            if 7.6 < xx < 8.6 and .8 < yy < 2.2:
                continue
            air = xx < 8 or (8 < xx < 8.3 and yy < .04) or xx > 8.3
            if air and not any(inside(xx, yy, s) for s in SOLIDS):
                polys.append(np.array([(a, u), (b, u), (b, v), (a, v)]))
    n_tensor = len(polys)
    lp = local(run)
    if run == 'tilted':
        fine = []
        for p in lp:
            cc = p.mean(axis=0)
            if .9 < cc[1] < .96 and 8 - .14 * (cc[1] - .9) / 1.19 < cc[0] < 8:
                fine.extend(np.array([aa, bb, cc]) for aa, bb in zip(p, np.roll(p, -1, axis=0)))
            else:
                fine.append(p)
        lp = fine
    polys += lp
    points, pmap, cells = [], {}, []

    def pid(p):
        key = tuple(round(float(v), 11) for v in p)
        if key not in pmap:
            pmap[key] = len(points)
            points.append(key)
        return pmap[key]

    for pp in polys:
        area = np.sum(pp[:, 0] * np.roll(pp[:, 1], -1) - pp[:, 1] * np.roll(pp[:, 0], -1))
        if area < 0:
            pp = pp[::-1]
        cells.append([pid(p) for p in pp])
    n = len(points)
    pts = np.array([(a, b, z) for z in [0, DEPTH] for a, b in points])
    entries = {}
    for ci, ids in enumerate(cells):
        fs = [list(reversed(ids)), [i + n for i in ids]] + [[a, b, b + n, a + n] for a, b in zip(ids, ids[1:] + ids[:1])]
        for f in fs:
            key = tuple(sorted(f))
            if key in entries:
                entries[key][2] = ci
            else:
                entries[key] = [f, ci, -1]
    internal, patch = [], defaultdict(list)
    for f, own, nei in entries.values():
        if nei >= 0:
            internal.append((f, own, nei))
            continue
        xx, yy, zz = pts[f].mean(axis=0)
        name = None
        if near(zz, 0) or near(zz, DEPTH):
            name = 'frontBack'
        elif near(yy, 1.8) and .08 < xx < .26:
            name = 'duct'
        elif inside(xx, yy, (0, 1.67, .45, 1.82)):
            name = 'hood'
        elif inside(xx, yy, SOLIDS[1]):
            name = 'pan'
        elif inside(xx, yy, SOLIDS[0]):
            name = 'range'
        elif inside(xx, yy, SOLIDS[4]):
            name = 'cabinet'
        elif any(inside(xx, yy, b) for b in SOLIDS[5:7]):
            name = 'sofa'
        elif inside(xx, yy, SOLIDS[7]):
            name = 'table'
        elif any(inside(xx, yy, b) for b in SOLIDS[8:]):
            name = 'chair'
        elif near(xx, 0):
            name = 'rangeWall'
        elif near(yy, 0) and xx < 8:
            name = 'floor'
        elif near(yy, 2.44) and xx < 8:
            name = 'ceiling'
        elif run == 'tilted' and .9 - 1e-7 <= yy <= 2.09 + 1e-7 and 7.77 <= xx <= 8:
            outer = 8 - .14 * (yy - .9) / 1.19
            if near(yy, .9) or near(yy, 2.09) or near(xx, outer - .08):
                name = 'glass'
            elif near(xx, outer):
                name = 'sashOuter'
        if name is None and near(xx, 8):
            name = 'glass' if run == 'shut' and .9 < yy < 2.1 else 'frame' if run == 'tilted' and .9 < yy < 1.33 \
                else 'outsideWall'
        if name is None and 8 < xx < 8.3:
            name = 'bandWalls'
        if name is None and near(xx, 8.6):
            name = 'outdoor'
        if name is None and xx >= 8.3 - 1e-8:
            name = 'outdoorWalls'
        if name is None:
            raise ValueError(('unclassified', run, xx, yy, zz))
        patch[name].append((f, own, nei))
    internal.sort(key=lambda v: (v[1], v[2]))
    allfaces = internal + sum(patch.values(), [])
    m = Path(case) / 'constant/polyMesh'
    m.mkdir(parents=True, exist_ok=True)

    def wr(obj, cl, rows):
        (m / obj).write_text(hdr(obj, cl) + str(len(rows)) + '\n(\n' + '\n'.join(rows) + '\n)\n')

    wr('points', 'vectorField', ['(%s)' % ' '.join(f'{v:.12g}' for v in p) for p in pts])
    wr('faces', 'faceList', [str(len(f)) + '(' + ' '.join(map(str, f)) + ')' for f, _, _ in allfaces])
    wr('owner', 'labelList', [str(o) for _, o, _ in allfaces])
    wr('neighbour', 'labelList', [str(nn) for _, _, nn in internal])
    off, rows = len(internal), []
    for name, ff in patch.items():
        ty = 'empty' if name == 'frontBack' else 'patch' if name in ['outdoor', 'duct'] else 'wall'
        rows.append(f'{name}\n{{type {ty}; nFaces {len(ff)}; startFace {off};}}')
        off += len(ff)
    wr('boundary', 'polyBoundaryMesh', rows)
    print(f'{run}: {len(cells)} cells ({n_tensor} on the shared tensor grid), {len(internal)} internal faces, '
          f'patches {dict((k, len(v)) for k, v in patch.items())}')


if __name__ == '__main__':
    if len(sys.argv) != 3 or sys.argv[1] not in ('shut', 'tilted'):
        sys.exit('usage: make_mesh.py shut|tilted <case>')
    build(sys.argv[1], sys.argv[2])
