# ANSORI Hydraulic Crawler Excavator: parameter schedule

Family: `ANSORI_Hydraulic_Crawler_Excavator.rfa` (Revit 2025, Generic Model, 173 parameters, 3 types).
Every parameter requested in the brief is listed. **Driving** parameters change geometry directly. **Reported** parameters are formula read-outs of the posed geometry: they cannot be typed in, because driving both an angle and the matching cylinder extension (or a position) would over-constrain the mechanism. Values are the family defaults (types: 600 / 800 / 700 mm shoes).

| Parameter | Role | Unit | Default | Meaning | Geometric effect |
|---|---|---|---|---|---|
| Overall_Length | reported | m | 8.3687 | Front-most point (bucket, stick end, boom tip, tracks or upper front) to the counterweight / track rear | Read-out of the posed geometry |
| Overall_Width | reported | m | 2.99 / 3.19 / 3.09 | max(Track_Gauge + Track_Shoe_Width, Upper_Chassis_Width) | Read-out; changes with the shoe type |
| Overall_Height | reported | m | 6.1687 | Highest of boom knee top, boom tip, stick tail and cab/guardrail (3.21 m) | Read-out; approximation, see validation report |
| Upper_Chassis_Length | driving | m | 4.49 | Counterweight rear (tail swing radius) to the upper front | Moves the front deck, tool box, step and work light |
| Upper_Chassis_Width | driving | m | 2.74 | Width of the upper structure | Moves both side faces of the deck, engine house and counterweight |
| Track_Length | driving | m | 4.404 | Overall crawler length | Moves sprocket and idler ends; re-spaces rollers and shoes |
| Track_Width | reported | m | 0.6 / 0.8 / 0.7 | = Track_Shoe_Width (crawler belt width) | Read-out |
| Track_Gauge | driving | m | 2.39 | Centre-to-centre distance of the crawlers | Moves both track instances and the car body legs |
| Ground_Clearance | driving | m | 0.48 | Car body underside above ground | Moves the car body bottom face |
| Boom_Length | driving | m | 5.68 | Boom foot pin to boom tip pin | Stretches the boom front leg; moves the whole front attachment |
| Boom_Angle | driving | deg | 38.0 | Boom pin line above horizontal (manual mode; clamped to Boom_Angle_Min..Max) | Rotates boom; cylinders and attachment follow |
| Boom_Position | reported | m | 5.247 | Height of the boom tip pin above ground | Read-out |
| Stick_Length | driving | m | 2.92 | Stick (arm) boom pin to bucket pin | Stretches the stick; moves bucket and linkage |
| Stick_Angle | driving | deg | 125.0 | Angle from the boom line down to the stick line (clamped to Stick_Angle_Min..Max) | Rotates the stick |
| Stick_Position | reported | m | 2.331 | Height of the bucket pin above ground | Read-out |
| Bucket_Width | driving | m | 1.19 | Bucket width without side cutters | Moves side plates, teeth spacing, wear strips |
| Bucket_Depth | driving | m | 1.45 | Bucket pin to tooth tip | Moves the lip, teeth and back plate end |
| Bucket_Angle | driving | deg | 80.0 | Bucket curl from the stick line (clamped to Bucket_Angle_Min..Max) | Rotates the bucket; H-link, side links and cylinder close the four-bar |
| Bucket_Position | reported | m | 2.0048 | Height of the tooth tip above ground (negative = below grade) | Read-out |
| Boom_Cylinder_Extension | reported | m | 1.0338 | Rod extension = pin-to-pin length - closed length 1.80 m | Read-out; the cylinder geometry stretches with it |
| Stick_Cylinder_Extension | reported | m | 1.1222 | Pin-to-pin length - closed length 2.50 m | Read-out; the cylinder geometry stretches with it |
| Bucket_Cylinder_Extension | reported | m | 1.0071 | Pin-to-pin length - closed length 1.90 m | Read-out; the cylinder geometry stretches with it |
| Upper_Carriage_Rotation | driving | deg | 0.0 | Slew angle of the upper structure (preset 9 overrides it) | Rotates the upper and attachment about the slew centre |
| Cabin_Width | driving | m | 0.98 | Cab width | Moves the cab side walls, door and glass |
| Cabin_Length | driving | m | 1.75 | Cab length | Moves the cab rear wall |
| Counterweight_Length | driving | m | 0.85 | Counterweight depth (front face to tail) | Moves the counterweight front face |
| Track_Shoe_Width | driving (type) | m | 0.6 / 0.8 / 0.7 | Shoe width; drives the 3 types (600 / 700 / 800 mm) | Widens every shoe and the crawler belt |
| Track_Shoe_Count | driving | integer | 49 | Shoes per crawler (visible count = this value) | Shows/hides shoes and re-pitches the upper and lower runs |
| Track_Roller_Count | driving | integer | 9 | Bottom rollers per crawler (up to 11) | Shows/hides rollers and re-spaces them |
| Boom_Section_Thickness | driving | m | 0.56 | Boom box width | Moves both boom side plates, flanges and the ANSORI text planes |
| Hydraulic_Rod_Diameter | driving | m | 0.09 | Piston rod diameter (all 4 cylinders) | Changes rod, barrel and cap radii |
| Configuration_Preset | driving | integer | 0 | 0 = manual angles; 1-9 = presets (table below) | Selects the effective angles |
| TailSwingRadius | driving | m | 2.89 | Counterweight tail swing radius, 2.89 m (reference machine; 2.85 m on the narrow version) | Moves the counterweight arc |
| Boom_Angle_Min / _Max | limit | deg |  | -35 / 58 | Clamp for Boom_Angle |
| Stick_Angle_Min / _Max | limit | deg |  | 60 / 145 | Clamp for Stick_Angle |
| Bucket_Angle_Min / _Max | limit | deg |  | -20 / 88 | Clamp for Bucket_Angle |
| Bucket_Tip_Radius | reported | m | 3.7659 | Horizontal distance slew centre to tooth tip | Read-out |
| EZ_MaxReach | reported | m | 10.6 | Conservative bound 0.55 + Boom + Stick + Bucket (10.6 m); the kinematic maximum is 10.47 m | Used by the site exclusion-zone tooling, not geometry |

## Configuration presets (`Configuration_Preset`)

Each preset is stored in editable `PresetN_*` parameters, so the table can be re-tuned without editing formulas.

| # | Configuration | Boom | Stick | Bucket | Slew |
|---|---|---|---|---|---|
| 0 | Manual (the *_Angle parameters, clamped) | Boom_Angle | Stick_Angle | Bucket_Angle | Upper_Carriage_Rotation |
| 1 | Travel / transport | 15.0 | 145.0 | 80.0 | Upper_Carriage_Rotation |
| 2 | Boom raised | 58.0 | 90.0 | 60.0 | Upper_Carriage_Rotation |
| 3 | Boom lowered (deep digging) | -35.0 | 100.0 | 60.0 | Upper_Carriage_Rotation |
| 4 | Stick extended (max reach) | 20.0 | 60.0 | 0.0 | Upper_Carriage_Rotation |
| 5 | Stick retracted | 38.0 | 145.0 | 60.0 | Upper_Carriage_Rotation |
| 6 | Bucket open (dump) | 45.0 | 90.0 | -20.0 | Upper_Carriage_Rotation |
| 7 | Bucket curled | 38.0 | 125.0 | 88.0 | Upper_Carriage_Rotation |
| 8 | Digging position | 10.0 | 90.0 | 40.0 | Upper_Carriage_Rotation |
| 9 | Upper rotated 90 deg, digging | 10.0 | 90.0 | 40.0 | 90.0 |

## Kinematic formulas (excerpt)

The pin positions are computed in the family by these formulas (identical to `exa_design.pose()`):

```
BoomAng     = if(Configuration_Preset = 1, Preset1_Boom, if(Configuration_Preset = 2, Preset2_Boom, if(Configuration_Preset = 3, Preset3_Boom, if(Configuration_Preset = 4, Preset4_Boom, if(Configuration_Preset = 5, Preset5_Boom, if(Configuration_Preset = 6, Preset6_Boom, if(Configuration_Preset = 7, Preset7_Boom, if(Configuration_Preset = 8, Preset8_Boom, if(Configuration_Preset = 9, Preset9_Boom, if(Boom_Angle > Boom_Angle_Max, Boom_Angle_Max, if(Boom_Angle < Boom_Angle_Min, Boom_Angle_Min, Boom_Angle)))))))))))
ArmAbs      = BoomAng - StickAng
BkAbs       = ArmAbs - BucketAng
KTx         = 550 mm + Boom_Length * cos(BoomAng)
KTz         = 1750 mm + Boom_Length * sin(BoomAng)
KBx         = KTx + Stick_Length * cos(ArmAbs)
KBz         = KTz + Stick_Length * sin(ArmAbs)
KTipx       = KBx + Bucket_Depth * cos(BkAbs)
KTipz       = KBz + Bucket_Depth * sin(BkAbs)
KEbx        = 550 mm + 2600 mm * cos(BoomAng) - 350 mm * sin(BoomAng)
KEbz        = 1750 mm + 2600 mm * sin(BoomAng) + 350 mm * cos(BoomAng)
BoomCylL    = sqrt((KEbx - 1100 mm) * (KEbx - 1100 mm) + (KEbz - 1100 mm) * (KEbz - 1100 mm))
KSbx        = 550 mm + 2450 mm * cos(BoomAng) - 1550 mm * sin(BoomAng)
KSbz        = 1750 mm + 2450 mm * sin(BoomAng) + 1550 mm * cos(BoomAng)
KStx        = KTx - 680 mm * cos(ArmAbs) + 140 mm * sin(ArmAbs)
KStz        = KTz - 680 mm * sin(ArmAbs) - 140 mm * cos(ArmAbs)
StickCylL   = sqrt((KStx - KSbx) * (KStx - KSbx) + (KStz - KSbz) * (KStz - KSbz))
KAx         = KTx + (Stick_Length - 370 mm) * cos(ArmAbs) - 170 mm * sin(ArmAbs)
KAz         = KTz + (Stick_Length - 370 mm) * sin(ArmAbs) + 170 mm * cos(ArmAbs)
KDx         = KBx - 50 mm * cos(BkAbs) - 500 mm * sin(BkAbs)
KDz         = KBz - 50 mm * sin(BkAbs) + 500 mm * cos(BkAbs)
KCa         = (640 mm * 640 mm - 700 mm * 700 mm + KADd * KADd) / (2 * KADd)
KCh         = sqrt(abs(640 mm * 640 mm - KCa * KCa))
KCx         = KAx + KCa * KADx / KADd - KCh * KADz / KADd
KCz         = KAz + KCa * KADz / KADd + KCh * KADx / KADd
BucketCylL  = sqrt((KCx - KQbx) * (KCx - KQbx) + (KCz - KQbz) * (KCz - KQbz))
```

The full list of 173 parameters with formulas and per-type values is in `family_parameters.json`.
