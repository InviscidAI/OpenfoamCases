# An air purifier in the middle of a living room, the ceiling fan off, blowing down or reversed

Smoke has drifted through the living room, from a burnt pan or a wildfire outside. You switch the air purifier on in
the middle of the room and sit on the sofa. Should you switch the ceiling fan on too, and which way? Purifier makers
say yes: "Fans don't interfere with purifier performance; they actually help circulate purified air faster"
(Blueair). Measurements are less sure: in the University of Texas test house a ceiling fan at its lowest speed left a
HEPA purifier "almost the same" (Rush et al., ASHRAE), while the same group's 2025 journal paper found ceiling fans
and a purifier together removed particles faster than "the sum of the rates from each operating alone".

This case puts **one closed room, one purifier on turbo and one evenly hazy start three times: the ceiling fan off,
the fan blowing down, and the fan reversed to blow up**, and follows the share of the starting haze left at the head
of a person sitting on the sofa against the wall over the first 20 minutes. The fan and the purifier share the room's
vertical axis, so the room is round, of the purifier's rated floor area, and is solved as a 5° axisymmetric wedge.

    ./Allrun fan_off        # the purifier alone
    ./Allrun fan_on         # the 60 in fan at medium above it, blowing down (1.70 m³/s)
    ./Allrun fan_reversed   # the same fan blowing up, the same flow and swirl turned round

**The result. At the sofa the ceiling fan makes almost no difference, either way.** After 20 minutes the seated head
has **21.1% of the starting haze left with the fan off, 22.1% with it blowing down and 22.3% with it blowing up**;
the room as a whole 19.8%, 21.8% and 21.8%, where a perfectly mixed room with the same purifier would be at 19.9%.
The three sofa lines differ in the first minute (at 34 s, when the fan-off room's clean column has come down the
wall to the sofa, it is 7.4 and 8.3 points cleaner there than the rooms with the fan on) and lie within 2.8 points of
one another from 90 s on. With
the fan running either way **the purifier delivers about 94% of its rating to the room (94.5% down, 94.2% up)
against 100.5% with the fan off**: the fan's circulation brings some of the purifier's own clean air back to its
inlet. What differs plainly is how the air moves: a clean column to the ceiling with the fan off, a fountain under a
room-wide swirl with it blowing down, the column drawn up into the fan and air running down the walls past the sofa
with it blowing up. Read [What it cannot](#what-it-cannot) before any number here: the room is round and
axisymmetric, the fan is an actuator, the purifier's flow is its rated CADR, nothing deposits on surfaces, and
`Allrun` has not been run end to end.

## The room

r runs out from the room's axis, z up from the floor; metres. The wedge spans 5° about the z axis, one cell round;
every flow below is for the full 360°.

| | | from |
|---|---|---|
| **the room** | the purifier's own rated room, 363 ft² (33.7 m²) under an 8 ft (2.4384 m) ceiling, made round with the same floor area: radius 3.2764 m, 82.2 m³ of air. Doors and windows shut, no leakage, no heating, sun or people | the Levoit manual's ideal room size; round so the fan and purifier can share its axis (ours) |
| **the purifier** | a tower purifier of the commonest living-room kind, a cylinder 27.4 cm across and 52 cm tall on the floor on the room's axis, cut out of the mesh (r < 0.137, z < 0.52). Air enters through the side band z 0.03-0.40 (patch `intake`, 0.35 m/s) and leaves straight up from the top ring r 0.05-0.12 (patch `outlet`, 2.95 m/s); the rest of its faces are the wall `housing` | the Levoit LAP-C401S-WUSR (400S body) US manual: 27.4 x 27.4 x 52 cm, inlets on the housing, outlets on top (its parts O and Q). The band's and ring's extents are ours. The clip names no brand |
| **its flow** | turbo, **its CADR of 234 cfm taken as its flow: 0.1104 m³/s, 4.8 air changes an hour**, all of it clean as it leaves; ramped linearly from 0 over the first 2 s | the manual (CADR 234 CFM / 398 m³/h; "run the air purifier at turbo speed for 15-20 minutes" for smoke); the 2 s ramp is ours, as in `airPurifierCorner` |
| **the ceiling fan** | `ceilingFanWinter`'s fan as `ceilingFanHighCeiling` reused it: a 60 in (1.52 m) paddle fan at medium, an actuator annulus r 0.15-0.76, 0.14 m thick, here at z 2.14-2.28 (its underside 7 ft above the floor), the cellZone `fanZone` (304 cells). Two `meanVelocityForce` controllers hold the annulus's mean axial speed at 0.9748 m/s (**1.70 m³/s, 3,600 cfm**) and its mean swirl at half that, 0.4874 m/s. **fan_on** blows down; **fan_reversed** has both terms' signs turned, so it blows the same 1.70 m³/s up and its swirl turns the other way; **fan_off** carries no force. Switched on at t = 0 | `ceilingFanWinter`: the fan from Samuelson (Harvard GSD 2015), medium from DOE's example fan by the fan laws, the swirl ratio an estimate; its height in this room is ours. The fan's diameter lies inside CBE's guide for this floor area (1.16-2.32 m) |
| **the haze** | a passive scalar **C = 1 everywhere at t = 0**, the share of the starting haze left; it follows the air, which suits smoke and fine particles (PM2.5) | ours |
| the sofa and **the person** | **drawn, not solved**. In a round room the sofa against the wall is a ring; the seated head's box, **r 2.53-2.93, z 0.95-1.25**, is the clip's number | ours |

**The number** is the share of the starting haze at the seated person's head: the volume mean of C over the cells
whose centres lie in the head's ring, as a percentage, from the study's every-step monitor. The monitor also takes the
standing head (r 1.2-1.6, z 1.45-1.75), the sofa's feet (r 2.53-2.93, z 0-0.30), the 0.2 m under the ceiling and the
room's mean.

**A perfectly mixed room** with this purifier keeps exp(-t / 744.3 s) of its haze: 66.8% at 5 minutes, 44.7% at 10,
29.8% at 15 and 19.9% at 20 (`scripts/design.py`).

## The model

- **The mesh** (`scripts/make_mesh.py`, blockMesh and topoSet): one 5° wedge of 22,037 cells (21,944 hexahedra and
  93 prisms where the cells close on the axis), the axis collapsed to a line, used by all three runs. Uniform blocks:
  at most 10 mm inside r 0.30 m and below z 0.70 m (the purifier, its jet's root and its intake), at most 20 mm in
  r 0.30-0.86 m and in z 2.04-2.38 m (the fan's zone and 0.10 m round it), at most 25 mm elsewhere; on a tensor grid
  each fine row or column runs across the room. checkMesh -allGeometry -allTopology: "Mesh OK", non-orthogonality 0,
  skewness at most 0.331, aspect ratio at most 5.0. The planar-faced wedge's volume is sin(5°)/(5°) of the exact
  sector's, 0.127% less.
- **The air** (`pimpleFoam`, OpenFOAM v2512): incompressible and isothermal, ν 1.5e-5 m²/s, RANS k-ω SST with wall
  functions, no-slip walls. Euler in time, adjustable step at **maxCo 8**, maxDeltaT 0.05 s, **four outer
  correctors** (finalOnLastPimpleIterOnly) and two pressure correctors, bounded linearUpwind for U, upwind for k, ω
  and C, cellLimited gradients, p by GAMG to 1e-8. The flows in and out balance, so the pressure level is set by
  pRefCell 0. The air starts at rest, p = 0, k 1e-6 m²/s², ω 1 1/s; the outlet's k and ω from 5% intensity and a
  0.01 m length. 2 ranks, scotch, collated.
- **The fan** is an actuator: no blades, no rotating frame and no added Coriolis or centrifugal terms; the wedge
  carries the swirl's fictitious forces itself (`ceilingFanWinter`'s `verification/swirl/` checks this).
- **The haze** is the `scalarTransport` function object on the solver's flux, laminar and turbulent Schmidt numbers
  0.7 (alphaD = alphaDt = 1/0.7), upwind, solved to 1e-12 absolute. **C is taken out of the equation relaxation**
  (`equations { ".*" 1; C 0; }`): in v2512 even a factor of 1 adds the magnitude of each wedge face's coefficient to
  the diagonal and takes back only its signed part, which in this swirling wedge leaked haze (below). The outlet holds
  C = 0, the intake is zeroGradient, and nothing deposits on any surface.
- **The monitor**: a coded function object in `controlDict` (`monitor102`, compiled when the solve starts) writes,
  every step, to `results/monitors.csv`: the four box means, the sofa's mean speed, the room's mean C, the intake's
  flux-weighted C, the perfectly mixed curve, the haze budget (the room's total C, its rate of change, the purifier's
  removal and the closure), the purifier's two flows, the gross flow down and up through the plane z = 2.21 m inside
  r 0.76 m, the largest speed, C's extremes and where they are, and the clean front's reach. It stops a run if C
  leaves -0.01 to 1.01. At 60 s it writes the Courant-setting cells and holds the run until `results/continue_to`
  holds an end time (the study's 60 s check and cost cap); `Allrun` writes 1200. The section through the wedge
  (y = 0; C, U, k; VTK, one polygon per cell) is written every 0.5 s to 60 s and every 1 s to 1200 s; the volume
  fields every 60 s.

## Results

`results/<run>/history.csv` and `results/summary.csv`/`summary.txt` are `scripts/extract_results.py` on the solved
runs' monitors and planes: every 2 s from 0 to 1200 s (the clip's 601 frames), the haze at the seated head (from the
monitor, and from the plane as a check), the standing head, the sofa's feet, under the ceiling, the room's mean, the
purifier's intake and a perfectly mixed room; the sofa's mean air speed, the purifier's flow, the fan plane's gross
flows and the largest speed; and the comparison.

| haze left at the seated head, % of the start | 30 s | 60 s | 2 min | 5 min | 10 min | 15 min | **20 min** |
|---|---:|---:|---:|---:|---:|---:|---:|
| fan off | 93.8 | 91.2 | 89.0 | 71.1 | 47.3 | 31.6 | **21.1** |
| fan blowing down | 97.3 | 94.1 | 87.1 | 69.3 | 47.3 | 32.3 | **22.1** |
| fan reversed, blowing up | 98.3 | 94.8 | 87.7 | 69.8 | 47.7 | 32.6 | **22.3** |
| room mean: off / down / up | | 92.1 / 92.7 / 92.6 | | 66.3 / 68.4 / 68.3 | 44.3 / 46.7 / 46.7 | | **19.8 / 21.8 / 21.8** |
| perfectly mixed room | 96.0 | 92.3 | 85.1 | 66.8 | 44.7 | 29.8 | **19.9** |

| | fan off | fan down | fan up |
|---|---:|---:|---:|
| sofa haze first below 99% | 27.3 s | 11.1 s | 19.7 s |
| the purifier's delivered share of its rating, 60-1200 s | 100.5% | 94.5% | 94.2% |
| haze in the air the purifier draws in at 20 min | 19.8% | 20.6% | 20.6% |
| gross flow through the fan plane at 20 min, down / up | 0 / 0.438 m³/s | 1.798 / 0.136 | 0.202 / 1.797 |
| the sofa's mean air speed at 20 min | 0.15 m/s | 0.485 | 0.705 |
| largest speed in the room, 0-1200 s (after 10 s) | 2.99 m/s (2.99) | 4.54 (3.21) | 4.79 (3.41) |
| haze budget closure over the run, of the haze removed | -0.026% | -0.010% | -0.022% |
| C over the run | 3.8e-9 to 1.00000005 | 6.7e-10 to 1.0000002 | 3.3e-9 to 1.0000003 |

The delivered share is the haze the purifier removes (its flow times the C it draws in) over its rating times the
room's mean C, integrated over 60-1200 s. At the sofa, fan down minus fan off runs from -3.2 points (14 s, the
downwash brings the first clean air sooner) to +7.4 (34 s) and ends at +1.0; fan up minus fan off from -2.3 (2:44) to
+8.3 (34 s), ending at +1.2; fan up minus fan down at most +2.4 (14 s), ending at +0.2.

**Is it believable?** Yes, as far as a model can be checked against itself. The fan-off room tracks the perfectly
mixed curve closely (19.8% against 19.9% at 20 minutes) and its purifier draws air a little hazier than the room's
mean, delivering 100.5% of its rating; `airPurifierCorner` found about 102% for a purifier in the middle of a room.
With the fan on, the section shows why the purifier delivers less: the downwash turns the purifier's clean column
over about a metre above the floor and part of it falls back round the purifier's own inlet band, so some cleaned air
is cleaned again; with the fan blowing up, its jet spreads under the ceiling and runs down the wall (2.1 m/s in the
cells r > 3.0, z 1-2 m at 20 minutes, against 1.2 m/s rising there with the fan blowing down), and either way the
fan's circulation brings some of the purifier's clean air back to its inlet band. That is the University of Texas test house's low-speed finding, "almost the same".
The fan plane carries 1.80 m³/s down (fan on) and 1.80 up (reversed): the frozen 1.70 m³/s plus the room's return
through the annulus. The fan-off plane's 0.44 m³/s up is the purifier's column entraining room air on its way to the
ceiling. The haze budget closes to 0.03% or better over the run and the planes' sofa ring repeats the monitor to
1e-6 points.

**The largest speeds** are in thin cells near the axis: 4.5 m/s (down) and 4.8 m/s (up, at 1.84 s, during the
purifier's start-up ramp), where an axisymmetric solve concentrates the fan's swirl; after the first 10 s neither
exceeds 3.5 m/s. The fan-off room's largest, 3.0 m/s, is about the purifier's own outlet speed (2.95 m/s).

## What the clip shows, and what it does not

The clip shows the three rooms stacked, fan off, fan blowing down, fan blowing up, each the full section through the
axis mirrored wall to wall, from rest over 0-1200 s as one uncut timelapse, one solved plane every 2 s (601 frames at
30 fps, 20 s, sixty times real time), coloured by the haze left on one 0-100% scale for all three, with moving air
parcels. Each room's number is the seated head's haze in whole percent. The window, 0-1200 s, is the longest end
that passes a rule written before the solve (the longest end W, in 30 s steps from 300 s, at which at least one run's
sofa line is still falling over its last 30 s and spans 10 points or more over 0.75 W to W); every end from 510 s
passes. **The purifier's body, the fan's blades, the sofa and the person are drawn** over the solved section; the
fan's blades turn in the clip at a readable rate, not their real one.

## What it cannot

- **The room is round and the flow axisymmetric.** The purifier and fan share the axis, so there are no corners, no
  furniture or door, no blade wakes; the sofa is a ring and so is the head's box. A real square room with the sofa on
  one wall and the purifier not exactly under the fan will mix differently.
- **The fan is an actuator.** Its blades are not solved; its flow and mean swirl are imposed over the annulus, the
  swirl ratio 0.5 is `ceilingFanWinter`'s estimate. **The reversed fan moves the same 1.70 m³/s as the forward one**;
  real fans in reverse usually move less air, so its speeds at the sofa (0.71 m/s) should be read with that in mind.
- **The purifier's flow is its CADR**, every bit of it clean as it leaves; its inlet band's and outlet ring's extents
  are ours.
- **No deposition, heat or leakage.** The 2025 paper credits part of a fan's measured gain to particles depositing on
  the blades and surfaces; there is none here. Isothermal: no stratification, no people's warmth, no sun. Fine
  particles only: settled dust that a fan might stir up is not modelled.
- **The person is drawn, not solved.** The head's box is air.
- **Only 20 minutes, from an even start.** A real haze arrives unevenly and keeps arriving.
- **The near-axis cells under the fan** carry the run's largest speeds (above), as the axisymmetric swirl
  concentrates there; they set the time step but are far from the sofa.
- **One mesh, no mesh or time-step study, and nothing validated against experiment.** The rework's larger step was
  checked only against the first solve's first minute (below).
- **`Allrun` has not been run end to end** (below).

## Sources

- The purifier: Levoit PlasmaPro 400S-P (LAP-C401S-WUSR, the Core 400S body), US user manual HEAPAPLVSUS0076:
  CADR 234 CFM / 398 m³/h, 27.4 x 27.4 x 52 cm, ideal room 363 ft² / 34 m² at 4.8 ACH, turbo for smoke for 15-20
  minutes, keep windows and doors closed, inlets on the housing and outlets on top
- The fan: `ceilingFanWinter` (Samuelson, Harvard GSD 2015, for the 60 in fan; DOE's example fan, 88 FR 40932,
  Table IV.2, by the fan laws for medium; the swirl ratio 0.5 an estimate); CBE's ceiling fan design guide, as quoted
  by Rush et al., for the fan's size against the floor area
- The two camps: Blueair ("they actually help circulate purified air faster"), Alen and Digit (for the fan);
  Rush, Tang, Kumar and Novoselac, ASHRAE conference paper, OSTI 1992725, in the University of Texas test house
  ("almost the same" at minimum fan mixing; "degraded HEPA performance" at 2.5-5 µm), and Engineer Fix and Alen on
  dust (against); Rush, Tang and Novoselac, Science and Technology for the Built Environment 31(2), 2025 ("greater
  than the sum")
- The relaxation's leak: OpenFOAM v2512's `fvMatrix::relax` (fvMatrix.C)
- The round room, the purifier's inlet and outlet extents, the fan's height, the sofa ring and the head's box are
  chosen, not sourced

## How the case got here

The runs were solved on a cloud workspace with OpenFOAM v2512, two ranks each, on 13-14 December 2026, in one study.
The shown runs are the rework's `fan_off` and `fan_on` and the later `fan_reversed`, each from rest to 1200 s.

- **The first solve** (maxCo 1, two outer correctors, C under the equation relaxation) is not the shown run: it
  stopped itself at 60 s on its cost cap. At 60 s every check had passed, but its rates projected 22.8 h to 1200 s
  (and 11.5 h even to 600 s) against a 9.5 h limit within a 10 h cap. The step was held at 3.05 ms (fan off) by the
  purifier's jet root, about 2.9 m/s in 1 cm cells, and at 1.9 ms (fan on) by the thin cells on the axis under the
  fan, where OpenFOAM's Courant number counts the swirl's flux through the two wedge faces. Its fan-on haze budget
  closed to +0.53% over 2-60 s against -0.03% with the fan off: the relaxation leak above.
- **The rework** changed the numerical settings only: maxCo 8, four outer correctors with finalOnLastPimpleIterOnly,
  and C out of the relaxation (`scripts/make_case.py --first-solve` writes the first solve's settings instead). The
  mesh, model, fields, checks and window rule were kept. Before it was sent, a local copy of the first solve
  repeated its monitors over the first 30 s, and the new settings reproduced its 60 s sofa haze to 0.01 points. The cloud runs were
  stopped at 60 s if any sofa or room number differed from the first solve's by more than 0.3 points; they read
  91.215% and 94.057% at the sofa against the first solve's 91.208% and 94.082%. Earlier in the minute the fan-on
  front reaches the sofa at a different moment (up to 1.6 points apart at 14 s); the curves rejoin by 60 s. Both ran
  side by side to 1200 s in 6.36 h (10.3 and 16.0 wall-seconds per second of flow), every 60 s haze budget closing to
  0.026% or better.
- **The reversed fan** was asked for after the two-room result was seen (fan off 21%, fan on 22% at 20 minutes). It
  is `fan_on`'s case with the two Ubar signs turned and nothing else, solved from rest to 1200 s in the same study in
  5.66 h; `fan_off` and `fan_on` were not touched. Its first launch was stopped at about 2 s because a fresh scotch
  decomposition did not reproduce `fan_on`'s partition, and it was run again from rest on `fan_on`'s own processor
  addressing, so the two differ in the fan's direction only. A local copy solved to 60 s beforehand matched its 60 s
  sofa and room to 0.0006 points.
- **The clip's window and number** were fixed before the solve (above); the number comes from the every-step monitor.
  The result stands as solved; nothing was tuned.

**From the study to this folder.** The study's own mesh and case scripts were not downloaded. `scripts/make_mesh.py`
was written to the study's mesh dictionaries and grid (`mesh_design.json`); `scripts/make_case.py` writes the 0/ and
constant/ files from `scripts/design.json` and copies `template/`, which holds the solved runs' `controlDict` (with
its coded monitor), `fvSchemes`, `fvSolution` and `sample0` (the t = 0 section) and the first solve's transport and
turbulence properties, all as they are. `scripts/design.py` is the study's design script (its comments' references to
the study's files reworded); it regenerates `scripts/design.json` byte for byte. `scripts/extract_results.py` is new.
The study's drivers (the cost cap, the 60 s checks, the export) are not here.

**Checked from this folder** on 15 Dec 2026, without running the solver:

- `scripts/make_mesh.py` writes the solved runs' `blockMeshDict` and `topoSetDict` byte for byte (the three runs'
  are the same).
- `./Allrun --setup-only fan_off`, `fan_on` and `fan_reversed` ran (in a scratch copy, on OpenFOAM v2512): blockMesh
  and topoSet write the first solve's `points`, `faces`, `owner`, `neighbour`, `boundary` and `cellZones` byte for
  byte (the rework's and the reversed run's `boundary`, the only mesh file of theirs downloaded, is the same), and
  checkMesh's report from "Create mesh" on is identical to each solved run's. `make_case.py` writes each run's 0/
  (C, U, k, nut, omega, p), constant/ (fvOptions, transportProperties, turbulenceProperties) and system/
  (controlDict, fvSchemes, fvSolution, decomposeParDict, sample0) byte for byte against the study's files: system/
  against each solved run's, `fan_reversed`'s fvOptions against its own, the rest against the first solve's case
  files, which the rework kept byte for byte, and against the local copies of all three runs. With `--first-solve`
  it writes the first solve's controlDict, fvSolution and fvSchemes byte for byte. **The t = 0 section is
  byte-identical to the study's** for all three runs (the study's gunzipped).
- decomposePar splits the cells 11,020 and 11,017, as the study's `fan_on` (and so `fan_reversed`) did; for
  `fan_off` our split had the two ranks the other way round. Whether the cells fall to the same ranks was not
  checked; scotch did not repeat itself in the study either.
- The coded monitor in `controlDict` compiled and linked on v2512 (through postProcess, which then stops when the
  haze's transport finds no flux).
- `scripts/extract_results.py` on the study's monitors and planes wrote `results/`. **It reproduces the clip's
  numbers**, 21.1, 22.1 and 22.3% at the sofa at 20 minutes, the room's 19.8, 21.8 and 21.8%, the perfectly mixed
  19.9% and the delivered shares of 100.5, 94.5 and 94.2%; the planes' sofa ring matches the monitor to 7e-7 points at
  every 2 s write, and the window rule gives the same passing ends, 510-1200 s, as the study's.

**`Allrun` has not been run end to end**: the solve, the monitor over a solve and `extract_results.py` on a fresh run
are untested here. A rerun on the same cells should agree with these results closely but, with a different partition
in a swirling transient started from rest, not to the last digit.

## Running it

You need [OpenFOAM](https://www.openfoam.com) v2512 or near it with MPI, and Python 3 with NumPy 2.

    cd cases/purifierCeilingFan
    ./Allrun fan_off
    ./Allrun fan_on
    ./Allrun fan_reversed
    python3 scripts/extract_results.py runs results

`./Allrun --setup-only <run>` stops before the solve; `./Allclean` removes the runs. On the study's machine the runs
took about 10-16 wall-seconds per second of flow on two cores each, so expect about 3.5 h for `fan_off` and 5-6 h for
each fan run. Each run writes its section at 1,262 times (about 1.5 MB each uncompressed, about 1.9 GB a run; the
study gzipped them), a solver log of 0.2-0.5 GB and the volume fields every 60 s. `extract_results.py` uses the
sections every 2 s as a check; `--no-planes` skips them. `results/` holds tables only; no fields, meshes, sections or
logs.
