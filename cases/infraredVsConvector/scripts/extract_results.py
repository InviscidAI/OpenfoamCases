#!/usr/bin/env python3
"""Read both solved runs' every-step monitor and t = 0 section and write results/.

    python3 scripts/extract_results.py runs results

Needs runs/<run>/postProcessing/monitor105/monitor.csv (one row per time step, from the coded monitor in
system/controlDict) and runs/<run>/postProcessing/clip/0/section.vtp[.gz] (the t = 0 section, written by Allrun's
postProcess before the solve: the monitor's first row is the first step, not t = 0).

The number is the seated person's operative temperature N: in each of three boxes x 2.3-2.5 m, 0.1 m tall, centred
on y = 0.1, 0.6 and 1.1 m (ISO 7726's seated heights), the volume mean of the air temperature T and of the mean
radiant temperature (G / 4 sigma)^(1/4), formed cell by cell; each box's operative temperature is the mean of the
two (ASHRAE 55's simple form), and N weights the boxes 1:2:1 (ISO 7726, class S). The monitor sums V, V T and
V T_mrt for each box every step; the section gives T and G cell by cell at t = 0.

Writes, for each run, results/<run>/history.csv every 1.5 s from 0 to 900 s (the clip's 601 frames: N, its 5 s
running mean, the air and radiant temperatures at the seat, the room's mean air temperature and the extremes), and
results/summary.csv and summary.txt (N at 0, 300, 600 and 900 s, when the convector first overtakes, the heat
budget's closure, the radiant share at the seat). Python 3 with NumPy; nothing else.
"""
import base64
import csv
import gzip
import re
import sys
from pathlib import Path

import numpy as np

SIGMA = 5.670374419e-8
BOXES = (0.1, 0.6, 1.1); WEIGHTS = (1, 2, 1)
P_PER_M = 1000 / 3.6
WALLS = {'convector': ['glass', 'outsideWall', 'floor', 'ceiling', 'innerWall', 'convFront', 'convCasing'],
         'panel': ['glass', 'outsideWall', 'floor', 'ceiling', 'innerWall', 'panelFace', 'panelEdge']}


def monitor(run_dir):
    f = run_dir / 'postProcessing/monitor105/monitor.csv'
    with open(f) as fh:
        head = next(csv.reader([fh.readline()]))
        a = np.loadtxt(fh, delimiter=',')
    ix = {k: i for i, k in enumerate(head)}
    return a, ix


def vtp_arrays(path):
    """The DataArrays of a binary (base64, uncompressed, UInt64 header) VTK XML PolyData file."""
    raw = (gzip.open(path, 'rb') if str(path).endswith('.gz') else open(path, 'rb')).read().decode()
    out = {}
    for m in re.finditer(r"<DataArray type='(\w+)' Name='(\w+)'(?: NumberOfComponents='(\d+)')?[^>]*format='binary'>\s*([A-Za-z0-9+/=]+)\s*</DataArray>", raw):
        typ, name, nc, data = m.groups()
        b = base64.b64decode(data)
        n = int(np.frombuffer(b[:8], '<u8')[0])
        v = np.frombuffer(b[8:8 + n], {'Float32': '<f4', 'Float64': '<f8', 'Int32': '<i4', 'Int64': '<i8'}[typ])
        out[name] = v.reshape(-1, int(nc)) if nc else v
    return out


def seat_at_zero(run_dir):
    """N, the seat's air and radiant temperatures at t = 0 from the section (cell centroids and areas from its polygons)."""
    p = run_dir / 'postProcessing/clip/0/section.vtp.gz'
    if not p.exists(): p = p.with_suffix('')
    d = vtp_arrays(p)
    pts, conn, off = d['Points'].astype(float), d['connectivity'], d['offsets']
    start = np.r_[0, off[:-1]]
    cx = np.empty(len(off)); cy = np.empty(len(off)); area = np.empty(len(off))
    for i, (s, e) in enumerate(zip(start, off)):
        q = pts[conn[s:e], :2]; x, y = q[:, 0], q[:, 1]; x1, y1 = np.roll(x, -1), np.roll(y, -1)
        cr = x * y1 - x1 * y; A = cr.sum() / 2
        area[i] = abs(A); cx[i] = ((x + x1) * cr).sum() / (6 * A); cy[i] = ((y + y1) * cr).sum() / (6 * A)
    T = d['T'].astype(float); mrt = (np.maximum(d['G'].astype(float), 0) / (4 * SIGMA)) ** 0.25
    ta, tr = [], []
    for yc in BOXES:
        k = (cx > 2.3) & (cx < 2.5) & (cy > yc - .05) & (cy < yc + .05)
        ta.append((area[k] * T[k]).sum() / area[k].sum()); tr.append((area[k] * mrt[k]).sum() / area[k].sum())
    return seat(ta, tr)


def seat(ta, tr):
    """N and the seat's air and radiant temperatures (1:2:1), in C."""
    w = np.array(WEIGHTS, float) / sum(WEIGHTS)
    ta = np.array(ta) - 273.15; tr = np.array(tr) - 273.15
    op = (ta + tr) / 2
    return np.tensordot(w, op, 1), np.tensordot(w, ta, 1), np.tensordot(w, tr, 1)


def series(run_dir, run):
    a, ix = monitor(run_dir)
    t = a[:, 0]
    ta = [a[:, ix[f'box{j}VT']] / a[:, ix[f'box{j}V']] for j in range(3)]
    tr = [a[:, ix[f'box{j}Vmrt']] / a[:, ix[f'box{j}V']] for j in range(3)]
    N, Ta, Tr = seat(ta, tr)
    N0, Ta0, Tr0 = seat_at_zero(run_dir)
    t = np.r_[0.0, t]; N = np.r_[N0, N]; Ta = np.r_[Ta0, Ta]; Tr = np.r_[Tr0, Tr]
    air = np.r_[np.nan, a[:, ix['volumeT']] / a[:, ix['volume']] - 273.15]
    tmin = np.r_[np.nan, a[:, ix['Tmin']]]; tmax = np.r_[np.nan, a[:, ix['Tmax']]]
    # the heat budget from 30 s to the end: heat in against the air's internal, kinetic and potential energy, the
    # walls' (and the panel's) stored heat and the glass's loss to outdoors, each from the monitor
    E = a[:, ix['internalEnergy']] + a[:, ix['kineticEnergy']] + a[:, ix['potentialEnergy']]
    S = sum(a[:, ix[w + 'Storage_J']] for w in WALLS[run]); film = a[:, ix['glassFilm_W']]
    i0 = int(np.flatnonzero(a[:, 0] == 30.0)[0]); i1 = len(a) - 1
    heat_in = P_PER_M * (a[i1, 0] - 30.0)
    loss = np.trapezoid(film[i0:], a[i0:, 0]) if hasattr(np, 'trapezoid') else np.trapz(film[i0:], a[i0:, 0])
    budget = dict(heat_in_J=heat_in, air_J=E[i1] - E[i0], stored_J=S[i1] - S[i0], glass_loss_J=loss,
                  closure_pct=(heat_in - (E[i1] - E[i0]) - (S[i1] - S[i0]) - loss) / heat_in * 100)
    return dict(t=t, N=N, Ta=Ta, Tr=Tr, air=air, tmin=tmin, tmax=tmax, budget=budget, steps=len(a))


def running_mean(t, v, width=5.0, at=None):
    """The mean of v over the last `width` s (or from 0 while t < width), the series taken as piecewise linear."""
    I = np.r_[0, np.cumsum((v[1:] + v[:-1]) / 2 * np.diff(t))]
    lo = np.maximum(at - width, 0)
    return (np.interp(at, t, I) - np.interp(lo, t, I)) / np.where(at > 0, at - lo, 1) + np.where(at > 0, 0, v[0])


def at(s, times):
    """Values at the writes, which fall exactly on monitor rows (adjustableRunTime)."""
    idx = np.searchsorted(s['t'], times)
    assert np.allclose(s['t'][idx], times, atol=1e-9), 'a write time is missing from the monitor'
    return idx


def main(runs, out):
    S = {r: series(runs / r, r) for r in ('convector', 'panel')}
    frames = np.round(np.arange(601) * 1.5, 6)
    for r, s in S.items():
        i = at(s, frames)
        m5 = running_mean(s['t'], s['N'], at=frames)
        (out / r).mkdir(parents=True, exist_ok=True)
        with open(out / r / 'history.csv', 'w') as f:
            f.write('time_s,N_C,N_5s_mean_C,seat_air_C,seat_mrt_C,room_air_C,Tmin_K,Tmax_K\n')
            for j, k in enumerate(i):
                row = [frames[j], s['N'][k], m5[j], s['Ta'][k], s['Tr'][k], s['air'][k], s['tmin'][k], s['tmax'][k]]
                f.write(','.join('%g' % row[0] if c == 0 else ('' if np.isnan(v) else '%.6f' % v) for c, v in enumerate(row)) + '\n')
    # the convector first overtakes: the first step at which its N exceeds the panel's, on a common time base
    tc = S['convector']['t']; d = S['convector']['N'] - np.interp(tc, S['panel']['t'], S['panel']['N'])
    k = int(np.flatnonzero((d[1:] > 0) & (d[:-1] <= 0))[0]) + 1
    cross = tc[k - 1] + (tc[k] - tc[k - 1]) * (-d[k - 1]) / (d[k] - d[k - 1])
    later = int(((d[k:][1:] > 0) != (d[k:][:-1] > 0)).sum())
    rows = []
    for tt in (0, 300, 600, 900):
        v = {r: s['N'][at(s, [float(tt)])[0]] for r, s in S.items()}
        rows.append((f'N_at_{tt}s', 'C', v['convector'], v['panel'], "the seated person's operative temperature"))
    for tt in (0, 300, 600, 900):
        v = {r: (s['Ta'][at(s, [float(tt)])[0]], s['Tr'][at(s, [float(tt)])[0]]) for r, s in S.items()}
        rows.append((f'seat_air_at_{tt}s', 'C', v['convector'][0], v['panel'][0], 'the air at the seat, 1:2:1'))
        rows.append((f'seat_mrt_at_{tt}s', 'C', v['convector'][1], v['panel'][1], 'the mean radiant temperature at the seat, 1:2:1'))
    rows.append(('room_air_at_900s', 'C', S['convector']['air'][-1], S['panel']['air'][-1], 'the volume mean of the room air'))
    rows.append(('convector_overtakes', 's', cross, '', f'first time the convector N exceeds the panel N (every step, interpolated); {later} later crossings'))
    rows.append(('budget_closure_30_900s', '%', S['convector']['budget']['closure_pct'], S['panel']['budget']['closure_pct'],
                 'heat in less the change in the air (internal, kinetic, potential), the walls\' stored heat and the glass loss, of heat in'))
    rows.append(('monitor_steps', '', S['convector']['steps'], S['panel']['steps'], 'time steps 0-900 s'))
    with open(out / 'summary.csv', 'w') as f:
        f.write('quantity,unit,convector,panel,note\n')
        for q, u, a_, b_, note in rows:
            fmt = lambda v: '' if v == '' else ('%d' % v if isinstance(v, (int, np.integer)) else '%.6g' % v)
            f.write(f'{q},{u},{fmt(a_)},{fmt(b_)},"{note}"\n')
    def n(r, tt): return S[r]['N'][at(S[r], [float(tt)])[0]]
    lines = ['infraredVsConvector: a 1000 W convector against a 1000 W infrared panel, from rest at 16 C, 0 C outdoors, 0-900 s', '',
             "the seated person's operative temperature, C (F)   convector          panel"]
    for tt in (0, 300, 600, 900):
        c_, p_ = n('convector', tt), n('panel', tt)
        lines.append(f'  at {tt:3d} s                                        {c_:6.2f} ({c_*1.8+32:5.1f})    {p_:6.2f} ({p_*1.8+32:5.1f})')
    lines.append(f'  the convector first overtakes at {cross:.1f} s; {later} later crossings')
    lines.append('')
    lines.append('at 900 s                                         convector          panel')
    lines.append(f"  the seat's air / mean radiant temperature, C   {S['convector']['Ta'][-1]:5.2f} / {S['convector']['Tr'][-1]:5.2f}      {S['panel']['Ta'][-1]:5.2f} / {S['panel']['Tr'][-1]:5.2f}")
    lines.append(f"  the room's mean air temperature, C             {S['convector']['air'][-1]:5.2f}              {S['panel']['air'][-1]:5.2f}")
    lines.append(f"  heat budget closure, 30-900 s                  {S['convector']['budget']['closure_pct']:.3f}%             {S['panel']['budget']['closure_pct']:.3f}%")
    (out / 'summary.txt').write_text('\n'.join(lines) + '\n')
    print('\n'.join(lines))


if __name__ == '__main__':
    if len(sys.argv) != 3: sys.exit('usage: extract_results.py <runs> <results>')
    main(Path(sys.argv[1]), Path(sys.argv[2]))
