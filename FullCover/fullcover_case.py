# -----------------------------------------------------------------------------
# Framework Laptop 13 Pro: parametric full-cover lid case (Blender, headless)
#
#   blender --background --factory-startup --python FullCover/fullcover_case.py
#   blender --background --factory-startup --python FullCover/fullcover_case.py -- --no-render
#   blender --background --factory-startup --python FullCover/fullcover_case.py -- \
#           --set LATCH_CLEAR=0.15 --set NOTCH_WIDTH=24 --samples 48
#
# Input : none. The edge profile, the mesh checks and the preview renderer are imported from
#         ../HexaCover/framework13pro_case.py, whose lid numbers come from Framework's CAD.
#         Nothing is read from the MakerWorld 3MF, so no MakerWorld geometry ends up in the STLs.
# Output: the folder this script lives in (./FullCover/): stls/ (print orientation),
#         snapshot/ (preview PNGs), validation_report.md, report.json
#
# What it builds
#   * the HexaCover edge, unchanged (clearance, snap clips, plain wall along the hinge cap),
#     around a solid plate of PLATE_T;
#   * a finger notch in the front skirt, centred on the seam, to lever the case off;
#   * the one-piece case and two halves that clip together without glue: LATCH_COUNT snap
#     latches along the seam, arrow-shaped tabs with a split tip that flex in the plate's
#     own plane (so every wall is vertical and prints without supports), alternating halves;
#   * test pieces: two ~60 x 60 mm corners, the full-size perimeter ring (whole and as two
#     halves that latch at the front and hinge bands) and a small latch coupon.
#
# Coordinates (case frame, as in HexaCover): X = width (left -, right +), Y = depth (front -,
# hinge +), Z = thickness (outer face up). The plate underside (= the lid's top face) is Z = 0.
# Latch outlines use u = distance across the seam into the other half, v = along the seam.
# -----------------------------------------------------------------------------

# ============================== PARAMETERS ===================================
# Edit these and re-run (or override one-off with:  -- --set NAME=VALUE).

# edge: identical to HexaCover (see HexaCover/README.md for the fit check behind these numbers)
CLEARANCE         = 0.40   # gap per side, lid outer face -> case inner wall (PETG snap fit: 0.3-0.5)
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

# finger notch in the front skirt, centred on SPLIT_X
NOTCH_WIDTH       = 20.0   # notch width along the front edge (0 = no notch)
NOTCH_KEEP        = 1.0    # skirt left below the plate underside inside the notch (min 0.2)
NOTCH_RADIUS      = 1.5    # radius of the notch's two inner corners
NOTCH_CHAMFER     = 0.6    # 45 deg chamfer where the notch meets the skirt's bottom edge

# two-piece version: in-plane snap latches along the seam
SPLIT_X           = 0.0    # X of the seam
SEAM_GAP          = 0.0    # gap between the straight seam faces (0 = the halves butt together)
LATCH_COUNT       = 7      # latches along the seam; the tabs alternate between the halves (0 = plain cut)
LATCH_END         = None   # |Y| of the first and last latch; None = middle of the test ring's plate band,
                           #   so the ring halves latch together as well
LATCH_LENGTH      = 10.0   # how far a tab reaches into the other half
LATCH_HEAD        = 3.0    # length of the arrow head, tip to barb
LATCH_PRONG       = 1.4    # width of each of the tab's two prongs
LATCH_SLIT        = 1.0    # slit between the prongs, the room they flex into; > 2 x (LATCH_BARB - LATCH_CLEAR)
LATCH_BARB        = 0.45   # barb height on each side of the head
LATCH_RETURN_DEG  = 60.0   # angle of the barb's back face to the tab axis: 90 = permanent, 60 = firm
                           #   but releasable (self-locking from about 73 deg with PETG on PETG)
LATCH_CLEAR       = 0.12   # side clearance between tab and pocket
LATCH_PLAY        = 0.05   # axial play between barb and pocket shoulder once latched
LATCH_TIP_CLEAR   = 0.30   # clearance in front of the tab tip

SHRINK_COMP_XY    = 1.000  # XY scale applied to every exported part (e.g. 1.003 = +0.3 %); 1.0 = none
TEST_SIZE         = 60.0   # edge length of the square test-fit corner pieces
RING_BAND         = 10.0   # full-size perimeter test ring: plate band kept from the outer edge; 0 = no ring
COUPON_MARGIN     = 8.0    # plate kept around the two latches of the latch coupon

# ============================ BUILD SETTINGS =================================
LATCH_FLAT     = 0.40     # straight part of the arrow head at full width
LATCH_TIP_WALL = 0.50     # width of each prong at the tip
LATCH_ROOT     = 1.00     # u of the slit's round end: the slit stops 0.5 mm short of the seam
N_ROOT         = 8        # segments of the slit's round end
N_NOTCH        = 8        # segments per notch corner
PETG_E_MPA     = 2000.0   # Young's modulus used for the latch force estimates
PETG_MU        = 0.30     # PETG-on-PETG friction used for the latch force estimates
FINISH_RGB     = (0.10, 0.28, 0.55)   # preview colour (same blue as HexaCover) ...
FINISH_ROUGH   = 0.85                 # ... with a matte, textured-PEI finish
BIG            = 400.0    # half-size of the half-space prisms that split the case

# -----------------------------------------------------------------------------
import bpy
import bmesh
import numpy as np
import math, os, sys, json, time, argparse, importlib.util
from mathutils import Vector, Matrix

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
_spec = importlib.util.spec_from_file_location(
    'framework13pro_case', os.path.join(REPO, 'HexaCover', 'framework13pro_case.py'))
hc = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(hc)          # library import: HexaCover's main() does not run

PARAM_NAMES = ['CLEARANCE', 'WALL_X', 'WALL_Y', 'PLATE_T', 'INNER_FILLET', 'OUTER_CORNER_R',
               'CLIP_ENGAGE', 'CLIP_GAP', 'CLIP_HEIGHT', 'CLIP_LEADIN', 'CLIP_GUSSET',
               'HINGE_SKIRT_DEPTH', 'HINGE_LIP_MARGIN', 'HINGE_LIP_RAMP',
               'NOTCH_WIDTH', 'NOTCH_KEEP', 'NOTCH_RADIUS', 'NOTCH_CHAMFER',
               'SPLIT_X', 'SEAM_GAP', 'LATCH_COUNT', 'LATCH_END', 'LATCH_LENGTH', 'LATCH_HEAD',
               'LATCH_PRONG', 'LATCH_SLIT', 'LATCH_BARB', 'LATCH_RETURN_DEG', 'LATCH_CLEAR',
               'LATCH_PLAY', 'LATCH_TIP_CLEAR', 'SHRINK_COMP_XY', 'TEST_SIZE', 'RING_BAND',
               'COUPON_MARGIN']
warn = hc.warn


# ------------------------------- arguments -----------------------------------
def parse_args():
    argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    ap = argparse.ArgumentParser(prog='fullcover_case.py')
    ap.add_argument('--out', default=HERE, help='output folder (default: this script\'s folder)')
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
    P['LATCH_COUNT'] = int(round(P['LATCH_COUNT']))
    return P


# ------------------------------ derived values -------------------------------
def fullcover_derived(D):
    """Adds the latch positions, the cavity wall and the front skirt bottom to D (unscaled case frame)."""
    hx, hy = D['out_half']
    D['y_cav'] = hc.LID_D / 2 + D['CLEARANCE']                   # front/hinge cavity wall
    band = D['RING_BAND'] if D['RING_BAND'] > 0 else 10.0
    D['latch_end'] = D['LATCH_END'] if D['LATCH_END'] is not None else 0.5 * (D['y_cav'] + hy - band)
    n = D['LATCH_COUNT']
    ys = [] if n <= 0 else [0.0] if n == 1 else list(np.linspace(-D['latch_end'], D['latch_end'], n))
    # direction +1: the tab belongs to the left half and points to +X, -1: right half, points to -X
    D['latches'] = [(float(y), 1 if k % 2 == 0 else -1) for k, y in enumerate(ys)]
    D['z_skirt_front'] = -(hc.RIM_DEPTH_SIDE + D['CLIP_GAP'] + D['CLIP_HEIGHT'])
    D['notch_y_inner'] = -hc.LID_D / 2 + max(0.6, D['CLIP_ENGAGE'] + 0.35)   # just past the clip tip
    return D


def offset_polygon(P, d):
    """Offset edge i (P[i] -> P[i+1]) of a CCW polygon outward by d[i]; corners = neighbouring edges' intersection."""
    P = np.asarray(P, float)
    n = len(P)
    lines = []
    for i in range(n):
        a, b = P[i], P[(i + 1) % n]
        e = (b - a) / np.linalg.norm(b - a)
        lines.append((a + d[i] * np.array([e[1], -e[0]]), e))
    out = []
    for i in range(n):
        (p0, e0), (p1, e1) = lines[i - 1], lines[i]
        den = e0[0] * e1[1] - e0[1] * e1[0]
        if abs(den) < 1e-12:
            out.append(p1)
            continue
        w = p1 - p0
        out.append(p0 + (w[0] * e1[1] - w[1] * e1[0]) / den * e0)
    return np.array(out)


def latch_geometry(D):
    """Tab and pocket outlines in (u, v) and the latch's working numbers."""
    s, t, b = D['LATCH_SLIT'], D['LATCH_PRONG'], D['LATCH_BARB']
    c, p, ct = D['LATCH_CLEAR'], D['LATCH_PLAY'], D['LATCH_TIP_CLEAR']
    beta = math.radians(D['LATCH_RETURN_DEG'])
    hn = t + s / 2                          # neck half-width (two prongs and the slit)
    hh = hn + b                             # head half-width at the barbs
    ht = s / 2 + LATCH_TIP_WALL             # tip half-width
    u_tip = D['LATCH_LENGTH']
    u_r0 = u_tip - D['LATCH_HEAD']          # barb back face starts here (neck side) ...
    u_r1 = u_r0 + b / math.tan(beta)        # ... and reaches full head width here
    u_f = u_r1 + LATCH_FLAT
    tab = np.array([(-1.0, -hn), (u_r0, -hn), (u_r1, -hh), (u_f, -hh), (u_tip, -ht),
                    (u_tip, ht), (u_f, hh), (u_r1, hh), (u_r0, hn), (-1.0, hn)])
    sb = p * math.sin(beta)                 # normal offset of the back face that leaves LATCH_PLAY along u
    pocket = offset_polygon(tab, [c, sb, c, c, ct, c, c, sb, c, 0.0])
    root = [(LATCH_ROOT - s / 2 * math.sin(a), -s / 2 * math.cos(a)) for a in np.linspace(0, math.pi, N_ROOT + 1)]
    slit = [(u_tip, -s / 2)] + root + [(u_tip, s / 2)]
    tab_path = [tuple(q) for q in tab[1:5]] + slit + [tuple(q) for q in tab[5:9]]
    pocket_path = [tuple(q) for q in pocket[1:9]]
    tab_outline = [tuple(tab[0])] + tab_path + [tuple(tab[9])]
    a_tab = hc.poly_area(np.array(tab_outline))
    a_pocket = hc.poly_area(pocket)
    # cantilever estimates for one prong, loaded at the middle of the head's flat
    y = b - c                               # inward deflection needed to pass the throat
    Lp = 0.5 * (u_r1 + u_f) - LATCH_ROOT
    I = D['PLATE_T'] * t ** 3 / 12.0
    F = 3 * PETG_E_MPA * I * y / Lp ** 3
    alpha = math.atan2(hh - ht, u_tip - u_f)
    mu = PETG_MU

    def ramp(angle):
        return math.inf if mu * math.tan(angle) >= 1 else (mu + math.tan(angle)) / (1 - mu * math.tan(angle))
    return {
        'tab_path': tab_path, 'pocket_path': pocket_path,
        'tab_outline': tab_outline, 'pocket_outline': [tuple(q) for q in pocket],
        'neck_width': 2 * hn, 'head_width': 2 * hh, 'tip_width': 2 * ht,
        'throat_width': 2 * (hn + c), 'chamber_width': 2 * (hh + c), 'pocket_depth': float(pocket[4][0]),
        'pocket_half': hh + c, 'barb_u': u_r0, 'deflection': y, 'slit_margin': s - 2 * y,
        'lead_len': u_tip - u_f, 'lead_deg': math.degrees(alpha), 'prong_len': Lp,
        'strain': 1.5 * t * y / Lp ** 2, 'prong_force_N': F,
        'insert_N': 2 * F * ramp(alpha), 'retain_N': 2 * F * ramp(beta),
        # material missing from the plate per latch once assembled: pocket - tab (incl. slit), u > 0 only
        'gap_area': a_pocket - a_tab - 2 * c * 1.0,
    }


def check_fullcover(D, L):
    hx, hy = D['out_half']
    if D['PLATE_T'] < 0.6:
        raise SystemExit('PLATE_T below 0.6 mm leaves the latch prongs too thin')
    if D['NOTCH_WIDTH'] > 0:
        depth = -D['z_skirt_front']
        if D['NOTCH_KEEP'] < 0.2:
            raise SystemExit('NOTCH_KEEP must be at least 0.2 (the cut must stay clear of the plate underside)')
        if D['NOTCH_KEEP'] + D['NOTCH_RADIUS'] + D['NOTCH_CHAMFER'] > depth - 0.2:
            raise SystemExit('NOTCH_KEEP + NOTCH_RADIUS + NOTCH_CHAMFER exceed the %.2f mm front skirt' % depth)
        if 2 * D['NOTCH_RADIUS'] > D['NOTCH_WIDTH'] - 1.0:
            raise SystemExit('NOTCH_RADIUS too large for NOTCH_WIDTH')
        if abs(D['SPLIT_X']) + D['NOTCH_WIDTH'] / 2 + D['NOTCH_CHAMFER'] + 1.0 > hc.LID_W / 2 - hc.LID_R:
            raise SystemExit('the notch runs into the front corner')
    if abs(D['SPLIT_X']) > hc.LID_W / 2 - 40:
        raise SystemExit('SPLIT_X too far from the centre')
    if D['SEAM_GAP'] < 0:
        raise SystemExit('SEAM_GAP < 0')
    if L is None:
        return
    if not 30 <= D['LATCH_RETURN_DEG'] <= 90:
        raise SystemExit('LATCH_RETURN_DEG must be within 30-90')
    if L['deflection'] < 0.1:
        raise SystemExit('LATCH_BARB - LATCH_CLEAR < 0.1 mm: the tabs would not hold')
    if L['slit_margin'] < 0.1:
        raise SystemExit('LATCH_SLIT too narrow: the prongs cannot flex past the barbs')
    if L['lead_len'] < 0.5:
        raise SystemExit('LATCH_HEAD too short for the lead-in')
    if L['prong_len'] < 3.0:
        raise SystemExit('prongs shorter than 3 mm: lengthen LATCH_LENGTH or shorten LATCH_HEAD')
    if L['strain'] > 0.03:
        warn('latch prong strain %.1f %% is above the 3 %% PETG snap-fit limit' % (100 * L['strain']))
    if D['LATCH_PLAY'] < 0 or D['LATCH_CLEAR'] < 0.05:
        warn('LATCH_PLAY < 0 or LATCH_CLEAR < 0.05: the latches may not close on a real print')
    n = len(D['latches'])
    if n >= 2 and 2 * D['latch_end'] / (n - 1) < 2 * L['pocket_half'] + 4.0:
        raise SystemExit('latches too close together: lower LATCH_COUNT')
    if D['latch_end'] + L['pocket_half'] + 1.0 > D['y_cav']:
        raise SystemExit('LATCH_END puts the end latches into the front/hinge skirt')
    if D['RING_BAND'] > 0 and D['latch_end'] - L['pocket_half'] - 1.0 < hy - D['RING_BAND']:
        warn('the end latches stick out of the test ring band: the ring halves will not latch')


# ------------------------------- geometry ------------------------------------
def seam_path(D, L, side):
    """Seam boundary of one half (side -1 = left, +1 = right), from Y = -BIG to +BIG."""
    xs = D['SPLIT_X']
    xf = xs + side * D['SEAM_GAP'] / 2
    pts = [(xf, -BIG)]
    for yk, dk in (D['latches'] if L else []):
        if side == -dk:                  # this half has the tab, pointing at the other half
            path, n = L['tab_path'], -side
        else:                            # this half has the pocket, sunk into itself
            path, n = L['pocket_path'], side
        pts.append((xf, yk + path[0][1]))
        pts += [(xs + n * u, yk + v) for u, v in path]
        pts.append((xf, yk + path[-1][1]))
    pts.append((xf, BIG))
    return pts


def region_polygon(D, L, side):
    path = seam_path(D, L, side)
    if side < 0:
        return np.array([(-BIG, -BIG)] + path + [(-BIG, BIG)])
    return np.array([(BIG, BIG)] + path[::-1] + [(BIG, -BIG)])


def notch_polygon(D):
    """Notch cutter outline in the XZ plane (extruded along Y through the front skirt)."""
    w, R, ch = D['NOTCH_WIDTH'] / 2, D['NOTCH_RADIUS'], D['NOTCH_CHAMFER']
    xs, zt, zb = D['SPLIT_X'], -D['NOTCH_KEEP'], D['z_skirt_front']
    zl = zb - 5.0
    pts = [(xs - w - ch - 1.0, zl), (xs + w + ch + 1.0, zl), (xs + w + ch + 1.0, zb - 1.0),
           (xs + w, zb + ch)]
    for a in np.linspace(0, math.pi / 2, N_NOTCH + 1):
        pts.append((xs + w - R + R * math.cos(a), zt - R + R * math.sin(a)))
    for a in np.linspace(math.pi / 2, math.pi, N_NOTCH + 1):
        pts.append((xs - w + R + R * math.cos(a), zt - R + R * math.sin(a)))
    pts += [(xs - w, zb + ch), (xs - w - ch - 1.0, zb - 1.0)]
    return np.array(pts)


def rrect(hx, hy, r, n=16):
    pts = []
    for cx, cy, a0 in ((hx - r, -hy + r, -90), (hx - r, hy - r, 0), (-hx + r, hy - r, 90), (-hx + r, -hy + r, 180)):
        for k in range(n + 1):
            a = math.radians(a0 + 90.0 * k / n)
            pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return np.array(pts)


def prism_object(name, poly, lo, hi, axis='z'):
    """Closed prism from a simple 2D polygon: XY extruded along Z, or XZ extruded along Y."""
    P = np.asarray(poly, float)
    if hc.poly_area(P) < 0:
        P = P[::-1]
    tris = hc.fill_plate(P, [])
    n = len(P)

    def lift(w):
        W = np.full(n, float(w))
        return np.c_[P[:, 0], P[:, 1], W] if axis == 'z' else np.c_[P[:, 0], W, P[:, 1]]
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


def mesh_volume(me):
    bm = bmesh.new()
    bm.from_mesh(me)
    v = abs(bm.calc_volume(signed=True))
    bm.free()
    return v


def boolean_volume(a, b, op='INTERSECT'):
    """Volume of a OP b, without the island clean-up of hc.boolean_copy (so nothing small is hidden)."""
    ob = bpy.data.objects.new('tmp_bool', a.data.copy())
    bpy.context.scene.collection.objects.link(ob)
    mod = ob.modifiers.new('b', 'BOOLEAN')
    mod.operation = op
    mod.object = b
    for solver in ('MANIFOLD', 'EXACT'):
        try:
            mod.solver = solver
            break
        except TypeError:
            continue
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
    vol = mesh_volume(me)
    data = ob.data
    bpy.data.objects.remove(ob, do_unlink=True)
    bpy.data.meshes.remove(data)
    bpy.data.meshes.remove(me)
    return vol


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
            me = ob.data
            bpy.data.objects.remove(ob, do_unlink=True)
            bpy.data.meshes.remove(me)
        print('  rendered', os.path.basename(path))
    return files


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
    fullcover_derived(D)
    L = latch_geometry(D) if D['latches'] else None
    check_fullcover(D, L)
    print('output:', args.out)
    if L:
        print('latches: %d at y = %s; tab %.2f wide at the neck, %.2f at the barbs; prong strain %.2f %%, '
              'push-in about %.1f N, pull-out about %s N per latch'
              % (len(D['latches']), ', '.join('%.1f' % y for y, _ in D['latches']), L['neck_width'],
                 L['head_width'], 100 * L['strain'], L['insert_N'],
                 'self-locking' if math.isinf(L['retain_N']) else '%.0f' % L['retain_N']))

    # one-piece case: HexaCover edge round a solid plate, then the finger notch
    hc.clear_scene()
    V, F, info = hc.build_shell(D, [], 0.0)
    raw = hc.new_object('shell_raw', V, F)
    hc.outward_normals(raw.data)
    solver = None
    if D['NOTCH_WIDTH'] > 0:
        cut = prism_object('notch_cutter', notch_polygon(D), -D['out_half'][1] - 5.0, D['notch_y_inner'], axis='y')
        one, solver = hc.boolean_copy(raw, cut, 'FullCover_onepiece', 'DIFFERENCE')
        for ob in (cut, raw):
            me = ob.data
            bpy.data.objects.remove(ob, do_unlink=True)
            bpy.data.meshes.remove(me)
    else:
        one = raw
        one.name = 'FullCover_onepiece'
    print('built one-piece: %d stations x %d profile points, %d triangles'
          % (info['stations'], info['profile_points'], len(one.data.polygons)))
    if D['SHRINK_COMP_XY'] != 1.0:
        one.data.transform(Matrix.Diagonal((D['SHRINK_COMP_XY'], D['SHRINK_COMP_XY'], 1.0, 1.0)))

    # cutters (scaled with the shrink compensation, like the case itself)
    S = D['SHRINK_COMP_XY']
    hx, hy = D['out_half'][0] * S, D['out_half'][1] * S
    big = 1000.0
    cutters = {side: prism_object('region_' + side, region_polygon(D, L, sgn) * S, -50.0, 50.0)
               for side, sgn in (('left', -1), ('right', 1))}
    T = D['TEST_SIZE']
    jobs = [  # (part, source, cutter, operation, exported)
        ('FullCover_split_left', 'FullCover_onepiece', 'left', 'INTERSECT', True),
        ('FullCover_split_right', 'FullCover_onepiece', 'right', 'INTERSECT', True),
        ('FullCover_testfit_front_corner', 'FullCover_onepiece', ((hx - T, -hy - 5, -big), (hx + 5, -hy + T, big)), 'INTERSECT', True),
        ('FullCover_testfit_hinge_corner', 'FullCover_onepiece', ((hx - T, hy - T, -big), (hx + 5, hy + 5, big)), 'INTERSECT', True),
    ]
    pairs = [('split', 'FullCover_onepiece', 'FullCover_split_left', 'FullCover_split_right', len(D['latches']))]
    if D['RING_BAND'] > 0:
        b = D['RING_BAND'] * S
        jobs += [
            ('FullCover_testfit_ring', 'FullCover_onepiece', ((-hx + b, -hy + b, -big), (hx - b, hy - b, big)), 'DIFFERENCE', True),
            ('FullCover_testfit_ring_left', 'FullCover_testfit_ring', 'left', 'INTERSECT', True),
            ('FullCover_testfit_ring_right', 'FullCover_testfit_ring', 'right', 'INTERSECT', True),
        ]
        in_band = sum(1 for y, _ in D['latches'] if L and abs(y) - L['pocket_half'] >= D['out_half'][1] - D['RING_BAND'])
        pairs.append(('ring', 'FullCover_testfit_ring', 'FullCover_testfit_ring_left', 'FullCover_testfit_ring_right', in_band))
    coupon = None
    if L:
        n = len(D['latches'])
        k0 = (n - 1) // 2
        k1 = min(k0 + 1, n - 1)
        m = L['pocket_half'] + D['COUPON_MARGIN']
        xw = D['LATCH_LENGTH'] + D['LATCH_TIP_CLEAR'] + D['COUPON_MARGIN']
        xs = D['SPLIT_X']
        coupon = (k0, k1)
        lo = ((xs - xw) * S, (D['latches'][k0][0] - m) * S, -big)
        hi = ((xs + xw) * S, (D['latches'][k1][0] + m) * S, big)
        jobs += [
            ('FullCover_latch_coupon', 'FullCover_onepiece', (lo, hi), 'INTERSECT', False),
            ('FullCover_latch_coupon_left', 'FullCover_latch_coupon', 'left', 'INTERSECT', True),
            ('FullCover_latch_coupon_right', 'FullCover_latch_coupon', 'right', 'INTERSECT', True),
        ]
        pairs.append(('coupon', 'FullCover_latch_coupon', 'FullCover_latch_coupon_left',
                      'FullCover_latch_coupon_right', k1 - k0 + 1))
    made = {one.name: one}
    parts = [one]
    for name, src, cutter, op, exported in jobs:
        if isinstance(cutter, str):
            part, solver = hc.boolean_copy(made[src], cutters[cutter], name, op)
        else:
            box = hc.box_object('cutter', *cutter)
            part, solver = hc.boolean_copy(made[src], box, name, op)
            bpy.data.objects.remove(box, do_unlink=True)
        made[name] = part
        if exported:
            parts.append(part)
    print('booleans done with the %s solver' % solver)

    # the halves of each pair must not overlap, and only the latch gaps may be missing
    pair_checks = []
    for label, src, a, b_, n_l in pairs:
        ov = boolean_volume(made[a], made[b_])
        v_src, v_a, v_b = (mesh_volume(made[k].data) for k in (src, a, b_))
        missing = v_src - v_a - v_b
        expected = n_l * L['gap_area'] * D['PLATE_T'] * S * S if L else 0.0
        ok = ov < 1e-3 and (D['SEAM_GAP'] > 0 or abs(missing - expected) < 0.02 + 1e-3 * v_src)
        pair_checks.append({'pair': label, 'latches': n_l, 'overlap_mm3': ov, 'missing_mm3': missing,
                            'expected_missing_mm3': expected if D['SEAM_GAP'] == 0 else None, 'ok': ok})
        print('  pair %-7s %d latches: overlap %.4f mm^3, material missing %.3f mm^3 (latch gaps %.3f)  %s'
              % (label, n_l, ov, missing, expected, 'PASS' if ok else 'FAIL'))
    scrap = list(cutters.values()) + ([made.pop('FullCover_latch_coupon')] if 'FullCover_latch_coupon' in made else [])
    for ob in scrap:                         # region prisms and the unsplit coupon are not exported
        me = ob.data
        bpy.data.objects.remove(ob, do_unlink=True)
        bpy.data.meshes.remove(me)

    # export (print orientation) + validation of the written files
    z_top = D['PLATE_T']
    checks = []
    for ob in parts:
        me = ob.data.copy()
        hc.print_orientation(me, z_top)
        tmp = bpy.data.objects.new(ob.name + '_print', me)
        bpy.context.scene.collection.objects.link(tmp)
        path = os.path.join(stl_dir, ob.name + '.stl')
        hc.export_stl(tmp, path)
        bpy.data.objects.remove(tmp, do_unlink=True)
        bpy.data.meshes.remove(me)
        imp = hc.import_stl(path)
        r = hc.check_mesh(imp.data, os.path.basename(path))
        checks.append(r)
        imp_me = imp.data
        bpy.data.objects.remove(imp, do_unlink=True)
        bpy.data.meshes.remove(imp_me)
        print('  %-38s %s  %.2f x %.2f x %.2f mm  %.0f g  watertight=%s self-int=%d'
              % (os.path.basename(path), 'PASS' if r['ok'] else 'FAIL', *r['size_mm'], r['mass_g_petg'],
                 r['watertight'], r['self_intersections']))

    # reports
    vpath = os.path.join(args.out, 'validation_report.md')
    hc.validation_report(checks, vpath)
    lines = ['', '## Two-piece parts: halves against the whole', '',
             'Each pair is checked in the case frame, before the print rotation. The halves must not overlap, and '
             'the only material missing from the whole is the clearance round each latch tab and its slit.', '',
             '| pair | latches | overlap (mm^3) | missing material (mm^3) | latch gaps by design (mm^3) | OK |',
             '|---|---|---|---|---|---|']
    for p in pair_checks:
        lines.append('| %s | %d | %.4f | %.3f | %s | %s |' % (
            p['pair'], p['latches'], p['overlap_mm3'], p['missing_mm3'],
            '-' if p['expected_missing_mm3'] is None else '%.3f' % p['expected_missing_mm3'],
            'PASS' if p['ok'] else 'FAIL'))
    if L:
        lines += ['', '## Latch', '',
                  '| quantity | value |', '|---|---|',
                  '| latches (Y positions, mm) | %s |' % ', '.join('%.2f' % y for y, _ in D['latches']),
                  '| tab: neck / head / tip width (mm) | %.2f / %.2f / %.2f |' % (L['neck_width'], L['head_width'], L['tip_width']),
                  '| pocket: throat / chamber width, depth (mm) | %.2f / %.2f, %.2f |' % (L['throat_width'], L['chamber_width'], L['pocket_depth']),
                  '| prong deflection to pass the throat (mm) | %.2f (slit leaves %.2f spare) |' % (L['deflection'], L['slit_margin']),
                  '| prong free length (mm) | %.2f |' % L['prong_len'],
                  '| peak prong strain (estimate) | %.2f %% |' % (100 * L['strain']),
                  '| lead-in angle (deg) | %.0f |' % L['lead_deg'],
                  '| push-in force per latch (estimate, N) | %.1f |' % L['insert_N'],
                  '| pull-out force per latch (estimate, N) | %s |' % ('self-locking' if math.isinf(L['retain_N']) else '%.0f' % L['retain_N']),
                  '', 'Estimates: cantilever prongs, E = %.0f MPa, friction %.2f.' % (PETG_E_MPA, PETG_MU)]
    open(vpath, 'a').write('\n'.join(lines) + '\n')
    rep = {'parameters': {k: D[k] for k in PARAM_NAMES},
           'derived': {k: D[k] for k in ('lead', 'gusset', 'R_cav', 'R_out', 'out_half', 'x_lip_start', 'y_cav',
                                         'latch_end', 'latches', 'z_skirt_front', 'notch_y_inner')},
           'latch': ({k: v for k, v in L.items() if k not in ('tab_path', 'pocket_path')} if L else None),
           'coupon_latches': coupon,
           'case_frame': {'plate_underside_z': 0.0, 'plate_top_z': z_top,
                          'print_transform': 'x_print = -x + cx, y_print = y + cy, z_print = z_top - z (rotation 180 deg about Y, XY recentred per part)'},
           'pairs': pair_checks, 'validation': checks, 'warnings': hc.WARNINGS, 'blender': bpy.app.version_string}
    json.dump(rep, open(os.path.join(args.out, 'report.json'), 'w'), indent=1, default=float)

    if not args.no_render:
        print('rendering previews (Cycles CPU, %d samples) ...' % args.samples)
        res = tuple(int(x) for x in args.res.lower().split('x'))
        stems = {ob.name: ob.name.replace('FullCover_', '') for ob in parts}
        inner_dirs = {'testfit_front_corner': (0.52, 0.80, 0.62)}
        use_frame = [(stems[ob.name], ob.data, inner_dirs.get(stems[ob.name], (0.52, -0.80, 0.62))) for ob in parts]
        hc.render_previews(use_frame, snap_dir, args.samples, res, part_rgb=FINISH_RGB, part_rough=FINISH_ROUGH)
        shots = []
        if L:
            yc = 0.5 * (D['latches'][coupon[0]][0] + D['latches'][coupon[1]][0]) * S
            tgt = (D['SPLIT_X'] * S, yc, 0.5)
            cl, cr = made['FullCover_latch_coupon_left'].data, made['FullCover_latch_coupon_right'].data
            view = (-0.62, 0.0, 1.0)
            shots += [('latch_apart', [(cl, (-8.0, 0, 0), 'petg'), (cr, (8.0, 0, 0), 'petg')], tgt, view, 86.0),
                      ('latch_joined', [(cl, (0, 0, 0), 'petg'), (cr, (0, 0, 0), 'petg')], tgt, view, 86.0)]
        if D['NOTCH_WIDTH'] > 0:
            lid = prism_object('lid_prop', rrect(hc.LID_W / 2 * S, hc.LID_D / 2 * S, hc.LID_R), -hc.RIM_DEPTH_SIDE, -0.01)
            bez = prism_object('bezel_prop', rrect((hc.LID_W / 2 - hc.BEZEL_INSET) * S, (hc.LID_D / 2 - hc.BEZEL_INSET) * S,
                                                   hc.LID_R - hc.BEZEL_INSET), -hc.RIM_DEPTH_SIDE - 2.2, -hc.RIM_DEPTH_SIDE)
            shots.append(('notch', [(one.data, (0, 0, 0), 'petg'), (lid.data, (0, 0, 0), 'lid'), (bez.data, (0, 0, 0), 'bezel')],
                          (D['SPLIT_X'] * S, -hy, -1.8), (0.30, -1.0, 0.42), 56.0))
        render_closeups(shots, snap_dir, args.samples, res)

    bad = [r['part'] for r in checks if not r['ok']] + ['pair ' + p['pair'] for p in pair_checks if not p['ok']]
    print('done in %.0f s; %s' % (time.time() - t0, 'ALL CHECKS PASS' if not bad else 'FAILED: ' + ', '.join(bad)))
    if hc.WARNINGS:
        print('%d warning(s), see report.json' % len(hc.WARNINGS))
    if bad:
        sys.exit(1)


if __name__ == '__main__':
    main()
