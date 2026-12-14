# ANSORI Hydraulic Crawler Excavator: dimensional specification

Class: 22 t hydraulic crawler excavator with mono boom. Units: metres. Origin: slew centre at ground level, X forward (attachment side), Y to the left (cab side), Z up.

**Source key.** *Verified*: taken from the published brochure of the 22 t reference machine (HX220L class) used for the reference photograph; only dimensions are used, no branding. *Estimated*: engineering estimate from the reference proportions. *Computed*: produced by the family's own formulas and checked in Revit QA.

## Main dimensions

| Item | Value | Source | Family parameter |
|---|---|---|---|
| Boom length (pin to pin) | 5.68 | verified | Boom_Length |
| Stick (arm) length | 2.92 | verified | Stick_Length |
| Crawler length | 4.404 | verified | Track_Length |
| Tumbler distance | 3.65 | verified | (derived in track family) |
| Track gauge | 2.39 | verified | Track_Gauge |
| Shoe width (standard) | 0.6 | verified | Track_Shoe_Width |
| Overall width with 600 mm shoes | 2.99 | verified; computed 2.990 | Overall_Width |
| Upper structure width | 2.74 | verified | Upper_Chassis_Width |
| Tail swing radius | 2.89 | verified (narrow version 2.85) | TailSwingRadius |
| Counterweight ground clearance | 1.06 | verified | (fixed) |
| Minimum ground clearance (car body) | 0.48 | verified | Ground_Clearance |
| Cab height | 3.0 | verified | (fixed) |
| Guardrail height | 3.21 | verified | (fixed) |
| Shoes per side | 49 | verified | Track_Shoe_Count |
| Bottom rollers per side | 9 | verified | Track_Roller_Count |
| Carrier rollers per side | 2 | verified | (fixed) |
| Bucket width (0.92 m3) | 1.19 | verified | Bucket_Width |
| Bucket pin to tooth tip | 1.45 | estimated | Bucket_Depth |
| Upper chassis length (tail to front) | 4.49 | estimated | Upper_Chassis_Length |
| Cab width x length | 0.98 x 1.75 | estimated | Cabin_Width, Cabin_Length |
| Counterweight depth | 0.85 | estimated | Counterweight_Length |
| Boom box width | 0.56 | estimated | Boom_Section_Thickness |
| Piston rod diameter | 0.09 | estimated | Hydraulic_Rod_Diameter |
| Boom foot pin (x, z) | 0.55, 1.75 | estimated | - |
| Boom cylinder base pins (x, z) | 1.10, 1.10 | estimated | - |
| Upper deck height | 1.4 | estimated | - |

## Cylinders

| Cylinder | Closed length | Length range used (within the angle limits) | Barrel / rod |
|---|---|---|---|
| Boom (x2, at +/-0.42 m from the boom plane) | 1.80 | 1.86 - 3.09 | barrel r 0.077, rod 0.09 dia |
| Stick | 2.50 | 2.95 - 3.85 | barrel r 0.085 |
| Bucket | 1.90 | 1.95 - 2.95 | barrel r 0.077 |

## Working range (computed from the family kinematics within the angle limits)

| Item | Value |
|---|---|
| Maximum reach from the slew centre (tooth tip) | 10.47 m |
| Maximum reach at ground level | 9.32 m |
| Maximum digging depth (tooth tip) | 5.87 m |
| Maximum tooth-tip height | 6.91 m |

These values come from the modelled geometry with the angle limits set by the clearance study (boom -35..58 deg, stick 60..145 deg, bucket -20..88 deg). They are not checked against the reference brochure working-range chart and should not be quoted as the real machine's performance.

## Reported overall dimensions per configuration (Revit, default type)

| State | Overall_Length | Overall_Height (formula) | Measured height | Bucket_Position | Boom cyl. ext. | Stick cyl. ext. | Bucket cyl. ext. |
|---|---|---|---|---|---|---|---|
| default | 8.369 | 6.169 | 6.127 | 2.005 | 1.034 | 1.122 | 1.007 |
| manual boom 50 | 8.147 | 6.972 | 6.956 | 2.668 | 1.191 | 1.122 | 1.007 |
| manual stick 60 | 10.923 | 5.697 | 5.826 | 2.735 | 1.034 | 0.455 | 1.007 |
| manual bucket 10 | 8.369 | 6.169 | 6.127 | 0.892 | 1.034 | 1.122 | 0.377 |
| clamp boom 80 -> 58 | 7.891 | 7.388 | 7.385 | 3.089 | 1.286 | 1.122 | 1.007 |
| clamp stick 20 -> 60 | 10.923 | 5.697 | 5.826 | 2.735 | 1.034 | 0.455 | 1.007 |
| envelope low: boom -40 -> -35, stick 145, bucket 88 | 8.493 | 3.210 | 3.210 | -0.059 | 0.065 | 1.351 | 1.052 |
| envelope high: boom 58, stick 60, bucket -20 | 10.747 | 7.017 | 7.285 | 6.913 | 1.286 | 0.455 | 0.054 |
| Boom_Length 6.2 | 8.778 | 6.489 | 6.447 | 2.325 | 1.034 | 1.627 | 1.007 |
| Stick_Length 3.3 | 8.389 | 6.169 | 6.127 | 1.625 | 1.034 | 1.122 | 1.386 |
| Bucket_Depth 1.6 | 8.369 | 6.169 | 6.127 | 1.971 | 1.034 | 1.122 | 1.007 |
| rotation 135 | 8.369 | 6.169 | 6.127 | 2.005 | 1.034 | 1.122 | 1.007 |
| preset 1 Travel / transport | 9.326 | 4.081 | 4.059 | 1.708 | 0.702 | 1.351 | 1.007 |
| preset 2 Boom raised | 9.226 | 7.059 | 7.150 | 3.570 | 1.286 | 0.710 | 0.869 |
| preset 3 Boom lowered (deep digging) | 8.493 | 3.210 | 3.210 | -3.197 | 0.065 | 0.822 | 0.869 |
| preset 4 Stick extended (max reach) | 12.125 | 4.272 | 4.321 | 0.884 | 0.776 | 0.455 | 0.264 |
| preset 5 Stick retracted | 8.316 | 6.188 | 6.151 | 2.128 | 1.034 | 1.351 | 0.869 |
| preset 6 Bucket open (dump) | 10.835 | 6.398 | 6.417 | 3.089 | 1.127 | 0.710 | 0.054 |
| preset 7 Bucket curled | 8.369 | 6.169 | 6.127 | 2.205 | 1.034 | 1.122 | 1.052 |
| preset 8 Digging position | 9.841 | 3.869 | 3.861 | -1.395 | 0.627 | 0.710 | 0.694 |
| preset 9 Upper rotated 90 deg, digging | 9.841 | 3.869 | 3.861 | -1.395 | 0.627 | 0.710 | 0.694 |
