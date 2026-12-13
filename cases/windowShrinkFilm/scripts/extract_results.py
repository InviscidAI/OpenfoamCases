#!/usr/bin/env python3
"""results/ from the two solved runs' per-step monitors.

    python3 scripts/extract_results.py <runsDir> <resultsDir>

reads <runsDir>/<run>/postProcessing/monitors/monitors.csv (system/monitors: the box means, every time step),
budget/budget_0.csv (houseBudget: every surface's heat, the radiator's output, every time step) and, for bare,
monitors/leaks.csv (each leak patch's mass flow, temperature and heat, every time step), and writes

  <run>/history.csv   every 0.2 s from 0 to 300 s, each per-step series linearly interpolated to the time (the air
                      at rest at 15 C at t = 0; the glass face and the heats from the first step): the feet, head, room and low-air means, the glass's inner face, the
                      heat through the glass, the radiator's output and, for bare, the leak's mass in and the heat it
                      carries out (houseBudget's enthalpy form over the four leak patches plus their diffusive heat)
  summary.csv         the comparison over 0-95 s of flow (the writes the clip shows, one every 0.2 s) and its last
                      quarter, and the same over 0-300 s; one row per quantity
  summary.txt         the same in words

Temperatures in C; heat in W per metre of the section's width, negative out of the room. Time means of the glass
and the heat are over the solver's steps, weighted by their length.
"""
import csv
import sys
from pathlib import Path

import numpy as np

RUNS = ('bare', 'film')
K = 273.15


def table(path, cols):
    with open(path) as f:
        rows = list(csv.DictReader(f))
    return {c: np.array([float(r[c]) for r in rows]) for c in cols}


def load(run_dir, run):
    m = table(run_dir / 'postProcessing/monitors/monitors.csv',
              ['time_s', 'dt_s', 'feet_K', 'head_K', 'room_volume_K', 'low015_K', 'feet_min_K', 'feet_max_K',
               'glass_face_K'])
    b = table(run_dir / 'postProcessing/budget/budget_0.csv', ['t', 'dt', 'Q_glass', 'gain_radiatorPower'])
    out = {'t': m['time_s'], 'dt': m['dt_s'], 'feet': m['feet_K'] - K, 'head': m['head_K'] - K,
           'room': m['room_volume_K'] - K, 'low015': m['low015_K'] - K, 'glass_face': m['glass_face_K'] - K,
           'tb': b['t'], 'dtb': b['dt'], 'Q_glass': b['Q_glass'], 'radiator': b['gain_radiatorPower']}
    if run == 'bare':
        lk = table(run_dir / 'postProcessing/monitors/leaks.csv',
                   ['time_s', 'leakSill_mass_out_kg_s', 'leakMeeting_mass_out_kg_s', 'leakHead_mass_out_kg_s',
                    'doorUndercut_mass_out_kg_s', 'Hout_added_W', 'diffOut_added_W', 'dt_s'])
        out['tl'] = lk['time_s']
        out['dtl'] = lk['dt_s']
        out['leak_in'] = -(lk['leakSill_mass_out_kg_s'] + lk['leakMeeting_mass_out_kg_s']
                           + lk['leakHead_mass_out_kg_s'])
        out['leak_out'] = lk['doorUndercut_mass_out_kg_s']
        out['leak_heat'] = lk['Hout_added_W'] + lk['diffOut_added_W']
    return out


def at(t, ts, ys, y0):
    return np.interp(t, np.r_[0.0, ts], np.r_[y0, ys])


def step_mean(ts, dts, ys, t0, t1):
    """The mean over (t0, t1] of a per-step series, each step weighted by its length."""
    ok = (ts > t0 + 1e-9) & (ts <= t1 + 1e-9)
    return float((ys[ok] * dts[ok]).sum() / dts[ok].sum())


def main(runs_dir, res_dir):
    runs_dir, res_dir = Path(runs_dir), Path(res_dir)
    grid = np.round(np.arange(0, 1501) * 0.2, 10)
    d, hist = {}, {}
    for run in RUNS:
        r = load(runs_dir / run, run)
        d[run] = r
        h = {'time_s': grid}
        for key in ['feet', 'head', 'room', 'low015']:
            h[key + '_C'] = at(grid, r['t'], r[key], 15.0)
        h['glass_face_C'] = np.interp(grid, r['t'], r['glass_face'])     # the face starts at its own steady state
        h['glass_heat_W_per_m'] = np.interp(grid, r['tb'], r['Q_glass'])
        h['radiator_W_per_m'] = np.interp(grid, r['tb'], r['radiator'])
        if run == 'bare':
            h['leak_in_g_per_s_per_m'] = np.interp(grid, r['tl'], r['leak_in']) * 1e3
            h['leak_heat_W_per_m'] = np.interp(grid, r['tl'], r['leak_heat'])
        hist[run] = h
        (res_dir / run).mkdir(parents=True, exist_ok=True)
        with open(res_dir / run / 'history.csv', 'w', newline='') as f:
            w = csv.writer(f, lineterminator='\n')
            w.writerow(h.keys())
            for i in range(len(grid)):
                w.writerow([f'{grid[i]:.1f}'] + [f'{h[k][i]:.4f}' for k in list(h)[1:]])

    rows, lines = [], []

    def add(name, unit, b, f, note=''):
        rows.append([name, unit, f'{b:.4f}' if b is not None else '', f'{f:.4f}' if f is not None else '', note])

    for end in (95.0, 300.0):
        n = int(round(end / 0.2)) + 1
        t = grid[:n]
        fb, ff = hist['bare']['feet_C'][:n], hist['film']['feet_C'][:n]
        diff = ff - fb
        q = t >= 0.75 * end
        tag = f'0-{end:g} s'
        add(f'feet lowest, {tag}', 'C', fb.min(), ff.min())
        add(f'feet lowest at, {tag}', 's', t[fb.argmin()], t[ff.argmin()])
        add(f'feet at {end:g} s', 'C', fb[-1], ff[-1])
        add(f'film minus bare at the feet, mean over the writes, {tag}', 'K', None, diff.mean())
        add(f'writes with the film room warmer at the feet, {tag}', '%', None, 100 * (diff > 0).mean(),
            f'{(diff > 0).sum()} of {n} writes every 0.2 s')
        add(f'film minus bare at the feet, mean over the last quarter, {tag}', 'K', None, diff[q].mean(),
            f'{t[q][0]:g}-{end:g} s, {q.sum()} writes; film warmer at {(diff[q] > 0).sum()} of them')
        add(f'feet range over the last quarter, {tag}', 'K', np.ptp(fb[q]), np.ptp(ff[q]))
        for key, name, unit in [('glass_face', 'glass inner face, time mean', 'C'),
                                ('Q_glass', 'heat through the glass, time mean', 'W/m'),
                                ('radiator', 'radiator output, time mean', 'W/m')]:
            vals = []
            for run in RUNS:
                r = d[run]
                if key == 'glass_face':
                    vals.append(step_mean(r['t'], r['dt'], r[key], 0, end))
                else:
                    vals.append(step_mean(r['tb'], r['dtb'], r[key], 0, end))
            add(f'{name}, {tag}', unit, *vals)
        r = d['bare']
        add(f'leak in, time mean, {tag}', 'g/s per m', step_mean(r['tl'], r['dtl'], r['leak_in'], 0, end)
            * 1e3, None)
        add(f'heat the leak carries out of the room, time mean, {tag}', 'W/m',
            step_mean(r['tl'], r['dtl'], r['leak_heat'], 0, end), None)
    with open(res_dir / 'summary.csv', 'w', newline='') as f:
        w = csv.writer(f, lineterminator='\n')
        w.writerow(['quantity', 'unit', 'bare', 'film', 'note'])
        w.writerows(rows)

    s = {row[0]: row for row in rows}

    def v(name, col):
        return float(s[name][2 if col == 'bare' else 3])

    for end in (95, 300):
        tag = f'0-{end} s'
        lines += [f'Over {tag} of flow (writes every 0.2 s):',
                  f'  feet lowest: bare {v(f"feet lowest, {tag}", "bare"):.2f} C at {v(f"feet lowest at, {tag}", "bare"):.1f} s, '
                  f'film {v(f"feet lowest, {tag}", "film"):.2f} C at {v(f"feet lowest at, {tag}", "film"):.1f} s',
                  f'  feet at {end} s: bare {v(f"feet at {end} s", "bare"):.2f} C, film {v(f"feet at {end} s", "film"):.2f} C',
                  f'  film warmer at the feet on {v(f"writes with the film room warmer at the feet, {tag}", "film"):.0f}% of the writes, '
                  f'by {v(f"film minus bare at the feet, mean over the writes, {tag}", "film"):.2f} K on average; '
                  f'over the last quarter by {v(f"film minus bare at the feet, mean over the last quarter, {tag}", "film"):.2f} K '
                  f'({s[f"film minus bare at the feet, mean over the last quarter, {tag}"][4]})',
                  f'  glass inner face: bare {v(f"glass inner face, time mean, {tag}", "bare"):.2f} C, '
                  f'film {v(f"glass inner face, time mean, {tag}", "film"):.2f} C',
                  f'  heat through the glass: bare {v(f"heat through the glass, time mean, {tag}", "bare"):.1f} W/m, '
                  f'film {v(f"heat through the glass, time mean, {tag}", "film"):.1f} W/m; radiator '
                  f'{v(f"radiator output, time mean, {tag}", "bare"):.1f} and {v(f"radiator output, time mean, {tag}", "film"):.1f} W/m',
                  f'  bare leak: {v(f"leak in, time mean, {tag}", "bare"):.4f} g/s per m in, carrying '
                  f'{v(f"heat the leak carries out of the room, time mean, {tag}", "bare"):.1f} W/m out of the room', '']
    (res_dir / 'summary.txt').write_text('\n'.join(lines))
    print('\n'.join(lines))


if __name__ == '__main__':
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    main(sys.argv[1], sys.argv[2])
