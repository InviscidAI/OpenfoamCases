#!/usr/bin/env python3
"""results/ from the two solved runs' sections and per-step monitors.

    python3 scripts/extract_results.py <runsDir> <resultsDir> [--planes <dir>]

reads, for open and shut,

  the section planes   <runsDir>/<run>/postProcessing/clipEarly/<t>/section.vtp (or .vtp.gz), the solver's own
                       writes of the mid-depth cut (cell values, interpolate false), every 0.2 s from 0 to 100 s;
                       with --planes, <dir>/<run>/<t>/section.vtp[.gz] instead
  the monitors         <runsDir>/<run>/postProcessing/monitors/monitors.csv (system/monitors: the box means, the
                       room's extremes, the flows and the wall faces, every time step)

and writes

  <run>/ankles.csv     every 0.2 s from 0 to 100 s (the clip's 501 frames): the air at the seated person's ankles,
                       the area mean of the section's cells whose centres lie in x 1.75-2.05, y 0.05-0.15 (180 cells;
                       the mesh is one cell deep, so this is the volume mean), in C and F; and the sofa box's mean
                       from the same section, which the monitor also records (a check that the planes are the run's)
  <run>/room.csv       every 1 s from 0 to 600 s, each per-step monitor linearly interpolated to the time (the air
                       at rest at 20 C at t = 0; the rest from the first step): the sofa box, the feet box, the head,
                       under the seat, the room's mean, the air under 0.15 m, the room's coldest cell, the gap band's
                       inflow and the throat's outflow in m3/h over the room's 4.0 m width, the glass's face and the
                       largest speed in the room
  summary.csv          the comparison: the ankles at 0, 15, 30, 60 and 100 s, their lowest, when they first fall
                       0.5 K, the room's means at 100, 300 and 600 s, the flows; one row per quantity
  summary.txt          the same in words

Temperatures in C (and F for the ankles). The ankle box has no monitor: the section planes are its only source.
"""
import base64
import csv
import gzip
import re
import sys
from pathlib import Path

import numpy as np

RUNS = ('open', 'shut')
K = 273.15
ANKLES = (1.75, 0.05, 2.05, 0.15)
SOFA = (1.10, 0.05, 2.30, 1.25)
DT, END = 0.2, 100.0
WIDTH = 4.0                                    # the room's width out of the section, m


def read_vtp(path):
    """An OpenFOAM XML PolyData section with inline base64 arrays (UInt64 headers): points, polygons, cell T."""
    path = Path(path)
    text = (gzip.open(path, 'rt') if path.suffix == '.gz' else open(path)).read()
    arrays = {}
    for m in re.finditer(r"<DataArray type='(\w+)' Name='(\w+)'[^>]*>\s*([A-Za-z0-9+/=\s]*?)\s*</DataArray>", text):
        raw = base64.b64decode(''.join(m.group(3).split()))
        n = int(np.frombuffer(raw[:8], '<u8')[0])
        arrays[m.group(2)] = np.frombuffer(raw[8:8 + n], {'Float32': '<f4', 'Int32': '<i4', 'Int64': '<i8'}[m.group(1)])
    pts = arrays['Points'].astype(np.float64).reshape(-1, 3)
    off = arrays['offsets']
    conn = arrays['connectivity']
    n = np.diff(np.r_[0, off])
    if (n != 4).any():
        sys.exit(f'{path}: the section has cells that are not quadrilaterals')
    p = pts[conn.reshape(-1, 4), :2]                                       # every cell is a rectangle
    x, y = p[..., 0], p[..., 1]
    area = 0.5 * np.abs((x * np.roll(y, -1, axis=1) - y * np.roll(x, -1, axis=1)).sum(axis=1))
    return p.mean(axis=1), area, arrays['T'].astype(np.float64) - K


def plane_dirs(base):
    found = {}
    for d in Path(base).iterdir():
        try:
            t = float(d.name)
        except ValueError:
            continue
        k = round(t / DT)
        f = next((d / n for n in ('section.vtp', 'section.vtp.gz') if (d / n).exists()), None)
        if f and t <= END + 1e-9 and abs(t - k * DT) < 1e-6:
            found[k] = (t, f)
    n = round(END / DT) + 1
    if sorted(found) != list(range(n)):
        sys.exit(f'{base}: {len(found)} section writes on the {DT} s grid to {END} s, not {n}')
    return [found[k] for k in range(n)]


def inside(c, b):
    return (c[:, 0] > b[0]) & (c[:, 0] < b[2]) & (c[:, 1] > b[1]) & (c[:, 1] < b[3])


def sections(base):
    """The ankle and sofa box means of every write. A parallel run writes its section's cells in processor order and
    the t = 0 section (written by postProcess on one rank) in mesh order, so each write's cells are sorted by their
    centres and must match the first write's."""
    t, ank, sofa = [], [], []
    geo = None
    for time, f in plane_dirs(base):
        c, a, T = read_vtp(f)
        o = np.lexsort((np.round(c[:, 1], 6), np.round(c[:, 0], 6)))
        c, a, T = c[o], a[o], T[o]
        if geo is None:
            geo = (c, a, inside(c, ANKLES), inside(c, SOFA))
        elif c.shape != geo[0].shape or np.abs(c - geo[0]).max() > 1e-6:
            sys.exit(f'{f}: the cells differ from the first write\'s')
        _, a, ma, ms = geo
        t.append(time)
        ank.append((T[ma] * a[ma]).sum() / a[ma].sum())
        sofa.append((T[ms] * a[ms]).sum() / a[ms].sum())
    return np.array(t), np.array(ank), np.array(sofa), int(geo[2].sum())


def monitors(path):
    with open(path) as f:
        rows = list(csv.DictReader(f))
    m = {k: np.array([float(r[k]) for r in rows]) for k in rows[0]}
    o = np.argsort(m['time_s'], kind='stable')
    return {k: v[o] for k, v in m.items()}


AIR = {'sofa': 'sofa_K', 'feet': 'feet_K', 'head': 'head_K', 'under_seat': 'underSeat_K', 'room': 'room_volume_K',
       'below_015': 'low15_K', 'room_coldest': 'room_min_K'}


def room_table(m):
    times = np.arange(0, 601, 1.0)
    out = {'time_s': times}
    for name, col in AIR.items():
        out[name + '_C'] = np.interp(times, np.r_[0.0, m['time_s']], np.r_[20.0, m[col] - K])
    for name, col, f in [('band_in_m3h', 'band_in_m3s_per_m', 3600 * WIDTH),
                         ('throat_out_m3h', 'throat_m3s_per_m', 3600 * WIDTH),
                         ('glass_face_C', 'glass_face_K', 1), ('max_speed_m_s', 'Umax_m_s', 1)]:
        y = m[col] * f - (K if name == 'glass_face_C' else 0)
        out[name] = np.interp(times, np.r_[0.0, m['time_s']], np.r_[y[0], y])
    return out


def write_csv(path, cols, fmt='%.4f'):
    path.parent.mkdir(parents=True, exist_ok=True)
    keys = list(cols)
    with open(path, 'w') as f:
        f.write(','.join(keys) + '\n')
        for i in range(len(cols[keys[0]])):
            f.write(','.join(('%.1f' if k == 'time_s' else fmt) % cols[k][i] for k in keys) + '\n')


def main(runs_dir, out, planes):
    runs_dir, out = Path(runs_dir), Path(out)
    S, R, F = {}, {}, {}
    for run in RUNS:
        base = Path(planes) / run if planes else runs_dir / run / 'postProcessing/clipEarly'
        t, ank, sofa_plane, ncell = sections(base)
        m = monitors(runs_dir / run / 'postProcessing/monitors/monitors.csv')
        sofa_mon = np.interp(t, np.r_[0.0, m['time_s']], np.r_[20.0, m['sofa_K'] - K])
        S[run] = dict(t=t, ank=ank, sofa_plane=sofa_plane, gap=np.abs(sofa_plane - sofa_mon)[1:].max(), cells=ncell)
        write_csv(out / run / 'ankles.csv', {'time_s': t, 'ankles_C': ank, 'ankles_F': ank * 1.8 + 32,
                                             'sofa_from_section_C': sofa_plane})
        R[run] = room_table(m)
        write_csv(out / run / 'room.csv', R[run])
        w = (m['time_s'] <= END + 1e-9)
        F[run] = {k: float((m[c][w] * m['deltaT_s'][w]).sum() / m['deltaT_s'][w].sum() * 3600 * WIDTH)
                  for k, c in [('in', 'band_in_m3s_per_m'), ('back', 'band_out_m3s_per_m'),
                               ('throat', 'throat_m3s_per_m')]}

    rows = []

    def row(q, unit, a, b, note=''):
        rows.append((q, unit, a, b, note))

    for s in (0, 15, 30, 60, 100):
        k = [int(np.argmin(abs(S[r]['t'] - s))) for r in RUNS]
        row(f'ankles at {s} s', 'C', *(S[r]['ank'][i] for r, i in zip(RUNS, k)))
        row(f'ankles at {s} s', 'F', *(S[r]['ank'][i] * 1.8 + 32 for r, i in zip(RUNS, k)))
    lo = {r: int(np.argmin(S[r]['ank'])) for r in RUNS}
    row('ankles lowest, 0-100 s', 'C', *(S[r]['ank'][lo[r]] for r in RUNS))
    row('ankles lowest, 0-100 s', 'F', *(S[r]['ank'][lo[r]] * 1.8 + 32 for r in RUNS))
    row('ankles lowest at', 's', *(S[r]['t'][lo[r]] for r in RUNS))
    first = {r: S[r]['t'][np.argmax(S[r]['ank'] < 19.5)] for r in RUNS}
    row('ankles first below 19.5 C', 's', first['open'], first['shut'])
    w = {r: S[r]['t'] >= 30 - 1e-9 for r in RUNS}
    row('ankles mean over 30-100 s', 'C', *(S[r]['ank'][w[r]].mean() for r in RUNS), 'mean of the writes')
    row('shut minus open at the ankles, mean over 30-100 s', 'K', '', (S['shut']['ank'] - S['open']['ank'])[w['open']].mean())
    row('cells in the ankle box', '', S['open']['cells'], S['shut']['cells'])
    row("the section's sofa box against the sofa monitor, largest difference", 'K', S['open']['gap'], S['shut']['gap'],
        'over the writes from 0.2 s')
    for name in ('sofa', 'feet', 'room', 'below_015'):
        for s in (100, 300, 600):
            row(f'{name.replace("_", " ")} at {s} s', 'C', R['open'][name + '_C'][s], R['shut'][name + '_C'][s],
                'monitor')
    row('room coldest cell at 100 s', 'C', R['open']['room_coldest_C'][100], R['shut']['room_coldest_C'][100])
    row('gap band inflow, mean over 0-100 s', 'm3/h', F['open']['in'], F['shut']['in'], 'over the room\'s 4.0 m')
    row('gap band outflow (back out), mean over 0-100 s', 'm3/h', F['open']['back'], F['shut']['back'])
    row('throat outflow, mean over 0-100 s', 'm3/h', F['open']['throat'], F['shut']['throat'], 'imposed: 80 and 20')
    with open(out / 'summary.csv', 'w') as f:
        f.write('quantity,unit,open,shut,note\n')
        for q, u, a, b, n in rows:
            fmt = lambda v: v if isinstance(v, str) else f'{v:.4f}'
            f.write(f'"{q}",{u},{fmt(a)},{fmt(b)},{n}\n')

    def F_(v):
        return v * 1.8 + 32
    o, s_ = S['open'], S['shut']
    txt = ['The air at the seated person\'s ankles (x 1.75-2.05, y 0.05-0.15, %d cells), from the section every 0.2 s:'
           % o['cells']]
    for t in (0, 15, 30, 60, 100):
        i = int(round(t / DT))
        txt.append(f'  {t:3d} s: open {o["ank"][i]:.2f} C ({F_(o["ank"][i]):.1f} F), shut {s_["ank"][i]:.2f} C '
                   f'({F_(s_["ank"][i]):.1f} F)')
    txt.append(f'  lowest over 0-100 s: open {o["ank"][lo["open"]]:.2f} C ({F_(o["ank"][lo["open"]]):.1f} F) at '
               f'{o["t"][lo["open"]]:.1f} s, shut {s_["ank"][lo["shut"]]:.2f} C ({F_(s_["ank"][lo["shut"]]):.1f} F) '
               f'at {s_["t"][lo["shut"]]:.1f} s')
    txt.append(f'  first below 19.5 C: open at {first["open"]:.1f} s, shut at {first["shut"]:.1f} s')
    txt.append(f'  over 30-100 s shut is warmer by {(s_["ank"] - o["ank"])[w["open"]].mean():.2f} K on average')
    txt.append(f'  the section\'s sofa box matches the sofa monitor to {max(o["gap"], s_["gap"]):.4f} K')
    txt.append('')
    txt.append('The room (monitors):')
    for t in (100, 300, 600):
        txt.append(f'  {t} s: sofa box open {R["open"]["sofa_C"][t]:.2f} C, shut {R["shut"]["sofa_C"][t]:.2f} C; room '
                   f'open {R["open"]["room_C"][t]:.2f} C, shut {R["shut"]["room_C"][t]:.2f} C; under 0.15 m open '
                   f'{R["open"]["below_015_C"][t]:.2f} C, shut {R["shut"]["below_015_C"][t]:.2f} C')
    txt.append(f'  over 0-100 s: open {F["open"]["in"]:.1f} m3/h in at the gap ({F["open"]["back"]:.2f} back out) '
               f'against {F["open"]["throat"]:.1f} out at the throat; shut {F["shut"]["in"]:.1f} '
               f'({F["shut"]["back"]:.2f}) against {F["shut"]["throat"]:.1f}')
    (out / 'summary.txt').write_text('\n'.join(txt) + '\n')
    print('\n'.join(txt))


if __name__ == '__main__':
    a = sys.argv[1:]
    planes = None
    if '--planes' in a:
        i = a.index('--planes')
        planes = a[i + 1]
        del a[i:i + 2]
    if len(a) != 2:
        sys.exit(__doc__)
    main(a[0], a[1], planes)
