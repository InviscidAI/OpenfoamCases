#!/usr/bin/env python3
"""Tables from the two runs' monitors.

    extract_results.py <runs dir> <results dir>

Reads <runs dir>/<run>/postProcessing/monitors/raw.csv (the coded monitor in system/functions) and
<runs dir>/<run>/mesh_info.json for upright and chest, and writes <results dir>/<run>/history.csv and
<results dir>/summary.csv and summary.txt. Every flux and area is per metre of the section's width.

cold_left is the monitor's: the integral of (294.15 K - T) over the cabinet's air, divided by 39 K times the
cabinet's air area, so 1 at t = 0. The cumulative fluxes are trapezoidal integrals of the monitor's rates from
t = 0, when the door and lid are shut and the air is at rest (rate 0), so a run whose monitor starts at 0.05 s
is integrated from a zero rate at 0.
"""
import csv
import json
import sys
from pathlib import Path

import numpy as np

RAW = ['time_s', 'cold_left', 'out_rate_m2_s', 'in_rate_m2_s', 'fz_cabinet_m2', 'fz_kitchen_m2', 'fz_total_m2',
       'fz_mass_total_kg_per_m', 'liner_food_heat_W_per_m', 'floor_pool_length_m', 'below_sill_reach_m',
       'full_mask_max_slip_m_s', 'clock_wall_s']
RUNS = ['upright', 'chest']
TIMES = [0.5, 1, 2, 3, 5, 10, 15, 20, 25]


def read(run_dir):
    rows = {}
    for line in (run_dir / 'postProcessing/monitors/raw.csv').read_text().splitlines():
        if line.strip():
            values = [float(v) for v in line.split(',')]
            rows[values[0]] = values  # a restart's repeated time: the last row counts
    data = np.array([rows[t] for t in sorted(rows)])
    return {name: data[:, i] for i, name in enumerate(RAW)}


def cumulative(t, rate):
    if t[0] > 0:
        t, rate = np.r_[0, t], np.r_[0, rate]
        return np.cumsum(0.5 * (rate[1:] + rate[:-1]) * np.diff(t))
    return np.r_[0, np.cumsum(0.5 * (rate[1:] + rate[:-1]) * np.diff(t))]


def history(run_dir):
    m = read(run_dir)
    area = json.loads((run_dir / 'mesh_info.json').read_text())['cabinet_air_area_m2']
    t = m['time_s']
    out_cum = cumulative(t, m['out_rate_m2_s'])
    in_cum = cumulative(t, m['in_rate_m2_s'])
    h = {
        'time_s': t,
        'cold_left_percent': 100 * m['cold_left'],
        'own_air_inside_percent': 100 * m['fz_cabinet_m2'] / area,
        'out_rate_m2_s': m['out_rate_m2_s'],
        'in_rate_m2_s': m['in_rate_m2_s'],
        'out_cumulative_m2': out_cum,
        'in_cumulative_m2': in_cum,
        'out_cumulative_cabinet_areas': out_cum / area,
        'in_cumulative_cabinet_areas': in_cum / area,
        'liner_food_heat_W_per_m': m['liner_food_heat_W_per_m'],
        'liner_food_heat_cumulative_J_per_m': cumulative(t, m['liner_food_heat_W_per_m']),
        'floor_pool_length_m': m['floor_pool_length_m'],
        'tracer_mass_kg_per_m': m['fz_mass_total_kg_per_m'],
        'leaf_or_lid_max_slip_m_s': m['full_mask_max_slip_m_s'],
    }
    return h, area


def write_csv(path, columns):
    path.parent.mkdir(parents=True, exist_ok=True)
    names = list(columns)
    with path.open('w', newline='') as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(names)
        for i in range(len(columns[names[0]])):
            w.writerow([f'{columns[n][i]:.10g}' for n in names])


def at(h, name, time):
    i = np.flatnonzero(np.isclose(h['time_s'], time, atol=1e-6))
    return h[name][i[-1]] if len(i) else None


def main(runs, results):
    hs = {}
    for run in RUNS:
        hs[run], area = history(runs / run)
        write_csv(results / run / 'history.csv', hs[run])
    quantities = [('cold_left_percent', 'cold left inside, %', '{:.1f}'),
                  ('own_air_inside_percent', "freezer's own air still inside (tracer), %", '{:.1f}'),
                  ('out_cumulative_cabinet_areas', 'gross flow out of the opening so far, cabinet volumes', '{:.2f}'),
                  ('floor_pool_length_m', 'cold pool on the floor (air below 15 C within 0.1 m), m', '{:.2f}')]
    with (results / 'summary.csv').open('w', newline='') as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(['run', 'quantity'] + [f'{t:g} s' for t in TIMES])
        for run in RUNS:
            for name, _, fmt in quantities:
                w.writerow([run, name] + ['' if (v := at(hs[run], name, t)) is None else fmt.format(v) for t in TIMES])
    lines = ['Upright freezer door vs chest freezer lid, opened at t = 0 (2-D section, per metre of width).',
             'The upright is solved 0-25 s (its door shuts 20.39-21 s), the chest 0-20 s (its lid open from 1 s on).',
             '']
    for name, label, fmt in quantities:
        lines.append(label)
        lines.append('  time, s   ' + ''.join(f'{t:>8g}' for t in TIMES))
        for run in RUNS:
            cells = ''.join(f'{"-" if (v := at(hs[run], name, t)) is None else fmt.format(v):>8}' for t in TIMES)
            lines.append(f'  {run:<9} ' + cells)
        lines.append('')
    for run in RUNS:
        h = hs[run]
        mass = h['tracer_mass_kg_per_m']
        lines.append(f'{run}: the tracer\'s mass ends {100 * (mass[-1] - mass[0]) / mass[0]:+.3f}% from its first record '
                     f'(at most {100 * np.abs(mass - mass[0]).max() / mass[0]:.3f}% away); cold left ranges '
                     f'{h["cold_left_percent"].min():.2f}-{h["cold_left_percent"].max():.2f}%')
    (results / 'summary.txt').write_text('\n'.join(lines) + '\n')
    print('\n'.join(lines))


if __name__ == '__main__':
    if len(sys.argv) != 3:
        sys.exit('usage: extract_results.py <runs dir> <results dir>')
    main(Path(sys.argv[1]), Path(sys.argv[2]))
