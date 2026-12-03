#!/usr/bin/env python3
"""Read the two runs' monitors and write the histories and the comparison in results/.

    python3 scripts/extract_results.py [--runs runs] [--out results]

Reads <runs>/off and <runs>/on's postProcessing/monitor/monitor.csv (the coded monitor in
template/system/monitor, one row a time step) and writes:

  <out>/<run>_history.csv  every 0.125 s from 0 to 60 s (the step that lands on each 0.125 s write):
            the CO2 where the queue breathes (x 1.45-4.90, y 1.4-1.8, over the whole half strip; the
            clip's number), the same over the mid-plane alone, the same less the four customers'
            breath zones, the staff's (x 5.45-6.62), the ankle layer by the door (x 0.12-3.0, y 0-0.3),
            the ceiling layer (y 2.4-2.7) and the whole café, all in ppm; the air temperature of the
            queue box and of the ankle layer, K; the outdoor air in the café (x 0.12-6.62) and on the
            customers' side (x 0.12-4.85), kg; the gross flows each way through the door (x = 0.06),
            m3/s; and the bodies' heat, W. All for the solved half strip, 0.5 m wide.
  <out>/comparison.csv     at 1, 2, 3, 5, 10, 15, 20, 30, 45 and 60 s: both runs' queue CO2 (volume and
            mid-plane means), queue temperature, and the share of the off run's outdoor air in the café
            that the curtain kept out, 1 - M_on/M_off.

The study's own tables in results/ (off_requested_times.csv and the rest) came from its agent's
report code, which is not in the download; this script reads the same monitor columns and gives the
same numbers at the same times.
"""
import argparse
import csv
from pathlib import Path

TIMES = [1, 2, 3, 5, 10, 15, 20, 30, 45, 60]
COLUMNS = [
    ('queueCO2_ppm', lambda r: r['queueVC'] / r['queueV']),
    ('midQueueCO2_ppm', lambda r: r['midQueueAC'] / r['midQueueA']),
    ('queueNoBreathCO2_ppm', lambda r: r['queueNoBreathVC'] / r['queueNoBreathV']),
    ('staffCO2_ppm', lambda r: r['staffVC'] / r['staffV']),
    ('ankleCO2_ppm', lambda r: r['ankleVC'] / r['ankleV2']),
    ('ceilingCO2_ppm', lambda r: r['ceilingVC'] / r['ceilingV2']),
    ('cafeCO2_ppm', lambda r: r['cafeVC'] / r['cafeV2']),
    ('queueT_K', lambda r: r['headVT'] / r['headV']),
    ('ankleT_K', lambda r: r['ankleVT'] / r['ankleV']),
    ('outdoorShop_kg', lambda r: r['outdoorShop_kg']),
    ('outdoorNear_kg', lambda r: r['outdoorNear_kg']),
    ('door_Qin_m3s', lambda r: r['door_Qin_m3s']),
    ('door_Qout_m3s', lambda r: r['door_Qout_m3s']),
    ('bodyHeat_W', lambda r: r['bodyHeat_W']),
]


def read(path):
    with open(path) as f:
        rows = [{k: float(v) for k, v in r.items()} for r in csv.DictReader(f)]
    # a restarted segment repeats no time; keep the last row for each time in any case
    seen = {}
    for r in rows:
        seen[r['time']] = r
    return [seen[t] for t in sorted(seen)]


def at(rows, t):
    return min(rows, key=lambda r: abs(r['time'] - t))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--runs', default='runs')
    ap.add_argument('--out', default='results')
    a = ap.parse_args()
    out = Path(a.out)
    out.mkdir(exist_ok=True)
    data = {}
    for run in ['off', 'on']:
        rows = read(Path(a.runs) / run / 'postProcessing/monitor/monitor.csv')
        data[run] = rows
        with open(out / f'{run}_history.csv', 'w', newline='') as f:
            w = csv.writer(f)
            w.writerow(['time_s', 'step_time_s'] + [n for n, _ in COLUMNS])
            for n in range(1, 481):
                t = n * .125
                r = at(rows, t)
                w.writerow([t, '%.6g' % r['time']] + ['%.6g' % fn(r) for _, fn in COLUMNS])
    with open(out / 'comparison.csv', 'w', newline='') as f:
        w = csv.writer(f)
        w.writerow(['time_s', 'off_queueCO2_ppm', 'on_queueCO2_ppm', 'off_midQueueCO2_ppm', 'on_midQueueCO2_ppm',
                    'off_queueT_K', 'on_queueT_K', 'off_outdoorShop_kg', 'on_outdoorShop_kg', 'outdoor_kept_out'])
        for t in TIMES:
            off, on = at(data['off'], t), at(data['on'], t)
            w.writerow([t] + ['%.6g' % v for v in [
                off['queueVC'] / off['queueV'], on['queueVC'] / on['queueV'],
                off['midQueueAC'] / off['midQueueA'], on['midQueueAC'] / on['midQueueA'],
                off['headVT'] / off['headV'], on['headVT'] / on['headV'],
                off['outdoorShop_kg'], on['outdoorShop_kg'], 1 - on['outdoorShop_kg'] / off['outdoorShop_kg']]])
    for t in [30, 60]:
        off, on = at(data['off'], t), at(data['on'], t)
        print(f'{t} s: queue CO2 off {off["queueVC"] / off["queueV"]:.0f}, on {on["queueVC"] / on["queueV"]:.0f} ppm; '
              f'curtain kept out {100 * (1 - on["outdoorShop_kg"] / off["outdoorShop_kg"]):.1f}% of the outdoor air')


if __name__ == '__main__':
    main()
