#!/usr/bin/env python3
"""Set the boundary conditions on the faces a door's leaf exposes when subsetMesh takes the leaf's cells out.

    python3 scripts/leaves.py meshC RUN_DIR             # 'back' at t = 0: the shut front door (mesh A -> C)
    python3 scripts/leaves.py close both|back WORK_DIR  # 120 s, the doors shut (mesh A or C -> B), in Allrun's
                                                        # closure copy of the run (WORK_DIR/120)

subsetMesh -patch <leaf> puts the exposed faces into the existing, empty frontLeaf/backLeaf patch and writes
every field there with that patch's mapped values, gzipped. This script then, on the leaf patches only:
  - T: the facade's layeredWall, written afresh, so each new face's layers start from the facade's steady
    profile (20 C room air to 0 C outside); subsetMesh leaves them uninitialised;
  - meshC only: alphat gets its Prt 0.85 back; nut and omega lose the 'blending' entries subsetMesh writes
    out from their defaults (the same models either way);
  - close only: p_rgh's fixedFluxPressure gradient and phi on the new faces are set to zero (no flow
    through a shut leaf; the restart then starts with nothing through them).
Each field it edits is written back uncompressed and its .gz removed. Every other face and every cell value
stays as subsetMesh mapped it, the cells' values unchanged from the run they came from.
"""
import gzip
import re
import sys
from pathlib import Path

FACADE = """type layeredWall; kappaMethod fluidThermo;
 layers ( (0.013 0.50 1300000 6) (0.030 1.33 2000000 6) (0.070 1.33 2000000 7) );
 Rback 0.6087; Tback 273.15; Rsi 0.40;
 insideMin (-0.001 -1 -1); insideMax (7.101 4 2); Tinit 293.15; value uniform 293.15;"""


def read(p):
    p = Path(p)
    if p.exists():
        return p.read_bytes()
    return gzip.open(str(p) + ".gz", "rb").read()


def write(p, raw):
    p = Path(p)
    gz = Path(str(p) + ".gz")
    if gz.exists():
        gz.unlink()
    p.write_bytes(raw)


def span(raw, name):
    """Start of the patch's name and end of its closing brace, within boundaryField (ASCII fields)."""
    bf = raw.index(b"boundaryField")
    m = re.search(rb"\b" + name.encode() + rb"\s*\{", raw[bf:])
    if not m:
        raise ValueError(name)
    start = bf + m.start()
    i, depth = raw.index(b"{", start) + 1, 1
    while depth:
        if raw[i:i + 1] == b"{":
            depth += 1
        elif raw[i:i + 1] == b"}":
            depth -= 1
        i += 1
    return start, i


def replace_patch(raw, name, body):
    a, b = span(raw, name)
    return raw[:a] + name.encode() + b"\n{\n" + body.encode() + b"\n}\n" + raw[b:]


def edit_patch(raw, name, fn):
    a, b = span(raw, name)
    return raw[:a] + fn(raw[a:b]) + raw[b:]


def set_entry(block, key, replacement):
    """Replace 'key uniform ...;' or 'key nonuniform List<scalar> N (...);' in one patch's block."""
    m = re.search(rb"\b" + key.encode() + rb"\s+(nonuniform\s+List<scalar>\s+(\d+)\s*\(|uniform\s+[^;]+;)", block)
    if not m:
        return block
    end = block.index(b";", m.end()) + 1 if m[2] else m.end()
    return block[:m.start()] + replacement.encode() + block[end:]


def mesh_c(c):
    t = c / "0"
    write(t / "T", replace_patch(read(t / "T"), "frontLeaf", FACADE))
    write(t / "alphat", edit_patch(read(t / "alphat"), "frontLeaf", lambda s: s.replace(
        b"compressible::alphatJayatillekeWallFunction;\n", b"compressible::alphatJayatillekeWallFunction;\n        Prt             0.85;\n", 1)))
    write(t / "nut", edit_patch(read(t / "nut"), "frontLeaf", lambda s: s.replace(b"        blending        stepwise;\n", b"", 1)))
    write(t / "omega", edit_patch(read(t / "omega"), "frontLeaf", lambda s: s.replace(
        b"        blending        binomial;\n        n               2;\n", b"", 1)))
    for f in ["U", "k", "p", "p_rgh", "smoke"]:
        write(t / f, read(t / f))


def close(run, w):
    t = w / "120"
    raw = read(t / "T")
    for leaf in (["frontLeaf", "backLeaf"] if run == "both" else ["backLeaf"]):
        raw = replace_patch(raw, leaf, FACADE)
    write(t / "T", raw)
    for f, key in [("p_rgh", "gradient"), ("phi", "value")]:
        raw = read(t / f)
        for leaf in ["frontLeaf", "backLeaf"]:
            raw = edit_patch(raw, leaf, lambda s: set_entry(s, key, key + " uniform 0;"))
        write(t / f, raw)


if __name__ == "__main__":
    if sys.argv[1:2] == ["meshC"] and len(sys.argv) == 3:
        mesh_c(Path(sys.argv[2]))
    elif sys.argv[1:2] == ["close"] and len(sys.argv) == 4 and sys.argv[2] in ("both", "back"):
        close(sys.argv[2], Path(sys.argv[3]))
    else:
        raise SystemExit(__doc__)
