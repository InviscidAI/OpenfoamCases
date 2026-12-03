# A masonry heater against a steel wood stove, heating the same open-plan room

A cold evening, -5 °C (23 °F) outside, and an open-plan ground floor at 16 °C (61 °F) with the air still. At 6 pm a fire
is lit in the heater that stands in the middle of the room. One camp says a masonry heater, which burns a hot, fast fire
and stores it in its heavy mass, gives the better heat: "you can rapidly burn a large charge of wood ... The heat is
stored in the masonry thermal mass, and then slowly radiates into your house for the next 18 to 24 hours" (the Masonry
Heater Association), and "Masonry heaters produce a calm, persistent, and gentle warmth" (Ken Matesz, a masonry heater
builder). The other says a steel stove warms a room at once: "your rooms heat up almost as soon as the stove is ignited"
(a UK stove and fuel retailer), while masonry heaters "cannot provide heat quickly from a cold start" (US DOE). This case
heats the same room twice over the same 8 h, once with a masonry heater and once with a steel wood stove, **with the same
heat going into the room over the 8 h** (not the same wood), each heater giving its heat on the measured release curve
for its type, and asks how warm the air is at head height for someone sitting down, and how even it is across the room.
It is about the air over one evening, not the warmth on the skin in front of either heater, the night after, wood, cost
or smoke.

    ./Allrun masonry   # a masonry heater in daily use, three 6 kg loads at 0, 1 and 2 h, 0-29,100 s
    ./Allrun stove     # a steel stove lit from cold, four 2.45 kg loads at 0, 1, 2 and 3 h, 0-29,100 s

**The result.** **The stove warms the room first, the two are level at 6 h, and the masonry heater keeps it warmer at 8
h.** Both rooms start at rest at 16.00 °C (61 °F). The mean air at seated head height (1.0-1.2 m over the whole room but
1 m round the heater) first falls in both, as the fires draw their combustion air out of the room and the same air comes in
at -5 °C under the front door: to 13.9 °C with the stove at 26 min and to 14.0 °C with the masonry heater at 55 min. The
stove's room is ahead by 0.1 K from 40 min, and its head-height air reads **64 °F against 59 at 2 h and 72 against 66 at 4
h**. As the stove's fire dies its room cools while the masonry heater's keeps warming, and at **6 h both read 70 °F**
(21.11 against 21.10 °C). At **8 h the masonry heater's room is at 71 °F (21.70 °C) and the stove's at 65 °F (18.11 °C)**,
the masonry heater still giving 3.7 kW and the stove 1.2 kW. Both get the same heat: **26.26 kWh from the masonry heater
and 26.07 kWh from the stove over the 8 h 05 min solved** (25.95 and 25.97 kWh over 0-8 h). **Neither room is more even at
head height**: the spread across it (the 10th to the 90th percentile) is 0.2-0.4 K in both throughout. **Both heaters
give about 60% of their heat as radiation** (59.5% masonry heater, 60.5% stove): the stove's small body at up to 184 °C
radiates as hard, for its heat, as the big block at up to 72 °C. Read [What it cannot](#what-it-cannot) before any number
here: **it is the same heat over 8 hours, not the same wood** (18 kg against 9.8 kg); **the masonry heater is in daily use
and the stove starts cold**; **the numbers are air temperatures, not the radiant warmth on a person**; **65% of each
heater's convection is a correlation added beside its surface**, because the 10 cm cells cannot carry a hot surface's
boundary layer; and there is one mesh per house.

The house and the heaters are new. The heat-storing wall condition (`src/radLayerWall`) is
[`radiatorCabinetTop`](../radiatorCabinetTop)'s, its `.C` byte for byte, with one read-only accessor added to its header
for the monitor; the heaters' heat comes from VTT's measured release curves (`scripts/vtt_curves.py`) through a coded
boundary condition (`scripts/heater_code.txt`); the radiation is fvDOM; and a small radiation-only solver
(`src/radCheck`) gives the runs their starting radiation.

## The house

x runs from the living end's window wall (x = 0) to the kitchen wall (x = 12), z across from the front wall (z = 0), y up;
metres.

| | value | from |
|---|---|---|
| the room | one open-plan ground floor, 12.0 x 7.0 m inside and 2.4 m high (84 m², 900 sq ft), living at the x = 0 end and dining and kitchen at the other; 196.34 m³ of air (masonry heater) and 197.65 m³ (stove) | ours |
| the heater | free-standing in the middle of the room, centred on x 6.0, z 3.5, as a masonry heater's builders advise ("a central location ... always preferred", the Masonry Heater Association's planning guide); its firebox door faces the living end (x = 5.5 for the masonry heater, 5.8 for the stove) | MHA |
| furniture | a sofa facing the heater with its back to the living window (x 2.0-3.0, z 2.4-4.6, seat 0.4 m, its back x 2.0-2.2 to 0.8 m, solid to the floor, 6.68 m² exposed); a dining-table top beyond the heater (x 8.0-9.4, z 3.0-4.0, 0.6-0.8 m, no legs); a kitchen counter along the far wall (x 11.4-12.0, z 1.0-6.0, 0.8 m high) | ours |
| windows | 13.96 m² of double glazing: one in the living end's wall (z 1.6-5.4, y 0.8-2.2) and four in the side walls (y 1.0-2.2); massless, a film of 2.021 W/m²K to -5 °C outside, which with an inside film of 0.13 m²K/W is U 1.6 W/m²K | ours (a 1990s-2000s house) |
| doors | the front door (z = 0, x 6.6-7.6, y 0.1-2.0) and the back door (x = 12, z 6.2-7.0), 3.5 m²; a film of 2.703 W/m²K to -5 °C, U 2.0 with the inside film | ours |
| outer walls | 12.5 mm gypsum (k 0.1587 W/m K, ρc 723,991 J/m³K) in 24 layers, behind it a film of 0.3667 W/m²K to -5 °C, about U 0.35 W/m²K in all | ours |
| floor | 50 mm screed (k 1.4, ρc 2,000,000) in 24 layers, behind it a film of 0.3667 W/m²K to the ground at 5 °C | ours |
| ceiling | 12.5 mm gypsum in 24 layers with an adiabatic back: it stores heat and loses none, as the upstairs is not modelled | ours |
| sofa, table, counter | 50 mm foam (0.04, 49,000) and 19 mm wood (0.106, 1,237,411), in 24 layers with adiabatic backs | ours |
| surfaces | every surface grey and diffuse at emissivity 0.9, the heaters' too | ours |
| air from outdoors | 0.40 air changes an hour of background leakage as a well-mixed exchange: every cell loses ρ (0.4/3600) cp (T - 268.15 K) of heat and no mass (`constant/fvOptions`, `heatLeak`; 520-720 W). The fire's combustion air leaves the room at the heater, and the same air comes in at a 1.0 x 0.10 m band at the foot of the front door (z = 0, x 6.6-7.6), open to the outdoor air's own pressure at each face's height, at -5 °C. A real house lets it in through many cracks; one band at a size the mesh can carry gives the same inflow in one place | ours |
| outdoors | -5 °C (268.15 K), still; the door band's radiation sees 268.15 K | ours |
| start | the air at rest at 289.15 K (16 °C) in hydrostatic balance, every room surface and its layers at 289.15 K, the heater's surface at 304.5 K (masonry heater, 31.4 °C) or 291.2 K (stove, 18.1 °C), the temperatures at which each gives its curve's heat at lighting in the brief's lumped estimate; the radiation at t = 0 is the converged field of that state | ours |

## The two heaters

The heat each gives the room over time is VTT's: VTT Technology 191 (2014) fits a log-normal curve to the CE-test
(EN 15250) measurements of real heaters and stoves, q(t) = E / (t ln s √(2π)) exp(-(ln t - ln t50)² / (2 ln² s)) for each
load of net heat E, t from that load's ignition, and gives t50 and s for a fast stove and a slow, storing heater (Table 2)
and their firing schedules (Table 13). `scripts/vtt_curves.py` checks the form against VTT's Figure 5 example (peak 4.6 h
and half 14.5 h, against the measured 14.3), applies the schedules every day until the state is periodic, and
`scripts/heater_table.py` writes `inputs/heater_output.csv`, each heater's watts and combustion air every 10 s from 0 to
29,100 s.

| | masonry heater | steel stove |
|---|---|---|
| kind | a heavy Finnish-type contraflow heater or German Grundofen, plastered or tiled: VTT's slow type | a medium non-catalytic steel stove of EPA-certified type with a glass door: VTT's fast type |
| size | 1.0 x 0.8 x 1.9 m, 7.60 m² of exposed surface and its 0.04 m² intake (ours, between a maker's 0.90 x 0.58 x 1.65 m of 1,450 kg and the MHA's larger examples) | 0.6 x 0.4 x 0.9 m, 2.00 m² and its intake (two European 6-7 kW data sheets: 905 x 558 x 405 mm and 982 x 550 x 360 mm); a solid box from the floor, no legs |
| wood | 18 kg a day, 6 kg at 0, 1 and 2 h (VTT's schedule for a storing heater; VTT's rule of about 1 kg of wood per 100 kg of a 1,500-1,800 kg heater) | 9.8 kg, 2.45 kg at 0, 1, 2 and 3 h (VTT's hourly stove schedule, with loads of 2.45 kg instead of 2.25 so that the heat in the 8 h equals the heater's) |
| efficiency, wood | 80% (VTT: 80-85% for new heaters); 4.1 kWh/kg, air-dried at 20% moisture (UK Forest Research; VTT gives the same) | 75% (a European 7 kW data sheet; EPA's default for non-catalytic stoves is 63%) |
| release | t50 10.52 h, s 2.68, one curve per load | t50 2.30 h, s 2.50 |
| heat to the room | **1.01 kW at lighting**, all of it from earlier days' fires; 2.31 kW at 2 h, a peak of 4.33 kW at 5.0 h, 3.73 kW at 8 h; 26.22 kWh in 0-8 h, of which 6.2 kWh from earlier days, and 32.7 kWh more over the next 16 h | 0.03 kW at lighting; 3.81 kW at 2 h, a peak of 5.84 kW at about 3.6 h, 1.17 kW at 8 h; 26.16 kWh in 0-8 h |
| combustion air | 0.0175 kg/s out of the room through the intake for 3 h (VTT: 7.5-10 m³ of air per kg of wood) | 0.0059 kg/s for 4.5 h (the 7 kW data sheet's flue-gas flow, 5.9 g/s) |
| the model's heat store | 27,000 J/K | 12,000 J/K |

**The same heat over the period, not the same wood.** By VTT's curves the masonry heater's 18 kg gives the room 26.2 kWh in
the 8 h from lighting and most of its fire's heat after them. A stove given the same 18 kg would put 48 kWh into the same 8 h,
nearly twice as much, and the case would compare two amounts of heat instead of two ways of giving it. So the stove gets the
9.8 kg that gives the same 26.2 kWh in the window, close to VTT's own 9 kg-a-day stove schedule.

**The masonry heater is in daily use; the stove starts cold.** A masonry heater fired every day still holds earlier days'
heat when it is lit, and gives 1.0 kW then by VTT's curve. Lit from cold, the MHA says, it "takes time and several full loads
of fuel to be heated up to normal operational temperatures", which is not how one is used. A stove that went out the night
before gives nothing at lighting. Both rooms start at the same 16 °C, cooler than a room heated the day before by the masonry
heater would be.

**What the heater is in the model.** Each heater is one surface patch at one uniform temperature Ts, behind it a small heat
store C (27,000 J/K for the masonry heater, 12,000 for the stove). At every step the store takes the curve's power P(t)
(interpolated in `inputs/heater_output.csv` at mid-step) and gives the room what the solve takes from the surface: Ts
advances by dt (P - Qconv - Qmakeup - Qrad) / C, so the surface temperature follows whatever gives the room the curve's
heat, a few minutes behind. The store is not the masonry's mass (1,800 kg of stone would be about 1.6 MJ/K); the slow
release of that mass is in VTT's curve, measured. The surface's temperature is the solve's answer, not an input: the
masonry heater's went 31.4, 46.8, 69.1, 71.9 and 67.9 °C at 0, 2, 4, 6 and 8 h, a few degrees above the MHA's 38-66 °C
"average surface temperatures" at its peak of 72.1 °C (5.4 h) and well under its 110 °C limit; the stove's went from
18.1 °C to 100.2 °C at 1 h, 184.1 °C at its peak (3.7 h) and 74.2 °C at 8 h, a mean over its whole body, under a maker's
177-288 °C for normal operation, read by a thermometer on the stove above its door.

The fire itself, its flue gases, the stove's connector pipe and the heater's chimney are not in the domain. The combustion
air leaves through a 0.2 x 0.2 m intake on the firebox side at y 0.4-0.6 (`flowRateOutletVelocity`, a table from the CSV),
taking room air at its own temperature.

## The model

`buoyantPimpleFoam` (OpenFOAM v2512), air a perfect gas (molar mass 28.96, Cp 1005 J/kg K, μ 1.82e-5 Pa s, Pr 0.71,
sensible enthalpy), k-ω SST with `buoyancyTurbSource` (`constant/fvOptions`) and wall functions (`kLowReWallFunction`,
`omegaWallFunction`, `nutkWallFunction`, `compressible::alphatJayatillekeWallFunction` with Prt 0.85); `limitedLinearV 1`
for momentum, `limitedLinear 1` for energy, bounded upwind for k and ω, Euler in time; one outer and two pressure
correctors, p_rgh by GAMG to 1e-7, adaptive steps at Courant 2 with at most 0.5 s (the monitor shortens a step to land on
each plane write; the longest steps were 0.33 s and 0.50 s). One outer corrector at Courant 2 was chosen over two at
Courant 1 in a timing probe, each heater held at its peak temperature for 300 s: over 150-300 s the stove's convection
differed by 0.002% and the mean air at head height, under the ceiling and over the room by at most 0.009 K.

**The heater** (`system/heaterBC`, written from `scripts/heater_code.txt`, a `codedFixedValue`): as above. Because cells of
10 cm cannot carry the thin boundary layer of a hot surface, each heater face's convection is made up to a natural-convection
correlation, h = 1.31 ΔT^(1/3) W/m²K on the sides and 1.52 ΔT^(1/3) on the top, ΔT the surface over its cell's air, and the
make-up, max(0, h A ΔT - the solved convection), is put into the air of the cell beside the face (the `heaterMakeup`
field, added to the energy equation by `heaterMakeupSource` in `constant/fvOptions`) and taken from the heater's store.
**It supplied 65% of each heater's convection** (6.93 of 10.64 kWh for the masonry heater, 6.78 of 10.30 for the stove). A
test with the heater held at 343.15 K, radiation off and the other walls adiabatic showed the make-up heating the air: over
the first steps the air gained 4,035.16 J against 4,035.56 J of solved convection and make-up.

**The walls** are `radLayerWall` (`src/radLayerWall`): each face's surface temperature solved with its 24-layer slab in one
tridiagonal system, taking the air's convection and the radiation's net flux, so every surface warms as it absorbs; the
windows and doors are massless films (`nLayers 0`). `constant/fvOptions` also holds a diagnostic that records each wall's
convective flux at the energy solve; it adds and changes nothing.

**Radiation**: fvDOM (discrete ordinates), transparent air, grey diffuse surfaces, **64 directions** (nPhi 4, nTheta 4), one
fvDOM iteration of three Gauss-Seidel sweeps per ray each time it is solved, **every 190 steps (masonry heater) and every
218 (stove)**, on average every 50 s and 45 s of flow (12-64 s and 14-109 s). It was chosen over P1, which is meant for an
absorbing gas and is wrong for clear room air, and over a view-factor model, whose matrix for tens of thousands of faces
needs agglomeration and much memory; fvDOM shades the far sides of the sofa and the table by itself. Its weakness is the
ray effect from a small hot body, here the stove, so before the runs the irradiation on the floor in front of each heater
was compared with the exact view factor of its faces, each heater held hot in a room at 16 °C: **0.862 (stove) and 0.857
(masonry heater) of the exact value**, and on the sofa's front 0.996 and 1.032; 96 directions would have been used outside
0.8-1.25. An isothermal room gave |qr| at most 3e-9 W/m² (`results/radiation_checks.json`).

**The starting radiation** (`scripts/make_case.py`, `src/radCheck`): every room surface held at 289.15 K, the door band at
268.15 K and the heater at its starting temperature, radiation alone is solved until every patch's power changes by less
than 0.2% of the heater's (12 iterations for the masonry heater, which then radiates 618 W), and its 64 ray fields, G and qr
become the runs' `0/`.

**The mesh** (`scripts/make_mesh.py`): a 0.2 m background (60 x 12 x 35 cells over the room) cut by the solids (the heater,
the sofa, the table and the counter as a union of boxes in an STL) with a castellated `snappyHexMesh`, no snapping and no
layers; refined to 0.1 m round both heaters (x 4.8-7.2, z 2.4-4.6, floor to ceiling) and in the 0.2 m next to the floor
everywhere. snappy's single wall patch is then split by face centre into the 11 patches the boundary conditions name, and
the split stops if any patch's area is more than 1% off its box (every patch matches; `results/mesh_<run>.json`).
**47,440 cells (masonry heater) and 48,744 (stove)**, all boxes; `checkMesh` says Mesh OK (non-orthogonality at most 25.2°,
skewness 0.33), and with `-allGeometry -allTopology` flags 2,298 concave cells at the refinement transitions, which are flat.
One mesh a house, no mesh study.

**The monitor** (`src/study88`, a function object compiled into `libstudy88`): every 0.625 s over 0-300 s and over 300 s from
2, 4, 6 and 8 h, every 60 s between, and at each field write, it writes one row of `postProcessing/metrics/metrics.csv`: the
air's mass and enthalpy; the coldest and warmest air and where; the mean air temperature over the room, at the ankle (y < 0.2
m), under the ceiling (y > 2.2 m), at head height (1.0-1.2 m) over the whole room, the living end and the kitchen end, and in
**the seated-head zone**, 1.0-1.2 m over the room but x 4.5-7.5, z 2.1-4.9 round the heater, with its volume-weighted 10th
and 90th percentiles; the flows each way and their heat through the door band and the intake; the leakage and the make-up;
and every patch's convection, radiation, stored heat and mean surface temperature. At the same times it writes planes of T
and U as VTK: `head` (y = 1.12 m), `ankle` (y = 0.075 m) and `section` (z = 3.45 m, the long section through the heater),
and every 2.5 s in the windows and at every 60 s row outside them `cross` (x = 6.05 m, across the room through the heater)
and the floor's and the heater's T and qr. The full fields are written every 1,800 s. Two more objects end a run at its next
write if a file `STOP_AT_NEXT_WRITE` appears in the case, or at once if `STOP_NOW` does, and do nothing otherwise.

## Results

`results/summary.txt` and `results/<run>/history.csv` (every monitor row, 0-29,100 s), from `scripts/extract_results.py` on
the solved runs' monitors. "Head zone" is the seated-head zone above.

| head zone, °C (°F) | 0 h | 1 h | 2 h | 3 h | 4 h | 5 h | 6 h | 7 h | 8 h |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| masonry heater | 16.00 (61) | 14.01 (57) | 14.83 (59) | 16.64 (62) | 18.79 (66) | 20.28 (69) | **21.10 (70)** | 21.52 (71) | **21.70 (71)** |
| stove | 16.00 (61) | 15.22 (59) | 17.75 (64) | 20.17 (68) | **22.33 (72)** | 22.42 (72) | **21.11 (70)** | 19.56 (67) | **18.11 (65)** |
| stove - masonry heater, K | 0.00 | +1.22 | +2.93 | +3.53 | +3.54 | +2.14 | +0.01 | -1.96 | **-3.59** |
| spread (p90 - p10), masonry heater, K | 0.000 | 0.183 | 0.204 | 0.311 | 0.306 | 0.222 | 0.212 | 0.232 | 0.210 |
| spread, stove, K | 0.000 | 0.255 | 0.377 | 0.357 | 0.404 | 0.339 | 0.240 | 0.196 | 0.198 |
| heater surface, masonry heater, °C | 31.4 | 35.8 | 46.8 | 59.9 | 69.1 | 71.9 | 71.9 | 70.3 | 67.9 |
| heater surface, stove, °C | 18.1 | 100.2 | 142.7 | 166.2 | 180.4 | 147.9 | 116.4 | 92.2 | 74.2 |

The head zone first reaches 18 °C after 131 min with the stove and 215 min with the masonry heater, and 20 °C after 176 and
286 min. The stove's room leads by 0.1 K from 40 min, and the masonry heater's leads again from 6.00 h. From 1 h on the
air under the ceiling is 3.0-5.8 K (masonry heater) and 2.6-6.4 K (stove) warmer than at the ankle; the living end's and the
kitchen end's head-height air never differ by more than 0.16 K.

| heat from the heater, W | 0 h | 1 h | 2 h | 4 h | 6 h | 8 h |
|---|---:|---:|---:|---:|---:|---:|
| masonry heater, curve | 1,011 | 1,403 | 2,305 | 4,146 | 4,234 | 3,728 |
| masonry heater, convection solved + make-up | 78 + 308 | 214 + 318 | 351 + 552 | 588 + 1,080 | 539 + 1,183 | 636 + 876 |
| masonry heater, radiation | 618 | 810 | 1,312 | 2,440 | 2,520 | 2,237 |
| stove, curve | 28 | 2,194 | 3,812 | 5,538 | 2,518 | 1,170 |
| stove, convection solved + make-up | 3 + 4 | 245 + 663 | 459 + 1,080 | 657 + 1,448 | 483 + 576 | 265 + 244 |
| stove, radiation | 20 | 1,258 | 2,305 | 3,505 | 1,556 | 712 |

Over 0-29,100 s the masonry heater gave 26.26 kWh (3.71 solved convection, 6.93 make-up, 15.61 radiation; the curve 26.53) and
the stove 26.07 kWh (3.52, 6.78, 15.78; the curve 26.26); over 0-28,800 s, 25.95 and 25.97 kWh. The difference from the curve
is the heat still in each store, which warmed with its surface. The masonry heater's fire drew 188 kg of room air and the
stove's 95 kg, and 188 and 94 kg of outdoor air came in at the door's foot. Of the radiation, the floor absorbed 8.9 kWh net
(masonry heater) and 9.7 (stove), the walls 4.0 and 3.8, the windows 3.2 and 3.2 and the doors 1.1 and 1.1; the ceiling gave
2.1 and 2.4 kWh back net.

**Why the rooms first cool.** The combustion air leaves at the heater and the same mass comes in at -5 °C under the front
door, 0.0175 kg/s for the masonry heater's 3 h and 0.0059 kg/s for the stove's 4.5 h, on top of 0.4 air changes an hour of
leakage (about 550 W at the start); the masonry heater's 1.0-1.4 kW in its first hour does not cover them, and its room's
head zone falls to 14.0 °C at 1 h and passes 16 °C again only at 2.7 h. The stove's draught is a third of the heater's and
its output passes 2 kW within the hour.

**Is it believable?** A rough loss estimate for this house (windows 22 W/K, walls 26, doors 7, the 0.4 air changes 27, all
to -5 °C, and the floor 29 W/K to 5 °C ground) gives about 2.6 kW to hold 21 °C. A stove peaking at 5.5 kW bringing the room
from 61 to 72 °F over 4 h while the gypsum, screed and furniture take heat, and 1.2 kW at 8 h letting it fall to 65 °F, is
what a household would see; so is a masonry heater giving 3.7-4.3 kW from 4 to 8 h and holding 70-71 °F.

**Checks** (`results/<run>/hourly_budgets.csv`, `results/tests.json`, from the study's own report). Both runs ended normally at
29,100 s in one segment from rest. Every hour's air-energy budget (the heater's convection and make-up, the patches'
convection, the door band's and the intake's enthalpy and the leakage, against the change in the air's enthalpy and its
volume-integrated pressure) closes to **within 0.155% (stove) and 0.082% (masonry heater) of that hour's heater input**; the
heater's own store closes to 1e-13 from its logged steps. The net radiation balance (what the room's surfaces absorb against
what the heater sends) is not as tight: from 2 h on within 0.2-4.4% of the heater's radiation, but at 60 s, when the stove
gives 20 W, 358 W out, because the walls start to warm between radiation solves; the gap has gone by 2 h. The intake's flow
matched its table within 1e-6 and the air's mass balance closed within 1e-7 in the 50-step tests, and still air with the heat
off reached at most 0.00016 m/s. k was bounded at zero in many steps (its lowest value before bounding -7e-9 m²/s²). The
coldest air after 5 s is -4.47 °C (masonry heater) and -0.03 °C (stove), at the door band's
inflow; the warmest 39.1 °C and 59.3 °C, beside the heater.

## What the clip shows, and what it does not

The clip shows the cut `cross`, the vertical plane x = 6.05 m across the room through the heater, seen from the living end
(the front wall left, the back wall right), the masonry heater above and the stove below, one solved plane a minute of flow
apart from lighting to 8:05:00 (486 planes, 1,440 times speed, 20.25 s) with no cuts and a running clock, coloured by air
temperature from 54 to 80 °F, under the title "Wood heat: masonry heater or stove?" and the line "same room, same heat over 8
hours, 23 °F outside". **Each panel's one number is the head zone's mean air in whole °F**: 61 and 61 at 0:00, 59 and 64 at
2:00, 66 and 72 at 4:00, 70 and 70 at 6:00, and 71 and 64 at 8:05 (65 at 8:00). The plane cuts no window, door or furniture,
and its air is one connected body at 0, 4 and 8 h: it seals off no part of the room.

- **The fires are drawn, not solved.** A FIRE ON / FIRE OUT badge, a flame in each firebox and a glow on each heater's face
  switch in one frame on the solved combustion-air flow: the masonry heater's fire burns 0-3 h and the stove's 0-4.5 h. The
  masonry heater's firebox door is on its face towards the living end (x = 5.5 m), not on the x = 6.05 m cut; **its door,
  glass and flame are drawn on the cut face for legibility**, centred on the height of the solve's intake, and nothing of the
  air's colour is changed under them.
- **The one swirl round each heater is the model's, not a finding.** It is a real rotation of the solved 3-D air, 60-100 mm/s
  at every height from 0.3 to 2.1 m, but it comes from a RANS model of a nearly symmetric room settling into one mode.
- **The panels look alike once.** At 6 h the two rooms are level at 70 °F and their colours nearly match; that crossing is
  the result.
- **The colour scale stops at 54 and 80 °F**: at most 2.9% of the masonry heater's plane (cold air from the front door's foot
  along the floor, at 3.3 s of the clip) reads as the bottom colour and at most 6.6% of the stove's (the hot air at and over
  the heater) as the top one.
- **The parcels** are drawn from the plane's in-plane velocity after the solve; they leave out the air crossing the plane and
  are not solved particles.

## What it cannot

- **The same heat over 8 hours, not the same wood.** The masonry heater burns 18 kg in three loads and gives most of that
  fire's heat after the 8 h; the stove gets 9.8 kg in four. Nothing here says the masonry heater uses less wood, or more.
- **A masonry heater in daily use against a stove started cold.** The heater gives 1.0 kW at lighting from earlier days'
  fires, and 6.2 of its 26.2 kWh in the 8 h come from them. Lit from cold it would take days of firing to come up to
  temperature, and this case does not show that. Both rooms start at the same 16 °C.
- **Eight hours, not the night.** At 8 h the masonry heater still gives 3.7 kW and 32.7 kWh of its day's heat is still to
  come, its owners' strongest argument; the stove is down to 1.2 kW. Nothing after 8 h 05 min is solved.
- **Air temperature, not the warmth on a person.** The number and the colours are the air's. Someone sitting near either heater
  is warmed by radiation they do not show, and both heaters give about 60% of their heat as radiation, so nothing here says
  the masonry heater is the more radiant one.
- **Neither room is shown more even.** The head-height spread is 0.2-0.4 K in both; the rooms' differences are in time.
- **Each heater is a uniform surface at one temperature** following its type's measured curve: a real masonry heater is hotter
  near its firebox and top, and a stove's top runs far hotter than its sides. The flames, the flue gases, the stove's
  connector pipe (taken as insulated twin-wall) and the chimney are not modelled, and the combustion air leaves at the room's
  temperature through an imposed flow. Neither stove can be turned down or reloaded in the model: each gets VTT's schedule and
  then goes out.
- **The convection off both heaters is mostly a correlation.** 65% of each heater's convection is the make-up, put into the
  cells beside its surface; the solved part is what 10 cm cells give. It treats both heaters the same way.
- **One mesh, RANS, 64 directions.** About 0.2 m cells with 0.1 m round the heaters and at the floor; k-ω SST with wall
  functions; fvDOM at 64 directions solved about every 50 s of flow, putting 0.86 of the exact view factor's heat on the floor
  in front of each heater. No mesh, time-step or direction study and no uncertainty bar on the 3.6 K at 8 h. The masonry
  heater's run and the stove's are on different meshes, differing only round the heater.
- **One house, no wind**: one room with the upstairs left out (the ceiling loses nothing), the leakage as a well-mixed sink,
  the combustion air's replacement through one band under the front door, no sun, no other heating. Nothing about cost,
  emissions or the price of either heater.

## Sources

- Masonry Heater Association, "What's a Masonry Heater?" (https://www.mha-net.org/html/whats.htm, read through its Wayback
  copy of 28 Sep 2023): "you can rapidly burn a large charge of wood without overheating your house. The heat is stored in the
  masonry thermal mass, and then slowly radiates into your house for the next 18 to 24 hours."
- Ken Matesz, a masonry heater builder, "Masonry Heaters: Warm Your Home with a Gentle Giant", Mother Earth News, 20 Dec 2017:
  "Masonry heaters produce a calm, persistent, and gentle warmth"; he fires his twice a day in winter.
- A kachelofen distributor in "How I Learned to Let Go and Love My Kachelöfen", Seven Days (Vermont): "The idea is to start a
  fire and burn it hot, fast and clean ... it gives that heat back out slowly and evenly over approximately a 12-hour period of
  time."
- A UK stove and fuel retailer's blog, 17 Apr 2024: "your rooms heat up almost as soon as the stove is ignited"; a UK stove
  retailer, "starts to heat your room more quickly"; a US hearth retailer, "Steel fireplaces heat up rapidly, making them ideal
  for immediate warmth when you light a fire".
- US DOE, Energy Saver, "Wood and Pellet Heating" (archived 2 Jan 2025): masonry heaters "cannot provide heat quickly from a
  cold start".
- VTT Technology 191 (2014), https://sarjaweb.vtt.fi/pdf/technology/2014/T191.pdf: the log-normal heat-release fits to CE-test
  data, Table 2 (fast stove t50 2.30 h, s 2.50; slow heater t50 10.52 h, s 2.68), the firing schedules (Table 13, firing from
  18:00) and Figure 5's example (100% at 4.6 h, 50% at 14.3 h, 25% at 24.2 h).
- VTT research report VTT-R-10553-08 (2008), https://sarjaweb.vtt.fi/julkaisut/muut/2008/VTT-R-10553-08.pdf: a typical storing
  heater of 1,500 kg, "about 1 kg of wood per 100 kg of heater", output 2-4 kW, efficiency 80-85% for new heaters, 7.5-10 m³
  of air per kg of wood, 4.1 kWh/kg at 20% moisture.
- Masonry Heater Association, definition (1998): "a mass of at least 800 kg", an external surface not over 110 °C; planning
  guide (2026): "average surface temperatures in the range between 100-150F", "a central location ... always preferred", and a
  heavy heater "takes time and several full loads of fuel to be heated up to normal operational temperatures from the cold
  state".
- EN 16510-2-5 (slow heat release appliances), whose minimum heat release time T50% - T100% is 4 h, and US EPA's list of
  certified wood heaters, whose default efficiency for non-catalytic stoves is 63%.
- Two European 6-7 kW steel stove data sheets: 905 x 558 x 405 mm (89 kg) and 982 x 550 x 360 mm (78 kg); "Wirkungsgrad 75 %"
  and a flue-gas flow of 5.9 g/s for the 7 kW one. A US steel stove's manual: normal operation "between 350°F (177°C) and
  550°F (288°C)" read above the door.
- UK Forest Research, typical calorific values of fuels: air-dry log wood at 20% moisture, 4.1 kWh/kg net.
- The house, its windows, walls, doors, floor, leakage, furniture and materials, and the outdoor -5 °C, are ours (above).

## How the case got here

**The solve.** The subject was chosen on 26 Nov 2026 from a viewer's request ("Can you create a model of a masonry heater?
Vs a typical wood stove"). A cloud workspace could not be had on 27 Nov, so an agent set it up and solved it on our machine
with OpenFOAM v2512, checked by us: it built both meshes, checked fvDOM on an isothermal room and against the exact view
factor in front of each heater, ran 50-step flow tests, a still-air test and the make-up test, and probed both heaters at
their peak temperatures to choose the time-step settings. A first production of both houses side by side, 8 ranks each, was
stopped by its driver's time-cap check, which projected falsely while another job shared the stove's cores, and was then
resumed. **Both houses were then solved again from rest, 0-29,100 s in one segment each with no restart**, on the same meshes
with the same `0/`, `constant/` and every setting, the only dictionary changes being `startFrom startTime` and a
`writeObjects` that writes `Tout` with every field write: 5,862 s (stove) and 4,349 s (masonry heater) of solver clock on 8
cores each. These are the runs in `results/` and the clip. The first production's runs are not in this folder and are drawn
nowhere; over the stretches they ran without a restart (the stove to 2.5 h, the masonry heater to 6.75 h), the clean runs' head
zone is within 0.09 K of theirs.

**From the study to this folder.** The study's scripts were a chain (`mesh88.py`, `prepare88.py`'s `prepare`, `flow_setup` and
`outdoor_radiation`, `preproduction88.py`, `initial_planes88.py`, then a set-up for the clean re-runs); here they are
`make_mesh.py` (`mesh88.py`, with `template/mesh/system` holding the mesh dictionaries it wrote from closedRegister's, and its
mesh report written into the run's own directory) and `make_case.py` (the pressure part of `prepare88.py`, `flow_setup`'s heater
condition and `preproduction88.py`'s starting radiation, unchanged in what they write). `template/` holds the clean runs'
own `0/`, `constant/` and `system/` files; their `libs` lines name `libradLayerWall.so` and `libstudy88.so` instead of the
study's paths, and `system/heaterBC` is written at set-up from `scripts/heater_code.txt` with this folder's
`inputs/heater_output.csv`, by absolute path as the study wrote its own. The study ran each rank pinned to a core through a
wrapper; `Allrun` runs plain `mpirun`. `scripts/vtt_curves.py` and `scripts/heater_table.py` are the build's own, with only
their output path changed. `src/radLayerWall`, `src/study88` and `src/radCheck` are the study's sources, their `Make/files`
pointed at `$FOAM_USER_LIBBIN` and `$FOAM_USER_APPBIN`. `src/radLayerWall`'s `radLayerWall.C` is the other cases' byte for
byte; its header adds an inline, read-only `storedEnergy()` that the monitor calls, and no data, so a `libradLayerWall` built
from any of the cases serves this one. `results/mesh_<run>.json`, `radiation_checks.json`, `tests.json` and
`<run>/hourly_budgets.csv` are the study's own reports; `summary.txt` and `<run>/history.csv` are `scripts/extract_results.py`
on the clean runs' monitors.

**Checked from this folder** on 3 Dec 2026, without running OpenFOAM: `make_mesh.py` writes both houses' STL and mesh
dictionaries byte for byte, and its patch split, run on the study's meshes, writes their `faces`, `owner` and `boundary` byte for
byte and the same cell centres; `make_case.py`, given the study's radiation seed as `radCheck88`'s output, writes every file in
`0/` (`p`, `p_rgh` and the 64 ray fields included) and `constant/` byte for byte as the solved runs have them, and every file in
`system/` but for the `libs` lines and the CSV's path; `heater_table.py` writes `inputs/heater_output.csv` byte for byte.
**The folder has not yet been run under OpenFOAM** (compiling, meshing, the radiation seed and the solve), so `Allrun` itself
is untested; snappyHexMesh and radCheck88 ran serially in the study, and a rebuilt run should be expected to agree with these
results to round-off at first and, in a buoyant turbulent flow, to a few hundredths of a kelvin over hours, not to the last
digit.

## Running it

You need [OpenFOAM](https://www.openfoam.com) v2512 or near it with MPI and `wmake`, and Python 3 with NumPy.

    cd cases/masonryHeaterVsStove
    ./Allrun masonry              # [endTime [nProcs]]: 29100 s and 8 ranks by default
    ./Allrun stove
    python3 scripts/extract_results.py

The first `Allrun` compiles `src/radLayerWall` and `src/study88` into `$FOAM_USER_LIBBIN` and `src/radCheck` (`radCheck88`)
into `$FOAM_USER_APPBIN`. Each run builds its mesh in `runs/mesh_<run>/` (`scripts/make_mesh.py`: blockMesh, snappyHexMesh, the
patch split, `checkMesh`), writes its case in `runs/<run>/` (`scripts/make_case.py`), solves its starting radiation in
`runs/radSeed_<run>/` (`radCheck88`, serial, a few minutes), samples the planes at t = 0, decomposes (scotch, collated) and
solves 0-29,100 s in one segment, as the solved runs did. `./Allrun --setup-only <run>` stops before the solve. `./Allclean`
removes the runs. The solved runs took 1.6 h (stove) and 1.2 h (masonry heater) of wall time on 8 cores each, side by side.
To regenerate the heat-release table, `python3 scripts/heater_table.py` (and `python3 scripts/vtt_curves.py` for VTT's figures).

Each run writes the full fields every 1,800 s (all kept, about 650 MB), the monitor's CSVs, a wall-heat-flux file of about
85 MB, a solver log of about 200-260 MB (the heater writes one line a step), and its planes and surfaces as ASCII VTK at
every monitor row, about 5 GB (the study gzipped them to 1.6 GB a run). `results/` holds the summary, each run's history and
the study's reports; no fields, meshes, planes, monitors or logs.
