#!/usr/bin/env python3
"""Write one heater's case on the mesh scripts/make_mesh.py built: 0/, constant/ and system/ for chtMultiRegionFoam,
the firing table as the fire's two heat sources, the isothermal hydrostatic starting pressure, the monitor and the
radiation clock (scripts/metrics.foam, scripts/radiation_clock.foam) and the decomposition.

    python3 scripts/make_case.py contraflow|bell CASEDIR FIRING_CSV [nProcs]

This is the study's case dresser (dress.py), the hydrostatic part of its test preparation and the production
controlDict and decomposeParDict its driver wrote, joined, with the test-only modes and the core-pinning wrapper left
out. What it writes is what the solved runs have, the regions' fvSchemes included: the study's dresser wrote
wallDist inside one line for both regions, and the runs carry it on its own line in the gas's and not in the
masonry's, which is what this writes.
"""
import pathlib,json,re,csv,sys
R=pathlib.Path(__file__).resolve().parents[1]
def header(obj,cls='dictionary'):return f'FoamFile\n{{version 2.0; format ascii; class {cls}; object {obj};}}\n'
def put(c,p,s,cls='dictionary'):
 p=c/p;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(header(p.name,cls)+s)
def patches(c,r):
 s=(c/f'constant/{r}/polyMesh/boundary').read_text();return [(n,re.search(r'\btype\s+(\w+);',b)[1]) for n,b in re.findall(r'(\w+)\s*\{([^{}]*)\}',s) if 'nFaces' in b]
def field(c,r,n,dims,val,bcs,vector=False):
 put(c,f'0/{r}/{n}',f'dimensions [{dims}];\ninternalField {val};\nboundaryField\n{{\n'+ '\n'.join(f'{p}\n{{\n{("type empty;" if typ=="empty" else bcs(p))}\n}}' for p,typ in patches(c,r))+'\n}\n','volVectorField' if vector else 'volScalarField')
def source(c,region,firing):
 # The fire: 65 % of the heat into the fire zone's gas, 35 % into the firebox lining, per metre of section depth.
 zone='fire_zone' if region=='gas' else 'lining'
 col='fire_to_gas_W_per_m' if region=='gas' else 'fire_to_lining_W_per_m'
 rows=list(csv.DictReader(pathlib.Path(firing).open()));tc=list(rows[0])[0]
 exp='table\n(\n'+'\n'.join(f'({a[tc]} {a[col]})' for a in rows)+'\n)'
 put(c,f'constant/{region}/fvOptions',f'fire {{type scalarSemiImplicitSource; active yes; selectionMode cellZone; cellZone {zone}; volumeMode absolute; sources {{h {{explicit {exp}; implicit 0;}}}}}}\n'+('buoyancy {type buoyancyTurbSource; active yes; selectionMode all;}\n' if region=='gas' else ''))
def control(c,end=3600,outer=1,co=2):
 functions=(R/'scripts/metrics.foam').read_text()
 functions+=(R/'scripts/radiation_clock.foam').read_text()
 functions+='\nabort {type abort; libs (utilityFunctionObjects); file "$FOAM_CASE/STOP_AT_NEXT_WRITE"; action nextWrite;}\nabortNow {type abort; libs (utilityFunctionObjects); file "$FOAM_CASE/STOP_NOW"; action writeNow;}\n'
 functions+='''
clipStopControl {
 type coded; libs (utilityFunctionObjects); name heaterClipStop90; region gas;
 executeControl timeStep; executeInterval 1; writeControl none;
 codeInclude #{
 #include "fvCFD.H"
 #};
 codeExecute #{
 const fvMesh& m=mesh(); const scalar t=m.time().value();
 if(mag(t/2.5-round(t/2.5))<1e-7 && isFile(m.time().globalPath()/"STOP_AT_NEXT_WRITE"))
  const_cast<Time&>(m.time()).writeAndEnd();
 return true;
 #};
}
'''
 for r,fields in [('gas','T U p_rgh qr wallHeatFlux'),('masonry','T')]:
  functions+=f'\nsection_{r} {{type surfaces; libs (sampling); region {r}; writeControl adjustableRunTime; writeInterval 2.5; surfaceFormat vtk; formatOptions {{vtk {{format binary;}}}} interpolate false; fields ({fields}); surfaces {{section {{type cuttingPlane; point (0 0 .5); normal (0 0 1); interpolate false;}}}}}}\n'
 functions+='\ngasWalls {type surfaces; libs (sampling); region gas; writeControl adjustableRunTime; writeInterval 2.5; surfaceFormat vtk; formatOptions {vtk {format binary;}} interpolate false; fields (T qr wallHeatFlux); surfaces {walls {type patch; patches (gas_to_masonry); interpolate false;}}}\n'
 put(c,'system/controlDict',f'application chtMultiRegionFoam; startFrom startTime; startTime 0; stopAt endTime; endTime {end}; deltaT .001; writeControl adjustableRunTime; writeInterval 60; purgeWrite 0; writeFormat binary; writePrecision 12; writeCompression on; timeFormat general; timePrecision 10; runTimeModifiable false; adjustTimeStep yes; maxCo {co}; maxDi 10; maxDeltaT .25; functions\n{{\n{functions}\n}}\n')
 put(c,'system/fvSolution',f'PIMPLE {{nOuterCorrectors {outer};}} solvers {{}}')

def cell_centres(c,r):
 """Cell centres of a region's polyMesh (ASCII, hexahedra): the mean of each cell's face centres."""
 import numpy as np
 def body(p):
  s=re.sub(r'/\*.*?\*/|//[^\n]*','',p.read_text(),flags=re.S);s=s[s.index('}')+1:];return s[s.index('(')+1:s.rindex(')')]
 m=c/f'constant/{r}/polyMesh'
 pts=np.array([list(map(float,a.split())) for a in re.findall(r'\(([^()]*)\)',body(m/'points'))])
 faces=[list(map(int,a.split())) for a in re.findall(r'\d+\s*\(([^()]*)\)',body(m/'faces'))]
 own=np.array(body(m/'owner').split(),dtype=int);nei=np.array(body(m/'neighbour').split(),dtype=int)
 n=own.max()+1;xyz=np.zeros((n,3));nn=np.zeros(n)
 for j,f in enumerate(faces):
  mid=pts[f].mean(0);xyz[own[j]]+=mid;nn[own[j]]+=1
  if j<len(nei):xyz[nei[j]]+=mid;nn[nei[j]]+=1
 return xyz/nn[:,None]

def dress(c,heater,firing,nprocs=4):
 c=pathlib.Path(c);spec=json.loads((c/'mesh_spec.json').read_text());T=318.15
 put(c,'constant/g','dimensions [0 1 -2 0 0 0 0]; value (0 -9.81 0);','uniformDimensionedVectorField')
 put(c,'constant/gas/hRef','dimensions [0 1 0 0 0 0 0]; value .125;','uniformDimensionedScalarField')
 put(c,'constant/gas/thermophysicalProperties','''thermoType {type heRhoThermo; mixture pureMixture; transport sutherland; thermo janaf; equationOfState perfectGas; specie specie; energy sensibleEnthalpy;}
mixture {specie {molWeight 28.9644;} thermodynamics {Tlow 200; Thigh 6000; Tcommon 1000; highCpCoeffs (3.08793 .00124597 -4.23719e-7 6.74775e-11 -3.97077e-15 -995.263 5.95961); lowCpCoeffs (3.5684 -.000678729 1.55371e-6 -3.29937e-12 -4.66395e-13 -1062.35 3.71583);} transport {As 1.458e-6; Ts 110.4;}}
''')
 put(c,'constant/masonry/thermophysicalProperties','thermoType {type heSolidThermo; mixture pureMixture; transport constIso; thermo hConst; equationOfState rhoConst; specie specie; energy sensibleEnthalpy;} mixture {specie {molWeight 50;} transport {kappa 1.2;} thermodynamics {Hf 0; Cp 1000;} equationOfState {rho 2000;}}')
 put(c,'constant/gas/turbulenceProperties','simulationType RAS; RAS {RASModel kOmegaSST; turbulence on; printCoeffs on;}')
 put(c,'constant/gas/combustionProperties','combustionModel none;')
 rz=spec['radiation_zones'];zs=' '.join(f'"{n}" ({a})' for n,(_,a) in rz.items())
 put(c,'constant/gas/radiationProperties',f'radiation on; radiationModel fvDOM; fvDOMCoeffs {{nPhi 8; nTheta 1; maxIter 50; tolerance 1e-5;}} solverFreq 100000000; absorptionEmissionModel multiBandZoneAbsorptionEmission; multiBandZoneAbsorptionEmissionCoeffs {{absorptivity (0); emissivity (0); zones {{absorptivity ({zs}); emissivity ({zs});}}}} scatterModel none; sootModel none;')
 put(c,'constant/gas/boundaryRadiationProperties','".*" {type opaqueDiffusive; wallAbsorptionEmissionModel {type multiBandAbsorption; absorptivity (.9); emissivity (.9);}}')
 put(c,'constant/masonry/radiationProperties','radiationModel none;')
 # As the solved runs have them: the gas's wallDist (for k-omega SST) on a line of its own, none for the masonry.
 schemes='ddtSchemes {default Euler;} gradSchemes {default Gauss linear;} divSchemes {default Gauss linear; div(phi,U) Gauss limitedLinear 1; div(phi,h) Gauss limitedLinear 1; div(phi,k) bounded Gauss upwind; div(phi,omega) bounded Gauss upwind;} laplacianSchemes {default Gauss linear corrected;} interpolationSchemes {default linear;} snGradSchemes {default corrected;} fluxRequired {default no; p_rgh;}'
 put(c,'system/gas/fvSchemes',schemes+'\nwallDist {method meshWave;}\n')
 put(c,'system/masonry/fvSchemes',schemes)
 put(c,'system/gas/fvSolution','solvers {rho {solver PCG; preconditioner DIC; tolerance 1e-9; relTol .01;} rhoFinal {$rho; relTol 0;} p_rgh {solver GAMG; smoother GaussSeidel; tolerance 1e-7; relTol .01;} p_rghFinal {$p_rgh; relTol 0;} "(U|h|k|omega)" {solver PBiCGStab; preconditioner DILU; tolerance 1e-8; relTol .01;} "(U|h|k|omega)Final" {solver PBiCGStab; preconditioner DILU; tolerance 1e-8; relTol 0;} "Ii.*" {solver GAMG; smoother symGaussSeidel; tolerance 1e-9; relTol 0;}} PIMPLE {momentumPredictor yes; nCorrectors 2; nNonOrthogonalCorrectors 0;} relaxationFactors {equations {".*" 1;}}')
 put(c,'system/masonry/fvSolution','solvers {h {solver PCG; preconditioner DIC; tolerance 1e-9; relTol 0;} hFinal {$h;}} PIMPLE {nNonOrthogonalCorrectors 0;}')
 interface=lambda method,qr:f'type compressible::turbulentTemperatureRadCoupledMixed; Tnbr T; kappaMethod {method}; qr {qr}; qrNbr {"qr" if method=="solidThermo" else "none"}; value uniform {T};'
 field(c,'gas','T','0 0 0 1 0 0 0',f'uniform {T}',lambda p:interface('fluidThermo','qr') if p=='gas_to_masonry' else 'type fixedValue; value uniform 291.15;' if p=='grate' else f'type zeroGradient; value uniform {T};')
 field(c,'masonry','T','0 0 0 1 0 0 0',f'uniform {T}',lambda p:interface('solidThermo','none') if p=='masonry_to_gas' else f'type externalWallHeatFluxTemperature; mode coefficient; h uniform 3; Ta constant 291.15; emissivity .9; qr none; kappaMethod solidThermo; value uniform {T};' if p=='outer' else 'type zeroGradient;')
 field(c,'gas','U','0 1 -1 0 0 0 0','uniform (0 0 0)',lambda p:'type noSlip;' if p=='gas_to_masonry' else 'type flowRateInletVelocity; massFlowRate constant .07; rho rho; rhoInlet 1.196; value uniform (0 .2926 0);' if p=='grate' else 'type pressureInletOutletVelocity; value uniform (0 0 0);',True)
 field(c,'masonry','p','1 -1 -2 0 0 0 0','uniform 100000',lambda p:'type zeroGradient;')
 # Isothermal hydrostatic starting pressure at 318.15 K, referenced to the exits' height (y = 0.125 m).
 cc=cell_centres(c,'gas');pv=1e5*__import__('numpy').exp(-9.81*(cc[:,1]-.125)/(8314.46261815324/28.9644*318.15))
 text='nonuniform List<scalar>\n'+str(len(pv))+'\n(\n'+'\n'.join('%.12g'%v for v in pv)+'\n)'
 field(c,'gas','p','1 -1 -2 0 0 0 0',text,lambda p:'type calculated; value uniform 100000;')
 field(c,'gas','p_rgh','1 -1 -2 0 0 0 0','uniform 100000',lambda p:'type prghPressure; p uniform 100000; value uniform 100000;' if p.startswith('exit') else 'type fixedFluxPressure; value uniform 100000;')
 vel=.07/(.2*(1e5/(287.05*291.15)));k=1.5*(.1*vel)**2;om=k**.5/(.09**.25*.01)
 for n,dim,wall,val in [('k','0 2 -2 0 0 0 0','kqRWallFunction',k),('omega','0 0 -1 0 0 0 0','omegaWallFunction',om),('nut','0 2 -1 0 0 0 0','nutkWallFunction',0),('alphat','1 -1 -1 0 0 0 0','compressible::alphatJayatillekeWallFunction',0)]:
  field(c,'gas',n,dim,f'uniform {val}',lambda p,n=n,wall=wall,val=val:f'type {wall}; value uniform {val};' if p=='gas_to_masonry' else f'type fixedValue; value uniform {val};' if p=='grate' else f'type inletOutlet; inletValue uniform {val}; value uniform {val};' if n in ['k','omega'] else 'type calculated; value uniform 0;')
 field(c,'gas','IDefault','1 0 -3 0 0 0 0','uniform 0',lambda p:'type greyDiffusiveRadiation; value uniform 0;')
 for r in ['gas','masonry']:source(c,r,firing)
 # The monitor reads the bell's own wall rectangles when this marker is present.
 if heater=='bell':(c/'BELL').touch()
 control(c)
 put(c,'system/decomposeParDict',f'numberOfSubdomains {nprocs}; method scotch;')
 for r in ['gas','masonry']:(c/f'system/{r}/decomposeParDict').write_text((c/'system/decomposeParDict').read_text())

if __name__=='__main__':
 if len(sys.argv) not in (4,5) or sys.argv[1] not in ('contraflow','bell'):sys.exit(__doc__)
 dress(sys.argv[2],sys.argv[1],sys.argv[3],int(sys.argv[4]) if len(sys.argv)==5 else 4)
 print(sys.argv[2])
