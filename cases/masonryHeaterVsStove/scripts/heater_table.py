"""Writes the heat each heater gives the room (VTT's curves, periodic daily state; vtt_curves.py) and
each fire's combustion air, every 10 s from lighting to 8 h 05 min: inputs/heater_output.csv, which the
heater condition (scripts/heater_code.txt) and the intake's flow table (template/<house>/0/U) were built from.
Run: python3 scripts/heater_table.py (from the case folder)"""
import numpy as np
from pathlib import Path
from vtt_curves import q1, LHV

def periodic(t_h, t50, s, loads, kg, eta):
    E = kg * LHV * eta * 1e3  # W h per load
    return sum(sum(q1(t_h + 24 * d - l, t50, s) for l in loads) for d in range(0, 8)) * E

t = np.arange(0, 8 * 3600 + 300 + 1, 10.0)
h = t / 3600
mas = periodic(h, 10.52, 2.68, [0, 1, 2], 6.0, 0.80)
sto = periodic(h, 2.30, 2.50, [0, 1, 2, 3], 2.45, 0.75)
mc = np.where(h < 3.0, 0.0175, 0.0)
sc = np.where(h < 4.5, 0.0059, 0.0)
out = Path(__file__).resolve().parents[1] / "inputs/heater_output.csv"
with open(out, "w") as f:
    f.write("# t_s, masonry_W, stove_W, masonry_combustion_air_kg_s, stove_combustion_air_kg_s\n")
    f.write("# heat to the room from VTT Technology 191 (2014) log-normal curves, periodic daily state; see the brief\n")
    for r in zip(t, mas, sto, mc, sc):
        f.write(f"{r[0]:.0f}, {r[1]:.2f}, {r[2]:.2f}, {r[3]:.4f}, {r[4]:.4f}\n")
w = t <= 8 * 3600
integ = lambda y: float(np.sum(0.5 * (y[1:] + y[:-1]) * np.diff(t[w]))) / 3.6e6
print(f"rows {len(t)}; 0-8 h: masonry {integ(mas[w]):.2f} kWh, stove {integ(sto[w]):.2f} kWh;"
      f" at 0: {mas[0]:.0f} / {sto[0]:.0f} W; max {mas.max():.0f} / {sto.max():.0f} W")
