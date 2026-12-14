#!/usr/bin/env python3
"""The study's one mesh: a tensor grid of uniform blocks over the section, one cell (0.1 m) deep, written as a
blockMeshDict, with the sofa's seat and back cut out of it afterwards.

    python3 scripts/make_mesh.py <meshDir>

writes <meshDir>/system/{blockMeshDict, controlDict, fvSchemes, fvSolution, topoSetDict, createPatchDict} and
<meshDir>/grid.json (the grid lines and the cells per block). Allrun then runs, in <meshDir>:

    blockMesh                   29,491 cells over the air blocks: the room, the gap band through the window wall,
                                the small outdoor space beyond it and the fireplace's firebox
    topoSet                     the cellSet air: every cell but the sofa's seat and back
    subsetMesh air -overwrite   28,269 cells; the faces it exposes go to the patch oldInternalFaces
    createPatch -overwrite      those faces become the wall patch sofa (oldInternalFaces is left empty and removed)

x runs from the window wall's inner face into the room, y up from the floor, metres; the outdoor space is x -0.55 to
-0.25 and the firebox x 5.0 to 5.45. Every block is uniform: 1 cm in the blocks that lie in a fine band (the first
0.20 m over the floor, the seat's top and the back's top rows; the gap band, the first 0.05 m off the window wall, the
sofa back's two faces, the seat's end, the last 0.05 m before the chimney wall and the throat's two edges), at most
25 mm elsewhere, and the gap band one 2 cm row. On a tensor grid each fine row or column runs across the whole
section. This is the study's mesh script (its build_mesh.py), its grid unchanged, so blockMesh writes the same mesh.
"""
import json
import math
import sys
from pathlib import Path

X = [-.55, -.25, 0, .05, .30, .60, .80, .85, .90, 1., 1.05, 1.10, 1.25, 1.45, 1.75, 1.80, 1.85, 1.90, 2.30, 2.50, 4.,
     4.95, 5., 5.15, 5.20, 5.25, 5.35, 5.40, 5.45]
Y = [0, .05, .10, .15, .20, .30, .40, .45, .50, .65, .70, .72, .76, .80, .85, .90, 1., 1.05, 1.20, 1.25, 2.10, 2.44]
FINE_X = [(0, .05), (.80, .90), (1., 1.10), (1.75, 1.85), (4.95, 5.), (5.15, 5.25), (5.35, 5.45), (-.25, 0)]
FINE_Y = [(0, .20), (.40, .50), (.80, .90)]
SOFA = {'seat': ((1.05, 0.15), (1.80, 0.45)), 'back': ((0.85, 0.15), (1.05, 0.85))}
DEPTH = .1


def hdr(o):
    return 'FoamFile { version 2.0; format ascii; class dictionary; object ' + o + '; }\n'


def axis(edges, fine):
    """Cells per block: 1 cm inside a fine band, otherwise as many as keep them at most 25 mm; the band row is one."""
    a = []
    for lo, hi in zip(edges[:-1], edges[1:]):
        h = .01 if any(lo >= p - 1e-8 and hi <= q + 1e-8 for p, q in fine) else .025
        n = round((hi - lo) / h) if h == .01 else math.ceil((hi - lo) / h - 1e-8)
        if hi - lo == .02 and lo == .70:
            n = 1
        a.append((n, 1))
    return a


def is_air(x, y):
    """The blocks that are air (or sofa, cut later): the room, the gap band, the outdoor space and the firebox."""
    return ((0 < x < 5) or (-.25 < x < 0 and .70 < y < .72) or (-.55 < x < -.25 and .40 < y < 1)
            or (5 < x < 5.45 and y < .76))


def patch_name(x, y):
    """The patch of an outer block face, from its centre."""
    if abs(x + .55) < 1e-8:
        return 'outdoor'
    if x < -.25 + 1e-8:
        return 'outdoorWalls'
    if x < 0:
        return 'gapWalls'
    if abs(x) < 1e-8:
        return 'glass' if .72 < y < 2.10 else 'facade'
    if abs(y) < 1e-8 and x < 5:
        return 'floor'
    if abs(y - 2.44) < 1e-8:
        return 'ceiling'
    if abs(x - 5) < 1e-8 and y > .76:
        return 'inner'
    if abs(y - .76) < 1e-8 and 5.20 < x < 5.40:
        return 'throat'
    return 'fireplace'


def main(d):
    d = Path(d)
    (d / 'system').mkdir(parents=True, exist_ok=True)
    NX, NY = axis(X, FINE_X), axis(Y, FINE_Y)
    B = [(i, j) for j in range(len(Y) - 1) for i in range(len(X) - 1)
         if is_air((X[i] + X[i + 1]) / 2, (Y[j] + Y[j + 1]) / 2)]
    verts, vi = [], {}
    for i, j in B:
        for a, b in [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)]:
            for k in [0, 1]:
                if (a, b, k) not in vi:
                    vi[a, b, k] = len(verts)
                    verts.append((X[a], Y[b], DEPTH * k))

    def ids(keys):
        return '(' + ' '.join(str(vi[k]) for k in keys) + ')'

    def face(i, j, s):
        q = [[(i, j, 0), (i, j, 1), (i, j + 1, 1), (i, j + 1, 0)],                  # west
             [(i + 1, j, 0), (i + 1, j + 1, 0), (i + 1, j + 1, 1), (i + 1, j, 1)],  # east
             [(i, j, 0), (i + 1, j, 0), (i + 1, j, 1), (i, j, 1)],                  # south
             [(i, j + 1, 0), (i, j + 1, 1), (i + 1, j + 1, 1), (i + 1, j + 1, 0)],  # north
             [(i, j, 0), (i, j + 1, 0), (i + 1, j + 1, 0), (i + 1, j, 0)],          # front
             [(i, j, 1), (i + 1, j, 1), (i + 1, j + 1, 1), (i, j + 1, 1)]][s]       # back
        return ids(q)

    patch = {n: [] for n in ['glass', 'facade', 'floor', 'ceiling', 'inner', 'fireplace', 'throat', 'gapWalls',
                             'outdoorWalls', 'outdoor', 'frontAndBack']}
    for i, j in B:
        for s, (di, dj) in enumerate([(-1, 0), (1, 0), (0, -1), (0, 1)]):
            if (i + di, j + dj) in B:
                continue
            x = X[i] if s == 0 else X[i + 1] if s == 1 else (X[i] + X[i + 1]) / 2
            y = Y[j] if s == 2 else Y[j + 1] if s == 3 else (Y[j] + Y[j + 1]) / 2
            patch[patch_name(x, y)].append(face(i, j, s))
        patch['frontAndBack'] += [face(i, j, 4), face(i, j, 5)]
    blocks = ['hex ' + ids([(i, j, 0), (i + 1, j, 0), (i + 1, j + 1, 0), (i, j + 1, 0),
                            (i, j, 1), (i + 1, j, 1), (i + 1, j + 1, 1), (i, j + 1, 1)])
              + f' ({NX[i][0]} {NY[j][0]} 1) simpleGrading (1 1 1)' for i, j in B]
    s = (hdr('blockMeshDict') + 'scale 1;\nvertices (\n' + '\n'.join('(%0.12g %0.12g %0.12g)' % v for v in verts)
         + '\n);\nblocks (\n' + '\n'.join(blocks) + '\n);\nedges ();\nboundary (\n')
    for n, f in patch.items():
        s += (n + ' { type ' + ('empty' if n == 'frontAndBack' else 'patch' if n in ['outdoor', 'throat'] else 'wall')
              + '; faces (\n' + '\n'.join(f) + '\n); }\n')
    s += ');\n'

    def w(name, text):
        (d / 'system' / name).write_text(text)

    w('blockMeshDict', s)
    w('controlDict', hdr('controlDict') + 'application buoyantPimpleFoam; startFrom startTime; startTime 0; '
      'stopAt endTime; endTime 600; deltaT .01; writeControl timeStep; writeInterval 1;\nlibs ("libhouse94.so");\n')
    w('fvSchemes', hdr('fvSchemes') + 'ddtSchemes { default Euler; } gradSchemes { default Gauss linear; } '
      'divSchemes { default none; } laplacianSchemes { default Gauss linear corrected; } '
      'interpolationSchemes { default linear; } snGradSchemes { default corrected; }\n')
    w('fvSolution', hdr('fvSolution') + 'solvers {}\n')
    w('topoSetDict', hdr('topoSetDict') + 'actions (\n { name air; type cellSet; action new; source boxToCell; '
      'box (-1 -1 -1) (6 3 2); }\n'
      + ''.join(f' {{ name air; type cellSet; action delete; source boxToCell; box ({a[0]:.2f} {a[1]:.2f} -1) '
                f'({b[0]:.2f} {b[1]:.2f} 2); }}\n' for a, b in SOFA.values()) + ');\n')
    w('createPatchDict', hdr('createPatchDict') + 'pointSync false;\npatches ( { name sofa; patchInfo { type wall; } '
      'constructFrom patches; patches (oldInternalFaces); } );\n')
    cells = sum(NX[i][0] * NY[j][0] for i, j in B)
    json.dump({'X': X, 'Y': Y, 'NX': NX, 'NY': NY, 'pre_subset_cells': cells, 'depth': DEPTH},
              open(d / 'grid.json', 'w'), indent=2)
    print('cells before the sofa is cut out:', cells)


if __name__ == '__main__':
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(sys.argv[1])
