#!/usr/bin/env python3
"""The study's one mesh: a graded tensor grid over the 3.6 x 2.7 m section, one cell (1 m) deep, written as a
blockMeshDict, with the desk top, the stool (sill board) and the radiator's panel cut out of it afterwards.

    python3 scripts/make_mesh.py <meshDir>

writes <meshDir>/system/{blockMeshDict, controlDict, fvSchemes, fvSolution, topoSetDict.air, topoSetDict.cut,
createPatchDict} and <meshDir>/grid.json (the grid lines). Allrun then runs, in <meshDir>:

    blockMesh                                   255 x 227 = 57,885 cells
    topoSet -dict system/topoSetDict.air        the air: every cell but the three solids
    subsetMesh air -overwrite                   62,639 cells; the faces it exposes go to oldInternalFaces
    topoSet -dict system/topoSetDict.cut        those faces split: the desk top and stool (x < 3.4), the radiator
    createPatch -overwrite                      the patches desk and radiator (oldInternalFaces is left empty and
                                                removed)

x runs from the outside wall's inner face into the room, y up from the floor, metres. The grid is 5 mm at the
glass, the stool, the desk top's edges, the radiator and the first 0.10 m over the floor, and up to 20 mm elsewhere;
graded bands have their number of cells reduced until no cell is under 5 mm. The spacing is the study's own
(its build99.py), so blockMesh writes the solved runs' points, faces, owner and neighbour.
"""
import json
import sys
from pathlib import Path

import numpy as np

# (end coordinate, number of cells, last/first cell ratio)
XSPEC = [(.05, 10, 1), (.10, 10, 1), (.12, 4, 1), (.145, 5, 1), (.245, 10, 3), (.30, 3, 1), (.40, 5, 1),
         (.45, 4, 1 / 2), (.50, 10, 1), (.55, 10, 1), (.65, 8, 2), (.90, 13, 1), (1.10, 10, 1), (1.20, 8, 1 / 2),
         (1.25, 10, 1), (1.30, 10, 1), (1.40, 8, 2), (1.55, 8, 1), (1.70, 8, 1), (2.00, 15, 1), (2.30, 15, 1),
         (3.00, 35, 1), (3.30, 15, 1), (3.34, 2, 1), (3.44, 10, 1 / 3), (3.47, 6, 1), (3.49, 4, 1), (3.51, 4, 1),
         (3.55, 8, 1), (3.60, 10, 1)]
YSPEC = [(.10, 20, 1), (.15, 10, 1), (.20, 10, 1), (.30, 10, 3), (.40, 5, 1), (.60, 10, 1), (.65, 5, 1 / 3),
         (.70, 10, 1), (.73, 6, 1), (.75, 4, 1), (.80, 10, 1), (.90, 10, 3), (1.00, 5, 1), (1.20, 10, 1),
         (2.05, 43, 1), (2.10, 5, 1 / 3), (2.15, 10, 1), (2.20, 10, 1), (2.30, 10, 3), (2.60, 15, 1),
         (2.65, 5, 1 / 3), (2.70, 10, 1)]
GLASS = (0.75, 2.15)          # the window's face on x = 0
SOLIDS = {'desk top': ((0.50, 0.70), (1.25, 0.73)),
          'stool': ((0, 0.73), (0.12, 0.75)),
          'radiator panel': ((3.49, 0.15), (3.51, 0.75))}


def hdr(cls, obj):
    return f'FoamFile {{ version 2.0; format ascii; class {cls}; object {obj}; }}\n'


def sanitize(spec):
    """Graded bands: as many cells as about 11 mm each gives, fewer until the smallest is at least 5 mm."""
    out = []
    start = 0
    for end, n, g in spec:
        if g != 1:
            n = max(2, int((end - start) / .011))
            q = g ** (1 / (n - 1))
            first = (end - start) / sum(q ** k for k in range(n))
            while min(first, first * g) < .005 - 1e-12:
                n -= 1
                q = g ** (1 / (n - 1))
                first = (end - start) / sum(q ** k for k in range(n))
        out.append((end, n, g))
        start = end
    return out


def main(d):
    d = Path(d)
    (d / 'system').mkdir(parents=True, exist_ok=True)
    xspec, yspec = sanitize(XSPEC), sanitize(YSPEC)
    X = [0] + [s[0] for s in xspec]
    Y = [0] + [s[0] for s in yspec]
    verts, idx = [], {}
    for j, y in enumerate(Y):
        for i, x in enumerate(X):
            for k, z in enumerate((0., 1.)):
                idx[i, j, k] = len(verts)
                verts.append((x, y, z))

    def face(i, j, s):
        ids = {'west': [(i, j, 0), (i, j, 1), (i, j + 1, 1), (i, j + 1, 0)],
               'east': [(i + 1, j, 0), (i + 1, j + 1, 0), (i + 1, j + 1, 1), (i + 1, j, 1)],
               'south': [(i, j, 0), (i + 1, j, 0), (i + 1, j, 1), (i, j, 1)],
               'north': [(i, j + 1, 0), (i, j + 1, 1), (i + 1, j + 1, 1), (i + 1, j + 1, 0)],
               'front': [(i, j, 0), (i, j + 1, 0), (i + 1, j + 1, 0), (i + 1, j, 0)],
               'back': [(i, j, 1), (i + 1, j, 1), (i + 1, j + 1, 1), (i, j + 1, 1)]}
        return '(' + ' '.join(str(idx[a]) for a in ids[s]) + ')'

    blocks = []
    patch = {n: [] for n in ['glass', 'facade', 'floor', 'ceiling', 'inner', 'frontAndBack']}
    for j in range(len(yspec)):
        for i in range(len(xspec)):
            v = [idx[i, j, 0], idx[i + 1, j, 0], idx[i + 1, j + 1, 0], idx[i, j + 1, 0],
                 idx[i, j, 1], idx[i + 1, j, 1], idx[i + 1, j + 1, 1], idx[i, j + 1, 1]]
            blocks.append('hex (' + ' '.join(map(str, v)) + f') ({xspec[i][1]} {yspec[j][1]} 1) '
                          f'simpleGrading ({xspec[i][2]} {yspec[j][2]} 1)')
            if i == 0:
                patch['glass' if Y[j] >= GLASS[0] and Y[j + 1] <= GLASS[1] else 'facade'].append(face(i, j, 'west'))
            if i == len(xspec) - 1:
                patch['inner'].append(face(i, j, 'east'))
            if j == 0:
                patch['floor'].append(face(i, j, 'south'))
            if j == len(yspec) - 1:
                patch['ceiling'].append(face(i, j, 'north'))
            patch['frontAndBack'] += [face(i, j, 'front'), face(i, j, 'back')]

    def w(name, text):
        (d / 'system' / name).write_text(text)

    w('blockMeshDict', hdr('dictionary', 'blockMeshDict') + 'scale 1;\nvertices (\n'
      + '\n'.join('(%s %s %s)' % v for v in verts) + '\n);\nblocks (\n' + '\n'.join(blocks)
      + '\n);\nedges ();\nboundary (\n'
      + '\n'.join(n + ' { type ' + ('empty' if n == 'frontAndBack' else 'wall') + '; faces (\n' + '\n'.join(fs)
                  + '\n); }' for n, fs in patch.items()) + '\n);\n')
    w('controlDict', hdr('dictionary', 'controlDict') + 'application buoyantPimpleFoam; startFrom startTime; '
      'startTime 0; stopAt endTime; endTime 300; deltaT 0.001; writeControl timeStep; writeInterval 1; '
      'writeFormat ascii; writePrecision 12; writeCompression off;\n')
    w('fvSchemes', hdr('dictionary', 'fvSchemes') + 'ddtSchemes { default Euler; } gradSchemes { default Gauss linear; }'
      ' divSchemes { default none; } laplacianSchemes { default Gauss linear corrected; }'
      ' interpolationSchemes { default linear; } snGradSchemes { default corrected; }\n')
    w('fvSolution', hdr('dictionary', 'fvSolution') + 'solvers {}\n')
    cut = ''.join(f' {{ name air; type cellSet; action delete; source boxToCell; box ({a[0]} {a[1]} -1) '
                  f'({b[0]} {b[1]} 2); }}\n' for a, b in SOLIDS.values())
    w('topoSetDict.air', hdr('dictionary', 'topoSetDict') + 'actions (\n { name air; type cellSet; action new; '
      'source boxToCell; box (0 0 -1) (3.6 2.7 2); }\n' + cut + ');\n')
    w('topoSetDict.cut', hdr('dictionary', 'topoSetDict') + '''actions (
 { name deskFaces; type faceSet; action new; source patchToFace; patch oldInternalFaces; }
 { name deskFaces; type faceSet; action subset; source boxToFace; box (-1 -1 -1) (3.4 3 2); }
 { name radiatorFaces; type faceSet; action new; source patchToFace; patch oldInternalFaces; }
 { name radiatorFaces; type faceSet; action subset; source boxToFace; box (3.4 -1 -1) (4 3 2); }
);
''')
    w('createPatchDict', hdr('dictionary', 'createPatchDict') + '''pointSync false;
patches (
 { name desk; patchInfo { type wall; } constructFrom set; set deskFaces; }
 { name radiator; patchInfo { type wall; } constructFrom set; set radiatorFaces; }
);
''')
    axes = []
    for spec in [xspec, yspec]:
        a = [0.]
        start = 0
        for end, n, g in spec:
            q = g ** (1 / (n - 1)) if n > 1 else 1
            ws = np.array([q ** k for k in range(n)])
            ws *= (end - start) / sum(ws)
            a += list(start + np.cumsum(ws))
            a[-1] = end
            start = end
        axes.append([float(v) for v in a])
    json.dump({'x': axes[0], 'y': axes[1], 'xspec': xspec, 'yspec': yspec,
               'cells_before_cut': (len(axes[0]) - 1) * (len(axes[1]) - 1)}, open(d / 'grid.json', 'w'), indent=2)
    print('grid', len(axes[0]) - 1, 'x', len(axes[1]) - 1, '=', (len(axes[0]) - 1) * (len(axes[1]) - 1),
          'cells before the solids are cut out; widths', [(round(min(np.diff(a)), 6), round(max(np.diff(a)), 6))
                                                          for a in axes])


if __name__ == '__main__':
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(sys.argv[1])
