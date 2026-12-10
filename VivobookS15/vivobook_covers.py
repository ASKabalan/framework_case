# -----------------------------------------------------------------------------
# ASUS Vivobook S 15 OLED (S5506WA): measuring kit and covers (Blender, headless)
#
#   blender --background --factory-startup --python VivobookS15/vivobook_covers.py -- --stage kit
#   blender --background --factory-startup --python VivobookS15/vivobook_covers.py -- --stage kit --no-render
#
# Input : measurements.json and vivobook_model.py (next to this script). The kit derives from the model of
#         the laptop, which derives from the user's photos. FullCover/fullcover_case.py and
#         HexaCover/framework13pro_case.py provide the mesh helpers, the checks and the renderer.
# Output: stls/kit_lid_ring.stl, stls/kit_base_frame.stl, stls/kit_gauge_plate.stl (print orientation),
#         snapshot/closeup_kit_*.png, kit_report.json
#
# What the kit stage builds (order 1, read by MEASURING_KIT.md)
#   * the lid ring: the top cover's wall, KIT_CLEAR loose round the lid, on a rim that rests on the lid's
#     top. Slots through the rim at numbered stations take strips of paper into the gap;
#   * the base frame: the bottom cover's wall, KIT_CLEAR loose round the base, on a floor band that rests on
#     the underside with the laptop upside down. Numbered stations as on the ring, holes round the rubber
#     feet, windows with ticks round the side openings, and one grip tab per side that reaches GRIP past
#     the base's side, as the bottom cover's walls will;
#   * the gauge plate: tapered slot gauges for the thicknesses, a wedge for the height of the feet, radius
#     leaves, nine profile templates for the depth of the lid's metal edge, a pair of clip samples for each
#     template, and the rear-left corner of each cover for the hinge test.
# The final stage (the covers) follows the kit's readings.
#
# Frames
#   measurement frame (as measurements.json): x across (+ right), y up from the base's underside, z forwards
#   from the base's rear outline.
#   lid frame: x as above, w up from the lid's top (w = 0 on the lid's top, the lid below), z along the lid.
#   The lid's top falls by 2 mm from the rear to the front, so the lid frame turns with it.
# -----------------------------------------------------------------------------

# ============================== PARAMETERS ===================================
# lid ring and base frame
KIT_CLEAR       = 1.00   # gap to the laptop's outline on every side: about ten sheets of office paper
KIT_WALL        = 1.00   # wall thickness, as the covers'
RING_RIM_T      = 1.20   # ring: thickness of the rim resting on the lid's top
RING_BAND       = 12.0   # ring: the rim reaches this far inside the lid's outline
RING_DEPTH      = 4.0    # ring: the wall reaches this far below the lid's top (straight side: 2.0-4.1)
FRAME_FLOOR_T   = 1.00   # frame: floor thickness, as the bottom cover's
FRAME_BAND      = 12.0   # frame: width of the floor band inside the wall
FRAME_WALL_UP   = 3.0    # frame: the walls reach this far above the deck, along the lid's side
SLOT_LEN        = 12.0   # station slots: length along the wall, for strips of paper 10 mm wide
SLOT_IN         = 3.0    # station slots: reach this far inside the laptop's outline
SLOT_NOTCH      = 0.5    # station slots: cut this far into the wall's inner face, over this height
FOOT_HOLE_CLEAR = 1.00   # frame: holes this much larger than the rubber of each foot, per side
PORT_MARGIN     = 2.0    # frame: windows this much larger than each side opening, per side
GRIP            = 0.35   # grip tabs, bottom corner: reach this far past the base's side, under the lead-in
GRIP_TOP_DROP   = 1.0    # frame: the tabs end this far below the deck (the bottom cover's wall top)
TAB_LEN         = 40.0   # frame: length of each grip tab
TAB_SLIT        = 1.0    # frame: slit either side of a tab
TAB_Z           = 170.0  # frame: z of the tabs' centre
# gauge plate
PLATE_BED       = (250.0, 210.0)   # the gauge plate fits a bed of this size (X, Y), mm
PLATE_MARGIN    = 5.0    # free band round the pieces of the gauge plate, for the skirt
GAUGE_T         = 5.0    # slot gauges: thickness (along the laptop's edge in use)
GAUGE_ARM       = 9.0    # slot gauges: width of each jaw
GAUGE_TAPER     = 1 / 15 # slot gauges: change of the slot's width per mm along it
GAUGE_ENTRY     = 5.0    # slot gauges: flared entry before the graduated taper
GAUGE_BACK      = 10.0   # slot gauges: solid end behind the narrow end of the slot
SLOT_RANGES     = (('C', 'closed', 13.0, 16.6), ('L', 'lid', 5.2, 6.6), ('B', 'base', 7.2, 10.8))
WEDGE           = (0.6, 2.6, 60.0, 12.0)   # feet wedge: thin end, thick end, length, width
WEDGE_FROM      = 0.8    # feet wedge: graduations from this thickness (the thin end is too thin to mark)
RADII           = [0.5 * k for k in range(1, 15)]   # radius leaves: 0.5 to 7.0 mm
LEAF_T          = 6.0    # radius leaves: thickness (vertical in use)
LEAF_ARM        = 5.0    # radius leaves: width of the two arms round the corner
TEMPLATE_T      = 2.0    # profile templates: thickness
TEMPLATE_STEP   = 0.25   # profile templates: depth of the lid's metal edge in these steps
TEMPLATE_DEPTHS = tuple(TEMPLATE_STEP * (k - 4) for k in range(9))   # T1-T9: depth of the metal edge, from the model's
TOOTH           = 0.40   # profile templates: the tooth reaches this far under the lid's metal edge
SAMPLE_LEN      = 40.0   # clip samples: length along the lid's side
CLIP_REACH      = (0.25, 0.40)          # clip samples: reach of the clip inside the lid's side face
CLIP_DEPTHS     = TEMPLATE_DEPTHS       # clip samples: one per template and reach, CLIP_GAP below its depth
# top cover (clip samples and the top corner piece)
TOP_CLEAR       = 0.40   # gap between the lid's side and the top cover's wall
TOP_WALL        = 1.00   # wall thickness
TOP_PLATE       = 1.00   # plate thickness
TOP_BAND        = 10.0   # clip samples: plate band over the lid's top
CLIP_GAP        = 0.10   # the clip's top face sits this far below the metal edge
CLIP_H          = 0.70   # vertical thickness of the clip
CLIP_LEADIN     = 0.35   # 45 deg snap-on chamfer on the clip's lower inner edge
CLIP_GUSSET     = 0.30   # 45 deg print support above the clip, inside the clearance gap
STOP_DEPTH      = 2.5    # rear stop of the top cover: reaches this far below the lid's top
# bottom cover (bottom corner piece)
BOT_CLEAR       = 0.15   # gap between the base and the cover's floor and walls
BOT_T           = 1.00   # floor and wall thickness
BOT_WALL_DROP   = 1.0    # wall top below the deck
BOT_REAR_Z      = 9.0    # the bottom cover starts this far in front of the base's rear outline
BOT_BAND        = 12.0   # bottom corner piece: floor band along the side
BOT_REAR_STRIP  = 28.0   # bottom corner piece: the floor is whole from BOT_REAR_Z to this z
CORNER_SIZE     = 70.0   # corner pieces: size along x and z
# engraving
TEXT_H          = 4.0    # height of the station numbers
LABEL_IN        = 10.3   # ring and frame: labels this far inside the outline, under the station numbers
TEXT_DEPTH      = 0.5    # engraving depth on flat faces
TICK_W          = 0.5    # width of ticks
TICK_PROUD      = 0.4    # ticks on the walls stand this far proud of the wall
GAUGE_TEXT      = 3.0    # height of the numbers on the gauges
TICK_DEPTH      = 0.4    # engraving depth of the gauges' graduations
PLATE_GAP       = 5.0    # spacing of the pieces on the gauge plate

# ============================ BUILD SETTINGS =================================
KIT_RGB, KIT_ROUGH = (0.10, 0.28, 0.55), 0.85      # preview colour of the kit (the covers' blue PETG)

# -----------------------------------------------------------------------------
import bpy
import bmesh
import numpy as np
import math, os, sys, json, time, argparse, importlib.util
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree

HERE = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location('vivobook_model', os.path.join(HERE, 'vivobook_model.py'))
vm = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(vm)          # library import: the model's main() does not run
fc, hc = vm.fc, vm.hc


def parse_args():
    argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    ap = argparse.ArgumentParser(description='Vivobook S 15 measuring kit and covers')
    ap.add_argument('--stage', choices=('kit', 'final'), default='kit')
    ap.add_argument('--measurements', default=os.path.join(HERE, 'measurements.json'))
    ap.add_argument('--only', nargs='*', default=None, help='kit pieces to build: ring frame plate')
    ap.add_argument('--no-render', action='store_true')
    ap.add_argument('--samples', type=int, default=32)
    ap.add_argument('--res', type=int, nargs=2, default=(1600, 1000))
    return ap.parse_args(argv)


# ================================ GEOMETRY ===================================
def ccw(P):
    P = np.asarray(P, float)
    return P if hc.poly_area(P) > 0 else P[::-1].copy()


def grow(P, d):
    """Counter-clockwise polygon P moved outwards by d (inwards for d < 0), mitred."""
    return vm.offset_ring(ccw(P), -d)


def slab(name, outer, holes, lo, hi, axis='y'):
    """Prism of a polygon with holes, from lo to hi along axis: 'y': polygons in (x, z); 'z': in (x, y)."""
    outer = ccw(outer)
    holes = [ccw(H)[::-1] for H in holes]
    loops = [outer] + holes
    tris = hc.fill_plate(outer, holes)
    allp = np.vstack(loops)
    n = len(allp)

    def lift(w):
        W = np.full(n, float(w))
        return {'y': np.c_[allp[:, 0], W, allp[:, 1]], 'z': np.c_[allp[:, 0], allp[:, 1], W],
                'x': np.c_[W, allp[:, 1], allp[:, 0]]}[axis]
    V = np.vstack([lift(lo), lift(hi)])
    F = [tris[:, ::-1], tris + n]
    k = 0
    for L in loops:
        m = len(L)
        i = np.arange(m) + k
        j = (np.arange(m) + 1) % m + k
        F += [np.c_[i, j, j + n], np.c_[i, j + n, i + n]]
        k += m
    ob = hc.new_object(name, V, np.vstack(F))
    hc.outward_normals(ob.data)
    return ob


def loft(name, rings, cap_axes):
    """Closed solid through rings of equal vertex count (first to last); the end caps are triangulated in
    the two coordinates cap_axes."""
    R = [np.asarray(r, float) for r in rings]
    N, K = len(R[0]), len(R)
    V = np.vstack(R)
    F = []
    for k in range(K - 1):
        a, b = k * N, (k + 1) * N
        for i in range(N):
            j = (i + 1) % N
            F += [(a + i, b + j, a + j), (a + i, b + i, b + j)]
    bot = hc.fill_plate(R[0][:, cap_axes], [])
    top = hc.fill_plate(R[-1][:, cap_axes], []) + (K - 1) * N
    ob = hc.new_object(name, V, np.vstack([np.array(F), bot, top[:, ::-1]]))
    hc.outward_normals(ob.data)
    return ob


def boxes_object(name, boxes):
    """Axis-aligned boxes ((x0, y0, z0), (x1, y1, z1)) in one object, one shell each."""
    Vs, Fs = [], []
    cube = np.array([[0, 2, 1], [0, 3, 2], [4, 5, 6], [4, 6, 7], [0, 1, 5], [0, 5, 4],
                     [1, 2, 6], [1, 6, 5], [2, 3, 7], [2, 7, 6], [3, 0, 4], [3, 4, 7]])
    for k, (lo, hi) in enumerate(boxes):
        (x0, y0, z0), (x1, y1, z1) = lo, hi
        Vs.append([(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0),
                   (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)])
        Fs.append(cube + 8 * k)
    ob = hc.new_object(name, np.array(Vs, float).reshape(-1, 3), np.vstack(Fs))
    hc.outward_normals(ob.data)
    return ob


def tidy(ob):
    """Drop the wire edges and loose vertices a boolean can leave behind."""
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    wire = [e for e in bm.edges if not e.link_faces]
    if wire:
        bmesh.ops.delete(bm, geom=wire, context='EDGES')
    loose = [v for v in bm.verts if not v.link_faces]
    if loose:
        bmesh.ops.delete(bm, geom=loose, context='VERTS')
    bm.to_mesh(ob.data)
    bm.free()
    ob.data.update()
    return ob


def union(a, b, name):
    return tidy(vm.boolean(a, b, 'UNION', name))


def diff(a, b, name):
    return tidy(vm.boolean(a, b, 'DIFFERENCE', name))


def transform(ob, Mx):
    ob.data.transform(Mx)
    ob.data.update()
    hc.outward_normals(ob.data)
    return ob


def place_on_bed(ob):
    """Centre in XY and lift so that min Z = 0."""
    co = np.array([v.co[:] for v in ob.data.vertices])
    c = (co.max(0) + co.min(0)) / 2
    ob.data.transform(Matrix.Translation((-c[0], -c[1], -co[:, 2].min())))
    ob.data.update()
    return ob


def bbox(ob):
    co = np.array([v.co[:] for v in ob.data.vertices])
    return co.min(0), co.max(0)


# lid frame -> measurement frame, and the print orientations
def lid_frame(D):
    """4x4 matrix from the lid frame (x, w, z) to the measurement frame: the lid's top is the plane w = 0."""
    s = (D['deck_front'] - D['deck_rear']) / D['Db']
    q = math.hypot(1.0, s)
    uw, uz = Vector((0.0, 1.0 / q, -s / q)), Vector((0.0, s / q, 1.0 / q))
    o = Vector((0.0, D['deck_rear'] + vm.LID_GAP + D['T_lid'], 0.0))
    Mx = Matrix.Identity(4)
    for r in range(3):
        Mx[r][0], Mx[r][1], Mx[r][2], Mx[r][3] = (1.0 if r == 0 else 0.0), uw[r], uz[r], o[r]
    return Mx


PRINT_FROM_LID = Matrix(((1, 0, 0, 0), (0, 0, 1, 0), (0, -1, 0, 0), (0, 0, 0, 1)))    # (x, w, z) -> (x, z, -w)
PRINT_FROM_MEAS = Matrix(((1, 0, 0, 0), (0, 0, -1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))   # (x, y, z) -> (x, -z, y)


# ================================ ENGRAVING ==================================
def glyph_bmesh(s, h):
    """Solid letters of string s from Blender's built-in font: digits h tall, centred on (0, 0) in (u, v),
    from w = -0.5 to 0.5."""
    cu = bpy.data.curves.new('glyphs', 'FONT')
    cu.body = s
    cu.size = h / 0.70                    # the built-in font's digits are 0.70 of the size
    cu.extrude = 0.5
    cu.resolution_u = 3
    ob = bpy.data.objects.new('glyphs', cu)
    bpy.context.scene.collection.objects.link(ob)
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
    bpy.data.objects.remove(ob, do_unlink=True)
    bpy.data.curves.remove(cu)
    bm = bmesh.new()
    bm.from_mesh(me)
    bpy.data.meshes.remove(me)
    bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-4)
    bmesh.ops.triangulate(bm, faces=bm.faces[:])
    co = np.array([v.co[:] for v in bm.verts])
    c = (co.max(0) + co.min(0)) / 2
    bmesh.ops.translate(bm, verts=bm.verts[:], vec=(-c[0], -c[1], 0.0))
    return bm, co.max(0) - co.min(0)


def text_size(s, h):
    bm, size = glyph_bmesh(s, h)
    bm.free()
    return size


def face_matrix(c, eu, ev, depth, proud):
    """Local (u, v, w) of a glyph or a tick -> world: reading along eu, upright along ev, w = -0.5..0.5
    spanning depth below the face to proud above it (n = eu x ev, out of the face)."""
    eu, ev = Vector(eu).normalized(), Vector(ev).normalized()
    n = eu.cross(ev)
    Mx = Matrix.Identity(4)
    span, mid = depth + proud, (proud - depth) / 2
    for r in range(3):
        Mx[r][0], Mx[r][1], Mx[r][2] = eu[r], ev[r], n[r] * span
        Mx[r][3] = c[r] + n[r] * mid
    return Mx


def marks_object(name, texts=(), ticks=()):
    """One object holding glyphs and ticks set into faces.
    texts: (string, height, centre, eu, ev, depth, proud); ticks: (centre, eu, ev, length along eu,
    width along ev, depth, proud)."""
    bm = bmesh.new()
    for s, h, c, eu, ev, depth, proud in texts:
        g, _ = glyph_bmesh(s, h)
        g.transform(face_matrix(c, eu, ev, depth, proud))
        me = bpy.data.meshes.new('g')
        g.to_mesh(me)
        g.free()
        bm.from_mesh(me)
        bpy.data.meshes.remove(me)
    if ticks:
        cube = bmesh.new()
        bmesh.ops.create_cube(cube, size=1.0)
        cme = bpy.data.meshes.new('cube')
        cube.to_mesh(cme)
        cube.free()
        for c, eu, ev, length, width, depth, proud in ticks:
            Mx = face_matrix(c, eu, ev, depth, proud) @ Matrix.Diagonal((length, width, 1.0, 1.0))
            t = cme.copy()
            t.transform(Mx)
            bm.from_mesh(t)
            bpy.data.meshes.remove(t)
        bpy.data.meshes.remove(cme)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    hc.outward_normals(me)
    return ob


def engrave(ob, name, texts=(), ticks=()):
    if not texts and not ticks:
        return ob
    return diff(ob, marks_object(name + '_marks', texts, ticks), name)


def emboss(ob, name, texts=(), ticks=()):
    if not texts and not ticks:
        return ob
    return union(ob, marks_object(name + '_marks', texts, ticks), name)


# ================================= STATIONS ==================================
def polyline_frame(P, q):
    """Nearest point of the closed counter-clockwise polygon P to q: (arc length, point, outward normal)."""
    A, B = P, np.roll(P, -1, 0)
    AB = B - A
    L2 = (AB * AB).sum(1)
    t = np.clip(((q - A) * AB).sum(1) / L2, 0.0, 1.0)
    X = A + AB * t[:, None]
    i = int(np.argmin(np.linalg.norm(X - q, axis=1)))
    cum = np.r_[0.0, np.cumsum(np.sqrt(L2))]
    e = AB[i] / math.sqrt(L2[i])
    return cum[i] + t[i] * math.sqrt(L2[i]), X[i], np.array([e[1], -e[0]])


def strip_polygon(P, Po, Pi, s0, length):
    """Region between the rings Po (outside the outline P) and Pi (inside it), vertex for vertex, over the arc
    length s0 - length/2 to s0 + length/2 along P: the slot of a station."""
    seg = np.linalg.norm(np.roll(P, -1, 0) - P, axis=1)
    cum = np.r_[0.0, np.cumsum(seg)]
    per = cum[-1]

    def at(s):
        s %= per
        i = min(int(np.searchsorted(cum, s, side='right')) - 1, len(P) - 1)
        t = (s - cum[i]) / seg[i]
        j = (i + 1) % len(P)
        return Po[i] + (Po[j] - Po[i]) * t, Pi[i] + (Pi[j] - Pi[i]) * t
    a, b = s0 - length / 2, s0 + length / 2
    mids = sorted((cum[k] + sh, k) for k in range(len(P)) for sh in (-per, 0.0, per)
                  if a + 0.1 < cum[k] + sh < b - 0.1)                    # no slivers at the ends
    (oa, ia), (ob_, ib) = at(a), at(b)
    outer = [oa] + [Po[k] for _, k in mids] + [ob_]
    inner = [ia] + [Pi[k] for _, k in mids] + [ib]
    return np.array(outer + inner[::-1])


def corner_point(cx, cz, r, deg):
    a = math.radians(deg)
    return (cx + r * math.cos(a), cz + r * math.sin(a))


def lid_stations(D):
    """Stations round the lid, numbered counter-clockwise seen from above from the front-left: the front
    edge, the corners at 45 deg, the sides, the rear ends, the S-curves and the set-back between the
    hinges."""
    hw, z0, zf = D['Wl'] / 2, D['lid_z0'], D['lid_z0'] + D['Dl']
    rf, rr = D['rl_front'], D['rl_rear']
    zm = z0 + D['Dl'] / 2
    xr = 0.5 * (D['sb_b'] + hw - rr)
    xs = 0.5 * (D['sb_a'] + D['sb_b'])
    sb = lambda x: z0 + float(vm.setback(D, x))
    T = [('front', (x, zf)) for x in range(-150, 151, 30)]
    T += [('corner', corner_point(hw - rf, zf - rf, rf, 45.0))]
    T += [('right', (hw, zm + 30.0 * k)) for k in range(3, -4, -1)]
    T += [('corner', corner_point(hw - rr, z0 + rr, rr, -45.0))]
    T += [('rear end', (xr, z0)), ('S-curve', (xs, sb(xs)))]
    T += [('set-back', (x, sb(x))) for x in range(90, -91, -30)]
    T += [('S-curve', (-xs, sb(-xs))), ('rear end', (-xr, z0))]
    T += [('corner', corner_point(-hw + rr, z0 + rr, rr, 225.0))]
    T += [('left', (-hw, zm + 30.0 * k)) for k in range(-3, 4)]
    T += [('corner', corner_point(-hw + rf, zf - rf, rf, 135.0))]
    return T


def base_stations(D):
    hw, Db = D['Wb'] / 2, D['Db']
    rf, rr = D['rb_front'], D['rb_rear']
    side_z = (230.0, 200.0, 140.0, 120.0, 16.0)          # clear of the windows and the grip tabs
    T = [('front', (x, Db)) for x in range(-150, 151, 30)]
    T += [('corner', corner_point(hw - rf, Db - rf, rf, 45.0))]
    T += [('right', (hw, z)) for z in side_z]
    T += [('corner', corner_point(hw - rr, rr, rr, -45.0))]
    T += [('rear', (x, 0.0)) for x in range(150, -151, -30)]
    T += [('corner', corner_point(-hw + rr, rr, rr, 225.0))]
    T += [('left', (-hw, z)) for z in side_z[::-1]]
    T += [('corner', corner_point(-hw + rf, Db - rf, rf, 135.0))]
    return T


def station_table(P, targets):
    out = []
    for k, (kind, q) in enumerate(targets):
        s, p, n = polyline_frame(ccw(P), np.array(q, float))
        out.append({'number': k + 1, 'kind': kind, 's': float(s), 'p': p, 'n': n})
    per = float(np.linalg.norm(np.roll(P, -1, 0) - P, axis=1).sum())
    s = np.sort([t['s'] for t in out])
    gap = np.diff(np.r_[s, s[0] + per]).min()
    if gap < SLOT_LEN + 2.0:
        raise ValueError('stations %.1f mm apart: the slots would merge' % gap)
    return out


def lid_outline_inset(D, inset, n=vm.N_CORNER):
    """The lid's outline moved inwards by inset, vertex for vertex with vm.lid_outline: the corners from
    plan_ring (radii clamped), the set-back between the hinges moved forwards."""
    P = vm.plan_ring(D['Wl'], D['Dl'], D['lid_z0'], D['rl_front'], D['rl_rear'], inset, n)
    a, b = D['sb_a'], D['sb_b']
    xs = np.r_[-np.linspace(b, a, vm.N_SETBACK), np.linspace(a, b, vm.N_SETBACK)]
    rear = np.c_[xs, D['lid_z0'] + inset + vm.setback(D, xs)]
    i = 3 * (n + 1)
    return np.vstack([P[:i], rear, P[i:]])


def base_outline(D, inset=0.0):
    return vm.plan_ring(D['Wb'], D['Db'], 0.0, D['rb_front'], D['rb_rear'], inset)


# =================================== RING ====================================
def build_ring(D):
    """The lid ring in the lid frame, with its stations."""
    C, T = KIT_CLEAR, KIT_WALL
    P = ccw(vm.lid_outline(D))
    ring = slab('kit_lid_ring', grow(P, C + T), [lid_outline_inset(D, RING_BAND)], -RING_DEPTH, RING_RIM_T)
    ring = diff(ring, slab('ring_under', grow(P, C), [], -RING_DEPTH - 1.0, 0.0), 'kit_lid_ring')
    st = station_table(P, lid_stations(D))
    Po, Pi = grow(P, C + SLOT_NOTCH), lid_outline_inset(D, SLOT_IN)
    slots = [strip_polygon(P, Po, Pi, s['s'], SLOT_LEN) for s in st]
    ring = diff(ring, vm.prisms_object('ring_slots', slots, -SLOT_NOTCH, RING_RIM_T + 1.0, 'y'), 'kit_lid_ring')
    # numbers on the rim's top, read from the front: along +x, upright towards the rear
    eu, ev = (1, 0, 0), (0, 0, -1)
    texts = []
    for s in st:
        c = s['p'] - s['n'] * (SLOT_IN + 1.3 + TEXT_H / 2)
        texts.append((str(s['number']), TEXT_H, (c[0], RING_RIM_T, c[1]), eu, ev, TEXT_DEPTH, 0.6))
    zt = D['lid_z0'] + D['Dl'] - LABEL_IN
    texts.append(('LID FRONT', 3.0, (0.0, RING_RIM_T, zt), eu, ev, TEXT_DEPTH, 0.6))
    ring = engrave(ring, 'kit_lid_ring', texts)
    return ring, st


# ================================== FRAME ====================================
def merged_windows(F, face, gap=2.0):
    """Windows (z0, z1, y0, y1) round the openings of one side, merged where less than gap apart."""
    boxes = sorted((o['z'][0] - PORT_MARGIN, o['z'][1] + PORT_MARGIN,
                    max(o['y'] - o['h'] / 2 - PORT_MARGIN, 1.2), o['y'] + o['h'] / 2 + PORT_MARGIN)
                   for o in F['openings'].values() if o['face'] == face)
    out = []
    for b in boxes:
        if out and b[0] < out[-1][1] + gap:
            m = out[-1]
            out[-1] = (m[0], max(m[1], b[1]), min(m[2], b[2]), max(m[3], b[3]))
        else:
            out.append(b)
    return out


def build_frame(D, F):
    """The base frame in the measurement frame, with its stations. Used with the laptop upside down: the
    floor band rests on the underside (y = 0) and the walls hang round the base."""
    C, T, Db = KIT_CLEAR, KIT_WALL, D['Db']
    P = base_outline(D)
    top = lambda z: float(vm.deck_y(D, z)) + FRAME_WALL_UP
    y_hi = top(0.0) + 1.0
    fr = slab('kit_base_frame', base_outline(D, -(C + T)), [], -FRAME_FLOOR_T, y_hi)
    fr = diff(fr, slab('frame_cavity', base_outline(D, -C), [], 0.0, y_hi + 1.0), 'kit_base_frame')
    cut = fc.prism_object('frame_top', [(-5.0, top(-5.0)), (Db + 5.0, top(Db + 5.0)), (Db + 5.0, y_hi + 5.0),
                                        (-5.0, y_hi + 5.0)], -D['Wb'], D['Wb'], axis='x')
    fr = diff(fr, cut, 'kit_base_frame')
    # floor: the band along the walls, a bar under the rear foot, one under the front feet and one along the
    # middle under the pad
    xw = D['Wb'] / 2 - (FRAME_BAND - C)
    zr, zf, xc0, xc1 = 30.0, 205.0, -14.0, 12.0
    win = [fc.rounded_rect(-xw, xc0, zr, zf, 5.0), fc.rounded_rect(xc1, xw, zr, zf, 5.0)]
    fr = diff(fr, vm.prisms_object('frame_windows', win, -FRAME_FLOOR_T - 1.0, 0.5, 'y'), 'kit_base_frame')
    feet = {'A': F['foot_rear'], 'B': F['foot_front_left'], 'C': F['foot_front_right'], 'D': F['pad_mid']}
    holes = {}
    for k, b in feet.items():
        ins = vm.PAD_RUBBER_INSET if k == 'D' else vm.FOOT_RUBBER_INSET
        holes[k] = vm.inset_box(b, ins - FOOT_HOLE_CLEAR)
    fr = diff(fr, vm.prisms_object('frame_feet', [vm.stadium(*h) for h in holes.values()],
                                   -FRAME_FLOOR_T - 1.0, 0.5, 'y'), 'kit_base_frame')
    # station slots through the floor band, next to the walls
    st = station_table(P, base_stations(D))
    Po, Pi = base_outline(D, -(C + SLOT_NOTCH)), base_outline(D, SLOT_IN)
    slots = [strip_polygon(P, Po, Pi, s['s'], SLOT_LEN) for s in st]
    fr = diff(fr, vm.prisms_object('frame_slots', slots, -FRAME_FLOOR_T - 1.0, SLOT_NOTCH, 'y'), 'kit_base_frame')
    # windows round the side openings, ticks above and behind each (1 mm apart, longer every 5 mm)
    ticks, windows = [], {}
    for face, sx in (('left', -1.0), ('right', 1.0)):
        W = windows[face] = merged_windows(F, face)
        polys = [fc.rounded_rect(z0, z1, y0, y1, 0.5) for z0, z1, y0, y1 in W]
        xa, xb = sorted((sx * (D['Wb'] / 2 + C - 0.5), sx * (D['Wb'] / 2 + C + T + 1.0)))
        fr = diff(fr, vm.prisms_object('frame_ports', polys, xa, xb, 'x'), 'kit_base_frame')
        xf = sx * (D['Wb'] / 2 + C + T)
        for z0, z1, y0, y1 in W:
            for zk in range(int(math.ceil(z0 + 0.5)), int(math.floor(z1 - 0.5)) + 1):
                L = 2.0 if zk % 5 == 0 else 1.2
                ticks.append(((xf, y1 + 0.3 + L / 2, zk), (0, 1, 0), (0, 0, -sx), L, TICK_W, 0.3, TICK_PROUD))
            for yk in range(int(math.ceil(y0 + 0.5)), int(math.floor(y1 - 0.5)) + 1):
                L = 2.0 if yk % 5 == 0 else 1.2
                ticks.append(((xf, yk, z0 - 0.3 - L / 2), (0, 0, 1), (0, -sx, 0), L, TICK_W, 0.3, TICK_PROUD))
    fr = emboss(fr, 'kit_base_frame', ticks=ticks)
    # grip tabs: a section of each side wall, cut free by two slits, leaning in to GRIP past the base's side
    yt = float(vm.deck_y(D, TAB_Z)) - GRIP_TOP_DROP
    za, zb = TAB_Z - TAB_LEN / 2, TAB_Z + TAB_LEN / 2
    lean, ch = C + GRIP, 0.6
    for sx in (-1.0, 1.0):
        xi, xo = sx * (D['Wb'] / 2 + C), sx * (D['Wb'] / 2 + C + T)
        lo, hi = sorted((xi - sx * 0.2, xo + sx * 1.0))
        fr = diff(fr, hc.box_object('tab_cut', (lo, 0.0, za - TAB_SLIT), (hi, y_hi + 2.0, zb + TAB_SLIT)),
                  'kit_base_frame')
        x_in = lambda y: xi - sx * lean * max(y, 0.0) / (yt - ch)
        prof = [(xo, -0.5), (xi, -0.5), (xi, 0.0), (x_in(yt - ch), yt - ch), (x_in(yt - ch) + sx * ch, yt),
                (x_in(yt - ch) + sx * T, yt), (xo, 0.0)]
        fr = union(fr, fc.prism_object('tab', prof, za, zb, axis='z'), 'kit_base_frame')
    # numbers and labels on the floor's outer face, read with the laptop turned over towards the user
    eu, ev, yb = (1, 0, 0), (0, 0, 1), -FRAME_FLOOR_T
    texts = []
    for s in st:
        c = s['p'] - s['n'] * (SLOT_IN + 1.3 + TEXT_H / 2)
        texts.append((str(s['number']), TEXT_H, (c[0], yb, c[1]), eu, ev, TEXT_DEPTH, 0.6))
    texts += [('BASE FRONT', 3.0, (0.0, yb, Db - LABEL_IN), eu, ev, TEXT_DEPTH, 0.6),
              ('LEFT', 3.0, (-(D['Wb'] / 2 - 5.0), yb, TAB_Z), (0, 0, -1), (1, 0, 0), TEXT_DEPTH, 0.6),
              ('RIGHT', 3.0, (D['Wb'] / 2 - 5.0, yb, TAB_Z), (0, 0, 1), (-1, 0, 0), TEXT_DEPTH, 0.6)]
    labels = {'A': (0.0, 26.0), 'B': (-141.0, 209.6), 'C': (141.0, 209.6), 'D': (-1.0, 127.5)}
    texts += [(k, TEXT_H, (x, yb, z), eu, ev, TEXT_DEPTH, 0.6) for k, (x, z) in labels.items()]
    fr = engrave(fr, 'kit_base_frame', texts)
    return fr, st, {'feet_holes': holes, 'windows': windows, 'tab_top_y': yt}


# ============================== GAUGE PLATE ==================================
# Every piece is built in print orientation: lying on the bed (z = 0), the top face up. Each returns
# (object, info) with the numbers the report and the checks use.
UP = ((1, 0, 0), (0, 1, 0))              # text on a top face, reading along +X, upright along +Y


def label_step(taper, labels, h):
    """Graduation step (mm of the measured size) between labels: 0.5 if the labels fit, else 1.0."""
    w = max(text_size(s, h)[0] for s in labels)
    return 0.5 if 0.5 / taper >= w + 2.0 else 1.0


def slot_gauge(code, name, w0, w1):
    """Tapered slot gauge: the slot runs along +X, from a flared entry to the graduated taper (width w1 at
    X = 0, w0 at X = L), then a solid end. Graduations every 0.1 mm of width on both jaws."""
    L = (w1 - w0) / GAUGE_TAPER
    hw = w1 / 2 + GAUGE_ARM
    x0, x1 = -GAUGE_ENTRY, L + GAUGE_BACK
    ob = fc.prism_object('gauge_' + code, fc.rounded_rect(x0, x1, -hw, hw, 2.0), 0.0, GAUGE_T, axis='z')
    fl = w1 / 2 + 1.0                                                 # entry flare: 1 mm wider per side
    slot = [(x0 - 1.0, -fl), (0.0, -w1 / 2), (L, -w0 / 2), (L, w0 / 2), (0.0, w1 / 2), (x0 - 1.0, fl)]
    ob = diff(ob, fc.prism_object('slot', slot, -1.0, GAUGE_T + 1.0, axis='z'), 'gauge_' + code)
    n = int(round((w1 - w0) / 0.1))
    vals = [round(w0 + 0.1 * k, 1) for k in range(n + 1)]
    step = label_step(GAUGE_TAPER, ['%g' % v for v in vals], GAUGE_TEXT)
    ticks, texts, grads = [], [], []
    for w in vals:
        X = (w1 - w) / GAUGE_TAPER
        major = abs(w - round(w)) < 1e-6
        half = abs(2 * w - round(2 * w)) < 1e-6
        ln = 3.0 if major else (2.2 if half else 1.4)
        for sg in (-1.0, 1.0):
            yc = sg * (w / 2 + 0.4 + ln / 2)
            ticks.append(((X, yc, GAUGE_T), (0, 1, 0), (-1, 0, 0), ln, 0.45, TICK_DEPTH, 0.6))
        if abs(w / step - round(w / step)) < 1e-6:
            s = ('%.1f' % w) if step == 0.5 else '%d' % round(w)
            for sg in (-1.0, 1.0):
                yc = sg * (w / 2 + 0.4 + 3.0 + 0.8 + GAUGE_TEXT / 2)
                texts.append((s, GAUGE_TEXT, (X, yc, GAUGE_T), *UP, TEXT_DEPTH, 0.6))
            grads.append({'label': s, 'width': w, 'x_from_mouth': round(X, 3)})
    # name on the solid end, reading across the gauge
    texts.append(('%s %s' % (code, name.upper()), 3.5, (L + GAUGE_BACK / 2, 0.0, GAUGE_T), (0, 1, 0), (-1, 0, 0),
                  TEXT_DEPTH, 0.6))
    ob = engrave(ob, 'gauge_' + code, texts, ticks)
    return ob, {'piece': 'gauge_' + code, 'measures': name, 'width_range': [w0, w1], 'taper': GAUGE_TAPER,
                'slot_length': round(L, 3), 'labels': grads}


def feet_wedge():
    """Wedge for the height of the feet, lying on its side: the profile (length X, thickness Y) is in the
    bed's plane, so the slope prints without layer steps. In use it lies on its flat face (Y = 0) and slides
    under the laptop's side; the graduations on the sloped face give its thickness every 0.1 mm."""
    t0, t1, L, Wd = WEDGE
    s = (t1 - t0) / L
    prof = [(0.0, 0.0), (L + 15.0, 0.0), (L + 15.0, 5.0), (L, 5.0), (L, t1), (0.0, t0)]
    ob = fc.prism_object('wedge', prof, 0.0, Wd, axis='z')
    q = math.hypot(1.0, s)
    ev_tick, ev_text = (1.0, s, 0.0), (0.0, 0.0, -1.0)
    eu_text = (1.0 / q, s / q, 0.0)
    ticks, texts, grads = [], [], []
    n = int(round((t1 - WEDGE_FROM) / 0.1))
    for k in range(n + 1):
        t = round(WEDGE_FROM + 0.1 * k, 1)
        X = (t - t0) / s
        major = abs(2 * t - round(2 * t)) < 1e-6
        ln = 5.0 if major else 3.0
        ticks.append(((X, t, Wd - 0.5 - ln / 2), (0, 0, 1), ev_tick, ln, 0.5, 0.3, 0.6))
        if major:
            texts.append(('%.1f' % t, GAUGE_TEXT, (X, t, Wd - 6.5 - GAUGE_TEXT / 2), eu_text, ev_text, 0.3, 0.6))
            grads.append({'label': '%.1f' % t, 'thickness': t, 'x_from_thin_end': round(X, 3)})
    texts.append(('FEET', 3.0, (L + 7.5, 5.0, Wd / 2), (1, 0, 0), (0, 0, -1), TEXT_DEPTH, 0.6))
    ob = engrave(ob, 'wedge', texts, ticks)
    return ob, {'piece': 'wedge', 'measures': 'height of the feet', 'thickness_range': [t0, t1], 'length': L,
                'labels': grads}


def radius_leaf(r):
    """L-shaped leaf whose inner corner is a concave quarter circle of radius r: it fits round a convex
    corner of radius r (plan corners and edge roundings)."""
    ta = LEAF_ARM
    a = r + ta + 10.0
    arc = [(ta + r + r * math.cos(t), ta + r + r * math.sin(t)) for t in np.linspace(1.5 * math.pi, math.pi, 25)]
    prof = [(0.0, 0.0), (a, 0.0), (a, ta)] + arc + [(ta, a), (0.0, a)]
    name = 'leaf_%g' % r
    ob = fc.prism_object(name, prof, 0.0, LEAF_T, axis='z')
    s = '%.1f' % r
    xc = ta + r + (a - ta - r) / 2
    ob = engrave(ob, name, [(s, GAUGE_TEXT, (xc, ta / 2, LEAF_T), *UP, TEXT_DEPTH, 0.6)])
    return ob, {'piece': name, 'radius': r}


def profile_template(k, b):
    """Template of the lid's side: a lip on the lid's top, the face along the lid's straight side, and a
    tooth TOOTH deep whose top face lies b below the lid's top. (u, q): u out of the lid's side, q up from
    the lid's top; in print X = u, Y = q."""
    t = TOOTH
    prof = [(-10.0, 0.0), (0.0, 0.0), (0.0, -b), (-t, -b), (-t, -b - 0.3), (0.0, -b - 0.3 - t),
            (1.5, -b - 1.8), (1.5, -b - 5.0), (8.0, -b - 5.0), (8.0, 4.0), (-10.0, 4.0)]
    name = 'template_%d' % k
    ob = fc.prism_object(name, prof, 0.0, TEMPLATE_T, axis='z')
    ob = engrave(ob, name, [('%.2f' % b, 2.5, (4.75, -b / 2 - 0.5, TEMPLATE_T), (0, 1, 0), (-1, 0, 0), 0.4, 0.6),
                            ('T%d' % k, 2.5, (-5.0, 2.0, TEMPLATE_T), *UP, 0.4, 0.6)])
    return ob, {'piece': name, 'metal_edge_depth': b, 'tooth': t}


def clip_profile(b, depth, reach, band):
    """Profile (u, q) of the top cover's edge: plate on the lid's top (q = 0 .. TOP_PLATE) from u = -band, wall
    TOP_CLEAR out from the lid's side (u = 0), clip under the metal edge with its lead-in and print gusset."""
    a, A, Pt = TOP_CLEAR, TOP_CLEAR + TOP_WALL, TOP_PLATE
    qc = -(b + CLIP_GAP + depth)
    qb = qc - CLIP_H
    g, Ld = CLIP_GUSSET, CLIP_LEADIN
    return [(-band, 0.0), (a, 0.0), (a, qc + g), (a - g, qc), (-reach, qc), (-reach, qb + Ld),
            (-reach + Ld, qb), (A, qb), (A, Pt), (-band, Pt)], qc, qb


def clip_sample(k, b, depth, reach):
    """A 40 mm section of the top cover's side, plate on the bed: (u, q, s) -> (-s, u, TOP_PLATE - q)."""
    prof, qc, qb = clip_profile(b, depth, reach, TOP_BAND)
    name = 'clip_%d' % k
    ob = fc.prism_object(name, prof, 0.0, SAMPLE_LEN, axis='z')
    transform(ob, Matrix(((0, 0, -1, 0), (1, 0, 0, 0), (0, -1, 0, TOP_PLATE), (0, 0, 0, 1))))
    ob = engrave(ob, name, [('S%d' % k, 4.0, (-SAMPLE_LEN / 2, -TOP_BAND / 2 - 0.3, 0.0), (1, 0, 0), (0, -1, 0),
                             0.4, 0.6)])
    return ob, {'piece': name, 'sample': 'S%d' % k, 'clip_depth_offset': depth, 'reach': reach,
                'clip_top_below_lid_top': round(-qc, 3), 'clip_bottom_below_lid_top': round(-qb, 3)}


def top_corner(D):
    """Rear-left corner of the top cover, CORNER_SIZE square, in the lid frame: the plate, the side wall with
    the nominal clip, and the rear stop, STOP_DEPTH deep round the rear corner and the set-back."""
    a, T, Pt = TOP_CLEAR, TOP_WALL, TOP_PLATE
    b = D['T_lid'] - D['display_h']
    prof, qc, qb = clip_profile(b, 0.0, CLIP_REACH[0], 5.0)
    P = ccw(vm.lid_outline(D))
    xs, z0 = -D['Wl'] / 2, D['lid_z0']
    x_end, z_end = xs + CORNER_SIZE, z0 + CORNER_SIZE
    ob = slab('top_corner', grow(P, a + T), [], qb, Pt)
    ob = diff(ob, slab('tc_in', grow(P, a), [], qb - 1.0, 0.0), 'top_corner')
    ob = tidy(vm.boolean(ob, hc.box_object('tc_keep', (-D['Wl'], qb - 2.0, -10.0), (x_end, Pt + 1.0, z_end)),
                         'INTERSECT', 'top_corner'))
    zs = z0 + D['rl_rear']                    # the side's straight part starts here
    ob = diff(ob, hc.box_object('tc_stop', (xs - 5.0, qb - 2.0, z0 - 5.0), (x_end + 1.0, -STOP_DEPTH, zs)),
              'top_corner')
    clip = fc.prism_object('tc_clip', [(xs - u, q) for u, q in prof], zs + 1.0, z_end, axis='z')
    ob = union(ob, clip, 'top_corner')
    ob = engrave(ob, 'top_corner', [('TOP', 6.0, (xs + 35.0, Pt, z0 + 35.0), (1, 0, 0), (0, 0, -1), 0.4, 0.6)])
    return ob, {'piece': 'top_corner', 'clip_top_below_lid_top': round(-qc, 3), 'reach': CLIP_REACH[0],
                'rear_stop_depth': STOP_DEPTH, 'x_end': round(x_end, 2), 'z_end': round(z_end, 2)}


def bottom_corner(D, F):
    """Rear-left corner of the bottom cover in the measurement frame: the floor from BOT_REAR_Z (whole to
    BOT_REAR_STRIP, then a band along the side), the side wall up to BOT_WALL_DROP below the deck, leaning in
    to GRIP past the base's side at its top, and openings round the rear foot and the side openings."""
    c, T = BOT_CLEAR, BOT_T
    xs = -D['Wb'] / 2
    xo = xs - c - T
    x_end, z0, z1 = xs + CORNER_SIZE, BOT_REAR_Z, CORNER_SIZE
    yf = -c
    floor = [(xo, z0), (x_end, z0), (x_end, BOT_REAR_STRIP), (xs + BOT_BAND, BOT_REAR_STRIP), (xs + BOT_BAND, z1),
             (xo, z1)]
    ob = fc.prism_object('bottom_corner', floor, yf - T, yf, axis='y')
    yt = float(vm.deck_y(D, z1)) - BOT_WALL_DROP
    lean, ch = c + GRIP, 0.6
    x_in = lambda y: xs - c + lean * (y - yf) / (yt - ch - yf)
    wall = [(xo, yf - T), (xs - c + 0.3, yf - T), (xs - c, yf), (x_in(yt - ch), yt - ch),
            (x_in(yt - ch) - ch, yt), (xo + lean, yt)]
    ob = union(ob, fc.prism_object('bc_wall', wall, z0, z1, axis='z'), 'bottom_corner')
    rub = vm.inset_box(F['foot_rear'], vm.FOOT_RUBBER_INSET - FOOT_HOLE_CLEAR)
    ob = diff(ob, vm.prisms_object('bc_foot', [vm.stadium(*rub)], yf - T - 1.0, yf + 1.0, 'y'), 'bottom_corner')
    cuts = [fc.rounded_rect(za, zb, ya, yt + 5.0, 0.5) for za, zb, ya, _ in merged_windows(F, 'left', 3.0)
            if za < z1]
    if cuts:
        ob = diff(ob, vm.prisms_object('bc_ports', cuts, xo - 1.0, xs + 1.0, 'x'), 'bottom_corner')
    ob = engrave(ob, 'bottom_corner', [('BOTTOM', 4.0, (xs + 35.0, yf - T, 25.1), (1, 0, 0), (0, 0, 1), 0.4, 0.6)])
    return ob, {'piece': 'bottom_corner', 'z_from': z0, 'wall_top_y': round(yt, 3), 'grip': GRIP,
                'clear': c, 'x_end': round(x_end, 2)}


def skyline(sizes, W, H):
    """Bottom-left skyline packing of the rectangles sizes = [(w, h)], in their order and PLATE_GAP apart, within
    W x H: each one goes where its top stays lowest, then leftmost. Returns the lower-left corners, or None."""
    sky, pos = [[0.0, W + PLATE_GAP, 0.0]], []      # segments [x, width, height of the pieces below, gap included]
    for w, h in sizes:
        best = None
        for i, (x, _, _) in enumerate(sky):
            if x + w > W:
                break
            y, j, rest = 0.0, i, w + PLATE_GAP          # the piece and the gap on its right
            while rest > 1e-6 and j < len(sky):
                y, rest, j = max(y, sky[j][2]), rest - sky[j][1], j + 1
            if y + h <= H and (best is None or (y + h, x) < best[0]):
                best = ((y + h, x), x, y)
        if best is None:
            return None
        _, x, y = best
        pos.append((x, y))
        x1 = x + w + PLATE_GAP
        new = [[a, b, c] for a, b, c in sky if a + b <= x or a >= x1]
        new += [[a, x - a, c] for a, b, c in sky if a < x < a + b]
        new += [[x1, a + b - x1, c] for a, b, c in sky if a < x1 < a + b]
        new.append([x, x1 - x, y + h + PLATE_GAP])
        sky = []
        for seg in sorted(new):
            if sky and abs(sky[-1][2] - seg[2]) < 1e-9:
                sky[-1][1] += seg[1]
            else:
                sky.append(seg)
    return pos


def layout(items):
    """Skyline packing of items = [(object in print orientation, info)], tallest first, on PLATE_BED with
    PLATE_MARGIN free round the pieces. Of the packings 1 mm apart in width, the one with the smallest area wins.
    Returns one object with every piece as its own shell, centred on the origin, and the info with each piece's
    place."""
    order = sorted(items, key=lambda it: -(bbox(it[0])[1][1] - bbox(it[0])[0][1]))
    boxes = [bbox(ob) for ob, _ in order]
    sizes = [(hi[0] - lo[0], hi[1] - lo[1]) for lo, hi in boxes]
    W0, H0 = PLATE_BED[0] - 2 * PLATE_MARGIN, PLATE_BED[1] - 2 * PLATE_MARGIN
    best = None
    for W in np.arange(W0, W0 / 2, -1.0):
        pos = skyline(sizes, W, H0)
        if pos is not None:
            ext = (max(x + w for (x, _), (w, _) in zip(pos, sizes)), max(y + h for (_, y), (_, h) in zip(pos, sizes)))
            if best is None or ext[0] * ext[1] < best[0][0] * best[0][1] - 1e-6:
                best = (ext, pos)
    if best is None:
        raise ValueError('the gauge plate does not fit a bed of %g x %g mm' % PLATE_BED)
    (ex, ey), pos = best
    Vs, Fs, n0 = [], [], 0
    for (ob, info), (lo, hi), (x, y), (w, h) in zip(order, boxes, pos, sizes):
        x, y = x - ex / 2, y - ey / 2
        V, Fc = hc.mesh_arrays(ob.data)
        Vs.append(V + np.array([x - lo[0], y - lo[1], -lo[2]]))
        Fs.append(Fc + n0)
        n0 += len(V)
        info['place_mm'] = [round(x, 1), round(y, 1), round(w, 1), round(h, 1)]
        fc.remove(ob)
    plate = hc.new_object('kit_gauge_plate', np.vstack(Vs), np.vstack(Fs))
    hc.outward_normals(plate.data)
    return plate, [it[1] for it in order]


# ================================= CHECKS ====================================
def tree_of(*obs, Mx=None):
    """BVH tree of the meshes of obs (transformed by Mx when given), and their vertices."""
    Vs, Fs, n0 = [], [], 0
    for ob in obs:
        V, Fc = hc.mesh_arrays(ob.data)
        if Mx is not None:
            A = np.array(Mx)
            V = V @ A[:3, :3].T + A[:3, 3]
        Vs.append(V)
        Fs.append(Fc + n0)
        n0 += len(V)
    V = np.vstack(Vs)
    return BVHTree.FromPolygons([tuple(v) for v in V], np.vstack(Fs).tolist()), V


def ray(tree, o, d, maxd=200.0):
    """Distance from o along d to the first face of tree."""
    loc, nrm, idx, dist = tree.ray_cast(Vector(o), Vector(d).normalized(), maxd)
    if loc is None:
        raise ValueError('ray from %s along %s meets nothing' % (tuple(o), tuple(d)))
    return dist


def signed_gaps(tree, pts):
    """Distance of each point to the closed surface of tree: positive outside, negative inside."""
    out = np.empty(len(pts))
    for k, p in enumerate(pts):
        loc, nrm, idx, dist = tree.find_nearest(Vector(p))
        out[k] = dist if (Vector(p) - loc).dot(nrm) >= 0.0 else -dist
    return out


def nearest(tree, pts):
    return np.array([tree.find_nearest(Vector(p))[3] for p in pts])


def check(checks, name, value, lo, hi, note=''):
    ok = bool(lo <= value <= hi)
    c = {'check': name, 'value': round(float(value), 4), 'range': [lo, hi], 'ok': ok}
    if note:
        c['note'] = note
    checks.append(c)
    print('  %-66s %8.3f  [%g, %g]  %s' % (name, value, lo, hi, 'ok' if ok else 'FAILED'))
    return ok


def probe(ob, info):
    """Measure a gauge piece by ray casts in its build frame: the graduations and steps it is labelled with."""
    tree, _ = tree_of(ob)
    p = info['piece']
    if p.startswith('gauge_'):
        w1, L = info['width_range'][1], info['slot_length']
        e = []
        for g in info['labels']:
            X = min(g['x_from_mouth'], L - 0.05)          # the narrow end's label sits on the end face
            w = ray(tree, (X, 0.0, GAUGE_T / 2), (0, 1, 0)) + ray(tree, (X, 0.0, GAUGE_T / 2), (0, -1, 0))
            e.append(w - (w1 - GAUGE_TAPER * X))
            e.append((w1 - GAUGE_TAPER * g['x_from_mouth']) - g['width'])
        return 'slot width at its labels', max(abs(x) for x in e)
    if p == 'wedge':
        e = [(g['thickness'] + 2.0 - ray(tree, (g['x_from_thin_end'], g['thickness'] + 2.0, 1.0), (0, -1, 0)))
             - g['thickness'] for g in info['labels']]
        return 'thickness at its labels', max(abs(x) for x in e)
    if p.startswith('leaf_'):
        r = info['radius']
        c = (LEAF_ARM + r, LEAF_ARM + r, LEAF_T / 2)
        e = [ray(tree, c, (math.cos(a), math.sin(a), 0.0)) - r for a in np.linspace(1.05 * math.pi, 1.45 * math.pi, 9)]
        return 'radius of the arc', max(abs(x) for x in e)
    if p.startswith('template_'):
        b = info['metal_edge_depth']
        q_top = -b - 0.15 + ray(tree, (-0.2, -b - 0.15, TEMPLATE_T / 2), (0, 1, 0))
        q_lip = -1.0 + ray(tree, (-5.0, -1.0, TEMPLATE_T / 2), (0, 1, 0))
        return 'tooth below the lip', abs((q_lip - q_top) - b)
    if p.startswith('clip_'):
        qc = -info['clip_top_below_lid_top']
        z_in = TOP_PLATE - (qc + 0.05)
        depth = ray(tree, (-SAMPLE_LEN / 2, -0.1, z_in), (0, 0, -1)) + 0.05
        A = TOP_CLEAR + TOP_WALL
        reach = ray(tree, (-SAMPLE_LEN / 2, A - 0.2, TOP_PLATE - (qc - 0.15)), (0, -1, 0)) - (A - 0.2)
        return 'clip depth and reach', max(abs(depth + qc), abs(reach - info['reach']))
    return None, None


# ============================== GAUGE PLATE (2) ===============================
def use_matrix(rot, at):
    """4x4 matrix: rotation rot (3x3 rows) then translation at."""
    Mx = Matrix.Identity(4)
    for r in range(3):
        for c in range(3):
            Mx[r][c] = rot[r][c]
        Mx[r][3] = at[r]
    return Mx


def build_plate(D, F, model, checks):
    """Every piece of the gauge plate in print orientation, measured one by one, the corner pieces checked on
    the model. Returns the pieces and copies (measurement frame) of the pieces shown in use."""
    items, keep = [], {}
    for code, name, w0, w1 in SLOT_RANGES:
        items.append(slot_gauge(code, name, w0, w1))
    items.append(feet_wedge())
    items += [radius_leaf(r) for r in RADII]
    b = D['T_lid'] - D['display_h']
    items += [profile_template(k + 1, b + d) for k, d in enumerate(TEMPLATE_DEPTHS)]
    k = 0
    for reach in CLIP_REACH:
        for depth in CLIP_DEPTHS:
            k += 1
            items.append(clip_sample(k, b, depth, reach))
    worst = {}
    for ob, info in items:
        what, err = probe(ob, info)
        key = info['piece'].split('_')[0]
        if what and err > worst.get(key, (None, -1.0))[1]:
            worst[key] = (what, err)
    for key, (what, err) in worst.items():
        check(checks, '%s pieces: largest error of the %s' % (key, what), err, 0.0, 0.01)
    # pieces shown in use: the closed gauge on the left side, a template on the lid, the wedge under the base
    deck = lambda z: float(vm.deck_y(D, z))
    zg, zt, zw = 150.0, 100.0, 125.0
    w0, w1 = SLOT_RANGES[0][2], SLOT_RANGES[0][3]
    tc_ = deck(zg) + vm.LID_GAP + D['T_lid']
    Xs = (w1 - tc_) / GAUGE_TAPER + 1.5
    flip = ((-1, 0, 0), (0, 1, 0), (0, 0, -1))
    keep['gauge'] = (items[0][0].data.copy(), use_matrix(flip, (-D['Wb'] / 2 + Xs, tc_ / 2, zg + GAUGE_T / 2)))
    tm = [it for it in items if it[1]['piece'] == 'template_%d' % (TEMPLATE_DEPTHS.index(0.0) + 1)][0][0]
    keep['template'] = (tm.data.copy(), use_matrix(flip, (-D['Wl'] / 2, deck(zt) + vm.LID_GAP + D['T_lid'],
                                                          zt + TEMPLATE_T / 2)))
    t0_, t1_, L_, Wd_ = WEDGE
    Xw = (D['feet_h'] - t0_) / ((t1_ - t0_) / L_) + 2.0
    wd = [it for it in items if it[1]['piece'] == 'wedge'][0][0]
    keep['wedge'] = (wd.data.copy(), use_matrix(flip, (-D['Wb'] / 2 + Xw, -D['feet_h'], zw + Wd_ / 2)))
    # corner pieces, checked on the model before they turn to print
    tc, ti = top_corner(D)
    Vt = np.array([v.co[:] for v in tc.data.vertices])
    sg = signed_gaps(model['lid_lf'], Vt)
    check(checks, 'top corner: deepest point inside the lid', max(0.0, -sg.min()), 0.0, 0.01)
    check(checks, 'top corner: smallest gap below the plate (clip under the metal edge)',
          sg[Vt[:, 1] < -1.0].min(), 0.05, CLIP_GAP + 0.1)
    keep['top_corner'] = (tc.data.copy(), lid_frame(D))
    transform(tc, PRINT_FROM_LID)
    bc, bi = bottom_corner(D, F)
    Vb = np.array([v.co[:] for v in bc.data.vertices])
    sg = signed_gaps(model['closed'], Vb)
    check(checks, 'bottom corner: wall reaches past the base\'s side (grip)', -sg.min(), GRIP - 0.02, GRIP + 0.01)
    fl = Vb[(Vb[:, 1] > -BOT_CLEAR - 0.01) & (Vb[:, 0] > -D['Wb'] / 2 + 2.0)]
    check(checks, 'bottom corner: gap between the floor and the underside', sg[(Vb[:, 1] > -BOT_CLEAR - 0.01)
          & (Vb[:, 0] > -D['Wb'] / 2 + 2.0)].min(), BOT_CLEAR - 0.01, BOT_CLEAR + 0.01)
    keep['bottom_corner'] = (bc.data.copy(), Matrix.Identity(4))
    transform(bc, PRINT_FROM_MEAS)
    items += [(tc, ti), (bc, bi)]
    for ob, info in items:
        place_on_bed(ob)
        r = hc.check_mesh(ob.data, info['piece'])
        info['mesh_ok'] = bool(r['ok'] and r['shells'] == 1)
        info['size_mm'] = [round(s, 2) for s in r['size_mm']]
    bad = [i['piece'] for _, i in items if not i['mesh_ok']]
    checks.append({'check': 'gauge plate: every piece one clean solid', 'value': len(items) - len(bad),
                   'range': [len(items), len(items)], 'ok': not bad})
    return items, keep


def check_ring(D, ring, st, model, checks):
    tree, _ = tree_of(ring)
    gaps = []
    for s in st:
        p, n = s['p'], s['n']
        o, d = (p[0] - 3 * n[0], -3.0, p[1] - 3 * n[1]), (n[0], 0.0, n[1])
        g = ray(tree, o, d) - ray(model['lid_lf'], o, d)
        s['gap_model'] = round(g, 4)
        gaps.append(g)
    note = ('the ring stands square to the lid\'s top, the model\'s lid has vertical sides: at the front and the '
            'rear the two differ by the deck\'s slope times the depth, %.3f mm at 3 mm' % abs(3.0 * D['slope']))
    check(checks, 'ring: gap to the lid at the stations, 3 mm below its top (smallest)', min(gaps),
          KIT_CLEAR - 0.04, KIT_CLEAR + 0.04, note)
    check(checks, 'ring: gap to the lid at the stations, 3 mm below its top (largest)', max(gaps),
          KIT_CLEAR - 0.04, KIT_CLEAR + 0.04, note)
    V = model['lid_lf_V']
    side = V[(V[:, 1] < -1.2) & (V[:, 1] > -D['T_lid'] + 0.1)]
    check(checks, 'ring: smallest gap to the lid below its top rounding (%d points)' % len(side),
          nearest(tree, side).min(), KIT_CLEAR - 0.04, 10.0)
    top = V[V[:, 1] > -0.01]
    check(checks, 'ring: the rim rests on the lid\'s top (lowest point of the rim above it)',
          float(np.array([v.co[1] for v in ring.data.vertices if v.co[1] > -0.01]).min()), -0.001, 0.001)
    return gaps


def check_frame(D, fr, st, info, model, checks):
    tree, _ = tree_of(fr)
    gaps = []
    for s in st:
        p, n = s['p'], s['n']
        o, d = (p[0] - 3 * n[0], 4.0, p[1] - 3 * n[1]), (n[0], 0.0, n[1])
        g = ray(tree, o, d) - ray(model['closed'], o, d)
        s['gap_model'] = round(g, 4)
        gaps.append(g)
    check(checks, 'frame: gap to the base at the stations, 4 mm above the underside (smallest)', min(gaps),
          KIT_CLEAR - 0.02, KIT_CLEAR + 0.02)
    check(checks, 'frame: gap to the base at the stations, 4 mm above the underside (largest)', max(gaps),
          KIT_CLEAR - 0.02, KIT_CLEAR + 0.02)
    yt, ch = info['tab_top_y'], 0.6
    for sx, side in ((-1.0, 'left'), (1.0, 'right')):
        o, d = (sx * (D['Wb'] / 2 - 3.0), yt - ch, TAB_Z), (sx, 0.0, 0.0)
        g = ray(model['closed'], o, d) - ray(tree, o, d)
        check(checks, 'frame: %s grip tab reaches past the base\'s side' % side, g, GRIP - 0.01, GRIP + 0.01)
    V = model['base_V']
    tab = (np.abs(V[:, 2] - TAB_Z) < TAB_LEN / 2 + 2.0) & (np.abs(V[:, 0]) > D['Wb'] / 2 - 2.0)
    rim = (np.abs(V[:, 0]) > D['Wb'] / 2 - 3.0) | (V[:, 2] < 3.0) | (V[:, 2] > D['Db'] - 3.0)
    body = V[(V[:, 1] > D['r_bottom']) & rim & ~tab]
    check(checks, 'frame: smallest gap to the base\'s sides above the lower rounding (%d points)' % len(body),
          nearest(tree, body).min(), KIT_CLEAR - 0.02, 10.0)
    feet = V[V[:, 1] < -0.05]
    check(checks, 'frame: smallest gap round the rubber feet (%d points)' % len(feet), nearest(tree, feet).min(),
          FOOT_HOLE_CLEAR - 0.02, 10.0)
    Vl = model['lid_V']
    Vl = Vl[Vl[:, 1] > vm.deck_y(D, Vl[:, 2]) + vm.LID_GAP - 0.01]            # the lid without its knuckles
    check(checks, 'frame: smallest gap to the lid (the walls reach %.0f mm up its side)' % FRAME_WALL_UP,
          nearest(tree, Vl).min(), 0.5, 10.0, note='the lid ends %.2f mm in front of the base in the model'
          % (D['lid_z0'] + D['Dl'] - D['Db']))
    return gaps


def export_checked(ob, stem, stl_dir, checks, shells):
    fc.clean_mesh(ob.data)
    path = os.path.join(stl_dir, stem + '.stl')
    r = hc.check_mesh(ob.data, stem)
    hc.export_stl(ob, path)
    imp = hc.import_stl(path)
    r2 = hc.check_mesh(imp.data, stem + ' (STL re-import)')
    fc.remove(imp)
    for rr in (r, r2):
        rr['ok'] = bool(rr['ok']) and rr['shells'] == shells
        checks.append({k: rr[k] for k in ('part', 'ok', 'watertight', 'shells', 'self_intersections',
                                           'normals_outward', 'volume_mm3', 'size_mm', 'mass_g_petg')})
    print('  %-30s %s  shells %d  size %s  %.0f g' % (stem, 'ok' if r2['ok'] else 'FAILED', r2['shells'],
                                                      ' x '.join('%.2f' % s for s in r2['size_mm']),
                                                      r2['mass_g_petg']))
    return r2


# ================================== RENDER ===================================
def render_kit(D, meshes, outdir, samples, res):
    """Stills of the kit, on the model where it is used (STL frame of the model: X = x, Y = Db/2 - z, Z = y)."""
    hc.setup_render(samples, res, part_rgb=KIT_RGB, part_rough=KIT_ROUGH)
    for name, rgb, rough in (('laptop', (0.16, 0.17, 0.19), 0.35), ('paper', (0.92, 0.92, 0.90), 0.8)):
        m = bpy.data.materials.new(name)
        m.use_nodes = True
        bsdf = m.node_tree.nodes.get('Principled BSDF')
        bsdf.inputs['Base Color'].default_value = (*rgb, 1.0)
        bsdf.inputs['Roughness'].default_value = rough
    m = meshes
    W, Dh = D['Wb'], D['Db'] / 2
    y_top = lambda z: float(vm.deck_y(D, z)) + vm.LID_GAP + D['T_lid']
    zf = D['lid_z0'] + D['Dl']
    zu = D['closed_rear'] + 2.0                       # height of the base's underside, laptop upside down
    pv = np.array([v.co[:] for v in m['plate'].vertices])
    pc = 0.5 * (pv.min(0) + pv.max(0))
    ps = pv.max(0) - pv.min(0)
    pw = 1.08 * max(ps[0], ps[1] * res[0] / res[1])  # view width that holds the whole plate
    laptop = [(m['lid'], (0, 0, 0), 'laptop'), (m['base'], (0, 0, 0), 'laptop')]
    laptop_u = [(m['lid_u'], (0, 0, 0), 'laptop'), (m['base_u'], (0, 0, 0), 'laptop')]
    shots = [
        ('kit_ring', [(m['ring'], (0, 0, 0), 'petg')] + laptop, (0, 0, 8), (0.45, -0.8, 0.85), 440.0),
        ('kit_ring_station', [(m['ring'], (0, 0, 0), 'petg'), (m['paper'], (0, 0, 0), 'paper')] + laptop,
         (0.0, Dh - zf, y_top(zf) - 1.0), (0.55, -0.75, 0.75), 46.0),
        ('kit_frame', [(m['frame_u'], (0, 0, 0), 'petg')] + laptop_u, (0, 0, 0), (0.3, -0.8, 0.9), 440.0),
        ('kit_frame_side', [(m['frame_u'], (0, 0, 0), 'petg')] + laptop_u,
         (-W / 2, -Dh + 75.0, zu - 5.0), (-1.0, -0.45, 0.45), 120.0),
        ('kit_frame_tab', [(m['frame_u'], (0, 0, 0), 'petg')] + laptop_u,
         (W / 2, -Dh + TAB_Z, zu - 4.0), (1.0, -0.35, 0.3), 75.0),
        ('kit_plate', [(m['plate'], (0, 0, 0), 'petg')], (pc[0], pc[1], 0.0), (0.0, -0.12, 1.0), pw),
        ('kit_in_use', [(m['gauge'], (0, 0, 0), 'petg'), (m['template'], (0, 0, 0), 'petg'),
                        (m['wedge'], (0, 0, 0), 'petg')] + laptop,
         (-W / 2, Dh - 125.0, 5.0), (-1.0, -0.55, 0.5), 130.0),
        ('kit_corners', [(m['top_corner'], (0, 0, 0), 'petg'), (m['bottom_corner'], (0, 0, 0), 'petg')] + laptop,
         (-W / 2 + 35.0, Dh - 30.0, 6.0), (-0.75, 0.75, 0.6), 130.0),
    ]
    return fc.render_closeups(shots, outdir, samples, res)


def render_meshes(D, ring, fr, plate, keep, model_obs):
    """Copies of everything shown, in the STL frame of the model."""
    lid, base = model_obs
    LF = lid_frame(D)
    to_stl = Matrix(((1, 0, 0, 0), (0, 0, -1, D['Db'] / 2), (0, 1, 0, 0), (0, 0, 0, 1)))
    flip = Matrix.Rotation(math.pi, 4, 'X')
    lift = Matrix.Translation((0, 0, D['closed_rear'] + 2.0))
    out = {}

    def put(name, me, Mx):
        me = me.copy() if me.users else me
        me.transform(Mx)
        me.update()
        out[name] = me
    put('ring', ring.data.copy(), to_stl @ LF)
    put('frame_u', fr.data.copy(), lift @ flip @ to_stl)
    put('lid', lid.data.copy(), to_stl)
    put('base', base.data.copy(), to_stl)
    put('lid_u', lid.data.copy(), lift @ flip @ to_stl)
    put('base_u', base.data.copy(), lift @ flip @ to_stl)
    for k in ('gauge', 'template', 'wedge', 'top_corner', 'bottom_corner'):
        me, Mx = keep[k]
        put(k, me, to_stl @ Mx)
    pl = plate.data.copy()
    put('plate', pl, Matrix.Identity(4))
    zf = D['lid_z0'] + D['Dl']
    y_top = float(vm.deck_y(D, zf)) + vm.LID_GAP + D['T_lid']
    pap = hc.box_object('paper', (-5.0, -1.0, 0.0), (5.0, 0.0, 1.0))
    put('paper', pap.data.copy(), to_stl @ Matrix.Translation((0.0, y_top - 4.0, zf + 0.05))
        @ Matrix.Diagonal((1.0, 16.0, KIT_CLEAR - 0.1, 1.0)) @ Matrix.Translation((0.0, 1.0, 0.0)))
    fc.remove(pap)
    return out


# ================================== REPORT ===================================
def station_rows(st):
    return [{'number': s['number'], 'kind': s['kind'], 'x': round(float(s['p'][0]), 2), 'z': round(float(s['p'][1]), 2),
             'normal_xz': [round(float(s['n'][0]), 4), round(float(s['n'][1]), 4)],
             'gap_on_model': s.get('gap_model')} for s in st]


def write_report(path, D, F, st_ring, st_frame, finfo, infos, sizes, checks):
    plain = lambda o: o.tolist() if hasattr(o, 'tolist') else str(o)
    rep = {
        'about': 'Measuring kit for the covers of the Vivobook S 15 (S5506WA), order 1: built by vivobook_covers.py '
                 '--stage kit from the model of the laptop (vivobook_model.py, measurements.json). '
                 'MEASURING_KIT.md tells how to use it and which readings to send back.',
        'frames': {'measurement': 'x across (+ right), y up from the base\'s underside, z forwards from the base\'s '
                                  'rear outline, mm',
                   'lid': 'x as above, w up from the lid\'s top (the lid below), z along the lid: the ring\'s '
                          'stations are in (x, z) of this frame'},
        'print': sizes,
        'ring': {'clear': KIT_CLEAR, 'wall': KIT_WALL, 'rim': RING_RIM_T, 'rim_band': RING_BAND,
                 'wall_below_lid_top': RING_DEPTH, 'slot_length': SLOT_LEN, 'slot_inside_outline': SLOT_IN,
                 'stations': station_rows(st_ring),
                 'reading': 'sheets of office paper that slide into the gap at each station, ring pushed away'},
        'frame': {'clear': KIT_CLEAR, 'wall': KIT_WALL, 'floor': FRAME_FLOOR_T, 'floor_band': FRAME_BAND,
                  'wall_above_deck': FRAME_WALL_UP, 'stations': station_rows(st_frame),
                  'feet_holes': {k: {'box_x0_x1_z0_z1': [round(float(x), 2) for x in v], 'shape': 'stadium'}
                                 for k, v in finfo['feet_holes'].items()},
                  'feet_labels': {'A': 'rear bar', 'B': 'front left', 'C': 'front right', 'D': 'middle pad'},
                  'side_windows': {k: [[round(float(x), 2) for x in w] for w in v]
                                   for k, v in finfo['windows'].items()},
                  'side_windows_note': '(z0, z1, y0, y1) in the measurement frame; ticks every 1 mm of z above each '
                                       'window and of y behind it, longer every 5 mm',
                  'grip_tabs': {'z': [TAB_Z - TAB_LEN / 2, TAB_Z + TAB_LEN / 2], 'top_y': round(finfo['tab_top_y'], 3),
                                'reach_past_side': GRIP}},
        'plate': {'bed': list(PLATE_BED), 'margin': PLATE_MARGIN, 'pieces': infos},
        'checks': checks,
    }
    with open(path, 'w') as f:
        json.dump(rep, f, indent=1, default=plain)
        f.write('\n')


# ================================== MAIN =====================================
def main():
    args = parse_args()
    t0 = time.time()
    hc.clear_scene()
    if args.stage == 'final':
        print('The covers follow the readings of the measuring kit (MEASURING_KIT.md): run --stage kit first, '
              'then update measurements.json with the readings.')
        sys.exit(2)
    M = vm.Meas(args.measurements)
    D = vm.dims(M)
    F = vm.features(M, D)
    D['slope'] = (D['deck_front'] - D['deck_rear']) / D['Db']
    only = set(args.only or ('ring', 'frame', 'plate'))
    stl_dir, snap_dir = os.path.join(HERE, 'stls'), os.path.join(HERE, 'snapshot')
    os.makedirs(stl_dir, exist_ok=True)
    os.makedirs(snap_dir, exist_ok=True)
    # the model of the laptop, for the checks and the renders
    lid = vm.lid_solid(D)
    base, skin = vm.build_base(M, D, F)
    fc.remove(skin)
    LF = lid_frame(D)
    model = {}
    model['lid_lf'], model['lid_lf_V'] = tree_of(lid, Mx=LF.inverted())
    model['closed'], _ = tree_of(base, lid)
    _, model['base_V'] = tree_of(base)
    _, model['lid_V'] = tree_of(lid)
    checks, sizes = [], {}
    ring = fr = plate = None
    if 'ring' in only:
        ring, st_ring = build_ring(D)
        print('ring: %d stations (%.0f s)' % (len(st_ring), time.time() - t0))
        check_ring(D, ring, st_ring, model, checks)
    if 'frame' in only:
        fr, st_frame, finfo = build_frame(D, F)
        print('frame: %d stations (%.0f s)' % (len(st_frame), time.time() - t0))
        check_frame(D, fr, st_frame, finfo, model, checks)
    if 'plate' in only:
        items, keep = build_plate(D, F, model, checks)
        plate, infos = layout(items)
        print('plate: %d pieces (%.0f s)' % (len(infos), time.time() - t0))
    if only != {'ring', 'frame', 'plate'}:
        print('partial build (--only): nothing written')
        return
    meshes = render_meshes(D, ring, fr, plate, keep, (lid, base))
    # print orientation, export and the checks of the files
    transform(ring, PRINT_FROM_LID)
    place_on_bed(ring)
    transform(fr, PRINT_FROM_MEAS)
    place_on_bed(fr)
    place_on_bed(plate)
    for ob, stem, shells, what in ((ring, 'kit_lid_ring', 1, 'rim on the bed, wall up'),
                                   (fr, 'kit_base_frame', 1, 'floor on the bed, walls up'),
                                   (plate, 'kit_gauge_plate', len(infos), 'as laid out, each piece flat')):
        r = export_checked(ob, stem, stl_dir, checks, shells)
        sizes[stem] = {'stl': 'stls/%s.stl' % stem, 'size_mm': [round(s, 2) for s in r['size_mm']],
                       'mass_g_petg': round(r['mass_g_petg'], 1), 'orientation': what}
    rs, fs, ps = sizes['kit_lid_ring']['size_mm'], sizes['kit_base_frame']['size_mm'], sizes['kit_gauge_plate']['size_mm']
    bx, by = PLATE_BED[0] - 2 * PLATE_MARGIN, PLATE_BED[1] - 2 * PLATE_MARGIN
    check(checks, 'gauge plate: width, %g mm clear of the sides of a %g x %g mm bed' % (PLATE_MARGIN, *PLATE_BED),
          ps[0], 0.0, bx)
    check(checks, 'gauge plate: depth, %g mm clear of the front and back of the same bed' % PLATE_MARGIN,
          ps[1], 0.0, by)
    bed = (max(rs[0], fs[0]), max(rs[1], fs[1]))
    sizes['bed_needed_for_ring_and_frame'] = [round(bed[0], 1), round(bed[1], 1)]
    write_report(os.path.join(HERE, 'kit_report.json'), D, F, st_ring, st_frame, finfo, infos, sizes, checks)
    if not args.no_render:
        render_kit(D, meshes, snap_dir, args.samples, tuple(args.res))
    bad = [c.get('check', c.get('part')) for c in checks if not c['ok']]
    print('done in %.0f s; %s' % (time.time() - t0, 'ALL CHECKS PASS' if not bad else 'FAILED: ' + ', '.join(bad)))
    if bad:
        sys.exit(1)


if __name__ == '__main__':
    main()
