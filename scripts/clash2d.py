import sys, math
sys.path.insert(0, "/mnt/project-files/partD/scripts")
from exa_design import *
from shapely.geometry import Polygon, Point, box
from shapely import affinity
import exa_design as D

CFG = dict(fork_in=0.205, fork_out=0.28, sc_lug=(0.07,0.11), tail_lug=(0.07,0.11), bc_lug=(0.07,0.11),
           ehw_s=0.060, ehw_b=0.055, web=[(-0.50,-0.20),(-0.40,0.33),(-0.55,0.20),(-0.60,-0.10)],
           sc_lug_poly=None)

def P(pts): return Polygon(pts).buffer(0)
def C(cx,cy,r,ri=None):
    g = Point(cx,cy).buffer(r, 48)
    return g.difference(Point(cx,cy).buffer(ri,48)) if ri else g
def band(z0,z1): return (min(z0,z1), max(z0,z1))
def sym(z0,z1): return [band(z0,z1), band(-z1,-z0)]

def boom_parts(c, L=BOOM_L):
    out=[]
    hole=lambda g,cx,cy,r: g.difference(Point(cx,cy).buffer(r,48))
    out.append(("boom_rear", hole(P(boom_rear()),0,0,0.06), [(-0.28,0.28)]))
    fr=boom_front(L); fr=[fr[0],fr[1],(L-0.40,-0.21),(L-0.40,0.21)]
    out.append(("boom_front", P(fr), [(-0.28,0.28)]))
    ex,ey=BOOM_EYE
    br=[(ex-0.42,ey+0.30),(ex-0.10,ey-0.13),(ex+0.13,ey-0.10),(ex+0.32,ey+0.38),(ex-0.15,ey+0.52)]
    out.append(("eye_bracket", hole(P(br),ex,ey,0.05), [(-0.26,0.26)]))
    out.append(("eye_boss", C(ex,ey,0.12,0.05), sym(0.26,0.31)))
    sx,sy=BOOM_SC
    lug=c.get("sc_lug_poly") or [(sx-0.55,sy-0.62),(sx+0.35,sy-0.60),(sx+0.17,sy+0.04),(sx,sy+0.14),(sx-0.20,sy+0.04)]
    out.append(("sc_lug", hole(P(lug),sx,sy,0.05), sym(*c["sc_lug"])))
    # hoses on top flange
    hc=[p for p in boom_centre() if 0.5<=p[0]<=FRONT_SPLIT+0.1]
    hh=[boom_depth(p[0])/2.0+0.008 for p in hc]
    hu,_=D._offset_line(hc,hh); hu2,_=D._offset_line(hc,[h+0.035 for h in hh])
    out.append(("hose_rear", P(hu+list(reversed(hu2))), sym(0.13,0.165)))
    y0=front_y(FRONT_SPLIT)+boom_depth(FRONT_SPLIT)/2.0+0.008
    out.append(("hose_front", P([(FRONT_SPLIT,y0),(L-0.45,0.23),(L-0.45,0.265),(FRONT_SPLIT,y0+0.035)]), sym(0.13,0.165)))
    lug=[(L-0.40,0.23),(L-0.40,-0.23)]+[(L+x,y) for x,y in arc(0,0,0.215,-80,80,10)]
    out.append(("fork_lug", hole(P(lug),L,0,0.06), sym(c["fork_in"],c["fork_out"])))
    out.append(("fork_boss", C(L,0,0.215,0.06), sym(c["fork_out"],c["fork_out"]+0.035)))
    return out

def stick_parts(c, L=STICK_L):
    out=[]
    hole=lambda g,cx,cy,r: g.difference(Point(cx,cy).buffer(r,48))
    out.append(("stick_body", hole(P(stick_body(L)),0,0,0.06), [(-0.20,0.20)]))
    ytop=lambda x:0.30+(0.17-0.30)*(x-0.55)/(L-0.55)
    out.append(("cover_top", P([(0.55,0.30),(L-0.25,ytop(L-0.25)),(L-0.25,ytop(L-0.25)-0.025),(0.55,0.275)]), [(-0.21,0.21)]))
    out.append(("cover_bot", P([(0.30,-0.29),(1.6,-0.24),(L-0.25,-0.185),(L-0.25,-0.16),(1.6,-0.215),(0.30,-0.265)]), [(-0.21,0.21)]))
    pp=c.get("pivot_plate") or [(-0.30,-0.30),(0.45,-0.27),(0.50,0.28),(-0.25,0.33)]
    out.append(("pivot_plate", hole(P(pp),0,0,0.06), sym(0.20,0.21)))
    out.append(("top_boss", C(0,0,0.21,0.06), [(-0.20,0.20)]))
    tx,ty=STICK_TAIL
    out.append(("tail_lug", hole(P(c.get("tail_poly") or stick_tail()),tx,ty,0.05), sym(*c["tail_lug"])))
    out.append(("tail_web", P(c["web"]), [(-0.07,0.07)]))
    qx,qy=STICK_BC
    out.append(("bc_lug", hole(P(c.get("bc_poly") or bc_lug()),qx,qy,0.05), sym(*c["bc_lug"])))
    out.append(("hose", P([(0.60,ytop(0.60)+0.003),(L-0.75,ytop(L-0.75)+0.003),(L-0.75,ytop(L-0.75)+0.033),(0.60,ytop(0.60)+0.033)]), sym(0.12,0.15)))
    out.append(("bucket_boss", C(L,0,0.19,0.055), [(-0.20,0.20)]))
    out.append(("link_boss", C(STICK_A[0],STICK_A[1],0.10,0.05), [(-0.20,0.20)]))
    return out

def bucket_parts(c, R=BUCKET_R):
    out=[]
    hw=BUCKET_W/2; inn=hw-0.02
    out.append(("side", P(bucket_side(R)), sym(inn,hw)))
    out.append(("back", P(bucket_back(R)), [(-inn,inn)]))
    out.append(("top", P(bucket_top()), [(-inn,inn)]))
    out.append(("lip", P(bucket_lip(R)), [(-hw,hw)]))
    out.append(("ear_b", P(ear_b()).difference(Point(0,0).buffer(0.055,48)), sym(0.205,0.245)))
    out.append(("boss_b", C(0,0,0.13,0.055), sym(0.205,0.245)))
    dx,dy=BUCKET_D
    out.append(("ear_d", P(ear_d()).difference(Point(dx,dy).buffer(0.05,48)), sym(0.16,0.195)))
    out.append(("boss_d", C(dx,dy,0.11,0.05), sym(0.16,0.195)))
    return out

CYLS={"boom":(1.55,0.032,0.055),"stick":(2.25,0.040,0.060),"bucket":(1.65,0.032,0.055)}
def cyl_parts(name, CL, ehw):
    bl,wall,_=CYLS[name]; r0=0.045; br=r0+wall
    out=[]
    out.append(("barrel", box(0.22,-br,bl-0.14,br), [(-br,br)]))
    out.append(("cap", box(0.12,-br-0.018,0.22,br+0.018), [(-br-0.018,br+0.018)]))
    out.append(("gland", box(bl-0.14,-br-0.018,bl,br+0.018), [(-br-0.018,br+0.018)]))
    out.append(("rod", box(bl,-r0,CL-0.11,r0), [(-r0,r0)]))
    out.append(("base_eye", C(0,0,0.12,0.05), [(-ehw,ehw)]))
    out.append(("base_pin", C(0,0,0.05), [(-(ehw+0.09),ehw+0.09)]))
    out.append(("rod_eye", C(CL,0,0.11,0.05), [(-ehw,ehw)]))
    if name=="stick": out.append(("rod_pin", C(CL,0,0.05), [(-(ehw+0.09),ehw+0.09)]))
    for x in (0.32, bl-0.30): out.append(("port", box(x-0.028,br-0.003,x+0.028,br+0.05), [(-0.028,0.028)]))
    out.append(("hose_a", box(0.30,br+0.05,bl-0.28,br+0.085), [(-0.016,0.016)]))
    out.append(("hose_b", box(0.10,br+0.05,0.34,br+0.085), [(-0.016,0.016)]))
    return out

def place(parts, origin, ang, lat=0.0):
    return [(n, affinity.translate(affinity.rotate(g, ang, origin=(0,0), use_radians=True), origin[0], origin[1]),
             [(a+lat,b+lat) for a,b in bands]) for n,g,bands in parts]

def lat_overlap(b1,b2):
    best=0
    for a in b1:
        for b in b2:
            best=max(best, min(a[1],b[1])-max(a[0],b[0]))
    return best

def world(bd, sd, kd, c=CFG):
    p=pose(bd,sd,kd)
    W={}
    W["boom"]=place(boom_parts(c), p["F"], p["tb"])
    W["stick"]=place(stick_parts(c), p["T"], p["ta"])
    W["bucket"]=place(bucket_parts(c), p["B"], p["tk"])
    a=math.atan2(p["St"][1]-p["Sb"][1], p["St"][0]-p["Sb"][0])
    W["stickcyl"]=place(cyl_parts("stick",p["stick_cyl"],c["ehw_s"]), p["Sb"], a)
    a=math.atan2(p["C"][1]-p["Qb"][1], p["C"][0]-p["Qb"][0])
    W["bucketcyl"]=place(cyl_parts("bucket",p["bucket_cyl"],c["ehw_b"]), p["Qb"], a)
    return p, W

PAIRS=[("boom","stick"),("boom","stickcyl"),("stick","stickcyl"),("stick","bucket"),("stick","bucketcyl"),("boom","bucketcyl"),("boom","bucket"),("bucket","bucketcyl"),("stickcyl","bucketcyl")]
def check(bd,sd,kd,c=CFG,tol=1e-5):
    p,W=world(bd,sd,kd,c)
    hits=[]
    for A,B in PAIRS:
        for n1,g1,b1 in W[A]:
            for n2,g2,b2 in W[B]:
                lo=lat_overlap(b1,b2)
                if lo<=1e-4: continue
                ar=g1.intersection(g2).area
                if ar*lo>tol:
                    cen=g1.intersection(g2).centroid
                    hits.append("%s.%s x %s.%s: %.5f m3 at (%.2f,%.2f)"%(A,n1,B,n2,ar*lo,cen.x,cen.y))
    return p,hits
if __name__=="__main__":
    for bd,sd,kd in [(38,125,80),(15,150,80),(58,90,60),(-35,100,60),(20,40,0),(38,155,60),(45,90,-20),(38,125,88),(10,90,40),(38,60,80),(38,125,10)]:
        p,h=check(bd,sd,kd)
        print(bd,sd,kd,"cyl %.2f %.2f %.2f"%(p["boom_cyl"],p["stick_cyl"],p["bucket_cyl"]))
        for x in h: print("   ",x)
