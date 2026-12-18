# An island range hood against a downdraft vent in the hob, the same air flow, frying on the front zone

Someone fries on the front zone of a hob in a kitchen island. Over the hob hangs a canopy hood, or there is no hood
and a vent in the middle of the hob pulls the air down. Opinion is split. "Never Buy a Downdraft Vent" (Yale
Appliance) and "These downdraft models have to work against the laws of physics" (Consumer NZ, which found they
"struggled on the low settings, especially with the pans at the front"); against that, the same Consumer NZ test at
full power: "it's a different story, with near perfect extraction scores". Berkeley Lab measured both kinds, though
not side by side and not this downdraft (below).

This case puts **one kitchen, one pan and one frying twice, with the same 548.3 m³/h (323 cfm) drawn either by an
open-bottomed island canopy hood or by a flush vent in the middle of the hob**, and follows the smoke (PM2.5, as a
passive tracer) to the standing cook's face and into the room over the first two minutes from still air. It is
3-D: the vent is 26 cm from the pan's centre, beside it and not under it, and a small inlet's pull falls with the
square of the distance, which a 2-D section (where the vent would be a slot) would overstate.

    ./Allrun hood        # the canopy hood, 0.75 m above the worktop
    ./Allrun downdraft   # no hood; the vent in the hob

**The result. With the downdraft vent the cook's breathing zone stays clean; with the hood a little smoke reaches
it.** The mean PM2.5 over the cook's breathing zone (EN 1540's half ball of 0.3 m in front of the face) is **0
µg/m³ throughout with the downdraft** (below 1.4e-10 at every step); **with the hood it rises and falls between 0
and 25 µg/m³ and is 15.0 at 120 s** (25.3 at its highest, at 40.6 s), as the edge of the plume now and then
spills over the canopy's front lip. **Both take nearly all the smoke**: of the 3.0 mg released in two minutes,
**98.5% has gone into the hood and 99.8% into the vent** (counting the smoke inside the vent's shaft below the
hob). This holds at the hob's highest fan setting in normal use, which is the flow chosen for both. Read [What it
cannot](#what-it-cannot) before any number here: the heat is a fixed 725 W put into a thin layer over the pan, the
cook is a still, unheated block, the hood's spill was not checked on a finer grid, there is one mesh, and `Allrun`
has not been run end to end.

## The kitchen

x runs along the island (left to right for the cook), y from the cook across the hob, z up from the floor; metres.
The hob's centre is at x = y = 0, the worktop at z = 0.90. `scripts/design.py` writes every number below into
`scripts/design.json`, before the solve.

| | | from |
|---|---|---|
| the room | 4.6 x 4.5 m and 2.4 m high (x -2.3 to 2.3, y -1.9 to 2.6), 47.4 m³ of air with the hood, 47.5 with the vent. Walls, floor and ceiling held at 20 °C; the air starts still at 20 °C | Berkeley Lab's island test kitchen ("4.5 m by 4.6 m (with a ceiling height of 2.4 m)") |
| the island | 2.4 x 0.95 m (x -1.2 to 1.2, y -0.325 to 0.625), its top at 0.90 m, solid | ours |
| **the hob and the vent** | BORA's Pure: 760 x 515 mm of glass with a 175 mm round inlet at its centre; the front zones 222 mm to the side of it and 117.5 mm nearer the cook. **The inlet is meshed as a 0.15 m square** (0.0225 m², 6% under the round inlet's area) **with a shaft 0.168 m deep below it** (to z 0.732247, the grid line nearest 0.17 m down; the real unit is 199 mm deep), drawn at its floor (patch `extract`, 36 faces). The shaft holds the grease filter as a resistance. In `hood` the inlet is solid worktop | BORA Pure operating and installation instructions 003292-10005 (Fig. 3.7; section 12.1) |
| **the pan** | 26 cm across and 5 cm tall (z 0.90-0.95), centred on the front left zone at (-0.225, -0.125), solid; its rim is 4.0 cm from the inlet's rim (2.5 cm on this mesh, where the pan is stair-stepped and the inlet square). On the mesh its footprint is 0.0550 m² against 0.0531 for a round pan | the zone's place from BORA; the pan ours |
| **the hood** (`hood` only) | an open-bottomed canopy 0.90 x 0.60 x 0.15 m (x -0.45 to 0.45, y -0.30 to 0.30, z 1.65-1.80) with 2.5 cm walls, **its underside 0.75 m above the worktop**, and a 0.30 x 0.30 m solid chimney to the ceiling. It draws through its whole inner top, 0.85 x 0.55 m (patch `extract` at z 1.775, 748 faces), behind a grease filter 5 cm deep across it (z 1.725-1.775) | the height: "a typical installation height" (Clark et al., LBNL 2018: 76 cm); the sizes ours |
| **the air flow** | **548.3 m³/h, 0.15231 m³/s, 323 cfm, in both**: a uniform velocity normal to `extract` (6.769 m/s down the vent's shaft, 0.326 m/s up through the hood's filter), ramped linearly from 0 over the first second, with fixedFluxPressure on p_rgh there. The kitchen changes its air every 5.2 minutes | BORA Pure: "maximum air flow during normal operation" 548.3 m³/h (179.1 minimum, 622 on the power setting); for an island hood an ordinary setting |
| the grease filters | Darcy-Forchheimer resistances, f = 60 1/m over the vent's shaft (cellZone `filter`, 144 cells) and f = 200 1/m over the hood's filter layer (1,496 cells), no Darcy term. With the flow fixed they set no flow; they keep the openings' velocity even (below) | the values ours |
| make-up air | a low opening in the wall opposite the cook (y = 2.6, x -0.9 to 0.9, z 0-0.2, patch `makeup`, 0.36 m², about 0.42 m/s) at the still 20 °C air's barometric pressure (prghTotalPressure, p0 face by face), air entering at 20 °C with no smoke | ours |
| **the cooking** | **725 W of heat and 1.5 mg/min of PM2.5 into the air of the 25 mm layer just above the pan** (cellZone `panSource`, 88 cells, z 0.95-0.975, 1.375 L), both full from t = 0 | the heat: Berkeley Lab's 930 W less the 205 W a 200 °C pan (emissivity 0.9, ours) radiates from its top and sides; the smoke: the mean of 160 frying tests (Hu, Singer and Logue, LBNL 2012) |
| **the cook** | a solid block, **drawn, not solved**: a torso 0.45 x 0.25 m to 1.45 m high (x -0.45 to 0, y -0.675 to -0.425), 10 cm from the worktop's edge in front of the pan, and a head 0.15 x 0.20 x 0.25 m on it (to 1.70 m). Still, unheated, not breathing. The clip draws a person over it | ours |
| **the breathing zone** | EN 1540's half ball of 0.30 m radius in front of the face, centred at (-0.225, -0.55, 1.575) on the line between the ears, the half with y > -0.55, less the head, the torso and the hood's outer box: **2,790 cells, 0.0448 m³**, the same cells in both runs | EN 1540:1998, term 3.8 |

**The number** is the breathing zone's mean PM2.5, ρ times the tracer times 2.5e7 in µg/m³, averaged over the
zone's volume every time step by the monitor. The tracer is released at 1e-6 kg/s and stands for 1.5 mg/min of
PM2.5, so the scale is linear and both kitchens scale alike.

## The model

- **The mesh** (`scripts/make_mesh.py`, written straight as polyMesh, no blockMesh): one tensor grid of 78 x 82 x 61
  hexahedra, 2.5 cm in the block x -0.45 to 0.45, y -0.675 to 0.35, z 0.90-1.80 (the hob, the pan, the cook's face,
  the hood), growing by at most 1.25 to 10 cm (5 cm above the hood), the solids' cells taken out: **357,888 cells
  (hood) and 361,348 (downdraft)**, the 144 extra being the shaft. checkMesh -allGeometry -allTopology: "Mesh OK",
  non-orthogonality 0, aspect ratio at most 4.09.
- **The air** (`buoyantPimpleFoam`, OpenFOAM v2512): a perfect gas (molar mass 28.96, cp 1005, μ 1.85e-5, Pr 0.71),
  sensible enthalpy, RANS k-ω SST with `buoyancyTurbSource`, wall functions, no-slip walls. The room's walls are held
  at 20 °C; the solids (island, pan, cook, hood) are adiabatic. Euler in time, adjustable step at **maxCo 3**,
  maxDeltaT 0.05 s, three outer and two pressure correctors, limitedLinearV for U, upwind for h, k, ω and the smoke.
  The air starts still with p from the barometric formula at 20 °C (the study's own p(z), 1e5 Pa at the floor).
  `hood` on one rank; `downdraft` on three (scotch, collated).
- **The smoke** is a passive tracer carried by the coded function object `kitchenSmokeMonitor` in
  `system/functions`, which solves ρ∂s/∂t + ∇·(φ s) - ∇·(D ∇s) = source every step on the solver's own mass flux,
  with D = μ/0.71 + ρ ν_t/0.85, upwind, and clips s to 0-1 (the clipping is summed and reported; it stayed 0). It
  leaves only through `extract`; nothing deposits.
- **The monitor** (the same function object) writes, every step, to `postProcessing/monitors.csv`: the breathing
  zone's mean and its highest cell, the smoke in the room's air, inside the canopy (below its filter top) and inside
  the vent's shaft in mg, the mean under the ceiling and at a far head, the tracer released, extracted and stored and
  the budget's closure, the gross volume and mass flows in and out of every patch, the sensible heat budget, the
  largest speed and where it is, and T's and the smoke's extremes. At each write it also logs the cells over the vent
  and in its shaft (and stops the run if any of the 180 moves up at more than one write after 1.5 s), the hood's
  underside, the ten highest-Courant cells, and the smoke summed through the kitchen along x, y and z (the clip's
  colour) and, each whole second, the 3-D smoke. The section planes (`clipPlanes`: x = -0.2125 through the pan,
  x = 0.0125 through the vent, y = -0.1125 across the pan; smoke, T, U, ρ; VTK, one polygon per cell) are written
  every 0.2 s and gzipped by the `zipPlanes` hook; the volume fields only at 60 and 120 s.

## Results

`results/<run>/history.csv` and `results/summary.csv`/`summary.txt` are `scripts/extract_results.py` on the solved
runs' monitors: every 0.2 s from 0 to 120 s (the solver's writes and the clip's 601 frames), the breathing zone's
mean and its highest cell, the smoke in the room, canopy and shaft, the share taken, the budget's closure, the flows,
the largest speed and T's extremes.

| PM2.5 in the cook's breathing zone, µg/m³ | 10 s | 20 s | 30 s | 40 s | 60 s | 90 s | 100 s | 110 s | **120 s** | highest |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| hood | 2.4 | 0.01 | 2.1 | 25.0 | 1.9 | 3.0 | 10.5 | 17.0 | **15.0** | 25.3 (40.6 s) |
| downdraft | 3e-34 | 1e-20 | 6e-11 | 4e-11 | 1e-11 | 7e-12 | 7e-12 | 4e-12 | **9e-11** | 1.4e-10 |

| smoke, of what has been released | 30 s | 60 s | 90 s | **120 s** |
|---|---:|---:|---:|---:|
| taken by the hood | 94.6% | 97.1% | 97.9% | **98.5%** |
| taken by the vent (out, and in its shaft) | 99.2% | 99.5% | 99.7% | **99.8%** |

| at 120 s | hood | downdraft |
|---|---:|---:|
| released | 3.000 mg | 3.000 mg |
| in the kitchen's air | 0.037 mg | 0.0071 mg |
| inside the canopy / the shaft | 0.0083 mg | 0.00061 mg |
| the smoke budget's closure, of released | -0.0034% | 0.0010% |
| extracted / make-up air in | 0.15231 / 0.15021 m³/s | 0.15231 / 0.14982 m³/s |
| the hottest cell, 0-120 s | 590 K | 671 K |
| the largest speed, 0-120 s | 1.62 m/s (over the pan, 7.7 s) | 7.58 m/s (in the shaft, 1.0 s) |

The breathing-zone mean first exceeds 1 µg/m³ at 1.65 s with the hood,
and never with the downdraft. The hood's line is not smooth: the plume's edge spills over the canopy's front lip in puffs
(around 40 s, and again from about 90 s), and the single highest breathing-zone cell reaches 710 µg/m³. The make-up
flow is a little under the extracted flow because the air leaving is warmer and thinner than the air coming in.

**Is it believable?** The checks close: the extracted flow is the imposed 0.15231 m³/s, nothing flows back in
through either extract at any step and nothing out through the make-up opening after its first three steps (0.02 s), the smoke budget closes to
0.0034% (hood) and 0.0010% (downdraft) at 120 s, and the simple sensible heat budget to 0.4% and 0.7% (it leaves out
pressure work and kinetic energy). The coldest air is 0.03 K below the supply air. All 180 cells of the vent and its
shaft move down at every write from 1.5 s; at the hood's underside at most 7 of its 748 cells move down at any
write, at most 0.21 m/s.

The vent's near-zero contradicted the hand estimate written before the solve (the vent's pull 20 cm above the pan,
0.19 m/s, against a plume already rising at 1.2 m/s, so the vent should miss what rises on the pan's far side).
In the solve the plume does not form: the hot smoke slides off the pan towards the vent in a layer about one cell
thick. Because that layer is one 2.5 cm cell, the first seconds of `downdraft` were solved again locally after the
study (the study's mesh and case scripts, 17 Dec 2026, not in this folder), with the cells round the pan and the
vent halved to 1.25 cm (826,416 cells) and with limitedLinear for upwind on h and the smoke:

| smoke taken by the vent | 1 s | 1.5 s | 2 s | 2.5 s |
|---|---:|---:|---:|---:|
| the solved run, 2.5 cm | 56.1% | 79.1% | 84.9% | 88.0% |
| 2.5 cm, limitedLinear | 58.2% | 79.9% | 85.9% | 88.7% |
| 1.25 cm | 55.6% | 80.4% | 85.5% | 88.3% |
| 1.25 cm, limitedLinear | 56.3% | 81.2% | 86.0% | not reached |

In all four the smoke left in the room stops growing once the fan is at full flow, at 6.4-6.9 µg, about a quarter
of a second's release, most of it the layer on the pan itself. The finer grid takes slightly more, not less. These
tests cover only the first 2-5 s, and only the vent.

The published measurements frame the result without confirming it. Consumer NZ found such hobs gave "near perfect
extraction scores" at full power and poor ones on low settings with pans at the front; the case is at the hob's
highest normal setting. Berkeley Lab's downdraft (Clark, Walker and Rojas 2018) caught only about 8-10% from the
front burner at 605 W near this flow, but it stands up behind the burners, a different device from a flush inlet
4 cm from the pan. For island hoods near this flow Berkeley Lab measured about 70-100% capture depending on the
pan, at about 1000 W, so a real hood may leak more than this one, which would widen the gap.

## What the clip shows, and what it does not

The clip shows the two kitchens side by side, each from the side, floor to ceiling, cropped to the 1.46 m round the
cook, the hob and the hood, from rest over 0-120 s as one uncut timelapse of the solver's writes (601 frames 0.2 s
apart, 30 fps, 20 s, six times real speed). The colour is the smoke summed through the kitchen's width (the vent is
22 cm out of the pan's plane, so one cut would lose the smoke drawn into it), on one scale for both, following the
square root of the sum so that the thin spill shows beside the plume; the moving parcels follow the cuts through the
pan and through the vent. Each kitchen's number is the breathing zone's mean in whole µg/m³ ("at the face"). The
window 0-120 s is the longest that a rule written before the solve allows (the end W, from 30 s in 5 s steps, at
which some run's 5 s mean moves by at least 10% of the axis between 0.75 W and W). **The person's arm, the pan's
handle, the cabinet doors and the duct below the vent are drawn**; the cook's body and head are the solid block
above.

## What it cannot

- **It holds at the hob's highest normal fan setting.** Both draw 548.3 m³/h, BORA Pure's maximum in normal use. At a
  lower setting the vent's pull falls while the plume does not, and Consumer NZ found such hobs poor on low with
  pans at the front; this solve says nothing about that.
- **One pan place, one heat and one flow.** A back zone or a gentler heat would favour the downdraft, a tall pot the
  hood.
- **The heat is a fixed 725 W put into the 25 mm of air over the pan**, not a pan at a set temperature: that layer
  reaches 590 K (hood) and 671 K (downdraft), hotter than a 200 °C pan. 725 W is Berkeley Lab's test condition less
  radiation, at the strong end for frying (where part of the heat goes into steam and food); a stronger plume favours
  the hood. No steam, grease or food is modelled, the pan and solids take no heat, and radiation is not solved.
- **The hood's spill was not tested on a finer grid.** Its 15 µg/m³ at 120 s and the 0-25 range come from puffs that
  begin tens of seconds in, at the edge of a plume on 2.5 cm cells under an averaged (URANS) turbulence model that
  smooths a plume's flicker; they are less certain than the vent's zero. The finer-grid test above covers only the
  vent's first seconds.
- **One mesh**, plus that vent-only test. The pan is stair-stepped and the inlet square (the rim-to-rim gap 2.5 cm
  against 4.0 cm for the real round parts), which may matter for the vent's near-field capture. The time-step test
  (below) compared only the downdraft's capture over 2.5 s. Nothing is validated against an experiment of this
  geometry.
- **The person is drawn, not solved.** The cook is a still, unheated, non-breathing block; moving about and body
  warmth both disturb smoke near a face. The breathing zone is air in front of the block.
- **Ducted out.** Both extract to outside; many hob extractors return filtered air to the room. The grease filters
  are resistances of our choosing, the fan's curve is not modelled (the flow is imposed), and the hood's and island's
  sizes are ours.
- **Only two minutes from still, clean air.** The room's smoke is still building at 120 s.
- **`Allrun` has not been run end to end** (below).

## Sources

- The two camps: Yale Appliance, "Never Buy a Downdraft Vent (And What to Do Instead)" (YouTube); Consumer NZ, "What's
  a downdraft kitchen extractor and is it worth the extra cost?" (12 June 2025: "struggled on the low settings,
  especially with the pans at the front"; at full power "near perfect extraction scores"); Which?, "How we test
  venting hobs" (11 Nov 2026)
- The hob: BORA Pure (PURA), operating and installation instructions 003292-10005: Fig. 3.7 (glass 760 x 515 mm, a
  175 mm inlet at the centre, the front zones' places) and section 12.1 (air flow 179.1 minimum, 548.3 maximum in
  normal operation, 622 m³/h on the power setting)
- Downdraft capture: Clark, Walker and Rojas, "Measured pollutant removal performance of range-integrated downdraft
  exhaust kitchen ventilation device", LBNL 2018 (a Broan DD0136SS standing behind the burners; front burner about
  70% at 330 W and 8-10% at 605 W near 320 cfm; "Discrepancies as great as 55%"; 76 cm as a typical hood height)
- Island hood capture and the test kitchen: Walker et al., LBNL, "island kitchen range hoods" (about 70%, 95% and
  100% near 152 L/s for the dry standard emitter, a pan and a pot of water, at about 1000 W; the kitchen "4.5 m by
  4.6 m (with a ceiling height of 2.4 m)"; the standard emitter's 199 °C surface at 950 W)
- The smoke: Hu, Singer and Logue, LBNL 2012 (1.5 mg/min of PM2.5, the mean of 160 frying tests)
- The breathing zone: EN 1540:1998, term 3.8
- The island's and hood's sizes, the cook's build and place, the pan's emissivity (0.9), the make-up opening, the
  filters' resistances and the 20 °C are chosen, not sourced

## How the case got here

The runs were solved on a cloud workspace with OpenFOAM v2512 on 17 December 2026, in one study, `hood` on one rank
and `downdraft` on three, side by side, from rest to 120 s: 3.1 h and 6.5 h of wall time (92 and 194 wall-seconds
per second of flow).

- **The vent's first outlet.** In the first time-step tests the vent was a flush opening with a fixed outflow at the
  glass (flowRateOutletVelocity, then a uniform velocity): air shot up over the middle of a vent that only sucks, 12.9
  m/s upward against 6.8 m/s drawn down, and the tests were stopped at 1.5 s. Solved alone locally on the same grid
  lines, the jet appeared with both outlet conditions, both schemes, with and without heat and turbulence model, and
  went away with a resistance ahead of the outlet: in that local solve the vent with its shaft and filter drew
  4.3-6.6 m/s into all 36 faces, none reversed, the fastest air 7.4 m/s, and a filter across the canopy's whole top
  stopped the reversal that a 0.60 x 0.40 m patch in its top had shown on 12-24 of 384 faces. The second design gave
  the vent its 17 cm shaft with the grease filter in it and the hood its whole-canopy filter. No
  production run had started and no result was used; the window rule was unchanged.
- **The time-step test** ran `downdraft` to 2.5 s at maxCo 3 with three outer correctors and at maxCo 1 with two:
  80.86 / 86.03 / 88.93% of the smoke taken at 1.5 / 2 / 2.5 s against 80.66 / 86.07 / 88.97%, at most 0.20 points
  apart (the limit was 3, the smallest scatter Berkeley Lab reports for its own capture measurements), so the runs
  used maxCo 3. The test covers only the first 2.5 s, before any smoke reaches the face.
- **The solve** ran in one go, with no restart. The hood run's k was bounded twice in its first 0.32 s and not again.
- **The first session errored in its export, not in the solve.** Both runs had reached 120 s and the downdraft's 60
  and 120 s fields were reconstructed when the analysis script failed writing JSON (a NumPy boolean it could not
  serialise), after the 3-D smoke had been saved. The session fixed the serialiser and ran the analysis again, then
  stopped on an error of its own (about 21:00 UTC) before its export was finished. A second session, on the same
  files, finished the analysis and the export only, with no re-solve.
- **The clip's window and number** were fixed before the solve; the number comes from the every-step monitor. The
  result stands as solved; nothing was tuned.

**From the study to this folder.** `scripts/make_mesh.py` is the study's mesh script (its second design) without
the pictures it drew. `scripts/make_case.py` is the study's case script followed by the part of its second-design
script that changed the runs. `template/system/functions` and `clipPlanes` are the solved runs' files as they are
(the coded smoke transport and monitor, the cuts and their gzip hook). `scripts/design.py` is the study's design
script without its drawing (its output renamed `design.json`, its reference to the sources reworded); it regenerates
`scripts/design.json` byte for byte. `scripts/extract_results.py` is new. The study's drivers (the tests, the cost
cap and its projections, the upward-flow stop, the export) are not here.

**Checked from this folder** on 18 Dec 2026, without running the solver:

- `scripts/make_mesh.py` writes both solved runs' `boundary` and the study's `mesh_metrics.json` byte for byte; the
  solved runs' `points`, `faces`, `owner`, `neighbour` and `cellZones` were not downloaded, so they could not be
  compared.
- `./Allrun --setup-only hood` and `downdraft` ran (in a scratch copy, on OpenFOAM v2512): checkMesh's report from
  "Create mesh" on is identical to each solved run's (357,888 and 361,348 cells, "Mesh OK"). `make_case.py` writes
  every file of both runs' `0/` (U, T, p, p_rgh, rho, smoke, k, omega, nut, alphat), `constant/` (fvOptions, g,
  thermophysicalProperties, turbulenceProperties) and `system/` (controlDict, functions, clipPlanes, fvSchemes,
  fvSolution, decomposeParDict) byte for byte against the solved runs'. **The t = 0 section (the three cuts) is
  byte-identical to the study's** for both runs, after gunzip. decomposePar splits `downdraft` 120,719 / 119,312 /
  121,317 cells over three ranks; the study's split was not downloaded, so it is not compared.
- The coded monitor (`kitchenSmokeMonitor`) and the gzip hook compiled and linked on v2512 (through postProcess,
  which then stops at the monitor's first lookup of ρ).
- `scripts/extract_results.py` on the study's monitors wrote `results/`. **It reproduces the clip's numbers**, 15.0
  against 0 µg/m³ at 120 s with the hood's line between 0 and 25.3, and the 98.5% and 99.8% taken; its 0.2 s series
  matches the study's own series and the clip's chart series exactly (a difference of 0 at all 601 times) and the
  study's share taken to 4e-14 points. The study separately recomputed the breathing zone from its saved 3-D smoke
  at 121 whole seconds and found the monitor within 7e-8 µg/m³.

**`Allrun` has not been run end to end**: the solve, the monitor over a solve and `extract_results.py` on a fresh run
are untested here. A rerun on the same cells should agree closely with these results but, in a buoyant turbulent
flow started from rest, not to the last digit; the hood's puffs in particular may fall at different moments.

## Running it

You need [OpenFOAM](https://www.openfoam.com) v2512 or near it with MPI, and Python 3 with NumPy.

    cd cases/hoodVsDowndraft
    ./Allrun hood
    ./Allrun downdraft
    python3 scripts/extract_results.py runs results

`./Allrun --setup-only <run>` stops before the solve; `./Allclean` removes the runs; a second argument sets the
ranks (default 1 for `hood` and 3 for `downdraft`, as solved). On the study's machine `hood` took 3.1 h on one core and
`downdraft` 6.5 h on three: the vent's 6.8 m/s in 2.5 cm cells holds its step near 7 ms. Each run writes its three
cuts at 601 times (gzipped), the smoke summed along each axis every 0.2 s and the 3-D smoke every second (about
0.4 GB a run in `postProcessing/raw`), per-write cell logs of up to 50 MB, a solver log of 10-65 MB and the volume
fields at 60 and 120 s. A file `END_TIME` in the run holding a smaller end time stops the run there (the study's
cost cap used it; it was not needed). `results/` holds tables only; no fields, meshes, sections or logs.
