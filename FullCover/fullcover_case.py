# -----------------------------------------------------------------------------
# Framework Laptop 13 Pro: parametric full covers for the lid and the base (Blender, headless)
#
#   blender --background --factory-startup --python FullCover/fullcover_case.py
#   blender --background --factory-startup --python FullCover/fullcover_case.py -- --no-render
#   blender --background --factory-startup --python FullCover/fullcover_case.py -- \
#           --set WALL_GRIP=0.20 --set NOTCH_WIDTH=24 --samples 48
#
# Input : base_reference.json (next to this script): the base's outer skin as a convex hull, with its
#         feet, ports and openings, measured on Framework's CAD by measure_base.py. The lid's edge
#         profile, the mesh checks and the preview renderer come from ../HexaCover/framework13pro_case.py,
#         whose lid numbers are measurements of the same CAD. Nothing is read from the MakerWorld 3MF,
#         so no MakerWorld geometry ends up in the STLs.
# Output: the folder this script lives in (./FullCover/): stls/ (print orientation),
#         snapshot/ (preview PNGs), validation_report.md, report.json
#
# What it builds
#   * the top cover: the HexaCover edge (clearance, snap clips, plain wall along the hinge cap) round a
#     solid plate of PLATE_T, with a finger notch in the front skirt;
#   * the bottom cover: a tray of BOT_T under the base, its walls up to WALL_TOP below the deck. It holds
#     by friction: the side walls lean in by WALL_GRIP, and the long rear foot goes through a slot
#     FOOT_GRIP narrower than the rubber. Openings for the feet, the air intake, the card-release buttons,
#     the expansion cards, the audio jack, the speakers and the card LEDs; shallow pockets over the screws;
#   * one test piece per cover: the top cover's perimeter ring and the bottom cover's frame.
#
# Frames
#   case frame (as in HexaCover; the STLs and previews start from it): X = width (left -, right +),
#   Y = depth (front -, hinge +), Z = up. Z = 0 is the lid's top face, so the deck top is Z = -LID_TOP_Y.
#   CAD frame (Framework's STEP and base_reference.json): x = X, y = Z + LID_TOP_Y (deck top y = 0),
#   z = LID_D/2 - Y (hinge edge z = 0, front edge z = LID_D). The bottom cover is built in the CAD frame.
# -----------------------------------------------------------------------------

# ============================== PARAMETERS ===================================
# Edit these and re-run (or override one-off with:  -- --set NAME=VALUE).

# top cover, edge: identical to HexaCover (see HexaCover/README.md for the fit check behind these numbers)
CLEARANCE         = 0.40   # gap per side, lid outer face -> cover inner wall (PETG snap fit: 0.3-0.5)
WALL_X            = 0.635  # left/right skirt wall thickness
WALL_Y            = 1.143  # front/hinge skirt wall thickness
PLATE_T           = 1.00   # solid top plate thickness (HexaCover keeps the original 1.27 with holes)
INNER_FILLET      = 0.254  # fillet radius where the wall meets the plate underside
OUTER_CORNER_R    = None   # plan-view outer corner radius; None = follow the cavity corner (about 8.3)
CLIP_ENGAGE       = 0.25   # how far the clip tip reaches under the lid (keep below the 0.30 bezel inset)
CLIP_GAP          = 0.10   # vertical gap between the clip's bearing face and the lid rim underside
CLIP_HEIGHT       = 0.50   # vertical thickness of the clip
CLIP_LEADIN       = 0.25   # 45 deg snap-on chamfer on the clip's lower inner edge
CLIP_GUSSET       = 0.40   # 45 deg print support under the clip, inside the clearance gap (0 = none)
HINGE_SKIRT_DEPTH = 3.20   # skirt depth below the lid top along the hinge cap (no clip there)
HINGE_LIP_MARGIN  = 0.50   # distance from the end of the hinge cap to where the hinge-corner clip starts
HINGE_LIP_RAMP    = 1.50   # length over which that clip fades in

# top cover: finger notch in the front skirt (centred) and the test ring
NOTCH_WIDTH       = 20.0   # notch width along the front edge (0 = no notch)
NOTCH_KEEP        = 1.0    # skirt left below the plate underside inside the notch (min 0.2)
NOTCH_RADIUS      = 1.5    # radius of the notch's two inner corners
NOTCH_CHAMFER     = 0.6    # 45 deg chamfer where the notch meets the skirt's bottom edge
RING_BAND         = 10.0   # test ring: plate band kept from the outer edge (0 = no ring)

# bottom cover: heights y from the deck top (y = 0, the base's flat bottom is y = -10.55),
# distances z from the hinge edge; the base itself is described by base_reference.json
BOT_T             = 1.00   # floor and wall thickness
BOT_CLEAR         = 0.10   # gap between the base and the cover's floor and walls (x 1.41 on 45 deg edges)
WALL_TOP          = -0.50  # height of the wall tops: just below the deck, clear of the closed lid
WALL_GRIP         = 0.15   # the side walls lean in: overlap with the base at the wall top, per side
WALL_GRIP_FROM    = -8.0   # height where the lean starts (the base's sides are vertical above -8.5)
REAR_Z            = 10.5   # rear edge of the cover, behind which the top cover swings when the lid opens
FOOT_GRIP         = 0.10   # the rear-foot slot is this much narrower than the rubber, per side
FOOT_CLEAR        = 0.30   # the front-foot holes are this much larger than the rubber, per side
CARD_CLEAR        = 0.30   # the floor under the expansion cards drops by this much
CARD_MARGIN       = 0.50   # the side openings for the cards run this far past each card bay
PORT_INSET        = 0.30   # at the card and jack openings the floor stops this far inside the base's side
JACK_OPENING      = 12.0   # width of the side opening at the audio jack
SPEAKER_MARGIN    = 1.0    # the speaker openings run this far past the grilles, at both ends and below
LED_HOLE_D        = 2.5    # holes in front of the card LEDs
BUTTON_HOLE_X     = 11.0   # holes under the card-release buttons: size across the laptop ...
BUTTON_HOLE_Z     = 10.0   # ... and along it
INTAKE_MARGIN     = 2.0    # the intake window runs this far past the slots
SCREW_POCKET_D    = 7.0    # pockets in the floor's inner face over the three screws under the cover
SCREW_POCKET_DEPTH = 0.40  # their depth under the screw heads
FRAME_BAND        = 12.0   # test frame: floor kept along the sides and the front (0 = no frame)
FRAME_REAR        = 37.0   # test frame: the whole floor is kept from REAR_Z to this z (the rear-foot slot)

SHRINK_COMP_XY    = 1.000  # XY scale applied to every exported part (e.g. 1.003 = +0.3 %); 1.0 = none

# ============================ BUILD SETTINGS =================================
N_NOTCH       = 8        # segments per notch corner
N_ROUND       = 12       # segments per quarter circle of the bottom cover's cut-outs
DIR_STEP      = 1.5      # deg between the sampled plane directions of the bottom cover's cavity and outer
OVERHANG_DEG  = 45.0     # the bottom cover's outer faces lean out by at most this much from vertical
LID_TOP_Y     = 5.10     # height of the lid's top face above the deck top (Pro CAD, lid closed)
HINGE_AXIS    = (4.25, -4.00)   # (z, y) of the display hinge axis (Pro CAD hinge assemblies)
FIT_SAMPLES   = 200000   # points sampled on the base's hull for the bottom cover's fit check
PETG_E_MPA    = 2000.0   # Young's modulus for the wall-grip estimate
PETG_MU       = 0.30     # PETG-on-aluminium friction for the wall-grip estimate
FINISH_RGB    = (0.10, 0.28, 0.55)   # preview colour (same blue as HexaCover) ...
FINISH_ROUGH  = 0.85                 # ... with a matte, textured-PEI finish

# -----------------------------------------------------------------------------
import bpy
import bmesh
import numpy as np
import math, os, sys, json, time, argparse, importlib.util
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
_spec = importlib.util.spec_from_file_location(
    'framework13pro_case', os.path.join(REPO, 'HexaCover', 'framework13pro_case.py'))
hc = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(hc)          # library import: HexaCover's main() does not run

TOP_PARAMS = ['CLEARANCE', 'WALL_X', 'WALL_Y', 'PLATE_T', 'INNER_FILLET', 'OUTER_CORNER_R',
              'CLIP_ENGAGE', 'CLIP_GAP', 'CLIP_HEIGHT', 'CLIP_LEADIN', 'CLIP_GUSSET',
              'HINGE_SKIRT_DEPTH', 'HINGE_LIP_MARGIN', 'HINGE_LIP_RAMP',
              'NOTCH_WIDTH', 'NOTCH_KEEP', 'NOTCH_RADIUS', 'NOTCH_CHAMFER', 'RING_BAND']
BOTTOM_PARAMS = ['BOT_T', 'BOT_CLEAR', 'WALL_TOP', 'WALL_GRIP', 'WALL_GRIP_FROM', 'REAR_Z',
                 'FOOT_GRIP', 'FOOT_CLEAR', 'CARD_CLEAR', 'CARD_MARGIN', 'PORT_INSET', 'JACK_OPENING',
                 'SPEAKER_MARGIN', 'LED_HOLE_D', 'BUTTON_HOLE_X', 'BUTTON_HOLE_Z', 'INTAKE_MARGIN',
                 'SCREW_POCKET_D', 'SCREW_POCKET_DEPTH', 'FRAME_BAND', 'FRAME_REAR']
PARAM_NAMES = TOP_PARAMS + BOTTOM_PARAMS + ['SHRINK_COMP_XY']
# CAD frame -> case frame: X = x, Y = LID_D/2 - z, Z = y - LID_TOP_Y (a rotation, no mirror)
CAD_TO_CASE = Matrix(((1, 0, 0, 0), (0, 0, -1, hc.LID_D / 2), (0, 1, 0, -LID_TOP_Y), (0, 0, 0, 1)))
warn = hc.warn


# ------------------------------- arguments -----------------------------------
def parse_args():
    argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    ap = argparse.ArgumentParser(prog='fullcover_case.py')
    ap.add_argument('--out', default=HERE, help='output folder (default: this script\'s folder)')
    ap.add_argument('--base', default=os.path.join(HERE, 'base_reference.json'), help='base reference data')
    ap.add_argument('--set', action='append', default=[], metavar='NAME=VALUE', help='override a parameter')
    ap.add_argument('--no-render', action='store_true', help='skip the PNG previews')
    ap.add_argument('--samples', type=int, default=32, help='Cycles samples per preview')
    ap.add_argument('--res', default='1600x1000', help='preview resolution WxH')
    return ap.parse_args(argv)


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


# =============================== TOP COVER ===================================
def top_derived(D):
    """Adds the cavity wall, the front skirt bottom and the notch depth to D (unscaled case frame)."""
    D['y_cav'] = hc.LID_D / 2 + D['CLEARANCE']                   # front/hinge cavity wall
    D['z_skirt_front'] = -(hc.RIM_DEPTH_SIDE + D['CLIP_GAP'] + D['CLIP_HEIGHT'])
    D['notch_y_inner'] = -hc.LID_D / 2 + max(0.6, D['CLIP_ENGAGE'] + 0.35)   # just past the clip tip
    return D


def check_top(D):
    if D['NOTCH_WIDTH'] > 0:
        depth = -D['z_skirt_front']
        if D['NOTCH_KEEP'] < 0.2:
            raise SystemExit('NOTCH_KEEP must be at least 0.2 (the cut must stay clear of the plate underside)')
        if D['NOTCH_KEEP'] + D['NOTCH_RADIUS'] + D['NOTCH_CHAMFER'] > depth - 0.2:
            raise SystemExit('NOTCH_KEEP + NOTCH_RADIUS + NOTCH_CHAMFER exceed the %.2f mm front skirt' % depth)
        if 2 * D['NOTCH_RADIUS'] > D['NOTCH_WIDTH'] - 1.0:
            raise SystemExit('NOTCH_RADIUS too large for NOTCH_WIDTH')
        if D['NOTCH_WIDTH'] / 2 + D['NOTCH_CHAMFER'] + 1.0 > hc.LID_W / 2 - hc.LID_R:
            raise SystemExit('the notch runs into the front corners')


def notch_polygon(D):
    """Notch cutter outline in the XZ plane (extruded along Y through the front skirt)."""
    w, R, ch = D['NOTCH_WIDTH'] / 2, D['NOTCH_RADIUS'], D['NOTCH_CHAMFER']
    zt, zb = -D['NOTCH_KEEP'], D['z_skirt_front']
    zl = zb - 5.0
    pts = [(-w - ch - 1.0, zl), (w + ch + 1.0, zl), (w + ch + 1.0, zb - 1.0), (w, zb + ch)]
    for a in np.linspace(0, math.pi / 2, N_NOTCH + 1):
        pts.append((w - R + R * math.cos(a), zt - R + R * math.sin(a)))
    for a in np.linspace(math.pi / 2, math.pi, N_NOTCH + 1):
        pts.append((-w + R + R * math.cos(a), zt - R + R * math.sin(a)))
    pts += [(-w, zb + ch), (-w - ch - 1.0, zb - 1.0)]
    return np.array(pts)


def build_top(D):
    """Top cover in the case frame: HexaCover edge round a solid plate, then the finger notch."""
    V, F, info = hc.build_shell(D, [], 0.0)
    raw = hc.new_object('top_raw', V, F)
    hc.outward_normals(raw.data)
    if D['NOTCH_WIDTH'] > 0:
        cutter = prism_object('notch_cutter', notch_polygon(D), -D['out_half'][1] - 5.0, D['notch_y_inner'], axis='y')
        top = cut(raw, cutter, 'FullCover_top')
    else:
        top = raw
        top.name = top.data.name = 'FullCover_top'
    print('built the top cover: %d stations x %d profile points, %d triangles'
          % (info['stations'], info['profile_points'], len(top.data.polygons)))
    return top


def lid_sweep(me, D):
    """Furthest z the top cover reaches, at the bottom cover's heights, while the lid opens from 0 to 180 deg."""
    V = np.array([v.co[:] for v in me.vertices])
    z, y = hc.LID_D / 2 - V[:, 1], V[:, 2] + LID_TOP_Y           # CAD frame
    keep = z < 30.0
    dz, dy = z[keep] - HINGE_AXIS[0], y[keep] - HINGE_AXIS[1]
    best = -math.inf
    for a in np.radians(np.arange(0.0, 180.01, 0.5)):              # opening = counter-clockwise in (z, y)
        zr = HINGE_AXIS[0] + dz * math.cos(a) - dy * math.sin(a)
        yr = HINGE_AXIS[1] + dz * math.sin(a) + dy * math.cos(a)
        m = (yr >= D['y_under']) & (yr <= D['WALL_TOP'])
        if m.any():
            best = max(best, float(zr[m].max()))
    return best


# ============================== BOTTOM COVER =================================
def bottom_derived(D, F):
    """Bottom cover sizes (CAD frame) and the wall-grip estimate."""
    c0 = D['BOT_CLEAR']
    D['x_wall'] = F['side_wall_x']                         # the base's side faces
    D['y_floor'] = F['bottom_y'] - c0                      # floor top, under the base's flat bottom
    D['y_under'] = D['y_floor'] - D['BOT_T']               # floor underside, on the print bed
    D['x_out'] = D['x_wall'] + c0 + D['BOT_T']             # side walls' outer face (below the lean)
    D['z_out'] = F['front_z'] + c0 + D['BOT_T']            # front wall's outer face
    rise = D['WALL_TOP'] - D['WALL_GRIP_FROM']
    D['lean_k'] = (c0 + D['WALL_GRIP']) / rise if rise > 0 else 0.0
    D['grip_contact_y'] = D['WALL_GRIP_FROM'] + c0 / D['lean_k'] if D['lean_k'] > 0 else D['WALL_TOP']
    L = D['WALL_TOP'] - D['y_under']                       # each side wall: a cantilever from the floor
    D['wall_height'] = L
    D['grip_strain'] = 1.5 * D['BOT_T'] * max(D['WALL_GRIP'], 0.0) / L ** 2
    D['grip_N_per_mm'] = 3 * PETG_E_MPA * (D['BOT_T'] ** 3 / 12.0) * max(D['WALL_GRIP'], 0.0) / L ** 3
    return D


def check_bottom(D, F):
    if D['BOT_T'] < 0.6:
        raise SystemExit('BOT_T below 0.6 mm')
    if D['BOT_CLEAR'] < 0:
        raise SystemExit('BOT_CLEAR must be >= 0')
    if not D['WALL_GRIP_FROM'] + 2.0 <= D['WALL_TOP'] <= F['deck_y'] - 0.2:
        raise SystemExit('WALL_TOP must lie between WALL_GRIP_FROM + 2 and 0.2 below the deck')
    if D['REAR_Z'] < F['hull_z_cut'] + 0.5:
        raise SystemExit('REAR_Z must be at least %.1f: the base reference starts at z = %.1f'
                         % (F['hull_z_cut'] + 0.5, F['hull_z_cut']))
    if D['grip_contact_y'] < -8.5:
        warn('the side walls touch the base from y = %.2f, below -8.5 where its sides start to curve in'
             % D['grip_contact_y'])
    if not 0.0 <= D['WALL_GRIP'] <= 0.4:
        warn('WALL_GRIP %.2f is outside 0-0.4 mm' % D['WALL_GRIP'])
    if not 0.0 <= D['FOOT_GRIP'] <= 0.3:
        warn('FOOT_GRIP %.2f is outside 0-0.3 mm' % D['FOOT_GRIP'])
    if D['FOOT_CLEAR'] < 0.1:
        warn('FOOT_CLEAR below 0.1 mm: the front feet may catch on their holes')
    if D['CARD_CLEAR'] < 0 or D['CARD_CLEAR'] > D['BOT_T'] - 0.5:
        raise SystemExit('CARD_CLEAR must leave at least 0.5 mm of floor under the cards')
    if D['SCREW_POCKET_DEPTH'] < 0 or D['SCREW_POCKET_DEPTH'] > D['BOT_T'] - 0.4:
        raise SystemExit('SCREW_POCKET_DEPTH must leave at least 0.4 mm of floor')
    jack = F['side_openings'].get('left', {}).get('audio_jack')
    if jack and D['JACK_OPENING'] < jack['d'] + 3.0:
        warn('JACK_OPENING is narrower than a typical 3.5 mm plug body')
    if 0 < D['FRAME_BAND'] < 5.0:
        raise SystemExit('FRAME_BAND must be at least 5 mm (or 0)')
    if D['FRAME_BAND'] > 0 and not D['REAR_Z'] + 10.0 < D['FRAME_REAR'] < D['z_out'] - D['FRAME_BAND'] - 20.0:
        raise SystemExit('FRAME_REAR out of range')


def sphere_directions(el_lo, el_hi):
    """Unit vectors about DIR_STEP deg apart, in rings of elevation from el_hi down to el_lo (deg,
    negative = down; a pole is one direction). x = across, y = up, z = along the laptop."""
    out = []
    n_el = max(1, int(math.ceil((el_hi - el_lo) / DIR_STEP)))
    for e in np.linspace(el_hi, el_lo, n_el + 1):
        ce, se = math.cos(math.radians(e)), math.sin(math.radians(e))
        if ce < 1e-9:
            out.append(np.array([[0.0, se, 0.0]]))
            continue
        n_az = max(8, int(round(360.0 * ce / DIR_STEP)))
        a = np.arange(n_az) * (2 * math.pi / n_az)
        out.append(np.c_[ce * np.cos(a), np.full(n_az, se), ce * np.sin(a)])
    return np.vstack(out)


def unique_directions(N, tol=1e-7):
    """Unit rows of N without repeats (rows closer than about tol count as the same)."""
    N = N / np.linalg.norm(N, axis=1)[:, None]
    _, i = np.unique(np.round(N / tol).astype(np.int64), axis=0, return_index=True)
    return N[np.sort(i)]


def support(V, N, chunk=256):
    """Support function of the point set V in the directions N: max over V of v . n."""
    out = np.empty(len(N))
    for i in range(0, len(N), chunk):
        out[i:i + chunk] = (V @ N[i:i + chunk].T).max(0)
    return out


class ConvexPolytope:
    """Convex polytope kept as polygon faces in float64 and cut down by one half-space n . p <= d at a time.

    A cut visits only the faces that touch a vertex beyond the plane and closes the hole with one face in
    the plane, so thousands of planes take seconds. The bottom cover's solids are built this way, not with
    Blender's convex-hull operator, which leaves out points close to the surface and so loses real detail
    on the gently curved parts of the base."""
    EPS = 1e-5               # a vertex this close to a plane counts as on it

    def __init__(self, lo, hi):
        lo, hi = np.asarray(lo, float), np.asarray(hi, float)
        self.P = np.array([[(hi if i else lo)[0], (hi if j else lo)[1], (hi if k else lo)[2]]
                           for i in (0, 1) for j in (0, 1) for k in (0, 1)])
        self.alive = np.ones(8, bool)
        self.faces, self.tag, self.vf, self.next_face = {}, {}, {v: set() for v in range(8)}, 0
        for axis in range(3):
            for side in (0, 1):
                loop = [v for v in range(8) if (v >> (2 - axis)) & 1 == side]
                loop = [loop[0], loop[1], loop[3], loop[2]]
                Q = self.P[loop]
                if np.cross(Q, np.roll(Q, -1, axis=0)).sum(0)[axis] * (1 if side else -1) < 0:
                    loop = loop[::-1]
                self._add_face(loop, -1)

    def _add_face(self, loop, tag):
        f = self.next_face
        self.next_face += 1
        self.faces[f], self.tag[f] = loop, tag
        for v in loop:
            self.vf[v].add(f)

    def _drop_face(self, f):
        for v in self.faces.pop(f):
            self.vf[v].discard(f)
        del self.tag[f]

    def clip(self, n, d, tag=-1):
        """Keep the part with n . p <= d. Returns True if the plane cut anything off."""
        eps, P = self.EPS, self.P
        dist = P @ n - d
        out = np.flatnonzero((dist > eps) & self.alive)
        if not len(out):
            return False
        n0 = len(P)
        affected = set()
        for v in out.tolist():
            affected.update(self.vf[v])
        new_pts, edge_v = [], {}

        def on(v):
            return v >= n0 or -eps <= dist[v] <= eps

        def crossing(a, b):
            key = (a, b) if a < b else (b, a)
            v = edge_v.get(key)
            if v is None:
                t = dist[a] / (dist[a] - dist[b])
                new_pts.append(P[a] + t * (P[b] - P[a]))
                v = edge_v[key] = n0 + len(new_pts) - 1
            return v
        loops = {}
        for f in affected:
            loop, nl = self.faces[f], []
            m = len(loop)
            for i in range(m):
                a, b = loop[i], loop[(i + 1) % m]
                da, db = dist[a], dist[b]
                if da <= eps:
                    nl.append(a)
                if (da < -eps and db > eps) or (da > eps and db < -eps):
                    nl.append(crossing(a, b))
            loops[f] = nl
        if new_pts:
            self.P = np.vstack([P, new_pts])
            self.alive = np.r_[self.alive, np.ones(len(new_pts), bool)]
            for v in range(n0, len(self.P)):
                self.vf[v] = set()
        tags = {f: self.tag[f] for f in loops}
        for f in loops:
            self._drop_face(f)
        for f, nl in loops.items():                  # faces left with area keep their number and plane
            if len(nl) >= 3 and not all(on(v) for v in nl):
                self.faces[f], self.tag[f] = nl, tags[f]
                for v in nl:
                    self.vf[v].add(f)
        # the new face: its edges are the edges in the plane that lost their twin
        touching = set()
        for v in np.flatnonzero((np.abs(dist) <= eps) & self.alive[:n0]).tolist():
            touching.update(self.vf[v])
        for f in loops:
            if f in self.faces:
                touching.add(f)
        half = set()
        for f in touching:
            loop = self.faces[f]
            m = len(loop)
            for i in range(m):
                a, b = loop[i], loop[(i + 1) % m]
                if on(a) and on(b):
                    half.add((a, b))
        cap_next = {}
        for a, b in half:
            if (b, a) not in half:
                if b in cap_next:
                    raise RuntimeError('polytope cut: the new face is not a simple loop')
                cap_next[b] = a
        if cap_next:
            start = next(iter(cap_next))
            cap, v = [start], cap_next[start]
            while v != start:
                cap.append(v)
                v = cap_next.get(v)
                if v is None or len(cap) > len(cap_next):
                    raise RuntimeError('polytope cut: the new face does not close')
            if len(cap) != len(cap_next):
                raise RuntimeError('polytope cut: the new face is split')
            self._add_face(cap, tag)
        self.alive[out] = False
        for v in out.tolist():
            del self.vf[v]
        if len(self.P) > 2 * len(self.vf) + 2000:
            self._compact()
        return True

    def _compact(self):
        used = sorted({v for loop in self.faces.values() for v in loop})
        remap = {v: i for i, v in enumerate(used)}
        self.P = self.P[used]
        self.alive = np.ones(len(used), bool)
        self.faces = {f: [remap[v] for v in loop] for f, loop in self.faces.items()}
        self.vf = {i: set() for i in range(len(used))}
        for f, loop in self.faces.items():
            for v in loop:
                self.vf[v].add(f)

    def vertices(self):
        self._compact()
        return self.P.copy()

    def face_tags(self):
        return sorted(set(self.tag.values()))

    def to_object(self, name):
        self._compact()
        me = bpy.data.meshes.new(name)
        me.from_pydata(self.P.tolist(), [], list(self.faces.values()))
        me.update()
        clean_mesh(me)
        ob = bpy.data.objects.new(name, me)
        bpy.context.scene.collection.objects.link(ob)
        return ob


def halfspace_object(N, d, lo, hi, name, keep=(), min_area=1e-3, seed=7):
    """Mesh object of {p : N p <= d}, cut out of the box lo..hi, planes in shuffled order (fewer, smaller cuts).

    A second pass leaves out the planes whose face came out smaller than min_area mm^2 (slivers between
    nearly parallel planes), except those listed in keep; this enlarges the solid by a few microns at most.
    Returns the object and the polytope (exact vertices, and which planes made its faces)."""
    t = time.time()
    order = np.random.default_rng(seed).permutation(len(N))
    use, keep = np.ones(len(N), bool), set(int(i) for i in keep)
    for rnd in (0, 1):
        poly = ConvexPolytope(lo, hi)
        for i in order[use[order]]:
            poly.clip(N[i], d[i], int(i))
        if rnd:
            break
        area = {}
        for f, loop in poly.faces.items():
            Q = poly.P[loop]
            area[poly.tag[f]] = max(area.get(poly.tag[f], 0.0), 0.5 * np.linalg.norm(np.cross(Q, np.roll(Q, -1, 0)).sum(0)))
        use[:] = False
        for tg, ar in area.items():
            if tg >= 0 and (ar >= min_area or tg in keep):
                use[tg] = True
        use[list(keep)] = True
    V = poly.vertices()
    over = float(max(0.0, (V @ N.T - d).max()))
    ob = poly.to_object(name)
    print('  %s: %d planes, %d make faces, %d faces, %d triangles; at most %.4f mm past a plane left out (%.1f s)'
          % (name, len(N), use.sum(), len(poly.faces), len(ob.data.polygons), over, time.time() - t))
    return ob, poly


def clean_mesh(me, merge=1e-3):
    """Weld vertices closer than merge (mm), drop what that leaves degenerate and flip collinear triangles:
    the STL stores float32, about 2e-5 mm at this size, so slivers thinner than that would collapse."""
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=merge)
    bmesh.ops.dissolve_degenerate(bm, edges=bm.edges[:], dist=merge)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
    bm.to_mesh(me)
    bm.free()
    hc.fix_slivers(me)
    hc.outward_normals(me)


def rounded_rect(u0, u1, v0, v1, r, n=N_ROUND):
    """Rectangle with corner radius r (clamped to half the short side, which gives a stadium), CCW."""
    r = min(r, 0.5 * (u1 - u0), 0.5 * (v1 - v0))
    pts = []
    for cu, cv, a0 in ((u1 - r, v0 + r, -90.0), (u1 - r, v1 - r, 0.0), (u0 + r, v1 - r, 90.0), (u0 + r, v0 + r, 180.0)):
        for k in range(n + 1):
            a = math.radians(a0 + 90.0 * k / n)
            pts.append((cu + r * math.cos(a), cv + r * math.sin(a)))
    P = np.array(pts)
    return P[np.linalg.norm(P - np.roll(P, -1, axis=0), axis=1) > 1e-9]


def circle(cu, cv, r, n=4 * N_ROUND):
    a = np.arange(n) * (2 * math.pi / n)
    return np.c_[cu + r * np.cos(a), cv + r * np.sin(a)]


def foot_section(foot, y):
    """Plan size (x0, x1, z0, z1) of a foot's rubber at height y, from the measured sections."""
    S = np.array(foot['sections_y_x0_x1_z0_z1'])
    order = np.argsort(S[:, 0])
    return [float(np.interp(y, S[order, 0], S[order, k])) for k in (1, 2, 3, 4)]


def floor_height(bvh, x, z):
    """Height of the cavity's floor at (x, z): first hit of a ray cast up from below the cover."""
    loc, _, _, _ = bvh.ray_cast(Vector((x, -50.0, z)), Vector((0.0, 1.0, 0.0)))
    if loc is None:
        raise RuntimeError('no cavity floor at x = %.1f, z = %.1f' % (x, z))
    return float(loc.y)


def build_bottom(D, F, H, Ht):
    """Bottom cover and its test frame in the CAD frame. Returns (cover, frame or None, info)."""
    t0 = time.time()
    T, c0 = D['BOT_T'], D['BOT_CLEAR']
    # cavity: the base's hull grown by a cube of half-size BOT_CLEAR (0.10 on faces that face sideways or
    # down, 0.14 on 45 deg edges) and stretched 5 mm up so it opens the top; then the side walls lean in.
    # Its planes: one per face direction of the hull (exact on the hull's flat faces) and a sphere of
    # directions every DIR_STEP deg (the rounded parts, to within a few microns).
    k = D['lean_k']
    q = math.hypot(1.0, k)
    lean_N = np.array([[1.0 / q, k / q, 0.0], [-1.0 / q, k / q, 0.0]])
    lean_d = np.full(2, (D['x_wall'] + c0 + k * D['WALL_GRIP_FROM']) / q)
    a, b, c = (H[Ht[:, i]] for i in range(3))
    Nf = np.cross(b - a, c - a)
    Nf = Nf[np.linalg.norm(Nf, axis=1) > 1e-6]
    N = unique_directions(np.vstack([sphere_directions(-90.0, 90.0), Nf]))
    d = support(H, N) + c0 * np.abs(N).sum(1) + 5.0 * np.maximum(N[:, 1], 0.0)
    N, d = np.vstack([N, lean_N]), np.r_[d, lean_d]
    cav, cpoly = halfspace_object(N, d, H.min(0) - 2.0, H.max(0) + (2.0, 7.0, 2.0), 'bottom_cavity',
                                  keep=(len(N) - 2, len(N) - 1))
    Vc = cpoly.vertices()
    Vm, Fm = hc.mesh_arrays(cav.data)
    bvh = BVHTree.FromPolygons([tuple(p) for p in Vm.tolist()], [tuple(f) for f in Fm.tolist()])
    # outer: the cavity grown by BOT_T in every direction at most OVERHANG_DEG below horizontal (its own face
    # directions and a sphere of directions), then cut by the floor's underside, so no outer face is flatter
    # than that from vertical; then the rear edge, the wall tops and the lean of the side walls
    Nc = N[[t for t in cpoly.face_tags() if t >= 0]]
    s45 = math.sin(math.radians(-OVERHANG_DEG))
    No = unique_directions(np.vstack([sphere_directions(-OVERHANG_DEG, 90.0), Nc[Nc[:, 1] >= s45 - 1e-9]]))
    do = support(Vc, No) + T
    No = np.vstack([No, [[0.0, -1.0, 0.0], [0.0, 1.0, 0.0], [0.0, 0.0, -1.0]], lean_N])
    do = np.r_[do, -D['y_under'], D['WALL_TOP'], -D['REAR_Z'], lean_d + T]
    out, _ = halfspace_object(No, do, Vc.min(0) - 3.0, Vc.max(0) + 3.0, 'bottom_outer',
                              keep=range(len(No) - 5, len(No)))
    cover = cut(out, cav, 'FullCover_bottom')

    yb, yt = D['y_under'] - 2.0, D['WALL_TOP'] + 2.0         # through the floor ... above the walls
    xo, xp = D['x_out'] + 2.0, D['x_wall'] - D['PORT_INSET']
    jobs = []                                                 # (label, cutter object)
    slots = {}
    for i, foot in enumerate(F['feet']):                      # feet: grip slot (rear) or clear holes (front)
        x0, x1, z0, z1 = foot_section(foot, D['y_floor'])
        g = -D['FOOT_GRIP'] if foot['kind'] == 'rear' else D['FOOT_CLEAR']
        slots['%s foot %d' % (foot['kind'], i)] = {'rubber_at_floor': [x1 - x0, z1 - z0],
                                                     'opening': [x1 - x0 + 2 * g, z1 - z0 + 2 * g]}
        P = rounded_rect(x0 - g, x1 + g, z0 - g, z1 + g, 1e9)
        jobs.append(('%s foot' % foot['kind'], prism_object('foot', P, yb, D['y_floor'] + 1.0, axis='y')))
    for b in F['release_buttons']:
        cx, cz = 0.5 * sum(b['x']), 0.5 * sum(b['z'])
        P = rounded_rect(cx - D['BUTTON_HOLE_X'] / 2, cx + D['BUTTON_HOLE_X'] / 2,
                         cz - D['BUTTON_HOLE_Z'] / 2, cz + D['BUTTON_HOLE_Z'] / 2, 2.0)
        jobs.append(('release button', prism_object('button', P, yb, D['y_floor'] + 1.0, axis='y')))
    s, m = F['intake_slots'], D['INTAKE_MARGIN']
    P = rounded_rect(s['x'][0] - m, s['x'][1] + m, s['z'][0] - m, s['z'][1] + m, 2.0)
    jobs.append(('intake window', prism_object('intake', P, yb, D['y_floor'] + 1.0, axis='y')))
    pockets = []
    for sc in F['screws_under_cover']:
        head = np.vstack([circle(sc['x'], sc['z'], sc['hole_d'] / 2, 16), [[sc['x'], sc['z']]]])
        ys = [floor_height(bvh, px, pz) for px, pz in head]
        y0 = min(ys) - D['SCREW_POCKET_DEPTH']
        pockets.append({'x': sc['x'], 'z': sc['z'], 'bottom_y': y0, 'floor_left': y0 - D['y_under']})
        P = circle(sc['x'], sc['z'], D['SCREW_POCKET_D'] / 2)
        jobs.append(('screw pocket', prism_object('pocket', P, y0, max(ys) + 2.0, axis='y')))
    for bay in F['card_bays']:                                # cards: floor drop + side opening
        sg = 1.0 if bay['side'] == 'right' else -1.0
        z0, z1 = bay['z'][0] - D['CARD_MARGIN'], bay['z'][1] + D['CARD_MARGIN']
        xi = bay['skin_edge_abs_x'] - 1.0
        drop = hc.box_object('bay_drop', (min(sg * xi, sg * xo), F['bottom_y'] - D['CARD_CLEAR'], z0),
                             (max(sg * xi, sg * xo), yt, z1))
        side = hc.box_object('bay_side', (min(sg * xp, sg * xo), yb, z0), (max(sg * xp, sg * xo), yt, z1))
        jobs += [('card bay', drop), ('card bay', side)]
    for name, op in F['side_openings'].items():
        sg = 1.0 if name == 'right' else -1.0
        xa, xb = sorted((sg * (D['x_wall'] - 1.5), sg * xo))
        if 'audio_jack' in op:
            j = op['audio_jack']
            jobs.append(('audio jack', hc.box_object('jack', (min(sg * xp, sg * xo), yb, j['z'] - D['JACK_OPENING'] / 2),
                                                     (max(sg * xp, sg * xo), yt, j['z'] + D['JACK_OPENING'] / 2))))
        if 'speaker' in op:
            sp, m = op['speaker'], D['SPEAKER_MARGIN']
            P = rounded_rect(sp['z'][0] - m, sp['z'][1] + m, sp['y'][0] - m, yt + 5.0, 1.0)
            jobs.append(('speaker', prism_object('speaker', P, xa, xb, axis='x')))
        if 'led' in op:
            P = circle(op['led']['z'], op['led']['y'], D['LED_HOLE_D'] / 2)
            jobs.append(('LED', prism_object('led', P, xa, xb, axis='x')))
    for label, cutter in jobs:
        cover = cut(cover, cutter, 'FullCover_bottom')
    clean_mesh(cover.data)
    frame = None
    if D['FRAME_BAND'] > 0:
        B = D['FRAME_BAND']
        P = rounded_rect(-(D['x_out'] - B), D['x_out'] - B, D['FRAME_REAR'], D['z_out'] - B, 5.0)
        window = prism_object('frame_window', P, yb, yt, axis='y')
        frame, _ = hc.boolean_copy(cover, window, 'FullCover_bottom_testframe', 'DIFFERENCE')
        clean_mesh(frame.data)
        remove(window)
    info = {'cavity_planes': len(N), 'outer_planes': len(No), 'cut_outs': [l for l, _ in jobs],
            'foot_openings': slots, 'screw_pockets': pockets, 'seconds': time.time() - t0}
    print('built the bottom cover: %d cut-outs, %d triangles (%.0f s)'
          % (len(jobs), len(cover.data.polygons), info['seconds']))
    return cover, frame, info


def hull_object(H, Ht, name):
    """The base's convex hull as a mesh object (CAD frame), from base_reference.json: fit check and stand-in."""
    ob = hc.new_object(name, H, Ht)
    hc.outward_normals(ob.data)
    return ob


def bottom_fit_check(cover, base, D, n=FIT_SAMPLES, seed=1):
    """Sample the base's hull and measure each point against the cover: depth inside its material, or gap.

    Only the side walls' lean may reach into the base (up to WALL_GRIP); everywhere else the gap
    should be at least BOT_CLEAR."""
    V, Fc = hc.mesh_arrays(base.data)
    Tr = V[Fc]
    area = 0.5 * np.linalg.norm(np.cross(Tr[:, 1] - Tr[:, 0], Tr[:, 2] - Tr[:, 0]), axis=1)
    rng = np.random.default_rng(seed)
    pick = rng.choice(len(Tr), size=n, p=area / area.sum())
    u, v = rng.random(n), rng.random(n)
    flip = u + v > 1
    u[flip], v[flip] = 1 - u[flip], 1 - v[flip]
    S = Tr[pick, 0] + u[:, None] * (Tr[pick, 1] - Tr[pick, 0]) + v[:, None] * (Tr[pick, 2] - Tr[pick, 0])
    Vb, Fb = hc.mesh_arrays(cover.data)
    bvh = BVHTree.FromPolygons([tuple(p) for p in Vb.tolist()], [tuple(f) for f in Fb.tolist()])
    sd = np.full(n, np.nan)                  # signed distance to the cover: < 0 inside its material
    ray = Vector((0.0123, 1.0, 0.0371)).normalized()
    for i, p in enumerate(S):
        pv = Vector(p)
        loc, nrm, _, dist = bvh.find_nearest(pv, 3.0)
        if loc is None:
            continue
        inside = False
        if (pv - loc).dot(nrm) < 0:          # confirm by ray parity: the nearest face misleads at sharp edges
            hits, o = 0, pv
            while True:
                h = bvh.ray_cast(o, ray)
                if h[0] is None:
                    break
                hits += 1
                o = h[0] + ray * 1e-5
            inside = hits % 2 == 1
        sd[i] = -dist if inside else dist
    near = ~np.isnan(sd)
    inside = near & (sd < -1e-4)
    lean = (np.abs(S[:, 0]) > D['x_wall'] - 0.5) & (S[:, 1] > D['WALL_GRIP_FROM'])   # the leaning side walls
    gap = near & ~inside & ~lean
    r = {'samples': n, 'near_cover': int(near.sum()), 'inside': int(inside.sum()),
         'max_depth': float(-sd[inside].min()) if inside.any() else 0.0,
         'min_gap': float(sd[gap].min()) if gap.any() else math.nan,
         'outside_lean_zone': int(inside.sum() - (inside & lean).sum())}
    if inside.any():
        P = S[inside]
        r['inside_abs_x'] = [float(np.abs(P[:, 0]).min()), float(np.abs(P[:, 0]).max())]
        r['inside_y'] = [float(P[:, 1].min()), float(P[:, 1].max())]
    print('  fit check: %d of %d hull points within 3 mm of the cover; %d inside its material (deepest %.3f mm'
          '%s), smallest gap away from the leaning walls %.3f mm'
          % (r['near_cover'], n, r['inside'], r['max_depth'],
             ', at |x| %.2f-%.2f, y %.2f to %.2f' % (*r['inside_abs_x'], *r['inside_y']) if inside.any() else '',
             r['min_gap']))
    return r


# ============================= SHARED HELPERS ================================
def remove(ob):
    me = ob.data
    bpy.data.objects.remove(ob, do_unlink=True)
    if me is not None and me.users == 0:
        bpy.data.meshes.remove(me)


def cut(ob, cutter, name):
    """ob minus cutter, as a new object called name; both inputs are deleted."""
    res, _ = hc.boolean_copy(ob, cutter, name + '_new', 'DIFFERENCE')
    remove(ob)
    remove(cutter)
    res.name = res.data.name = name
    return res


def prism_object(name, poly, lo, hi, axis='z'):
    """Closed prism from a simple 2D polygon extruded from lo to hi along an axis:
    'z': polygon in (X, Y); 'y': polygon in (X, Z); 'x': polygon in (Z, Y)."""
    P = np.asarray(poly, float)
    if hc.poly_area(P) < 0:
        P = P[::-1]
    tris = hc.fill_plate(P, [])
    n = len(P)
    lo, hi = min(lo, hi), max(lo, hi)

    def lift(w):
        W = np.full(n, float(w))
        return {'z': np.c_[P[:, 0], P[:, 1], W], 'y': np.c_[P[:, 0], W, P[:, 1]], 'x': np.c_[W, P[:, 1], P[:, 0]]}[axis]
    i = np.arange(n)
    j = (i + 1) % n
    V = np.vstack([lift(lo), lift(hi)])
    F = np.vstack([tris[:, ::-1], tris + n, np.c_[i, j, j + n], np.c_[i, j + n, i + n]])
    ob = hc.new_object(name, V, F)
    hc.outward_normals(ob.data)
    r = hc.check_mesh(ob.data, name)
    if not r['watertight'] or r['self_intersections']:
        raise RuntimeError('cutter %s is not a clean solid' % name)
    return ob


def rrect(hx, hy, r, n=16):
    pts = []
    for cx, cy, a0 in ((hx - r, -hy + r, -90), (hx - r, hy - r, 0), (-hx + r, hy - r, 90), (-hx + r, -hy + r, 180)):
        for k in range(n + 1):
            a = math.radians(a0 + 90.0 * k / n)
            pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return np.array(pts)


def bottom_print_orientation(me):
    """Floor on the bed (the case frame already has the cavity up): lift so min Z = 0, centre XY."""
    co = np.array([v.co[:] for v in me.vertices])
    c = (co.max(0) + co.min(0)) / 2
    me.transform(Matrix.Translation((-c[0], -c[1], -co[:, 2].min())))
    me.update()


# --------------------------------- previews ----------------------------------
def render_closeups(shots, outdir, samples, res):
    """Close-up stills: shots = [(stem, [(mesh, offset, material_name)], target, view_dir, view_width)]."""
    sc = bpy.context.scene
    if sc.camera is None:
        hc.setup_render(samples, res, part_rgb=FINISH_RGB, part_rough=FINISH_ROUGH)
    cam = sc.camera
    mats = {m.name: m for m in bpy.data.materials}

    def material(name, rgb, rough):
        if name in mats:
            return mats[name]
        m = bpy.data.materials.new(name)
        m.use_nodes = True
        bsdf = m.node_tree.nodes.get('Principled BSDF')
        bsdf.inputs['Base Color'].default_value = (*rgb, 1.0)
        bsdf.inputs['Roughness'].default_value = rough
        mats[name] = m
        return m
    material('lid', (0.62, 0.63, 0.65), 0.35)
    material('bezel', (0.03, 0.03, 0.035), 0.5)
    for o in sc.objects:
        if o.type == 'MESH':
            o.hide_render = True
    files = []
    for stem, items, target, view_dir, width in shots:
        temp, zmin = [], 1e9
        for me_src, offset, mat in items:
            me = me_src.copy()
            me.transform(Matrix.Translation(offset))
            me.materials.clear()
            me.materials.append(mats[mat])
            for poly in me.polygons:
                poly.material_index = 0
            zmin = min(zmin, min(v.co.z for v in me.vertices))
            ob = bpy.data.objects.new('closeup', me)
            sc.collection.objects.link(ob)
            temp.append(ob)
        gme = bpy.data.meshes.new('ground')
        s, zg = 2000.0, zmin - 0.02
        gme.from_pydata([(-s, -s, zg), (s, -s, zg), (s, s, zg), (-s, s, zg)], [], [(0, 1, 2, 3)])
        gme.materials.append(mats['ground'])
        gob = bpy.data.objects.new('ground', gme)
        sc.collection.objects.link(gob)
        temp.append(gob)
        vd = Vector(view_dir).normalized()
        dist = 0.5 * width / math.tan(0.5 * cam.data.angle)
        cam.location = Vector(target) + vd * dist
        cam.rotation_euler = (-vd).to_track_quat('-Z', 'Y').to_euler()
        path = os.path.join(outdir, 'closeup_%s.png' % stem)
        sc.render.filepath = path
        bpy.ops.render.render(write_still=True)
        files.append(path)
        for ob in temp:
            remove(ob)
        print('  rendered', os.path.basename(path))
    return files


# --------------------------------- reports -----------------------------------
def bottom_report(D, F, fit, info, path):
    rows = [('floor and wall thickness', '%.2f' % D['BOT_T']),
            ('gap to the base: floor and walls / 45 deg edges', '%.2f / %.2f' % (D['BOT_CLEAR'], D['BOT_CLEAR'] * math.sqrt(2))),
            ('wall tops (height from the deck top)', '%.2f' % D['WALL_TOP']),
            ('side-wall lean: overlap at the wall top, contact from height', '%.2f, from y = %.2f' % (D['WALL_GRIP'], D['grip_contact_y'])),
            ('wall-grip estimate: strain, push per mm of wall', '%.2f %%, %.3f N/mm' % (100 * D['grip_strain'], D['grip_N_per_mm'])),
            ('rear edge z / furthest z of the top cover while the lid opens', '%.2f / %.2f (margin %.2f)' % (D['REAR_Z'], D['lid_sweep_z'], D['REAR_Z'] - D['lid_sweep_z']))]
    for k, v in info['foot_openings'].items():
        rows.append(('%s: rubber at the floor top / opening (x by z)' % k,
                     '%.3f x %.3f / %.3f x %.3f' % (*v['rubber_at_floor'], *v['opening'])))
    for p in info['screw_pockets']:
        rows.append(('screw pocket at (%.1f, %.1f): floor left under it' % (p['x'], p['z']), '%.2f' % p['floor_left']))
    lines = ['', '## Bottom cover: fit against the base', '',
             'Heights are from the deck top (y = 0, the base\'s flat bottom is y = %.2f), z from the hinge edge, mm.'
             % F['bottom_y'], '', '| quantity | value |', '|---|---|'] + ['| %s | %s |' % r for r in rows]
    lines += ['', 'The fit check sampled %d points on the convex hull of the base (base_reference.json) and measured '
              'each against the cover, in the build frame before the print rotation. Of these, %d lie within 3 mm of '
              'the cover and %d inside its material, %s. Away from the leaning side walls the smallest gap is %.3f mm.'
              % (fit['samples'], fit['near_cover'], fit['inside'],
                 'all at |x| %.2f-%.2f and y %.2f to %.2f, at most %.3f mm deep: the designed wall grip'
                 % (*fit['inside_abs_x'], *fit['inside_y'], fit['max_depth']) if fit['inside'] else 'none', fit['min_gap'])]
    open(path, 'a').write('\n'.join(lines) + '\n')


# ----------------------------------- main ------------------------------------
def main():
    t0 = time.time()
    args = parse_args()
    stl_dir, snap_dir = os.path.join(args.out, 'stls'), os.path.join(args.out, 'snapshot')
    for d in (args.out, stl_dir, snap_dir):
        os.makedirs(d, exist_ok=True)
    P = resolve_params(args.set)
    D = hc.derived(P)
    hc.check_params(D)
    top_derived(D)
    check_top(D)
    ref = json.load(open(args.base))
    F, H, Ht = ref['features'], np.array(ref['hull_vertices'], float), np.array(ref['hull_triangles'], int)
    bottom_derived(D, F)
    check_bottom(D, F)
    S = D['SHRINK_COMP_XY']
    print('output:', args.out)

    hc.clear_scene()
    # top cover and its test ring (case frame)
    top = build_top(D)
    D['lid_sweep_z'] = lid_sweep(top.data, D)
    if D['REAR_Z'] - D['lid_sweep_z'] < 0.2:
        warn('the top cover swings to z = %.2f when the lid opens, within 0.2 mm of the bottom cover (REAR_Z = %.2f)'
             % (D['lid_sweep_z'], D['REAR_Z']))
    if S != 1.0:
        top.data.transform(Matrix.Diagonal((S, S, 1.0, 1.0)))
    parts = [top]
    hx, hy = D['out_half'][0] * S, D['out_half'][1] * S
    if D['RING_BAND'] > 0:
        b = D['RING_BAND'] * S
        box = hc.box_object('ring_cutter', (-hx + b, -hy + b, -1000.0), (hx - b, hy - b, 1000.0))
        ring, _ = hc.boolean_copy(top, box, 'FullCover_top_testring', 'DIFFERENCE')
        remove(box)
        parts.append(ring)

    # bottom cover and its test frame (built in the CAD frame, checked against the base, then moved)
    base = hull_object(H, Ht, 'base_hull')
    bot, frame, info = build_bottom(D, F, H, Ht)
    fit = bottom_fit_check(bot, base, D)
    for ob in (bot, frame):
        if ob is not None:
            ob.data.transform(CAD_TO_CASE)
            if S != 1.0:
                ob.data.transform(Matrix.Diagonal((S, S, 1.0, 1.0)))
            parts.append(ob)
    base.data.transform(CAD_TO_CASE)

    # export (print orientation) + validation of the written files
    checks, frames = [], {}
    for ob in parts:
        me = ob.data.copy()
        p_case = me.vertices[0].co.copy()
        if ob.name.startswith('FullCover_top'):
            hc.print_orientation(me, D['PLATE_T'])           # plate down: 180 deg about Y
            R = Matrix.Rotation(math.pi, 3, 'Y')
        else:
            bottom_print_orientation(me)                    # floor down, as built
            R = Matrix.Identity(3)
        hc.fix_slivers(me)                                  # on the final float32 coordinates
        frames[ob.name] = {'rotation_about_Y_deg': 180 if ob.name.startswith('FullCover_top') else 0,
                           'offset': list(me.vertices[0].co - R @ p_case)}
        tmp = bpy.data.objects.new(ob.name + '_print', me)
        bpy.context.scene.collection.objects.link(tmp)
        path = os.path.join(stl_dir, ob.name + '.stl')
        hc.export_stl(tmp, path)
        remove(tmp)
        imp = hc.import_stl(path)
        r = hc.check_mesh(imp.data, os.path.basename(path))
        checks.append(r)
        remove(imp)
        print('  %-36s %s  %.2f x %.2f x %.2f mm  %.0f g  watertight=%s self-int=%d'
              % (os.path.basename(path), 'PASS' if r['ok'] else 'FAIL', *r['size_mm'], r['mass_g_petg'],
                 r['watertight'], r['self_intersections']))

    # reports
    vpath = os.path.join(args.out, 'validation_report.md')
    hc.validation_report(checks, vpath)
    bottom_report(D, F, fit, info, vpath)
    rep = {'parameters': {k: D[k] for k in PARAM_NAMES},
           'derived_top': {k: D[k] for k in ('lead', 'gusset', 'R_cav', 'R_out', 'out_half', 'x_lip_start', 'y_cav',
                                             'z_skirt_front', 'notch_y_inner')},
           'derived_bottom': {k: D[k] for k in ('x_wall', 'y_floor', 'y_under', 'x_out', 'z_out', 'lean_k', 'grip_contact_y',
                                                'wall_height', 'grip_strain', 'grip_N_per_mm', 'lid_sweep_z')},
           'bottom_build': info,
           'bottom_fit': fit,
           'frames': {'case_frame': 'X width, Y depth (front -), Z up; Z = 0 at the lid top face',
                      'cad_to_case': 'X = x, Y = %.3f - z, Z = y - %.2f' % (hc.LID_D / 2, LID_TOP_Y),
                      'case_to_print': 'p_print = R p_case + offset, R = rotation about Y by the given angle',
                      'parts': frames},
           'validation': checks, 'warnings': hc.WARNINGS, 'blender': bpy.app.version_string}
    json.dump(rep, open(os.path.join(args.out, 'report.json'), 'w'), indent=1, default=float)

    if not args.no_render:
        print('rendering previews (Cycles CPU, %d samples) ...' % args.samples)
        res = tuple(int(x) for x in args.res.lower().split('x'))
        use, flipped = [], []
        for ob in parts:
            stem = ob.name.replace('FullCover_', '')
            if stem.startswith('top'):
                use.append((stem, ob.data, (0.52, -0.80, 0.62)))
            else:                                           # underside up for 'outer', tray up for 'inner'
                me = ob.data.copy()
                me.transform(Matrix.Rotation(math.pi, 4, 'Y'))
                flipped.append(me)
                use.append((stem, me, (0.45, 0.80, 0.70)))
        hc.render_previews(use, snap_dir, args.samples, res, part_rgb=FINISH_RGB, part_rough=FINISH_ROUGH)
        for me in flipped:
            bpy.data.meshes.remove(me)
        shots = []
        if D['NOTCH_WIDTH'] > 0:
            lid = prism_object('lid_prop', rrect(hc.LID_W / 2 * S, hc.LID_D / 2 * S, hc.LID_R), -hc.RIM_DEPTH_SIDE, -0.01)
            bez = prism_object('bezel_prop', rrect((hc.LID_W / 2 - hc.BEZEL_INSET) * S, (hc.LID_D / 2 - hc.BEZEL_INSET) * S,
                                                   hc.LID_R - hc.BEZEL_INSET), -hc.RIM_DEPTH_SIDE - 2.2, -hc.RIM_DEPTH_SIDE)
            shots.append(('notch', [(top.data, (0, 0, 0), 'petg'), (lid.data, (0, 0, 0), 'lid'), (bez.data, (0, 0, 0), 'bezel')],
                          (0.0, -hy, -1.8), (0.30, -1.0, 0.42), 56.0))
        # left side of the bottom cover on the base: card openings, LED hole and the audio-jack opening
        zc = 0.5 * (F['card_bays'][0]['z'][0] + F['side_openings']['left']['audio_jack']['z'])
        tgt = (-D['x_out'] * S, (hc.LID_D / 2 - zc) * S, D['WALL_TOP'] - LID_TOP_Y - 4.0)
        shots.append(('bottom_side', [(bot.data, (0, 0, 0), 'petg'), (base.data, (0, 0, 0), 'lid')],
                      tgt, (-1.0, -0.42, 0.50), 120.0))
        render_closeups(shots, snap_dir, args.samples, res)

    bad = [r['part'] for r in checks if not r['ok']]
    if fit['inside'] and (fit['max_depth'] > D['WALL_GRIP'] + 0.01 or fit['outside_lean_zone']
                          or fit['inside_y'][0] < D['grip_contact_y'] - 0.05):
        bad.append('bottom cover fit (material inside the base outside the wall grip)')
    if fit['min_gap'] < D['BOT_CLEAR'] - 0.01:
        bad.append('bottom cover fit (gap %.3f below BOT_CLEAR)' % fit['min_gap'])
    print('done in %.0f s; %s' % (time.time() - t0, 'ALL CHECKS PASS' if not bad else 'FAILED: ' + ', '.join(bad)))
    if hc.WARNINGS:
        print('%d warning(s), see report.json' % len(hc.WARNINGS))
    if bad:
        sys.exit(1)


if __name__ == '__main__':
    main()
