#!/usr/bin/env python3
"""Subject 104 (17 Dec 2026): an island hood over the hob (the habit) against a downdraft vent in the middle of the
same hob (the hack). Same kitchen, pan, frying, cook and air flow.

    python3 design.py     # writes design.json beside this file and checks the geometry

Metres. x along the island (left to right for the cook), y from the cook across the hob, z up; the hob's centre is at
x = 0, y = 0. Sources: the README's Sources. Nothing here was chosen from a result.
"""
import json
import math
import os

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
H = 0.025                                   # the fine cell
R_AIR, P0, G = 287.05, 1.0e5, 9.81
T0 = 293.15
RHO0 = P0 / (R_AIR * T0)
CP = 1005.0
SIGMA = 5.670e-8
CFM = 0.000471947

ROOM = dict(x=(-2.3, 2.3), y=(-1.9, 2.6), z=(0.0, 2.4))     # LBNL's island test kitchen: 4.5 m by 4.6 m, 2.4 m high
ISLAND = dict(x=(-1.2, 1.2), y=(-0.325, 0.625), z=(0.0, 0.90))
HOB = dict(width=0.760, depth=0.515, vent_d=0.175, zone_front=(-0.222, 0.515 / 2 - 0.120 - 0.255))   # BORA PURA
PAN = dict(c=(-0.225, -0.125), d=0.26, z=(0.90, 0.95))
VENT = dict(c=(0.0, 0.0), d=HOB["vent_d"], half=0.075, z=0.90,   # meshed as a 0.15 m square, 36 faces
            shaft_depth=0.17, f=60.0)                        # a shaft down to the outlet, filled by the grease filter
HOOD = dict(x=(-0.45, 0.45), y=(-0.30, 0.30), z=(1.65, 1.80), wall=H,
            filter_z=(1.725, 1.775), f=200.0, chimney_x=(-0.15, 0.15), chimney_y=(-0.15, 0.15))
TORSO = dict(x=(-0.45, 0.0), y=(-0.675, -0.425), z=(0.0, 1.45))
HEAD = dict(x=(-0.30, -0.15), y=(-0.65, -0.45), z=(1.45, 1.70))
BREATH = dict(c=(-0.225, -0.55, 1.575), r=0.30)             # EN 1540: the half ball of 0.3 m in front of the face
MAKEUP = dict(x=(-0.9, 0.9), y=2.6, z=(0.0, 0.20))

Q = 548.3 / 3600.0                                          # BORA PURA, maximum air flow in normal operation
SMOKE_MG_MIN = 1.5                                          # frying, mean of 160 tests (Hu, Singer and Logue 2012)
P_IN, T_PAN, EPS = 930.0, 473.15, 0.9                       # LBNL's power; the standard emitter's 199-200 C


def grow(lines, start, fixed, cap, sign):
    """Extend lines outwards through the fixed lines, each cell at most 1.25 times the last and at most cap."""
    s, a = start, lines[-1]
    for b in fixed:
        L = abs(b - a)
        sizes, t = [], s
        while sum(sizes) < L - 1e-9:
            t = min(t * 1.25, cap)
            sizes.append(t)
        k = L / sum(sizes)
        p = a
        for v in sizes:
            p += sign * v * k
            lines.append(p)
        lines[-1] = b
        s, a = sizes[-1] * k, b
    return lines


def axis(core, below, above, cap_lo, cap_hi):
    n = round((core[1] - core[0]) / H)
    c = [core[0] + i * H for i in range(n + 1)]
    hi = grow([core[1]], H, above, cap_hi, 1.0)[1:]
    lo = grow([core[0]], H, below, cap_lo, -1.0)[1:]
    return np.round(np.array(lo[::-1] + c + hi), 6)


X = axis((-0.45, 0.45), [-0.9, -1.2, -2.3], [0.9, 1.2, 2.3], 0.10, 0.10)
Y = axis((-0.675, 0.35), [-1.9], [0.625, 2.6], 0.10, 0.10)
Z = axis((0.90, 1.80), [0.20, 0.0], [2.4], 0.10, 0.05)
xc, yc, zc = [(a[1:] + a[:-1]) / 2 for a in (X, Y, Z)]
SHAFT_Z = float(Z[np.argmin(np.abs(Z - (VENT["z"] - VENT["shaft_depth"])))])    # the grid line nearest 0.17 m down
dx, dy, dz = np.diff(X), np.diff(Y), np.diff(Z)
XX, YY, ZZ = np.meshgrid(xc, yc, zc, indexing="ij")
VOL = dx[:, None, None] * dy[None, :, None] * dz[None, None, :]


def box(b):
    return ((XX > b["x"][0]) & (XX < b["x"][1]) & (YY > b["y"][0]) & (YY < b["y"][1]) & (ZZ > b["z"][0]) & (ZZ < b["z"][1]))


def disc(c, d):
    return (xc[:, None] - c[0]) ** 2 + (yc[None, :] - c[1]) ** 2 < (d / 2) ** 2


def solids(run):
    s = box(ISLAND) | box(TORSO) | box(HEAD)
    pan = disc(PAN["c"], PAN["d"])[:, :, None] & (zc > PAN["z"][0])[None, None, :] & (zc < PAN["z"][1])[None, None, :]
    s = s | pan
    if run == "downdraft":
        s = s & ~box(dict(x=(-VENT["half"], VENT["half"]), y=(-VENT["half"], VENT["half"]), z=(SHAFT_Z, VENT["z"])))
    if run == "hood":
        w = HOOD["wall"]
        inner = dict(x=(HOOD["x"][0] + w, HOOD["x"][1] - w), y=(HOOD["y"][0] + w, HOOD["y"][1] - w),
                     z=(HOOD["z"][0], HOOD["z"][1] - w))
        s = s | (box(HOOD) & ~box(inner))
        s = s | box(dict(x=HOOD["chimney_x"], y=HOOD["chimney_y"], z=(HOOD["z"][1], ROOM["z"][1])))
    return s


def main():
    out = {}
    for name, a, want in (("x", X, [-2.3, -1.2, -.9, -.45, -.3, -.15, -.075, 0, .075, .15, .3, .45, .9, 1.2, 2.3]),
                          ("y", Y, [-1.9, -.675, -.65, -.45, -.425, -.325, -.3, -.2, .2, .3, .625, 2.6]),
                          ("z", Z, [0, .2, .9, .95, 1.45, 1.65, 1.7, 1.775, 1.8, 2.4])):
        for v in want:
            assert np.min(np.abs(a - v)) < 1e-6, (name, v)
        d = np.diff(a)
        r = np.maximum(d[1:] / d[:-1], d[:-1] / d[1:])
        out["grid_" + name] = dict(lines=a.tolist(), cells=len(d), min=float(d.min()), max=float(d.max()), worst_ratio=float(r.max()))

    S = {r: solids(r) for r in ("hood", "downdraft")}
    vent = (np.abs(xc)[:, None] < VENT["half"]) & (np.abs(yc)[None, :] < VENT["half"])
    panxy = disc(PAN["c"], PAN["d"])
    kv = int(np.argmin(np.abs(Z - 0.90)))                    # first cell layer above the worktop
    kf = int(np.argmin(np.abs(Z - (HOOD["z"][1] - HOOD["wall"]))))   # solid layer above the hood's filter face
    ks = int(np.argmin(np.abs(Z - PAN["z"][1])))             # first cell layer above the pan
    A = dx[:, None] * dy[None, :]
    filt = (np.abs(xc)[:, None] < 0.425) & (np.abs(yc)[None, :] < 0.275)     # the canopy's whole inner top
    # every opening lies between a solid cell and an air cell; the pan and the vent do not overlap
    for r in S:
        assert not S[r][:, :, kv][vent].any()
        assert not S[r][:, :, ks][panxy].any() and S[r][:, :, ks - 1][panxy].all()
    ko = int(np.argmin(np.abs(Z - SHAFT_Z)))                 # the shaft's lowest cell layer
    assert S["hood"][:, :, kv - 1][vent].all()
    assert S["downdraft"][:, :, ko - 1][vent].all() and not S["downdraft"][:, :, ko:kv][vent].any()
    assert S["hood"][:, :, kf][filt].all() and not S["hood"][:, :, kf - 1][filt].any()
    assert not (vent & panxy).any()
    mk = (np.abs(xc)[:, None] < 0.9) & (zc < 0.20)[None, :]
    assert not S["hood"][:, -1, :][mk].any()

    b = BREATH
    br = ((XX - b["c"][0]) ** 2 + (YY - b["c"][1]) ** 2 + (ZZ - b["c"][2]) ** 2 < b["r"] ** 2) & (YY > b["c"][1])
    br &= ~box(HEAD) & ~box(TORSO) & ~(box(HOOD))
    assert not (br & S["hood"]).any() and not (br & S["downdraft"]).any()

    area_pan = math.pi * PAN["d"] ** 2 / 4
    rad = EPS * SIGMA * (T_PAN ** 4 - T0 ** 4) * (area_pan + math.pi * PAN["d"] * 0.05)
    heat = P_IN - rad
    E = SMOKE_MG_MIN * 1e-6 / 60.0
    src = panxy[:, :, None] & (np.arange(len(zc)) == ks)[None, None, :]
    dist = math.hypot(*PAN["c"])
    out.update(
        room=ROOM, island=ISLAND, hob=HOB, pan=PAN, vent=VENT, hood=HOOD, torso=TORSO, head=HEAD, breathing=BREATH, makeup=MAKEUP,
        T0_K=T0, rho0=RHO0, p_floor_Pa=P0, cp=CP,
        flow=dict(Q_m3h=548.3, Q_m3s=Q, Q_cfm=Q / CFM, Q_Ls=Q * 1000, note="the same volume flow in both runs"),
        vent_mesh=dict(faces=int(vent.sum()), area=float(A[vent].sum()), area_real=math.pi * .175 ** 2 / 4,
                       face_speed=Q / float(A[vent].sum()), outlet_z=SHAFT_Z, shaft_cells=int(vent.sum()) * (kv - ko), filter_f=VENT["f"],
                       filter_drop_Pa=0.5 * RHO0 * VENT["f"] * (VENT["z"] - SHAFT_Z) * (Q / float(A[vent].sum())) ** 2),
        filter_mesh=dict(faces=int(filt.sum()), area=float(A[filt].sum()), face_speed=Q / float(A[filt].sum()), outlet_z=1.775, filter_z=HOOD["filter_z"], filter_f=HOOD["f"],
                         filter_drop_Pa=0.5 * RHO0 * HOOD["f"] * 0.05 * (Q / float(A[filt].sum())) ** 2),
        pan_mesh=dict(cells_in_source_layer=int(src.sum()), area=float(A[panxy].sum()), area_real=area_pan,
                      source_z=(float(Z[ks]), float(Z[ks + 1])), source_volume=float(VOL[src].sum())),
        makeup_mesh=dict(area=1.8 * 0.2, mean_speed=Q / 0.36),
        breathing_mesh=dict(cells=int(br.sum()), volume=float(VOL[br].sum()), half_ball=2 / 3 * math.pi * .3 ** 3,
                            rule="cells whose centre is under 0.30 m from c, with y > c_y, outside the head, the torso and the "
                                 "hood's outer box; the same cells in both runs"),
        heat=dict(input_W=P_IN, radiated_W=rad, to_air_W=heat),
        smoke=dict(pm25_mg_per_min=SMOKE_MG_MIN, pm25_kg_per_s=E, tracer_kg_per_s=1e-6, ugm3_per_tracer_times_rho=E / 1e-6 * 1e9,
                   note="PM2.5 in ug/m3 = smoke * rho * ugm3_per_tracer_times_rho; in mg, integral(rho smoke dV) * 25000"),
        cells={r: int((~S[r]).sum()) for r in S}, air_volume={r: float(VOL[~S[r]].sum()) for r in S},
        planes=dict(side_pan_x=-0.2125, side_vent_x=0.0125, front_pan_y=-0.1125),
        by_hand=dict(pan_to_vent_centre_m=dist, pan_rim_to_vent_rim_m=dist - .13 - .0875,
                     sink_speed_at_pan_centre=Q / (2 * math.pi * dist ** 2),
                     sink_speed_20cm_above_pan=Q / (2 * math.pi * (dist ** 2 + .25 ** 2)),
                     plume_speed_20cm_above_pan=1.03 * (heat / 1000) ** (1 / 3) * (.2 + PAN["d"] * 1.0) ** (-1 / 3),
                     room_air_change_min=float(VOL[~S["hood"]].sum()) / Q / 60))
    json.dump(out, open(os.path.join(HERE, "design.json"), "w"), indent=1)
    show = {k: v for k, v in out.items() if not k.startswith("grid_")}
    print(json.dumps(show, indent=1))
    for a in "xyz":
        print(a, {k: v for k, v in out["grid_" + a].items() if k != "lines"})


if __name__ == "__main__":
    main()
