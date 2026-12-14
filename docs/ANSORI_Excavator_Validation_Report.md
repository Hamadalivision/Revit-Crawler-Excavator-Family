# ANSORI Hydraulic Crawler Excavator: validation report

Version tested: `ANSORI_Hydraulic_Crawler_Excavator_v06.rfa` (identical to the main file `ANSORI_Hydraulic_Crawler_Excavator.rfa`). Revit 2025. All checks below were run automatically inside Revit by `exa_main.py` (`build_main` / `run_qa`); raw results are in `exa_qa.json`. Nothing in this report is a manual estimate: if a check was not run, it is listed under Not tested.

## Summary

| Check | Result |
|---|---|
| Family opens, nested families load (Track_Left, Track_Right, UpperStructure, which in turn host the cab, boom, stick, bucket, cylinders, links, shoes, rollers, sprocket and idler families) | PASS |
| Parameter flex tests (geometry measured after each change) | 24 / 24 PASS |
| Host states: effective angles and reported values vs independent Python kinematics | 21 / 21 PASS |
| Joint check in the upper structure (pin origins and member directions vs kinematics) | 20 / 20 states PASS, max error 0.0000 m / 0.000 deg |
| Solid-to-solid clash check, upper structure (11 rigid bodies) | 20 / 20 states with 0 clashes |
| Clash check, whole machine (host, both tracks, upper) | 21 / 21 states with 0 clashes |
| Track shoe and roller counts, track clash check | 5 / 5 PASS |
| Materials: every solid has an EXA material | PASS (22 materials) |
| Type switching (600 / 700 / 800 mm shoes) | 3 / 3 PASS |
| Save incremental version, save main file | PASS (v01 ... v06 kept) |
| Close and reopen: parameters present, types present, flex after reopen | PASS (173 parameters, 0 missing) |
| Branding: ANSORI is native Revit model text inside EXA_Boom (both sides); no other brand text or logo anywhere | PASS (checked in renders and in the build scripts) |

## Parameter flex tests

| Parameter | Value | Check | Expected | Measured | Result |
|---|---|---|---|---|---|
| Track_Length | 4.8 | track_l xmax | 2.4 | 2.3986 | PASS |
| Track_Gauge | 2.5 | track_l ymax | 1.55 | 1.55 | PASS |
| Track_Gauge | 2.5 | track_r ymin | -1.55 | -1.55 | PASS |
| Track_Shoe_Width | 0.7 | track_l ymax | 1.545 | 1.545 | PASS |
| Track_Shoe_Count | 46 | track_l dsolids | -21.0 | -21.0 | PASS |
| Track_Shoe_Count | 52 | track_r dsolids | 21.0 | 21.0 | PASS |
| Track_Roller_Count | 7 | track_l dsolids | -16.0 | -16.0 | PASS |
| Track_Roller_Count | 11 | track_r dsolids | 16.0 | 16.0 | PASS |
| Ground_Clearance | 0.52 | car_body zmin | 0.52 | 0.52 | PASS |
| Upper_Chassis_Width | 2.9 | mat:EXA_Counterweight_Charcoal ymax | 1.45 | 1.45 | PASS |
| TailSwingRadius | 3.0 | mat:EXA_Counterweight_Charcoal rmax | 3.0 | 3.0 | PASS |
| TailSwingRadius | 2.85 | mat:EXA_Counterweight_Charcoal rmax | 2.85 | 2.8547 | PASS |
| Counterweight_Length | 1.0 | mat:EXA_Counterweight_Charcoal xmax | -1.89 | -1.89 | PASS |
| Upper_Chassis_Length | 4.7 | mat:EXA_Light_Lens xmax | 1.866 | 1.866 | PASS |
| Upper_Carriage_Rotation | 90.0 | mat:EXA_Counterweight_Charcoal ymin | -2.8792 | -2.8792 | PASS |
| Upper_Carriage_Rotation | 180.0 | mat:EXA_Counterweight_Charcoal xmax | 2.8792 | 2.8792 | PASS |
| Upper_Carriage_Rotation | -45.0 | mat:EXA_Counterweight_Charcoal ymax | 2.7681 | 2.7681 | PASS |
| Upper_Carriage_Rotation | -45.0 | mat:EXA_Counterweight_Charcoal rmax | 2.89 | 2.89 | PASS |
| Cabin_Width | 1.1 | mat:EXA_Glass_Tinted ymin | 0.253 | 0.253 | PASS |
| Cabin_Length | 1.9 | mat:EXA_Glass_Tinted xmin | -0.43 | -0.43 | PASS |
| Bucket_Width | 1.3 | mat:EXA_Bucket_Steel ymax | 0.45 | 0.45 | PASS |
| Boom_Section_Thickness | 0.62 | mat:EXA_Brand_Charcoal ymax | 0.116 | 0.116 | PASS |
| Boom_Section_Thickness | 0.62 | mat:EXA_Brand_Charcoal ymin | -0.516 | -0.516 | PASS |
| Hydraulic_Rod_Diameter | 0.1 | mat:EXA_Chrome ymax | 0.27 | 0.27 | PASS |

Track_Length 4.8 measures 2.3986 against 2.4000: the 1.4 mm difference is the tessellated sprocket/idler outline and is inside the 5 mm tolerance.

## Configuration states (host)

| State | Effective angles (boom, stick, bucket, slew) | Reported values match kinematics | Clashes |
|---|---|---|---|
| default | 38, 125, 80, 0 | yes | 0 |
| manual boom 50 | 50, 125, 80, 0 | yes | 0 |
| manual stick 60 | 38, 60, 80, 0 | yes | 0 |
| manual bucket 10 | 38, 125, 10, 0 | yes | 0 |
| clamp boom 80 -> 58 | 58, 125, 80, 0 | yes | 0 |
| clamp stick 20 -> 60 | 38, 60, 80, 0 | yes | 0 |
| envelope low: boom -40 -> -35, stick 145, bucket 88 | -35, 145, 88, 0 | yes | 0 |
| envelope high: boom 58, stick 60, bucket -20 | 58, 60, -20, 0 | yes | 0 |
| Boom_Length 6.2 | 38, 125, 80, 0 | yes | 0 |
| Stick_Length 3.3 | 38, 125, 80, 0 | yes | 0 |
| Bucket_Depth 1.6 | 38, 125, 80, 0 | yes | 0 |
| rotation 135 | 38, 125, 80, 135 | yes | 0 |
| preset 1 Travel / transport | 15, 145, 80, 0 | yes | 0 |
| preset 2 Boom raised | 58, 90, 60, 0 | yes | 0 |
| preset 3 Boom lowered (deep digging) | -35, 100, 60, 0 | yes | 0 |
| preset 4 Stick extended (max reach) | 20, 60, 0, 0 | yes | 0 |
| preset 5 Stick retracted | 38, 145, 60, 0 | yes | 0 |
| preset 6 Bucket open (dump) | 45, 90, -20, 0 | yes | 0 |
| preset 7 Bucket curled | 38, 125, 88, 0 | yes | 0 |
| preset 8 Digging position | 10, 90, 40, 0 | yes | 0 |
| preset 9 Upper rotated 90 deg, digging | 10, 90, 40, 90 | yes | 0 |

## Joint and clash check in the upper structure

| State | Max pin origin error (m) | Max direction error (deg) | Clashes over 264 solids |
|---|---|---|---|
| default | 0.0000 | 0.000 | 0 |
| manual boom 50 | 0.0000 | 0.000 | 0 |
| manual stick 60 | 0.0000 | 0.000 | 0 |
| manual bucket 10 | 0.0000 | 0.000 | 0 |
| clamp boom 80 -> 58 | 0.0000 | 0.000 | 0 |
| clamp stick 20 -> 60 | 0.0000 | 0.000 | 0 |
| envelope low: boom -40 -> -35, stick 145, bucket 88 | 0.0000 | 0.000 | 0 |
| envelope high: boom 58, stick 60, bucket -20 | 0.0000 | 0.000 | 0 |
| Boom_Length 6.2 | 0.0000 | 0.000 | 0 |
| Stick_Length 3.3 | 0.0000 | 0.000 | 0 |
| Bucket_Depth 1.6 | 0.0000 | 0.000 | 0 |
| preset 1 Travel / transport | 0.0000 | 0.000 | 0 |
| preset 2 Boom raised | 0.0000 | 0.000 | 0 |
| preset 3 Boom lowered (deep digging) | 0.0000 | 0.000 | 0 |
| preset 4 Stick extended (max reach) | 0.0000 | 0.000 | 0 |
| preset 5 Stick retracted | 0.0000 | 0.000 | 0 |
| preset 6 Bucket open (dump) | 0.0000 | 0.000 | 0 |
| preset 7 Bucket curled | 0.0000 | 0.000 | 0 |
| preset 8 Digging position | 0.0000 | 0.000 | 0 |
| preset 9 Upper rotated 90 deg, digging | 0.0000 | 0.000 | 0 |

## Tracks

| State | Shoes (expected) | Rollers (expected) | Clashes | Result |
|---|---|---|---|---|
| default | 49 (49) | 9 (9) | 0 | PASS |
| 46 shoes, 7 rollers | 46 (46) | 7 (7) | 0 | PASS |
| 52 shoes, 11 rollers | 52 (52) | 11 (11) | 0 | PASS |
| Track_Length 4.8 | 49 (49) | 9 (9) | 0 | PASS |
| Track_Length 4.1 | 49 (49) | 9 (9) | 0 | PASS |

## Types

| Type | Shoe width | Overall_Width | Result |
|---|---|---|---|
| ANSORI 22t - 700 mm shoes | 0.70 | 3.090 | PASS |
| ANSORI 22t - 800 mm shoes | 0.80 | 3.190 | PASS |
| ANSORI 22t - 600 mm shoes | 0.60 | 2.990 | PASS |

## Clashes found and fixed during QA (v03 to v06)

The first full QA run (v03) found part-to-part interferences. They were reproduced in a 2D side-view model (`clash2d.py`, same polygons as the Revit families, matching the Revit volumes to 3 significant figures), fixed in the design, rebuilt and re-tested:

| Clash (v03) | Cause | Fix |
|---|---|---|
| Upper frame x boom cylinder base eye | Frame front corner (x 1.00) inside the eye radius at C0 | Frame ends at x 0.85; base lugs start at 0.84 |
| Boom nose x stick pivot plates and stick body | Fork plates overlapped the stick by 5 mm; boom box ended only 0.40 m behind the pin | Fork plates moved out (0.215 / 0.29 m); boom box ends 0.85 m behind the pin with a tapered nose clevis |
| Boom bracket x stick cylinder cap; stick bracket x bucket cylinder cap | Bracket plates (0.07..0.11 m) inside the barrel radius | Brackets moved to 0.11..0.15 / 0.10..0.14 m; cylinder eyes widened to match |
| Stick tail web x stick cylinder rod eye | Web corner 0.09 m from the rod pin (eye radius 0.11) | Web corner moved back |
| Stick bucket pin boss x bucket top plate | Top plate 0.15 m from the bucket pin (boss radius 0.19) | Top plate moved to 0.23 m |
| Stick (fully extended) x boom; boom cylinder x car body (boom fully down) | Mechanism limits allowed the stick tail into the boom and the boom cylinders into the car body | Stick limits 60..145 deg (was 30..160); boom lower limit -35 deg (was -40) |
| Deck x boom (boom down) | Deck plate under the boom foot | Boom well: deck stops at x 0.60 between the foot brackets |
| Idler flange x shoe bushings; rollers touching shoes | Flange radius 0.29; zero gap | Flange radius 0.26; 1 mm running gap on the rollers |

## Limitations (stated openly)

1. **Overall_Height is an approximation.** It is the highest of the boom knee top, boom tip and stick tail plus offsets, or the 3.21 m guardrail. Against the measured geometry the error is -0.268 to +0.042 m over the tested states (worst case: boom 58 deg with the stick at 60 deg, where the bucket cylinder is higher than the formula assumes).
2. **Positions are pin heights.** Boom_Position, Stick_Position and Bucket_Position report the heights of the boom tip pin, bucket pin and tooth tip. They are read-outs, because the angles drive the mechanism.
3. **Cylinder extensions are read-outs.** They follow from the angles. Driving an angle and an extension at the same time would over-constrain the mechanism.
4. **Angles are clamped, not rejected.** Out-of-range inputs are clamped to the limits (for example Boom_Angle 80 gives 58). Revit shows the typed value in the parameter and the effective value in BoomAng, StickAng and BucketAng.
5. **Track shoes.** Each crawler holds 22 instances per run with visibility formulas, plus 6 fixed shoes around each end (sprocket and idler). Track_Shoe_Count is honoured exactly up to 56 shoes (12 end shoes plus up to 2 x 22 run shoes); it was tested at 46, 49 and 52. The end shoes do not re-pitch, so the shoe spacing on the end arcs stays fixed when Track_Length changes.
6. **EZ_MaxReach is a conservative bound** (boom + stick + bucket + 0.55 m = 10.6 m). The kinematic maximum within the limits is 10.47 m.
7. **Level of detail.** All geometry is modelled at LOD 350 level: pins, bosses, hoses, seals, cab interior and individual shoes. There is no Coarse/Medium/Fine visibility switch. LOD 200 and 300 are not separate representations, so the family is heavy (about 1,160 solids in the host).
8. **Clash checking granularity.** Revit flattens nested non-shared geometry in the host. The rigid-body clash and joint checks therefore run inside the upper and track families (one body per nested instance), and the host-level check covers host, tracks and upper as 4 bodies.
9. **Bucket below grade.** Presets 3, 8 and 9 (deep digging) place the bucket below ground level, as intended. No terrain clash is checked.
10. **Dimensions.** Values marked *estimated* in the dimensional spec are engineering estimates from the reference photograph, not manufacturer data.

## Not tested

- Loading the family into a project and scheduling it there (the family was tested as a family document only).
- Revit versions other than 2025.
- Performance with many instances in one project.
