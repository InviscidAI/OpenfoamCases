# Inside a masonry heater: contraflow channels or a single bell

Masonry heater builders argue over what should happen to the hot gas after it leaves the firebox. In a contraflow
heater it is forced: "the fire burns in a central firebox, and up through a gas slot to a secondary combustion chamber.
At the top, the fire is split into two streams, which travel down inside the heat exchange channels built into either
side", in a contraflow core maker's words, the design being "generally accepted as the simplest and one of
the most efficient of all masonry heater designs". In a bell heater it is free: "The hottest gases accumulate at the top of a
bell. The coldest gases, being the heaviest ones, accumulate at the bottom of a bell", and the cooled gas leaves low
(Igor Kuznetsov, the bell's designer, on the Masonry Heater Association's site). The association's testing lead, asked
about emissions, found that "it doesn't seem as if the particulars of the heat exchange system have much effect". This
case lights the same fire in the same firebox of two heaters of the same size and the same masonry, **a contraflow and a
single bell that differ only by the contraflow's two inner walls over the firebox**, and follows the gas and the heat it
leaves in the masonry over the fire's first 45-60 minutes. It is a 2-D section through each heater's middle, solved for
the gas and the masonry together. It is about where the gas goes and where the heat lands during the fire, not the hours
after it, efficiency, draft, emissions or cost.

    ./Allrun contraflow   # 0-3,600 s
    ./Allrun bell         # 0-2,700 s, where the solved run was stopped (see below)

**The result.** **The gas leaves the two fireboxes alike and goes into the chimney hotter from the bell.** From 10 min on
the gas coming up the gas slot is 880-983 °C in both, within 3 K of each other at every time below. The gas going into
the chimney (the mass-weighted mean over the two exits) is **441.0 °C (826 °F) from the contraflow and 480.6 °C (897 °F)
from the bell at 45 min**, the bell 30-40 K hotter from 10 min on; the contraflow reaches 463.7 °C (867 °F) at 60 min.
**The heat lands in different places**: by 40 min the contraflow's masonry has taken 56.0 kWh per metre of section depth
and the bell's 54.7, and **33.0% of the contraflow's against 26.1% of the bell's lands above the firebox roof**, in the contraflow's two inner walls and upper chamber; the bell's outer walls lose more heat to the room (1,246
against 1,167 W/m at 45 min). **The bell holds a hot pool under its roof**, its top 50 mm at 752 °C against 481 °C at its
exits at 45 min, the hot layer reaching 0.82 m down from the roof, which is what bell builders say it does. Read
[What it cannot](#what-it-cannot) before any number here: **both chimney temperatures run above every source's maximum**,
most likely because a 2-D section leaves out the passages' front and back walls, so **the difference between the heaters
is the more defensible reading, and even its size is uncertain**; **the bell was stopped at 45 min**; and `Allrun` has not
been run end to end.

## The two heaters

x runs across the heater from its left face, y up from the floor; metres. Every rectangle is in
`inputs/heater_geometry.json`, every edge on a 25 mm line.

| | contraflow | single bell | from |
|---|---|---|---|
| the box | 1.10 m wide, 0.60 m deep, 1.80 m tall; 0.10 m outer walls, a 0.125 m base and a 0.125 m top slab; the gas spaces run the inner depth of 0.40 m | the same | ours, inside the sources' ranges (BIA fireboxes 0.30-0.45 m wide, MHA's 250 mm average wall, VTT's typical 1,500 kg) |
| firebox | x 0.375-0.725, y 0.25-0.80 on a 0.125 m hearth, the grate (0.20 m) in its floor; a 0.10 m gas slot through its roof, x 0.50-0.60, up to y 0.925 | the same | BIA TN 19E, Heat-Kit manual; Kuznetsov's firebox orifice no lower than "the twelfth row", about 0.84 m |
| after the slot | an upper chamber 0.35 m wide up to the top slab (y 1.675); over two 0.15 m inner walls (crossovers 0.40 m tall, y 1.275-1.675); down two 0.125 m side channels, 1.55 m tall | one open chamber 0.90 m wide and 0.75 m tall above the firebox roof (y 0.925-1.675), running down beside the firebox in two 0.125 m side spaces | BIA TN 19E ("at least 3 in. (75 mm) wide"); Kuznetsov's bell, "a volume restrained by a continuous wall from the sides and from above" |
| exits to the chimney | the feet of the two side channels, x 0.10-0.225 and 0.875-1.00 at y 0.125 | the same openings | |
| gas space in the section | 0.975 m² | 1.080 m² | |
| masonry | 1,596 kg (the whole box) | 1,512 kg, 5.3% less, because the inner walls are gone; nothing was thickened to make up for it | 2,000 kg/m³, 1,000 J/kg K, 1.2 W/m K |

The bell is the contraflow without its two inner walls, which is how the masons' association describes the difference
on its 2006 test heater: "When these slots are plugged on this particular heater, it becomes a contraflow heater". One
typical layout of each: no double bell, no multi-pass channels, no bake oven.

**The firing, the same in both** (`scripts/firing.py`). 16 kg of air-dried wood at 4.1 kWh/kg. The heat rises from
nothing at lighting to 50.8 kW at 10 min and is held there through the hour (12.4 kg/h at the peak). 65% of it goes into
the gas in the lower firebox (x 0.375-0.725, y 0.25-0.60) and 35% into the firebox lining's first 25 mm as the flame's
radiation (our split). The combustion air is
0.028 kg/s at 18 °C through the grate from lighting (11.7 kg of air per kg of wood; VTT: 9-12 kg/kg). Both heaters start
at a uniform 45 °C, a heater in daily use that still holds some of the day before's fire, near the surface temperatures
builders report a day after a firing.

## The model

- **The section**: the vertical plane through the heater's middle, parallel to its front, 1 m deep and one cell thick,
  so every heat and flow is per metre of depth; the firing's whole-heater values are divided by the 0.40 m inner depth
  (127 kW/m at the peak, 0.07 kg/s/m of air). Multiply per-metre heat by 0.40 for the heater. 12.5 mm square cells from
  one blockMesh block, split into a gas region (6,240 cells contraflow, 6,912 bell) and a masonry region (6,432 and
  5,760) by `scripts/make_mesh.py`; 9.3 m (contraflow) and 7.9 m (bell) of gas-masonry wall per metre of depth.
- **Gas and masonry together** (`chtMultiRegionFoam`, OpenFOAM v2512): the gas is air (JANAF, Sutherland, perfect gas),
  RANS k-omega SST with the buoyancy source term (`buoyancyTurbSource`); the masonry conducts and stores heat. The wall
  between them is `compressible::turbulentTemperatureRadCoupledMixed`, the gas's radiative flux passed into the masonry.
- **Radiation**: the gas radiates and absorbs as one grey band, fvDOM with 32 directions in the plane, every wall grey
  and diffuse at 0.9. One absorption coefficient per gas space from Hottel's mean beam length (L = 3.6 A/P of the space's
  section) and a flue-gas emissivity of about 0.075 over 0.2 m growing as √L: 0.29 1/m in the firebox and slot, 0.27 in
  the contraflow's upper chamber, 0.35 in its crossovers and channels, 0.21 in the bell's open chamber and 0.39 in its
  side spaces (approximate, the same rule for both). A transparent gas sent an earlier build's gas up the chimney at
  about 570 °C. The radiation is solved once every second of flow (`scripts/radiation_clock.foam`), and its flux into the
  masonry is under-relaxed at each update (0.4 of the new value, 0.6 of the last): without it a solve from lighting crashed
  near 950 K, the wall's face temperatures swinging hot and cold between updates.
- **The fire**: two `scalarSemiImplicitSource` terms from the firing table, 65% into the fire zone's gas and 35% into
  the 25 mm lining behind the firebox's own faces. No combustion, no flame: the gas is air with heat added.
- **Boundaries**: the air comes in at the grate at 18 °C and 0.07 kg/s/m; the two exits are at a fixed pressure
  (`prghPressure`), so the chimney's draft is not solved. The outer faces lose heat to an 18 °C room by convection (3
  W/m² K) and radiation (emissivity 0.9); the base sits on the floor, adiabatic. The gas starts at rest at 45 °C with an
  isothermal hydrostatic pressure.
- **Numbers**: Euler in time, maxCo 2, maxDi 10, maxDeltaT 0.25 s, one outer corrector and two pressure correctors
  (time steps of 0.005-0.009 s once the fire is up); limitedLinear for U and h, upwind for k and ω. 4 ranks each, scotch, collated.
- **The monitor** (`scripts/metrics.foam`, a coded function object) writes `postProcessing/metrics/history.csv` every 2.5 s:
  the fire's heat, the grate's and exits' flows and outgoing-mass-weighted temperatures, the gas-slot temperature
  (weighted by its upward flow), the heat into the walls above and below the firebox roof (y = 0.925 m) by convection and
  radiation, the outer loss, the energy integrals for the budgets, the gas and masonry extremes, the passages' mean gas
  temperatures, each space's mean and hottest wall, 25 mm horizontal gas layers above the firebox roof, and bounds. It
  reads the bell's wall rectangles when the case holds a file named `BELL`. Sections of both regions and the gas side of
  the wall are written as VTK every 2.5 s.

## Results

`results/summary.txt`, `results/comparison.csv` (both heaters at 5, 10, 15, 20, 30, 40, 45 and 60 min),
`results/exit_windows.csv` (300 s means) and `results/<heater>/history.csv` (every 10 s) are `scripts/extract_results.py`
on the solved runs' monitors. Heat is per metre of section depth.

| | 5 min | 10 min | 20 min | 30 min | 40 min | 45 min | 60 min |
|---|---:|---:|---:|---:|---:|---:|---:|
| gas up the slot, contraflow, °C | 518.1 | 882.8 | 903.2 | 929.2 | 951.0 | 960.4 | 983.2 |
| gas up the slot, bell, °C | 514.7 | 880.0 | 904.5 | 930.6 | 952.3 | 961.8 | |
| into the chimney, contraflow, °C (°F) | 242.1 (468) | 347.8 (658) | 385.6 (726) | 411.5 (773) | 431.7 (809) | **441.0 (826)** | 463.7 (867) |
| into the chimney, bell, °C (°F) | 258.8 (498) | 378.3 (713) | 419.8 (788) | 448.5 (839) | 471.0 (880) | **480.6 (897)** | |
| masonry has taken, contraflow, kWh/m | 1.83 | 8.06 | 24.78 | 40.73 | 56.04 | 63.49 | 85.16 |
| masonry has taken, bell, kWh/m | 1.78 | 7.87 | 24.25 | 39.83 | 54.74 | 61.98 | |
| of it above the firebox roof, contraflow | 29.2% | 31.3% | 31.5% | 32.2% | **33.0%** | 33.4% | 34.5% |
| of it above the firebox roof, bell | 23.5% | 25.2% | 25.2% | 25.6% | **26.1%** | 26.4% | |
| outer loss to the room, contraflow / bell, W/m | 987 / 987 | 944 / 944 | 899 / 901 | 929 / 947 | 1,062 / 1,115 | 1,167 / 1,246 | 1,620 / |

"Masonry has taken" counts the heat the gas gives the walls by convection and radiation and the flame's share put
straight into the lining; the share above the roof is of that total (`results/builder_table.csv`, the study's own table,
gives it also as a share of the gas-to-wall heat alone: 61.4% against 49.7% at 40 min). The 300 s mass-weighted means of
the gas into the chimney are 377.8 and 410.9 °C over 900-1,200 s and 436.4 and 476.0 °C over 2,400-2,700 s (contraflow,
bell); every value is in `results/exit_windows.csv`.

**Where the heat goes.** Of the 84.6 kWh/m the fire released by 45 min, the contraflow's masonry took 75.0% and the
bell's 73.2%; the gas carried 22.0% and 24.1% into the chimney; and 2.8% and 2.5% left as radiation through the open
grate and exits. The masonry is still warming only at its faces: its mean is 157 °C (contraflow) and 167 °C (bell) at 45
min, its hottest point 811-813 °C on the firebox roof beside the slot in both. The firebox walls average 739-740 °C at
45 min in both; past the slot the contraflow's inner walls average 402 °C, its upper chamber's walls 379 °C and its side
channels' 226 °C, against 383 °C under the bell's roof and 220 °C in its side spaces (`history.csv`, `*_wall_mean_C`).

**The flow.** The contraflow splits its gas 50/50 between its two channels throughout. The bell's flow leans to one side
and switches: 53.6/46.4 at 10 and 20 min, 46.3/53.7 at 40 min (`builder_table.csv`). Both exits flow outward on every
monitor row after the first 10 s.

**The bell's hot pool** (`results/bell/hot_layer.json`, `horizontal_profile_2700s.csv`). Horizontal means over the bell's
chamber, from the saved sections: the top 50 mm is 409 °C against 259 °C at the exits at 5 min and 752 °C against 481
°C at 45 min, and the layer between them (where the mean crosses the midpoint) reaches 0.81-0.85 m down from the roof,
about the depth of the chamber above the firebox roof (0.75 m), at each saved time from 5 min.

**Did the two come out alike?** A test set before the solve compared them over 1,050-1,200 s and would have stopped both
runs if all three were close: the share of the gas-to-wall heat taken above the firebox roof (58.4% against 47.2%; alike
under 5 points), the gas into the chimney (654.9 against 688.5 K; alike under 20 K) and the mean gas in the side
passages, the same rectangles in both (721.1 against 759.7 K; alike under 30 K). None was (`results/alike_check.json`).

**Checks** (`results/energy_budget_5min.csv`, `results/<heater>/budget_total.json`, `results/tests.json`,
`results/mesh_audit.json`, from the study's own report). The gas's energy budget, counting the radiation that leaves
through the open grate and exits, closes within 0.51% (contraflow) and 0.60% (bell) in every 300 s window and to 0.114%
and 0.102% over the whole run; without that radiation it is open by 6.1% and 4.0%, which is its size. The masonry's
closes within 0.68% and 0.72% in every window. The fire's sources gave their set heat to within 1e-11 with flow,
radiation and conduction off; fvDOM's boundary flux matched the gas's emission minus absorption within 0.05%
(contraflow) and 0.25% (bell) with the gas held at 1,000 K and the walls at 400 K. A bell run from lighting with maxCo 1
and two outer correctors differed from the production setting (maxCo 2, one) by 0.7 K at the slot, 0.2 K at the exits
and 0.05% in the wall heat. No wall face was ever more than 0.08 K hotter than the hottest gas on the same monitor row.
An earlier build of this geometry found the 25 mm mesh within 18 K and 1.6% of the heat into the masonry of the 12.5 mm
mesh; there is no finer mesh here.

## What it cannot

- **Both chimney temperatures are too hot to be real.** From 622 s (contraflow) and 515 s (bell) the gas going into the
  chimney stays above **350 °C (662 °F), the maximum chimney entry temperature in the Masonry Heater Association's
  definition of a masonry heater**, in both heaters, and by 45 min it is 441 and 481 °C; the typical figure is **177 °C
  (350 °F)** ("a typical exit temperature from the heater into the chimney", the association's workshop notes), which a
  heater reaches as a whole firing averages out. The gas leaving the firebox, 880-983 °C from 10 min, is inside the sources' 815-1,060 °C, so the excess builds up after the slot. **The
  most likely reason is the 2-D section, which leaves out the passages' front and back walls**: in the real 0.40 m deep
  heater those walls add 51% (contraflow) and 71% (bell) to the wall the gas passes after the slot, and the gas gives
  them heat it here carries up the chimney.
- **So the difference between the heaters is the more defensible reading, not the absolute temperatures**: the same
  firebox, fire, mesh and model, the missing walls biasing both the same way. Its direction holds in every 300 s window.
  Its size does not hold as well: the section leaves out more of the bell's wall than of the contraflow's, and a first-order
  estimate from the solved wall heat (the gas after the slot treated as a heat exchanger whose wall grows by those
  fractions; outside this folder's scripts, not a 3-D result) puts the chimney gas at about 355 °C (671 °F) and 374 °C
  (705 °F) at 45 min, near the association's maximum, and shrinks the bell's lead from 71 °F to about 34 °F. Read the
  bell's hotter chimney as a direction, and its size as perhaps half model.
- **The bell's run ends at 2,700 s (45 min); the contraflow's ran to 3,600 s.** A stop set before the solve ended a run
  at 2,700 s if its mass-weighted chimney gas over 1,800-2,700 s averaged above 450 °C, as a sign the model was running
  too hot to trust past that. The bell's averaged 465.3 °C and stopped; the contraflow's 426.7 °C did not. The two are
  compared to 45 min; the contraflow's last 15 min are in its history and in the table's last column.
- **It is a 2-D section**, as if the spaces ran the full inner depth without corners, the door or the base run to the
  chimney. The section holds 804 kg (contraflow) or 720 kg (bell) of masonry scaled to the 0.40 m depth; the front and
  back walls' storage and their conduction through the depth are not in it.
- **No combustion and no flame**: a set heat release and air flow, the gas taken as air, its radiation one grey band
  rather than CO₂ and water vapour's spectrum, the absorption coefficients estimated. Kuznetsov's "dry joint" (a slot of
  2-3 cm in the firebox wall letting the bell's cooler gas back into the firebox) is not drawn. The chimney's draft is not
  solved: the exits are at a fixed pressure and the air flow is set.
- **The first hour only**, from a uniform 45 °C: not a whole firing, not the hours after it when a heat-storing heater
  gives most of its heat, not a heater's real daily state. Nothing here is an efficiency, a rating or a certification.
- **The room is not here**: how the heat leaves the heater's skin is the outer loss to an 18 °C room through a fixed
  film, nothing more.

## Sources

- Masonry Heater Association, masonry heater definition ("maximum chimney entry temperature of 350C (662F)"),
  https://www.rumford.com/MHAdef.html
- Masonry Heater Association, Bell heater construction and emission, workshop outline, Oct 2009 ("350 ºF is a typical
  exit temperature from the heater into the chimney"), https://www.mha-net.org/docs/committee-reports/Education/Workshop_outline_Oct09.pdf
- I. Kuznetsov, The principle of free gas movement, https://mha-net.org/docs/v8n2/kuznetsov/freegasprinciple.doc ;
  Fundamentals of stove construction, https://www.mha-net.org/docs/kuznet01.PDF ; Fuel combustion and optimum use of heat
  energy (firebox gas "approximately 1060 °C"), https://mha-net.org/docs/v8n2/kuznetsov/Fuel%20combustion.pdf
- MHA News, 2006 heater testing workshop, https://www.mha-net.org/docs/v8n2/wildac06d.htm
- A conversation about wood smoke from masonry heaters, https://mha-net.org/docs/temp/100130norbert.htm
- Brick Industry Association, Technical Note 19E, Brick masonry fireplaces part 2,
  https://www.gobrick.com/media/file/19e-brick-masonry-fireplaces-part-2---fountain-and-contemporary-style-heaters.pdf
- Heat-Kit owner's manual, http://heatkit.com/docs/Owners%20Manual06.pdf
- A contraflow core maker's planning guide ("firebox temperatures to reach 1500 degrees F. (815 deg. C) or higher"),
  https://cdn.shopify.com/s/files/1/1273/1937/files/Planning_Guide.pdf
- VTT Technology 191 (2014) and VTT report R-10553-08 on masonry heater firing, air and mass.

The pages were read in December 2026; some through the Internet Archive.

## How the case got here

A viewer asked us to compare a Finnish contraflow heater with a Russian bell stove. An agent set the two heaters up and
solved them on our machine with OpenFOAM v2512, checked by us. Before production it checked the fire's sources and the
radiation on still gas (above), and ran short runs from lighting with the fire held at its peak to choose the time-step
settings. A first production crashed near 950 K on the radiation-wall coupling and was solved again from lighting with
the radiative flux into the wall under-relaxed (the only change; `scripts/radiation_clock.foam`). In that solve the runs were stopped three times by a free-disk-space guard on the machine, not by anything in the
physics, and resumed from the full
write made at the stop: the contraflow at 1,047.5 s, the bell at 900 s and 2,385 s, with `startFrom latestTime` and the
monitor's running integrals restored from the stop (`metrics_restart.dat`); the first steps after each restart were
checked against the rows before it. The contraflow then ran to 3,600 s and the bell to its stop at 2,700 s. The solves
took about 2.4 h (contraflow) and 2.8 h (bell) of solver wall time on 4 cores each.

**From the study to this folder.** The study's mesh builder is `scripts/make_mesh.py`, with its 25 mm test meshes and time
ledger left out; its case dresser, the hydrostatic pressure from its test preparation and the production `controlDict`
and `decomposeParDict` its driver wrote are `scripts/make_case.py`; `scripts/metrics.foam` and
`scripts/radiation_clock.foam` are its function objects, the latter with a date note dropped from a comment;
`scripts/firing.py` is the build's firing table; `scripts/extract_results.py` is new. The study ran each rank pinned to a
core through a wrapper and watched both runs from a driver that held the stops and budgets; `Allrun` runs plain
`mpirun`. `results/builder_table.csv`, `energy_budget_5min.csv`, `alike_check.json`, `mesh_audit.json`, `tests.json`
(gathered from its check files), `<heater>/budget_total.json` and the bell's `hot_layer.json` and
`horizontal_profile_2700s.csv` are the study's own; the rest of `results/` is `extract_results.py` on the solved
monitors.

**Checked from this folder** on 5 Dec 2026, without running the solver: `scripts/firing.py` writes the study's firing
table byte for byte; `make_mesh.py` and `make_case.py`, run with OpenFOAM v2512's meshing utilities, write every file in
`0/`, `constant/` (the meshes, zones, sets and the 68 kB fire tables included) and `system/` byte for byte as the solved
runs have them (82 of 83 files for the contraflow, 83 of 84 for the bell, `mesh_spec.json` and the bell's `BELL` marker
included) but for `system/controlDict`, which differs from the runs' only by `startFrom latestTime` (set at the resumes)
and the dropped comment note; `./Allrun --setup-only` builds, writes and decomposes both. **`Allrun` has not been run end
to end**: the solve, the first compilation of the coded function objects and `extract_results.py` on a fresh run are
untested here. A rebuilt run should agree with these results closely but, in a buoyant turbulent flow over an hour, not to the last
digit; the solved runs' restarts are not reproduced.

## Running it

You need [OpenFOAM](https://www.openfoam.com) v2512 or near it with MPI and a compiler for the coded function objects,
and Python 3 with NumPy (and pandas for `extract_results.py`).

    cd cases/masonryHeaterContraflowVsBell
    ./Allrun contraflow           # [endTime [nProcs]]: 3600 s and 4 ranks by default
    ./Allrun bell                 # 2700 s by default
    python3 scripts/extract_results.py

Each run writes the firing table to `runs/firing.csv`, builds its mesh and case in `runs/<heater>/`
(`scripts/make_mesh.py`, `scripts/make_case.py`), decomposes it (scotch, collated) and solves from lighting.
`./Allrun --setup-only <heater>` stops before the solve; `./Allclean` removes the runs. To resume a stopped run, set
`startFrom latestTime` and write the monitor's ten running integrals at that time, in the order of its `integral_*`
columns, to `metrics_restart.dat` in the case, as the solved runs did. Touching `STOP_AT_NEXT_WRITE` in a case ends it at
the next 2.5 s write.

Each run writes the full fields every 60 s (about 1.3 GB for the bell's 45 min and 2.4 GB for the contraflow's hour,
with the sections and walls as VTK every 2.5 s) and its monitor. `results/` holds the tables only; no fields, meshes,
sections or logs.
