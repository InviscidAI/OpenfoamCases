"""VTT Technology 191 (2014), Table 2 and Table 13: the log-normal heat
release of a fast stove and a slow (storing) heater, each load releasing its net heat as
q(t) = E/(t ln(s) sqrt(2 pi)) exp(-(ln t - ln t50)^2 / (2 ln(s)^2)), t from that load's ignition.
Checked against VTT's Figure 5 example (t50 11.9 h, s 2.65: peak 4.6, half 14.3, quarter 24.2 h measured).
Applies VTT's firing schedules (Table 13, firing from 18:00) every day until periodic, and gives
each heater's output and heat in an 8 h window from lighting.
Run: python3 scripts/vtt_curves.py (from the case folder; prints the table quoted in the README)"""
import math
import numpy as np

def q1(t, t50, s):
    t = np.asarray(t, float); out = np.zeros_like(t); m = t > 0
    ls = math.log(s)
    out[m] = np.exp(-(np.log(t[m]) - math.log(t50)) ** 2 / (2 * ls * ls)) / (t[m] * ls * math.sqrt(2 * math.pi))
    return out

def integ(y, x):
    return float(np.sum(0.5 * (y[1:] + y[:-1]) * np.diff(x)))

LHV = 4.1  # kWh per kg at 20% moisture (UK Forest Research; VTT)

if __name__ == "__main__":
    dt = 0.001
    t = np.arange(0, 48, dt)
    LHV = 4.1  # kWh per kg at 20% moisture (UK Forest Research; VTT)
    print("single load, peak/half/quarter of the peak (h):")
    for name, t50, s in (("VTT Fig. 5 example", 11.9, 2.65), ("fast (stove)", 2.30, 2.50), ("slow (heater)", 10.52, 2.68)):
        p = q1(t, t50, s); i = p.argmax(); r = p / p.max()
        print(f"  {name:20s} t50 {t50:5.2f} s {s:4.2f}: {t[i]:.2f} / {t[i+np.argmax(r[i:]<.5)]:.2f} / {t[i+np.argmax(r[i:]<.25)]:.2f}")

    CASES = {
        "heater 18 kg/day (6 kg at 0, 1, 2 h), eta 0.80": (10.52, 2.68, [0, 1, 2], 6.0, 0.80),
        "heater 9 kg/day (3 kg at 0, 1, 2 h), eta 0.80": (10.52, 2.68, [0, 1, 2], 3.0, 0.80),
        "stove 18 kg/day (4.5 kg at 0, 1, 2, 3 h), eta 0.75": (2.30, 2.50, [0, 1, 2, 3], 4.5, 0.75),
        "stove 9 kg/day (2.25 kg at 0, 1, 2, 3 h), eta 0.75": (2.30, 2.50, [0, 1, 2, 3], 2.25, 0.75),
    }
    for name, (t50, s, loads, kg, eta) in CASES.items():
        E = kg * LHV * eta
        today = sum(q1(t - l, t50, s) for l in loads) * E
        past = sum(sum(q1(t + 24 * d - l, t50, s) for l in loads) for d in range(1, 8)) * E
        tot = today + past
        w8 = t <= 8.0
        print(f"\n{name}: {E*len(loads):.1f} kWh a day to the room")
        print(f"  at lighting {tot[0]:.2f} kW (all from earlier days); peak {tot.max():.2f} kW at {t[tot.argmax()]:.2f} h")
        print(f"  heat in 0-8 h: {integ(tot[w8], t[w8]):.1f} kWh (today's fire {integ(today[w8], t[w8]):.1f}, earlier days {integ(past[w8], t[w8]):.1f});"
              f" 8-24 h: {integ(tot[(t>=8)&(t<=24)], t[(t>=8)&(t<=24)]):.1f} kWh")
        print("  h:  " + " ".join(f"{h:>5}" for h in (0, 0.5, 1, 2, 3, 4, 5, 6, 7, 8, 12, 16, 20, 23.9)))
        print("  kW: " + " ".join(f"{tot[int(round(h/dt))]:5.2f}" for h in (0, 0.5, 1, 2, 3, 4, 5, 6, 7, 8, 12, 16, 20, 23.9)))
