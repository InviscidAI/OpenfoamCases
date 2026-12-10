#!/usr/bin/env python3
"""Write one run's dictionaries: constant/ and system/ (scripts/make_mesh.py writes the mesh and 0/).

    make_case.py upright|chest <case dir> [--physics <path of physics.H>] [--pref-value <Pa>]

template/ holds what both runs share as the solved runs have it: g, thermophysicalProperties,
turbulenceProperties, decomposeParDict, physics.H (the door's and the lid's laws and the cabinet's box, included
by the coded sources and the monitor), the monitor's code and the chest run's health guard. This script writes
the rest: controlDict, fvSchemes, fvSolution, fvOptions and functions, which differ between the runs.

The coded sources include physics.H by its absolute path; by default the copy this script puts in the case.
--pref-value sets the pressure at the reference cell, 101325 Pa from rest. The study restarted each run once and
set it to the pressure in the restart's write (upright 101338.891464438260 at 2 s, chest 101337.6301780741 at
1.2 s); with those values and --physics /work/20261209-030456-4396/physics.H this script writes the solved
runs' files byte for byte.
"""
import argparse
import shutil
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
TEMPLATE = HERE / 'template'


def header(obj):
    return 'FoamFile\n{version 2.0; format ascii; class dictionary; object ' + obj + ';}\n'


# The time step. The upright ran at maxCo 1 (steps up to 5 ms); the chest, after its first run diverged, at
# maxCo 0.2 and at most 1 ms. Each run writes every 0.05 s (the VTK section at every write); the upright keeps
# only its last two field writes, the chest keeps all of them.
CONTROL = {
    'upright': dict(endTime='25', deltaT='0.001', maxCo='1', maxDeltaT='0.005', purgeWrite='2'),
    'chest': dict(endTime='20', deltaT='0.0002', maxCo='0.2', maxDeltaT='0.001', purgeWrite='0'),
}

# Convection: the upright linearUpwind for U and limitedLinear for h; the chest's re-solve limitedLinearV for U
# and upwind for h. Both upwind for k, omega and the tracer.
DIV_U_H = {
    'upright': 'div(phi,U) Gauss linearUpwind grad(U); div(phi,h) Gauss limitedLinear 1;',
    'chest': 'div(phi,U) Gauss limitedLinearV 1; div(phi,h) Gauss upwind;',
}

# PIMPLE outer and pressure correctors: 2 and 2 for the upright, 4 and 3 for the chest's re-solve.
CORRECTORS = {'upright': (2, 2), 'chest': (4, 3)}

# The door leaf's and the lid's drag on U. freezerMask (physics.H) gives each cell's covered share of the leaf
# or lid and the lid's own velocity ub there; the drag is K (U - ub) per unit mass, implicit in U.
#   upright: the leaf stays put; K is 1e6 1/s while the doorway's open share phi is under 0.02, then the
#            orifice loss 0.5 (1/phi^2 - 1) |U| / (Cd^2 L), Cd 0.6, L 0.06 m, and nothing once phi reaches 1
#            (the door at 60 degrees, 0.61 s); it shuts the same way from 20.39 s.
#   chest:   the lid turns in the plane and carries the air in its cells with it; K is 1e6 1/s, held to
#            20/deltaT while the lid moves (0-1 s; 20-21 s, not reached).
# In the leaf's and lid's cells k is held at 1e-12 and nut and alphat at 0 (the chest also fixes omega at 1 in
# its k and omega equations); the chest adds the lid's work on the air to the energy equation.
ADD_SUP_RHO = {
    'upright': ''' const dictionary& ctx=fv::option::dict_.subDict("codeContext");
 const label kind=ctx.get<label>("kind"), test=ctx.get<label>("test");
 auto& km=mesh_.lookupObjectRef<volScalarField>("dragMask");
 forAll(mesh_.V(),i) { vector ub; scalar m=freezerMask(mesh_.C()[i],sqrt(mesh_.V()[i]/0.01),mesh_.time().value(),kind,test,ub);
 scalar coeff=1e6;
 if(kind==0) {
  const scalar open=uprightOpenShare(mesh_.time().value(),test);
  if(open>=1) coeff=0;
  else if(open>=0.02) coeff=0.5*(1/sqr(open)-1)/(sqr(0.6)*0.06)*mag(eqn.psi()[i]);
 }
 km[i]=coeff*m; scalar a=km[i]*rho[i]*mesh_.V()[i];eqn.diag()[i]-=a;eqn.source()[i]-=a*ub; }
 km.correctBoundaryConditions(); ''',
    'chest': ''' const dictionary& ctx=fv::option::dict_.subDict("codeContext");
 const label kind=ctx.get<label>("kind"), test=ctx.get<label>("test");
 auto& km=mesh_.lookupObjectRef<volScalarField>("dragMask");
 forAll(mesh_.V(),i) { vector ub; scalar m=freezerMask(mesh_.C()[i],sqrt(mesh_.V()[i]/0.01),mesh_.time().value(),kind,test,ub);
 const scalar t=mesh_.time().value(); const bool moving=(t<1 || (t>20 && t<21)); const scalar Kdrag=moving?min(scalar(1e6),scalar(20)/mesh_.time().deltaTValue()):scalar(1e6); km[i]=Kdrag*m; scalar a=km[i]*rho[i]*mesh_.V()[i];eqn.diag()[i]-=a;eqn.source()[i]-=a*ub; }
 km.correctBoundaryConditions(); ''',
}

CORRECT = {
    'upright': ''' const dictionary& ctx=fv::option::dict_.subDict("codeContext");
 const label kind=ctx.get<label>("kind"),test=ctx.get<label>("test");
 const auto& km=mesh_.lookupObject<volScalarField>("dragMask");
 for(const word name : {word("k"),word("nut"),word("alphat")}) {
 if(mesh_.foundObject<volScalarField>(name)) { auto& f=mesh_.lookupObjectRef<volScalarField>(name); forAll(f,i) if(kind==0 ? (uprightOpenShare(mesh_.time().value(),test)<1 && km[i]>0) : km[i]>5e5) f[i]=(name=="k"?1e-12:0); }
 } ''',
    'chest': ''' const auto& km=mesh_.lookupObject<volScalarField>("dragMask");
 for(const word name : {word("k"),word("nut"),word("alphat")}) {
 if(mesh_.foundObject<volScalarField>(name)) { auto& f=mesh_.lookupObjectRef<volScalarField>(name); forAll(f,i) if(km[i]>5e5) f[i]=(name=="k"?1e-12:0); }
 } ''',
}

CHEST_EXTRA = '''
solidTurbulence {type scalarCodedSource; active yes; name freezerSolidTurbulence; selectionMode all; fields (k omega);
 codeInclude #{ INCLUDE #};
 codeOptions #{ -I$(LIB_SRC)/finiteVolume/lnInclude #};
 codeAddSup #{ #};
 codeAddSupRho #{ (void)rho; (void)eqn; #};
 codeCorrect #{ #};
 codeConstrain #{
 const auto& km=mesh_.lookupObject<volScalarField>("dragMask");
 DynamicList<label> cells; DynamicList<scalar> values;
 forAll(km,i) if(km[i]>5e5) {cells.append(i); values.append(eqn.psi().name()=="k"?1e-12:1.0);}
 eqn.setValues(cells,values);
 #};
}

lidWork {type scalarCodedSource; active yes; name freezerLidWork; selectionMode all; fields (h);
 codeInclude #{ INCLUDE #};
 codeOptions #{ -I$(LIB_SRC)/finiteVolume/lnInclude #};
 codeAddSup #{ #};
 codeAddSupRho #{
 const auto& km=mesh_.lookupObject<volScalarField>("dragMask");
 const auto& U=mesh_.lookupObject<volVectorField>("U");
 forAll(km,i) {vector ub; freezerMask(mesh_.C()[i],sqrt(mesh_.V()[i]/0.01),mesh_.time().value(),1,0,ub);
 scalar power=-rho[i]*km[i]*((U[i]-ub)&ub);
 eqn.source()[i]-=mesh_.V()[i]*power;
 }
 #};
 codeConstrain #{ #}; codeCorrect #{ #};
}
'''


def write(case, kind, physics, pref):
    ki = 0 if kind == 'upright' else 1
    inc = '#include "' + physics + '"'
    for sub in ['constant', 'system']:
        (case / sub).mkdir(parents=True, exist_ok=True)
    for name in ['g', 'thermophysicalProperties', 'turbulenceProperties']:
        shutil.copyfile(TEMPLATE / 'constant' / name, case / 'constant' / name)
    shutil.copyfile(TEMPLATE / 'system/decomposeParDict', case / 'system/decomposeParDict')

    c = CONTROL[kind]
    (case / 'system/controlDict').write_text(header('controlDict') + f'''application buoyantPimpleFoam;
 startFrom latestTime; startTime 0; stopAt endTime; endTime {c['endTime']};
 deltaT {c['deltaT']}; adjustTimeStep yes; maxCo {c['maxCo']}; maxDeltaT {c['maxDeltaT']};
 writeControl adjustableRunTime; writeInterval 0.05; purgeWrite {c['purgeWrite']};
 writeFormat binary; writePrecision 10; writeCompression off; timeFormat general; timePrecision 9;
 runTimeModifiable true;
 #include "functions"
''')
    (case / 'system/fvSchemes').write_text(header('fvSchemes') + f'''ddtSchemes {{default Euler;}}
 gradSchemes {{default Gauss linear;}}
 divSchemes {{default none; {DIV_U_H[kind]} div(phi,K) Gauss upwind; div(phi,k) Gauss upwind; div(phi,omega) Gauss upwind; div(phi,fz) Gauss upwind; div(((rho*nuEff)*dev2(T(grad(U))))) Gauss linear;}}
 laplacianSchemes {{default Gauss linear corrected;}}
 interpolationSchemes {{default linear;}}
 snGradSchemes {{default corrected;}}
 fluxRequired {{default no; p_rgh;}}

wallDist {{method meshWave;}}
''')
    nOuter, nCorr = CORRECTORS[kind]
    (case / 'system/fvSolution').write_text(header('fvSolution') + f'''solvers {{
 "rho.*" {{solver diagonal;}}
 p_rgh {{solver GAMG; tolerance 1e-7; relTol 0.01; smoother DICGaussSeidel;}}
 p_rghFinal {{$p_rgh; relTol 0;}}
 "(U|h|k|omega|fz)" {{solver PBiCGStab; preconditioner DILU; tolerance 1e-8; relTol 0.01;}}
 "(U|h|k|omega|fz)Final" {{solver PBiCGStab; preconditioner DILU; tolerance 1e-8; relTol 0;}}
 }}
 PIMPLE {{momentumPredictor yes; nOuterCorrectors {nOuter}; nCorrectors {nCorr}; nNonOrthogonalCorrectors 0; pRefCell 0; pRefValue {pref};}}
 relaxationFactors {{equations {{".*" 1;}}}}
''')
    fvOptions = header('fvOptions') + f'''leafDrag {{ type vectorCodedSource; active yes; name freezerDrag; selectionMode all; fields (U);
 codeContext {{kind {ki}; test 0;}}
 codeInclude #{{ {inc} #}};
 codeOptions #{{ -I$(LIB_SRC)/finiteVolume/lnInclude #}};
 codeAddSup #{{ #}};
 codeAddSupRho #{{{ADD_SUP_RHO[kind]}#}};
 codeCorrect #{{{CORRECT[kind]}#}};
 codeConstrain #{{ #}};
}}
 buoyantK {{type buoyancyTurbSource; active yes; selectionMode all; beta 0.00364;}}
'''
    if kind == 'chest':
        fvOptions += CHEST_EXTRA.replace('INCLUDE', inc)
    (case / 'constant/fvOptions').write_text(fvOptions)

    # Every step the monitor writes, at each 0.05 s (and 0.625 and 1.25 s), to postProcessing/monitors/raw.csv:
    # t, cold_left, the gross flux out and in across the opening (m2/s per metre), the tracer in the cabinet and
    # the kitchen and its total, the tracer's mass, the heat the liner and food take from the air (W/m), the cold
    # pool's length and the reach below the sill, the leaf's or lid's largest slip, and the wall clock.
    monitor = (TEMPLATE / 'system/monitorCode').read_text().replace('KIND', str(ki))
    # (\x20: the solved runs' files have a space at the end of the saveMask line)
    functions = f'''functions {{
 saveMask {{type writeObjects; libs (utilityFunctionObjects); objects (dragMask); writeOption anyWrite; writeControl writeTime;}}\x20
 loadMask {{type readFields; libs (fieldFunctionObjects); fields (dragMask);}}
 tracer {{type scalarTransport; libs (solverFunctionObjects); field fz; rho rho; alphaD 1; alphaDt 1.428571; bounded01 false; executeControl timeStep; executeInterval 1; writeControl writeTime;}}
 monitor {{type coded; libs (utilityFunctionObjects); name freezerMonitor{kind}; executeControl timeStep; executeInterval 1;
 codeInclude #{{ {inc}
 #include <fstream>
 #include <iomanip>
 #}};
 codeOptions #{{ -I$(LIB_SRC)/finiteVolume/lnInclude #}};
 codeLibs #{{ -lfiniteVolume #}};
 codeExecute #{{ {monitor} #}};
 }}
 clip {{type surfaces; libs (sampling); writeControl writeTime; surfaceFormat vtk; fields (T U fz dragMask); interpolationScheme cellPoint; formatOptions {{vtk {{format binary; compression true;}}}} surfaces (section {{type cuttingPlane; planeType pointAndNormal; pointAndNormalDict {{point (0 0 0.005); normal (0 0 1);}} interpolate false;}});}}
'''
    if kind == 'chest':
        # the chest's re-solve also logged the field ranges every step and the opening's peak speed, and stopped
        # (without touching the fields) if T left 254.5-295 K or the speed passed 40 m/s before 2 s or 5 m/s after
        functions += '\n' + (TEMPLATE / 'system/chestHealth').read_text()
    (case / 'system/functions').write_text(functions + '}\n')


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument('kind', choices=['upright', 'chest'])
    ap.add_argument('case', type=Path)
    ap.add_argument('--physics', help="physics.H's absolute path in the coded sources (default: the case's copy)")
    ap.add_argument('--pref-value', default='101325', help='pRefValue, Pa (default 101325, from rest)')
    args = ap.parse_args()
    args.case.mkdir(parents=True, exist_ok=True)
    physics = args.physics
    if physics is None:
        shutil.copyfile(TEMPLATE / 'physics.H', args.case / 'physics.H')
        physics = str((args.case / 'physics.H').resolve())
    write(args.case, args.kind, physics, args.pref_value)
