# -----------------------------------------------------------------------------
# ASUS Vivobook S 15 OLED (S5506WA): model of the laptop from the photo measurements (Blender, headless)
#
#   blender --background --factory-startup --python VivobookS15/vivobook_model.py
#   blender --background --factory-startup --python VivobookS15/vivobook_model.py -- --no-render
#
# Input : measurements.json (next to this script), written by read_photos.py from the user's photos.
# Output: stls/vivobook_lid.stl, stls/vivobook_base.stl and stls/vivobook_closed.stl (both parts, lid closed),
#         vivobook_reference.json (hulls, features and hinge, in the layout of FullCover/base_reference.json),
#         snapshot/closeup_model_*.png
#
# Frames
#   measurement frame (measurements.json, vivobook_reference.json): x across (+ right), y up from the base's
#   underside, z forwards from the base's rear outline.
#   STL frame: X = x, Y = D/2 - z (front -Y, hinge +Y), Z = y. The laptop lies flat with its underside on
#   Z = 0 and its feet below.
#
# What it builds
#   * the base: rounded rectangles lofted along the measured edge profile (rounded lower edge, vertical side,
#     rounded top edge), with the deck sloping from the rear to the front. Then the bevel of the front band,
#     the notches of the hinge knuckles, the three feet and the middle pad in their rings, the two rows of
#     intake slots, the speaker grilles, the screws and holes, the exhaust slots on the rear face, and the
#     openings on both sides;
#   * the lid: a slab of the measured thickness on the deck, with the rounded top edge of its metal shell and
#     the black display edge set in below it, its rear edge set back between the hinges, and the two hinge
#     knuckles, which fill the notches of the base with the lid closed. No logo and no text.
# Details that the photos leave open carry the values below, marked "assumed", and measurements.json lists
# them as open points for the measuring kit.
# -----------------------------------------------------------------------------

# ============================== PARAMETERS ===================================
N_CORNER        = 16     # segments per plan corner
N_EDGE          = 8      # segments per edge rounding
LID_GAP         = 0.02   # lid above the deck at the sides (measured 0): keeps the two solids apart
BASE_TOP_R      = 0.8    # assumed: rounding of the base's top edge
LID_METAL_R     = 0.4    # assumed: rounding of the lower edge of the lid's metal shell
DISPLAY_CHAMFER = 0.3    # assumed: chamfer on the lower edge of the display edge
FRONT_BAND_RISE = 1.0    # assumed: the underside rises by this much across the front band
FOOT_RUBBER_INSET = 2.2  # rubber inside the ring of each foot, per side (P03 profiles across the feet)
PAD_RUBBER_INSET  = 0.8  # the same for the middle pad
FOOT_RING_DEPTH = 0.3    # assumed: depth of the ring round each foot
SLOT_DEPTH      = 1.0    # pocket depth of the intake slots (the model is solid)
GRILLE_DEPTH    = 0.3    # pocket depth of the speaker grilles
SCREW_D         = 4.0    # screw recesses: diameter (P03 circle fits 3.8-4.9) ...
SCREW_DEPTH     = 0.3    # ... and depth (the screws are flush or sunk)
HOLE_DEPTH      = 1.0    # pocket depth of the rear hole and the middle mark
PORT_DEPTH      = 6.0    # pocket depth of the side openings
LED_DEPTH       = 0.5
EXHAUST_DEPTH   = 3.0    # pocket depth of the exhaust slots on the rear face
N_SETBACK       = 24     # points along each S-curve of the lid's set-back
PORT_SHAPE      = {'hdmi': 0.6, 'usb_a_1': 0.5, 'usb_a_2': 0.5, 'microsd': 0.3, 'usb_c_1': 'stadium',
                   'usb_c_2': 'stadium', 'audio': 'circle', 'led_power': 0.2, 'led_battery': 0.2}
ALU_RGB, ALU_ROUGH = (0.62, 0.63, 0.65), 0.35

# -----------------------------------------------------------------------------
import bpy
import numpy as np
import math, os, sys, json, time, argparse, importlib.util
from mathutils import Matrix

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
_spec = importlib.util.spec_from_file_location('fullcover_case', os.path.join(REPO, 'FullCover', 'fullcover_case.py'))
fc = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(fc)          # library import: FullCover's main() does not run
hc = fc.hc


def parse_args():
    argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    ap = argparse.ArgumentParser(description='Vivobook S 15 model from measurements.json')
    ap.add_argument('--measurements', default=os.path.join(HERE, 'measurements.json'))
    ap.add_argument('--no-render', action='store_true')
    ap.add_argument('--samples', type=int, default=32)
    ap.add_argument('--res', type=int, nargs=2, default=(1600, 1000))
    return ap.parse_args(argv)


# ------------------------------- measurements ----------------------------------
class Meas:
    """Values of measurements.json by dotted path, e.g. M('outline.base.width')."""

    def __init__(self, path):
        self.d = json.load(open(path))

    def __call__(self, path):
        o = self.d
        for k in path.split('.'):
            o = o[k]
        return float(o['v'])


def dims(M):
    """The numbers the model is built from, in one dict."""
    D = {
        'Wb': M('outline.base.width'), 'Db': M('outline.base.depth'),
        'rb_front': M('outline.base.r_plan_front'), 'rb_rear': M('outline.base.r_plan_rear'),
        'Wl': M('outline.lid.width'), 'Dl': M('outline.lid.depth'),
        'rl_front': M('outline.lid.r_plan_front'), 'rl_rear': M('outline.lid.r_plan_rear'),
        'T_lid': M('thickness.lid'), 'closed_rear': M('thickness.closed_rear'),
        'closed_front': M('thickness.closed_front'),
        'r_top': M('profile.r_top'), 'r_bottom': M('profile.r_bottom'),
        'display_inset': M('profile.display_edge_inset'), 'groove': M('profile.groove_height'),
        'feet_h': M('feet.height'),
        'hinge_z': M('hinge.axis_z'), 'hinge_y': M('hinge.axis_y'), 'lift_deg': M('hinge.lift_180_deg'),
        'setback': M('rear.lid_setback.depth'), 'seam': M('rear.knuckles.seam'),
    }
    # the set-back follows a cosine S-curve from |x| = sb_a (full set-back) to sb_b (none): 90 % of it
    # remains at 0.205 of the curve's length and 10 % at 0.795
    x90, x10 = M('rear.lid_setback.x_90'), M('rear.lid_setback.x_10')
    L = (x10 - x90) / (0.795 - 0.205)
    D['sb_a'], D['sb_b'] = x90 - 0.205 * L, x10 + 0.205 * L
    # deck at the sides: the closed thickness minus the lid (the lid rests on the deck at the sides)
    D['deck_rear'] = D['closed_rear'] - D['T_lid']
    D['deck_front'] = D['closed_front'] - D['T_lid']
    # the dark band seen from the side (groove) is the display edge plus the gap at the front middle
    D['display_h'] = D['groove'] - M('thickness.gap_front_middle')
    D['lid_z0'] = M('rear.lid_setback.z_ends')      # the lid's rear ends in front of the base's rear edge
    return D


def deck_y(D, z):
    return D['deck_rear'] + (D['deck_front'] - D['deck_rear']) * np.asarray(z, float) / D['Db']


# --------------------------------- geometry ------------------------------------
def plan_ring(W, Dp, z0, r_front, r_rear, inset, n=N_CORNER):
    """Plan outline (x, z) with different front and rear corner radii, offset inwards by inset. Always
    4 (n + 1) points, so that the rings of one loft match."""
    hw, za, zb = W / 2 - inset, z0 + inset, z0 + Dp - inset
    rf, rr = max(r_front - inset, 0.25), max(r_rear - inset, 0.25)
    pts = []
    for cx, cz, r, a0 in ((hw - rf, zb - rf, rf, 0.0), (-hw + rf, zb - rf, rf, 90.0),
                          (-hw + rr, za + rr, rr, 180.0), (hw - rr, za + rr, rr, 270.0)):
        for k in range(n + 1):
            a = math.radians(a0 + 90.0 * k / n)
            pts.append((cx + r * math.cos(a), cz + r * math.sin(a)))
    return np.array(pts)


def setback(D, x):
    """Set-back of the lid's rear edge at x: full between the hinges, a cosine S-curve to zero."""
    a, b = D['sb_a'], D['sb_b']
    t = np.clip((b - np.abs(np.asarray(x, float))) / (b - a), 0.0, 1.0)
    return D['setback'] * (0.5 - 0.5 * np.cos(math.pi * t))


def lid_outline(D, n=N_CORNER):
    """The lid's plan outline (x, z), counter-clockwise in (x, z): the rounded rectangle of plan_ring with
    the rear edge set back between the hinges."""
    P = plan_ring(D['Wl'], D['Dl'], D['lid_z0'], D['rl_front'], D['rl_rear'], 0.0, n)
    a, b = D['sb_a'], D['sb_b']
    xs = np.r_[-np.linspace(b, a, N_SETBACK), np.linspace(a, b, N_SETBACK)]
    rear = np.c_[xs, D['lid_z0'] + setback(D, xs)]      # from -b to +b: the edge from the left rear corner
    i = 3 * (n + 1)                                       # first point of the right rear corner
    return np.vstack([P[:i], rear, P[i:]])


def offset_ring(P, inset):
    """Closed polygon P (counter-clockwise) moved inwards by inset along its vertex normals (mitred)."""
    if inset == 0.0:
        return P.copy()
    e = np.roll(P, -1, 0) - P
    e /= np.linalg.norm(e, axis=1)[:, None]
    nrm = np.c_[-e[:, 1], e[:, 0]]                        # left normal of each edge: inwards
    n0, n1 = np.roll(nrm, 1, 0), nrm                      # edges before and after each vertex
    m = n0 + n1
    m /= np.linalg.norm(m, axis=1)[:, None]
    cos_half = np.clip((m * n1).sum(1), 0.2, 1.0)
    return P + m * (inset / cos_half)[:, None]


def loft_object(name, layers, ring):
    """Closed solid through rings of the plan outline: layers = [(inset, y(x, z))], bottom to top."""
    R = []
    for inset, yf in layers:
        P = ring(inset)
        R.append(np.c_[P[:, 0], yf(P[:, 0], P[:, 1]), P[:, 1]])
    N, K = len(R[0]), len(R)
    V = np.vstack(R)
    F = []
    for k in range(K - 1):
        a, b = k * N, (k + 1) * N
        for i in range(N):
            j = (i + 1) % N
            F += [(a + i, b + j, a + j), (a + i, b + i, b + j)]
    bot = hc.fill_plate(R[0][:, [0, 2]], [])
    top = hc.fill_plate(R[-1][:, [0, 2]], []) + (K - 1) * N
    F = np.vstack([np.array(F), bot, top[:, ::-1]])
    ob = hc.new_object(name, V, F)
    hc.outward_normals(ob.data)
    return ob


def base_skin(D):
    rb, rd = D['r_bottom'], BASE_TOP_R
    layers = []
    for k in range(N_EDGE + 1):                              # rounded lower edge, flat underside at y = 0
        t = 0.5 * math.pi * k / N_EDGE
        layers.append((rb * (1 - math.sin(t)), lambda x, z, t=t: np.full(len(x), rb * (1 - math.cos(t)))))
    for k in range(N_EDGE + 1):                              # rounded top edge, deck sloping along z
        t = 0.5 * math.pi * k / N_EDGE
        layers.append((rd * (1 - math.cos(t)), lambda x, z, t=t: deck_y(D, z) - rd + rd * math.sin(t)))
    ring = lambda inset: plan_ring(D['Wb'], D['Db'], 0.0, D['rb_front'], D['rb_rear'], inset)
    return loft_object('base_skin', layers, ring)


def lid_solid(D):
    T, e, s, c = D['T_lid'], D['display_h'], D['display_inset'], DISPLAY_CHAMFER
    rm, rt = LID_METAL_R, D['r_top']
    b = lambda z: deck_y(D, z) + LID_GAP
    lay = [(s + c, 0.0), (s, c), (s, e)]
    lay += [(rm * (1 - math.sin(t)), e + rm * (1 - math.cos(t)))
            for t in (0.5 * math.pi * k / N_EDGE for k in range(N_EDGE + 1))]
    lay += [(rt * (1 - math.cos(t)), T - rt + rt * math.sin(t))
            for t in (0.5 * math.pi * k / N_EDGE for k in range(N_EDGE + 1))]
    layers = [(ins, lambda x, z, h=h: b(z) + h) for ins, h in lay]
    P = lid_outline(D)
    if hc.poly_area(P) < 0:
        P = P[::-1]
    lid = loft_object('lid', layers, lambda inset: offset_ring(P, inset))
    # hinge knuckles: blocks hanging from the lid into the notches of the base, flush with the base's
    # underside and rear face (P13). They join the lid 1 mm deep behind its display edge, and stop 0.05 mm
    # under the lid's lower face further back.
    rb, s = D['r_bottom'], D['seam']
    z1 = D['knuckles']['z_front'] - s / 2
    zj = D['lid_z0'] + D['display_inset'] + DISPLAY_CHAMFER + 0.5
    y_in, y_b = deck_y(D, 0.0) + LID_GAP + 1.0, deck_y(D, 0.0) + LID_GAP - 0.05
    prof = [(z1, 0.0), (z1, y_in), (zj, y_in), (zj, y_b), (0.0, y_b)] + [
        (rb - rb * math.sin(t), rb - rb * math.cos(t)) for t in np.linspace(0.5 * math.pi, 0.0, N_EDGE + 1)]
    for side, (xa, xb) in D['knuckles']['x'].items():
        kn = fc.prism_object('knuckle_' + side, prof, xa + s / 2, xb - s / 2, axis='x')
        lid = boolean(lid, kn, 'UNION', 'lid')
    return lid


def prisms_object(name, polys, lo, hi, axis):
    """Several closed prisms in one object (one shell each): polygons as in fc.prism_object."""
    Vs, Fs, n0 = [], [], 0
    for poly in polys:
        P = np.asarray(poly, float)
        if hc.poly_area(P) < 0:
            P = P[::-1]
        tris = hc.fill_plate(P, [])
        n = len(P)

        def lift(w):
            W = np.full(n, float(w))
            return {'y': np.c_[P[:, 0], W, P[:, 1]], 'x': np.c_[W, P[:, 1], P[:, 0]],
                    'z': np.c_[P[:, 0], P[:, 1], W]}[axis]
        i = np.arange(n)
        j = (i + 1) % n
        Vs.append(np.vstack([lift(lo), lift(hi)]))
        Fs.append(np.vstack([tris[:, ::-1], tris + n, np.c_[i, j, j + n], np.c_[i, j + n, i + n]]) + n0)
        n0 += 2 * n
    ob = hc.new_object(name, np.vstack(Vs), np.vstack(Fs))
    hc.outward_normals(ob.data)
    return ob


def boolean(ob, tool, op, name):
    res, _ = hc.boolean_copy(ob, tool, name + '_new', op)
    fc.remove(ob)
    fc.remove(tool)
    res.name = res.data.name = name
    return res


def stadium(u0, u1, v0, v1, n=N_CORNER // 2):
    return fc.rounded_rect(u0, u1, v0, v1, 0.5 * min(u1 - u0, v1 - v0), n=n)


def inset_box(b, d):
    return (b[0] + d, b[1] - d, b[2] + d, b[3] - d)


def features(M, D):
    """Boxes (x0, x1, z0, z1) and points of the underside and the side openings, in the measurement frame."""
    U = M.d['underside']
    v = lambda e: float(e['v'])
    F = {}
    fr = U['foot_rear']
    F['foot_rear'] = (-v(fr['x_out']), v(fr['x_out']), v(fr['z_rear']), v(fr['z_front']))
    ff = U['feet_front']
    F['foot_front_left'] = (-v(ff['x_out']), -v(ff['x_in']), v(ff['z_rear']), v(ff['z_front']))
    F['foot_front_right'] = (v(ff['x_in']), v(ff['x_out']), v(ff['z_rear']), v(ff['z_front']))
    p = U['pad_mid']
    F['pad_mid'] = (v(p['x_left']), v(p['x_right']), v(p['z_rear']), v(p['z_front']))
    g = U['grilles']
    F['grille_left'] = (-v(g['x_out']), -v(g['x_in']), v(g['z_rear']), v(g['z_front']))
    F['grille_right'] = (v(g['x_in']), v(g['x_out']), v(g['z_rear']), v(g['z_front']))
    k = U['knuckles']
    F['knuckle_left'] = (-v(k['x_out']), -v(k['x_in']), 0.0, v(k['z_front']))
    F['knuckle_right'] = (v(k['x_in']), v(k['x_out']), 0.0, v(k['z_front']))
    F['front_band_z'] = v(U['front_band']['z_rear'])
    E = M.d['rear']['exhaust_slots']
    n, pitch = E['count'], v(E['pitch'])
    F['exhaust'] = {'x': [v(E['x_centre']) + pitch * (i - (n - 1) / 2) for i in range(n)], 'w': v(E['width']),
                    'y': (v(E['y_bottom']), v(E['y_top']))}
    D['knuckles'] = {'x': {'left': (F['knuckle_left'][0], F['knuckle_left'][1]),
                           'right': (F['knuckle_right'][0], F['knuckle_right'][1])}, 'z_front': v(k['z_front'])}
    F['screws'] = [(s * v(U[n]['x']), v(U[n]['z'])) for n in ('screw_rear', 'screw_mid', 'screw_front',
                                                               'screw_front_inner') for s in (-1, 1)]
    F['holes'] = [(v(U[n]['x']), v(U[n]['z']), v(U[n]['d'])) for n in ('hole_rear', 'dot_mid')]
    rows = []
    for name in ('intake_row_1', 'intake_row_2'):
        r = U[name]
        n, per = r['slots'], r['slots_per_group']
        pitch, gap, w = v(r['pitch']), v(r['group_gap']), v(r['width'])
        groups = n // per
        span = (groups - 1) * ((per - 1) * pitch + gap) + (per - 1) * pitch
        xs = [-span / 2 + gi * ((per - 1) * pitch + gap) + j * pitch for gi in range(groups) for j in range(per)]
        rows.append({'x': xs, 'w': w, 'z': (v(r['z_rear']), v(r['z_front']))})
    F['slot_rows'] = rows
    O = M.d['openings']
    F['openings'] = {}
    for name, o in O.items():
        F['openings'][name] = {'face': o['face'], 'z': (v(o['z_rear']), v(o['z_front'])), 'h': v(o['height']),
                               'y': v(o['y_centre'])}
    return F


def build_base(M, D, F):
    t0 = time.time()
    base = base_skin(D)
    W, Db = D['Wb'], D['Db']
    # front band: the underside rises towards the front edge
    z0, rise = F['front_band_z'], FRONT_BAND_RISE
    yb = lambda z: rise * (z - z0) / (Db - z0)
    band = fc.prism_object('band_cut', [(z0 - 3, yb(z0 - 3)), (z0 - 3, -3.0), (Db + 3, -3.0), (Db + 3, yb(Db + 3))],
                           -W / 2 - 3, W / 2 + 3, axis='x')
    base = boolean(base, band, 'DIFFERENCE', 'base')
    skin = bpy.data.objects.new('base_hull_src', base.data.copy())       # for the hull of the reference
    # notches of the hinge knuckles through the full height, open to the rear, the seams included
    s = D['seam']
    box = lambda x0, x1, z0, z1: [(x0, z0), (x1, z0), (x1, z1), (x0, z1)]
    notches = prisms_object('knuckle_cut', [box(b[0] - s / 2, b[1] + s / 2, b[2] - 3, b[3] + s / 2)
                                            for b in (F['knuckle_left'], F['knuckle_right'])],
                            -3.0, D['deck_rear'] + 3, 'y')
    base = boolean(base, notches, 'DIFFERENCE', 'base')
    # exhaust slots on the rear face
    ex = F['exhaust']
    polys = [stadium(x - ex['w'] / 2, x + ex['w'] / 2, ex['y'][0], ex['y'][1]) for x in ex['x']]
    base = boolean(base, prisms_object('exhaust', polys, -3.0, EXHAUST_DEPTH, 'z'), 'DIFFERENCE', 'base')
    # feet: a shallow ring round each rubber, the rubber standing below the underside
    feet = [F['foot_rear'], F['foot_front_left'], F['foot_front_right']]
    rings = prisms_object('foot_rings', [stadium(*b) for b in feet + [F['pad_mid']]], -3.0, FOOT_RING_DEPTH, 'y')
    base = boolean(base, rings, 'DIFFERENCE', 'base')
    rubber = prisms_object('rubber', [stadium(*inset_box(b, FOOT_RUBBER_INSET)) for b in feet]
                           + [stadium(*inset_box(F['pad_mid'], PAD_RUBBER_INSET))],
                           -D['feet_h'], FOOT_RING_DEPTH + 0.5, 'y')
    base = boolean(base, rubber, 'UNION', 'base')
    # pockets in the underside: intake slots, grilles, screws, holes
    slots = []
    for r in F['slot_rows']:
        for x in r['x']:
            slots.append(stadium(x - r['w'] / 2, x + r['w'] / 2, r['z'][0], r['z'][1], n=4))
    base = boolean(base, prisms_object('slots', slots, -3.0, SLOT_DEPTH, 'y'), 'DIFFERENCE', 'base')
    grilles = [fc.rounded_rect(*F[k], 1.0) for k in ('grille_left', 'grille_right')]
    base = boolean(base, prisms_object('grilles', grilles, -3.0, GRILLE_DEPTH, 'y'), 'DIFFERENCE', 'base')
    screws = [fc.circle(x, z, SCREW_D / 2) for x, z in F['screws']]
    base = boolean(base, prisms_object('screws', screws, -3.0, SCREW_DEPTH, 'y'), 'DIFFERENCE', 'base')
    holes = [fc.circle(x, z, d / 2) for x, z, d in F['holes']]
    base = boolean(base, prisms_object('holes', holes, -3.0, HOLE_DEPTH, 'y'), 'DIFFERENCE', 'base')
    # openings on the sides
    for face, sx in (('left', -1.0), ('right', 1.0)):
        polys_p, polys_l = [], []
        for name, o in F['openings'].items():
            if o['face'] != face:
                continue
            z0_, z1_ = o['z']
            y0_, y1_ = o['y'] - o['h'] / 2, o['y'] + o['h'] / 2
            shape = PORT_SHAPE.get(name, 0.3)
            if shape == 'stadium':
                P = stadium(z0_, z1_, y0_, y1_)
            elif shape == 'circle':
                P = fc.circle(0.5 * (z0_ + z1_), o['y'], 0.5 * (z1_ - z0_))
            else:
                P = fc.rounded_rect(z0_, z1_, y0_, y1_, shape)
            (polys_l if name.startswith('led') else polys_p).append(P)
        for polys, depth in ((polys_p, PORT_DEPTH), (polys_l, LED_DEPTH)):
            if polys:
                lo, hi = sorted((sx * (W / 2 + 3), sx * (W / 2 - depth)))
                base = boolean(base, prisms_object('openings', polys, lo, hi, 'x'), 'DIFFERENCE', 'base')
    print('  base built in %.1f s' % (time.time() - t0))
    return base, skin


# ---------------------------------- outputs -----------------------------------
def to_stl_frame(me, D):
    """Measurement frame -> STL frame: X = x, Y = D/2 - z, Z = y."""
    me.transform(Matrix(((1, 0, 0, 0), (0, 0, -1, D['Db'] / 2), (0, 1, 0, 0), (0, 0, 0, 1))))
    me.update()


def hull_arrays(ob):
    """Convex hull (vertices, triangles) of an object's vertices."""
    import bmesh
    bm = bmesh.new()
    for v in ob.data.vertices:
        bm.verts.new(v.co)
    bmesh.ops.convex_hull(bm, input=bm.verts[:])
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
    bmesh.ops.triangulate(bm, faces=bm.faces[:])
    me = bpy.data.meshes.new('hull')
    bm.to_mesh(me)
    bm.free()
    hc.outward_normals(me)
    V, Fh = hc.mesh_arrays(me)
    bpy.data.meshes.remove(me)
    return V, Fh


def extents(me):
    co = np.array([v.co[:] for v in me.vertices])
    return co.min(0), co.max(0)


def write_reference(path, M, D, F, base_hull, lid_hull, checks):
    r2 = lambda a: [[round(float(x), 3) for x in row] for row in a]
    feet = [{'kind': 'rear_bar', 'ring': F['foot_rear'], 'rubber': inset_box(F['foot_rear'], FOOT_RUBBER_INSET)}]
    for side in ('left', 'right'):
        b = F['foot_front_' + side]
        feet.append({'kind': 'front_' + side, 'ring': b, 'rubber': inset_box(b, FOOT_RUBBER_INSET)})
    feet.append({'kind': 'pad_mid', 'ring': F['pad_mid'], 'rubber': inset_box(F['pad_mid'], PAD_RUBBER_INSET)})
    for f in feet:
        f['shape'] = 'stadium (x0, x1, z0, z1)'
        f['y_lowest'] = -D['feet_h']
        f['ring'] = [round(x, 2) for x in f['ring']]
        f['rubber'] = [round(x, 2) for x in f['rubber']]
    rows = [{'x_centres': [round(x, 2) for x in r['x']], 'slot_width': round(r['w'], 2),
             'z': [round(r['z'][0], 2), round(r['z'][1], 2)]} for r in F['slot_rows']]
    ref = {
        'source': {'measurements': 'measurements.json (read_photos.py, from the user\'s phone photos)',
                   'model': 'vivobook_model.py', 'units': 'mm'},
        'frame': "measurement frame, mm: x width (+ right), y up (base's underside 0), z depth (base's rear "
                 'outline 0, front edge %.2f)' % D['Db'],
        'sd': {'width': M.d['outline']['base']['width']['sd'], 'depth': M.d['outline']['base']['depth']['sd'],
               'features_x': 0.6, 'features_z': 0.5, 'thickness': M.d['thickness']['base_rear']['sd']},
        'features': {
            'side_wall_x': round(D['Wb'] / 2, 3), 'bottom_y': 0.0, 'front_z': round(D['Db'], 3),
            'deck_y_rear': round(D['deck_rear'], 3), 'deck_y_front': round(D['deck_front'], 3),
            'plan_radius_front': D['rb_front'], 'plan_radius_rear': D['rb_rear'],
            'edge_radius_bottom': D['r_bottom'], 'edge_radius_top': BASE_TOP_R,
            'front_band': {'z0': round(F['front_band_z'], 2), 'rise': FRONT_BAND_RISE},
            'feet': feet,
            'intake_slots': {'rows': rows, 'count': sum(len(r['x']) for r in F['slot_rows'])},
            'grilles': [[round(x, 2) for x in F[k]] for k in ('grille_left', 'grille_right')],
            'screws': [{'x': round(x, 2), 'z': round(z, 2), 'head': 'flush or sunk'} for x, z in F['screws']],
            'holes': [{'x': round(x, 2), 'z': round(z, 2), 'd': round(d, 2)} for x, z, d in F['holes']],
            'knuckle_notches': {'boxes': [[round(F[k][0] - D['seam'] / 2, 2), round(F[k][1] + D['seam'] / 2, 2),
                                           -3.0, round(F[k][3] + D['seam'] / 2, 2)]
                                          for k in ('knuckle_left', 'knuckle_right')],
                                'note': '(x0, x1, z0, z1) through the full height, open at the rear: the '
                                        "lid's hinge knuckles fill them with the lid closed"},
            'exhaust_slots': {'x_centres': [round(x, 2) for x in F['exhaust']['x']], 'width': round(F['exhaust']['w'], 2),
                              'y': [round(F['exhaust']['y'][0], 2), round(F['exhaust']['y'][1], 2)],
                              'face': 'rear (z = 0)', 'shape': 'stadium'},
            'side_openings': {name: {'face': o['face'], 'z': [round(o['z'][0], 2), round(o['z'][1], 2)],
                                     'y': [round(o['y'] - o['h'] / 2, 2), round(o['y'] + o['h'] / 2, 2)]}
                              for name, o in F['openings'].items()},
        },
        'lid': {'width': D['Wl'], 'depth': D['Dl'], 'z': [round(D['lid_z0'], 3), round(D['lid_z0'] + D['Dl'], 3)],
                'thickness': D['T_lid'], 'plan_radius_front': D['rl_front'], 'plan_radius_rear': D['rl_rear'],
                'edge_radius_top': D['r_top'], 'display_edge_inset': D['display_inset'],
                'display_edge_height': round(D['display_h'], 2), 'rests_on': 'the deck at the sides',
                'gap_front_middle': M('thickness.gap_front_middle'),
                'rear_setback': {'depth': D['setback'], 'full_inside_abs_x': round(D['sb_a'], 2),
                                 'none_outside_abs_x': round(D['sb_b'], 2), 'shape': 'cosine S-curve'},
                'knuckles': {'boxes': [[round(xa + D['seam'] / 2, 2), round(xb - D['seam'] / 2, 2),
                                        0.0, round(D['knuckles']['z_front'] - D['seam'] / 2, 2)]
                                       for xa, xb in D['knuckles']['x'].values()],
                             'y': [0.0, 'the lid'],
                             'note': "(x0, x1, z0, z1): hinge arms of the lid, flush with the base's underside "
                                     'with the lid closed. They turn with the lid about the hinge axis.'},
                'hull_vertices': r2(lid_hull[0]), 'hull_triangles': lid_hull[1].tolist()},
        'hinge': {'axis_z': D['hinge_z'], 'axis_y': D['hinge_y'], 'lift_180_deg': D['lift_deg'],
                  'note': 'the lid turns about the axis, and at 180 deg the base rests tilted by lift_180_deg on '
                          "the lid's rear end"},
        'assumed': {'base_top_edge_radius': BASE_TOP_R, 'front_band_rise': FRONT_BAND_RISE,
                    'feet_height': D['feet_h'],
                    'lid_metal_lower_edge_radius': LID_METAL_R, 'display_edge_chamfer': DISPLAY_CHAMFER,
                    'pocket_depths': {'intake_slots': SLOT_DEPTH, 'grilles': GRILLE_DEPTH, 'screws': SCREW_DEPTH,
                                      'holes': HOLE_DEPTH, 'side_openings': PORT_DEPTH, 'lights': LED_DEPTH,
                                      'exhaust': EXHAUST_DEPTH, 'foot_rings': FOOT_RING_DEPTH,
                                      'note': 'the model is solid: the openings end in pockets of these depths'}},
        'checks': checks,
        'hull_vertices': r2(base_hull[0]),
        'hull_triangles': base_hull[1].tolist(),
    }
    plain = lambda o: o.tolist() if hasattr(o, 'tolist') else str(o)        # numpy scalars and arrays
    with open(path, 'w') as f:
        json.dump(ref, f, indent=1, default=plain)
        f.write('\n')


def render(parts, D, outdir, samples, res):
    """Stills of the model in the STL frame: closed from above, underside, both sides, the rear."""
    hc.setup_render(samples, res, part_rgb=ALU_RGB, part_rough=ALU_ROUGH)
    lid_me, base_me = parts
    W, Dh = D['Wb'], D['Db'] / 2
    flip = Matrix.Rotation(math.pi, 4, 'Y')
    lid_u, base_u = lid_me.copy(), base_me.copy()
    for me in (lid_u, base_u):
        me.transform(Matrix.Translation((0, 0, D['closed_rear'] + 2)) @ flip)
    z_mid = 7.5
    shots = [
        ('model_closed', [(base_me, (0, 0, 0), 'lid'), (lid_me, (0, 0, 0), 'lid')], (0, 0, z_mid), (0.55, -0.85, 0.75), 470.0),
        ('model_underside', [(base_u, (0, 0, 0), 'lid'), (lid_u, (0, 0, 0), 'lid')], (0, 0, z_mid), (0.40, -0.75, 0.95), 450.0),
        ('model_left', [(base_me, (0, 0, 0), 'lid'), (lid_me, (0, 0, 0), 'lid')],
         (-W / 2, Dh - 70.0, z_mid), (-1.0, -0.35, 0.30), 150.0),
        ('model_right', [(base_me, (0, 0, 0), 'lid'), (lid_me, (0, 0, 0), 'lid')],
         (W / 2, Dh - 50.0, z_mid), (1.0, -0.35, 0.30), 130.0),
        ('model_rear', [(base_me, (0, 0, 0), 'lid'), (lid_me, (0, 0, 0), 'lid')],
         (150.0, Dh, z_mid), (0.35, 1.0, 0.45), 90.0),
    ]
    files = fc.render_closeups(shots, outdir, samples, res)
    for me in (lid_u, base_u):
        bpy.data.meshes.remove(me)
    return files


def main():
    args = parse_args()
    t0 = time.time()
    hc.clear_scene()
    M = Meas(args.measurements)
    D = dims(M)
    F = features(M, D)
    print('base %.2f x %.2f, deck %.2f -> %.2f; lid %.2f x %.2f x %.2f' % (
        D['Wb'], D['Db'], D['deck_rear'], D['deck_front'], D['Wl'], D['Dl'], D['T_lid']))
    lid = lid_solid(D)
    base, skin = build_base(M, D, F)
    base_hull = hull_arrays(skin)
    lid_hull = hull_arrays(lid)
    fc.remove(skin)

    stl_dir, snap_dir = os.path.join(HERE, 'stls'), os.path.join(HERE, 'snapshot')
    os.makedirs(stl_dir, exist_ok=True)
    os.makedirs(snap_dir, exist_ok=True)
    checks = []
    # extents in the measurement frame, before the frame change
    lo, hi = extents(base.data)
    checks.append({'part': 'base extents', 'width': float(hi[0] - lo[0]), 'depth': float(hi[2] - lo[2]),
                   'expected': [D['Wb'], D['Db']],
                   'ok': bool(abs(hi[0] - lo[0] - D['Wb']) < 0.01 and abs(hi[2] - lo[2] - D['Db']) < 0.01)})
    Vl = np.array([v.co[:] for v in lid.data.vertices])
    body = Vl[Vl[:, 1] >= deck_y(D, Vl[:, 2]) + LID_GAP - 0.01]          # the lid without its knuckles
    lo, hi = body.min(0), body.max(0)
    checks.append({'part': 'lid extents (without the knuckles)', 'width': float(hi[0] - lo[0]),
                   'depth': float(hi[2] - lo[2]), 'rear_z': float(lo[2]), 'expected': [D['Wl'], D['Dl'], D['lid_z0']],
                   'ok': bool(abs(hi[0] - lo[0] - D['Wl']) < 0.01 and abs(hi[2] - lo[2] - D['Dl']) < 0.01
                              and abs(lo[2] - D['lid_z0']) < 0.01)})
    t_lid = float((Vl[:, 1] - deck_y(D, Vl[:, 2]) - LID_GAP).max())
    Vs = np.array([v.co[:] for v in base.data.vertices])
    checks.append({'part': 'lid thickness', 'value': t_lid, 'expected': D['T_lid'], 'ok': bool(abs(t_lid - D['T_lid']) < 0.01)})
    top = float(Vs[:, 1].max())
    checks.append({'part': 'base thickness at the rear', 'value': top, 'expected': float(deck_y(D, BASE_TOP_R)),
                   'ok': bool(abs(top - float(deck_y(D, BASE_TOP_R))) < 0.01)})
    low = float(Vs[:, 1].min())
    checks.append({'part': 'feet below the underside', 'value': -low, 'expected': D['feet_h'],
                   'ok': bool(abs(low + D['feet_h']) < 0.01)})

    parts = {}
    for ob, stem in ((lid, 'vivobook_lid'), (base, 'vivobook_base')):
        to_stl_frame(ob.data, D)
        fc.clean_mesh(ob.data)          # weld, drop degenerate faces, flip collinear triangles (float32 STL)
        parts[stem] = ob
    Vb_, Fb_ = hc.mesh_arrays(parts['vivobook_base'].data)
    Vl_, Fl_ = hc.mesh_arrays(parts['vivobook_lid'].data)
    closed = hc.new_object('vivobook_closed', np.vstack([Vb_, Vl_]), np.vstack([Fb_, Fl_ + len(Vb_)]))
    hc.outward_normals(closed.data)
    parts['vivobook_closed'] = closed
    for stem, ob in parts.items():
        r = hc.check_mesh(ob.data, stem)
        path = os.path.join(stl_dir, stem + '.stl')
        hc.export_stl(ob, path)
        imp = hc.import_stl(path)
        r2 = hc.check_mesh(imp.data, stem + ' (STL re-import)')
        fc.remove(imp)
        for rr in (r, r2):
            rr['ok'] = bool(rr['ok']) and rr['shells'] == (2 if stem == 'vivobook_closed' else 1)
            checks.append({k: rr[k] for k in ('part', 'ok', 'watertight', 'shells', 'self_intersections',
                                               'normals_outward', 'volume_mm3', 'size_mm')})
        print('  %-28s %s  shells %d  size %s' % (stem, 'ok' if r2['ok'] else 'FAILED', r2['shells'],
                                                  ' x '.join('%.2f' % s for s in r2['size_mm'])))
    write_reference(os.path.join(HERE, 'vivobook_reference.json'), M, D, F, base_hull, lid_hull, checks)
    if not args.no_render:
        render((parts['vivobook_lid'].data, parts['vivobook_base'].data), D, snap_dir, args.samples, tuple(args.res))
    bad = [c['part'] for c in checks if not c['ok']]
    print('done in %.0f s; %s' % (time.time() - t0, 'ALL CHECKS PASS' if not bad else 'FAILED: ' + ', '.join(bad)))
    if bad:
        sys.exit(1)


if __name__ == '__main__':
    main()
