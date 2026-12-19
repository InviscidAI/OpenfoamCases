#!/usr/bin/env python3
"""Write one run's 0/, constant/ and system/ (the mesh comes from scripts/make_mesh.py, run first).

    python3 scripts/make_case.py convector|panel runs/<run> [--as-solved]

Reads scripts/design.json, <case>/mesh.npz and <case>/mesh_geometry.json and copies template/ (g, radiationProperties,
turbulenceProperties, thermophysicalProperties, fvSchemes, fvSolution and the coded monitor monitor105) as it is.

This is the case part of the study's build script (build105.py), then the three changes the study made to the runs'
0/T before the production solve, then its production controlDict (stages105.py's control() and production105.py):

- the convector's hot start: the air of its channel (x 0-0.098, y 0.20-0.57, 370 cells) at 312.9145606556916 K and
  its front sheet's face at 305.66945455812316 K, the time and volume (area) means over 50-60 s of a 60 s solve of
  the convector alone from this same setup (the study's seed run, not repeated here: results/seed.json);
- the panel's start at 334.53124891836285 K (its face and its eight aluminium layers), corrected once from the
  332.6259 K of design.json with the conductance of a 30 s test (the study's panel_start_correction.json);
- and the production controlDict: 0-900 s, the monitor, the section and wall surfaces every 0.5 s, the wall heat flux
  and the abort file.

Not written here: the study's 0/G, 0/qr and 0/ILambda_*, which came from a one-step radiation solve with every wall
held at its start temperature (Allrun runs the same step before the solve; it is not byte-compared). make_case.py
writes G and qr uniform, as build105.py did, and Allrun's radiation step replaces them.

--as-solved writes the study's own absolute paths (/work/20261218-131127-30d5/...) for the wall library and the abort
file in controlDict, so that the file can be compared byte for byte with the solved runs'; without it controlDict
loads libradLayerWall105.so (compiled from src/ into $FOAM_USER_LIBBIN by Allrun) and watches STOP_AT_NEXT_WRITE in
the run. Nothing else changes.
"""
import json
import re
import shutil
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
args = [a for a in sys.argv[1:] if not a.startswith('--')]
as_solved = '--as-solved' in sys.argv
if len(args) != 2 or args[0] not in ('convector', 'panel'):
    sys.exit('usage: make_case.py convector|panel <case> [--as-solved]')
name, c = args[0], Path(args[1]).resolve()
D = json.loads((HERE / 'design.json').read_text())
TEMPLATE = HERE.parent / 'template'
STUDY = '/work/20261218-131127-30d5'
LIB = f'{STUDY}/lib/libradLayerWall.so' if as_solved else 'libradLayerWall105.so'
STOP = f'{STUDY}/runs/{name}/STOP_AT_NEXT_WRITE' if as_solved else 'STOP_AT_NEXT_WRITE'
SEED_CHANNEL_K, SEED_FRONT_K = 312.9145606556916, 305.66945455812316     # results/seed.json, the 50-60 s means
PANEL_START_K = 334.53124891836285                                         # results/panel_start_correction.json


def H(obj, cls='dictionary'): return f'FoamFile\n{{ version 2.0; format ascii; class {cls}; object {obj}; }}\n'


m = np.load(c / 'mesh.npz'); cent = m['centres']; vol = m['volumes']
patches = list(json.loads((c / 'mesh_geometry.json').read_text()))[:8]      # the 7 walls, then frontAndBack
for d in ('0', 'constant', 'system'): (c / d).mkdir(exist_ok=True)

# ---- build105.py, the case part
for fn in ['g', 'radiationProperties', 'turbulenceProperties', 'thermophysicalProperties']: shutil.copyfile(TEMPLATE / 'constant' / fn, c / 'constant' / fn)
for fn in ['fvSchemes', 'fvSolution']: shutil.copyfile(TEMPLATE / 'system' / fn, c / 'system' / fn)
(c / 'system/decomposeParDict').write_text(H('decomposeParDict') + 'numberOfSubdomains 2; method scotch;\n')
fv = H('fvOptions') + 'buoyancyTurb {type buoyancyTurbSource; selectionMode all;}\n'
if name == 'convector': fv += 'elementHeat { type scalarSemiImplicitSource; active yes; selectionMode cellZone; cellZone element; volumeMode absolute; injectionRateSuSp { h (222.22222222222223 0); } }\nelementResistance { type explicitPorositySource; selectionMode cellZone; cellZone element; explicitPorositySourceCoeffs { selectionMode cellZone; cellZone element; type DarcyForchheimer; DarcyForchheimerCoeffs { d (1e8 16308374.6705 1e8); f (0 0 0); coordinateSystem { type cartesian; origin (0 0 0); coordinateRotation {type axesRotation; e1 (1 0 0); e2 (0 1 0);} } } } }\n'
(c / 'constant/fvOptions').write_text(fv)
walls = patches[:-1]
dims = {'T': '[0 0 0 1 0 0 0]', 'p': '[1 -1 -2 0 0 0 0]', 'p_rgh': '[1 -1 -2 0 0 0 0]', 'U': '[0 1 -1 0 0 0 0]', 'k': '[0 2 -2 0 0 0 0]', 'omega': '[0 0 -1 0 0 0 0]', 'nut': '[0 2 -1 0 0 0 0]', 'alphat': '[1 -1 -1 0 0 0 0]', 'G': '[1 0 -3 0 0 0 0]', 'qr': '[1 0 -3 0 0 0 0]', 'IDefault': '[1 0 -3 0 0 0 0]'}
R = 8314.46261815324 / 28.96; p = 1e5 * np.exp(-9.81 * (cent[:, 1] - 1.2) / (R * 289.15)); rho = p / (R * 289.15)
init = {'T': '289.15', 'p': '100000', 'p_rgh': '100000', 'U': '(0 0 0)', 'k': '1e-6', 'omega': '1', 'nut': '0', 'alphat': '0', 'G': str(4 * 5.670374419e-8 * 289.15 ** 4), 'qr': '0', 'IDefault': str(5.670374419e-8 * 289.15 ** 4 / np.pi)}
rad = H('boundaryRadiationProperties'); layerdata = {}
for fld, dim in dims.items():
    internal = 'uniform ' + init[fld] + ';'
    if fld in ['p', 'p_rgh']:
        vals = p if fld == 'p' else p + rho * 9.81 * cent[:, 1]; internal = 'nonuniform List<scalar>\n' + str(len(vals)) + '\n(\n' + '\n'.join(map(str, vals)) + '\n);'
    txt = H(fld, 'volVectorField' if fld == 'U' else 'volScalarField') + 'dimensions ' + dim + ';\ninternalField ' + internal + '\nboundaryField\n{\nfrontAndBack {type empty;}\n'
    for pn in walls:
        value = init[fld]; typ = 'zeroGradient'; extra = ''
        if fld == 'U': typ = 'noSlip'
        if fld == 'p_rgh': typ = 'fixedFluxPressure'
        if fld in ['k', 'omega', 'nut', 'alphat']: typ = {'k': 'kqRWallFunction', 'omega': 'omegaWallFunction', 'nut': 'nutkWallFunction', 'alphat': 'compressible::alphatWallFunction'}[fld]
        if fld == 'IDefault': typ = 'greyDiffusiveRadiation'
        if fld in ['G', 'qr']: typ = 'calculated'
        if fld == 'T':
            # every wall is radLayerWall: a film to outdoors (glass), a storing layer with an adiabatic back (walls,
            # floor, ceiling, the panel's aluminium), or a heat flux into a massless face (the convector's front)
            typ = 'radLayerWall'; n = 0; th = 0; kc = 1; rc = 0; eps = .9; t = 289.15; Q = 0; h = 0; ta = 0
            if pn in ['floor', 'ceiling', 'innerWall', 'outsideWall']:
                key = {'outsideWall': 'outside_wall', 'innerWall': 'inner_wall'}.get(pn, pn); d = D[key].get('layer', D[key]); n = 24; th = d['thickness']; kc = d['conductivity']; rc = d['rhoCp']
                if pn == 'outsideWall': t = 273.15 + D['outside_wall']['T_start_C']
            if pn == 'glass': h = D['glass']['h_out']; ta = 273.15; eps = .837
            if pn == 'panelFace': n = 8; d = D['panel']['layer']; th = d['thickness']; kc = d['conductivity']; rc = d['rhoCp']; t = D['panel']['T_start_K']; eps = .95; Q = D['power']['per_metre_W']
            if pn == 'convFront': Q = D['convector']['front_sheet']['room_face_Q_W_per_m']; t = 320
            extra = f'kappaMethod fluidThermo; Tinit {t}; Q {Q}; h {h}; Ta {ta}; nLayers {n}; emissivity {eps};' + (f' thickness {th}; conductivity {kc}; rhoCp {rc};' if n else '')
            value = str(t); layerdata[pn] = {'n': n, 'Tinit': t, 'rhoCp': rc, 'thickness': th, 'Q': Q, 'h': h, 'Ta': ta}
            rad += f'{pn} {{type lookup; emissivity {eps}; absorptivity {eps}; transmissivity 0;}}\n'
        txt += f'{pn}\n{{type {typ}; {extra} value uniform {value};}}\n'
    (c / '0' / fld).write_text(txt + '}\n')
(c / 'constant/boundaryRadiationProperties').write_text(rad)

# ---- the starts as solved (the seed and the panel's one correction)
s = (c / '0/T').read_text()
if name == 'convector':
    seeded = (cent[:, 0] > 0) & (cent[:, 0] < .098) & (cent[:, 1] > .2) & (cent[:, 1] < .57)
    vals = np.where(seeded, SEED_CHANNEL_K, 289.15)
    s = s.replace('internalField uniform 289.15;', 'internalField nonuniform List<scalar>\n' + str(len(vals)) + '\n(\n' + '\n'.join(repr(float(v)) for v in vals) + '\n);', 1)
    s = re.sub(r'(convFront\n\{type radLayerWall; kappaMethod fluidThermo; Tinit )320(;.*? value uniform )320;', rf'\g<1>{SEED_FRONT_K}\g<2>{SEED_FRONT_K};', s)
    layerdata['convFront']['Tinit'] = SEED_FRONT_K
    # the study integrated the hydrostatic pressure again through the warm channel, from the room's middle height
    # (results/README.md); its script is not in the study's files. This redoes it in the ten channel columns,
    # trapezoidal in 1/T between cell centres: within 0.005 Pa of the study's values, not byte for byte.
    cols = np.unique(cent[seeded, 0])
    for fld in ('p', 'p_rgh'):
        f = (c / '0' / fld).read_text().split('\n'); i0 = f.index('(') + 1
        for xv in cols:
            k = np.flatnonzero(cent[:, 0] == xv); o = k[np.argsort(cent[k, 1])]; yy = cent[o, 1]; inv = 1 / vals[o]
            I = np.r_[0, np.cumsum((inv[1:] + inv[:-1]) / 2 * np.diff(yy))]
            pc = 1e5 * np.exp(-9.81 * (I - np.interp(1.2, yy, I)) / R)
            if fld == 'p_rgh': pc = pc + pc / (R * vals[o]) * 9.81 * yy
            for n_, v in zip(o, pc): f[i0 + n_] = str(v)
        (c / '0' / fld).write_text('\n'.join(f))
else:
    t0 = str(D['panel']['T_start_K'])
    s = s.replace(f'Tinit {t0};', f'Tinit {PANEL_START_K};').replace(f'value uniform {t0};', f'value uniform {PANEL_START_K};')
    layerdata['panelFace']['Tinit'] = PANEL_START_K
(c / '0/T').write_text(s)
(c / 'layerdata.json').write_text(json.dumps(layerdata, indent=2))

# ---- the production controlDict (stages105.py control(c, 900, 'production'), then writeFormat binary)
base = H('controlDict') + f'application buoyantPimpleFoam; startFrom startTime; startTime 0; stopAt endTime; endTime 900; deltaT .001; adjustTimeStep yes; maxCo 1; maxDeltaT .25; writeControl adjustableRunTime; writeInterval 60; purgeWrite 3; writeFormat binary; writeCompression on; writePrecision 12; timePrecision 10; runTimeModifiable false; libs ("{LIB}");\n'
func = (TEMPLATE / 'system/monitor105').read_text().replace('WALL_NAMES', ','.join('"' + w + '"' for w in walls))
surfaces = '''
 clip {type surfaces; libs (sampling); executeControl timeStep; executeInterval 1; writeControl adjustableRunTime; writeInterval .5; surfaceFormat vtk; formatOptions { vtk { format binary; compression true; } } interpolate false; fields (T U G); surfaces {section {type cuttingPlane; point (0 0 .5); normal (0 0 1); interpolate false;}}}
 walls {type surfaces; libs (sampling); executeControl timeStep; executeInterval 1; writeControl adjustableRunTime; writeInterval .5; surfaceFormat vtk; formatOptions { vtk { format binary; compression true; } } interpolate false; fields (T qr); surfaces {walls {type patch; patches (WALLS); interpolate false;}}}
 wallHeatFlux {type wallHeatFlux; libs (fieldFunctionObjects); executeControl timeStep; executeInterval 1; writeControl adjustableRunTime; writeInterval .5; patches (WALLS);}
 abortRun {type abort; libs (utilityFunctionObjects); file "STOP_FILE"; action nextWrite;}
 '''.replace('WALLS', ' '.join(walls)).replace('STOP_FILE', STOP)
(c / 'system/controlDict').write_text(base + 'functions\n{\n' + func + surfaces + '\n}\n')
a = surfaces.index(' clip {'); b = surfaces.index(' wallHeatFlux {')
(c / 'system/initialSurfaces').write_text('FoamFile {version 2.0; format ascii; class dictionary; object initialSurfaces;}\nfunctions {\n' + surfaces[a:b] + '\n}\n')
(c / 'case.foam').touch()
print('written:', c)
