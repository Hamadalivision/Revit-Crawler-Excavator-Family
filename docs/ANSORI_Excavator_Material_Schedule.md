# ANSORI Hydraulic Crawler Excavator: material schedule

22 Revit materials, all created by the build scripts with the `EXA_` prefix. Every material is mapped through a family material parameter (Materials and Finishes group), so a project can override it per instance. QA confirmed that every visible solid carries an EXA material (no solid uses the default or category material).

| Material | Colour (RGB) | Parts | Family parameter(s) | Solids (default state) |
|---|---|---|---|---|
| EXA_Ansori_Yellow | 244,178,0 | Boom, stick, side links, H-link, upper body panels, engine house | BodyMaterial, BoomStickMaterial | 43 |
| EXA_Counterweight_Yellow | 244,178,0 | Counterweight upper block | CounterweightMaterial | 1 |
| EXA_Counterweight_Charcoal | 40,42,46 | Counterweight lower band | CounterweightBandMaterial | 1 |
| EXA_Charcoal | 46,48,52 | Revolving frame, decks, cab frame and pillars, door, roof, track guards | FrameMaterial, CabFrameMaterial, GuardMaterial | 82 |
| EXA_CarBody_Charcoal | 44,46,50 | Car body (lower frame), legs, slewing ring | CarBodyMaterial | 5 |
| EXA_Brand_Charcoal | 24,25,27 | ANSORI model text on both boom sides | BrandMaterial | 2 |
| EXA_Glass_Tinted | 38,52,62 (45 % transparent) | Cab windscreen, side and rear glass, door glass | GlassMaterial | 7 |
| EXA_Track_Steel | 42,43,45 | Track shoes, links, bushings, rollers, sprocket, idler, track frame | TrackSteelMaterial, RollerMaterial, TrackFrameMaterial | 770 |
| EXA_Bucket_Steel | 56,58,61 | Bucket shell, side plates, ears | BucketMaterial | 12 |
| EXA_Wear_Steel | 82,84,88 | Teeth and adapters, cutting edge, wear strips | ToothMaterial | 9 |
| EXA_Cylinder_Steel | 128,132,138 | Cylinder barrels, caps, glands, eyes | CylinderMaterial | 28 |
| EXA_Chrome | 214,218,224 | Piston rods | RodMaterial | 4 |
| EXA_Pin_Steel | 98,101,106 | All joint pins and caps | PinMaterial | 121 |
| EXA_Hose_Rubber | 20,20,21 | Hydraulic hoses on boom, stick and cylinders | HoseMaterial | 19 |
| EXA_Rubber_Seal | 14,14,15 | Cab door and window seals | SealMaterial | 4 |
| EXA_Handrail_Steel | 150,152,156 | Guardrails, grab handles, mirror arms, exhaust | HandrailMaterial | 15 |
| EXA_Antislip | 72,74,78 | Anti-slip walkway plates, step | AntislipMaterial | 6 |
| EXA_Grille | 34,35,38 | Engine louvres and hood grille | GrilleMaterial | 20 |
| EXA_Light_Lens | 245,245,235 | Work light and roof light lenses | LightMaterial | 4 |
| EXA_Light_Amber | 255,150,0 | Beacon and rear lamps | AmberMaterial | 3 |
| EXA_Mirror | 190,200,210 | Mirror glass | MirrorMaterial | 2 |
| EXA_Seat_Fabric | 32,33,36 | Operator seat | SeatMaterial | 3 |

Solid counts include the nested instances (for example 770 track-steel solids come from 2 x 49 shoes with their links and bushings, plus rollers, sprocket and idler).
