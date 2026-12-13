# Shrink film over an old leaky sash window, or the same window bare, at a desk in winter

Window insulation kits sold in US hardware stores are a clear plastic film stuck to the inside of the window's trim and
shrunk tight with a hair dryer, holding a still layer of air against the glass. Duck's kit says it helps "block drafts
and air leaks that lead to high heating costs"; ENERGY STAR says the film "adds another layer of insulating air to
reduce heat loss through the window" and that the covers "reduce drafts, help the house feel warmer during winter
months". Opinions online split: "Not pretty, but amazingly effective" (a Straight Dope forum thread, 2014), against
"The plastic film is too thin to block substantial heat transfer" (QuitCarbon, 2023) and "If the windows are
air-tight, it is a waste of time" (the same Straight Dope thread).

This case puts **a person at a desk by an old single-glazed double-hung sash window on a 0 °C morning, with the
radiator on the far wall already hot, in the same room twice: once with the window bare and leaking round its sash,
once with shrink film sealed across the inside of the frame**, and follows the air at the person's feet for the first
minutes, as the cold air falling off the glass reaches the floor and runs under the desk. It is a vertical 2-D section
through the window and the desk. It is about the draught at the feet, not about the heating bill or condensation.

    ./Allrun bare    # the bare window: single glazing's surface temperature, outdoor air leaking in round the sash
    ./Allrun film    # the film: the same face at the warmer temperature film gives, and the sash sealed

**The result.** **Over 0-95 s of flow the feet fall to 13.6 °C behind the leaky bare window (at 23 s) and to 14.1 °C
behind the sealed film (at 56 s).** The film room is warmer at the feet on 89% of the writes (one every 0.2 s), by
0.38 K on average; the bare room is warmer only over two short stretches, 39-42 s and 53-60 s. Over the last quarter
(71-95 s) the film room is warmer at every write, by 0.65 K on average, and **at 95 s the feet read 14.66 °C behind
the leaky bare window against 15.28 °C behind the film**. By 300 s the gap has narrowed to 0.31 K (14.98 against
15.29 °C) as the radiator warms both rooms. The film does more to the glass than to the feet: the glass's inner face
averages **4.3 °C bare against 9.2 °C behind the film**, and **44.5 against 25.9 W per metre of wall** leaves through
it over the 95 s, against the radiator's 278 W per metre (its output at the start; 271.5 and 270.5 W/m on average over
the 95 s). Read [What it cannot](#what-it-cannot) before any number here: it is a 2-D section with no radiation, the
leak is one published rate under one light wind, and `Allrun` has not been run end to end.

## The room and the window

x runs from the outside wall's inner face into the room, y up from the floor; metres. One cell (1 m) deep in z, so
every flow and heat here is per metre of the room's width (the real room is 3.0 m wide).

| | | from |
|---|---|---|
| the room | a study on an upper floor of an old house, 3.6 m deep and 2.7 m high, door shut, with rooms above, below and beside at 15 °C | ours |
| the outside wall | 13 mm plaster on 225 mm solid brick to 0 °C outdoors; its face keeps the 11.0 °C its real U-value (2.05 W/m²K) gives with the room at 15 °C (below) | ours |
| the window | a pair of 0.8 m double-hung timber sashes, glass from a 0.75 m sill to a 2.15 m head; the face is the patch `glass` on x = 0, y 0.75-2.15. The section runs through the glass, so it fills its height across the room's whole width: the real room has 1.6 m of window in its 3.0 m width, so **the section has about 1.9 times the room's glass** | sill heights of 25-36 in are typical (UK Wartime Social Survey, 1944) |
| the sill board (stool) | 0.12 m deep at y 0.73-0.75, a solid, adiabatic | ours |
| the film | drawn in the clip across the inside trim at x = 0 with the sash's 0.08 m reveal behind it as the sealed gap; in the solve both runs share the one face at x = 0 and differ only in its conductance (the bare run's reveal in front of its glass is not meshed). Frost King's kit is 0.75 mil (19 µm) film | Frost King V73H |
| the desk and the person | the desk top 0.75 m deep, 0.50 m back from the window (x 0.50-1.25), its top at 0.73 m (28.7 in), meshed as a 30 mm adiabatic solid; the floor under the window is open. **The desk's legs, the chair and the person are drawn, not solved.** The feet are the box x 0.90-1.20, y 0.05-0.15, under the desk; a seated head is the box x 1.40-1.60, y 1.10-1.25 | ours |
| the radiator | a Stelrad Softline Compact K1 600 × 1000 (980 W at ΔT 50, n 1.29), the smallest that covers the room's 670 W design loss at -3/21 °C, on the inner wall (x 3.49-3.55, y 0.15-0.75, 0.05 m off the wall), 70 °C flow, behind a thermostatic head dialled to 20 °C (proportional over 2 K, lagging 10 min). **It is on from t = 0 at its steady state** in the 15 °C room: the valve fully open (1.233 times its nominal flow), the body at 59.1 °C, 834 W (**278.1 W per metre**) | Stelrad Softline brochure; radiators on inside walls in old US houses (HeatingHelp forum, a 1903 house) |
| the floor and ceiling | boards on joists, and lath and plaster, to rooms at 15 °C | |
| the side walls and the furniture | out of the section, put back into the air's cells: plaster on brick for the two side walls (0.67 m² per m³ of air); 40 kg per m² of floor of furniture over x 0.30-3.6, y 0-1.2 | Johra, Heiselberg and Le Dréau 2017 for the furniture |
| **the sash leak (bare only)** | outdoor air at 0 °C through the sash's cracks at AIVC Technical Note 44's median for non-weatherstripped sliding (sash) windows, **0.23 l/s per metre of crack at 1 Pa, exponent 0.6** (Table 1.2, 36 windows), which Historic Scotland Technical Paper 1's unproofed sash (4.35 ΔP^0.71 m³/h) matches within 10% at 5 Pa. The pair has 10.4 m of crack (2h + 3w per sash), 3.467 m per metre of width. **The wind is a light breeze, Beaufort 2** (5 kt, 2.572 m/s at 10 m), brought to 9 m eaves in suburban terrain by ASHRAE Fundamentals ch. 24 (1.80 m/s, 2.07 Pa), with ASHRAE's low-rise Cp 0.6 windward and -0.3 leeward and the inside midway: **0.93 Pa across the window**. That is 0.22 l/s per metre of crack, **0.97 g/s (0.76 l/s) per metre of wall, about 0.28 air changes an hour**. The rooms above and below put the study near the house's neutral plane, so stack pressure is left out | sources below |
| where it enters and leaves | at the cracks' heights, **through one row of the glass's faces each**: the bottom rail on the sill (y 0.750-0.755, 5 mm, 0.281 g/s), the meeting rail (y 1.437-1.457, 19.8 mm, 0.412 g/s) and the head (y 2.145-2.150, 5 mm, 0.281 g/s), each sash's stile cracks split between its two rails; the same mass leaves through the shut door's undercut at the floor of the inner wall (x 3.6, y 0-0.01) | ours |

**The window's face.** Each run's window is the patch `glass`, a `layeredWall` (`src/house94`) holding the
room-facing surface temperature its measured U-value gives, (Ta - Ts) = U Rsi (Ta - To) with Rsi 0.13 m²K/W
(EN ISO 6946), while the air takes only the convective share, h_c 2.5 W/m²K: its conductance to outdoors is
K = h_c U Rsi / (1 - U Rsi), and `layeredWall` gets Rsi = 1/h_c and Rback = 1/K less its 4 mm glass layer.

- **bare**: **U 5.5 W/m²K**, single glazing in situ (Historic Scotland Technical Paper 1, Table 6). K 6.27 W/m²K; the
  face at 4.3 °C with the room at 15 °C. Rback 0.155 m²K/W.
- **film**: **U 3.0 W/m²K**, the Salford Energy House's single glazing with glazing film (3.00 against 4.18 bare at
  the centre of the pane; seen as a search summary only), close to LBNL's simulated 2.8 for a 17 mm gap (as cited by
  Wikipedia's "Window insulation film"). K 1.60 W/m²K; the face at 9.1 °C. Rback 0.622 m²K/W.

The film is nearly transparent to long-wave infrared (Alaska Science Forum, 1987), which the measured U-value already
includes. The film is taken to seal the sash's cracks, so the film room has no leak.

**Starting state.** The air at rest at a uniform 15 °C (59 °F, a night setback), p hydrostatic; every wall, floor,
ceiling, side-wall and furniture layer in its steady profile with the room at 15 °C; each window's face already at its
own surface state; the radiator at its steady 59.1 °C. In the bare room the leak runs from t = 0; nothing else
drives the air.

## The model

- **The section**: one graded tensor grid of 279 × 227 cells, 5 mm at the glass, the stool, the desk top's edges,
  the radiator and the first 0.10 m over the floor, up to 20 mm elsewhere, with the desk top, the stool and the
  radiator's panel cut out: **62,639 cells**, written by `scripts/make_mesh.py` as a blockMeshDict and cut with
  topoSet, subsetMesh and createPatch. Non-orthogonality 0, aspect ratio at most 4. The bare run splits its three leak
  rows and the undercut out of the `glass` and `inner` patches (`template/system/topoSetDict.leaks`,
  `createPatchDict.leaks`); no point or cell moves, so both runs are on the same cells.
- **The air** (`buoyantPimpleFoam`, OpenFOAM v2512): perfect gas (cp 1005 J/kg K, μ 1.82e-5 Pa s, Pr 0.71), RANS
  k-ω SST with the buoyancy source (`buoyancyTurbSource`) and wall functions; Euler in time, maxCo 1, maxDeltaT
  0.05 s, two outer and two pressure correctors, limitedLinear for U, h, k and ω; the pressure pinned at a cell under
  the ceiling (pRefPoint (2.2 2.5 0.5), 1e5 Pa). 2 ranks, scotch, collated.
- **The leak**: each slot a `flowRateInletVelocity` with its fixed mass flow at outdoor density (1.275 kg/m³), at
  273.15 K, turbulence at 1% intensity with the slot's height as its mixing length; the undercut the same condition
  with the total mass taken out (`inletOutlet` at 15 °C for T should air come back); p_rgh `fixedFluxPressure`
  everywhere, so the mass in equals the mass out at every step (to 3.6e-7 in the run).
- **The walls, floor, ceiling, inner wall and window** are `layeredWall` (`src/house94`): an implicit 1-D conduction
  through each face's layers with their heat capacity, coupled to the air by the CFD's own wall treatment and through
  a resistance to their back temperature. The desk, the stool and the radiator's panel are adiabatic.
- **The side walls and the furniture** are `cellLayers`: the same 1-D conduction in every cell of a zone, as area per
  volume, exchanging heat with the cell's air through h 2.5 W/m²K.
- **The radiator** is `trvRadiator` (three lumped states: the head's sensor, the valve's flow, the body) over its
  fins (x 3.51-3.55, a Darcy-Forchheimer resistance to horizontal flow only) and a 20 mm layer in front of its panel
  (x 3.47-3.49): its heat goes into the air of those cells. **No radiation between surfaces is solved, so all its heat
  goes into the air.**
- **The monitors**: `houseBudget` writes the room's heat budget every step (`postProcessing/budget`); a coded function
  object (`system/monitors`, compiled when the solve starts) writes the feet, head, room and cold-pool box means, the
  draughts and the glass's face every step (`postProcessing/monitors/monitors.csv`) and, in the bare run, each leak
  patch's mass flow, temperature and heat (`leaks.csv`). The section is written as VTK every 0.1 s to 120 s and every
  0.25 s after; the glass and facade (and leak) faces every 1 s; the volume fields every 60 s.

## Results

`results/<run>/history.csv` and `results/summary.csv`/`summary.txt` are `scripts/extract_results.py` on the solved
runs' monitors: the feet, head, room and low-air means, the glass's inner face, the heat through the glass, the
radiator's output and the bare run's leak, every 0.2 s to 300 s, and the comparison over the 0-95 s the clip shows and
over 0-300 s. Temperatures in °C; heat per metre of the room's width, negative out of the room.

| feet, °C | 10 s | 20 s | 30 s | 45 s | 60 s | 75 s | **95 s** | 120 s | 180 s | 300 s |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| leaky bare window | 15.03 | 14.36 | 14.42 | 14.61 | 14.49 | 14.37 | **14.66** | 14.70 | 14.73 | 14.98 |
| film | 15.05 | 14.54 | 14.98 | 14.90 | 14.61 | 15.11 | **15.28** | 15.33 | 15.25 | 15.29 |
| film - bare, K | 0.01 | 0.19 | 0.57 | 0.29 | 0.12 | 0.74 | **0.62** | 0.63 | 0.52 | 0.31 |

| | leaky bare window | film |
|---|---:|---:|
| feet's lowest, 0-95 s | 13.59 °C at 23.4 s | 14.07 °C at 56.2 s |
| writes with the film room warmer at the feet, 0-95 s | | 423 of 476 (89%), by 0.38 K on average |
| the same over the last quarter, 71-95 s | | all 119, by 0.65 K on average |
| feet's range over 71-95 s | 0.81 K | 0.20 K |
| the glass's inner face, mean over 0-95 s | 4.30 °C | 9.17 °C |
| heat through the glass, mean over 0-95 s | -44.5 W/m | -25.9 W/m |
| the radiator's output, mean over 0-95 s (278.1 W/m at the start) | 271.5 W/m | 270.5 W/m |
| the leak: mass in, and the heat it carries out (houseBudget's enthalpy form plus diffusion), 0-95 s | 0.974 g/s per m, 16.1 W/m | none |
| feet at 300 s; film warmer at every write over 225-300 s | 14.98 °C | 15.29 °C, by 0.25 K on average |

**How the cold reaches the feet.** In both rooms a cold sheet runs down the glass from the first second, falls past
the stool to the open floor under the window and runs along the floor under the desk to the feet. In the bare room the
sill slot's 0 °C air joins it at the bottom of the glass and the cold pool spreads under the desk within the first
seconds, and the sheet off the 4.3 °C pane is colder and faster than
the one off the 9.2 °C film: the bare room's feet go below 14.5 °C at 16.2 s and below 14 °C at 17.0 s, the film
room's below 14.5 °C only at 53.4 s, and never below 14 °C. The radiator's plume rises on the far wall and comes back
along the ceiling; by 95 s the room's mean air is up 1.45 K (bare) and 1.65 K (film). The feet keep
swinging by a few tenths of a kelvin as the pool under the desk sloshes, which is why the curves cross twice before
71 s; after that the bare room stays colder at every write.

**The pressure-reference cell.** The cell under the ceiling at (2.21, 2.51) m that pins the pressure runs up to 1.6 K
cooler than its neighbours over about 2-10 s of flow in the film run (the same in the bare run of the second build),
and within 0.3 K after; it shows as a small blue dot in both rooms in the clip's first seconds. It is far
from the feet.

## What the clip shows, and what it does not

The clip shows the two rooms side by side, leaky bare window and film, the whole room in each, from rest over 0-95 s of
flow, one solved section every 0.2 s (476 frames at 24 fps, 19.8 s), coloured by air temperature on one 13-20 °C
scale. The number on each panel is the feet box's mean air temperature in whole degrees, with the two curves charted
below; in whole degrees the two read the same (15 °C) over the clip's last 3.2 s, although the bare room is 0.62 K
colder at 95 s, which the chart shows. **The film is drawn** as a bright line across the trim with its sealed gap
behind it; in the solve it is only the face's conductance. **The leak slots are not drawn** (about 2 px). **The
person, the chair and the desk's legs are drawn, not solved**, and the radiator's fins are a porous zone with a heat
source, not plates.

## What it cannot

- **It is a 2-D section, per metre of the room's width.** The glass runs the whole width in it, so **the section
  overstates the room's glass about 1.9 times** (1.6 m of window in a 3.0 m room), and the cold off it with it; the
  leak, by contrast, is the room's whole 10.4 m of crack shared over its 3.0 m. Nothing can go round the desk, the
  person or the radiator's ends.
- **Radiation is not solved.** The model carries heat by the air and by conduction through the walls only. A person
  by a window feels the cold pane mostly by radiation, so **the comfort effect of the film's warmer pane (9.2 against
  4.3 °C) is outside it**, and the room loses less to the window than a real one would, the bare window more so.
- **The window faces are `layeredWall` patches holding the surface temperature their measured U-values give** (5.5
  W/m²K bare from Historic Scotland Technical Paper 1, Table 6; 3.0 W/m²K with film from the Salford Energy House, a
  search summary only, against LBNL's simulated 2.8), with the air taking only the convective share. The film's air
  gap, the sash's frame and the reveal are not resolved.
- **The leak is one published rate under one light wind.** It is AIVC TN44's median for unweatherstripped sash windows,
  cross-checked with Historic Scotland TP1, under a Beaufort 2 breeze brought to the house by ASHRAE's profile; a
  window in poor condition leaks about three times as much (English Heritage 2009), a stronger wind more again, and
  the stack effect is left out. **It enters through rows of the glass's faces at the sill, the meeting rail and the
  head, 5-20 mm high, at 0.016-0.044 m/s, much slower than through a real 1-2 mm crack, with the same mass and
  temperature**, and leaves under the door. That the film seals the sash is an assumption.
- **The person, the chair and the desk's legs are drawn, not solved**; the feet are a box of air, not a body.
- **The pressure-reference cell shows as a small artefact** in the first 10 s (above).
- **Only the first minutes.** The radiator starts at its steady state, so its 5-10 minute warm-up is not in it, nor
  the hours the walls and furniture take; the clip shows the draught arriving against the radiator's warmth.
- **One mesh (62,639 cells), no mesh or time-step study, and nothing validated against experiment.**
- **`Allrun` has not been run end to end** (below).

## Sources

- The kits: Duck brand, https://duckbrand.com/clear-62-in-x-420-in; Frost King indoor shrink kits (V73H, 0.75 mil),
  https://www.frostking.com/products/window-kits/indoor-shrink-window-kits/house; ENERGY STAR, "Plastic over windows",
  https://www.energystar.gov/saveathome/seal_insulate/plastic-over-windows (read 12 Dec 2026)
- Straight Dope forum, 25-26 Jan 2014,
  https://boards.straightdope.com/t/putting-plastic-film-over-your-windows-for-better-insulation/679711; QuitCarbon,
  4 May 2023, https://www.quitcarbon.com/blog/window-insulation-kits-effective-guide (read 12 Dec 2026)
- Historic Scotland Technical Paper 1, P. Baker (Glasgow Caledonian University, Oct 2008): Table 6 (single glazing
  in situ, 5.5 W/m²K) and Fig. 20 (an unproofed sash as received, 4.35 ΔP^0.71 m³/h),
  https://app-hes-pubs-prod-neu-01.azurewebsites.net/api/file/786682a0-6416-4524-be69-a59400beb5ee
- Salford Energy House, glazing film on single glazing, centre-of-pane U 4.18 to 3.00 W/m²K (search summary only,
  not read); Wikipedia, "Window insulation film", citing LBNL's 2.8 W/m²K for a 17 mm gap,
  https://en.wikipedia.org/wiki/Window_insulation_film
- AIVC Technical Note 44, M. Orme, M. Liddament and A. Wilson, "Numerical data for air infiltration and natural
  ventilation calculations" (1994, reprinted 1998), §1.2.1 and Table 1.2 (sliding windows, non-weatherstripped,
  median 0.23 dm³/s per metre at 1 Pa, n 0.6),
  https://aivc.org/sites/default/files/members_area/medias/pdf/Technotes/TN44%20NUMERICAL%20DATA%20FOR%20AIR%20INFILTRATION.PDF
- English Heritage / Glasgow Caledonian, C. Wood, B. Bordass and P. Baker, sash window report (Oct 2009), a sash in
  poor condition, https://www.usablebuildings.co.uk/UsableBuildings/Unprotected/EH-GCUSashWindowReportOct09.pdf (not
  used for the rate)
- Beaufort scale: MeteoSwiss table (WMO), Met Office (force 2, mean 5 kt); ASHRAE Handbook—Fundamentals 2025, ch. 24,
  Eq. 2 and 4, Table 1, and the low-rise wall pressure coefficients 0.6 and -0.3
- Alaska Science Forum, 20 Apr 1987, https://www.gi.alaska.edu/alaska-science-forum/how-do-greenhouses-work
- Sill heights: UK Wartime Social Survey RG 23/57 (1944); radiators on inside walls: HeatingHelp forum, Oct 2005,
  https://forum.heatinghelp.com/discussion/99539/ci-radiator-placement
- Furniture: H. Johra, P. Heiselberg and J. Le Dréau, "Numerical analysis of the impact of thermal inertia from the
  furniture / indoor content and phase change materials on the building energy flexibility", Building Simulation
  2017, https://doi.org/10.26868/25222708.2017.012 (Table 1), as in `cases/newYearDoors`
- The heat library: `src/house94`, as in `cases/newYearDoors`

## How the case got here

The runs were solved on a cloud workspace with OpenFOAM v2512, on two ranks each, in December 2026. The case was built
three times; only the third build's two runs are used here.

- **The first build (not used)** had the desk against the window wall, its top right under the stool, and the
  radiator off. Its two runs (bare and film, both sealed) were solved from rest to 300 s. The desk top caught the
  sheet off the glass before it reached the floor, and the feet differed by only 0.1-0.4 K, the curves crossing. Its
  film run was also restarted at 60 s, which put a brief hot spot at the pressure-reference cell.
- **The second build** pulled the desk 0.50 m back from the window and put the radiator on from t = 0 at its steady
  state, on the mesh used here. Both runs were sealed and solved from rest to 300 s without a restart. **Its film run
  is the film run here.** **Its bare run, with no leaks, is not used**: in it the film barely changed the air at the
  feet (over 0-170 s both rooms' feet stayed within 13.9-15.6 °C, the curves crossing several times, the film room
  warmer by 0.33 K on average). The single glazing's heat loss was modelled, but the old sash's air leaks, which the
  film also stops, were not.
- **The third build** added the sash leak to the bare room only, as above, and solved one new run, `bare`, from rest
  to 300 s on the second build's mesh with only boundary faces split into the four leak patches: its points are
  byte-identical to the film run's and all 62,639 cell centres equal. Its first launch stopped before its first step
  on a compile error in the added monitor and was relaunched from the untouched t = 0 fields. Its checks: the glass's
  and facade's first layer nodes at 4.2616 and 10.9842 °C at the first step, the radiator 278.083 W/m with the valve
  at 1.2329 and the water's heat equal to the output, matching the film run's first step; each leak's mass flow as
  set; the room's air mass within 9e-7 of its start and the mass in equal to the mass out within 3.6e-7 at every step;
  the air within 273.20-317.52 K and no speed over 0.69 m/s to 60 s; the heat budget, with the leak patches'
  heat added to houseBudget's own terms, closing to -0.004% of the heat moved at 60 s and -0.018% at 300 s (the
  film run: -0.025% and -0.028%). About 35 wall-seconds per second of flow on two ranks (40 for the film run).

**From the study to this folder.** `scripts/make_mesh.py` is the study's mesh script (its grid spacing unchanged)
with the face split for the desk and the radiator, which the study did by hand, written out as
`topoSetDict.cut`. `scripts/make_case.py` is the study's case script, writing the second build's dictionaries and
fields, with the third build's leak boundary conditions added as the bare run has them; it reads
`scripts/design.json`, the study's design values (its notes reworded, every number unchanged). `template/` holds the
files copied as they are: the leak dictionaries, the schemes, the thermophysical and turbulence properties, and the two
monitors, with the workspace's paths to the OpenFOAM source, the library and the user library folder made
placeholders. `src/house94` is the library as in `cases/newYearDoors`, whose code is the study's (the study checked its
copy's md5s; the copy here differs from it only in comments that name the cases, nine lines in six files).
`scripts/extract_results.py` is new. The study's drivers (the run guards, the cost cap, the export of the sections)
are not here.

**Checked from this folder** on 13 Dec 2026, without running the solver:

- **The mesh is the solved mesh, byte for byte.** `scripts/make_mesh.py` with blockMesh, topoSet, subsetMesh, topoSet
  and createPatch writes `points`, `faces`, `owner`, `neighbour`, `boundary`, `faceZones` and `pointZones`
  byte-identical to the solved film run's; after topoSet's zones and, for bare, the leak split, both runs'
  `cellZones` and the bare run's whole polyMesh match the solved runs' (compared decompressed; its `faces.gz` and
  `owner.gz` are identical even as gzip files).
- `scripts/make_case.py --study-paths` writes both solved runs' `constant/` (fvOptions, g, thermophysicalProperties,
  turbulenceProperties) and `system/` (controlDict, fvSchemes, fvSolution, decomposeParDict, topoSetDict, plane0,
  monitors, and bare's leak dictionaries) byte for byte, and the bare run's whole `0/` (T, U, p, p_rgh, k, ω, ν_t,
  α_t) byte for byte against the study's t = 0 files; for the film run `0/T`, `k`, `p` and `p_rgh` were fetched and
  match byte for byte, and its `U`, `omega`, `nut` and `alphat` were not fetched (they come from the same code as the
  bare run's, which match, less the leak entries). `0/p` needs the points taken in single precision, as the study's
  setup read them through VTK; in double precision it differs in the 12th digit (1e-7 Pa). By default `monitors`
  differs only in its three paths.
- `./Allrun --setup-only bare` and `film` ran (into a scratch copy): `src/house94` compiled against v2512, checkMesh OK
  with 62,639 cells, topoSet's zones, the leak split, the t = 0 section, which is byte-identical to the study's
  (decompressed), and the decomposition into two (31,320/31,319 cells for bare, 31,232/31,407 for film).
- Both `system/monitors` compiled and linked against `src/house94` on v2512 (through postProcess, which then stops at
  the first evaluation, as it has no solver fields).
- `scripts/extract_results.py` on the study's monitors wrote `results/`; its numbers are the study's own (the lowest
  feet, the shares of writes, the last-quarter means, the feet at 95 s, the glass's face and heat).

**`Allrun` has not been run end to end**: the solve, and `extract_results.py` on a fresh run, are untested here. A
rerun on the same cells should agree with these results closely but, in a buoyant turbulent flow started from rest,
not to the last digit.

## Running it

You need [OpenFOAM](https://www.openfoam.com) v2512 or near it with MPI and `wmake`, and Python 3 with NumPy.

    cd cases/windowShrinkFilm
    ./Allrun bare      # [nProcs]: 2 by default
    ./Allrun film
    python3 scripts/extract_results.py runs results

`Allrun` builds `src/house94` into `$FOAM_USER_LIBBIN` (`libhouse94.so`) and the mesh into `runs/mesh` once.
`./Allrun --setup-only <run>` stops before the solve; `./Allclean` removes the runs and the build. Expect about 3 h per
run on two cores. Each run writes its section at 1,921 times (about 2-2.5 GB of VTK) and a solver log of about
0.1 GB; the volume fields are kept every 60 s. `results/` holds tables only; no fields, meshes, sections or logs.
