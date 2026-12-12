"""Both runs' monitors and sections -> results/: <run>/history.csv, summary.csv and summary.txt.

    python3 scripts/extract_results.py runs results

Reads runs/<run>/postProcessing/monitors/monitors.csv and fit.csv (the run's own monitor, src/ovenTools) and the
section at every write, runs/<run>/postProcessing/clipPlane/<t>/section.vtp or section.vtp.gz (the plane through
the one-cell-deep mesh, which carries every cell's T), for the share of each oven's air near its dial. NumPy only.

Units: heat in W per metre of the section's width, positive into the skin; gross flows in m2/s per metre of width,
each direction summed separately along the line; shares of the section's air area.

The monitor's ring_heat_W_per_m column is left out: it read the ring's heat from the energy matrix's residual,
which in a parallel run already includes the coupling across the processor boundary, and then added the
neighbours' part again, so its value depends on the decomposition. It must not be used (README).
"""
import csv
import gzip
import re
import sys
from multiprocessing import Pool
from pathlib import Path

import numpy as np

DIAL_F = {'fan': 325.0, 'still': 350.0}
WALL_K = {'fan': 435.93, 'still': 449.82}
COLUMNS = [
    # history column, monitor column
    ('heat_skinUpper_W_per_m', 'heat_skinUpper_W_per_m'),
    ('heat_skinLower_W_per_m', 'heat_skinLower_W_per_m'),
    ('speed_near_skin_m_s', 'speed_near_skin_m_s'),
    ('speed_mean_m_s', 'speed_mean_m_s'),
    ('exit_highest_speed_m_s', 'exit_highest_speed_m_s'),
    ('exit_top_out_of_channel_m2_s', 'exit_top_out_m2_s'),
    ('exit_top_into_channel_m2_s', 'exit_top_in_m2_s'),
    ('exit_bottom_out_of_channel_m2_s', 'exit_bottom_out_m2_s'),
    ('exit_bottom_into_channel_m2_s', 'exit_bottom_in_m2_s'),
    ('intake_into_channel_m2_s', 'intake_out_m2_s'),
    ('intake_out_of_channel_m2_s', 'intake_in_m2_s'),
    ('over_breast_toward_door_m2_s', 'above_breast_out_m2_s'),
    ('over_breast_toward_back_m2_s', 'above_breast_in_m2_s'),
    ('bird_to_pan_toward_door_m2_s', 'bird_to_pan_out_m2_s'),
    ('bird_to_pan_toward_back_m2_s', 'bird_to_pan_in_m2_s'),
    ('under_pan_toward_door_m2_s', 'under_pan_out_m2_s'),
    ('under_pan_toward_back_m2_s', 'under_pan_in_m2_s'),
    ('T_mean_K', 'T_mean_K'),
    ('T_std_K', 'T_std_K'),
    ('T_p05_K', 'T_p05_K'),
    ('T_above_y040_K', 'T_above_040_K'),
    ('T_below_y010_K', 'T_below_010_K'),
    ('T_pan_mean_K', 'T_pan_mean_K'),
    ('T_pan_min_K', 'T_pan_min_K'),
    ('share_more_than_10K_below_wall', 'volume_deficit_gt10_share'),
    ('share_more_than_30K_below_wall', 'volume_deficit_gt30_share'),
]
SHOW = [0, 0.5, 1, 2, 3, 6, 10, 30, 60, 90, 120]


def to_F(K):
    return (K - 273.15) * 9 / 5 + 32


def array(text, name):
    m = re.search(r"<DataArray[^>]*Name='%s'[^>]*>(.*?)</DataArray>" % name, text, re.S)
    return np.array(m[1].split(), dtype=np.float64)


def section(path):
    """Area-weighted shares of the section's air within 10 F of the dial and more than 50 F below it."""
    run, t, f = path
    text = (gzip.open(f, 'rt') if f.suffix == '.gz' else open(f)).read()
    xyz = array(text, 'Points').reshape(-1, 3)
    conn = array(text, 'connectivity').astype(int)
    offs = array(text, 'offsets').astype(int)
    T = array(text, 'T')
    starts = np.r_[0, offs[:-1]]
    nxt = np.arange(1, len(conn) + 1)
    nxt[offs - 1] = starts                                  # each polygon's last vertex wraps to its first
    x, y = xyz[conn, 0], xyz[conn, 1]
    area = np.abs(np.add.reduceat(x * y[nxt] - y * x[nxt], starts)) / 2
    dev = to_F(T) - DIAL_F[run]
    return run, t, (area * (dev > -10)).sum() / area.sum(), (area * (dev < -50)).sum() / area.sum(), len(T)


def mean(t, y, lo, hi):
    m = (t >= lo - 1e-9) & (t <= hi + 1e-9)
    return np.trapezoid(y[m], t[m]) / (hi - lo)


def main(runs, out):
    hist = {}
    jobs = []
    for run in ('fan', 'still'):
        rows = list(csv.DictReader(open(runs / run / 'postProcessing/monitors/monitors.csv')))
        h = {'time_s': np.array([float(r['time_s']) for r in rows])}
        for col, src in COLUMNS:
            h[col] = np.array([float(r[src]) for r in rows])
        h['heat_skin_W_per_m'] = h['heat_skinUpper_W_per_m'] + h['heat_skinLower_W_per_m']
        hist[run] = h
        for d in (runs / run / 'postProcessing/clipPlane').iterdir():
            f = d / 'section.vtp'
            jobs.append((run, float(d.name), f if f.exists() else d / 'section.vtp.gz'))
    with Pool(4) as pool:
        planes = pool.map(section, jobs, chunksize=8)
    for run, h in hist.items():
        got = {t: (a, b, n) for r, t, a, b, n in planes if r == run}
        if not all(np.isclose(t, list(got)).any() for t in h['time_s']):
            raise SystemExit(f'{run}: a monitor write has no section')
        if len(set(n for a, b, n in got.values())) != 1:
            raise SystemExit(f'{run}: the sections do not all have the same cells')
        key = {round(t, 6): v for t, v in got.items()}
        h['share_within_10F_of_dial'] = np.array([key[round(t, 6)][0] for t in h['time_s']])
        h['share_over_50F_below_dial'] = np.array([key[round(t, 6)][1] for t in h['time_s']])
        fit = np.loadtxt(runs / run / 'postProcessing/monitors/fit.csv', delimiter=',', skiprows=1, ndmin=2)
        h['_M'] = np.trapezoid(fit[:, 1], fit[:, 0]) / (fit[-1, 0] - fit[0, 0])

    names = (['time_s', 'heat_skinUpper_W_per_m', 'heat_skinLower_W_per_m', 'heat_skin_W_per_m']
             + [c for c, _ in COLUMNS[2:]] + ['share_within_10F_of_dial', 'share_over_50F_below_dial'])
    for run, h in hist.items():
        (out / run).mkdir(parents=True, exist_ok=True)
        with open(out / run / 'history.csv', 'w', newline='') as f:
            w = csv.writer(f, lineterminator='\n')
            w.writerow(names)
            for i in range(len(h['time_s'])):
                w.writerow(['%g' % h['time_s'][i]] + ['%.10g' % h[n][i] for n in names[1:]])

    def at(run, n, t):
        h = hist[run]
        return h[n][np.argmin(abs(h['time_s'] - t))]

    def span(run, n, lo):
        h = hist[run]
        y = h[n][h['time_s'] >= lo - 1e-9]
        return y.min(), y.max()

    rows = []   # (quantity, unit, fan, still)
    rows.append(('dial', 'F', DIAL_F['fan'], DIAL_F['still']))
    rows.append(('walls, door, fan cover and the air at t = 0', 'K', WALL_K['fan'], WALL_K['still']))
    for t in SHOW:
        rows.append((f'air within 10 F of its dial at {t:g} s', '%',
                     100 * at('fan', 'share_within_10F_of_dial', t), 100 * at('still', 'share_within_10F_of_dial', t)))
    lo = {r: span(r, 'share_within_10F_of_dial', 3) for r in hist}
    rows.append(('air within 10 F of its dial, lowest from 3 s on', '%', 100 * lo['fan'][0], 100 * lo['still'][0]))
    rows.append(('air within 10 F of its dial, highest from 3 s on', '%', 100 * lo['fan'][1], 100 * lo['still'][1]))
    for t in SHOW:
        rows.append((f'air more than 50 F below its dial at {t:g} s', '%',
                     100 * at('fan', 'share_over_50F_below_dial', t), 100 * at('still', 'share_over_50F_below_dial', t)))
    hi = {r: span(r, 'share_over_50F_below_dial', 10) for r in hist}
    rows.append(('air more than 50 F below its dial, lowest from 10 s on', '%', 100 * hi['fan'][0], 100 * hi['still'][0]))
    rows.append(('air more than 50 F below its dial, highest from 10 s on', '%', 100 * hi['fan'][1], 100 * hi['still'][1]))

    def both(n, lo, hi_, f=lambda v: v):
        return [f(mean(hist[r]['time_s'], hist[r][n], lo, hi_)) for r in ('fan', 'still')]

    rows.append(('air in the pan, mean over 60-120 s', 'F', *both('T_pan_mean_K', 60, 120, to_F)))
    rows.append(('coldest air in the pan, mean over 60-120 s', 'F', *both('T_pan_min_K', 60, 120, to_F)))
    rows.append(('air in the oven, mean over 60-120 s', 'F', *both('T_mean_K', 60, 120, to_F)))
    rows.append(('air above y = 0.40 m, mean over 60-120 s', 'F', *both('T_above_y040_K', 60, 120, to_F)))
    rows.append(('air below y = 0.10 m, mean over 60-120 s', 'F', *both('T_below_y010_K', 60, 120, to_F)))
    for line, name in (('bird_to_pan', 'between bird and pan (x = 0.264, y 0.120-0.140)'),
                       ('over_breast', 'over the breast (x = 0.264, y 0.330-0.490)'),
                       ('under_pan', 'under the pan (x = 0.264, y 0-0.117)')):
        door = both(f'{line}_toward_door_m2_s', 60, 120)
        back = both(f'{line}_toward_back_m2_s', 60, 120)
        rows.append((f'gross flow {name} toward the door, mean over 60-120 s', 'm2/s per m', *door))
        rows.append((f'gross flow {name} toward the back, mean over 60-120 s', 'm2/s per m', *back))
        rows.append((f'gross flow {name}, both ways, mean over 60-120 s', 'm2/s per m',
                     door[0] + back[0], door[1] + back[1]))
    rows.append(('mean air speed within 20 mm of the skin, mean over 60-120 s', 'm/s', *both('speed_near_skin_m_s', 60, 120)))
    rows.append(('mean air speed in the oven, mean over 60-120 s', 'm/s', *both('speed_mean_m_s', 60, 120)))
    rows.append(('highest speed on the channel exit lines, mean over 60-120 s', 'm/s', *both('exit_highest_speed_m_s', 60, 120)))
    rows.append(('highest speed on the channel exit lines, mean over 2-3 s (the fan fit\'s M)', 'm/s',
                 hist['fan']['_M'], hist['still']['_M']))
    for n, label in (('heat_skinUpper_W_per_m', 'above the pan rim'), ('heat_skinLower_W_per_m', 'below the pan rim'),
                     ('heat_skin_W_per_m', 'all of it')):
        rows.append((f'convective heat into the skin, {label}, mean over 90-120 s', 'W/m', *both(n, 90, 120)))
    rows.append(('convective heat into the skin, all of it, at 120 s', 'W/m',
                 at('fan', 'heat_skin_W_per_m', 120), at('still', 'heat_skin_W_per_m', 120)))

    with open(out / 'summary.csv', 'w', newline='') as f:
        w = csv.writer(f, lineterminator='\n')
        w.writerow(['quantity', 'unit', 'fan', 'still'])
        for q, u, a, b in rows:
            w.writerow([q, u, '%.6g' % a, '%.6g' % b])

    get = {q: (a, b) for q, u, a, b in rows}
    gap = get['gross flow between bird and pan (x = 0.264, y 0.120-0.140), both ways, mean over 60-120 s']
    heat = get['convective heat into the skin, all of it, mean over 90-120 s']
    pan = get['air in the pan, mean over 60-120 s']
    lines = [
        'Fan on at 325 F against fan off at 350 F, a fridge-cold turkey (skin held at 40 F), 0-120 s from the door',
        'shutting; a vertical 2-D section, per metre of width. From scripts/extract_results.py.',
        '',
        f'{"fan":>12s}{"still":>12s}',
    ]
    for q, u, a, b in rows:
        lines.append(f'{a:12.5g}{b:12.5g}  {q} ({u})')
    lines += [
        '',
        f'From 3 s on, {100 * lo["fan"][0]:.1f}-{100 * lo["fan"][1]:.1f}% of the fan oven\'s air is within 10 F of '
        f'its dial, against {100 * lo["still"][0]:.1f}-{100 * lo["still"][1]:.1f}% of the still oven\'s.',
        f'The air in the pan averages {pan[0]:.1f} F with the fan and {pan[1]:.1f} F without it (60-120 s).',
        f'Gross flow through the gap between bird and pan: {gap[0]:.3g} against {gap[1]:.3g} m2/s per m, '
        f'{gap[0] / gap[1]:.1f} times (60-120 s).',
        f'Convective heat into the skin: {heat[0]:.1f} against {heat[1]:.1f} W/m, {heat[0] / heat[1]:.2f} times '
        '(90-120 s); radiation is not solved (README).',
    ]
    (out / 'summary.txt').write_text('\n'.join(lines) + '\n')
    print('\n'.join(lines[-4:]))


if __name__ == '__main__':
    main(Path(sys.argv[1]), Path(sys.argv[2]))
