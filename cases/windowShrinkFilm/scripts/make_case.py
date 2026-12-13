#!/usr/bin/env python3
"""Write one run's case from scripts/design.json and template/.

    python3 scripts/make_case.py bare|film <caseDir> <meshDir> [--study-paths]          constant/, system/
    python3 scripts/make_case.py --fields bare|film <caseDir>                            0/ (after the mesh is final)

bare   the leaky bare window: the glass's face holds single glazing's surface temperature (U 5.5), and outdoor air
       at 0 C comes in through three slots in the glass (sill, meeting rail, head) at the published sash leak rate,
       the same mass leaving under the door; Allrun splits the slots and the undercut out of the glass and inner
       patches (system/topoSetDict.leaks, system/createPatchDict.leaks) before the fields are written
film   the shrink film over the trim: the same face holds the surface temperature U 3.0 gives; sealed, no leaks

The first stage copies <meshDir>/constant/polyMesh and writes constant/ (g, fvOptions, thermophysicalProperties,
turbulenceProperties) and system/ (controlDict, fvSchemes, fvSolution, decomposeParDict, topoSetDict, plane0,
monitors and, for bare, the leak dictionaries from template/). The second writes 0/ (T, U, p, p_rgh, k, omega, nut, alphat): the air
at rest at 15 C, p hydrostatic from the cell centres, every layeredWall face from its steady profile.

system/monitors is a coded function object compiled when the solve starts; it needs the house94 headers and library.
By default it points at this case's src/house94, $(LIB_SRC) and $(FOAM_USER_LIBBIN). --study-paths writes the paths
the solved runs had instead (/usr/lib/openfoam/openfoam2512/src, the study's copy of house94 and its user library
folder), which makes every file byte-identical to the solved runs' (see the README's Checks).
"""
import gzip
import json
import shutil
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
TOP = HERE.parent
TEMPLATE = TOP / 'template'
D = json.loads((HERE / 'design.json').read_text())
PATCHES = ['glass', 'facade', 'floor', 'ceiling', 'inner', 'desk', 'radiator']
LEAKS = ['leakSill', 'leakMeeting', 'leakHead', 'doorUndercut']
STUDY_PATHS = {'bare': {'@LIB_SRC@': '/usr/lib/openfoam/openfoam2512/src',
                        '@HOUSE94@': '/work/20261212-052555-133b/rework3/house94',
                        '@USER_LIBBIN@': '/home/solver/OpenFOAM/solver-v2512/platforms/linux64GccDPInt32Opt/lib'},
               'film': {'@LIB_SRC@': '/usr/lib/openfoam/openfoam2512/src',
                        '@HOUSE94@': '/work/20261212-052555-133b/rework/house94',
                        '@USER_LIBBIN@': '/home/solver/OpenFOAM/solver-v2512/platforms/linux64GccDPInt32Opt/lib'}}


def hdr(cls, obj):
    return f'FoamFile {{ version 2.0; format ascii; class {cls}; object {obj}; }}\n'


def g17(v):
    return f'{v:.17g}'


SURF = '''type surfaces; libs ("libsampling.so"); surfaceFormat vtk;
 formatOptions { vtk { format binary; } }
 fields (T U); interpolationScheme cell; writeControl adjustableRunTime;
 surfaces { section { type cuttingPlane; planeType pointAndNormal; pointAndNormalDict { point (0 0 0.5); normal (0 0 1); } interpolate false; } }
 '''


def fvoptions():
    opts = ''
    for n in ['sideWalls', 'furniture']:
        q = D[n]
        opts += (f'{n} {{ type cellLayers; selectionMode cellZone; cellZone ' + ('house' if n == 'sideWalls' else n)
                 + '; ' + ' '.join(f'{key} {g17(q[key])};' for key in ['areaPerVolume', 'h', 'Tinit'])
                 + ' layers (\n' + '\n'.join('(' + ' '.join(g17(v) for v in l) + ')' for l in q['layers'])
                 + '\n); }\n')
    q = D['radiator']
    opts += ('radiator { type trvRadiator; selectionMode cellZone; cellZone radiator; '
             + ' '.join(f'{key} {g17(q[key])};' for key in ['Q50', 'n', 'Crad', 'cw', 'Tsupply', 'qNom', 'Tclose',
                                                             'Xp', 'fMax', 'tauSen', 'TradInit', 'TsenInit',
                                                             'sensorRadius'])
             + ' '.join(key + ' (' + ' '.join(g17(v) for v in q[key]) + ');'
                        for key in ['roomMin', 'roomMax', 'sensorPoint']) + ' }\n')
    opts += ('radFinsDrag { type explicitPorositySource; explicitPorositySourceCoeffs { selectionMode cellZone; '
             'cellZone radFins; type DarcyForchheimer; d (1e7 0 0); f (1e4 0 0); coordinateSystem { type cartesian; '
             'origin (0 0 0); coordinateRotation { type axesRotation; e1 (1 0 0); e2 (0 1 0); } } } }\n')
    return hdr('dictionary', 'fvOptions') + opts + 'buoyancyTurb { type buoyancyTurbSource; selectionMode all; }\n'


def control_dict(run):
    functions = '''budget { type houseBudget; libs ("libhouse94.so"); boxMin (0 0 -1); boxMax (3.6 2.7 2);
 zones { room { min (0 0 -1); max (3.6 2.7 2); } low { min (0 0 -1); max (3.6 0.3 2); } }
 gains (radiatorPower sideWallsPower furniturePower); extra (radiatorWater); stores (sideWallsStored furnitureStored); executeControl timeStep; writeControl timeStep; }
 '''
    functions += ('planeEarly { ' + SURF + 'timeStart 0; timeEnd 120; writeInterval 0.1; }\nplaneLate { ' + SURF
                  + 'timeStart 120; writeInterval 0.25; }\n')
    if run == 'film':
        functions += '''wallFaces { type surfaces; libs ("libsampling.so"); surfaceFormat vtk; formatOptions { vtk { format binary; } } fields (T); writeControl adjustableRunTime; writeInterval 1;
 surfaces { glass { type patch; patches (glass); interpolate false; } facade { type patch; patches (facade); interpolate false; } } }
 #include "monitors"
 '''
    else:
        functions += ('wallFaces { type surfaces; libs ("libsampling.so"); surfaceFormat vtk; formatOptions { vtk { '
                      'format binary; } } fields (T U); writeControl adjustableRunTime; writeInterval 1;\n surfaces { '
                      + ' '.join(f'{p} {{ type patch; patches ({p}); interpolate false; }}' for p in LEAKS)
                      + ' glass { type patch; patches (glass); interpolate false; } facade { type patch; patches '
                      '(facade); interpolate false; } } }\n #include "monitors"\n ')
    return hdr('dictionary', 'controlDict') + '''application buoyantPimpleFoam; startFrom startTime; startTime 0; stopAt endTime; endTime 300;
 deltaT 0.001; adjustTimeStep yes; maxCo 1; maxDeltaT 0.05;
 writeControl adjustableRunTime; writeInterval 60; purgeWrite 0;
 writeFormat ascii; writePrecision 12; writeCompression on; timeFormat general; timePrecision 12; runTimeModifiable false;
 libs ("libhouse94.so");
 functions {\n''' + functions + '}\n'


def stage_case(run, case, mesh, study_paths):
    case, mesh = Path(case), Path(mesh)
    for sub in ['constant', 'system']:
        (case / sub).mkdir(parents=True, exist_ok=True)

    def w(p, s):
        (case / p).write_text(s)

    shutil.copytree(mesh / 'constant/polyMesh', case / 'constant/polyMesh', dirs_exist_ok=True)
    for f in ['thermophysicalProperties', 'turbulenceProperties']:
        shutil.copy(TEMPLATE / 'constant' / f, case / 'constant' / f)
    shutil.copy(TEMPLATE / 'system/fvSchemes', case / 'system/fvSchemes')
    w('constant/g', hdr('uniformDimensionedVectorField', 'g') + 'dimensions [0 1 -2 0 0 0 0]; value (0 -9.81 0);\n')
    w('constant/fvOptions', fvoptions())
    w('system/topoSetDict', hdr('dictionary', 'topoSetDict') + '''actions (
 { name house; type cellZoneSet; action new; source boxToCell; box (0 0 -1) (3.6 2.7 2); }
 { name furniture; type cellZoneSet; action new; source boxToCell; box (0.3 0 -1) (3.6 1.2 2); }
 { name radFins; type cellZoneSet; action new; source boxToCell; box (3.51 0.15 -1) (3.55 0.75 2); }
 { name radFront; type cellZoneSet; action new; source boxToCell; box (3.47 0.15 -1) (3.49 0.75 2); }
 { name radiator; type cellZoneSet; action new; source boxToCell; box (3.47 0.15 -1) (3.49 0.75 2); }
 { name radiator; type cellZoneSet; action add; source boxToCell; box (3.51 0.15 -1) (3.55 0.75 2); }
 );\n''')
    w('system/decomposeParDict', hdr('dictionary', 'decomposeParDict') + 'numberOfSubdomains 2; method scotch;\n')
    w('system/fvSolution', hdr('dictionary', 'fvSolution') + '''solvers {
 "rho.*" { solver PCG; preconditioner DIC; tolerance 0; relTol 0; }
 p_rgh { solver GAMG; smoother DICGaussSeidel; tolerance 1e-8; relTol 0.01; }
 p_rghFinal { $p_rgh; tolerance 1e-7; relTol 0; maxIter 100; }
 "(U|h|e|k|omega)" { solver PBiCGStab; preconditioner DILU; tolerance 1e-7; relTol 0.1; }
 "(U|h|e|k|omega)Final" { $U; relTol 0; }
 }
 PIMPLE { momentumPredictor yes; nOuterCorrectors 2; nCorrectors 2; nNonOrthogonalCorrectors 0; pRefPoint (2.2 2.5 0.5); pRefValue 1e5; }
 relaxationFactors { equations { ".*" 1; } }
 ''')
    w('system/plane0', hdr('dictionary', 'plane0') + 'functions { plane0 { ' + SURF + 'writeInterval 0.1; } }\n')
    w('system/controlDict', control_dict(run))
    paths = STUDY_PATHS[run] if study_paths else {'@LIB_SRC@': '$(LIB_SRC)', '@HOUSE94@': str(TOP / 'src/house94'),
                                                  '@USER_LIBBIN@': '$(FOAM_USER_LIBBIN)'}
    text = (TEMPLATE / f'system/monitors.{run}').read_text()
    for k, v in paths.items():
        text = text.replace(k, v)
    w('system/monitors', text)
    if run == 'bare':
        for f in ['topoSetDict.leaks', 'createPatchDict.leaks']:
            shutil.copy(TEMPLATE / 'system' / f, case / 'system' / f)
    w(run + '.foam', '')


def read_foam_list(path, dtype):
    """An ASCII polyMesh list (points, faces, owner, neighbour), plain or gzipped."""
    path = Path(path)
    if not path.exists():
        path = Path(str(path) + '.gz')
    lines = (gzip.open(path, 'rt') if path.suffix == '.gz' else open(path)).read().split('\n')
    start = next(k for k, l in enumerate(lines) if l.startswith('// * *'))
    i = next(k for k in range(start, len(lines)) if lines[k].strip().isdigit())
    n = int(lines[i])
    items = lines[i + 2:i + 2 + n]
    if dtype == 'points':
        return np.array([[float(v) for v in l.strip('()').split()] for l in items])
    if dtype == 'faces':
        return [[int(v) for v in l[l.index('(') + 1:-1].split()] for l in items]
    return np.array([int(l) for l in items])


def cell_centres(case):
    """The mean of each cell's points (every cell is a rectangular hex, so this is its centroid). The points are
    taken in single precision, as the study's setup read them (through VTK): its 0/p then comes out byte for byte;
    in double precision 0/p differs in the 12th digit (1e-7 Pa) in two thirds of the cells, and p_rgh not at all."""
    pm = Path(case) / 'constant/polyMesh'
    pts = read_foam_list(pm / 'points', 'points').astype(np.float32).astype(np.float64)
    faces = read_foam_list(pm / 'faces', 'faces')
    own = read_foam_list(pm / 'owner', 'labels')
    nei = read_foam_list(pm / 'neighbour', 'labels')
    ncell = own.max() + 1
    cpts = [set() for _ in range(ncell)]
    for f, o in enumerate(own):
        cpts[o].update(faces[f])
    for f, n in enumerate(nei):
        cpts[n].update(faces[f])
    return np.array([pts[sorted(s)].mean(axis=0) for s in cpts])


def stage_fields(run, case):
    case = Path(case)
    (case / '0').mkdir(exist_ok=True)
    C = cell_centres(case)
    types = {'U': '{ type noSlip; }', 'p_rgh': '{ type fixedFluxPressure; value uniform 1e5; }',
             'p': '{ type calculated; value uniform 1e5; }',
             'k': '{ type kLowReWallFunction; value uniform 1e-5; }',
             'omega': '{ type omegaWallFunction; value uniform 0.0577; }',
             'nut': '{ type nutkWallFunction; value uniform 0; }',
             'alphat': '{ type compressible::alphatJayatillekeWallFunction; Prt 0.85; value uniform 0; }'}
    dims = {'T': ('[0 0 0 1 0 0 0]', 'uniform 288.15'), 'U': ('[0 1 -1 0 0 0 0]', 'uniform (0 0 0)'),
            'p': ('[1 -1 -2 0 0 0 0]', None), 'p_rgh': ('[1 -1 -2 0 0 0 0]', None),
            'k': ('[0 2 -2 0 0 0 0]', 'uniform 1e-5'), 'omega': ('[0 0 -1 0 0 0 0]', 'uniform 0.0577'),
            'nut': ('[0 2 -1 0 0 0 0]', 'uniform 0'), 'alphat': ('[1 -1 -1 0 0 0 0]', 'uniform 0')}
    R = 8314.46261815324 / 28.96
    p = 1e5 * np.exp(-9.81 * C[:, 1] / (R * 288.15))
    rho = p / (R * 288.15)
    leak = leak_entries() if run == 'bare' else {}
    for name, (dim, val) in dims.items():
        if val is None:
            a = p if name == 'p' else p + rho * 9.81 * C[:, 1]
            val = 'nonuniform List<scalar>\n' + str(len(a)) + '\n(\n' + '\n'.join(f'{v:.12g}' for v in a) + '\n)'
        b = []
        for n in PATCHES:
            if name == 'T':
                if n in ['desk', 'radiator']:
                    bc = '{ type zeroGradient; }'
                else:
                    q = D['windows'][run] if n == 'glass' else D[n]
                    bc = ('{ type layeredWall; kappaMethod fluidThermo; value uniform 288.15; '
                          + ' '.join(f'{k} {g17(q[k])};' for k in ['Rsi', 'Rback', 'Tback', 'Tinit'])
                          + ' layers (\n' + '\n'.join('(' + ' '.join(g17(v) for v in l) + ')' for l in q['layers'])
                          + '\n); }')
            else:
                bc = types[name]
            b.append(n + ' ' + bc)
        text = (hdr('volVectorField' if name == 'U' else 'volScalarField', name)
                + f'dimensions {dim};\ninternalField {val};\nboundaryField {{\n' + '\n'.join(b)
                + '\nfrontAndBack { type empty; }\n')
        if leak:
            text += '\n' + '\n'.join(f'{p} {leak[p][name]}' for p in LEAKS) + '\n'
        (case / '0' / name).write_text(text + '}\n')


def leak_entries():
    """The leak patches' boundary conditions: a fixed mass flow of outdoor air (0 C, at outdoor density) normal to
    each slot, the same total mass out through the undercut; inlet turbulence at 1% intensity with the slot's height
    as its mixing length."""
    L = D['leaks']
    rho = L['wind']['rho_out']
    flows = {s['patch']: (s['mass_kg_s'], s['velocity_m_s'], s['y'][1] - s['y'][0]) for s in L['slots'].values()}
    o = L['outlet']
    flows[o['patch']] = (-o['mass_kg_s'], o['velocity_m_s'], o['y'][1] - o['y'][0])
    out = {}
    for p, (m, v, ell) in flows.items():
        k = 1.5 * (0.01 * v) ** 2
        om = k ** 0.5 / (0.09 ** 0.25 * ell)
        inlet = m > 0
        out[p] = {
            'U': f'{{ type flowRateInletVelocity; massFlowRate constant {g17(m)}; rho rho; rhoInlet {g17(rho)}; '
                 'value uniform (0 0 0); }',
            'T': (f'{{ type fixedValue; value uniform {L["T_in_K"]:g}; }}' if inlet else
                  f'{{ type inletOutlet; inletValue uniform {D["start"]["T_air_K"]:g}; value uniform '
                  f'{D["start"]["T_air_K"]:g}; }}'),
            'k': (f'{{ type fixedValue; value uniform {g17(k)}; }}' if inlet else
                  f'{{ type inletOutlet; inletValue uniform {g17(k)}; value uniform {g17(k)}; }}'),
            'omega': (f'{{ type fixedValue; value uniform {g17(om)}; }}' if inlet else
                      f'{{ type inletOutlet; inletValue uniform {g17(om)}; value uniform {g17(om)}; }}'),
            'p': '{ type calculated; value uniform 100000; }',
            'p_rgh': '{ type fixedFluxPressure; value uniform 100000; }',
            'nut': '{ type calculated; value uniform 0; }',
            'alphat': '{ type calculated; value uniform 0; }'}
    return out


if __name__ == '__main__':
    a = sys.argv[1:]
    if a[:1] == ['--fields'] and len(a) == 3 and a[1] in ('bare', 'film'):
        stage_fields(a[1], a[2])
    elif len(a) in (3, 4) and a[0] in ('bare', 'film') and (len(a) == 3 or a[3] == '--study-paths'):
        stage_case(a[0], a[1], a[2], len(a) == 4)
    else:
        sys.exit(__doc__)
