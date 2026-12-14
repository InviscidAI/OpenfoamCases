# The fireplace damper left open or shut after the fire is out, on a freezing night

The evening's fire has burned down to cold ash, the heating is off for the night, and it is 0 °C outside. Two pieces of
advice are in print. Leave the damper open until the ashes are cold, which in practice means overnight: "Never close
the damper before going to bed if the ashes are still warm" (US Consumer Product Safety Commission, 2004), and "Since
warm air rises, heat will not be lost up the chimney without a fire in the fireplace" (welovefire.com). Or shut it: an
open damper is "like keeping a window wide open" (US DOE Energy Saver), and "Left open, you'll lose lots of heat" (the
same welovefire page). This case is not about carbon monoxide: both rooms start after the fire is out.

This case puts **the same living room twice on a freezing night after the fire is out: once with the damper in the
chimney's throat left open, once with it shut**, and follows the air at the ankles of a person on the sofa for the
first minutes, as the chimney draws room air out at the fireplace and outdoor air comes in at the foot of the window
behind the sofa. It is a vertical 2-D section through the window, the sofa and the fireplace. The flue is not solved:
the chimney's draw is imposed at the throat as a published rate for each damper, and that difference is the only one
between the runs.

    ./Allrun open    # the damper left open: 80 m³/h out at the throat (a measured average for unlit open chimneys)
    ./Allrun shut    # the damper shut: 20 m³/h (the UK energy rating's figure for a chimney fitted with a damper)

**The result.** **The shut damper keeps the ankles warmer.** With the damper open the cold layer from the gap at the
window reaches the ankles first (they are below 19.5 °C from 13.0 s, against 18.0 s shut) and goes deeper: **the air
at the ankles reads 62.1 °F against 68.0 °F at 15 s, 63.0 against 65.0 °F at 30 s, 63.6 against 65.5 °F at 60 s and
61.8 against 65.5 °F at 100 s** (16.70 against 20.01, 17.23 against 18.34, 17.57 against 18.60 and 16.55 against 18.63
°C), both from 68.0 °F (20 °C) at rest. Over 30-100 s the shut room is warmer at the ankles by 1.32 K (2.4 °F) on
average. The open room's ankles fall by 6 °F within 16 s, swing back to 64.5 °F at 24 s as the first cold front
passes, hold at 62.9-63.6 °F over 30-75 s and fall again from 75 s as the layer on the floor deepens, still falling at
100 s; the shut room's settle at 65.0-65.5 °F. Higher up the difference is smaller: the air over the whole seated
person (the sofa box) is 19.07 against 19.83 °C at 100 s and 18.29 against 19.25 °C at 600 s, and the room's mean
19.05 against 19.57 °C at 600 s. Read [What it cannot](#what-it-cannot) before any number here: it is a 2-D section
with no radiation, each chimney draw is one published rate under one condition with all the make-up air entering at
this one window, the ankle box is air, not a body, and `Allrun` has not been run end to end.

## The room

x runs from the window wall's inner face into the room, y up from the floor; metres. One cell (0.1 m) deep in z;
every flow and heat here is per metre of the room's width (the real room is 4.0 m wide), and flows in m³/h are for
the whole 4.0 m.

| | | from |
|---|---|---|
| the room | a ground-floor living room of a two-storey house, 5.0 m deep and 2.44 m (8 ft) high, the window wall at x = 0 and the fireplace in the interior chimney wall at x = 5.0, with the bedrooms above and the rooms below and beyond at the room's starting 20 °C, so that only the outside wall loses heat at the start | ours |
| the window wall | 13 mm plaster on 225 mm solid brick to 0 °C outdoors (U 2.05 W/m²K); patch `facade` on x = 0, y 0-0.70 and 2.10-2.44 | ours |
| the window | ordinary air-filled double glazing, U 2.8 W/m²K, from 0.72 to 2.10 m; patch `glass` on x = 0 | LBNL's simulated 17 mm gap, as cited by Wikipedia |
| **the gap** | one band 2 cm high at the window's bottom rail (y 0.70-0.72), through the 0.25 m wall (x -0.25 to 0) to a small meshed space of outdoor air (x -0.55 to -0.25, y 0.40-1.00, its far face the open patch `outdoor`). It holds **0.020 m² of free area (Cd 0.6)** over the room's width as a porous band. **It stands for all the house's leaks below the neutral plane that feed the chimney, put at this window**; in a real house part of that air comes in through other rooms. It is the room's only way in | ours, not measured |
| the sofa | facing the fireplace, its back 0.85 m from the window wall: a seat x 1.05-1.80 at 0.45 m on legs, with 0.15 m of air under it, and a back x 0.85-1.05 up to 0.85 m, both meshed as adiabatic solids (patch `sofa`), so the cold air runs under and over them. **The person on it is drawn, not solved** | ours |
| the fireplace | a 36 × 30 in masonry opening in the chimney wall with the hearth flush with the floor (y 0-0.76), a firebox 0.45 m deep (x 5.0-5.45), its faces adiabatic (`fireplace`). The damper sits in the throat, a 0.20 m opening in the firebox's roof (patch `throat`, x 5.20-5.40 at y 0.76), where the air leaves. **The flue above is not meshed** | common US sizes, not sourced |
| **the chimney's draw** | a fixed volume flow out at the throat. **open: 80 m³/h** (0.0055556 m³/s per metre, 1.6 air changes an hour), BRE's 2015 monitoring of 17 occupied homes with unlit open fireplaces heated by other means: seven-day averages of 5-150 m³/h, mean 75.5 m³/h (80.8 without two less reliable cases), at outdoor means of 6.8-8.0 °C and winds of 4.3-5.0 m/s; SAP 10.2 adopts 80 m³/h. **shut: 20 m³/h** (0.0013889 m³/s per metre), SAP 2012's figure for a "chimney fitted with a damper", which came from an airtightness test's 400 m³/h at 50 Pa divided by 20. **No measured leakage of a shut throat damper was found**; throat dampers do not seal (Rockford Chimney Supply: rough cast-iron faces "allowing cold air to leak") | BRE, SAP 10 Technical Paper S10TP-02 |
| the floor, ceiling and chimney wall | boards on joists (22 mm boards on a 200 mm joist layer) over a basement, 20 mm plaster under the bedrooms, and plaster on 215 mm brick above the fireplace opening (`inner`, x = 5.0, y 0.76-2.44), each to 20 °C behind | ours |
| the side walls and the furniture | out of the section, put back into the air's cells: plaster on brick for the two side walls (0.5 m² per m³ of air); 40 kg per m² of floor of furniture over x 0.30-5.0, y 0-1.2 | Johra, Heiselberg and Le Dréau 2017 for the furniture |

**The window and the outside wall's faces.** Each is a `layeredWall` (`src/house94`) holding the room-facing surface
temperature its real U-value gives, (Ta - Ts) = U Rsi (Ta - To) with Rsi 0.13 m²K/W (EN ISO 6946), while the air takes
only the convective share, h_c 2.5 W/m²K, because no radiation is solved: its conductance to outdoors is
K = h_c U Rsi / (1 - U Rsi), and `layeredWall` gets Rsi = 1/h_c and Rback = 1/K less its own layers. The glass's face
starts at 12.72 °C and the brick's at 14.67 °C with the room at 20 °C. The same in both runs.

**The boxes.** **The ankles: x 1.75-2.05, y 0.05-0.15**, the section's 180 cells whose centres lie in it, round the
drawn feet of the person on the sofa (ankle at about (1.83, 0.12), toe at (1.98, 0.06)); the clip's number. It is read
from the section planes; no monitor covers it. The sofa box, x 1.10-2.30, y 0.05-1.25 (the air a seated person
occupies, from the feet in front of the seat to the head above it, less the sofa's own cells), the feet box x 1.90-2.30,
y 0.05-0.15, the head x 1.25-1.45, y 1.05-1.25 and under the seat x 1.10-1.75, y 0-0.15 are per-step monitors.

**Starting state.** The air at rest; the room and the firebox at a uniform 20 °C (68 °F), the band and the outdoor space
at 0 °C; p_rgh uniform 1e5 Pa; every wall, floor, ceiling, side-wall and furniture layer in its steady profile with the
room at 20 °C. At t = 0 the chimney starts drawing, and nothing heats the room.

## The model

- **The section**: a tensor grid of uniform blocks, 1 cm in the first 0.20 m over the floor, in the gap band's 25
  columns, within 0.05 m of the window wall, at the sofa back's faces and the seat's end, before the chimney wall and at
  the throat's edges, and in the rows at the seat's top and the back's top; up to 25 mm elsewhere; the band one 2 cm
  row. 29,491 cells before the sofa is cut out, **28,269 after**, written by `scripts/make_mesh.py` as a
  blockMeshDict and cut with topoSet, subsetMesh and createPatch. Non-orthogonality 0, aspect ratio at most 2.5.
- **The air** (`buoyantPimpleFoam`, OpenFOAM v2512): perfect gas (cp 1005 J/kg K, μ 1.82e-5 Pa s, Pr 0.71), RANS
  k-ω SST with the buoyancy source (`buoyancyTurbSource`) and wall functions; Euler in time, maxCo 1, maxDeltaT
  0.05 s, two outer and two pressure correctors (p_rgh to 1e-7), limitedLinear for U, h, k and ω. The room is open to
  the outdoor patch, so no pressure reference is needed. 2 ranks, scotch, collated.
- **The throat**: `flowRateOutletVelocity` with the run's volume flow, T `inletOutlet` at 20 °C, p_rgh
  `fixedFluxPressure`. **The outdoor patch**: `prghTotalPressure` at 1e5 Pa, `pressureInletOutletVelocity`, T
  `inletOutlet` at 0 °C, k and ω a calm inflow (1% of 0.1 m/s, 0.01 m length). The outdoor space's other faces are
  slip walls, the band's top and bottom no-slip; all adiabatic.
- **The gap band** is an `explicitPorositySource` (Darcy-Forchheimer, d 0, F the same in x, y and z) over its 25 cells,
  with k held at 1e-10 there (`scalarFixedValueConstraint`) so that heat does not diffuse through it as through open
  air. F starts from the door-gap rule Q = Cd a sqrt(2 Δp/ρ), F = 1/(L (Cd φ)²) = 177.78 1/m with φ 0.25 the band's
  open fraction and L 0.25 m. The study checked it on the mesh before the runs (isothermal at 0 °C, no gravity, 2 Pa
  from the outdoor patch to the throat, 20 s): the band passed 2.0% less than the rule's 0.0053129 m³/s per metre, so
  F was corrected once by the square of the ratio, to **170.72 1/m**, which passed within 0.04%; both runs use it
  (`make_case.py bandTest` writes that check). The flow through the band is set by the throat, so the band's
  resistance sets only the pressure across it (by the rule, about 2.2 Pa open and 0.14 Pa shut).
- **The walls, floor, ceiling, chimney wall and window** are `layeredWall` (`src/house94`): an implicit 1-D conduction
  through each face's layers with their heat capacity, coupled to the air by the CFD's own wall treatment and through a
  resistance to their back temperature.
- **The side walls and the furniture** are `cellLayers`: the same 1-D conduction in every cell of a zone (the room's
  26,330 cells, and 14,035 for the furniture), as area per volume, exchanging heat with the cell's air through
  h 2.5 W/m²K.
- **The monitors**: `houseBudget` writes the room's heat budget every step (`postProcessing/budget`); a coded function
  object (`system/monitors`, compiled when the solve starts) writes the box means, the room's mean, mass-mean, extremes
  and the air under 0.15 and 0.30 m, how far the cold layer reaches, the flows through the band, across x = 0.60 and
  2.50 and out at the throat, and the wall faces, every step (`postProcessing/monitors/monitors.csv`), and checks each
  wall's first layer node at the first step. The section (T, U) is written as VTK every 0.1 s to 120 s, every 0.25 s to
  300 s and every 1 s to 600 s, the glass and facade faces every 1 s, and the volume fields at 60, 300 and 600 s.

## Results

`results/<run>/ankles.csv`, `results/<run>/room.csv` and `results/summary.csv`/`summary.txt` are
`scripts/extract_results.py` on the solved runs' sections and monitors: the ankles (and the sofa box, from the same
sections) every 0.2 s from 0 to 100 s, the clip's 501 frames; the sofa, feet, head, under-seat and room means, the air
under 0.15 m, the room's coldest cell, the band's inflow, the throat's outflow, the glass's face and the room's largest
speed every 1 s to 600 s; and the comparison. Temperatures in °C (and °F for the ankles); flows in m³/h over the
room's 4.0 m width.

| ankles | 0 s | 15 s | 30 s | 60 s | **100 s** |
|---|---:|---:|---:|---:|---:|
| damper open, °F | 68.0 | 62.1 | 63.0 | 63.6 | **61.8** |
| damper shut, °F | 68.0 | 68.0 | 65.0 | 65.5 | **65.5** |
| damper open, °C | 20.00 | 16.70 | 17.23 | 17.57 | **16.55** |
| damper shut, °C | 20.00 | 20.01 | 18.34 | 18.60 | **18.63** |

| | damper open | damper shut |
|---|---:|---:|
| ankles first below 19.5 °C | 13.0 s | 18.0 s |
| ankles' lowest, 0-100 s | 16.55 °C (61.8 °F) at 100 s | 18.34 °C (65.0 °F) at 29.8 s |
| ankles, mean over 30-100 s | 17.24 °C | 18.56 °C, warmer by 1.32 K |
| sofa box at 100 s, 300 s, 600 s | 19.07, 18.53, 18.29 °C | 19.83, 19.35, 19.25 °C |
| feet box (x 1.90-2.30) at 100 s, 600 s | 16.67, 15.56 °C | 18.60, 17.91 °C |
| air under 0.15 m at 100 s, 600 s | 17.29, 16.23 °C | 18.88, 18.24 °C |
| the room's mean at 100 s, 600 s | 19.50, 19.05 °C | 19.80, 19.57 °C |
| in at the gap, out at the throat, means over 0-100 s | 77.8 m³/h in (0.03 back out), 80.0 out | 20.2 in (0.06 back out), 20.0 out |
| heat budget closure since the first step, 60 s, 300 s, 600 s (`houseBudget`, of the heat moved) | -0.051%, -0.010%, -0.006% | -0.188%, -0.037%, -0.021% |

**How the cold reaches the ankles.** In both rooms the 0 °C air coming through the gap falls down the wall behind the
sofa, runs along the floor under the seat and on to the hearth as a layer that deepens towards the fireplace's opening,
where it can leave; above the lintel (0.76 m) the room stays near 20 °C. With the damper open the layer is fed four
times as fast. Its first front reaches the ankles at about 13 s and takes them to 16.57 °C at 16.2 s; behind it they
swing back to 18.03 °C at 23.6 s, hold at 17.2-17.6 °C over 30-75 s, and then fall as the layer deepens, to 16.55 °C at
100 s, still falling. The shut room's thinner layer arrives at about 18 s and holds the ankles at 18.3-18.6 °C from 20
s. The cold stays low: at 100 s the head (1.05-1.25 m) is 19.89 °C open and 20.00 °C shut, and in the room's mean the
open room is only 0.3 K the colder.

**Is it believable?** The flows close on mass, not on volume: the open room takes in 77.8 m³/h at the gap against the
80.0 it loses at the throat, because 0 °C air is about 7% denser than 20 °C air and the room gains mass as it cools; at
60 s the band's mass inflow less the room's and firebox's mass gain equals the throat's mass outflow within 0.0001%
(open) and 0.02% (shut). At the same moment the air leaving the open room's throat is at about 19 °C (from its density),
so the chimney takes out air near room temperature while the incoming cold stays on the floor. A lumped estimate of the
room made before the solve (one well-mixed air node, every storing surface behind its own conduction, the window and
wall to 0 °C) gave the room 2.1 K down open and 1.1 K shut at 10 minutes; the runs have 0.95 and 0.43 K. That is the
same order and a similar ratio between the dampers, the runs about half the estimate. The heat budget closes to 0.2% or
better at every check. The room's air stays between 0 °C and its starting 20 °C (to 0.01 K): its coldest cell is 0.6-2
°C open (3-9 °C shut), in the jet at the gap's mouth, and its largest speed 0.55 m/s open (0.48 m/s shut), in the cold
fall down the window wall.

**Outside the room.** The outdoor space has a steady 3.4 m/s in its bottom corner cell, next to its open patch, in both
runs from 1 s on (2.6-2.9 m/s in the cells that set the time step). Its air is at 0 °C and the flow into the room is
set by the throat, so it cannot reach the room's numbers, but it is not physical, and it holds the time step down.
The clip does not show it.

## What the clip shows, and what it does not

The clip shows the two rooms one above the other, damper open and shut, the whole room in each, from rest over 0-100 s
of flow as one uncut timelapse, one solved section every 0.2 s (501 frames at 25 fps, 20.04 s, five times real time),
coloured by air temperature on one 16-21 °C (60.8-69.8 °F) scale; air colder than 16 °C, in the gap's jet and the
coldest of the floor layer, shows in the scale's coldest colour. The number on each panel is the ankle box's mean in
whole °F: 68/68 at the start, 62/68 at 15 s, 63/65 at 30 s, 64/65 at 60 s and 62/66 at 100 s. **The damper's plate
(swung open in the throat or across it), the sofa as seen, the person on it, the fireplace with its cold ash and the
window are drawn** over the solved section; in the solve the damper is only the throat's flow. The outdoor space
beyond the wall is drawn as a strip of night.

## What it cannot

- **It is a 2-D section, per metre of the room's width.** The window, the gap, the sofa and the fireplace run the
  room's whole 4.0 m width in it, and the cold layer cannot spread sideways or go round the sofa's ends. The flows are
  right in total (80 or 20 m³/h over the 4.0 m), but **all the make-up air comes in at the foot of this one window,
  right behind the sofa**, where a real house takes it in through leaks spread over its rooms, part of it far from the
  sofa. This puts the most cold where the ankles are, in both rooms, more so with the damper open.
- **Radiation is not solved.** The model carries heat by the air and by conduction through the walls only. The window
  and the wall hold the surface temperatures their real U-values give, with the air taking only the convective share.
  A person feels the cold window and floor partly by radiation, which is outside it.
- **The chimney's draught is not solved; each draw is one published rate under one condition, fixed.** Open is BRE's
  mean for 17 unlit open chimneys over seven days at outdoor means of 6.8-8.0 °C and 4.3-5.0 m/s of wind (individual
  chimneys 5-150 m³/h), as SAP 10.2 adopts it; shut is SAP 2012's 20 m³/h for a chimney with a damper, derived from an
  airtightness test's 400 m³/h at 50 Pa divided by 20, not measured on a shut throat damper (none was found). A real
  draw changes with the weather, the wind and the room's own temperature, and the warmth the fire leaves in the firebox
  and flue, left out here, would draw harder; on a 0 °C night the open draw is probably larger than 80 m³/h. A damper
  that seals better, or worse, than SAP's figure changes the shut room.
- **The gap is ours.** Its 0.020 m² of free area at Cd 0.6 is not measured; it sets only the pressure across the gap,
  since the throat sets the flow. The band's resistance was corrected once by the study's check on this mesh (2.0%).
  The air comes through a porous band one 2 cm row high at 0.28 m/s (open) or 0.07 m/s (shut), not through real cracks.
  No other leak and no wind act on the room; the chimney's stack effect enters only as its fixed draw.
- **The ankle box is air, not a body.** It is the mean air temperature over 180 cells round the drawn feet; the person
  is drawn, not solved, so there is no body heat and no legs in the flow. The box was chosen after the solve, when the
  clip's number was changed from the sofa box to the ankles (below). The sofa is two adiabatic blocks; its legs are
  not resolved, only the 0.15 m of air under the seat.
- **Only the first minutes.** The clip shows 100 s and the runs 600 s, not the night; the walls and furniture take
  hours to cool, and the night's slow fall is not in it.
- **The outdoor space has a non-physical fast corner flow** (above), outside the room.
- **The open run's k reaches its floor from 383 s on** (43,116 bounding messages, k just under 1e-15 m²/s²), after the
  clip's 100 s; the shut run has none.
- **The solved runs were stopped at 60 s and continued from their 60 s writes** (below); `Allrun` runs each room
  0-600 s in one go.
- **One mesh (28,269 cells), no mesh or time-step study, and nothing validated against experiment.**
- **`Allrun` has not been run end to end** (below).

## Sources

- The advice: US Consumer Product Safety Commission, release 05-067, 10 Dec 2004,
  https://www.cpsc.gov/Newsroom/News-Releases/2005/CPSC-Warns-Of-Hazards-from-Heaters-and-Fireplaces; welovefire.com,
  26 Dec 2019, revised 11 Apr 2022, https://welovefire.com/fireplaces/when-to-close-the-damper-on-my-fireplace; US DOE
  Energy Saver, "Brrr! 5 ways to maximize your fireplace and chimney efficiency" (seen as a search summary only; the
  page now returns 404) (read 12 Dec 2026 unless marked)
- The draws: BRE, SAP 10 Technical Paper S10TP-02, "Amendments to SAP's treatment of the heat loss from chimneys and
  flues", issue 1.2, 11 Mar 2022: the 2015 monitoring of 17 dwellings with unlit chimneys (seven-day averages 5-150
  m³/h, mean 75.5, 80.8 without two cases; outdoor means 6.8-8.0 °C, wind 4.3-5.0 m/s), SAP 10.2's 80 m³/h, and SAP
  2012's Table 1 (20 m³/h for a "chimney fitted with a damper", from 400 m³/h at 50 Pa divided by 20)
- Throat dampers: Rockford Chimney Supply, 19 Jul 2023,
  https://www.rockfordchimneysupply.com/blog/put_a_top_damper_on_the_top_of_your_to_do_list/ (no leakage figure)
- The glass: Wikipedia, "Window insulation film", citing LBNL's 2.8 W/m²K for a 17 mm air gap,
  https://en.wikipedia.org/wiki/Window_insulation_film; EN ISO 6946 for Rsi 0.13 m²K/W
- Furniture: H. Johra, P. Heiselberg and J. Le Dréau, "Numerical analysis of the impact of thermal inertia from the
  furniture / indoor content and phase change materials on the building energy flexibility", Building Simulation
  2017, https://doi.org/10.26868/25222708.2017.012 (Table 1), as in `cases/newYearDoors`
- The heat library: `src/house94`, as in `cases/newYearDoors`
- The room at 20 °C after the fire, 0 °C outdoors, the gap's area and the fireplace's size are chosen, not sourced

## How the case got here

The runs were solved on a cloud workspace with OpenFOAM v2512, on two ranks each, on 12-13 December 2026. The case was
built once; both runs were solved from rest to 60 s, stopped by one of their own checks, and continued to 600 s.

- **Before the runs**, the library compiled unchanged and passed its own regression check, and the band check above
  corrected the band's F once. The production launch failed three times before its first step on compiling the monitor
  (an include path, a compiler flag, a link path), and once more when the study's own clean-up killed it by mistake
  before its first step; both runs then started from their untouched t = 0 fields. At the first step every wall's first
  layer node was within 1e-4 K of its steady value.
- **The 60 s check stopped both runs.** The checks written before the solve included the band's net volume inflow
  within 2% of the throat's volume outflow. The open run's was 3.27% under (the shut run's 0.16%); every other check
  (the throat's flow, the heat budget, the air's range and speed) passed in both. **The check was then restated on mass
  flow**: comparing volumes of air at different densities was the wrong test, since the band admits 0 °C air, the
  throat removes air near 20 °C (up to about 7% lighter), and the room gains mass as it cools. Restated as the band's
  mass inflow less the room's and firebox's mass gain against the throat's mass outflow, within 2%, it passed at
  **-0.000084% (open) and -0.0175% (shut)** from the runs' own 60 s data, so the volume shortfall was density, not a
  leak. Nothing in the model was changed.
- **The continuation.** Both runs were continued from their 60 s writes to 600 s, not rerun: the restart read back
  every wall and furniture layer, and the sofa box moved by 3e-6 K on the first step. The continuation changed
  controlDict's startFrom to latestTime and the monitor's first-step check to run only for t < 1 s; nothing about the
  physics. The two parts' per-step records were joined at 60 s. It took 3.0 h (18.9 and 18.7 wall-seconds per second
  of flow, open and shut). Final pressure residuals were below 1e-7.
- **The clip's window and number.** The clip's window, 0-100 s, was chosen from the solved sofa-box curves by a rule
  written before the solve (the longest window at whose end at least one sofa line was still falling and had moved by
  10% of the colour scale's span over the window's last quarter). The study's first export of the sections put them on a
  0.25 s grid, half of them interpolated in time between its 0.1 s writes; those were not used, and the solver's own
  writes every 0.2 s over 0-100 s were exported byte for byte instead (501 a run), which is what the clip and `results/`
  use. The clip first carried the sofa box's number (68 to 66 °F open against 68 °F shut); on review it was changed to
  **the air at the ankles**, from the same sections, with no new solve. The ankle box was placed on the drawn feet then,
  after the results were seen; no monitor covers it. The colour scale's floor was lowered from the rule's 17 °C to 16 °C
  so that the open room's lowest ankle reading, 16.55 °C, stays on it.

**From the study to this folder.** `scripts/make_mesh.py` is the study's mesh script (its grid unchanged) with the
step after subsetMesh, which is not in its scripts, written out as `createPatchDict`. `scripts/make_case.py` is the
study's case script, writing both runs' dictionaries and fields and the band test, with the continuation's two
changed lines by default (`--first-solve` writes the first solve's); it reads `scripts/design.json`, the study's
design values (its notes reworded, every number unchanged, the band check's result and the ankle box added).
`template/` holds the files copied as they are: the schemes, the thermophysical and turbulence properties (the study's
inputs) and the monitor, with the workspace's paths to the library, the OpenFOAM source and the user library folder
made placeholders. `src/house94` is the library as in `cases/newYearDoors`, whose code is the study's (the copy here
differs from the study's upload only in comments that name the cases, nine lines in six files).
`scripts/extract_results.py` is new. The study's drivers (the run guards, the cost cap, the mass check, the joins and
the export of the sections) are not here.

**Checked from this folder** on 14 Dec 2026, without running the solver:

- **The mesh.** `scripts/make_mesh.py` writes the same blockMeshDict, topoSetDict, controlDict, fvSchemes and
  fvSolution, byte for byte, as the study's mesh script run here. With blockMesh, topoSet, subsetMesh and createPatch,
  the mesh's `boundary` is byte-identical to the solved runs' (the only polyMesh file downloaded), and checkMesh
  reports what the study's did (28,269 cells, 57,620 points, 113,617 faces, every patch's face count, the boundary
  openness to the digits printed). The solved runs' `points`, `faces`, `owner` and `neighbour` were not downloaded and
  are not compared directly; the t = 0 section below, byte-identical, carries the points (in single precision) and the
  cells in mesh order.
- `scripts/make_case.py --study-paths` writes both solved runs' `system/` (controlDict, fvSchemes, fvSolution,
  decomposeParDict, topoSetDict, setFieldsDict, initialPlaneDict and monitors) byte for byte. With `--first-solve` it
  writes everything (constant/, system/ and 0/) byte-identical to the study's own case script run here on the same
  inputs, for open, shut and the band test. The solved runs' `constant/` (fvOptions, g) and `0/` were not downloaded and
  are not compared directly. By default `monitors` differs only in its three paths.
- `./Allrun --setup-only open` and `shut` ran (into a scratch copy, the library built into a scratch folder):
  `src/house94` compiled against v2512, checkMesh OK, topoSet's zones (26,330, 14,035 and 25 cells) and setFields'
  469 cells as in the study's logs, every `layeredWall` patch started from its steady profile with the study's counts,
  and **a t = 0 section (T, U) byte-identical to the study's** for both runs. decomposePar's scotch split the mesh
  14,168/14,101, where the study's gave 14,095/14,174 (open) and 14,174/14,095 (shut): the partition is not the same.
- `system/monitors` compiled and linked against `src/house94` on v2512 (through postProcess, which then stops at the
  first evaluation, as it has no solver fields).
- `scripts/extract_results.py --planes` on the study's exported 0.2 s sections and its joined per-step monitors wrote
  `results/`. **It reproduces the clip's ankle numbers** (68.0/68.0 °F at 0 s, 62.1/68.0 at 15 s, 63.0/65.0 at 30 s,
  63.6/65.5 at 60 s, 61.8/65.5 at 100 s), and the clip's own ankle series at every write to within the CSV's
  rounding; the sections' sofa-box mean matches the sofa monitor to better than 5e-5 K at every write. Its reader for
  `./Allrun`'s own layout was checked on the same files arranged that way.

**`Allrun` has not been run end to end**: the solve, the monitor over a solve and `extract_results.py` on a fresh run
are untested here. A rerun on the same cells, in one go and on its own partition, should agree with these results
closely but, in a buoyant turbulent flow started from rest, not to the last digit.

## Running it

You need [OpenFOAM](https://www.openfoam.com) v2512 or near it with MPI and `wmake`, and Python 3 with NumPy.

    cd cases/fireplaceDamper
    ./Allrun open      # [nProcs]: 2 by default
    ./Allrun shut
    python3 scripts/extract_results.py runs results

`Allrun` builds `src/house94` into `$FOAM_USER_LIBBIN` (`libhouse94.so`) and the mesh into `runs/mesh` once.
`./Allrun --setup-only <run>` stops before the solve; `./Allclean` removes the runs and the build. Expect about 3 h
per run on two cores. Each run writes its section at 2,221 times (about 4 GB of uncompressed VTK) and a solver log of
about 0.3 GB; the volume fields are kept at 60, 300 and 600 s. `results/` holds tables only; no fields, meshes,
sections or logs.
