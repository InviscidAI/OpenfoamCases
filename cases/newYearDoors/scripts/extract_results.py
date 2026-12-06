#!/usr/bin/env python3
"""Tables from the solved runs' monitors.

    python3 scripts/extract_results.py [RUNS_DIR [RESULTS_DIR]]      # defaults: runs, results

For each of runs/both and runs/back it reads postProcessing/budget/budget_*.csv (houseBudget: each room's
mass-mean air, the radiators', side walls', furniture's and leaks' heat, every step) and
postProcessing/monitor94/monitor.csv (the coded monitor: the flow each way through each doorway plane, every
step) and writes:

  RESULTS_DIR/<run>/history.csv   every 1 s to 300 s, then every 10 s to 3600 s (the first step at or after
                                  each mark): the rooms' air, the doorway flows and the heat sources, per
                                  metre of house width
  RESULTS_DIR/summary.json        the lowest air in each room, the recovery times, and the air through each
                                  doorway over the two minutes the doors are open (integrated over every step)

Recovery is the time after midnight at which the living room's (or hall's) mass-mean air comes back within
0.5, 1 or 2 K of its 20 C start for the last time, every later step staying inside through 3600 s, the
crossing interpolated linearly between steps.
"""
import csv
import glob
import json
import sys
from pathlib import Path

import numpy as np

runs = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("runs")
out = Path(sys.argv[2]) if len(sys.argv) > 2 else Path("results")
HOUSE_M3_PER_M = 17.703     # the hall, the inner doorway and the living room, per metre of width


def table(paths):
    rows = {}
    for p in sorted(paths, key=lambda q: float(Path(q).stem.split("_")[-1]) if Path(q).stem.split("_")[-1].replace(".", "").isdigit() else 0):
        with open(p) as f:
            r = csv.reader(f)
            head = next(r)
            for line in r:
                if line and line[0] != head[0]:
                    rows[float(line[0])] = [float(v) for v in line]      # a restart's rows replace the earlier ones
    t = np.array(sorted(rows))
    a = np.array([rows[k] for k in t])
    return {h: a[:, i] for i, h in enumerate(head)}


def at(d, tkey, marks):
    idx = np.searchsorted(d[tkey], marks - 1e-9)
    return np.minimum(idx, len(d[tkey]) - 1)


def recovery(t, T, band, start=120.0, T0=20.0):
    inside = np.abs(T - T0) <= band
    after = t >= start
    if not inside[-1]:
        return None
    k = len(t) - 1
    while k > 0 and inside[k - 1] and after[k - 1]:
        k -= 1
    if k == 0 or not after[k - 1]:
        return float(t[k])
    a, b = T[k - 1] - T0, T[k] - T0
    edge = band if a > band else -band
    return float(t[k - 1] + (t[k] - t[k - 1]) * (edge - a) / (b - a))


summary = {}
for run in ["both", "back"]:
    c = runs / run
    b = table(glob.glob(str(c / "postProcessing/budget/budget_*.csv")))
    m = table([c / "postProcessing/monitor94/monitor.csv"])
    marks = np.r_[np.arange(0, 300, 1.0), np.arange(300, 3600.001, 10.0)]
    ib, im = at(b, "t", marks), at(m, "time", marks)
    C = lambda key: b[key][ib] - 273.15
    cols = {
        "t_s": marks,
        "hall_C": C("T_hall"), "living_C": C("T_living"), "living_below_1.2m_C": C("T_livingLow"),
        "living_above_1.2m_C": C("T_livingHigh"), "house_C": C("T_house"),
        "living_coldest_cell_C": C("Tmin_living"), "living_warmest_cell_C": C("Tmax_living"),
    }
    for door in ["front", "inner", "back"]:
        cols[f"{door}_in_m3_per_s"] = m[f"{door}_Qin"][im]
        cols[f"{door}_out_m3_per_s"] = m[f"{door}_Qout"][im]
    for key, name in [("gain_hallRadiatorPower", "hall_radiator_W"), ("gain_livingRadiatorPower", "living_radiator_W"),
                      ("gain_sideWallsPower", "party_walls_W"), ("gain_furniturePower", "furniture_W"),
                      ("wallToAir", "room_surfaces_W"), ("loss_infiltrationPower", "leaks_W")]:
        cols[name] = b[key][ib]
    (out / run).mkdir(parents=True, exist_ok=True)
    with open(out / run / "history.csv", "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(list(cols))
        for i in range(len(marks)):
            w.writerow([f"{cols[k][i]:.6g}" for k in cols])

    t = b["t"]
    s = {"note": "per metre of the 5 m wide house; temperatures are mass-mean air; times in s after midnight"}
    for room in ["living", "hall"]:
        T = b[f"T_{room}"] - 273.15
        k = int(np.argmin(T))
        s[f"{room}_lowest_C"] = round(float(T[k]), 4)
        s[f"{room}_lowest_at_s"] = round(float(t[k]), 3)
        s[f"{room}_back_within_s"] = {f"{band} K": (None if r is None else round(r, 2))
                                      for band in (0.5, 1, 2) for r in [recovery(t, T, band)]}
        s[f"{room}_at_3600s_C"] = round(float(T[-1]), 4)
    dt = m["dt"]
    open_ = m["time"] <= 120 + 1e-9
    s["doorways_0_120s_m3_per_m"] = {door: {"in": round(float((m[f"{door}_Qin"] * dt)[open_].sum()), 3),
                                            "out": round(float((m[f"{door}_Qout"] * dt)[open_].sum()), 3)}
                                     for door in ["front", "inner", "back"]}
    s["house_air_m3_per_m"] = HOUSE_M3_PER_M
    summary[run] = s
with open(out / "summary.json", "w") as f:
    json.dump(summary, f, indent=1)
print(json.dumps(summary, indent=1))
