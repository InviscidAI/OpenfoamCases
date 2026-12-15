#!/usr/bin/env python3
"""results/ from the three solved runs' per-step monitors, checked against their section planes.

    python3 scripts/extract_results.py <runsDir> <resultsDir> [--no-planes]

reads, for fan_off, fan_on and fan_reversed,

  the monitor          <runsDir>/<run>/results/monitors.csv (controlDict's monitor102, every time step: the box
                       means of C, the room's mean, the purifier's intake, its flows, the fan plane's gross fluxes,
                       the haze budget, the largest speed and C's extremes)
  the section planes   <runsDir>/<run>/postProcessing/rzEarly/<t>/rz.vtp[.gz] to 60 s and rzLate/<t>/rz.vtp[.gz]
                       after, the solver's own writes of the plane y = 0 through the wedge (one polygon per cell, cell
                       values, interpolate false), used every 2 s; --no-planes skips them

and writes

  <run>/history.csv    every 2 s from 0 to 1200 s (the clip's 601 frames): each monitor linearly interpolated to the
                       time (t = 0 is the starting state: C = 1, the air at rest), in % of the starting haze: the
                       seated head on the sofa (the clip's number), the standing head, the sofa's feet, the 0.2 m under
                       the ceiling, the room's mean, the air the purifier draws in, and a perfectly mixed room with the
                       same purifier; the sofa's mean speed, the purifier's flow, the gross flow down and up through the
                       plane z = 2.21 m inside r 0.76 m (the fan's annulus and hub), the largest speed in the room, and
                       the sofa's mean from the plane at that write (blank without planes)
  summary.csv          the comparison, one row per quantity
  summary.txt          the same in words

The boxes are rings round the axis (r, z in m): the seated head r 2.53-2.93, z 0.95-1.25; the standing head r 1.2-1.6,
z 1.45-1.75; the sofa's feet r 2.53-2.93, z 0-0.30; under the ceiling z > 2.2384. Each is the volume mean over the cells
whose centres lie in it. From the plane, the same cells are taken by their centres and weighted by area x r (the
wedge's volume); the plane's values are single precision.
"""
import base64
import csv
import gzip
import math
import re
import sys
from pathlib import Path

import numpy as np

RUNS = ('fan_off', 'fan_on', 'fan_reversed')
NAMES = {'fan_off': 'fan off', 'fan_on': 'fan blowing down', 'fan_reversed': 'fan reversed, blowing up'}
SOFA = (2.53, 0.95, 2.93, 1.25)
DT, END = 2.0, 1200.0
Q = 0.11043570170880002                 # the purifier's CADR, 234 cfm (scripts/design.json)
PCT = ['sofa', 'standing_head', 'sofa_feet', 'under_ceiling', 'room_C', 'intake_C', 'mixed_C']
OTHER = ['sofa_speed_ms', 'intake_Q_m3s', 'fan_down_m3s', 'fan_up_m3s', 'Umax_ms']
COLUMNS = ['time_s', 'sofa_pct', 'standing_head_pct', 'sofa_feet_pct', 'under_ceiling_pct', 'room_pct',
           'purifier_intake_pct', 'perfectly_mixed_pct', 'sofa_speed_m_s', 'purifier_m3s', 'fan_plane_down_m3s',
           'fan_plane_up_m3s', 'max_speed_m_s', 'plane_sofa_pct']


def read_monitor(path):
    with open(path) as f:
        rows = list(csv.DictReader(f))
    m = {k: np.array([float(r[k]) for r in rows]) for k in rows[0]}
    t, keep = np.unique(m['time_s'], return_index=True)
    return {k: v[keep] for k, v in m.items()}


def read_vtp(path):
    """An OpenFOAM XML PolyData plane with inline base64 arrays (UInt64 headers): polygon centres (r, z), areas, C."""
    path = Path(path)
    text = (gzip.open(path, 'rt') if path.suffix == '.gz' else open(path)).read()
    a = {}
    for m in re.finditer(r"<DataArray type='(\w+)' Name='(\w+)'[^>]*>\s*([A-Za-z0-9+/=\s]*?)\s*</DataArray>", text):
        raw = base64.b64decode(''.join(m.group(3).split()))
        n = int(np.frombuffer(raw[:8], '<u8')[0])
        a[m.group(2)] = np.frombuffer(raw[8:8 + n], {'Float32': '<f4', 'Int32': '<i4', 'Int64': '<i8'}[m.group(1)])
    pts = a['Points'].astype(np.float64).reshape(-1, 3)[:, [0, 2]]
    off = a['offsets'].astype(np.int64)
    start = np.r_[0, off[:-1]]
    n = off - start
    area, cx, cz = np.zeros(len(off)), np.zeros(len(off)), np.zeros(len(off))
    for k in np.unique(n):                                           # triangles on the axis, quadrilaterals elsewhere
        sel = np.where(n == k)[0]
        p = pts[a['connectivity'][start[sel, None] + np.arange(k)]]
        x, y = p[..., 0], p[..., 1]
        cr = x * np.roll(y, -1, axis=1) - np.roll(x, -1, axis=1) * y
        A = 0.5 * cr.sum(axis=1)
        area[sel] = np.abs(A)
        cx[sel] = ((x + np.roll(x, -1, axis=1)) * cr).sum(axis=1) / (6 * A)
        cz[sel] = ((y + np.roll(y, -1, axis=1)) * cr).sum(axis=1) / (6 * A)
    return cx, cz, area, a['C'].astype(np.float64)


def plane_files(pp):
    found = {}
    for sub, lo, hi in (('rzEarly', 0.0, 60.0), ('rzLate', 60.0 + 1e-6, END)):
        if not (pp / sub).is_dir():
            continue
        for d in (pp / sub).iterdir():
            try:
                t = float(d.name)
            except ValueError:
                continue
            k = round(t / DT)
            f = next((d / n for n in ('rz.vtp', 'rz.vtp.gz') if (d / n).exists()), None)
            if f and lo - 1e-9 <= t <= hi + 1e-9 and abs(t - k * DT) < 1e-6:
                found.setdefault(k, f)
    return found


def main(runs_dir, out, planes=True):
    runs_dir, out = Path(runs_dir), Path(out)
    t = np.round(np.arange(0, END + DT / 2, DT), 9)
    mon, hist = {}, {}
    for run in RUNS:
        m = read_monitor(runs_dir / run / 'results/monitors.csv')
        if m['time_s'][-1] < END - 1e-6:
            sys.exit(f'{run}: the monitor ends at {m["time_s"][-1]} s, before {END}')
        mon[run] = m
        tm = np.r_[0.0, m['time_s']]
        h = {'time_s': t}
        for k, c in zip(PCT, COLUMNS[1:8]):
            h[c] = 100 * np.interp(t, tm, np.r_[1.0, m[k]])
        for k, c in zip(OTHER, COLUMNS[8:13]):
            h[c] = np.interp(t, tm, np.r_[0.0, m[k]])
        h['plane_sofa_pct'] = np.full(len(t), np.nan)
        if planes:
            found = plane_files(runs_dir / run / 'postProcessing')
            if len(found) != len(t):
                sys.exit(f'{run}: {len(found)} plane writes on the 2 s grid from 0 to {END:g} s, not {len(t)}')
            for i in range(len(t)):
                cx, cz, area, C = read_vtp(found[i])
                box = (cx > SOFA[0]) & (cx < SOFA[2]) & (cz > SOFA[1]) & (cz < SOFA[3])
                w = area[box] * cx[box]
                h['plane_sofa_pct'][i] = 100 * (C[box] * w).sum() / w.sum()
        hist[run] = h
        (out / run).mkdir(parents=True, exist_ok=True)
        with open(out / run / 'history.csv', 'w', newline='') as f:
            wr = csv.writer(f, lineterminator='\n')
            wr.writerow(COLUMNS)
            for i in range(len(t)):
                wr.writerow([f'{t[i]:g}'] + ['' if math.isnan(h[c][i]) else f'{h[c][i]:.4f}' for c in COLUMNS[1:]])

    rows, words = [], []

    def row(q, unit, vals, note=''):
        rows.append([q, unit] + [v if isinstance(v, str) else f'{v:.4f}' for v in vals] + [note])

    at = lambda run, c, s: float(np.interp(s, t, hist[run][c]))  # noqa: E731
    for s in (0, 30, 60, 120, 300, 600, 900, 1200):
        row(f'haze at the seated head (sofa) at {s} s', '% of start', [at(r, 'sofa_pct', s) for r in RUNS])
    for s in (60, 300, 600, 1200):
        row(f'haze, room mean at {s} s', '% of start', [at(r, 'room_pct', s) for r in RUNS])
    for s in (300, 600, 1200):
        row(f'haze, perfectly mixed room at {s} s', '% of start', [at(r, 'perfectly_mixed_pct', s) for r in RUNS],
            'exp(-t / 744.34 s), the same purifier in 82.2 m3')
    for s in (600, 1200):
        row(f'haze at the standing head at {s} s', '% of start', [at(r, 'standing_head_pct', s) for r in RUNS])
        row(f"haze at the sofa's feet at {s} s", '% of start', [at(r, 'sofa_feet_pct', s) for r in RUNS])
        row(f'haze in the air the purifier draws in at {s} s', '% of start',
            [at(r, 'purifier_intake_pct', s) for r in RUNS])
    first = []
    for r in RUNS:
        m = mon[r]
        first.append(float(m['time_s'][np.argmax(m['sofa'] < 0.99)]))
    row('sofa haze first below 99%', 's', first, 'every step')
    deliv, closure = [], []
    for r in RUNS:
        m = mon[r]
        s = m['time_s'] >= 60
        deliv.append(100 * np.trapezoid(m['removal_m3s'][s], m['time_s'][s])
                     / np.trapezoid(Q * m['room_C'][s], m['time_s'][s]))
        removed = m['removed_integral_m3'][-1] - m['removed_integral_m3'][0]
        closure.append(100 * (m['total_C_m3'][-1] - m['total_C_m3'][0] + removed) / removed)
    row("the purifier's delivered share of its rating, 60-1200 s", '%', deliv,
        'haze it removes / (CADR x room mean), integrated over time')
    row('haze budget closure, first step to 1200 s', '% of removed', closure,
        'change in the room plus removed, every step')
    for s in (600, 1200):
        row(f'purifier flow at {s} s', 'm3/s', [at(r, 'purifier_m3s', s) for r in RUNS])
        row(f'gross flow down through the fan plane at {s} s', 'm3/s', [at(r, 'fan_plane_down_m3s', s) for r in RUNS],
            'z = 2.21 m, r < 0.76 m')
        row(f'gross flow up through the fan plane at {s} s', 'm3/s', [at(r, 'fan_plane_up_m3s', s) for r in RUNS])
        row(f"the sofa's mean air speed at {s} s", 'm/s', [at(r, 'sofa_speed_m_s', s) for r in RUNS])
    row('largest speed in the room, 0-1200 s', 'm/s', [mon[r]['Umax_ms'].max() for r in RUNS], 'every step')
    row('largest speed in the room after 10 s', 'm/s', [mon[r]['Umax_ms'][mon[r]['time_s'] > 10].max() for r in RUNS])
    row('C lowest, 0-1200 s', '-', [f'{mon[r]["Cmin"].min():.3g}' for r in RUNS])
    row('C highest, 0-1200 s', '-', [f'{mon[r]["Cmax"].max():.9f}' for r in RUNS])
    if planes:
        row('sofa: plane against monitor, largest difference', 'points',
            [np.abs(hist[r]['plane_sofa_pct'] - hist[r]['sofa_pct']).max() for r in RUNS], 'every 2 s write')

    # the clip's window by the rule fixed before the solve: an end W (300-1200 s in 30 s steps) passes when at least
    # one run's sofa haze is still falling over the last 30 s before W and spans 10 points or more over 0.75 W to W
    passing = []
    for W in range(300, int(END) + 1, 30):
        ok = False
        for r in RUNS:
            tt, s = np.r_[0.0, mon[r]['time_s']], 100 * np.r_[1.0, mon[r]['sofa']]
            k = (tt >= 0.75 * W) & (tt <= W)
            ok |= bool(np.interp(W, tt, s) < np.interp(W - 30, tt, s) and s[k].max() - s[k].min() >= 10)
        if ok:
            passing.append(W)
    row('clip window ends that pass the rule', 's', [f'{passing[0]}-{passing[-1]}' if passing else 'none'] * 3,
        'every 30 s step in the range passes' if passing == list(range(passing[0], passing[-1] + 1, 30)) else '')
    with open(out / 'summary.csv', 'w', newline='') as f:
        wr = csv.writer(f, lineterminator='\n')
        wr.writerow(['quantity', 'unit'] + list(RUNS) + ['note'])
        wr.writerows(rows)

    def line(c, s, fmt='{:.1f}'):
        return ', '.join(f'{NAMES[r]} {fmt.format(at(r, c, s))}' for r in RUNS)
    words.append('Haze left at the seated head on the sofa (r 2.53-2.93 m, z 0.95-1.25 m), % of the starting haze:')
    for s in (60, 300, 600, 900, 1200):
        room = ' / '.join(f'{at(r, "room_pct", s):.1f}' for r in RUNS)
        words.append(f'  {s:5d} s: {line("sofa_pct", s)}; room mean {room}; '
                     f'perfectly mixed {at("fan_off", "perfectly_mixed_pct", s):.1f}')
    for a, b in (('fan_on', 'fan_off'), ('fan_reversed', 'fan_off'), ('fan_reversed', 'fan_on')):
        d = hist[a]['sofa_pct'] - hist[b]['sofa_pct']
        words.append(f'  {NAMES[a]} minus {NAMES[b]} at the sofa: from {d.min():+.1f} points ({t[d.argmin()]:g} s) '
                     f'to {d.max():+.1f} ({t[d.argmax()]:g} s), {d[-1]:+.1f} at 1200 s')
    words.append("The purifier's delivered share of its rating over 60-1200 s: "
                 + ', '.join(f'{NAMES[r]} {v:.1f}%' for r, v in zip(RUNS, deliv)))
    words.append('Gross flow through the fan plane at 1200 s (m3/s): '
                 + ', '.join(f'{NAMES[r]} {at(r, "fan_plane_down_m3s", 1200):.3f} down and '
                             f'{at(r, "fan_plane_up_m3s", 1200):.3f} up' for r in RUNS))
    words.append("The sofa's mean air speed at 1200 s (m/s): " + line('sofa_speed_m_s', 1200, '{:.2f}'))
    words.append('Haze budget closure over the run (% of the haze removed): '
                 + ', '.join(f'{NAMES[r]} {v:+.4f}' for r, v in zip(RUNS, closure)))
    if planes:
        words.append('The planes\' sofa ring matches the monitor to '
                     + ', '.join(f'{np.abs(hist[r]["plane_sofa_pct"] - hist[r]["sofa_pct"]).max():.1e}' for r in RUNS)
                     + ' points at every 2 s write')
    words.append(f'Clip window ends passing the rule: {passing[0]}-{passing[-1]} s; the clip runs 0-{passing[-1]} s'
                 if passing else 'No clip window end passes the rule')
    (out / 'summary.txt').write_text('\n'.join(words) + '\n')
    print('\n'.join(words))


if __name__ == '__main__':
    a = [x for x in sys.argv[1:] if not x.startswith('--')]
    if len(a) != 2 or set(x for x in sys.argv[1:] if x.startswith('--')) - {'--no-planes'}:
        sys.exit(__doc__)
    main(a[0], a[1], '--no-planes' not in sys.argv)
