"""Write one run's 0/, constant/ and system/ on its mesh variant.

configure(name, case, ...) is called by run_case.py. name is prerun, driverWindow or fourWindows.

prerun        the closed pickup at 31.29 m/s, every window shut (runs/mesh/prerun/), the cab's air at
              rest at the outside's 310.93 K and every surface adiabatic: the outside flow develops
              round the closed cab. Started from uniform flow outside the cab (or, with source, from
              another run's fields), it keeps only its last write.
driverWindow  the driver's window open, the other three shut (runs/mesh/driverWindow/);
fourWindows   all four open (runs/mesh/fourWindows/). Both start from the pre-run's last write
              (source): outside the cab and its window reveals every field is the pre-run's, cell
              for cell; inside them the air is reset to rest at 321.85 K and 1e5 Pa with no
              outside air in it, and the dashboard, the seats and the rest of the inside are held at
              346.95, 327.05 and 321.85 K. t = 0 is the instant the windows open.

The time scheme is the template's backward unless scheme is given; run_case.py gives Euler for
driverWindow by default, as it was solved (see the README for why).
"""
from common import *
import gzip
EXTERNAL=['inlet','outlet','sides','top']
def patches(case):
 return [n for n,b in re.findall(r'(\w+)\s*\{([^{}]+)\}',(Path(case)/'constant/polyMesh/boundary').read_text()) if 'nFaces' in b]
def field(case,name,dim,values,bcs,vector=False):
 """A binary, gzipped field file in 0/."""
 typ='vector' if vector else 'scalar'
 h=header(name,'volVectorField' if vector else 'volScalarField').replace('format ascii','format binary')+'dimensions ['+dim+'];\ninternalField '
 if isinstance(values,str):body=values.encode()
 else:
  a=np.asarray(values,dtype='<f8');body=f'nonuniform List<{typ}>\n{len(a)}\n('.encode()+a.tobytes()+b')'
 data=h.encode()+body+b';\nboundaryField\n{\n'+''.join(p+'\n{'+bcs[p]+'}\n' for p in patches(case)).encode()+b'}\n'
 p=Path(case)/'0'/(name+'.gz');p.parent.mkdir(parents=True,exist_ok=True)
 with gzip.open(p,'wb',compresslevel=3) as f:f.write(data)
def readfield(path,n,vector=False):
 """The internal field of an OpenFOAM field file (ASCII or binary, plain or .gz) as an array."""
 path=Path(path);data=gzip.open(str(path)+'.gz','rb').read() if Path(str(path)+'.gz').exists() else path.read_bytes()
 m=re.search(rb'internalField\s+uniform\s+([^;]+);',data)
 if m:
  v=np.fromstring(m[1].decode().replace('(','').replace(')',''),sep=' ')
  return np.tile(v,(n,1)) if vector else np.full(n,v[0])
 m=re.search(rb'internalField\s+nonuniform\s+List<\w+>\s+(\d+)\s*\(',data);assert m, str(path)
 count=int(m[1]);assert count==n
 if b'format      binary' in data[:1200] or b'format binary' in data[:1200]:
  a=np.frombuffer(data,dtype='<f8',count=count*(3 if vector else 1),offset=m.end()).copy()
 else:a=np.fromstring(data[m.end():data.index(b')',m.end())].decode(),sep=' ')
 return a.reshape(-1,3) if vector else a

def planes(end,burst=False,drop=0):
 """The sampled planes, every 0.0125 s: the plan at head height (z 1.52 m) interpolated (head) and
 as cell values (headCells), and the lengthwise section through the driver's side (y -0.42 m);
 with drop < 2 also a plan at the window sills (z 1.36 m) and with drop < 1 the centre section.
 The solved runs had drop 2, to keep their disk use in hand. burst adds the head plans every
 0.0025 s over 4.0-4.5 s, which the driverWindow run had."""
 defs=[('head',(0,0,1.52),(0,0,1),True),('headCells',(0,0,1.52),(0,0,1),False),('driverSide',(0,-.42,0),(0,1,0),True)]
 if drop<2:defs += [('sill',(0,0,1.36),(0,0,1),True)]
 if drop<1:defs += [('centre',(0,0,0),(0,1,0),True)]
 def obj(name,interval,ds,extra=''):
  vec=lambda p:'('+' '.join(map(str,p))+')'
  return name+''' {type surfaces; libs (sampling); executeControl timeStep; executeInterval 1; writeControl adjustableRunTime; writeInterval '''+str(interval)+'''; surfaceFormat vtk; formatOptions {vtk {format binary; compression true;}} fields (T U p outdoor); interpolate true; '''+extra+''' surfaces\n{\n'''+''.join(f'{n} {{type cuttingPlane; point {vec(pt)}; normal {vec(no)}; bounds (-1.92 -2.72 0) (8.32 2.72 3.12); interpolate {str(inter).lower()};}}\n' for n,pt,no,inter in ds)+'}}\n'
 s=obj('clipPlanes',.0125,defs)
 if burst:
  b0=4 if end>=4.5 else end-.5;s+=obj('headBurst',.0025,defs[:2],f'timeStart {b0}; timeEnd {b0+.5};')
 return s

def configure(name,case,end,source=None,scheme=None,volumeinterval=None,steps=0,drop=None):
 """steps > 0 stops the solve, with a write, after that many time steps (the monitor does it)."""
 case=Path(case);case.mkdir(parents=True,exist_ok=True);pre=name=='prerun'
 if drop is None:drop=0 if pre else 2
 if volumeinterval is None:volumeinterval={'prerun':.25,'driverWindow':1.0,'fourWindows':4.0}[name]
 mesh=ROOT/'mesh'/name
 if not (case/'constant/polyMesh').exists():shutil.copytree(mesh/'constant/polyMesh',case/'constant/polyMesh',ignore=shutil.ignore_patterns('sets'))
 ps=patches(case);walls=[p for p in ps if p not in EXTERNAL]
 arr=np.load(ROOT/'mesh/base/mesh_arrays.npz');C=arr['C'];n=len(C);hot=hotmask(C)
 kIn=1.5*(.01*SPEED)**2;omegaIn=np.sqrt(kIn)/(.09**.25*.5)   # 1% intensity, 0.5 m length scale
 U=np.tile([SPEED,0,0],(n,1));U[hot]=0
 vals={'U':U,'T':np.full(n,T_OUT) if pre else np.where(hot,T_CAB,T_OUT),'p':np.full(n,1e5),'k':np.where(hot,1e-5,kIn),'omega':np.where(hot,.1,omegaIn),'nut':np.zeros(n),'alphat':np.zeros(n),'outdoor':np.where(hot,0.,1.)}
 if source:
  for f in ['U','T','p','k','omega','nut','alphat']:vals[f]=readfield(Path(source)/f,n,f=='U')
  for f,val in [('U',0),('T',T_OUT if pre else T_CAB),('p',1e5),('k',1e-5),('omega',.1),('nut',0),('alphat',0)]:vals[f][hot]=val
 for f,dim in [('U','0 1 -1 0 0 0 0'),('T','0 0 0 1 0 0 0'),('p','1 -1 -2 0 0 0 0'),('k','0 2 -2 0 0 0 0'),('omega','0 0 -1 0 0 0 0'),('nut','0 2 -1 0 0 0 0'),('alphat','1 -1 -1 0 0 0 0'),('outdoor','0 0 0 0 0 0 0')]:
  bc={p:'type zeroGradient;' for p in ps}
  if f=='U':
   for p in walls:bc[p]='type noSlip;'
   for p in ['inlet','road']:bc[p]=f'type fixedValue; value uniform ({SPEED} 0 0);'
   bc['outlet']=f'type inletOutlet; inletValue uniform ({SPEED} 0 0); value uniform ({SPEED} 0 0);'
   for p in ['sides','top']:bc[p]=f'type freestream; freestreamValue uniform ({SPEED} 0 0); value uniform ({SPEED} 0 0);'
  elif f=='T':
   bc['inlet']=f'type fixedValue; value uniform {T_OUT};';bc['outlet']=f'type inletOutlet; inletValue uniform {T_OUT}; value uniform {T_OUT};'
   if not pre:
    for p,t in [('dashboard',T_DASH),('seats',T_SEAT),('cabinInterior',T_CAB)]:bc[p]=f'type fixedValue; value uniform {t};'
  elif f=='p':
   for p in ['outlet','sides','top']:bc[p]='type waveTransmissive; psi thermo:psi; gamma 1.4; fieldInf 1e5; lInf 5; value uniform 1e5;'
  elif f in ['k','omega']:
   value=kIn if f=='k' else omegaIn
   for p in walls:bc[p]=f'type {"kqRWallFunction" if f=="k" else "omegaWallFunction"}; value uniform {value};'
   bc['inlet']=f'type fixedValue; value uniform {value};';bc['outlet']=f'type inletOutlet; inletValue uniform {value}; value uniform {value};'
  elif f in ['nut','alphat']:
   bc={p:'type calculated; value uniform 0;' for p in ps}
   for p in walls:bc[p]=('type nutkWallFunction; value uniform 0;' if f=='nut' else 'type compressible::alphatJayatillekeWallFunction; Prt 1; value uniform 0;')
  elif f=='outdoor':bc['inlet']='type fixedValue; value uniform 1;';bc['outlet']='type inletOutlet; inletValue uniform 1; value uniform 1;'
  if f in ['T','k','omega','outdoor']:
   v={'T':T_OUT,'outdoor':1,'k':kIn,'omega':omegaIn}[f]
   for p in ['sides','top']:bc[p]=f'type inletOutlet; inletValue uniform {v}; value uniform {v};'
  field(case,f,dim,vals[f],bc,f=='U')
 for f in ['thermophysicalProperties','turbulenceProperties']:shutil.copy2(TEMPLATE/'constant'/f,case/'constant'/f)
 sch=(TEMPLATE/'system/fvSchemes').read_text()
 if scheme and scheme!='backward':
  sch=sch.replace('ddtSchemes      { default backward; }','ddtSchemes      { default '+scheme+'; }  // not backward: under it the shut cab\'s 120-132 Hz standing mode grew (README)')
 write(case/'system/fvSchemes',sch)
 shutil.copy2(TEMPLATE/'system/fvSolution',case/'system/fvSolution')
 funcs='''outdoorTransport {type scalarTransport; libs (solverFunctionObjects); field outdoor; phi phi; rho rho; alphaD 1.40845070422535; alphaDt 1; nCorr 1; tolerance 0; executeControl timeStep; executeInterval 1; writeControl writeTime;}\n'''
 if not pre:funcs+=planes(end,name=='driverWindow',drop)
 funcs+='vehicleForces {type forces; libs (forces); patches (bodyExterior cabinInterior dashboard seats occupants "glass.*"); p p; U U; rho rho; pRef 1e5; CofR (0 0 0); writeControl timeStep; writeInterval 1;}\n'
 funcs+='wallHeat {type wallHeatFlux; libs (fieldFunctionObjects); patches (dashboard seats cabinInterior); executeControl timeStep; executeInterval 1; writeControl none;}\n'
 funcs+=(SCRIPTS/'diagnostics.template').read_text().replace('STEPSTOP',str(steps))
 # pressure, velocity and temperature every step at five points in the cab (0-4: before the driver's
 # face, the front passenger's, the two rear passengers' and the cab's centre) and just inside and
 # just outside each window's middle
 points=[(2.82,-.54,1.52),(2.82,.54,1.52),(3.70,-.54,1.52),(3.70,.54,1.52),(3,0,1.30)]
 for _,y,a,b in openings:points += [((a+b)/2,y*.90,1.52),((a+b)/2,y*1.10,1.52)]
 funcs+='earProbes {type probes; libs (sampling); writeControl timeStep; writeInterval 1; fields (p U T); probeLocations (\n'+''.join('('+' '.join(map(str,p))+')\n' for p in points)+');}\n'
 write(case/'system/controlDict',header('controlDict')+f'''application rhoPimpleFoam;
startFrom startTime; startTime 0; stopAt endTime; endTime {end:g}; deltaT {'1e-5' if pre else '8e-06'};
adjustTimeStep yes; maxCo 1; maxDeltaT .001;
writeControl adjustableRunTime; writeInterval {volumeinterval}; purgeWrite {1 if pre else 0};
writeFormat binary; writePrecision 12; writeCompression on; timeFormat general; timePrecision 12; runTimeModifiable false;
functions {{
'''+funcs+'}\n')
 if not pre:write(case/'system/initialSurfaces',header('initialSurfaces')+'functions {readInitial {type readFields; libs (fieldFunctionObjects); fields (T U p outdoor);}\n'+planes(end,False,drop)+'}\n')
 return case
