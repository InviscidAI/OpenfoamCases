# The CO2 in a café with its door open, air curtain off against on

[`airCurtain`](../airCurtain) opened a shop door on a freezing day and showed that an air curtain over it keeps most of
the cold out. The most-liked request under that case's clip asked for the oxygen and CO2 levels, and the thread under
it split two ways. One camp says the curtain keeps the stale air in: "We do get insulation with this air curtain but is
it at the cost of refreshing the air inside?", and "Prefer it off in stores. Dead hot stale air in winter kills browsing
instore." The other says it makes no difference: "it would be at the same rate if not faster than the cracks around a
regular door. not to mention they also have aircon anyway", and "they have air vents so oxygen gets in and carbon
dioxide out" (all from comments under that clip, read on 19 Nov 2026). The cold air that comes in through an open door is also the street's
fresh air, and the warm air that leaves over the top of it is the room's breathed air, so both camps have a point. This
case opens the front door of a small bakery café on a still 0 °C (32 °F) winter morning twice, with a queue of four
customers and one member of staff inside and the café's own ventilation running, once with airCurtain's curtain off
and once with it on, and asks how much CO2 the queue is breathing over the first minute. It is about the air, not about
health and not about oxygen.

    ./Allrun off     # the curtain unit there but not running, 0-60 s from the door opening
    ./Allrun on      # the curtain blowing from the moment the door opens, 0-60 s

**The result.** **Yes, the curtain keeps more of the café's stale air in, and the café is still fresher with it on than
when the door opened.** Where the queue breathes (1.4-1.8 m above the floor, from the first customer to the counter,
averaged across the whole strip), the CO2 starts at 1,093 ppm in both runs and reads, off against on, 1,017 against
1,025 ppm at 10 s, 703 against 947 ppm at 30 s and **645 against 846 ppm at 60 s**; the clip's numbers, rounded to
10 ppm, are 1,020/1,030 at 0:10, 700/950 at 0:30 and 640/850 at 1:00. Counted by a tracer that marks the street air,
**the curtain kept out 64% of the street air that came in without it at 30 s and 47% at 60 s**, and the same shares, to
a point, by the heat lost through the door and by the CO2 carried out. So both camps have part of it: the curtain slows
the freshening by about half over the minute, and the café's air with the curtain on still freshens. **The off café pays
in cold**: the air at the queue falls from 20 °C to 1.9 °C (35 °F) in the minute with the curtain off, and to 11.9 °C
(53 °F) with it on. Read [What it cannot](#what-it-cannot) before any number here: **the café is as wide as its door**,
so the open door freshens the off café far more than a real one, and the 640 is not a real café's number; **the number
is the average over the strip, while the picture is the slice through the people**, where the off queue's box reads the
other way; and **CO2 here is a sign of ventilation, not a health limit**.

The doorway, the curtain unit, its setting and the outdoor-air tracer are [`airCurtain`](../airCurtain)'s, and the
buoyant model is the one [`summerStoreCurtain`](../summerStoreCurtain) used; the scene, the people, the CO2 and the 3-D
strip are new. `template/system/fvSolution` keeps [`radiatorUnderWindow`](../radiatorUnderWindow)'s notes.

## The café

A strip of the café one person-spacing wide, 1 m, from the street through the door to the back wall, with mirror
planes at both sides: one person every metre across the café, and the air free to pass beside and over each of them.
The strip is mirror-symmetric about the plane through the middle of each person, so it is solved as its mirror half,
0.5 m wide, between `midPlane` (z = 0, through the middle of every person) and `gapPlane` (z = 0.5, midway between
neighbours), both symmetry planes. **Every flow, mass, heat and source in this README and in `results/` is for the
solved half strip; double it for the 1 m strip.** x runs from the shopfront's outer face into the café, y up from the
pavement and the floor, z across the café; metres.

| | where | |
|---|---|---|
| street | x -5.0 to 0, y 0 to 6.0 | still air at 0 °C (273.15 K) and 426 ppm of CO2; open at x = -5 (`street`) and y = 6 (`sky`); the pavement a wall |
| shopfront | x 0 to 0.12, y 2.1 to 6.0 | solid above the door, a slim aluminium-and-glass front 0.12 m deep |
| door | x 0 to 0.12, y 0 to 2.1 | propped open across the whole strip; no door leaf, it is simply open at t = 0 |
| café | x 0.12 to 6.62, y 0 to 2.7 | 6.5 m deep under a 2.7 m ceiling, closed at the back, no other opening, the heating not running; air at 20 °C (293.15 K) and 1,093 ppm; 7.816875 m³ of air in the half strip |
| curtain unit | x 0.12 to 0.42, y 2.15 to 2.40 | airCurtain's box, 0.30 m deep and 0.25 m tall, on the shopfront's inside face 5 cm above the door head, across the whole strip |
| slot | x 0.13 to 0.19, y = 2.15 | the unit's underside, 6 cm wide |
| intake | x = 0.42, y 2.17 to 2.38 | the unit's face to the café, 21 cm tall |
| counter | x 4.85 to 5.45, y 0 to 1.1 | a glass bakery display counter, solid across the whole strip, as a counter that runs most of the café's width |
| people | y 0 to 1.75, z 0 to 0.225 | five solid bodies 0.30 m deep, 0.45 m wide (half of it in the half strip) and 1.75 m tall: the queue facing the counter at x 1.45-1.75, 2.45-2.75, 3.45-3.75 and 4.45-4.75 (`person1`-`person4`), the staff behind the counter at x 5.85-6.15 facing them (`staff1`) |
| breath zones | y 1.50 to 1.65, z 0 to 0.075 | 15 x 15 cm in front of each face (half of it in the half strip), x 1.75-1.90, 2.75-2.90, 3.75-3.90, 4.75-4.90 and 5.70-5.85 |

Five people on the 6.5 m² of floor in a metre of strip, one per 1.3 m², is ASHRAE 62.1's default density for a
restaurant dining room (70 per 1000 ft²).

**The people.** Each person breathes out 0.005 L/s of CO2, ASHRAE 62.1's assumption for an adult at 1.2 met
(0.30 L/min), uniformly over the breath zone in front of the face: 2.5e-6 m³/s, or 2.5 ppm·m³/s, from each half-person,
12.5 ppm·m³/s from the five. Each gives the air 40 W, the convective part of the 73 W of sensible heat that ASHRAE's
Fundamentals gives for someone standing at light work, through the surface of the body: 20 W through each half-body's
patch (`externalWallHeatFluxTemperature`, mode power, 100 W in the half strip). The bodies are stationary boxes; nobody
breathes with any momentum or walks through the door.

**The café's own ventilation** is the second camp's point, so it is in both runs: 7.5 L/s of outdoor air a person,
0.01875 m³/s over the half strip, as a well-mixed exchange over every café cell that removes CO2 at
(0.01875 / 7.816875)(CO2 - 426) per second. It moves no air and carries no heat. ASHRAE 62.1's informative appendix
relates 7.5 L/s a person to about 1,000 ppm at steady state; with these figures the steady state with the door shut is
426 + 0.005/0.0075 x 10⁶ = 1,093 ppm, where the ventilation removes what the five breathe out (12.50625 against
12.5 ppm·m³/s at the start, a 0.05% rounding the agent reported and left as it was). So with the door shut the queue's
air would stay at about 1,093 ppm, and any change is the door's.

**off**: the unit hangs there with its slot and intake walls like the rest of it. **on**: from t = 0, switched on with
the door, the slot blows a fixed 6 m/s, (-2.0521, -5.6382, 0) m/s, aimed 20° from the vertical out towards the street,
0.169145 m³/s over the half strip (airCurtain's 0.33829 m³/s per metre), with k from 5% intensity and ω from a 6 mm
mixing length. The intake draws the same 0.169145 m³/s (`flowRateOutletVelocity`), and the slot's temperature, CO2 and
tracer are the intake's mean (`outletMappedUniformInlet`), so the jet is the café's own air, recirculated and unheated.
This is airCurtain's unit at airCurtain's setting, on purpose.

**The start.** Both runs start at rest at t = 0, when the door opens: the air at 0 °C, 426 ppm and tracer 1 for
x < 0.06 m (the street and the outer half of the doorway), at 20 °C, 1,093 ppm and tracer 0 in the café. Each side is
hydrostatic, the two pressures equal at y = 1.05 m, the door's mid-height, on the cells and on every boundary face, and
the face flux is zero; the first step is 0.1 ms. The open boundaries carry the street's hydrostatic total pressure
face by face (`prghTotalPressure`); air that comes in through them is at 0 °C, 426 ppm and tracer 1. Every wall is
no-slip and adiabatic but the bodies, which give off their heat.

**CO2 and the outdoor-air tracer** are passive scalars (`scalarTransport` function objects), carried by the mass flux
with the temperature's own diffusivity, alphaD 1/0.71 for the laminar part and alphaDt 1.0, as on airCurtain. CO2 is in
ppm by volume, its breathing and ventilation sources inside its function object in `template/system/controlDict`
(`scalarSemiImplicitSource`, the breathing as ρ x 1481.48 ppm/s over each 0.0016875 m³ breath zone, the ventilation as
ρ(1.02183 - 0.00239866 CO2) over the `cafe` zone). The tracer is 1 in the street's air and 0 in the café's; the café's
outdoor air is the integral of ρ times the tracer over x 0.12-6.62 m.

**The numbers.** The queue's CO2, the clip's number, is the volume mean over the air of x 1.45-4.90 m, y 1.4-1.8 m and
the whole half strip, z 0-0.5 (partial cells weighted by the share of their volume inside); the same box's mean over
the mid-plane alone, area-weighted over its air faces, is what the picture shows at the queue; the same volume mean
without the four customers' breath zones is the third. The staff's is the same at x 5.45-6.62 m, the ankle layer
x 0.12-3.0 m, y 0-0.3 m, the ceiling layer y 2.4-2.7 m. The curtain's share is E = 1 - M_on / M_off, M the café's
outdoor air at the same time.

## The model

`buoyantPimpleFoam` (OpenFOAM v2512), compressible air as a perfect gas (Cp 1005 J/kg K, molar mass 28.96,
μ 1.82e-5 Pa s, Pr 0.71, the sensible enthalpy referenced at 293.15 K), k-ω SST with `buoyancyTurbSource` and wall
functions (`kLowReWallFunction`, `omegaWallFunction`, `nutkWallFunction`, `alphatJayatillekeWallFunction` with
Prt 0.85). Euler in time, adaptive steps at Courant 1 (maxDeltaT 0.02 s), limitedLinearV for U and limitedLinear for h,
the two scalars, k and ω. Two outer and two pressure correctors, p_rgh by GAMG to 1e-7 with the final solve capped at
100 iterations; CO2 by PBiCGStab to 1e-10 and the tracer to 1e-12. No radiation, no latent heat, no heating.

**The mesh** (`scripts/make_mesh.py`): a tensor grid written directly as a polyMesh, with no blockMesh, less the solid
cells of the shopfront, the unit, the counter, the five half-bodies and everything above the ceiling, 240 x 132 x 9
lines, **196,124 hexahedral cells**. Across the half strip, 8 cells: one over z 0-0.075 m (the breath zones' half
width), three over 0.075-0.225 (to the bodies' sides) and four over 0.225-0.5. 2 cm cells in x through the doorway and
under the unit, with a 1 cm column at x 0.12-0.13, so three 2 cm cells across the slot and 1.6-1.8 cm cells in y just
under it; 1.875 cm in y over the lowest 0.3 m, 2.5 cm over 1.4-1.8 m, 1.6-2.5 cm round the door head and 1.9-2.0 cm
beside the unit; 1.8-3.2 cm in x from the unit to the first person and 3.5-5.0 cm through the queue to the back wall,
2.1-5.0 cm in y over 0.3-1.4 m, growing to 14.3 cm far out in the street and 13.2 cm at the sky. Neighbouring cells
differ in size by at most 13.5% in y, 50% in z (the band counts were set) and 2:1 in x, only at the 1 cm column.
`checkMesh` OK, no non-orthogonality, aspect ratio at most 9.1. The patches' areas are what the task set (slot 0.03 m²,
intake 0.105 m², each body patch 1.38 m², each door zone 1.05 m²; `results/study.json`, `mesh`). Three face zones of the
door's height across the half strip, at x = 0, 0.06 and 0.12 m, carry the monitor's door sums, their normals +x, into
the café; five cell zones hold the breath zones (0.0016875 m³ each) and one, `cafe`, the café's air for the
ventilation. One mesh, no mesh study.

**The monitor** (`template/system/monitor`, a coded function object run at every step, into
`postProcessing/monitor/monitor.csv`): the gross flow each way through the three door lines, the street and the sky
(volume, mass, enthalpy, outdoor air and CO2); the café's outdoor air, on the customers' side (x 0.12-4.85 m) and in
all, its heat and ∫p dV; the CO2 means of the regions above and their temperatures; the neutral level in the door; the
slot's and the intake's flows, temperatures, tracer and CO2; the jet's largest downward speed on the line 15 cm above
the floor between x = -1.5 and 0.42 m; the CO2 budget (breathing, ventilation, the full transport through the door) and
the heat budget (the door's full transport, the bodies' `wallHeatFlux`, the kinetic energy and the work of gravity);
the hottest and coldest air and the highest and lowest CO2 and where they sit. `courant.csv` keeps the twelve cells of
highest Courant number. The `planes` are the mid-plane, T, U, CO2 and the tracer, as point values (`section`) and as
cell values (`sectionCells`), every 0.125 s, 481 a run, and `gapPlanes` the plane between neighbours every 0.5 s.

## Results

`results/off_summary.csv` and `on_summary.csv` (the region means, flows, extremes and the jet at 1, 2, 3, 5, 10, 15, 20,
30, 45 and 60 s), `off_requested_times.csv` and `on_requested_times.csv` (every monitor column at those times),
`off_body_bypass.csv` and `on_body_bypass.csv` (the speeds over and beside each body on both planes at 10 and 30 s),
`effectiveness.csv` (the curtain's share at 30, 45 and 60 s, three ways), `study.json` (the mesh's measurements, the
numerical checks and the budgets), `off_history.csv`, `on_history.csv` and `comparison.csv` (every 0.125 s, from
`scripts/extract_results.py`) and `summary.txt`.

| CO2 where the queue breathes, ppm | 0 s | 3 s | 10 s | 20 s | 30 s | 45 s | 60 s |
|---|---:|---:|---:|---:|---:|---:|---:|
| curtain off, whole strip (the clip's number) | 1,093 | 1,136 | 1,017 | 729 | 703 | 664 | **645** |
| curtain on, whole strip | 1,093 | 1,120 | 1,025 | 985 | 947 | 891 | **846** |
| off, on the mid-plane only (the picture) | 1,093 | 1,466 | 1,142 | 911 | 1,189 | 1,166 | 1,266 |
| on, on the mid-plane only | 1,093 | 1,391 | 1,078 | 1,067 | 1,013 | 951 | 906 |
| off / on, whole strip without the breath zones | 1,093 | 1,105 / 1,098 | 1,008 / 1,022 | 715 / 981 | 678 / 942 | 627 / 888 | 614 / 843 |

| | 5 s | 10 s | 20 s | 30 s | 45 s | 60 s |
|---|---:|---:|---:|---:|---:|---:|
| outdoor air in the café, off, kg | 1.51 | 3.24 | 5.08 | 6.00 | 6.80 | 7.17 |
| outdoor air in the café, on, kg | 0.50 | 0.87 | 1.57 | 2.17 | 3.00 | 3.77 |
| **kept out by the curtain** | 67% | 73% | 69% | **64%** | 56% | **47%** |
| air at the queue, off / on, °C | 20.1 / 19.9 | 17.6 / 17.6 | 8.3 / 16.1 | 4.8 / 15.0 | 2.6 / 13.4 | 1.9 / 11.9 |
| the staff's CO2, off / on, ppm | 1,144 / 1,144 | 1,149 / 1,139 | 933 / 1,051 | 692 / 969 | 701 / 940 | 792 / 928 |
| ankles by the door, off / on, ppm | 488 / 874 | 449 / 936 | 430 / 899 | 427 / 871 | 426 / 820 | 426 / 779 |
| under the ceiling, off / on, ppm | 1,085 / 1,085 | 1,077 / 1,080 | 1,105 / 1,026 | 1,048 / 990 | 1,031 / 940 | 1,026 / 869 |
| the whole café, off / on, ppm | 993 / 1,058 | 877 / 1,032 | 760 / 986 | 706 / 946 | 664 / 894 | 644 / 847 |

**With the curtain off** the cold street air pours in along the floor and the café's warm air leaves over the top of
the door: by 5 s the ankle layer by the door is at 488 ppm and 1.9 °C, and the neutral level in the
door rises from 1.10 m at 1 s to 1.38 m at 10 s and 1.62-1.64 m from 30 s on, as the café fills with cold air from the
floor up. About 0.29-0.34 m³/s crosses the door line each way over the half strip from 3 s to 10 s; as the café cools
the exchange dies away, 0.097 m³/s at 30 s and 0.056 m³/s at 60 s. By 60 s outdoor air is 7.17 kg of the café's
9.76 kg of air (73%), and the queue's air is street-fresh below about 1.5 m while the breath of each person, at
1.5-1.65 m, streams past the heads towards the top of the door. Beside the bodies, on the plane between neighbours, the
air ran at 0.47-0.54 m/s on average past the four customers at 10 s, and 0.16-0.17 m/s past the first two at 30 s;
over their heads on the mid-plane 0.10-0.20 m/s at 10 s (`off_body_bypass.csv`).

**With it on** the jet stands across the door from the first second and the café turns over in one roll, cooling and
freshening slowly. About 0.21-0.25 m³/s crosses the door line each way from 3 s on, most of it the curtain's own air
and the street air it turns back, and the flow through the door line changes direction at 0.15-0.21 m from 10 s on.
The jet bends into the café as it falls: the streamline from the slot's centre on the mid-plane first crosses 15 cm
above the floor 0.15-0.28 m inside the façade at 2, 10, 30 and 60 s, on the café's side of the door line every time.
By 60 s outdoor air is 3.77 kg of the café's 9.53 kg (40%). The café's whole mean, 847 ppm at 60 s, and the queue's,
846 ppm, are the same to a ppm: the curtain's roll mixes the café.

**The share kept out is the same counted three ways**: by the café's outdoor air 63.8%, 55.9% and 47.4% at 30, 45 and
60 s; by the heat lost through the door (the scheme's own face fluxes and the diffusion) 63.8%, 55.8% and 47.3%; by the
net CO2 carried out through the door 62.9%, 55.2% and 47.7%. It peaks at 73% at 10 s and falls as the off café fills
with cold air and its door exchange dies away, while the curtain's jet keeps trading air at the door. In winter in a
2-D section ([`airCurtain`](../airCurtain)), the same unit kept out 78% at 30 s and 64% at 60 s; this case's own first,
2-D solve kept out 71% and 58% (below).

**Checks.** Both runs reached 60 s with a clean `End` at the end of each of their two segments (below), in 3,389 steps
(off) and 15,120 (on), the on run's step about 2 ms, set by the jet in the 1 cm column of cells at x 0.12-0.13 m. Every final pressure
solve met 1e-7 and none reached its 100-iteration cap (at most 12 iterations off, 19 on), and neither log has a
bounding message. The slot's and the intake's flows were 0.169146 and 0.169145 m³/s throughout. The bodies' heat by
`wallHeatFlux` was 99.97-100.18 W at every report time in both runs, against the 100 W set. Over 5-60 s the café's heat
budget closes to **0.011% (off) and 0.14% (on)** of the off run's door loss, and its CO2 budget, breathing less
ventilation less the full transport through the door against the change in the café, to **0.88% (off) and 1.70% (on)**
of the off run's net CO2 outflow, inside the 2% the task set. In a still-air check (the whole domain at 0 °C, the door
open, the curtain and the people's heat off) the air reached 1.0e-4 m/s in 0.52 s of flow.

## What the clip shows, and what it does not

The clip shows the mid-plane twice on every frame, stacked, the curtain off above and on below, each panel the whole
café to its back wall and about a metre of pavement, **from the moment the door opens to 1:00 of the solve** at three
times speed, 481 frames and the last held for half a second, 20.5 s. It is coloured by CO2 from a near-white at
400 ppm to dark brown at 1,200, with air parcels moving through the planes' velocity, a clock, the question "Café air
curtain: does it keep stale air in?" and under it "a follow-up: you asked about the CO₂". Each panel carries one number,
the queue's CO2 over the whole strip rounded to 10 ppm: off/on 1,090/1,090 at the start, 1,020/1,030 at 0:10, 730/990
at 0:20, 700/950 at 0:30, 650/910 at 0:41 and 640/850 at 1:00.

- **For the first seconds the numbers run the other way or level.** Until about 9 s of flow the off number is higher
  or the same (1,140 against 1,120 at 3 s), because the breath builds up over the heads before any street air reaches
  head height; the on number is higher from then on.
- **The number is the average over the strip; the picture is the slice through the people.** On the mid-plane itself
  the queue's box reads the other way, 1,266 off against 906 on at 60 s, because the breath zones lie on that plane and
  in the still off café each person's breath streams past the heads towards the top of the door. So the off panel
  shows dark brown breath at the queue's faces over cream air below them, under a lower number. The contrast does not
  come from the breath zones: without them the average is 614 against 843 ppm at 60 s. **Nothing here says 640 ppm is
  what each person in the queue breathes in.**
- The people, the counter and the unit are drawn from the mesh's solid cells and the task's boxes. The parcels are
  moved through the planes' velocity after the solve; they are not solved particles. The clip shows no temperature.

## What it cannot

- **The café is as wide as its door.** The door spans the whole strip, so the open door freshens the off café far
  faster and further than in a real café several doors wide: by 60 s 73% of the off café's air is street air by mass,
  and its queue reads 645 ppm. **The contrast between the panels and the share kept out are what this measures; the off
  number is not a real café's, and neither, less so, is the on number.**
- **No health claim.** HSE and ASHRAE treat indoor CO2 as a sign of how well a room is ventilated, not as a safe or
  unsafe level, and the café's starting 1,093 ppm is under the 1,500 ppm that HSE says, if it is consistently exceeded
  in an occupied room, indicates poor ventilation. Nothing here says the air is safe or unsafe.
- **Oxygen was not simulated.** It falls by about as much as CO2 rises, a few hundred ppm out of 209,000, which nobody
  breathing would notice. Only CO2 was run.
- **One minute of one propped door on a still day.** Nobody walks through the door, the street is still, the heating
  is not running and every surface but the bodies is adiabatic. It does not show the café after an hour, where the
  ventilation, not the door, sets the level, nor what a closed door with the same ventilation would do (stay at
  1,093 ppm, by construction).
- **It is a typical curtain, not a code-compliant one.** The jet leaves at 6 m/s aimed 20° out, but it bends into the
  café, and its largest downward speed on the line 15 cm above the floor is 1.1-1.4 m/s at every step from 5 s on
  (1.20-1.39 m/s at the report times), against the 2.0 m/s (400 ft/min) that ASHRAE 90.1 asks of an air curtain in
  place of a vestibule, tested to AMCA 220. It is airCurtain's unit at airCurtain's setting on purpose; a stronger
  curtain was not tested. Nothing here should be read as a code-compliant curtain's performance.
- **The people and the ventilation are simple.** The bodies are stationary rectangular boxes with the heat on their
  surfaces, with no breathing momentum, no radiation and no latent heat; the breath leaves uniformly from a 15 cm cube
  in front of each face. The ventilation is a well-mixed CO2 sink over the whole café that moves no air and carries no
  heat, not a set of diffusers.
- **Symmetry.** The mirror planes at both sides repeat the same person every metre and suppress any flow that is not
  mirror-symmetric across the strip. With 8 cells across the half strip (a coarser count the operator chose for cost),
  the flow beside and over the bodies is resolved coarsely.
- **A recirculated, unheated jet.** The intake takes the café's own air, so the jet cools and freshens as the café
  does. The slot takes the intake's mean once a time step, not after every correction.
- **The slot and the intake are walls on the shared mesh.** Both are mesh type `wall` in both runs, so that the off
  run's wall functions apply there; in the on run they carry inlet and outlet conditions and no wall functions (nut and
  alphat calculated, 0), but as walls they count in SST's wall distance.
- **The start is impulsive.** The jet starts at full speed into air at rest, and the bodies start giving off their heat
  into still air; the outdoor share kept out is negative at 1 s (-37%), before the off run's exchange has begun.
- **RANS, one mesh, one run each.** k-ω SST on a 3-D tensor grid of 196,124 cells with wall functions; the turbulence of
  a real jet and of the cold current is unsteady and fully three-dimensional, and a URANS on this grid averages it. No
  mesh or time-step study, and no uncertainty bar on the 64% and 47%. The 2-D first solve differs from this one in more
  than its dimension (solid bodies, heat on their surfaces rather than through their volume, breath zones 15 cm wide
  rather than spread over a metre), so the differences between the two are not the third dimension's alone.

## Sources

- Comments under the clip of [`airCurtain`](../airCurtain), read on 19 Nov 2026: "Can you also simulate the oxygen and CO2
  levels?" (the request, 4,774 likes); "We do get insulation with this air curtain but is it at the cost of refreshing
  the air inside?" and "Prefer it off in stores. Dead hot stale air in winter kills browsing instore."; against, "it
  would be at the same rate if not faster than the cracks around a regular door. not to mention they also have aircon
  anyway" and "they have air vents so oxygen gets in and carbon dioxide out".
- HSE, "Using CO2 monitors" (https://www.hse.gov.uk/ventilation/using-co2-monitors.htm): "CO2 levels consistently higher
  than 1500ppm in an occupied room indicate poor ventilation", "1000ppm is equivalent to about 10 litres per second, per
  person", and "CO2 measurements are only a broad guide to ventilation rather than demonstrating 'safe levels'".
- ASHRAE Standard 62.1's informative appendix, as A. Persily describes it in the ASHRAE Journal (2021): "a ventilation
  rate of 7.5 L/s (15 cfm) per person will lead to a steady-state CO2 concentration of 1000 ppmv", for an occupant
  output of "0.01 cfm (0.30 L/min)" at 1.2 met.
- ASHRAE Standard 62.1-2022, Table 6-1: restaurant dining rooms, a default density of 70 people per 1000 ft².
- ASHRAE Position Document on Indoor Carbon Dioxide (2022): indoor CO2 as an indicator of ventilation.
- NOAA, Annual Greenhouse Gas Index (https://gml.noaa.gov/aggi/aggi.html): the mean global CO2 "reached 425.62 ±
  0.05 ppm in 2025".
- ASHRAE Handbook - Fundamentals, heat gain from occupants, "standing, light work, walking": 250 Btu/h (73 W) sensible,
  58% of it radiant at low air speed.
- "Air Curtains Allowed as Vestibule Substitutes in Upcoming ASHRAE Standard 90.1-2019", Healthcare Facilities Today:
  air curtains accepted in place of vestibules if tested to ANSI/AMCA Standard 220 to give "a minimum 400-ft/min.
  airstream velocity at the floor".
- J. Frank and P. F. Linden, "The effectiveness of an air curtain in the doorway of a ventilated building", J. Fluid
  Mech., 2014, for the effectiveness E as the share of the exchange flow kept out.

## How the case got here

**The first solve, a 2-D section.** The case was first solved as a vertical section through the middle of the door, one
cell (1 m) deep, on 72,890 cells in 2.58 h, with the people as heat and breath zones that the air passed through: a
solid person in a 2-D section would be a wall across the café. It found the curtain keeping out 71% of the street air
at 30 s and 58% at 60 s, and the queue's CO2 off/on 991/993, 558/973 and 628/888 ppm at 10, 30 and 60 s. On screen the
air going through the people looked wrong, and it was sent back for this 3-D strip with solid people. The answer did
not change: the curtain keeps more of the stale air in, by a smaller share in 3-D.

**The re-solve.** This 3-D case was set up and solved by an agent on a cloud workspace of four cores and checked by
us, from the first solve's set-up with the strip, the bodies and the bodies' surface heat written in. Before
production the first 3-D mesh, of 259,635 cells, was given up on cost after its tests, and the band counts across the
strip were set to 1/3/4 (8 cells) for the 196,124-cell mesh here; and `decomposePar` refused the first `phi`, since its
symmetry planes want an explicit `value uniform 0`. Three short tests (off, on and the still-air check) passed.
Production ran on from rest to 30 s and then off, one after the other on all four ranks; at 30 s both were checked (the
curtain had kept out 63.8%, above the quarter that would have stopped them) and **each was continued from its own 30 s
fields to 60 s** with only the end time changed. The on run took 16,733 s of solver wall time and the off run 2,989 s,
6.48 h for everything with the abandoned mesh and the tests, within the 10 h we allow. An error in the agent's own
driver at the 30 s check stopped only its logging; nothing was re-run. The solved runs' planes, monitors, logs and
`system/` came back in the study's archives; the mesh's grid lines, the cell zones and the runs' `0/` and `constant/`
were fetched from the workspace for this case. The agent's own scripts, its mesh writer among them, were not among the
files fetched.

**What this folder rebuilds.** `scripts/make_mesh.py` carries the solved mesh's grid lines as numbers, since the agent's
grading rule is not here, and writes the mesh from them. `scripts/make_case.py` writes each run's `0/` and copies
`system/` and `constant/` from `template/`, the solved runs' own dictionaries. `Allrun` solves 0-30 s and then 30-60 s,
as the solved runs were, without the check between. A straight run with this case's `Allrun` is the same run, but it
will not repeat the solved runs bit for bit: the scotch decomposition and the parallel sums need not match on another
machine, and in a turbulent buoyant flow that round-off grows. The means of a rebuilt run should be expected to agree
with these to a few ppm and a few hundredths of a kelvin and the share kept out to about a percentage point, not to the
last digit. No rebuilt run was solved through.

## Running it

You need [OpenFOAM](https://www.openfoam.com) v2512 or near it with MPI, and Python 3 with NumPy.

    cd cases/cafeCO2Curtain
    ./Allrun off                 # [nProcs], default 4; builds the mesh first
    ./Allrun on                  # default 4; start it once runs/mesh/ is built

The first `Allrun` writes the shared mesh in `runs/mesh/` (`scripts/make_mesh.py`, about ten seconds) and checks it.
Then `scripts/make_case.py` writes `runs/<run>/`: the mesh, `0/`, `system/decomposeParDict` and the rest of `system/`
and `constant/` from `template/`. `Allrun` writes the t = 0 planes, decomposes by scotch and solves from 0 to 30 s and
on to 60 s. The two runs differ only in the slot's and the intake's conditions in `0/`. Once both have ended, `Allrun`
runs `scripts/extract_results.py`, which writes the histories and the comparison into `runs/results/` (the committed
`results/` were written by the same script from the solved runs' monitors). `./Allrun --setup-only <run> [nProcs]`
stops before the solve; `./Allclean` removes the runs. The solved runs took about 4.6 h (on) and 0.8 h (off) on 4
ranks each.

Each run writes 481 times of 2 mid-plane surfaces and 121 of the gap plane (VTK), the fields every 10 s and monitor
files of about 11 MB (off) and 67 MB (on). OpenFOAM v2512 ignores the planes' compression option; the solved runs
gzipped each finished plane with a wrapper of the agent's, which is not here, so a rebuilt run's planes are
uncompressed, about 3.6 MB a mid-plane write and 1.9 MB a gap-plane write, near 2 GB a run. `results/` holds tables and
histories; no fields, meshes, planes or logs. The `_summary.csv`, `_requested_times.csv` and `_body_bypass.csv` files
and `study.json` are what the agent's report scripts wrote from the solved runs (`study.json` a selection of its
results file); `effectiveness.csv` is that file's table; `_history.csv`, `comparison.csv` and `summary.txt` are ours,
from the solved runs' monitors.

Checked from a clean copy of this folder on 3 Dec 2026: `make_mesh.py` writes the solved mesh's 196,124 cells with the
solved cell centres exactly, its `boundary` the solved one's patch for patch (every patch's type, face count and
start face) and its `cellZones` the solved one's cell for cell; `checkMesh` gives Mesh OK. The t = 0 planes of both runs,
`section`, `sectionCells` and `gap`, are the solved runs' byte for byte once theirs are unzipped, which holds the two
symmetry planes' faces and points to the solved ones. The solved `points`, `faces` and `owner` were not fetched, so
they were not compared byte for byte. `make_case.py` writes `T`, `CO2`, `U`, `k`, `omega` and `alphat` of the on run
and `T` of the off run with the solved files' conditions on every patch and their internal values exactly, and `p_rgh`
to 5e-10 Pa; `p`, `outdoor`, `nut` and `phi` were not fetched and follow the rules above and airCurtain's.
`constant/` and `system/` are the solved runs' files but for the monitor's name (`monitor`, which the solved runs called
monitor82), an abort function object the solved runs had and never used, and `endTime`, which `Allrun` sets to 30 s and
then 60 s. Eleven steps of the on run from there (to 3.2 ms) on four ranks gave the solved run's time steps to the last
printed digit, its first pressure residual to nine figures (p_rgh 0.131834856401 against 0.131834856636) and its
monitor's queue CO2 to every printed digit, as scotch split the mesh differently here (49,124 cells on the first rank
against 48,886).
