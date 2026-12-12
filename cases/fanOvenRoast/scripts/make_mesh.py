"""The oven's section as a gmsh mesh, in a small case of its own for gmshToFoam: runs/<run>/mesh/oven.msh,
runs/<run>/mesh/system/ (ascii, so that gmshToFoam writes an ascii polyMesh for merge_thin_cells.py) and
runs/<run>/mesh/geometry_check.json.

    python3 scripts/make_mesh.py runs/<run>/mesh

The study's build_mesh_layered.py with its geometry, checks and gmsh settings unchanged; only the output folder and
the geometry drawing (left out) differ. Both runs use the same mesh. gmsh numbers the nodes differently from one
run to the next (the study's own script does too), so a rebuilt mesh has the solved runs' cells in another order.

x runs from the oven's back wall (0) to the inside of the door glass (0.50 m), y from the cavity floor (0) to the
ceiling (0.49 m); the 2-D section is extruded one cell deep (0.01 m) in z. The solids are holes in the mesh:

- the fan cover, a 3 mm plate at x 0.025-0.028 in two pieces, y 0.095-0.195 and 0.295-0.395, with the fan's
  intake between them; behind it, x 0-0.025, the fan's channel, open to the cavity at y 0.095 and 0.395;
- the roasting pan, 3 mm plates open at the top: floor x 0.064-0.464, y 0.117-0.120, sides to the rim at y 0.18;
- the turkey, |(x - 0.264)/0.170|^2.5 + |(y - 0.235)/0.095|^2.5 <= 1 (x 0.094-0.434, y 0.140-0.330), 20 mm above
  the pan's floor, its outline 275 equal chords of about 3.2 mm, split exactly at the pan's rim (y 0.18) into
  skinUpper and skinLower.

Quads (Frontal-Delaunay for quads, recombined), about 3 mm in the cavity and channel, 2 mm on the pan's faces, a
1.5 mm first layer on the skin growing to 3 mm. scripts/merge_thin_cells.py then joins the few cells narrower than
1.3 mm to a neighbour.
"""
import json
import sys
from pathlib import Path

import gmsh
import numpy as np

case = Path(sys.argv[1])
(case / 'system').mkdir(parents=True, exist_ok=True)
header = lambda o: f'FoamFile\n{{ version 2.0; format ascii; class dictionary; object {o}; }}\n'
(case / 'system/controlDict').write_text(header('controlDict') + 'application buoyantPimpleFoam; startFrom startTime; startTime 0; stopAt endTime; endTime 3; deltaT 0.001; writeControl adjustableRunTime; writeInterval 0.25; writeFormat ascii; runTimeModifiable false;')
(case / 'system/fvSchemes').write_text(header('fvSchemes') + 'ddtSchemes { default Euler; } gradSchemes { default Gauss linear; } divSchemes { default none; } laplacianSchemes { default Gauss linear corrected; } interpolationSchemes { default linear; } snGradSchemes { default corrected; }')
(case / 'system/fvSolution').write_text(header('fvSolution') + 'solvers {}')

# superellipse points and precise split at the rim, no stair-stepping
rim = np.arcsin(-((.235 - .180) / .095) ** 1.25)
# Equal arc-length boundary chords, with exact upper/lower rim endpoints.
a = np.linspace(0, 2 * np.pi, 100001)
xx = .264 + .170 * np.sign(np.cos(a)) * np.abs(np.cos(a)) ** .8
yy = .235 + .095 * np.sign(np.sin(a)) * np.abs(np.sin(a)) ** .8
arc = np.r_[0, np.cumsum(np.hypot(np.diff(xx), np.diff(yy)))]
breaks = [0, np.pi - rim, 2 * np.pi + rim, 2 * np.pi]
angles = []
for lo, hi in zip(breaks[:-1], breaks[1:]):
    slo, shi = np.interp([lo, hi], a, arc)
    N = round((shi - slo) / .0032)
    angles.extend(np.interp(np.linspace(slo, shi, N + 1)[:-1], arc, a))
angles = np.array(angles)
x = .264 + .170 * np.sign(np.cos(angles)) * np.abs(np.cos(angles)) ** .8
y = .235 + .095 * np.sign(np.sin(angles)) * np.abs(np.sin(angles)) ** .8
bird = np.c_[x, y]
pan = np.array([[.064, .117], [.464, .117], [.464, .180], [.461, .180], [.461, .120], [.067, .120], [.067, .180],
                [.064, .180]])
covers = [np.array([[.025, a], [.028, a], [.028, b], [.025, b]]) for a, b in [(.095, .195), (.295, .395)]]

# the geometry check: the bird inside the pan's span and clear of it, the channel open from the intake to both edges
assert x.min() > .067 and x.max() < .461 and y.min() >= .140 - 1e-10
assert y.min() - .120 >= .020 - 1e-10
for Y in np.linspace(.095, .395, 1000):
    assert all(not (p[:, 0].min() < .0125 < p[:, 0].max() and p[:, 1].min() < Y < p[:, 1].max()) for p in covers)
(case / 'geometry_check.json').write_text(json.dumps({
    'bird_bounds_m': [float(x.min()), float(x.max()), float(y.min()), float(y.max())],
    'bird_floor_clearance_m': float(y.min() - .120), 'bird_inside_pan_span': True,
    'channel_intake_to_both_edges_open': True,
    'bird_representation': f'{len(bird)} equal-arc body-fitted chords at approximately 3.2 mm spacing, '
                           'with a 1.5 mm first quad layer, exact rim intersections'}, indent=2))

gmsh.initialize()
gmsh.option.setNumber('General.Verbosity', 2)
gmsh.model.add('oven')
g = gmsh.model.geo
groups = {}


def polygon(coords, names, h):
    pts = [g.addPoint(float(a), float(b), 0, h) for a, b in coords]
    lines = []
    for i, p in enumerate(pts):
        l = g.addLine(p, pts[(i + 1) % len(pts)])
        lines.append(l)
        name = names[i] if isinstance(names, list) else names
        groups.setdefault(name, []).append(l)
    return g.addCurveLoop(lines), lines


outer, _ = polygon(np.array([[0, 0], [.5, 0], [.5, .49], [0, .49]]), ['floor', 'door', 'ceiling', 'back'], .003)
holes = []
fine = []
for p in covers:
    loop, ls = polygon(p, 'cover', .003)
    holes.append(loop)
loop, ls = polygon(pan, 'pan', .002)
holes.append(loop)
fine += ls
names = ['skinUpper' if (y[i] + y[(i + 1) % len(y)]) / 2 >= .18 - 1e-10 else 'skinLower' for i in range(len(y))]
loop, skin = polygon(bird, names, .0032)
holes.append(loop)
for l in skin:
    g.mesh.setTransfiniteCurve(l, 2)
surf = g.addPlaneSurface([outer] + holes)
g.synchronize()
f = gmsh.model.mesh.field
f.add('Distance', 1); f.setNumbers(1, 'CurvesList', skin); f.setNumber(1, 'Sampling', 100)
f.add('Threshold', 2); f.setNumber(2, 'InField', 1); f.setNumber(2, 'SizeMin', .003); f.setNumber(2, 'SizeMax', .003)
f.setNumber(2, 'DistMin', .001); f.setNumber(2, 'DistMax', .013)
f.add('Box', 3)
for key, val in {'VIn': .003, 'VOut': .003, 'XMin': 0, 'XMax': .044, 'YMin': .08, 'YMax': .410, 'ZMin': -.01,
                 'ZMax': .02, 'Thickness': .008}.items():
    f.setNumber(3, key, val)
f.add('Distance', 5); f.setNumbers(5, 'CurvesList', fine); f.setNumber(5, 'Sampling', 20)
f.add('Threshold', 6); f.setNumber(6, 'InField', 5); f.setNumber(6, 'SizeMin', .002); f.setNumber(6, 'SizeMax', .003)
f.setNumber(6, 'DistMin', .002); f.setNumber(6, 'DistMax', .010)
f.add('Min', 4); f.setNumbers(4, 'FieldsList', [2, 3, 6]); f.setAsBackgroundMesh(4)
gmsh.option.setNumber('Mesh.MeshSizeExtendFromBoundary', 0)
gmsh.option.setNumber('Mesh.MeshSizeFromPoints', 0)
gmsh.option.setNumber('Mesh.MeshSizeMin', .002)
gmsh.option.setNumber('Mesh.Algorithm', 8)
gmsh.option.setNumber('Mesh.RecombinationAlgorithm', 1)
gmsh.option.setNumber('Mesh.RecombineMinimumQuality', .01)
gmsh.option.setNumber('Mesh.RecombineOptimizeTopology', 10)
g.mesh.setRecombine(2, surf)
f.add('BoundaryLayer', 7); f.setNumbers(7, 'EdgesList', skin); f.setNumber(7, 'Size', .0015)
f.setNumber(7, 'SizeFar', .003); f.setNumber(7, 'Thickness', .0045); f.setNumber(7, 'Ratio', 2)
f.setNumber(7, 'Quads', 1); f.setAsBoundaryLayer(7)
out = g.extrude([(2, surf)], 0, 0, .01, numElements=[1], recombine=True)
g.synchronize()
# Map each extruded lateral face to its original boundary curve, not bounding-box labels
for name, ls in groups.items():
    faces = []
    for d, s in out[2:]:
        edges = [abs(t) for dim, t in gmsh.model.getBoundary([(2, s)], oriented=True)]
        if any(l in edges for l in ls):
            faces.append(s)
    gmsh.model.addPhysicalGroup(2, faces, name=name)
gmsh.model.addPhysicalGroup(2, [surf, out[0][1]], name='frontAndBack')
gmsh.model.addPhysicalGroup(3, [out[1][1]], name='air')
gmsh.model.mesh.generate(3)
gmsh.option.setNumber('Mesh.MshFileVersion', 2.2)
gmsh.write(str(case / 'oven.msh'))
gmsh.finalize()
