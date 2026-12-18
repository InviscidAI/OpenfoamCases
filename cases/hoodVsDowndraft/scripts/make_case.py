#!/usr/bin/env python3
"""Write one run's 0/, constant/ and system/ (the mesh comes from scripts/make_mesh.py, run first).

    python3 scripts/make_case.py hood|downdraft runs/<run>

Reads scripts/design.json and <case>/grid.npz and copies template/system/functions (the coded smoke transport and
monitor, the side and front cuts and their gzip hook) and template/system/clipPlanes (the same cuts, for the t = 0
section through postProcess) as they are.

This is the study's case script (setup_cases_v2.py) followed by the part of its second-design script
(configure_v2.py) that changed the runs: a uniform normal velocity on the extract patch, ramped from 0 over the
first second, with fixedFluxPressure on p_rgh there, the grease filter as a Darcy-Forchheimer resistance in the
cellZone filter (f = 200 1/m in the hood's canopy, 60 1/m in the vent's shaft), and controlDict's functions taken
from system/functions. The strings and number formats are the study's.
"""
import json
import re
import shutil
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
if len(sys.argv) != 3 or sys.argv[1] not in ('hood', 'downdraft'):
    sys.exit('usage: make_case.py hood|downdraft <case>')
run, case = sys.argv[1], Path(sys.argv[2])
D = json.load(open(HERE / 'design.json'))


def header(cls, obj): return f'FoamFile\n{{\nversion 2.0;\nformat ascii;\nclass {cls};\nobject {obj};\n}}\n'
def wf(case, rel, text, cls='dictionary'):
    p = case / rel; p.parent.mkdir(parents=True, exist_ok=True); p.write_text(header(cls, p.name) + text)
def nonuniform(a): return 'nonuniform List<scalar>\n' + str(len(a)) + '\n(\n' + '\n'.join('%.12g' % v for v in a) + '\n)'


# ---- setup_cases_v2.py
G = np.load(case / 'grid.npz'); cc = G['centres']; fc = G['face_centres']; pp = G['patch_ids']; mol = 28.96; R = 8314.46261815324 / mol
p = 1e5 * np.exp(-9.81 * cc[:, 2] / (287.05 * D['T0_K'])); rho = p / (R * D['T0_K']); prgh = p + rho * 9.81 * cc[:, 2]
for name, dim, val, bc in [
    ('U', '0 1 -1 0 0 0 0', 'uniform (0 0 0)', {'extract': f'type flowRateOutletVelocity; volumetricFlowRate table ((0 0) (1 {D["flow"]["Q_m3s"]:.17g}) (120 {D["flow"]["Q_m3s"]:.17g})); value uniform (0 0 0);', 'makeup': 'type pressureInletOutletVelocity; value uniform (0 0 0);', 'roomWalls': 'type noSlip;', 'solids': 'type noSlip;'}),
    ('T', '0 0 0 1 0 0 0', 'uniform 293.15', {'extract': 'type zeroGradient;', 'makeup': 'type inletOutlet; inletValue uniform 293.15; value uniform 293.15;', 'roomWalls': 'type fixedValue; value uniform 293.15;', 'solids': 'type zeroGradient;'}),
    ('p', '1 -1 -2 0 0 0 0', nonuniform(p), {n: 'type calculated; value ' + nonuniform(1e5 * np.exp(-9.81 * fc[pp == i, 2] / (287.05 * 293.15))) + ';' for i, n in enumerate(['extract', 'makeup', 'roomWalls', 'solids'])}),
    ('p_rgh', '1 -1 -2 0 0 0 0', nonuniform(prgh), {'extract': 'type zeroGradient;', 'makeup': 'type prghTotalPressure; p0 ' + nonuniform(1e5 * np.exp(-9.81 * fc[pp == 1, 2] / (287.05 * 293.15))) + '; value uniform 100000;', 'roomWalls': 'type fixedFluxPressure; value uniform 100000;', 'solids': 'type fixedFluxPressure; value uniform 100000;'}),
    ('rho', '1 -3 0 0 0 0 0', nonuniform(rho), {n: 'type calculated; value uniform 1.188;' for n in ['extract', 'makeup', 'roomWalls', 'solids']}),
    ('smoke', '0 0 0 0 0 0 0', 'uniform 0', {'extract': 'type zeroGradient;', 'makeup': 'type inletOutlet; inletValue uniform 0; value uniform 0;', 'roomWalls': 'type zeroGradient;', 'solids': 'type zeroGradient;'}),
    ('k', '0 2 -2 0 0 0 0', 'uniform 1e-8', {'extract': 'type zeroGradient;', 'makeup': 'type inletOutlet; inletValue uniform 1e-8; value uniform 1e-8;', 'roomWalls': 'type kqRWallFunction; value uniform 1e-8;', 'solids': 'type kqRWallFunction; value uniform 1e-8;'}),
    ('omega', '0 0 -1 0 0 0 0', 'uniform 1', {'extract': 'type zeroGradient;', 'makeup': 'type inletOutlet; inletValue uniform 1; value uniform 1;', 'roomWalls': 'type omegaWallFunction; value uniform 1;', 'solids': 'type omegaWallFunction; value uniform 1;'}),
    ('nut', '0 2 -1 0 0 0 0', 'uniform 0', {'extract': 'type calculated; value uniform 0;', 'makeup': 'type calculated; value uniform 0;', 'roomWalls': 'type nutkWallFunction; value uniform 0;', 'solids': 'type nutkWallFunction; value uniform 0;'}),
    ('alphat', '1 -1 -1 0 0 0 0', 'uniform 0', {'extract': 'type calculated; value uniform 0;', 'makeup': 'type calculated; value uniform 0;', 'roomWalls': 'type compressible::alphatWallFunction; Prt 0.85; value uniform 0;', 'solids': 'type compressible::alphatWallFunction; Prt 0.85; value uniform 0;'})]:
    text = 'dimensions [' + dim + '];\ninternalField ' + val + ';\nboundaryField\n{\n' + ''.join(n + '\n{\n' + v + '\n}\n' for n, v in bc.items()) + '}\n'; wf(case, '0/' + name, text, 'volVectorField' if name == 'U' else 'volScalarField')
wf(case, 'constant/thermophysicalProperties', 'thermoType { type heRhoThermo; mixture pureMixture; transport const; thermo hConst; equationOfState perfectGas; specie specie; energy sensibleEnthalpy; }\nmixture { specie { molWeight 28.96; } thermodynamics { Cp 1005; Hf 0; } transport { mu 1.85e-5; Pr 0.71; } }\n')
wf(case, 'constant/turbulenceProperties', 'simulationType RAS; RAS { RASModel kOmegaSST; turbulence on; printCoeffs on; }')
wf(case, 'constant/g', 'dimensions [0 1 -2 0 0 0 0]; value (0 0 -9.81);', 'uniformDimensionedVectorField')
wf(case, 'constant/fvOptions', f'panHeat {{ type scalarSemiImplicitSource; selectionMode cellZone; cellZone panSource; volumeMode absolute; injectionRateSuSp {{ h ({D["heat"]["to_air_W"]:.17g} 0); }} }}\nbuoyancy {{ type buoyancyTurbSource; selectionMode all; }}\n')
wf(case, 'system/fvSchemes', 'ddtSchemes { default Euler; }\ngradSchemes { default Gauss linear; }\ndivSchemes { default none; div(phi,U) Gauss limitedLinearV 1; div(phi,h) Gauss upwind; div(phi,K) Gauss upwind; div(phi,k) Gauss upwind; div(phi,omega) Gauss upwind; div(phi,smoke) Gauss upwind; div(((rho*nuEff)*dev2(T(grad(U))))) Gauss linear; }\nlaplacianSchemes { default Gauss linear orthogonal; }\ninterpolationSchemes { default linear; }\nsnGradSchemes { default orthogonal; }\nfluxRequired { default no; p_rgh; smoke; }')
wf(case, 'system/fvSolution', 'solvers { "rho.*" { solver diagonal; } p_rgh { solver GAMG; tolerance 1e-6; relTol 0.01; smoother DICGaussSeidel; cacheAgglomeration yes; nCellsInCoarsestLevel 40; agglomerator faceAreaPair; mergeLevels 1; } p_rghFinal { $p_rgh; relTol 0; } "(U|h|k|omega|smoke)" { solver PBiCGStab; preconditioner DILU; tolerance 1e-10; relTol 0.01; } "(U|h|k|omega)Final" { $U; relTol 0; } }\nPIMPLE { momentumPredictor yes; nOuterCorrectors 3; nCorrectors 2; nNonOrthogonalCorrectors 0; }\n')
wf(case, 'system/decomposeParDict', 'numberOfSubdomains ' + ('1' if run == 'hood' else '3') + '; method scotch;')
wf(case, 'system/controlDict', 'application buoyantPimpleFoam; startFrom startTime; startTime 0; stopAt endTime; endTime 120; deltaT 0.005; writeControl adjustableRunTime; writeInterval 0.2; purgeWrite 0; writeFormat binary; writePrecision 10; writeCompression on; timeFormat general; timePrecision 10; runTimeModifiable false; adjustTimeStep yes; maxCo 3; maxDeltaT 0.05;\nfunctions {}')
(case / 'case.foam').touch()
p = case / 'system/fvSchemes'; p.write_text(p.read_text() + '\nwallDist { method meshWave; }\n')

# ---- configure_v2.py, the runs' part
area = D['filter_mesh' if run == 'hood' else 'vent_mesh']['area']; speed = D['flow']['Q_m3s'] / area; sign = 1 if run == 'hood' else -1
p = case / '0/U'; s = p.read_text(); s = re.sub(r'extract\n\{\n.*?\n\}', f'extract\n{{\ntype uniformFixedValue;\nuniformValue table\n(\n(0 (0 0 0))\n(1 (0 0 {sign*speed:.17g}))\n(120 (0 0 {sign*speed:.17g}))\n);\nvalue uniform (0 0 0);\n}}', s, count=1, flags=re.S); p.write_text(s)
p = case / '0/p_rgh'; p.write_text(p.read_text().replace('extract\n{\ntype zeroGradient;', 'extract\n{\ntype fixedFluxPressure; value uniform 100000;'))
p = case / 'constant/fvOptions'; s = p.read_text(); f = D['hood']['f'] if run == 'hood' else D['vent']['f']; s += f'\ngreaseFilter\n{{\ntype explicitPorositySource;\nexplicitPorositySourceCoeffs\n{{\nselectionMode cellZone;\ncellZone filter;\ntype DarcyForchheimer;\nd (0 0 0);\nf ({f:.17g} {f:.17g} {f:.17g});\ncoordinateSystem\n{{\norigin (0 0 0);\nrotation none;\n}}\n}}\n}}\n'; p.write_text(s)
p = case / 'system/controlDict'; p.write_text(p.read_text().replace('functions {}', 'functions\n{\n#include "functions"\n}'))
for n in ('functions', 'clipPlanes'):
    shutil.copyfile(HERE.parent / 'template/system' / n, case / 'system' / n)
print('written:', case)
