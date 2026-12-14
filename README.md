# ANSORI Hydraulic Crawler Excavator: parametric Revit family

Native, parametric Revit 2025 family of a 22 t hydraulic crawler excavator with ANSORI branding, built from nested families (no meshes, DirectShapes or imports).

| Folder | Contents |
|---|---|
| `family/ANSORI_Hydraulic_Crawler_Excavator.rfa` | Main family (release = v06) |
| `family/nested/` | The 20 nested EXA_* families as standalone files |
| `family/versions/` | Incremental versions v01 to v06 |
| `docs/` | Parameter schedule (md and csv), dimensional spec, material schedule (md and csv), architecture, validation report, raw QA results |
| `renders/` | 25 Blender renders of the family geometry: elevations, top, isometric, digging, 9 configurations, details |
| `scripts/` | Build, QA, export and render scripts |
| `family_parameters.json` | All 173 parameters with formulas and per-type values |

**Quick start.** Load the family into a project and place it on a level. Set `Configuration_Preset` (1 to 9) to pose it, or set it to 0 and use `Boom_Angle`, `Stick_Angle`, `Bucket_Angle` and `Upper_Carriage_Rotation`. Switch the type to change the shoe width (600, 700 or 800 mm).

**QA (v06).** All of these pass:
- 29/29 parameter flex checks.
- 23/23 configuration states match the independent kinematics.
- Joints are exact: 0.0000 m and 0.000°.
- 0 part clashes in all tested poses.
- Track counts, the 3 types, save, and close/reopen.

See `docs/ANSORI_Excavator_Validation_Report.md`, including its Limitations section.

Branding: "ANSORI" is native Revit model text inside the boom family, on both sides. No other brand name or logo is used anywhere in the family or the renders.
