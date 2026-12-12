"""Write one run's dictionaries and, once its mesh exists, its 0/ fields.

    python3 scripts/make_case.py fan|still runs/<run> [--stop-file PATH]   constant/ and system/
    python3 scripts/make_case.py fan|still runs/<run> --fields              0/ and system/fvSolution

The first call copies template/ (what both runs share) and writes the run's constant/fvOptions and
system/controlDict; the second, after the mesh is written, writes 0/ and system/fvSolution, which need the cell
centres. These are the dictionaries the solved runs had: the study's make_case.py as edited during the study (the
enthalpy's convection made upwind, the temperature bounds logged every step, the solver changed to ovenClosedFoam),
written out in their final form.

fan     the dial at 325 F (435.93 K): the walls, the door, the fan cover and the air at t = 0 at 435.93 K; two force
        zones in the fan's channel behind the cover (fanUp, x 0-0.025, y 0.300-0.390, pushing up, and fanDown,
        y 0.100-0.190, pushing down), 0.0003499169082975133 N each on the one-cell-deep (0.01 m) mesh, ramped from
        0 at t = 0 to full at 1 s; and the channel's cells (x 0-0.025, y 0.095-0.395) held at 435.93 K, standing for
        the heating ring under its thermostat
still   the dial at 350 F (449.82 K): the walls, the door, the cover and the air at t = 0 at 449.82 K; no force and
        no ring, the cover a passive plate
Both    the skin held at 277.59 K (40 F); the pan adiabatic; the air at rest, its pressure hydrostatic with 1e5 Pa
        at the ceiling.

--stop-file  the abort function object's file (stopNow), by default <run dir>/STOP_NOW, as the study wrote it.
"""
import argparse
import re
import shutil
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent.parent
SET_T = {'fan': 435.93, 'still': 449.82}    # 325 F and 350 F
SKIN_T = 277.59                             # 40 F
FORCE = 0.0003499169082975133               # N per force zone on the 0.01 m deep mesh, fitted in the study's pilots
R_AIR = 8314.462618 / 28.96
G = 9.81
WALLS = ['back', 'door', 'floor', 'ceiling', 'cover', 'pan', 'skinUpper', 'skinLower']


def header(obj, cls='dictionary'):
    return f'FoamFile\n{{ version 2.0; format ascii; class {cls}; object {obj}; }}\n'


def write(path, obj, text, cls='dictionary'):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(header(obj, cls) + text)


SURFACE = '''clipPlane {
 type surfaces; libs (sampling); writeControl writeTime; surfaceFormat vtk;
 formatOptions { vtk { format ascii; compression true; } }
 fields (T U k p_rgh); interpolationScheme cell;
 surfaces ( section { type cuttingPlane; planeType pointAndNormal; pointAndNormalDict { point (0.25 0.245 0.005); normal (0 0 1); } interpolate false; } );
}
'''


def dictionaries(run, case, stop_file):
    T = SET_T[run]
    shutil.copytree(HERE / 'template', case, dirs_exist_ok=True)
    (case / 'case.foam').touch()
    opt = 'buoyancy { type buoyancyTurbSource; selectionMode all; }\n'
    if run == 'fan':
        for zone, sgn in [('fanUp', 1), ('fanDown', -1)]:
            opt += f'''{zone} {{ type vectorSemiImplicitSource; selectionMode cellZone; cellZone {zone}; volumeMode absolute;
 sources {{ U {{ explicit table
 (
 (0 (0 0 0))
 (1 (0 {sgn * FORCE} 0))
 (1000 (0 {sgn * FORCE} 0))
 ); implicit none; }} }} }}
'''
        opt += f'ring {{ type meteredTemperatureConstraint; selectionMode cellZone; cellZone channel; mode uniform; temperature {T}; }}\n'
    write(case / 'constant/fvOptions', 'fvOptions', opt)
    write(case / 'system/controlDict', 'controlDict', f'''application ovenClosedFoam;
startFrom startTime; startTime 0; stopAt endTime; endTime 120;
deltaT 0.001; adjustTimeStep yes; maxCo 1; maxDeltaT 0.02;
writeControl adjustableRunTime; writeInterval 0.25; purgeWrite 0;
writeFormat binary; writePrecision 10; writeCompression off;
timeFormat general; timePrecision 10; runTimeModifiable false;
libs ("libovenToolsProduction.so");
functions {{
 temperatureBounds {{ type fieldMinMax; libs (fieldFunctionObjects); fields (T); mode magnitude; location yes; log yes; executeControl timeStep; executeInterval 1; writeControl timeStep; writeInterval 1; }}
 monitor {{ type ovenMonitor; libs ("libovenToolsProduction.so"); setTemperature {T}; executeControl timeStep; executeInterval 1; writeControl writeTime; }}
 stopNow {{ type abort; libs (utilityFunctionObjects); file "{stop_file}"; action writeNow; }}
 {SURFACE}
}}
''')


def cell_centres(poly):
    """Cell centres as the study took them, with VTK's cell centres through pyvista's OpenFOAM reader, so that 0/p and
    the reference cell come out the same to the last digit: the points read as 32-bit floats; a hexahedron's centre
    the sum of its points times 1/8 and a prism's at VTK's parametric centre (0.333333, 0.333333, 0.5), each summed
    in double from its z = 0 face's points in stored order and then their partners at z = 0.01; and for the eight
    cells merge_thin_cells.py joined (10 points each), the centre of their bounding box. The differences from a
    plain mean are below 0.3 mm and touch only the starting hydrostatic pressure (by under 0.003 Pa)."""
    pts = np.array([[float(v) for v in a.split()] for a in
                    re.findall(r'\(([-+0-9.eE]+\s+[-+0-9.eE]+\s+[-+0-9.eE]+)\)', (poly / 'points').read_text())])
    pts = pts.astype(np.float32).astype(np.float64)
    faces = [list(map(int, a.split())) for a in re.findall(r'\d+\(([^()]*)\)', (poly / 'faces').read_text())]

    def labels(name):
        s = (poly / name).read_text()
        return np.array([int(v) for v in s[s.index('(') + 1:s.rindex(')')].split()])

    own, nei = labels('owner'), labels('neighbour')
    cell_faces = {}
    for i in range(len(faces)):
        cell_faces.setdefault(own[i], []).append(i)
        if i < len(nei):
            cell_faces.setdefault(nei[i], []).append(i)
    third = 0.333333
    wedge = [(1.0 - third - third) * (1.0 - .5), third * (1.0 - .5), third * (1.0 - .5)]
    out = np.empty((len(cell_faces), 3))
    for c in range(len(cell_faces)):
        ids = sorted(set(v for i in cell_faces[c] for v in faces[i]))
        bottom = next(faces[i] for i in cell_faces[c] if pts[faces[i], 2].max() < 1e-9)
        if len(bottom) not in (3, 4):
            q = pts[ids]
            out[c] = (q.min(0) + q.max(0)) / 2
            continue
        top = [next(j for j in ids if pts[j, 2] > 1e-9 and (pts[j, :2] == pts[v, :2]).all()) for v in bottom]
        w = [.125] * 4 if len(bottom) == 4 else wedge
        x = np.zeros(3)
        for v, wi in zip(bottom + top, w + w):
            x = x + pts[v] * wi
        out[c] = x
    return out


def fields(run, case):
    T = SET_T[run]
    cent = cell_centres(case / 'constant/polyMesh')
    # the cell nearest the middle of the ceiling: OpenFOAM wants a reference cell, but ovenClosedFoam does not pin
    # the pressure there (src/ovenClosedFoam/pEqn.H)
    ref = int(np.argmin(np.linalg.norm(cent - np.array([.25, .4899, .005]), axis=1)))
    # hydrostatic, 1e5 Pa at the ceiling (y = 0.49)
    p = 1e5 * np.exp(G * (.49 - cent[:, 1]) / (R_AIR * T))
    rho = p / (R_AIR * T)
    prgh = p + rho * G * cent[:, 1]

    def field(n, dims, val, typ, bc):
        internal = ('uniform ' + val if isinstance(val, str) else
                    'nonuniform List<scalar>\n' + str(len(val)) + '\n(\n' + '\n'.join('%.12g' % v for v in val) + '\n)')
        s = 'dimensions ' + dims + ';\ninternalField ' + internal + ';\nboundaryField\n{\nfrontAndBack { type empty; }\n'
        for w in WALLS:
            s += w + ' { ' + bc(w) + ' }\n'
        write(case / '0' / n, n, s + '}\n', typ)

    field('U', '[0 1 -1 0 0 0 0]', '(0 0 0)', 'volVectorField', lambda w: 'type fixedValue; value uniform (0 0 0);')
    field('T', '[0 0 0 1 0 0 0]', str(T), 'volScalarField',
          lambda w: 'type zeroGradient;' if w == 'pan' else
          f'type fixedValue; value uniform {SKIN_T if w.startswith("skin") else T};')
    field('p', '[1 -1 -2 0 0 0 0]', p, 'volScalarField', lambda w: 'type calculated; value uniform 1e5;')
    field('p_rgh', '[1 -1 -2 0 0 0 0]', prgh, 'volScalarField',
          lambda w: 'type fixedFluxPressure; value uniform 100004;')
    field('k', '[0 2 -2 0 0 0 0]', '1e-6', 'volScalarField', lambda w: 'type kqRWallFunction; value uniform 1e-6;')
    field('omega', '[0 0 -1 0 0 0 0]', '1', 'volScalarField', lambda w: 'type omegaWallFunction; value uniform 1;')
    field('nut', '[0 2 -1 0 0 0 0]', '0', 'volScalarField', lambda w: 'type nutUSpaldingWallFunction; value uniform 0;')
    field('alphat', '[1 -1 -1 0 0 0 0]', '0', 'volScalarField',
          lambda w: 'type compressible::alphatWallFunction; Prt 0.85; value uniform 0;')
    write(case / 'system/fvSolution', 'fvSolution', f'''solvers {{
 "rho.*" {{ solver diagonal; }}
 p_rgh {{ solver GAMG; tolerance 1e-6; relTol 0.01; smoother DICGaussSeidel; }}
 p_rghFinal {{ $p_rgh; relTol 0; }}
 "(U|h|k|omega)" {{ solver PBiCGStab; preconditioner DILU; tolerance 1e-7; relTol 0.05; }}
 "(U|h|k|omega)Final" {{ $U; relTol 0; }}
}}
PIMPLE {{ nOuterCorrectors 2; nCorrectors 2; nNonOrthogonalCorrectors 0; momentumPredictor yes; pRefCell {ref}; pRefValue {p[ref]:.12g}; }}
relaxationFactors {{ equations {{ "(U|h|k|omega)" 1; }} }}
''')


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('run', choices=sorted(SET_T))
    ap.add_argument('case')
    ap.add_argument('--fields', action='store_true')
    ap.add_argument('--stop-file')
    a = ap.parse_args()
    case = Path(a.case)
    if a.fields:
        fields(a.run, case)
    else:
        dictionaries(a.run, case, a.stop_file or str(case.resolve() / 'STOP_NOW'))
