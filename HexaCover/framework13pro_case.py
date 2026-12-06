# -----------------------------------------------------------------------------
# Framework Laptop 13 Pro: parametric hard-shell lid case (Blender, headless)
#
#   blender --background --factory-startup --python HexaCover/framework13pro_case.py
#   blender --background --factory-startup --python HexaCover/framework13pro_case.py -- --no-render
#   blender --background --factory-startup --python HexaCover/framework13pro_case.py -- \
#           --set CLEARANCE=0.35 --set CLIP_ENGAGE=0.20 --samples 48
#
# Input : ./input/*.3mf  (MakerWorld "Framework 13 Hard Shell Top Case v1", one-piece object)
# Output: the folder this script lives in (./HexaCover/): stls/ (print orientation),
#         snapshot/ (preview PNGs), dimensions_report.md, validation_report.md, report.json
#
# What it does
#   * keeps the original top plate: thickness and the full hex pattern are taken from
#     the 3MF at run time, so every puck (and the centre alignment puck of the split
#     version) still fits;
#   * rebuilds the perimeter skirt and the snap clips around the Framework Laptop 13 Pro
#     display lid (reference numbers measured from Framework's official CAD, see the
#     LID REFERENCE block; the Pro lid shell is identical to the original 13 lid);
#   * exports the one-piece shell, the two halves (straight cut at SPLIT_X), two
#     ~60 x 60 mm test-fit corners and a full-size perimeter test ring (whole and halved),
#     validates every exported STL and renders previews.
#
# Coordinates ("case frame", same as the original 3MF object):
#   X = width (left -, right +), Y = depth (front -, hinge +), Z = thickness (outer face up).
#   Profile heights are depths d (mm) below the plate underside = below the lid's top face.
#   u (mm) is measured outward from the lid's outer face (negative = under the lid).
# -----------------------------------------------------------------------------

# ============================== PARAMETERS ===================================
# Edit these and re-run (or override one-off with:  -- --set NAME=VALUE).

CLEARANCE         = 0.40   # gap per side, lid outer face -> shell inner wall (PETG snap fit: 0.3-0.5)
WALL_X            = 0.635  # left/right skirt wall thickness (original 0.635)
WALL_Y            = 1.143  # front/hinge skirt wall thickness (original 1.143)
PLATE_T           = None   # top plate thickness; None = keep the original (1.27, read from the 3MF)
INNER_FILLET      = 0.254  # fillet radius where the wall meets the plate underside (original 0.254)
OUTER_CORNER_R    = None   # plan-view outer corner radius; None = follow the cavity corner (about 8.3)

CLIP_ENGAGE       = 0.25   # how far the clip tip reaches under the lid, from the lid's outer face
                           #   (must stay below BEZEL_INSET = 0.30, or the clip presses the bezel)
CLIP_GAP          = 0.10   # vertical gap between the clip's top (bearing) face and the lid rim underside
CLIP_HEIGHT       = 0.50   # vertical thickness of the clip
CLIP_LEADIN       = 0.25   # 45 deg snap-on chamfer on the clip's lower inner edge
CLIP_GUSSET       = 0.40   # 45 deg print support under the clip, inside the clearance gap (0 = none)

HINGE_SKIRT_DEPTH = 3.20   # skirt depth below the lid top along the hinge cap (original 3.20, no clip there)
HINGE_LIP_MARGIN  = 0.50   # distance from the end of the hinge cap to where the hinge-corner clip starts
HINGE_LIP_RAMP    = 1.50   # length over which that clip fades in

SHRINK_COMP_XY    = 1.000  # XY scale applied to every exported part (e.g. 1.003 = +0.3 %); 1.0 = none
SPLIT_X           = 0.0    # X of the two-piece cut (original: 0, through the centre hex column)
TEST_SIZE         = 60.0   # edge length of the square test-fit corner pieces
RING_BAND         = 10.0   # full-size perimeter test ring: width of the plate band kept from the outer
                           #   edge (checks shrinkage and every clip at once); 0 = no ring

# =========================== LID REFERENCE (Pro CAD) =========================
# Measured from "Framework Laptop 13 Pro CAD.stp" (github.com/FrameworkComputer/Framework-Laptop-13).
# Every number below is identical on the original 13 lid; change only if the laptop changes.
LID_W             = 296.63  # lid width (outer face), = Framework 13 Pro spec width
LID_D             = 228.98  # lid depth, hinge edge -> front edge, = spec depth
LID_R             = 7.00    # plan-view corner radius of the lid
RIM_DEPTH_SIDE    = 3.40    # lid top -> underside of the aluminium rim, left/right/front edges
RIM_DEPTH_HINGE   = 2.90    # lid top -> rim underside along the hinge edge
                            #   (hinge corners blend as SIDE - (SIDE - HINGE) * ny^2, ny = normal's Y part)
RIM_FILLET        = 0.30    # radius of the rim's lower outer edge
BEZEL_INSET       = 0.30    # display bezel's outer face sits 0.30 inside the lid face just below the rim
HINGE_CAP_HALF    = 129.30  # the display hinge cap covers |x| <= 129.3; its face is flush with the lid
                            #   (groove only 0.15-0.2 tall), so no clip can grip there

# ============================ BUILD SETTINGS =================================
N_ARC        = 32     # stations per 90 deg corner arc
STATION_STEP = 5.0    # max spacing of stations along straight edges (mm)
N_FILLET     = 6      # segments of the inner fillet
PLATE_BAND   = 2.0    # the perimeter loft covers the plate from 2 mm inside the lid edge outward
PETG_DENSITY = 1.27   # g/cm^3, for the mass estimate

# -----------------------------------------------------------------------------
import bpy
import bmesh
import numpy as np
import math, os, sys, glob, json, time, zipfile, argparse
import xml.etree.ElementTree as ET
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
from mathutils.geometry import delaunay_2d_cdt, intersect_tri_tri_2d
from bpy_extras.object_utils import world_to_camera_view

PARAM_NAMES = ['CLEARANCE', 'WALL_X', 'WALL_Y', 'PLATE_T', 'INNER_FILLET', 'OUTER_CORNER_R',
               'CLIP_ENGAGE', 'CLIP_GAP', 'CLIP_HEIGHT', 'CLIP_LEADIN', 'CLIP_GUSSET',
               'HINGE_SKIRT_DEPTH', 'HINGE_LIP_MARGIN', 'HINGE_LIP_RAMP',
               'SHRINK_COMP_XY', 'SPLIT_X', 'TEST_SIZE', 'RING_BAND']
WARNINGS = []


def warn(msg):
    WARNINGS.append(msg)
    print('WARNING:', msg)


# ------------------------------- arguments -----------------------------------
def parse_args():
    here = os.path.dirname(os.path.abspath(__file__))
    repo = os.path.dirname(here)
    argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    ap = argparse.ArgumentParser(prog='framework13pro_case.py')
    ap.add_argument('--input', default=None, help='3MF file (default: first *.3mf in ../input)')
    ap.add_argument('--out', default=here, help='output folder (default: this script\'s folder)')
    ap.add_argument('--set', action='append', default=[], metavar='NAME=VALUE', help='override a parameter')
    ap.add_argument('--no-render', action='store_true', help='skip the PNG previews')
    ap.add_argument('--samples', type=int, default=32, help='Cycles samples per preview')
    ap.add_argument('--res', default='1600x1000', help='preview resolution WxH')
    a = ap.parse_args(argv)
    if a.input is None:
        found = sorted(glob.glob(os.path.join(repo, 'input', '*.3mf')))
        if not found:
            raise SystemExit('No 3MF found in %s/input; pass --input' % repo)
        a.input = found[0]
    return a


def resolve_params(overrides):
    g = globals()
    P = {k: g[k] for k in PARAM_NAMES}
    for item in overrides:
        k, _, v = item.partition('=')
        k = k.strip().upper()
        if k not in P:
            raise SystemExit('unknown parameter %s (choose from %s)' % (k, ', '.join(PARAM_NAMES)))
        P[k] = None if v.strip().lower() == 'none' else float(v)
    return P


# ------------------------------- 3MF reader ----------------------------------
NS_CORE = 'http://schemas.microsoft.com/3dmanufacturing/core/2015/02'
NS_PROD = 'http://schemas.microsoft.com/3dmanufacturing/production/2015/06'


def _transform(s):
    m = [float(x) for x in s.split()]
    return np.array(m[:9]).reshape(3, 3), np.array(m[9:12])   # 3MF row-vector form: p' = p @ M + t


def _meshes_in(xml_bytes):
    root = ET.fromstring(xml_bytes)
    out = {}
    for obj in root.iter('{%s}object' % NS_CORE):
        mesh = obj.find('{%s}mesh' % NS_CORE)
        if mesh is None:
            continue
        vs = mesh.find('{%s}vertices' % NS_CORE)
        ts = mesh.find('{%s}triangles' % NS_CORE)
        V = np.array([[float(v.get('x')), float(v.get('y')), float(v.get('z'))] for v in vs], float)
        F = np.array([[int(t.get('v1')), int(t.get('v2')), int(t.get('v3'))] for t in ts], np.int64)
        out[obj.get('id')] = (V, F)
    return out


def read_3mf_objects(path):
    """{object id: (V, F)} for every top-level object, components merged, build transform not applied."""
    z = zipfile.ZipFile(path)
    main = z.read('3D/3dmodel.model')
    root = ET.fromstring(main)
    cache = {'3D/3dmodel.model': _meshes_in(main)}
    objs = {}
    for obj in root.find('{%s}resources' % NS_CORE).findall('{%s}object' % NS_CORE):
        oid = obj.get('id')
        parts = []
        if oid in cache['3D/3dmodel.model']:
            parts.append(cache['3D/3dmodel.model'][oid])
        comps = obj.find('{%s}components' % NS_CORE)
        if comps is not None:
            for c in comps.findall('{%s}component' % NS_CORE):
                p = (c.get('{%s}path' % NS_PROD) or '/3D/3dmodel.model').lstrip('/')
                if p not in cache:
                    cache[p] = _meshes_in(z.read(p))
                V, F = cache[p][c.get('objectid')]
                M, t = _transform(c.get('transform', '1 0 0 0 1 0 0 0 1 0 0 0'))
                parts.append((V @ M + t, F))
        if not parts:
            continue
        Vs, Fs, off = [], [], 0
        for V, F in parts:
            Vs.append(V)
            Fs.append(F + off)
            off += len(V)
        objs[oid] = (np.vstack(Vs), np.vstack(Fs))
    return objs


def find_onepiece(objs):
    """The one-piece shell is the object with the largest plan area."""
    oid = max(objs, key=lambda k: np.prod(np.ptp(objs[k][0][:, :2], axis=0)))
    V, F = objs[oid]
    V = V - np.r_[(V.max(0) + V.min(0))[:2] / 2, 0.0]
    ext = np.ptp(V, axis=0)
    if not (295 < ext[0] < 305 and 225 < ext[1] < 236):
        warn('largest object is %.2f x %.2f mm; expected the ~299.9 x 231.1 mm one-piece shell' % (ext[0], ext[1]))
    return oid, V, F


def normalize_orientation(V, F):
    """Outer face up (+Z) and hinge (shallow skirt) at +Y, using proper rotations only."""
    hw, hd = np.ptp(V[:, 0]) / 2, np.ptp(V[:, 1]) / 2
    inner = (np.abs(V[:, 0]) < hw - 10) & (np.abs(V[:, 1]) < hd - 10)
    if V[inner, 2].mean() < V[:, 2].mean():                 # plate at the bottom: rotate 180 about X
        V = V * [1, -1, -1]
    lo = lambda s: V[(np.abs(V[:, 0] + 60) < 5) & (s * V[:, 1] > hd - 3), 2].min()
    if lo(+1) < lo(-1) - 0.3:                               # deeper skirt at +Y: rotate 180 about Z
        V = V * [-1, -1, 1]
    return V, F


# ----------------------------- 2D / mesh helpers -----------------------------
def poly_area(P):
    x, y = P[:, 0], P[:, 1]
    return 0.5 * float(np.dot(x, np.roll(y, -1)) - np.dot(np.roll(x, -1), y))


def points_in_poly(P, H):
    x, y = P[:, 0], P[:, 1]
    inside = np.zeros(len(P), bool)
    xj, yj = H[-1]
    for xi, yi in H:
        crosses = (yi > y) != (yj > y)
        with np.errstate(divide='ignore', invalid='ignore'):
            xc = (xj - xi) * (y - yi) / (yj - yi) + xi
        inside ^= crosses & (x < xc)
        xj, yj = xi, yi
    return inside


def simplify_loop(P, tol=1e-4):
    keep = [P[0]]
    for p in P[1:]:
        if np.linalg.norm(p - keep[-1]) > 1e-6:
            keep.append(p)
    if np.linalg.norm(keep[0] - keep[-1]) <= 1e-6:
        keep.pop()
    P = np.array(keep)
    while len(P) > 3:
        prv, nxt = np.roll(P, 1, 0), np.roll(P, -1, 0)
        cross = np.abs((P[:, 0] - prv[:, 0]) * (nxt[:, 1] - prv[:, 1]) - (P[:, 1] - prv[:, 1]) * (nxt[:, 0] - prv[:, 0]))
        dist = cross / np.maximum(np.linalg.norm(nxt - prv, axis=1), 1e-12)
        i = int(np.argmin(dist))
        if dist[i] >= tol:
            break
        P = np.delete(P, i, 0)
    return P


def slice_z(V, F, z0):
    """Closed section loops (list of (K,2) arrays) of a watertight triangle mesh at Z = z0."""
    up = V[:, 2] > z0
    fu = up[F]
    T = F[fu.any(1) & ~fu.all(1)]
    nbr = {}
    for a, b, c in T:
        ks = [(min(p, q), max(p, q)) for p, q in ((a, b), (b, c), (c, a)) if up[p] != up[q]]
        nbr.setdefault(ks[0], []).append(ks[1])
        nbr.setdefault(ks[1], []).append(ks[0])
    loops, seen = [], set()
    for start in nbr:
        if start in seen:
            continue
        seq, prev, cur = [start], None, start
        seen.add(start)
        while True:
            nb = nbr[cur]
            if len(nb) != 2:
                raise RuntimeError('section is not a closed curve (non-manifold input mesh)')
            nx = nb[0] if nb[0] != prev else nb[1]
            if nx == start:
                break
            seq.append(nx)
            seen.add(nx)
            prev, cur = cur, nx
        E = np.array(seq)
        pa, pb = V[E[:, 0]], V[E[:, 1]]
        t = (z0 - pa[:, 2]) / (pb[:, 2] - pa[:, 2])
        loops.append(pa[:, :2] + t[:, None] * (pb[:, :2] - pa[:, :2]))
    return loops


def fit_circle(P):
    A = np.c_[2 * P[:, 0], 2 * P[:, 1], np.ones(len(P))]
    c, *_ = np.linalg.lstsq(A, (P ** 2).sum(1), rcond=None)
    return c[0], c[1], math.sqrt(c[2] + c[0] ** 2 + c[1] ** 2)


def loop_size_and_radius(L):
    """Bounding size and mean corner radius (circle fit per corner) of a rounded-rectangle loop."""
    x0, y0 = L.min(0)
    x1, y1 = L.max(0)
    radii = []
    for sx in (-1, 1):
        for sy in (-1, 1):
            ex, ey = (x1 if sx > 0 else x0), (y1 if sy > 0 else y0)
            q = L[(np.sign(L[:, 0]) == sx) & (np.sign(L[:, 1]) == sy)]
            arc = q[(np.abs(q[:, 0] - ex) > 0.02) & (np.abs(q[:, 1] - ey) > 0.02)
                    & (np.abs(q[:, 0] - ex) < 20) & (np.abs(q[:, 1] - ey) < 20)]
            if len(arc) >= 5:
                radii.append(fit_circle(arc)[2])
    return x1 - x0, y1 - y0, (float(np.mean(radii)) if radii else float('nan'))


def edges_used_not_twice(F):
    E = np.sort(np.vstack([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]), 1)
    _, cnt = np.unique(E, axis=0, return_counts=True)
    return int((cnt != 2).sum())


# --------------------------- original plate & holes --------------------------
def plate_from_original(V, F):
    hw, hd = np.ptp(V[:, 0]) / 2, np.ptp(V[:, 1]) / 2
    inner = (np.abs(V[:, 0]) < hw - 10) & (np.abs(V[:, 1]) < hd - 10)
    z_top, z_ul = V[inner, 2].max(), V[inner, 2].min()
    z0 = 0.5 * (z_top + z_ul) + 1.37e-4
    while np.min(np.abs(V[:, 2] - z0)) < 1e-5:
        z0 += 1.3e-4
    loops = slice_z(V, F, z0)
    k_out = int(np.argmax([abs(poly_area(L)) for L in loops]))
    holes = []
    for k, L in enumerate(loops):
        if k == k_out:
            continue
        c = L.mean(0)
        if abs(c[0]) < hw - 5 and abs(c[1]) < hd - 5:
            H = simplify_loop(L)
            if poly_area(H) > 0:
                H = H[::-1]                                   # holes clockwise
            holes.append(H)
    return float(z_ul), float(z_top), holes


# ------------------------------- the new shell -------------------------------
def derived(P):
    D = dict(P)
    C = P['CLEARANCE']
    D['lead'] = max(0.02, min(P['CLIP_LEADIN'], P['CLIP_HEIGHT'] - 0.05, C + P['CLIP_ENGAGE'] - 0.05))
    D['gusset'] = max(0.02, min(P['CLIP_GUSSET'], C)) if P['CLIP_GUSSET'] > 0 else 0.02
    D['nolip_chamfer'] = min(0.2, 0.5 * min(P['WALL_X'], P['WALL_Y']))
    D['R_cav'] = LID_R + C
    D['R_out'] = P['OUTER_CORNER_R'] or (LID_R + C + 0.5 * (P['WALL_X'] + P['WALL_Y']))
    D['out_half'] = (LID_W / 2 + C + P['WALL_X'], LID_D / 2 + C + P['WALL_Y'])
    D['x_lip_start'] = HINGE_CAP_HALF + P['HINGE_LIP_MARGIN']
    return D


def check_params(D):
    if not 0.3 <= D['CLEARANCE'] <= 0.5:
        warn('CLEARANCE %.2f is outside the 0.3-0.5 mm PETG snap-fit range' % D['CLEARANCE'])
    if D['CLIP_ENGAGE'] > BEZEL_INSET - 0.03:
        warn('CLIP_ENGAGE %.2f reaches the display bezel (bezel face is %.2f inside the lid face)'
             % (D['CLIP_ENGAGE'], BEZEL_INSET))
    if D['CLIP_ENGAGE'] <= 0:
        warn('CLIP_ENGAGE <= 0: the clips do not reach under the lid')
    if D['CLIP_GAP'] < 0:
        warn('CLIP_GAP < 0: the clip is above the rim underside and will not snap in')
    if D['CLIP_GUSSET'] > D['CLEARANCE']:
        warn('CLIP_GUSSET clamped to CLEARANCE (%.2f) so it stays outside the lid' % D['CLEARANCE'])
    if D['R_out'] > min(D['out_half']) or D['R_out'] < 0.5:
        raise SystemExit('OUTER_CORNER_R out of range')
    if D['x_lip_start'] + D['HINGE_LIP_RAMP'] > LID_W / 2 - LID_R:
        raise SystemExit('HINGE_LIP_MARGIN + HINGE_LIP_RAMP run past the hinge corner')
    if D['HINGE_SKIRT_DEPTH'] < 0.5:
        raise SystemExit('HINGE_SKIRT_DEPTH too small')
    if 0 < D['RING_BAND'] < max(D['WALL_X'], D['WALL_Y']) + D['CLEARANCE'] + 2.0:
        raise SystemExit('RING_BAND must leave at least 2 mm of plate resting on the lid (or be 0)')
    if D['RING_BAND'] > min(D['out_half']) - 5.0:
        raise SystemExit('RING_BAND too large')


def sdf_rrect(p, hx, hy, r):
    q = np.abs(p) - [hx - r, hy - r]
    return np.linalg.norm(np.maximum(q, 0), axis=-1) + np.minimum(np.maximum(q[..., 0], q[..., 1]), 0) - r


def lid_stations(D):
    """Points on the lid outline (CCW seen from +Z), outward normals and per-station tags."""
    A, B, R = LID_W / 2, LID_D / 2, LID_R
    cx, cy = A - R, B - R
    pts, nrm, tag = [], [], []

    def arc(ccx, ccy, a0, a1, t):
        for k in range(N_ARC + 1):
            a = math.radians(a0 + (a1 - a0) * k / N_ARC)
            pts.append((ccx + R * math.cos(a), ccy + R * math.sin(a)))
            nrm.append((math.cos(a), math.sin(a)))
            tag.append(t)

    def line(p0, p1, n, t, extra_x=()):
        p0, p1 = np.array(p0, float), np.array(p1, float)
        L = np.linalg.norm(p1 - p0)
        if L < 1e-9:
            return
        m = max(1, int(math.ceil(L / STATION_STEP)))
        ts = {round(k / m, 12) for k in range(1, m)}
        for x in extra_x:
            s = (x - p0[0]) / (p1[0] - p0[0])
            if 1e-6 < s < 1 - 1e-6:
                ts.add(round(s, 12))
        for s in sorted(ts):
            pts.append(tuple(p0 + s * (p1 - p0)))
            nrm.append(n)
            tag.append(t)

    xs = D['x_lip_start'] + D['HINGE_LIP_RAMP'] * np.linspace(0, 1, 9)
    ramp_x = list(xs) + list(-xs)
    line((-cx, -B), (cx, -B), (0.0, -1.0), 'front')
    arc(cx, -cy, -90, 0, 'corner_front')
    line((A, -cy), (A, cy), (1.0, 0.0), 'side')
    arc(cx, cy, 0, 90, 'corner_hinge')
    line((cx, B), (-cx, B), (0.0, 1.0), 'hinge', ramp_x)
    arc(-cx, cy, 90, 180, 'corner_hinge')
    line((-A, cy), (-A, -cy), (-1.0, 0.0), 'side')
    arc(-cx, -cy, 180, 270, 'corner_front')
    return np.array(pts), np.array(nrm), tag


def station_profile(D, lam, rim_depth, u_out):
    """Open profile polyline (u, d) from the plate top (inner end) round the skirt to the plate underside."""
    C, E, T, rf = D['CLEARANCE'], D['CLIP_ENGAGE'], D['PLATE_T'], D['INNER_FILLET']
    lead, g, ch = D['lead'], D['gusset'], D['nolip_chamfer']
    d_lt = rim_depth + D['CLIP_GAP']              # clip top = bearing face
    d_lb = d_lt + D['CLIP_HEIGHT']                # clip bottom = skirt bottom
    lip = [(u_out, d_lb), (-E + lead, d_lb), (-E, d_lb - lead), (-E, d_lt), (C - g, d_lt), (C, d_lt - g)]
    db = D['HINGE_SKIRT_DEPTH']                   # hinge cap zone: plain wall, small inner chamfer
    nolip = [(u_out, db), (C + ch, db), (C, db - ch), (C, db - ch - 0.1), (C, db - ch - 0.2), (C, db - ch - 0.3)]
    mid = [(lam * a[0] + (1 - lam) * b[0], lam * a[1] + (1 - lam) * b[1]) for a, b in zip(lip, nolip)]
    if rf > 1e-3:
        fil = [(C - rf + rf * math.cos(a), rf - rf * math.sin(a)) for a in np.linspace(0, math.pi / 2, N_FILLET + 1)]
    else:
        fil = [(C, 0.0)]
    u_in = -PLATE_BAND
    return [(u_in, -T), (u_out, -T)] + mid + fil + [(u_in, 0.0)]


def fill_plate(loop_xy, holes):
    """Constrained Delaunay triangulation of the plate face: outer loop minus the hex holes."""
    allp = np.vstack([loop_xy] + holes)
    verts = [Vector((float(x), float(y))) for x, y in allp]
    n0 = len(loop_xy)
    edges, k = [], n0
    for H in holes:
        K = len(H)
        edges += [(k + i, k + (i + 1) % K) for i in range(K)]
        k += K
    face = list(range(n0)) if poly_area(loop_xy) > 0 else list(range(n0))[::-1]
    out = delaunay_2d_cdt(verts, edges, [face], 1, 1e-9, True)
    vo, fo, vorig = out[0], out[2], out[3]
    if len(vo) != len(allp) or any(len(o) != 1 for o in vorig):
        raise RuntimeError('plate triangulation merged or added vertices')
    omap = np.array([o[0] for o in vorig])
    tris = np.array([[omap[i] for i in f] for f in fo])
    cen = allp[tris].mean(1)
    keep = np.ones(len(tris), bool)
    for H in holes:
        lo, hi = H.min(0), H.max(0)
        cand = np.all((cen >= lo) & (cen <= hi), axis=1)
        if cand.any():
            idx = np.where(cand)[0]
            keep[idx[points_in_poly(cen[idx], H)]] = False
    return tris[keep]


def build_shell(D, holes, z_ul):
    L, N, tags = lid_stations(D)
    ns = len(L)
    C = D['CLEARANCE']
    hx, hy = D['out_half']
    # outer wall: distance along the normal from the cavity line to the outer outline
    Pc = L + C * N
    lo, hi = np.zeros(ns), np.full(ns, 10.0)
    for _ in range(60):
        mid = 0.5 * (lo + hi)
        inside = sdf_rrect(Pc + mid[:, None] * N, hx, hy, D['R_out']) < 0
        lo = np.where(inside, mid, lo)
        hi = np.where(inside, hi, mid)
    u_out = C + 0.5 * (lo + hi)
    ny = np.clip(N[:, 1], 0, 1)
    rim = RIM_DEPTH_SIDE - (RIM_DEPTH_SIDE - RIM_DEPTH_HINGE) * ny ** 2
    lam = np.ones(ns)
    for i, t in enumerate(tags):
        if t == 'hinge':
            s = np.clip((abs(L[i, 0]) - D['x_lip_start']) / D['HINGE_LIP_RAMP'], 0, 1)
            lam[i] = s * s * (3 - 2 * s)
    prof = np.array([station_profile(D, lam[i], rim[i], u_out[i]) for i in range(ns)])   # (ns, M, 2)
    M = prof.shape[1]
    XY = L[:, None, :] + prof[:, :, 0:1] * N[:, None, :]
    Z = z_ul - prof[:, :, 1]
    V_ring = np.concatenate([XY, Z[..., None]], -1).reshape(-1, 3)
    i = np.arange(ns)[:, None]
    j = np.arange(M - 1)[None, :]
    a, b = i * M + j, ((i + 1) % ns) * M + j
    F_ring = np.concatenate([np.stack([a, b, b + 1], -1).reshape(-1, 3),
                             np.stack([a, b + 1, a + 1], -1).reshape(-1, 3)])
    # plate: top/bottom faces share the ring's first/last profile point loops
    loop_xy = XY[:, 0, :]
    assert np.allclose(loop_xy, XY[:, -1, :])
    tris = fill_plate(loop_xy, holes)
    z_top = z_ul + D['PLATE_T']
    nv = len(V_ring)
    hole_xy = np.vstack(holes) if holes else np.zeros((0, 2))   # a plate without holes is allowed
    nh = len(hole_xy)
    V_top = np.c_[hole_xy, np.full(nh, z_top)]
    V_bot = np.c_[hole_xy, np.full(nh, z_ul)]
    top_map = np.r_[np.arange(ns) * M, nv + np.arange(nh)]
    bot_map = np.r_[np.arange(ns) * M + (M - 1), nv + nh + np.arange(nh)]
    F_top = top_map[tris]
    F_bot = bot_map[tris][:, ::-1]
    walls, k = [], 0
    for H in holes:
        K = len(H)
        t0 = nv + k + np.arange(K)
        t1 = nv + k + (np.arange(K) + 1) % K
        b0, b1 = t0 + nh, t1 + nh
        walls += [np.stack([t0, b0, b1], 1), np.stack([t0, b1, t1], 1)]
        k += K
    V = np.vstack([V_ring, V_top, V_bot])
    F = np.vstack([F_ring, F_top, F_bot] + walls).astype(np.int64)
    bad = edges_used_not_twice(F)
    if bad:
        raise RuntimeError('shell assembly is not closed (%d edges not shared by exactly 2 faces)' % bad)
    info = dict(stations=ns, profile_points=M, u_out=u_out, lam=lam, rim=rim, tags=tags, L=L, N=N)
    return V, F, info


# ------------------------------ Blender helpers ------------------------------
def clear_scene():
    for ob in list(bpy.data.objects):
        bpy.data.objects.remove(ob, do_unlink=True)
    for me in list(bpy.data.meshes):
        bpy.data.meshes.remove(me)


def new_object(name, V, F, link=True):
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(v) for v in V.tolist()], [], [tuple(f) for f in F.tolist()])
    me.update()
    ob = bpy.data.objects.new(name, me)
    if link:
        bpy.context.scene.collection.objects.link(ob)
    return ob


def outward_normals(me):
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    if bm.calc_volume(signed=True) < 0:
        bmesh.ops.reverse_faces(bm, faces=bm.faces[:])
    bm.to_mesh(me)
    bm.free()
    me.update()


def mesh_arrays(me):
    me.calc_loop_triangles()
    V = np.array([v.co[:] for v in me.vertices])
    F = np.array([t.vertices[:] for t in me.loop_triangles], np.int64)
    return V, F


def box_object(name, lo, hi):
    x0, y0, z0 = lo
    x1, y1, z1 = hi
    V = np.array([[x0, y0, z0], [x1, y0, z0], [x1, y1, z0], [x0, y1, z0],
                  [x0, y0, z1], [x1, y0, z1], [x1, y1, z1], [x0, y1, z1]], float)
    F = np.array([[0, 2, 1], [0, 3, 2], [4, 5, 6], [4, 6, 7], [0, 1, 5], [0, 5, 4],
                  [1, 2, 6], [1, 6, 5], [2, 3, 7], [2, 7, 6], [3, 0, 4], [3, 4, 7]])
    return new_object(name, V, F)


def boolean_copy(src, cutter, name, op='INTERSECT'):
    ob = bpy.data.objects.new(name, src.data.copy())
    bpy.context.scene.collection.objects.link(ob)
    mod = ob.modifiers.new('cut', 'BOOLEAN')
    mod.operation = op
    mod.object = cutter
    for solver in ('MANIFOLD', 'EXACT'):
        try:
            mod.solver = solver
            break
        except TypeError:
            continue
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
    bpy.data.objects.remove(ob, do_unlink=True)
    res = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(res)
    drop_small_islands(res)
    fix_slivers(res.data)
    outward_normals(res.data)
    return res, mod.solver


def fix_slivers(me, area_tol=1e-9, max_iter=100):
    """Remove zero-area (collinear) triangles left on planar cut faces by flipping their longest edge.

    The middle vertex of a collinear triangle lies on its longest edge, so the flip only splits the
    neighbouring triangle in its own plane: the surface is unchanged."""
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3], quad_method='BEAUTY', ngon_method='BEAUTY')
    fixed = 0
    for _ in range(max_iter):
        bad = [f for f in bm.faces if f.calc_area() < area_tol]
        if not bad:
            break
        for f in bad:
            if not f.is_valid or f.calc_area() >= area_tol:
                continue
            e = max(f.edges, key=lambda e: e.calc_length())
            if len(e.link_faces) == 2 and bmesh.utils.edge_rotate(e, True) is not None:
                fixed += 1
    bm.to_mesh(me)
    bm.free()
    me.update()
    return fixed


def drop_small_islands(ob, min_volume=1.0):
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bm.faces.ensure_lookup_table()
    islands, seen = [], set()
    for f in bm.faces:
        if f.index in seen:
            continue
        stack, isl = [f], []
        seen.add(f.index)
        while stack:
            g = stack.pop()
            isl.append(g)
            for e in g.edges:
                for h in e.link_faces:
                    if h.index not in seen:
                        seen.add(h.index)
                        stack.append(h)
        islands.append(isl)
    if len(islands) > 1:
        for isl in islands:
            vol = abs(sum(f.verts[0].co.dot(f.verts[1].co.cross(f.verts[2].co)) for f in isl if len(f.verts) == 3)) / 6
            if vol < min_volume:
                bmesh.ops.delete(bm, geom=isl, context='FACES')
                warn('%s: removed a %.3f mm^3 loose fragment left by the cut' % (ob.name, vol))
        bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
        bm.to_mesh(ob.data)
    bm.free()


def check_mesh(me, label):
    """Watertight / manifold / winding / self-intersection / size report of a mesh datablock."""
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-5)
    bmesh.ops.triangulate(bm, faces=bm.faces[:])
    bm.verts.ensure_lookup_table()
    bm.faces.ensure_lookup_table()
    r = {'part': label, 'verts': len(bm.verts), 'faces': len(bm.faces), 'edges': len(bm.edges)}
    r['non_manifold_edges'] = sum(1 for e in bm.edges if len(e.link_faces) != 2)
    r['boundary_edges'] = sum(1 for e in bm.edges if e.is_boundary)
    r['loose_verts'] = sum(1 for v in bm.verts if not v.link_faces)
    r['flipped_edges'] = sum(1 for e in bm.edges if len(e.link_loops) == 2 and e.link_loops[0].vert == e.link_loops[1].vert)
    r['degenerate_faces'] = sum(1 for f in bm.faces if f.calc_area() < 1e-9)
    vol = bm.calc_volume(signed=True)
    r['volume_mm3'] = vol
    r['normals_outward'] = vol > 0
    seen, shells = set(), 0
    for f in bm.faces:
        if f.index in seen:
            continue
        shells += 1
        stack = [f]
        seen.add(f.index)
        while stack:
            g = stack.pop()
            for e in g.edges:
                for h in e.link_faces:
                    if h.index not in seen:
                        seen.add(h.index)
                        stack.append(h)
    r['shells'] = shells
    r['euler'] = len(bm.verts) - len(bm.edges) + len(bm.faces)
    tree = BVHTree.FromBMesh(bm)
    fv = [set(v.index for v in f.verts) for f in bm.faces]
    n_si = 0
    for i, j in tree.overlap(tree):
        if i < j and not (fv[i] & fv[j]):
            # confirm in 2D: triangles whose projections are disjoint cannot meet in 3D (this clears the
            # false hits the 3D test gives for nearly coplanar triangles on flat faces)
            fi, fj = bm.faces[i], bm.faces[j]
            ax = max(range(3), key=lambda k: abs(fi.normal[k]))
            k0, k1 = [k for k in range(3) if k != ax]
            if intersect_tri_tri_2d(*[Vector((v.co[k0], v.co[k1])) for v in fi.verts],
                                    *[Vector((v.co[k0], v.co[k1])) for v in fj.verts]):
                n_si += 1
    r['self_intersections'] = n_si
    co = np.array([v.co[:] for v in bm.verts])
    r['size_mm'] = [float(x) for x in np.ptp(co, axis=0)]
    r['mass_g_petg'] = vol / 1000.0 * PETG_DENSITY
    r['watertight'] = (r['non_manifold_edges'] == 0 and r['boundary_edges'] == 0 and r['loose_verts'] == 0)
    r['ok'] = (r['watertight'] and r['flipped_edges'] == 0 and r['degenerate_faces'] == 0
               and r['normals_outward'] and r['self_intersections'] == 0)
    bm.free()
    return r


def print_orientation(me, z_top):
    """Outer face down on the bed: rotate 180 deg about Y, lift so min Z = 0, centre XY."""
    me.transform(Matrix.Translation((0, 0, z_top)) @ Matrix.Rotation(math.pi, 4, 'Y'))
    co = np.array([v.co[:] for v in me.vertices])
    c = (co.max(0) + co.min(0)) / 2
    me.transform(Matrix.Translation((-c[0], -c[1], -co[:, 2].min())))
    me.update()


def export_stl(ob, path):
    for o in bpy.context.scene.objects:
        o.select_set(False)
    ob.select_set(True)
    bpy.context.view_layer.objects.active = ob
    bpy.ops.wm.stl_export(filepath=path, export_selected_objects=True, global_scale=1.0,
                          use_scene_unit=False, ascii_format=False, apply_modifiers=True,
                          forward_axis='Y', up_axis='Z')


def import_stl(path):
    before = set(bpy.data.objects)
    bpy.ops.wm.stl_import(filepath=path, global_scale=1.0, use_scene_unit=False,
                          forward_axis='Y', up_axis='Z')
    new = [o for o in bpy.data.objects if o not in before]
    return new[0]


# ------------------------------ profile probes -------------------------------
def probe_stations():
    A, B, R = LID_W / 2, LID_D / 2, LID_R
    cx, cy = A - R, B - R
    c45 = math.sqrt(0.5)
    hinge_out_x = -(HINGE_CAP_HALF + (A - R - HINGE_CAP_HALF) / 2)
    return [
        ('left/right side (y=0)', (A, 0.0), (1.0, 0.0), RIM_DEPTH_SIDE),
        ('front edge (x=-60)', (-60.0, -B), (0.0, -1.0), RIM_DEPTH_SIDE),
        ('front corner (45 deg)', (cx + R * c45, -cy - R * c45), (c45, -c45), RIM_DEPTH_SIDE),
        ('hinge edge, cap zone (x=-60)', (-60.0, B), (0.0, 1.0), RIM_DEPTH_HINGE),
        ('hinge edge, beside cap (x=%.0f)' % hinge_out_x, (hinge_out_x, B), (0.0, 1.0), RIM_DEPTH_HINGE),
        ('hinge corner (45 deg)', (cx + R * c45, cy + R * c45), (c45, c45),
         RIM_DEPTH_SIDE - (RIM_DEPTH_SIDE - RIM_DEPTH_HINGE) * 0.5),
    ]


def probe_profile(tree, L, n, z_ul, rim_depth):
    """Cast horizontal rays at 0.01 mm depth steps; returns clearance, clip and skirt numbers."""
    L, n = np.array(L), np.array(n)
    ds = np.arange(0.0025, 6.0, 0.005)
    ui, uo = np.full(len(ds), np.nan), np.full(len(ds), np.nan)
    for k, d in enumerate(ds):
        z = z_ul - d
        h = tree.ray_cast(Vector((L[0] - 4 * n[0], L[1] - 4 * n[1], z)), Vector((n[0], n[1], 0.0)), 12.0)
        if h[0] is not None:
            ui[k] = (np.array(h[0][:2]) - L) @ n
        h = tree.ray_cast(Vector((L[0] + 8 * n[0], L[1] + 8 * n[1], z)), Vector((-n[0], -n[1], 0.0)), 12.0)
        if h[0] is not None:
            uo[k] = (np.array(h[0][:2]) - L) @ n
    ok = ~np.isnan(ui)
    skirt = float(ds[ok].max())
    band = ok & (ds > 0.6) & (ds < min(1.8, skirt - 0.7))
    wall = float(np.median(ui[band]))
    below = ok & (ds > 0.5)                            # skip the inner fillet under the plate
    tip = float(np.min(ui[below]))
    clip = below & (ui <= tip + 0.02)
    top = float(ds[clip].min()) if clip.any() and tip < wall - 0.05 else float('nan')
    outer = float(np.median(uo[band]))
    return {'clearance': wall, 'wall': outer - wall, 'tip_u': tip, 'reach_under_lid': -tip,
            'clip_protrusion': wall - tip, 'clip_top_depth': top, 'clip_height': skirt - top,
            'gap_to_rim': top - rim_depth, 'skirt_depth': skirt, 'rim_depth': rim_depth}


def measure(V, F, z_ul, label):
    tree = BVHTree.FromPolygons([tuple(v) for v in V.tolist()], [tuple(f) for f in F.tolist()])
    m = {'label': label, 'outer_size': [float(x) for x in np.ptp(V[:, :2], axis=0)]}
    loops = slice_z(V, F, z_ul - 1.5 + 1.1e-4)
    cav = min(loops, key=lambda L: abs(poly_area(L)))
    w, d, r = loop_size_and_radius(cav)
    m['cavity'] = [w, d, r]
    ow, od, orad = loop_size_and_radius(max(loops, key=lambda L: abs(poly_area(L))))
    m['outer_corner_r'] = orad
    m['stations'] = {name: probe_profile(tree, L, n, z_ul, rim) for name, L, n, rim in probe_stations()}
    return m


# --------------------------------- previews ----------------------------------
def setup_render(samples, res, part_rgb=(0.10, 0.28, 0.55), part_rough=0.40):
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'
    sc.cycles.device = 'CPU'
    sc.cycles.samples = samples
    try:
        sc.cycles.use_denoising = True
    except AttributeError:
        pass
    sc.render.resolution_x, sc.render.resolution_y = res
    sc.render.resolution_percentage = 100
    sc.render.image_settings.file_format = 'PNG'
    sc.view_settings.view_transform = 'AgX'
    world = bpy.data.worlds.new('preview_world')
    sc.world = world
    try:
        world.use_nodes = True
    except AttributeError:
        pass
    bg = world.node_tree.nodes.get('Background')
    bg.inputs[0].default_value = (0.90, 0.92, 0.95, 1.0)
    bg.inputs[1].default_value = 0.45
    sun = bpy.data.lights.new('sun', 'SUN')
    sun.energy = 2.8
    sun.angle = math.radians(6)
    so = bpy.data.objects.new('sun', sun)
    so.rotation_euler = (math.radians(38), math.radians(10), math.radians(-35))
    sc.collection.objects.link(so)
    cam = bpy.data.cameras.new('cam')
    cam.lens = 50
    co = bpy.data.objects.new('cam', cam)
    sc.collection.objects.link(co)
    sc.camera = co

    def material(name, rgb, rough):
        mat = bpy.data.materials.new(name)
        try:
            mat.use_nodes = True
        except AttributeError:
            pass
        b = mat.node_tree.nodes.get('Principled BSDF')
        b.inputs['Base Color'].default_value = (*rgb, 1.0)
        b.inputs['Roughness'].default_value = rough
        return mat
    return co, material('petg', part_rgb, part_rough), material('ground', (0.55, 0.56, 0.58), 0.9)


def render_previews(parts, outdir, samples, res, **material):
    cam, m_part, m_ground = setup_render(samples, res, **material)
    sc = bpy.context.scene
    for o in sc.objects:                             # only the preview copies may show up
        if o.type == 'MESH':
            o.hide_render = True
    files = []
    for stem, me_src, inner_dir in parts:
        for view in ('outer', 'inner'):
            view_dir = Vector((0.52, -0.80, 0.62) if view == 'outer' else inner_dir).normalized()
            me = me_src.copy()
            if view == 'inner':                      # cavity facing the camera (print orientation)
                me.transform(Matrix.Rotation(math.pi, 4, 'Y'))
            co = np.array([v.co[:] for v in me.vertices])
            c = (co.max(0) + co.min(0)) / 2
            me.transform(Matrix.Translation((-c[0], -c[1], -co[:, 2].min())))
            me.materials.clear()
            me.materials.append(m_part)
            for poly in me.polygons:
                poly.material_index = 0
            ob = bpy.data.objects.new('preview', me)
            sc.collection.objects.link(ob)
            size = float(np.ptp(co[:, :2], axis=0).max())
            gme = bpy.data.meshes.new('ground')
            s = size * 3
            gme.from_pydata([(-s, -s, -0.02), (s, -s, -0.02), (s, s, -0.02), (-s, s, -0.02)], [], [(0, 1, 2, 3)])
            gme.materials.append(m_ground)
            gob = bpy.data.objects.new('ground', gme)
            sc.collection.objects.link(gob)
            corners = [Vector((x, y, z)) for x in (co[:, 0].min() - c[0], co[:, 0].max() - c[0])
                       for y in (co[:, 1].min() - c[1], co[:, 1].max() - c[1])
                       for z in (0.0, float(np.ptp(co[:, 2])))]
            target = Vector((0, 0, float(np.ptp(co[:, 2])) / 2))
            dist = size * 1.6
            for _ in range(6):
                cam.location = target + view_dir * dist
                cam.rotation_euler = (-view_dir).to_track_quat('-Z', 'Y').to_euler()
                bpy.context.view_layer.update()
                ext = max(max(abs(p.x - 0.5), abs(p.y - 0.5)) for p in (world_to_camera_view(sc, cam, q) for q in corners))
                dist *= ext / 0.44
            path = os.path.join(outdir, 'preview_%s_%s.png' % (stem, view))
            sc.render.filepath = path
            bpy.ops.render.render(write_still=True)
            files.append(path)
            bpy.data.objects.remove(ob, do_unlink=True)
            bpy.data.objects.remove(gob, do_unlink=True)
            bpy.data.meshes.remove(me)
            bpy.data.meshes.remove(gme)
            print('  rendered', os.path.basename(path))
    return files


# --------------------------------- reports -----------------------------------
def fmt(x, nd=2):
    return '-' if x is None or (isinstance(x, float) and math.isnan(x)) else ('%.*f' % (nd, x))


def dimensions_report(D, orig, new, z_ul, n_holes, path):
    lines = ['# Dimensions: original shell vs. Framework 13 Pro version', '',
             'Generated by `framework13pro_case.py`. All values in mm (+-0.005), measured on the meshes '
             '(original = one-piece object from the input 3MF; new = generated one-piece before '
             'SHRINK_COMP_XY scaling). Probe rays run horizontally at 0.005 mm depth steps; '
             '*u* is measured outward from the Pro lid\'s outer face (negative = under the lid).', '',
             '## Parameters used', '', '| parameter | value |', '|---|---|']
    for k in PARAM_NAMES:
        lines.append('| %s | %s |' % (k, D[k]))
    A, B = LID_W, LID_D
    lines += ['', '## Overall', '', '| quantity | original | new | Pro lid (CAD) |', '|---|---|---|---|',
              '| outer size W x D | %.2f x %.2f | %.2f x %.2f | - |' % (*orig['outer_size'], *new['outer_size']),
              '| cavity W x D (1.5 below lid top) | %.3f x %.3f | %.3f x %.3f | lid %.2f x %.2f |'
              % (orig['cavity'][0], orig['cavity'][1], new['cavity'][0], new['cavity'][1], A, B),
              '| cavity corner radius | %.2f | %.2f | lid R %.2f |' % (orig['cavity'][2], new['cavity'][2], LID_R),
              '| outer corner radius | %.2f | %.2f | - |' % (orig['outer_corner_r'], new['outer_corner_r']),
              '| clearance per side, width (left/right) | %+.3f | %+.3f | target 0.3-0.5 |'
              % ((orig['cavity'][0] - A) / 2, (new['cavity'][0] - A) / 2),
              '| clearance per side, depth (front/hinge) | %+.3f | %+.3f | target 0.3-0.5 |'
              % ((orig['cavity'][1] - B) / 2, (new['cavity'][1] - B) / 2),
              '| top plate thickness | %.3f | %.3f | - |' % (orig['plate_t'], D['PLATE_T']),
              '| hex holes in plate (kept unchanged) | %d | %d | - |' % (n_holes, n_holes),
              '| volume (cm^3) / PETG mass (g) | %.1f / %.0f | %.1f / %.0f | - |'
              % (orig['volume'] / 1000, orig['volume'] / 1000 * PETG_DENSITY, new['volume'] / 1000, new['volume'] / 1000 * PETG_DENSITY),
              '', '## Edge profile at each station', '',
              '| station | quantity | original | new |', '|---|---|---|---|']
    keys = [('clearance', 'wall inner face u (= clearance)'), ('wall', 'wall thickness'),
            ('clip_protrusion', 'clip protrusion from wall'), ('reach_under_lid', 'clip reach under lid (-tip u)'),
            ('clip_top_depth', 'clip top (bearing face) depth below lid top'), ('rim_depth', 'lid rim underside depth (CAD)'),
            ('gap_to_rim', 'clip top - rim underside'), ('clip_height', 'clip height'),
            ('skirt_depth', 'skirt depth below lid top')]
    for st in orig['stations']:
        for k, label in keys:
            lines.append('| %s | %s | %s | %s |' % (st, label, fmt(orig['stations'][st][k], 3), fmt(new['stations'][st][k], 3)))
    lines += ['', 'Clip tip vs. display bezel: the bezel face is %.2f inside the lid face just under the rim; '
              'new clip tip reaches %.2f, leaving %.2f.' % (BEZEL_INSET, D['CLIP_ENGAGE'], BEZEL_INSET - D['CLIP_ENGAGE']), '']
    if WARNINGS:
        lines += ['## Warnings', ''] + ['- ' + w for w in WARNINGS] + ['']
    open(path, 'w').write('\n'.join(lines))


def validation_report(checks, path):
    lines = ['# Mesh validation (exported STL files, re-imported)', '',
             'Units: 1 STL unit = 1 mm (exported with global_scale 1.0). Orientation: print-ready, outer face on the bed.', '',
             '| file | size X x Y x Z (mm) | triangles | watertight | non-manifold edges | boundary edges | '
             'flipped edges | degenerate faces | self-intersections | normals outward | shells | volume (cm^3) | PETG mass (g) | OK |',
             '|---|---|---|---|---|---|---|---|---|---|---|---|---|---|']
    for r in checks:
        lines.append('| %s | %.2f x %.2f x %.2f | %d | %s | %d | %d | %d | %d | %d | %s | %d | %.1f | %.0f | %s |' % (
            r['part'], *r['size_mm'], r['faces'], 'yes' if r['watertight'] else 'NO', r['non_manifold_edges'],
            r['boundary_edges'], r['flipped_edges'], r['degenerate_faces'], r['self_intersections'],
            'yes' if r['normals_outward'] else 'NO', r['shells'], r['volume_mm3'] / 1000, r['mass_g_petg'],
            'PASS' if r['ok'] else 'FAIL'))
    open(path, 'w').write('\n'.join(lines) + '\n')


# ----------------------------------- main ------------------------------------
def main():
    t0 = time.time()
    args = parse_args()
    stl_dir, snap_dir = os.path.join(args.out, 'stls'), os.path.join(args.out, 'snapshot')
    for d in (args.out, stl_dir, snap_dir):
        os.makedirs(d, exist_ok=True)
    P = resolve_params(args.set)
    print('input :', args.input)
    print('output:', args.out)

    objs = read_3mf_objects(args.input)
    oid, V0, F0 = find_onepiece(objs)
    V0, F0 = normalize_orientation(V0, F0)
    if edges_used_not_twice(F0):
        warn('the original one-piece mesh is not closed; measurements may be off')
    z_ul, z_top0, holes = plate_from_original(V0, F0)
    print('original one-piece: object %s, %d triangles, plate %.3f thick, %d hex holes'
          % (oid, len(F0), z_top0 - z_ul, len(holes)))
    if P['PLATE_T'] is None:
        P['PLATE_T'] = round(z_top0 - z_ul, 4)
    D = derived(P)
    check_params(D)

    V, F, info = build_shell(D, holes, z_ul)
    clear_scene()
    one = new_object('FW13Pro_shell_onepiece', V, F)
    outward_normals(one.data)
    print('built one-piece: %d stations x %d profile points, %d triangles'
          % (info['stations'], info['profile_points'], len(one.data.polygons)))

    # measurements before/after (design geometry, before any shrink scaling)
    print('measuring original and new profiles ...')
    orig = measure(V0, F0, z_ul, 'original')
    orig['plate_t'] = z_top0 - z_ul
    o_ob = new_object('orig_tmp', V0, F0, link=False)
    outward_normals(o_ob.data)
    orig['volume'] = check_mesh(o_ob.data, 'original')['volume_mm3']
    bpy.data.objects.remove(o_ob, do_unlink=True)
    Vn, Fn = mesh_arrays(one.data)
    new = measure(Vn, Fn, z_ul, 'new')
    new['volume'] = check_mesh(one.data, 'new')['volume_mm3']

    # shrink compensation (all parts)
    if D['SHRINK_COMP_XY'] != 1.0:
        one.data.transform(Matrix.Diagonal((D['SHRINK_COMP_XY'], D['SHRINK_COMP_XY'], 1.0, 1.0)))

    # split halves and test-fit corners
    hx, hy = D['out_half']
    hx, hy = hx * D['SHRINK_COMP_XY'], hy * D['SHRINK_COMP_XY']
    sx = D['SPLIT_X'] * D['SHRINK_COMP_XY']
    big = 1000.0
    left, right = ((-big, -big, -big), (sx, big, big)), ((sx, -big, -big), (big, big, big))
    # (part name, source part, cutter box, boolean operation)
    jobs = [
        ('FW13Pro_shell_split_left', 'FW13Pro_shell_onepiece', left, 'INTERSECT'),
        ('FW13Pro_shell_split_right', 'FW13Pro_shell_onepiece', right, 'INTERSECT'),
        ('FW13Pro_testfit_front_corner', 'FW13Pro_shell_onepiece',
         ((hx - D['TEST_SIZE'], -hy - 5, -big), (hx + 5, -hy + D['TEST_SIZE'], big)), 'INTERSECT'),
        ('FW13Pro_testfit_hinge_corner', 'FW13Pro_shell_onepiece',
         ((hx - D['TEST_SIZE'], hy - D['TEST_SIZE'], -big), (hx + 5, hy + 5, big)), 'INTERSECT'),
    ]
    if D['RING_BAND'] > 0:
        b = D['RING_BAND'] * D['SHRINK_COMP_XY']
        jobs += [
            ('FW13Pro_testfit_ring', 'FW13Pro_shell_onepiece', ((-hx + b, -hy + b, -big), (hx - b, hy - b, big)), 'DIFFERENCE'),
            ('FW13Pro_testfit_ring_left', 'FW13Pro_testfit_ring', left, 'INTERSECT'),
            ('FW13Pro_testfit_ring_right', 'FW13Pro_testfit_ring', right, 'INTERSECT'),
        ]
    made = {one.name: one}
    parts = [one]
    solver = None
    for name, src, (lo, hi), op in jobs:
        box = box_object('cutter', lo, hi)
        part, solver = boolean_copy(made[src], box, name, op)
        bpy.data.objects.remove(box, do_unlink=True)
        made[name] = part
        parts.append(part)
    print('booleans done with the %s solver' % solver)

    # export (print orientation) + validation of the written files
    z_top = z_ul + D['PLATE_T']
    checks = []
    for ob in parts:
        me = ob.data.copy()
        print_orientation(me, z_top)
        tmp = bpy.data.objects.new(ob.name + '_print', me)
        bpy.context.scene.collection.objects.link(tmp)
        path = os.path.join(stl_dir, ob.name + '.stl')
        export_stl(tmp, path)
        bpy.data.objects.remove(tmp, do_unlink=True)
        imp = import_stl(path)
        r = check_mesh(imp.data, os.path.basename(path))
        checks.append(r)
        imp_me = imp.data
        bpy.data.objects.remove(imp, do_unlink=True)
        bpy.data.meshes.remove(imp_me)
        print('  %-36s %s  %.2f x %.2f x %.2f mm  %.0f g  watertight=%s self-int=%d'
              % (os.path.basename(path), 'PASS' if r['ok'] else 'FAIL', *r['size_mm'], r['mass_g_petg'],
                 r['watertight'], r['self_intersections']))

    dimensions_report(D, orig, new, z_ul, len(holes), os.path.join(args.out, 'dimensions_report.md'))
    validation_report(checks, os.path.join(args.out, 'validation_report.md'))
    rep = {'parameters': {k: D[k] for k in PARAM_NAMES}, 'derived': {k: D[k] for k in ('lead', 'gusset', 'R_cav', 'R_out', 'out_half', 'x_lip_start')},
           'lid_reference': {'LID_W': LID_W, 'LID_D': LID_D, 'LID_R': LID_R, 'RIM_DEPTH_SIDE': RIM_DEPTH_SIDE,
                             'RIM_DEPTH_HINGE': RIM_DEPTH_HINGE, 'BEZEL_INSET': BEZEL_INSET, 'HINGE_CAP_HALF': HINGE_CAP_HALF},
           'case_frame': {'plate_underside_z': z_ul, 'plate_top_z': z_top,
                          'print_transform': 'x_print = -x + cx, y_print = y + cy, z_print = z_top - z (rotation 180 deg about Y, XY recentred per part)'},
           'original': orig, 'new': new, 'validation': checks, 'warnings': WARNINGS, 'blender': bpy.app.version_string}
    json.dump(rep, open(os.path.join(args.out, 'report.json'), 'w'), indent=1, default=float)

    if not args.no_render:
        print('rendering previews (Cycles CPU, %d samples) ...' % args.samples)
        res = tuple(int(x) for x in args.res.lower().split('x'))
        stems = {ob.name: ob.name.replace('FW13Pro_shell_', '').replace('FW13Pro_', '') for ob in parts}
        # camera for the inner view looks into the corner of the test pieces (walls on the far side)
        inner_dirs = {'testfit_front_corner': (0.52, 0.80, 0.62)}
        use_frame = [(stems[ob.name], ob.data, inner_dirs.get(stems[ob.name], (0.52, -0.80, 0.62))) for ob in parts]
        render_previews(use_frame, snap_dir, args.samples, res)

    bad = [r['part'] for r in checks if not r['ok']]
    print('done in %.0f s; %s' % (time.time() - t0, 'ALL MESHES PASS' if not bad else 'FAILED: ' + ', '.join(bad)))
    if WARNINGS:
        print('%d warning(s), see dimensions_report.md' % len(WARNINGS))
    if bad:
        sys.exit(1)


if __name__ == '__main__':
    main()
