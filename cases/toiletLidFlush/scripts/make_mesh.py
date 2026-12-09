#!/usr/bin/env python3
"""Write one run's gmsh mesh of the bathroom section, mesh.msh, for toiletLidFlush.

    python3 scripts/make_mesh.py lidUp|lidDown <runDir>

The study's build_mesh.py, its geometry and its mesh sizes unchanged. It checks the geometry first (the bowl
inside the china, both 15 mm slots under the seat open air from the bowl to their mouths), then meshes the air
of the 2.4 x 2.4 m room less the solids (the china less the bowl, the tank, the seat's two pieces and the lid)
as quads with gmsh, extrudes them one cell (0.01 m) deep and writes mesh.msh (format 2.2) with the patches
frontAndBack, walls and water (the water's surface in the bowl, x 0.36-0.54 at y 0.24). Allrun then runs
gmshToFoam, sets the patch types and takes the sealed pocket of air under the tank out of the mesh.

x runs from the wall behind the toilet into the room, y up from the floor; metres.
Needs the gmsh Python module (pip install gmsh), NumPy and matplotlib (its Path for the checks; --draw saves a
picture of the geometry in the run).
"""
import sys
from pathlib import Path

import gmsh
import numpy as np

china = np.array([(0.28, 0), (0.55, 0), (0.55, 0.08), (0.69, 0.30), (0.71, 0.381), (0.20, 0.381), (0.20, 0.30), (0.28, 0.20)])
bowl = np.array([(0.27, 0.381), (0.30, 0.30), (0.36, 0.24), (0.54, 0.24), (0.62, 0.30), (0.66, 0.381)])
# the air sealed in under the tank, between the back wall, the floor and the china; meshed, then taken out
pocket = np.array([(0, 0), (.28, 0), (.28, .20), (.20, .30), (.20, .381), (0, .381)])
seat = [np.array([(a, .396), (b, .396), (b, .421), (a, .421)]) for a, b in [(.26, .35), (.62, .725)]]
tank = np.array([(0, .381), (.22, .381), (.22, .76), (0, .76)])
lids = {'lidUp': np.array([(.22, .421), (.24, .421), (.24, .90), (.22, .90)]),
        'lidDown': np.array([(.26, .421), (.725, .421), (.725, .441), (.26, .441)])}


def inside(poly, pts):
    from matplotlib.path import Path as MP
    return MP(np.vstack([poly, poly[0]])).contains_points(pts, radius=1e-9)


def solids(name, pts):
    return ((inside(china, pts) & ~inside(bowl, pts)) | inside(tank, pts) | inside(lids[name], pts)
            | inside(seat[0], pts) | inside(seat[1], pts))


def check(name):
    samples = np.vstack([bowl, np.array([a*(1-t)+b*t for a, b in zip(bowl, np.roll(bowl, -1, axis=0))
                                         for t in np.linspace(0, 1, 1001)])])
    assert inside(china, samples).all(), 'bowl not inside the china'
    for a, b in [(.26, .35), (.62, .71)]:
        pts = np.array([(x, y) for x in np.linspace(a, b, 401) for y in np.linspace(.3810001, .3959999, 11)])
        assert not solids(name, pts).any(), 'a slot under the seat is blocked'


def poly(p):
    q = [gmsh.model.occ.addPoint(x, y, 0) for x, y in p]
    lines = [gmsh.model.occ.addLine(q[i], q[(i+1) % len(q)]) for i in range(len(q))]
    return gmsh.model.occ.addPlaneSurface([gmsh.model.occ.addCurveLoop(lines)])


def build(name, case):
    gmsh.initialize()
    gmsh.model.add(name)
    room = gmsh.model.occ.addRectangle(0, 0, 0, 2.4, 2.4)
    ch = poly(china)
    bo = poly(bowl)
    chcut, _ = gmsh.model.occ.cut([(2, ch)], [(2, bo)])
    others = [(2, poly(p)) for p in [tank, *seat, lids[name]]]
    air, _ = gmsh.model.occ.cut([(2, room)], chcut + others)
    # the jet's zone, the central column x 0.40-0.50, y 0.24-0.34, as mesh lines, not a staircase of cells
    tool = gmsh.model.occ.addRectangle(.40, .24, 0, .10, .10)
    frag, maps = gmsh.model.occ.fragment(air, [(2, tool)])
    keep = set(e for m in maps[:len(air)] for e in m if e[0] == 2)
    gmsh.model.occ.remove([e for e in frag if e not in keep], recursive=True)
    air = sorted(keep)
    gmsh.model.occ.synchronize()
    fields = []
    for size, box in [(.015, (-1, 3, -1, 3)), (.0045, (.15, 1.2, 0, 1.6)), (.003, (.24, .68, .23, .39)),
                      (.0025, (.17, .78, .331, .491)), (.003, (.17, .29, .371, .951))]:
        f = gmsh.model.mesh.field.add('Box')
        fields.append(f)
        for k, v in dict(VIn=size, VOut=.015, XMin=box[0], XMax=box[1], YMin=box[2], YMax=box[3],
                         ZMin=-1, ZMax=1, Thickness=.03).items():
            gmsh.model.mesh.field.setNumber(f, k, v)
    f = gmsh.model.mesh.field.add('Min')
    gmsh.model.mesh.field.setNumbers(f, 'FieldsList', fields)
    gmsh.model.mesh.field.setAsBackgroundMesh(f)
    gmsh.option.setNumber('Mesh.MeshSizeFromPoints', 0)
    gmsh.option.setNumber('Mesh.MeshSizeFromCurvature', 0)
    gmsh.option.setNumber('Mesh.MeshSizeExtendFromBoundary', 0)
    gmsh.option.setNumber('Mesh.Algorithm', 8)
    gmsh.option.setNumber('Mesh.RecombinationAlgorithm', 3)
    for d, s in air:
        gmsh.model.mesh.setRecombine(2, s)
    out = gmsh.model.occ.extrude(air, 0, 0, .01, numElements=[1], recombine=True)
    gmsh.model.occ.synchronize()
    vols = [t for d, t in out if d == 3]
    surfaces = gmsh.model.getBoundary([(3, v) for v in vols], combined=True, oriented=False)
    groups = {'frontAndBack': [], 'walls': [], 'water': []}
    for d, s in surfaces:
        x0, y0, z0, x1, y1, z1 = gmsh.model.getBoundingBox(d, s)
        if z1 - z0 < 1e-6:
            key = 'frontAndBack'
        elif abs(y0-.24) < 1e-6 and abs(y1-.24) < 1e-6 and x0 >= .36-1e-6 and x1 <= .54+1e-6:
            key = 'water'
        else:
            key = 'walls'
        groups[key].append(s)
    for key, tags in groups.items():
        gmsh.model.addPhysicalGroup(2, tags, name=key)
    gmsh.model.addPhysicalGroup(3, vols, name='air')
    gmsh.model.mesh.generate(3)
    gmsh.option.setNumber('Mesh.MshFileVersion', 2.2)
    gmsh.write(str(case / 'mesh.msh'))
    gmsh.finalize()


def draw(name, out):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(figsize=(9, 8))
    ax.set(xlim=(0, 2.4), ylim=(0, 2.4), aspect='equal', xlabel='x [m]', ylabel='y [m]', title=name)
    inset = ax.inset_axes([.43, .08, .55, .30])
    inset.set(xlim=(.19, .76), ylim=(.365, .455), aspect='equal', title='the slots under the seat, 15 mm')
    for a in [ax, inset]:
        a.fill(*pocket.T, color='lightgray')
        a.fill(*china.T, color='silver')
        a.fill(*bowl.T, color='white')
        for p in [tank, *seat, lids[name]]:
            a.fill(*p.T, color='silver', edgecolor='black')
        a.fill([.4, .5, .5, .4], [.24, .24, .34, .34], color='skyblue', alpha=.5)
        a.plot([.36, .54], [.24, .24], color='blue')
        a.plot([.27, .66], [.381, .381], 'r--', lw=.7)
    fig.savefig(out, dpi=180)
    plt.close(fig)


if __name__ == '__main__':
    name, case = sys.argv[1], Path(sys.argv[2])
    assert name in lids, 'lidUp or lidDown'
    check(name)
    case.mkdir(parents=True, exist_ok=True)
    if '--draw' in sys.argv:
        draw(name, case / f'geometry_{name}.png')
    build(name, case)
