#!/usr/bin/env python3
"""Write one run's case (constant/, system/ and 0/) from scripts/design.json and template/.

    python3 scripts/make_case.py open|shut|bandTest <caseDir> <meshDir> [--study-paths] [--first-solve]

open      the damper left open: the throat takes out 80 m3/h of the room's 4.0 m width (BRE's measured average for
          an unlit open chimney, adopted by SAP 10.2), 0.0055556 m3/s per metre
shut      the damper shut: 20 m3/h (SAP 2012's figure for a chimney fitted with a damper), 0.0013889 m3/s per metre
bandTest  the study's check of the gap band before the runs: isothermal at 0 C, no gravity, no wall heat, no stored
          heat, a fixed 2 Pa from the outdoor patch to the throat, 0-20 s, with the band's uncorrected F; the flow
          through it should be design.json's gap.check (the study measured 2.0% less and corrected F once, which is
          the F both runs use: gap.band_check)

Copies <meshDir>/constant/polyMesh and writes constant/ (g, fvOptions, thermophysicalProperties,
turbulenceProperties), system/ (controlDict, fvSchemes, fvSolution, decomposeParDict, topoSetDict, setFieldsDict and,
for the runs, monitors and initialPlaneDict) and 0/ (T, U, p, p_rgh, k, omega, nut, alphat; uniform: setFields then
puts the band and the outdoor space at 0 C, and each layeredWall face starts from its steady profile when first read).
This is the study's case script (its make_cases.py), every value unchanged.

system/monitors is a coded function object compiled when the solve starts; it needs the house94 headers and library.
By default it points at this case's src/house94, $(LIB_SRC) and $(FOAM_USER_LIBBIN). --study-paths writes the paths
the solved runs had instead (the study's copy of house94, /usr/lib/openfoam/openfoam2512/src and its user library
folder), which makes the files byte-identical to the solved runs' (see the README).

The solved runs were stopped at 60 s and continued from their 60 s writes, and the continuation changed two lines
that make no difference to a run from rest: controlDict's startFrom (startTime to latestTime, with the 60 s field
write moved to the top of the functions) and the monitor's first-step check (run when t < 1 rather than on the first
step the monitor sees). The files written by default are the continuation's, the runs' last. --first-solve writes
the first solve's (0-60 s) instead, as the study's case script wrote them.
"""
import json
import math
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
TOP = HERE.parent
TEMPLATE = TOP / 'template'
J = json.loads((HERE / 'design.json').read_text())
PATCHES = ['glass', 'facade', 'floor', 'ceiling', 'inner', 'fireplace', 'throat', 'gapWalls', 'outdoorWalls',
           'outdoor', 'sofa', 'frontAndBack']
STUDY_PATHS = {'@HOUSE94@': '/work/20261212-133953-54f1/house94',
               '@LIB_SRC@': '/usr/lib/openfoam/openfoam2512/src',
               '@USER_LIBBIN@': '/home/solver/OpenFOAM/solver-v2512/platforms/linux64GccDPInt32Opt/lib'}


def hdr(o, c='dictionary'):
    return f'FoamFile {{ version 2.0; format ascii; class {c}; object {o}; }}\n'


def layers(j):
    return 'layers (\n' + '\n'.join(' (' + ' '.join(format(v, '.17g') for v in row) + ')' for row in j['layers']) + '\n); '


def stage(mode, case, mesh, study_paths=False, first_solve=False):
    D, mesh = Path(case), Path(mesh)
    test = mode == 'bandTest'
    if (D / 'processors2').exists():
        raise SystemExit(f'{D} has been decomposed; remove it first')

    def write(p, s):
        q = D / p
        q.parent.mkdir(parents=True, exist_ok=True)
        q.write_text(s)

    shutil.copytree(mesh / 'constant/polyMesh', D / 'constant/polyMesh', dirs_exist_ok=True)
    (D / 'system').mkdir(parents=True, exist_ok=True)
    shutil.copy(TEMPLATE / 'system/fvSchemes', D / 'system/fvSchemes')
    for f in ['thermophysicalProperties', 'turbulenceProperties']:
        shutil.copy(TEMPLATE / 'constant' / f, D / 'constant' / f)
    Q = 0 if test else J['runs'][mode]['Q_per_m_m3s'] * .1          # the mesh is 0.1 m deep
    write('constant/g', hdr('g', 'uniformDimensionedVectorField') + 'dimensions [0 1 -2 0 0 0 0]; value (0 '
          + ('0' if test else '-9.81') + ' 0);\n')

    # fvOptions: the side walls and the furniture as stored heat in the cells, buoyancy production of k, and the
    # gap band's porosity with k held at 1e-10 in it
    opts = hdr('fvOptions')
    if not test:
        for name, zone in [('sideWalls', 'room'), ('furniture', 'furniture')]:
            j = J[name]
            opts += (f'{name} {{ type cellLayers; selectionMode cellZone; cellZone {zone}; '
                     f'areaPerVolume {j["areaPerVolume"]:.17g}; h {j["h"]}; Tinit {j["Tinit"]}; ' + layers(j) + '}\n')
        opts += 'buoyancyTurb { type buoyancyTurbSource; selectionMode all; }\n'
    F = J['gap']['F_forchheimer'] if test else J['gap']['band_check']['F_corrected_per_m']
    opts += f'''gapPorosity {{ type explicitPorositySource; selectionMode cellZone; cellZone gap;
 explicitPorositySourceCoeffs {{ selectionMode cellZone; cellZone gap; type DarcyForchheimer; DarcyForchheimerCoeffs {{ d (0 0 0); f ({F:.17g} {F:.17g} {F:.17g}); coordinateSystem {{ type cartesian; origin (0 0 0); coordinateRotation {{ type axesRotation; e1 (1 0 0); e2 (0 1 0); }} }} }} }} }}
gapK {{ type scalarFixedValueConstraint; selectionMode cellZone; cellZone gap; fieldValues {{ k 1e-10; }} }}\n'''
    write('constant/fvOptions', opts)

    write('system/topoSetDict', hdr('topoSetDict') + '''actions (
 { name room; type cellZoneSet; action new; source boxToCell; box (0 0 -1) (5 2.44 2); }
 { name furniture; type cellZoneSet; action new; source boxToCell; box (0.30 0 -1) (5 1.2 2); }
 { name gap; type cellZoneSet; action new; source boxToCell; box (-0.25 0.70 -1) (0 0.72 2); }
);\n''')
    write('system/decomposeParDict', hdr('decomposeParDict') + 'numberOfSubdomains 2; method scotch;\n')
    write('system/fvSolution', hdr('fvSolution') + '''solvers {
 "rho.*" { solver PCG; preconditioner DIC; tolerance 0; relTol 0; }
 p_rgh { solver GAMG; smoother DICGaussSeidel; tolerance 1e-8; relTol 0.01; }
 p_rghFinal { $p_rgh; tolerance 1e-7; relTol 0; maxIter 100; }
 "(U|h|e|k|omega)" { solver PBiCGStab; preconditioner DILU; tolerance 1e-7; relTol 0.1; }
 "(U|h|e|k|omega)Final" { $U; relTol 0; }
}
PIMPLE { momentumPredictor yes; nOuterCorrectors 2; nCorrectors 2; nNonOrthogonalCorrectors 0; }
relaxationFactors { equations { ".*" 1; } }\n''')

    # 0/: at rest; the room and firebox at 20 C (setFields puts the band and the outdoor space at 0 C); a calm
    # inflow at the outdoor patch, 1% of 0.1 m/s with a 0.01 m length, the same in both runs
    kval = 1.5 * (.01 * .1) ** 2
    om = math.sqrt(kval) / (.09 ** .25 * .01)
    dims = {'T': ('[0 0 0 1 0 0 0]', '273.15' if test else '293.15'), 'U': ('[0 1 -1 0 0 0 0]', '(0 0 0)'),
            'p_rgh': ('[1 -1 -2 0 0 0 0]', '1e5'), 'p': ('[1 -1 -2 0 0 0 0]', '1e5'),
            'k': ('[0 2 -2 0 0 0 0]', str(kval)), 'omega': ('[0 0 -1 0 0 0 0]', str(om)),
            'nut': ('[0 2 -1 0 0 0 0]', '0'), 'alphat': ('[1 -1 -1 0 0 0 0]', '0')}
    walls = {'U': 'type noSlip;', 'p_rgh': 'type fixedFluxPressure; value uniform 100000;',
             'p': 'type calculated; value uniform 100000;', 'k': f'type kLowReWallFunction; value uniform {kval};',
             'omega': f'type omegaWallFunction; value uniform {om};', 'nut': 'type nutkWallFunction; value uniform 0;',
             'alphat': 'type compressible::alphatJayatillekeWallFunction; Prt 0.85; value uniform 0;'}
    slip = {'U': 'type slip;', 'p_rgh': 'type fixedFluxPressure; value uniform 100000;',
            'p': 'type calculated; value uniform 100000;', 'k': 'type zeroGradient;', 'omega': 'type zeroGradient;',
            'nut': 'type calculated; value uniform 0;', 'alphat': 'type calculated; value uniform 0;'}
    for field, (dim, val) in dims.items():
        s = (hdr(field, 'volVectorField' if field == 'U' else 'volScalarField')
             + f'dimensions {dim}; internalField uniform {val};\nboundaryField {{\n')
        for n in PATCHES:
            if n == 'frontAndBack':
                bc = 'type empty;'
            elif n in ['outdoor', 'throat']:
                if field == 'T':
                    v = '273.15' if n == 'outdoor' or test else '293.15'
                    bc = f'type inletOutlet; inletValue uniform {v}; value uniform {v};'
                elif field == 'U':
                    bc = (f'type flowRateOutletVelocity; volumetricFlowRate constant {Q:.17g}; value uniform (0 0 0);'
                          if n == 'throat' and not test else 'type pressureInletOutletVelocity; value uniform (0 0 0);')
                elif field == 'p_rgh':
                    if n == 'throat':
                        bc = 'type fixedValue; value uniform 100000;' if test else \
                            'type fixedFluxPressure; value uniform 100000;'
                    else:
                        p0 = '100002' if test else '100000'
                        bc = f'type prghTotalPressure; p0 uniform {p0}; value uniform {p0};'
                elif field == 'p':
                    bc = 'type calculated; value uniform 100000;'
                elif field in ['k', 'omega']:
                    bc = f'type inletOutlet; inletValue uniform {val}; value uniform {val};'
                else:
                    bc = 'type calculated; value uniform 0;'
            elif field == 'T':
                if n in ['glass', 'facade', 'floor', 'ceiling', 'inner'] and not test:
                    j = J[n]
                    bc = ('type layeredWall; kappaMethod fluidThermo; ' + layers(j)
                          + ' '.join(f'{k} {j[k]:.17g};' for k in ['Rsi', 'Rback', 'Tback', 'Tinit'])
                          + ' value uniform 293.15;')
                else:
                    bc = 'type zeroGradient;'                   # fireplace, sofa, gapWalls, outdoorWalls: adiabatic
            elif n == 'outdoorWalls':
                bc = slip[field]
            else:
                bc = walls[field]
            s += n + ' { ' + bc + ' }\n'
        write('0/' + field, s + '}\n')
    write('system/setFieldsDict', hdr('setFieldsDict') + '''defaultFieldValues ( volScalarFieldValue T 293.15 );
regions ( boxToCell { box (-1 0 -1) (0 3 2); fieldValues ( volScalarFieldValue T 273.15 ); } );\n''')

    # controlDict: the throat's flow, the heat budget with the monitor zones, the section every 0.1 s to 120 s,
    # 0.25 s to 300 s and 1 s to 600 s, the glass and facade faces every 1 s, and the per-step monitor
    throat = ('throatFlow { type surfaceFieldValue; libs ("libfieldFunctionObjects.so"); regionType patch; '
              'name throat; operation sum; fields (phi); writeFields false; executeControl timeStep; '
              'writeControl timeStep; }\n')
    field60 = ('field60 { type writeObjects; libs ("libutilityFunctionObjects.so"); timeStart 60; timeEnd 60; '
               'writeControl adjustableRunTime; writeInterval 60; objects (".*"); writeOption autoWrite; }\n')
    rest = ''
    if not test:
        rest += '''budget { type houseBudget; libs ("libhouse94.so"); boxMin (0 0 -1); boxMax (5 2.44 2);
 zones { room { min (0 0 -1); max (5 2.44 2); } sofa { min (1.10 .05 -1); max (2.30 1.25 2); } feet { min (1.90 .05 -1); max (2.30 .15 2); } head { min (1.25 1.05 -1); max (1.45 1.25 2); } underSeat { min (1.10 0 -1); max (1.75 .15 2); } low15 { min (0 0 -1); max (5 .15 2); } low30 { min (0 0 -1); max (5 .30 2); } }
 gains (sideWallsPower furniturePower); stores (sideWallsStored furnitureStored);
 executeControl timeStep; writeControl timeStep; }
'''
        for name, start, end, step in [('clipEarly', 0, 120, .1), ('clipMid', 120, 300, .25), ('clipLate', 300, 600, 1)]:
            rest += (f'{name} {{ type surfaces; libs ("libsampling.so"); timeStart {start}; timeEnd {end}; '
                     f'writeControl adjustableRunTime; writeInterval {step}; surfaceFormat vtk; formatOptions {{ vtk '
                     '{ format binary; } } fields (T U); interpolationScheme cell; surfaces ( section { type '
                     'cuttingPlane; planeType pointAndNormal; pointAndNormalDict { point (0 0 .05); normal (0 0 1); } '
                     'interpolate false; } ); }\n')
        rest += ('wallSurfaces { type surfaces; libs ("libsampling.so"); writeControl adjustableRunTime; '
                 'writeInterval 1; surfaceFormat vtk; formatOptions { vtk { format binary; } } fields (T); surfaces '
                 '( glass { type patch; patches (glass); interpolate false; } facade { type patch; patches (facade); '
                 'interpolate false; } ); }\n#include "monitors"\n')
    if test or first_solve:
        start, funcs = 'startTime', throat + (field60 if not test else '') + rest
    else:
        start, funcs = 'latestTime', ' ' + field60 + '\n' + throat + rest
    write('system/controlDict', hdr('controlDict') + f'''application buoyantPimpleFoam; startFrom {start}; startTime 0; stopAt endTime; endTime {20 if test else 600};
deltaT {0.01 if test else 0.008333333333333333}; adjustTimeStep yes; maxCo 1; maxDeltaT 0.05; writeControl adjustableRunTime; writeInterval {20 if test else 300}; purgeWrite 0;
writeFormat ascii; writePrecision 12; writeCompression on; timeFormat general; timePrecision 12; runTimeModifiable false;
libs ("libhouse94.so");
functions {{
{funcs}
}}\n''')
    if not test:
        paths = STUDY_PATHS if study_paths else {'@HOUSE94@': str(TOP / 'src/house94'), '@LIB_SRC@': '$(LIB_SRC)',
                                                 '@USER_LIBBIN@': '$(FOAM_USER_LIBBIN)'}
        text = (TEMPLATE / 'system/monitors').read_text()
        for k, v in paths.items():
            text = text.replace(k, v)
        if first_solve:
            text = text.replace(' static bool first=(m.time().value()<1);', ' static bool first=true;')
        write('system/monitors', text)
        # the t = 0 section, written by postProcess from the starting fields
        clip = rest[rest.index('clipEarly {'):rest.index('\nclipMid')].replace(
            'writeControl adjustableRunTime; writeInterval 0.1;', 'writeControl timeStep; writeInterval 1;')
        write('system/initialPlaneDict', hdr('initialPlaneDict') + 'functions {\n' + clip + '\n}\n')
    write(mode + '.foam', '')


if __name__ == '__main__':
    a = [x for x in sys.argv[1:] if not x.startswith('--')]
    flags = [x for x in sys.argv[1:] if x.startswith('--')]
    if len(a) != 3 or a[0] not in ('open', 'shut', 'bandTest') or set(flags) - {'--study-paths', '--first-solve'}:
        sys.exit(__doc__)
    stage(a[0], a[1], a[2], '--study-paths' in flags, '--first-solve' in flags)
