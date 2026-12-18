#!/usr/bin/env python3
"""Tables from the two solved runs' every-step monitors.

    python3 scripts/extract_results.py runs results [--compare-series series.csv]

Reads <runs>/<run>/postProcessing/monitors.csv (written every time step by system/functions' kitchenSmokeMonitor)
for hood and downdraft and writes

  <results>/<run>/history.csv   every 0.2 s from 0 to 120 s (the solver's writes, the clip's 601 frames), the
                                monitor linearly interpolated to those times as the study's series were
  <results>/summary.csv         one row per quantity and run
  <results>/summary.txt         the same, for reading

Units: PM2.5 in ug/m3 is rho * smoke * 2.5e7, in mg the integral of rho * smoke dV times 25,000 (the tracer is
released at 1e-6 kg/s and stands for 1.5 mg/min of PM2.5; scripts/design.json's "smoke"). "taken" is the smoke that
has left through the extract patch plus, in downdraft, what is inside the vent's shaft below the hob (the study's
"captured so far"); the hood's canopy contents are counted as still in the kitchen's air ("canopy"), not taken.

--compare-series reads a CSV with columns time_s and hood_cook, downdraft_cook (or hood, downdraft), optionally with *_captured_share_so_far,
as the study's results/series.csv has, and prints the largest difference from this script's values.
"""
import csv
import sys
from pathlib import Path

import numpy as np

RUNS = ('hood', 'downdraft')
MG = 25000.0                      # mg of PM2.5 per kg of tracer
END = 120.0


def load(path):
    with open(path) as f:
        r = csv.reader(f)
        head = next(r)
        rows = [[float(v) if v != '' else np.nan for v in x] for x in r if x]
    a = np.array(rows)
    return {k: a[:, i] for i, k in enumerate(head)}


def derived(m):
    t = m['time_s']
    released = m['released_kg'] * MG
    taken = m['extracted_kg'] * MG + m['shaft_mg']
    m['released_mg'] = released
    m['taken_mg'] = taken
    m['taken_pct'] = np.divide(100 * taken, released, out=np.zeros_like(t), where=released > 0)
    m['closure_pct'] = np.divide(100 * m['closure_kg'], m['released_kg'], out=np.zeros_like(t), where=released > 0)
    m['extract_m3s'] = m['p0_Qout'] - m['p0_Qin']
    m['makeup_in_m3s'] = m['p1_Qin']
    m['makeup_out_m3s'] = m['p1_Qout']
    return m


def at(m, k, t):
    """The monitor at time t, linearly interpolated (the solver steps onto every 0.2 s write exactly)."""
    return float(np.interp(t, np.r_[0.0, m['time_s']], np.r_[0.0, m[k]]))


def main():
    args, compare = sys.argv[1:], None
    if '--compare-series' in args:
        i = args.index('--compare-series'); compare = args[i + 1]; del args[i:i + 2]
    if len(args) != 2:
        sys.exit(__doc__)
    runs, out = Path(args[0]), Path(args[1])
    M = {r: derived(load(runs / r / 'postProcessing/monitors.csv')) for r in RUNS}
    for r, m in M.items():
        if m['time_s'][-1] < END - 1e-6:
            sys.exit(f'{r}: the monitor ends at {m["time_s"][-1]} s, before {END} s')

    ts = np.round(np.arange(0, END + 0.1, 0.2), 10)
    cols = [('cook_ugm3', 'cook_ugm3'), ('room_mg', 'room_mg'), ('canopy_mg', 'canopy_mg'), ('shaft_mg', 'shaft_mg'),
            ('released_mg', 'released_mg'), ('taken_mg', 'taken_mg'), ('taken_pct', 'taken_pct'),
            ('closure_pct', 'closure_pct'), ('breathing_max_ugm3', 'breathing_max_ugm3'), ('ceiling_ugm3', 'ceiling_ugm3'),
            ('extract_m3s', 'extract_m3s'), ('makeup_in_m3s', 'makeup_in_m3s'), ('Umax_ms', 'Umax_ms'),
            ('Tmax_K', 'Tmax_K'), ('Tmin_K', 'Tmin_K')]
    hist = {}
    for r, m in M.items():
        (out / r).mkdir(parents=True, exist_ok=True)
        h = {c: np.array([at(m, k, t) for t in ts]) for c, k in cols}
        h['time_s'] = ts
        hist[r] = h
        with open(out / r / 'history.csv', 'w', newline='') as f:
            w = csv.writer(f, lineterminator='\n')
            w.writerow(['time_s'] + [c for c, _ in cols])
            for i, t in enumerate(ts):
                w.writerow(['%g' % t] + ['%.6g' % h[c][i] for c, _ in cols])

    rows = []
    def add(name, unit, fn, note=''):
        rows.append([name, unit] + [fn(r) for r in RUNS] + [note])
    for t in (30, 60, 90, 120):
        add(f'cook_ugm3_at_{t}s', 'ug/m3', lambda r, t=t: at(M[r], 'cook_ugm3', t), "PM2.5 in the cook's breathing zone, 2,790 cells")
    add('cook_ugm3_min_0_120s_writes', 'ug/m3', lambda r: float(hist[r]['cook_ugm3'].min()), 'over the 601 writes, 0.2 s apart')
    add('cook_ugm3_max_0_120s_writes', 'ug/m3', lambda r: float(hist[r]['cook_ugm3'].max()), 'over the 601 writes, 0.2 s apart')
    add('cook_ugm3_max_time_writes', 's', lambda r: float(ts[hist[r]['cook_ugm3'].argmax()]))
    add('cook_ugm3_max_every_step', 'ug/m3', lambda r: float(M[r]['cook_ugm3'].max()), 'over every time step')
    add('cook_ugm3_max_time_every_step', 's', lambda r: float(M[r]['time_s'][M[r]['cook_ugm3'].argmax()]))
    add('cook_mean_first_over_1_ugm3', 's', lambda r: (float(M[r]['time_s'][np.argmax(M[r]['cook_ugm3'] > 1)]) if (M[r]['cook_ugm3'] > 1).any() else ''), 'empty: never')
    add('breathing_cell_max_ugm3', 'ug/m3', lambda r: float(M[r]['breathing_max_ugm3'].max()), 'the highest single breathing-zone cell, every step')
    for t in (30, 60, 90, 120):
        add(f'taken_pct_at_{t}s', '%', lambda r, t=t: at(M[r], 'taken_pct', t), 'of the smoke released so far, out of the extract (and in the shaft)')
    add('released_mg_at_120s', 'mg', lambda r: at(M[r], 'released_mg', END))
    add('taken_mg_at_120s', 'mg', lambda r: at(M[r], 'taken_mg', END))
    add('room_mg_at_120s', 'mg', lambda r: at(M[r], 'room_mg', END), "in the kitchen's air, outside the canopy and the shaft")
    add('canopy_mg_at_120s', 'mg', lambda r: at(M[r], 'canopy_mg', END), 'inside the canopy, below its filter top')
    add('shaft_mg_at_120s', 'mg', lambda r: at(M[r], 'shaft_mg', END), "inside the vent's shaft")
    add('closure_pct_at_120s', '%', lambda r: at(M[r], 'closure_pct', END), 'released - extracted - stored, of released')
    add('extract_m3s_at_120s', 'm3/s', lambda r: at(M[r], 'extract_m3s', END), 'net out through the extract patch')
    add('extract_gross_in_m3s_max_after_1s', 'm3/s', lambda r: float(M[r]['p0_Qin'][M[r]['time_s'] >= 1].max()), 'back in through the extract patch')
    add('makeup_in_m3s_at_120s', 'm3/s', lambda r: at(M[r], 'makeup_in_m3s', END))
    add('makeup_out_m3s_max', 'm3/s', lambda r: float(M[r]['makeup_out_m3s'].max()))
    add('Umax_ms', 'm/s', lambda r: float(M[r]['Umax_ms'].max()), 'every step')
    add('Tmax_K', 'K', lambda r: float(M[r]['Tmax_K'].max()), 'the source layer over the pan')
    add('Tmin_K', 'K', lambda r: float(M[r]['Tmin_K'].min()))
    add('steps', '', lambda r: len(M[r]['time_s']))
    add('deltaT_min_s', 's', lambda r: float(M[r]['deltaT_s'].min()))
    add('deltaT_max_s', 's', lambda r: float(M[r]['deltaT_s'].max()))

    def fmt(v):
        return v if isinstance(v, str) else ('%d' % v if isinstance(v, int) else '%.6g' % v)
    with open(out / 'summary.csv', 'w', newline='') as f:
        w = csv.writer(f, lineterminator='\n')
        w.writerow(['quantity', 'unit', 'hood', 'downdraft', 'note'])
        for row in rows:
            w.writerow([row[0], row[1], fmt(row[2]), fmt(row[3]), row[4]])
    v = {row[0]: row[2:4] for row in rows}
    lines = [
        'hoodVsDowndraft: the same 548.3 m3/h by an island hood or a downdraft vent in the hob, 0-120 s from rest',
        '',
        "PM2.5 in the cook's breathing zone (ug/m3)     hood      downdraft",
    ]
    for t in (30, 60, 90, 120):
        lines.append(f'  at {t:3d} s                                  {v[f"cook_ugm3_at_{t}s"][0]:8.2f}   {v[f"cook_ugm3_at_{t}s"][1]:9.2g}')
    lines += [
        f'  range over the 0.2 s writes, 0-120 s        {v["cook_ugm3_min_0_120s_writes"][0]:.2f}-{v["cook_ugm3_max_0_120s_writes"][0]:.2f}   {v["cook_ugm3_min_0_120s_writes"][1]:.2g}-{v["cook_ugm3_max_0_120s_writes"][1]:.2g}',
        f'  highest, every step                         {v["cook_ugm3_max_every_step"][0]:.2f} at {v["cook_ugm3_max_time_every_step"][0]:g} s   {v["cook_ugm3_max_every_step"][1]:.2g}',
        '',
        'smoke taken (% of released so far)            hood      downdraft',
    ]
    for t in (30, 60, 90, 120):
        lines.append(f'  at {t:3d} s                                  {v[f"taken_pct_at_{t}s"][0]:8.2f}   {v[f"taken_pct_at_{t}s"][1]:9.2f}')
    lines += [
        '',
        f'at 120 s: released {v["released_mg_at_120s"][0]:.3f} mg; in the room {v["room_mg_at_120s"][0]:.4f} / {v["room_mg_at_120s"][1]:.4f} mg, '
        f'canopy {v["canopy_mg_at_120s"][0]:.4f} mg, shaft {v["shaft_mg_at_120s"][1]:.5f} mg; budget closure {v["closure_pct_at_120s"][0]:.4f} / {v["closure_pct_at_120s"][1]:.4f} %',
        f'extract {v["extract_m3s_at_120s"][0]:.5f} / {v["extract_m3s_at_120s"][1]:.5f} m3/s, make-up in {v["makeup_in_m3s_at_120s"][0]:.5f} / {v["makeup_in_m3s_at_120s"][1]:.5f} m3/s',
        f'largest speed {v["Umax_ms"][0]:.2f} / {v["Umax_ms"][1]:.2f} m/s, hottest cell {v["Tmax_K"][0]:.0f} / {v["Tmax_K"][1]:.0f} K',
    ]
    (out / 'summary.txt').write_text('\n'.join(lines) + '\n')
    print('\n'.join(lines))

    if compare:
        c = load(compare)
        for r in RUNS:
            tt = c['time_s']
            d = np.abs(np.interp(tt, ts, hist[r]['cook_ugm3']) - c[r + '_cook' if r + '_cook' in c else r])
            print(f'{r}: cook against {compare}: largest difference {d.max():.3g} ug/m3 over {len(tt)} times')
            k = r + '_captured_share_so_far'
            if k in c:
                d = np.abs(np.interp(tt, ts, hist[r]['taken_pct']) - 100 * c[k])
                print(f'{r}: taken against {compare}: largest difference {d.max():.3g} points')


if __name__ == '__main__':
    main()
