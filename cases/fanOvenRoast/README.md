# A Christmas turkey in the same oven with the convection fan on and off

People roasting a bird this month are told two things. America's Test Kitchen recommends the convection setting
"When roasting meats or vegetables where the aim is good browning or crispy skin (whole or bone-in poultry ...)",
and gives the rule followed here: "drop the oven temperature 25 degrees". The same page notes that "all our recipes
(and most recipes in general) are written for conventional ovens". Viking's use-and-care manuals say of their
"Conv Roast" setting, "Use this setting for whole turkeys, whole chickens, hams, etc.", but send a roast "using a
cooking bag, foil tent, or other cover" to conventional bake.

This case puts **the same fridge-cold turkey in the same preheated home oven twice, once with the fan on and the
dial at 325 °F and once with the fan off at 350 °F**, and follows the air round the bird for the first two minutes
after the door shuts. It is a vertical 2-D section through the middle of the oven, from the back wall to the door.
It is about where the hot air goes in those two minutes, not about cooking times, browning or juiciness.

    ./Allrun fan     # fan on, dial 325 F: the fan's two force zones and the heating ring behind the cover
    ./Allrun still   # fan off, dial 350 F: heat only from the hot walls

**The result.** **From 3 s of flow on, 56-62% of the fan oven's air is within 10 °F of its 325 °F dial, against
5-16% of the still oven's within 10 °F of 350 °F.** The fan drives a circuit round the whole cavity and keeps it
evenly hot; without it the oven layers, hottest under the ceiling, with the cold air off the bird pooling in and
under the pan: from 10 s on about half the still oven's air (48-55%) is more than 50 °F below its dial, against
15-17% of the fan oven's. **Over 60-120 s the air in the pan averages 187 °F with the fan and 91 °F without it**,
and the fan drives about 20 times as much air through the 20 mm gap between the bird and the pan's floor (19.7 times,
gross, both ways). The convective heat into the skin is about twice as large with the fan (1,074 against 564 W per
metre of section, 90-120 s), but **radiation from the walls is not solved**, and by hand it narrows the total to
about 1.1-1.25 times. Read [What it cannot](#what-it-cannot) before any number here: it is a 2-D section with the
skin held at 40 °F, and `Allrun` has not been run end to end.

## The oven and the turkey

x runs from the oven's back wall (x = 0) to the inside of the door glass (x = 0.50 m), y up from the cavity's floor
(y = 0) to its ceiling (y = 0.49 m). One cell (0.01 m) deep in z, so every flow, heat and area here is per metre of
the section's width.

| | | from |
|---|---|---|
| the cavity | a closed rectangle 0.50 m deep and 0.49 m high, the cavity of a 30-inch electric range; back wall, door, floor and ceiling no-slip walls | retailer listings give 24-1/8 x 19-1/4 x 19-1/2 in (0.61 x 0.49 x 0.50 m), as for `ovenDoorOpen` |
| the fan cover | a 3 mm steel plate 25 mm off the back wall, x 0.025-0.028, in two pieces, y 0.095-0.195 and 0.295-0.395; the 0.10 m gap between them (y 0.195-0.295) is the fan's intake. Behind it, x 0-0.025, is the fan's channel, open to the cavity at its top (y 0.395) and bottom (y 0.095) edges as well as through the intake | a true-convection oven has a fan in the middle of the back wall with a ring element round it, behind a cover (GE, LG, Bosch); the sizes ours |
| the roasting pan | 3 mm plates, open at the top: its floor x 0.064-0.464, y 0.117-0.120, its sides to the rim at y 0.18 (60 mm); it stands on the oven's wire rack, which is not modelled, so air passes freely under it and between its ends and the cover and door; adiabatic | ours |
| the turkey | breast up, a rounded dome \|(x - 0.264)/0.170\|^2.5 + \|(y - 0.235)/0.095\|^2.5 <= 1, 0.34 m front to back and 0.19 m high (x 0.094-0.434, y 0.140-0.330), standing for a 12-14 lb bird; on a V-rack that is not modelled, 20 mm of air between it and the pan's floor; its skin split at the pan's rim into `skinUpper` (above y 0.18) and `skinLower` | ours |
| the skin | held at 277.59 K (40 °F), the top of the fridge range, for the whole two minutes | ours |
| fan on | walls, door and cover at 435.93 K (325 °F); the fan and the ring as below | the 25 °F below the recipe's 350 °F is America's Test Kitchen's rule |
| fan off | walls, door and cover at 449.82 K (350 °F); the cover a passive plate; no force, no ring | |
| start | the door has just shut on the cold bird: the air at rest at the walls' temperature, its pressure hydrostatic with 1e5 Pa at the ceiling | ours |

**The walls are held at the dial's temperature**, as in a preheated oven whose thermostat holds it: they supply the
still oven's heat. The elements' glow, the thermostat's cycling and the heat the cold bird and pan take out of the
walls are left out of both runs.

**The fan.** The section cannot carry a radial impeller's swirl, so it carries the circuit the impeller drives: air
drawn in through the intake at the cover's middle, thrown up and down the channel behind the cover, out at its top
and bottom edges, forward along the ceiling and the floor to the door, and back past the bird. In the solve this is
**two force zones in the channel** (`constant/fvOptions`, written by `scripts/make_case.py`): `fanUp` (x 0-0.025,
y 0.300-0.390) pushing up and `fanDown` (y 0.100-0.190) pushing down, 0.0003499169082975133 N each on the 0.01 m deep
mesh (0.035 N per metre of width), ramped linearly from nothing at t = 0 to full at 1 s. **The force was fitted** in
pilot runs so that M, the time mean over 2-3 s of the highest speed on the channel's two exit lines (y = 0.095 and
0.395, x 0-0.025), is 2.0 m/s (accepted 1.8-2.2): the pilots gave 2.02 m/s on the final mesh, and the solved fan run
gives 2.05 m/s over 2-3 s and a highest exit speed of 1.98 m/s on average over 60-120 s. A search summary gives
1.8 m/s as the highest speed measured in a cold domestic fan oven, but that paper could not be read, so **the fan's
strength is ours. The heating ring is the channel's air held at 435.93 K**: every cell of the channel, x 0-0.025,
y 0.095-0.395, is fixed at the set point (`meteredTemperatureConstraint`, OpenFOAM's `fixedTemperatureConstraint`
with a meter added, in `src/ovenTools`), so the air the fan returns leaves the cover at the dial's temperature. In a
3 s restart from 120 s (below) the channel gave the fan oven's air 1,035 W/m, 96% of its heat, and the walls 38 W/m;
the still oven's walls gave all of its 560 W/m.

## The model

- **The mesh** (`scripts/make_mesh.py`, gmsh; `scripts/merge_thin_cells.py`): the section body-fitted, not
  stair-stepped, extruded one cell deep. Quads of about 3 mm in the cavity, the channel and its exits, 2 mm on the
  pan's faces, and on the skin a first layer 1.5 mm thick along 275 chords of 3.15-3.21 mm, growing to 3 mm.
  merge_thin_cells.py joins the eight cells narrower than 1.3 mm to a neighbour (convex unions, no point moved).
  **22,639 cells** (21,740 hexahedra, 891 prisms and the 8 joined cells), the narrowest 1.348 mm; checkMesh OK,
  non-orthogonality 29.93° at most, skewness 0.688. Patches: `back`, `door`, `floor`, `ceiling`, `cover`, `pan`,
  `skinUpper`, `skinLower` (walls) and `frontAndBack` (empty). topoSet makes the cell zones `fanUp` (247 cells),
  `fanDown` (245) and `channel` (830). Both runs use this mesh.
- **The air**: perfect gas (28.96 kg/kmol), c_p 1005 J/kg K constant, μ 2.5e-5 Pa s constant, Pr 0.71, sensible
  enthalpy; gravity 9.81 m/s²; RANS k-ω SST with the buoyancy production of k (`buoyancyTurbSource`), from k 1e-6
  m²/s² and ω 1 1/s; `nutUSpaldingWallFunction`, `kqRWallFunction`, `omegaWallFunction` and
  `compressible::alphatWallFunction` (Pr_t 0.85). No radiation model.
- **The solver** is `ovenClosedFoam` (`src/ovenClosedFoam`): OpenFOAM v2512's `buoyantPimpleFoam` with **the pressure
  reference pin dropped for compressible flow**. The stock solver fixes p_rgh at a reference cell in every pressure
  solve, even when the air is compressible and the closed cavity's absolute pressure is already set by its mass;
  pinning that cell replaces its continuity equation, and in these runs it made a local mass error that heated the
  cell far above every wall (see [How the case got here](#how-the-case-got-here)). In `ovenClosedFoam`,
  `p_rghEqn.setReference` and the initial shift of p to `pRefValue` apply only to incompressible flow; the stock
  closed-volume mass correction stays. One diagnostic line is added: the largest local continuity error, logged at
  every write. Nothing else in the solver is changed (`pEqn.H`, `createFields.H` and `buoyantPimpleFoam.C` against
  the v2512 source). `pRefCell` and `pRefValue` are still read from `fvSolution`, but not used.
- **Numbers**: backward in time, adjustable step at Courant 1 and at most 0.02 s; two outer and two pressure
  correctors; `limitedLinearV 1` for U, **upwind for the enthalpy** (`Gauss upwind`), `limitedLinear 1` for the
  kinetic energy, bounded upwind for k and ω; `cellLimited Gauss linear 1` gradients and `limited 0.5` corrections.
  GAMG for p_rgh, PBiCGStab for the rest. Two ranks each, scotch, collated.
- **Writes**: fields every 0.25 s (481 writes, binary); the section (`clipPlane`, the plane through the middle of
  the one-cell-deep mesh, so every cell's T, U, k and p_rgh) as VTK at every write; the t = 0 section from
  `system/export0`. `temperatureBounds` logs the air's lowest and highest T at every step.
- **The monitor** (`ovenMonitor` in `src/ovenTools`, at every write, to `postProcessing/monitors/monitors.csv`): the
  heat the air gives `skinUpper` and `skinLower` (-α_eff ∂h/∂n over the patch, per metre); the mean air speed within
  20 mm of the skin; the gross flow each way across the channel's exit lines, the intake (x = 0.028, y 0.195-0.295)
  and three segments of the vertical line x = 0.264 through the bird's middle (ceiling to breast, y 0.330-0.490;
  bird to pan floor, y 0.120-0.140; under the pan, y 0-0.117), each from 400 points; the air's mean, standard
  deviation and 5th percentile of T; the mean T above y 0.40 and below y 0.10; the mean and lowest T of the air in
  the pan (x 0.067-0.461, y 0.120-0.180, outside the bird); the mean speed; and, from 2 to 3 s, the highest speed on
  the exit lines every step (`fit.csv`, for the fan's fit). **Its `ring_heat_W_per_m` column must not be used**: it
  takes the ring's heat from the energy matrix's residual, which in a parallel run already includes the coupling
  across the processor boundary, and then adds the neighbouring processor's part again, so its value depends on the
  decomposition (it reads -803 W/m at 120 s, where the energy balance gives +1,035). `scripts/extract_results.py`
  leaves it out.

## Results

`results/fan/history.csv` and `results/still/history.csv` are `scripts/extract_results.py` on the solved runs'
monitors and sections, every 0.25 s, with the shares of the air near each oven's dial added from the sections
(area-weighted). `results/summary.csv` and `summary.txt` give both runs at eleven times and as means over the late
window.

| | 0.5 s | 1 s | 3 s | 6 s | 10 s | 60 s | 120 s |
|---|---:|---:|---:|---:|---:|---:|---:|
| air within 10 °F of the dial, fan on (325 °F), % | 91.8 | 85.5 | **62.0** | 57.5 | 57.9 | 56.8 | **57.1** |
| air within 10 °F of the dial, fan off (350 °F), % | 92.0 | 86.7 | **15.8** | 7.7 | 5.4 | 7.8 | **7.4** |
| air more than 50 °F below the dial, fan on, % | 4.5 | 8.2 | 13.7 | 15.4 | 16.0 | 15.6 | 15.7 |
| air more than 50 °F below the dial, fan off, % | 4.8 | 8.8 | 19.3 | 31.7 | 48.3 | 52.2 | 52.1 |

| means over 60-120 s (heat over 90-120 s) | fan on | fan off |
|---|---:|---:|
| air in the pan, °F | **187.0** | **90.7** |
| coldest air in the pan, °F | 44.6 | 40.2 |
| air in the oven, °F | 296.5 | 275.5 |
| air above y 0.40 m (under the ceiling), °F | 308.7 | 332.6 |
| air below y 0.10 m (along the floor), °F | 325.0 | 268.7 |
| gross flow through the gap between bird and pan (x = 0.264), both ways, m²/s per m | **0.0046** | **0.00023** |
| gross flow over the breast, both ways, m²/s per m | 0.0157 | 0.0078 |
| gross flow under the pan, both ways, m²/s per m | 0.0294 | 0.0143 |
| mean air speed within 20 mm of the skin, m/s | 0.38 | 0.11 |
| mean air speed in the oven, m/s | 0.50 | 0.10 |
| convective heat into the skin, above / below the pan's rim, W/m | 915.6 / 158.4 | 492.8 / 70.8 |
| convective heat into the skin, all of it, W/m | **1,073.9** | **563.5** |

**The two ovens start alike.** At t = 0 both are at their dials; in the first two seconds only a cold film round the
bird appears in each, and the shares of air near the dial fall together (77% at 2 s in both). Between 2 and 3 s they
part: the fan, up to full force at 1 s, has its jets running along the ceiling and the floor to the door and back over
the bird, while the still oven's cold film slides off the bird into the pan and spreads. **From 3 s on the fan oven
keeps 56-62% of its air within 10 °F of 325 °F, the still oven 5-16% within 10 °F of 350 °F**, and the shares
change little after about 10 s. In the still oven the air near its dial is a band along the ceiling and the hot
walls, over a cooler upper layer and cold air in and under the pan; the fan oven is hot throughout, with a cool eddy
downstream of the bird and cool air drawn from the bird into the intake. Though its dial is 25 °F lower, the fan
oven's air averages 296.5 °F over 60-120 s against the still oven's 275.5 °F, and along the floor it is at its dial
(325.0 °F) where the still oven's is 81 °F under its own; only under the ceiling is the still oven's air the hotter.

**The pan.** The fan drives air through the 20 mm gap under the bird toward the back, 0.0046 m²/s per metre, about
20 times (19.7) the still oven's 0.00023 m²/s each way, and through the space under the pan twice as much. So the air
in the pan averages 187 °F with the fan and 91 °F without it over 60-120 s; the coldest air in the pan, at the skin,
is near 40-45 °F in both.

**The heat.** The air gives the skin 1,073.9 W/m with the fan and 563.5 W/m without it over 90-120 s (1.91 times;
1,096.5 and 549.4 W/m at 120 s). This is the convective part only. Radiation from the walls is not solved; by hand
(emissivity 0.95, the skin seeing only hot walls), it adds 910 W/m to the fan oven's upper skin and 1,056 W/m to the
still oven's (the still oven's walls are 25 °F hotter), and an upper bound of 521 and 605 W/m more on the lower skin,
which the pan in fact shields. With those added the fan oven's total is 1.13-1.23 times the still oven's, not 1.9.

**Checks.** Both runs ended normally at 120 s: the fan run in 209,297 steps and 18,865 s of wall time, the still run in
45,440 steps and 4,526 s, two ranks each. At every step the air stayed between the skin's 277.59 K and its hottest
wall plus 0.5 K: the fan oven's highest was 436.11 K, 0.18 K over its walls, and the still oven's 449.82 K, its walls'
own. The closed cavity's mass changed by -1.8e-8 (fan) and +1.7e-8 (still) of itself over the two minutes; the
largest local continuity error at the last write was 3.0e-5 and 6.5e-5 kg/m³s. k was bounded (clipped from a small
negative value) a few times in each run. Copies of both runs restarted from their 120 s fields for 3 s with the same
solver and settings, logging every step's wall heat, the channel's energy budget and the total energy, close the
energy balance to 0.24 W/m (fan) and 0.19 W/m (still), 0.02% and 0.03% of the skin's heat. The convective heats here
agree with the study's own report (1,073.91 and 563.55 W/m over 90-120 s). This is a startup transient: the monitors
fluctuate in narrow bands after the first few seconds, and no steady state is claimed. There is no mesh or time-step
study, and nothing is validated against an experiment.

## What the clip shows, and what it does not

The clip shows the same oven twice, fan off at 350 °F above fan on at 325 °F, each the whole cavity in side section
with the back wall and fan cover on the left and the door on the right, from 0 to 120 s of flow at 6 times speed (one
solved write a frame, 481 frames at 24 fps, 20.04 s). **Each oven's air is coloured by its temperature minus its own
dial**, from 100 °F or more below it (blue) to at the dial (red), so red means near the dial in each oven, not the
same temperature in both. Parcels move with the air, each frame on that write's own flow for 0.03 s of flow (the fan's
jets at 2 m/s would cross the oven in one frame of the clip). No number is on the panels. On that scale both pans read
the same deep blue, since both are more than 100 °F below their dials (138 and 259 °F); the difference shows in the air
under and beside the pan.

**The impeller and the heating ring in the fan oven are drawings**: the solve has the two force zones and the channel
held at the set point, as above. The still oven's same parts are drawn grey and its walls carry a hot line, under
"heat from the hot walls". The cover's plates are drawn 12 mm wide over their 3 mm solved holes. **The bird's 20 mm
rack is not drawn**, so the bird seems to float over the pan, as it does in the solve. The bird and the pan are
painted over their holes in the mesh.

## What it cannot

- **It is a vertical 2-D section, back wall to door, per metre of width.** Every flow and heat here is per metre of
  the oven's width, and nothing can go round the bird's sides; its legs and wings, and the impeller's swirl, are not
  in it. The heats are per metre of section, not a whole bird's cooking power.
- **One mesh (22,639 cells), no mesh or time-step study, and nothing validated against experiment.** The enthalpy is
  carried upwind, which adds numerical diffusion: the temperatures stay inside their physical bounds, but that does
  not show the heat transfer is accurate. The study's own figures clip the cold air next to the skin on their colour
  scales; the numbers, not the colours, are the check.
- **Radiation is not solved.** The convective heat into the skin is about twice as large with the fan (1,074 against
  564 W/m, 90-120 s), but radiation from the walls, which is larger in the hotter still oven, narrows the total to
  roughly 1.1-1.25 times by hand. Neither the hand figure nor the convective one is a measured heat flux, and the
  clip names no winner on heat.
- **The skin is held at 40 °F for the whole two minutes**: there is no meat behind it, no warming, no evaporation and
  no browning. This is the two minutes after the door shuts, not a roast, and says nothing of cooking times.
- **The fan is modelled, not drawn from a real oven.** The channel's air is held at the set point and driven by two
  force zones fitted to about 2 m/s at the cover's edges; that speed is ours. The impeller and heating ring in the
  clip are drawings, and the bird's 20 mm rack is not drawn.
- **The walls are an ideal thermostat** at the dial's temperature, with no elements' glow, no cycling and no
  warming or cooling of the steel; the pan is adiabatic and holds no heat.
- **The study's `ring_heat_W_per_m` column double-counts the processor coupling** and must not be used; the ring's
  heat is the 1,035 W/m of the restart's energy balance.
- **One electric oven**, one bird in one pan, the dials 25 °F apart; gas ovens and other loads are outside it.
- **`Allrun` has not been run end to end** (below).

## Sources

- America's Test Kitchen, "Should You Be Using Your Oven's Convection Setting?",
  https://www.americastestkitchen.com/how_tos/13972-should-you-be-using-your-oven-s-convection-setting (read 9 and
  11 Dec 2026)
- Viking F20686 and F20507 use-and-care manuals, "Conv Roast", ManualsLib,
  https://www.manualslib.com/manual/1300435/Viking-F20686.html?page=23 (read 9 Dec 2026)
- How a true-convection oven is built, from the makers' pages as search results (not read in full): GE, "True
  European Convection Systems"; LG ProBake Convection; Bosch
- The cavity: retailer listings of a 30-inch electric range, as in `cases/ovenDoorOpen`

## How the case got here

The runs were solved on a cloud workspace with OpenFOAM v2512, the two side by side on two ranks each on four
physical cores, on 9 Dec 2026.

- **The mesh and the fan's force.** A first mesh of 41,223 cells projected 11-19 h for 120 s; coarsening the channel
  to about 3 mm gave 26,381 cells. On it the first force, 0.0006 N per zone, gave M = 2.62 m/s; scaled by
  (2.0/2.62)², 0.0003499169082975133 N gave 2.006 m/s. The final mesh, with the layer on the skin above, gave
  2.023 m/s with the same force, which was kept. One outer corrector instead of two failed at 0.92 s, so two stayed.
  These pilots ran with the stock solver.
- **The first production pair is not used.** It ran the stock `buoyantPimpleFoam` with `limitedLinear 1` for the
  enthalpy. Scanned write by write, its still oven's air rose above its hottest wall from 26 s and reached 524.4 K at
  73 s, 74.6 K over the walls, and its fan oven reached 443.2 K at 5.25 s, 7.3 K over; the final fields did not show
  it. Upwind enthalpy alone, and then upwind with Euler in time, still failed at about 15 and 16.8 s, and those runs
  are not used either. The hot spot followed the pressure reference cell (the first processor's cell 417) through
  three decompositions, and an instrumented run found the cell's heating came from a local mass imbalance, not from
  any heat source. So the pin was dropped (`ovenClosedFoam`, above), the enthalpy kept upwind, backward time and the
  other settings restored, and both runs solved again from rest to 120 s. Those are the runs here.
- **The energy check.** The ring meter read negative, which at face value is a 25-30% hole in the fan oven's energy.
  Copies of both runs were restarted from 120 s for 3 s with the energy terms logged at every step (the balance in
  Checks): the meter was at fault, as above, and the runs' files were left unchanged.

**From the study to this folder.** `scripts/make_mesh.py` is the study's mesh script, its geometry, checks and gmsh
settings unchanged, less the geometry drawing; `scripts/merge_thin_cells.py` is the study's, unchanged.
`scripts/make_case.py` writes the dictionaries and fields the study wrote and then edited during the runs, as the
solved runs have them; `template/` holds what both runs share. `src/` is the study's solver and library source,
with the solver's include path written as `$(FOAM_SOLVERS)` instead of the workspace's. `scripts/extract_results.py`
is new. The study's drivers (the cost gates, the per-rank CPU pinning, the restarts for the energy check) are not
here.

**Checked from this folder** on 12 Dec 2026, without running the solver:

- `scripts/make_case.py` writes both solved runs' `0/` (U, T, p, p_rgh, k, ω, ν_t, α_t), `constant/` (fvOptions, g,
  radiationProperties, thermophysicalProperties, turbulenceProperties) and `system/` (controlDict, decomposeParDict,
  export0, fvSchemes, fvSolution, topoSetDict) byte for byte, when given the solved polyMesh and the study's path for
  the abort file; by default the controlDict differs only there.
- **The rebuilt mesh is the solved mesh, numbered differently.** gmsh numbers the nodes differently from one run to
  the next (the study's own script does too, and gmsh 4.13.1-4.15.2 from pip all did), so the rebuilt mesh does not
  match the solved files byte for byte. It has the same 22,639 cells, each with the same points, the same faces on
  every patch and the same cells in each zone; its points are within 1e-10 m of the solved ones, and its `boundary`
  file is byte-identical. Written on it, `fvSolution` is byte-identical and `0/p` and `0/p_rgh` carry the same value
  in every cell. A rebuilt run is therefore the solved setup with its cells in another order, which a solve will not
  repeat bit for bit.
- `./Allrun --setup-only fan` and `still` ran: `src/ovenTools` and `src/ovenClosedFoam` compiled against v2512,
  checkMesh OK with 22,639 cells, non-orthogonality 29.93° and skewness 0.688 as the study's, topoSet's zones, the
  t = 0 section (the same values as the study's), and the decomposition into two (scotch splits 11,272/11,367 cells
  for fan here against the study's 11,375/11,264).
- `src/ovenClosedFoam` is v2512's `buoyantPimpleFoam` source with the three changes above and no others.
- `scripts/extract_results.py` on the study's monitors and sections wrote `results/`; its shares near the dial agree
  with an independent reading of the sections to 5e-7, and its heats with the study's report.

**`Allrun` has not been run end to end**: the solve, and `extract_results.py` on a fresh run, are untested here. A
rebuilt run should agree with these results closely but, in a turbulent flow started from rest on renumbered cells,
not to the last digit.

## Running it

You need [OpenFOAM](https://www.openfoam.com) v2512 or near it with MPI and `wmake`, and Python 3 with gmsh
(`pip install gmsh`) and NumPy.

    cd cases/fanOvenRoast
    ./Allrun fan       # [nProcs]: 2 by default
    ./Allrun still
    python3 scripts/extract_results.py runs results

`Allrun` builds `src/` into `$FOAM_USER_APPBIN` and `$FOAM_USER_LIBBIN` (`ovenClosedFoam`,
`libovenToolsProduction.so`). `./Allrun --setup-only <run>` stops before the solve; `./Allclean` removes the runs and
the build. Expect about 5.5 h for the fan run and 1.5 h for the still run on two cores. Each run keeps all 481 field
writes (about 2 GB), writes its section as uncompressed VTK at every write (about 1.5 GB), and the fan run's log, with
the temperature bounds at every step, reaches about 0.6 GB. `results/` holds tables only; no fields, meshes,
sections or logs.
