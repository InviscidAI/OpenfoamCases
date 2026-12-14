#!/usr/bin/env python3
"""The section's block mesh, shared by both runs before each run's opening is cut.

    python3 scripts/make_mesh.py <case>             writes <case>/system/blockMeshDict (and a controlDict for the
                                                    mesh utilities: ASCII, 12 digits, compressed, as the study)
    python3 scripts/make_mesh.py --walls <case>     makes subsetMesh's exposed-face patch solidWalls a wall

x from the outside wall's inner face into the room, y up from the room's floor, metres; one cell (1 m) deep in z.
The blocks are a tensor grid over the lines below. The outdoors is x -2.30 to -0.30, y -1.0 to 4.0; the wall
x -0.30 to 0 with the window opening (y 0.85-2.20, its frame plane x -0.10 to -0.03) and the vent duct (y 0.45-0.55);
the room x 0-4.5, y 0-2.5; the inner wall x 4.5-4.6, meshed only in the door's 10 mm undercut; the landing
x 4.6-5.1, y 0-2.5, whose far side is the extract. blockMesh meshes every block listed; topoSet (system/topoSetDict)
picks the air and subsetMesh cuts out the solid wall, the sill and the radiator's panel.

The cell counts give about 5 mm cells across the openings, at the radiator, sill and wall faces, and over the first
0.10 m of the floor, and up to 25 mm elsewhere, except the vent's row, y 0.45-0.55: the duct is one cell high, and on a
tensor grid that row is one 0.10 m cell high across the whole section. Where a block meets a neighbour with a
different count (only along that row) the faces do not match and blockMesh puts them in the default patch; none of
them are in the air.
"""
import os
import re
import sys

X = [-2.3, -0.4, -0.3, -0.1, -0.03, 0.0, 0.07, 0.11, 0.13, 0.15, 0.16, 0.26, 0.36, 4.5, 4.6, 5.1]
Y = [-1.0, 0.0, 0.01, 0.1, 0.15, 0.45, 0.55, 0.75, 0.83, 0.85, 1.1, 1.35, 1.6, 1.85, 2.1, 2.2, 2.4, 2.5, 4.0]
NX = [76, 4, 15, 1, 6, 14, 8, 4, 4, 2, 10, 5, 166, 4, 20]
NY = [40, 2, 18, 5, 12, 4, 8, 8, 4, 25, 25, 25, 25, 25, 10, 8, 10, 60]
GX = {2: 0.2, 10: 3.0}            # expansion ratio last/first cell: fine at the wall's outdoor face, at the sill's end
GY = {16: 1.0 / 3.0}              # fine under the ceiling
VENT_ROW = 5                      # y 0.45-0.55: one cell high, except on the landing
NOBLOCK = {(13, 0), (14, 0), (14, 17)} | {(13, j) for j in range(2, 18)}   # the inner wall above the undercut,
                                                                           # the landing's floor and ceiling


CONTROLDICT = """FoamFile {version 2.0; format ascii; class dictionary; object controlDict;}
application blockMesh; startFrom startTime; startTime 0; stopAt endTime; endTime 0; deltaT 1;
writeControl timeStep; writeInterval 1; writeFormat ascii; writePrecision 12; writeCompression on;
timeFormat general; timePrecision 12; runTimeModifiable false;
"""


def num(v):
    s = repr(float(v))
    return s[:-2] if s.endswith(".0") else s


def vid(i, j, k):
    return k * len(X) * len(Y) + j * len(X) + i


def blockmeshdict():
    out = ["FoamFile { version 2.0; format ascii; class dictionary; object blockMeshDict; }", "scale 1;", "vertices ("]
    for k in (0, 1):
        for y in Y:
            for x in X:
                out.append("(%s %s %d)" % (num(x), num(y), k))
    out += [");", "blocks ("]
    blocks = []
    for j in range(len(Y) - 1):
        for i in range(len(X) - 1):
            if (i, j) in NOBLOCK:
                continue
            ny = 1 if (j == VENT_ROW and i != 14) else NY[j]
            v = (vid(i, j, 0), vid(i + 1, j, 0), vid(i + 1, j + 1, 0), vid(i, j + 1, 0),
                 vid(i, j, 1), vid(i + 1, j, 1), vid(i + 1, j + 1, 1), vid(i, j + 1, 1))
            out.append("hex (%s) (%d %d 1) simpleGrading (%s %s 1)"
                       % (" ".join(map(str, v)), NX[i], ny, num(GX.get(i, 1)), num(GY.get(j, 1))))
            blocks.append((i, j))
    out += [");", "edges ();", "boundary ("]
    nI, nJ = len(X) - 1, len(Y) - 1

    def patch(name, typ, faces):
        out.append("%s { type %s; faces (" % (name, typ))
        out.extend("(%d %d %d %d)" % f for f in faces)
        out.append("); }")

    patch("outdoor", "patch", [(vid(0, j, 0), vid(0, j, 1), vid(0, j + 1, 1), vid(0, j + 1, 0)) for j in range(nJ)])
    patch("right", "patch", [(vid(nI, j, 0), vid(nI, j + 1, 0), vid(nI, j + 1, 1), vid(nI, j, 1))
                             for j in range(nJ) if (nI - 1, j) in blocks])
    patch("bottom", "patch", [(vid(i, 0, 0), vid(i + 1, 0, 0), vid(i + 1, 0, 1), vid(i, 0, 1))
                              for i in range(nI) if (i, 0) in blocks])
    patch("top", "patch", [(vid(i, nJ, 0), vid(i, nJ, 1), vid(i + 1, nJ, 1), vid(i + 1, nJ, 0))
                           for i in range(nI) if (i, nJ - 1) in blocks])
    fb = []
    for (i, j) in blocks:
        fb.append((vid(i, j, 0), vid(i, j + 1, 0), vid(i + 1, j + 1, 0), vid(i + 1, j, 0)))
        fb.append((vid(i, j, 1), vid(i + 1, j, 1), vid(i + 1, j + 1, 1), vid(i, j + 1, 1)))
    patch("frontAndBack", "empty", fb)
    out += [");", "defaultPatch {name extraWalls; type wall;}"]
    return "\n".join(out) + "\n"


def walls(case):
    """subsetMesh puts the faces it exposes (the wall, sill and radiator panel) in solidWalls as type empty; make it a
    wall, as the solved meshes have it, before createPatch rewrites the file."""
    path = os.path.join(case, "constant", "polyMesh", "boundary")
    text = open(path).read()
    m = re.search(r"(\n\s*solidWalls\s*\{)([^}]*)\}", text)
    body = m.group(2).replace("type            empty;", "type            wall;").replace(
        "inGroups        1(empty);", "inGroups        1(wall);")
    open(path, "w").write(text[:m.start(2)] + body + text[m.end(2):])


if __name__ == "__main__":
    if len(sys.argv) == 3 and sys.argv[1] == "--walls":
        walls(sys.argv[2])
    elif len(sys.argv) == 2:
        os.makedirs(os.path.join(sys.argv[1], "system"), exist_ok=True)
        with open(os.path.join(sys.argv[1], "system", "blockMeshDict"), "w") as f:
            f.write(blockmeshdict())
        with open(os.path.join(sys.argv[1], "system", "controlDict"), "w") as f:
            f.write(CONTROLDICT)
        with open(os.path.join(sys.argv[1], "system", "fvSolution"), "w") as f:
            f.write("FoamFile {version 2.0; format ascii; class dictionary; object fvSolution;}\n")
    else:
        raise SystemExit(__doc__)
