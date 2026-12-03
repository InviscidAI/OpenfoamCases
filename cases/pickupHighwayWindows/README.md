# A hot pickup on the highway: the driver's window down, or all four

A crew-cab pickup has stood in the sun, its cab at 120 °F with the dashboard and seats hotter still, on a 100 °F day.
The driver pulls onto the highway, and at 70 mph, with the windows shut, puts the windows down: either the driver's
own, or all four. How fast does the outside air reach the people in the back, and how hot is the air at their heads?
Viewers of [`sedanStillAir`](../sedanStillAir)'s clip asked for this: "try all windows down but driving", and "Can you
do it when you're like at highway speeds and one window is down vs multiple windows down". This case opens the windows
of the same pickup at the same speed both ways and follows the first 8 s. It is about airing only, not the A/C, and
says nothing about children or pets left in a car.

    ./Allrun prerun          # the closed pickup at 70 mph: the outside flow develops round the shut cab
    ./Allrun driverWindow    # from the pre-run's last write: the driver's window opens at t = 0, 0-8 s
    ./Allrun fourWindows     # the same, all four windows open at t = 0

**The result.** **With all four windows down the back seat's air is at 104 °F within about 3 s and stays there; with the
driver's window alone it is 111 °F at 4 s and still 109 °F at 8 s.** Both cabs start at 119.7 °F (321.85 K) with the
outside air at 100 °F (310.93 K). Four windows take the air in at the rear windows and let it out at the front ones,
and flush the cab in 2-3 s: outside air makes up 75% of the cab at 2 s, 85% at 3 s and 98% at 8 s. The driver's
window alone trades the cab's air in and out through the one opening, about 0.85 m³/s each way, and has replaced 53%
of it at 4 s and 78% at 8 s. Neither back seat reaches the outside air's 100 °F: the incoming air passes the 129 °F seats
and the 165 °F dashboard, which are held hot. Read [What it cannot](#what-it-cannot) before any number here, and in
particular: **the two runs differ in time scheme** (the driver's-window run is Euler, because the backward scheme let
the shut cab's standing acoustic mode grow and wrecked the first solve of that run; the four-window run kept
backward), which may understate the one-window exchange by about 5%; **the window throb is only partly resolved**; the
walls are rigid, there is no gravity and no mesh study, and the outside flow at t = 0 came from a pre-run whose drag was
still drifting.

The pickup, its four people, the mesh and both runs are this case's. The hot surfaces and their temperatures are
[`sedanStillAir`](../sedanStillAir)'s, from measured cars, and its dictionaries are the starting point for this
case's, changed as [The model](#the-model) says.

## The pickup

x runs rearward from the front bumper, y towards the passenger side (the right in a US car, so the driver sits at
-y) and z up from the road; metres. Every edge lies on the 4 cm lattice of the cab's mesh. The sizes are ours, near a
full-size crew-cab pickup's (about 5.9 m long, 2.0 m wide and 1.9 m tall); **the windows, the cab and everything
inside are our estimates, not measurements**, and no maker or model is meant.

| | value |
|---|---|
| the body | x 0-5.88, y -1.00 to 1.00, z 0.40-1.92 m: the body from bumper to tailgate up to z 0.92, the hood and the cab's lower half to x 4.20 and z 1.28, the cab's upper half from the windscreen, raked from (x 1.76, z 1.28) to (x 2.52, z 1.92), to the cab's back at x 4.20, the roof at z 1.92; the rakes stepped on the lattice. **No mirrors**, no styling |
| the bed | open, x 4.28-5.88, its floor at z 0.92, walls and tailgate 0.08 m thick to z 1.40, empty |
| the wheels | four boxes, x 0.56-1.28 and 4.24-4.96, \|y\| 0.72-1.00, from the road to the body's underside at z 0.40; standing still on the moving road (no rotation, no gap to the road) |
| the cab's air | x 1.96-4.04, \|y\| ≤ 0.80, z 0.48-1.84, behind the windscreen's inner face through (x 1.84, z 1.28) and (2.60, 1.92); the side walls and doors 0.20 m thick. **2.616 m³ of air** with the seats, dashboard and people out, **2.885 m³** with the four window reveals |
| the windows | front x 2.44-3.20, rear x 3.32-3.96, all z 1.28-1.76 (0.48 m tall), fully down when open: **0.365 m² front and 0.307 m² rear**, of which the rear bench's back covers 0.019 m² at the inner face, leaving 0.288 m² there. The glass is in the outer face (\|y\| = 1.00), so a shut window leaves a 0.20 m deep reveal open to the cab. The windscreen and roof are shut and the cab's back is a solid wall: no sliding rear window, no vent |
| the dashboard | x 1.96-2.44, z 0.96-1.32, the cab's full width |
| the seats | solid boxes: two front buckets (cushions x 2.44-2.92, \|y\| 0.12-0.72, z 0.48-0.80; backs x 2.92-3.08 to z 1.44; headrests x 2.96-3.04, \|y\| 0.30-0.54, to z 1.64) and a three-seat rear bench (cushion x 3.36-3.80, z 0.48-0.80; back x 3.80-4.04 to z 1.40; three headrests x 3.84-3.92 to z 1.60) |
| the people | four, each four solid blocks (torso, head, thighs, shins) at \|y\| 0.22-0.62, heads 0.20 m front to back, 0.16 m wide and 0.24 m tall at \|y\| 0.34-0.50, z 1.40-1.64: the front row's heads at x 2.72-2.92, the rear row's at x 3.60-3.80. **They give off no heat**: their surfaces are adiabatic |
| the surfaces | inside, held for the whole run: the dashboard at 346.95 K (164.8 °F), the seats at 327.05 K (129.0 °F), the rest of the cab's inside (headliner, floor, door trim, the windscreen and the cab's back wall) at the cab's 321.85 K (119.7 °F). The shut side glass, the people, the outside of the body, the wheels and the road are adiabatic |
| outside | 310.93 K (100 °F), dry air at 1e5 Pa, coming at 31.29 m/s (70 mph) with 1% turbulence intensity and a 0.5 m length scale; still air, no crosswind. The road moves with the air under the pickup held still |
| the domain | x -4.48 to 15.36, y -3.84 to 3.84, z 0-4.48 m: 4.48 m ahead of the bumper and 9.48 m behind the tailgate. The pickup's frontal area, 3.264 m², is **9.49% of the inlet's** |

**The two runs** have the same pickup, mesh, outside flow and cab at t = 0; only which windows are open differs.

- **driverWindow**: the front-left window open, the other three shut.
- **fourWindows**: all four open.

**The heads.** "The back seat" is the volume mean of two boxes of air, 0.16 m along x, 0.20 m across and 0.20 m high
(z 1.44-1.64 m), 100 cells and 0.0064 m³ each, just in front of the two rear passengers' faces at x 3.44-3.60, \|y\|
0.32-0.52. The front row's two boxes are at x 2.56-2.72.

**At t = 0** (`scripts/prepare.py`) the outside flow is the pre-run's last write, cell for cell. In the cab and in the
four window reveals the air is reset to rest at 321.85 K and 1e5 Pa, with no outside air in it, and the hot surfaces
are switched on. The windows open at once, not winding down.

**The pre-run** (`./Allrun prerun`): the same pickup with all four windows shut (the glass a pair of walls on each
window's outer face), the cab's air at rest at the outside's 310.93 K and every surface adiabatic, so that the flow
round the closed cab is developed before any window opens. **The outside flow the solved runs started from** came from
two pre-run stages of 1.5 s each on 16 ranks: the first from uniform flow with the domain's sides and top as slip walls,
which left a regular acoustic ringing in the box, and the second, from the first's last write, with the open sides and
top these scripts write. The first stage's dictionaries are not shipped; `./Allrun prerun` runs 3 s from uniform flow
with the open boundaries instead (`PRERUN_END` sets the length). In the second stage the total drag, in 0.25 s blocks,
was 1,502, 1,437, 1,449, 1,368 and 1,506 N, with the pressure drag 1,349 N over 1-1.25 s and 1,487 N over 1.25-1.5 s:
**still drifting, not a converged mean** (`results/tests.json`). The shut windows passed at most 6e-11 m³/s.

## The model

`rhoPimpleFoam` (OpenFOAM v2512), compressible, air a perfect gas (Cp 1005 J/kg K, molar mass 28.96, μ 1.82e-5 Pa s,
Pr 0.71, its sensible enthalpy referred to 310.93 K). **Compressible because the throb needs it**: with the air
incompressible and one window open, as much air must leave the cab as enters at every instant, and the cab cannot
breathe in and out through its window. The turbulence is k-ω SST DDES (`kOmegaSSTDDES`, delta the cube root of the cell
volume, Prt 1), so the eddies shed off the window's edges are resolved where the mesh allows, **with wall functions**
on every wall (`kqRWallFunction`, `omegaWallFunction`, `nutkWallFunction`,
`compressible::alphatJayatillekeWallFunction` with Prt 1). **No gravity**: at 31 m/s outside, buoyancy plays no part,
but it would act on the slower air inside the one-window cab, and it is left out. **No radiation.**

U by LUST with grad(U), h, K and the tracer by limitedLinear 1 (K linear), k and ω by upwind (limitedLinear bounded k
repeatedly in the first start-up attempt), laplacians corrected. Two outer and two pressure correctors with a momentum
predictor; p by GAMG to 1e-8 (relTol 0.01) and the final solve to 1e-7 (relTol 0, at most 100 iterations). Adaptive
steps at Courant 1 (maxDeltaT 1 ms, the first step 8e-6 s): 0.21-0.53 ms, median 0.35 ms (driverWindow) and 0.34 ms
(fourWindows). The pressure coupling is implicit, not limited by the speed of sound; the acoustic Courant number, the
speed of sound times the step over the cell size, is about 3 in the cab's 4 cm cells and about 6, at most 9.4, in the
2 cm cells round the windows. **Time: Euler in driverWindow, backward in fourWindows and in the pre-run**; see
[The time scheme](#the-time-scheme). The `pRefPoint` and `pRefValue` in `fvSolution`, and their comments, come with
the solution settings from [`radiatorUnderWindow`](../radiatorUnderWindow); here the open boundaries fix the pressure
level and they play no part.

**Boundaries.** The inlet fixes U, T, k and ω (k 0.147 m²/s², ω 1.40 1/s). The outlet and the open sides and top are
`waveTransmissive` in p (γ 1.4, toward 1e5 Pa over a relaxation length of 5 m), so pressure waves from the opening
windows leave rather than ring in the box, though no boundary is perfectly anechoic; U is `inletOutlet` at the outlet
and `freestream` on the sides and top, T, k, ω and the tracer `inletOutlet`. The road is a wall moving at 31.29 m/s;
the pickup, wheels, seats and people are no-slip walls. The outside air is a passive tracer (`scalarTransport`,
`outdoor`, diffusivity μ/0.71 plus the turbulent viscosity), 1 for outside air and 0 for the cab's at t = 0.

**The mesh** (`scripts/build.py`), one set of cells for every run: a background of 0.32 m cubes (blockMesh, 62 x 24 x
14), refined by snappyHexMesh, castellated only, without snapping or layers: 0.16 m in a far box (x -1.92 to 10.24,
\|y\| ≤ 2.24, z 0-3.20), 0.08 m near the pickup (x -0.64 to 7.04, \|y\| ≤ 1.44, z 0-2.40), 0.04 m over the cab (x 1.72-4.20,
\|y\| ≤ 1.12, z 0.40-2.00) and round the hood's sides, the wheels and the bed, and **0.02 m in a band round each side's
windows** (x 2.36-4.04, \|y\| 0.72-1.12, z 1.20-1.84), two cells between levels. The solid cells are chosen by cell centre
and cut out with topoSet and subsetMesh, so every solid is stepped on its cells. The cut faces are sorted into
`bodyExterior`, `dashboard`, `seats`, `occupants` and `cabinInterior` (every face bounding the cab's air,
\|y\| ≤ 0.80, the windscreen's steps included); the windows are face zones on the cab's side (\|y\| = 0.80) and on the
glass line (\|y\| = 1.00), positive into the cab; the head boxes, rows, cab and cab-with-reveals are cell zones. A shut
window is a pair of walls (`glass<Window>_master` and `_slave`) made by createBaffles from its outer face zone, so the
three runs' meshes have the same cells in the same order. **320,557 cells.** `checkMesh` passes; **the extended check
(`-allTopology -allGeometry`) does not**: it flags 100 cells with a small determinant near the stepped geometry and 14,239
concave split-face cells at the refinement steps. `results/mesh.json` has the patch, window and zone sizes. One mesh,
**no mesh study**.

**The monitor** (`scripts/diagnostics.template`, a coded function object run every step, writing a row every step
into `postProcessing/diagnostics92/diagnostics.csv`; the name is our build's): the volume, mass, volume- and
mass-mean temperature, outside-air mass, sensible enthalpy above 310.93 K, pressure-volume and kinetic energy of the
cab, the cab with its reveals, each row and each head box; the gross flow each way through each window's inner and
outer face, in m³/s and kg/s, split into front and rear halves and lower and upper halves, with the enthalpy, kinetic
energy and tracer it carries and its diffusive heat; the heat into the air from the dashboard, seats and the rest of
the inside; the mean pressure on each shut window's glass; the pressure drag; the hottest and coldest air in the cab,
the fastest air, the acoustic Courant numbers and the twelve cells of highest Courant number on each rank every
0.0125 s; and, summed every step, the surfaces' heat and the enthalpy and kinetic energy carried and diffused through
the outer faces. `earProbes` records p, U and T every step at the four front-of-face points and the cab's centre and
just inside and outside each window. The planes, every 0.0125 s from t = 0: the plan at head height (z 1.52 m)
interpolated and as cell values, and the lengthwise section through the driver's side (y -0.42 m); the driverWindow
run also wrote the head plans every 0.0025 s over 4-4.5 s. `vehicleForces` writes the forces every step.

## The time scheme

**The first driverWindow run, solved with backward like fourWindows, broke down.** Its in-cab pressure, the largest
standard deviation over the five in-cab probes in 0.25 s windows, sat at 57-108 Pa up to 1.25 s, as the four-window
cab's did (31-82 Pa throughout), and then grew by a factor of about e every 0.5 s: 170 Pa over 1.25-1.5 s, 757 Pa over
2-2.25 s, 2.3 kPa at 3 s, saturating near 3.8 kPa from 4.5 s. The spectrum put it at 120-132 Hz and later 260 Hz: a
standing acoustic mode of the closed cab, half a wavelength across about 1.4 m, not the window's throb near 20 Hz.
Swings of kilopascals compressing and expanding the air pulled the cab's mean temperature below the mixing line from
about 3.7 s (the coldest it could be from mixing in outside air alone), through 100 °F at 5.5 s to 93.8 °F at 8 s,
and the cab's energy balance over 0.1-8 s missed by 64 kJ. With four windows open the mode loses its energy out of
the openings and never grew.

**The test that found it** (`results/tests.json`, `time_scheme_test`). Four copies of the broken run were restarted
from its own 4 s write, where the mode was fully grown, on the same 8-rank partition, and run for about 0.2-0.3 s,
each changing one thing. The rule, fixed before the results: the change must bring the cab back to the four-window
cab's level, about 100-200 Pa, and keep it there. The largest in-cab standard deviation over 0.025 s windows:

| copy | change | at 4.025 / 4.1 / 4.2 / 4.275 s, Pa | wall s a second of flow |
|---|---|---|---|
| the broken run | none | 3,609 / 3,540 / 4,016 / 4,066 | |
| unchanged | none | 3,643 / 3,527 / 1,832* | about 1,000 |
| Euler | `ddtSchemes` backward to Euler | 80 / 13 / 51 / 7 at 4.225 | about 1,200 |
| outer 4 | `nOuterCorrectors` 2 to 4 | 2,696 / 1,484 / 993 / 622 | about 2,000 |
| Courant 0.5 | `maxCo` 1 to 0.5 | 3,486 / 3,229 / 2,473 at 4.15 (stopped) | about 2,400 |

\*a part window. The unchanged copy repeats the broken run to 1-2%, so the test reproduces the breakdown. Euler alone
removes the mode within 0.025 s; converging each step harder or halving the step leaves it at 0.5-2.5 kPa by the end of
its copy, several to more than ten times the four-window level. The cause is the second-order backward scheme with two segregated outer
correctors at this acoustic Courant number, which lets the cab's standing mode grow from noise once the cab has to
breathe through a single opening.

**So driverWindow was solved again from t = 0 with Euler**, everything else unchanged: the same mesh, partition,
initial fields, boundaries, models and sampling (the fields were written every 1 s rather than every 4 s). That is the
run in `results/driverWindow/`. Its in-cab pressure stays at 35-135 Pa over 0.25 s windows for the whole 8 s, its
energy closes to 0.35% and its cab never falls below the mixing line after start-up but for 0.11 K at 0.35 s (Checks
below). **fourWindows was not solved again and is backward**, so the two runs differ in time scheme.

**What Euler costs.** It damps acoustics at this step. At the cab's 120 Hz mode, ωΔt is about 0.25, and the mode loses
more than half its amplitude each period, which is the point. At a 20 Hz throb, ωΔt is about 0.04, adding a damping of
about 2.6/s against the roughly 6-12/s of a resonance with a Q of 5-10, so a throb would be weakened, not removed. It
also damps the resolved eddies: up to 1.25 s, while the first run was still sound, **the Euler run carried 16% less
gross flow through the window** (0.82 against 0.97 m³/s each way over 0.5-1.25 s) and its cab held **3-7% less outside
air** (0.098, 0.190 and 0.228 against 0.101, 0.201 and 0.244 of the cab with its reveals at 0.5, 1 and 1.25 s); the
back seat was 1.1 °F cooler with Euler at 0.5 s and 0.3 and 1.8 °F warmer at 1 and 1.25 s. **So the one-window run may
understate its exchange by about 5%**, which flatters four windows slightly. It is small next to the difference between
the runs (a cab 18% against 54% outside air at 1 s, 78% against 98% at 8 s), but it is a difference of scheme between the
runs, not of physics.

`./Allrun` solves each run with the scheme it was solved with: Euler for driverWindow, backward for fourWindows and the
pre-run. `SCHEME=backward ./Allrun driverWindow` repeats the first, broken run's setting; `SCHEME=Euler ./Allrun
fourWindows` gives a matched pair, which **we have not solved**.

## Results

`results/summary.txt` and `results/summary.json`, and `results/<run>/history.csv` (every 0.0125 s: temperatures,
outside-air shares, the gross flows through each window's outer face and the hot surfaces' heat), from
`scripts/extract_results.py`; the checks before and around production are `results/tests.json`.

| the back seat, °F | 0.5 s | 1 s | 2 s | 3 s | 4 s | 6 s | 8 s |
|---|---:|---:|---:|---:|---:|---:|---:|
| driverWindow | 118.4 | 116.5 | 114.1 | 112.3 | **111.3** | 109.8 | **109.2** |
| fourWindows | 112.7 | 107.2 | 105.1 | 103.9 | **103.7** | 103.4 | **103.5** |
| driverWindow, cab mean | 118.0 | 116.2 | 114.7 | 113.3 | 112.2 | 110.7 | 109.9 |
| fourWindows, cab mean | 114.0 | 110.4 | 107.6 | 106.2 | 105.5 | 105.2 | 105.2 |

The back seat's numbers are its mean over the 0.25 s of flow before each time, as in the clip: the instantaneous
value swings by 1-6 °F within a quarter second as eddies off the window edges pass. Instantaneous, they read 117.6 and
111.0 °F at 0.5 s and 109.1 and 103.6 °F at 8 s (`summary.txt`).

| outside air, % | 0.5 s | 1 s | 2 s | 3 s | 4 s | 8 s |
|---|---:|---:|---:|---:|---:|---:|
| in the cab, driverWindow | 8.7 | 18.1 | 31.5 | 43.4 | 52.9 | 77.8 |
| in the cab, fourWindows | 31.1 | 53.9 | 74.6 | 85.3 | 92.1 | 98.2 |
| at the back seat, driverWindow | 10.8 | 17.2 | 31.1 | 46.6 | 57.2 | 78.8 |
| at the back seat, fourWindows | 48.4 | 72.2 | 88.4 | 95.2 | 96.8 | 99.5 |

**Where the air goes**, as gross flows each way through each window's outer face, m³/s, the mean over 1-3 s and over
2-8 s (`summary.txt` also has 0.5-1.25 and 0.5-2 s):

| | front left in / out | rear left in / out | front right in / out | rear right in / out |
|---|---:|---:|---:|---:|
| driverWindow, 1-3 s | 0.85 / 0.85 | shut | shut | shut |
| driverWindow, 2-8 s | 0.87 / 0.87 | shut | shut | shut |
| fourWindows, 1-3 s | 0.74 / 1.21 | 0.93 / 0.54 | 0.68 / 1.16 | 1.01 / 0.46 |
| fourWindows, 2-8 s | 0.71 / 1.16 | 0.89 / 0.50 | 0.75 / 1.19 | 0.96 / 0.48 |

**With four windows the air comes in at the rear windows and leaves by the front ones**, about 0.9-1.0 m³/s net,
though every window trades air both ways at once. In the pre-run the shut front windows' glass sat about 130 Pa
below the outside's pressure and the rear ones' about 65 Pa below: the front windows are in the stronger suction off
the windscreen pillars, so the air leaves there, and the rear passengers are reached first. **With one window** the cab
trades about 0.85 m³/s each way through the same opening at once: over 1-8 s the outside air comes in mostly
through the window's lower half (0.70 of 0.86 m³/s) and the cab's air leaves mostly through its upper half (0.66 of
0.87 m³/s). That is gross exchange and not all fresh air: some of what goes out comes back. The cab's outside-air share, the tracer, is the measure of
replacement.

**Why neither back seat reaches 100 °F.** The dashboard and seats are held at 165 and 129 °F and heat the air passing
them. With four windows the cab sits about 5 °F above the mixing line at 8 s (105.0 against 100.3 °F) with 98% outside
air in it, and the back seat at 103.5 °F; with one window 5.5 °F above (109.8 against 104.3 °F). Real surfaces would
cool as the air flows over them, so this overstates the heat they give back, more so in the faster-flushed cab.

**The throb.** The driver's-ear pressure over 2-8 s has **no clean tone near 20 Hz** in either run. With one window its
largest peaks are broad ones at 3.3, 8.8 and 14 Hz and a small one at 17 Hz, and its 3-60 Hz rms is **92 Pa, against
44 Pa with four windows**: the one-window cab pulses about twice as hard, but the solve does not resolve a Helmholtz
throb (a simple estimate for this cab and window puts one near 28 Hz). Euler damps it, the walls are rigid and the mesh
is coarse for it: **the throb is only partly captured**, which is not the same as absent. These are unweighted pressure
fluctuations in a model, not sound levels or a comfort measure.

**Is it believable?** The one-window exchange, 0.85 m³/s each way through a 0.365 m² opening, is a mean speed of
2.3 m/s across the window in each direction, 7% of the passing air's 31 m/s; it turns the 2.62 m³ cab over about once
in 3 s gross, and the tracer says 78% of it is outside air at 8 s. Four windows put through about 1 m³/s net and flush
the cab in 2-3 s. The coldest air on the head-height plan is 99 °F, 1 °F under the outside air, in the 35-40 m/s
stream round the cab's pillars, where moving air's static temperature drops by about that much.

**Checks.** Over 0.1-8 s the cab with its reveals, bounded by the windows' outer faces, closes its complete compressible
energy balance (the hot surfaces' heat, the enthalpy carried and diffused through the outer faces, the pressure-volume
storage and the kinetic energy stored and carried, each summed every step) to **0.35% in driverWindow** (-16.05 kJ
against -16.00 kJ) **and 0.48% in fourWindows** (-22.36 against -22.25 kJ); the first, broken driverWindow run missed
by 324%. The outside-air tracer stored against that carried in closes to 1.7% and 1.6%. No final pressure solve reached
its cap; fourWindows bounded k once (to -9e-8). The runs took 22,939 (driverWindow) and 23,858 (fourWindows) steps.
Before production (`results/tests.json`): the pickup in still air with the cab at the outside's temperature stayed at
4e-12 m/s over 50 steps; the shut windows passed nothing measurable in the pre-run; the cab's mass over the first 0.5 s
with the driver's window open closed to 0.06% of its change, and its energy over 0.1-0.5 s with four windows open to
0.12%.

## What the clip shows, and what it does not

The clip shows the plan at head height, z 1.52 m, as cell values, of the whole pickup seen from above, "Driver's window
down" beside "All four windows down", **from the moment the windows open to 4 s of flow**, one solved write a frame
(0.0125 s) at 24 frames a second, 321 frames and 13.4 s, 0.30 times real speed, with no cuts. It is coloured by air
temperature on a 100-120 °F scale; the shut windows are drawn as glass bars. Each panel carries one number, the back
seat's temperature averaged over the last 0.25 s of flow, rounded to the nearest °F: 111 against 104 °F at the end.
The solve runs to 8 s (109 against 104 °F); the clip stops at 4 s, by which time the four-window cab's number has read
104 °F for about a second.

- **The moving streaks are drawn, not solved**: parcels moved through the plane's horizontal velocity after the solve.
- **Air under 100 °F**, in the fast stream round the pillars, shows as the scale's coldest colour. The cap changes no
  number.
- **The clip says nothing about the throb**, which is in this README.

## What it cannot

- **The two runs differ in time scheme.** driverWindow is Euler, fourWindows backward ([The time
  scheme](#the-time-scheme)). Euler was needed to stop the shut cab's acoustic mode; it also takes about 16% off the
  window's gross flow and 3-7% off the cab's outside air early on, so **the one-window run may understate its exchange by
  about 5%**. A matched pair, both Euler, has not been solved.
- **The throb is only partly resolved.** No clean tone near 20 Hz; a broad pulsing at about twice the four-window
  level. Euler damps it, the cab's walls and glass are rigid, which would sharpen a real peak, and 2 cm cells along the
  windows are coarse for the eddies that drive it.
- **Rigid walls, no gravity, wall functions, no radiation.** The cab's panels do not flex, which matters for the
  throb; buoyancy is left out, which matters little outside at 31 m/s but would stir the slower air of the one-window
  cab; the walls' boundary layers are modelled, not resolved.
- **The outside flow at t = 0 was still drifting.** The pre-run's drag moved by about 10% between its last two
  quarter-seconds, and its first 1.5 s had slip walls at the domain's sides and top, whose dictionaries are not
  shipped. The near-field box blocks 9.5% of the inlet, which speeds the air round the pickup somewhat.
- **One mesh, no mesh or time-step study**, one run each; the extended mesh check fails near the stepped geometry.
  DDES runs are single realisations of an unsteady flow.
- **The pickup is ours.** Its sizes are near a class's, not one model's; no mirrors, which on a real pickup steer air
  away from the front windows; the windows open at once, fully; the people are adiabatic blocks; the cab starts uniform
  at its mean temperature, not stratified; the hot surfaces are held at temperatures measured in parked sedans, not
  pickups, and do not cool.
- **Airing only.** No A/C, no crosswind, no traffic, no sun during the 8 s, no leaks through the seals or vents.
  Neither cab has settled at 8 s.

## Sources

- Vanos et al., 2018, "Evaluating the impact of solar radiation on pediatric heat balance within enclosed, hot
  vehicles", *Temperature* 5(3):276-292, doi 10.1080/23328940.2018.1468205
  (https://pmc.ncbi.nlm.nih.gov/articles/PMC6204985): the cab's, dashboard's and seats' temperatures, the means of the
  mid-size sedans' twelve trials in the sun, as in [`sedanStillAir`](../sedanStillAir).
- Ford media, "Helmholtz resonance: how Ford engineers tackled the dreaded wind throb", Jan 2024
  (https://media.ford.com/content/fordmedia/img/me/en/news/2024/01/helmholtz-resonance--how-ford-engineers-tackled-the-dreaded-wind.html):
  the throb is Helmholtz resonance and lowering another window usually stops it; known to us from a search summary,
  since the page refused a direct fetch.
- The Autopian, "Why Windows Down In Modern Cars Suck And How To Possibly Fix It", 28 Jul 2023
  (https://www.theautopian.com/why-windows-down-in-a-modern-cars-sucks-and-how-to-possibly-fix-it/), and its readers'
  comments: "if I open the diagonally opposed window the effect goes down greatly", "the thrumming goes away if you
  open the back windows".
- The question: viewers' comments on [`sedanStillAir`](../sedanStillAir)'s clip, quoted above.
- The hot surfaces and the starting `thermophysicalProperties`, `fvSchemes` and `fvSolution`:
  [`sedanStillAir`](../sedanStillAir)'s, changed as [The model](#the-model) says (compressible pressure, LUST for U,
  upwind for k and ω, the time scheme); its schemes go back to [`weldingFumeExtraction`](../weldingFumeExtraction)
  and its pressure solver settings to [`radiatorUnderWindow`](../radiatorUnderWindow).

## How the case got here

**The solve.** The case was set up and solved by an agent on one of our own machines and checked by us, on 2-3 Dec
2026. Before production it ran the quiet test, the two pre-run stages (898 and 818 s on 16 ranks), 0.5 s timing probes
of both runs and the mass and energy tests above. The first production pair was solved from the pre-run's last write
side by side, eight ranks each on separate cores, 0-8 s in one go each (2.9 h of wall time). The agent's own audit
rejected the one-window run's temperatures (the 64 kJ energy miss) without finding a cause; we found it with the test
above, and solved driverWindow again with Euler from t = 0 on eight ranks (8,696 s, 2.4 h, plus 0.5 h of tests),
under limits set before launch that would have stopped it on in-cab pressure over 400 Pa, the cab under the mixing
line by more than 0.5 K, or the energy balance missing by more than 1%. None tripped. fourWindows is the first pair's
run, unchanged. Three things were changed after a test before production: k and ω went to upwind after the first
start-up attempt bounded k repeatedly, the domain's sides and top were opened after the slip-wall pre-run rang, and the
bench's 96 reveal faces were moved to `seats`. After production only the one-window run's time scheme changed (and
its fields were written every 1 s rather than 4 s).

**This case's scripts are a tidied copy of the ones that solved it.** The solved runs were driven by the agent's own
launcher, which pinned each rank to a core and carried an `abort` function object that would end a run cleanly at a
write; here `run_case.py` launches `mpirun` directly and the `abort` object is left out. The solved pre-run's first
stage is not reproduced (above). **`./Allrun` has not been run end to end, and no rebuilt run was solved**: the
machine's cores were busy with other solves. A straight run will not repeat the solved runs bit for bit, since the
pre-run differs, scotch's decomposition can differ from machine to machine and the round-off grows in a turbulent
flow.

## Running it

You need [OpenFOAM](https://www.openfoam.com) v2512 or near it with MPI, and Python 3 with NumPy and pandas.

    cd cases/pickupHighwayWindows
    ./Allrun prerun           # [nProcs], default 16; builds the mesh first; 3 s (PRERUN_END=1.5 for less)
    ./Allrun driverWindow     # [nProcs], default 8; Euler
    ./Allrun fourWindows      # default 8; backward
    python3 scripts/extract_results.py runs results

The first `Allrun` builds the mesh in `runs/mesh/` with `scripts/build.py` (blockMesh, one serial castellated
snappyHexMesh of the whole domain, topoSet, subsetMesh, createPatch, the zones, the second createPatch that moves the
rear bench's 96 faces in the window reveals to `seats`, as the solved mesh had it, the three window variants by
createBaffles and the checkMesh runs; about eight minutes on one core, most of it Python reading the meshes). Each run is then written
into `runs/<run>/` by `scripts/run_case.py` and `scripts/prepare.py` (`0/` from the pre-run's last write with the cab
reset, `constant/` and `system/` from `template/` and the scripts), its t = 0 planes are written, it is decomposed by
scotch and solved; the pre-run's last write is reconstructed for the window runs to start from. The monitor is coded
and compiled when the solve starts. `./Allrun --setup-only <run> [nProcs]` stops before the solve; `python3
scripts/run_case.py <run> --steps N` (from `scripts/`) solves only N steps; `SCHEME=Euler|backward` overrides a run's
time scheme; extra `mpirun` arguments go in `MPIRUN_ARGS`. `./Allclean` removes the runs and the mesh. The solved
window runs took about 2.4 h (driverWindow, Euler) and 2.7 h (fourWindows) of solver time on eight ranks each, the
pre-run's two stages about 15 min each on sixteen.

Each window run writes 641 times of three planes (gzipped as they are finished; driverWindow also 201 times of two
over 4-4.5 s), the fields every 1 s (driverWindow) or 4 s (fourWindows), about 60 MB a write, the monitor (a row
every step, about 100 MB) and the probes. `results/` holds the summary, each run's history every 0.0125 s, the mesh
audit and the tests' report; no fields, meshes, planes or logs. The solved runs' planes were also cut to the box x -1.6
to 8, \|y\| ≤ 2.4, z 0-2.8 m after they were written, which these scripts do not do. `summary.*` and `<run>/history.csv` are what
`scripts/extract_results.py` wrote from the solved runs' monitors and probes; `mesh.json` is what `scripts/build.py`
wrote when we rebuilt the mesh; `tests.json` is the solve's own reports.

Checked from a copy of this case on 3 Dec 2026, on one core shared with
other work: `build.py` rebuilt the mesh in 8 min 14 s. **The driverWindow mesh came out byte for byte** as the solved
run's (`points`, `faces`, `owner`, `neighbour`, `boundary`, `cellZones`, `faceZones`, `pointZones` and the level
files). The fourWindows mesh did too, but for `cellZones`, which holds the same nine zones with the same cells: the
solved file had its last zone, `cabinWithReveals`, appended by a script after OpenFOAM had written the other eight,
and is laid out differently. The pre-run's mesh had been written in binary in the solve; converted to binary,
`points`, `faces`, `owner` and `neighbour` came out byte for byte, and its patches and zones hold the same entries.
`blockMeshDict`, `snappyHexMeshDict`, `topoSetDict`, `createPatchDict` and both `createBafflesDict`s are the solved
ones byte for byte; checkMesh is OK at 320,557 cells with the extended check's same two failures (100 and 14,239
cells). Then `run_case.py --setup-only`, from the solved pre-run's last write, wrote both window runs' `0/` fields
(U, T, p, k, ω, ν_t, α_t and the tracer) byte for byte as the solved runs had them, and `fvSolution`,
`turbulenceProperties`, `decomposeParDict` and `initialSurfaces` too; `controlDict` differs only in the `abort`
function object the solved runs carried, left out here, `fvSchemes` in driverWindow only in the comment on its time
scheme, and `thermophysicalProperties` only in a comment we corrected (it named the reference temperature as 20 C;
it is 310.93 K). Each run's t = 0 planes were written and it was decomposed into eight in 10-20 s. `./Allrun
--setup-only prerun` wrote and decomposed the pre-run in 5 s: its boundaries, `fvSchemes` and `fvSolution` are the
solved second stage's; its `controlDict` differs in the `abort` object and in the monitor, which was extended
(outer-face fluxes, the cab with its reveals) after the pre-run and before the window runs. `extract_results.py`,
run on the solved runs' monitors and probes, wrote `results/`, whose numbers agree with the solve's own audit. **No
solver step was run.**
