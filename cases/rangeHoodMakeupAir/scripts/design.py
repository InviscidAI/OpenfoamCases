#!/usr/bin/env python3
"""Subject 101 (13 Dec 2026; rework 14 Dec 2026): a range hood in a tight winter house with every window shut (the
habit) against the same hood with a tilt-and-turn window tilted open for make-up air (the hack).

Rework, 14 Dec 2026 (operator's review): the window is a tilt-and-turn window on tilt (bottom-hinged, top tipped into
the room), not a lifted sash; its free area is EN 15242:2007's for a bottom-hung window at the tilt angle that Roto
NT's standard 140 mm tilt gives this sash; the hood's two operating points and the leak band are re-derived for it.
The person sits at the dining table, not on the sofa.

    python3 scripts/design.py   # writes scripts/design.json and prints it

Every number is per metre of the 2-D section (the open-plan room is W = 4.0 m wide out of the section) unless it
says 'real'. The sources are named in the comments below and listed in the case's README.

The hood's fan and the house's envelope settle at the flow where the fan's pressure equals the house's
depressurisation. That operating point is solved here, by hand, for each run, from a published fan curve and a
leakage curve for the house, and the CFD imposes the resulting flow at the hood's duct. Nothing is chosen to make a
run win: the fan, the house and the window's opening are the sources' figures, and the two runs differ only in the
cracked window.

The house's leakage Q = C dp^n (n = 0.65) is put in the section as one porous band low in the outside wall. A
Darcy-Forchheimer band is linear plus quadratic in velocity, so its two coefficients are fitted through the leakage
curve at the two runs' own depressurisations: the band passes exactly the house's leakage flow in both runs. The
window's crack is a sharp-edged opening (Cd 0.6), quadratic only.
"""
import json
import math
import os

# ---- the room (the 2-D section is vertical, through the range, the hood, the room's length and the sofa) ----
L, H, W = 8.0, 2.44, 4.0          # range wall (x = 0) to outside wall (x = L); 8 ft ceiling; width out of the plane
WALL = 0.30                       # the outside wall's thickness (a Passive House wall)
K_ = 273.15
T_IN, T_OUT = 20.0, 0.0
RHO_IN = 1.0e5 / (287.05 * (T_IN + K_))
RHO_OUT = 1.0e5 / (287.05 * (T_OUT + K_))
CFM = 0.000471947                 # m3/s per cfm
INWC = 249.089                    # Pa per inch of water
FT3 = 0.0283168

# ---- sourced inputs (the README lists them) ----
# Broan 43000 series, 30 in under-cabinet hood, high speed, 7 in round duct (spec sheet 99042442G, 2023): 260 cfm in
# open air, 240 at 0.1 in. w.c., 100 at 0.25 in. The shut-off is the straight line through the last two points
# (0.357 in.); neither run's operating point reaches past 0.25 in., so it is never used.
FAN_CURVE = [(0.0, 260.0), (0.10, 240.0), (0.25, 100.0), (0.357, 0.0)]
# The duct: HVI rates hoods at 0.1 in. as a typical installation, so the duct takes 0.1 in. at 240 cfm (quadratic).
DUCT_INWC_AT = (0.10, 240.0)
# The house: 2,000 sq ft, 8 ft ceilings, sealed to the Passive House limit 0.6 ACH50 (PHI; PHIUS tests the same way),
# leakage exponent 0.65 (Chan, Joh and Sherman 2013, the ResDB mean).
HOUSE = dict(floor_ft2=2000.0, volume_m3=2000.0 * 8.0 * FT3, ach50=0.6, n=0.65,
             note="Passive House airtightness; at the US code's 3 ACH50 the same hood keeps 95% of its flow "
                  "with the windows shut (see 'sensitivity')")
# The window (rework): a tilt-and-turn window 0.9 m (36 in) wide and 1.2 m tall, sill 0.90 m to head 2.10 m, on tilt.
# Roto NT's stay arm limits the tilt to 80-140 mm ("Variabler Kippweitenbegrenzung (80 - 140 mm)", catalogue IMO 418,
# 10/2016, p. 20); 140 mm is its standard tilt (33's source: Roto's care guide, p. 6) and Winkhaus activPilot's
# "Kippoeffnungsweite 140 mm". The angle is asin(0.14 / 1.2). EN 15242:2007 gives the bottom-hung window's opening as
# A = Ck(alpha) Aw, Aw the fully opened window's area, Ck tabulated at 0, 5, 10, ... degrees (Figure 4 in Balmus, TU
# Wien 2017, p. 13, "source: EN15242:2007"); Ck here is interpolated linearly in that table. The house pulls the
# outdoor air in one way through it, so it is an orifice of that area with Cd 0.61, the rectangular opening's value
# (SBE16 Hamburg, "Facade design for night cooling": "the discharge coefficient is 0.61").
EN15242_CK = [(0, 0.00), (5, 0.09), (10, 0.17), (15, 0.25), (20, 0.33), (25, 0.39), (30, 0.46), (45, 0.62),
              (60, 0.74), (90, 0.90), (180, 1.00)]
TILT = dict(width_m=0.90, height_m=1.20, sill_m=0.90, swing_m=0.14, cd=0.61)
TILT["alpha_deg"] = math.degrees(math.asin(TILT["swing_m"] / TILT["height_m"]))
TILT["ck"] = next(c0 + (c1 - c0) * (TILT["alpha_deg"] - a0) / (a1 - a0)
                  for (a0, c0), (a1, c1) in zip(EN15242_CK, EN15242_CK[1:]) if a0 <= TILT["alpha_deg"] <= a1)
TILT["area_m2"] = TILT["ck"] * TILT["width_m"] * TILT["height_m"]
# Check, not used: the clear gaps of a solid 80 mm sash, 50 mm of it behind the frame's face when shut (33's sash, from
# Maas, Schmidt and Hauser's clear opening of two thirds of the swing): a 90 mm top gap across the width and two side
# triangles that open above 0.43 m up the sash.
_top = TILT["swing_m"] - 0.05
TILT["gaps_check_m2"] = _top * TILT["width_m"] + 2 * 0.5 * (TILT["height_m"] - 0.05 / TILT["swing_m"] * TILT["height_m"]) * _top
CRACK = dict(width_m=TILT["width_m"], opening_m=TILT["area_m2"] / TILT["width_m"], cd=TILT["cd"])
PM25_MG_PER_MIN = 1.5             # frying, arithmetic mean of 160 tests in 6 studies (Hu, Singer and Logue, LBNL 2012)
PAN_HEAT_W = 1300.0               # heat into the air from the pan and burner (11's sourced figure, Walker et al.)

LEAK_BAND = dict(x=(L, L + WALL), y=(0.00, 0.04))    # the sill plate and rim, at the floor of the outside wall
# The tilted window's band (rework): through the wall where the real tilted sash's gaps are open, from 0.43 m up the
# sash (where the side gaps open) to the head (the top gap): y 1.33-2.10. Below it the sash's lower part sits shut in
# the frame. The sash itself is meshed as a solid in the room in front of it, hinged at the sill, top 0.14 m in.
CRACK_BAND = dict(x=(L, L + WALL), y=(1.33, 2.10))


def fan_q(p_inwc):
    for (p0, q0), (p1, q1) in zip(FAN_CURVE, FAN_CURVE[1:]):
        if p_inwc <= p1:
            return q0 + (q1 - q0) * (p_inwc - p0) / (p1 - p0)
    return 0.0


def house_q(dp, ach50=None):
    c50 = (ach50 or HOUSE["ach50"]) * HOUSE["volume_m3"] / 3600.0
    return c50 * (dp / 50.0) ** HOUSE["n"]


def crack_q(dp):
    return CRACK["cd"] * CRACK["width_m"] * CRACK["opening_m"] * math.sqrt(2 * dp / RHO_OUT)


def house_dp(q_room_m3s, with_crack, ach50=None):
    """Depressurisation (Pa) at which the envelope lets in, as outdoor air, the mass the hood takes out."""
    lo, hi = 0.0, 1000.0
    for _ in range(200):
        dp = 0.5 * (lo + hi)
        q_env = house_q(dp, ach50) + (crack_q(dp) if with_crack else 0.0)
        if q_env * RHO_OUT > q_room_m3s * RHO_IN:
            hi = dp
        else:
            lo = dp
    return 0.5 * (lo + hi)


def operating_point(with_crack, ach50=None):
    kd = DUCT_INWC_AT[0] / DUCT_INWC_AT[1] ** 2
    lo, hi = 0.0, FAN_CURVE[0][1]
    for _ in range(200):
        q = 0.5 * (lo + hi)
        p = kd * q * q + house_dp(q * CFM, with_crack, ach50) / INWC
        if fan_q(p) > q:
            lo = q
        else:
            hi = q
    q = 0.5 * (lo + hi)
    dp = house_dp(q * CFM, with_crack, ach50)
    return q, dp, kd * q * q


def design():
    out = {"room_real": dict(length=L, height=H, width=W, wall=WALL,
                             note="open-plan kitchen and living room of a sealed house; the range and its hood on "
                                  "the interior wall at x = 0, the outside wall with the window at x = L")}
    runs = {}
    for name, crack in (("shut", False), ("tilted", True)):
        q_cfm, dp, duct = operating_point(crack)
        q = q_cfm * CFM
        q_leak = house_q(dp) * RHO_OUT / RHO_IN            # as room-air volume
        q_crack = crack_q(dp) * RHO_OUT / RHO_IN if crack else 0.0
        runs[name] = dict(dp_house_Pa=dp, duct_inwc=duct, total_static_inwc=duct + dp / INWC,
                          Q_hood_real_cfm=q_cfm, Q_hood_real_m3s=q, Q_hood_real_m3h=q * 3600,
                          Q_per_m_m3s=q / W, Q_leak_real_m3s=q_leak, Q_crack_real_m3s=q_crack,
                          share_through_crack=q_crack / q,
                          outdoor_in_per_m_m3s=dict(leak=house_q(dp) / W, crack=(crack_q(dp) / W if crack else 0.0)))
    out["runs"] = runs
    out["ratio_shut_to_tilted"] = runs["shut"]["Q_hood_real_cfm"] / runs["tilted"]["Q_hood_real_cfm"]
    out["sensitivity"] = {}
    for a in (3.0, 1.5, 0.6, 0.39):
        s_, c_ = operating_point(False, a), operating_point(True, a)
        out["sensitivity"][f"{a} ACH50"] = dict(shut_cfm=s_[0], shut_Pa=s_[1], tilted_cfm=c_[0], tilted_Pa=c_[1],
                                                ratio=s_[0] / c_[0])

    # the shortest tilt Roto NT's stay allows, 80 mm, for comparison (not used)
    keep = CRACK["opening_m"]
    a80 = math.degrees(math.asin(0.08 / TILT["height_m"]))
    ck80 = next(c0 + (c1 - c0) * (a80 - a0) / (a1 - a0) for (a0, c0), (a1, c1) in zip(EN15242_CK, EN15242_CK[1:])
                if a0 <= a80 <= a1)
    CRACK["opening_m"] = ck80 * TILT["height_m"]
    q80, dp80, _ = operating_point(True)
    CRACK["opening_m"] = keep
    out["sensitivity"]["tilt 80 mm (0.6 ACH50)"] = dict(alpha_deg=a80, ck=ck80, tilted_cfm=q80, tilted_Pa=dp80,
                                                        ratio=runs["shut"]["Q_hood_real_cfm"] / q80)

    # leak band: dp = a v + b v^2 through both runs' points; v is the superficial velocity of outdoor air in the band
    h = LEAK_BAND["y"][1] - LEAK_BAND["y"][0]
    pts = [(r["outdoor_in_per_m_m3s"]["leak"] / h, r["dp_house_Pa"]) for r in runs.values()]
    (v1, p1), (v2, p2) = pts
    b = (p2 / v2 - p1 / v1) / (v2 - v1)
    a = p1 / v1 - b * v1
    T = T_OUT + K_
    mu = 1.458e-6 * T ** 1.5 / (T + 110.4)          # Sutherland, as OpenFOAM's default air
    out["leak_band"] = dict(LEAK_BAND, height_m=h, thickness_m=WALL, points_v_dp=pts, a=a, b=b, mu_out=mu,
                            # explicitPorositySource DarcyForchheimer: grad p = -(mu d + 0.5 rho |U| f) U
                            d=a / (mu * WALL), f=2 * b / (RHO_OUT * WALL),
                            check_dp_Pa=None, check_Q_per_m=None,
                            note="the house's leaks, at the floor of the outside wall; the same in both runs")
    # check point: the shut run's own depressurisation; the band must pass the house's leakage there
    c = runs["shut"]["dp_house_Pa"]
    v = (-a + math.sqrt(a * a + 4 * b * c)) / (2 * b)
    out["leak_band"].update(check_dp_Pa=c, check_Q_per_m=v * h, check_Q_per_m_house_law=house_q(c) / W)
    # between the two points the fitted band and the power law differ; at 10 Pa:
    v10 = (-a + math.sqrt(a * a + 40 * b)) / (2 * b)
    out["leak_band"]["at_10Pa_band_vs_law"] = [v10 * h, house_q(10.0) / W]

    hc = CRACK_BAND["y"][1] - CRACK_BAND["y"][0]
    a_cr = CRACK["width_m"] * CRACK["opening_m"]
    kb = 0.5 * RHO_OUT * (hc * W / (CRACK["cd"] * a_cr)) ** 2
    dpc = round(runs["tilted"]["dp_house_Pa"], 2)
    out["crack_band"] = dict(CRACK_BAND, height_m=hc, thickness_m=WALL, free_area_real_m2=a_cr,
                             free_area_per_m=a_cr / W, cd=CRACK["cd"], b=kb, d=0.0, f=2 * kb / (RHO_OUT * WALL),
                             check_dp_Pa=dpc, check_Q_per_m=crack_q(dpc) / W,
                             note="the tilted window's frame, open in the 'tilted' run (the sash meshed in front of "
                                  "it); in the 'shut' run there is no band: the window is glass in the wall")
    out["tilt"] = dict(TILT, gaps_check_vs_en15242=TILT["gaps_check_m2"] / TILT["area_m2"],
                       swing_in=TILT["swing_m"] / 0.0254,
                       note="Roto NT's standard 140 mm tilt on a 1.2 m sash; EN 15242 Ck(alpha) x Aw, Cd 0.61")
    # the first build's sash slot, for comparison: 0.09 m2 free at Cd 0.6
    out["first_build_slot_effective_m2"] = 0.09 * 0.6
    out["tilted_effective_m2"] = TILT["area_m2"] * TILT["cd"]
    E = PM25_MG_PER_MIN * 1e-6 / 60.0 / W
    out["smoke"] = dict(pm25_mg_per_min_real=PM25_MG_PER_MIN, pm25_kg_per_s_per_m=E, tracer_source_kg_per_s_per_m=1e-6,
                        ugm3_per_tracer_times_rho=E / 1e-6 * 1e9,
                        note="tracer 'smoke' is a mass fraction released at 1e-6 kg/s per metre; PM2.5 in ug/m3 = "
                             "smoke * rho * ugm3_per_tracer_times_rho")
    out["pan"] = dict(heat_W_real=PAN_HEAT_W, heat_W_per_m=PAN_HEAT_W / W)
    out["glass"] = dict(U_real=0.8, face_C=T_IN - 0.8 * 0.13 * (T_IN - T_OUT),
                        note="triple glazing of a Passive House, room face from U Rsi (EN ISO 6946 Rsi 0.13)")
    out["sources"] = dict(fan_curve_inwc_cfm=FAN_CURVE, duct=DUCT_INWC_AT, house=HOUSE, crack=CRACK)
    return out


if __name__ == "__main__":
    d = design()
    p = os.path.join(os.path.dirname(os.path.abspath(__file__)), "design.json")
    with open(p, "w") as f:
        json.dump(d, f, indent=1)
    print(json.dumps(d, indent=1))
