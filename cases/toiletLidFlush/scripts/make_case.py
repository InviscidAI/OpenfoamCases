#!/usr/bin/env python3
"""Write one run's dictionaries (and, with --fields, its 0/ fields) for toiletLidFlush.

    python3 scripts/make_case.py lidUp|lidDown <runDir> [--nprocs N] [--end 25] [--fields]

This is the study's setup_case.py, with the files that it wrote from fixed text now copied from template/
(fvSchemes, fvSolution, decomposeParDict, topoSetDict, transportProperties, turbulenceProperties and the coded
monitor, template/system/monitor97). It writes what depends on the run:

  constant/fvOptions    the flush: an upward momentum source over the cell zone "jet", the bowl's central
                        column x 0.40-0.50, y 0.24-0.34, ramped 0-0.1 s, held to 2.5 s, off by 3.5 s
  system/controlDict    pimpleFoam to --end s, the spray's scalarTransport with its source in the same zone and
                        with the same profile, the monitor, yPlus and the VTK section every 0.05 s
  system/clip           the section alone, for the t = 0 write before the solve
  system/roomSetDict, system/dropEmptyPatches   for taking the sealed pocket under the tank out of the mesh
  0/                    with --fields, once the mesh is written: U p spray k omega nut, all at rest

The lid's position is in the mesh only (scripts/make_mesh.py); every file written here is the same for both runs.
"""
import argparse
import shutil
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
TEMPLATE = HERE / 'template'

# The accepted force from the lid-up fit (try 2 of the study's fit), kinematic, per metre of the section's
# depth: (2.0/2.436)^2 x 0.5. The source is absolute over the zone in a mesh 0.01 m deep, hence x 0.01.
FORCE = 0.33693099294747
# The spray: 1 released per metre over the profile's 2.95 s integral, over the 0.01 m depth.
SPRAY = .01 / 2.95


def H(obj, cls='dictionary'):
    return f'FoamFile\n{{ version 2.0; format ascii; class {cls}; object {obj}; }}\n'


def table(vector, amp):
    vals = [(0, 0), (.1, 1), (2.5, 1), (3.5, 0), (100, 0)]
    return 'table\n(\n' + ''.join(
        f'({t} ' + (f'(0 {f*amp:.14g} 0)' if vector else f'{f*amp:.14g}') + ')\n' for t, f in vals) + ');'


def source(vector, amp):
    field = 'U' if vector else 'spray'
    kind = 'vector' if vector else 'scalar'
    return (f'{{ type {kind}SemiImplicitSource; active yes; selectionMode cellZone; cellZone jet; '
            f'volumeMode absolute; sources {{ {field} {{ explicit ' + table(vector, amp) + ' implicit 0; } } }')


CLIP = '''{ type surfaces; libs ("libsampling.so"); writeControl writeTime;
 surfaceFormat vtk; formatOptions { vtk { format binary; compression true; } }
 fields (U p spray k); interpolationScheme cellPoint;
 surfaces
 (
   section { type cuttingPlane; planeType pointAndNormal; pointAndNormalDict { point (0 0 .005); normal (0 0 1); } interpolate true; }
 );
 }'''


def control_dict(end):
    monitor = (TEMPLATE / 'system/monitor97').read_text()
    return H('controlDict') + f'''application pimpleFoam;
startFrom startTime; startTime 0; stopAt endTime; endTime {end:g}; deltaT .0005;
writeControl adjustableRunTime; writeInterval .05; purgeWrite 0;
writeFormat binary; writePrecision 10; writeCompression on; timeFormat general; timePrecision 9;
runTimeModifiable true; adjustTimeStep yes; maxCo 1; maxDeltaT .005;
functions
{{
 sprayTransport
 {{ type scalarTransport; libs ("libsolverFunctionObjects.so"); field spray;
 alphaD 1; alphaDt 1; bounded01 false; tolerance 1e-10; nCorr 0;
 executeControl timeStep; executeInterval 1; writeControl writeTime;
 fvOptions {{ sprayRelease {source(False, SPRAY)} }}
 }}
 ''' + monitor + '''
 wallResolution
 { type yPlus; libs ("libfieldFunctionObjects.so"); executeControl writeTime; writeControl writeTime; writeFields false; }
 clip
 ''' + CLIP + '''
}
'''


ROOM_SET = H('topoSetDict') + '''actions
(
 { name room; type cellSet; action new; source regionToCell; insidePoints ((1 1 .005)); }
);
'''
DROP_EMPTY = H('createPatchDict') + 'pointSync false; patches ();\n'


def fields(c):
    (c / '0').mkdir(exist_ok=True)
    for field, cls, dim, val, wall, water in [
            ('U', 'volVectorField', '0 1 -1 0 0 0 0', '(0 0 0)', 'type fixedValue; value uniform (0 0 0);', 'type slip;'),
            ('p', 'volScalarField', '0 2 -2 0 0 0 0', '0', 'type zeroGradient;', 'type zeroGradient;'),
            ('spray', 'volScalarField', '0 -2 0 0 0 0 0', '0', 'type zeroGradient;', 'type zeroGradient;'),
            ('k', 'volScalarField', '0 2 -2 0 0 0 0', '1e-8', 'type kqRWallFunction; value uniform 1e-8;', 'type zeroGradient;'),
            ('omega', 'volScalarField', '0 0 -1 0 0 0 0', '1', 'type omegaWallFunction; value uniform 1;', 'type zeroGradient;'),
            ('nut', 'volScalarField', '0 2 -1 0 0 0 0', '0', 'type nutUSpaldingWallFunction; value uniform 0;', 'type calculated; value uniform 0;')]:
        (c / '0' / field).write_text(
            H(field, cls) + f'dimensions [{dim}]; internalField uniform {val}; boundaryField {{ walls {{ {wall} }} '
            f'water {{ {water} }} frontAndBack {{ type empty; }} }}')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('run', choices=['lidUp', 'lidDown'])
    ap.add_argument('dir')
    ap.add_argument('--nprocs', type=int, default=2)
    ap.add_argument('--end', type=float, default=25)
    ap.add_argument('--fields', action='store_true', help='write 0/ only (after the mesh)')
    a = ap.parse_args()
    c = Path(a.dir)
    if a.fields:
        fields(c)
        (c / 'case.foam').touch()
        return
    for d in ['system', 'constant']:
        (c / d).mkdir(parents=True, exist_ok=True)
    for f in ['system/fvSchemes', 'system/fvSolution', 'system/topoSetDict',
              'constant/transportProperties', 'constant/turbulenceProperties']:
        shutil.copyfile(TEMPLATE / f, c / f)
    if a.nprocs == 2:
        shutil.copyfile(TEMPLATE / 'system/decomposeParDict', c / 'system/decomposeParDict')
    else:
        (c / 'system/decomposeParDict').write_text(
            H('decomposeParDict') + f'numberOfSubdomains {a.nprocs}; method scotch;')
    (c / 'constant/fvOptions').write_text(H('fvOptions') + 'jetForce ' + source(True, FORCE * .01))
    (c / 'system/controlDict').write_text(control_dict(a.end))
    (c / 'system/clip').write_text(' type surfaces' + CLIP[len('{ type surfaces'):-1])
    (c / 'system/roomSetDict').write_text(ROOM_SET)
    (c / 'system/dropEmptyPatches').write_text(DROP_EMPTY)


if __name__ == '__main__':
    main()
