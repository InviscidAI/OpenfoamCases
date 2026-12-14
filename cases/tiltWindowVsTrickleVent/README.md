# A tilted window or a trickle vent behind the radiator, airing a home office in winter

Two ways to get fresh air into a heated room in winter. The habit is to leave the window on tilt; the Umweltbundesamt
says that doing so for long periods "erhöht den Energieverbrauch und die Heizkosten drastisch" and tells people to air
"2-3-mal am Tag für ca. 5 Minuten pro Raum mit einem oder mehreren weit geöffneten Fenstern" instead. The hack is a
wall vent (a trickle vent or through-wall air inlet) low behind the radiator under the sill, so that the cold outdoor
air meets the radiator's warm plume. LUNOS, an inlet maker, allows its wall inlet behind a radiator, about 70 mm from
the heater (seen only as a search summary: the sheet itself returned 404). Against a low vent, Designing Buildings:
"It is recommended that trickle ventilators are located approximately 1.7m above the floor level to avoid creating
cold draughts".

This case puts **one home office twice on a still 0 °C day, with the radiator on its dial and the same continuous
extract drawing air out under the door: once with the window on tilt and the vent shut, once with the window shut and
the vent behind the radiator open**, and follows the room for the first 20 minutes: where the outdoor air goes, how
much of it reaches a seated person's head, and how cold the room and the floor at the chair get. It is a vertical 2-D
section through the window and the radiator. It is not about humidity, mould or the heating bill, and it compares
what each occupant does, not equal fresh air: the window lets in about five times the vent's air.

    ./Allrun window    # the habit: the window on tilt, the vent shut
    ./Allrun vent      # the hack: the window shut, the wall vent behind the radiator open

**The result.** **The tilted window airs the room about five times faster, and makes it colder.** After 20 minutes the
air at the seated person's head is **60% outdoor air with the window on tilt against 11% with the vent** (59.6 and
11.2%), and the whole room's air 57 against 13%. The window takes in **88.6-89.2 m³/h** through its frame from 6 to 20
minutes, the rate it was calibrated to (88 m³/h, from a published 3-D solve of a tilted window and EN 16798-7), against
the vent's 16.6 m³/h, which is what the extract draws. The cost is heat: the window's cold air falls inside the sash,
runs over the sill and the radiator and spreads along the floor past the chair, while the vent's air is warmed in the
radiator's fins and rises with its plume. **The radiator stops the window room's cooling, but not at 20 °C**: the room's
mean air falls to 19.0 °C by 5 minutes and holds at **18.8 °C** through 10, 15 and 20 minutes, with **18.0 °C at the
person's ankles**, its valve opening from 0.37 to 0.72 of its nominal flow (84 W per metre, about 62% of what it gives
fully open). The vent's room stays at **20.1 °C, with 19.8 °C at the ankles**, on 61 W per metre. The head's number
first reads 1% after 90 s of flow behind the window and after 157.5 s behind the vent. Read [What it
cannot](#what-it-cannot) before any number here: it is a 2-D section with no radiation, the window's flow is calibrated
rather than solved from its shape, and `Allrun` has not been run end to end.

## The room, the window and the vent

x runs from the outside wall's inner face into the room, y up from the floor; metres. One cell (1 m) deep in z, so
every flow and heat here is per metre of the room's width (the real room is 3.6 m wide); flows in m³/h are for the
whole room (x 3.6).

| | | from |
|---|---|---|
| the room | a home office on an upper floor, 4.5 m deep and 2.5 m high (3.6 m wide, 16.2 m², 40.5 m³), with heated rooms above and below at 20 °C | ours |
| the outside wall | 0.30 m (x -0.30 to 0), built to Ireland's TGD L 2002: 13 mm dense plaster on block with the rest of the wall's resistance behind it, U 0.27 W/m²K, to 0 °C outdoors | `newYearDoors`' construction; TGD L 2002 and 2019 |
| the window | tilt-and-turn, 1.2 m wide and 1.35 m tall, from a sill at y 0.85 to a head at 2.20, its frame plane at x -0.10 to -0.03. On tilt the sash is hinged at the bottom with its top 0.10 m into the room; the air passes through the two side triangles, which open linearly from the hinge, and the 0.10 × 1.2 m gap over the sash's top. Shut, its face is glass (2.20 W/m²K) and wall (0.27) by width, 0.91 W/m²K | ours; TGD L 2002 for the U-values |
| the window sill | a board at y 0.83-0.85 from x 0 to 0.16, over the radiator, adiabatic | ours |
| the radiator | a Stelrad Softline Compact K1 600 × 800 (784 W at ΔT 50, n 1.29), about twice the room's 274 W design loss, its single panel at x 0.11-0.13, y 0.15-0.75, its convector fins behind it (x 0.07-0.11) and a 20 mm layer in front (x 0.13-0.15), 0.07 m off the wall; 70 °C flow, behind a thermostatic head (proportional over 2 K, lagging 10 min) dialled so that the room holds 20 °C on this 0 °C day with the vent open. **At t = 0 it gives that room's loss, 228 W (63.4 W per metre), with its valve 37% open** | Stelrad Softline brochure; `airingRadiatorValve`'s valve |
| **the wall vent (vent run)** | a 100 mm through-wall duct at y 0.45-0.55, x -0.30 to 0, opening into the gap behind the radiator, holding **a 5000 mm² equivalent area**, Approved Document F 2021's background ventilator for a habitable room in an extract-only dwelling; it passes the extract at 0.57 Pa | ADF 2021, from search summaries (the table was not read) |
| **the extract (both runs)** | the dwelling's continuous extract on the landing, drawing **the room's share of 0.3 l/s per m² of floor, 4.86 l/s (17.5 m³/h)**, out under the door through its 10 mm undercut (x 4.5, y 0-0.01) and the landing beyond (x 4.6-5.1) | ADF 2021 Table 1.3's whole-dwelling minimum, from a search summary |
| the floor and ceiling | concrete slabs (the ceiling plastered) to the heated rooms at 20 °C | `newYearDoors`' materials |
| the inner wall | 12.5 mm plasterboard, adiabatic behind | |
| the side walls and the furniture | out of the section, put back into the room's air: plaster on block for the two side walls (0.56 m² per m³ of air); 40 kg per m² of floor of furniture over x 0.30-4.5, y 0-1.2 | Johra, Heiselberg and Le Dréau 2017 |
| the person, the desk and the chair | **drawn in the clip, not solved**. The person sits at x 2.0-2.4; the ankles are the box x 2.0-2.4, y 0.05-0.15, the head the box x 2.0-2.4, y 1.05-1.15 | ours |
| outdoors | still air at 0 °C, x -2.30 to -0.30, y -1.0 to 4.0, open at its three outer sides | |

**The openings.** Both openings are porous zones holding their real free area per metre of the room's width, by
`bedroomDoorCO2`'s rule: a DarcyForchheimer resistance F = 1/(L (Cd φ)²), which gives Q = Cd a √(2Δp/ρ) for a zone of
length L holding a free area a. The vent's duct (L 0.30 m) holds its equivalent area, Cd φ = 0.0139 over the 0.10 m
duct, F 17,280 1/m. The window's frame plane (L 0.07 m) is six bands up the sash, each with the side triangles' area at
its height, the top one also with the head gap, φ from 0.005 at the hinge to 0.39 at the top. **Their Cd is 0.344, set
so that the same orifice sum gives `windowAiring`'s tilted 1.0 × 1.2 m window the 65 m³/h its 3-D solve found** (with Cd
0.6 it gives 113, and EN 16798-7 gives 75 for it); for this window that is about 88 m³/h. This was fixed before the
solve. Turbulence is held off inside every band and the duct (k 1e-10), so heat and the tracer do not diffuse through
them.

**Starting state.** The air at rest; the room, the inner reveal and the window's bands at 20 °C; the outdoors, the outer
reveal and (vent run) the duct at 0 °C; p barometric at each cell's own temperature, 1e5 exp(-g y/(R T)), and the outdoor
boundaries held at the 0 °C barometric total pressure; every wall, floor and ceiling layer in its steady profile with
the room at 20 °C; the radiator's body at its steady 39.2 °C. At t = 0 the opening opens and the extract starts. A
passive tracer marks the outdoor air: 1 outdoors and coming in, 0 in the room, the reveals, the bands and the duct.

## The model

- **The section**: one graded block mesh over a tensor grid, about 5 mm across the openings, at the radiator, the sill
  and the wall faces and over the first 0.10 m of the floor, up to 25 mm elsewhere, written by `scripts/make_mesh.py`
  and cut with topoSet, subsetMesh and createPatch: **76,891 cells** before either opening is cut, the room 44,731. The
  vent's duct is one cell high, so the row y 0.45-0.55 is one 0.10 m cell high across the whole section (aspect ratio up
  to 20). Non-orthogonality 0.
  - **window**: the duct cut out (its ends the walls `ventShut`, `ventShutOut`), and **the frame plane split into seven
    10 mm cells across its flow** (`scripts/split_frame.py`): **77,679 cells**. A porous zone one cell thick lets the
    face flux through almost unresisted (below), and with seven cells the face flux and the cell velocity inside the
    frame agree within 0.7%.
  - **vent**: the frame plane cut out (the walls `windowShut`, glass and wall by width, and `windowShutOut`, adiabatic),
    the inner reveal x -0.03 to 0 left as a pocket of the room: **76,756 cells**.
- **The air** (`buoyantPimpleFoam`, OpenFOAM v2512): perfect gas (cp 1005 J/kg K, μ 1.82e-5 Pa s, Pr 0.71), RANS k-ω SST
  with the buoyancy source (`buoyancyTurbSource`) and wall functions; Euler in time, maxCo 1, maxDeltaT 0.05 s, two
  outer and two pressure correctors, limitedLinear for U, h, k, ω and the tracer. The outdoor boundaries hold the total
  pressure (`prghTotalPressure`), so no reference pressure acts. 2 ranks, simple (2 1 1), collated.
- **The tracer** `fresh` is OpenFOAM's `scalarTransport` function object on the solver's flux, with laminar and
  turbulent Schmidt numbers 0.7 and 0.85.
- **The walls, floor, ceiling, inner wall and the shut window's face** are `layeredWall` (`src/house94`): an implicit 1-D
  conduction through each face's layers with their heat capacity, coupled to the air by the CFD's own wall treatment and
  through a resistance to their back temperature. The sill, the radiator's panel, the reveals and the wall's ends are
  adiabatic.
- **The side walls and the furniture** are `cellLayers`: the same 1-D conduction in every cell of a zone, as area per
  volume, exchanging heat with the cell's air through h 2.5 W/m²K.
- **The radiator** is `trvRadiator` (the head's sensor, the valve's flow and the body as lumped states) over its fins (a
  resistance to horizontal flow only) and the layer in front of its panel: its heat goes into the air of those cells.
  **No radiation between surfaces is solved, so all its heat goes into the air.**
- **The extract** is a fixed volume flow out of the landing's far side (`flowRateOutletVelocity`, 1.35e-3 m³/s per
  metre), with a backflow guard at 20 °C and no tracer.
- **The monitors**: `houseBudget` writes the heat budget of the room and the inner reveal every step
  (`postProcessing/budget`); `system/monitors`, a coded function object compiled when the solve starts, writes the
  ankle, head and room means, the tracer at the head and over the room, and the flow each way through the window frame's
  inner face and the duct's room end every step (`postProcessing/monitors`). The section is written as VTK every 0.625 s
  to 300 s and every 2.5 s after, the wall faces' temperatures with it, and the volume fields every 60 s.

## Results

`results/<run>/history.csv`, `results/window_intake.csv` and `results/summary.csv`/`summary.txt` are
`scripts/extract_results.py` on the solved runs' per-step records: the tracer at the head, the ankles and over the room,
the head, ankle and room temperatures, the radiator's output and valve, and the vent's intake, every 2.5 s from 0 to
1200 s (the clip's 481 frames); the window's intake through its frame's inner face at the seven times it was read from
the saved fields; and the comparison. Temperatures in °C; fresh air is the outdoor-air tracer's share.

| | 1 min | 2 min | 5 min | 10 min | 15 min | **20 min** |
|---|---:|---:|---:|---:|---:|---:|
| fresh air at the head, window | 0.0% | 7.2% | 17.0% | 35.0% | 49.0% | **59.6%** |
| fresh air at the head, vent | 0.0% | 0.1% | 1.2% | 4.9% | 8.4% | **11.2%** |
| outdoor air in the whole room, window | 1.5% | 5.3% | 16.4% | 33.1% | 46.7% | **57.4%** |
| outdoor air in the whole room, vent | 0.4% | 1.1% | 3.3% | 6.6% | 9.8% | **13.0%** |
| room, mass mean, window | 19.68 | 19.40 | 19.01 | 18.82 | 18.79 | **18.79** |
| room, mass mean, vent | 20.05 | 20.08 | 20.12 | 20.14 | 20.14 | **20.13** |
| ankles at the chair, window | 18.72 | 18.44 | 17.91 | 17.86 | 17.90 | **17.96** |
| ankles at the chair, vent | 19.61 | 19.96 | 19.82 | 19.85 | 19.85 | **19.84** |

| | window | vent |
|---|---:|---:|
| intake, m³/h | 92.3 at 1 min, 89.5 at 5 min, **88.6-89.2 over 6-20 min** (frame's inner face, from the saved fields) | 16.2 at 1 min, **16.55 over the last minute** (the duct) |
| what leaves back out through the opening, m³/h | about 75 (the window exchanges both ways) | none |
| the head's number first reads 1% | 90 s | 157.5 s |
| fresh air at the head, range over the clip's last 5 s (900-1200 s) | 10.6 points | 3.2 points |
| head air at the chair, 20 min | 18.83 °C | 20.15 °C |
| the radiator at 20 min (63.4 W/m at the start) | 84.4 W/m, valve 0.72 (83.9 W/m over the last minute) | 60.9 W/m, valve 0.33 |
| heat budget closure since 0 s, 20 min (`houseBudget`, of the heat moved) | 0.009% | -0.003% |

**Is it believable?** The vent's room takes 16.55 m³/h into 40.5 m³, 0.41 air changes an hour; well mixed, that gives
1 - exp(-0.136) = 12.7% outdoor air after 20 minutes, and the run has 13.0%. The window takes 88.6 m³/h, 2.2 air changes
an hour; well mixed, 52%, and the run has 57%, the outdoor air reaching the floor and the chair first. The vent's
16.55 m³/h balances the extract's 17.5 m³/h of room air by mass (0 °C air is about 7% denser than 20 °C air). Over the
window room's last minute the radiator gives 83.9 W/m, and the walls, floor and ceiling (14.3 W/m), the side walls
(17.2) and the furniture (45.9) are still giving up their stored heat, so its 18.8 °C is held partly by the room's
contents cooling. The room's air stays between 0 °C and the radiator: over the 20 minutes its coldest cell is 9.3 °C
(window) and 4.5 °C (vent, where its air comes in behind the radiator), and its warmest 31.4 °C, at the radiator's
panel in both.

**How the outdoor air moves.** Behind the window a cold sheet falls down the inside of the sash from the first seconds,
curls over the sill and the radiator, and runs along the floor past the chair within the first minute, so the ankles
cool first (18.7 °C at 1 minute) while the head sees no outdoor air until about 90 s. Behind the vent the incoming air
is warmed in the radiator's fins and rises with its plume up the shut window and across the ceiling; it reaches the
head by mixing, from about 2.5 minutes. Over the last minute both rooms change by less than 0.02 K a minute, but neither
is in long-term balance: the walls and furniture are still giving up or taking in heat.

## What the clip shows, and what it does not

The clip shows the two rooms side by side, window and vent, the whole room in each, from rest over 0-1200 s of flow as one
uncut timelapse, one solved section every 2.5 s (481 frames at 24 fps, 20.0 s, 60 times real time), coloured by air
temperature on one 10-24 °C scale. The number on each panel is the fresh air at the head as a whole percent, with the
two curves charted below on a 0-60% axis. Its first 300 s come from the runs from rest and the rest from their
continuation (below). By the clip's last 5 s the colours change by 0.05 K or less on average; the numbers, the chart and
the air's drawn parcels keep moving. **The sash on tilt, the shut window, the vent's grilles, the person, the desk and
the chair are drawn**; the window's free area is the porous bands, the vent the porous duct, and the radiator's fins a
porous zone with a heat source, not plates.

## What it cannot

- **It is a 2-D section, per metre of the room's width.** The window, the vent and the radiator run the room's whole
  3.6 m width in it, where the real window is 1.2 m wide, so **the section overstates the cold tongue along the floor**:
  a real window's cold air comes down over 1.2 m and spreads sideways as well as into the room. The window's side
  triangles become bands in the frame plane, so the cold air enters over the sash's height rather than at its two sides.
  Nothing can go round the radiator's ends or past the person.
- **Radiation is not solved.** The model carries heat by the air and by conduction through the walls only; all the
  radiator's heat goes into the air, the person's exchange with the cold glass and walls is not in it, and neither is
  the comfort a warm radiator gives by radiation.
- **The window's flow is calibrated, not solved from its shape.** Its bands hold the real free area with a discharge
  coefficient (0.344) set so that the same rule gives `windowAiring`'s 3-D solve of a tilted window (65 m³/h; EN 16798-7
  gives 75 for it), which makes this window about 88 m³/h; the runs give 88.6-92.3 m³/h. A real tilted window's flow
  depends on its gap, the wind and the temperature difference, and could be well above or below this one figure.
- **The vent's rate is not its own.** The room has no other air path, so the vent passes exactly what the extract
  draws, the room's share of Approved Document F 2021's 0.3 l/s per m² minimum (4.86 l/s); its 5000 mm² equivalent area
  sets only the pressure (0.57 Pa). Both figures come from search summaries of the Approved Document, whose tables were
  not read. A real room also leaks through its fabric and other vents. The 70 mm between the vent and the radiator is
  LUNOS's, from a search summary of a sheet that could not be read.
- **The tilted sash's glass conducts no heat** in the window run (the open frame plane is all porous air), where the
  vent run's shut window face loses about 25 W per metre at 20 K (0.91 W/m²K over 1.35 m): the window room is spared
  that loss, which leans against the vent.
- **No wind and one extract rate**, a still 0 °C day. Twenty minutes, not a day: the walls are still cooling in the
  window's room.
- **The extract's undercut is a full-width 10 mm slot**, about 4.5 times a real door gap's area per metre; its flow is
  fixed, so this affects only where the air leaves.
- **The person, the desk and the chair are drawn, not solved**: no body heat, and they do not block the air. The
  ankles and the head are boxes of air.
- **One mesh (77,679 and 76,756 cells), with the vent's row 0.10 m high across the section; no mesh or time-step study,
  and nothing validated against experiment.**
- **The published monitor is not the solved runs' own** (below): it was checked against their records at one time,
  240 s, not over a solve.
- **`Allrun` has not been run end to end** (below).

## Sources

- Umweltbundesamt, "Wie lüfte ich richtig?",
  https://www.umweltbundesamt.de/themen/gesundheit/umwelteinfluesse-auf-den-menschen/schimmel/wie-luefte-ich-richtig-tipps-tricks-zur
- LUNOS, "ALD Positionierung" (E424 DE),
  https://lunos.de/files/Homepage%20Content/9.%20Downloads/Nutzerinformationen/ALD_Positionierung_E424_DE.pdf (search
  summary only; the PDF returned HTTP 404 on 11 Dec 2026)
- Designing Buildings, "Trickle ventilation in buildings" (last edited 26 May 2022),
  https://www.designingbuildings.co.uk/wiki/Trickle_ventilation_in_buildings
- Homes & Gardens, O. Blackhall, "Feeling the chill? HVAC pros reveal if you should close your window's trickle vents
  in winter", 16 Jan 2025, https://www.homesandgardens.com/uk/solved/should-you-close-window-trickle-vents
- Approved Document F (England) 2021: background ventilators of 5000 mm² for extract-only systems, and Table 1.3's
  0.3 l/s per m² of floor, from search summaries of Designing Buildings, EnviroVent and
  https://www.cef.co.uk/ventilation-building-regs (11 Dec 2026; the Approved Document's tables were not read)
- The tilted window's calibration: `windowAiring` (a 3-D solve of a tilted 1.0 × 1.2 m window, 65 m³/h, and its
  EN 16798-7 figure, 75 m³/h)
- The radiator, the valve, the constructions and the furniture: `newYearDoors` and `airingRadiatorValve` and their
  sources (Stelrad Softline brochure; Ireland's TGD L 2002 and 2019; Johra, Heiselberg and Le Dréau, Building
  Simulation 2017, https://doi.org/10.26868/25222708.2017.012; Danfoss RA 2000)
- The porous-opening rule: `bedroomDoorCO2`
- The heat library: `src/house94`, as in `newYearDoors`

## How the case got here

The runs were solved on a cloud workspace with OpenFOAM v2512, on two ranks each, on 11-13 December 2026. The case was
built once and solved in four goes; only the runs the clip shows are used here: **the window run of the third solve
and the vent run of the second, each from rest to 300 s, and their continuation to 1200 s**.

- **The first solve (not used)** was meant to run both rooms 0-1800 s. Before it, the extract's outlet was moved from
  the room's inner wall to the far side of a meshed landing, because `houseBudget` counts only internal faces and would
  have missed an outlet patch on the room's wall. It stopped at the vent run's 60 s check: the budget missed by 20%,
  because `houseBudget`'s box began at x = 0 while it counted the shut window's face at x = -0.03. The box was moved to
  start at x = -0.03 in both runs; nothing else changed. Short tests then closed the budget to 0.07-0.4% and matched the
  first solve's monitor rows, but at 60 s the window run projected 22.5 h to 1800 s (its step held to 6 ms by the cold
  fall outside the sash), past the 10 h cap on wall time, and both runs stopped.
- **The second solve** ran both rooms from rest to 300 s. Before it, the on-screen number was changed from the ankle
  temperature to the fresh air at the head: both rooms share the same extract and the window lets in more air, so a
  temperature alone mostly says the window lets in more air, and on temperature alone closing everything would win.
  **Its vent run is the vent run here.** **Its window run is not used**: its six porous bands were one 70 mm cell
  thick, and every face of a one-cell porous zone borders an open cell, so the face flux was hardly resisted while the
  cell velocity was. The window took in about 806 m³/h, nine times the calibrated 88, and the room was 84% outdoor air
  by 240 s. The vent's duct is 22 cells long and its flux and velocity agree to 0.0001%, so the vent run stands.
- **A short test** (0-10 s from rest) split the frame plane into seven 10 mm cells, nothing else changed: the face flux
  and the cell velocity inside every band agreed within 0.7%, and the intake was 89.9 and 90.2 m³/h at 5 and 10 s. A
  stock `porousBafflePressure` alternative failed at start-up and was not used.
- **The third solve** re-ran the window alone from rest to 300 s on that mesh (77,679 cells, the room's 44,731
  unchanged), with the second solve's dictionaries and fields remapped onto it. At 60 s the mid-band flux and velocity
  agreed within 0.7% in every band, the intake was 92.3 m³/h and the budget closed to 0.05%. 74 minutes of solving
  (14.8 wall-seconds per second of flow; the vent run took 55 minutes, 11.0).
- **The clip.** A first clip of 0-165 s was chosen from these runs by a rule written down before the solve; its fresh-air
  numbers read 0% for the first 5.9 s of an 11 s reel, too long, so both runs were continued to 20 minutes.
- **The continuation** restarted each run from its own 300 s write on the same partition to 1200 s, with nothing about
  the physics changed: only the end time, the volume writes kept and the section written every 2.5 s from 302.5 s. A
  replay of 240-241.25 s from each run's 240 s write first matched the original rows (the room's means to 1e-10 K). The
  clip's end was then set by a rule fixed before the continuation (the latest end at which one fresh-air line still
  moves 10% of the chart's axis over the clip's last 5 s; every end from 600 s passed), so the clip runs to 1200 s. The
  continuation took 4.0 h (window) and 2.4 h (vent); the 10 h cap on these runs closed at 8.8 h.

**From the study to this folder.** The study's own mesh and case scripts were not downloaded; the scripts here are
written for this folder and checked against the solved runs' files. `scripts/make_mesh.py` writes the study's
blockMeshDict; the solids are cut and the room's walls named by the study's `topoSetDict` and a patch split written
here (`template/system/topoSetDict.patches`, `createPatchDict.base`), and each run's opening is cut by its own
`removeOpening`, `patchSets` and `createPatchDict` (the study's). `scripts/split_frame.py` rebuilds the window mesh with
the frame in seven cells, as the study did by hand. `scripts/make_case.py` writes both runs' dictionaries and fields
from `scripts/design.json`, the study's design values, which `scripts/design.py` (its sizing script, notes reworded)
regenerates. `template/` holds the files copied as they are. `src/house94` is the library as in `newYearDoors`, whose
code is the study's (the copy here differs only in comments that name the cases). **The study's per-step monitor was a
compiled library whose source was not downloaded**; `template/system/monitors` is a coded function object written here
that computes the numbers this README reports, and `system/controlDict` includes it in place of the study's one line.
`scripts/extract_results.py` is new. The study's drivers (the run guards, the cost cap, the export of the sections) are
not here.

**Checked from this folder** on 14 Dec 2026, without running the solver:

- **Both meshes are the solved meshes, byte for byte.** `scripts/make_mesh.py` writes the study's blockMeshDict; with
  blockMesh, topoSet, subsetMesh, createPatch and, for the window, `scripts/split_frame.py`, the runs' `points`,
  `faces`, `owner`, `neighbour`, `boundary`, `cellZones`, `faceZones` and `pointZones` are byte-identical to the solved
  runs' (as kept with the study's restart check; the vent's compared decompressed), and decomposePar writes
  `processors2/constant/polyMesh` byte-identical to the solved runs' decomposition.
- `scripts/make_case.py` writes both runs' `constant/` (fvOptions, g, thermophysicalProperties, turbulenceProperties) and
  `system/` (fvSchemes, fvSolution, decomposeParDict, initialSamplingDict, topoSetDict and the opening dictionaries)
  byte for byte, and `controlDict` byte for byte but for the monitor's line, both the continuation's (0-1200 s) and,
  with `--phase 300`, the first solves' (0-300 s).
- The t = 0 fields were not downloaded. From `make_case.py`'s `0/`, postProcess writes **a t = 0 section (T, U, fresh)
  byte-identical to the study's** for both runs, so those three fields' cell values match in single precision; every
  boundary condition's type and settings match the solved runs' 240 s fields, and the outdoor total pressures match
  them to the last digit written. The starting p, p_rgh, k, ω, ν_t and α_t inside the domain are not compared.
- `src/house94` compiled against v2512; checkMesh passes (77,679 and 76,756 cells, non-orthogonality 0); every
  `layeredWall` patch starts from its steady profile with the same counts as the study's.
- `system/monitors` compiled (through postProcess) and, **on the study's 240 s fields, reproduces the solved runs' own
  per-step records at 240 s**: the ankle, head and room temperatures and the tracer at the head, ankles and over the
  room to within 2e-11, the vent's intake to 1e-6 of itself, and the window's intake through the frame's inner face,
  89.812 m³/h, to the study's reading from the same fields.
- `scripts/extract_results.py --study` on the study's joined per-step records wrote `results/`; its numbers are the
  study's (59.6 and 11.2% at the head, 18.8 and 20.1 °C in the room, 18.0 and 19.8 °C at the ankles, 88.6-89.2 m³/h).
  Its reader for `./Allrun`'s own runs was checked on those records rearranged into the monitor's format.

**`Allrun` has not been run end to end**: the solve, the monitor over a solve and `extract_results.py` on a fresh run
are untested here. `Allrun` runs each room 0-1200 s in one go, where the solved runs stopped at 300 s and were
restarted; the replay shows a restart repeats the run closely, and a rerun should agree with these results closely
but, in a buoyant turbulent flow started from rest, not to the last digit.

## Running it

You need [OpenFOAM](https://www.openfoam.com) v2512 or near it with MPI and `wmake`, and Python 3 with NumPy.

    cd cases/tiltWindowVsTrickleVent
    ./Allrun window
    ./Allrun vent
    python3 scripts/extract_results.py runs results

`Allrun` builds `src/house94` into `$FOAM_USER_LIBBIN` (`libhouse94.so`) and the uncut mesh into `runs/mesh` once.
`./Allrun --setup-only <run>` stops before the solve; `./Allclean` removes the runs and the build. Expect about 5 h
(window) and 3.5 h (vent) on two cores. Each run writes its section at 841 times (about 1.7 GB of VTK with the wall
faces) and a solver log of about 0.25 GB; the volume fields are kept every 60 s. `results/` holds tables only; no
fields, meshes, sections or logs.
