#!/usr/bin/env python3
"""The numbers the case is built from (written 13 Dec 2026, before the solve). Writes scripts/design.json.

Purifier: Levoit LAP-C401S-WUSR (the 400S body), US user manual HEAPAPLVSUS0076 (read 13 Dec 2026):
CADR 234 CFM / 398 m3/h, 27.4 x 27.4 x 52 cm, ideal room 363 ft2 / 34 m2 at 4.8 ACH, turbo for smoke
15-20 minutes, 15 in / 38 cm clearance on all sides. Inlets on the housing, outlets on the top (parts O, Q);
the extents of the inlet band and outlet ring below are ours.
Fan: ceilingFanWinter's axisymmetric fan, frozen as ceilingFanHighCeiling reused it (ceilingFanWinter's
config.sh and README): 60 in, actuator annulus r 0.15-0.76 m, 0.14 m thick, medium 1.70 m3/s, swirl 0.5.
Room: the purifier's own rated room, 363 ft2 under an 8 ft ceiling, as a round room of equal floor area.
"""
import json, math
from pathlib import Path

FT = 0.3048
CFM = FT**3 / 60.0
WEDGE_DEG = 5.0

area = 363 * FT**2
R = math.sqrt(area / math.pi)
H = 8 * FT

pur_r, pur_h = 0.274 / 2, 0.52
Q = 234 * CFM                       # m3/s, the manual's CADR (all air leaving the outlet is clean)
out_r0, out_r1 = 0.05, 0.12         # ours: the top grille ring around the display
in_z0, in_z1 = 0.03, 0.40           # ours: the perforated band of the housing
out_A = math.pi * (out_r1**2 - out_r0**2)
in_A = 2 * math.pi * pur_r * (in_z1 - in_z0)

fan = dict(r_hub=0.15, r_tip=0.76, z0=2.14, z1=2.28, Q=1.70, swirl=0.5)
fan_A = math.pi * (fan['r_tip']**2 - fan['r_hub']**2)
fan['Uz'] = fan['Q'] / fan_A
fan['Utheta'] = fan['swirl'] * fan['Uz']

V_room = math.pi * R**2 * H
V_pur = math.pi * pur_r**2 * pur_h
V_air = V_room - V_pur
tau = V_air / Q

def mixed(t):
    return math.exp(-t / tau)

# The chart rule under perfect mixing (a forecast only): W passes if the line falls by >= 10 points of the
# 0-100 % axis over 0.75 W to W (a 20 s clip's last 5 s).
passing = [W for W in range(300, 1201, 30) if 100 * (mixed(0.75 * W) - mixed(W)) >= 10.0]

sofa = dict(r=[2.53, 2.93], z=[0.95, 1.25],
            note="seated head on a sofa against the wall: seat 0.9 m deep, head about 0.55 m from the wall")
frac = WEDGE_DEG / 360.0

out = dict(
    room=dict(area_m2=area, R_m=R, H_m=H, V_air_m3=V_air,
              cbe_fan_diameter_range_m=[0.2 * math.sqrt(area), 0.4 * math.sqrt(area)]),
    purifier=dict(r_m=pur_r, h_m=pur_h, Q_m3s=Q, Q_wedge_m3s=Q * frac,
                  outlet_r=[out_r0, out_r1], outlet_area_m2=out_A, outlet_U_ms=Q / out_A,
                  inlet_z=[in_z0, in_z1], inlet_area_m2=in_A, inlet_U_ms=Q / in_A, ramp_s=2.0,
                  ach=Q * 3600 / V_air),
    fan=dict(fan, area_m2=fan_A, Q_wedge_m3s=fan['Q'] * frac, direction="down (forward, summer mode)"),
    wedge_deg=WEDGE_DEG,
    tau_s=tau,
    mixed_left_pct={str(t): 100 * mixed(t) for t in (60, 120, 300, 600, 900, 1200)},
    mixed_passing_W_s=[passing[0], passing[-1]] if passing else None,
    sofa=sofa,
    standing_head=dict(r=[1.20, 1.60], z=[1.45, 1.75]),
    sofa_feet=dict(r=[2.53, 2.93], z=[0.0, 0.30]),
    under_ceiling=dict(r=[0.0, R], z=[H - 0.20, H]),
)
Path(__file__).with_suffix('.json').write_text(json.dumps(out, indent=1))
print(json.dumps(out, indent=1))
