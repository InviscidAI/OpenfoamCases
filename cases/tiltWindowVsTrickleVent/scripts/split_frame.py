#!/usr/bin/env python3
"""Split the window run's porous frame into seven cells across its flow.

    python3 scripts/split_frame.py <case>

<case>/constant/polyMesh is the window run's mesh as blockMesh, topoSet, subsetMesh and createPatch leave it
(76,869 cells, the frame plane x -0.10 to -0.03 one 70 mm cell thick). Every cell of the frame (y 0.85-2.20) is
replaced, in place, by seven 10 mm cells in x; nothing else moves. The mesh is rewritten from the cells' corner
coordinates: cells in the old order with each frame cell expanded, points numbered as the cells first use them,
internal faces in upper-triangular order, boundary faces patch by patch in the order of their cells, and the
cellZones carried over (77,679 cells, the room's 44,731 unchanged).

A porous zone one cell thick lets the face flux through almost unresisted: every face of the zone borders an open
cell, and the interpolated rho*rAU there is the open neighbour's. With seven cells the face flux inside the frame
agrees with the cell velocity to within 0.7%. This is the mesh the window run was solved on.
"""
import gzip
import os
import re
import sys

import numpy as np

FRAME_X = (-0.10, -0.03)
FRAME_Y = (0.85, 2.20)
NSPLIT = 7
EPS = 1e-9

# hex vertices 0-7 as (x, y, z) picks of (lo, hi), and OpenFOAM's hex faces with their outward direction
CORNERS = [(0, 0, 0), (1, 0, 0), (1, 1, 0), (0, 1, 0), (0, 0, 1), (1, 0, 1), (1, 1, 1), (0, 1, 1)]
HEXFACES = [(0, 4, 7, 3), (1, 2, 6, 5), (0, 1, 5, 4), (3, 7, 6, 2), (0, 3, 2, 1), (4, 5, 6, 7)]
DIRS = [(0, -1), (0, 1), (1, -1), (1, 1), (2, -1), (2, 1)]


def read(path):
    if os.path.exists(path):
        return open(path).read()
    return gzip.open(path + ".gz", "rt").read()


def strip_header(text):
    i = text.index("FoamFile")
    j = text.index("}", i)
    return text[j + 1:]


def read_list(path):
    body = strip_header(read(path))
    m = re.search(r"\n(\d+)\s*\n\(", body)
    return int(m.group(1)), body[m.end():]


def read_points(path):
    n, s = read_list(path)
    rows = re.findall(r"\(([^()]*)\)", s)[:n]
    return np.array([[float(v) for v in r.split()] for r in rows])


def read_faces(path):
    n, s = read_list(path)
    return [[int(v) for v in r.split()] for r in re.findall(r"\d+\(([^()]*)\)", s)[:n]]


def read_labels(path):
    n, s = read_list(path)
    return np.array(s[:s.index(")")].split()[:n], dtype=int)


def read_boundary(path):
    """[(name, [entry lines other than nFaces/startFace], nFaces, startFace)]"""
    body = strip_header(read(path))
    out = []
    for m in re.finditer(r"\n\s*(\w+)\s*\n\s*\{([^}]*)\}", body):
        lines = [ln for ln in m.group(2).split("\n") if ln.strip()]
        keep = [ln for ln in lines if not re.match(r"\s*(nFaces|startFace)\s", ln)]
        nf = int(re.search(r"nFaces\s+(\d+)", m.group(2)).group(1))
        sf = int(re.search(r"startFace\s+(\d+)", m.group(2)).group(1))
        out.append((m.group(1), keep, nf, sf))
    return out


def read_cellzones(path):
    body = strip_header(read(path))
    zones = []
    for m in re.finditer(r"(\w+)\s*\{\s*type\s+cellZone;\s*cellLabels\s+List<label>\s*(\d+)\s*\(([^)]*)\)\s*;\s*\}",
                         body):
        zones.append((m.group(1), [int(v) for v in m.group(3).split()]))
    return zones


def fmt(v):
    return "%.12g" % v


def header(cls, obj):
    return "FoamFile {version 2.0; format ascii; class %s; object %s;}\n" % (cls, obj)


def main(case):
    pm = os.path.join(case, "constant", "polyMesh")
    P = read_points(pm + "/points")
    F = read_faces(pm + "/faces")
    O = read_labels(pm + "/owner")
    N = read_labels(pm + "/neighbour")
    B = read_boundary(pm + "/boundary")
    Z = read_cellzones(pm + "/cellZones")
    nc = int(O.max()) + 1
    lo = np.full((nc, 3), np.inf)
    hi = np.full((nc, 3), -np.inf)
    for fi, f in enumerate(F):
        pts = P[f]
        for c in (O[fi],) + ((N[fi],) if fi < len(N) else ()):
            lo[c] = np.minimum(lo[c], pts.min(0))
            hi[c] = np.maximum(hi[c], pts.max(0))
    # each old boundary face: its cell and outward direction -> patch index
    bpatch = {}
    for pi, (name, keep, nf, sf) in enumerate(B):
        for fi in range(sf, sf + nf):
            c = O[fi]
            fcen = P[F[fi]].mean(0)
            for d, (ax, sgn) in enumerate(DIRS):
                if abs(fcen[ax] - (hi[c, ax] if sgn > 0 else lo[c, ax])) < EPS and \
                        np.ptp(P[F[fi]][:, ax]) < EPS:
                    bpatch[(c, d)] = pi
                    break
            else:
                raise SystemExit("boundary face %d not on a side of cell %d" % (fi, c))
    frame = ((lo[:, 0] > FRAME_X[0] - EPS) & (hi[:, 0] < FRAME_X[1] + EPS)
             & (lo[:, 1] > FRAME_Y[0] - EPS) & (hi[:, 1] < FRAME_Y[1] + EPS))
    # the new cells: (old cell, lo, hi)
    cells = []
    newof = [[] for _ in range(nc)]
    for c in range(nc):
        if frame[c]:
            for k in range(NSPLIT):
                a = lo[c].copy()
                b = hi[c].copy()
                a[0] = lo[c, 0] + k * (hi[c, 0] - lo[c, 0]) / NSPLIT
                b[0] = lo[c, 0] + (k + 1) * (hi[c, 0] - lo[c, 0]) / NSPLIT
                if k == NSPLIT - 1:
                    b[0] = hi[c, 0]
                newof[c].append(len(cells))
                cells.append((c, a, b, k))
        else:
            newof[c].append(len(cells))
            cells.append((c, lo[c], hi[c], -1))
    points = []
    pid = {}
    faceowner = {}
    internal = []
    bfaces = []
    for ci, (c, a, b, k) in enumerate(cells):
        ab = (a, b)
        vid = []
        for corner in CORNERS:
            xyz = tuple(fmt(ab[corner[i]][i]) for i in range(3))
            if xyz not in pid:
                pid[xyz] = len(points)
                points.append(xyz)
            vid.append(pid[xyz])
        for lf, hf in enumerate(HEXFACES):
            verts = [vid[i] for i in hf]
            key = frozenset(verts)
            if key in faceowner:
                own, ov = faceowner.pop(key)
                internal.append((own, ci, ov))
            else:
                faceowner[key] = (ci, verts)
                # boundary if the old cell has a boundary face this way and the face is on the old cell's side
                ax, sgn = DIRS[lf]
                on_side = (k < 0 or ax != 0 or (sgn < 0 and k == 0) or (sgn > 0 and k == NSPLIT - 1))
                if on_side and (c, lf) in bpatch:
                    bfaces.append((bpatch[(c, lf)], ci, lf, verts))
    bkeys = {frozenset(v) for (_, _, _, v) in bfaces}
    left = [k for k in faceowner if k not in bkeys]
    if left:
        raise SystemExit("%d faces with no neighbour and no patch" % len(left))
    internal.sort(key=lambda t: (t[0], t[1]))
    bfaces.sort(key=lambda t: (t[0], t[1], t[2]))
    allf = [t[2] for t in internal] + [t[3] for t in bfaces]
    owner = [t[0] for t in internal] + [t[1] for t in bfaces]
    neigh = [t[1] for t in internal]
    with open(pm + "/points", "w") as f:
        f.write(header("vectorField", "points") + "%d\n(\n" % len(points))
        f.writelines("(%s %s %s)\n" % p for p in points)
        f.write(")\n")
    with open(pm + "/faces", "w") as f:
        f.write(header("faceList", "faces") + "%d\n(\n" % len(allf))
        f.writelines("%d(%s)\n" % (len(v), " ".join(map(str, v))) for v in allf)
        f.write(")\n")
    for name, lst in (("owner", owner), ("neighbour", neigh)):
        with open(pm + "/" + name, "w") as f:
            f.write(header("labelList", name) + "%d\n(\n" % len(lst))
            f.writelines("%d\n" % v for v in lst)
            f.write(")\n")
    counts = [0] * len(B)
    for t in bfaces:
        counts[t[0]] += 1
    start = len(internal)
    with open(pm + "/boundary", "w") as f:
        f.write(header("polyBoundaryMesh", "boundary") + "%d\n(\n" % len(B))
        for pi, (name, keep, nf, sf) in enumerate(B):
            f.write(name + "\n{\n")
            f.writelines(ln + "\n" for ln in keep)
            f.write("        nFaces %d;\n        startFace %d;\n    \n}\n" % (counts[pi], start))
            start += counts[pi]
        f.write(")\n")
    with open(pm + "/cellZones", "w") as f:
        f.write(header("regIOobject", "cellZones") + "%d\n(\n" % len(Z))
        for name, labels in Z:
            new = [n for c in labels for n in newof[c]]
            f.write("%s\n{ type cellZone; cellLabels List<label>\n%d\n(\n" % (name, len(new)))
            f.writelines("%d\n" % v for v in new)
            if not new:
                f.write("\n")
            f.write(");\n}\n")
        f.write(")\n")
    for name in ("faceZones", "pointZones"):
        with open(pm + "/" + name, "w") as f:
            f.write(header("regIOobject", name) + "0\n(\n\n)\n")
    for name in ("points", "faces", "owner", "neighbour", "cellZones", "faceZones", "pointZones"):
        if os.path.exists(pm + "/" + name + ".gz"):
            os.remove(pm + "/" + name + ".gz")
    room = sum(1 for (c, a, b, k) in cells if a[0] > -EPS and b[0] < 4.5 + EPS and a[1] > -EPS and b[1] < 2.5 + EPS)
    print("split %d frame cells into %d: %d cells (room %d), %d points, %d faces"
          % (int(frame.sum()), int(frame.sum()) * NSPLIT, len(cells), room, len(points), len(allf)))


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    main(sys.argv[1])
