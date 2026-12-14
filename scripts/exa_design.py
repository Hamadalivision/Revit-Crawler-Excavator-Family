# -*- coding: utf-8 -*-
"""ANSORI crawler excavator: shared design data (metres, IronPython 2.7 and CPython 3 compatible).
Side-view coordinates of the upper structure: origin = slew centre at ground, X forward (boom side), Z up.
Member-local frames: x along the pin-to-pin line, y = x rotated +90 degrees in the side plane."""
import math

# ---------------------------------------------------------------- verified (HX220L brochure) / estimated
TUMBLER = 3.65          # verified: tumbler distance (sprocket to idler centres)
CRAWLER_LEN = 4.404     # verified
TRACK_GAUGE = 2.39      # verified
SHOE_W = 0.60           # verified option (600 mm shoes; overall width 2.99)
UPPER_W = 2.74          # verified: overall width of upperstructure
TAIL_R = 2.89           # verified: tail swing radius (HX220L; the narrow NL version is 2.85)
CW_CLEAR = 1.06         # verified: ground clearance of counterweight
CAB_H = 3.00            # verified: overall height of cab
RAIL_H = 3.21           # verified: overall height of guardrail
MIN_CLEAR = 0.48        # verified: minimum ground clearance (car body)
BOOM_L = 5.68           # verified: mono boom, pin to pin
STICK_L = 2.92          # verified: arm length
SHOES = 49              # verified: shoes per side
ROLLERS = 9             # verified: lower rollers per side
CARRIERS = 2            # verified: carrier (upper) rollers per side
BUCKET_W = 1.19         # verified: 0.92 m3 bucket, width without side cutters
TRACK_R = (CRAWLER_LEN - TUMBLER) / 2.0   # 0.377: sprocket / idler outer radius over the shoes (derived)
SPROCKET_X = -TUMBLER / 2.0
IDLER_X = TUMBLER / 2.0

# estimated (engineering estimates from the reference proportions)
DECK_Z = 1.40           # top of the upper frame
CAB_W = 0.98
CAB_L = 1.75
CAB_FRONT = 1.45
BOOM_Y = -0.20          # boom centre plane (right of the slew centre line; cab is on the left)
FOOT = (0.55, 1.75)     # boom foot pin
CYL0 = (1.10, 1.10)     # boom cylinder base pins (upper frame front lugs)
BUCKET_R = 1.45         # bucket pin to tooth tip

# boom-local points
BOOM_EYE = (2.60, 0.35)     # boom cylinder rod pin (under the bend)
BOOM_SC = (2.45, 1.55)      # stick cylinder base pin (bracket on top of the bend)
# stick-local points
STICK_TAIL = (-0.68, -0.14) # stick cylinder rod pin (stick top / tail)
STICK_BC = (0.05, 0.47)     # bucket cylinder base pin
STICK_A = (2.55, 0.17)      # side link pivot
# bucket-local
BUCKET_D = (-0.05, 0.50)     # H-link pin on the bucket
L_SIDE = 0.64               # side link A-C
L_HLINK = 0.70              # H-link D-C


def rot(p, a):
    c, s = math.cos(a), math.sin(a)
    return (p[0] * c - p[1] * s, p[0] * s + p[1] * c)


def add(a, b):
    return (a[0] + b[0], a[1] + b[1])


def pose(boom_deg, stick_deg, bucket_deg, boom_l=BOOM_L, stick_l=STICK_L, bucket_r=BUCKET_R):
    """Joint positions. boom_deg: pin line above horizontal. stick_deg: angle from the boom line down to the
    stick line. bucket_deg: angle from the stick line down to the bucket chord (curl)."""
    tb = math.radians(boom_deg)
    ta = tb - math.radians(stick_deg)
    tk = ta - math.radians(bucket_deg)
    F = FOOT
    T = add(F, rot((boom_l, 0), tb))
    B = add(T, rot((stick_l, 0), ta))
    tip = add(B, rot((bucket_r, 0), tk))
    Eb = add(F, rot(BOOM_EYE, tb))
    Sb = add(F, rot(BOOM_SC, tb))
    St = add(T, rot(STICK_TAIL, ta))
    Qb = add(T, rot(STICK_BC, ta))
    A = add(T, rot((STICK_A[0] - STICK_L + stick_l, STICK_A[1]), ta))
    D = add(B, rot(BUCKET_D, tk))
    dx, dz = D[0] - A[0], D[1] - A[1]
    d = math.hypot(dx, dz)
    a = (L_SIDE ** 2 - L_HLINK ** 2 + d * d) / (2 * d)
    h2 = L_SIDE ** 2 - a * a
    h = math.sqrt(h2) if h2 > 0 else float("nan")
    # the link pin C sits on the outer (+y of the stick) side of A-D
    C = (A[0] + a * dx / d - h * dz / d, A[1] + a * dz / d + h * dx / d)
    return dict(F=F, T=T, B=B, tip=tip, Eb=Eb, Sb=Sb, St=St, Qb=Qb, A=A, D=D, C=C, C0=CYL0, tb=tb, ta=ta, tk=tk,
                boom_cyl=math.hypot(Eb[0] - CYL0[0], Eb[1] - CYL0[1]),
                stick_cyl=math.hypot(St[0] - Sb[0], St[1] - Sb[1]),
                bucket_cyl=math.hypot(C[0] - Qb[0], C[1] - Qb[1]))


# ---------------------------------------------------------------- member side profiles (member-local x, y)
def arc(cx, cy, r, a0, a1, n):
    return [(cx + r * math.cos(math.radians(a0 + (a1 - a0) * i / float(n))),
             cy + r * math.sin(math.radians(a0 + (a1 - a0) * i / float(n)))) for i in range(n + 1)]


def _offset_line(pts, half):
    """Offset a centre polyline by +half (left) and -half (right); half may vary per point."""
    up, dn = [], []
    for i, p in enumerate(pts):
        a = pts[max(i - 1, 0)]
        b = pts[min(i + 1, len(pts) - 1)]
        dx, dy = b[0] - a[0], b[1] - a[1]
        n = math.hypot(dx, dy)
        nx, ny = -dy / n, dx / n
        h = half[i]
        up.append((p[0] + nx * h, p[1] + ny * h))
        dn.append((p[0] - nx * h, p[1] - ny * h))
    return up, dn


KNEE = (2.60, 0.95)      # boom centre-line knee (estimated from the reference)
FRONT_SPLIT = 4.10       # x where the straight front leg (stretched by Boom_Length) starts


def _fillet_polyline(a, k, b, r, n=10):
    """Polyline a -> k -> b with the corner at k rounded by radius r."""
    d1 = (k[0] - a[0], k[1] - a[1]); l1 = math.hypot(*d1); u1 = (d1[0] / l1, d1[1] / l1)
    d2 = (b[0] - k[0], b[1] - k[1]); l2 = math.hypot(*d2); u2 = (d2[0] / l2, d2[1] / l2)
    turn = math.atan2(u1[0] * u2[1] - u1[1] * u2[0], u1[0] * u2[0] + u1[1] * u2[1])
    t = r * math.tan(abs(turn) / 2.0)
    p1 = (k[0] - u1[0] * t, k[1] - u1[1] * t)
    sgn = 1 if turn > 0 else -1
    c = (p1[0] - sgn * u1[1] * r, p1[1] + sgn * u1[0] * r)
    a0 = math.atan2(p1[1] - c[1], p1[0] - c[0])
    pts = [a]
    for i in range(n + 1):
        ang = a0 + turn * i / float(n)
        pts.append((c[0] + r * math.cos(ang), c[1] + r * math.sin(ang)))
    pts.append(b)
    return pts


def boom_centre(L=BOOM_L):
    raw = _fillet_polyline((0.0, 0.0), KNEE, (L, 0.0), 1.2, 12)
    out = [raw[0]]
    for p in raw[1:]:
        q = out[-1]
        seg = math.hypot(p[0] - q[0], p[1] - q[1])
        m = max(1, int(seg / 0.35))
        for i in range(1, m + 1):
            out.append((q[0] + (p[0] - q[0]) * i / m, q[1] + (p[1] - q[1]) * i / m))
    return out


def boom_depth(x):
    # box depth: 0.48 at the foot, 0.68 at the knee, 0.46 at the tip (estimated)
    if x < KNEE[0]:
        return 0.48 + 0.20 * x / KNEE[0]
    return 0.68 - 0.22 * min(1.0, (x - KNEE[0]) / (BOOM_L - KNEE[0]))


def front_y(x, L=BOOM_L):
    """Centre-line height on the straight front leg."""
    return KNEE[1] * (L - x) / (L - KNEE[0])


def boom_rear():
    """Boom from the foot boss to x = FRONT_SPLIT + 0.25 (overlaps the front leg), closed polygon."""
    c = [p for p in boom_centre() if p[0] <= FRONT_SPLIT + 0.25]
    half = [boom_depth(p[0]) / 2.0 for p in c]
    up, dn = _offset_line(c, half)
    return dn[1:] + list(reversed(up))[:-1] + arc(0.0, 0.0, 0.27, 115, 250, 8)


def boom_front(L):
    """Straight front leg from FRONT_SPLIT to the flat end face at x = L + 0.05 (tip boss family covers it).
    Its end face is locked to the Boom_Length plane, so it stretches with the boom length."""
    x0, x1 = FRONT_SPLIT, L + 0.05
    h0 = boom_depth(x0) / 2.0
    return [(x0, front_y(x0) + h0), (x0, front_y(x0) - h0), (x1, -0.23), (x1, 0.23)]


BK_BACK_C, BK_BACK_R = (0.66, -0.04), 0.64     # curved back plate (estimated)
BK_A0, BK_A1 = 115.0, -14.0                    # back arc start (top) / end (at the lip) angles
BK_M0, BK_M1 = (0.22, -0.30), (0.26, 0.62)     # top plate: mouth end / back end


def _back_arc(r, n=16, rev=False):
    a0, a1 = (BK_A1, BK_A0) if rev else (BK_A0, BK_A1)
    return arc(BK_BACK_C[0], BK_BACK_C[1], r, a0, a1, n)


def bucket_side(R):
    """Side plate outline (bucket-local; pivot B at 0,0, tooth tips at x = R). The curved back bulges to +y
    (away from the machine); the mouth (from the lip back to the top plate) faces -y. Lip face at x = R - 0.17."""
    return [BK_M0, BK_M1] + _back_arc(BK_BACK_R) + [(R - 0.17, -0.195), (R - 0.17, -0.29)]


def bucket_back(R, t=0.025):
    """Curved back / floor plate: band of thickness t inside the back arc, from the top plate to the lip."""
    return [BK_M1] + _back_arc(BK_BACK_R) + [(R - 0.17, -0.195), (R - 0.17, -0.195 - t)] + \
        _back_arc(BK_BACK_R - t, rev=True) + [(BK_M1[0] + t, BK_M1[1] - t)]


def bucket_top(t=0.025):
    """Top plate between the mouth and the back (carries the mounting ears)."""
    return [BK_M0, BK_M1, (BK_M1[0] + t, BK_M1[1] - t), (BK_M0[0] + t, BK_M0[1] + 0.01)]


def bucket_lip(R):
    """Cutting edge plate at the mouth (its front face is the lip face)."""
    return [(R - 0.45, -0.20), (R - 0.17, -0.195), (R - 0.17, -0.29), (R - 0.48, -0.27)]


def tooth(R):
    """Tooth with adapter (side profile), tip at x = R, rear face at x = R - 0.30."""
    return [(R - 0.30, -0.205), (R - 0.12, -0.215), (R, -0.245), (R, -0.26), (R - 0.12, -0.29), (R - 0.30, -0.28)]


def ear_b():
    """Ear plates around the bucket pin B (outside the stick)."""
    return [(-0.14, -0.13), (0.15, -0.27), (0.21, 0.30), (0.08, 0.20), (-0.12, 0.12)]


def ear_d():
    """Ear plates around the link pin D."""
    return [(-0.17, 0.40), (0.17, 0.30), (0.20, 0.62), (0.02, 0.66), (-0.16, 0.62)]


def stick_body(L):
    """Stick box body (without the tail lugs): from just behind the boom pin to the end face at x = L."""
    return [(-0.40, 0.33), (-0.10, 0.36), (0.55, 0.30), (L, 0.17), (L, -0.17), (1.6, -0.24), (0.30, -0.29),
            (-0.30, -0.34), (-0.50, -0.20)]


def stick_tail():
    """Tail lug plates carrying the stick cylinder rod pin (STICK_TAIL)."""
    return [(-0.50, -0.20), (-0.86, -0.28), (-0.88, 0.02), (-0.62, 0.30), (-0.40, 0.33)]


def bc_lug():
    """Bucket cylinder base lugs on the stick's outer face (around STICK_BC)."""
    return [(-0.20, 0.35), (0.25, 0.31), (0.18, 0.58), (-0.06, 0.60)]
