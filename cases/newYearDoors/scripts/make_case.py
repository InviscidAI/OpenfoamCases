#!/usr/bin/env python3
"""Write one run of newYearDoors, as it stood when its solve started at midnight (t = 0).

    python3 scripts/make_case.py both|back RUN_DIR [--nprocs N]
    python3 scripts/make_case.py --stage shut both|back RUN_DIR [--nprocs N]
    python3 scripts/make_case.py --stage closework both|back WORK_DIR
    python3 scripts/make_case.py --stage replanes both|back RUN_DIR

Default stage (t = 0, doors open): writes RUN_DIR/constant/polyMesh (mesh A, both doorways open, written
directly as a polyMesh, not by blockMesh), RUN_DIR/0 (the house at 20 C, the gardens and the street at 0 C,
the breeze's pressures on the open boundaries, air at rest), RUN_DIR/constant (fvOptions for the open doors)
and RUN_DIR/system (controlDict 0-120 s). Allrun then adds the radiator and furniture zones with topoSet and,
for 'back', takes the front door's leaf out of mesh A with topoSet + subsetMesh (mesh C).

--stage shut rewrites constant/fvOptions (the doors shut: the outer doorways' resistance on their 20 mm
undercuts only) and system/controlDict (120 s on to 3600 s) once scripts/close_doors.py has put mesh B
into RUN_DIR/120.

--stage closework writes the controlDict of Allrun's closure copy of the run (start and end at 120 s), so that
topoSet and subsetMesh read and write the 120 s fields.

--stage replanes rewrites system/controlDict for the optional re-run from the 120 s write to 901 s with
the section saved every 0.5 s from 180.25 s (for the animation only; see the README).

x runs from the street into the house: front garden x < -0.24, front wall and door -0.24-0, hall 0-2.0,
partition 2.0-2.1 (its doorway open throughout), living room 2.1-7.1, back wall and door 7.1-7.34, back
garden x > 7.34; y up from the floor, ceilings at 2.5 m, door heads at 2.03 m, door undercuts 20 mm.
One cell deep in z: everything is per metre of the 5 m wide house.
"""
import argparse
import shutil
from pathlib import Path

import numpy as np

CASE = Path(__file__).resolve().parents[1]
TEMPLATE = CASE / "template"


# --------------------------------------------------------------------------------------------- the grid
def H(obj, cl="dictionary"):
    return f"FoamFile {{version 2.0; format ascii; class {cl}; object {obj};}}\n"


def L(a):
    return f"{len(a)}\n(\n" + "\n".join(map(str, a)) + "\n)\n"


def segment(a, b, n):
    return np.linspace(a, b, n + 1)


def graded(a, b, n, reverse=False):
    w = np.geomspace(.02, .048, n)
    w *= (b - a) / w.sum()
    if reverse:
        w = w[::-1]
    return np.r_[a, a + np.cumsum(w)]


x = np.unique(np.round(np.concatenate([
    graded(-1.74, -.54, 37, True), segment(-.54, -.24, 15), segment(-.24, 0, 12), segment(0, 2, 100),
    segment(2, 2.1, 5), segment(2.1, 7.1, 250), segment(7.1, 7.34, 12), segment(7.34, 7.64, 15),
    graded(7.64, 8.84, 37)]), 12))
y = np.round(np.r_[0, .02, np.linspace(.02, 2.03, 102)[1:], np.linspace(2.03, 2.5, 25)[1:], graded(2.5, 3, 16)[1:]], 12)
PATCHES = ["frontOpen", "frontSky", "backOpen", "backSky", "frontGround", "backGround", "houseOutside", "thresholds",
           "exterior", "floor", "ceiling", "partition", "frontLeaf", "backLeaf", "frontAndBack"]


def grid():
    """Cells, faces, zones and the open boundaries' face centres of mesh A."""
    cells, ids = [], {}
    for j in range(len(y) - 1):
        for i in range(len(x) - 1):
            X, Y = (x[i] + x[i + 1]) / 2, (y[j] + y[j + 1]) / 2
            # air: the gardens and the street to 3 m, the doorways to the door head, the hall and the living room
            air = X < -.24 or X > 7.34 or (Y < 2.03) or (0 < X < 2 and Y < 2.5) or (2.1 < X < 7.1 and Y < 2.5)
            if air:
                ids[i, j] = len(cells)
                cells.append((i, j))
    cc = np.array([[(x[i] + x[i + 1]) / 2, (y[j] + y[j + 1]) / 2, .5] for i, j in cells])
    pids, points = {}, []

    def pid(i, j, k):
        if (i, j, k) not in pids:
            pids[i, j, k] = len(points)
            points.append(f"({x[i]:.12g} {y[j]:.12g} {k})")
        return pids[i, j, k]

    def name(i, j, d):
        X, Y = (x[i] + x[i + 1]) / 2, (y[j] + y[j + 1]) / 2
        if d == 0:
            return "frontOpen" if i == 0 else ("houseOutside" if abs(x[i] - 7.34) < 1e-8 else ("partition" if abs(x[i] - 2.1) < 1e-8 else "exterior"))
        if d == 1:
            return "backOpen" if i == len(x) - 2 else ("houseOutside" if abs(x[i + 1] + .24) < 1e-8 else ("partition" if abs(x[i + 1] - 2) < 1e-8 else "exterior"))
        if d == 2:
            if j == 0:
                return "frontGround" if X < -.24 else ("backGround" if X > 7.34 else ("thresholds" if X < 0 or X > 7.1 else "floor"))
            return "houseOutside"
        if d == 3:
            if j == len(y) - 2:
                return "frontSky" if X < 0 else "backSky"
            if Y < 2.03:
                return "partition" if 2 < X < 2.1 else "exterior"
            return "ceiling"
        return "frontAndBack"

    internal, bd = [], {p: [] for p in PATCHES}
    for n, (i, j) in enumerate(cells):
        vs = [pid(i, j, 0), pid(i + 1, j, 0), pid(i + 1, j + 1, 0), pid(i, j + 1, 0),
              pid(i, j, 1), pid(i + 1, j, 1), pid(i + 1, j + 1, 1), pid(i, j + 1, 1)]
        faceverts = [[vs[k] for k in row] for row in [[0, 4, 7, 3], [1, 2, 6, 5], [0, 1, 5, 4], [3, 7, 6, 2], [0, 3, 2, 1], [4, 5, 6, 7]]]
        for d, nb in enumerate([(i - 1, j), (i + 1, j), (i, j - 1), (i, j + 1), None, None]):
            if nb in ids:
                if ids[nb] > n:
                    internal.append((faceverts[d], n, ids[nb], i, j, d))
            else:
                bd[name(i, j, d)].append((faceverts[d], n, -1, i, j, d))
    X, Y = cc[:, 0], cc[:, 1]
    front, back = (X > -.24) & (X < 0) & (Y < 2.03), (X > 7.1) & (X < 7.34) & (Y < 2.03)
    inner = (X > 2) & (X < 2.1) & (Y < 2.03)
    hall, living = (X > 0) & (X < 2), (X > 2.1) & (X < 7.1)
    zones = dict(frontDoorway=front, innerDoorway=inner, backDoorway=back, frontUnder=front & (Y < .02),
                 backUnder=back & (Y < .02), frontLeafZone=front & (Y > .02), backLeafZone=back & (Y > .02),
                 hall=hall, living=living, livingLow=living & (Y < 1.25), livingHigh=living & (Y >= 1.25),
                 hallLow=hall & (Y < .3), house=hall | inner | living, frontGarden=X < -.24, backGarden=X > 7.34)
    centres = {}
    for p in PATCHES:
        centres[p] = [[x[i] if d == 0 else x[i + 1] if d == 1 else (x[i] + x[i + 1]) / 2,
                       y[j] if d == 2 else y[j + 1] if d == 3 else (y[j] + y[j + 1]) / 2, .5] for _, _, _, i, j, d in bd[p]]
    return dict(cells=cells, cc=cc, points=points, internal=internal, bd=bd, zones=zones, centres=centres)


def write_mesh(g, M):
    M.mkdir(parents=True, exist_ok=True)
    internal, bd = g["internal"], g["bd"]
    faces = internal + sum([bd[p] for p in PATCHES], [])
    (M / "points").write_text(H("points", "vectorField") + L(g["points"]))
    (M / "faces").write_text(H("faces", "faceList") + L(["4(" + " ".join(map(str, f[0])) + ")" for f in faces]))
    (M / "owner").write_text(H("owner", "labelList") + L([f[1] for f in faces]))
    (M / "neighbour").write_text(H("neighbour", "labelList") + L([f[2] for f in internal]))
    s = H("boundary", "polyBoundaryMesh") + str(len(PATCHES)) + "\n(\n"
    start = len(internal)
    for p in PATCHES:
        kind = "empty" if p == "frontAndBack" else "patch" if p in PATCHES[:4] else "wall"
        s += f"{p}\n{{type {kind}; nFaces {len(bd[p])}; startFace {start};}}\n"
        start += len(bd[p])
    (M / "boundary").write_text(s + ")\n")
    s = H("cellZones", "regIOobject") + str(len(g["zones"])) + "\n(\n"
    for z, mask in g["zones"].items():
        s += f"{z}\n{{ type cellZone; cellLabels List<label>\n" + L(np.where(mask)[0]) + ";}\n"
    (M / "cellZones").write_text(s + ")\n")
    # the three door planes, whole, undercut only and above the undercut: the door-flow monitor's faces
    s = H("faceZones", "regIOobject") + "9\n(\n"
    for nm, px, sgn in [("frontDoorPlane", 0, 1), ("innerDoorPlane", 2.1, 1), ("backDoorPlane", 7.1, -1)]:
        for suf, low, high in [("", 0, 2.03), ("Under", 0, .02), ("Above", .02, 2.03)]:
            idsf, flip = [], []
            for q, f in enumerate(internal):
                _, _, _, i, j, d = f
                fx = x[i] if d == 0 else x[i + 1] if d == 1 else 1e9
                fy = (y[j] + y[j + 1]) / 2
                if abs(fx - px) < 1e-9 and low < fy < high:
                    idsf.append(q)
                    flip.append("true" if (1 if d == 1 else -1) != sgn else "false")
            s += f"{nm + suf}\n{{ type faceZone; faceLabels List<label>\n" + L(idsf) + "; flipMap List<bool>\n" + L(flip) + ";}\n"
    (M / "faceZones").write_text(s + ")\n")
    (M / "pointZones").write_text(H("pointZones", "regIOobject") + "0\n(\n)\n")


# --------------------------------------------------------------------------------------------- the fields
RG = 8314.46261815324 / 28.96
T_IN, T_OUT = 293.15, 273.15
# the breeze, Beaufort 2 (2.5 m/s at 10 m, 1.08 m/s at 1 m), as Swami and Chandra's mean wall pressure
# coefficients, +0.60 windward and -0.36 leeward: +0.446 Pa on the front garden, -0.268 Pa on the back
# garden; the house starts at 0.089 Pa, between the two.
P_FRONT, P_BACK, P_HOUSE = .446, -.268, .089


def num(v):
    """A number as the solved runs carry it: %.14g, then %.12g on every literal with a decimal point."""
    s = f"{v:.14g}"
    return format(float(s), ".12g") if "." in s else s


def nonuniform(v):
    return "nonuniform List<scalar>\n" + str(len(v)) + "\n(\n" + "\n".join(num(q) for q in v) + "\n)"


def head(field, cl):
    return f"FoamFile {{version 2; format ascii; class {cl}; object {field};}}\n"


FACADE = """type layeredWall; kappaMethod fluidThermo;
 layers ( (0.013 0.50 1300000 6) (0.030 1.33 2000000 6) (0.070 1.33 2000000 7) );
 Rback 0.6087; Tback 273.15; Rsi 0.40;
 insideMin (-0.001 -1 -1); insideMax (7.101 4 2); Tinit 293.15; value uniform 293.15;"""
WALLS = {
    "exterior": FACADE,
    "floor": "type layeredWall; kappaMethod fluidThermo; layers ( (0.020 1.13 2000000 10) (0.080 1.13 2000000 8) ); "
             "Rback 3.7415; Tback 273.15; Rsi 0.17; Tinit 293.15; value uniform 293.15;",
    "ceiling": "type layeredWall; kappaMethod fluidThermo; layers ( (0.0125 0.16 798000 8) ); "
               "Rback 0.3067; Tback 293.15; Rsi 0.10; Tinit 293.15; value uniform 293.15;",
    "partition": "type layeredWall; kappaMethod fluidThermo; layers ( (0.0125 0.16 798000 8) );  Tinit 293.15; value uniform 293.15;",
    "frontLeaf": FACADE,
    "backLeaf": FACADE,
}


def fields(g):
    cc, zones, centres = g["cc"], g["zones"], g["centres"]
    X, Y = cc[:, 0], cc[:, 1]
    garden = (X < -.24) | (X > 7.34)
    T = np.where(garden, T_OUT, T_IN)
    offsets = np.where(X < -.24, P_FRONT, np.where(X > 7.34, P_BACK, P_HOUSE))
    p = (1e5 + offsets) * np.exp(-9.81 * Y / (RG * T))
    rho = p / (RG * T)
    omega = num(np.sqrt(1e-5) / (.09 ** .25 * .1))
    k = np.where(zones["frontDoorway"] | zones["innerDoorway"] | zones["backDoorway"], 1e-10, 1e-5)
    out = {}
    walls = PATCHES[4:14]

    def simple(field, cl, dims, internal, bcs):
        s = head(field, cl) + f"dimensions [{dims}];\ninternalField {internal};\nboundaryField {{\n"
        for b in PATCHES:
            s += f"{b} {{ {bcs(b)} }}\n"
        out[field] = s + "}\n"

    simple("U", "volVectorField", "0 1 -1 0 0 0 0", "uniform (0 0 0)",
           lambda b: "type empty;" if b == "frontAndBack" else "type pressureInletOutletVelocity; value uniform (0 0 0);" if b in PATCHES[:4] else "type noSlip;")
    simple("alphat", "volScalarField", "1 -1 -1 0 0 0 0", "uniform 0",
           lambda b: "type empty;" if b == "frontAndBack" else "type calculated; value uniform 0;" if b in PATCHES[:4] else "type compressible::alphatJayatillekeWallFunction; Prt 0.85; value uniform 0;")
    simple("nut", "volScalarField", "0 2 -1 0 0 0 0", "uniform 0",
           lambda b: "type empty;" if b == "frontAndBack" else "type calculated; value uniform 0;" if b in PATCHES[:4] else "type nutkWallFunction; value uniform 0;")
    simple("omega", "volScalarField", "0 0 -1 0 0 0 0", "uniform " + omega,
           lambda b: "type empty;" if b == "frontAndBack" else f"type inletOutlet; inletValue uniform {omega}; value uniform {omega};" if b in PATCHES[:4] else f"type omegaWallFunction; value uniform {omega};")
    simple("k", "volScalarField", "0 2 -2 0 0 0 0", nonuniform(k),
           lambda b: "type empty;" if b == "frontAndBack" else "type inletOutlet; inletValue uniform 1e-5; value uniform 1e-5;" if b in PATCHES[:4] else "type kLowReWallFunction; value uniform 1e-5;")
    simple("p", "volScalarField", "1 -1 -2 0 0 0 0", nonuniform(p),
           lambda b: "type empty;" if b == "frontAndBack" else "type calculated; value uniform 100000;")

    def prgh(b):
        if b == "frontAndBack":
            return "type empty;"
        if b in PATCHES[:4]:
            yy = np.array(centres[b])[:, 1]
            p0 = (1e5 + (P_FRONT if b.startswith("front") else P_BACK)) * np.exp(-9.81 * yy / (287.1 * T_OUT))
            return "type prghTotalPressure; rho rho; p0 " + nonuniform(p0) + "; value uniform 100000;"
        return "type fixedFluxPressure; value uniform 100000;"
    simple("p_rgh", "volScalarField", "1 -1 -2 0 0 0 0", nonuniform(p + rho * 9.81 * Y), prgh)
    # 'smoke': a passive tracer of the outdoor air (1 outside, 0 in the house), kept from an earlier version of
    # this case; it changes nothing in the flow
    simple("smoke", "volScalarField", "0 0 0 0 0 0 0", nonuniform(np.where(garden, 1., 0.)),
           lambda b: "type empty;" if b == "frontAndBack" else "type inletOutlet; inletValue uniform 1; value uniform 1;" if b in PATCHES[:4] else "type zeroGradient;")

    s = head("T", "volScalarField") + "dimensions [0 0 0 1 0 0 0];\ninternalField " + nonuniform(T) + ";\nboundaryField {\n"
    for b in PATCHES:
        if b in PATCHES[:4]:
            s += f"{b} {{ type inletOutlet; inletValue uniform 273.15; value uniform 273.15; }}\n"
        elif b in ("frontGround", "backGround", "houseOutside", "thresholds"):
            s += f"{b}\n{{\ntype zeroGradient;\n}}\n\n"
        elif b in WALLS:
            s += f"{b}\n{{\n{WALLS[b]}\n}}\n\n\n\n"
        else:
            s += f"{b} {{ type empty; }}\n"
    out["T"] = s + "}\n"
    return out


# --------------------------------------------------------------------------------------------- the dictionaries
def porosity(zone, F):
    return (f"resist_{zone} {{type explicitPorositySource; selectionMode cellZone; cellZone {zone}; explicitPorositySourceCoeffs "
            f"{{ selectionMode cellZone; cellZone {zone}; type DarcyForchheimer; DarcyForchheimerCoeffs {{d (0 0 0); f ({F} {F} {F}); "
            "coordinateSystem {type cartesian; origin (0 0 0); coordinateRotation {type axesRotation; e1 (1 0 0); e2 (0 1 0);} } } } }\n")


# each doorway as a band of cells carrying its free area as a Forchheimer resistance, F = 1/(L (Cd phi)^2),
# Cd 0.6, L the band's depth (the 0.24 m walls, the 0.10 m partition) and phi the open fraction of the band
# over the house's 5 m width: an open 0.91 x 2.03 m outer door 0.182, the open 0.81 x 2.03 m living-room door
# 0.162; a shut outer door's 20 mm undercut band carries 50 cm2 of leak per door (ours, not sourced; the
# door's gap and its share of the house's other cracks), 0.001 m per metre over 0.02 m, phi 0.05
F_OPEN = "349.416558207767"       # 1/(0.24 (0.6 x 0.182)^2)
F_INNER = "1058.442988026893"     # 1/(0.10 (0.6 x 0.162)^2)
F_UNDER = "4629.62962962963"      # 1/(0.24 (0.6 x 0.05)^2)

RADIATORS = """
hallRadiator
{
 type trvRadiator; selectionMode cellZone; cellZone hallRadiator;
 Q50 156.8; n 1.29; Crad 3595.12; Tsupply 343.15; qNom 0.0010026444;
 Tclose 294.030368; Xp 2; fMax 1.232877; tauSen 600;
 sensorPoint (1.45 0.69 0.5); sensorRadius 0.04; TsenInit 293.15; TradInit 319.89391093;
 roomMin (0 0 -1); roomMax (2.0 2.5 2);
}
livingRadiator
{
 type trvRadiator; selectionMode cellZone; cellZone livingRadiator;
 Q50 196.0; n 1.29; Crad 4493.9; Tsupply 343.15; qNom 0.0016331030;
 Tclose 294.266171; Xp 2; fMax 1.232877; tauSen 600;
 sensorPoint (5.15 0.69 0.5); sensorRadius 0.04; TsenInit 293.15; TradInit 325.98511960;
 roomMin (2.1 0 -1); roomMax (7.1 2.5 2);
}
sideWalls
{
 type cellLayers; selectionMode cellZone; cellZone house;
 areaPerVolume 0.4; h 2.5; Tinit 293.15;
 layers ( (0.013 0.50 1300000 6) (0.0275 1.33 2000000 6) (0.080 1.33 2000000 6) );
}
furniture
{
 type cellLayers; selectionMode cellZone; cellZone furniture;
 areaPerVolume 2.791371693888423; h 2.5; Tinit 293.15;
 layers ( (0.02 0.3 840000 8) );
}
infiltration
{
 type infiltration; selectionMode all; airChangesPerHour 0.4; Cp 1005; Tout 273.15;
 boxMin (0 0 -1); boxMax (7.1 2.5 2);
}
"""


def fvoptions(run, shut):
    s = H("fvOptions") + "buoyancyTurb {type buoyancyTurbSource; selectionMode all;}\n" + porosity("innerDoorway", F_INNER)
    if shut:
        s += porosity("frontUnder", F_UNDER) + porosity("backUnder", F_UNDER)
    else:
        # open: the whole outer doorway; 'back' keeps its shut front door's undercut
        s += porosity("frontDoorway", F_OPEN) if run == "both" else porosity("frontUnder", F_UNDER)
        s += porosity("backDoorway", F_OPEN)
    for z in ["frontDoorway", "innerDoorway", "backDoorway"]:
        s += f"quiet_{z} {{type scalarFixedValueConstraint; selectionMode cellZone; cellZone {z}; fieldValues {{k 1e-10;}}}}\n"
    return s + RADIATORS


def sampler(name, early=True, initial=False, walls=False, every=None, start=None, end=None, control=None):
    wc = control or ("timeStep" if initial else "adjustableRunTime")
    wi = every if every is not None else 1 if initial else 0.5 if early else 7.5
    ts = start if start is not None else 0 if early else 180.01
    te = end if end is not None else 180 if early else 3600
    s = (f"{name}\n{{\n type surfaces; libs (sampling);\n executeControl timeStep; executeInterval 1;\n"
         f" writeControl {wc}; writeInterval {wi};\n timeStart {ts}; timeEnd {te};\n"
         " surfaceFormat vtk; formatOptions {vtk {format binary; compression true;}}\n")
    if walls:
        return s + " fields (T);\n surfaces {walls {type patch; patches (exterior frontLeaf backLeaf floor ceiling partition); interpolate false;}}\n}\n"
    return s + " fields (T U smoke);\n surfaces {section {type cuttingPlane; point (0 0 0.5); normal (0 0 1); interpolate false;}}\n}\n"


BUDGET = """budget
{
 type houseBudget; libs ("libhouse94.so");
 boxMin (0 0 -1); boxMax (7.1 2.5 2);
 zones
 {
 hall {min (0 0 -1); max (2.0 2.5 2);}
 living {min (2.1 0 -1); max (7.1 2.5 2);}
 livingLow {min (2.1 0 -1); max (7.1 1.2 2);}
 livingHigh {min (2.1 1.2 -1); max (7.1 2.5 2);}
 house {min (0 0 -1); max (7.1 2.5 2);}
 }
 gains (hallRadiatorPower livingRadiatorPower sideWallsPower furniturePower);
 losses (infiltrationPower); stores (sideWallsStored furnitureStored);
 extra (hallRadiatorWater livingRadiatorWater);
 executeControl timeStep; writeControl timeStep;
}
"""


def controldict(end, start=0, replanes=False):
    # writeFormat ascii is needed: layeredWall's nested 'layers' list does not read back from a binary field
    s = H("controlDict") + f"""
libs ("libhouse94.so");
application buoyantPimpleFoam; startFrom {'startTime' if start == 0 else 'latestTime'}; startTime {start};
stopAt endTime; endTime {end}; deltaT 0.001; adjustTimeStep yes; maxCo 1; maxDeltaT 0.1;
writeControl adjustableRunTime; writeInterval 120; purgeWrite {0 if end == 120 else 3};
writeFormat ascii; writePrecision 12; writeCompression on;
timeFormat general; timePrecision 12; runTimeModifiable false;
functions
{{
tracer {{type scalarTransport; libs (solverFunctionObjects); field smoke; phi phi; rho rho; alphaD 1.40845; alphaDt 1.0; executeControl timeStep; executeInterval 1; writeControl writeTime;}}
extrema {{type fieldMinMax; libs (fieldFunctionObjects); fields (T smoke U); mode magnitude; location true; writeControl timeStep; writeInterval 1; log false;}}
abort {{type abort; libs (utilityFunctionObjects); file "STOP_AT_NEXT_WRITE"; action nextWrite; executeControl timeStep; executeInterval 1;}}
"""
    s += sampler("planesEarly") + sampler("planesLate", False) + BUDGET
    s += sampler("wallsEarly", walls=True) + sampler("wallsLate", False, walls=True)
    if replanes:
        # runTime, not adjustableRunTime: it writes on the step nearest each 0.5 s mark and never shortens a
        # step, so the re-run takes the original's time steps
        s += "\n" + sampler("planesRe", every=0.5, start=180.25, end=901, control="runTime")
    return s + '\n#include "monitor94"\n}\n'


def topo(leaf):
    box = "(-0.24 0.020000001 -1) (0 2.03 2)" if leaf == "front" else "(7.10 0.020000001 -1) (7.34 2.03 2)"
    return (H("topoSetDict") + "actions ({name keep; type cellSet; action new; source boxToCell; box (-2 -1 -1) (10 4 2);} "
            f"{{name keep; type cellSet; action subtract; source boxToCell; box {box};}} );\n")


def write_system(c, run, nprocs, stage):
    (c / "system").mkdir(parents=True, exist_ok=True)
    (c / "constant").mkdir(parents=True, exist_ok=True)
    if stage != "closework":
        (c / "constant/fvOptions").write_text(fvoptions(run, stage != "open"))
    cd = {"open": controldict(120), "shut": controldict(3600, 120), "closework": controldict(120, 120),
          "replanes": controldict(901, 120, True)}[stage]
    (c / "system/controlDict").write_text(cd)
    (c / "system/decomposeParDict").write_text(H("decomposeParDict") + f"numberOfSubdomains {nprocs}; method simple; simpleCoeffs {{n ({nprocs} 1 1); delta .001;}}\n")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--stage", choices=["open", "shut", "closework", "replanes"], default="open")
    ap.add_argument("run", choices=["both", "back"])
    ap.add_argument("dir")
    ap.add_argument("--nprocs", type=int, default=8)
    a = ap.parse_args()
    c = Path(a.dir)
    if a.stage != "open":
        write_system(c, a.run, a.nprocs, a.stage)
        return
    if (c / "0").exists() or (c / "constant/polyMesh").exists():
        raise SystemExit(f"{c} already holds a case; ./Allclean first")
    g = grid()
    write_mesh(g, c / "constant/polyMesh")
    (c / "0").mkdir(parents=True)
    for f, text in fields(g).items():
        (c / "0" / f).write_text(text)
    for sub in ["constant", "system"]:
        (c / sub).mkdir(parents=True, exist_ok=True)
        for f in (TEMPLATE / sub).iterdir():
            shutil.copyfile(f, c / sub / f.name)
    write_system(c, a.run, a.nprocs, "open")
    for leaf in ["front", "back"]:
        (c / "system" / f"topoSetDict.{leaf}").write_text(topo(leaf))
    (c / "case.foam").touch()
    print(f"{c}: mesh A, {len(g['cells'])} cells; 0/, constant/ and system/ for '{a.run}' with the doors open")


if __name__ == "__main__":
    main()
