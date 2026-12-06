# New Year's midnight: both doors open, or the back door only

In Ireland the doors were opened at midnight on New Year's Eve "to let the old year out and the new year in". Most
accounts open the front and back doors together ("At midnight, front and back doors were flung open", a letter to the
Irish Times of 1 January 2025, which adds that "with the cost of heating oil, few of us dare to do so today"; "Upon the
stroke of twelve, they open the front and back doors", a 1930s Schools' Collection entry from Carrick-on-Shannon). A
Cork account opens the back door first, to let the old year out, and then walks to the front door to let the new year
in, and a California family of Latin American background keeps the same back-door-first custom. This case opens **the
same mid-terrace house on a freezing night, 0 °C outside with a light breeze onto the front door, for two minutes
from midnight: once with the front and back doors open together, once with only the back door open**, then shuts them
and follows the house to one hour. It is a vertical 2-D section through the front door, the hall, the living room and
the back door, with two radiators behind thermostatic valves, walls, floor and ceiling that store heat, the party
walls and the furniture as heat-storing surfaces in the air, and leaks. It gives no verdict on the custom.

    ./Allrun both    # front and back doors open 0-120 s, then shut, to 3600 s
    ./Allrun back    # the back door open 0-120 s (the front door shut throughout), then shut, to 3600 s

**The result.** **With both doors open the living room gets colder and takes longer to come back**: its air is at
**10.82 °C when the doors shut at 2:00, against 13.53 °C with the back door only**, from 20 °C at midnight, and it is
back within 1 °C of 20 °C (and stays there) at **9 min 04 s against 6 min 41 s**, 2 min 23 s sooner with the back door
only. The hall differs most: 6.73 °C at its lowest with the front door open against 14.58 °C with it shut, because then
the cold reaches the hall only through the living-room door. With both doors open the breeze drives a draught straight
through the house, **14.7 m³ in at the front and 15.7 m³ out at the back per metre of the house's width in two
minutes, against 17.7 m³ of air in the house**; with the back door alone the cold air comes in along the floor while
warm air leaves over its head, 9.0 m³ in and 9.4 m³ out. Both houses are back to 20 °C by about 15 minutes, the
radiators' valves overshooting them by half a degree, but their walls and furniture are still short of the heat they
gave up when the hour ends. Read [What it cannot](#what-it-cannot) before any number here, and note that **`Allrun` has
not been run end to end**.

## The house

x runs from the street into the house, y up from the floor; metres. One cell deep in z: everything is per metre of the
house's 5.0 m width.

| | | from |
|---|---|---|
| the section | front garden (x -1.74 to -0.24, open at its outer side and its top, 3 m high), front wall and door (-0.24 to 0), hall (0-2.0), partition with the living-room door (2.0-2.1), living room (2.1-7.1), back wall and door (7.1-7.34), back garden (7.34-8.84, open like the front); 2.5 m ceilings, the upper floor solid above them | ours |
| the doors | front and back doors 0.91 × 2.03 m, the living-room door 0.81 × 2.03 m and open throughout; each doorway a band of cells carrying its door's free area spread over the 5 m width as a Forchheimer resistance, F = 1/(L (C_d φ)²), C_d 0.6, φ the open fraction (0.182 for an open outer door, 0.162 for the living-room door), with no turbulence in the band; a shut outer door is a solid leaf over a 20 mm undercut that carries 50 cm² of leak (the door's gap and its share of the house's other cracks; φ 0.05) | ours for the leak |
| the air | 20 °C in the house and 0 °C outside at midnight, at rest, hydrostatic; perfect gas, cp 1005 J/kg K, μ 1.82e-5 Pa s, Pr 0.71 | |
| the breeze | Beaufort 2, 2.5 m/s at 10 m (the middle of 1.6-3.3 m/s), 1.08 m/s at 1 m by ASHRAE's profile; on the house as C_p ½ρV² with Swami and Chandra's wall-averaged +0.60 windward and -0.36 leeward: **+0.446 Pa on the front garden's open boundaries and -0.268 Pa on the back garden's**, the house starting at +0.089 Pa | as `crossVentilation` |
| the facades | 13 mm dense plaster (0.50 W/m K, 1.30 MJ/m³ K) on 100 mm heavyweight concrete block (1.33 W/m K, 2.0 MJ/m³ K), then one resistance of 0.6087 m² K/W to 0 °C outside: the wall (U 0.27), its door and window (2.2) averaged over the facade to U 0.86 (front) and 0.94 (back), the mean of the two back resistances. The shut doors' leaves are given the same construction | Irish TGD L 2002, Table 1; TGD L 2019 Table A1 and IES VE for the materials |
| the floor | 100 mm concrete slab (1.13 W/m K, 2.0 MJ/m³ K) over insulation to 0 °C, U 0.25 | TGD L 2002; IES VE |
| the ceiling | 12.5 mm plasterboard (0.16 W/m K, 0.80 MJ/m³ K) under the joist void and chipboard deck (0.3067 m² K/W) to the heated rooms above at 20 °C | IES VE; ISO 6946 |
| the partition | 12.5 mm plasterboard on studs, hollow (adiabatic) behind | ours: no Irish source was found for block internal walls; an earlier run of the same house with a plastered block partition gave the same living-room air to 0.01 K (Checks) |
| the party walls | out of the section, put back into every cell of the house's air: plaster on half of a 215 mm block wall (13 mm plaster, 107.5 mm block, adiabatic at the mid-plane with the heated neighbours beyond), 0.4 m² per m³ of air (two walls of a 5 m wide house) | ours, on the facade's materials |
| the furniture | the living room's contents as Johra, Heiselberg and Le Dréau's equivalent indoor content, **40 kg per m² of floor as a 4 cm slab** (600 kg/m³, 0.3 W/m K, 1400 J/kg K), both faces exposed: 16.7 m² per metre of section spread over the living room's cells below 1.2 m | Johra et al. 2017, Table 1 |
| the radiators | Stelrad Softline Compact K1, 600 mm high: **600 × 800 in the hall (784 W at ΔT 50) and 600 × 1000 in the living room (980 W)**, n 1.29, the smallest that covers each room's design loss at CIBSE's -3 °C outside (Belfast -3.2, London -3.0) and 21 °C inside with 70/50 °C water and 0.5 air changes an hour, each a lumped body with its steel and water (19.7 kg and 3.25 l per metre) fed at 70 °C, its heat put into the air of its box (hall x 0.60-1.40, living room 4.10-5.10, y 0.15-0.75; the air passes through the box) | Stelrad Softline brochure; CIBSE design conditions as quoted by MCS; the Salford Energy House report for 70/50 °C |
| the valves | `airingRadiatorValve`'s Danfoss RA 2000 head on an RA-N valve: proportional over 2 K, opening to 1.23 times the nominal flow, the head lagging the air at its position (5 cm beyond the radiator's end, 0.69 m up) by 10 minutes; each dial set so that its room holds 20 °C on this 0 °C night, the valves starting at 44% (hall) and 56% (living room) of their nominal flow | `airingRadiatorValve`; Xu, Fu and Di 2007 |
| the leaks | 0.4 air changes an hour as a heat sink on the house's air, n/3600 ρ cp (T - 0 °C), with the shut doors' undercuts making up EN 12831's minimum 0.5 | EN 12831 via h2x and MCS |

**Starting state.** The house is in its steady state at midnight: every wall, the floor and the ceiling hold their
steady profile between 20 °C air and their back temperature, the radiators give each room its night loss (69.95 W/m in
the hall and 113.94 W/m in the living room), the furniture and the party walls are at 20 °C.

**Why two minutes.** No source gives a closing time. The Carrick-on-Shannon household opens both doors on the stroke of
twelve, says the words and goes out on the doorstep; the Cork account walks from the back door to the front "with a
sense of pageantry"; in a Ballycastle (Co. Mayo) entry the doors are thrown open about ten minutes before twelve. Two
minutes is ours: the strokes, the walk, the words on the doorstep and the first greetings.

## The model

- **The section**: 61,826 cells with both doorways open (mesh A), 20 mm across the house (100 cells in the hall, 250 in
  the living room, 101 up to the door head and 24 above it), 20 mm in the walls' door passages, graded in the gardens
  to 48 mm at their ends and above 2.5 m; written directly as a polyMesh by `scripts/make_case.py`. The 'back' run takes
  the front door's leaf out of it from the start (mesh C, 60,614 cells); both runs take their leaves out at 120 s
  (mesh B, 59,402 cells).
- **The air** (`buoyantPimpleFoam`, OpenFOAM v2512): RANS k-ω SST with the buoyancy source (`buoyancyTurbSource`) and
  wall functions. Euler in time, maxCo 1, maxDeltaT 0.1 s, two outer and two pressure correctors, limitedLinear for U,
  h, k and ω; 8 ranks each, simple decomposition along x, collated. The open boundaries are total pressure
  (`prghTotalPressure`) with the breeze's offsets, the air coming in at 0 °C.
- **The walls, floor, ceiling, partition and door leaves** are `layeredWall` (`src/house94`): each face carries an
  implicit 1-D conduction through its layers with their heat capacity, coupled to the air by the CFD's own wall
  treatment, its back through a resistance to its back temperature or adiabatic. Layer temperatures are written with the
  fields and read back on a restart.
- **The party walls and the furniture** are `cellLayers`: the same 1-D conduction in every cell of a zone, as area per
  volume, exchanging heat with that cell's air through h = 2.5 W/m² K (ISO 6946's convective coefficient for horizontal
  heat flow).
- **The radiators** are `trvRadiator`: three lumped states, the valve's sensor, its flow and the radiator body, after
  Xu, Fu and Di (2007); the body gives Q50 (ΔT/50)^n to its room's mass-mean air and takes the water's heat through an
  effectiveness 1 - exp(-KA/(c q)). The states are written at each field write (`postProcessing/<radiator>/state_<t>`)
  and read back on a restart. **There is no radiation between surfaces, so all of the radiators' heat goes into the
  air.**
- **The leaks** are `infiltration`, and `houseBudget` writes the house's heat budget every step
  (`postProcessing/budget`): each room's mass-mean air, every surface's heat and stored heat, the radiators' and the
  leaks' heat, and its closure.
- **The monitors**: a coded function object (`system/monitor94`, compiled when the solve starts) writes the flow and
  enthalpy each way through each doorway plane, the rooms' volume means and the room surfaces' heat every step
  (`postProcessing/monitor94/monitor.csv`). The section and the room surfaces are written as VTK every 0.5 s to 180 s and
  every 7.5 s after. `smoke` is a passive tracer of the outdoor air (1 outside, 0 in the house), carried along; it
  changes nothing.
- **The doors shut at 120 s** (`Allrun`): the run's 120 s write is reconstructed, topoSet and subsetMesh take the
  leaves' cells out of a copy of it (mesh A or C to mesh B), the exposed faces go into the frontLeaf and backLeaf
  patches, and `scripts/leaves.py` gives them the facade's `layeredWall` starting from its steady profile and no flow
  through them. Every kept cell's values and every existing wall face's layers carry over unchanged. The fvOptions then
  put the outer doorways' resistance on their undercuts only, and the solve restarts from the 120 s write on mesh B,
  the radiators reading back their 120 s states.
- **Fields are written in ASCII**: `layeredWall`'s nested `layers` list does not read back from a binary field.

## Results

`results/<run>/history.csv` and `results/summary.json` are `scripts/extract_results.py` on the solved runs' monitors:
the rooms' mass-mean air (the hall, the living room, its air below and above 1.2 m, the house), the living room's
coldest and warmest cell, the flow each way through each doorway, and the radiators', party walls', furniture's,
surfaces' and leaks' heat, every second to 300 s and every 10 s to 3600 s; and the lowest air, the recovery times and
the air through each doorway over the two open minutes. The other tables are the study's own:
`<run>/temperature_report.csv` (the rooms at 24 times), `<run>/door_flows_report.csv` (the flow and heat each way through
each doorway), `<run>/heat_and_storage_report.csv` (every surface's heat and stored heat, the radiators' output, valve
opening, body temperature and water heat) and `energy_balance.csv` (the hour's heat budget). Every number is per metre
of the house's width.

| living room's air, °C | 0:30 | 1:00 | 2:00 (doors shut) | 3:00 | 5:00 | 10:00 | 15:00 | 30:00 | 60:00 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| both doors | 16.74 | 13.49 | **10.82** | 12.81 | 15.99 | 19.33 | 20.26 | 20.75 | 20.18 |
| back door only | 17.31 | 15.51 | **13.53** | 15.95 | 18.05 | 19.94 | 20.47 | 20.67 | 20.20 |
| **hall's air, °C** | | | | | | | | | |
| both doors | 11.56 | 8.71 | 6.73 | 11.53 | 15.44 | 19.43 | 20.55 | 21.04 | 19.92 |
| back door only | 19.21 | 17.43 | 14.74 | 15.73 | 17.79 | 20.06 | 20.73 | 20.75 | 19.97 |

| | both doors | back door only |
|---|---:|---:|
| living room's lowest air (at 2:00) | 10.82 °C | 13.53 °C |
| the same, volume mean | 10.93 °C | 13.64 °C |
| living room back within 2 K / **1 K** / 0.5 K of 20 °C, and staying | 7:11 / **9:04** / 41:18 | 4:56 / **6:41** / 37:05 |
| hall's lowest air | 6.73 °C (2:00) | 14.58 °C (2:12) |
| hall back within 2 K, and staying | 7:28 | 5:17 |
| through the front door in 0-2:00, in / out | 14.68 / 1.91 m³ | 0.11 / 0 m³ (its undercut) |
| through the living-room door, into / out of the living room | 13.02 / 0.17 m³ | 3.21 / 3.07 m³ |
| through the back door, in / out | 2.57 / 15.66 m³ | 9.04 / 9.39 m³ |
| the house's air | 17.70 m³ | 17.70 m³ |

**How the cold comes in.** With both doors open, cold air runs in along the hall floor from the first second (the hall's
coldest cell is 4 °C at 2 s) and on into the living room, and warm air leaves at the back and, a little, over the front
door's head. With the back door alone the hall's air stays at 20 °C for the first 10 s; the cold sinks in along the
living room's floor from the back door (the living room's coldest cell is 0.04 °C at 3 s), and warm air leaves over it;
the hall cools only through the living-room door, which exchanges 3.2 m³ each way. In both runs the living room's air
below 1.2 m falls much further than above it (6.81 against 14.58 °C at 2:00 with both doors open).

**The recovery.** When the doors shut, the valves are already full open in the 'both' house and opening in the other
(at 2:00 the hall's valve is at 1.23 and 0.82 times its nominal flow, the living room's at 1.23 and 1.17), and the
living room's radiator gives 158 against 145 W/m, against its 114 W/m at midnight. The heat that brings the air back
comes mostly from what the room's contents and surfaces stored: from 2:00 to the 1 K recovery, the heat into the air
above its midnight rate is 46-48% from the furniture, 22-27% from the walls, floor and ceiling, 15-19% from the party
walls and 10-13% from the radiators (the study's report; not in this folder). The heads' 10-minute lag keeps both
valves open long after the air is back, so both houses overshoot, the living rooms to 20.76 °C at 28 minutes ('both') and 20.72 °C at 25 minutes
('back') and the halls to 21.10 and 20.96 °C, and come down to 20.18 and 20.20 °C at the hour. That overshoot is why the
0.5 K recovery comes only at 37-41 minutes, and why the hall in the 'both' house, above 21 °C from 21 to 31 minutes, is
not counted back within 1 K until 31 minutes (`summary.json`); the 2 K times above avoid it.

**The hour's heat** (`energy_balance.csv`, kJ per metre of width; × 5/3600 for kWh in the 5 m house). Through the
doorways and undercuts over the hour: 366.9 with both doors against 249.8 with the back door only (0.51 against 0.35
kWh). The radiators give 687.6 against 642.0 (0.95 against 0.89 kWh), the leaks take 166.1 and 169.0 and the walls'
backs 446.2 and 452.3. At 3600 s the walls, floor, ceiling, party walls and furniture still hold 295.5 and 231.7 kJ/m
less than at midnight (0.41 and 0.32 kWh for the house): the air is back in minutes, the solids not within the hour.

**Checks** (from the study's own checks; the check files are not in this folder). The heat budget, the air's energy
and every store against the radiators' heat less every loss, closes to -0.210% ('both') and -0.061% ('back') of the
heat moved over the hour (`energy_balance.csv`). The 'both' run repeats an earlier run of the same house that differed
only in a plastered block partition: 10.817 °C at 2:00 in both, the 1 K recovery 0.6 s apart. The back door's exchange,
9.0 m³ in per metre or 45 m³ for the house in two minutes, is below the single-doorway formula's Q = (C_d/3) W √(g H³
ΔT/T), which with C_d 0.6, the 0.91 × 2.03 m door and 20 K gives 0.44 m³/s, 53 m³ in two minutes if the house stayed at
20 °C; the house cools as it goes, so the solve's smaller figure is the expected direction. No air in the living room
goes below 0.01 °C; the coldest cell in the whole house reaches -0.002 °C, a numerical undershoot of 2 mK at the cold
front. The doors' closure kept every cell's values and every surviving wall face's layers exactly (largest difference
0), and a 120-125 s restart test of each run from its closed 120 s write (wall layers, party-wall and furniture layers
and radiator states all read back, the 5 s budget within 0.8%, steps smooth) passed before the production runs went on.
There is no mesh-independence study.

## What it cannot

- **It is a 2-D section, per metre of the house's width.** It stands for a 5 m wide terrace house in which every door,
  wall and room runs the full width, so air cannot move across the width: a real 0.91 m door makes a local jet that
  spreads into the hall, and here each door is a band carrying its free area spread over 5 m. The volumes and heats are
  per metre and scale to the house only as far as that holds. There are no stairs, no upstairs air and no other rooms.
- **The breeze's direction is fixed onto the front door**, as a steady pressure difference across the house (+0.446 Pa
  front, -0.268 Pa back) from wall-averaged coefficients, with no gusts and no wind blowing in the gardens. A breeze from
  the back would favour the other run, a calm night would leave only the doors' buoyant exchange, and a stronger wind
  would drive more air through.
- **The doors shut at once at 120 s**, by taking the leaves' cells out of the mesh and restarting, not by a door
  swinging: there is no pumping of a closing door, the leaves appear at the facade's steady temperature profile, and the
  air that was in the leaves' cells (0.96 m³ per metre in 'both', 0.48 in 'back', outside the house's rooms) is dropped.
  The leaves are given the facade's construction, not a door's. The 50 cm² of leak under each shut door is ours.
- **The radiators are a valve model and a lumped body**, not resolved panels: the heat goes into the air of a box,
  through which the air passes; the valve is a proportional control with a 10-minute head, set so that each room holds
  20 °C on this night; the boiler always supplies 70 °C. **There is no radiation between surfaces**, so the radiators'
  heat goes into the air and the cold surfaces warm only by the air.
- **The two minutes are reasoned, not sourced**; no person stands in the doorways, and nothing else in the house (a
  kitchen, people, appliances) gives heat.
- **The construction** is one masonry house built to Ireland's 2002 rules; a lighter or older house would cool and
  recover differently. The furniture is a survey's equivalent mass, not a room's inventory.
- **`Allrun` has not been run end to end** (below).

## Sources

The custom:
- Enda Cullen, "New Year customs", letter, The Irish Times, 1 January 2025,
  https://www.irishtimes.com/opinion/letters/2025/01/01/new-year-customs/
- Shane Lehane, "'Hunger out, plenty in': New Year's Eve traditions and lore in Cork", Echo Live, 28 December 2025,
  https://www.echolive.ie/nostalgia/arid-41756357.html
- The Schools' Collection (1937-39), National Folklore Collection of Ireland, on duchas.ie: Carrick-on-Shannon,
  https://duchas.ie/en/cbes/4649684/4646598; Ballycastle, Co. Mayo, https://duchas.ie/en/cbes/4428026/4369429; Belcarra,
  Co. Mayo, https://duchas.ie/en/cbes/4427830/4348114; Leac Dhearg, Co. Galway, https://duchas.ie/en/cbes/4569049/4566654/4573087
- USC Digital Folklore Archives, "Let the old year out and the new year in", 15 May 2013, https://folklore.usc.edu/?p=23228
  (read from the Wayback Machine's copy)

The house:
- Stelrad, Softline Series brochure (2016), Softline Compact technical data at 75/65/20 °C (EN 442),
  https://stelrad.com/wp-content/uploads/2015/11/18826-Stelrad-Softline-Series-LoRes.pdf
- H. Johra, P. Heiselberg and J. Le Dréau, "Numerical analysis of the impact of thermal inertia from the furniture /
  indoor content and phase change materials on the building energy flexibility", Building Simulation 2017,
  https://doi.org/10.26868/25222708.2017.012 (Table 1, equivalent indoor content); and the same authors in Energy and
  Buildings 2019, https://doi.org/10.1016/j.enbuild.2018.11.012
- Ireland, Building Regulations 2002, Technical Guidance Document L, Table 1 (walls 0.27, ground floors 0.25, doors and
  windows 2.20 W/m² K), https://assets.gov.ie/100402/d3673995-e327-4c52-ba0c-65da60839853.pdf; and TGD L 2019, Table A1
  (block, plaster and plasterboard), https://assets.gov.ie/100375/d4bdf0b8-8f0b-42ab-809f-7f488fe31d33.pdf
- IES VE, Table 6, thermal conductivity, specific heat capacity and density,
  https://help.iesve.com/ve2021/table_6_thermal_conductivity__specific_heat_capacity_and_density.htm
- MCS Heat Load Calculator, design conditions (CIBSE Guide A, -3 °C at Belfast and London; 21 °C living rooms) and
  ventilation rates (0.5 an hour), https://heatloadcalculator.mcscertified.com/docs/reference-sources/design-conditions
  and .../ventilation-rates
- University of Salford / Nesta, Salford Energy House boiler flow temperature testing, initial report (2022): radiators
  sized for 70 °C flow and 50 °C return, https://media.nesta.org.uk/documents/UoS_Nesta_Energy_House_Initial_Report_-_FINAL_2022-10-08.pdf
- ISO 6946:2007, Table 1, conventional surface resistances (iteh.ai sample),
  https://cdn.standards.iteh.ai/samples/40968/eef030b005bd4146b90cddaf78c64f06/ISO-6946-2007.pdf; and AixLib's
  HeatConvInside for ISO 6946's convective coefficients (2.5 W/m² K horizontal),
  https://build.openmodelica.org/Documentation/AixLib.Utilities.HeatTransfer.HeatConvInside.html
- h2x Engineering, "Designing to BS EN 12831-1:2017", for EN 12831's minimum 0.5 air changes an hour in living rooms,
  https://www.h2xengineering.com/blogs/designing-to-bs-en-12831-12017-h2x-step-by-step-guide/
- The valve (Danfoss RA 2000 data sheet; Xu Baoping, Fu Lin and Di Hongfa, "Simulation on hydraulic heating system of
  building under the control of thermostat radiator valves", Building Simulation 2007): `cases/airingRadiatorValve` and
  its sources. The breeze (ASHRAE's wind profile as the EnergyPlus Engineering Reference gives it; M. V. Swami and S.
  Chandra, ASHRAE Transactions 94, 1988): `cases/crossVentilation` and its sources.

The pages were read in December 2026.

## How the case got here

Both runs were solved on our machine with OpenFOAM v2512 on 8 cores each: the two open minutes in about 9 minutes of wall
time, the hour after the doors shut in about 1.7 hours. Each run's 120 s write was closed as above, and a copy of each
closed write was run from 120 to 125 s as a restart test before the run went on. The animation that goes with this case
also needed the section more often than every 7.5 s after 3:00; for that, a copy of each run was restarted from its
closed 120 s write to 901 s with one more sampler (`./Allrun --replanes <run>`), and its planes from 120.5 to 180 s and
from 187.5 to 240 s were identical, cell for cell, to the original run's. **That re-run is for the animation only**: it
changes nothing in the results here, which are all from the original runs.

**From the study to this folder.** `scripts/make_case.py` gathers the study's mesh writer and case dressing in one file
(mesh A, the zones' cell lists, the doorway face zones, the t = 0 fields, the fvOptions for the open and shut doors and
the controlDicts); `template/` holds the other dictionaries as the solved runs have them, and
`template/system/topoSetDict.thermal` the radiator and furniture zones. `scripts/leaves.py` is the study's handling of the
faces a leaf exposes, at t = 0 ('back') and at 120 s. `src/house94` is the study's boundary-condition, source and
budget library; only its header comments differ. `scripts/extract_results.py` is new. The study ran each rank pinned to a
core through a wrapper and watched both runs from a driver that also ran the restart tests; `Allrun` runs plain `mpirun`.

**Checked from this folder** on 6 Dec 2026, without running the solver: `src/house94` compiles with `wmake`, and
`./Allrun --setup-only` sets up both runs. `scripts/make_case.py` writes mesh A's points, faces, owner, neighbour,
boundary, faceZones and pointZones and all nine fields in `0/` of the 'both' run byte for byte; topoSet's cellZones and
cell sets match the solved run's in content (written gzipped here, uncompressed in the study, because this case's
controlDict has writeCompression on when topoSet runs). For 'back', topoSet, subsetMesh and `leaves.py` give mesh C
(every polyMesh file and cell set, gzipped, byte for byte) and its nine `0/` fields byte for byte. Replaying the door
closure on each run's saved pre-closure 120 s write (`make_case.py --stage closework`, topoSet, subsetMesh,
`leaves.py close`) gives every file of the solved run's closed 120 s write (38 field files and `uniform/`) and mesh B
byte for byte. `constant/` (fvOptions open and shut, g, thermophysicalProperties, turbulenceProperties) and `system/`
(fvSchemes, fvSolution, decomposeParDict, initialSurfaces, monitor94, the topoSetDicts) match byte for byte; the
controlDicts of the closure copy, the shut doors and the re-run differ only in the abort function object's file, which
named the study's own folder and is the relative `STOP_AT_NEXT_WRITE` here; the study kept no copy of the open doors'
controlDict, which the same writer gives with startTime 0, endTime 120 and no purging. `checkMesh` passes on meshes A, C and B (61,826, 60,614 and
59,402 cells), and the t = 0 section and `decomposePar` ran on A and C. **`Allrun` has not been run end to end**: the
solves, the closure step inside `Allrun` after a fresh solve, the first compilation of the coded monitor and
`extract_results.py` on fresh runs are untested here. A rebuilt run should agree with these results closely but, in a
buoyant turbulent flow, not to the last digit.

## Running it

You need [OpenFOAM](https://www.openfoam.com) v2512 or near it with MPI and a compiler (for `src/house94` and the coded
monitor), and Python 3 with NumPy.

    cd cases/newYearDoors
    ./Allrun both            # [nProcs]: 8 by default
    ./Allrun back
    python3 scripts/extract_results.py
    ./Allrun --replanes both # optional, for an animation only

`./Allrun --setup-only <run>` stops before the first solve; `./Allclean` removes the runs. Each run writes its volume
fields at 120 s and every 120 s after (the last three kept, and the open doors' 120 s write as `meshA120/`), its monitors
every time step (about 300 MB) and about 820 VTK sections and as many surface files. `results/` holds tables only; no
fields, meshes, sections or logs.
