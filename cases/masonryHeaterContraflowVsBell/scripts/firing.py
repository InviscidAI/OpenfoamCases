#!/usr/bin/env python3
"""The one firing both heaters get (ours, inside the sourced ranges; see the README).

16 kg of air-dried wood (4.1 kWh/kg, 65.6 kWh = 236.2 MJ) lit at t = 0. Heat released: a ramp to its peak over the
first 10 min, flat to 60 min, falling linearly to nothing at 105 min (12.4 kg/h at the peak). 35 % of it reaches the
firebox lining directly as the flame's radiation; 65 % goes into the gas in the fire zone. Combustion air from the room:
0.028 kg/s from 0 to 105 min, 0.012 kg/s from 105 to 120 min (the embers), then the damper is shut at 120 min.
Writes the table every 10 s from 0 to 43,200 s: whole-heater values and per metre of the 0.40 m inner depth.
The solved runs use the per-metre fire columns from 0 to 3,600 s only (scripts/make_case.py).

    python3 scripts/firing.py OUT.csv
"""
import csv, pathlib, sys
E = 16 * 4.1 * 3.6e6
t1, t2, t3 = 600.0, 3600.0, 6300.0
peak = E / (t1 / 2 + (t2 - t1) + (t3 - t2) / 2)
DEPTH_IN = 0.40
def q(t):
    if t < 0: return 0.0
    if t < t1: return peak * t / t1
    if t < t2: return peak
    if t < t3: return peak * (t3 - t) / (t3 - t2)
    return 0.0
def air(t):
    return 0.028 if t < 6300 else (0.012 if t < 7200 else 0.0)
rows, tot, dt = [], 0.0, 10.0
for i in range(0, 4321):
    t = i * dt
    Q = q(t)
    rows.append([t, Q, 0.65 * Q, 0.35 * Q, air(t), 1 if t < 7200 else 0,
                 Q / DEPTH_IN, 0.65 * Q / DEPTH_IN, 0.35 * Q / DEPTH_IN, air(t) / DEPTH_IN])
out = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else "firing.csv")
out.parent.mkdir(parents=True, exist_ok=True)
with out.open("w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["t_s", "fire_W", "fire_to_gas_W", "fire_to_lining_W", "air_kg_s", "damper_open",
                "fire_W_per_m", "fire_to_gas_W_per_m", "fire_to_lining_W_per_m", "air_kg_s_per_m"])
    w.writerows(rows)
# exact integral of the piecewise-linear heat
print(f"peak {peak/1e3:.2f} kW, wood energy {E/3.6e6:.1f} kWh, burn rate at peak {peak/(4.1*3.6e6)*3600:.1f} kg/h")
print(f"air: 0.028 kg/s to 105 min, 0.012 to 120 min: {0.028*6300+0.012*900:.0f} kg, "
      f"{(0.028*6300+0.012*900)/16:.1f} kg of air per kg of wood (VTT 7.5-10 m3/kg = 9-12 kg/kg)")
print(f"gas temperature rise at the peak from the 65 % share: {0.65*peak/(0.028*1200):.0f} K")
