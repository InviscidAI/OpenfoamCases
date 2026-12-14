#!/usr/bin/env python3
"""The tables in results/, from the two runs' per-step records.

    python3 scripts/extract_results.py runs results            from ./Allrun's runs (system/monitors, the radiator's
                                                                and houseBudget's files under postProcessing/)
    python3 scripts/extract_results.py --study <dir> results   from the solved study's joined records (<dir>/results/
                                                                <run>_joined_{monitors,radiator,budget}_0_to_last.csv.gz
                                                                and the frame intakes in <dir>/results/window_bands_*.json
                                                                and <dir>/../rework3/results/bands_*.json)

Writes results/<run>/history.csv (every 2.5 s of flow, 0-1200 s: the clip's frames), results/summary.csv and
results/summary.txt, and, from the study, results/window_intake.csv. Flows are for the real 3.6 m room
(m3/s per metre x 3.6 x 3600); temperatures in C; the tracer as a percentage of outdoor air.
"""
import csv
import glob
import gzip
import json
import os
import sys

RUNS = ("window", "vent")
ROOM = 3.6 * 3600.0
DT, END = 2.5, 1200.0
GRID = [round(i * DT, 6) for i in range(int(END / DT) + 1)]


def rows(path):
    op = gzip.open if path.endswith(".gz") else open
    with op(path, "rt") as f:
        return [{k: v for k, v in r.items()} for r in csv.DictReader(f)]


def join(paths):
    """per-step rows from one or more files (a run and its continuation), time rising, later files win"""
    out = {}
    for p in sorted(paths, key=lambda p: float(os.path.basename(p).rsplit("_", 1)[-1].rsplit(".", 1)[0] or 0)):
        for r in rows(p):
            out[float(r["t"])] = r
    return [out[t] for t in sorted(out)]


def at(records, times):
    """the record at each time: the step that lands on it (the runs step onto every write time)"""
    ts = [float(r["t"]) for r in records]
    out, worst = [], 0.0
    j = 0
    for t in times:
        while j + 1 < len(ts) and abs(ts[j + 1] - t) <= abs(ts[j] - t):
            j += 1
        if t == 0:
            out.append(None)        # the state at rest, before the first step
            continue
        worst = max(worst, abs(ts[j] - t))
        out.append(records[j])
    return out, worst


def load_runs(base):
    data = {}
    for run in RUNS:
        d = os.path.join(base, run, "postProcessing")
        mon = join(glob.glob(os.path.join(d, "monitors", "every_step_*.csv")))
        rad = join(glob.glob(os.path.join(d, "radiator", "trv_*.csv")))
        bud = join(glob.glob(os.path.join(d, "budget", "budget_*.csv")))
        for r in mon:
            r["opening_in_m3_s_per_m"] = r["frame_in_m3_s_per_m" if run == "window" else "vent_in_m3_s_per_m"]
        data[run] = dict(mon=mon, rad=rad, bud=bud, intake=None)
    # the window's intake through its frame's inner face, at the times the study read it from its saved fields
    times = [60.0, 240.0, 300.0, 360.0, 600.0, 900.0, 1200.0]
    rec, _ = at(data["window"]["mon"], times)
    data["window"]["intake"] = [(t, float(r["frame_in_m3_s_per_m"]) * ROOM, float(r["frame_out_m3_s_per_m"]) * ROOM)
                                for t, r in zip(times, rec)]
    return data


def load_study(base):
    data = {}
    for run in RUNS:
        res = os.path.join(base, "results")
        mon = rows(os.path.join(res, run + "_joined_monitors_0_to_last.csv.gz"))
        rad = rows(os.path.join(res, run + "_joined_radiator_0_to_last.csv.gz"))
        bud = rows(os.path.join(res, run + "_joined_budget_0_to_last.csv.gz"))
        for r in mon:
            # the vent's flow is the study's duct monitor; the window's, through its frame's inner face, was read
            # from the saved fields only (below), since the study's x = 0 monitor also counts the inner reveal's eddies
            r["opening_in_m3_s_per_m"] = r["vent_in_m3_s_per_m"] if run == "vent" else ""
        data[run] = dict(mon=mon, rad=rad, bud=bud)
    intake = []
    for p in glob.glob(os.path.join(base, "..", "rework3", "results", "bands_*s.json")) + \
            glob.glob(os.path.join(base, "results", "window_bands_*s.json")):
        j = json.load(open(p))
        qin = j.get("frame_inner_in_m3_h_room", j.get("inner_in_m3_h_room"))
        qout = j.get("frame_inner_out_m3_h_room", j.get("inner_out_m3_h_room"))
        intake.append((float(j["time_s"]), qin, qout))
    data["window"]["intake"] = sorted(intake)
    data["vent"]["intake"] = None
    return data


def C(k):
    return float(k) - 273.15


def main(argv):
    if len(argv) == 3 and argv[0] == "--study":
        data, src, out = load_study(argv[1]), "the study's records", argv[2]
    elif len(argv) == 2:
        data, src, out = load_runs(argv[0]), "the runs' monitors", argv[1]
    else:
        raise SystemExit(__doc__)
    S = {}
    for run in RUNS:
        mon, worst = at(data[run]["mon"], GRID)
        rad, w2 = at(data[run]["rad"], GRID)
        bud, w3 = at(data[run]["bud"], GRID)
        if max(worst, w2, w3) > 1e-6:
            print("%s: the nearest step is up to %.3g s from a 2.5 s write" % (run, max(worst, w2, w3)))
        os.makedirs(os.path.join(out, run), exist_ok=True)
        hist = []
        with open(os.path.join(out, run, "history.csv"), "w", newline="") as f:
            w = csv.writer(f, lineterminator="\n")
            w.writerow(["time_s", "fresh_head_pct", "fresh_ankle_pct", "fresh_room_pct", "head_C", "ankle_C",
                        "room_C", "radiator_W_per_m", "valve_flow_fraction", "opening_in_m3_per_h"])
            for t, m, r in zip(GRID, mon, rad):
                if m is None:          # t = 0: at rest at 20 C, no tracer in the room
                    row = [t, 0.0, 0.0, 0.0, 20.0, 20.0, 20.0, None, None, None]
                else:
                    q = m.get("opening_in_m3_s_per_m", "")
                    row = [t, 100 * float(m["fresh_head"]), 100 * float(m["fresh_ankle"]),
                           100 * float(m["fresh_room_mass_mean"]), C(m["head_K"]), C(m["ankle_K"]),
                           C(m["room_mass_K"]), float(r["Q"]) if r else None, float(r["f"]) if r else None,
                           float(q) * ROOM if q not in ("", None) else None]
                hist.append(row)
                w.writerow([("%.4f" % v if isinstance(v, float) else ("" if v is None else v)) for v in row])
        last = data[run]["mon"]
        lastrad = [r for r in data[run]["rad"] if float(r["t"]) >= END - 60 - 1e-9]
        lastbud = data[run]["bud"][-1]
        h = {row[0]: row for row in hist}
        leave = next((row[0] for row in hist if round(row[1]) >= 1), None)
        tail = [row[1] for row in hist if row[0] >= END - 300 - 1e-9]
        q_end = [float(m["opening_in_m3_s_per_m"]) * ROOM for m in last
                 if float(m["t"]) >= END - 60 - 1e-9 and m.get("opening_in_m3_s_per_m") not in ("", None)]
        S[run] = {
            "fresh_head_1200": h[END][1], "fresh_room_1200": h[END][3],
            "room_C": {t: h[t][6] for t in (60.0, 120.0, 300.0, 600.0, 900.0, 1200.0)},
            "ankle_C": {t: h[t][5] for t in (60.0, 120.0, 300.0, 600.0, 900.0, 1200.0)},
            "head_C_1200": h[END][4],
            "leaves_0pct_s": leave,
            "move_last_300s_pts": max(tail) - min(tail),
            "radiator_1200": h[END][7], "valve_1200": h[END][8],
            "radiator_last60_mean": sum(float(r["Q"]) for r in lastrad) / len(lastrad),
            "closure_pct_1200": float(lastbud["closure_since_0_percent"]) if "closure_since_0_percent" in lastbud
            else None,
            "intake_last60_mean": sum(q_end) / len(q_end) if q_end else None,
            "end_t": float(last[-1]["t"]),
        }
    intake = data["window"].get("intake")
    if intake:
        with open(os.path.join(out, "window_intake.csv"), "w", newline="") as f:
            w = csv.writer(f, lineterminator="\n")
            w.writerow(["time_s", "frame_in_m3_per_h", "frame_out_m3_per_h"])
            for t, qi, qo in intake:
                w.writerow(["%g" % t, "%.2f" % qi, "%.2f" % qo])
        late = [qi for t, qi, qo in intake if t >= 360 - 1e-9]
        S["window"]["intake_range_360_1200"] = (min(late), max(late))
    W, V = S["window"], S["vent"]
    lines = []
    with open(os.path.join(out, "summary.csv"), "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["quantity", "unit", "window", "vent", "note"])

        def put(q, unit, a, b, note="", fmt="%.4f"):
            w.writerow([q, unit, fmt % a if a is not None else "", fmt % b if b is not None else "", note])

        put("fresh air at the head, 1200 s", "%", W["fresh_head_1200"], V["fresh_head_1200"],
            "outdoor-air tracer, volume mean over x 2.0-2.4, y 1.05-1.15")
        put("outdoor air in the room, 1200 s", "%", W["fresh_room_1200"], V["fresh_room_1200"], "mass mean over the room")
        put("head reads 1% (rounded) from", "s", W["leaves_0pct_s"], V["leaves_0pct_s"], "on the 2.5 s writes", "%.1f")
        put("fresh air at the head, range over 900-1200 s", "points", W["move_last_300s_pts"], V["move_last_300s_pts"])
        for t in (60.0, 120.0, 300.0, 600.0, 900.0, 1200.0):
            put("room mass-mean air, %g s" % t, "C", W["room_C"][t], V["room_C"][t])
        for t in (60.0, 120.0, 300.0, 600.0, 900.0, 1200.0):
            put("ankle air at the chair, %g s" % t, "C", W["ankle_C"][t], V["ankle_C"][t], "x 2.0-2.4, y 0.05-0.15")
        put("head air at the chair, 1200 s", "C", W["head_C_1200"], V["head_C_1200"])
        put("radiator, 1200 s", "W/m", W["radiator_1200"], V["radiator_1200"])
        put("radiator, mean over 1140-1200 s", "W/m", W["radiator_last60_mean"], V["radiator_last60_mean"])
        put("radiator valve flow fraction, 1200 s", "-", W["valve_1200"], V["valve_1200"], "0.368 at t = 0, 1.233 fully open")
        if "intake_range_360_1200" in W:
            put("window intake through the frame's inner face, min over 360-1200 s", "m3/h",
                W["intake_range_360_1200"][0], None, "at 360, 600, 900 and 1200 s")
            put("window intake through the frame's inner face, max over 360-1200 s", "m3/h",
                W["intake_range_360_1200"][1], None)
        put("opening intake, mean over 1140-1200 s", "m3/h", W["intake_last60_mean"], V["intake_last60_mean"],
            "window: frame's inner face; vent: the duct's room end")
        put("heat budget closure since 0 s, 1200 s", "%", W["closure_pct_1200"], V["closure_pct_1200"],
            "houseBudget, of the heat moved", "%.5f")
    lines.append("From %s, 0-%g s of flow (the clip: every 2.5 s, 481 frames):" % (src, END))
    lines.append("  fresh air at the head at 1200 s: window %.2f%%, vent %.2f%% (on screen %d%% and %d%%)"
                 % (W["fresh_head_1200"], V["fresh_head_1200"], round(W["fresh_head_1200"]), round(V["fresh_head_1200"])))
    lines.append("  outdoor air in the whole room at 1200 s: window %.1f%%, vent %.1f%%" % (W["fresh_room_1200"], V["fresh_room_1200"]))
    lines.append("  the head's number first reads 1%%: window %.1f s, vent %.1f s of flow" % (W["leaves_0pct_s"], V["leaves_0pct_s"]))
    lines.append("  over 900-1200 s the head's fresh air moves %.1f points (window) and %.1f (vent)"
                 % (W["move_last_300s_pts"], V["move_last_300s_pts"]))
    lines.append("  room mass-mean air (C) at 1/2/5/10/15/20 min: window %s; vent %s" % (
        " ".join("%.2f" % W["room_C"][t] for t in (60.0, 120.0, 300.0, 600.0, 900.0, 1200.0)),
        " ".join("%.2f" % V["room_C"][t] for t in (60.0, 120.0, 300.0, 600.0, 900.0, 1200.0))))
    lines.append("  ankle air at the chair (C) at the same times: window %s; vent %s" % (
        " ".join("%.2f" % W["ankle_C"][t] for t in (60.0, 120.0, 300.0, 600.0, 900.0, 1200.0)),
        " ".join("%.2f" % V["ankle_C"][t] for t in (60.0, 120.0, 300.0, 600.0, 900.0, 1200.0))))
    lines.append("  radiator at 1200 s: window %.1f W/m (valve %.2f), vent %.1f W/m (valve %.2f); means over 1140-1200 s %.1f and %.1f W/m"
                 % (W["radiator_1200"], W["valve_1200"], V["radiator_1200"], V["valve_1200"],
                    W["radiator_last60_mean"], V["radiator_last60_mean"]))
    if "intake_range_360_1200" in W:
        lines.append("  window intake through the frame's inner face: %.1f-%.1f m3/h at 360-1200 s (calibrated to 88)"
                     % W["intake_range_360_1200"])
    if V["intake_last60_mean"] is not None:
        lines.append("  vent intake through the duct, mean over 1140-1200 s: %.2f m3/h (the extract draws 17.5 m3/h of room air)"
                     % V["intake_last60_mean"])
    if W["closure_pct_1200"] is not None:
        lines.append("  heat budget closure since 0 s at 1200 s: window %.4f%%, vent %.4f%%"
                     % (W["closure_pct_1200"], V["closure_pct_1200"]))
    open(os.path.join(out, "summary.txt"), "w").write("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main(sys.argv[1:])
