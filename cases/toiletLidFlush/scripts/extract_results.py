#!/usr/bin/env python3
"""The solved runs' monitors -> results/.

    python3 scripts/extract_results.py <runsDir> <outDir>

Reads <runsDir>/lidUp and <runsDir>/lidDown, postProcessing/monitors/monitors.csv (the coded monitor,
template/system/monitor97, at every 0.05 s write), and writes

  <outDir>/<run>/history.csv   every write, 6 significant figures; the monitor's columns plus out_of_flush
  <outDir>/summary.csv         both runs at 0.5, 1, 2, 3, 5, 10, 15, 20 and 25 s
  <outDir>/summary.txt         the same in words, with the jet's fitted speed

The monitor's shares (out_share, above_1_share, above_1p5_share) are of the spray released so far; out_of_flush is
out_share x released, the share of the whole flush's spray (released is 1 from 3.5 s). Per metre of the section's
depth: the fluxes are m2/s (rates) and m2 (cumulative), gross one-way, out of and into the bowl across the rim line
(y 0.381, x 0.27-0.66) and the two slots' mouths (x 0.26 and 0.71, y 0.381-0.396).
"""
import csv
import sys
from pathlib import Path

RUNS = ['lidUp', 'lidDown']
TIMES = [.5, 1, 2, 3, 5, 10, 15, 20, 25]


def g(x, n=6):
    return f'{x:.{n}g}'


def load(p):
    with open(p) as f:
        rows = [{k: float(v) for k, v in r.items()} for r in csv.DictReader(f)]
    for r in rows:
        r['out_of_flush'] = r['out_share'] * r['released']
    return rows


def at(rows, t):
    return min(rows, key=lambda r: abs(r['time_s'] - t))


def jet_speed(rows):
    # M: the time-mean over 0.5-2.0 s of the highest upward speed on the rim line (trapezoids on the writes)
    a = [r for r in rows if .5 - 1e-8 <= r['time_s'] <= 2 + 1e-8]
    s = sum(.5 * (p['max_rim_Uy_m_s'] + q['max_rim_Uy_m_s']) * (q['time_s'] - p['time_s']) for p, q in zip(a, a[1:]))
    return s / 1.5


def main():
    runs, out = Path(sys.argv[1]), Path(sys.argv[2])
    data = {}
    for run in RUNS:
        rows = load(runs / run / 'postProcessing/monitors/monitors.csv')
        data[run] = rows
        (out / run).mkdir(parents=True, exist_ok=True)
        cols = list(rows[0].keys())
        with open(out / run / 'history.csv', 'w', newline='') as f:
            w = csv.writer(f, lineterminator='\n')
            w.writerow(cols)
            for r in rows:
                w.writerow([g(r[c], 7 if c == 'time_s' else 6) for c in cols])
    keys = [('out_of_flush', 'spray out of the toilet, share of the whole flush'),
            ('above_1_share', 'spray above 1.0 m, share of that released so far'),
            ('above_1p5_share', 'spray above 1.5 m, share of that released so far'),
            ('plume_top_m', 'plume top, m (highest y with spray above 1% of the release over the bowl)'),
            ('front_max_x_m', 'farthest x past the front of the seat with spray above that level, m (-1: none)'),
            ('front_out_cum', 'air out of the front slot so far, m2 per m'),
            ('back_in_cum', 'air into the back slot so far, m2 per m'),
            ('rim_out_cum', 'air up across the rim line so far, m2 per m'),
            ('max_rim_Uy_m_s', 'highest upward speed on the rim line, m/s'),
            ('closure', 'spray in the room less spray released, share of the whole flush')]
    with open(out / 'summary.csv', 'w', newline='') as f:
        w = csv.writer(f, lineterminator='\n')
        w.writerow(['run', 'quantity'] + [g(t) + ' s' for t in TIMES])
        for run in RUNS:
            for k, _ in keys:
                w.writerow([run, k] + [g(at(data[run], t)[k], 4) for t in TIMES])
    lines = ['toiletLidFlush: the solved runs\' monitors (scripts/extract_results.py)', '']
    for k, words in keys:
        lines.append(words)
        for run in RUNS:
            lines.append(f'  {run:8s}' + ''.join(f'{g(t):>4s} s {g(at(data[run], t)[k], 4):>10s}  ' for t in TIMES))
        lines.append('')
    lines.append('the jet\'s speed, M (mean over 0.5-2.0 s of the highest upward speed on the rim line):')
    for run in RUNS:
        lines.append(f'  {run:8s} {jet_speed(data[run]):.4f} m/s')
    lines.append('largest |closure| over the run:')
    for run in RUNS:
        lines.append(f'  {run:8s} {max(abs(r["closure"]) for r in data[run]):.3g}')
    lines.append('')
    (out / 'summary.txt').write_text('\n'.join(lines))
    print('\n'.join(lines))


if __name__ == '__main__':
    main()
