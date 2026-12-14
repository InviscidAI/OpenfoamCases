#!/usr/bin/env python3
"""Write one run's dictionaries and fields.

    python3 scripts/make_case.py shut|tilted <case>
    python3 scripts/make_case.py --initial shut|tilted <case>

The first form writes <case>/constant (fvOptions, g, thermophysicalProperties, turbulenceProperties), <case>/system
(controlDict, fvSchemes, fvSolution, decomposeParDict, topoSetDict, setFieldsDict, initialPlanes, initialPressure)
and <case>/0 (U, p_rgh, p, T, rho, k, omega, nut, alphat, smoke, uniform), from scripts/design.json and template/,
once <case>/constant/polyMesh is written (scripts/make_mesh.py). topoSet then makes the zones and setFields puts the
outside wall's bands and the outdoor space at 0 C.

The second form runs after `postProcess -func writeCellCentres -time 0` and writes the starting pressure as the study
did, in two steps that are kept apart so the files come out byte for byte:
  1. (the rework) rho and p in every cell from p_rgh = 1e5 Pa with an ideal-gas hydrostatic density,
     rho = 1e5 / (R T + g y), p = rho R T, T 293.15 K in the room (x < 8) and 273.15 K beyond, R = 8314.46261815324 /
     28.96546; written to 15 digits;
  2. (rework2, the outdoor boundary's fix) the outdoor patch's p0 face by face, and p in the outdoor space's and the
     bands' cells, set to still 0 C air's barometric pressure, 1e5 exp(-9.81 y / (287.05 x 273.15)), from the face
     and cell centres; p rewritten to 17 digits.
It then deletes 0/C, Cx, Cy and Cz.

shut    every window shut: the window is glass in the outside wall's room face; the hood draws 148 cfm
        (0.01749259 m3/s per metre) against the house at about -40 Pa; outdoor air comes in only at the leak band
tilted  the tilt-and-turn window on tilt: the window's band through the wall (y 1.33-2.10) is open, a porous zone
        holding EN 15242's free area; the hood draws 238 cfm (0.02805824 m3/s per metre)

These are the study's dictionaries: run on the study's solved meshes this writes the solved runs' constant/, system/
and 0/ (U, k, omega, nut, alphat, smoke, rho after --initial, and T after setFields) byte for byte. p and p_rgh match
the solved runs' to the last digits only: p in 4,702 (shut) and 4,769 (tilted) cells differs by up to 1.0e-10 Pa, as
the rework's own initialisation script was not downloaded and this one rounds a few values the other way, and 10 of
the 138 faces of p0 differ by one unit in the last place (numpy's exp). controlDict and the
schemes are the study's files, copied from template/. controlDict's coded monitor (`diagnostics`) holds every run at
60 s until a file `operator_end` holding the end time exists in the folder above the case (the study's 60 s check
and cost cap); Allrun writes it, 600, before the solve.
"""
import json
import re
import shutil
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
TOP = HERE.parent
DESIGN = json.loads((HERE / 'design.json').read_text())
R = 8314.46261815324 / 28.96546
PATCHES = ['frontBack', 'floor', 'bandWalls', 'outdoorWalls', 'outdoor', 'ceiling', 'rangeWall', 'hood', 'range',
           'outsideWall', 'sofa', 'pan', 'glass', 'duct', 'cabinet', 'table', 'chair']
TILTED_PATCHES = ['frame', 'sashOuter']


def hdr(o, cl='dictionary'):
    return f'FoamFile\n{{version 2.0; format ascii; class {cl}; object {o};}}\n'


def write(c, path, text):
    (c / path).parent.mkdir(parents=True, exist_ok=True)
    (c / path).write_text(text)


def porous(name, d, f):
    return f'''{name}Porosity
{{ type explicitPorositySource; explicitPorositySourceCoeffs {{ selectionMode cellZone; cellZone {name}; type DarcyForchheimer; d ({d:.16g} {d:.16g} {d:.16g}); f ({f:.16g} {f:.16g} {f:.16g}); coordinateSystem {{ type cartesian; origin (0 0 0); coordinateRotation {{ type axesRotation; e1 (1 0 0); e2 (0 1 0); }} }} }} }}
{name}Calm {{ type scalarFixedValueConstraint; selectionMode cellZone; cellZone {name}; fieldValues {{ k 1e-10; }} }}
'''


def source(field, val):
    return (f'pan{field} {{ type scalarSemiImplicitSource; selectionMode cellZone; cellZone panSource; volumeMode '
            f'absolute; sources {{ {field} ({val:.16g} 0); }} }}')


def fields(c, run):
    q = DESIGN['runs'][run]['Q_per_m_m3s'] * .01                      # the duct's flow through the 0.01 m deep mesh
    patches = PATCHES + (TILTED_PATCHES if run == 'tilted' else [])
    for field, dim, initial in [('U', '0 1 -1 0 0 0 0', '(0 0 0)'), ('T', '0 0 0 1 0 0 0', '293.15'),
                                ('p_rgh', '1 -1 -2 0 0 0 0', '100000'), ('p', '1 -1 -2 0 0 0 0', '100000'),
                                ('rho', '1 -3 0 0 0 0 0', '1.2754'), ('k', '0 2 -2 0 0 0 0', '1.5e-6'),
                                ('omega', '0 0 -1 0 0 0 0', '0.22360679775'), ('nut', '0 2 -1 0 0 0 0', '0'),
                                ('alphat', '1 -1 -1 0 0 0 0', '0'), ('smoke', '0 0 0 0 0 0 0', '0')]:
        bc = []
        for patch in patches:
            b = 'type zeroGradient;'
            if patch == 'frontBack':
                b = 'type empty;'
            elif field == 'U':
                if patch == 'duct':
                    b = f'type flowRateOutletVelocity; volumetricFlowRate {q:.16g}; value uniform (0 0 0);'
                elif patch == 'outdoor':
                    b = 'type pressureInletOutletVelocity; value uniform (0 0 0);'
                elif patch == 'outdoorWalls':
                    b = 'type slip;'
                else:
                    b = 'type noSlip;'
            elif field == 'p_rgh':
                if patch == 'outdoor':
                    b = 'type prghTotalPressure; p0 uniform 100000; rho rho; value uniform 100000;'
                else:
                    b = 'type fixedFluxPressure; value uniform 100000;'
            elif field == 'T':
                if patch in ['outdoor', 'duct']:
                    b = (f'type inletOutlet; inletValue uniform {273.15 if patch == "outdoor" else 293.15}; '
                         f'value uniform {initial};')
                elif patch in ['floor', 'ceiling', 'rangeWall', 'outsideWall', 'glass']:
                    v = 273.15 + DESIGN['glass']['face_C'] if patch == 'glass' else 293.15
                    b = f'type fixedValue; value uniform {v:.16g};'
            elif field in ['k', 'omega']:
                if patch in ['outdoor', 'duct']:
                    b = f'type inletOutlet; inletValue uniform {initial}; value uniform {initial};'
                elif patch != 'outdoorWalls':
                    b = f'type {"kqRWallFunction" if field == "k" else "omegaWallFunction"}; value uniform {initial};'
            elif field in ['nut', 'alphat']:
                if patch in ['outdoor', 'duct', 'outdoorWalls']:
                    b = 'type calculated; value uniform 0;'
                else:
                    b = (f'type {"nutkWallFunction" if field == "nut" else "compressible::alphatWallFunction"}; '
                         f'value uniform 0;')
            elif field == 'smoke' and patch in ['outdoor', 'duct']:
                b = 'type inletOutlet; inletValue uniform 0; value uniform 0;'
            bc.append(patch + ' { ' + b + ' }')
        write(c, '0/' + field, hdr(field, 'volVectorField' if field == 'U' else 'volScalarField') +
              f'dimensions [{dim}];\ninternalField uniform {initial};\nboundaryField\n{{\n' + '\n'.join(bc) + '\n}\n')


def setup(run, c):
    c = Path(c)
    if not (c / 'constant/polyMesh/boundary').exists():
        sys.exit(f'{c}: write the mesh first (scripts/make_mesh.py {run} {c})')
    fields(c, run)
    for f in ('thermophysicalProperties', 'turbulenceProperties'):
        shutil.copy(TOP / 'template/constant' / f, c / 'constant' / f)
    write(c, 'constant/g', hdr('g', 'uniformDimensionedVectorField') + 'dimensions [0 1 -2 0 0 0 0]; value (0 -9.81 0);')
    leak, slot = DESIGN['leak_band'], DESIGN['crack_band']
    opts = porous('leak', leak['d'], leak['f'])
    if run == 'tilted':
        opts += porous('slot', slot['d'], slot['f'])
    opts += source('h', DESIGN['pan']['heat_W_per_m'] * .01) + '\nbuoyancy { type buoyancyTurbSource; selectionMode all; }\n'
    write(c, 'constant/fvOptions', hdr('fvOptions') + opts)
    boxes = [('leak', (8, 0, 8.3, .04))] + ([('slot', (8, 1.33, 8.3, 2.1))] if run == 'tilted' else []) + \
            [('panSource', (.35, .96, .61, .99))]
    zones = []
    for z, (x, y, xx, yy) in boxes:
        zones.append(f'{{ name {z}Set; type cellSet; action new; source boxToCell; box ({x} {y} -1) ({xx} {yy} 1); }}\n'
                     f'{{ name {z}; type cellZoneSet; action new; source setToCellZone; set {z}Set; }}')
    write(c, 'system/topoSetDict', hdr('topoSetDict') + 'actions\n(\n' + '\n'.join(zones) + '\n);')
    write(c, 'system/setFieldsDict', hdr('setFieldsDict') + 'defaultFieldValues (); regions ( boxToCell { box (8 0 -1) '
          '(8.6 2.44 1); fieldValues ( volScalarFieldValue T 273.15 ); } );')
    for f in ('controlDict', 'fvSchemes', 'fvSolution'):
        shutil.copy(TOP / 'template/system' / f, c / 'system' / f)
    write(c, 'system/decomposeParDict', hdr('decomposeParDict') + 'numberOfSubdomains 2; method scotch;')
    text = (c / 'system/controlDict').read_text()
    fo = text[text.index('planesEarly {'):text.index('planesLate {')]
    write(c, 'system/initialPlanes', 'FoamFile {version 2.0; format ascii; class dictionary; object controlDict;}\n'
          'application postProcess; startFrom startTime; startTime 0; endTime 0; deltaT 1; writeControl timeStep; '
          'writeInterval 1; writeFormat binary;\nfunctions {\n' + fo + '}\n')
    write(c, 'system/initialPressure', 'FoamFile {version 2.0; format ascii; class dictionary; object controlDict;}\n'
          'application postProcess; startFrom startTime; startTime 0; endTime 0; deltaT 1; writeControl timeStep; '
          'writeInterval 1; writeFormat ascii;\nfunctions {initialPressure {type probes; libs ("libsampling.so"); '
          'fields (p); probeLocations ((7 1 .005) (8.45 1 .005)); interpolationScheme cell; writeControl timeStep; '
          'writeInterval 1;}}\n')
    print(f'{c}: {run} written')


def baro(y):
    return 1e5 * np.exp(-9.81 * y / (287.05 * 273.15))


def initial(run, c):
    c = Path(c)
    b = (c / '0/C').read_bytes()
    m = re.search(rb'internalField\s+nonuniform\s+List<vector>\s+(\d+)\s*\(', b)
    if m is None:
        sys.exit(f'{c}/0/C: expected the binary cell centres of writeCellCentres (writeFormat binary)')
    C = np.frombuffer(b, dtype='<f8', count=int(m[1]) * 3, offset=m.end()).reshape(-1, 3).copy()
    patch = b[b.index(b'outdoor\n'):]
    m = re.search(rb'value\s+nonuniform\s+List<vector>\s+(\d+)\s*\(', patch)
    Cf = np.frombuffer(patch, dtype='<f8', count=int(m[1]) * 3, offset=m.end()).reshape(-1, 3).copy()
    # 1. the rework: hydrostatic rho and p from p_rgh = 1e5
    T = np.where(C[:, 0] < 8, 293.15, 273.15)
    rho = 1e5 / (R * T + 9.81 * C[:, 1])
    p = rho * R * T
    for f, v in [('rho', rho), ('p', p)]:
        path = c / '0' / f
        s = path.read_text()
        s = re.sub(r'internalField uniform [^;]+;', f'internalField nonuniform List<scalar>\n{len(v)}\n(\n' +
                   '\n'.join(f'{x:.15g}' for x in v) + '\n);', s)
        path.write_text(s)
    # 2. rework2: the outdoor patch's p0 and the outdoor space's and bands' starting p, barometric
    path = c / '0/p_rgh'
    text = path.read_text()
    p0 = baro(Cf[:, 1])
    text = text.replace('p0 uniform 100000;', f'p0 nonuniform List<scalar>\n{len(p0)}\n(\n' +
                        '\n'.join(f'{x:.17g}' for x in p0) + '\n);')
    path.write_text(text)
    path = c / '0/p'
    text = path.read_text()
    m = re.search(r'internalField nonuniform List<scalar>\s+(\d+)\s*\((.*?)\)\s*;', text, re.S)
    p = np.array(m[2].split(), dtype=float)
    assert len(p) == len(C)
    outdoor = (C[:, 0] >= 8.30) & (C[:, 0] <= 8.60)
    bands = (C[:, 0] >= 8) & (C[:, 0] < 8.30) & ((C[:, 1] < .04) | ((run == 'tilted') & (C[:, 1] >= 1.33) &
                                                                     (C[:, 1] < 2.10)))
    mask = outdoor | bands
    p[mask] = baro(C[mask, 1])
    text = text[:m.start()] + f'internalField nonuniform List<scalar>\n{len(p)}\n(\n' + \
        '\n'.join(f'{x:.17g}' for x in p) + '\n);' + text[m.end():]
    path.write_text(text)
    for f in ('C', 'Cx', 'Cy', 'Cz'):
        (c / '0' / f).unlink(missing_ok=True)
    print(f'{c}: starting rho and p written; {int(mask.sum())} outdoor and band cells and {len(p0)} outdoor faces '
          f'barometric, p0 {p0.max():.6f} to {p0.min():.6f} Pa')


if __name__ == '__main__':
    a = sys.argv[1:]
    init = bool(a) and a[0] == '--initial'
    if init:
        a = a[1:]
    if len(a) != 2 or a[0] not in ('shut', 'tilted'):
        sys.exit(__doc__)
    (initial if init else setup)(*a)
