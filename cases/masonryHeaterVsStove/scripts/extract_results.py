#!/usr/bin/env python3
"""results/ from the two runs' monitors: each run's history and a summary.

    python3 scripts/extract_results.py [MASONRY_RUNDIR STOVE_RUNDIR] [OUTDIR]

Defaults: runs/masonry, runs/stove and results/. Reads RUNDIR/postProcessing/metrics/metrics.csv,
the row src/study88 writes at every plane write (every 0.625 s over 0-300 s and from 2, 4, 6 and
8 h for 300 s, every 60 s between) and at every field write, and writes
OUTDIR/<run>/history.csv with the columns below and OUTDIR/summary.txt.

The heater's heat is its solved convection into the air (heater_Qconv_intoAir_W), the make-up
convection put into the cells beside it (Qmakeup_W) and its net radiation (minus
heater_Qrad_absorbed_W); totals are trapezoids over the logged rows, as the study's
heater_flux.py took them. The seated-head zone is the air with cell centres 1.0-1.2 m above the
floor, leaving out x 4.5-7.5, z 2.1-4.9 round the heater (study88's "clip" zone), volume-weighted;
its p10 and p90 are volume-weighted percentiles of the same cells.
"""
import csv, sys
from pathlib import Path
import numpy as np

trapz = getattr(np, 'trapezoid', None) or np.trapz  # NumPy 2 renamed it
HERE = Path(__file__).resolve().parents[1]
args = sys.argv[1:]
runs = {'masonry': Path(args[0]) if len(args) > 1 else HERE / 'runs/masonry',
        'stove': Path(args[1]) if len(args) > 1 else HERE / 'runs/stove'}
out = Path(args[2]) if len(args) > 2 else Path(args[0]) if len(args) == 1 else HERE / 'results'
K = 273.15
F = lambda c: c * 9 / 5 + 32  # noqa: E731
COLS = [  # history.csv column, from metrics.csv, kind (C: K to C, W, kg_s, raw)
    ('head_zone_C', 'clip_K', 'C'), ('head_p10_C', 'clip_p10_K', 'C'), ('head_p90_C', 'clip_p90_K', 'C'),
    ('head_whole_C', 'headWhole_K', 'C'), ('living_head_C', 'living_K', 'C'), ('kitchen_head_C', 'kitchen_K', 'C'),
    ('ankle_C', 'ankle_K', 'C'), ('ceiling_air_C', 'ceiling_K', 'C'), ('all_air_C', 'all_K', 'C'),
    ('coldest_air_C', 'Tmin_K', 'C'), ('warmest_air_C', 'Tmax_K', 'C'), ('fastest_air_m_s', 'Umax_m_s', 'raw'),
    ('heater_surface_C', 'heater_Tmean_K', 'C'), ('heater_convection_W', 'heater_Qconv_intoAir_W', 'raw'),
    ('heater_makeup_W', 'Qmakeup_W', 'raw'), ('heater_radiation_W', 'heater_Qrad_absorbed_W', 'neg'),
    ('combustion_air_out_kg_s', 'intake_mout_kg_s', 'raw'), ('door_foot_in_kg_s', 'frontGap_min_kg_s', 'raw'),
    ('door_foot_out_kg_s', 'frontGap_mout_kg_s', 'raw'), ('leakage_W', 'Qleak_W', 'raw'),
    ('floor_surface_C', 'floor_Tmean_K', 'C'), ('floor_front_of_heater_C', 'floor_front_K', 'C'),
    ('walls_surface_C', 'walls_Tmean_K', 'C'), ('windows_surface_C', 'windows_Tmean_K', 'C'),
    ('ceiling_surface_C', 'ceiling_Tmean_K', 'C'), ('air_mass_kg', 'mass_kg', 'raw'), ('dt_s', 'dt_s', 'raw')]


def load(p):
    rows = list(csv.DictReader(open(p / 'postProcessing/metrics/metrics.csv')))
    return {k: np.array([float(r[k]) for r in rows]) for k in rows[0]}


def at(d, t, k):
    return float(np.interp(t, d['t_s'], d[k]))


curve = np.genfromtxt(HERE / 'inputs/heater_output.csv', delimiter=',', comments='#')
data, lines = {}, []
for run, rd in runs.items():
    d = load(rd); data[run] = d; t = d['t_s']
    d['total_W'] = d['heater_Qconv_intoAir_W'] + d['Qmakeup_W'] - d['heater_Qrad_absorbed_W']
    d['curve_W'] = np.interp(t, curve[:, 0], curve[:, 1 if run == 'masonry' else 2])
    (out / run).mkdir(parents=True, exist_ok=True)
    with open(out / run / 'history.csv', 'w', newline='') as f:
        w = csv.writer(f)
        w.writerow(['time_s'] + [c for c, _, _ in COLS] + ['heater_total_W', 'heater_curve_W'])
        for i in range(len(t)):
            row = [f'{t[i]:.6g}']
            for _, src, kind in COLS:
                v = d[src][i]
                v = v - K if kind == 'C' else -v if kind == 'neg' else v
                row.append(f'{v:.6g}')
            row += [f"{d['total_W'][i]:.6g}", f"{d['curve_W'][i]:.6g}"]
            w.writerow(row)

m, s = data['masonry'], data['stove']
lines += ['Masonry heater against steel wood stove: the same open-plan room from lighting, 0-29,100 s (8 h 05 min).',
          'From the monitors of the runs (src/study88), by scripts/extract_results.py. C and F.', '',
          'Seated-head zone (air 1.0-1.2 m above the floor, leaving out 1 m round the heater), volume-weighted mean,',
          'its p10-p90 spread, and the heater\'s mean surface temperature:']
for h in [0, 0.25, 0.5, 1, 2, 3, 4, 5, 6, 7, 8, 29100 / 3600]:
    tt = h * 3600
    hm, hs = at(m, tt, 'clip_K') - K, at(s, tt, 'clip_K') - K
    lines.append(f'  {h:5.2f} h   masonry {hm:6.2f} C ({F(hm):5.1f} F, panel {round(F(hm)):3d})'
                 f'   stove {hs:6.2f} C ({F(hs):5.1f} F, panel {round(F(hs)):3d})   stove - masonry {hs - hm:+6.2f} K'
                 f'   spread {at(m, tt, "clip_spread_K"):.3f} / {at(s, tt, "clip_spread_K"):.3f} K'
                 f'   surface {at(m, tt, "heater_Tmean_K") - K:6.1f} / {at(s, tt, "heater_Tmean_K") - K:6.1f} C')
lead = s['clip_K'] - np.interp(s['t_s'], m['t_s'], m['clip_K'])
i0 = int(np.argmax(lead > 0.1)); lines += ['', f'The stove\'s head zone first leads the masonry heater\'s by 0.1 K at {s["t_s"][i0] / 60:.1f} min.']
late = s['t_s'] > 5 * 3600; j = np.where(late & (lead < 0))[0]
if len(j): lines.append(f'After 5 h the masonry heater\'s head zone first leads at {s["t_s"][j[0]] / 3600:.2f} h.')
for thr in (16.1, 18.0, 20.0):
    tm = [m['t_s'][int(np.argmax(m['clip_K'] - K >= thr))] / 60 if (m['clip_K'] - K >= thr).any() else float('nan')]
    ts = [s['t_s'][int(np.argmax(s['clip_K'] - K >= thr))] / 60 if (s['clip_K'] - K >= thr).any() else float('nan')]
    lines.append(f'Head zone first at {thr:.1f} C: masonry {tm[0]:.0f} min, stove {ts[0]:.0f} min (first logged row at or above it).')
lines += ['', 'Heat into the room (solved convection, make-up convection, net radiation), trapezoids over the logged rows:']
for run, d in data.items():
    t = d['t_s']
    for end in (28800, 29100):
        w = t <= end + 1e-6
        E = lambda q: trapz(q[w], t[w]) / 3.6e6  # noqa: E731
        conv, mk, rad = E(d['heater_Qconv_intoAir_W']), E(d['Qmakeup_W']), E(-d['heater_Qrad_absorbed_W'])
        lines.append(f'  {run:7s} 0-{end} s: {conv + mk + rad:6.2f} kWh (VTT curve {E(d["curve_W"]):6.2f}): solved convection {conv:5.2f},'
                     f' make-up {mk:5.2f}, radiation {rad:5.2f}; radiant share {rad / (conv + mk + rad):.3f},'
                     f' make-up share of convection {mk / (conv + mk):.3f}')
    lines.append(f'  {run:7s} combustion air out {trapz(d["intake_mout_kg_s"], t):.0f} kg, outdoor air in at the door\'s foot '
                 f'{trapz(d["frontGap_min_kg_s"], t):.0f} kg; surface peak {d["heater_Tmean_K"].max() - K:.1f} C at '
                 f'{t[d["heater_Tmean_K"].argmax()] / 3600:.2f} h; head zone {d["clip_K"].min() - K:.2f} to {d["clip_K"].max() - K:.2f} C')
lines += ['', 'Heater power at each hour (W): curve, solved convection + make-up, radiation, radiant share; leakage removed:']
for h in range(0, 9):
    tt = h * 3600; parts = []
    for run, d in data.items():
        c, mk, r = at(d, tt, 'heater_Qconv_intoAir_W'), at(d, tt, 'Qmakeup_W'), -at(d, tt, 'heater_Qrad_absorbed_W')
        parts.append(f'{run} {at(d, tt, "curve_W"):5.0f} | {c:4.0f} + {mk:4.0f} | {r:5.0f} | {r / max(c + mk + r, 1e-9):.2f} | {at(d, tt, "Qleak_W"):4.0f}')
    lines.append(f'  {h} h   ' + '    '.join(parts))
lines += ['', 'Checks:']
for run, d in data.items():
    after = d['t_s'] > 5
    lines.append(f'  {run:7s} {len(d["t_s"])} monitor rows, {d["t_s"][0]:.3f}-{d["t_s"][-1]:.0f} s; coldest air after 5 s '
                 f'{d["Tmin_K"][after].min() - K:.2f} C, warmest {d["Tmax_K"].max() - K:.2f} C; air mass '
                 f'{d["mass_kg"].min():.2f}-{d["mass_kg"].max():.2f} kg; largest time step {d["dt_s"].max():.3f} s')
(out / 'summary.txt').write_text('\n'.join(lines) + '\n')
print('\n'.join(lines))
