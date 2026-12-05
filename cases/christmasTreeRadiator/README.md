# A Christmas tree over the radiator or across the room

Where the real tree goes is argued every December. "NEVER place your Christmas tree by a radiator. It will respond by
immediately shedding its needles", in Monty Don's words; the US Fire Administration's advice is to keep it at least 3
feet from heat sources, radiators among them; and in many small rooms the radiator is the only place it fits. This case heats
the same living room twice from cold, **a 2 m cut tree standing just in front of the radiator under the window, so its
canopy stands over the panel and against the glass, or the same tree across the room**, and follows the air in and
around the tree for the first five minutes. It is a vertical 2-D section of the room, the tree a
porous zone that drags on the air and absorbs and emits the radiator's radiation. It is about the air the needles sit
in, not the needles: their own temperature, drying, shedding and fire risk are not modelled.

    ./Allrun over   # the tree over the radiator, 0-300 s
    ./Allrun far    # the tree across the room, 0-300 s

**The result.** **The air in the tree over the radiator ends 1.7 K (3.1 °F) warmer than across the room: 24.91 against
23.20 °C (76.8 against 73.8 °F) at 300 s**, the mass-weighted mean over the tree's cells. It is 1.2 K warmer by 3 s, the
canopy over the panel absorbing the radiator's radiation, and 0.9-2.0 K warmer at every second after; its
window-side half reaches 27.6 °C, and the cells against the panel 66-67 °C, against a hottest cell of 27.2 °C across
the room. The room as a whole differs little: its mean air is 24.57 against 24.36 °C at 300 s, from 16 °C at the start.
**The plume still wins over the canopy's drag**: the radiator's warm air goes up the glass, under the ceiling and back
along the floor in both rooms, and the drag over the radiator is about a quarter of the plume's buoyancy beside the
window. Read [What it cannot](#what-it-cannot) before any number here: **the section heats three to four times faster
than a real living room, so its clock is not a real room's minutes**; and `Allrun` has not been run end to end.

## The room, the radiator and the tree

x runs from the window wall into the room, y up from the floor; metres. One cell deep in z, so every heat and force is
per metre of the room's width.

| | | from |
|---|---|---|
| the room | 5.0 m from the window wall to the inner wall, 2.5 m high; the air at rest at 16 °C at the start, in hydrostatic balance | ours |
| the window wall | dense plaster below 0.90 m and above 2.30 m (50 mm, 0.57 W/m K, 1.30 MJ/m³ K, in 24 slices with heat capacity, adiabatic behind, emissivity 0.9); a tall window between, U 2.8 W/m² K to 0 °C outside (an outside film of 4.403 W/m² K, emissivity 0.84, no heat capacity) | ours for the plaster; the glass as `radiatorCover`'s |
| the other surfaces | the floor 19 mm of wood (0.106 W/m K, 1.24 MJ/m³ K); the ceiling and the inner wall 12.7 mm gypsum board (0.159 W/m K, 0.72 MJ/m³ K); each a 1-D layer of 24 slices with heat capacity, adiabatic behind, emissivity 0.9 | as `sofaLegsVsFlat`'s |
| the radiator | `radiatorCover`'s single-panel convector, a Stelrad Compact K1 600 mm high: its steel front panel (x 0.103-0.123, y 0.15-0.75) left out of the mesh and held at 70 °C, the convector behind it (x 0.040-0.103) a zone held at 70 °C with the upward Darcy resistance `radiatorCover` fitted to the catalogue rating (980 W at ΔT 50, EN 442's exponent 1.3), frozen since | `radiatorCover` |
| the tree | a cone 2 m wide at its lowest branches (y 0.30) to its tip at y 2.10, a 2 m Nordmann fir with a width-to-height ratio of 1.0, on a stand 0.40 m wide and 0.20 m tall (its cells left out, its faces adiabatic with no heat capacity, emissivity 0.9) | the Danish Christmas Tree Association's 2 m tree; ours for the stand |
| over the radiator | the trunk at x 0.34465, the stand (x 0.143-0.546) 20 mm in front of the panel's face; the canopy's lowest branches press on the panel's front from 0.30 to 0.75 m and above the radiator's top fill the air out to the glass, touching the window wall up to about y 1.48 | |
| across the room | the trunk at x 3.95, the canopy 50 mm off the inner wall and 2.8 m from the panel | |

**The canopy is clipped where it meets the wall and the radiator.** Over the radiator the cone reaches past the window
wall's inner face (x < 0, 0.388 m² of the section) and behind the panel's face below its top (0.046 m²). Those parts
have no air cells or are left out of the zone, at the same density, as a real tree's branches pressed there bend
sideways along the wall, out of the section: the over tree's zone is 15,056 cells and 1.358 m², the far tree's 8,726
cells and 1.801 m², a quarter less canopy in the section over the radiator. Nothing else differs between the runs:
the same grid (68,005 cell centres in common; only the two stands' cells differ), the same files but the mesh, the
zones, the probe points and the hydrostatic pressure.

**How dense the canopy is.** A 2 m Nordmann fir 2 m wide carries "approx. 200,000 needles" (the Danish Christmas Tree
Association), each 20-30 mm long and 2-2.5 mm wide (the Gymnosperm Database). At 25 by 2.25 mm that is about 10 m² of
one-sided needle area in a crown of about 1.9 m³: **a = 5.37 m² of needle per m³ of canopy**, used for both the drag and
the radiation. It is not a measurement on a tree.

## The model

- **The section**: 278 x 252 cells of a graded Cartesian grid, 6.3-6.7 mm to 0.30 m from the window wall, widening
  to 22-24.5 mm across the room and 12-13 mm at the inner wall; 7-8 mm up to 1.1 m, 14.9 mm up the glass, 6 mm under
  the ceiling. 68,473 cells (over) and 69,357 (far), written directly as a polyMesh by `scripts/make_case.py`.
- **The air** (`buoyantPimpleFoam`, OpenFOAM v2512): a perfect gas with constant properties (cp 1005 J/kg K, μ
  1.82e-5 Pa s, Pr 0.71), RANS k-ω SST with the buoyancy source (`buoyancyTurbSource`) and wall functions.
- **The walls** are `radLayerWall` (`src/radLayerWall`): each face balances convection, the absorbed radiation, a film
  to the outside (the glass only) and conduction into the 1-D layer behind it, with heat capacity.
- **Radiation**: fvDOM with 32 directions in the plane, solved every 10 time steps; every surface grey and diffuse.
  The room's air is transparent. **The tree absorbs and emits as a grey medium**, absorption coefficient 2.68 1/m =
  a/2 (randomly oriented, nearly black needles), so 7% of the radiation crosses a metre of canopy
  (`multiBandZoneAbsorptionEmission` on the tree's cell zone). The needles have no heat capacity and no temperature of
  their own: the radiation they absorb goes straight into the air in the tree.
- **The canopy's drag** (`constant/fvOptions`, `treeResistance`): each needle a cylinder in cross-flow, its diameter
  the needle's width D = 2.25 mm, its frontal area per volume a:

      F / V = 0.5 ρ a Cd(Re) |U| U,   Cd(Re) = 1 + 10 Re^(-2/3),   Re = |U| D / ν

  White's curve fit for a circular cylinder (*Viscous Fluid Flow*, about 1 < Re < 2e5). **The canopy's air moves at a
  few centimetres a second (means over 30-300 s of 0.054 m/s in the tree over the radiator and 0.027 m/s across the
  room), so the needles' Reynolds number is of order 5-15 (8 and 4 at those means, 15 at 0.10 m/s), where a
  cylinder's Cd is about 2.6-5.** A constant Cd 0.2, a wind-over-forest value used as ρ Cd a |U| U, gives a force 6.6-9
  times smaller at 0.05-0.10 m/s. As OpenFOAM's DarcyForchheimer, `(μ d + 0.5 ρ f |U|) U`, the law is fitted as linear
  plus quadratic over 0.02-0.70 m/s (the canopy's speeds, up to where the plume rises through it at the glass):
  **d = 17,428 1/m² and f = 7.728 1/m**, within 8.8% of the law over that range; below 0.02 m/s it overstates the law (by 30% at 0.01 m/s),
  where the force is negligible. No sheltering factor between needles is applied: NIST's wind-tunnel measurement on
  cut needle-leaved foliage (Falkenstein-Smith et al. 2019) gives Cd 3.0 ± 0.3 on the light-extinction coefficient at
  0.5-9 m/s, 10-35% more than isolated needles at those speeds, not less.

  | \|U\| m/s | 0.02 | 0.05 | 0.079 | 0.10 | 0.20 | 0.70 |
  |---|---:|---:|---:|---:|---:|---:|
  | needle Re | 3.0 | 7.4 | 11.8 | 14.9 | 29.8 | 104 |
  | Cd(Re) | 5.83 | 3.62 | 2.93 | 2.65 | 2.04 | 1.45 |
  | fit / law | 1.09 | 0.94 | 0.91 | 0.91 | 0.95 | 1.09 |

- **The radiator**: the panel's faces at 70 °C, the convector zone's air held at 70 °C (`fixedTemperatureConstraint`)
  and resisting sideways flow; nothing sets its output, which the solve gives.
- **Numbers**: Euler in time, maxCo 1, maxDeltaT 0.25 s (steps of 0.1-12 ms), two outer and two pressure correctors,
  limitedLinear for U, h, k and ω; 8 ranks each, scotch, collated. The pressure reference is mid-room.
- **The monitors** (coded function objects in `config/caseSettings`, every time step): `treeDiagnostics` (the tree's
  mass-weighted, hottest and coldest air, its window-side half, the radiation it absorbs, its mean speed and the
  canopy's linear, quadratic and total drag, `postProcessing/treeDiagnostics/tree.csv`), `heatAccounting` (the
  radiator's convection and radiation, every wall's convective and radiative heat, the air's energy) and
  `diagnostics93` (the room's mean air, its extremes, each wall's stored heat and temperatures). The section and the
  walls are written as VTK every 0.625 s (481 writes), T at 15 probes (`system/points93`) at the same times. The tree
  monitor picks the trunk's x by the run's directory name, so the runs must be `runs/over` and `runs/far`.

## Results

`results/over/history.csv` and `results/far/history.csv` are `scripts/extract_results.py` on the solved runs'
monitors: the tree's air, its window-side half, the radiation it absorbs, its mean speed and the canopy's drag, and the
room's mean air, every second. The other tables are the study's own: `comparison.csv` (the tree's air at 3-300 s),
`table_<run>.csv` (the tree's air, six probes in and beside it, the radiator's output, the glass, the room, nine room
points and the heat budget), `flow_table.csv` (the canopy against the same footprint with no tree, and the drag
against the plume's buoyancy), `plume_table.csv` (the upward flow beside the glass) and `radiation_comparison.csv`.
Their `earlier_*` columns and rows are an earlier pair of runs, identical but for the canopy's drag, a constant Cd 0.2
(`f` 2.15 1/m, `d` 0); those runs are not in this folder.

| | 3 s | 10 s | 30 s | 60 s | 150 s | 300 s |
|---|---:|---:|---:|---:|---:|---:|
| air in the tree, over the radiator, °C | 17.38 | 17.97 | 18.43 | 19.30 | 21.54 | **24.91** |
| air in the tree, across the room, °C | 16.17 | 16.39 | 16.95 | 17.87 | 20.21 | **23.20** |
| difference, K | 1.21 | 1.58 | 1.48 | 1.44 | 1.33 | **1.71** |
| the same with Cd 0.2, K | 1.24 | 1.18 | 0.62 | 1.73 | 1.21 | 1.58 |
| room's mean air, over / far, °C | 16.32 / 16.26 | 16.70 / 16.69 | 17.56 / 17.57 | 18.63 / 18.76 | 21.50 / 21.62 | 24.57 / 24.36 |
| radiator's output, over / far, W/m | 969 / 1,148 | 963 / 1,063 | 943 / 1,046 | 931 / 1,078 | 906 / 1,008 | 848 / 946 |
| radiation absorbed in the tree, over / far, W/m | 124 / 37 | 129 / 40 | 137 / 29 | 122 / 12 | 84 / -38 | 21 / -93 |

**The radiation.** The canopy over the panel takes 13-15% of the radiator's output as radiation in the first 30 s
(124-137 W/m) and 8.6% on average over 30-300 s; it falls as the tree's air warms and emits more (21 W/m at 300 s).
Across the room the tree absorbs 37-40 W/m at first and later emits more than it absorbs (-40 W/m on average over
30-300 s), its air warmer than the walls it sees. The radiator gives 10% less heat with the tree over it, 274.5 against
305.4 kJ/m by 300 s, its surroundings warmer.

**The drag against the plume** (`flow_table.csv`, means over 30-300 s). Over the radiator the canopy's drag is **43.5
mN/m** (11.5 linear, 32.4 quadratic) against the buoyancy of the warm air within 0.30 m of the window wall, **169
mN/m: 26%**. Across the room it is 20.2 mN/m (11.5 and 8.7) against 122 mN/m, 17%. (The buoyancy is the integral of g
(ρ̄ - ρ) over that strip, ρ̄ the room's mean; it is a measure of the plume's pull, not a force balance.) The old Cd 0.2
law on the same fields gives 9.0 and 2.4 mN/m, 4.8 and 8.4 times less. With the needle drag, the room's loop still runs
up the glass, under the ceiling and back along the floor in every saved section.

**What the canopy does to the air** (`flow_table.csv`, from the 433 sections at 30-300 s; the empty footprint is the
same outline in the other run, where nothing stands). Over the radiator the air in the canopy moves 5.8% slower than in
the same footprint with no tree (0.054 against 0.057 m/s), the gross flow through its outline is 24.6% lower and the
air in a band beside its sloping sides 18.8% slower: the tree shelters its air. Across the room the canopy slows its air
by 23.1% and the flow round its sides is 42.2% faster. On the strip within 0.30 m of the glass the upward flow with the
tree over the radiator is 34% and 21% larger at 0.80 and 1.00 m, level at 1.25 m and 22-36% smaller at 1.50-2.00 m,
above the canopy (`plume_table.csv`). Moving the tree also moves its stand and changes the whole room's circulation, so
none of these is the tree's effect alone.

**Checks** (from the study's own checks; the check files are not in this folder). The heat budget from 10 s (the
radiator's heat against the air's energy, the heat stored in the wall layers and the heat lost through the glass)
closes to 0.19% (over) and -0.06% (far) at 300 s, and within 0.21% at every time in `table_<run>.csv`. The air's mass
drifts by 9e-7. The air stays between 10.2 °C (the glass's downdraught) and 70.0 °C (the panel). The canopy's drag
integrated from the saved sections matches the solver's monitor within 5e-6 of itself in both runs; the canopy's
absorption coefficient read back from the solve is 2.68 in the tree and 0 elsewhere; d and f were read back from the
cases with `foamDictionary`. The constant-Cd runs above are the one sensitivity test: tripling the drag moved the tree's
air by -0.15 to +0.58 K over the radiator and -0.28 to +0.14 K across the room. There is no mesh-independence study.

## What it cannot

- **The clock is not a real room's.** The radiator gives 0.85-1.15 kW per metre of wall into a closed section whose
  only other heat sinks are the glass and the walls' first layers, three to four times a real living room's heat per
  metre of wall, so the room's mean air rises about 8.5 K in five minutes. The order and the size of the differences
  are the reading, not the minutes.
- **It is a 2-D section.** The tree and the radiator are ridges across the room, so the plume cannot go round the
  tree's sides as it would round a real tree, and the canopy over the radiator is cut at the wall and the panel where
  a real tree's branches would bend sideways (above). The cone is ideal and uniform; the branches, the trunk and the
  needles are not resolved, only their drag and their radiation as a porous medium. The canopy's density is from a
  needle count and size, not measured on a tree, and the drag law is an isolated cylinder's, with no sheltering.
- **The needles are not modelled**: they have no temperature, no heat capacity and no water of their own, so **needle
  temperature, drying, shedding and fire risk are not modelled**, and nothing here says how long a tree lasts by the
  radiator or whether it is safe there. It is the air the needles sit in, and the radiation they intercept.
- **Five minutes from cold**, from still air at 16 °C with the radiator switched on: not a room in its steady state,
  with no ventilation, no people, no furniture and no humidity. The radiator is held at 70 °C; no thermostat.
- **`Allrun` has not been run end to end** (below).

## Sources

- Monty Don, December 2020, https://www.montydon.com/tips-and-advice/december-2020
- US Fire Administration, holiday pictograph, https://usfa.fema.gov/gallery/pictographs/pictograph48.html
- Danish Christmas Tree Association, Number of needles of a Nordmann fir Christmas tree,
  https://christmastree.dk/en/did-you-know/number-of-needles-of-a-nordmann-fir-christmas-tree/
- The Gymnosperm Database, Abies nordmanniana, https://www.conifers.org/pi/Abies_nordmanniana.php
- F. M. White, *Viscous Fluid Flow*, McGraw-Hill: Cd = 1 + 10 Re^(-2/3) for a circular cylinder (cited without an
  equation number; we could not open a copy).
- R. Falkenstein-Smith, K. McGrattan, B. Toman and M. Fernandez, *Measurement of the Flow Resistance of Vegetation*,
  NIST Technical Note 2039, 2019, https://doi.org/10.6028/NIST.TN.2039
- The radiator, its convector's fit and the glass: `cases/radiatorCover` and its sources; the floor and the gypsum
  board: `cases/sofaLegsVsFlat`.

The pages were read in December 2026.

## How the case got here

The two runs were solved on our machine with OpenFOAM v2512 on 8 cores each, in about 2.1 h of wall time each,
straight through from 0 to 300 s. An earlier pair with a constant canopy drag coefficient of 0.2 was solved first; that
drag was then judged a set-up error (the needles' Reynolds number is far too low for it) and replaced by the
needle-Reynolds-number law above, and both runs were solved again from t = 0 with nothing else changed.

**From the study to this folder.** `scripts/make_case.py` is the study's mesh writer and case dresser gathered in one
file: its grid, its polyMesh writer with the stand and the window wall's patches, its tree zone, 0/T, the radiation
boundary properties, the hydrostatic 0/p and 0/p_rgh, 0/G and 0/qr, the probes and the dictionaries.
`template/` holds the other files as the solved runs have them. `src/radLayerWall` is the study's wall boundary
condition, the same source as `radiatorFanBar`'s. `scripts/extract_results.py` is new. The study ran each rank pinned
to a core through a wrapper and watched both runs from a driver; `Allrun` runs plain `mpirun`.

**Checked from this folder** on 5 Dec 2026, without running the solver: `scripts/make_case.py` writes every file the
solved runs have in `0/`, `constant/` (the meshes and zones included) and `system/` byte for byte, 30 of 31 files for
each run, but for `constant/thermophysicalProperties`, whose comment on the enthalpy's reference temperature is
corrected here. `config/caseSettings` differs from the study's only in its header comments, a comment on the starting
temperature and its `libs` line, which named the study's own build of `libradLayerWall.so`. The solved runs also held
`system/controlDict.pilot`, `controlDict.production` (identical to `controlDict`) and an unused `planeFunctions`, left
out here. `checkMesh` passes on both regenerated meshes (68,473 and 69,357 cells), and the t = 0 section and
`decomposePar` ran on them with an earlier build of the same boundary condition. **`Allrun` has not been run end to
end**: the compilation of `src/radLayerWall`, the solve, the first compilation of the coded monitors and
`extract_results.py` on a fresh run are untested here. A rebuilt run should agree with these results closely but, in a
buoyant turbulent flow, not to the last digit.

## Running it

You need [OpenFOAM](https://www.openfoam.com) v2512 or near it with MPI and a compiler (for `src/radLayerWall` and the
coded monitors), and Python 3 with NumPy.

    cd cases/christmasTreeRadiator
    ./Allrun over        # [nProcs]: 8 by default
    ./Allrun far
    python3 scripts/extract_results.py

`./Allrun --setup-only <run>` stops before the solve; `./Allclean` removes the runs. Each run writes the full fields
every 30 s (the last two kept), its monitors every time step (about 55 MB) and about 0.9 GB of VTK sections and walls.
`results/` holds tables only; no fields, meshes, sections or logs.
