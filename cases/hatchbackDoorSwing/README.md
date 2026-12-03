# Fanning a hot hatchback's door in still air: swung evenly, against opened fast and closed slowly

A compact hatchback has stood an hour in the sun on a dead-still 100 °F afternoon. The rear window behind the driver is
down, and the owner fans the front passenger door to push the hot air out, the trick that
[`sedanStillAir`](../sedanStillAir) found works in still air when the door is kept swinging. The trick as published
says "rapidly open and close the front door" (Motor1) and fan it "about a half dozen times" (Thrillist, as reported by
KDWB), and `sedanStillAir` swung its door evenly. Viewers of that case's clip answered that this is the wrong way: "Open
it fast, close it slow. It doesn't push the same air back into the car as much", and "Open the door fast and close the
door slowly so the air doesn't backfeed... pause briefly with the door fully open". This case fans the same door the
same number of times in the same minute both ways and asks how hot the air is where five seated heads will be. It is
about airing only, not the A/C, driving off, or children or pets left in a car.

    ./Allrun evenSwing    # the door to 65° and back every 2.4 s: 1.2 s open, 1.2 s shut, 0-60 s
    ./Allrun fastSlow     # every 2.4 s: open in 0.4 s, held open 0.4 s, shut in 1.6 s, 0-60 s

**The result.** **A near tie: the even swing ends about 1.5 °F cooler at the heads, 108.8 against 110.3 °F at 60 s,
and the slow close draws more outside air in through the door, not less.** Both cabins start at 119.7 °F (321.85 K)
with the air outside at 100 °F (310.93 K) and still. The heads' mean, even against fast-slow, is 116.6/117.2 °F at
2.4 s, 113.4/115.0 at 7.2 s, 113.1/113.0 at 12 s, 108.2/109.1 at 30 s and **108.8/110.3 °F at 60 s**. Within each swing
the heads' mean rises and falls by about 3 °F and the two curves cross 51 times over the minute; averaged over each
2.4 s swing the even swing is the cooler from 18.3 s to the end, by 0.4 °F at 30 s and 1.2 °F at 60 s. The fast-slow
door moves more air each swing (0.53 m³ in and 0.57 m³ out through the door's aperture, against 0.31 and 0.43), and
over its slow close 0.40 m³ comes in through the aperture against 0.28 m³ in the even swing's close: the comments'
mechanism, less air pushed back in, does not show as a gross flow here. Its cabin ends with more outside air in it,
95% against 92%, but warmer heads, because its faster air takes more heat off the hot dashboard and seats, 42 kJ against
29 kJ over the minute. Read [What it cannot](#what-it-cannot) before any number here: **the door is a drag term on a
fixed mesh that conducts heat, and shut it leaks 2.9% of the window's flow at worst against the 2% we aimed for**;
**the extended mesh check flags cells at the stepped glass**; **the rear window's open height is our estimate**; and
there is **no mesh or time-step study**, so a gap of 1.5 °F is not a firm ranking.

The car, its single open window and the two angle laws are this case's. The buoyant model, the fixed hot surfaces, the
door's drag term with its K and the monitor are [`sedanStillAir`](../sedanStillAir)'s, with only the hinge, the door's
box and θ(t) changed; the schemes and solution settings are [`weldingFumeExtraction`](../weldingFumeExtraction)'s, as
there.

## The car

x runs rearward from the front bumper, y towards the passenger side (the right in a US car, so the driver sits at
-y) and z up from the ground; metres. Every edge lies on the 4 cm grid of the car's mesh. The outside sizes are the
class's typical published figures, rounded to the grid; **the windows, the door and the inside are our estimates from
those overall sizes, not measurements**, and no maker or model is meant.

| | value | from |
|---|---|---|
| the body | x 0-4.28, y -0.88 to 0.88, z 0.16-1.44 m: the hood at z 0.96 over x 0-1.12, the windscreen raked from (x 1.12, z 0.96) to (x 1.96, z 1.44), the roof at z 1.44 to x 3.96, the hatch falling to (x 4.28, z 1.00) and the tail vertical below it, the rakes stepped on the grid; no wheels or mirrors; air passes under the body | the class's typical figures: 4.284 m long, 1.789 m wide without mirrors, 1.456 m tall, 2.636 m wheelbase, rounded to 4.28 x 1.76 x 1.44 m |
| the cabin | x 1.20-4.12, y -0.68 to 0.68, z 0.24-1.36 m, behind the windscreen's inner face through (1.20, 0.96) and (2.04, 1.44) and in front of the hatch's inner face through (3.88, 1.44) and (4.20, 1.00); side walls and doors 0.20 m thick; **3.216 m³ of air** with the seats, the dashboard and the cargo floor out, 0.746 m³ of it the cargo space behind the rear seat | ours |
| the dashboard | x 1.20-1.64, z 0.64-0.96, the cabin's full width; the footwell under it is air | ours |
| the seats | solid boxes: two front buckets (cushions x 1.96-2.44, y ±0.12-0.60, z 0.24-0.48; backs x 2.44-2.60 to z 1.04; headrests x 2.48-2.56, y ±0.24-0.48, to z 1.24) and a three-seat rear bench (cushion x 2.84-3.28, z 0.24-0.48; back x 3.28-3.44 to z 1.00; three headrests x 3.32-3.40 to z 1.16) | ours |
| the cargo space | behind the bench, open to the cabin above the seat back: its floor a solid block x 3.44-4.12, z 0.24-0.52 (the boot floor and spare-wheel well), and **no parcel shelf**, which lifts with the hatch on most cars and would otherwise seal a box behind the seat | ours |
| the window that opens | the rear-left door window, behind the driver: x 2.80-3.36, z 1.04-1.32, **0.1568 m²**. **Its glass is taken to stop 8 cm above the sill** (z 0.96), since the rear door glass of cars of this class often cannot drop fully past the wheel arch; this is our estimate, not a published figure. Every other window, the windscreen, the hatch glass and the roof are shut | ours |
| the front passenger door | x 1.68-2.68 (1.00 m), z 0.24-1.32, the wall's 0.20 m thick, hinged on a vertical axis at its front outer corner (1.68, 0.88) and swinging outwards; its aperture is 1.08 m², 1.0752 m² of it open to the cabin past the stepped A-pillar | ours |
| the surfaces | inside, held at their measured temperatures for the whole run: the dashboard at 346.95 K (164.8 °F), the seats at 327.05 K (129.0 °F), everything else inside (headliner, floor, trim, the glass, the cargo floor) at the cabin's 321.85 K (119.7 °F). The body's outside and the ground are adiabatic | the means of the mid-size sedans' twelve trials in the sun in Vanos et al. (2018), Table 1, kept from `sedanStillAir` so the two cases compare |
| outside | 310.93 K (100 °F), dry air at 1e5 Pa at the ground, at rest; the domain x -2.56 to 6.88, y -2.88 to 3.84, z 0-3.52 m (9.44 x 6.72 x 3.52 m), open on every face but the ground | ours |

**The two runs** have the same car, mesh and window; only the door's angle θ(t) differs. Both swing it 25 times in
60 s to 65° and back, every 2.4 s swing starting and ending shut, the first from t = 0, and the door is shut at 60 s.

- **evenSwing**: θ(t) = (65°/2)(1 - cos(2πt/2.4)): open in 1.2 s, shut in 1.2 s, no pause. The door's free edge
  peaks at 1.49 m/s.
- **fastSlow**: with τ = t mod 2.4, θ = (65°/2)(1 - cos(πτ/0.4)) for τ < 0.4 (open), 65° for 0.4 ≤ τ < 0.8 (held
  open), and (65°/2)(1 + cos(π(τ - 0.8)/1.6)) for τ ≥ 0.8 (shut). The edge peaks at 4.45 m/s opening and 1.11 m/s
  closing.

65° is the bottom of a door check's "soft open" range, 65-72° (US patent 6,105,208). The 2.4 s cycle and the 0.4 s
hold are our estimates; no source gives them. The cycle is twice `sedanStillAir`'s 1.2 s, because a fast open, a pause
and a slow close in 1.2 s would leave 0.2 s to open, an edge at about 9 m/s; at 2.4 s the fast open peaks at 4.5 m/s.
Fanning for the whole minute is our choice: the articles describe a handful of swings.

**There are no people.** The heads are five boxes of air, 20 cm along x, 24 cm across and 20 cm high (z 1.04-1.24 m),
150 cells and 0.0096 m³ each, in front of each headrest: the front row at x 2.24-2.44 (head 1 driver, head 2
passenger), the rear row at x 3.08-3.28 (head 3 on the driver's side, 4 in the middle, 5 on the passenger's). "The
heads" is the volume mean of all five.

**At t = 0** (`scripts/prepare.py`) all the air is at rest. The cabin, and the inner half of its side walls' openings
(|y| ≤ 0.78 m), is at 321.85 K with no outside air in it; everything else is at 310.93 K. Each side is hydrostatic,
the two equal in pressure at the window's mid-height, z = 1.18 m. The face fluxes start at zero. The door is shut at
t = 0 in both runs, so their `0/` fields are the same, file for file.

## The model

`buoyantPimpleFoam` (OpenFOAM v2512), air as a perfect gas (Cp 1005 J/kg K, molar mass 28.96, μ 1.82e-5 Pa s, Pr 0.71,
its enthalpy referred to 310.93 K), k-ω SST with `buoyancyTurbSource` and wall functions (`kLowReWallFunction`,
`omegaWallFunction`, `nutkWallFunction`, `compressible::alphatJayatillekeWallFunction` with Prt 0.85). Euler in time,
adaptive steps at Courant 1 with maxDeltaT 0.02 s, the first step 1e-4 s (the step lands on the writes, so it can pass
0.02 s slightly); evenSwing ran at 0.12-18.1 ms, fastSlow at 0.12-21.5 ms, its fast opening at about a quarter of the
step of its slow close. limitedLinearV 1 for U and limitedLinear 1 for h, k, ω and the tracer; two outer and two
pressure correctors; p_rgh by GAMG to 1e-8 (relTol 0.01) and the final solve to 1e-7 (relTol 0, at most 100
iterations). **No radiation.** The domain's open faces are `prghPressure` at the outside's hydrostatic p0(z) = 1e5
exp(-9.81 z / (287.1 x 310.93)) with `pressureInletOutletVelocity`, and T, k, ω and the tracer `inletOutlet`. The
outside air is a passive tracer (`scalarTransport`, `outdoor`, diffusivity 1.408 μ plus the turbulent viscosity), 1
for outside air and 0 for the cabin's at t = 0.

**The door** (in `constant/fvOptions` as a `vectorCodedSource`, written by `scripts/prepare.py`) is `sedanStillAir`'s
drag term on the fixed mesh: a slab 1.00 x 0.20 x 1.08 m turned about the hinge by θ(t), its edge spread over one cell
by a mask m = clamp(1/2 - d/h, 0, 1) of the signed distance d to the slab and the cell size h, and a momentum source
-K m ρ (U - U_b) with K = 1e6 s⁻¹ that holds the air in it at the door's velocity U_b = θ'(t) ẑ x (r - r_hinge). θ is
a function of absolute time, so a restart puts the door in the right place. It stops the air, not heat: the masked
cells stay gas. Shut, it covers 0.2160 m³, every aperture cell fully; while it swings the mask holds 0.2150-0.2170 m³.
The C++ form of both laws was checked against the Python form in `scripts/common.py` at seven times in a swing to
1e-12 (`results/motion_checks.json`).

**The mesh** (`scripts/build.py`), one for both runs: a background of 0.16 m cubes over the whole domain (blockMesh,
59 x 42 x 22), refined by snappyHexMesh, castellated only, without snapping or layers: 0.08 m over x -0.56 to 4.88, y
-1.60 to 2.56, z 0-2.24 m, and 0.04 m over the car (x -0.08 to 4.36, y -1.12 to 1.12, z 0.08-1.52 m) and the door's
swing (x 1.60-2.76, y 0.88-2.00, z 0.16-1.40 m), two cells between levels. The car's solid cells (the body round the
cabin, the seats, the dashboard and the cargo floor, less the window and the door's aperture) are chosen by cell centre
and cut out with topoSet and subsetMesh, so the solids are stepped on the 4 cm cells. The cut faces are sorted into
`bodyExterior`, `dashboard`, `seats` and `cabinInterior` (every step of the windscreen and the hatch glass that faces
cabin air, 1,326 faces, is `cabinInterior`); the openings are face zones on the side walls' inner planes (y = ±0.68 m),
positive into the cabin, and the heads, the rows and the cabin cell zones. **285,399 cells**, 4 cm over the car,
275,310 of them hexahedra and 10,089 the split-face cells at the refinement steps. `checkMesh` OK, non-orthogonality
at most 25.24°, skewness at most 0.33. **`checkMesh -allTopology -allGeometry` fails two of its extra checks**: 68
cells with a small determinant in the shallow wedges of air at the stepped glass, and 9,392 concave cells, the
split-face cells at the refinement steps. Both logs are written; `results/mesh_car.json` has the patch, opening and
head-box sizes. One mesh, no mesh study.

**The monitor** (`scripts/diagnostics.template`, a coded function object run every step, one row every 0.125 s and at
the start of every swing into `postProcessing/diagnostics89/diagnostics.csv`; the folder keeps `sedanStillAir`'s name):
the volume, mass, volume- and mass-mean temperature, outside-air mass and excess enthalpy above 310.93 K of the cabin,
of each row and of each head box; the gross flow each way through each opening, in m³/s and kg/s, with the enthalpy
and tracer it carries and its diffusive heat; the heat into the air from each hot patch; the door's angle, its masked
volume, the power it gives the air and how well the masked air follows it; the hottest and coldest cabin air, the
fastest air, and the twelve cells of highest Courant number on each rank; and, summed every step, the surfaces' heat
and the enthalpy advected and diffused through the openings. The planes: plans at head height (z 1.14 m, interpolated
and as cell values), at 0.90 m and at 1.30 m every 0.125 s, three lengthwise and three cross sections (the rows and
the cargo space) every 0.25 s, three of them again at every swing's start, and the 316.48 K isosurface every 0.25 s,
with T, U, the tracer and the door's drag, from t = 0.

## Results

`results/summary.txt`, `results/<run>/history.csv` (every monitor row) and `results/<run>/per_swing.csv` (the gross
volume each way through each opening in each swing and each phase of it), from `scripts/extract_results.py`; the tests
before production are `results/tests.json`.

| heads, °F | 0.5 s | 2.4 s | 7.2 s | 12 s | 30 s | 48 s | 60 s |
|---|---:|---:|---:|---:|---:|---:|---:|
| evenSwing | 114.53 | 116.64 | 113.43 | 113.07 | 108.17 | 108.98 | **108.82** |
| fastSlow | 114.94 | 117.19 | 114.99 | 113.00 | 109.07 | 110.26 | **110.30** |
| evenSwing, front/rear row | 119.7/111.1 | 117.6/116.0 | 115.1/112.3 | 115.8/111.2 | 112.5/105.3 | 110.8/107.8 | 110.6/107.6 |
| fastSlow, front/rear row | 119.5/111.9 | 115.1/118.6 | 114.0/115.6 | 111.9/113.8 | 108.5/109.4 | 109.1/111.0 | 109.2/111.0 |

| | 3 s | 10 s | 30 s | 60 s |
|---|---:|---:|---:|---:|
| outside air at the heads, evenSwing, % | 34.1 | 41.3 | 78.9 | 92.5 |
| outside air at the heads, fastSlow, % | 34.3 | 62.1 | 84.7 | 95.4 |
| outside air in the cabin, evenSwing, % | 15.7 | 36.2 | 73.0 | 91.7 |
| outside air in the cabin, fastSlow, % | 22.4 | 47.8 | 80.6 | 95.3 |
| the cabin's starting excess heat gone, evenSwing, % | 13.7 | 26.8 | 45.4 | 49.9 |
| the cabin's starting excess heat gone, fastSlow, % | 18.9 | 33.5 | 44.1 | 46.1 |

Of the times in the first table, 2.4, 7.2, 12, 48 and 60 s are swing starts, both doors shut; at 0.5 s the even door
is a third open and the fast-slow one held open, and at 30 s the even door is fully open and the fast-slow one closing.
**The ranking flips within swings**: from 0.125 s on the
heads' means are within -6.5 to +7.1 °F of each other, evenSwing the cooler at 81% of the monitor times, and they
cross 51 times, first at 0.49 s and last at 58.03 s. Averaged over the 2.4 s swing that ends at each time, evenSwing
is 1.4 °F cooler at 2.4 s, 0.2 °F at 7.2 s, 0.4 °F warmer at 12 s, 0.4 °F cooler at 30 s and 1.2 °F at 60 s, and the
cooler at every 0.125 s from 18.3 s to the end. The cabin starts with 38.19 kJ above the outside air in both runs.
**Not every head agrees**: fastSlow's front row ends cooler (109.2 against 110.6 °F) and its rear row warmer (111.0
against 107.6 °F), and the rear row's three heads outweigh the front's two in the mean.

**Where the air goes**, as gross volumes each way a swing, the mean of swings 2-25 (`per_swing.csv`, trapezoidal over
the monitor rows):

| m³ a swing | door aperture in | door aperture out | rear window in | rear window out |
|---|---:|---:|---:|---:|
| evenSwing, whole swing | 0.305 | 0.428 | 0.334 | 0.218 |
| evenSwing, opening (1.2 s) | 0.021 | 0.348 | 0.327 | 0.003 |
| evenSwing, closing (1.2 s) | 0.284 | 0.081 | 0.008 | 0.215 |
| fastSlow, whole swing | 0.534 | 0.570 | 0.316 | 0.288 |
| fastSlow, opening (0.4 s) | 0.019 | 0.316 | 0.299 | 0.003 |
| fastSlow, held open (0.4 s) | 0.114 | 0.110 | 0.013 | 0.018 |
| fastSlow, closing (1.6 s) | 0.401 | 0.144 | 0.004 | 0.266 |

Opening the door draws outside air in at the rear window and throws cabin air out of the aperture; closing it does
the reverse, both ways at about the same volume whatever the law. What the slow close adds is time: while the door
creeps shut outside air comes in round its free edge, 0.40 m³ against the even swing's 0.28 m³ a swing, and the door
held open trades another 0.11 m³ each way. So the fast-slow door moves about 1.4 times the even swing's air in all,
356 against 266 L/s over the minute, and its cabin's outside-air share is the higher at every monitor time from 0.125 s on. **A gross
flow does not say whether the same air comes back**, and the tracer is the measure of replacement: it favours
fastSlow, the temperature at the heads does not.

**Why more outside air does not mean cooler heads.** The hot surfaces keep heating the air that passes them, more
when it moves faster. Over the minute the dashboard and seats give the air 28.9 kJ in evenSwing and 42.4 kJ in
fastSlow, and with the rest of the inside 44.0 and 64.2 kJ; at 60 s they give 832 and 952 W. Both cabins level off
near 108-110 °F at the heads, against 100 °F outside, and fastSlow's cabin has lost less of its starting excess heat
at 60 s, 46.1% against 49.9%, though more of its air is from outside.

**Is it believable?** `sedanStillAir`'s door, swung evenly at twice this pace (1.2 s, 50 swings) in a sedan of
2.76 m³, moved about 600 L/s and levelled at 107 °F at the heads with 92% outside air in the cabin by 30 s. Here, at
half the pace in a cabin of 3.22 m³, the even swing moves 266 L/s and reaches 108-109 °F and 92% at 60 s. The door's sweep,
½ L² θ h = 0.61 m³ each way a swing for a 1.00 m door to 65° over 1.08 m of height, bounds what it pumps: the even
swing's aperture passes 0.31 m³ in and 0.43 m³ out a swing.

**Checks.** The cabin's simplified energy budget over 1-60 s, the change in its air's enthalpy against the hot
surfaces' heat and the enthalpy advected and diffused through the openings, each summed at every step, closes to
**-338 J (-2.20%) of the net change in evenSwing and +317 J (+2.26%) in fastSlow**, 0.33% and 0.22% of the heat that
passed through; the pressure work and kinetic energy that the door's work goes into are not separated from it. No
final pressure solve reached its cap in either run, and ω and T were never bounded; SST's k needed bounding 201 times
in evenSwing and 69 times in fastSlow. The runs took 7,462 and 10,467 steps.

## What the clip shows, and what it does not

The clip shows the plan at head height, z 1.14 m, as cell values, of the whole car seen from above with the nose up,
"Swing it evenly" beside "Fast open, slow close", **from the moment the window opens to 60 s of the solve** at three
times speed, one solved write a frame, 481 frames at 24 fps, with both doors swinging to the last frame. It is
coloured by air temperature on a 100-120 °F scale. Each panel carries one number: the heads' mean **averaged over the
last swing (2.4 s of flow)**, rounded to the nearest °F, since the instantaneous mean swings about 3 °F within each
swing and would change every third frame. On screen the two numbers are equal on 42% of frames and never more than
1 °F apart.

- **The drawn doors follow the solved ones** within 1.54° of the masked cells at every write.
- **About 0.3% (evenSwing) and 0.05% (fastSlow) of the air in view is hotter than the scale's 120 °F**, against the
  headrests and dashboard, and shows as its top colour. The cap changes no number.
- **The moving streaks are drawn, not solved**: parcels moved through the plane's horizontal velocity after the solve.

## What it cannot

- **A near tie is not a ranking.** The gap at 60 s is 1.5 °F instantaneous and 1.2 °F over the last swing, the curves
  cross within swings, and there is no mesh or time-step study and one run each. What the case does show firmly is
  that the fast open, pause and slow close does not cut the air drawn back in through the door; it draws more.
- **The door is a drag term on a fixed mesh, and it conducts heat.** The masked cells stop the air but stay gas, so
  heat and the tracer diffuse through the door's slab, swinging or shut, and its edge is smeared over one cell. In the
  tests below **the shut door leaked 2.9% of the rear window's outflow at worst and 1.6% on average** over 1-2 s,
  against the 2% we aimed for, and nothing inwards; K was left at 1e6 rather than raised. While it swings the slab's
  inner corner sweeps 20 mm past the aperture's rear edge near 11°, smoothed over by the one-cell mask.
- **The extended mesh check fails** on 68 small-determinant cells at the stepped glass and 9,392 concave split-face
  cells at the refinement steps; the standard check passes.
- **The rear window's open height is our estimate** (the glass 8 cm above the sill), as are the cabin's inside
  sizes; the outside sizes are a class's typical figures, not one car's. The cabin starts uniform at its mean
  temperature, not stratified.
- **Still air only, airing only.** No wind, no A/C, no driving off, no sun on the car during the minute, no body vents
  and no leaks through the seals, and no people: nobody stands in the door's opening, and nothing is said about the
  effort of fanning. The surfaces are held at temperatures measured in mid-size sedans, not hatchbacks, and do not
  cool as the air flows over them, which overstates the heat they give back, more so in the faster-moving fast-slow
  cabin. Neither cabin has settled at 60 s.
- **A person's swing is not a half-cosine.** Both laws, the 2.4 s cycle and the 0.4 s hold are ours, and a minute of
  steady fanning is longer than the trick as published.
- **RANS, one run each.** k-ω SST with wall functions; the door's jets and the buoyant plumes are unsteady and these
  are single realisations of them.

## Sources

- Vanos et al., 2018, "Evaluating the impact of solar radiation on pediatric heat balance within enclosed, hot
  vehicles", *Temperature* 5(3):276-292, doi 10.1080/23328940.2018.1468205
  (https://pmc.ncbi.nlm.nih.gov/articles/PMC6204985): Table 1's final values for the mid-size sedan in the sun, twelve
  trials, average a cabin of 48.7 °C, a dashboard of 73.8 °C and a seat of 53.9 °C (our means of the table's values),
  as in `sedanStillAir`.
- US patent 6,105,208, a vehicle door check (https://patents.google.com/patent/US6105208): "the soft open position is
  normally about 65-72°", as summarised by a search.
- The outside sizes: the class's typical published figures for a current European C-segment five-door hatchback,
  4,284 mm long, 1,789 mm wide without mirrors, 1,456 mm tall, 2,636 mm wheelbase.
- Motor1, 27 Jun 2025 (https://www.motor1.com/news/764069/scientific-trick-instantly-cool-car/): "Open one of your
  car's rear windows. Then, on the opposite side, rapidly open and close the front door".
- KDWB, 8 Jun 2018
  (https://kdwb.iheart.com/featured/the-dave-ryan-show/content/2018-06-08-lifehack-the-quickest-way-to-cool-down-a-hot-car/),
  citing a Thrillist test, the fastest way being to "fan the car with the driver's side door about a half dozen
  times".
- The fast-open, slow-close camp: viewers' comments on `sedanStillAir`'s clip, quoted above.
- The schemes and solution settings: [`weldingFumeExtraction`](../weldingFumeExtraction); the door term, the hot
  surfaces and the monitor: [`sedanStillAir`](../sedanStillAir).

## How the case got here

**The solve.** The case was set up and solved by an agent on one of our own machines and checked by us, on 3 Dec
2026. Before production the agent ran short tests from the start (`results/tests.json`): in still air, with the
cabin at the outside's temperature and the surfaces adiabatic (a set-up these scripts do not write), the fastest air
stayed at 3.5e-4 m/s over 50 steps; the fast-slow door started 0.2 s into its swing, opening at full speed, held its
air to 0.052% of the door's speed on average and 0.52% in the worst cell after 50 steps; the door held shut from 0 to
2 s leaked as above, which failed the 2% aim and is reported, not fixed; and the hot cabin's budget over the first 50
steps of the even swing closed to 1.9% of its change. Two timing probes ran both laws from rest to 7.2 s. No physics,
mesh, scheme, step or corrector setting was changed after a test.

The two runs were then solved from rest side by side, four ranks each on separate cores, each from 0 to 60 s in one
go, with no restart: evenSwing took 7,183 s of wall time (2.0 h) and fastSlow 9,747 s (2.7 h). With the mesh, the tests
and the probes the study used 5.53 h of the 10 h we allow a solve, counting the two runs separately. A check at 30 s
would have stopped both had the two cabins come out alike (heads within 0.5 K and under 5% of the head plane
differing by more than 1 K at 3 s); they differed by 0.503 K and 62%.

**This case's scripts are a tidied copy of the ones that solved it.** The solved runs were driven by the agent's own
launcher, which pinned each rank to a core and carried an `abort` function object that would end a run cleanly at a
write; here `run_case.py` launches `mpirun` directly and the `abort` object is left out. **`./Allrun` has not been run
end to end, and no rebuilt run was solved**: the machine's cores were busy with other solves. A straight run will not
repeat the solved runs bit for bit, since scotch's decomposition can differ from machine to machine and the round-off
grows in a turbulent buoyant flow.

## Running it

You need [OpenFOAM](https://www.openfoam.com) v2512 or near it with MPI, and Python 3 with NumPy.

    cd cases/hatchbackDoorSwing
    ./Allrun evenSwing          # [nProcs], default 4; builds the mesh first
    ./Allrun fastSlow           # default 4
    python3 scripts/extract_results.py runs results

The first `Allrun` builds the mesh in `runs/mesh/` with `scripts/build.py` (blockMesh, one serial castellated
snappyHexMesh of the whole domain, then topoSet, subsetMesh, createPatch, the face and cell zones and both checkMesh
runs; a few minutes, most of it Python reading the meshes). Each run is then written into `runs/<run>/` by
`scripts/run_case.py` and `scripts/prepare.py` (`0/` from the still start, `constant/` and `system/` from `template/`
and the scripts, the door's code and the monitor's), its t = 0 planes are written, it is decomposed by scotch into
collated `processors<n>/` and solved from 0 to 60 s. The door's term and the monitor are coded and compiled when the
solve starts. `./Allrun --setup-only <run> [nProcs]` stops before the solve; `python3 scripts/run_case.py <run> --steps
N` (from `scripts/`) solves only N steps; `--resume --end <t>` continues from the latest write, keeping the monitor's
earlier file, which `extract_results.py` joins on. Extra `mpirun` arguments go in `MPIRUN_ARGS`. `./Allclean` removes
the runs and the mesh. The solved runs took about 2.0 h (evenSwing) and 2.7 h (fastSlow) on four ranks.

Each run writes 481 times of four plans and 241 of six sections and an isosurface over the whole domain (gzipped as
they are finished), the fields every 10 s, and its monitor. `results/` holds the summary, each run's monitor history
and per-swing volumes, the mesh audit, the tests' report and the angle-law check; no fields, meshes, planes or logs.
The files in `results/` other than `tests.json`, `mesh_car.json` and `motion_checks.json`, which are the solve's own
reports, are what `scripts/extract_results.py` wrote from the solved runs' monitors.

Checked from a copy of this case on 3 Dec 2026, on one core: `build.py` rebuilt the solved run's mesh byte for byte
(`points`, `faces`, `owner`, `neighbour`, `boundary`, `cellZones` and `faceZones`, and the `blockMeshDict`,
`snappyHexMeshDict`, `topoSetDict` and `createPatchDict` that made it) in about five and a half minutes, with checkMesh
OK at 285,399 cells and the extended check's same two failures. `prepare.py` wrote both runs' `0/` fields,
`constant/g`, `fvOptions` and `turbulenceProperties`, and `system/fvSchemes`, `fvSolution`, `decomposeParDict` and
`initialSurfaces` byte for byte as the solved runs had them; `thermophysicalProperties` differs only in a comment we
corrected, and `controlDict` only in the `abort` function object the solved runs carried, left out here. `./Allrun
--setup-only fastSlow` then wrote the t = 0 planes and decomposed the run into four in 14 s. `extract_results.py`,
run on the solved runs' monitors, gave the numbers above, which agree with the solve's own report to its last digit.
No solver step was run.
