# An upright freezer's door or a chest freezer's lid, opened in the same kitchen

People choosing a freezer are told that a chest keeps its cold in better. ENERGY STAR says a chest freezer is usually
more energy efficient "since the door opens from the top and allows less cold air to escape", and owners on Straight
Dope's "Freezer... Upright or chest?" thread say the same: chests "retain the cold air better when you open them", and
cold air "will flow out the bottom of an upright". Others buy the upright for its shelves and doubt the difference
matters: the Australian consumer group Choice finds "There's really very little difference between the two form
factors when it comes to energy efficiency", and a Straight Dope poster "can't imagine it's going to make that big of
a difference".

This case opens **two freezers of the same maker and capacity, a 13 cu ft upright and a 12.9 cu ft chest, in the same
closed kitchen at 21 °C, from rest**, and follows where the cold air goes: the upright's door swung open over the
first second and held open, the chest's lid lifted to 80° over the first second and held open. It is a vertical 2-D
section front to back through the middle of each freezer. It is about the air in the first 20-25 s, and says nothing
about energy bills or the compressor's recovery.

    ./Allrun upright   # the door opened 0-1 s, open to 20.39 s, shut by 21 s, solved to 25 s
    ./Allrun chest     # the lid lifted 0-1 s and open from then on, solved to 20 s

**The result.** **The cold left inside the upright is 53% at 2 s, 34% at 10 s and 38% at 20 s; inside the chest it is
74%, 63% and 65%.** Cold left is the cabinet's cold, the integral of (21 °C - T) over the cabinet's air, against its
value at t = 0. The upright's cold pours out over its sill as a tongue along the floor from the first second and has
crossed the kitchen's 3.3 m of floor by 10 s; the chest's loss comes almost all while its lid lifts (26% gone by 2 s,
37% by 5 s), after which it holds at 62-65% to 20 s. The upright falls to 32% at 12-15 s and comes back to 38% by 20 s
because its liner and food, held at -18 °C, chill the warm air that came in. Read [What it cannot](#what-it-cannot)
before any number here: **the section is 2-D, so the chest's lid drives all the air it sweeps in over the front rim as
a jet, which overstates the chest's loss**, the door is a resistance in the doorway rather than a moving solid, and
the chest's closing is not solved; and `Allrun` has not been run end to end.

## The kitchen and the freezers

x runs from the kitchen's back wall into the room, y up from the floor; metres. One cell (0.01 m) deep in z, so every
flow and area is per metre of the section's width.

| | | from |
|---|---|---|
| the kitchen | a closed rectangle 4.0 m from the back wall to the opposite wall and 2.4 m high, the air at rest at 21 °C (294.15 K), 101,325 Pa; walls, floor and ceiling no-slip and adiabatic; nobody in it | ours |
| the upright | Frigidaire FFFU13F2VW, 13 cu ft, 67-3/4 in high, 27-3/4 in wide, 25-5/8 in deep with the door. In the section: the body x 0.05-0.64, y 0-1.72, against the back wall with 0.05 m for its condenser; its back wall (x 0.05-0.11), its base with the compressor (y 0-0.16) and its top (y 1.64-1.72) solid; the cabinet's air x 0.11-0.64, y 0.16-1.64 (0.604 m² in the section); the door leaf x 0.64-0.70, y 0.10-1.70, so the opening is the vertical line x = 0.64 from y 0.16 to 1.64 | the outside sizes the maker's listing (via retailers); the wall thickness (0.06 m), the liner and the shelf heights ours |
| its shelves and food | four full-width wire shelves at y 0.45, 0.74, 1.03 and 1.32, **open to the air in 3-D and so not obstacles in the section** (the clip draws them); a frozen block 0.30 m deep and 0.12 m high on the floor and on each shelf (x 0.11-0.41; y 0.16-0.28, 0.45-0.57, 0.74-0.86, 1.03-1.15, 1.32-1.44), each stopping 0.23 m short of the door with 0.17 m of air above it, so every level opens straight to the door | ours, about 23% of the interior's section |
| the chest | Frigidaire FFCH13M2MW, 12.9 cu ft, about 42-3/4 in wide, 29-1/2 in deep and 35 in high. In the section: the body x 0.10-0.85, y 0-0.83, 0.10 m off the back wall so the lid clears it (by 70.5 mm at 80°); its end walls (x 0.10-0.16 and 0.79-0.85) solid; the tub's air x 0.16-0.79, y 0.27-0.83 (0.353 m²); the opening the horizontal line y = 0.83 from x 0.16 to 0.79; the lid x 0.10-0.85, y 0.83-0.89, hinged at its back edge (0.10, 0.86) | as for the upright |
| its food | a frozen layer across the tub's floor, x 0.16-0.79, y 0.10-0.27 (solid from the floor up) | ours, about 23% |
| the cold | the liner and the food faces held at -18 °C (255.15 K, 0 °F); the cabinet's air, and the air in the shut leaf's or lid's cells, at -18 °C and at rest at t = 0; the cabinets' outsides adiabatic; no fan (a frost-free upright's fan stops when the door opens) | 0 °F, the setting the freezer guides give |
| the upright's door | turns about a vertical hinge at its side, out of the section, θ = 90° (1 - cos πt)/2 over 0-1 s, held open, and shuts by the same law over 20-21 s. **In the solve the leaf does not move**: it stays in the doorway as a resistance that opens with the door (below) | the law ours |
| the chest's lid | turns in the section about its hinge, θ = 80° (1 - cos πt)/2 over 0-1 s, held open; **solved to 20 s, so with the lid open throughout from 1 s** (the law's closing over 20-21 s is not reached) | ours |

**The door in the section.** A door hinged at its side swings out of a front-to-back section: in the mid-section its
leaf would slide forward and leave the plane once the door passes 60°. A full-height plate pushed forward through a
2-D section would pump far more air than a real door, whose air goes round its free edge, so the leaf is not moved.
It stays in place as a resistance whose open share is the chord between the door's free edge and the cabinet,
φ = min(1, 2 sin(θ/2)), and which carries the orifice loss 0.5 ρ (1/φ² - 1) |U| U / (C_d² L), with C_d 0.6 and the
leaf's 0.06 m thickness L; below φ = 0.02 it is a seal (a drag of 1e6 1/s), and once φ reaches 1, **when the door
passes 60° at 0.61 s, it is gone**. The doorway is 15% open at 0.2 s and 53% at 0.4 s. As the door shuts the
resistance comes back from 20.39 s and seals by 21 s. Nothing of the door acts on the air between 0.61 and 20.39 s.

**The lid in the section.** The lid does turn in the section, so it is solved as a moving solid on the fixed mesh:
every cell carries its covered share m of the rotated lid (`freezerMask` in `template/physics.H`, smoothed over one
cell) and a drag K m (U - u_lid) that ties its air to the lid's rigid rotation, with K = 1e6 1/s, held to at most
20/Δt while the lid moves. The lid's work on that air goes into the energy equation (`lidWork`), and in its cells k
is held at 1e-12 and ω at 1, ν_t and α_t at 0.

## The model

- **The section** (`scripts/make_mesh.py`): one orthogonal Cartesian grid for both runs, its lines at every edge of
  the cabinets, food, leaf and lid; cells 5-8 mm up to x 2.2 m and y 1.85 m (the cabinets, the openings, the lid's
  sweep and the floor 1.5 m in front) and up to 25 mm beyond; the solids' cells taken out; written directly as a
  polyMesh. **85,446 cells (upright) and 87,949 (chest)**, all hexahedra, one region, non-orthogonality 0, checkMesh
  OK. Patches: `room` (the kitchen), `outer` (the cabinets' outsides), `liner` and `food` (-18 °C) and `frontAndBack`
  (empty).
- **The air** (`buoyantPimpleFoam`, OpenFOAM v2512): perfect gas (28.97 kg/kmol, c_p 1005 J/kg K, μ 1.8e-5 Pa s,
  Pr 0.71), gravity 9.81 m/s², RANS k-ω SST with the buoyancy production of k (`buoyancyTurbSource`, β 0.00364 1/K),
  starting at k 1e-8 m²/s² and ω 1 1/s; `nutLowReWallFunction`, `kqRWallFunction`, `omegaWallFunction` and
  `compressible::alphatWallFunction`.
- **The door and the lid** (`constant/fvOptions`, written by `scripts/make_case.py`; the laws in `template/physics.H`):
  coded sources, as above.
- **The tracer** (`system/functions`, `tracer`): the freezer's own air, `fz` = 1 in the cabinet's air at t = 0 and 0
  elsewhere (the leaf and lid too), carried by OpenFOAM's `scalarTransport` with ρ, diffusivity μ + μ_t/0.7, upwind.
  It changes nothing.
- **Numbers**: Euler in time, two ranks each, scotch decomposition, collated. The upright: maxCo 1, maxDeltaT 5 ms,
  two outer and two pressure correctors, `linearUpwind` for U and `limitedLinear 1` for h, upwind for k, ω and the
  tracer. The chest: maxCo 0.2, maxDeltaT 1 ms, four outer and three pressure correctors, `limitedLinearV 1` for U and
  upwind for h, k, ω and the tracer. Pressure reference at cell 0 (the closed kitchen's mass is conserved). Fields
  every 0.05 s (the upright keeps only its last two), and the section (T, U, `fz` and the drag) as VTK at every write.
- **The monitor** (`template/system/monitorCode`, coded, every 0.05 s and at 0.625 and 1.25 s, to
  `postProcessing/monitors/raw.csv`): cold left; the gross flow out of and into the cabinet across the opening line, per
  metre; the tracer in the cabinet and in the kitchen and its mass; the heat the liner and food take from the air; the
  cold pool on the floor (how far in front of the freezer air below 15 °C reaches within 0.1 m of the floor); and the
  largest slip between the air and the lid in the fully covered cells. The chest's run also has a health guard
  (`template/system/chestHealth`) that logs the field ranges every step and the opening's peak speed, and stops the
  run, without touching the fields, if T leaves 254.5-295 K or the speed passes 40 m/s before 2 s or 5 m/s after.

## Results

`results/upright/history.csv` and `results/chest/history.csv` are `scripts/extract_results.py` on the solved runs'
monitors, every 0.05 s, with the cumulative flows and heat added. `results/summary.csv` and `summary.txt` give both runs
at nine times.

| | 0.5 s | 1 s | 2 s | 5 s | 10 s | 15 s | 20 s | 25 s |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| cold left, upright, % | 100.0 | 91.5 | **53.4** | 39.7 | **33.9** | 31.7 | **37.8** | 44.3 |
| cold left, chest, % | 90.1 | 80.7 | **74.0** | 63.4 | **63.5** | 63.7 | **64.9** | |
| freezer's own air still inside (tracer), upright, % | 96.9 | 85.6 | 51.4 | 37.5 | 27.3 | 20.0 | 22.2 | 22.2 |
| freezer's own air still inside (tracer), chest, % | 88.2 | 76.7 | 69.6 | 58.8 | 56.2 | 53.7 | 52.4 | |
| gross flow out of the opening so far, upright, cabinet volumes | 0.03 | 0.15 | 0.56 | 0.93 | 1.28 | 1.56 | 2.09 | 2.17 |
| the same, chest | 0.22 | 0.55 | 1.02 | 2.04 | 2.54 | 2.70 | 2.83 | |
| cold pool on the floor, upright, m | 0.03 | 0.22 | 1.06 | 2.89 | 3.29 | 3.29 | 3.29 | 3.29 |
| cold pool on the floor, chest, m | 0 | 0 | 0 | 0 | 1.51 | 2.41 | 3.04 | |

**The upright.** The door is a seal until 0.07 s and gone by 0.61 s; at 0.5 s the upright still has all its cold,
and at 1.25 s a tongue of cold air has poured over the sill and runs 0.45 m along the floor past the door (a hand
estimate of a lock-exchange flow through the opening gave 0.54 m). Warm air comes in over the top of the opening as
the cold leaves under it. By 2 s nearly half the cold is gone, by 10 s two thirds, and the pool has reached the
kitchen's far wall, 3.3 m from the door. From about 15 s the liner and food, held at -18 °C, cool the warm air that
came in faster than the exchange carries cold out, so cold left rises again (31.7% at 15 s, 37.8% at 20 s); after
the door shuts (20.39-21 s) it goes on rising, to 44.3% at 25 s.

**The chest.** Cold air does not pour out of a horizontal opening with the cold below it; the chest loses its cold
while the lid lifts. The lid's swept wedge, ½ L² θ = 0.39 m² per metre, is larger than the tub's 0.35 m² of air, and
in the section all of that air has to come in over the front rim: a jet that **peaks at 17.5 m/s at 0.08 s**, in a
cell at (0.786, 0.834), just inside the front rim (the highest speed in any cell, not an average across the gap). The
jet and the vortex it sets up under the lid stir the tub; 26% of the cold is gone by 2 s and 37% by 5 s, and from
then the chest holds at 62-65% to 20 s. From 3 to 5 s the stirred air rises as a column about 0.4 m above the rim
before it slumps back. The cold that is lifted out reaches the floor late: the chest's pool is 1.5 m long at 10 s and
3.0 m at 20 s. Gross flow through the chest's opening (2.83 cabinet volumes by 20 s) is larger than the upright's
(2.09) because the lid's vortex carries tub air up through the rim line and back down; that is circulation, not loss,
so cold left is the measure for this pair, not gross flow.

For the first second the chest's number falls faster than the upright's (80.7 against 91.5% at 1 s); then the
upright's falls past it.

**Checks.** Both runs ended normally. The upright: continuity errors about 2e-14 a step, Courant numbers up to 1.12,
no bounding. The chest: 22,777 steps, no guard trip, no bounding and no fatal error, continuity errors up to 1.6e-13
a step to 1.2 s and 2.3e-14 after, the pressure's final residual 7.4e-8 at 20 s. The air stays between 254.98 and
294.26 K; the coldest, 0.17 K below the -18 °C walls, is under the lifting lid, where the gap's 17.5 m/s means a
suction of about ½ρv² = 170 Pa and an adiabatic cooling of about 0.12 K, which the perfect-gas solver carries. The
same lift makes the chest's cold left read 100.27% at 0.05 s. The tracer's mass ends 0.34% (upright) and 0.42%
(chest) above its start (`summary.txt`). Before the runs, the door and the lid held shut for 0.25 s kept 99.995% and
99.990% of the cold, and with the lid moving the air in its fully covered cells followed it to within 9e-4 m/s at its
fastest (0.5 s), but by 0.094 m/s at 0.05 s as it left its seat. This is a transient from rest; there is no
mesh-independence or time-step study, and nothing is validated against an experiment.

## What the clip shows, and what it does not

The clip shows the two kitchens whole, upright over chest, from 0 to 20 s of flow (one write a frame, 401 frames at
24 fps, 16.7 s), the air's temperature on one scale from 0 to 70 °F, with parcels moving with the air and one rounded
number per panel, "cold left inside", ending at 38% and 65%. The chest's lid is drawn on its solved law. **The
upright's door is a drawing**: a translucent panel swinging out on its hinge to 60° at 0.61 s and held there, as a side
view sees the real door; it does not act on the air, which the solve treats as above, and the air shows through it.
The clip ends at 20 s with both still open, since the chest's closing was not solved.

## What it cannot

- **It is a 2-D vertical section, per metre of width.** Every flow, area and heat here is per metre of the freezers'
  width, and nothing can go round the sides. **All of the air the chest's lid sweeps comes in over the front rim as a
  jet (peak 17.5 m/s), where in 3-D it would also come in under the lid's two sides.** The 2-D gap jet overstates 3-D
  gap speeds: by hand, the sides cut the gap speed by about 1 + depth/width = 1.7 times and the jet's energy by about
  3 times. **So the section overstates the chest's loss, by an amount it cannot give, and the chest's 65% is a low
  estimate** of what a real chest keeps. The column of stirred air above the rim from 3 to 5 s is where this shows
  most. The early jet also depends on how the lid is coupled to the air (a softened, permeable lid on a fixed mesh):
  an earlier coupling of the same lid, not used here, gave 68.4% at 2 s against this run's 74.0%.
- **The upright's door is a resistance, not a moving solid.** In the solve the leaf stays in the doorway as a
  resistance that opens on the door's law, φ = min(1, 2 sin(θ/2)), and is gone when the door passes 60° at 0.61 s; it
  leaves out the real door's pumping and the air going round its free edge, which can only make the upright lose
  less. The swinging door drawn in the clip is a drawing and does not act on the air.
- **The chest's closing is not solved.** Its run ends at 20 s with the lid open; the upright's door shuts over
  20.39-21 s and its run goes on to 25 s, so the two are not compared closed.
- **Cold left is not a share of the freezer's original air.** It counts the cabinet's cold against 21 °C, and the
  liner and food, held at -18 °C, give cold back to the air that comes in, so it can rise again (the upright from 15 s
  on). The tracer gives the share of the original air still inside (22% and 52% at 20 s).
- **The liner and food are an unlimited cold reservoir** at a fixed -18 °C, and the cabinets' outsides are adiabatic,
  so this says nothing about the energy either freezer uses or how fast the compressor recovers: it is the first
  20-25 s only.
- **The freezers are simplified.** The shelves are open wire, so they are drawn but are not obstacles; the door bins,
  the gasket and the hinges are left out, the food is a block, and the kitchen's air is at rest with nobody in front
  of the freezer. One pair of freezers, one fill: a fuller or emptier freezer would lose a different amount.
- **One mesh, one time step, no validation.** The peak of 17.5 m/s is one cell's speed, not the gap's mean. This is a
  completed transient, not a steady state.
- **`Allrun` has not been run end to end** (below).

## Sources

- ENERGY STAR, Freezers, https://www.energystar.gov/products/freezers
- Choice, freezer buying guide, https://www.choice.com.au/home-and-living/kitchen/freezers/buying-guides/freezers
- Straight Dope, "Freezer... Upright or chest?", https://boards.straightdope.com/t/freezer-upright-or-chest/706634
  (page 1)
- Frigidaire FFFU13F2VW (upright, 13 cu ft) and FFCH13M2MW (chest, 12.9 cu ft): retailers' listings by search, for
  instance
  https://www.canadianappliance.ca/product/Frigidaire_FFCH13M2MW_Chest_Freezers_Frigidaire_FFCH13M2MW.html; not read
  on the maker's page

The pages were read on 9 and 10 Dec 2026.

## How the case got here

The runs were solved on a cloud workspace with OpenFOAM v2512, two ranks each, on four physical cores. The upright:
a pilot from rest to 2 s (551 s of wall time) and the production from its 2 s write to 25 s (4,600 s). The chest:
from rest to 1.2 s (2,244 s) and from that write to 20 s (17,162 s), 5.39 h in all.

- **The door's law was changed after the first pilot.** The first version faded the leaf's drag of 1e6 1/s linearly
  to zero over 0-0.61 s; a drag that large is a seal until the last part of the fade, so the door opened only at about
  0.6 s. The orifice law above replaced it, and the upright's pilot was solved again from rest.
- **The restarts.** Each run was continued from a write (the upright from 2 s, the chest from 1.2 s). In the closed
  kitchen the pressure at the reference cell had risen above 101,325 Pa by then, so the continuation set `pRefValue`
  to the write's pressure (101,338.89 Pa for the upright, 101,337.63 Pa for the chest). Against a pilot solved without
  a break to 2.1 s, the continued upright differed by at most 1.0e-5 in cold left and 0.0004 K in the kitchen's mean
  temperature at 2.05 and 2.1 s. The upright's 0-2 s pilot wrote every 0.025 s and production every 0.05 s.
- **The chest was solved twice.** Its first run, with an earlier coupling of the lid to the air, diverged at 13.65 s
  (the cause was not established) and is not used, nor is a recovery from its 2 s write. The chest here was solved
  again from rest with the coupling described above: the drag held to 20/Δt while the lid moves, the lid's work in
  the energy equation, k and ω fixed in the lid's cells, maxCo 0.2 and four and three correctors.

**From the study to this folder.** `scripts/make_mesh.py` is the study's mesh and field writer, its grid, solids,
patches and fields unchanged, less a geometry outline and an array file it wrote for pictures. `scripts/make_case.py`
writes the dictionaries the study wrote and then edited by hand during the runs, as the solved runs have them;
`template/` holds what both runs share, the door's and lid's laws (`physics.H`), the monitor's code and the chest's
health guard. `scripts/extract_results.py` is new; the study's own reduction gave the same columns. The study's drivers
(the wall-time cap, the restarts, the projections) are not here, and `Allrun` runs plain `mpirun` from rest to the end:
`pRefValue` is 101,325 Pa throughout, where the study changed it at each restart.

**Checked from this folder** on 10 Dec 2026, without running the solver: `scripts/make_mesh.py` writes both solved
runs' `points`, `faces`, `owner`, `neighbour`, `boundary` and zone files, their `0/` fields (U, T, the tracer, p,
p_rgh, k, ω, ν_t, α_t and the drag field) and `mesh_info.json` byte for byte. `scripts/make_case.py` writes their
`controlDict`, `fvSchemes`, `fvSolution`, `decomposeParDict`, `functions`, `fvOptions`, `g`, `thermophysicalProperties`
and `turbulenceProperties` byte for byte when given the study's `physics.H` path and its restart `pRefValue`s; by
default the two differ only there. `./Allrun --setup-only` ran for both runs: checkMesh OK with 85,446 and 87,949 cells
and the solved runs' patches, and the decomposition into two (scotch splits the cells 42,722/42,724 here against the
study's 42,723/42,723). `scripts/extract_results.py` on the study's monitor files gives the study's cold left, cumulative
flows and heat to within 5e-9. **`Allrun` has not been run end to end**: the solve, the coded sources' and monitor's
compilation and `extract_results.py` on a fresh run are untested here. A rebuilt run should agree with these results
closely but, in a turbulent flow started from rest, not to the last digit.

## Running it

You need [OpenFOAM](https://www.openfoam.com) v2512 or near it with MPI, and Python 3 with NumPy.

    cd cases/freezerDoorVsLid
    ./Allrun upright     # [nProcs]: 2 by default
    ./Allrun chest
    python3 scripts/extract_results.py runs results

`./Allrun --setup-only <run>` stops before the solve; `./Allclean` removes the runs. Expect about 1.5 h for the upright
and 5.5 h for the chest on two cores. The chest keeps every field write (401, about 4 GB; set `purgeWrite` in
`scripts/make_case.py` to keep fewer), and each run writes its section as VTK at every write (about 2-3 GB a run).
`results/` holds tables only; no fields, meshes, sections or logs.
