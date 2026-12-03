#!/usr/bin/env python3
"""Write the shared 3-D mesh of the street, the doorway and the café's half strip as an OpenFOAM polyMesh.

    python3 scripts/make_mesh.py runs/mesh

A tensor grid less the solids, written directly as points, faces, owner, neighbour, boundary, faceZones
and cellZones, with no blockMesh. x runs from the street (x = -5) through the door (the shopfront's
outer face at x = 0, its inner face at x = 0.12) to the café's back wall (x = 6.62); y is up from the
pavement and the floor; z runs across the café from the mid-plane through the people (z = 0) to the
plane midway between neighbours (z = 0.5). The 1 m strip of the café one person wide, with mirror
planes at both sides, is solved as its mirror half. Metres.

  air       the street, x -5 to 0, y 0 to 6; the doorway, x 0 to 0.12, y 0 to 2.1; the café, x 0.12 to
            6.62, y 0 to 2.7, less the curtain unit (x 0.12 to 0.42, y 2.15 to 2.40, on the shopfront's
            inside face above the door), the display counter (x 4.85 to 5.45, y 0 to 1.1) and the five
            half-bodies, each y 0 to 1.75 and z 0 to 0.225 (a body 0.45 m wide, 0.30 m deep, 1.75 m tall,
            cut in half by the mid-plane): person1 x 1.45 to 1.75, person2 2.45 to 2.75, person3 3.45
            to 3.75, person4 4.45 to 4.75 (the queue, facing +x, into the café), staff1 x 5.85 to 6.15
            behind the counter (facing -x).
  patches   curtainSlot (the unit's underside, x 0.13-0.19, 6 cm), curtainIntake (its room face,
            x = 0.42, y 2.17-2.38, 21 cm), curtainBody (the rest of the unit), street (x = -5) and sky
            (y = 6), both open, pavement, shopfront, doorHead, frontInside, floor, counter, ceiling,
            backWall, midPlane (z = 0) and gapPlane (z = 0.5), both symmetryPlane, and person1 ...
            person4 and staff1 (each body's front, back, top and the side at z = 0.225), in the solved
            mesh's order.
  faceZones door (x = 0.06), doorInner (x = 0.12) and doorOuter (x = 0), the door's height (y 0 to 2.1)
            of internal faces across the whole half strip, which the monitor sums the flow over.
            flipMap is false, so each zone's normal is +x, into the café.
  cellZones breath1 ... breath4 and breathStaff, the air in front of each face, y 1.50 to 1.65 and
            z 0 to 0.075, over x 1.75-1.90, 2.75-2.90, 3.75-3.90, 4.75-4.90 and 5.70-5.85 (staff), where
            the CO2 is breathed out; cafe, every air cell with x > 0.12, the ventilation's sink.

The grid lines X, Y and Z below are the solved mesh's own, 240 x 132 x 9 lines, 196,124 air cells, as
the agent's mesh writer left them in its mesh_arrays.npz. That writer is not in the study's download,
so its grading rule is not reproduced; the lines are, and the air cells are those of the solved mesh,
numbered as in it (row by row in x, then y, then z, from the street's bottom corner on the mid-plane).
Each cell's internal faces go to its +x, +y and +z neighbours in cell order, the boundary faces patch by
patch in cell order, and the points are numbered in grid order; the solved mesh, written by blockMesh
and a cell removal, numbered its faces and points its own way, which changes nothing but round-off.
Also writes <mesh>/cells.npz (the cell centres in cell order and every boundary face's centre), which
make_case.py reads, and <mesh>/mesh.json (cell count, patch areas, zone areas and volumes).
"""
import json
import sys
from pathlib import Path

import numpy as np

X = [-5.0, -4.857430678041639, -4.7148613560832775, -4.572292034124917, -4.429722712166557, -4.2871533902081955,
     -4.144584068249834, -4.002014746291473, -3.8594454243331127, -3.7168761023747514, -3.57430678041639,
     -3.431737458458029, -3.2891681364996677, -3.146598814541307, -3.004029492582946, -2.8614601706245852,
     -2.718890848666224, -2.5772539024490477, -2.4399313925016965, -2.312066618258453, -2.1963915886865992,
     -2.091662829230548, -1.9967616165663178, -1.9108327404667644, -1.8330853942648822, -1.7627631356992586,
     -1.699066686330383, -1.6413586886818692, -1.5891165623884764, -1.5418861056673614, -1.5, -1.462000217072084,
     -1.4240004341441679, -1.386000651216252, -1.348000868288336, -1.3100010853604198, -1.2720013024325039,
     -1.234001519504588, -1.1960017365766717, -1.158001953648756, -1.12000217072084, -1.0820023877929241,
     -1.044002604865008, -1.0060028219370918, -0.9680030390091758, -0.9300032560812598, -0.8920034731533437,
     -0.8540036902254277, -0.8160039072975116, -0.7780041243695955, -0.7400043414416796, -0.7020045585137635,
     -0.6640047755858475, -0.6260049926579315, -0.5880052097300156, -0.5500054268020995, -0.5120056438741836,
     -0.4740915735373479, -0.43690152161885876, -0.4021571659966612, -0.37156087346216826, -0.34461782071020886,
     -0.32089216070715065, -0.3, -0.2811415336053006, -0.26228306721060124, -0.24342460081590184,
     -0.22456613442120243, -0.20570766802650303, -0.18684920163180369, -0.16799073523710428, -0.14913226884240488,
     -0.1302738024477055, -0.11141533605300613, -0.09255686965830673, -0.07369840326360735, -0.05483993686890798,
     -0.03598147047420858, -0.0175, 0.0, 0.02, 0.04, 0.06, 0.08, 0.1, 0.12, 0.13, 0.15, 0.17, 0.19,
     0.20916666666666667, 0.22833333333333333, 0.2475, 0.26666666666666666, 0.28583333333333333, 0.305,
     0.32416666666666666, 0.3433333333333333, 0.3625, 0.38166666666666665, 0.4008333333333333, 0.42,
     0.43844227559265336, 0.4593857848125604, 0.483169404473736, 0.5101778727190254, 0.540847988206621,
     0.5730850601972525, 0.605556186050006, 0.638034794278852, 0.670513402507698, 0.7029920107365437,
     0.7354706189653897, 0.7679492271942356, 0.8004278354230816, 0.8329064436519275, 0.8653850518807734,
     0.8978636601096193, 0.9303422683384652, 0.9628208765673112, 0.9952994847961572, 1.027778093025003,
     1.0602567012538489, 1.0927353094826948, 1.1252139177115408, 1.1576925259403865, 1.1901711341692325,
     1.2226497423980784, 1.2551283506269244, 1.2876069588557701, 1.320085567084616, 1.352564175313462,
     1.385042783542308, 1.417521391771154, 1.45, 1.4854686552580827, 1.525075320296275, 1.5687600651094398,
     1.6140700488320798, 1.6593800325547199, 1.70469001627736, 1.75, 1.8, 1.8499999999999999, 1.9, 1.95, 2.0, 2.05,
     2.1, 2.15, 2.2, 2.25, 2.3000000000000003, 2.35, 2.4000000000000004, 2.45, 2.5, 2.5500000000000003, 2.6, 2.65,
     2.7, 2.75, 2.8, 2.85, 2.9, 2.9499999999999997, 3.0, 3.05, 3.1, 3.15, 3.2, 3.25, 3.3000000000000003, 3.35,
     3.4000000000000004, 3.45, 3.5, 3.5500000000000003, 3.6, 3.65, 3.7, 3.75, 3.8, 3.85, 3.9, 3.9499999999999997, 4.0,
     4.05, 4.1, 4.15, 4.2, 4.25, 4.3, 4.3500000000000005, 4.4, 4.45, 4.5, 4.55, 4.6, 4.65, 4.7, 4.75, 4.8, 4.85, 4.9,
     4.95, 5.0, 5.050000000000001, 5.1000000000000005, 5.15, 5.2, 5.25, 5.3, 5.3500000000000005, 5.4, 5.45, 5.5, 5.55,
     5.6000000000000005, 5.65, 5.7, 5.75, 5.8, 5.85, 5.8999999999999995, 5.95, 6.0, 6.05, 6.1000000000000005, 6.15,
     6.197, 6.244000000000001, 6.291, 6.338, 6.385, 6.432, 6.479, 6.526, 6.573, 6.62]
Y = [0.0, 0.01875, 0.0375, 0.056249999999999994, 0.075, 0.09375, 0.11249999999999999, 0.13125, 0.15,
     0.16874999999999998, 0.1875, 0.20625, 0.22499999999999998, 0.24375, 0.26249999999999996, 0.28125, 0.3,
     0.321169018799188, 0.3448077564582814, 0.3711928214895893, 0.4006298662992139, 0.4334562979504699,
     0.4700441786807457, 0.5108033161718022, 0.5563176863701484, 0.604818273703203, 0.6543364463328827,
     0.7038546189625623, 0.7533727915922421, 0.8028909642219217, 0.8524091368516016, 0.9019273094812812,
     0.9514454821109608, 1.0009636547406404, 1.0504818273703203, 1.1, 1.1471962225253332, 1.1931352486341682,
     1.2361800199899704, 1.2753370569608107, 1.3109979299163974, 1.3435061216371764, 1.3730981531605602, 1.4,
     1.4249999999999998, 1.45, 1.475, 1.5, 1.525, 1.55, 1.575, 1.5999999999999999, 1.625, 1.65, 1.6749999999999998,
     1.7, 1.725, 1.75, 1.775, 1.8, 1.824200568334148, 1.8493564222604333, 1.8747921073197689, 1.9002663897767667,
     1.9257406722337644, 1.9512149546907622, 1.97668923714776, 2.001687314175778, 2.025342127040592,
     2.0470761294490902, 2.0667380101894177, 2.0843718137146836, 2.1, 2.1157142857142857, 2.1323809523809523, 2.15,
     2.17, 2.189090909090909, 2.208181818181818, 2.227272727272727, 2.246363636363636, 2.265454545454545,
     2.2845454545454547, 2.3036363636363637, 2.3227272727272728, 2.341818181818182, 2.360909090909091, 2.38, 2.4,
     2.421559252921203, 2.445834971710478, 2.4731652054536286, 2.5014279336204974, 2.529795371674712,
     2.5581628097289264, 2.5865302477831413, 2.6148976858373563, 2.6432651238915708, 2.6716325619457852, 2.7,
     2.731348706683577, 2.766944657498477, 2.8068684681244385, 2.850907309277057, 2.89939242040142, 2.952853177611661,
     3.0118262910671127, 3.0768354302187544, 3.1484334561993137, 3.227312549828569, 3.3143128899156338,
     3.410248943773537, 3.5159451308863665, 3.6323259281387204, 3.7579191546264727, 3.8885576202085925,
     4.020522768945556, 4.152487917682518, 4.284453066419481, 4.416418215156444, 4.548383363893407,
     4.6803485126303705, 4.812313661367332, 4.944278810104295, 5.076243958841259, 5.208209107578221,
     5.3401742563151835, 5.472139405052147, 5.60410455378911, 5.7360697025260725, 5.868034851263035,
     5.999999999999998]
Z = [0.0, 0.075, 0.125, 0.17500000000000002, 0.225, 0.29375, 0.36250000000000004, 0.43125, 0.5]
x, y, z = np.array(X), np.array(Y), np.array(Z)
nx, ny, nz = len(x) - 1, len(y) - 1, len(z) - 1

PATCHES = ['curtainSlot', 'curtainIntake', 'curtainBody', 'street', 'sky', 'pavement', 'shopfront', 'doorHead',
           'frontInside', 'floor', 'counter', 'ceiling', 'backWall', 'midPlane', 'gapPlane',
           'person1', 'person2', 'person3', 'person4', 'staff1']
OPEN = ['street', 'sky']
SYMMETRY = ['midPlane', 'gapPlane']
BODIES = {'person1': (1.45, 1.75), 'person2': (2.45, 2.75), 'person3': (3.45, 3.75), 'person4': (4.45, 4.75),
          'staff1': (5.85, 6.15)}
BODY_TOP, BODY_SIDE = 1.75, .225
BREATH = {'breath1': (1.75, 1.90), 'breath2': (2.75, 2.90), 'breath3': (3.75, 3.90), 'breath4': (4.75, 4.90),
          'breathStaff': (5.70, 5.85)}
BREATH_Y, BREATH_Z = (1.50, 1.65), .075
ZONES = [('door', .06), ('doorInner', .12), ('doorOuter', 0.)]
DOOR_TOP, FRONT_IN, CEILING = 2.1, .12, 2.7


def header(obj, cls='dictionary'):
    return f'FoamFile {{ version 2.0; format ascii; class {cls}; object {obj}; }}\n'


def solid(a, b, c):
    """What fills the grid cell centred at (a, b, c): None for air, else the solid's name."""
    if a < 0:
        return None
    if a < FRONT_IN:
        return 'front' if b > DOOR_TOP else None
    if b > CEILING:
        return 'roof'
    if a < .42 and 2.15 < b < 2.40:
        return 'unit'
    if 4.85 < a < 5.45 and b < 1.1:
        return 'counter'
    for name, (x0, x1) in BODIES.items():
        if x0 < a < x1 and b < BODY_TOP and c < BODY_SIDE:
            return name
    return None


def classify(what, a, b, c):
    """The patch of a boundary face centred at (a, b, c), whose other side is `what` (a solid or 'outside')."""
    e = 1e-9
    if what == 'outside':
        if abs(c) < e:
            return 'midPlane'
        if abs(c - .5) < e:
            return 'gapPlane'
        if abs(a + 5) < e:
            return 'street'
        if abs(b - 6) < e:
            return 'sky'
        if abs(b) < e:
            return 'pavement' if a < 0 else 'floor'
        if abs(a - 6.62) < e:
            return 'backWall'
    elif what == 'front':
        if abs(a) < e:
            return 'shopfront'
        if abs(b - DOOR_TOP) < e:
            return 'doorHead'
        if abs(a - FRONT_IN) < e:
            return 'frontInside'
    elif what == 'roof':
        return 'ceiling'
    elif what == 'unit':
        if abs(b - 2.15) < e and .13 < a < .19:
            return 'curtainSlot'
        if abs(a - .42) < e and 2.17 < b < 2.38:
            return 'curtainIntake'
        return 'curtainBody'
    elif what == 'counter':
        return 'counter'
    elif what in BODIES:
        return what
    raise ValueError((what, a, b, c))


def main(out):
    out = Path(out)
    xc, yc, zc = (x[1:] + x[:-1]) / 2, (y[1:] + y[:-1]) / 2, (z[1:] + z[:-1]) / 2
    fill = np.empty((nx, ny, nz), dtype=object)
    for i in range(nx):
        for j in range(ny):
            for k in range(nz):
                fill[i, j, k] = solid(xc[i], yc[j], zc[k])
    air = np.vectorize(lambda v: v is None)(fill)
    # cells in the solved mesh's order: x fastest, then y, then z
    kk, jj, ii = np.nonzero(air.transpose(2, 1, 0))
    ncell = len(ii)
    label = -np.ones((nx, ny, nz), dtype=np.int64)
    label[ii, jj, kk] = np.arange(ncell)
    cc = np.stack([xc[ii], yc[jj], zc[kk]], axis=1)

    def pid(i, j, k):
        return (k * (ny + 1) + j) * (nx + 1) + i

    # the four corners of each face, ordered so that the normal points out of the cell along +/- the axis
    def face_pts(i, j, k, side):
        if side == '+x':
            q = [(i + 1, j, k), (i + 1, j + 1, k), (i + 1, j + 1, k + 1), (i + 1, j, k + 1)]
        elif side == '-x':
            q = [(i, j, k), (i, j, k + 1), (i, j + 1, k + 1), (i, j + 1, k)]
        elif side == '+y':
            q = [(i, j + 1, k), (i, j + 1, k + 1), (i + 1, j + 1, k + 1), (i + 1, j + 1, k)]
        elif side == '-y':
            q = [(i, j, k), (i + 1, j, k), (i + 1, j, k + 1), (i, j, k + 1)]
        elif side == '+z':
            q = [(i, j, k + 1), (i + 1, j, k + 1), (i + 1, j + 1, k + 1), (i, j + 1, k + 1)]
        else:
            q = [(i, j, k), (i, j + 1, k), (i + 1, j + 1, k), (i + 1, j, k)]
        return [pid(*p) for p in q]

    STEP = {'+x': (1, 0, 0), '-x': (-1, 0, 0), '+y': (0, 1, 0), '-y': (0, -1, 0), '+z': (0, 0, 1), '-z': (0, 0, -1)}
    internal, patch = [], {p: [] for p in PATCHES}
    zones = {n: [] for n, _ in ZONES}
    for c in range(ncell):
        i, j, k = ii[c], jj[c], kk[c]
        for side in ['+x', '+y', '+z']:
            di, dj, dk = STEP[side]
            a, b, d = i + di, j + dj, k + dk
            if a < nx and b < ny and d < nz and label[a, b, d] >= 0:
                if side == '+x' and yc[j] < DOOR_TOP:
                    for name, v in ZONES:
                        if abs(x[i + 1] - v) < 1e-9:
                            zones[name].append(len(internal))
                internal.append((face_pts(i, j, k, side), c, label[a, b, d]))
        for side in ['-x', '+x', '-y', '+y', '-z', '+z']:
            di, dj, dk = STEP[side]
            a, b, d = i + di, j + dj, k + dk
            inside = 0 <= a < nx and 0 <= b < ny and 0 <= d < nz
            if inside and label[a, b, d] >= 0:
                continue
            what = fill[a, b, d] if inside else 'outside'
            fa = x[i + 1] if side == '+x' else x[i] if side == '-x' else xc[i]
            fb = y[j + 1] if side == '+y' else y[j] if side == '-y' else yc[j]
            fc = z[k + 1] if side == '+z' else z[k] if side == '-z' else zc[k]
            patch[classify(what, fa, fb, fc)].append((face_pts(i, j, k, side), c, (fa, fb, fc)))

    used = sorted({p for f in internal for p in f[0]} | {p for pn in PATCHES for f in patch[pn] for p in f[0]})
    renum = {p: n for n, p in enumerate(used)}
    pi = np.array(used) % (nx + 1)
    pj = (np.array(used) // (nx + 1)) % (ny + 1)
    pk = np.array(used) // ((nx + 1) * (ny + 1))
    pts = np.stack([x[pi], y[pj], z[pk]], axis=1)

    poly = out / 'constant/polyMesh'
    poly.mkdir(parents=True, exist_ok=True)

    def write_list(name, cls, lines):
        (poly / name).write_text(header(name, cls) + str(len(lines)) + '\n(\n' + '\n'.join(lines) + '\n)\n')

    write_list('points', 'vectorField', ['(%.15g %.15g %.15g)' % tuple(p) for p in pts])
    allfaces = internal + sum([patch[p] for p in PATCHES], [])
    write_list('faces', 'faceList', ['4(' + ' '.join(str(renum[p]) for p in f[0]) + ')' for f in allfaces])
    write_list('owner', 'labelList', [str(f[1]) for f in allfaces])
    write_list('neighbour', 'labelList', [str(f[2]) for f in internal])

    bound = header('boundary', 'polyBoundaryMesh') + str(len(PATCHES)) + '\n(\n'
    start, areas = len(internal), {}
    for p in PATCHES:
        fs = patch[p]
        typ = 'patch' if p in OPEN else 'symmetryPlane' if p in SYMMETRY else 'wall'
        bound += f'{p}\n{{ type {typ}; nFaces {len(fs)}; startFace {start}; }}\n'
        start += len(fs)
        q = np.array([[renum[v] for v in f[0]] for f in fs])
        areas[p] = float(np.linalg.norm(np.cross(pts[q[:, 1]] - pts[q[:, 0]], pts[q[:, 3]] - pts[q[:, 0]]), axis=1).sum())
    (poly / 'boundary').write_text(bound + ')\n')

    fz = header('faceZones', 'regIOobject') + f'{len(ZONES)}\n(\n'
    for name, _ in ZONES:
        fs = zones[name]
        fz += (name + '\n{ type faceZone; faceLabels List<label>\n' + str(len(fs)) + '\n(\n' + '\n'.join(map(str, fs))
               + '\n)\n; flipMap List<bool>\n' + str(len(fs)) + '\n(\n' + '\n'.join(['false'] * len(fs)) + '\n)\n; }\n')
    (poly / 'faceZones').write_text(fz + ')\n')

    vol = (x[ii + 1] - x[ii]) * (y[jj + 1] - y[jj]) * (z[kk + 1] - z[kk])
    cz = {}
    for name, (x0, x1) in BREATH.items():
        cz[name] = np.nonzero((cc[:, 0] > x0) & (cc[:, 0] < x1) & (cc[:, 1] > BREATH_Y[0]) & (cc[:, 1] < BREATH_Y[1])
                              & (cc[:, 2] < BREATH_Z))[0]
    cz['cafe'] = np.nonzero(cc[:, 0] > FRONT_IN)[0]
    text = header('cellZones', 'regIOobject') + f'{len(cz)}\n(\n'
    for name, cl in cz.items():
        text += (name + '\n{type cellZone; cellLabels List<label> ' + str(len(cl)) + '\n(\n' + '\n'.join(map(str, cl))
                 + '\n);}\n')
    (poly / 'cellZones').write_text(text + ')\n')
    (poly / 'pointZones').write_text(header('pointZones', 'regIOobject') + '0\n(\n)\n')

    # Boundary face centres, in patch order, for the hydrostatic pressure on each face.
    centres = {p: np.array([f[2] for f in patch[p]]) for p in PATCHES}
    np.savez(out / 'cells.npz', x=x, y=y, z=z, cc=cc, **{'face_' + p: v for p, v in centres.items()})

    dx, dy, dz = np.diff(x), np.diff(y), np.diff(z)
    report = dict(
        cells=int(ncell), lines=[len(x), len(y), len(z)], points=len(used), faces=len(allfaces),
        internal_faces=len(internal), patch_faces={p: len(patch[p]) for p in PATCHES}, patch_areas_m2=areas,
        faceZone_areas_m2={n: float(sum(dy[j] * dz[k] for j in range(ny) for k in range(nz) if yc[j] < DOOR_TOP))
                           for n, _ in ZONES},
        cellZone_cells={n: int(len(v)) for n, v in cz.items()},
        cellZone_volumes_m3={n: float(vol[v].sum()) for n, v in cz.items()},
        max_adjacent_ratio={'x': float(np.max(np.maximum(dx[1:] / dx[:-1], dx[:-1] / dx[1:]))),
                            'y': float(np.max(np.maximum(dy[1:] / dy[:-1], dy[:-1] / dy[1:]))),
                            'z': float(np.max(np.maximum(dz[1:] / dz[:-1], dz[:-1] / dz[1:])))},
        min_cell_m=[float(dx.min()), float(dy.min()), float(dz.min())],
        max_cell_m=[float(dx.max()), float(dy.max()), float(dz.max())])
    (out / 'mesh.json').write_text(json.dumps(report, indent=2))
    (out / 'system').mkdir(exist_ok=True)
    (out / 'system/controlDict').write_text(header('controlDict') + 'application buoyantPimpleFoam; startFrom startTime; '
                                            'startTime 0; endTime 60; deltaT .001; writeControl timeStep; writeInterval 1;')
    for f in ['fvSchemes', 'fvSolution']:
        (out / 'system' / f).write_text((Path(__file__).resolve().parents[1] / 'template/system' / f).read_text())
    print(f'{ncell} cells, {nx} x {ny} x {nz} grid cells')


if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else 'runs/mesh')
