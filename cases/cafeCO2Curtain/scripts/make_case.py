#!/usr/bin/env python3
"""Write one run of the café's doorway: the air curtain off or on.

    python3 scripts/make_case.py off|on runs/<run> [--nprocs 4] [--mesh runs/mesh] [--end 60]

Copies the shared mesh (scripts/make_mesh.py), template/constant/ (g, thermophysicalProperties,
turbulenceProperties, fvOptions) and template/system/ (controlDict, fvSchemes, fvSolution,
initialSurfaces and the coded monitor), sets the controlDict's endTime to --end, and writes:

  0/        U, T, CO2, outdoor, p, p_rgh, k, omega, nut, alphat and phi. From rest: the street at
            0 C (273.15 K), CO2 426 ppm and outdoor = 1 for x < 0.06 m (the street and the doorway's
            outer half), the café at 20 C (293.15 K), CO2 1,093 ppm and outdoor = 0. p hydrostatic in
            each (R = 287.1 J/kg/K), equal at y = 1.05 m (the door's mid-height) across the door line,
            p_rgh = p + p/(287.1 T) g y, on the cells and on every boundary face. The face flux phi is
            zero, with an explicit zero value on the two symmetry planes (decomposePar asks for it).
            street and sky: open, pressureInletOutletVelocity and prghTotalPressure with the
            outdoor hydrostatic p0 on each face; air coming in at 0 C, 426 ppm, outdoor = 1, k 1e-4,
            omega 1. midPlane and gapPlane: symmetryPlane for every field. Every wall no-slip and
            adiabatic, with wall functions, and CO2 and outdoor zeroGradient on it, but for the
            bodies: each half-body patch gives off 20 W (40 W a person) through
            externalWallHeatFluxTemperature (mode power, Q 20, kappaMethod fluidThermo, qr none).
            on: the slot blows a fixed (-2.0521, -5.6382, 0) m/s, 6 m/s aimed 20 degrees out to the
            street, 0.169145 m3/s over the half strip (0.33829 per metre), with k from 5% intensity and
            omega from a 6 mm mixing length; the intake draws the same 0.169145 m3/s
            (flowRateOutletVelocity); the slot's T, CO2 and outdoor are the intake's mean
            (outletMappedUniformInlet), so the jet is the café's own air, recirculated and unheated.
            off: the slot and the intake are walls like the rest of the unit.
  system/decomposeParDict  scotch on nProcs ranks.

These are the solved runs' files, but for the monitor's name (`monitor`, which the solved runs called
monitor82) and an abort function object the solved runs had and never used, which is left out. The
breathing and ventilation sources are in template/system/controlDict, inside the CO2 transport
function object, with the solved runs' numbers: 2.5e-6 m3/s of CO2 per half-person (2.5 ppm.m3/s)
spread uniformly over its 0.0016875 m3 breath zone, and the ventilation as a sink
(0.01875/7.816875)(426 - CO2) per second over the cafe cellZone (0.01875 m3/s over the half strip,
7.5 L/s a person).
"""
import argparse
import re
import shutil
from pathlib import Path

import numpy as np

CASE = Path(__file__).resolve().parents[1]
R = 287.1                            # the gas constant the solved runs' initial pressure used
T_OUT, T_IN = 273.15, 293.15         # 0 C and 20 C
C_OUT, C_IN = 426., 1093.            # ppm
X_DOOR, Y_MID = .06, 1.05            # the door leaf's plane and the door's mid-height


def header(obj, cls='dictionary'):
    return f'FoamFile {{ version 2.0; format ascii; class {cls}; object {obj}; }}\n'


def lst(a):
    return 'nonuniform List<scalar>\n' + str(len(a)) + '\n(\n' + '\n'.join('%.15g' % v for v in a) + '\n)'


def hydrostatic(px, py):
    """p of the street (x < 0.06) and of the café at rest, equal at y = 1.05 m."""
    out = 1e5 * np.exp(-9.81 * py / (R * T_OUT))
    inside = 1e5 * np.exp(-9.81 * Y_MID / (R * T_OUT)) * np.exp(-9.81 * (py - Y_MID) / (R * T_IN))
    return np.where(px < X_DOOR, out, inside)


def prgh(px, py):
    p = hydrostatic(px, py)
    return p + p / (R * np.where(px < X_DOOR, T_OUT, T_IN)) * 9.81 * py


PATCHES = ['curtainSlot', 'curtainIntake', 'curtainBody', 'street', 'sky', 'pavement', 'shopfront', 'doorHead',
           'frontInside', 'floor', 'counter', 'ceiling', 'backWall', 'midPlane', 'gapPlane',
           'person1', 'person2', 'person3', 'person4', 'staff1']
BODIES = ['person1', 'person2', 'person3', 'person4', 'staff1']
WALL = {'U': 'type noSlip;', 'T': 'type zeroGradient;', 'CO2': 'type zeroGradient;', 'outdoor': 'type zeroGradient;',
        'k': 'type kLowReWallFunction; value uniform 1e-4;', 'omega': 'type omegaWallFunction; value uniform 1;',
        'nut': 'type nutkWallFunction; value uniform 0;',
        'alphat': 'type compressible::alphatJayatillekeWallFunction; Prt 0.85; value uniform 0;'}
BODY_T = 'type externalWallHeatFluxTemperature; mode power; Q 20; kappaMethod fluidThermo; qr none; value uniform 293.15;'
OPEN = {'U': 'type pressureInletOutletVelocity; value uniform (0 0 0);',
        'T': 'type inletOutlet; inletValue uniform 273.15; value uniform 273.15;',
        'CO2': 'type inletOutlet; inletValue uniform 426; value uniform 426;',
        'outdoor': 'type inletOutlet; inletValue uniform 1; value uniform 1;',
        'k': 'type inletOutlet; inletValue uniform 1e-4; value uniform 1e-4;',
        'omega': 'type inletOutlet; inletValue uniform 1; value uniform 1;',
        'nut': 'type calculated; value uniform 0;', 'alphat': 'type calculated; value uniform 0;'}
MAPPED = ('type outletMappedUniformInlet; outlets { curtainIntake { offset 0; fraction 1; timeDelay 0; } } '
          'phi phi; value uniform ')
SLOT = {'U': 'type fixedValue; value uniform (-2.0521 -5.6382 0);', 'T': MAPPED + '293.15;', 'CO2': MAPPED + '1093;',
        'outdoor': MAPPED + '0;',
        'k': 'type turbulentIntensityKineticEnergyInlet; intensity 0.05; value uniform 0.135;',
        'omega': 'type turbulentMixingLengthFrequencyInlet; mixingLength 0.006; value uniform 100;',
        'nut': 'type calculated; value uniform 0;', 'alphat': 'type calculated; value uniform 0;'}
INTAKE = {'U': 'type flowRateOutletVelocity; volumetricFlowRate 0.169145; value uniform (1.6109047619 0 0);',
          'T': 'type zeroGradient;', 'CO2': 'type zeroGradient;', 'outdoor': 'type zeroGradient;',
          'k': 'type zeroGradient;', 'omega': 'type zeroGradient;', 'nut': 'type calculated; value uniform 0;',
          'alphat': 'type calculated; value uniform 0;'}
DIMS = {'U': '0 1 -1 0 0 0 0', 'T': '0 0 0 1 0 0 0', 'CO2': '0 0 0 0 0 0 0', 'outdoor': '0 0 0 0 0 0 0',
        'p': '1 -1 -2 0 0 0 0', 'p_rgh': '1 -1 -2 0 0 0 0', 'k': '0 2 -2 0 0 0 0', 'omega': '0 0 -1 0 0 0 0',
        'nut': '0 2 -1 0 0 0 0', 'alphat': '1 -1 -1 0 0 0 0'}


def make(run, path, nprocs, mesh, end):
    on = run == 'on'
    c, mesh = Path(path), Path(mesh)
    c.mkdir(parents=True, exist_ok=True)
    shutil.copytree(mesh / 'constant/polyMesh', c / 'constant/polyMesh', dirs_exist_ok=True)
    for d in ['0', 'system']:
        (c / d).mkdir(exist_ok=True)
    g = np.load(mesh / 'cells.npz')
    cx, cy = g['cc'][:, 0], g['cc'][:, 1]
    street = cx < X_DOOR

    initial = {'T': lst(np.where(street, T_OUT, T_IN)), 'CO2': lst(np.where(street, C_OUT, C_IN)),
               'outdoor': lst(street.astype(float)), 'p': lst(hydrostatic(cx, cy)), 'p_rgh': lst(prgh(cx, cy)),
               'U': 'uniform (0 0 0)', 'k': 'uniform 1e-4', 'omega': 'uniform 1', 'nut': 'uniform 0',
               'alphat': 'uniform 0'}
    for fld in DIMS:
        text = (header(fld, 'volVectorField' if fld == 'U' else 'volScalarField') + f'dimensions [{DIMS[fld]}];\n'
                'internalField ' + initial[fld] + ';\nboundaryField\n{\n')
        for pn in PATCHES:
            if pn in ['midPlane', 'gapPlane']:
                bc = 'type symmetryPlane;'
            elif fld in ['p', 'p_rgh']:
                fx, fy = g['face_' + pn][:, 0], g['face_' + pn][:, 1]
                if fld == 'p':
                    bc = 'type calculated; value ' + lst(hydrostatic(fx, fy)) + ';'
                elif pn in ['street', 'sky']:
                    bc = ('type prghTotalPressure; p0 ' + lst(1e5 * np.exp(-9.81 * fy / (R * T_OUT)))
                          + '; value ' + lst(prgh(fx, fy)) + ';')
                else:
                    bc = 'type fixedFluxPressure; value ' + lst(prgh(fx, fy)) + ';'
            elif pn in ['street', 'sky']:
                bc = OPEN[fld]
            elif on and pn == 'curtainSlot':
                bc = SLOT[fld]
            elif on and pn == 'curtainIntake':
                bc = INTAKE[fld]
            elif fld == 'T' and pn in BODIES:
                bc = BODY_T
            else:
                bc = WALL[fld]
            text += pn + '\n{ ' + bc + ' }\n'
        (c / '0' / fld).write_text(text + '}\n')
    phi = header('phi', 'surfaceScalarField') + 'dimensions [1 0 -1 0 0 0 0];\ninternalField uniform 0;\nboundaryField\n{\n'
    for pn in PATCHES:
        phi += pn + '\n{ ' + ('type symmetryPlane; value uniform 0;' if pn in ['midPlane', 'gapPlane']
                             else 'type calculated; value uniform 0;') + ' }\n'
    (c / '0/phi').write_text(phi + '}\n')

    shutil.copytree(CASE / 'template/constant', c / 'constant', dirs_exist_ok=True)
    for f in ['fvSchemes', 'fvSolution', 'initialSurfaces', 'monitor']:
        shutil.copy(CASE / 'template/system' / f, c / 'system' / f)
    (c / 'system/decomposeParDict').write_text(header('decomposeParDict') + f'numberOfSubdomains {nprocs}; method scotch;\n')
    control = (CASE / 'template/system/controlDict').read_text()
    (c / 'system/controlDict').write_text(re.sub(r'endTime [0-9.]+;', f'endTime {end};', control, count=1))
    (c / 'case.foam').touch()


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('run', choices=['off', 'on'])
    ap.add_argument('path')
    ap.add_argument('--nprocs', type=int, default=4)
    ap.add_argument('--mesh', default='runs/mesh')
    ap.add_argument('--end', default='60')
    a = ap.parse_args()
    make(a.run, a.path, a.nprocs, a.mesh, a.end)
