#!/usr/bin/env python3
"""Subject 105 (18 Dec 2026): a wall convector (the habit) against a flat infrared panel (the hack), the same power, on
the outside wall under the window of the same living room on a cold day, a person seated in the middle.

    python3 design.py        # writes design.json beside this file

A 2-D vertical section through the window, the heater and the seated person, per metre of the room's width.
Metres; x from the outside wall's inner face into the room, y up from the floor. Sources: the README's Sources.
Nothing here was chosen from a result.
"""
import json
import math
import os

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
K_ = 273.15
SIGMA = 5.670e-8
RHO_CP_AIR = 1.21 * 1005.0

# ---- the room (sizes ours) ------------------------------------------------------------------------------------------
D, H, W = 4.8, 2.4, 3.6           # depth from the outside wall, height, width out of the plane: a 17.3 m2 living room
T_ROOM, T_OUT = 16.0, 0.0         # start at the 16 C night setback (51's and 54's figure), 0 C outdoors
RSI = 0.13                        # inside surface resistance, EN ISO 6946
GLASS = dict(y=(0.95, 2.10), U=2.8, eps=0.837)   # double glazing, 72's and 54's glass (h 4.403 W/m2K to outdoors)
PLASTER, BRICK = (0.5, 1.3e6), (0.77, 1.7e6)     # 99's materials (k, rho cp)
U_WALL = 1 / (RSI + 0.013 / PLASTER[0] + 0.225 / BRICK[0] + 0.04)   # 225 mm solid brick, 13 mm plaster, 99's rule

# ---- the heaters (the README's Sources, the two heaters) ---------------------------------------------------
P = 1000.0                        # W, both heaters at full from t = 0: the PLX100E's rating, the XLS1100W at 91% of its 1100 W
PANEL = dict(width=1.55, height=0.60, depth=0.05, mass=18.0, cp=900.0, y0=0.20, eps=0.95,
             model="Herschel Select XLS1100W, landscape, aluminium face 600 x 1550 mm, 16 mm thick, 50 mm from the wall")
CONV = dict(width=0.62, height=0.43, depth=0.108, y0=0.15, mass=5.9, radiant_share=0.10,
            model="Dimplex PLX100E, 1.00 kW, finned sheathed element, inlet slots in the base, louvred outlet at the top front")
PERSON = dict(x=D / 2, seat=0.45, heights=(0.1, 0.6, 1.1), weights=(1, 2, 1))   # ISO 7726 seated heights

P_PER_M = P / W                   # W per metre of section, the room's real heat per metre of its width


def glass_h_out():
    """The film to outdoors behind the glass that gives U 2.8 with the solver's own inside film."""
    return 1 / (1 / GLASS["U"] - RSI)


def face_start(U):
    """Steady inner-face temperature at the start, (T_room - Ts) = U Rsi (T_room - T_out)."""
    return T_ROOM - U * RSI * (T_ROOM - T_OUT)


def panel_temperature(q, t_air, t_rad, eps, height):
    """A vertical plate giving q W/m2 to air at t_air (laminar natural convection, h = 1.42 (dT/L)^0.25, the
    ASHRAE simplified vertical-plate correlation) and radiating to surroundings at t_rad."""
    def out(ts):
        dt = max(ts - t_air, 1e-6)
        return 1.42 * (dt / height) ** 0.25 * dt + eps * SIGMA * ((ts + K_) ** 4 - (t_rad + K_) ** 4)
    a, b = t_air, t_air + 400
    for _ in range(200):
        m = 0.5 * (a + b)
        a, b = (m, b) if out(m) < q else (a, m)
    ts = 0.5 * (a + b)
    dt = ts - t_air
    conv = 1.42 * (dt / height) ** 0.25 * dt
    return ts, conv, q - conv


def irradiance_rect_on_sphere(T_src, T_bg, w, h, dist, n=400):
    """Mean radiant temperature of a small black sphere at `dist` in front of the centre of a w x h black-ish rectangle
    at T_src, everything else at T_bg: MRT^4 = T_bg^4 + (T_src^4 - T_bg^4) Omega / (4 pi)."""
    xs = (np.arange(n) + 0.5) / n * w - w / 2
    ys = (np.arange(n) + 0.5) / n * h - h / 2
    X, Y = np.meshgrid(xs, ys)
    r2 = X ** 2 + Y ** 2 + dist ** 2
    omega = np.sum(dist / r2 ** 1.5) * (w / n) * (h / n)
    f = omega / (4 * math.pi)
    return ((T_bg + K_) ** 4 + f * ((T_src + K_) ** 4 - (T_bg + K_) ** 4)) ** 0.25 - K_, f


def irradiance_strip_on_sphere(T_src, T_bg, y0, y1, x, y):
    """The same for an infinitely long strip (the 2-D section's panel) seen from (x, y): the share of directions that
    meet it is its in-plane angle over 2 pi."""
    a = math.atan2(y1 - y, x) - math.atan2(y0 - y, x)
    f = a / (2 * math.pi)
    return ((T_bg + K_) ** 4 + f * ((T_src + K_) ** 4 - (T_bg + K_) ** 4)) ** 0.25 - K_, f


def radiant_check():
    """How far the 2-D section's panel, carrying the room's real power per metre of width, shines on the seated person
    compared with the real 3-D panel at its real power. Both against 16 C surroundings."""
    a_real = PANEL["width"] * PANEL["height"]
    ts_real, c_real, r_real = panel_temperature(P / a_real, T_ROOM, T_ROOM, PANEL["eps"], PANEL["height"])
    ts_2d, c_2d, r_2d = panel_temperature(P_PER_M / PANEL["height"], T_ROOM, T_ROOM, PANEL["eps"], PANEL["height"])
    yc = PANEL["y0"] + PANEL["height"] / 2
    out = dict(real=dict(face_C=ts_real, conv_W_m2=c_real, rad_W_m2=r_real, radiant_share=r_real / (P / a_real)),
               section=dict(face_C=ts_2d, conv_W_m2=c_2d, rad_W_m2=r_2d, radiant_share=r_2d / (P_PER_M / PANEL["height"])),
               at_person={})
    x = PERSON["x"] - PANEL["depth"]
    for yh in PERSON["heights"]:
        # the real panel's centre is off the person's height; shift the rectangle by integrating over the offset
        n = 400
        xs = (np.arange(n) + 0.5) / n * PANEL["width"] - PANEL["width"] / 2
        ys = PANEL["y0"] + (np.arange(n) + 0.5) / n * PANEL["height"] - yh
        X, Y = np.meshgrid(xs, ys)
        r2 = X ** 2 + Y ** 2 + x ** 2
        f3 = np.sum(x / r2 ** 1.5) * (PANEL["width"] / n) * (PANEL["height"] / n) / (4 * math.pi)
        mrt3 = ((T_ROOM + K_) ** 4 + f3 * PANEL["eps"] * ((ts_real + K_) ** 4 - (T_ROOM + K_) ** 4)) ** 0.25 - K_
        mrt2, f2 = irradiance_strip_on_sphere(ts_2d, T_ROOM, PANEL["y0"], PANEL["y0"] + PANEL["height"], x, yh)
        mrt2 = ((T_ROOM + K_) ** 4 + f2 * PANEL["eps"] * ((ts_2d + K_) ** 4 - (T_ROOM + K_) ** 4)) ** 0.25 - K_
        out["at_person"][f"{yh:.1f}"] = dict(share_3d=f3, mrt_rise_3d=mrt3 - T_ROOM, share_2d=f2, mrt_rise_2d=mrt2 - T_ROOM,
                                             ratio_2d_to_3d=(mrt2 - T_ROOM) / (mrt3 - T_ROOM))
    w = PERSON["weights"]
    r3 = sum(wi * out["at_person"][f"{h:.1f}"]["mrt_rise_3d"] for wi, h in zip(w, PERSON["heights"])) / sum(w)
    r2 = sum(wi * out["at_person"][f"{h:.1f}"]["mrt_rise_2d"] for wi, h in zip(w, PERSON["heights"])) / sum(w)
    out["seated_mean"] = dict(mrt_rise_3d=r3, mrt_rise_2d=r2, ratio=r2 / r3,
                              note="ISO 7726 seated weights 1:2:1 at 0.1, 0.6 and 1.1 m")
    yc  # noqa: B018
    return out


def design():
    hg = glass_h_out()
    d = dict(
        units="m, K; per metre of the room's width",
        room=dict(x=(0.0, D), y=(0.0, H), width_out_of_plane=W, T_start_K=T_ROOM + K_, T_out_K=T_OUT + K_),
        glass=dict(x=0.0, y=GLASS["y"], h_out=hg, Ta=T_OUT + K_, emissivity=GLASS["eps"], nLayers=0,
                   note="radLayerWall with nLayers 0, a film h to 0 C outdoors; the solver adds the inside film"),
        outside_wall=dict(x=0.0, y=[(0.0, GLASS["y"][0]), (GLASS["y"][1], H)], U_real=U_WALL,
                          T_start_C=face_start(U_WALL), layer=dict(thickness=0.05, conductivity=PLASTER[0], rhoCp=PLASTER[1]),
                          note="storing plaster layer, adiabatic back, starting at the face temperature its U gives"),
        floor=dict(thickness=0.019, conductivity=0.106, rhoCp=1237411.2, emissivity=0.9, note="72's wood floor"),
        ceiling=dict(thickness=0.0127, conductivity=0.1587, rhoCp=723991.0, emissivity=0.9, note="72's gypsum"),
        inner_wall=dict(x=D, thickness=0.05, conductivity=PLASTER[0], rhoCp=PLASTER[1], emissivity=0.9),
        power=dict(P_W=P, per_metre_W=P_PER_M),
        panel=dict(x=(0.0, PANEL["depth"]), y=(PANEL["y0"], PANEL["y0"] + PANEL["height"]), **PANEL,
                   q_face_W_m2=P_PER_M / PANEL["height"], face_Q_W_per_m=P_PER_M,
                   layer=dict(thickness=0.016, conductivity=200.0,
                              rhoCp=PANEL["mass"] * PANEL["cp"] / (PANEL["width"] * PANEL["height"] * 0.016)),
                   T_start_K=panel_temperature(P_PER_M / PANEL["height"], T_ROOM, T_ROOM, PANEL["eps"], PANEL["height"])[0] + K_,
                   note="front face x 0.05 heated; edges and back adiabatic"),
        convector=dict(x=(0.0, CONV["depth"]), y=(CONV["y0"], CONV["y0"] + CONV["height"]), **CONV,
                       channel=dict(x=(0.0, 0.098), y=(0.15, 0.57), note="air; open at its base y 0.15 (the inlet slots)"),
                       front_sheet=dict(x=(0.098, 0.108), y=(0.15, 0.53), room_face_Q_W_per_m=0.2 * P_PER_M,
                                        note="solid; its room face (x 0.108) gives a fifth of the power, its channel side adiabatic"),
                       grille=dict(x=0.108, y=(0.53, 0.57), note="open, the outlet at the top front"),
                       lid=dict(x=(0.0, 0.108), y=(0.57, 0.58), note="solid, adiabatic"),
                       element=dict(x=(0.01, 0.088), y=(0.20, 0.30), Q_W_per_m=0.8 * P_PER_M,
                                    note="porous zone with a fixed heat source; resistance as 72's convector fins")),
        person=dict(x=PERSON["x"], seat_y=PERSON["seat"], sensor_heights=PERSON["heights"], weights=PERSON["weights"],
                    note="drawn, not meshed; operative temperature (T_air + T_mrt)/2, T_mrt = (G/(4 sigma))^0.25"),
        radiant_check=radiant_check(),
    )
    return d


if __name__ == "__main__":
    d = design()
    with open(os.path.join(HERE, "design.json"), "w") as f:
        json.dump(d, f, indent=1, default=float)
    print(json.dumps(d["radiant_check"], indent=1, default=lambda v: round(float(v), 4)))
    print("U wall", round(U_WALL, 3), "wall face", round(face_start(U_WALL), 2), "glass h_out", round(glass_h_out(), 3),
          "glass face", round(face_start(GLASS["U"]), 2))
