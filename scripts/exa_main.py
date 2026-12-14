# -*- coding: utf-8 -*-
"""Stage 3 of the ANSORI excavator build: the host family ANSORI_Hydraulic_Crawler_Excavator.rfa and its QA
(flex tests, configuration states, joint closure from the real nested geometry, rigid-body clash checks, materials,
family types, save as incremental version, close and reopen). Exec'd by build_ansori_excavator.py inside Revit."""
import json

MATERIALS.update({"EXA_Counterweight_Yellow": (244, 178, 0, 0), "EXA_Counterweight_Charcoal": (40, 42, 46, 0),
                  "EXA_CarBody_Charcoal": (44, 46, 50, 0)})
CwY, CwC, CbC = "EXA_Counterweight_Yellow", "EXA_Counterweight_Charcoal", "EXA_CarBody_Charcoal"

# configuration presets: number -> (name, boom, stick, bucket, slew); 0 = manual (the *_Angle parameters, clamped)
PRESETS = [(1, "Travel / transport", 15.0, 145.0, 80.0, None),
           (2, "Boom raised", 58.0, 90.0, 60.0, None),
           (3, "Boom lowered (deep digging)", -35.0, 100.0, 60.0, None),
           (4, "Stick extended (max reach)", 20.0, 60.0, 0.0, None),
           (5, "Stick retracted", 38.0, 145.0, 60.0, None),
           (6, "Bucket open (dump)", 45.0, 90.0, -20.0, None),
           (7, "Bucket curled", 38.0, 125.0, 88.0, None),
           (8, "Digging position", 10.0, 90.0, 40.0, None),
           (9, "Upper rotated 90 deg, digging", 10.0, 90.0, 40.0, 90.0)]
LIMITS = {"Boom": (-35.0, 58.0), "Stick": (60.0, 145.0), "Bucket": (-20.0, 88.0)}   # boom and bucket from the cylinder strokes; stick from the clearance study (tail and folded stick vs boom nose)
DEFAULT_POSE = (38.0, 125.0, 80.0)
STROKE_BASE = {"Boom": 1.80, "Stick": 2.50, "Bucket": 1.90}   # closed length = barrel + 0.25 m
MOVING = set(["EXA_Track_Left", "EXA_Track_Right", "EXA_UpperStructure", "EXA_Cabin", "EXA_Boom", "EXA_Stick",
              "EXA_Bucket", "EXA_BoomCylinder", "EXA_StickCylinder", "EXA_BucketCylinder", "EXA_SideLink", "EXA_HLink",
              "EXA_TrackShoe", "EXA_TrackRoller", "EXA_CarrierRoller", "EXA_SprocketEnd", "EXA_IdlerEnd"])
QA = {"flex": [], "states": [], "joints": [], "clash": [], "materials": {}, "types": [], "reopen": {}, "nested": {}}


def _ang(f, name, deg=None, formula=None, group=None):
    return angle(f, name, deg, formula, group)


def _int(f, name, value, group=None):
    p = f.fm.AddParameter(name, group or DB.GroupTypeId.Constraints, DB.SpecTypeId.Int.Integer, True)
    f.fm.Set(p, value)
    return p


def main_family(f, defs, pa):
    identity_and_machine(f, defs, "excavator", EXA)
    setup_mats(f)
    m = matlist(f, [("BodyMaterial", Y_), ("BoomStickMaterial", Y_), ("CounterweightMaterial", CwY),
                    ("CounterweightBandMaterial", CwC), ("CabFrameMaterial", Ch), ("GlassMaterial", Gl),
                    ("TrackSteelMaterial", Tr), ("TrackFrameMaterial", Tr), ("RollerMaterial", Tr), ("GuardMaterial", Ch),
                    ("BucketMaterial", Bk), ("ToothMaterial", Ws), ("CylinderMaterial", Cs), ("RodMaterial", Cr),
                    ("HoseMaterial", Hs), ("PinMaterial", Pn), ("FrameMaterial", Ch), ("CarBodyMaterial", CbC),
                    ("GrilleMaterial", Gr), ("HandrailMaterial", Hr), ("AntislipMaterial", As), ("LightMaterial", Ln),
                    ("AmberMaterial", Am), ("MirrorMaterial", Mi), ("SealMaterial", Sl), ("SeatMaterial", Se),
                    ("BrandMaterial", Br)])
    g = DB.GroupTypeId.Constraints
    gd = DB.GroupTypeId.Data
    # ---------------- driving dimensions
    for nm, v in (("Track_Length", CRAWLER_LEN), ("Track_Gauge", TRACK_GAUGE), ("Ground_Clearance", MIN_CLEAR),
                  ("Upper_Chassis_Length", TAIL_R + 1.60), ("Upper_Chassis_Width", UPPER_W), ("TailSwingRadius", TAIL_R),
                  ("Counterweight_Length", 0.85), ("Cabin_Width", CAB_W), ("Cabin_Length", CAB_L),
                  ("Boom_Length", BOOM_L), ("Stick_Length", STICK_L), ("Bucket_Width", BUCKET_W),
                  ("Bucket_Depth", BUCKET_R), ("Boom_Section_Thickness", 0.56), ("Hydraulic_Rod_Diameter", 0.09)):
        lenp(f, nm, v)
    p = f.fm.AddParameter("Track_Shoe_Width", DB.GroupTypeId.Geometry, DB.SpecTypeId.Length, False)   # type parameter
    f.fm.Set(p, M(SHOE_W))
    _int(f, "Track_Shoe_Count", SHOES)
    _int(f, "Track_Roller_Count", ROLLERS)
    _int(f, "Configuration_Preset", 0)
    _ang(f, "Boom_Angle", DEFAULT_POSE[0], group=g)
    _ang(f, "Stick_Angle", DEFAULT_POSE[1], group=g)
    _ang(f, "Bucket_Angle", DEFAULT_POSE[2], group=g)
    _ang(f, "Upper_Carriage_Rotation", 0.0, group=g)
    # ---------------- limits and preset table (editable data)
    for k, (lo, hi) in LIMITS.items():
        _ang(f, "%s_Angle_Min" % k, lo, group=gd)
        _ang(f, "%s_Angle_Max" % k, hi, group=gd)
    for n, name, b, s, k, sl in PRESETS:
        _ang(f, "Preset%d_Boom" % n, b, group=gd)
        _ang(f, "Preset%d_Stick" % n, s, group=gd)
        _ang(f, "Preset%d_Bucket" % n, k, group=gd)
    _ang(f, "Preset9_Rotation", 90.0, group=gd)
    _ang(f, "Angle0", 0.0, group=gd)
    _ang(f, "Angle180", 180.0, group=gd)
    _ang(f, "Angle360", 360.0, group=gd)

    def eff(kind, manual):
        lo, hi = "%s_Angle_Min" % kind, "%s_Angle_Max" % kind
        fo = "if(%s > %s, %s, if(%s < %s, %s, %s))" % (manual, hi, hi, manual, lo, lo, manual)
        for n, name, b, s, k, sl in reversed(PRESETS):
            fo = "if(Configuration_Preset = %d, Preset%d_%s, %s)" % (n, n, kind, fo)
        return fo
    _ang(f, "BoomAng", formula=eff("Boom", "Boom_Angle"), group=gd)
    _ang(f, "StickAng", formula=eff("Stick", "Stick_Angle"), group=gd)
    _ang(f, "BucketAng", formula=eff("Bucket", "Bucket_Angle"), group=gd)
    _ang(f, "SlewEff", formula="if(Configuration_Preset = 9, Preset9_Rotation, Upper_Carriage_Rotation)", group=gd)
    _ang(f, "SlewDim", formula="if(SlewEff > Angle180, SlewEff - Angle360, if(SlewEff < Angle0 - Angle180, SlewEff + Angle360, SlewEff))",
         group=gd)
    # ---------------- derived / reported values
    add_rig_formulas(f)
    fx, fz = FOOT
    for nm, fo in (("Track_Width", "Track_Shoe_Width"),
                   ("TrackHalfGauge", "Track_Gauge / 2"),
                   ("TrackFrameInner", "TrackHalfGauge - 0.22 m"),
                   ("UpperFrontX", "Upper_Chassis_Length - TailSwingRadius"),
                   ("Overall_Width", "if(Track_Gauge + Track_Shoe_Width > Upper_Chassis_Width, Track_Gauge + Track_Shoe_Width, Upper_Chassis_Width)"),
                   ("Boom_Position", "KTz"), ("Stick_Position", "KBz"), ("Bucket_Position", "KTipz"),
                   ("Bucket_Tip_Radius", "KTipx"),
                   ("Boom_Cylinder_Extension", "BoomCylL - %.2f m" % STROKE_BASE["Boom"]),
                   ("Stick_Cylinder_Extension", "StickCylL - %.2f m" % STROKE_BASE["Stick"]),
                   ("Bucket_Cylinder_Extension", "BucketCylL - %.2f m" % STROKE_BASE["Bucket"]),
                   ("Front1", "if(KTipx > KBx + 0.30 m, KTipx, KBx + 0.30 m)"),
                   ("Front2", "if(Front1 > KTx + 0.40 m, Front1, KTx + 0.40 m)"),
                   ("Front3", "if(Front2 > Track_Length / 2, Front2, Track_Length / 2)"),
                   ("Front4", "if(Front3 > UpperFrontX + 0.20 m, Front3, UpperFrontX + 0.20 m)"),
                   ("Overall_Length", "Front4 + if(TailSwingRadius > Track_Length / 2, TailSwingRadius, Track_Length / 2)"),
                   ("KneeTopZ", "%.3f m + 2.45 m * sin(BoomAng) + 1.72 m * cos(BoomAng)" % fz),
                   ("Top1", "if(KneeTopZ > KTz + 0.45 m, KneeTopZ, KTz + 0.45 m)"),
                   ("Top2", "if(Top1 > KStz + 0.25 m, Top1, KStz + 0.25 m)"),
                   ("Overall_Height", "if(Top2 > %.2f m, Top2, %.2f m)" % (RAIL_H, RAIL_H))):
        lenp(f, nm, formula=fo, group=gd)
    f.fm.SetFormula(f.fm.get_Parameter("EZ_BoomLength"), "Boom_Length")
    f.fm.SetFormula(f.fm.get_Parameter("EZ_MaxReach"), "%.2f m + Boom_Length + Stick_Length + Bucket_Depth" % fx)
    f.fm.SetFormula(f.fm.get_Parameter("EZ_TailSwingRadius"), "TailSwingRadius")
    f.fm.SetFormula(f.fm.get_Parameter("EZ_MaxHeight"), "Overall_Height")
    f.fm.SetFormula(f.fm.get_Parameter("EZ_MachineWidth"), "Overall_Width")
    f.fm.SetFormula(f.fm.get_Parameter("EZ_MachineLength"), "Overall_Length")
    f.fm.SetFormula(f.fm.get_Parameter("EZ_MachineHeight"), "%.2f m" % RAIL_H)
    f.fm.SetFormula(f.fm.get_Parameter("EZ_CabEyeHeight"), "%.2f m" % (DECK_Z + 1.25))
    f.doc.Regenerate()
    log("  main: parameters")
    # ---------------- car body, legs, slewing ring
    pGC = rp(f, "z", "Ground_Clearance")
    yprism(f, "car_body", [(-1.30, 0.62), (-1.05, MIN_CLEAR), (1.05, MIN_CLEAR), (1.30, 0.62), (1.30, 0.95), (-1.30, 0.95)],
           -0.78, 0.78, m["CarBodyMaterial"], [(DB.XYZ.BasisZ.Negate(), pGC)])
    pTi, pTim = rp(f, "y", "TrackFrameInner"), rp(f, "y", "TrackFrameInner", None, -1)
    for i, (x0, x1) in enumerate([(0.55, 1.05), (-1.05, -0.55)]):
        pbox(f, "leg_l%d" % i, (x0, x1), (0.76, pTi), (0.38, 0.60), m["CarBodyMaterial"])
        pbox(f, "leg_r%d" % i, (x0, x1), (pTim, -0.76), (0.38, 0.60), m["CarBodyMaterial"])
    zring(f, "slewing_ring", 0, 0, 0.85, None, 0.95, 1.06, m["FrameMaterial"])
    zring(f, "swing_bearing", 0, 0, 0.90, 0.80, 0.95, 1.00, m["PinMaterial"])
    # ---------------- tracks
    pTL, pTR = rp(f, "y", "TrackHalfGauge"), rp(f, "y", "TrackHalfGauge", None, -1)
    for key, path, pl in (("track_l", pa["track_l"], pTL), ("track_r", pa["track_r"], pTR)):
        t_ = place_at(f, path, 0.0, _c(pl, "y"), None, f.cLR, pl)
        for a_, b_ in (("Track_Length", "Track_Length"), ("Track_Shoe_Width", "Track_Shoe_Width"),
                       ("Track_Shoe_Count", "Track_Shoe_Count"), ("Track_Roller_Count", "Track_Roller_Count"),
                       ("TrackMaterial", m["TrackSteelMaterial"]), ("FrameMaterial", m["TrackFrameMaterial"]),
                       ("RollerMaterial", m["RollerMaterial"]), ("GuardMaterial", m["GuardMaterial"]),
                       ("PinMaterial", m["PinMaterial"])):
            assoc(f, t_, a_, b_)
        f.solids[key] = t_
    log("  main: tracks")
    # ---------------- slew line and upper structure
    a0 = math.radians(10)
    slew = ref_line(f, DB.XYZ.Zero, V(3 * math.cos(a0), 3 * math.sin(a0), 0), DB.XYZ.BasisZ)
    pin(f, f.plan, f.cLR.GetReference(), slew, 0)
    pin(f, f.plan, f.cFB.GetReference(), slew, 0)
    arc_ = DB.Arc.Create(DB.XYZ.Zero, M(2), 0, a0, DB.XYZ.BasisX, DB.XYZ.BasisY)
    d = f.fc.NewAngularDimension(f.plan, arc_, f.cFB.GetReference(), lref(f, slew.UniqueId))
    sd = f.fm.get_Parameter("SlewDim")
    fo_sd = sd.Formula
    f.fm.SetFormula(sd, None)
    f.fm.Set(sd, a0)
    d.FamilyLabel = sd
    f.fm.SetFormula(sd, fo_sd)
    f.doc.Regenerate()
    usym = load_nested(f, pa["upper"])
    up = f.fc.NewFamilyInstance(sref(f, slew.UniqueId, 2), DB.XYZ.Zero, slew.GeometryCurve.Direction, usym)
    f.doc.Regenerate()
    for a_ in ("Upper_Chassis_Width", "Upper_Chassis_Length", "TailSwingRadius", "Counterweight_Length", "Cabin_Width",
               "Cabin_Length", "Boom_Length", "Stick_Length", "Bucket_Width", "Bucket_Depth", "Boom_Section_Thickness",
               "Hydraulic_Rod_Diameter", "BoomAng", "StickAng", "BucketAng"):
        assoc(f, up, a_, a_)
    for a_ in ("BodyMaterial", "FrameMaterial", "CounterweightMaterial", "CounterweightBandMaterial", "GrilleMaterial",
               "HandrailMaterial", "AntislipMaterial", "LightMaterial", "AmberMaterial", "MirrorMaterial", "BoomStickMaterial",
               "CylinderMaterial", "RodMaterial", "HoseMaterial", "PinMaterial", "BucketMaterial", "ToothMaterial",
               "BrandMaterial", "CabFrameMaterial", "GlassMaterial", "SealMaterial", "SeatMaterial"):
        assoc(f, up, a_, m[a_])
    f.solids["upper"] = up
    log("  main: upper placed")
    # ---------------- envelope rings
    f.ring("tail_disc", "EZ_TailSwingRadius", 0, "EZ_Zone_Equipment", disc=True)
    f.ring("reach_ring", "EZ_MaxReach", 0.3, "EZ_Zone_Equipment")
    # ---------------- family types (shoe options)
    fm = f.fm
    fm.RenameCurrentType("ANSORI 22t - 600 mm shoes")
    for w in (0.70, 0.80):
        fm.NewType("ANSORI 22t - %d mm shoes" % int(round(w * 1000)))
        fm.Set(fm.get_Parameter("Track_Shoe_Width"), M(w))
    for t_ in fm.Types:
        if t_.Name.startswith("ANSORI 22t - 600"):
            fm.CurrentType = t_
    f.doc.Regenerate()
    log("  main: types")


# ====================================================================== geometry walk with rigid-body keys
def _walk_solids(doc, geo, tr, out, body, path):
    for g_ in geo:
        if isinstance(g_, DB.GeometryInstance):
            _walk_solids(doc, g_.GetSymbolGeometry(), tr.Multiply(g_.Transform), out, body, path)
        elif isinstance(g_, DB.Solid) and g_.Volume > 1e-9:
            mid = None
            for fc in g_.Faces:
                mid = fc.MaterialElementId
                break
            mm = doc.GetElement(mid) if mid is not None else None
            out.append((body, path, mm.Name if mm is not None else "<none>", DB.SolidUtils.CreateTransformed(g_, tr)))


def exa_solids(f, only=None):
    """[(body, label, material, solid)] for all visible solids of a family document, nested geometry included.
    Each placed FamilyInstance is one rigid body (Revit merges the geometry of its own nested components);
    the document's own extrusions form the body 'own'."""
    return doc_solids(f.doc, f.solids, only)


def doc_solids(doc, labels=None, only=None):
    opt = DB.Options()
    opt.DetailLevel = DB.ViewDetailLevel.Fine
    out = []
    labels = labels or {}
    for e in DB.FilteredElementCollector(doc).OfClass(DB.GenericForm).ToElements():
        if e.Subcategory is not None and e.Subcategory.Name == "EZ_Envelope_Visual":
            continue
        vp = e.get_Parameter(DB.BuiltInParameter.IS_VISIBLE_PARAM)
        if vp is not None and vp.AsInteger() == 0:
            continue
        lab = [k for k, v in labels.items() if v.Id == e.Id]
        if only and (not lab or lab[0] != only):
            continue
        geo = e.get_Geometry(opt)
        if geo is not None:
            _walk_solids(doc, geo, DB.Transform.Identity, out, "own", lab[0] if lab else "own")
    for e in DB.FilteredElementCollector(doc).OfClass(DB.FamilyInstance).ToElements():
        vp = e.get_Parameter(DB.BuiltInParameter.IS_VISIBLE_PARAM)
        if vp is not None and vp.AsInteger() == 0:
            continue
        lab = [k for k, v in labels.items() if v.Id == e.Id]
        if only and (not lab or lab[0] != only):
            continue
        geo = e.get_Geometry(opt)
        if geo is not None:
            body = "%s#%d" % (e.Symbol.FamilyName, e.Id.IntegerValue)
            _walk_solids(doc, geo, DB.Transform.Identity, out, lab[0] if lab else body, lab[0] if lab else body)
    return out


def _bbox(s):
    bb = s.GetBoundingBox()
    T = bb.Transform
    xs, ys, zs = [], [], []
    for x in (bb.Min.X, bb.Max.X):
        for y in (bb.Min.Y, bb.Max.Y):
            for z in (bb.Min.Z, bb.Max.Z):
                p = T.OfPoint(DB.XYZ(x, y, z))
                xs.append(p.X); ys.append(p.Y); zs.append(p.Z)
    return (min(xs), max(xs), min(ys), max(ys), min(zs), max(zs))


def _extent(sol, what):
    xs, ys, zs = [], [], []
    for s in sol:
        for e in s.Edges:
            for p in e.Tessellate():
                xs.append(p.X); ys.append(p.Y); zs.append(p.Z)
    if not xs:
        return float("nan")
    if what == "rmax":
        return ft(max(math.sqrt(xs[i] ** 2 + ys[i] ** 2) for i in range(len(xs))))
    d = {"xmin": min(xs), "xmax": max(xs), "ymin": min(ys), "ymax": max(ys), "zmin": min(zs), "zmax": max(zs),
         "xcen": (min(xs) + max(xs)) / 2, "ycen": (min(ys) + max(ys)) / 2}
    return ft(d[what])


def exa_measure(f, label, what):
    if label.startswith("mat:"):
        return _extent([s for (b, p, mm, s) in exa_solids(f) if mm == label[4:]], what)
    if what == "nsolids":
        return float(len(exa_solids(f, label)))
    return _extent([s for (b, p, mm, s) in exa_solids(f, label)], what)


def member_frames(doc):
    """{family: [(origin (m), direction)]} of the placed member instances in the upper-structure document."""
    out = {}
    for e in DB.FilteredElementCollector(doc).OfClass(DB.FamilyInstance).ToElements():
        t = e.GetTransform()
        o = t.Origin
        out.setdefault(e.Symbol.FamilyName, []).append(((ft(o.X), ft(o.Y), ft(o.Z)), (t.BasisX.X, t.BasisX.Y, t.BasisX.Z)))
    return out


def joint_check(doc, boom, stick, bucket, L=None):
    """Compare member origins / directions of the real Revit instances with exa_design.pose()."""
    L = L or {}
    p = pose(boom, stick, bucket, L.get("Boom_Length", BOOM_L), L.get("Stick_Length", STICK_L), L.get("Bucket_Depth", BUCKET_R))
    spec = [("EXA_Boom", "F", "T", BOOM_Y), ("EXA_Stick", "T", "B", BOOM_Y), ("EXA_Bucket", "B", "tip", BOOM_Y),
            ("EXA_BoomCylinder", "C0", "Eb", BOOM_Y + 0.42), ("EXA_BoomCylinder", "C0", "Eb", BOOM_Y - 0.42),
            ("EXA_StickCylinder", "Sb", "St", BOOM_Y), ("EXA_BucketCylinder", "Qb", "C", BOOM_Y),
            ("EXA_SideLink", "A", "C", BOOM_Y), ("EXA_HLink", "D", "C", BOOM_Y)]
    fr = member_frames(doc)
    bad, worst_o, worst_a = [], 0.0, 0.0
    if p["C"][0] != p["C"][0]:
        return ["four-bar does not close"], -1, -1
    for fam, j0, j1, y in spec:
        e0 = (p[j0][0], y, p[j0][1])
        e1 = (p[j1][0], y, p[j1][1])
        dv = [e1[i] - e0[i] for i in range(3)]
        n = math.sqrt(sum(c * c for c in dv))
        dv = [c / n for c in dv]
        cands = fr.get(fam, [])
        if not cands:
            bad.append("%s missing" % fam)
            continue
        best = min(cands, key=lambda c: sum((c[0][i] - e0[i]) ** 2 for i in range(3)))
        do = math.sqrt(sum((best[0][i] - e0[i]) ** 2 for i in range(3)))
        dd = math.degrees(math.acos(max(-1.0, min(1.0, sum(best[1][i] * dv[i] for i in range(3))))))
        worst_o, worst_a = max(worst_o, do), max(worst_a, dd)
        if do > 0.003 or dd > 0.05:
            bad.append("%s %s->%s origin err %.4f m, dir err %.3f deg" % (fam, j0, j1, do, dd))
    return bad, worst_o, worst_a


def exa_clash(f, tol=2e-5, sol=None):
    """Pairwise intersections between solids of DIFFERENT rigid bodies (welded parts of one body may overlap)."""
    sol = sol if sol is not None else exa_solids(f)
    boxes = [_bbox(s) for (b, p, mm, s) in sol]
    hits = []
    tolf = tol / 0.0283168
    n = len(sol)
    for i in range(n):
        a = boxes[i]
        for j in range(i + 1, n):
            if sol[i][0] == sol[j][0]:
                continue
            b = boxes[j]
            if a[1] < b[0] or b[1] < a[0] or a[3] < b[2] or b[3] < a[2] or a[5] < b[4] or b[5] < a[4]:
                continue
            try:
                x = DB.BooleanOperationsUtils.ExecuteBooleanOperation(sol[i][3], sol[j][3], DB.BooleanOperationsType.Intersect)
                v = x.Volume if x is not None else 0.0
            except Exception:
                v = -1.0
            if v > tolf or v < 0:
                where = ""
                try:
                    c = x.ComputeCentroid()
                    where = " at (%.2f, %.2f, %.2f)" % (ft(c.X), ft(c.Y), ft(c.Z))
                except Exception:
                    pass
                hits.append("%s [%s] x %s [%s]: %s%s" % (sol[i][1], sol[i][2], sol[j][1], sol[j][2],
                                                        "boolean failed" if v < 0 else "%.5f m3" % (v * 0.0283168), where))
    return n, len(set(s[0] for s in sol)), hits


def _set_any(f, pname, v):
    p = f.fm.get_Parameter(pname)
    dt = p.Definition.GetDataType()
    if dt == DB.SpecTypeId.Angle:
        f.fm.Set(p, math.radians(v))
    elif p.StorageType == DB.StorageType.Integer:
        f.fm.Set(p, int(v))
    else:
        f.fm.Set(p, M(v))


def _apply(f, vals):
    t = DB.Transaction(f.doc, "qa values")
    c = _Catch()
    fo = t.GetFailureHandlingOptions()
    fo.SetFailuresPreprocessor(c)
    fo.SetForcedModalHandling(False)
    fo.SetClearAfterRollback(True)
    t.SetFailureHandlingOptions(fo)
    t.Start()
    try:
        for k, v in vals:
            _set_any(f, k, v)
        st = t.Commit()
    except Exception as e:
        c.msgs.append("EXC " + str(e)[:160])
        if t.GetStatus() == DB.TransactionStatus.Started:
            t.RollBack()
        st = None
    return st == DB.TransactionStatus.Committed and not c.msgs, c.msgs


def _pv(f, name):
    p = f.fm.get_Parameter(name)
    if p.StorageType == DB.StorageType.Integer:
        return f.fm.CurrentType.AsInteger(p)
    v = f.fm.CurrentType.AsDouble(p)
    if p.Definition.GetDataType() == DB.SpecTypeId.Angle:
        return math.degrees(v)
    return ft(v)


def _rot_ext(deg, what):
    """Extent of the counterweight band outline (default sizes) after rotating the upper by deg."""
    a = math.radians(deg)
    pts = _cw_outline(TAIL_R, UPPER_W / 2.0, TAIL_R - 0.85)
    xs = [x * math.cos(a) - y * math.sin(a) for x, y in pts]
    ys = [x * math.sin(a) + y * math.cos(a) for x, y in pts]
    return {"xmin": min(xs), "xmax": max(xs), "ymin": min(ys), "ymax": max(ys)}[what]


def flex_list():
    hg = TRACK_GAUGE / 2.0
    return [
        ("Track_Length", 4.80, "track_l", "xmax", 2.40),
        ("Track_Gauge", 2.50, "track_l", "ymax", 1.25 + SHOE_W / 2),
        ("Track_Gauge", 2.50, "track_r", "ymin", -1.25 - SHOE_W / 2),
        ("Track_Shoe_Width", 0.70, "track_l", "ymax", hg + 0.35),
        # counts: each straight-run shoe adds 7 solids, each bottom roller 8 (hidden instances produce no geometry)
        ("Track_Shoe_Count", 46, "track_l", "dsolids", -3 * 7),
        ("Track_Shoe_Count", 52, "track_r", "dsolids", 3 * 7),
        ("Track_Roller_Count", 7, "track_l", "dsolids", -2 * 8),
        ("Track_Roller_Count", 11, "track_r", "dsolids", 2 * 8),
        ("Ground_Clearance", 0.52, "car_body", "zmin", 0.52),
        ("Upper_Chassis_Width", 2.90, "mat:" + CwC, "ymax", 1.45),
        ("TailSwingRadius", 3.00, "mat:" + CwC, "rmax", 3.00),
        ("TailSwingRadius", 2.85, "mat:" + CwC, "rmax", 2.85),
        ("Counterweight_Length", 1.00, "mat:" + CwC, "xmax", -(TAIL_R - 1.00)),
        ("Upper_Chassis_Length", 4.70, "mat:EXA_Light_Lens", "xmax", 4.70 - TAIL_R + 0.056),
        ("Upper_Carriage_Rotation", 90.0, "mat:" + CwC, "ymin", _rot_ext(90.0, "ymin")),
        ("Upper_Carriage_Rotation", 180.0, "mat:" + CwC, "xmax", _rot_ext(180.0, "xmax")),
        ("Upper_Carriage_Rotation", -45.0, "mat:" + CwC, "ymax", _rot_ext(-45.0, "ymax")),
        ("Upper_Carriage_Rotation", -45.0, "mat:" + CwC, "rmax", TAIL_R),
        ("Cabin_Width", 1.10, "mat:EXA_Glass_Tinted", "ymin", UPPER_W / 2 - 0.03 - 1.10 + 0.013),
        ("Cabin_Length", 1.90, "mat:EXA_Glass_Tinted", "xmin", CAB_FRONT - 1.90 + 0.02),
        ("Bucket_Width", 1.30, "mat:EXA_Bucket_Steel", "ymax", BOOM_Y + 0.65),
        ("Boom_Section_Thickness", 0.62, "mat:EXA_Brand_Charcoal", "ymax", BOOM_Y + 0.31 + 0.006),
        ("Boom_Section_Thickness", 0.62, "mat:EXA_Brand_Charcoal", "ymin", BOOM_Y - 0.31 - 0.006),
        ("Hydraulic_Rod_Diameter", 0.10, "mat:EXA_Chrome", "ymax", BOOM_Y + 0.42 + 0.05),
    ]


def joint_cases():
    """(name, parameter values, (boom, stick, bucket, slew), lengths)"""
    c = [("default", [], DEFAULT_POSE + (0.0,), {}),
         ("manual boom 50", [("Boom_Angle", 50.0)], (50.0, 125.0, 80.0, 0.0), {}),
         ("manual stick 60", [("Stick_Angle", 60.0)], (38.0, 60.0, 80.0, 0.0), {}),
         ("manual bucket 10", [("Bucket_Angle", 10.0)], (38.0, 125.0, 10.0, 0.0), {}),
         ("clamp boom 80 -> 58", [("Boom_Angle", 80.0)], (58.0, 125.0, 80.0, 0.0), {}),
         ("clamp stick 20 -> 60", [("Stick_Angle", 20.0)], (38.0, 60.0, 80.0, 0.0), {}),
         ("envelope low: boom -40 -> -35, stick 145, bucket 88", [("Boom_Angle", -40.0), ("Stick_Angle", 145.0), ("Bucket_Angle", 88.0)],
          (-35.0, 145.0, 88.0, 0.0), {}),
         ("envelope high: boom 58, stick 60, bucket -20", [("Boom_Angle", 58.0), ("Stick_Angle", 60.0), ("Bucket_Angle", -20.0)],
          (58.0, 60.0, -20.0, 0.0), {}),
         ("Boom_Length 6.2", [("Boom_Length", 6.2)], DEFAULT_POSE + (0.0,), {"Boom_Length": 6.2}),
         ("Stick_Length 3.3", [("Stick_Length", 3.3)], DEFAULT_POSE + (0.0,), {"Stick_Length": 3.3}),
         ("Bucket_Depth 1.6", [("Bucket_Depth", 1.6)], DEFAULT_POSE + (0.0,), {"Bucket_Depth": 1.6}),
         ("rotation 135", [("Upper_Carriage_Rotation", 135.0)], DEFAULT_POSE + (135.0,), {})]
    for n, name, b, s, k, sl in PRESETS:
        c.append(("preset %d %s" % (n, name), [("Configuration_Preset", n)], (b, s, k, sl or 0.0), {}))
    return c


def run_qa(f):
    """All QA on the open host document (its build transaction already committed)."""
    # nested families present
    fams = sorted(set(x.Name for x in DB.FilteredElementCollector(f.doc).OfClass(DB.Family).ToElements()))
    QA["nested"]["host_families"] = fams
    log("  nested families in host:", ", ".join(fams))
    # ---------------- flex tests
    bad = 0
    for pname, v, label, what, expect in flex_list():
        g_ = DB.TransactionGroup(f.doc, "flex")
        g_.Start()
        before = exa_measure(f, label, "nsolids") if what == "dsolids" else 0.0
        ok, msgs = _apply(f, [(pname, v)])
        try:
            got = exa_measure(f, label, "nsolids" if what == "dsolids" else what) - before
        except Exception as e:
            got = float("nan")
            msgs.append("measure " + str(e)[:80])
        g_.RollBack()
        good = ok and got == got and abs(got - expect) < 0.02
        bad += 0 if good else 1
        QA["flex"].append({"param": pname, "value": v, "check": "%s %s" % (label, what), "expected": round(expect, 4),
                           "measured": round(got, 4) if got == got else None, "ok": good, "revit": msgs})
        log("  flex %s=%s: %s %s = %.4f (expected %.4f) %s %s" % (pname, v, label, what, got, expect,
                                                                "OK" if good else "FAIL", "" if not msgs else msgs))
    # ---------------- configuration states in the host: effective angles, reported values, height, clashes
    for name, vals, (b, s_, k, sl), L in joint_cases():
        g_ = DB.TransactionGroup(f.doc, "state")
        g_.Start()
        ok, msgs = _apply(f, vals)
        rep = {"state": name, "applied": ok, "revit": msgs}
        try:
            got = (_pv(f, "BoomAng"), _pv(f, "StickAng"), _pv(f, "BucketAng"), _pv(f, "SlewEff"))
            ang_ok = all(abs(got[i] - (b, s_, k, sl)[i]) < 1e-6 for i in range(4))
            pz = pose(b, s_, k, L.get("Boom_Length", BOOM_L), L.get("Stick_Length", STICK_L), L.get("Bucket_Depth", BUCKET_R))
            rp_ = dict((n_, round(_pv(f, n_), 4)) for n_ in (
                "Boom_Position", "Stick_Position", "Bucket_Position", "Bucket_Tip_Radius", "Boom_Cylinder_Extension",
                "Stick_Cylinder_Extension", "Bucket_Cylinder_Extension", "Overall_Length", "Overall_Height", "Overall_Width"))
            pos_ok = (abs(rp_["Boom_Position"] - pz["T"][1]) < 1e-3 and abs(rp_["Stick_Position"] - pz["B"][1]) < 1e-3
                      and abs(rp_["Bucket_Position"] - pz["tip"][1]) < 1e-3 and abs(rp_["Bucket_Tip_Radius"] - pz["tip"][0]) < 1e-3
                      and abs(rp_["Boom_Cylinder_Extension"] - (pz["boom_cyl"] - STROKE_BASE["Boom"])) < 1e-3
                      and abs(rp_["Stick_Cylinder_Extension"] - (pz["stick_cyl"] - STROKE_BASE["Stick"])) < 1e-3
                      and abs(rp_["Bucket_Cylinder_Extension"] - (pz["bucket_cyl"] - STROKE_BASE["Bucket"])) < 1e-3)
            hz = exa_measure(f, "upper", "zmax")
            n, nb, hits = exa_clash(f)
            rep.update({"effective_angles": [round(x, 3) for x in got], "angles_ok": ang_ok, "reported": rp_,
                        "reported_match_python_kinematics": pos_ok, "measured_height": round(hz, 3),
                        "height_formula_error": round(rp_["Overall_Height"] - hz, 3),
                        "solids": n, "bodies": nb, "clashes": hits})
        except Exception as e:
            import traceback
            rep["error"] = traceback.format_exc()[-600:]
        g_.RollBack()
        QA["states"].append(rep)
        log("  host state %s: applied=%s angles=%s reported=%s height %.3f (formula %+.3f) clashes=%d over %s solids / %s bodies %s" % (
            name, ok, rep.get("angles_ok"), rep.get("reported_match_python_kinematics"), rep.get("measured_height", -1),
            rep.get("height_formula_error", 0), len(rep.get("clashes", [])), rep.get("solids"), rep.get("bodies"),
            "" if not rep.get("clashes") else rep["clashes"][:6]))
        if rep.get("error"):
            log("    ERROR", rep["error"])
    # ---------------- materials
    mats = {}
    for (bd, p, mm, s) in exa_solids(f):
        mats[mm] = mats.get(mm, 0) + 1
    QA["materials"] = mats
    badm = [k for k in mats if not k.startswith(("EXA_", "EZ_"))]
    log("  materials: %d distinct, solids without an EXA/EZ material: %s" % (len(mats), badm))
    # ---------------- family types
    for t_ in list(f.fm.Types):
        tt = DB.Transaction(f.doc, "type")
        tt.Start()
        f.fm.CurrentType = t_
        tt.Commit()
        w = _pv(f, "Track_Shoe_Width")
        ym = exa_measure(f, "track_l", "ymax")
        good = abs(ym - (TRACK_GAUGE / 2 + w / 2)) < 0.005
        QA["types"].append({"type": t_.Name, "Track_Shoe_Width": w, "track_l_ymax": round(ym, 4),
                            "Overall_Width": round(_pv(f, "Overall_Width"), 3), "ok": good})
        log("  type %s: shoe %.2f, track ymax %.4f, Overall_Width %.3f %s" % (t_.Name, w, ym, _pv(f, "Overall_Width"),
                                                                            "OK" if good else "FAIL"))
    tt = DB.Transaction(f.doc, "type back")
    tt.Start()
    for t_ in f.fm.Types:
        if t_.Name.startswith("ANSORI 22t - 600"):
            f.fm.CurrentType = t_
    tt.Commit()
    return bad


class _DocF(object):
    """Minimal stand-in for Fam on an opened family document (for _apply / _pv / exa_clash)."""
    def __init__(self, doc):
        self.doc = doc
        self.fm = doc.FamilyManager
        self.solids = {}


def upper_qa():
    """Open EXA_UpperStructure.rfa: for every pose / length case, read the placed member instances (joint closure)
    and clash-check every rigid body (each member, the cab, the upper body) against every other."""
    d = app.OpenDocumentFile(P("EXA_UpperStructure"))
    f = _DocF(d)
    try:
        for name, vals, (b, s_, k, sl), L in joint_cases():
            if name.startswith("rotation"):
                continue
            g_ = DB.TransactionGroup(d, "pose")
            g_.Start()
            v = [("BoomAng", b), ("StickAng", s_), ("BucketAng", k)] + [(a_, x) for a_, x in L.items()]
            ok, msgs = _apply(f, v)
            rep = {"state": name, "applied": ok, "revit": msgs}
            try:
                jb, wo, wa = joint_check(d, b, s_, k, L)
                n, nb, hits = exa_clash(f)
                rep.update({"joint_failures": jb, "max_origin_err_m": round(wo, 5), "max_dir_err_deg": round(wa, 4),
                            "solids": n, "bodies": nb, "clashes": hits})
            except Exception as e:
                import traceback
                rep["error"] = traceback.format_exc()[-600:]
            g_.RollBack()
            QA["joints"].append(rep)
            log("  upper %s: applied=%s joints=%s (max %.4f m / %.3f deg) clashes=%d over %s solids / %s bodies %s" % (
                name, ok, "OK" if not rep.get("joint_failures") else rep["joint_failures"], rep.get("max_origin_err_m", -1),
                rep.get("max_dir_err_deg", -1), len(rep.get("clashes", [])), rep.get("solids"), rep.get("bodies"),
                "" if not rep.get("clashes") else rep["clashes"][:8]))
            if rep.get("error"):
                log("    ERROR", rep["error"])
    finally:
        d.Close(False)


def track_qa():
    """Open EXA_Track_Left.rfa: visible shoe / roller instance counts and clash checks for count / length variants."""
    d = app.OpenDocumentFile(P("EXA_Track_Left"))
    f = _DocF(d)
    try:
        for name, vals, nsh, nro in (("default", [], SHOES, ROLLERS),
                                     ("46 shoes, 7 rollers", [("Track_Shoe_Count", 46), ("Track_Roller_Count", 7)], 46, 7),
                                     ("52 shoes, 11 rollers", [("Track_Shoe_Count", 52), ("Track_Roller_Count", 11)], 52, 11),
                                     ("Track_Length 4.8", [("Track_Length", 4.8)], SHOES, ROLLERS),
                                     ("Track_Length 4.1", [("Track_Length", 4.1)], SHOES, ROLLERS)):
            g_ = DB.TransactionGroup(d, "track")
            g_.Start()
            ok, msgs = _apply(f, vals)
            vis_ = {}
            for e in DB.FilteredElementCollector(d).OfClass(DB.FamilyInstance).ToElements():
                vp = e.get_Parameter(DB.BuiltInParameter.IS_VISIBLE_PARAM)
                if vp is None or vp.AsInteger() == 1:
                    vis_[e.Symbol.FamilyName] = vis_.get(e.Symbol.FamilyName, 0) + 1
            shoes = vis_.get("EXA_TrackShoe", 0) + 2 * ARC_SHOES
            n, nb, hits = exa_clash(f)
            g_.RollBack()
            rep = {"state": name, "applied": ok, "revit": msgs, "visible_instances": vis_, "total_shoes": shoes,
                   "expected_shoes": nsh, "rollers": vis_.get("EXA_TrackRoller", 0), "expected_rollers": nro,
                   "solids": n, "bodies": nb, "clashes": hits,
                   "ok": ok and shoes == nsh and vis_.get("EXA_TrackRoller", 0) == nro and not hits}
            QA["clash"].append(rep)
            log("  track %s: shoes %d (expected %d), rollers %d (expected %d), clashes %d over %d solids / %d bodies %s %s" % (
                name, shoes, nsh, rep["rollers"], nro, len(hits), n, nb, "OK" if rep["ok"] else "FAIL", hits[:6]))
    finally:
        d.Close(False)


def _next_version(base):
    k = 1
    while os.path.exists(os.path.join(OUT, "%s_v%02d.rfa" % (base, k))):
        k += 1
    return os.path.join(OUT, "%s_v%02d.rfa" % (base, k))


def reopen_check(path):
    d = app.OpenDocumentFile(path)
    rep = {"path": path}
    try:
        fm = d.FamilyManager
        names = set(p.Definition.Name for p in fm.Parameters)
        need = ["Overall_Length", "Overall_Width", "Overall_Height", "Upper_Chassis_Length", "Upper_Chassis_Width",
                "Track_Length", "Track_Width", "Track_Gauge", "Ground_Clearance", "Boom_Length", "Boom_Angle", "Boom_Position",
                "Stick_Length", "Stick_Angle", "Stick_Position", "Bucket_Width", "Bucket_Depth", "Bucket_Angle",
                "Bucket_Position", "Boom_Cylinder_Extension", "Stick_Cylinder_Extension", "Bucket_Cylinder_Extension",
                "Upper_Carriage_Rotation", "Cabin_Width", "Cabin_Length", "Counterweight_Length", "Track_Shoe_Width",
                "Track_Shoe_Count", "Track_Roller_Count", "Boom_Section_Thickness", "Hydraulic_Rod_Diameter",
                "Configuration_Preset"]
        rep["missing_parameters"] = [n for n in need if n not in names]
        rep["parameter_count"] = len(names)
        rep["types"] = [t.Name for t in fm.Types]
        rep["families"] = sorted(set(x.Name for x in DB.FilteredElementCollector(d).OfClass(DB.Family).ToElements()))
        t = DB.Transaction(d, "reopen flex")
        t.Start()
        fm.Set(fm.get_Parameter("Boom_Angle"), math.radians(45.0))
        st = t.Commit()
        rep["flex_after_reopen"] = str(st)
        rep["solids_after_reopen"] = len([1 for e in DB.FilteredElementCollector(d).OfClass(DB.GenericForm)])
    finally:
        d.Close(False)
    return rep


def build_main():
    """Stage 3: host family + QA + incremental save + reopen check."""
    del LOG[:]
    for k in list(QA):
        QA[k] = [] if isinstance(QA[k], list) else {}
    try:
        defs = shared_defs()
        f = Fam(MAIN_NAME)
        _quiet(f.t)
        main_family(f, defs, body_paths())
        f.doc.Regenerate()
        quiet_commit(f.t)
        bad = run_qa(f)
        so = DB.SaveAsOptions()
        so.OverwriteExistingFile = True
        so.MaximumBackups = 1
        vpath = _next_version(MAIN_NAME)
        f.doc.SaveAs(vpath, so)
        log("saved version", vpath)
        main_path = os.path.join(OUT, MAIN_NAME + ".rfa")
        f.doc.SaveAs(main_path, so)
        f.doc.Close(False)
        CURRENT[0] = None
        log("saved", main_path, "flex failures:", bad)
        QA["reopen"] = reopen_check(main_path)
        upper_qa()
        track_qa()
        log("  reopen:", QA["reopen"])
        QA["version_file"] = vpath
    except Exception as e:
        import traceback
        log("FAILED main", e, traceback.format_exc()[-1500:])
        for c in QUIET:
            log("REVIT:", " | ".join(c.msgs[:10]))
        _cleanup()
    with open(os.path.join(ROOT, r"05_code\partD\exa_qa.json"), "w") as fh:
        json.dump(QA, fh, indent=1, default=str)
    return LOG


def build_qa_nested(which="upper,track"):
    del LOG[:]
    for k in ("joints", "clash"):
        QA[k] = []
    if "upper" in which:
        upper_qa()
    if "track" in which:
        track_qa()
    return LOG
