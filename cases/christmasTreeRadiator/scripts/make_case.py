"""Write one run of the Christmas tree case: its mesh, its fields and its dictionaries.

    python3 scripts/make_case.py over|far <runDir> [--nprocs N]

over  the tree's stand just in front of the radiator, the trunk at x = 0.34465 m, so the canopy stands over
      the panel and against the window wall
far   the same tree with its trunk at x = 3.95 m, by the inner wall

The room is a vertical 2-D section, x from the window wall (0) to the inner wall (5 m), y from the floor (0)
to the ceiling (2.5 m), one cell thick (z = 0 to 1 m). The mesh is written directly as a polyMesh from a
graded Cartesian grid with lines on every edge of the radiator, the window and the stand; both runs share the
grid. Cells are left out of it in two places: the radiator's steel front panel (x = 0.103-0.123, y = 0.15-0.75,
its faces the patch radiatorPanel) and the tree's stand (0.40 m wide and 0.20 m tall, centred on the trunk,
its faces the patch stand). The window wall is three patches: wallBelow (under 0.90 m), glass (0.90-2.30 m)
and wallAbove. The convector behind the panel (x = 0.040-0.103, y = 0.15-0.75) is the cellZone convector.

The tree is the cellZone tree: every cell whose centre lies inside a cone 2 m tall and 2 m wide at its
lowest branches (y = 0.30 m, half-width 1.0 m, tip at y = 2.10 m) round the trunk, less any cell behind the
radiator panel's face below its top (x < 0.123 m and y < 0.75 m). Over the radiator, the part of the cone
beyond the window wall's inner face (x < 0) has no cells, so it is not in the zone either.

The files under template/ are copied in unchanged. 0/T, 0/G, 0/qr, 0/p and 0/p_rgh (hydrostatic at 16 C,
1e5 Pa at mid-height), constant/boundaryRadiationProperties, system/controlDict, system/points93,
system/decomposeParDict and system/initialSurfaces are written here.
"""
import argparse
import json
import re
import shutil
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
CASE = HERE.parent
TEMPLATE = CASE / "template"

TAMB = 289.15                # 16 C, the air and every wall layer at the start
TRUNK = {"over": 0.34465, "far": 3.950}
# probes of T: three points just inside the canopy's window-facing side at y = 0.5, 1.0 and 1.5 m, three on
# its axis, and nine in the room. Across the room they are 50 mm inside the cone's window-side edge; over the
# radiator, where that edge lies beyond the wall, they were placed by hand in the zone's window-side cells.
EDGE = {"over": [(.173, .5, .5), (.050, 1., .5), (.0613, 1.5, .5)],
        "far": [(TRUNK["far"] - (2.100 - y) / 1.800 + .050, y, .5) for y in [.5, 1., 1.5]]}


def H(obj, cls="dictionary"):
    return f"FoamFile {{ version 2.0; format ascii; class {cls}; object {obj}; }}\n"


def graded(keys, size):
    """Grid lines between each pair of key lines, spaced as size(t) wants, a whole number of cells each."""
    out = []
    for a, b in zip(keys[:-1], keys[1:]):
        t = np.linspace(a, b, 2001)
        w = 1 / size(t)
        s = np.r_[0, np.cumsum((w[1:] + w[:-1]) / 2 * np.diff(t))]
        n = int(np.ceil(s[-1]))
        # the cells under the ceiling, set by hand
        n = {(2.3, 2.38): 6, (2.38, 2.44): round(s[-1]), (2.44, 2.5): 10}.get((a, b), n)
        out.extend(np.interp(np.linspace(0, s[-1], n + 1), s, t)[:-1])
    return np.r_[out, keys[-1]]


# x: cells of at most 6.7 mm to 0.30 m (the gap behind the radiator, the convector, the panel and the over stand),
# at most 24.8 mm from 1.2 to 4.7 m and 12 mm at the inner wall; lines at every stand's and canopy's key x.
x = graded([0, .040, .103, .123, .143, .250, .300, .943, 1., 1.143, 1.343, 2.143, 2.950, 3.750, 3.950, 4.150,
            4.850, 4.950, 5.],
           lambda t: np.interp(t, [0, .3, 1., 1.2, 4.7, 5.], [.0067, .0067, .0198, .0248, .0248, .012]))
# y: at most 8 mm to 1.1 m (the floor, the stand, the radiator, the sill), 14.9 mm up the glass, 6 mm under the ceiling.
y = graded([0, .150, .200, .300, .750, .900, 1.100, 1.400, 2.100, 2.300, 2.380, 2.440, 2.500],
           lambda t: np.interp(t, [0, 1.1, 1.4, 2.38, 2.44, 2.5], [.008, .008, .0149, .0149, .006, .006]))


def mesh(case, trunk):
    nx, ny = len(x) - 1, len(y) - 1
    cc, ids = [], {}
    for j in range(ny):
        for i in range(nx):
            xc, yc = (x[i] + x[i + 1]) / 2, (y[j] + y[j + 1]) / 2
            if .103 < xc < .123 and .15 < yc < .75:  # the steel panel: no air
                continue
            if abs(xc - trunk) < .200 and yc < .200:  # the stand: no air
                continue
            ids[i, j] = len(cc)
            cc.append((xc, yc, .5))
    cc = np.array(cc)

    def p(i, j, k):
        return (k * len(y) + j) * len(x) + i

    pts = np.array([(a, b, k) for k in (0, 1) for b in y for a in x])
    pm = case / "constant/polyMesh"
    pm.mkdir(parents=True)
    internal = []
    bd = {k: [] for k in ["floor", "ceiling", "innerWall", "wallBelow", "glass", "wallAbove", "stand",
                          "radiatorPanel", "frontAndBack"]}
    for (i, j), c in ids.items():
        # left, right, bottom, top, back (z = 0), front (z = 1), each oriented outward
        fs = [([p(i, j, 0), p(i, j, 1), p(i, j + 1, 1), p(i, j + 1, 0)], (i - 1, j)),
              ([p(i + 1, j, 0), p(i + 1, j + 1, 0), p(i + 1, j + 1, 1), p(i + 1, j, 1)], (i + 1, j)),
              ([p(i, j, 0), p(i + 1, j, 0), p(i + 1, j, 1), p(i, j, 1)], (i, j - 1)),
              ([p(i, j + 1, 0), p(i, j + 1, 1), p(i + 1, j + 1, 1), p(i + 1, j + 1, 0)], (i, j + 1)),
              ([p(i, j, 0), p(i, j + 1, 0), p(i + 1, j + 1, 0), p(i + 1, j, 0)], None),
              ([p(i, j, 1), p(i + 1, j, 1), p(i + 1, j + 1, 1), p(i, j + 1, 1)], None)]
        for d, (v, n) in enumerate(fs):
            if d >= 4:
                bd["frontAndBack"].append((v, c))
                continue
            if n in ids:
                if d in (1, 3):  # each internal face once, from the cell below or left of it
                    internal.append((v, c, ids[n]))
                continue
            if n[0] < 0:
                yc = (y[j] + y[j + 1]) / 2
                name = "wallBelow" if yc < .9 else ("glass" if yc < 2.3 else "wallAbove")
            elif n[0] >= nx:
                name = "innerWall"
            elif n[1] < 0:
                name = "floor"
            elif n[1] >= ny:
                name = "ceiling"
            elif .103 < (x[n[0]] + x[n[0] + 1]) / 2 < .123 and .15 < (y[n[1]] + y[n[1] + 1]) / 2 < .75:
                name = "radiatorPanel"
            else:
                name = "stand"
            bd[name].append((v, c))
    internal.sort(key=lambda a: (a[1], a[2]))
    faces = [a[0] for a in internal]
    own = [a[1] for a in internal]
    nbr = [a[2] for a in internal]
    bounds = []
    for name, ff in bd.items():
        bounds.append((name, len(ff), len(faces)))
        faces.extend(a[0] for a in ff)
        own.extend(a[1] for a in ff)
    used = sorted(set(v for f in faces for v in f))
    remap = {v: i for i, v in enumerate(used)}

    def lst(name, cls, items):
        with (pm / name).open("w") as f:
            f.write(H(name, cls) + f"{len(items)}\n(\n")
            f.write("\n".join(items))
            f.write("\n)\n")

    lst("points", "vectorField", [f"({a:.10g} {b:.10g} {c:.10g})" for a, b, c in pts[used]])
    lst("faces", "faceList", ["4(" + " ".join(str(remap[v]) for v in f) + ")" for f in faces])
    lst("owner", "labelList", list(map(str, own)))
    lst("neighbour", "labelList", list(map(str, nbr)))
    txt = H("boundary", "polyBoundaryMesh") + f"{len(bounds)}\n(\n"
    for name, n, start in bounds:
        txt += f'{name}\n{{\n type {"empty" if name == "frontAndBack" else "wall"};\n nFaces {n};\n startFace {start};\n}}\n'
    (pm / "boundary").write_text(txt + ")\n")

    def zone(name, labels):
        return f"{name}\n{{\n type cellZone;\n cellLabels List<label>\n{len(labels)}\n(\n" + "\n".join(map(str, labels)) + "\n);\n}\n"

    conv = np.where((cc[:, 0] > .04) & (cc[:, 0] < .103) & (cc[:, 1] > .15) & (cc[:, 1] < .75))[0]
    tree = ((cc[:, 1] >= .300) & (cc[:, 1] <= 2.100) & (abs(cc[:, 0] - trunk) <= (2.100 - cc[:, 1]) / 1.800)
            & ~((cc[:, 0] < .123) & (cc[:, 1] < .750)))
    (pm / "cellZones").write_text(H("cellZones", "regIOobject") + "2\n(\n" + zone("convector", conv)
                                  + zone("tree", np.where(tree)[0]) + ")\n")
    for name in ["faceZones", "pointZones"]:
        (pm / name).write_text(H(name, "regIOobject") + "0\n(\n)\n")
    return cc, nx, ny, conv, tree, bounds


def wall(name):
    """0/T's entry for a wall: radLayerWall, its surface balance and a 1-D layer with heat capacity behind."""
    th, k, rc, N, h, ta, eps = .0127, .1587, 723991., 24, 0, 0, .9  # gypsum board: the ceiling, the inner wall
    if name.startswith("wall"):
        th, k, rc = .05, .57, 1300000                    # dense plaster on the window wall
    if name == "floor":
        th, k, rc = .019, .106, 1237411.2                # wood
    if name == "glass":
        N, h, ta, eps = 0, 4.403, 273.15, .84          # U 2.8 W/m2K to 0 C outside, no storage
    if name == "stand":
        N = 0                                            # adiabatic, no storage
    return (f"{name}\n{{ type radLayerWall; kappaMethod fluidThermo; Tinit {TAMB}; Q 0; h {h}; Ta {ta}; nLayers {N}; "
            f"thickness {th}; conductivity {k}; rhoCp {rc}; emissivity {eps}; value uniform {TAMB}; }}\n")


def fields(case, cc, bounds):
    txt = H("T", "volScalarField") + f"dimensions [0 0 0 1 0 0 0];\ninternalField uniform {TAMB};\nboundaryField\n{{\n"
    for name, n, start in bounds:
        if name == "frontAndBack":
            txt += "frontAndBack { type empty; }\n"
        elif name == "radiatorPanel":
            txt += "radiatorPanel { type fixedValue; value uniform 343.15; }\n"  # 70 C
        else:
            txt += wall(name)
    (case / "0/T").write_text(txt + "}\n")
    rad = H("boundaryRadiationProperties")
    for name, n, start in bounds:
        if name == "frontAndBack":
            continue
        em = re.search(r"\b" + name + r"\s*\{[^}]*emissivity\s+(\S+);", txt)
        eps = float(em[1]) if em else .9
        rad += f"{name} {{ type lookup; emissivity {eps}; absorptivity {eps}; transmissivity 0; }}\n"
    (case / "constant/boundaryRadiationProperties").write_text(rad)
    # the incident radiation and the wall flux at t = 0: black-body at 16 C, none
    for name, value in [("G", 4 * 5.670374419e-8 * TAMB ** 4), ("qr", 0)]:
        (case / "0" / name).write_text(
            "FoamFile {version 2.0; format ascii; class volScalarField; object " + name + ";}\n"
            "dimensions [1 0 -3 0 0 0 0];\ninternalField uniform " + str(value) + ";\nboundaryField\n{\n"
            'frontAndBack {type empty;}\n".*" {type calculated; value uniform ' + str(value) + ";}\n}\n")
    # still air at 16 C in hydrostatic balance, 1e5 Pa at mid-height
    R = 8314.46261815324 / 28.96
    p = 1e5 * np.exp(-9.81 * (cc[:, 1] - 1.25) / (R * TAMB))
    rho = p / (R * TAMB)
    for fld, vals in [("p", p), ("p_rgh", p + rho * 9.81 * cc[:, 1])]:
        f = case / "0" / fld
        body = re.sub(r"internalField.*?;", "internalField nonuniform List<scalar>\n" + str(len(vals)) + "\n(\n"
                      + "\n".join(map(str, vals)) + "\n);", f.read_text(), count=1, flags=re.S)
        f.write_text(body)


def dictionaries(case, run, nprocs):
    (case / "system/decomposeParDict").write_text(H("decomposeParDict") + f"numberOfSubdomains {nprocs};\nmethod scotch;\n")
    (case / "system/controlDict").write_text(H("controlDict") + '#include "../../../config/caseSettings"\n'
                                             '$sharedControl;\nendTime 300;\n#include "points93"\n')
    trunk = TRUNK[run]
    points = EDGE[run] + [(trunk, yy, .5) for yy in [.5, 1., 1.5]] + [(xx, yy, .5) for xx in [1., 2.5, 4.] for yy in [.1, 1.1, 2.4]]
    (case / "system/points93").write_text(
        "functions { points93 { type probes; libs (sampling); fields (T); interpolationScheme cellPoint; "
        "writeControl adjustableRunTime; writeInterval 0.625; probeLocations\n(\n"
        + "\n".join("(%g %g %g)" % q for q in points) + "\n); } }\n")
    # the section and the walls at t = 0, the same function objects as the solve's (config/caseSettings)
    s = (CASE / "config/caseSettings").read_text()
    func = s[s.index(" clip\n"):s.index(" diagnostics93\n")]
    (case / "system/initialSurfaces").write_text(
        "FoamFile {version 2.0; format ascii; class dictionary; object initialSurfaces;}\nfunctions\n{\n" + func + "}\n")


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("run", choices=["over", "far"])
    ap.add_argument("dir")
    ap.add_argument("--nprocs", type=int, default=8)
    a = ap.parse_args()
    case = Path(a.dir)
    if case.exists():
        shutil.rmtree(case)
    shutil.copytree(TEMPLATE / "constant", case / "constant")
    shutil.copytree(TEMPLATE / "system", case / "system")
    shutil.copytree(TEMPLATE / "0.orig", case / "0")
    cc, nx, ny, conv, tree, bounds = mesh(case, TRUNK[a.run])
    fields(case, cc, bounds)
    dictionaries(case, a.run, a.nprocs)
    (case / "case.foam").touch()
    ix = np.searchsorted(x, cc[:, 0]) - 1
    iy = np.searchsorted(y, cc[:, 1]) - 1
    vol = np.diff(x)[ix] * np.diff(y)[iy]
    report = {"run": a.run, "trunk_x_m": TRUNK[a.run], "cells": len(cc), "nx": nx, "ny": ny,
              "convector_cells": len(conv), "tree_cells": int(tree.sum()), "tree_area_m2": float(vol[tree].sum()),
              "min_dx_m": float(np.diff(x).min()), "max_dx_m": float(np.diff(x).max()),
              "min_dy_m": float(np.diff(y).min()), "max_dy_m": float(np.diff(y).max()),
              "patches": {n: count for n, count, st in bounds}}
    (case / "mesh_geometry.json").write_text(json.dumps(report, indent=2))
    print(a.run, report["cells"], "cells,", nx, "x", ny, "grid, tree", report["tree_cells"], "cells,",
          f'{report["tree_area_m2"]:.4f} m2')


if __name__ == "__main__":
    main()
