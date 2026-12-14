#!/usr/bin/env python3
"""The heating, the walls, the openings and the extract of one home office (11 Dec 2026).

    python3 scripts/design.py        # writes scripts/design.json and prints it

Every number is per metre of the 2-D section (the room is 3.6 m wide out of the section) unless it says
'real'. The sources are in the README; the constructions, the radiator table, the valve and the furniture are
cases/newYearDoors' (its README's Sources): [1] the Stelrad Softline brochure, [2] Johra, Heiselberg and Le Dreau 2017,
[3] Ireland's TGD L 2002, [5] TGD L 2019 Table A1 and IES VE for the materials.

The room: an upper-floor home office in a flat or terraced house, 4.5 m from the outside wall's inner face to
the inner wall, 2.5 m high, 3.6 m wide; heated rooms above and below. The outside wall is 0.30 m with a
tilt-and-turn window 1.2 m wide and 1.35 m tall from a sill 0.85 m up; a Stelrad Softline Compact K1
600 x 800 under it [1]; a wall vent (through-wall background ventilator) behind the radiator. The dwelling
has a continuous extract (ADF 2021 extract-only), drawing the room's share of its whole-dwelling minimum,
0.3 l/s per m2 of floor, out under the room's door. Built like newYearDoors' house, to Ireland's TGD L 2002 [3]:
walls 0.27, windows 2.20 W/m2K. 0 C outside, 20 C inside.
"""
import json
import math
import os

W, D, H = 3.6, 4.5, 2.5
CW, RHO_CP_AIR = 4186.0, 1.2 * 1005
T_IN_DESIGN, T_OUT_DESIGN, T_OUT, T_SET = 21.0, -3.0, 0.0, 20.0
U_WALL, U_WIN = 0.27, 2.20
WIN_W, WIN_H, SILL = 1.2, 1.35, 0.85
GAP = 0.10                                   # the tilted sash's top, 0.10 m into the room (ours)
FLOOR = W * D
Q_EX = 0.3e-3 * FLOOR                        # m3/s real, ADF 2021 whole-dwelling minimum, room's share
EA_VENT = 5000e-6                            # m2, ADF 2021 background ventilator, extract-only systems
STELRAD_K1 = {800: 784.0}                    # W at dT50 [1], the smallest length in the sourced table
N_K1, KG_PER_M, L_PER_M = 1.29, 19.70, 3.25  # [1]
C_STEEL = 450.0
T_FLOW = 70.0
FMAX, XP, TAU_HEAD = 0.90 / 0.73, 2.0, 600.0  # airingRadiatorValve's Danfoss RA 2000 head on RA-N
CD = 0.6 * 65 / 113.4   # 0.34: the orifice sum with Cd 0.6 gives 113 m3/h for windowAiring's tilted window, whose 3-D solve gave 65


def root(f, a, b):
    fa = f(a)
    for _ in range(200):
        m = 0.5 * (a + b)
        fm = f(m)
        if (fm > 0) == (fa > 0):
            a, fa = m, fm
        else:
            b = m
    return 0.5 * (a + b)


def lmtd(tf, tr, ta):
    return (tf - tr) / math.log((tf - ta) / (tr - ta))


def design():
    out = {"room_real": dict(width=W, depth=D, height=H, floor_m2=FLOOR, volume_m3=FLOOR * H)}
    a_fac = W * H
    a_win = WIN_W * WIN_H
    UA_fab = a_win * U_WIN + (a_fac - a_win) * U_WALL          # floor, ceiling, inner wall to heated rooms
    UA_vent = Q_EX * RHO_CP_AIR
    UA = UA_fab + UA_vent
    phi_design = UA * (T_IN_DESIGN - T_OUT_DESIGN)
    L, q50 = 800, STELRAD_K1[800]
    q_design = q50 * (lmtd(70.0, 50.0, T_IN_DESIGN) / 50) ** N_K1
    crad = L / 1000 * (L_PER_M * CW + KG_PER_M * C_STEEL)
    qnom = phi_design / (CW * 20.0)
    ta, ts = 273.15 + T_SET, 273.15 + T_FLOW

    def output(trad, tair):
        return q50 * max(trad - tair, 0) ** N_K1 / 50 ** N_K1

    def water(trad, tair, q):
        ka = output(trad, tair) / (trad - tair)
        return CW * q * (1 - math.exp(-ka / (CW * q))) * (ts - tair)

    # the dial: at 20 C with the vent open (the hack's ordinary state) the valve passes the flow at which
    # the radiator gives the room's loss on this 0 C day; the same dial in both runs
    phi0 = UA * (T_SET - T_OUT)
    trad_eq = root(lambda t: output(t, ta) - phi0, ta + 1e-3, ts - 1e-6)
    q_eq = root(lambda q: water(trad_eq, ta, q) - phi0, 1e-7, 1.0)
    f_eq = q_eq / qnom
    tclose = ta + XP * f_eq

    def full(tair_c):
        tair = 273.15 + tair_c
        t = root(lambda t: water(t, tair, FMAX * qnom) - output(t, tair), tair + 0.01, ts - 1e-6)
        return output(t, tair)

    out["heat_real"] = dict(UA_fabric_W_per_K=UA_fab, UA_vent_W_per_K=UA_vent, design_loss_W=phi_design,
                            loss_at_20_0_with_vent_W=phi0, radiator_output_70_50_21_W=q_design,
                            oversize=q_design / phi_design)
    out["radiator"] = dict(
        name=f"Stelrad Softline Compact K1 600 x {L}", real=dict(Q50=q50, Crad=crad, qNom=qnom,
                                                                 full_flow_output_W={f"{c}C": full(c) for c in (20, 16, 12)}),
        Q50=q50 / W, n=N_K1, Crad=crad / W, qNom=qnom / W, Tsupply=ts, Tclose=tclose, Xp=XP, fMax=FMAX,
        tauSen=TAU_HEAD, f_at_20C=f_eq, TradInit=trad_eq, TradInit_C=trad_eq - 273.15, TsenInit=ta,
        power_at_t0_per_m=phi0 / W,
        roomMin=(0.0, 0.0, -1.0), roomMax=(D, H, 2.0),
        sensorPoint=(0.20, 0.69, 0.5), sensorRadius=0.04,
    )
    # the openings, per metre of section, as porous bands (bedroomDoorCO2's door-gap rule, f = 1/(L (Cd phi)^2))
    bands = []
    edges = [SILL + i * 0.25 for i in range(6)] + [SILL + WIN_H]        # 0.85 ... 2.10, 2.20
    for y0, y1 in zip(edges[:-1], edges[1:]):
        ym = 0.5 * (y0 + y1)
        side = 2 * GAP * (ym - SILL) / WIN_H / W          # free area per m of height per m of section
        head = (GAP * WIN_W / W) / (y1 - y0) if y1 == SILL + WIN_H else 0.0
        phi = side + head
        bands.append(dict(y=(round(y0, 3), round(y1, 3)), phi=phi, sides=side, head=head,
                          F=1 / (0.07 * (CD * phi) ** 2)))
    out["window_bands"] = dict(frame_x=(-0.10, -0.03), L=0.07, Cd=CD, bands=bands,
                               note="side triangles, linear from the hinge; head gap 0.10 x 1.2 m in the top band")
    out["vent"] = dict(EA_real_mm2=EA_VENT * 1e6, duct_y=(0.45, 0.55), duct_x=(-0.30, 0.0), L=0.30,
                       Cd_phi=EA_VENT / W / 0.10, F=1 / (0.30 * (EA_VENT / W / 0.10) ** 2), dp_at_extract_Pa=0.5 * 1.2 * (Q_EX / EA_VENT) ** 2)
    out["extract"] = dict(real_l_s=Q_EX * 1e3, per_m_m2_s=Q_EX / W, undercut=dict(x=D, y=(0.0, 0.010)))
    # walls (newYearDoors' sourced materials [5]): dense plaster 0.50 W/mK 1.3e6 J/m3K; block 1.33, 2.0e6;
    # plasterboard 0.16, 0.798e6; concrete 1.13, 2.0e6
    plaster, block, board, concrete = (0.50, 1.3e6), (1.33, 2.0e6), (0.16, 0.798e6), (1.13, 2.0e6)
    h_conv = 2.5
    r_inner = 0.013 / plaster[0] + 0.100 / block[0]
    u_strip = (WIN_W * U_WIN + (W - WIN_W) * U_WALL) / W   # the window band's face in a shut run: glass and wall, by width
    out["walls"] = dict(
        facade_layers=[(0.013, *plaster, 6), (0.030, *block, 6), (0.070, *block, 7)],
        facade_Rback=1 / U_WALL - 1 / h_conv - r_inner, facade_Rsi=1 / h_conv, Tback=273.15,
        window_strip_U=u_strip, window_strip_layers=[(0.004, 1.0, 2.0e6, 4)],
        window_strip_Rback=1 / u_strip - 1 / h_conv - 0.004 / 1.0, window_strip_Rsi=1 / h_conv,
        floor_layers=[(0.050, *concrete, 10), (0.150, *concrete, 8)], floor_Rback=0.10 + 0.17, floor_Tback=293.15,
        ceiling_layers=[(0.013, *plaster, 6), (0.150, *concrete, 8)], ceiling_Rback=0.10 + 0.17, ceiling_Tback=293.15,
        ceiling_Rsi=0.10, floor_Rsi=0.17,
        inner_layers=[(0.0125, *board, 8)], inner_back="adiabatic",
        side_layers=[(0.013, *plaster, 6), (0.100, *block, 6)], side_area_per_volume=2 / W, side_h=h_conv,
    )
    m_per_floor, rho_f, t_f = 40.0, 600.0, 0.04          # Johra et al. [2]
    out["furniture"] = dict(kg_per_m2_floor=m_per_floor, area_per_volume_of_zone=2 * m_per_floor / rho_f / t_f * D / ((D - 0.30) * 1.2),
                            zone=dict(x=(0.30, D), y=(0.0, 1.2)), layers=[(t_f / 2, 0.3, rho_f * 1400.0, 8)], h=h_conv)
    # held in each open band and the duct with k at 1e-10 (turbulence off), as the solved runs set them
    out["openings"] = dict(band_omega=10.0, duct_omega=4.9,
                           note="omega held in the open bands and the duct with k at 1e-10 (turbulence off), as the solved runs set it")
    return out


if __name__ == "__main__":
    d = design()
    p = os.path.join(os.path.dirname(os.path.abspath(__file__)), "design.json")
    json.dump(d, open(p, "w"), indent=1)
    print(json.dumps(d, indent=1))
