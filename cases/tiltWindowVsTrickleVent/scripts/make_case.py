#!/usr/bin/env python3
"""Write one run's dictionaries and fields.

    python3 scripts/make_case.py window|vent <case> [--phase 300]
    python3 scripts/make_case.py --fields window|vent <case>

The first form writes <case>/constant (fvOptions, g, thermophysicalProperties, turbulenceProperties) and
<case>/system (controlDict, fvSchemes, fvSolution, decomposeParDict, initialSamplingDict, monitors), from
scripts/design.json and template/. The second writes <case>/0 once the mesh in <case>/constant/polyMesh is final.

window  the window on tilt: six porous bands up its frame plane hold the side triangles' and head gap's free area;
        the vent's duct is cut out (its ends the walls ventShut and ventShutOut)
vent    the window shut (its frame plane cut out: the walls windowShut, glass and wall by width, and windowShutOut);
        the wall vent's duct behind the radiator a porous zone holding its 5000 mm2 equivalent area

controlDict runs 0-1200 s, as the two solves together did: the first 300 s from rest with the section written every
0.625 s, then a continuation from the 300 s write with it written every 2.5 s (--phase 300 writes the first solve's
own controlDict, which stopped at 300 s). The solved runs' per-step monitor was a compiled library that is not
published here, and controlDict differs from theirs in that one line: here it includes system/monitors, a coded
function object (template/system/monitors) that writes the numbers this case reports.
"""
import json
import math
import os
import shutil
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
TOP = os.path.dirname(HERE)
sys.path.insert(0, HERE)
from split_frame import read_points, read_faces, read_labels, read_boundary  # noqa: E402

R = 8314.46261815324 / 28.96        # J/kg K, air at 28.96 kg/kmol
G = 9.81
T_OUT, T_IN = 273.15, 293.15
P0 = 1e5


def hdr(cls, obj):
    return "FoamFile {version 2.0; format ascii; class %s; object %s;}\n" % (cls, obj)


def g17(v):
    return "%.17g" % v


def write(case, rel, text):
    p = os.path.join(case, rel)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w") as f:
        f.write(text)


# ---------------------------------------------------------------- constant/
def fvoptions(run, d):
    r = d["radiator"]
    out = [hdr("dictionary", "fvOptions").rstrip("\n"),
           "radiator {type trvRadiator; selectionMode cellZone; cellZone radiator;"]
    for k in ("Q50", "n", "Crad", "Tsupply", "qNom", "Tclose", "Xp", "fMax", "tauSen", "TradInit", "TsenInit"):
        out.append("%s %s;" % (k, g17(r[k])))
    for k in ("roomMin", "roomMax", "sensorPoint"):
        out.append("%s (%s);" % (k, " ".join(repr(float(v)) for v in r[k])))
    out.append("sensorRadius %s;" % g17(r["sensorRadius"]))
    out.append("}")

    def porous(name, zone, dvec, fvec):
        return ("%s { type explicitPorositySource; explicitPorositySourceCoeffs {selectionMode cellZone; cellZone %s; "
                "type DarcyForchheimer; DarcyForchheimerCoeffs {d (%s); f (%s); coordinateSystem {origin (0 0 0); "
                "e1 (1 0 0); e2 (0 1 0);} } } }" % (name, zone, dvec, fvec))

    # the fins: vertical plates, so a resistance to horizontal flow only
    out.append(porous("finResistance", "radFins", "%r 0 0" % 1e7, "%r 0 0" % 1e4))
    w = d["walls"]
    lay = lambda ls: "\n".join(" (%.12g %.12g %.12g %d)" % tuple(x) for x in ls)
    out.append("sideWalls {type cellLayers; selectionMode cellZone; cellZone room; areaPerVolume %s; h %s; Tinit %s; "
               "layers (\n%s\n);}" % (g17(w["side_area_per_volume"]), w["side_h"], T_IN, lay(w["side_layers"])))
    fu = d["furniture"]
    out.append("furniture {type cellLayers; selectionMode cellZone; cellZone furniture; areaPerVolume %s; h %s; "
               "Tinit %s; layers (\n%s\n);}" % (g17(fu["area_per_volume_of_zone"]), fu["h"], T_IN, lay(fu["layers"])))
    out.append("buoyancyTurb {type buoyancyTurbSource; selectionMode all;}")
    # each open band (or the duct): its free area as a quadratic resistance, F = 1/(L (Cd phi)^2), and no
    # turbulence inside it, so heat and the tracer do not diffuse through the frame
    if run == "window":
        zones = [("windowBand%d" % i, b["F"], d["openings"]["band_omega"])
                 for i, b in enumerate(d["window_bands"]["bands"])]
    else:
        zones = [("ventDuct", d["vent"]["F"], d["openings"]["duct_omega"])]
    for zone, F, om in zones:
        out.append(porous(zone + "Resistance", zone, "0 0 0", " ".join([repr(F)] * 3)))
        out.append("%sTurbulenceOff {type scalarFixedValueConstraint; selectionMode cellZone; cellZone %s; "
                   "fieldValues {k 1e-10; omega %r;} }" % (zone, zone, om))
    return "\n".join(out) + "\n"


# ---------------------------------------------------------------- system/
MONITORS = ' #include "monitors"'


def sampling(name, fields, t0, t1, dt, patches):
    if patches is None:
        return ("%s {type surfaces; libs (\"libsampling.so\"); surfaceFormat vtk; fields (%s); interpolationScheme cell; "
                "timeStart %s; timeEnd %s; writeControl adjustableRunTime; writeInterval %s; formatOptions {vtk "
                "{format binary;}} surfaces (section {type cuttingPlane; planeType pointAndNormal; pointAndNormalDict "
                "{point (0 0 .5); normal (0 0 1);} interpolate false;}); }" % (name, fields, t0, t1, dt))
    surf = "\n".join("%s {type patch; patches (%s); interpolate false;}" % (p, p) for p in patches)
    return ("%s {type surfaces; libs (\"libsampling.so\"); surfaceFormat vtk; fields (%s); timeStart %s; timeEnd %s; "
            "writeControl adjustableRunTime; writeInterval %s; formatOptions {vtk {format binary;}} surfaces (%s\n);}"
            % (name, fields, t0, t1, dt, surf))


def controldict(run, phase, initial=False):
    shut = "ventShut" if run == "window" else "windowShut"
    walls = ["facade", "floor", "ceiling", "inner", shut]
    if initial:
        top = ("application buoyantPimpleFoam; startFrom startTime; startTime 0; stopAt endTime; endTime 1800;\n"
               " deltaT .001; adjustTimeStep yes; maxCo 1; maxDeltaT .05; writeControl adjustableRunTime; "
               "writeInterval 300; purgeWrite 2;\n")
    elif phase == 300:
        top = ("application buoyantPimpleFoam; startFrom startTime; startTime 0; stopAt endTime; endTime 300;\n"
               " deltaT .001; adjustTimeStep yes; maxCo 1; maxDeltaT .05; writeControl adjustableRunTime; "
               "writeInterval 60; purgeWrite 2;\n")
    else:
        top = ("application buoyantPimpleFoam; startFrom latestTime; startTime 0; stopAt endTime; endTime 1200;\n"
               " deltaT .001; adjustTimeStep yes; maxCo 1; maxDeltaT .05; writeControl adjustableRunTime; "
               "writeInterval 60; purgeWrite 0;\n")
    out = hdr("dictionary", "controlDict") + top + (
        " writeFormat ascii; writePrecision 12; writeCompression on; timeFormat general; timePrecision 12; "
        "runTimeModifiable false;\n libs (\"libhouse94.so\");\n functions {\n")
    if initial:
        # the t = 0 section, written by postProcess from the initial fields
        out += sampling("planesEarly", "T U fresh", 0, 1200, 1, None).replace(
            "writeControl adjustableRunTime; writeInterval 1;", "writeControl timeStep; writeInterval 1;") + "\n"
        out += sampling("wallsEarly", "T", 0, 1200, 1, walls).replace(
            "writeControl adjustableRunTime; writeInterval 1;", "writeControl timeStep; writeInterval 1;") + "\n"
        return out + "}"
    out += ("freshTransport {type scalarTransport; libs (\"libsolverFunctionObjects.so\"); field fresh; rho rho; "
            "alphaD 1.42857142857143; alphaDt 1.17647058823529; resetOnStartUp false; nCorr 0; log false; "
            "executeControl timeStep; writeControl writeTime;}\n")
    # the heat budget over the room and the inner reveal (from the frame's inner face, x = -0.03)
    out += (" budget {type houseBudget; libs (\"libhouse94.so\"); boxMin (-0.03 0 -1); boxMax (4.5 2.5 2); zones {room "
            "{min (0 0 -1); max (4.5 2.5 2);} low {min (0 0 -1); max (4.5 .3 2);} high {min (0 1.8 -1); max (4.5 2.5 "
            "2);}} gains (radiatorPower sideWallsPower furniturePower); losses (); stores (sideWallsStored "
            "furnitureStored); extra (radiatorWater); executeControl timeStep; writeControl timeStep;}\n")
    out += MONITORS + "\n"
    out += sampling("planesEarly", "T U fresh", 0, 300, 0.625, None) + "\n"
    out += sampling("wallsEarly", "T", 0, 300, 0.625, walls) + "\n"
    if phase == 300:
        out += sampling("planesLate", "T U fresh", 301, 301, 0.625, None) + "\n"
        out += sampling("wallsLate", "T", 301, 301, 0.625, walls) + "\n"
    else:
        out += sampling("planesLate", "T U fresh", 300.001, 1200, 2.5, None) + "\n"
        out += sampling("wallsLate", "T", 300.001, 1200, 2.5, walls) + "\n"
    return out + "\n}\n"


FVSOLUTION = hdr("dictionary", "fvSolution") + """solvers {
 "rho.*" {solver PCG; preconditioner DIC; tolerance 0; relTol 0;}
 p_rgh {solver GAMG; smoother DICGaussSeidel; tolerance 1e-8; relTol .01;}
 p_rghFinal {$p_rgh; tolerance 1e-7; relTol 0; maxIter 100;}
 "(U|h|e|k|omega)" {solver PBiCGStab; preconditioner DILU; tolerance 1e-7; relTol .1;}
 "(U|h|e|k|omega)Final" {$U; relTol 0;}
 fresh {solver PBiCGStab; preconditioner DILU; tolerance 1e-9; relTol 0;}
}
PIMPLE {momentumPredictor yes; nOuterCorrectors 2; nCorrectors 2; nNonOrthogonalCorrectors 0; pRefPoint (2 1.2 .5); pRefValue 100000;}
relaxationFactors {equations {".*" 1;}}
"""
DECOMPOSE = hdr("dictionary", "decomposeParDict") + "numberOfSubdomains 2; method simple; simpleCoeffs {n (2 1 1); delta .001;}"
G_FILE = hdr("uniformDimensionedVectorField", "g") + "dimensions [0 1 -2 0 0 0 0]; value (0 -9.81 0);"


def setup(run, case, phase):
    d = json.load(open(os.path.join(HERE, "design.json")))
    write(case, "constant/fvOptions", fvoptions(run, d))
    write(case, "constant/g", G_FILE)
    for f in ("thermophysicalProperties", "turbulenceProperties"):
        shutil.copy(os.path.join(TOP, "template", "constant", f), os.path.join(case, "constant", f))
    write(case, "system/controlDict", controldict(run, phase))
    write(case, "system/initialSamplingDict", controldict(run, phase, initial=True))
    write(case, "system/fvSolution", FVSOLUTION)
    write(case, "system/decomposeParDict", DECOMPOSE)
    for f in ("fvSchemes", "topoSetDict", "monitors"):
        shutil.copy(os.path.join(TOP, "template", "system", f), os.path.join(case, "system", f))
    for f in ("removeOpening", "patchSets", "createPatchDict"):
        shutil.copy(os.path.join(TOP, "template", "system", f + "." + run), os.path.join(case, "system", f))
    mon = os.path.join(case, "system", "monitors")
    text = open(mon).read().replace("OPENING_RUN", run)
    open(mon, "w").write(text)


# ---------------------------------------------------------------- 0/
def lw(layers, rback=None, tback=None, rsi=None):
    s = "type layeredWall; kappaMethod fluidThermo; layers ( %s );" % " ".join(
        "(%.12g %.12g %.12g %d)" % tuple(x) for x in layers)
    if rback is not None:
        s += " Rback %s; Tback %s;" % (g17(rback), tback)
    s += " Tinit %s;" % T_IN
    if rsi is not None:
        s += " Rsi %g;" % rsi
    return s + " value uniform %s;" % T_IN


def nonuniform(kind, vals):
    if kind == "scalar":
        body = "\n".join("%.12g" % v for v in vals)
    else:
        body = "\n".join("(%.12g %.12g %.12g)" % tuple(v) for v in vals)
    return "nonuniform List<%s>\n%d\n(\n%s\n)" % (kind, len(vals), body)


def fields(run, case):
    d = json.load(open(os.path.join(HERE, "design.json")))
    pm = os.path.join(case, "constant", "polyMesh")
    P = read_points(pm + "/points")
    F = read_faces(pm + "/faces")
    O = read_labels(pm + "/owner")
    B = read_boundary(pm + "/boundary")
    nc = int(O.max()) + 1
    fc = np.array([P[f].mean(0) for f in F])
    # cell centres of the axis-aligned hexes: the mean of their faces' centres
    cc = np.zeros((nc, 3))
    cnt = np.zeros(nc)
    N = read_labels(pm + "/neighbour")
    np.add.at(cc, O, fc)
    np.add.at(cnt, O, 1)
    np.add.at(cc, N, fc[:len(N)])
    np.add.at(cnt, N, 1)
    cc /= cnt[:, None]
    x, y = cc[:, 0], cc[:, 1]
    outdoors = x < -0.3
    if run == "window":
        # the outdoors and the reveal outside the frame start at 0 C; the frame's bands, the inner reveal and
        # the room at 20 C
        cold = x < -0.1
    else:
        # the duct starts full of outdoor air up to its room end; the inner reveal behind the shut frame at 20 C
        cold = outdoors | ((x < 0) & (y > 0.45) & (y < 0.55)) | ((x < -0.1) & (y > 0.85) & (y < 2.2))
    T = np.where(cold, T_OUT, T_IN)
    fresh = np.where(outdoors, 1.0, 0.0)
    p = P0 * np.exp(-G * y / (R * T))                 # barometric at each cell's own temperature
    rho = p / (R * T)
    p_rgh = p + rho * G * y                           # p - rho g.h with g.h = -9.81 y
    patches = [(b[0], b[2], b[3]) for b in B]
    w = d["walls"]
    wall_T = {
        "facade": lw(w["facade_layers"], w["facade_Rback"], w["Tback"], w["facade_Rsi"]),
        "ventShut": lw(w["facade_layers"], w["facade_Rback"], w["Tback"], w["facade_Rsi"]),
        "windowShut": lw(w["window_strip_layers"], w["window_strip_Rback"], w["Tback"], w["window_strip_Rsi"]),
        "floor": lw(w["floor_layers"], w["floor_Rback"], w["floor_Tback"], w["floor_Rsi"]),
        "ceiling": lw(w["ceiling_layers"], w["ceiling_Rback"], w["ceiling_Tback"], w["ceiling_Rsi"]),
        "inner": lw(w["inner_layers"], None, None, 0.4),
    }
    outdoor = ("outdoor", "outBottom", "outTop")

    def bc(field, name, n0, nf):
        yf = fc[n0:n0 + nf, 1]
        if name == "frontAndBack":
            return "type empty;"
        if name in outdoor:
            p0 = P0 * np.exp(-G * yf / (R * T_OUT))
            if field == "T":
                return "type inletOutlet; inletValue uniform %s; value uniform %s;" % (T_OUT, T_OUT)
            if field == "U":
                return "type pressureInletOutletVelocity; value uniform (0 0 0);"
            if field == "p_rgh":
                # still outdoor air: the barometric total pressure at each face, at 0 C
                prgh = p0 + p0 / (R * T_OUT) * G * yf
                if np.ptp(yf) == 0:
                    return "type prghTotalPressure; p0 uniform %.12g; value uniform %.12g;" % (p0[0], prgh[0])
                return "type prghTotalPressure; p0 %s;\n value %s;" % (nonuniform("scalar", p0),
                                                                        nonuniform("scalar", prgh))
            if field == "p":
                return "type calculated; value %s;" % nonuniform("scalar", p0) if np.ptp(yf) else \
                    "type calculated; value uniform %.12g;" % p0[0]
            if field == "k":
                return "type inletOutlet; inletValue uniform 1e-05; value uniform 1e-05;"
            if field == "omega":
                return "type inletOutlet; inletValue uniform 0.0577; value uniform 0.0577;"
            if field in ("nut", "alphat"):
                return "type calculated; value uniform 0;"
            if field == "fresh":
                return "type inletOutlet; inletValue uniform 1; value uniform 1;"
        if name == "extract":
            # the dwelling's continuous extract: a fixed flow out under the door, the landing's far side
            q = d["extract"]["per_m_m2_s"]
            return {"T": "type inletOutlet; inletValue uniform %s; value uniform %s;" % (T_IN, T_IN),
                    "U": "type flowRateOutletVelocity; volumetricFlowRate constant %r; value uniform (0 0 0);"
                         % round(q, 8),
                    "p_rgh": "type fixedFluxPressure; value uniform %s;" % P0,
                    "p": "type calculated; value uniform %s;" % P0,
                    "k": "type inletOutlet; inletValue uniform 1e-05; value uniform 1e-05;",
                    "omega": "type inletOutlet; inletValue uniform 0.0577; value uniform 0.0577;",
                    "nut": "type calculated; value uniform 0;",
                    "alphat": "type calculated; value uniform 0;",
                    "fresh": "type inletOutlet; inletValue uniform 0; value uniform 0;"}[field]
        # walls
        if field == "T":
            return wall_T.get(name, "type zeroGradient;")
        return {"U": "type noSlip;",
                "p_rgh": "type fixedFluxPressure; value uniform %s;" % P0,
                "p": "type calculated; value uniform %s;" % P0,
                "k": "type kLowReWallFunction; value uniform 1e-05;",
                "omega": "type omegaWallFunction; value uniform 0.0577;",
                "nut": "type nutkWallFunction; value uniform 0;",
                "alphat": "type compressible::alphatJayatillekeWallFunction; value uniform 0;",
                "fresh": "type zeroGradient;"}[field]

    spec = {
        "T": ("volScalarField", "[0 0 0 1 0 0 0]", nonuniform("scalar", T)),
        "U": ("volVectorField", "[0 1 -1 0 0 0 0]", "uniform (0 0 0)"),
        "p": ("volScalarField", "[1 -1 -2 0 0 0 0]", nonuniform("scalar", p)),
        "p_rgh": ("volScalarField", "[1 -1 -2 0 0 0 0]", nonuniform("scalar", p_rgh)),
        "k": ("volScalarField", "[0 2 -2 0 0 0 0]", "uniform 1e-05"),
        "omega": ("volScalarField", "[0 0 -1 0 0 0 0]", "uniform 0.0577"),
        "nut": ("volScalarField", "[0 2 -1 0 0 0 0]", "uniform 0"),
        "alphat": ("volScalarField", "[1 -1 -1 0 0 0 0]", "uniform 0"),
        "fresh": ("volScalarField", "[0 0 0 0 0 0 0]", nonuniform("scalar", fresh)),
    }
    for name, (cls, dims, internal) in spec.items():
        b = "\n".join(" %s { %s }" % (pn, bc(name, pn, n0, nf)) for pn, nf, n0 in patches)
        write(case, "0/" + name, hdr(cls, name) + "dimensions %s;\ninternalField %s;\nboundaryField {\n%s\n}\n"
              % (dims, internal, b))
    print("%s: 0/ written on %d cells (%d at 0 C, %d outdoor tracer)" % (case, nc, int(cold.sum()), int(outdoors.sum())))


if __name__ == "__main__":
    a = sys.argv[1:]
    if len(a) == 3 and a[0] == "--fields" and a[1] in ("window", "vent"):
        fields(a[1], a[2])
    elif len(a) >= 2 and a[0] in ("window", "vent"):
        phase = 300 if "--phase" in a and a[a.index("--phase") + 1] == "300" else 1200
        setup(a[0], a[1], phase)
    else:
        raise SystemExit(__doc__)
