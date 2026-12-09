# A toilet flushed with the lid up, or with it down

Whether to close the toilet lid before flushing is argued every time the CU Boulder laser video of a flush's plume
goes round again. One camp closes it: "Closing the toilet lid before flushing is widely recommended" (Zhang, Chen and
Lai 2026), Li, Wang and Chen's toilet CFD ends on "Put the toilet lid down before flushing", and a YouTube short with
1.9M views says never to leave it up. The other camp says it hardly matters: the University of Arizona found "no
statistical difference in the amount of virus collected from surfaces on the toilet or the nearby floor whether the
toilet was flushed with the lid up or down", that "Closing the toilet lid may alter the direction of the aerosol
plume", and that the floor in front of the toilet was more contaminated with the lid closed (APIC, 25 Jan 2024).
Zhang, Chen and Lai measured why the lid is not a seal: with it closed, aerosol still escapes "through the air gap
between the bowl and seat".

This case flushes the same toilet twice in the same closed bathroom, **once with the lid up and once with it down on
the seat**, and follows where the air takes the flush's fine spray for 25 s. It is a vertical 2-D section through the
toilet's centreline. **No water is solved**: the flush is a fitted upward jet of air in the bowl, and the spray is a
passive scalar released with it. It is about where the air carries the spray, and says nothing about infection.

    ./Allrun lidUp     # the lid standing against the tank, 0-25 s
    ./Allrun lidDown   # the lid lying on the seat, 0-25 s

**The result.** **With the lid up 95% of the flush's spray is out of the toilet at 20 s; with the lid down 14% is**
(94.6% against 13.8%; 95.0% against 13.9% at 25 s), the share of all the spray the flush releases that is outside the
bowl and the seat's box. With the lid up the spray rises 1 m above the floor in the first second (its top at 0.63 m
at 0.5 s and 1.01 m at 1 s, the rim at 0.381 m) and fills the upper room. **With the lid down nothing passes the lid**:
all the escape is through the 15 mm gap under the seat at its front, as a puff at seat height, 0.3% out by 1 s, 2.5%
by 2 s and 12.7% by 10 s. The lid-down share is about a seventh of the lid-up share, the same order as Zhang, Chen
and Lai's 24-57% of the open-lid concentration at a 6 mm gap, which measures something different. Read
[What it cannot](#what-it-cannot) before any number here: **the jet is fitted to one measured speed on a commercial
toilet, the section is 2-D, and the lid-down puff's forward travel is a 2-D effect**; and `Allrun` has not been run
end to end.

## The bathroom and the toilet

x runs from the wall behind the toilet into the room, y up from the floor; metres. One cell (0.01 m) deep in z, so
every flow is per metre of the section's depth.

| | | from |
|---|---|---|
| the bathroom | a closed rectangle 2.4 m deep and 2.4 m high, door shut, no extractor, no person and no basin; the air at rest at t = 0, isothermal (ν 1.5e-5 m²/s); every wall, the floor and the ceiling no-slip | ours |
| the toilet | a US two-piece with an elongated bowl and the standard 15 in (0.381 m) rim height; the china a solid polygon (0.28, 0) (0.55, 0) (0.55, 0.08) (0.69, 0.30) (0.71, 0.381) (0.20, 0.381) (0.20, 0.30) (0.28, 0.20) less the bowl; the tank solid, x 0-0.22, y 0.381-0.76; the trapway left out | the rim height a US standard; the shapes ours |
| the bowl | the air in the polygon (0.27, 0.381) (0.30, 0.30) (0.36, 0.24) (0.54, 0.24) (0.62, 0.30) (0.66, 0.381), open along the rim line y 0.381 from x 0.27 to 0.66; its bottom from x 0.36 to 0.54 is the water's surface, a slip wall (`water`) | ours |
| the seat | the same in both runs, 0.025 m thick, lying on its bumpers 15 mm above the rim: two solid pieces in the section, x 0.26-0.35 and x 0.62-0.725, y 0.396-0.421, with the seat's opening between them | ours |
| the gap under the seat | 15 mm slots under each piece, the back one opening at x 0.26, the front one at x 0.71: Zhang, Chen and Lai's 6 mm gap round a ring of about 1.2 m (the rim's 1.34 m less the hinge posts) is 7.5% of the bowl's opening, and two 15 mm slots are 7.5% of the section's 0.39 m opening, so the share of the air that can escape is kept and the slot's speed is the real one | the 6 mm gap: Zhang, Chen and Lai; no maker states one, and stick-on bumpers are sold 1/2 in thick |
| lid up | a solid plate x 0.22-0.24, y 0.421-0.90, standing against the tank's front; the air under its foot stays air | ours |
| lid down | a solid plate x 0.26-0.725, y 0.421-0.441, lying on the seat with no gap, so the slots under the seat are the only way out of the bowl | as Zhang, Chen and Lai's closed lid |
| the flush | an upward force, uniform over a central column of the bowl's air, x 0.40-0.50 from the water (y 0.24) to 10 cm above it (y 0.34), fitted in the lid-up run so the time-mean over 0.5-2.0 s of the highest upward speed across the rim line is 2.0 m/s; the same force at the same place and times in the lid-down run | the speed: Crimaldi et al., a "strong chaotic jet with velocities exceeding 2 m/s" above a lidless commercial flushometer toilet; for comparison, Li, Wang and Chen's 2-D CFD of a household toilet, 1.5 m/s at 0.6 s and up to 4.8 m/s at 1.8 s |
| its timing | the force rises from zero over 0-0.1 s, holds to 2.5 s and falls to zero by 3.5 s | the end of the drainage stage at 1.7 s: Li, Wang and Chen; the 3.5 s ours, an assumption for a gravity flush's main rush |
| the spray | a passive scalar, released in the jet's cells with the same time profile, 1 in all per metre; it diffuses as ν + ν_t, is 0 everywhere at t = 0 and is absorbed by no surface (zero gradient on every wall) | the drops it stands for: CU Boulder's "less than 5 microns"; 92% of Zhang, Chen and Lai's under 1 µm |

**Why a central column.** The first version of the task put the force across the bowl's whole width from y 0.24 to
0.30. The study's agent pointed out before any solve that a uniform force across a closed incompressible domain has
no curl: it is balanced by a pressure gradient and drives almost no flow. The zone was moved to the central column
before the pilots, so the air rises in the middle and returns down the bowl's sides, as the rim's water drags it down
the walls.

**The pocket under the tank.** The solids enclose a pocket of air between the back wall, the floor and the back of
the china. Cut off from the room it carries no flow and has no pressure reference; the first pilot stopped on a
floating-point exception in the pressure solve at 0.0032 s. Its cells are taken out of the mesh.

## The model

- **The section**: gmsh quads extruded one cell deep (`scripts/make_mesh.py`), cells of 2.5 mm in a band round the
  seat and the lid (x 0.17-0.78, y 0.331-0.491), 3 mm in the bowl (x 0.24-0.68, y 0.23-0.39) and along the lid-up
  plate (x 0.17-0.29, y 0.371-0.951), 4.5 mm round the toilet (x 0.15-1.2, y 0-1.6) and 15 mm elsewhere. **107,910
  cells (lid up) and 107,629 (lid down)**, all hexahedra, one region each, maximum non-orthogonality 28.3° and 28.0°,
  checkMesh OK. Each 15 mm slot has at least six cells across. The jet's zone is 1,199 cells and 0.0100 m² (its edges
  are mesh lines). The two meshes follow the same refinement rules but are not point for point the same away from
  the lid.
- **The air** (`pimpleFoam`, OpenFOAM v2512): incompressible, ν 1.5e-5 m²/s, RANS k-ω SST with wall functions
  (`kqRWallFunction`, `omegaWallFunction`, `nutUSpaldingWallFunction`), starting at k 1e-8 m²/s² and ω 1 1/s.
- **The jet** (`constant/fvOptions`, `jetForce`): `vectorSemiImplicitSource`, absolute over the zone, explicit only,
  0.0033693 m⁴/s² at full strength in the 0.01 m deep mesh, a kinematic **0.33693 m³/s² per metre of depth**. The fit
  (lid up, 0-2 s pilots): try 1 at 0.5 gave M = 2.436 m/s, outside 1.8-2.2; try 2, scaled by (2.0/2.436)², gave
  **M = 1.918 m/s** and was accepted. The production lid-up run gives the same M, 1.918 m/s
  (`results/summary.txt`).
- **The spray** (`system/controlDict`, `sprayTransport`): OpenFOAM's `scalarTransport` function object on the solved
  flux, diffusivity ν + ν_t (`alphaD 1`, `alphaDt 1`), `limitedLinear01` for its convection, its source a
  `scalarSemiImplicitSource` in the jet's zone with the same profile, 0.0033898 per second over the zone at full
  strength (0.01/2.95, so the release over the profile's 2.95 s integral is 1 per metre).
- **Numbers**: Euler in time, maxCo 1, maxDeltaT 5 ms (steps from 0.6 ms during the flush to 5 ms late on; 8,912 steps lid up and
  10,065 lid down), two outer and two pressure correctors with
  one non-orthogonal corrector, `linearUpwind` for U and upwind for k and ω, GAMG for the pressure with its reference
  at (1, 1) m; two ranks each, simple decomposition, collated.
- **The monitor** (`template/system/monitor97`, coded, at every 0.05 s write): the spray released so far and in the
  room and their difference (the closure); the share of the released spray outside the toilet (outside the bowl's
  air and the box x 0.26-0.725, y 0.381-0.441, the same region in both runs), above 1.0 m and above 1.5 m; the plume's
  top (the highest cell with spray above 1% of the release spread over the bowl's 0.0438 m², 0.2283 per m²) and its
  farthest reach in front of and behind the seat; the gross one-way flux of air out and in across the rim line and
  each slot's mouth (x 0.26 and x 0.71, y 0.381-0.396), as rates and cumulative; and the highest upward speed on the
  rim line. With the lid down the slots' net flux is zero by construction, so only their gross fluxes mean anything.
  The section (U, p, spray, k) is written as VTK at every write, 501 from t = 0.

## Results

`results/lidUp/history.csv` and `results/lidDown/history.csv` are `scripts/extract_results.py` on the solved runs'
monitors, every 0.05 s from 0 to 25 s, with `out_of_flush` added: the monitor's shares are of the spray released so
far, and `out_of_flush` is the share of the whole flush's spray. `results/summary.csv` and `summary.txt` give both runs
at nine times.

| | 0.5 s | 1 s | 2 s | 3 s | 5 s | 10 s | 20 s | 25 s |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| out of the toilet, lid up, % of the flush | 7.9 | 21.1 | 52.2 | 84.3 | 92.9 | 93.4 | **94.6** | 95.0 |
| out of the toilet, lid down, % of the flush | 0.0002 | 0.26 | 2.5 | 3.7 | 8.3 | 12.7 | **13.8** | 13.9 |
| plume top, lid up, m | 0.63 | 1.01 | 1.21 | 1.42 | 1.76 | 1.87 | 2.02 | 1.97 |
| spray above 1.0 m, lid up, % of the flush | 0 | 0.03 | 7.4 | 42 | 72 | 78 | 57 | 60 |
| air out of the front slot so far, lid down, m² per m | 0.0011 | 0.0027 | 0.0068 | 0.0082 | 0.0115 | 0.0139 | 0.0144 | 0.0144 |

**Lid up.** The jet throws nearly all the spray out of the bowl in the first three seconds, and once the jet stops
at 3.5 s the share outside barely changes (92-95% from 5 s). The plume's top passes 1 m in the first second and is at
1.76 m at 5 s; Crimaldi et al. measured 1.5 m above a lidless toilet within 8 s, and a planar plume in a section keeps
its speed longer than a round one, so it should rise further, and does. The spray then spreads through the upper
room; the share above 1.5 m is 19-30% from 5 s.

**Lid down.** The jet stops under the lid (the plume's top stays at the lid's underside, 0.42 m, for the first
second). The air it pushes up circulates under the lid and the only way out is the gap: by 20 s 0.0144 m² of air per
metre has left through the front slot and about as much has come back in through the back one (0.0134 m²). That
air carries the spray out as a puff at seat height in front of the toilet, which drifts forward across the floor
(see What it cannot). Counting the spray the slots' air carries out on the saved sections gives 11.7% by 20 s,
against the monitor's 13.8% outside; the rest is turbulent diffusion across the line, which an advective count leaves
out. Nothing gets past the lid itself.

**Checks.** The spray's closure (the spray in the room against the spray released) is within 0.063% of the flush in
both runs at every write (0.044% and 0.042% at 20 s). The solver's continuity
errors are about 1e-14 a step. The spray's negative part is under 4e-10 of the release. With the lid down, 173
messages between 24.1 and 25 s bound k at its floor (about 1e-15); no value was negative or growing, and it is all
after the clip's 20 s. There is no mesh-independence study, and nothing is validated against an experiment.

## What the clip shows, and what it does not

The clip shows both sections at real speed from 0 to 20 s, the spray on one log scale as a green glow, with one
rounded number per panel: the share of the spray out of the toilet at 20 s, 95% against 14%. At 0.5 s the lid-up
spray stands 0.26 m out of the bowl while the lid-down room is clear; at 1 s the lid-up column is at about 1 m and a
small puff shows at the front of the lid-down seat. It does not say how far the lid-down puff travels.

## What it cannot

- **No water is solved.** There is no multiphase flow: no water surface that moves, no splash, no siphon, and not
  the air the water's rise and fall pushes out of the bowl. The flush is a fitted upward air jet whose speed matches
  CU Boulder's 2 m/s, which was measured on a commercial flushometer toilet in a public-restroom style, not a
  household one; Li, Wang and Chen's household 2-D CFD (1.5 m/s at 0.6 s, up to 4.8 m/s at 1.8 s) is the comparison,
  not the source. Where the force acts (a central column) and its timing (off by 3.5 s) are our assumptions. A
  household gravity flush is probably no stronger, but nothing here shows it.
- **The spray is a passive scalar** standing for the drops under 5 µm, which follow the air. It has no settling and
  no evaporation, and no surface absorbs it: every wall returns it to the air. So it says nothing about what lands on
  the seat, the floor or the walls, which is what the Arizona study swabbed, and nothing about the large splash
  drops, which fall back into the bowl. Its numbers are shares of the air's load, not doses.
- **It is a 2-D vertical section, one cell deep.** The plume cannot spread sideways, so it rises further than a real
  one would; the ring-shaped gap under a real seat is two slots, and the hinge is left out. **The lid-down puff's
  forward travel along the floor is a 2-D effect and not to be relied on**: it moves as a pair of counter-rotating
  eddies that carries itself along, where in 3-D a vortex ring would spread and slow sooner. The share out, the
  puff's height and its leaving by the front gap are the more robust parts.
- **The gap fluxes are measured, not exact.** The monitor and a separate count on the saved sections differ on the
  air in and out of the closed bowl by 2-3% a write (median) and 4-7% over the run, and with the lid down the slots'
  gross out and in differ by 7% by 20 s (0.0147 against 0.0137 m² per metre) where they should balance. Both counts
  read U interpolated from cells to points across a slot only six cells wide, so this is measurement error; the
  solver's own continuity error is about 1e-14. The spray's closure is the audit that counts, and it closes.
- **One toilet, one seat gap, one mesh.** The seat's 6 mm gap is drawn as a 15 mm slot with the same share of the
  opening; a tighter seat lets less out. The room is closed with no ventilation and nobody in it.
- **`Allrun` has not been run end to end** (below).

## Sources

- J. P. Crimaldi et al., "Commercial toilets emit energetic and rapidly spreading aerosol plumes", *Scientific
  Reports* 12, 20493 (2022), https://doi.org/10.1038/s41598-022-24686-5 (the abstract, read through Europe PMC)
- CU Boulder Today, "CU scientists shine a light on what comes up when you flush", 8 Dec 2022,
  https://www.colorado.edu/today/2022/12/08/cu-scientists-shine-light-what-comes-when-you-flush
- Y.-Y. Li, J.-X. Wang and X. Chen, "Can a toilet promote virus transmission? From a fluid dynamics perspective",
  *Physics of Fluids* 32, 065107 (2020), https://doi.org/10.1063/5.0013318 (its first half read in full; the closing
  advice from a summary of the second half)
- APIC, release of 25 Jan 2024 on Goforth et al., *American Journal of Infection Control* (2024),
  https://doi.org/10.1016/j.ajic.2023.11.020, https://apic.org/?p=1766
- Zhang, Chen and Lai, "Study on the air gap effect when closing toilet lid on droplet and pathogen escaping from
  flushing", *American Journal of Infection Control* (2026), https://doi.org/10.1016/j.ajic.2025.10.002 (the abstract,
  read through Europe PMC)
- "Why you should NEVER leave the toilet lid up", YouTube short a5a2873dhaQ, 1.9M views on 9 Dec 2026
- Stick-on seat bumpers 1/2 in thick: Danco, Walmart and Lowe's listings, by search summary

The pages were read on 9 Dec 2026.

## How the case got here

The two runs were solved on a cloud workspace with OpenFOAM v2512, on two ranks each side by side on four physical
cores, from rest to 25 s straight through: 2.38 h of solver time with the lid up and 2.04 h with it down. Before them,
two lid-up pilots (0-2 s) fitted the force, and a lid-down pilot with the accepted force checked the first second.
A 100-step timing of the accepted pilot (0.76 s a step on two ranks, the monitor under 3% of it) projected 5.2 h a
run, so the 25 s window and the mesh were kept. The two meshes were first given small wall patches as pressure
references for the sealed pocket; those were merged back into `walls` when the pocket's cells were taken out.

**From the study to this folder.** `scripts/make_mesh.py` is the study's mesh builder, its geometry, its checks and
its mesh sizes unchanged; it writes `mesh.msh`, and `Allrun` runs gmshToFoam, sets the patch types and takes the
pocket out (the study took out a region set; here `system/roomSetDict` keeps the cells connected to the middle of the
room). `scripts/make_case.py` is the study's case writer: `template/` holds the files it wrote from fixed text, as the
solved runs have them, and the coded monitor; the script writes the force, the spray's source, `controlDict`, the
section and 0/. `scripts/extract_results.py` is new. The study also ran a driver that fitted the force and watched the
runs' cost; it is not here, and `Allrun` runs plain `mpirun`.

**Checked from this folder** on 9 Dec 2026, without running the solver (the utilities pinned to four spare cores):
`scripts/make_case.py` writes the solved runs' `controlDict`, `clip`, `fvSchemes`, `fvSolution`, `decomposeParDict`,
`topoSetDict`, `fvOptions`, `transportProperties` and `turbulenceProperties` byte for byte for both runs, and the
lid-down run's `0/U`, `0/k` and `0/nut` byte for byte (the three fetched from the study; `p`, `omega` and `spray`,
written by the same lines, were not compared). `./Allrun --setup-only` ran for both runs with gmsh 4.15.2: the meshes
have the solved runs' cell counts (107,910 and 107,629), patches and face counts, jet zone (1,199 cells) and
decomposition, and the t = 0 sections' 108,649 and 108,429 nodes match the solved runs' in order to within 2.4e-7 m,
the sections' single precision. checkMesh's geometric figures differ from the solved runs' in the eighth or ninth
digit, from the gmsh build. The meshes' own files were not compared byte for byte; they are not in our copy of the
study. **`Allrun` has not been run end to end**: the solve, the monitor's first compilation and
`extract_results.py` on a fresh run are untested here. A rebuilt run should agree with these results closely but, in
a turbulent flow, not to the last digit.

## Running it

You need [OpenFOAM](https://www.openfoam.com) v2512 or near it with MPI, and Python 3 with gmsh (`pip install gmsh`),
NumPy and matplotlib.

    cd cases/toiletLidFlush
    ./Allrun lidUp       # [nProcs]: 2 by default
    ./Allrun lidDown
    python3 scripts/extract_results.py runs results

`./Allrun --setup-only <run>` stops before the solve; `./Allclean` removes the runs. Each run writes the full fields
every 0.05 s (501 writes, about 4.5 GB per run; set `purgeWrite` in `scripts/make_case.py` to keep fewer)
and about 2 GB of VTK sections. `results/` holds tables only; no fields, meshes, sections or logs.
