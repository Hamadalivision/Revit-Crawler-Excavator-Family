# -*- coding: utf-8 -*-
"""Stage 2 of the ANSORI excavator build (exec'd by build_ansori_excavator.py inside Revit 2025):
track shoe / rollers / sprocket and idler ends / left and right tracks, cabin, upper structure with kinematic rig.
All geometry is native Revit extrusions; every nested component is a native family instance."""

TOP_Z = 2 * TRACK_R          # 0.754: top of the track (shoe grouser tips on the top run)
CHAIN_LINK_Y = (0.075, 0.135)  # |y| of the link plates
RUN_MAX = 22                 # shoe instances available per straight run (Track_Shoe_Count up to 12 + 44 = 56)
ARC_SHOES = 6                # fixed shoes around each end (sprocket / idler)
ROLLER_MAX = 11              # bottom roller instances available (Track_Roller_Count up to 11)
FRAME_Z = (0.33, 0.47)
BOT_ROLLER_Z = 0.215
CAR_ROLLER_Z = 0.559


def yprism(f, label, pts, y0, y1, mat, locks=(), holes=()):
    """Side polygon (x, z) extruded along +Y from y0 to y1 (numbers or parameter names). holes: inner loops."""
    sp = f.sketch_plane(DB.XYZ.BasisY, DB.XYZ.Zero)
    caa = DB.CurveArrArray()
    caa.Append(_loop([V(x, 0, z) for x, z in pts]))
    for h in holes:
        if h[0] == "c":
            caa.Append(f._circle(V(h[1], 0, h[2]), h[3], DB.XYZ.BasisX, DB.XYZ.BasisZ))
        else:
            caa.Append(_loop([V(x, 0, z) for x, z in h]))
    ext = f.fc.NewExtrusion(True, caa, sp, M(1.0))
    s0 = f.val(y0) if isinstance(y0, str) else float(y0)
    s1 = f.val(y1) if isinstance(y1, str) else float(y1)
    ext.get_Parameter(DB.BuiltInParameter.EXTRUSION_END_PARAM).Set(M(s1))
    ext.get_Parameter(DB.BuiltInParameter.EXTRUSION_START_PARAM).Set(M(s0))
    f._finish_solid(ext, label, mat, y0 if isinstance(y0, str) else None, y1 if isinstance(y1, str) else None)
    for n, pl in locks:
        f.lock(label, n, pl)
    return f.solids[label]


def wedge(cx, cz, r0, r1, a, h):
    """Annular sector (as a 4-point chord polygon) around (cx, cz) between radii r0 / r1, centre angle a, half angle h."""
    out = []
    for r, t in ((r0, a - h), (r1, a - h), (r1, a + h), (r0, a + h)):
        out.append((cx + r * math.cos(math.radians(t)), cz + r * math.sin(math.radians(t))))
    return out


def yband(f, name, value=None, formula=None):
    lenp(f, name, value, formula)
    return name


# ====================================================================== EXA_TrackShoe (one shoe + its link pair)
def track_shoe_family():
    """Triple-grouser shoe with its two chain links and bushing. Origin: shoe centre at ground (bottom run).
    TopRun = 1 mirrors the shoe about z = 0 (the host lifts it to the top of the track)."""
    f = nested("EXA_TrackShoe")
    m = matlist(f, [("ShoeMaterial", Tr), ("LinkMaterial", Tr), ("PinMaterial", Pn)])
    lenp(f, "ShoeWidth", SHOE_W)
    lenp(f, "Pitch", 0.19)
    yesno(f, "TopRun", 0)
    yesno(f, "BottomRun", formula="not(TopRun)")
    lenp(f, "HalfPitch", formula="Pitch / 2 - 0.004 m")
    lenp(f, "ShoeHalfW", formula="ShoeWidth / 2")
    pF, pB = rp(f, "x", "HalfPitch"), rp(f, "x", "HalfPitch", None, -1)
    pWp, pWm = rp(f, "y", "ShoeHalfW"), rp(f, "y", "ShoeHalfW", None, -1)
    for run, s, vp in (("b", 1, "BottomRun"), ("t", -1, "TopRun")):
        Z = lambda a, b: (min(s * a, s * b), max(s * a, s * b))
        parts = []
        parts.append(pbox(f, "plate_" + run, (pB, pF), (pWm, pWp), Z(0.025, 0.045), m["ShoeMaterial"]))
        for i, (x, w) in enumerate([(-0.058, 0.011), (0.0, 0.012), (0.058, 0.011)]):
            parts.append(pbox(f, "grouser%d_%s" % (i, run), (x - w, x + w), (pWm, pWp), Z(0.0, 0.025), m["ShoeMaterial"]))
        for side, (y0, y1) in (("l", CHAIN_LINK_Y), ("r", (-CHAIN_LINK_Y[1], -CHAIN_LINK_Y[0]))):
            parts.append(pbox(f, "link_%s_%s" % (side, run), (pB, pF), (y0, y1), Z(0.045, 0.13), m["LinkMaterial"]))
        z0, z1 = Z(0.066, 0.110)
        parts.append(pbox(f, "bushing_" + run, (0.028, 0.072), (-CHAIN_LINK_Y[1], CHAIN_LINK_Y[1]), (z0, z1), m["PinMaterial"]))
        for p_ in parts:
            vis(f, p_, vp)
    return f


# ====================================================================== rollers
def roller_family(name, tread, flange, hub, shaft, ztop, zbot):
    """Double-flange roller, axis Y through the origin. ztop: bracket top above the axis (to the frame),
    zbot: bracket bottom below the axis (negative)."""
    f = nested(name)
    m = matlist(f, [("RollerMaterial", Tr), ("BracketMaterial", Tr), ("ShaftMaterial", Pn)])
    a, b = CHAIN_LINK_Y
    ycyl(f, "hub", 0, 0, hub, -a, a, m["RollerMaterial"])
    ycyl(f, "tread_l", 0, 0, tread, a, b, m["RollerMaterial"])
    ycyl(f, "tread_r", 0, 0, tread, -b, -a, m["RollerMaterial"])
    ycyl(f, "flange_l", 0, 0, flange, b, b + 0.022, m["RollerMaterial"])
    ycyl(f, "flange_r", 0, 0, flange, -b - 0.022, -b, m["RollerMaterial"])
    ycyl(f, "shaft", 0, 0, shaft, -(b + 0.075), b + 0.075, m["ShaftMaterial"])
    for side, (y0, y1) in (("l", (b + 0.03, b + 0.075)), ("r", (-b - 0.075, -b - 0.03))):
        pbox(f, "bracket_" + side, (-0.065, 0.065), (y0, y1), (zbot, ztop), m["BracketMaterial"])
    return f


def track_roller_family():
    return roller_family("EXA_TrackRoller", 0.084, 0.100, 0.072, 0.030, FRAME_Z[0] - BOT_ROLLER_Z, -0.045)


def carrier_roller_family():
    return roller_family("EXA_CarrierRoller", 0.064, 0.078, 0.052, 0.024, 0.03, FRAME_Z[1] - CAR_ROLLER_Z)


# ====================================================================== track ends
def _arc_shoes(f, m, cx, a_from):
    """ARC_SHOES fixed shoes (plate, 3 grousers, links) around the end centre, from angle a_from over 180 deg."""
    cz = TRACK_R
    step = 180.0 / ARC_SHOES
    h = step / 2.0 - 1.5
    for k in range(ARC_SHOES):
        a = a_from + step * (k + 0.5)
        yprism(f, "arc_plate%d" % k, wedge(cx, cz, TRACK_R - 0.045, TRACK_R - 0.025, a, h), "ShoeHalfWn", "ShoeHalfW",
               m["ShoeMaterial"])
        for j, da in enumerate((-h * 0.62, 0.0, h * 0.62)):
            yprism(f, "arc_grouser%d_%d" % (k, j), wedge(cx, cz, TRACK_R - 0.025, TRACK_R, a + da, 1.7),
                   "ShoeHalfWn", "ShoeHalfW", m["ShoeMaterial"])
        lp = wedge(cx, cz, TRACK_R - 0.13, TRACK_R - 0.045, a, h)
        yprism(f, "arc_link_l%d" % k, lp, CHAIN_LINK_Y[0], CHAIN_LINK_Y[1], m["LinkMaterial"])
        yprism(f, "arc_link_r%d" % k, lp, -CHAIN_LINK_Y[1], -CHAIN_LINK_Y[0], m["LinkMaterial"])


def _end_common(name):
    f = nested(name)
    m = matlist(f, [("ShoeMaterial", Tr), ("LinkMaterial", Tr), ("WheelMaterial", Tr), ("HousingMaterial", Tr),
                    ("PinMaterial", Pn)])
    lenp(f, "ShoeWidth", SHOE_W)
    lenp(f, "ShoeHalfW", formula="ShoeWidth / 2")
    lenp(f, "ShoeHalfWn", formula="0 m - ShoeHalfW")
    yesno(f, "InnerSidePositive", 0)
    yesno(f, "InnerSideNegative", formula="not(InnerSidePositive)")
    return f, m


def sprocket_end_family():
    """Rear (drive) end: 10-tooth sprocket, hub, final drive / travel motor on the inner side, arc shoes.
    Origin at ground below the sprocket centre."""
    f, m = _end_common("EXA_SprocketEnd")
    cz = TRACK_R
    teeth = []
    n = 10
    for i in range(n):
        a = 360.0 / n * i
        for r, da in ((0.240, -13), (0.300, -5), (0.300, 5), (0.240, 13)):
            teeth.append((r * math.cos(math.radians(a + da)), cz + r * math.sin(math.radians(a + da))))
    yprism(f, "sprocket_teeth", teeth, -0.045, 0.045, m["WheelMaterial"])
    ycyl(f, "sprocket_disc", 0, cz, 0.20, -0.06, 0.06, m["WheelMaterial"])
    for s, vp in ((1, "InnerSidePositive"), (-1, "InnerSideNegative")):
        Y = lambda a, b: (min(s * a, s * b), max(s * a, s * b))
        parts = [ycyl(f, "hub_%d" % s, 0, cz, 0.16, *(Y(0.06, 0.24) + (m["WheelMaterial"],))),
                 ycyl(f, "final_drive_%d" % s, 0, cz, 0.27, *(Y(0.24, 0.50) + (m["HousingMaterial"],))),
                 ycyl(f, "bolt_ring_%d" % s, 0, cz, 0.285, *(Y(0.24, 0.27) + (m["HousingMaterial"],))),
                 ycyl(f, "motor_cover_%d" % s, 0, cz, 0.19, *(Y(0.50, 0.58) + (m["HousingMaterial"],))),
                 ycyl(f, "motor_port_%d" % s, 0.10, cz + 0.12, 0.03, *(Y(0.58, 0.62) + (m["PinMaterial"],)))]
        for p_ in parts:
            vis(f, p_, vp)
    _arc_shoes(f, m, 0.0, 90.0)
    return f


def idler_end_family():
    """Front idler with central flange, treads, axle and recoil yoke; arc shoes. Origin at ground below the idler centre."""
    f, m = _end_common("EXA_IdlerEnd")
    cz = TRACK_R
    ycyl(f, "idler_flange", 0, cz, 0.26, -0.05, 0.05, m["WheelMaterial"])
    ycyl(f, "idler_tread_l", 0, cz, 0.245, 0.05, 0.14, m["WheelMaterial"])
    ycyl(f, "idler_tread_r", 0, cz, 0.245, -0.14, -0.05, m["WheelMaterial"])
    ycyl(f, "idler_hub_l", 0, cz, 0.10, 0.14, 0.17, m["WheelMaterial"])
    ycyl(f, "idler_hub_r", 0, cz, 0.10, -0.17, -0.14, m["WheelMaterial"])
    ycyl(f, "idler_axle", 0, cz, 0.045, -0.215, 0.215, m["PinMaterial"])
    for side, (y0, y1) in (("l", (0.17, 0.215)), ("r", (-0.215, -0.17))):
        pbox(f, "yoke_" + side, (-0.30, 0.07), (y0, y1), (cz - 0.065, cz + 0.065), m["HousingMaterial"])
    _arc_shoes(f, m, 0.0, -90.0)
    return f


# ====================================================================== EXA_Track_Left / EXA_Track_Right
def track_family(name, inner_positive, shoe_path, roller_path, carrier_path, sprocket_path, idler_path):
    """One crawler. Origin: track centre at ground, +X towards the idler (machine front).
    inner_positive: the machine centre is on the +Y side of this track (right track)."""
    f = nested(name)
    m = matlist(f, [("TrackMaterial", Tr), ("FrameMaterial", Tr), ("RollerMaterial", Tr), ("GuardMaterial", Ch),
                    ("PinMaterial", Pn)])
    g = DB.GroupTypeId.Constraints
    lenp(f, "Track_Length", CRAWLER_LEN, group=g)
    lenp(f, "Track_Shoe_Width", SHOE_W, group=g)
    p = f.fm.AddParameter("Track_Shoe_Count", g, DB.SpecTypeId.Int.Integer, True)
    f.fm.Set(p, SHOES)
    p = f.fm.AddParameter("Track_Roller_Count", g, DB.SpecTypeId.Int.Integer, True)
    f.fm.Set(p, ROLLERS)
    lenp(f, "Track_Width", formula="Track_Shoe_Width", group=DB.GroupTypeId.Data)
    lenp(f, "Tumbler", formula="Track_Length - %.3f m" % TOP_Z, group=DB.GroupTypeId.Data)
    lenp(f, "HalfTumbler", formula="Tumbler / 2")
    for nm, fo in (("NRunB", "rounddown((Track_Shoe_Count - %d) / 2)" % (2 * ARC_SHOES)),
                   ("NRunT", "Track_Shoe_Count - %d - NRunB" % (2 * ARC_SHOES))):
        p = f.fm.AddParameter(nm, DB.GroupTypeId.Data, DB.SpecTypeId.Int.Integer, True)
        f.fm.SetFormula(p, fo)
    lenp(f, "PitchB", formula="Tumbler / NRunB", group=DB.GroupTypeId.Data)
    lenp(f, "PitchT", formula="Tumbler / NRunT", group=DB.GroupTypeId.Data)
    lenp(f, "TrackDatum", 10.0)
    lenp(f, "FrameEnd", formula="HalfTumbler - 0.30 m")
    lenp(f, "RollerSpan", formula="Tumbler - 0.90 m", group=DB.GroupTypeId.Data)
    lenp(f, "RollerPitch", formula="RollerSpan / (Track_Roller_Count - 1)", group=DB.GroupTypeId.Data)
    lenp(f, "GuardEnd", formula="RollerSpan / 2 + 0.16 m")
    f.doc.Regenerate()
    pD = rp(f, "x", "TrackDatum", None, -1)
    pFr, pFf = rp(f, "x", "FrameEnd", None, -1), rp(f, "x", "FrameEnd")
    pGr, pGf = rp(f, "x", "GuardEnd", None, -1), rp(f, "x", "GuardEnd")
    pSp, pId = rp(f, "x", "HalfTumbler", None, -1), rp(f, "x", "HalfTumbler")
    # ---------------- frame and guards
    F_ = m["FrameMaterial"]
    pbox(f, "frame_box", (pFr, pFf), (-0.22, 0.22), FRAME_Z, F_)
    for side, (y0, y1) in (("l", (0.22, 0.236)), ("r", (-0.236, -0.22))):
        pbox(f, "roller_guard_" + side, (pGr, pGf), (y0, y1), (0.14, FRAME_Z[0] + 0.04), m["GuardMaterial"])
    # frame side stiffeners (inner and outer)
    for i, x in enumerate([-0.9, -0.3, 0.3, 0.9]):
        for side, (y0, y1) in (("l", (0.236, 0.25)), ("r", (-0.25, -0.236))):
            pbox(f, "stiffener%d_%s" % (i, side), (x - 0.03, x + 0.03), (y0, y1), (0.16, FRAME_Z[0] + 0.03), m["GuardMaterial"])
    # ---------------- ends
    for key, path, pl in (("sprocket", sprocket_path, pSp), ("idler", idler_path, pId)):
        e = place_at(f, path, _c(pl, "x"), 0, None, pl)
        for a_, b_ in (("ShoeWidth", "Track_Shoe_Width"), ("ShoeMaterial", m["TrackMaterial"]),
                       ("LinkMaterial", m["TrackMaterial"]), ("WheelMaterial", m["RollerMaterial"]),
                       ("HousingMaterial", m["FrameMaterial"]), ("PinMaterial", m["PinMaterial"])):
            assoc(f, e, a_, b_)
        e.LookupParameter("InnerSidePositive").Set(1 if inner_positive else 0)
        f.solids[key] = e
    log("  %s: frame + ends" % name)
    # ---------------- shoes on the two straight runs
    for run, pitch, nrun, z, top in (("B", "PitchB", "NRunB", 0.0, 0), ("T", "PitchT", "NRunT", TOP_Z, 1)):
        for k in range(RUN_MAX):
            xn, vn = "Shoe%sx%d" % (run, k), "Shoe%sVis%d" % (run, k)
            lenp(f, xn, formula="TrackDatum - HalfTumbler + %s * %.1f" % (pitch, k + 0.5))
            yesno(f, vn, formula="%s > %d" % (nrun, k))
            pl = rp(f, "x", xn, pD, 1)
            s_ = place_at(f, shoe_path, _c(pl, "x"), 0, z, pl)
            for a_, b_ in (("ShoeWidth", "Track_Shoe_Width"), ("Pitch", pitch), ("ShoeMaterial", m["TrackMaterial"]),
                           ("LinkMaterial", m["TrackMaterial"]), ("PinMaterial", m["PinMaterial"])):
                assoc(f, s_, a_, b_)
            s_.LookupParameter("TopRun").Set(top)
            vis(f, s_, vn)
            f.solids["shoe_%s%d" % (run, k)] = s_
        log("  %s: run %s shoes" % (name, run))
    # ---------------- bottom rollers (count-driven spacing) and carrier rollers
    for k in range(ROLLER_MAX):
        xn, vn = "RollerX%d" % k, "RollerVis%d" % k
        lenp(f, xn, formula="TrackDatum - RollerSpan / 2 + RollerPitch * %d" % k)
        yesno(f, vn, formula="Track_Roller_Count > %d" % k)
        pl = rp(f, "x", xn, pD, 1)
        r_ = place_at(f, roller_path, _c(pl, "x"), 0, BOT_ROLLER_Z, pl)
        for a_, b_ in (("RollerMaterial", m["RollerMaterial"]), ("BracketMaterial", m["FrameMaterial"]),
                       ("ShaftMaterial", m["PinMaterial"])):
            assoc(f, r_, a_, b_)
        vis(f, r_, vn)
        f.solids["roller%d" % k] = r_
    for k, frac in enumerate((-0.22, 0.22)):
        xn = "CarrierX%d" % k
        lenp(f, xn, formula="TrackDatum %s Tumbler * %.2f" % ("-" if frac < 0 else "+", abs(frac)))
        pl = rp(f, "x", xn, pD, 1)
        c_ = place_at(f, carrier_path, _c(pl, "x"), 0, CAR_ROLLER_Z, pl)
        for a_, b_ in (("RollerMaterial", m["RollerMaterial"]), ("BracketMaterial", m["FrameMaterial"]),
                       ("ShaftMaterial", m["PinMaterial"])):
            assoc(f, c_, a_, b_)
        f.solids["carrier%d" % k] = c_
    log("  %s: rollers" % name)
    return f


# ====================================================================== EXA_Cabin
def _ws_x(z):
    """x of the windscreen / A-pillar outer line (cab local, front at x = 0) at height z."""
    return -0.25 * (z - 0.52)


def cabin_family():
    """Operator cab. Origin: front-bottom-centre of the cab, x <= 0 (rear wall at -Cabin_Length), +Y = machine left
    (door side). Charcoal frame with tinted glass, rubber seals, door with handle, mirror, wiper, roof lights,
    door step and grab handle, seat, consoles with joysticks, travel levers and monitor."""
    f = nested("EXA_Cabin")
    m = matlist(f, [("CabFrameMaterial", Ch), ("CabPanelMaterial", Ch), ("GlassMaterial", Gl), ("SealMaterial", Sl),
                    ("SeatMaterial", Se), ("HandleMaterial", Hr), ("LightMaterial", Ln), ("AmberMaterial", Am),
                    ("MirrorMaterial", Mi), ("LeverMaterial", Ch), ("KnobMaterial", Hs), ("StepMaterial", As)])
    Fr, Pa, G, Sl_ = m["CabFrameMaterial"], m["CabPanelMaterial"], m["GlassMaterial"], m["SealMaterial"]
    g = DB.GroupTypeId.Constraints
    lenp(f, "Cabin_Width", CAB_W, group=g)
    lenp(f, "Cabin_Length", CAB_L, group=g)
    for nm, fo in (("CabHalfW", "Cabin_Width / 2"), ("CabHalfWn", "0 m - CabHalfW"),
                   ("CabPillarIn", "CabHalfW - 0.06 m"), ("CabPillarInN", "0 m - CabPillarIn"),
                   ("CabSkinIn", "CabHalfW - 0.035 m"), ("CabSkinInN", "0 m - CabSkinIn"),
                   ("CabGlassOut", "CabHalfW - 0.013 m"), ("CabGlassOutN", "0 m - CabGlassOut"),
                   ("CabGlassIn", "CabHalfW - 0.025 m"), ("CabGlassInN", "0 m - CabGlassIn"),
                   ("CabSealOut", "CabHalfW + 0.006 m"), ("CabSealOutN", "0 m - CabSealOut"),
                   ("CabWsGlass", "CabHalfW - 0.07 m"), ("CabWsGlassN", "0 m - CabWsGlass"),
                   ("CabHandleOut", "CabHalfW + 0.04 m"), ("CabMirrorArm", "CabHalfW + 0.22 m"),
                   ("CabMirrorIn", "CabHalfW + 0.18 m"), ("CabMirrorOut", "CabHalfW + 0.30 m"),
                   ("CabStepIn", "CabHalfW + 0.035 m"), ("CabStepOut", "CabHalfW + 0.21 m"),
                   ("CabRearIn", "Cabin_Length - 0.05 m"), ("CabRearPost", "Cabin_Length - 0.06 m"),
                   ("CabRearGlass", "Cabin_Length - 0.02 m"), ("CabRearGlassIn", "Cabin_Length - 0.032 m")):
        lenp(f, nm, formula=fo)
    pR = rp(f, "x", "Cabin_Length", None, -1)
    pRi = rp(f, "x", "CabRearIn", None, -1)
    pRp = rp(f, "x", "CabRearPost", None, -1)
    pRg0, pRg1 = rp(f, "x", "CabRearGlass", None, -1), rp(f, "x", "CabRearGlassIn", None, -1)
    pL, pRt = rp(f, "y", "CabHalfW"), rp(f, "y", "CabHalfW", None, -1)
    pLh, pLma, pLmi, pLmo = (rp(f, "y", "CabHandleOut"), rp(f, "y", "CabMirrorArm"), rp(f, "y", "CabMirrorIn"),
                             rp(f, "y", "CabMirrorOut"))
    pLs0, pLs1 = rp(f, "y", "CabStepIn"), rp(f, "y", "CabStepOut")
    pPl, pPr = rp(f, "y", "CabPillarIn"), rp(f, "y", "CabPillarIn", None, -1)
    L = CAB_L
    xr = -L
    # windscreen geometry: outer line from (0, 0.52) to (-0.24, 1.48); inward normal (-0.970, -0.243)
    nx, nz = -0.9701, -0.2425

    def off(z, d):
        return (_ws_x(z) + nx * d, z + nz * d)
    # ---------------- structure
    pbox(f, "floor", (pR, 0.0), (pRt, pL), (0.0, 0.06), Fr)
    yprism(f, "front_lower_panel", [(-0.08, 0.06), (0.0, 0.06), (0.0, 0.52), (-0.08, 0.52)], "CabHalfWn", "CabHalfW", Pa)
    pill = [(0.0, 0.52), (_ws_x(1.48), 1.48), off(1.48, 0.065), off(0.52, 0.065)]
    yprism(f, "a_pillar_l", pill, "CabPillarIn", "CabHalfW", Fr)
    yprism(f, "a_pillar_r", pill, "CabHalfWn", "CabPillarInN", Fr)
    yprism(f, "ws_bottom_rail", [(0.0, 0.52), off(0.52, 0.07), (off(0.52, 0.07)[0], 0.60), (_ws_x(0.60), 0.60)],
           "CabHalfWn", "CabHalfW", Fr)
    yprism(f, "ws_glass", [off(0.60, 0.02), off(1.42, 0.02), off(1.42, 0.032), off(0.60, 0.032)], "CabWsGlassN", "CabWsGlass", G)
    yprism(f, "roof", [(xr, 1.48), (_ws_x(1.48) + 0.02, 1.48), (_ws_x(1.48) + 0.05, 1.53), (_ws_x(1.48) + 0.02, 1.60),
                       (xr + 0.03, 1.60), (xr, 1.57)], "CabHalfWn", "CabHalfW", Fr, [(XN, pR)])
    yprism(f, "roof_header", [(xr, 1.40), (_ws_x(1.40), 1.40), (_ws_x(1.48), 1.48), (xr, 1.48)], "CabHalfWn", "CabHalfW", Fr,
           [(XN, pR)])
    # rear wall: lower panel, posts, glass, header
    pbox(f, "rear_lower", (pR, pRi), (pRt, pL), (0.06, 0.85), Pa)
    pbox(f, "rear_post_l", (pR, pRp), (pPl, pL), (0.85, 1.40), Fr)
    pbox(f, "rear_post_r", (pR, pRp), (pRt, pPr), (0.85, 1.40), Fr)
    pbox(f, "rear_glass", (pRg0, pRg1), (pPr, pPl), (0.85, 1.40), G)
    # side belt rails and roof side rails (both sides)
    for side, ys in (("l", ("CabSkinIn", "CabHalfW")), ("r", ("CabHalfWn", "CabSkinInN"))):
        yprism(f, "belt_rail_" + side, [(xr, 0.56), (off(0.56, 0.07)[0], 0.56), (off(0.62, 0.07)[0], 0.62), (xr, 0.62)],
               ys[0], ys[1], Fr, [(XN, pR)])
        yprism(f, "roof_rail_" + side, [(xr, 1.40), (_ws_x(1.40) - 0.05, 1.40), (_ws_x(1.40) - 0.05, 1.42), (xr, 1.42)],
               ys[0], ys[1], Fr, [(XN, pR)])
    # B-pillars (both sides) at the rear of the door
    for side, ys in (("l", ("CabPillarIn", "CabHalfW")), ("r", ("CabHalfWn", "CabPillarInN"))):
        yprism(f, "b_pillar_" + side, [(-1.02, 0.06), (-0.96, 0.06), (-0.96, 1.40), (-1.02, 1.40)], ys[0], ys[1], Fr)
    # right side: lower panel full length, front and rear windows with frames
    yprism(f, "side_lower_r", [(xr, 0.06), (-0.08, 0.06), (-0.08, 0.52), (off(0.56, 0.07)[0], 0.56), (xr, 0.56)],
           "CabHalfWn", "CabSkinInN", Pa, [(XN, pR)])
    win_f = [(-0.96, 0.62), (off(0.62, 0.065)[0], 0.62), (off(1.40, 0.065)[0], 1.40), (-0.96, 1.40)]
    win_r = [(xr + 0.06, 0.62), (-1.02, 0.62), (-1.02, 1.40), (xr + 0.06, 1.40)]
    yprism(f, "side_glass_rf", win_f, "CabGlassOutN", "CabGlassInN", G)
    yprism(f, "side_glass_rr", win_r, "CabGlassOutN", "CabGlassInN", G, [(XN, pRp)])
    # left side: rear lower panel and rear window behind the door
    yprism(f, "side_lower_l", [(xr, 0.06), (-1.02, 0.06), (-1.02, 0.56), (xr, 0.56)], "CabSkinIn", "CabHalfW", Pa, [(XN, pR)])
    yprism(f, "side_glass_lr", win_r, "CabGlassIn", "CabGlassOut", G, [(XN, pRp)])
    # door (left): frame with a glass opening, glass, rubber seal, handle
    door = [(-0.955, 0.065), (-0.10, 0.065), (-0.10, 0.52), (off(0.56, 0.075)[0], 0.56), (off(1.395, 0.075)[0], 1.395),
            (-0.955, 1.395)]
    door_open = [(-0.90, 0.64), (off(0.64, 0.12)[0], 0.64), (off(1.34, 0.12)[0], 1.34), (-0.90, 1.34)]
    yprism(f, "door", door, "CabSkinIn", "CabHalfW", Pa, holes=[door_open])
    yprism(f, "door_glass", door_open, "CabGlassIn", "CabGlassOut", G)
    seal_o = [(-0.915, 0.625), (off(0.625, 0.105)[0], 0.625), (off(1.355, 0.105)[0], 1.355), (-0.915, 1.355)]
    yprism(f, "door_seal", seal_o, "CabHalfW", "CabSealOut", Sl_, holes=[door_open])
    pbox(f, "door_handle_base", (-0.952, -0.922), (pL, rp(f, "y", "CabSealOut")), (0.70, 0.92), Sl_)
    pbox(f, "door_handle", (-0.948, -0.926), (rp(f, "y", "CabSealOut"), pLh), (0.72, 0.90), m["HandleMaterial"])
    # windscreen seal strips (top and bottom of the glass)
    yprism(f, "ws_seal_bottom", [off(0.60, 0.0), off(0.64, 0.0), off(0.64, 0.02), off(0.60, 0.02)], "CabWsGlassN",
           "CabWsGlass", Sl_)
    yprism(f, "ws_seal_top", [off(1.38, 0.0), off(1.42, 0.0), off(1.42, 0.02), off(1.38, 0.02)], "CabWsGlassN",
           "CabWsGlass", Sl_)
    # wiper: pivot boss on the bottom rail and an arm lying on the glass
    yprism(f, "wiper_arm", [off(0.66, 0.006), off(1.30, 0.006), off(1.30, 0.018), off(0.66, 0.018)], -0.245, -0.225,
           m["LeverMaterial"])
    yprism(f, "wiper_blade", [off(0.72, 0.004), off(1.32, 0.004), off(1.32, 0.019), off(0.72, 0.019)], -0.262, -0.248,
           m["KnobMaterial"])
    xcyl(f, "wiper_pivot", -0.235, 0.62, 0.022, _ws_x(0.62) - 0.03, _ws_x(0.62) + 0.012, m["LeverMaterial"])
    # roof work lights (front) and amber beacon
    for i, y in enumerate([0.20, -0.34]):
        pbox(f, "roof_light%d" % i, (-0.46, -0.32), (y, y + 0.14), (1.60, 1.69), Fr)
        pbox(f, "roof_lens%d" % i, (-0.32, -0.31), (y + 0.015, y + 0.125), (1.61, 1.68), m["LightMaterial"])
    zring(f, "beacon_base", -1.20, -0.25, 0.07, None, 1.60, 1.63, Fr)
    zring(f, "beacon", -1.20, -0.25, 0.055, None, 1.63, 1.72, m["AmberMaterial"])
    # mirror on the left A-pillar
    pbox(f, "mirror_arm", (-0.20, -0.17), (pL, pLma), (1.08, 1.11), Fr)
    pbox(f, "mirror_head", (-0.23, -0.19), (pLmi, pLmo), (0.94, 1.20), Fr)
    pbox(f, "mirror_glass", (-0.236, -0.23), (pLmi, pLmo), (0.955, 1.185), m["MirrorMaterial"])
    # door step (below the cab floor) and grab handle on the B-pillar
    pbox(f, "step_plate", (-0.88, -0.42), (pLs0, pLs1), (-0.40, -0.375), m["StepMaterial"])
    for i, x in enumerate([-0.88, -0.44]):
        pbox(f, "step_hanger%d" % i, (x, x + 0.02), (pLs0, pLs1), (-0.375, -0.02), m["HandleMaterial"])
    pbox(f, "grab_handle", (-1.005, -0.975), (rp(f, "y", "CabSealOut"), pLh), (0.30, 1.30), m["HandleMaterial"])
    # ---------------- interior
    S_ = m["SeatMaterial"]
    pbox(f, "seat_pedestal", (-1.12, -0.90), (-0.16, 0.16), (0.06, 0.36), Fr)
    pbox(f, "seat_cushion", (-1.24, -0.78), (-0.25, 0.25), (0.36, 0.48), S_)
    yprism(f, "seat_back", [(-1.30, 0.48), (-1.18, 0.48), (-1.08, 1.08), (-1.20, 1.10)], -0.24, 0.24, S_)
    yprism(f, "headrest", [(-1.21, 1.12), (-1.09, 1.10), (-1.06, 1.26), (-1.18, 1.28)], -0.13, 0.13, S_)
    for s, nm in ((1, "l"), (-1, "r")):
        y0, y1 = (0.27, 0.42) if s > 0 else (-0.42, -0.27)
        pbox(f, "console_" + nm, (-1.24, -0.74), (y0, y1), (0.06, 0.62), Fr)
        zring(f, "joystick_" + nm, -0.84, s * 0.345, 0.013, None, 0.62, 0.80, m["LeverMaterial"])
        zring(f, "joystick_grip_" + nm, -0.84, s * 0.345, 0.028, None, 0.80, 0.90, m["KnobMaterial"])
        zring(f, "travel_lever_" + nm, -0.36, s * 0.08, 0.012, None, 0.20, 0.86, m["LeverMaterial"])
        zring(f, "travel_grip_" + nm, -0.36, s * 0.08, 0.022, None, 0.86, 0.93, m["KnobMaterial"])
        pbox(f, "pedal_" + nm, (-0.24, -0.12), (0.03, 0.16) if s > 0 else (-0.16, -0.03), (0.06, 0.09),
             m["StepMaterial"])
    pbox(f, "lever_base", (-0.44, -0.28), (-0.15, 0.15), (0.09, 0.20), Fr)
    zring(f, "monitor_post", -0.27, -0.31, 0.018, None, 0.62, 0.88, Fr)
    pbox(f, "monitor", (-0.30, -0.235), (-0.42, -0.20), (0.86, 1.04), Fr)
    pbox(f, "monitor_screen", (-0.235, -0.228), (-0.40, -0.22), (0.88, 1.02), G)
    return f


# ====================================================================== kinematic formulas (shared with the host)
def _t(v, expr):
    """' + 0.680 m * expr' / ' - 0.680 m * expr' (v in metres)."""
    return " %s %.3f m * %s" % ("-" if v < 0 else "+", abs(v), expr)


def _rot(base_x, base_z, px, py, a):
    """Revit formulas for base + rot((px, py), a); px / py numbers (m)."""
    fx = base_x + _t(px, "cos(%s)" % a) + _t(-py, "sin(%s)" % a)
    fz = base_z + _t(px, "sin(%s)" % a) + _t(py, "cos(%s)" % a)
    return fx, fz


def rig_formulas():
    """(name, formula, kind) for every joint of the front attachment; kind 'a' = angle, 'l' = length.
    Same mathematics as exa_design.pose()."""
    fx, fz = FOOT
    c0x, c0z = CYL0
    F = []
    F.append(("ArmAbs", "BoomAng - StickAng", "a"))
    F.append(("BkAbs", "ArmAbs - BucketAng", "a"))
    F.append(("KTx", "%.3f m + Boom_Length * cos(BoomAng)" % fx, "l"))
    F.append(("KTz", "%.3f m + Boom_Length * sin(BoomAng)" % fz, "l"))
    F.append(("KBx", "KTx + Stick_Length * cos(ArmAbs)", "l"))
    F.append(("KBz", "KTz + Stick_Length * sin(ArmAbs)", "l"))
    F.append(("KTipx", "KBx + Bucket_Depth * cos(BkAbs)", "l"))
    F.append(("KTipz", "KBz + Bucket_Depth * sin(BkAbs)", "l"))
    for nm, (px, py) in (("KEb", BOOM_EYE), ("KSb", BOOM_SC)):
        x, z = _rot("%.3f m" % fx, "%.3f m" % fz, px, py, "BoomAng")
        F.append((nm + "x", x, "l"))
        F.append((nm + "z", z, "l"))
    for nm, (px, py) in (("KSt", STICK_TAIL), ("KQb", STICK_BC)):
        x, z = _rot("KTx", "KTz", px, py, "ArmAbs")
        F.append((nm + "x", x, "l"))
        F.append((nm + "z", z, "l"))
    ao = STICK_L - STICK_A[0]
    F.append(("KAx", "KTx + (Stick_Length - %.3f m) * cos(ArmAbs)%s" % (ao, _t(-STICK_A[1], "sin(ArmAbs)")), "l"))
    F.append(("KAz", "KTz + (Stick_Length - %.3f m) * sin(ArmAbs)%s" % (ao, _t(STICK_A[1], "cos(ArmAbs)")), "l"))
    x, z = _rot("KBx", "KBz", BUCKET_D[0], BUCKET_D[1], "BkAbs")
    F.append(("KDx", x, "l"))
    F.append(("KDz", z, "l"))
    F.append(("KADx", "KDx - KAx", "l"))
    F.append(("KADz", "KDz - KAz", "l"))
    F.append(("KADd", "sqrt(KADx * KADx + KADz * KADz)", "l"))
    F.append(("KCa", "(%.3f m * %.3f m - %.3f m * %.3f m + KADd * KADd) / (2 * KADd)" % (L_SIDE, L_SIDE, L_HLINK, L_HLINK), "l"))
    F.append(("KCh", "sqrt(abs(%.3f m * %.3f m - KCa * KCa))" % (L_SIDE, L_SIDE), "l"))
    F.append(("KCx", "KAx + KCa * KADx / KADd - KCh * KADz / KADd", "l"))
    F.append(("KCz", "KAz + KCa * KADz / KADd + KCh * KADx / KADd", "l"))
    F.append(("BoomCylL", "sqrt((KEbx - %.3f m) * (KEbx - %.3f m) + (KEbz - %.3f m) * (KEbz - %.3f m))" % (c0x, c0x, c0z, c0z), "l"))
    F.append(("StickCylL", "sqrt((KStx - KSbx) * (KStx - KSbx) + (KStz - KSbz) * (KStz - KSbz))", "l"))
    F.append(("BucketCylL", "sqrt((KCx - KQbx) * (KCx - KQbx) + (KCz - KQbz) * (KCz - KQbz))", "l"))
    return F


def add_rig_formulas(f, group=None):
    for nm, fo, kind in rig_formulas():
        if kind == "a":
            angle(f, nm, formula=fo, group=group or DB.GroupTypeId.Data)
        else:
            lenp(f, nm, formula=fo, group=group or DB.GroupTypeId.Data)


RIG_JOINTS = ["KT", "KB", "KTip", "KEb", "KSb", "KSt", "KQb", "KA", "KD", "KC"]
RIG_DATUM = 14.0


# ====================================================================== EXA_UpperStructure
def _cw_outline(R, hw, cw_in):
    ys = [hw, 1.15, 0.85, 0.55, 0.25, -0.25, -0.55, -0.85, -1.15, -hw]
    pts = [(-cw_in, hw)]
    for y in ys:
        pts.append((-math.sqrt(R * R - y * y), y))
    pts.append((-cw_in, -hw))
    return pts


def upper_family(paths):
    """Revolving superstructure. Origin: slew centre at ground level, +X = boom direction, +Y = cab (left) side, Z up.
    Hosts the cab and the front attachment rig (reference lines pinned to formula-driven joint planes)."""
    f = nested("EXA_UpperStructure")
    m = matlist(f, [("BodyMaterial", Y_), ("FrameMaterial", Ch), ("CounterweightMaterial", Y_),
                    ("CounterweightBandMaterial", Ch), ("GrilleMaterial", Gr), ("HandrailMaterial", Hr),
                    ("AntislipMaterial", As), ("LightMaterial", Ln), ("AmberMaterial", Am), ("MirrorMaterial", Mi),
                    ("BoomStickMaterial", Y_), ("CylinderMaterial", Cs), ("RodMaterial", Cr), ("HoseMaterial", Hs),
                    ("PinMaterial", Pn), ("BucketMaterial", Bk), ("ToothMaterial", Ws), ("BrandMaterial", Br),
                    ("CabFrameMaterial", Ch), ("GlassMaterial", Gl), ("SealMaterial", Sl), ("SeatMaterial", Se)])
    Bd, Fr, Hr_, Gr_, As_ = m["BodyMaterial"], m["FrameMaterial"], m["HandrailMaterial"], m["GrilleMaterial"], m["AntislipMaterial"]
    g = DB.GroupTypeId.Constraints
    for nm, v in (("Upper_Chassis_Width", UPPER_W), ("Upper_Chassis_Length", TAIL_R + 1.60), ("TailSwingRadius", TAIL_R),
                  ("Counterweight_Length", 0.85), ("Cabin_Width", CAB_W), ("Cabin_Length", CAB_L),
                  ("Boom_Length", BOOM_L), ("Stick_Length", STICK_L), ("Bucket_Width", BUCKET_W),
                  ("Bucket_Depth", BUCKET_R), ("Boom_Section_Thickness", 0.56), ("Hydraulic_Rod_Diameter", 0.09)):
        lenp(f, nm, v, group=g)
    angle(f, "BoomAng", 38.0)
    angle(f, "StickAng", 125.0)
    angle(f, "BucketAng", 95.0)
    for nm, fo in (("UpperHalfW", "Upper_Chassis_Width / 2"), ("UpperHalfWi", "UpperHalfW - 0.06 m"),
                   ("UpperHalfWo", "UpperHalfW + 0.004 m"), ("UpperHalfWo2", "UpperHalfW + 0.012 m"),
                   ("UpperFrontX", "Upper_Chassis_Length - TailSwingRadius"), ("UpperFrontStep", "UpperFrontX + 0.20 m"),
                   ("UpperFrontLight", "UpperFrontX + 0.05 m"), ("UpperFrontLens", "UpperFrontX + 0.056 m"),
                   ("UpperFrontIn", "UpperFrontX - 0.05 m"),
                   ("CwInnerX", "TailSwingRadius - Counterweight_Length"),
                   ("CwFlatX", "sqrt(TailSwingRadius * TailSwingRadius - 0.25 m * 0.25 m)"),
                   ("CwFlatOut", "CwFlatX + 0.012 m"),
                   ("EngFront", "Cabin_Length - 1.40 m"), ("CabFrontX", None), ("CabCentreY", "UpperHalfW - 0.03 m - Cabin_Width / 2"),
                   ("RodRadius", "Hydraulic_Rod_Diameter / 2")):
        if fo is None:
            lenp(f, nm, CAB_FRONT)
        else:
            lenp(f, nm, formula=fo)
    pWl, pWr = rp(f, "y", "UpperHalfW"), rp(f, "y", "UpperHalfW", None, -1)
    pWli, pWri = rp(f, "y", "UpperHalfWi"), rp(f, "y", "UpperHalfWi", None, -1)
    pWlo, pWro = rp(f, "y", "UpperHalfWo"), rp(f, "y", "UpperHalfWo", None, -1)
    pWlo2, pWro2 = rp(f, "y", "UpperHalfWo2"), rp(f, "y", "UpperHalfWo2", None, -1)
    pFront, pFstep, pFl, pFlens = (rp(f, "x", "UpperFrontX"), rp(f, "x", "UpperFrontStep"), rp(f, "x", "UpperFrontLight"),
                                   rp(f, "x", "UpperFrontLens"))
    pCwIn, pFlat, pFlatO = rp(f, "x", "CwInnerX", None, -1), rp(f, "x", "CwFlatX", None, -1), rp(f, "x", "CwFlatOut", None, -1)
    pEngF = rp(f, "x", "EngFront", None, -1)
    log("  upper: parameters and planes")
    # ---------------- revolving frame and deck
    pbox(f, "frame_main", (-1.90, 0.85), (-0.60, 0.60), (1.06, 1.30), Fr)
    pbox(f, "deck_rear", (pCwIn, 0.60), (pWr, pWl), (1.30, 1.40), Fr)
    # boom well: the deck stops at x 0.60 between the foot brackets so the lowered boom clears it
    pbox(f, "deck_mid_l", (0.60, 0.90), (BOOM_Y + 0.36, pWl), (1.30, 1.40), Fr)
    pbox(f, "deck_mid_r", (0.60, 0.90), (pWr, BOOM_Y - 0.36), (1.30, 1.40), Fr)
    pbox(f, "deck_front_l", (0.90, pFront), (0.33, pWl), (1.30, 1.40), Fr)
    pbox(f, "deck_front_r", (0.90, pFront), (pWr, -0.74), (1.30, 1.40), Fr)
    # ---------------- counterweight: faceted plan on the tail swing circle, charcoal lower band
    R, hw, ci = TAIL_R, UPPER_W / 2.0, TAIL_R - 0.85
    cw = _cw_outline(R, hw, ci)
    for lab, z0, z1, mat in (("counterweight_band", 1.06, 1.22, m["CounterweightBandMaterial"]),
                             ("counterweight", 1.22, 2.40, m["CounterweightMaterial"])):
        poly_z(f, lab, cw, z0, z1, mat)
        for n_, pl in ((XP, pCwIn), (XN, pFlat), (DB.XYZ.BasisY, pWl), (DB.XYZ.BasisY.Negate(), pWr)):
            f.lock(lab, n_, pl)
    for i, (y0, y1) in enumerate([(0.08, 0.22), (-0.22, -0.08)]):
        pbox(f, "rear_light%d" % i, (pFlatO, pFlat), (y0, y1), (2.05, 2.15), m["AmberMaterial"])
    # ---------------- engine compartment, hood, doors, louvres, exhaust
    pbox(f, "engine_house", (pCwIn, pEngF), (pWr, pWl), (1.40, 2.30), Bd)
    pbox(f, "engine_hood", (pCwIn, pEngF), (pWri, pWli), (2.30, 2.44), Bd)
    for i, x in enumerate([-1.95, -1.20]):
        for side, ys in (("l", (pWl, pWlo)), ("r", (pWro, pWr))):
            pbox(f, "door_seam%d_%s" % (i, side), (x, x + 0.012), ys, (1.45, 2.27), Fr)
    for side, ys in (("l", (pWl, pWlo)), ("r", (pWro, pWr))):
        pbox(f, "door_seam_h_" + side, (-1.95, -0.45), ys, (1.45, 1.462), Fr)
        for j in range(6):
            z = 1.78 + 0.06 * j
            pbox(f, "louvre%d_%s" % (j, side), (-1.85, -1.32), (pWl, pWlo2) if side == "l" else (pWro2, pWr), (z, z + 0.03), Gr_)
        pbox(f, "door_handle_" + side, (-1.27, -1.23), (pWl, pWlo2) if side == "l" else (pWro2, pWr), (1.95, 1.99), Hr_)
    for j in range(8):
        x = -1.92 + 0.085 * j
        pbox(f, "hood_grille%d" % j, (x, x + 0.045), (-0.90, 0.20), (2.44, 2.455), Gr_)
    zring(f, "exhaust", -1.05, -0.70, 0.065, 0.05, 2.44, 2.90, Hr_)
    zring(f, "exhaust_cap", -1.05, -0.70, 0.08, 0.065, 2.90, 2.94, Fr)
    pbox(f, "air_cleaner", (-0.85, -0.55), (0.55, 0.95), (2.44, 2.60), Bd)
    # ---------------- right front: tool box, fuel tank, hydraulic tank, valve cover, platform, step, light
    pbox(f, "tool_box", (0.55, pFront), (pWr, -0.80), (1.40, 1.95), Bd)
    pbox(f, "fuel_tank", (-0.40, 0.55), (pWr, -0.80), (1.40, 2.30), Bd)
    pbox(f, "hydraulic_tank", (-0.40, 0.05), (-0.80, -0.50), (1.40, 2.20), Bd)
    pbox(f, "valve_cover", (-0.35, 0.05), (-0.50, 0.33), (1.40, 1.80), Bd)
    pbox(f, "tank_seam", (0.545, 0.557), (pWro, pWr), (1.42, 1.93), Fr)
    pbox(f, "toolbox_handle", (1.05, 1.11), (pWro2, pWr), (1.78, 1.82), Hr_)
    zring(f, "fuel_cap", 0.10, -1.10, 0.06, None, 2.30, 2.35, Fr)
    pbox(f, "antislip_toolbox", (0.60, rp(f, "x", "UpperFrontIn")), (-1.32, -0.85), (1.95, 1.958), As_)
    pbox(f, "antislip_tank", (-0.35, 0.50), (-1.32, -0.85), (2.30, 2.308), As_)
    pbox(f, "front_step", (pFront, pFstep), (-1.25, -0.95), (1.55, 1.58), As_)
    for i, y in enumerate([-1.25, -0.97]):
        pbox(f, "front_step_bracket%d" % i, (pFront, pFstep), (y, y + 0.02), (1.48, 1.55), Fr)
    pbox(f, "work_light", (pFront, pFl), (-1.12, -0.97), (1.75, 1.88), Fr)
    pbox(f, "work_light_lens", (pFl, pFlens), (-1.11, -0.98), (1.76, 1.87), m["LightMaterial"])
    # ---------------- handrails on the right-hand top (to 3.21 m) and right mirror
    for i, (x, zb) in enumerate([(0.85, 1.958), (-0.30, 2.308), (-1.45, 2.44), (-2.00, 2.30)]):
        pbox(f, "rail_post%d" % i, (x, x + 0.035), (-1.33, -1.295), (zb, RAIL_H), Hr_)
    pbox(f, "rail_top", (-2.00, 0.885), (-1.33, -1.295), (RAIL_H - 0.035, RAIL_H + 0.0), Hr_)
    pbox(f, "rail_mid", (-1.965, 0.85), (-1.33, -1.295), (2.74, 2.77), Hr_)
    pbox(f, "mirror_arm_r", (0.855, 0.88), (-1.60, -1.33), (2.98, 3.005), Hr_)
    pbox(f, "mirror_head_r", (0.83, 0.87), (-1.72, -1.58), (2.85, 3.10), Fr)
    pbox(f, "mirror_glass_r", (0.824, 0.83), (-1.71, -1.59), (2.86, 3.09), m["MirrorMaterial"])
    # ---------------- boom foot brackets and boom cylinder base lugs
    fx, fz = FOOT
    br = [(0.08, 1.40), (1.02, 1.40), (0.80, 1.62)] + arc(fx, fz, 0.23, -30, 200, 14) + [(0.10, 1.47)]
    for side, (y0, y1) in (("l", (BOOM_Y + 0.37, BOOM_Y + 0.45)), ("r", (BOOM_Y - 0.45, BOOM_Y - 0.37))):
        yprism(f, "foot_bracket_" + side, br, y0, y1, Bd, holes=[("c", fx, fz, 0.06)])
    c0x, c0z = CYL0
    lug = [(0.84, 1.16), (0.84, 1.02)] + arc(c0x, c0z, 0.115, -135, 135, 14)
    for k, yc in enumerate((BOOM_Y + 0.42, BOOM_Y - 0.42)):
        for side, (y0, y1) in (("a", (yc + 0.06, yc + 0.10)), ("b", (yc - 0.10, yc - 0.06))):
            yprism(f, "c0_lug%d%s" % (k, side), lug, y0, y1, Fr, holes=[("c", c0x, c0z, 0.05)])
    log("  upper: body done")
    # ---------------- cab
    pCabF, pCabY = rp(f, "x", "CabFrontX"), rp(f, "y", "CabCentreY")
    cab = place_at(f, paths["cab"], CAB_FRONT, f.val("CabCentreY"), DECK_Z, pCabF, pCabY)
    for a_, b_ in (("Cabin_Width", "Cabin_Width"), ("Cabin_Length", "Cabin_Length"),
                   ("CabFrameMaterial", m["CabFrameMaterial"]), ("CabPanelMaterial", m["CabFrameMaterial"]),
                   ("GlassMaterial", m["GlassMaterial"]), ("SealMaterial", m["SealMaterial"]),
                   ("SeatMaterial", m["SeatMaterial"]), ("HandleMaterial", Hr_), ("LightMaterial", m["LightMaterial"]),
                   ("AmberMaterial", m["AmberMaterial"]), ("MirrorMaterial", m["MirrorMaterial"]),
                   ("StepMaterial", As_)):
        assoc(f, cab, a_, b_)
    f.solids["cab"] = cab
    log("  upper: cab placed")
    # ---------------- front attachment rig
    add_rig_formulas(f)
    lenp(f, "RigDatum", RIG_DATUM)
    lenp(f, "FootX", fx)
    lenp(f, "FootZ", fz)
    lenp(f, "C0X", c0x)
    lenp(f, "C0Z", c0z)
    pDX, pDZ = rp(f, "x", "RigDatum", None, -1), rp(f, "z", "RigDatum", None, -1)
    J = {"F": (rp(f, "x", "FootX"), rp(f, "z", "FootZ")), "C0": (rp(f, "x", "C0X"), rp(f, "z", "C0Z"))}
    for jn in RIG_JOINTS:
        lenp(f, "J%sx" % jn, formula="RigDatum + %sx" % jn)
        lenp(f, "J%sz" % jn, formula="RigDatum + %sz" % jn)
        J[jn] = (rp(f, "x", "J%sx" % jn, pDX, 1), rp(f, "z", "J%sz" % jn, pDZ, 1))
    log("  upper: rig planes")

    def member(key, j0, j1, y, path, assocs, sets=()):
        (x0, z0), (x1, z1) = J[j0], J[j1]
        P0 = V(_c(x0, "x"), y, _c(z0, "z"))
        P1 = V(_c(x1, "x"), y, _c(z1, "z"))
        ln = ref_line(f, P0, P1, DB.XYZ.BasisY.Negate())
        pin(f, f.front, x0.GetReference(), ln, 0)
        pin(f, f.front, z0.GetReference(), ln, 0)
        pin(f, f.front, x1.GetReference(), ln, 1)
        pin(f, f.front, z1.GetReference(), ln, 1)
        f.doc.Regenerate()
        sym = load_nested(f, path)
        inst = f.fc.NewFamilyInstance(sref(f, ln.UniqueId, 2), P0, ln.GeometryCurve.Direction, sym)
        f.doc.Regenerate()
        for a_, b_ in assocs:
            assoc(f, inst, a_, b_)
        f.solids[key] = inst
        f.solids[key + "_line"] = ln
        log("  upper: placed", key)
        return inst

    BS, Pn_, Hs_ = m["BoomStickMaterial"], m["PinMaterial"], m["HoseMaterial"]
    cyl_as = lambda L_: [("CylinderLength", L_), ("RodRadius", "RodRadius"), ("BarrelMaterial", m["CylinderMaterial"]),
                         ("RodMaterial", m["RodMaterial"]), ("HoseMaterial", Hs_), ("PinMaterial", Pn_)]
    member("boom", "F", "KT", BOOM_Y, paths["boom"],
           [("Boom_Length", "Boom_Length"), ("Boom_Section_Thickness", "Boom_Section_Thickness"), ("BoomMaterial", BS),
            ("PlateMaterial", BS), ("PinMaterial", Pn_), ("HoseMaterial", Hs_), ("BrandMaterial", m["BrandMaterial"])])
    member("boom_cylinder_l", "C0", "KEb", BOOM_Y + 0.42, paths["boom_cyl"], cyl_as("BoomCylL"))
    member("boom_cylinder_r", "C0", "KEb", BOOM_Y - 0.42, paths["boom_cyl"], cyl_as("BoomCylL"))
    member("stick", "KT", "KB", BOOM_Y, paths["stick"],
           [("Stick_Length", "Stick_Length"), ("StickMaterial", BS), ("PinMaterial", Pn_), ("HoseMaterial", Hs_)])
    member("stick_cylinder", "KSb", "KSt", BOOM_Y, paths["stick_cyl"], cyl_as("StickCylL"))
    member("bucket", "KB", "KTip", BOOM_Y, paths["bucket"],
           [("Bucket_Width", "Bucket_Width"), ("Bucket_Depth", "Bucket_Depth"), ("BucketMaterial", m["BucketMaterial"]),
            ("ToothMaterial", m["ToothMaterial"]), ("WearMaterial", m["ToothMaterial"]), ("PinMaterial", Pn_)])
    member("bucket_cylinder", "KQb", "KC", BOOM_Y, paths["bucket_cyl"], cyl_as("BucketCylL"))
    member("side_link", "KA", "KC", BOOM_Y, paths["side_link"], [("LinkMaterial", BS), ("PinMaterial", Pn_)])
    member("h_link", "KD", "KC", BOOM_Y, paths["h_link"], [("LinkMaterial", BS), ("PinMaterial", Pn_)])
    return f


# ====================================================================== stage driver
def body_paths():
    return {"shoe": P("EXA_TrackShoe"), "roller": P("EXA_TrackRoller"), "carrier": P("EXA_CarrierRoller"),
            "sprocket": P("EXA_SprocketEnd"), "idler": P("EXA_IdlerEnd"), "cab": P("EXA_Cabin"),
            "boom": P("EXA_Boom"), "stick": P("EXA_Stick"), "bucket": P("EXA_Bucket"),
            "boom_cyl": P("EXA_BoomCylinder"), "stick_cyl": P("EXA_StickCylinder"), "bucket_cyl": P("EXA_BucketCylinder"),
            "side_link": P("EXA_SideLink"), "h_link": P("EXA_HLink"),
            "track_l": P("EXA_Track_Left"), "track_r": P("EXA_Track_Right"), "upper": P("EXA_UpperStructure")}


def build_body(only=None):
    """Stage 2. only: list of keys among shoe, rollers, ends, tracks, cab, upper."""
    del LOG[:]
    pa = body_paths()
    todo = only or ["shoe", "rollers", "ends", "tracks", "cab", "upper"]
    if "shoe" in todo:
        _build(track_shoe_family)
    if "rollers" in todo:
        _build(track_roller_family)
        _build(carrier_roller_family)
    if "ends" in todo:
        _build(sprocket_end_family)
        _build(idler_end_family)
    if "tracks" in todo:
        for name, inner_pos in (("EXA_Track_Left", False), ("EXA_Track_Right", True)):
            _build(track_family, name, inner_pos, pa["shoe"], pa["roller"], pa["carrier"], pa["sprocket"], pa["idler"])
    if "cab" in todo:
        _build(cabin_family)
    if "upper" in todo:
        _build(upper_family, pa)
    return LOG
