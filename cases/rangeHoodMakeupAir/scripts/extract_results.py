#!/usr/bin/env python3
"""results/ from the two solved runs' sections and per-step monitors.

    python3 scripts/extract_results.py <runsDir> <resultsDir>

reads, for shut and tilted,

  the section planes   <runsDir>/<run>/postProcessing/planesEarly/<t>/clip.vtp (or .vtp.gz), 0-300 s, and
                       planesLate/<t>/, 301-600 s: the solver's own writes of the mid-depth cut (cell values,
                       interpolate false), of which the writes at every whole second are used (601 a run)
  the monitors         <runsDir>/<run>/postProcessing/diagnostics/monitors.csv (controlDict's coded monitor: the
                       box means, the room's extremes, the flows, the smoke budget and the house pressure, every step)

and writes

  <run>/breathing.csv  every 1 s from 0 to 600 s: the clip's number, the PM2.5 over the seated diner's breathing zone
                       (EN 1540's 0.3 m hemisphere ahead of the face, whose section is boxed by x 3.36-3.66,
                       y 0.86-1.46: the area mean of the plane cells whose centres lie in it; the mesh is one cell
                       deep, so the volume mean), its air temperature, and the monitor's own diner box (x 3.40-3.80,
                       y 0.96-1.26) both from the planes and from the monitor, a check that the planes are the run's
  <run>/history.csv    every 1 s from 0 to 600 s, each per-step monitor at its row at that time (the writes fall on
                       whole seconds): the hood's flow, the outdoor air in at the leak band and the window's band, the
                       house pressure, the share of the smoke released so far that left by the duct, the smoke
                       budget's closure, the empty sofa's box, the room's mean, coldest and fastest air
  summary.csv          the comparison, one row per quantity
  summary.txt          the same in words

Flows are per metre of the section in the monitor; here they are also given over the room's 4.0 m width, in m3/h and
cfm. PM2.5 is smoke x rho x 6.25e6 ug/m3 (the source releases 1e-6 kg/s of tracer per metre for 1.5 mg/min of
PM2.5 from the real hob). The breathing zone has no monitor: the planes are its only source.
"""
import base64
import csv
import gzip
import re
import sys
from pathlib import Path

import numpy as np

RUNS = ('shut', 'tilted')
BREATH = (3.36, 0.86, 3.66, 1.46)
DINER = (3.40, 0.96, 3.80, 1.26)
UG = 6250000.000000001                 # ug/m3 per (smoke x rho)
WIDTH = 4.0                            # the room's width out of the section, m
CFM = 0.000471947                      # m3/s per cfm
END = 600


def read_vtp(path):
    """An OpenFOAM XML PolyData section with inline base64 arrays (UInt64 headers): cell centres, areas, fields."""
    path = Path(path)
    text = (gzip.open(path, 'rt') if path.suffix == '.gz' else open(path)).read()
    arrays = {}
    for m in re.finditer(r"<DataArray type='(\w+)' Name='(\w+)'[^>]*>\s*([A-Za-z0-9+/=\s]*?)\s*</DataArray>", text):
        raw = base64.b64decode(''.join(m.group(3).split()))
        n = int(np.frombuffer(raw[:8], '<u8')[0])
        arrays[m.group(2)] = np.frombuffer(raw[8:8 + n], {'Float32': '<f4', 'Int32': '<i4', 'Int64': '<i8'}[m.group(1)])
    pts = arrays['Points'].astype(np.float64).reshape(-1, 3)[:, :2]
    off = arrays['offsets']
    conn = arrays['connectivity']
    start = np.r_[0, off[:-1]]
    cen = np.empty((len(off), 2))
    area = np.empty(len(off))
    for k in np.unique(off - start):                         # quads, and the triangles by the sash's hinge
        sel = np.nonzero(off - start == k)[0]
        p = pts[conn[start[sel, None] + np.arange(k)]]
        x, y = p[..., 0], p[..., 1]
        cen[sel] = p.mean(axis=1)
        area[sel] = 0.5 * np.abs((x * np.roll(y, -1, axis=1) - y * np.roll(x, -1, axis=1)).sum(axis=1))
    pm = arrays['smoke'].astype(np.float64) * arrays['rho'].astype(np.float64) * UG
    return cen, area, pm, arrays['T'].astype(np.float64) - 273.15


def plane_files(case):
    found = {}
    for sub in ('planesEarly', 'planesLate'):
        base = Path(case) / 'postProcessing' / sub
        for d in base.iterdir() if base.is_dir() else []:
            try:
                t = float(d.name)
            except ValueError:
                continue
            f = next((d / n for n in ('clip.vtp', 'clip.vtp.gz') if (d / n).exists()), None)
            if f and abs(t - round(t)) < 1e-6 and t <= END + 1e-9:
                if round(t) in found:
                    sys.exit(f'{case}: two planes at {t} s')
                found[round(t)] = f
    if sorted(found) != list(range(END + 1)):
        sys.exit(f'{case}: the planes do not cover every whole second from 0 to {END} s')
    return [found[k] for k in range(END + 1)]


def box(cen, b):
    return (cen[:, 0] > b[0]) & (cen[:, 0] < b[2]) & (cen[:, 1] > b[1]) & (cen[:, 1] < b[3])


def monitors(case):
    path = Path(case) / 'postProcessing/diagnostics/monitors.csv'
    with open(path) as f:
        head = f.readline().strip().split(',')
    a = np.loadtxt(path, delimiter=',', skiprows=1)
    if (np.diff(a[:, 0]) <= 0).any():
        sys.exit(f'{path}: time does not increase (a joined or repeated record?)')
    return {h: a[:, i] for i, h in enumerate(head)}


def at_seconds(mon):
    """Each monitor's row at every whole second from 1 s; t = 0 is the state at rest (no row)."""
    t = mon['time_s']
    idx = np.searchsorted(t, np.arange(1, END + 1) - 1e-6)
    if (idx >= len(t)).any() or np.abs(t[idx] - np.arange(1, END + 1)).max() > 1e-6:
        sys.exit('the monitor has no row at some whole second')
    return idx


def fmt(v, d=4):
    return '' if v is None or (isinstance(v, float) and np.isnan(v)) else f'{v:.{d}f}'


def main(runs_dir, out):
    out = Path(out)
    res = {}
    for run in RUNS:
        case = Path(runs_dir) / run
        files = plane_files(case)
        mon = monitors(case)
        idx = at_seconds(mon)
        breath, breathT, diner = [], [], []
        cells = None
        for f in files:
            cen, area, pm, T = read_vtp(f)
            b, d = box(cen, BREATH), box(cen, DINER)
            if cells is None:
                cells = (int(b.sum()), float(area[b].sum()), int(d.sum()))
            breath.append((pm[b] * area[b]).sum() / area[b].sum())
            breathT.append((T[b] * area[b]).sum() / area[b].sum())
            diner.append((pm[d] * area[d]).sum() / area[d].sum())
        breath, breathT, diner = map(np.array, (breath, breathT, diner))
        dmon = np.r_[0.0, mon['diner_ugm3'][idx]]
        gap = np.abs(diner - dmon).max()
        t = np.arange(END + 1)
        (out / run).mkdir(parents=True, exist_ok=True)
        with open(out / run / 'breathing.csv', 'w', newline='') as fh:
            w = csv.writer(fh, lineterminator='\n')
            w.writerow(['time_s', 'breathing_zone_pm25_ugm3', 'breathing_zone_T_C', 'diner_box_planes_ugm3',
                        'diner_box_monitor_ugm3'])
            for k in t:
                w.writerow([k, fmt(breath[k]), fmt(breathT[k], 3), fmt(diner[k]), fmt(dmon[k])])

        def col(name, scale=1.0):
            return mon[name][idx] * scale
        q_duct = col('duct_Q_m3s_per_m')
        leak_in, slot_in = col('leak_Qin'), col('slot_Qin')
        leak_out, slot_out = col('leak_Qout'), col('slot_Qout')
        rows = {
            'hood_m3h': q_duct * WIDTH * 3600, 'hood_cfm': q_duct * WIDTH / CFM,
            'leak_in_m3h': leak_in * WIDTH * 3600, 'leak_out_m3h': leak_out * WIDTH * 3600,
            'window_in_m3h': slot_in * WIDTH * 3600, 'window_out_m3h': slot_out * WIDTH * 3600,
            'house_dp_Pa': col('house_dp_Pa'),
            'duct_share_of_released': col('capture_fraction'),
            'smoke_closure': col('closure_fraction'),
            'sofa_box_ugm3': col('sofa_ugm3'),
            'room_mean_T_C': col('room_T_K') - 273.15,
            'room_min_T_C': col('room_Tmin_K') - 273.15,
            'room_max_speed_ms': col('room_Umax_ms'),
            'outdoor_far_max_speed_ms': col('outdoor_far_Umax_ms'),
        }
        with open(out / run / 'history.csv', 'w', newline='') as fh:
            w = csv.writer(fh, lineterminator='\n')
            w.writerow(['time_s'] + list(rows))
            for k in range(END):
                w.writerow([k + 1] + [fmt(v[k], 6 if 'share' in n or 'closure' in n else 4) for n, v in rows.items()])
        i60, i600 = idx[59], idx[END - 1]
        duct_60_600 = ((mon['duct_cumulative_kg_per_m'][i600] - mon['duct_cumulative_kg_per_m'][i60]) /
                       (mon['released_kg_per_m'][i600] - mon['released_kg_per_m'][i60]))
        made = slot_in[-1] + leak_in[-1]
        res[run] = dict(breath=breath, breathT=breathT, diner=diner, gap=gap, cells=cells,
                        hood_cfm=rows['hood_cfm'][-1], dp=rows['house_dp_Pa'][-1], duct_60_600=duct_60_600,
                        duct_all=rows['duct_share_of_released'][-1], window_share=slot_in[-1] / made,
                        leak_in=rows['leak_in_m3h'][-1], window_in=rows['window_in_m3h'][-1],
                        out=rows['leak_out_m3h'][-1] + rows['window_out_m3h'][-1],
                        closure=rows['smoke_closure'][-1], sofa=rows['sofa_box_ugm3'][-1],
                        room_T=rows['room_mean_T_C'][-1], tmin=rows['room_min_T_C'].min())
        print(f'{run}: {len(files)} planes, breathing zone {cells[0]} cells ({cells[1]:.4f} m2), planes agree with the '
              f'diner monitor to {gap:.2e} ug/m3', flush=True)

    s, ti = res['shut'], res['tilted']
    summary = [('breathing zone at %d s' % k, 'ug/m3', s['breath'][k], ti['breath'][k], '')
               for k in (0, 60, 120, 300, 450, 600)]
    for r in (s, ti):
        r['max'] = (float(r['breath'].max()), int(r['breath'].argmax()))
    summary += [
        ('breathing zone, largest over 0-600 s', 'ug/m3', s['max'][0], ti['max'][0],
         f'at {s["max"][1]} s (shut), {ti["max"][1]} s (tilted)'),
        ('breathing zone air temperature at 600 s', 'C', s['breathT'][600], ti['breathT'][600], ''),
        ("the monitor's diner box at 600 s (x 3.40-3.80, y 0.96-1.26)", 'ug/m3', s['diner'][600], ti['diner'][600],
         'from the planes'),
        ('planes against the diner monitor, largest difference', 'ug/m3', s['gap'], ti['gap'], ''),
        ('empty sofa box at 600 s (x 5.4-5.8, y 0.95-1.25)', 'ug/m3', s['sofa'], ti['sofa'], 'monitor'),
        ('hood flow at 600 s', 'cfm', s['hood_cfm'], ti['hood_cfm'], 'imposed'),
        ('house pressure at 600 s, p(7.0, 1.0) - p(8.45, 1.0)', 'Pa', s['dp'], ti['dp'], ''),
        ('outdoor air in at the leak band at 600 s', 'm3/h', s['leak_in'], ti['leak_in'], 'over 4.0 m'),
        ("outdoor air in at the window's band at 600 s", 'm3/h', s['window_in'], ti['window_in'], 'over 4.0 m'),
        ('room air out through the leak or the window at 600 s', 'm3/h', s['out'], ti['out'], 'over 4.0 m'),
        ("window's share of the outdoor air coming in at 600 s", '-', s['window_share'], ti['window_share'], ''),
        ('smoke released over 60-600 s that left by the duct', '-', s['duct_60_600'], ti['duct_60_600'], ''),
        ('smoke released over 0-600 s that left by the duct', '-', s['duct_all'], ti['duct_all'], ''),
        ('smoke budget closure at 600 s', '-', s['closure'], ti['closure'], 'of the smoke released'),
        ("room's mean air at 600 s", 'C', s['room_T'], ti['room_T'], ''),
        ("room's coldest air over 1-600 s", 'C', s['tmin'], ti['tmin'], 'the outdoor air is 0 C'),
    ]
    out.mkdir(parents=True, exist_ok=True)
    with open(out / 'summary.csv', 'w', newline='') as fh:
        w = csv.writer(fh, lineterminator='\n')
        w.writerow(['quantity', 'unit', 'shut', 'tilted', 'note'])
        for q, u, a, b, n in summary:
            d = 9 if q.startswith('smoke budget') or q.startswith('planes') else 4
            w.writerow([q, u, f'{a:.{d}g}' if d == 9 else f'{a:.4f}', f'{b:.{d}g}' if d == 9 else f'{b:.4f}', n])
    lines = [f'PM2.5 over the seated diner\'s breathing zone (x 3.36-3.66, y 0.86-1.46, {s["cells"][0]} cells), '
             f'from the section every 1 s:']
    for k in (0, 60, 120, 300, 450, 600):
        lines.append(f'  {k:4d} s: shut {s["breath"][k]:6.1f}, tilted {ti["breath"][k]:6.1f} ug/m3')
    lines += [
        f'  largest over 0-600 s: shut {s["max"][0]:.1f} at {s["max"][1]} s, tilted {ti["max"][0]:.1f} at {ti["max"][1]} s',
        f'  at 600 s the tilted room is {100 * (1 - ti["breath"][600] / s["breath"][600]):.0f}% lower',
        f'  the air there at 600 s: shut {s["breathT"][600]:.1f} C, tilted {ti["breathT"][600]:.1f} C',
        f"  the planes' diner box matches the diner monitor to {max(s['gap'], ti['gap']):.1e} ug/m3 "
        f'(600 s: shut {s["diner"][600]:.1f}, tilted {ti["diner"][600]:.1f})',
        '',
        'The flows at 600 s (monitors; over the room\'s 4.0 m width):',
        f'  hood: shut {s["hood_cfm"]:.0f} cfm, tilted {ti["hood_cfm"]:.0f} cfm; house pressure shut {s["dp"]:.2f} Pa, '
        f'tilted {ti["dp"]:.2f} Pa',
        f'  outdoor air in: shut {s["leak_in"]:.1f} m3/h at the leak; tilted {ti["leak_in"]:.1f} at the leak and '
        f'{ti["window_in"]:.1f} at the window ({100 * ti["window_share"]:.1f}%); out by the leak or window: '
        f'{s["out"]:.2g} and {ti["out"]:.2g}',
        f'  smoke released over 60-600 s that left by the duct: shut {100 * s["duct_60_600"]:.1f}%, tilted '
        f'{100 * ti["duct_60_600"]:.1f}%; budget closure {s["closure"]:.1e} and {ti["closure"]:.1e}',
    ]
    (out / 'summary.txt').write_text('\n'.join(lines) + '\n')
    print('\n'.join(lines))


if __name__ == '__main__':
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    main(*sys.argv[1:])
