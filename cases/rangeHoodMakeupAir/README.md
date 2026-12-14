# The range hood with every window shut, or with a window tilted open for make-up air, in an airtight house

Someone fries dinner on a winter evening, the range hood on high, while someone else sits at the dining table in the
open-plan room. The hood blows air out of the house, and in an airtight house that air has to leak back in, so the
house sinks below the outdoor pressure and the hood moves less. Two answers are in print. Open a window: "you probably
just need to open a window enough to provide a little bit of makeup air" (Allison Bailes, Energy Vanguard), "open a
kitchen window a foot or so" (Max Sherman, LBNL). Don't bother: "Cracking a window open while cooking would boost the
flow slightly (10%)" (a Green Building Advisor answer), and LBNL warns that open windows can disturb a hood's capture.

This case puts **the same kitchen twice, frying on the front burner with the hood on high and 0 °C outside: once with
every window shut, once with a tilt-and-turn window at the far end of the room tilted open**, and follows the smoke
(PM2.5, as a passive tracer) that reaches the person seated at the dining table over the first ten minutes. It is a
vertical 2-D section through the range, the hood, the table and the length of the room to the outside wall. The fan
and the duct are not solved: each run's hood flow is the balance of a published fan curve against the house's
leakage, worked out by hand (`scripts/design.py`) and imposed at the hood's duct.

    ./Allrun shut      # every window shut: the hood draws 148 cfm, the house at about -40 Pa
    ./Allrun tilted    # the window tilted 140 mm (5.5 in): the hood draws 238 cfm, the house at about -1 to -2 Pa

**The premise: an airtight house, 0.6 ACH50 (the Passive House limit).** The hood's loss with the windows shut depends
on how tight the house is. With the same fan, duct and 2,000 sq ft house, `scripts/design.py` gives:

| house | shut: hood flow | shut: house pressure | tilted: hood flow | shut / tilted |
|---|---:|---:|---:|---:|
| 3.0 ACH50 (the US code's limit in climate zones 3-8) | 226 cfm | -6.4 Pa | 239 cfm | 0.95 |
| 1.5 ACH50 | 205 cfm | -16.0 Pa | 238 cfm | 0.86 |
| **0.6 ACH50 (the Passive House limit; this case)** | **148 cfm** | **-39.9 Pa** | **238 cfm** | **0.62** |
| 0.39 ACH50 | 115 cfm | -52.5 Pa | 238 cfm | 0.48 |

**In a house built to the US code's 3 ACH50 the hood keeps 95% of its flow with the windows shut**, and the two
kitchens here would look nearly the same. This case is about very airtight houses only.

**The result.** **With the window tilted, the person at the table breathes less smoke: 45.9 against 78.3 µg/m³ of
PM2.5 at 600 s, about 41% less**, the mean over the seated diner's breathing zone (EN 1540's: a 0.3 m half-disc ahead
of the face in this section, boxed by x 3.36-3.66, y 0.86-1.46 m). Both start clean; neither is above 0.1 µg/m³ at
60 s; at 120 s they read 4.6 against 2.2, at 300 s 35.8 against 14.1, at 450 s 54.7 against 28.5. The tilted line
is still rising at 600 s; the shut line climbs with a ripple of about 3.5 µg/m³ rms, as the lower edge of the
ceiling's smoke layer moves past the head, and is highest, 81.0 µg/m³, at 588 s. The tilted hood pulls 60% more
air, and of the smoke released over 60-600 s
the duct takes out 72.1% tilted against 58.0% shut. The cost is cold: the window's 0 °C air brings the breathing zone
to 14.5 °C at 600 s against 18.6 °C shut. Read [What it cannot](#what-it-cannot) before any number here: it is a 2-D
section in which the pan's plume is a line and the hood a slot, the house's leaks are in one place, each hood flow is
fixed from a hand balance, the person is drawn, not solved, and `Allrun` has not been run end to end.

## The room

x runs from the range wall into the room, y up from the floor; metres. One cell (0.01 m) deep in z; every flow and
source here is per metre of the room's width (the real room is 4.0 m wide), and flows in m³/h or cfm are for the
whole 4.0 m.

| | | from |
|---|---|---|
| the room | an open-plan kitchen and living room 8.0 m long and 2.44 m (8 ft) high, the range wall at x = 0 and the outside wall's room face at x = 8.0; floor, ceiling and range wall held at 20 °C (heated rooms around it) | ours |
| the range and the pan | the range x 0-0.65, y 0-0.91 against the interior wall; a 26 cm skillet on the front burner, x 0.35-0.61, y 0.91-0.96. 58% of 4,500 Canadians prefer the front burners | Sun and Singer 2023, as cited in the study's sources |
| **the cooking** | **1.3 kW of heat** (325 W per metre) and **1.5 mg/min of PM2.5** (1e-6 kg/s of tracer per metre) released into the air just above the pan (x 0.35-0.61, y 0.96-0.99, 78 cells) from t = 0 | the heat: Walker et al., as used in an earlier range-hood study; the smoke: the mean of 160 frying tests in six studies (Hu, Singer and Logue, LBNL 2012) |
| **the hood** | a 30 in under-cabinet hood about 0.45 m deep, its underside 0.76 m (30 in) above the cooktop (y 1.67), open below, drawing through a duct collar in its top (patch `duct`, y 1.80, x 0.08-0.26); the wall cabinet above it to the ceiling | the Broan 43000 series (spec sheet 99042442G) |
| **the hood's flow** | fixed for each run: **shut 148 cfm** (0.0174926 m³/s per metre), **tilted 238 cfm** (0.0280582), where the fan's curve (260 cfm free, 240 at 0.1 in. w.c., 100 at 0.25 in.) meets a duct taking HVI's 0.1 in. at 240 cfm plus the house's depressurisation | Broan's curve; HVI's rating point; `scripts/design.py` |
| the house's leakage | a 2,000 sq ft house with 8 ft ceilings at 0.6 ACH50, Q = C Δp^0.65 | Passive House limit; exponent from Chan, Joh and Sherman 2013 (the ResDB mean) |
| **the leaks** | **one porous band through the outside wall at the floor**, x 8.0-8.3, y 0-0.04, in both runs, its Darcy and Forchheimer coefficients (d 3.8905e6 1/m², f 998.78 1/m) fitted so it passes the house's leakage exactly at both runs' design pressures (39.9 and 1.04 Pa). **All the house's leaks are put here** | ours, from the leakage curve |
| **the window** | a tilt-and-turn window 0.9 m wide and 1.2 m tall, sill 0.90 m, head 2.10 m; triple glazed, U 0.8 W/m²K, its room face held at 17.92 °C (`glass`). **shut**: glass in the wall's room face, the wall solid behind it. **tilted**: the sash a solid 0.08 m deep, hinged at the sill, its top 0.14 m into the room (Roto NT's standard 140 mm tilt, 6.7° on a 1.2 m sash), and behind it **the window's band** through the wall (y 1.33-2.10, the height over which the real tilted sash's side and top gaps are open), a porous zone holding EN 15242's free area for a bottom-hung window at that angle, Ck 0.117 x 1.08 m² = 0.127 m² (0.0316 m² per metre) at Cd 0.61 (f 5304.5 1/m, d 0). Outdoor air passes the band, rises in the wedge between the wall and the sash and comes in over the sash's top | Roto NT catalogue IMO 418 (2016); Winkhaus activPilot; EN 15242:2007's Ck table as reproduced by Balmus (TU Wien 2017); Cd 0.61 (SBE16 Hamburg) |
| the outdoors | a small meshed space of still 0 °C air beyond the wall, x 8.3-8.6, its far face the open patch `outdoor` | ours |
| the table, the chair and the sofa | a 36 in table at 30 in, its top x 2.40-3.30, y 0.72-0.76, the near edge 1.75 m from the range's front; the chair's seat x 3.42-3.86 at 0.42-0.46 and back x 3.86-3.90 up to 0.90; the empty sofa in the living end, back x 5.20-5.40 to 0.85 m and seat x 5.40-6.15 at 0.45 m on legs (0.15 m of air under it). All adiabatic solids; the table's and chair's legs are out of the section | ours |
| **the person** | **drawn, not solved**: seated on the chair facing the kitchen, head centred at (3.66, 1.16) | ours |

**The breathing zone.** EN 1540 (term 3.8 of the 1998 edition; 3.1.3.7 in EN 1540:2021) defines a person's breathing
zone as a hemisphere of 0.3 m radius in front of the face, centred on the midpoint of the line joining the ears. The
section through the head cuts it in a half-disc ahead of the face; the number is the area mean of PM2.5 over the
plane cells whose centres lie in that half-disc's bounding box, **x 3.36-3.66, y 0.86-1.46** (999 cells, 0.183 m²;
the mesh is one cell deep, so this is the volume mean), at each of the solver's writes, unsmoothed. No solid lies in
it. It is read from the section planes; no monitor covers it. The study's own monitor box, x 3.40-3.80, y 0.96-1.26
(741 cells), was the number before the box was set from EN 1540 (below), and is kept as a check.

**Starting state.** The air at rest, the room at 20 °C (68 °F), the bands and the outdoor space at 0 °C; p_rgh
uniform 1e5 Pa, p and rho in hydrostatic balance with it (ideal gas), and the outdoor space's and the bands' p set to
still 0 °C air's barometric pressure (below). At t = 0 the hood starts and the pan starts smoking.

## The model

- **The meshes**: one per run, alike outside the window's box (x 7.6-8.6, y 0.8-2.2), where both use the same tensor
  grid of quads, 1 cm over the range, pan and hood, the table and chair, the first 5 cm over the floor, at the seat,
  the table top and the head's height, the hood's edges, the wall's last 5 cm and through the outside wall, and up to
  25 mm elsewhere: 55,528 identical cells. Inside the window's box gmsh meshes the air with recombined quads,
  body-fitted to the slanted sash (no staircase), the cells in the wedge's closed tip split into triangles.
  **61,064 cells shut, 62,690 tilted**, written straight as a polyMesh by `scripts/make_mesh.py` (no blockMesh). Both
  pass `checkMesh -allGeometry -allTopology`. The structured cells are 10-25 mm; the gmsh cells have edges from
  1.17 mm (tilted, at the hinge, where the wedge closes to nothing) or 5.49 mm (shut) to 34.4 mm. Shut's largest
  non-orthogonality is 33.5°; four of tilted's faces exceed 70° (largest 76.7°), at the wedge.
- **The air** (`buoyantPimpleFoam`, OpenFOAM v2512): perfect gas (cp 1005 J/kg K, molar mass 28.96546, Sutherland
  viscosity), RANS k-ω SST with the buoyancy source (`buoyancyTurbSource`) and wall functions; Euler in time, maxCo 1,
  maxDeltaT 0.05 s, two outer and two pressure correctors with one non-orthogonal corrector (p_rgh to 1e-7),
  linearUpwind for U and upwind for h, k, ω and the smoke, corrected Laplacians. No pressure reference: the outdoor patch sets the
  level. 2 ranks, scotch, collated.
- **The smoke** is a passive scalar (`scalarTransport` function object on the solver's mass flux, diffusivity factors
  alphaD = alphaDt = 1/0.7), released over the pan; PM2.5 = smoke x rho x 6.25e6 µg/m³. It is linear in its source,
  so the emission rate scales both runs alike. No deposition on surfaces.
- **The duct**: `flowRateOutletVelocity` with the run's volume flow, T and the smoke `inletOutlet`, p_rgh
  `fixedFluxPressure`. **The outdoor patch**: p_rgh `prghTotalPressure` with **p0 set face by face to still 0 °C air's
  barometric pressure, p0(y) = 1e5 exp(-9.81 y / (287.05 x 273.15))** (99,999.94 Pa at the bottom face to 99,969.63 at
  the top), U `pressureInletOutletVelocity`, T `inletOutlet` at 0 °C, no smoke coming in, k and ω a calm inflow
  (1.5e-6 m²/s², 0.2236 1/s). The outdoor space's other faces are slip walls.
- **The bands** are `explicitPorositySource`s (Darcy-Forchheimer, the same in x, y and z) with k held at 1e-10
  (`scalarFixedValueConstraint`). The study checked both on the meshes before the runs, isothermal at 0 °C with
  gravity off and a fixed pressure at the duct, 20 s from rest: the leak band passed 0.0164338 m³/s per metre at 39.89
  Pa (+0.83% on the house's law) and the tilted window (band, wedge and the gap over the sash together) 0.0242055 at
  1.04 Pa (-1.80% on EN 15242's area at Cd 0.61); neither was corrected. Those checks are not reproduced here.
- **The walls**: floor, ceiling, range wall and outside wall at 20 °C, the glass (and the tilted sash's glass faces)
  at 17.92 °C, everything else (range, pan, hood, cabinet, table, chair, sofa, the sash's outer face and frame, the
  bands' walls) adiabatic, all no-slip.
- **The monitor**: a coded function object in `controlDict` (compiled when the solve starts) writes, every step, the
  box means (the diner box, the empty sofa, the cook's head, mid-room), the flows in and out through each band and up
  the duct, the smoke budget (released, out by the duct, out by the outdoor patch, in the room) and its closure, the
  room's mass and temperature extremes, the house pressure (p at (7.0, 1.0) minus p at (8.45, 1.0), the same height),
  the outdoor space's speeds and the Courant-setting cells (`postProcessing/diagnostics/`). At 60 s it holds the run
  until a file `operator_end` holding the end time exists beside the run (the study's 60 s check and cost cap);
  `Allrun` writes 600. The section (smoke, T, U, rho) is written as VTK every 0.25 s to 300 s and every 0.5 s to 600 s;
  the volume fields at 60, 300 and 600 s.

## Results

`results/<run>/breathing.csv`, `results/<run>/history.csv` and `results/summary.csv`/`summary.txt` are
`scripts/extract_results.py` on the solved runs' sections and monitors: the breathing zone's PM2.5 and air temperature
and the diner box (from the planes and from the monitor) every 1 s from 0 to 600 s, the clip's 601 frames; the hood's
flow, the outdoor air in and out at each band, the house pressure, the share of the smoke so far taken by the duct,
the smoke budget's closure, the empty sofa's box and the room's mean, coldest and fastest air every 1 s; and the
comparison.

| PM2.5 in the diner's breathing zone, µg/m³ | 0 s | 60 s | 120 s | 300 s | 450 s | **600 s** |
|---|---:|---:|---:|---:|---:|---:|
| every window shut | 0.0 | 0.0 | 4.6 | 35.8 | 54.7 | **78.3** |
| window tilted | 0.0 | 0.0 | 2.2 | 14.1 | 28.5 | **45.9** |

| at 600 s | shut | tilted |
|---|---:|---:|
| breathing zone, largest over 0-600 s | 81.0 µg/m³ at 588 s | 45.9 at 600 s |
| the study's diner box (x 3.40-3.80, y 0.96-1.26) | 72.5 µg/m³ | 43.0 |
| the empty sofa's box (x 5.4-5.8, y 0.95-1.25) | 70.4 µg/m³ | 33.0 |
| air in the breathing zone | 18.6 °C | 14.5 °C |
| hood (imposed) | 148 cfm | 238 cfm |
| house pressure, p(7.0, 1.0) - p(8.45, 1.0) | -37.8 Pa | -1.84 Pa |
| outdoor air in at the leak band | 231.3 m³/h | 39.5 m³/h |
| outdoor air in through the window's band | none (no band) | 339.7 m³/h, 89.6% of what comes in |
| room air out through the leak or the window | 0 | 0 |
| smoke released over 60-600 s that left by the duct | 58.0% | 72.1% |
| smoke budget closure (of the smoke released) | 6.2e-8 | 1.7e-9 |

**Where the smoke goes.** In both kitchens the plume off the pan rises into the hood, part of it spills past the
hood's front edge, and the spill runs along the ceiling as a layer the length of the room within the first minute or
two. Shut, the layer is dark and its lower edge sits at the seated person's head, which is why the shut line ripples:
the edge moves past the breathing zone. Tilted, the layer is paler and higher, and the window's cold air, falling down
the sash and back along the floor, stirs a light haze into the lower room, so smoke reaches the table from below the
layer as well (the lower room reads 25-35 µg/m³ at 600 s, against near-clean under the shut room's layer).

**Is it believable?** 46 to 78 µg/m³ of PM2.5 after ten minutes of frying with the hood on is in the range measured in
real kitchens while frying (tens to a few hundred µg/m³), and the direction follows from the flows: the tilted hood
draws 60% more air and the duct takes a larger share of the smoke. The window brings in 89.6% of the tilted house's
outdoor air against the hand balance's 94%, and the house sits at -1.84 Pa against the balance's -1.04: the CFD has
the window band's stack (about 0.7 Pa over its 0.77 m at 20 K) and the cold air's density, which the hand balance
leaves out. The shut house sits at -37.8 Pa against the balance's -39.9 (the leak passes the duct's flow less the
room's storage as it cools). Nothing leaves the house except by the duct. The smoke budget closes to 1e-7 or better;
at the study's 60 s check the air's mass balance closed to -2.1e-6 (shut) and -5.9e-9 (tilted) of the duct's flow and
the duct's flow was within 1e-8 of what was imposed. The room's coldest air is the 0 °C outdoor air coming in (to
0.01 K); nothing is colder. The share the duct takes, 58-72%, is not a capture efficiency (it includes old smoke from
the room), but it sits below LBNL's 73-78% measured for front burners at a hood's highest setting, as a 2-D slot
against a line plume should (below).

**Outside the room.** The largest speed in the outdoor space beyond 5 cm of the leak band's mouth is 0.23 m/s (shut)
and 0.07 m/s (tilted) at 600 s, medians 0.002 and 0.013 m/s; the cells against the leak's mouth reach 0.71 and 0.15
m/s, the air converging into a 4 cm band that passes 0.40 and 0.07 m/s on average across its face. The time step was
set by cells by the hood (shut) and over the tilted sash, never outdoors. The outdoor space is not shown.

## What the clip shows, and what it does not

The clip shows the two whole kitchens one above the other, window shut and window tilted, from rest over 0-600 s of
cooking as one uncut timelapse, one solved section every 1 s (601 frames at 30 fps, 20.03 s, thirty times real time),
coloured by PM2.5 as a haze on one 0-200 µg/m³ scale for both, with moving air parcels tinted blue where the air is
below 14 °C (fully at 4 °C). Each panel's number is the breathing zone's mean in whole µg/m³, "at the table", and a
chart over the panels draws the two lines on 0-100 µg/m³. **The person at the table is drawn**, over the solved
section, as are the range, the pan, the hood, the cabinet, the table, the chair, the sofa, the glass and the tilted
sash, each on its own hole in the mesh; the arrows (up the duct, in at the floor leak, in through the tilted window)
are sized to the solved flows. The outdoor space beyond the wall is not shown.

## What it cannot

- **An airtight house only.** At the US code's 3 ACH50 the same hood keeps 95% of its flow with the windows shut
  (the table above), and the two kitchens would look nearly the same. This case says nothing about an ordinary house.
- **It is a 2-D section, per metre of the room's width.** The round pan's plume is a line plume across the room and
  the hood a slot, so both hoods catch less than real ones; the window (0.9 m of the room's 4.0 m width) and the
  house's leaks run the whole width, with their flows per metre right in total. The smoke cannot go round the hood's
  sides or spread sideways.
- **The house's leaks are put in one place**, a 4 cm band at the floor of the outside wall, across the room from the
  range, in both runs. In a real house they are spread over every room.
- **The fan and the duct are not solved.** Each run's hood flow is the hand balance of one published fan curve, a duct
  at HVI's rating point and the house's leakage law, fixed for the run. The window's opening is EN 15242's area at
  Roto's standard tilt, not solved from the real sash's gaps (the study's check of the clear gaps of a solid sash gave
  19% more); at Roto's shortest tilt, 80 mm, the hood would move 234 cfm.
- **Radiation is not solved; no deposition of the smoke; no cook standing at the stove; no body heat.**
- **The person is drawn, not solved.** The breathing zone is a box of air; it was set from EN 1540 after the solve,
  when the operator asked for a larger box than the study's monitor box because the shut line rippled on it (below).
  The table's and chair's legs are out of the section.
- **The shut line ripples** by about 3.5 µg/m³ rms (peak 7.8) about its 31 s mean over 300-585 s, as the smoke layer's
  lower edge crosses the breathing zone; it is shown as solved, not smoothed. The tilted line ripples by 0.2.
- **The solver's log carries "bounding omega" and "bounding k" messages** (ω's minimum about -0.05 against a mean of
  1.2 in shut); they leave no mark on the budgets.
- **Only the first ten minutes**, with the smoke at the table still building at the end.
- **One mesh per run (the gmsh cells by the hinge below 10 mm), no mesh or time-step study, and nothing validated
  against experiment.**
- **`p` and `p_rgh` at t = 0 from this folder match the study's to 1e-10 Pa, not byte for byte**, and `Allrun` has not
  been run end to end (below).

## Sources

- The two camps: Allison Bailes, Energy Vanguard; Max Sherman, LBNL; a Green Building Advisor answer ("slightly
  (10%)"); LBNL 2011 on hood capture (73-78% for front burners at the highest settings, below 40% at low ones) and on
  open windows disturbing capture
- The hood: Broan 43000 series, 30 in under-cabinet, high speed, spec sheet 99042442G (2023): 260 cfm free, 240 at
  0.1 in. w.c., 100 at 0.25 in.; HVI's 0.1 in. rating point for the duct
- The house: the Passive House limit 0.6 ACH50; the leakage exponent 0.65 from Chan, Joh and Sherman 2013 (the ResDB
  mean); the US code's 3 ACH50 for the comparison
- The window: Roto NT catalogue IMO 418 (10/2016, p. 20: tilt limited to 80-140 mm); Winkhaus activPilot (140 mm);
  EN 15242:2007's Ck(α) for bottom-hung windows as reproduced in Balmus, TU Wien 2017 (p. 13); Cd 0.61 for the
  rectangular opening (SBE16 Hamburg, "Facade design for night cooling"); U 0.8 for Passive House triple glazing and
  Rsi 0.13 m²K/W (EN ISO 6946) for its room face
- The cooking: Hu, Singer and Logue, LBNL 2012 (1.5 mg/min of PM2.5, the mean of 160 frying tests); Sun and Singer
  2023 (58% of 4,500 Canadians prefer the front burners); 1.3 kW of heat into the air (Walker et al., as used in an
  earlier range-hood study)
- The breathing zone: EN 1540:1998, term 3.8, read in SIST EN 1540:2000; EN 1540:2021, 3.1.3.7 (seen in a catalogue
  summary only)
- The outdoor boundary's barometric p0: OpenFOAM v2512's `prghTotalPressureFvPatchScalarField.C` (`updateCoeffs`)
- The room, the table's place, the leak band's place and the 20 °C and 0 °C are chosen, not sourced

## How the case got here

The runs were solved on a cloud workspace with OpenFOAM v2512, two ranks each, on 13-14 December 2026, in one study
that went through four attempts. Only the last pair, solved from rest to 600 s, is used here.

- **The first build** (a lifted sash cracked 10 cm, the person on the sofa, one mesh of 43,818 cells) solved to 600 s
  but is not used: the operator sent it back for US units, the person at the dining table and a tilt-and-turn window,
  and its outdoor boundary had a fault (below) that drove 4.4-4.8 m/s in the outdoor space's bottom corner cell.
- **The rework** (this geometry) stopped itself at 60 s on its cost cap, every 60 s check passed, with a 1.2 ms time
  step projecting 26 h to 600 s. The cells setting the step were in the still outdoor space, moving at 5.0-5.3 m/s.
  The cause was the outdoor patch: `prghTotalPressure` with a uniform p0 of 1e5 Pa holds the static pressure equal to
  p0 at every height of the vertical 2.44 m face, up to 31 Pa away from still outdoor air, and that drives a loop
  through the face. A short test of a closed 0.30 x 2.44 m pocket of still 0 °C air, 3 s from rest, ran at 6.83 m/s
  with the uniform p0, 0.045 m/s with `totalPressure` on p_rgh and 8.4e-5 m/s with p0 set face by face to the
  barometric profile. Its runs are not used.
- **The second rework** solved the same two runs again from rest with the barometric p0 (and the outdoor space's and
  the bands' starting p from the same formula), nothing else changed. The meshes were copied byte for byte and the band
  checks carried over. At 60 s the shut run passed every check but one written for this attempt, the outdoor space's
  largest speed under 0.5 m/s: 0.717 m/s, in three cells against the leak band's mouth, the air converging into the
  band (its mean face speed 0.405 m/s), falling off away from it as a sink flow (0.23 m/s beyond 5 cm). The limit had
  no source; the shut run was stopped at 60 s and the tilted run at 33.7 s. The outdoor space's median speed was
  0.004 m/s and the time step 17 ms, so the boundary's fix had worked.
- **The runs used here.** The check was restated (the largest speed beyond 5 cm of the leak's mouth under 0.5 m/s,
  the mouth reported beside the leak's face speed) and the second rework continued with no change to the model. The
  stopped shut run's 60 s write held no smoke field and the tilted run had no write after 0 s, so **both were run again
  from rest to 600 s in one go**; the shut run passed the restated check at 60 s (0.230 m/s beyond 5 cm), and its first
  60 s repeat the stopped run's monitors at 30 and 60 s (to 4e-8). Each run's record is its own from 0 s; nothing is
  joined. They took 2.2 h (shut, 13.1 wall-seconds per second of flow) and 4.9 h (tilted, 29.2).
- **The clip's window and number.** The clip's window, 0-600 s, was chosen from the solved diner-box curves by a rule
  written before the solve (the longest window ending while at least one line still rises over its last 10 s and moves
  by 10% of the chart's axis over the window's last quarter). The section planes at every whole second, the solver's
  own writes, were exported, 601 a run. The clip first carried the study's diner box, x 3.40-3.80, y 0.96-1.26 (72.5
  against 43.0 µg/m³ at 600 s); on review the operator asked for a bigger breathing box around the head, read from the
  same planes, with no new solve and no smoothing in time. **The EN 1540 box was then chosen and written down before
  any number was computed from it**; it takes about a fifth off the shut line's ripple (3.5 against 4.5 µg/m³ rms).

**From the study to this folder.** `scripts/make_mesh.py` is the study's mesh script, its grid and gmsh calls
unchanged, without the pictures it drew. `scripts/make_case.py` writes what the study's case scripts wrote: the
dictionaries and fields of the rework's case script (not downloaded; rebuilt here from the first build's script, which
was, and from the solved runs' files) and the starting pressure of the first build's and the second rework's
initialisation scripts. `template/` holds the files copied as they are from the solved runs: `controlDict` with its
coded monitor, the schemes, the solution controls and the thermophysical and turbulence properties.
`scripts/design.py` is the study's design script (its output renamed `design.json`, its comments' references to
the study's own files reworded); it regenerates `scripts/design.json` byte for byte. `scripts/extract_results.py` is
new. The study's drivers (the run guards, the cost cap, the 60 s checks, the export of the planes) are not here.

**Checked from this folder** on 14 Dec 2026, without running the solver:

- **The meshes.** `scripts/make_mesh.py shut` and `tilted` (gmsh 4.15.2, Python 3) write both solved runs'
  `points`, `faces`, `owner`, `neighbour` and `boundary` byte for byte.
- `./Allrun --setup-only shut` and `tilted` ran (in a scratch copy, on OpenFOAM v2512): checkMesh `-allGeometry
  -allTopology` reports "Mesh OK" for both (61,064 and 62,690 cells). `make_case.py` writes both runs' `constant/`
  (fvOptions, g, thermophysicalProperties, turbulenceProperties) and `system/` (controlDict, fvSchemes, fvSolution,
  decomposeParDict, topoSetDict, setFieldsDict, initialPlanes, initialPressure) byte for byte; `0/U`, `k`, `omega`,
  `nut`, `alphat`, `smoke` and `rho`, and `0/T` after setFields, are byte-identical to the solved runs'. `0/p` differs
  from the solved runs' by at most 1.0e-10 Pa in 4,702 (shut) and 4,769 (tilted) of the cells (the rework rounded
  some values the other way in the 15th digit) and `0/p_rgh`'s p0 by one unit in the last place (1.5e-11 Pa) on 10
  of its 138 faces; the files are otherwise the same. 2,479 (shut) and 4,297 (tilted) cells start from the barometric
  p, as in the study. **The t = 0 section (smoke, T, U, rho) is byte-identical to the study's** for both runs, and the
  starting pressure probes read the study's 99,988.4016 and 99,987.56619 Pa.
- The coded monitor in `controlDict` compiled and linked on v2512 (through postProcess, which then stops when the
  smoke's transport finds no flux).
- `scripts/extract_results.py` on the study's planes and monitors wrote `results/`. **It reproduces the clip's
  number**, 78.3 against 45.9 µg/m³ at 600 s, and the values at 0, 60, 120, 300 and 450 s above; the planes' diner box
  matches the study's per-step diner monitor to 5.2e-6 µg/m³ at every whole second in both runs, and the breathing
  zone matches the clip's own series at every write to within that series' rounding (5e-5 µg/m³).

**`Allrun` has not been run end to end**: the solve, the monitor over a solve and `extract_results.py` on a fresh run
are untested here. A rerun on the same cells should agree with these results closely but, in a buoyant turbulent flow
started from rest, not to the last digit; the shut line's ripple in particular may fall differently.

## Running it

You need [OpenFOAM](https://www.openfoam.com) v2512 or near it with MPI, and Python 3 with NumPy and the gmsh module
(`pip install gmsh`; the meshes were checked with gmsh 4.15.2, and another version may number or place the cells
round the window differently).

    cd cases/rangeHoodMakeupAir
    ./Allrun shut
    ./Allrun tilted
    python3 scripts/extract_results.py runs results

`./Allrun --setup-only <run>` stops before the solve; `./Allclean` removes the runs. Expect about 2-3 h for shut and
5 h for tilted on two cores each. Each run writes its section at 1,801 times (about 8.5 GB of uncompressed VTK; the
study gzipped them as they came) and a solver log of 0.1-0.3 GB; the volume fields are kept at 60, 300 and 600 s.
`results/` holds tables only; no fields, meshes, sections or logs.
