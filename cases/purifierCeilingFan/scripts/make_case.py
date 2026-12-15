#!/usr/bin/env python3
"""Write one run's case (0/, constant/ and system/ but the mesh) from scripts/design.json and template/.

    python3 scripts/make_case.py fan_off|fan_on|fan_reversed <caseDir> [--first-solve]

fan_off       the purifier alone; the fan's cellZone is there but carries no force
fan_on        the fan blowing down (its usual summer mode): two meanVelocityForce controllers over fanZone hold the
              annulus's mean axial velocity at -0.9748 m/s (1.70 m3/s down over the 60 in annulus) and its mean
              swirl at half that, 0.4874 m/s
fan_reversed  the same fan blowing up (the usual winter or reverse mode): both Ubar terms of fan_on with the sign
              turned, 1.70 m3/s up and the swirl turned the other way; nothing else differs

Writes 0/ (C, U, p, k, omega, nut), constant/ (fvOptions, transportProperties, turbulenceProperties) and system/
(controlDict, fvSchemes, fvSolution, decomposeParDict, sample0). scripts/make_mesh.py writes system/blockMeshDict and
system/topoSetDict into the same folder. The study's own case script was not downloaded: 0/ and constant/ are written
here from design.json to match the first solve's case files (which the rework and the reversed run kept unchanged)
and system/ is template/ as it stands (the three solved runs' files, which are the same in all three).

controlDict holds the study's coded monitor (monitor102), compiled when the solve starts. At 60 s it writes
results/ready60 and holds the run until a file results/continue_to holding the end time exists (the study's 60 s
check and cost cap); Allrun writes 1200 there before the solve.

--first-solve writes the first solve's numerical settings instead (maxCo 1, two outer correctors, the haze C under
the equation relaxation, and no re-read of continue_to after 60 s): the solve that stopped at its cost-cap projection
at 60 s (see the README). Its fields, mesh and model are the same.
"""
import json
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
TEMPLATE = HERE.parent / 'template'
J = json.loads((HERE / 'design.json').read_text())
RUNS = {'fan_off': 0, 'fan_on': -1, 'fan_reversed': +1}
END = 1200


def hdr(o, c='dictionary'):
    return f'FoamFile\n{{ version 2.0; format ascii; class {c}; object {o}; }}\n'


def field(name, cls, dim, internal, walls, outlet, intake):
    """The study's layout: the wedge and axis patches on one line, then each wall, then outlet and intake together."""
    s = hdr(name, cls) + f'dimensions {dim};\ninternalField uniform {internal};\nboundaryField\n{{\n'
    s += 'wedgeMinus { type wedge; } wedgePlus { type wedge; } axis { type empty; }\n'
    for w in ['housing', 'floor', 'ceiling', 'wall']:
        s += f'{w} {{ {walls} }}\n'
    return s + f'outlet {{ {outlet} }} intake {{ {intake} }}\n}}\n'


def stage(run, case, first_solve=False):
    D = Path(case)
    if (D / 'processors2').exists():
        raise SystemExit(f'{D} has been decomposed; remove it first')
    for sub in ['0', 'constant', 'system']:
        (D / sub).mkdir(parents=True, exist_ok=True)
    pur, fan = J['purifier'], J['fan']

    # 0/: the air at rest, C = 1 everywhere (the share of the starting haze), p = 0 (kinematic, pRefCell 0);
    # the purifier's flow ramps from 0 to its CADR over 2 s, out of the top ring clean and in at the side band
    q = repr(pur['Q_wedge_m3s'])
    table = f'table ((0 0) ({pur["ramp_s"]} {q}) ({END} {q}))'
    k_out = 1.5 * (0.05 * pur['outlet_U_ms']) ** 2               # 5% intensity at the outlet's speed
    om_out = k_out ** 0.5 / (0.09 ** 0.25 * 0.01)                 # 0.01 m length
    files = {
        'C': field('C', 'volScalarField', '[0 0 0 0 0 0 0]', 1, 'type zeroGradient; ',
                   'type fixedValue; value uniform 0;', 'type zeroGradient;'),
        'U': field('U', 'volVectorField', '[0 1 -1 0 0 0 0]', '(0 0 0)', 'type noSlip; ',
                   f'type flowRateInletVelocity; extrapolateProfile no; volumetricFlowRate {table}; '
                   'value uniform (0 0 0);',
                   f'type flowRateOutletVelocity; volumetricFlowRate {table}; value uniform (0 0 0);'),
        'k': field('k', 'volScalarField', '[0 2 -2 0 0 0 0]', '1e-6', 'type kqRWallFunction; value uniform 1e-6;',
                   f'type fixedValue; value uniform {k_out!r};', 'type zeroGradient;'),
        'nut': field('nut', 'volScalarField', '[0 2 -1 0 0 0 0]', 0, 'type nutkWallFunction; value uniform 0;',
                     'type calculated; value uniform 0;', 'type calculated; value uniform 0;'),
        'omega': field('omega', 'volScalarField', '[0 0 -1 0 0 0 0]', 1, 'type omegaWallFunction; value uniform 1;',
                       f'type fixedValue; value uniform {om_out!r};', 'type zeroGradient;'),
        'p': field('p', 'volScalarField', '[0 2 -2 0 0 0 0]', 0, 'type zeroGradient; ',
                   'type fixedFluxPressure; value uniform 0;', 'type fixedFluxPressure; value uniform 0;'),
    }
    for name, text in files.items():
        (D / '0' / name).write_text(text)

    # constant/: the fan as two meanVelocityForce controllers over fanZone (none with the fan off); in the wedge's
    # plane y = 0 the swirl is the y component, negative for the fan blowing down, as in ceilingFanWinter
    s = hdr('fvOptions')
    sign = RUNS[run]
    if sign:
        uz, ut = sign * fan['Uz'], sign * fan['Utheta']
        s += ('axialDrive { type meanVelocityForce; active true; selectionMode cellZone; cellZone fanZone; '
              f'fields (U); Ubar (0 0 {uz!r}); }}\n'
              'swirlDrive { type meanVelocityForce; active true; selectionMode cellZone; cellZone fanZone; '
              f'fields (U); Ubar (0 {ut!r} 0); }}\n')
    (D / 'constant/fvOptions').write_text(s)
    for f in ['transportProperties', 'turbulenceProperties']:
        shutil.copy(TEMPLATE / 'constant' / f, D / 'constant' / f)

    # system/
    for f in ['controlDict', 'fvSchemes', 'fvSolution', 'sample0']:
        shutil.copy(TEMPLATE / 'system' / f, D / 'system' / f)
    (D / 'system/decomposeParDict').write_text(hdr('decomposeParDict') + 'numberOfSubdomains 2; method scotch;\n')
    if first_solve:
        cd = (D / 'system/controlDict').read_text()
        again = cd[cd.index(' if(checked&&t>60'):cd.rindex(' #};')]
        cd = cd.replace('maxCo 8;', 'maxCo 1;').replace(again, '')
        (D / 'system/controlDict').write_text(cd)
        fs = (D / 'system/fvSolution').read_text()
        fs = fs.replace('nOuterCorrectors 4; finalOnLastPimpleIterOnly true;', 'nOuterCorrectors 2;')
        fs = fs.replace('equations { ".*" 1; C 0; }', 'equations { ".*" 1; }')
        (D / 'system/fvSolution').write_text(fs)
    (D / 'results').mkdir(exist_ok=True)
    (D / (run + '.foam')).write_text('')


if __name__ == '__main__':
    a = [x for x in sys.argv[1:] if not x.startswith('--')]
    flags = [x for x in sys.argv[1:] if x.startswith('--')]
    if len(a) != 2 or a[0] not in RUNS or set(flags) - {'--first-solve'}:
        sys.exit(__doc__)
    stage(a[0], a[1], '--first-solve' in flags)
