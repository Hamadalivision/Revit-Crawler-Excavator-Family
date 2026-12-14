# ANSORI Hydraulic Crawler Excavator: family architecture

## Family tree

```
ANSORI_Hydraulic_Crawler_Excavator.rfa      host: 173 parameters, 3 types, presets, limits, reported values,
│                                           car body, slewing ring and swing bearing, envelope rings (hidden subcategory)
├── EXA_Track_Left.rfa / EXA_Track_Right.rfa    one crawler each (mirrored drive side), placed at ±Track_Gauge/2
│   ├── EXA_TrackShoe.rfa        x 44 per track (22 per run, visibility-driven by Track_Shoe_Count)
│   ├── EXA_TrackRoller.rfa      x 11 per track (visibility and spacing driven by Track_Roller_Count)
│   ├── EXA_CarrierRoller.rfa    x 2
│   ├── EXA_SprocketEnd.rfa      10-tooth sprocket, final drive, hub, 6 arc shoes
│   └── EXA_IdlerEnd.rfa         centre-flange idler, recoil yoke, 6 arc shoes
│   (+ frame box, stiffeners, guards in the track family itself)
└── EXA_UpperStructure.rfa       revolving frame, decks, engine house, counterweight, tanks, rails, mirrors,
    │                            boom foot brackets, cylinder base lugs; rotated by Upper_Carriage_Rotation
    ├── EXA_Cabin.rfa            pillars, tinted glass, roof, door + handle, seals, wiper, roof lights, beacon,
    │                            mirror, step, grab handle, seat, consoles, joysticks, travel levers, pedals, monitor
    ├── EXA_Boom.rfa             curved box boom, flanges, doublers, cylinder brackets, hoses, work light
    │   ├── EXA_Fork.rfa         tapered nose clevis with bosses and pin
    │   └── EXA_BrandText.rfa    "ANSORI" native model text (x 2, one per side)
    ├── EXA_BoomCylinder.rfa     x 2       ┐
    ├── EXA_StickCylinder.rfa             │ barrel, cap, gland, chrome rod, ports, hoses, base eye,
    ├── EXA_BucketCylinder.rfa            ┘ rod eye = nested EXA_PinBoss
    ├── EXA_Stick.rfa            box stick, cover plates, pivot plates, tail lugs, bucket cylinder lugs, hoses
    │   └── EXA_PinBoss.rfa      bucket pin boss, side link boss
    ├── EXA_Bucket.rfa           shell, side plates, back plate, cutting edge, 5 teeth with adapters,
    │                            3 wear strips, B and D ears with bosses
    ├── EXA_SideLink.rfa         pair of side links with pin C
    └── EXA_HLink.rfa            H-link with cross tube and pin D
```

No part is a DirectShape, mesh or imported geometry. Every solid is a native Revit extrusion or revolution with a material parameter.

## How the mechanism is driven

1. **Angles.** `Configuration_Preset` selects either the manual angles (preset 0) or the stored preset angles. The result is clamped to the limits: `BoomAng`, `StickAng` and `BucketAng`.
2. **Absolute angles.** `ArmAbs = BoomAng − StickAng` and `BkAbs = ArmAbs − BucketAng`.
3. **Pin positions.** Formulas give every pin position: boom tip T, bucket pin B, tooth tip, cylinder pins Eb/Sb/St/Qb, link pins A/D. The four-bar closure for link pin C is solved in closed form with a circle–circle intersection (`KCa`, `KCh`).
4. **Members on reference lines.** Inside EXA_UpperStructure, each member (boom, 2 boom cylinders, stick, stick cylinder, bucket, bucket cylinder, side link, H-link) is a line-based nested instance hosted on a reference line. Each line is pinned at both ends to formula-driven reference planes. A member therefore follows the kinematics exactly. QA measured 0.0000 m pin error and 0.000° direction error in every tested pose.
5. **Cylinders stretch.** `CylinderLength` equals the pin-to-pin distance, so the rod emerges from the barrel. `*_Cylinder_Extension` reports the extension.
6. **Slew.** The upper structure instance sits on a reference line through the slew centre, rotated by the angle parameter `SlewDim`.

The same mathematics lives in `exa_design.py` (`pose()`), which the QA uses as the independent reference.

## Parameter flow between levels

| Host parameter | Passed to | Used for |
|---|---|---|
| Track_Length, Track_Shoe_Width, Track_Shoe_Count, Track_Roller_Count | both track families | frame length, shoe width, shoe/roller visibility and pitch |
| Track_Gauge, Ground_Clearance | host planes | track placement, car body |
| Upper_Chassis_Length/Width, Counterweight_Length, TailSwingRadius, Cabin_Width/Length | EXA_UpperStructure, then EXA_Cabin | deck, engine house, counterweight, cab |
| Boom_Length, Stick_Length, Bucket_Depth, Bucket_Width, Boom_Section_Thickness, Hydraulic_Rod_Diameter | EXA_UpperStructure, then the members | member geometry |
| Effective angles | EXA_UpperStructure rig formulas | member reference lines |
| 27 material parameters | all levels | materials |

## Build and QA scripts (`scripts/`)

| Script | Purpose |
|---|---|
| `exa_design.py` | Verified and estimated design data, member side profiles, kinematics `pose()` |
| `build_ansori_excavator.py` | Shared framework (parameters, planes, extrusions, nesting) and stage 1: pin boss, fork, brand text, cylinders, links, boom, stick, bucket |
| `exa_body.py` | Stage 2: track shoe, rollers, sprocket and idler ends, both tracks, cabin, upper structure with the rig |
| `exa_main.py` | Stage 3: host family, presets, limits, types; complete QA (flex, states, joints, clashes, tracks, types, save, reopen) |
| `run_exa.py` | Runs a stage inside Revit (`members`, `body`, `main`, `body:keys`, `qa:upper,track`) |
| `clash2d.py` | 2D side-view interference model used to design the clash fixes and the angle limits |
| `exa_product.py` | Product copy and OBJ export of the configuration states |
| `bl_exa_views.py` | Blender 5 renders of the exported states (geometry exactly as Revit produced it) |

## Versions

`family/versions/`: v01 is the first complete build. v02 and v03 contain QA fixes. v04 has the part clash fixes. v05 sets the boom lower limit to −35°. v06 adds the tapered boom nose clevis and is the released file.
