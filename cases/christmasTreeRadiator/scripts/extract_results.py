"""Write results/<run>/history.csv for each solved run: the air in the tree and the canopy's drag, second by second.

    python3 scripts/extract_results.py [runsDir [resultsDir]]

Reads runs/<run>/postProcessing/treeDiagnostics/tree.csv (the tree monitor in config/caseSettings, written every
time step) and runs/<run>/postProcessing/diagnostics93/diagnostics.csv (the room's mean air), and interpolates
them linearly to every whole second from 1 to 300 s. Every quantity is per metre of the section's depth.

    tree_air_C                 mass-weighted mean air temperature over the tree's cell zone
    tree_air_min_C, _max_C     the coldest and hottest cell in the tree
    tree_window_half_C         mass-weighted mean over the zone's cells on the window side of the trunk
    tree_radiation_W           net radiation absorbed in the tree, 2.68 1/m (G - 4 sigma T^4) over the zone
    tree_mean_speed_m_s        volume-mean air speed in the tree
    drag_linear_N              |the canopy's Darcy force|, mu d U over the zone (d = 17428 1/m2)
    drag_quadratic_N           |its Forchheimer force|, 0.5 rho f |U| U over the zone (f = 7.728 1/m)
    drag_total_N               |the two together|
    room_air_C                 mass-weighted mean air temperature over the room, the convector left out

It also prints the tree's air in both runs at 3, 10, 30, 60, 150 and 300 s, results/comparison.csv's times.
"""
import csv
import sys
from pathlib import Path

import numpy as np

CASE = Path(__file__).resolve().parents[1]


def monitor(path):
    d = np.atleast_1d(np.genfromtxt(path, delimiter=",", names=True))
    return d[np.r_[True, np.diff(d["time"]) > 0]]


def history(run_dir):
    tr = monitor(run_dir / "postProcessing/treeDiagnostics/tree.csv")
    dg = monitor(run_dir / "postProcessing/diagnostics93/diagnostics.csv")
    s = np.arange(1, 301, dtype=float)

    def at(d, col):
        return np.interp(s, d["time"], d[col])

    cols = {
        "time_s": s,
        "tree_air_C": at(tr, "mean_K") - 273.15,
        "tree_air_min_C": at(tr, "min_K") - 273.15,
        "tree_air_max_C": at(tr, "max_K") - 273.15,
        "tree_window_half_C": at(tr, "nearHalfMean_K") - 273.15,
        "tree_radiation_W": at(tr, "radiation_W"),
        "tree_mean_speed_m_s": at(tr, "mean_speed"),
        "drag_linear_N": at(tr, "linearForceMag_N"),
        "drag_quadratic_N": at(tr, "quadraticForceMag_N"),
        "drag_total_N": at(tr, "totalForceMag_N"),
        "room_air_C": at(dg, "roomT_K") - 273.15,
    }
    return cols


def main():
    runs = Path(sys.argv[1]) if len(sys.argv) > 1 else CASE / "runs"
    out = Path(sys.argv[2]) if len(sys.argv) > 2 else CASE / "results"
    got = {}
    for run in ["over", "far"]:
        if not (runs / run / "postProcessing/treeDiagnostics/tree.csv").exists():
            continue
        cols = history(runs / run)
        got[run] = cols
        (out / run).mkdir(parents=True, exist_ok=True)
        with (out / run / "history.csv").open("w", newline="") as f:
            w = csv.writer(f, lineterminator="\n")
            w.writerow(cols)
            for i in range(len(cols["time_s"])):
                w.writerow([f"{cols['time_s'][i]:g}"] + [f"{cols[k][i]:.6g}" for k in list(cols)[1:]])
        print(f"{out / run / 'history.csv'}: {len(cols['time_s'])} rows")
    if len(got) == 2:
        print("s     over_C   far_C    over-far_K")
        for t in [3, 10, 30, 60, 150, 300]:
            a = got["over"]["tree_air_C"][t - 1]
            b = got["far"]["tree_air_C"][t - 1]
            print(f"{t:<5} {a:8.3f} {b:8.3f} {a - b:8.3f}")


if __name__ == "__main__":
    main()
