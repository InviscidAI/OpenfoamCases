# An infrared panel against a convector heater, the same 1000 W, in the same cold living room

Someone sits down in the middle of a chilly living room and switches on the heater on the wall under the window. In
one room it is an ordinary panel convector, a steel box that draws air in at its base and sends it out warm at the
top; in the other a flat infrared panel. Both take 1000 W. Which makes the person feel warm sooner? The panel makers
say "Radiant heat warms objects and surfaces without heating the air in between" (Herschel); the convector camp that
"Convector heaters can warm a space pretty quickly" (Homebuilding); Consumer NZ calls infrared panels "best for
providing quick heat to people in a room" and says a convector's "warmer air would pool above the heater".

This case puts **one room, one seated person and one 1000 W heater under the window, either a Dimplex PLX100E panel
convector or a Herschel XLS1100W infrared panel**, and follows what the person feels, the operative temperature
(ASHRAE 55: the mean of the air and the mean radiant temperature), over the first 15 minutes from 16 °C with 0 °C
outdoors. It is a 2-D vertical section through the window, the heater and the person, with radiation solved (fvDOM)
and walls, floor and ceiling that store heat.

    ./Allrun convector   # the panel convector under the window
    ./Allrun panel       # the infrared panel under the window

**The result. The panel's person starts warmer, and the convector's overtakes after about eight minutes.** The
seated operative temperature is **16.17 °C (convector) against 17.12 °C (panel) at the start**, 17.25 against 17.55
at 300 s, **18.25 against 18.08 at 600 s and 18.84 against 18.47 at 900 s**; the convector first overtakes at
466.7 s and stays ahead. The panel warms the person by radiation from the first instant (its mean radiant
temperature at the seat is 18.2 °C at t = 0, the air 16.0 °C); the convector warms the air, which reaches 20.5 °C at
the seat by 900 s against 17.8 °C by the panel. Read [What it cannot](#what-it-cannot) before any number here: **the
2-D section favours the panel by about 0.27 K at the seat** (without it the convector overtakes after about five
minutes, not eight), this is the first quarter hour only, the person is drawn and not solved, there is one mesh, and
`Allrun` has not been run end to end.

## The room

x runs from the outside wall's inner face into the room, y up from the floor; metres, per metre of the room's
width. `scripts/design.py` writes every number below into `scripts/design.json`, before the solve.

| | | from |
|---|---|---|
| the room | 4.8 m deep and 2.4 m high in the section, 3.6 m wide (17.3 m²), closed, no air coming in. The air starts at rest at 16 °C (289.15 K); outdoors is 0 °C | ours; 16 °C is a night setback below the 18 °C the UK calls a cold home |
| the window | glass from a 0.95 m sill to 2.10 m, U 2.8 W/m²K: a film of 4.403 W/m²K to 0 °C behind the solver's own inside film, emissivity 0.837 | ours |
| the outside wall | above and below the window: a 50 mm plaster layer (24 layers) that stores heat behind a radiating face, no loss through its back; its face starts at 11.74 °C, what a U of 2.05 W/m²K (225 mm solid brick) gives with the room at 16 °C | ours |
| the floor, ceiling and inner wall | 19 mm of wood, 12.7 mm of gypsum and 50 mm of plaster, each storing heat behind its face (24 layers), no loss through the back; emissivity 0.9 | ours |
| **the convector** (`convector` only) | **Dimplex PLX100E**: 1.00 kW, 430 mm high and 108 mm deep, hung 150 mm above the floor (Dimplex's minimum). In the section a casing x 0-0.108, y 0.15-0.58: air enters through the open base, rises in a 9.8 cm channel behind a 10 mm front sheet, passes the element (y 0.20-0.30, a porous zone, cellZone `element`, 80 cells) and leaves through the grille at the top front (y 0.53-0.57) under a closed lid. **The element gives 222.2 W/m to the channel's air and the front sheet's room face 55.6 W/m** (a fifth), so the casing is warm and radiates | Dimplex PLX100E datasheet and instructions; the split and the element's resistance ours |
| **the panel** (`panel` only) | **Herschel Select XLS1100W**, landscape: an aluminium face 600 mm high, 16 mm thick, 50 mm proud of the wall. In the section x 0-0.05, y 0.20-0.80. **Its face carries 277.8 W/m** (463 W/m²) into a 16 mm aluminium layer (8 layers) with the panel's own heat capacity, emissivity 0.95; its edges and back give nothing. It runs at 91% of its 1100 W rating (there is no 1000 W model) | Herschel datasheet; the emissivity ours |
| **the power** | **1000 W over the room's 3.6 m width, 277.78 W per metre**, full from t = 0, in both | ours |
| **the starts** | both heaters start at their running state. The convector's channel air (x 0-0.098, y 0.20-0.57, 370 cells) at 312.91 K and its front face at 305.67 K, the means over 50-60 s of a 60 s solve of the convector alone; the panel's face and layers at 334.53 K (61.4 °C), the steady face temperature of design.json (332.63 K) corrected once from a 30 s test in which the layer still took 11.7 W/m. The radiation is converged for these starting surfaces before t = 0 | the study's seed run and test (`scripts/make_case.py`) |
| **the person** | seated in the middle of the room, 2.4 m from the outside wall, **drawn, not meshed**. Three boxes x 2.3-2.5, 0.1 m tall, centred on y = 0.1, 0.6 and 1.1 m | ISO 7726 and ASHRAE 55's seated heights |

**The number** is the seated person's operative temperature N: in each box, the volume mean of the air temperature
T and of the mean radiant temperature (G / 4σ)^¼ formed cell by cell from the solver's incident radiation G; each
box's operative temperature is the mean of the two, and N weights the boxes 1:2:1 (ISO 7726, class S).

## The model

- **The mesh** (`scripts/make_mesh.py`, written straight as polyMesh, no blockMesh): one rectilinear grid whose
  lines follow every edge of both heaters, about 1 cm at the heaters, the glass and the floor and 2.5 cm in the
  middle of the room, one cell deep (empty front and back), the heater's solid cells taken out and the other
  heater's left as air: **43,103 cells (convector) and 42,852 (panel)**. checkMesh -allGeometry -allTopology: "Mesh
  OK", non-orthogonality 0, aspect ratio at most 2.80.
- **The air** (`buoyantPimpleFoam`, OpenFOAM v2512): a perfect gas (molar mass 28.96, cp 1005, μ 1.82e-5),
  sensible enthalpy, RANS k-ω SST with `buoyancyTurbSource`, wall functions, no-slip walls, gravity down y. Euler
  in time, adjustable step at maxCo 1, maxDeltaT 0.25 s, two outer and two pressure correctors. The air starts still
  with the hydrostatic pressure (integrated through the convector's warm channel, from the room's middle height).
  Two ranks each (scotch, collated).
- **Radiation** by fvDOM: transparent air, grey diffuse surfaces, 32 directions in the plane (nPhi 8, nTheta 0),
  solved every 10 steps.
- **The walls** are `radLayerWall` (`src/radLayerWall105`, compiled by `Allrun` into `libradLayerWall105.so`), the
  storing radiative wall condition of an earlier 2-D room: each face takes the convection and the radiation it
  exchanges, and conducts into a stack of layers with an adiabatic back; the glass instead loses through a film to 0
  °C; the panel's face and the convector's front sheet take their heat as a flux.
- **The monitor** (the coded function object `monitor105` in `system/controlDict`) writes, every step, to
  `postProcessing/monitor105/monitor.csv`: the seat's three boxes (volume, air and mean radiant temperature), the
  room's volume, mass, internal, kinetic and potential energy, four height bands, the convector's channel and grille,
  and for each wall its convection, radiation, stored heat and (the glass) loss to outdoors, and T's extremes. The
  section (T, U, G) and the walls (T, qr) are written every 0.5 s as VTK surfaces, the volume fields every 60 s.

## Results

`results/<run>/history.csv` and `results/summary.csv`/`summary.txt` are `scripts/extract_results.py` on the solved
runs' monitors and t = 0 sections: every 1.5 s from 0 to 900 s (the clip's 601 frames), N, its 5 s running mean, the
seat's air and mean radiant temperature, the room's mean air temperature and T's extremes.

| the seated person's operative temperature, °C (°F) | 0 s | 300 s | 600 s | **900 s** |
|---|---:|---:|---:|---:|
| convector | 16.17 (61.1) | 17.25 (63.1) | 18.25 (64.9) | **18.84 (65.9)** |
| infrared panel | 17.12 (62.8) | 17.55 (63.6) | 18.08 (64.5) | **18.47 (65.2)** |

| at the seat, °C, air / mean radiant | 0 s | 300 s | 600 s | 900 s |
|---|---:|---:|---:|---:|
| convector | 16.00 / 16.35 | 17.94 / 16.56 | 19.64 / 16.87 | 20.53 / 17.14 |
| infrared panel | 16.00 / 18.24 | 16.53 / 18.58 | 17.30 / 18.86 | 17.83 / 19.10 |

The convector first overtakes at 466.7 s (the 0.5 s series first shows it ahead at 466.5 s) and does not fall
behind again. At 900 s the room's air averages 21.5 °C with the convector against 18.4 °C with the panel: the
convector heats the air, which pools under the ceiling (22.4 °C above 2 m), while the panel puts more of its heat
into the floor and walls (over the 900 s, 167 kJ of the 250 kJ per metre ends up stored in the walls and the
heater, against 131 kJ).

**Is it believable?** The heat closes: from 30 s to 900 s, of the 241.7 kJ per metre put in, the change in the
air's internal, kinetic and potential energy, the heat stored in the walls and heaters and the glass's loss to
outdoors account for all but 0.133% (convector) and 0.033% (panel). After the study, the radiation at the seat was
traced again with 1,440 rays a point from the solved wall temperatures, against the solver's 32 directions: the
seated N agrees within 0.04 K at six times in both rooms (the subject's diagnostics, outside this repository).
The panel's real counterpart checks out: the same plate correlation puts the real 1.55 m panel at 99.8 °C at
1000 W, inside Herschel's "Approx. 85oC - 105oC (wall)", with 62% of its output radiated, inside the 40-70% the UK
government's 2025 review gives for infrared panels (`design.json`, `radiant_check`). The convector's radiant share
at 900 s is 0.18, above the 0.1 that building-simulation tables use for natural convectors (its warm front sheet,
our choice).

## What the clip shows, and what it does not

The clip plays the whole 0-900 s, uncut, at one even speed (45x, 20 s). Its rooms are coloured by the air and
wall temperatures solved here, on one 15-24 °C scale, and each room's number is the seated operative temperature
above, to one decimal. So for the first half the panel's room looks colder while its person feels warmer: the
panel's lead is radiant and does not show in the air. The window rule written before the solve (a line must move
at least 0.6 K, 10% of the 15-21 °C axis, over the clip's last 5 s) passed at no end time between 60 and 900 s;
the operator waived it for this subject. The 32 directions also draw faint fans across the panel's room (up to 0.62 K off beyond 1 m
from the wall); they are not real warmth, and any picture of the room should be coloured from a ray-traced field.

## What it cannot

- **A 2-D section.** The heaters run the room's full width. Spreading their power keeps the room's heat right, but
  the strip-shaped panel fills more of the person's view than a real 1.55 m panel: at the seat it raises the mean
  radiant temperature by 2.0 K where the real panel would by 1.5 K (`design.json`, `radiant_check`). **The section
  overstates the panel's direct warmth at the person by about 37%, about 0.27 K of operative temperature, in the
  panel's favour.** Taking that off, the lines cross between about 280 and 305 s instead of 467 s, and the
  convector's lead at 900 s grows from 0.37 to about 0.64 K: the order of events stands, the minute of the crossing
  does not. The section's panel is also cooler than a real one (61 °C against about 100 °C), with nearly the same
  radiant share, and the convector's plume is a line plume across the room.
- **The first 15 minutes only**, not the evening and not the bill. Both heaters put the same energy into the room;
  this is about where it goes first. The walls lose nothing through their backs, only the glass does.
- **The person is drawn, not solved**: they neither block the panel's rays nor give off heat.
- **No air leaks, no furniture, no curtains.** One power, one place (many panels hang high or on the ceiling); no
  thermostat.
- **The heaters start at their running temperature**, as asked; neither warm-up from cold is modelled.
- **fvDOM's 32 directions** leave ray effects in the field, under 1 K on the walls and within 0.04 K at the seat.
- The convector's casing share (a fifth), its element's resistance and the panel's emissivity are ours, from no
  maker's figure.
- **One mesh**, with no grid, time-step or angular-resolution comparison.
- **`Allrun` has not been run end to end** (below).

## Sources

- The two camps: Herschel, "Radiant Vs Convection Heat" (herschel-infrared.co.uk: "Radiant heat warms objects and
  surfaces without heating the air in between"); Homebuilding, Steve Jenkins, "Oil filled radiator vs convector
  heater", 29 Nov 2024 ("Convector heaters can warm a space pretty quickly"); Consumer NZ, "Infrared panel heaters"
  (2 Aug 2018), "Choosing a heater" ("best for providing quick heat to people in a room") and "Heating science"
  ("warmer air would pool above the heater")
- The convector: Dimplex PLX100E datasheet (Issue 4, 23.11.2017) and PLXE installation and operating instructions
  (1.00 kW; 430 x 620 x 108 mm; inlet slots in the base, louvred grille at the top; 150 mm minimum clearance below)
- The panel: Herschel Select XL white datasheet and product page (XLS1100W, 60 x 155 x 1.6 cm, 18 kg, 1100 W,
  aluminium surface, "Approx. 85oC - 105oC (wall)", 5 cm proud of the wall)
- Radiant shares: DESNZ, "Infrared Heating: Investigations from literature and user experience tests" (Leeds
  Sustainability Institute and University of Salford, Aug 2025: "40 to 70% radiant efficiency"); IES VE's table of
  radiant fractions (0.1 for natural convectors)
- Comfort: ASHRAE 55 (operative temperature as the mean of air and mean radiant temperature at low air speed); ISO
  7726 (seated heights 0.1, 0.6 and 1.1 m, weights 1:2:1)
- The room's sizes, the window's and walls' make-up, the 16 °C start, the convector's casing share and resistance and
  the panel's emissivity are chosen, not sourced

## How the case got here

The runs were solved on a cloud workspace with OpenFOAM v2512 on 18 December 2026, in one study, side by side on
two cores each, from rest to 900 s: 3.9 h (convector) and 3.2 h (panel) of wall time.

- **The mesh was rebuilt once before any production run**, when the spacing normal to the walls was clarified after
  the first seed solve had begun; that seed was stopped and repeated on the final meshes.
- **The seed.** A 60 s solve of the convector alone gave the channel air's and front face's starting temperatures
  (their 50-60 s means); only those were carried into the production start.
- **The panel's start was corrected once.** Its first 30 s test delivered 266.1 W/m against 277.8 W/m put in,
  because the aluminium layer still stored 11.7 W/m; the start was raised from 332.63 to 334.53 K with that test's
  conductance, and the repeated test delivered 279.8 W/m (+0.71%). No second correction was made.
- **The radiation start.** For each run, one 0.001 s solve with every wall held at its start temperature and fvDOM
  converged harder (60 sweeps, tolerance 1e-5) gave G, qr and the rays, copied into 0/.
- **The solve** ran in one go, with no restart and no change to the mesh, the time step or the tolerances after the
  tests. The cloud session errored (on the platform's side) after both runs had finished; a second session on the
  same files wrote the final reports and exports only, with no re-solve.
- **The window and the number** were fixed before the solve; the number comes from the every-step monitor. Nothing
  was tuned.

**From the study to this folder.** `scripts/make_mesh.py` is the mesh part of the study's build script, laid out over
more lines. `scripts/make_case.py` is the case part of the same script, then the starts as solved (the seed, the
re-integrated pressure and the panel's correction) and the study's production controlDict.
`scripts/radiation_start.py` is the study's radiation precursor. `src/radLayerWall105` is the study's wall condition
as it is (its library renamed). `template/` holds the solved runs' `g`, `radiationProperties`,
`turbulenceProperties`, `thermophysicalProperties`, `fvSchemes` and `fvSolution` as they are, and the coded
monitor cut from the convector's controlDict with its wall list as a placeholder. `scripts/design.py` is the
study's design script (its output renamed `design.json`, its reference to the sources reworded); it regenerates
`scripts/design.json` byte for byte. `scripts/extract_results.py` is new. The study's drivers (the tests, the cost
cap and its projections, the core pinning, the export) are not here.

**Checked from this folder** on 19 Dec 2026, without running the solver:

- `scripts/make_mesh.py` writes the convector run's `points`, `faces`, `owner` and `neighbour`, and both runs'
  `boundary` and `cellZones`, byte for byte against the solved runs' (the panel's `points` to `neighbour` were not
  downloaded); it prints the study's mesh table exactly.
- `./Allrun --setup-only convector` and `panel` ran (on OpenFOAM v2512, the library compiled into a scratch
  directory): checkMesh's report from "Create mesh" on is identical to each solved run's (43,103 and 42,852 cells,
  "Mesh OK"), apart from a warning that the production controlDict's binary format disables compression.
- `make_case.py --as-solved` writes, byte for byte against the solved runs', both runs' `0/` T, U, k, omega, nut,
  alphat and IDefault, `constant/` fvOptions, radiationProperties, thermophysicalProperties and
  boundaryRadiationProperties (and the convector's g and turbulenceProperties; the panel's were not downloaded) and
  `system/` controlDict, fvSchemes, fvSolution, decomposeParDict and initialSurfaces. **Not byte for byte: `p` and
  `p_rgh`.** The panel's differ in the last digit of 2,088 of 42,852 values (at most 3e-11 Pa); the convector's
  2,638 values in the ten channel columns, where the study re-integrated the pressure through the warm air with a
  script not in its files, differ by at most 0.0045 Pa. G, qr and the rays come from the radiation start, which was
  not run. Without `--as-solved`, controlDict differs only in the library's and the abort file's paths.
- `scripts/extract_results.py` on the study's monitors and t = 0 sections wrote `results/`. **It reproduces the
  numbers**: 16.17, 17.25, 18.25, 18.84 °C (convector) and 17.12, 17.55, 18.08, 18.47 (panel) at 0, 300, 600 and
  900 s, the crossing at 466.7 s (the study's 466.713 s), and the budget's 0.133% and 0.033% from 30 s (the study's
  0.132775% and 0.03286%). Against the study's own 0.5 s number series, N and its 5 s mean agree at all 1,801 times,
  exactly from 0.5 s on and within 7e-6 K at t = 0 (the study's t = 0 values carry the section file's single
  precision).

**`Allrun` has not been run end to end.** It needs no more than the study did (four cores in all), but the two
solves took 3.9 h and 3.2 h of wall time.

## Running it

    source /usr/lib/openfoam/openfoam2512/etc/bashrc
    ./Allrun convector          # or: ./Allrun --setup-only convector, to stop before the radiation start
    ./Allrun panel              # results/ is written once both have solved
    ./Allclean                  # removes runs/ and the build files; results/ stays
