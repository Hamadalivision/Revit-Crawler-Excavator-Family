# -*- coding: utf-8 -*-
"""Part D: ANSORI hydraulic crawler excavator, parametric Revit 2025 family (ANSORI_Hydraulic_Crawler_Excavator.rfa).

22 t class machine with a 5.68 m mono boom and a 2.92 m arm. Verified / estimated values: exa_design.py and
ANSORI_Excavator_Dimensional_Spec.md. Every solid is a native Revit extrusion or model text; there is no mesh,
OBJ, IFC import or DirectShape.

Architecture (all nested families are work-plane based with "Always vertical" OFF):
  ANSORI_Hydraulic_Crawler_Excavator (host; origin = slew centre at ground, +X = travel direction / idler end)
    car body, slewing ring
    EXA_Track_Left / EXA_Track_Right   (track frame, sprocket end, idler end, rollers, carrier rollers, shoes)
        EXA_SprocketEnd, EXA_IdlerEnd, EXA_TrackRoller, EXA_TrackShoe
    slew reference line (angle = Upper_Carriage_Rotation)
      EXA_UpperStructure (revolving frame, counterweight, engine compartment, panels, platform, handrails,
                          steps, lights) hosting:
        EXA_Cabin
        kinematic rig: reference lines pinned at both ends to formula-driven planes (joint positions computed from
        Boom_Angle, Stick_Angle, Bucket_Angle and the member lengths):
          EXA_Boom (ANSORI model text)          F -> T      hosts EXA_Fork (tip), EXA_PinBoss
          EXA_BoomCylinder x 2                  C0 -> Eb    hosts EXA_PinBoss (rod eye)
          EXA_Stick                             T -> B      hosts EXA_PinBoss (bucket pin, side-link pivot)
          EXA_StickCylinder                     Sb -> St
          EXA_Bucket                            B -> tip
          EXA_BucketCylinder                    Qb -> C
          EXA_SideLink (pair)                   A -> C
          EXA_HLink                             D -> C      (C from the four-bar closure, by formula)

Run INSIDE Revit 2025 (see run_exa.py).
"""
import os
import math
import clr
from Autodesk.Revit import DB

MC = r"D:\BIM TWIN RESEARCH\PAPER_LLM_EXCLUSION_ZONES_AutCon2027\05_code\partC\build_ez_mobilecrane_v3.py"
exec(compile(open(MC).read(), MC, "exec"), globals())
DSG = r"D:\BIM TWIN RESEARCH\PAPER_LLM_EXCLUSION_ZONES_AutCon2027\05_code\partD\exa_design.py"
exec(compile(open(DSG).read(), DSG, "exec"), globals())

NESTED = os.path.join(OUT, "nested")
LOGFILE = os.path.join(ROOT, r"05_code\partD\exa_build_log.txt")
MAIN_NAME = "ANSORI_Hydraulic_Crawler_Excavator"


class _Quiet(DB.IFailuresPreprocessor):
    """Deletes warnings (e.g. 'line slightly off axis') at commit so no modal dialog blocks the batch;
    errors still roll back. Every deleted warning is logged."""
    def PreprocessFailures(self, fa):
        for m in fa.GetFailureMessages():
            if m.GetSeverity() == DB.FailureSeverity.Warning:
                try:
                    log("  warning deleted:", m.GetDescriptionText())
                except Exception:
                    pass
                fa.DeleteWarning(m)
        if any(m.GetSeverity() != DB.FailureSeverity.Warning for m in fa.GetFailureMessages()):
            return DB.FailureProcessingResult.ProceedWithRollBack
        return DB.FailureProcessingResult.Continue


def quiet_commit(t):
    fo = t.GetFailureHandlingOptions()
    fo.SetFailuresPreprocessor(_Quiet())
    fo.SetForcedModalHandling(False)
    t.SetFailureHandlingOptions(fo)
    return t.Commit()


def load_nested(f, path):
    """Load (or reuse, when already loaded) a nested family and return its first, activated type."""
    ref = clr.Reference[DB.Family]()
    f.doc.LoadFamily(path, ref)
    fam = ref.Value
    if fam is None:
        nm = os.path.splitext(os.path.basename(path))[0]
        for fm_ in DB.FilteredElementCollector(f.doc).OfClass(DB.Family):
            if fm_.Name == nm:
                fam = fm_
                break
    sym = f.doc.GetElement(list(fam.GetFamilySymbolIds())[0])
    if not sym.IsActive:
        sym.Activate()
    f.doc.Regenerate()
    return sym

MATERIALS.clear()
MATERIALS.update({
    "EXA_Ansori_Yellow": (244, 178, 0, 0), "EXA_Charcoal": (46, 48, 52, 0), "EXA_Glass_Tinted": (38, 52, 62, 45),
    "EXA_Track_Steel": (42, 43, 45, 0), "EXA_Bucket_Steel": (56, 58, 61, 0), "EXA_Cylinder_Steel": (128, 132, 138, 0),
    "EXA_Chrome": (214, 218, 224, 0), "EXA_Hose_Rubber": (20, 20, 21, 0), "EXA_Pin_Steel": (98, 101, 106, 0),
    "EXA_Rubber_Seal": (14, 14, 15, 0), "EXA_Handrail_Steel": (150, 152, 156, 0), "EXA_Brand_Charcoal": (24, 25, 27, 0),
    "EXA_Antislip": (72, 74, 78, 0), "EXA_Grille": (34, 35, 38, 0), "EXA_Light_Lens": (245, 245, 235, 0),
    "EXA_Light_Amber": (255, 150, 0, 0), "EXA_Mirror": (190, 200, 210, 0), "EXA_Seat_Fabric": (32, 33, 36, 0),
    "EXA_Wear_Steel": (82, 84, 88, 0),
    "EZ_Zone_Equipment": (245, 166, 35, 60),
})
SHINY = {"EXA_Chrome": (128, 95), "EXA_Glass_Tinted": (120, 90), "EXA_Cylinder_Steel": (90, 60),
         "EXA_Ansori_Yellow": (64, 45), "EXA_Mirror": (128, 95)}

EXA = {"EZ_MakeModel": "ANSORI hydraulic crawler excavator, 22 t class, 5.68 m mono boom, 2.92 m arm, 600 mm shoes",
       "EZ_SourceRef": "", "EZ_HasAntiDropDevice": 0, "EZ_TurningRadius": 0.0}

Y_, B_, Ch, Gl, Tr, Bk, Cs, Cr, Hs, Pn, Sl, Hr, Br, As, Gr, Ln, Am, Mi, Se, Ws = (
    "EXA_Ansori_Yellow", "EXA_Charcoal", "EXA_Charcoal", "EXA_Glass_Tinted", "EXA_Track_Steel", "EXA_Bucket_Steel",
    "EXA_Cylinder_Steel", "EXA_Chrome", "EXA_Hose_Rubber", "EXA_Pin_Steel", "EXA_Rubber_Seal", "EXA_Handrail_Steel",
    "EXA_Brand_Charcoal", "EXA_Antislip", "EXA_Grille", "EXA_Light_Lens", "EXA_Light_Amber", "EXA_Mirror",
    "EXA_Seat_Fabric", "EXA_Wear_Steel")


def log(*a):
    import System
    line = " ".join([str(x) for x in a])
    LOG.append(line)
    try:
        System.IO.File.AppendAllText(LOGFILE, line + "\n")
    except Exception:
        pass


# ====================================================================== geometry helpers (member families: X along
# the member, Y in the side plane, Z lateral; host-level families: Z up)
def lenp(f, name, value=None, formula=None, group=None):
    return f.own(name, formula, value, None, group)


def xy_prism(f, label, pts, z0, z1, mat, locks=(), holes=()):
    """Polygon in the XY plane extruded along Z. z0 / z1: numbers or parameter names (extrusion start / end).
    locks: (normal, plane) pairs for axis-aligned faces of the polygon. holes: (cx, cy, r) pin holes."""
    sp = f.sketch_plane(DB.XYZ.BasisZ, DB.XYZ.Zero)
    caa = DB.CurveArrArray()
    caa.Append(_loop([V(x, y, 0) for x, y in pts]))
    for cx, cy, r in holes:
        caa.Append(f._circle(V(cx, cy, 0), r, DB.XYZ.BasisX, DB.XYZ.BasisY))
    ext = f.fc.NewExtrusion(True, caa, sp, M(1.0))
    s0 = f.val(z0) if isinstance(z0, str) else float(z0)
    s1 = f.val(z1) if isinstance(z1, str) else float(z1)
    ext.get_Parameter(DB.BuiltInParameter.EXTRUSION_END_PARAM).Set(M(s1))
    ext.get_Parameter(DB.BuiltInParameter.EXTRUSION_START_PARAM).Set(M(s0))
    f._finish_solid(ext, label, mat, z0 if isinstance(z0, str) else None, z1 if isinstance(z1, str) else None)
    for n, pl in locks:
        f.lock(label, n, pl)
    return f.solids[label]


def zring(f, label, cx, cy, ro, ri, z0, z1, mat):
    """Ring (ri > 0) or disc around an axis parallel to Z through (cx, cy); z0 / z1 numbers or parameter names."""
    sp = f.sketch_plane(DB.XYZ.BasisZ, DB.XYZ.Zero)
    caa = DB.CurveArrArray()
    caa.Append(f._circle(V(cx, cy, 0), ro, DB.XYZ.BasisX, DB.XYZ.BasisY))
    if ri:
        caa.Append(f._circle(V(cx, cy, 0), ri, DB.XYZ.BasisX, DB.XYZ.BasisY))
    ext = f.fc.NewExtrusion(True, caa, sp, M(1.0))
    s0 = f.val(z0) if isinstance(z0, str) else float(z0)
    s1 = f.val(z1) if isinstance(z1, str) else float(z1)
    ext.get_Parameter(DB.BuiltInParameter.EXTRUSION_END_PARAM).Set(M(s1))
    ext.get_Parameter(DB.BuiltInParameter.EXTRUSION_START_PARAM).Set(M(s0))
    return f._finish_solid(ext, label, mat, z0 if isinstance(z0, str) else None, z1 if isinstance(z1, str) else None)


def ycyl(f, label, cx, cz, r, y0, y1, mat, ri=None):
    """Cylinder (or tube) along Y through (cx, cz)."""
    sp = f.sketch_plane(DB.XYZ.BasisY, DB.XYZ.Zero)
    caa = DB.CurveArrArray()
    caa.Append(f._circle(V(cx, 0, cz), r, DB.XYZ.BasisX, DB.XYZ.BasisZ))
    if ri:
        caa.Append(f._circle(V(cx, 0, cz), ri, DB.XYZ.BasisX, DB.XYZ.BasisZ))
    ext = f.fc.NewExtrusion(True, caa, sp, M(1.0))
    s0 = f.val(y0) if isinstance(y0, str) else float(y0)
    s1 = f.val(y1) if isinstance(y1, str) else float(y1)
    # a sketch plane with normal +Y extrudes towards -Y in world terms for some templates: set both ends explicitly
    ext.get_Parameter(DB.BuiltInParameter.EXTRUSION_END_PARAM).Set(M(s1))
    ext.get_Parameter(DB.BuiltInParameter.EXTRUSION_START_PARAM).Set(M(s0))
    return f._finish_solid(ext, label, mat, y0 if isinstance(y0, str) else None, y1 if isinstance(y1, str) else None)


def xcyl(f, label, cy, cz, r, x0, x1, mat, ri=None, rparam=None):
    """Cylinder (or tube) along X through (cy, cz); x0 / x1 numbers or parameter names.
    rparam: label the outer radius with this parameter (radial dimension in the Right elevation)."""
    sp = f.sketch_plane(DB.XYZ.BasisX, DB.XYZ.Zero)
    caa = DB.CurveArrArray()
    caa.Append(f._circle(V(0, cy, cz), r, DB.XYZ.BasisY, DB.XYZ.BasisZ))
    if ri:
        caa.Append(f._circle(V(0, cy, cz), ri, DB.XYZ.BasisY, DB.XYZ.BasisZ))
    ext = f.fc.NewExtrusion(True, caa, sp, M(1.0))
    s0 = f.val(x0) if isinstance(x0, str) else float(x0)
    s1 = f.val(x1) if isinstance(x1, str) else float(x1)
    ext.get_Parameter(DB.BuiltInParameter.EXTRUSION_END_PARAM).Set(M(s1))
    ext.get_Parameter(DB.BuiltInParameter.EXTRUSION_START_PARAM).Set(M(s0))
    ext = f._finish_solid(ext, label, mat, x0 if isinstance(x0, str) else None, x1 if isinstance(x1, str) else None)
    if rparam:
        label_radius(f, ext, r, rparam)
    return ext


def side_view(f):
    vs = [v for v in DB.FilteredElementCollector(f.doc).OfClass(DB.View).ToElements()
          if v.ViewType == DB.ViewType.Elevation and v.Name in ("Right", "Left")]
    return vs[0]


def label_radius(f, ext, r, pname):
    """Radial dimension on the circle of radius r in the extrusion's sketch, labelled with pname."""
    f.doc.Regenerate()
    view = side_view(f)
    curves = [f.doc.GetElement(i) for i in ext.Sketch.GetAllElements()]
    for c in curves:
        if isinstance(c, DB.CurveElement) and isinstance(c.GeometryCurve, DB.Arc) and abs(ft(c.GeometryCurve.Radius) - r) < 0.001:
            cen = c.GeometryCurve.Center
            d = f.fc.NewRadialDimension(view, c.GeometryCurve.Reference, cen + V(0, r * 0.7, r * 0.7))
            d.FamilyLabel = f.fm.get_Parameter(pname)
            return d
    raise Exception("no arc of radius %s to label" % r)


def model_text(f, text, origin, xdir, ydir, size, depth, mat, align=None):
    """Native Revit model text on a plane through origin spanned by xdir (baseline) and ydir (up)."""
    tt = None
    for t in DB.FilteredElementCollector(f.doc).OfClass(DB.ModelTextType).ToElements():
        tt = t
        break
    name = "ANSORI_%dmm" % int(round(size * 1000))
    found = [t for t in DB.FilteredElementCollector(f.doc).OfClass(DB.ModelTextType).ToElements()
             if DB.Element.Name.GetValue(t) == name]
    if found:
        tt = found[0]
    else:
        tt = tt.Duplicate(name)
        tt.LookupParameter("Text Size").Set(M(size))
        tt.LookupParameter("Text Font").Set("Arial Black")
        tt.LookupParameter("Bold").Set(1)
    pl = DB.Plane.CreateByOriginAndBasis(origin, xdir.Normalize(), ydir.Normalize())
    sp = DB.SketchPlane.Create(f.doc, pl)
    mt = f.fc.NewModelText(text, tt, sp, origin, align or DB.HorizontalAlign.Center, M(depth))
    mp = mt.get_Parameter(DB.BuiltInParameter.MATERIAL_ID_PARAM)
    if mat in f.mats:
        mp.Set(f.mats[mat])
    else:
        f.fm.AssociateElementParameterToFamilyParameter(mp, f.fm.get_Parameter(mat))
    f.doc.Regenerate()
    return mt


def place_at(f, path, x, y=0.0, z=None, xplane=None, yplane=None, facing=None):
    """Nested work-plane based instance on the level at (x, y); optional offset z (number or parameter name);
    centre references locked to the given planes."""
    sym = load_nested(f, path)
    lvl = DB.FilteredElementCollector(f.doc).OfClass(DB.Level).FirstElement()
    inst = f.fc.NewFamilyInstance(lvl.GetPlaneReference(), V(x, y, 0), facing or DB.XYZ.BasisX, sym)
    f.doc.Regenerate()
    if z is not None:
        op = inst.get_Parameter(DB.BuiltInParameter.INSTANCE_FREE_HOST_OFFSET_PARAM)
        if isinstance(z, str):
            f.fm.AssociateElementParameterToFamilyParameter(op, f.fm.get_Parameter(z))
        else:
            op.Set(M(z))
    if xplane is not None:
        lock_ref(f, inst, LR, xplane, f.plan)
    if yplane is not None:
        lock_ref(f, inst, FB, yplane, f.plan)
    return inst


def matlist(f, pairs):
    out = {}
    for pname, default in pairs:
        out[pname] = matp(f, pname, default)
    return out


def nested(name):
    f = Fam(name)
    wpb(f)
    setup_mats(f)
    return f


def save_nested(f):
    if not os.path.isdir(NESTED):
        os.makedirs(NESTED)
    f.doc.Regenerate()
    quiet_commit(f.t)
    path = os.path.join(NESTED, f.name + ".rfa")
    so = DB.SaveAsOptions()
    so.OverwriteExistingFile = True
    so.MaximumBackups = 1
    f.doc.SaveAs(path, so)
    f.doc.Close(False)
    CURRENT[0] = None
    log("saved nested", path, "elements:", len(f.solids))
    return path


def P(name):
    return os.path.join(NESTED, name + ".rfa")


# ====================================================================== EXA_PinBoss: boss ring + pin (axis Z)
def pinboss_family():
    f = nested("EXA_PinBoss")
    m = matlist(f, [("BossMaterial", Y_), ("PinMaterial", Pn)])
    lenp(f, "BossRadius", 0.17)
    lenp(f, "PinRadius", 0.055)
    lenp(f, "BossHalfWidth", 0.20)
    lenp(f, "PinHalfLength", 0.27)
    lenp(f, "BossZn", formula="0 m - BossHalfWidth")
    lenp(f, "PinZn", formula="0 m - PinHalfLength")
    lenp(f, "CapZ0", formula="PinHalfLength - 0.02 m")
    lenp(f, "CapZn0", formula="0.02 m - PinHalfLength")
    lenp(f, "CapRadius", formula="PinRadius + 0.025 m")
    ring_disc(f, "boss", ["BossRadius", "PinRadius"], "BossZn", "BossHalfWidth", m["BossMaterial"])
    yesno(f, "ShowPin", 1)
    for e in (ring_disc(f, "pin", ["PinRadius"], "PinZn", "PinHalfLength", m["PinMaterial"]),
              ring_disc(f, "pin_cap_a", ["CapRadius", "PinRadius"], "CapZ0", "PinHalfLength", m["PinMaterial"]),
              ring_disc(f, "pin_cap_b", ["CapRadius", "PinRadius"], "PinZn", "CapZn0", m["PinMaterial"])):
        vis(f, e, "ShowPin")
    return f


# ====================================================================== EXA_Fork: clevis end of a member (axis Z)
def fork_family():
    """Two lug plates ending in bosses around the pin at the origin, plus the pin; the plates run back along -X."""
    f = nested("EXA_Fork")
    m = matlist(f, [("ForkMaterial", Y_), ("PinMaterial", Pn)])
    lenp(f, "ForkInner", 0.215)
    lenp(f, "ForkOuter", 0.29)
    lenp(f, "ForkInnerN", formula="0 m - ForkInner")
    lenp(f, "ForkOuterN", formula="0 m - ForkOuter")
    lenp(f, "PinHalfLength", formula="ForkOuter + 0.035 m")
    lenp(f, "PinZn", formula="0 m - PinHalfLength")
    # tapered clevis plates: from the boom box end section (0.85 m behind the pin) down to the pin bosses
    lug = [(-0.85, 0.530), (-0.85, 0.008)] + arc(0.0, 0.0, 0.215, -80, 80, 10)
    xy_prism(f, "lug_l", lug, "ForkInner", "ForkOuter", m["ForkMaterial"], holes=[(0, 0, 0.06)])
    xy_prism(f, "lug_r", lug, "ForkOuterN", "ForkInnerN", m["ForkMaterial"], holes=[(0, 0, 0.06)])
    zring(f, "boss_l", 0, 0, 0.215, 0.06, "ForkOuter", "PinHalfLength", m["ForkMaterial"])
    zring(f, "boss_r", 0, 0, 0.215, 0.06, "PinZn", "ForkOuterN", m["ForkMaterial"])
    zring(f, "pin", 0, 0, 0.06, None, "PinZn", "PinHalfLength", m["PinMaterial"])
    return f


# ====================================================================== hydraulic cylinders (X along the axis)
CYLS = {  # name: barrel length (closed body), bore radius offset over the rod, base eye half width
    "EXA_BoomCylinder": (1.55, 0.032, 0.055),
    "EXA_StickCylinder": (2.25, 0.040, 0.105),
    "EXA_BucketCylinder": (1.65, 0.032, 0.095),
}


def cylinder_family(name, pinboss_path):
    bl, wall, ehw = CYLS[name]
    f = nested(name)
    m = matlist(f, [("BarrelMaterial", Cs), ("RodMaterial", Cr), ("HoseMaterial", Hs), ("PinMaterial", Pn)])
    lenp(f, "CylinderLength", 2.6)
    lenp(f, "BarrelLength", bl)
    lenp(f, "RodRadius", 0.045)
    lenp(f, "BarrelRadius", formula="RodRadius + %.3f m" % wall)
    lenp(f, "CapRadius", formula="BarrelRadius + 0.018 m")
    lenp(f, "RodStart", formula="BarrelLength")
    lenp(f, "RodEnd", formula="CylinderLength - 0.11 m")
    lenp(f, "GlandStart", formula="BarrelLength - 0.14 m")
    lenp(f, "CylinderExtension", formula="CylinderLength - BarrelLength - 0.25 m", group=DB.GroupTypeId.Data)
    r0 = f.val("RodRadius")
    br = f.val("BarrelRadius")
    xcyl(f, "barrel", 0, 0, br, 0.22, "GlandStart", m["BarrelMaterial"], rparam="BarrelRadius")
    xcyl(f, "base_cap", 0, 0, br + 0.018, 0.12, 0.22, m["BarrelMaterial"], rparam="CapRadius")
    xcyl(f, "gland", 0, 0, br + 0.018, "GlandStart", "BarrelLength", m["BarrelMaterial"])
    xcyl(f, "rod", 0, 0, r0, "RodStart", "RodEnd", m["RodMaterial"], rparam="RodRadius")
    # base eye (axis Z through the origin) and its pin
    zring(f, "base_eye", 0, 0, 0.12, 0.05, -ehw, ehw, m["BarrelMaterial"])
    zring(f, "base_pin", 0, 0, 0.05, None, -(ehw + 0.09), ehw + 0.09, m["PinMaterial"])
    # hydraulic ports and hoses (hoses run along the barrel to the base end)
    for i, x in enumerate([0.32, bl - 0.30]):
        ycyl(f, "port%d" % i, x, 0, 0.028, br - 0.003, br + 0.05, m["BarrelMaterial"])
    xy_prism(f, "hose_a", [(0.30, br + 0.05), (bl - 0.28, br + 0.05), (bl - 0.28, br + 0.085), (0.30, br + 0.085)],
             -0.016, 0.016, m["HoseMaterial"])
    xy_prism(f, "hose_b", [(0.10, br + 0.05), (0.34, br + 0.05), (0.34, br + 0.085), (0.10, br + 0.085)],
             -0.016, 0.016, m["HoseMaterial"])
    # rod eye: nested boss, locked to the CylinderLength plane
    pe = rp(f, "x", "CylinderLength")
    eye = place_at(f, pinboss_path, f.val("CylinderLength"), 0, None, pe)
    for a_, b_ in (("BossMaterial", m["BarrelMaterial"]), ("PinMaterial", m["PinMaterial"])):
        assoc(f, eye, a_, b_)
    eye.LookupParameter("BossRadius").Set(M(0.11))
    eye.LookupParameter("PinRadius").Set(M(0.05))
    eye.LookupParameter("BossHalfWidth").Set(M(ehw))
    eye.LookupParameter("PinHalfLength").Set(M(ehw + 0.09))
    eye.LookupParameter("ShowPin").Set(1 if name == "EXA_StickCylinder" else 0)
    f.solids["rod_eye"] = eye
    return f


# ====================================================================== EXA_BrandText: ANSORI model text
def brand_family():
    """ANSORI lettering as native model text on the family's XY plane, reading along +X, extruded towards +Z.
    Insertion point = middle of the baseline."""
    f = nested("EXA_BrandText")
    m = matlist(f, [("BrandMaterial", Br)])
    model_text(f, "ANSORI", V(0, 0, 0), DB.XYZ.BasisX, DB.XYZ.BasisY, 0.21, 0.006, m["BrandMaterial"])
    return f


# ====================================================================== linkage (X from the stick / bucket pin to C)
def side_link_family():
    """Pair of side links outside the stick, from the stick pivot A (origin) to the link pin C (x = L_SIDE)."""
    f = nested("EXA_SideLink")
    m = matlist(f, [("LinkMaterial", Y_), ("PinMaterial", Pn)])
    L = L_SIDE
    plate = [(0.0, -0.075)] + arc(L, 0, 0.075, -90, 90, 8) + [(0.0, 0.075)] + arc(0, 0, 0.075, 90, 270, 8)[1:-1]
    xy_prism(f, "link_l", plate, 0.25, 0.28, m["LinkMaterial"], holes=[(0, 0, 0.05), (L, 0, 0.05)])
    xy_prism(f, "link_r", plate, -0.28, -0.25, m["LinkMaterial"], holes=[(0, 0, 0.05), (L, 0, 0.05)])
    zring(f, "pin_c", L, 0, 0.05, None, -0.30, 0.30, m["PinMaterial"])
    zring(f, "cap_cl", L, 0, 0.07, 0.05, 0.28, 0.30, m["PinMaterial"])
    zring(f, "cap_cr", L, 0, 0.07, 0.05, -0.30, -0.28, m["PinMaterial"])
    return f


def h_link_family():
    """H-link from the bucket link pin D (origin) to C (x = L_HLINK): two plates and a cross tube."""
    f = nested("EXA_HLink")
    m = matlist(f, [("LinkMaterial", Y_), ("PinMaterial", Pn)])
    L = L_HLINK
    plate = [(0.0, -0.085)] + arc(L, 0, 0.085, -90, 90, 8) + [(0.0, 0.085)] + arc(0, 0, 0.085, 90, 270, 8)[1:-1]
    xy_prism(f, "plate_l", plate, 0.12, 0.155, m["LinkMaterial"], holes=[(0, 0, 0.05), (L, 0, 0.05)])
    xy_prism(f, "plate_r", plate, -0.155, -0.12, m["LinkMaterial"], holes=[(0, 0, 0.05), (L, 0, 0.05)])
    xy_prism(f, "cross", [(0.22, -0.06), (0.42, -0.06), (0.42, 0.06), (0.22, 0.06)], -0.12, 0.12, m["LinkMaterial"])
    zring(f, "pin_d", 0, 0, 0.05, None, -0.24, 0.24, m["PinMaterial"])
    return f


# ====================================================================== EXA_Boom (X: foot pin -> tip pin)
def boom_family(fork_path, brand_path):
    f = nested("EXA_Boom")
    m = matlist(f, [("BoomMaterial", Y_), ("PinMaterial", Pn), ("HoseMaterial", Hs), ("BrandMaterial", Br),
                     ("PlateMaterial", Y_), ("LightMaterial", Ln), ("HousingMaterial", Ch)])
    S = m["BoomMaterial"]
    lenp(f, "Boom_Length", BOOM_L)
    lenp(f, "Boom_Section_Thickness", 0.56)
    lenp(f, "BoomHalfW", formula="Boom_Section_Thickness / 2")
    lenp(f, "BoomHalfWn", formula="0 m - BoomHalfW")
    lenp(f, "PlateZp", formula="BoomHalfW + 0.012 m")
    lenp(f, "PlateZn", formula="0 m - PlateZp")
    lenp(f, "TextZp", formula="PlateZp")
    lenp(f, "BoomEnd", formula="Boom_Length - 0.85 m")
    lenp(f, "HoseEnd", formula="Boom_Length - 0.90 m")
    pEnd = rp(f, "x", "BoomEnd")
    pHose = rp(f, "x", "HoseEnd")
    pTip = rp(f, "x", "Boom_Length")
    L = BOOM_L
    # main box: rear (fixed) and straight front leg, whose end face follows Boom_Length
    xy_prism(f, "boom_rear", boom_rear(), "BoomHalfWn", "BoomHalfW", S, holes=[(0, 0, 0.06)])
    fr = boom_front(L)
    xe = L - 0.85                       # box end section; the nose clevis (EXA_Fork) carries on to the pin
    f0 = list(fr)
    _t = lambda x: (x - f0[0][0]) / (f0[2][0] - f0[0][0])
    top_at = lambda x: f0[0][1] + (f0[3][1] - f0[0][1]) * _t(x)
    bot_at = lambda x: f0[1][1] + (f0[2][1] - f0[1][1]) * _t(x)
    fr = [fr[0], fr[1], (xe, bot_at(xe)), (xe, top_at(xe))]
    xy_prism(f, "boom_front", fr, "BoomHalfWn", "BoomHalfW", S, locks=[(XP, pEnd)])
    # top / bottom flange cover plates (proud of the sides) on the rear part and the knee
    c = [p for p in boom_centre() if 0.25 <= p[0] <= FRONT_SPLIT + 0.2]
    half = [boom_depth(p[0]) / 2.0 for p in c]
    up, dn = _offset_line(c, half)
    upi, dni = _offset_line(c, [h - 0.025 for h in half])
    xy_prism(f, "flange_top", up + list(reversed(upi)), "PlateZn", "PlateZp", S)
    xy_prism(f, "flange_bot", dni + list(reversed(dn)), "PlateZn", "PlateZp", S)
    # side doubler (reinforcement) plates around the knee
    kc = [p for p in boom_centre() if 1.7 <= p[0] <= 3.4]
    kh = [boom_depth(p[0]) / 2.0 - 0.05 for p in kc]
    ku, kd = _offset_line(kc, kh)
    dbl = kd + list(reversed(ku))
    xy_prism(f, "doubler_l", dbl, "BoomHalfW", "PlateZp", m["PlateMaterial"])
    xy_prism(f, "doubler_r", dbl, "PlateZn", "BoomHalfWn", m["PlateMaterial"])
    # foot boss and pin
    zring(f, "foot_boss", 0, 0, 0.26, 0.06, -0.36, 0.36, S)
    zring(f, "foot_pin", 0, 0, 0.06, None, -0.50, 0.50, m["PinMaterial"])
    # boom cylinder rod pin brackets under the knee (both sides) and the cross pin
    ex, ey = BOOM_EYE
    br = [(ex - 0.42, ey + 0.30), (ex - 0.10, ey - 0.13), (ex + 0.13, ey - 0.10), (ex + 0.32, ey + 0.38)]
    xy_prism(f, "eye_bracket", br + [(ex - 0.15, ey + 0.52)], -0.26, 0.26, S, holes=[(ex, ey, 0.05)])
    zring(f, "eye_boss_l", ex, ey, 0.12, 0.05, 0.26, 0.31, S)
    zring(f, "eye_boss_r", ex, ey, 0.12, 0.05, -0.31, -0.26, S)
    zring(f, "eye_pin", ex, ey, 0.05, None, -0.56, 0.56, m["PinMaterial"])
    # stick cylinder base bracket on top of the knee: two lugs with the pin
    sx, sy = BOOM_SC
    lug = [(sx - 0.55, sy - 0.62), (sx + 0.35, sy - 0.60), (sx + 0.17, sy + 0.04), (sx, sy + 0.14), (sx - 0.20, sy + 0.04)]
    xy_prism(f, "sc_lug_l", lug, 0.11, 0.15, S, holes=[(sx, sy, 0.05)])
    xy_prism(f, "sc_lug_r", lug, -0.15, -0.11, S, holes=[(sx, sy, 0.05)])
    # hydraulic hoses along the top flange (two lines, rear part and front leg)
    hc = [p for p in boom_centre() if 0.5 <= p[0] <= FRONT_SPLIT + 0.1]
    hh = [boom_depth(p[0]) / 2.0 + 0.008 for p in hc]
    hu, _x = _offset_line(hc, hh)
    hu2, _x = _offset_line(hc, [h + 0.035 for h in hh])
    for i, (z0, z1) in enumerate([(0.13, 0.165), (-0.165, -0.13)]):
        xy_prism(f, "hose_rear%d" % i, hu + list(reversed(hu2)), z0, z1, m["HoseMaterial"])
        y0 = front_y(FRONT_SPLIT) + boom_depth(FRONT_SPLIT) / 2.0 + 0.008
        yh = top_at(L - 0.90) + 0.008
        xy_prism(f, "hose_front%d" % i, [(FRONT_SPLIT, y0), (L - 0.90, yh), (L - 0.90, yh + 0.035), (FRONT_SPLIT, y0 + 0.035)],
                 z0, z1, m["HoseMaterial"], locks=[(XP, pHose)])
    # work light on the left side of the rear leg
    xy_prism(f, "light_bracket", [(1.00, 0.36), (1.22, 0.44), (1.22, 0.50), (1.00, 0.42)], 0.28, 0.33, m["HousingMaterial"])
    xy_prism(f, "light_housing", [(1.06, 0.40), (1.26, 0.46), (1.23, 0.60), (1.03, 0.54)], 0.33, 0.45, m["HousingMaterial"])
    xy_prism(f, "light_lens", [(1.22, 0.45), (1.26, 0.46), (1.23, 0.60), (1.19, 0.59)], 0.34, 0.44, m["LightMaterial"])
    # ANSORI branding on both sides of the front leg: nested model-text family, hosted on the side planes,
    # offset = half the boom width (follows Boom_Section_Thickness), text running along the front leg
    d = (L - KNEE[0], -KNEE[1])
    n = math.hypot(*d)
    dv = DB.XYZ(d[0] / n, d[1] / n, 0)
    # both texts cover the same stretch of the front leg (x 3.52 .. ~5.0), clear of the knee doublers
    xm, ym = 3.52, front_y(3.52) - 0.115
    TXT = 1.3125   # length of "ANSORI" at 0.21 m along the leg (ends before the 0.85 m nose clevis)
    sym = load_nested(f, brand_path)
    lvl = DB.FilteredElementCollector(f.doc).OfClass(DB.Level).FirstElement()
    neg = f.fc.NewReferencePlane(V(1, 0, 0), V(0, 0, 0), DB.XYZ.BasisY, f.front)
    neg.Name = "BoomSideNeg"
    f.doc.Regenerate()
    if neg.Normal.Z > 0:          # the far-side text must be hosted on a plane facing -Z (machine right side)
        neg.Flip()
        f.doc.Regenerate()
    log("  BoomSideNeg normal", neg.Normal)
    for key, ref, direction in (("brand_r", lvl.GetPlaneReference(), dv), ("brand_l", neg.GetReference(), dv.Negate())):
        start = V(xm, ym, 0) if key == "brand_r" else V(xm + TXT * dv.X, ym + TXT * dv.Y, 0)
        bi = f.fc.NewFamilyInstance(ref, start, direction, sym)
        f.doc.Regenerate()
        f.fm.AssociateElementParameterToFamilyParameter(bi.get_Parameter(DB.BuiltInParameter.INSTANCE_FREE_HOST_OFFSET_PARAM),
                                                        f.fm.get_Parameter("BoomHalfW"))
        assoc(f, bi, "BrandMaterial", m["BrandMaterial"])
        f.doc.Regenerate()
        log("  %s origin z = %.3f m" % (key, bi.GetTransform().Origin.Z * 0.3048))
        f.solids[key] = bi
    # tip clevis (nested fork) at Boom_Length
    fk = place_at(f, fork_path, L, 0, None, pTip)
    for a_, b_ in (("ForkMaterial", S), ("PinMaterial", m["PinMaterial"])):
        assoc(f, fk, a_, b_)
    f.solids["tip_fork"] = fk
    return f


# ====================================================================== EXA_Stick (X: boom pin T -> bucket pin B)
def stick_family(pinboss_path):
    f = nested("EXA_Stick")
    m = matlist(f, [("StickMaterial", Y_), ("PinMaterial", Pn), ("HoseMaterial", Hs)])
    S = m["StickMaterial"]
    lenp(f, "Stick_Length", STICK_L)
    lenp(f, "StickHalfW", 0.20)
    lenp(f, "StickHalfWn", formula="0 m - StickHalfW")
    lenp(f, "StickPlateZp", formula="StickHalfW + 0.01 m")
    lenp(f, "StickPlateZn", formula="0 m - StickPlateZp")
    lenp(f, "SideLinkX", formula="Stick_Length - %.2f m" % (STICK_L - STICK_A[0]))
    lenp(f, "StickHoseEnd", formula="Stick_Length - 0.75 m")
    pL = rp(f, "x", "Stick_Length")
    pA = rp(f, "x", "SideLinkX")
    pH = rp(f, "x", "StickHoseEnd")
    L = STICK_L
    body = stick_body(L)
    xy_prism(f, "stick_body", body, "StickHalfWn", "StickHalfW", S, locks=[(XP, pL)], holes=[(0, 0, 0.06)])
    # top and bottom cover plates (proud of the sides) along the straight part
    lenp(f, "CoverEnd", formula="Stick_Length - 0.25 m")
    pCov = rp(f, "x", "CoverEnd")
    ytop = lambda x: 0.30 + (0.17 - 0.30) * (x - 0.55) / (L - 0.55)
    xy_prism(f, "cover_top", [(0.55, 0.30), (L - 0.25, ytop(L - 0.25)), (L - 0.25, ytop(L - 0.25) - 0.025), (0.55, 0.275)],
             "StickPlateZn", "StickPlateZp", S, locks=[(XP, pCov)])
    xy_prism(f, "cover_bot", [(0.30, -0.29), (1.6, -0.24), (L - 0.25, -0.185), (L - 0.25, -0.16), (1.6, -0.215), (0.30, -0.265)],
             "StickPlateZn", "StickPlateZp", S, locks=[(XP, pCov)])
    # side reinforcement plates around the boom pin
    xy_prism(f, "pivot_plate_l", [(-0.30, -0.30), (0.45, -0.27), (0.50, 0.28), (-0.25, 0.33)], "StickHalfW", "StickPlateZp", S,
             holes=[(0, 0, 0.06)])
    xy_prism(f, "pivot_plate_r", [(-0.30, -0.30), (0.45, -0.27), (0.50, 0.28), (-0.25, 0.33)], "StickPlateZn", "StickHalfWn", S,
             holes=[(0, 0, 0.06)])
    # boom pin boss (sits between the boom tip fork lugs)
    zring(f, "top_boss", 0, 0, 0.21, 0.06, -0.20, 0.20, S)
    # tail lugs and the stick cylinder rod pin
    tx, ty = STICK_TAIL
    xy_prism(f, "tail_lug_l", stick_tail(), 0.11, 0.15, S, holes=[(tx, ty, 0.05)])
    xy_prism(f, "tail_lug_r", stick_tail(), -0.15, -0.11, S, holes=[(tx, ty, 0.05)])
    xy_prism(f, "tail_web", [(-0.50, -0.20), (-0.40, 0.33), (-0.52, 0.20), (-0.55, -0.08)], -0.07, 0.07, S)
    # bucket cylinder base lugs on the outer face
    qx, qy = STICK_BC
    xy_prism(f, "bc_lug_l", bc_lug(), 0.10, 0.14, S, holes=[(qx, qy, 0.05)])
    xy_prism(f, "bc_lug_r", bc_lug(), -0.14, -0.10, S, holes=[(qx, qy, 0.05)])
    # hoses along the outer (top) cover plate down to the bucket cylinder region
    for i, (z0, z1) in enumerate([(0.12, 0.15), (-0.15, -0.12)]):
        xy_prism(f, "hose%d" % i, [(0.60, ytop(0.60) + 0.003), (L - 0.75, ytop(L - 0.75) + 0.003),
                                   (L - 0.75, ytop(L - 0.75) + 0.033), (0.60, ytop(0.60) + 0.033)], z0, z1, m["HoseMaterial"],
                 locks=[(XP, pH)])
    # bucket pin boss (nested, follows Stick_Length) and the side-link pivot boss (nested, follows Stick_Length)
    b = place_at(f, pinboss_path, L, 0, None, pL)
    for a_, v in (("BossRadius", 0.19), ("PinRadius", 0.055), ("BossHalfWidth", 0.20), ("PinHalfLength", 0.275)):
        b.LookupParameter(a_).Set(M(v))
    assoc(f, b, "BossMaterial", S)
    assoc(f, b, "PinMaterial", m["PinMaterial"])
    f.solids["bucket_boss"] = b
    a = place_at(f, pinboss_path, STICK_A[0], STICK_A[1], None, pA)
    for a_, v in (("BossRadius", 0.10), ("PinRadius", 0.05), ("BossHalfWidth", 0.20), ("PinHalfLength", 0.30)):
        a.LookupParameter(a_).Set(M(v))
    assoc(f, a, "BossMaterial", S)
    assoc(f, a, "PinMaterial", m["PinMaterial"])
    f.solids["link_boss"] = a
    return f


# ====================================================================== EXA_Bucket (X: bucket pin B -> tooth line)
def bucket_family():
    f = nested("EXA_Bucket")
    m = matlist(f, [("BucketMaterial", Bk), ("ToothMaterial", Ws), ("WearMaterial", Ws), ("PinMaterial", Pn)])
    K = m["BucketMaterial"]
    lenp(f, "Bucket_Width", BUCKET_W)
    lenp(f, "Bucket_Depth", BUCKET_R)
    lenp(f, "BkHalfW", formula="Bucket_Width / 2")
    lenp(f, "BkHalfWn", formula="0 m - BkHalfW")
    lenp(f, "BkInner", formula="BkHalfW - 0.02 m")
    lenp(f, "BkInnerN", formula="0 m - BkInner")
    lenp(f, "BkLipX", formula="Bucket_Depth - 0.17 m")
    lenp(f, "BkToothBack", formula="Bucket_Depth - 0.30 m")
    R = BUCKET_R
    pLip = rp(f, "x", "BkLipX")
    pTip = rp(f, "x", "Bucket_Depth")
    pTb = rp(f, "x", "BkToothBack")
    # side plates, curved back / floor plate, top plate, cutting edge
    xy_prism(f, "side_l", bucket_side(R), "BkInner", "BkHalfW", K, locks=[(XP, pLip)])
    xy_prism(f, "side_r", bucket_side(R), "BkHalfWn", "BkInnerN", K, locks=[(XP, pLip)])
    xy_prism(f, "back_plate", bucket_back(R), "BkInnerN", "BkInner", K, locks=[(XP, pLip)])
    xy_prism(f, "top_plate", bucket_top(), "BkInnerN", "BkInner", K)
    xy_prism(f, "cutting_edge", bucket_lip(R), "BkHalfWn", "BkHalfW", m["WearMaterial"], locks=[(XP, pLip)])
    # wear strips on the back (three bands) and two reinforcement ribs at the top
    wo = _back_arc(BK_BACK_R + 0.014, 12)
    wi = _back_arc(BK_BACK_R, 12, rev=True)
    for k in range(3):
        lenp(f, "Wear%da" % k, formula="BkHalfW * %.3f - 0.035 m" % (-0.6 + 0.6 * k))
        lenp(f, "Wear%db" % k, formula="BkHalfW * %.3f + 0.035 m" % (-0.6 + 0.6 * k))
        xy_prism(f, "wear_strip%d" % k, wo[2:] + wi[:-2], "Wear%da" % k, "Wear%db" % k, m["WearMaterial"])
    # teeth with adapters: 5 across the width
    for k in range(5):
        lenp(f, "Tooth%da" % k, formula="(BkHalfW - 0.11 m) * %.3f - 0.045 m" % (-1 + 0.5 * k))
        lenp(f, "Tooth%db" % k, formula="(BkHalfW - 0.11 m) * %.3f + 0.045 m" % (-1 + 0.5 * k))
        xy_prism(f, "tooth%d" % k, tooth(R), "Tooth%da" % k, "Tooth%db" % k, m["ToothMaterial"], locks=[(XP, pTip), (XN, pTb)])
    # mounting ears: B ears outside the stick end, D ears for the H-link, with bosses
    bx, by = 0.0, 0.0
    dx, dy = BUCKET_D
    for s_, nm in ((1, "l"), (-1, "r")):
        z0, z1 = sorted([s_ * 0.205, s_ * 0.245])
        xy_prism(f, "ear_b_" + nm, ear_b(), z0, z1, K, holes=[(bx, by, 0.055)])
        zring(f, "boss_b_" + nm, bx, by, 0.13, 0.055, z0, z1, K)
        z0, z1 = sorted([s_ * 0.16, s_ * 0.195])
        xy_prism(f, "ear_d_" + nm, ear_d(), z0, z1, K, holes=[(dx, dy, 0.05)])
        zring(f, "boss_d_" + nm, dx, dy, 0.11, 0.05, z0, z1, K)
    return f


# ====================================================================== build drivers
def _build(fn, *args):
    try:
        return save_nested(fn(*args))
    except Exception as e:
        import traceback
        log("FAILED", fn.__name__, e, traceback.format_exc()[-1500:])
        for c in QUIET:
            log("REVIT:", " | ".join(c.msgs[:10]))
        _cleanup()
        raise


def build_members():
    """Stage 1: pins, fork, branding, cylinders, links, boom, stick, bucket."""
    del LOG[:]
    _build(pinboss_family)
    _build(fork_family)
    _build(brand_family)
    for n in CYLS:
        _build(cylinder_family, n, P("EXA_PinBoss"))
    _build(side_link_family)
    _build(h_link_family)
    _build(boom_family, P("EXA_Fork"), P("EXA_BrandText"))
    _build(stick_family, P("EXA_PinBoss"))
    _build(bucket_family)
    return LOG


def build_only(*names):
    """Rebuild selected stage-1 members by family-function name (used after a fix)."""
    del LOG[:]
    table = {"stick": (stick_family, (P("EXA_PinBoss"),)), "bucket": (bucket_family, ()),
             "boom": (boom_family, (P("EXA_Fork"), P("EXA_BrandText"))), "brand": (brand_family, ())}
    for n in names:
        fn, args = table[n]
        _build(fn, *args)
    return LOG


# ====================================================================== stages 2 and 3 (separate files)
for _part in ("exa_body.py", "exa_main.py"):
    _pp = os.path.join(ROOT, r"05_code\partD", _part)
    if os.path.exists(_pp):
        exec(compile(open(_pp).read(), _pp, "exec"), globals())
