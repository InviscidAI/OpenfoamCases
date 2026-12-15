#!/usr/bin/env python3
"""The study's one mesh: a 5 degree axisymmetric wedge of the round room, one cell round, written as a blockMeshDict,
with the fan's actuator annulus as a cellZone.

    python3 scripts/make_mesh.py <caseDir>

writes <caseDir>/system/blockMeshDict and <caseDir>/system/topoSetDict. Allrun then runs, in the case:

    blockMesh      22,037 cells (21,944 hexahedra and 93 prisms on the axis), the axis collapsed to a line (the patch
                   axis has no faces), the purifier's cylinder (r < 0.137 m, z < 0.52 m) left out of the blocks
    topoSet        the cellZone fanZone: the cells of the annulus r 0.15-0.76 m, z 2.14-2.28 m (304 cells,
                   0.00338661 m3, 5/360 of the 60 in annulus's 0.2441 m3)

r runs out from the room's axis, z up from the floor, metres. The wedge spans -2.5 to +2.5 degrees about the plane
y = 0, so each vertex at radius r sits at (r cos 2.5, -/+ r sin 2.5). The room is the purifier's rated 363 ft2 as a
circle (radius 3.2764 m) under an 8 ft ceiling (2.4384 m). Every block is uniform; the breaks fall on the purifier's
outlet ring (0.05-0.12 m), its side (0.137 m), the fan's hub and tip (0.15, 0.76 m), the standing head's ring
(1.2-1.6 m), the sofa's ring (2.53-2.93 m), the intake band (0.03-0.40 m), the purifier's top (0.52 m), the seated and
standing head heights, the fan's annulus (2.14-2.28 m) and the plane z = 2.21 m through it on which the study's
monitor counts the fan's flow. The cells are at most 10 mm across inside r 0.30 m and below z 0.70 m, at most 20 mm
in r 0.30-0.86 m and in z 2.04-2.38 m, and at most 25 mm elsewhere (the study's mesh_design.json, these lists).

This is the study's mesh, its breaks and cell counts unchanged: the blockMeshDict and topoSetDict it writes are
byte-identical to the solved runs' (system/ of fan_off, fan_on and fan_reversed, which are the same), and blockMesh and
topoSet on them write the solved polyMesh byte for byte (see the README). The study's own mesh script was not
downloaded; this one was written to its dictionaries.
"""
import math
import sys
from pathlib import Path

R = [0, 0.05, 0.12, 0.137, 0.15, 0.3, 0.66, 0.76, 0.86, 1.2, 1.6, 2.53, 2.93, 3.27637300381622]
Z = [0, 0.03, 0.3, 0.4, 0.52, 0.7, 0.95, 1.25, 1.45, 1.75, 2.04, 2.14, 2.21, 2.28, 2.38, 2.4384]
NR = [5, 7, 2, 2, 15, 18, 5, 5, 14, 16, 38, 16, 14]
NZ = [3, 27, 10, 12, 18, 10, 12, 8, 12, 12, 5, 4, 4, 5, 3]
PURIFIER = (3, 4)            # the purifier fills the blocks i < 3 (r < 0.137) and j < 4 (z < 0.52)
INTAKE = (1, 2)              # levels whose purifier side is the intake band, z 0.03-0.40 (the rest is housing)
OUTLET = 1                   # the block whose floor at z 0.52 is the outlet ring, r 0.05-0.12
HALF = math.radians(2.5)
FAN = dict(r=(0.15, 0.76), z=(2.14, 2.28))


def hdr(o):
    return 'FoamFile\n{ version 2.0; format ascii; class dictionary; object ' + o + '; }\n'


def main(case):
    d = Path(case) / 'system'
    d.mkdir(parents=True, exist_ok=True)
    per = 2 * len(R) - 1                        # vertices per level: the axis, then each radius's -y and +y

    def v(i, j, side):                          # vertex index at radius R[i], height Z[j]; side 0 is -y, 1 is +y
        return j * per + (0 if i == 0 else 2 * i - 1 + side)

    verts = []
    for z in Z:
        verts.append((0.0, 0.0, z))
        for r in R[1:]:
            c, s = r * math.cos(HALF), r * math.sin(HALF)
            verts += [(c, -s, z), (c, s, z)]
    blocks = [(i, j) for j in range(len(Z) - 1) for i in range(len(R) - 1)
              if not (i < PURIFIER[0] and j < PURIFIER[1])]
    patch = {n: [] for n in ['wedgeMinus', 'wedgePlus', 'floor', 'ceiling', 'wall', 'axis', 'intake', 'outlet',
                             'housing']}
    out = []
    for i, j in blocks:
        lm, hm, hp, lp = v(i, j, 0), v(i + 1, j, 0), v(i + 1, j, 1), v(i, j, 1)
        LM, HM, HP, LP = v(i, j + 1, 0), v(i + 1, j + 1, 0), v(i + 1, j + 1, 1), v(i, j + 1, 1)
        out.append(f'hex ({lm} {hm} {hp} {lp} {LM} {HM} {HP} {LP}) ({NR[i]} 1 {NZ[j]}) simpleGrading (1 1 1)')
        patch['wedgeMinus'].append((lm, hm, HM, LM))
        patch['wedgePlus'].append((lp, LP, HP, hp))
        bottom, top, inner, outer = (lm, lp, hp, hm), (LM, HM, HP, LP), (lm, LM, LP, lp), (hm, hp, HP, HM)
        if j == 0:
            patch['floor'].append(bottom)
        elif j == PURIFIER[1] and i < PURIFIER[0]:
            patch['outlet' if i == OUTLET else 'housing'].append(bottom)
        if j == len(Z) - 2:
            patch['ceiling'].append(top)
        if i == len(R) - 2:
            patch['wall'].append(outer)
        if i == 0:
            patch['axis'].append(inner)
        elif i == PURIFIER[0] and j < PURIFIER[1]:
            patch['intake' if j in INTAKE else 'housing'].append(inner)
    s = hdr('blockMeshDict') + 'mergeType points;\nconvertToMeters 1;\nvertices\n(\n'
    s += ''.join(f'({x!r} {y!r} {z!r})\n' for x, y, z in verts)
    s += ');\nblocks\n(\n' + '\n'.join(out) + '\n);\nedges ();\nboundary\n(\n'
    for n, faces in patch.items():
        kind = {'wedgeMinus': 'wedge', 'wedgePlus': 'wedge', 'axis': 'empty', 'intake': 'patch',
                'outlet': 'patch'}.get(n, 'wall')
        s += n + '\n{ type ' + kind + '; faces\n(\n' + ''.join('(%d %d %d %d)\n' % f for f in faces) + '); }\n'
    s += ');\n'
    (d / 'blockMeshDict').write_text(s)
    (r0, r1), (z0, z1) = FAN['r'], FAN['z']
    (d / 'topoSetDict').write_text(
        hdr('topoSetDict') + 'actions\n(\n'
        f'{{ name fanZone; type cellZoneSet; action new; source boxToCell; box (0 -1 {z0}) ({r1} 1 {z1}); }}\n'
        f'{{ name fanZone; type cellZoneSet; action delete; source boxToCell; box (-0.001 -1 {z0 - 0.001!r}) '
        f'({r0} 1 {z1 + 0.001!r}); }}\n);\n')
    cells = sum(NR[i] * NZ[j] for i, j in blocks)
    print(f'{case}: blockMeshDict and topoSetDict written, {cells} cells')


if __name__ == '__main__':
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(sys.argv[1])
