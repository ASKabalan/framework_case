# -----------------------------------------------------------------------------
# Pictures of the measuring shots in MEASURING.md (Blender, headless)
#
#   blender --background --factory-startup --python VivobookS15/measuring_shots.py
#   blender --background --factory-startup --python VivobookS15/measuring_shots.py -- \
#           --out /tmp/vivobook_shots --only P01,P14 --samples 16
#
# Every shot gets two renders of a stand-in laptop of the published size, 353.6 x 246.9 mm. The "setup"
# render is a 3/4 view of the whole set-up, with the phone and a translucent blue pyramid for the field of
# view of its lens. The "photo" render is the view from the phone's lens, with a phone's focal length and
# 4:3 frame. The ports, status lights, rear vents and hinge band of the stand-in follow ASUS's product
# images of the S5506. The thickness, feet, intake vents, speaker grilles, screws and finger recess are
# placeholders. The width check by hand gets a picture of each of its two steps instead.
# measuring_sheets.py lays the renders out on the sheets in measuring/.
# Output: <out>/<shot>_setup.png, <out>/<shot>_photo.png and <out>/shots.json (labels and instructions).
# -----------------------------------------------------------------------------
import bpy
import bmesh
import math, os, sys, json, argparse, tempfile
from mathutils import Matrix, Vector

# stand-in laptop, mm: the plan size is the published one, the rest only has to look plausible
W, D, R_PLAN = 353.6, 246.9, 12.0
HL, HD = W / 2, D / 2
H_FRONT, H_REAR = 8.9, 10.9          # base, from its underside to the deck, at the front and at the rear
LID_T, GAP, FOOT_H = 5.0, 0.4, 1.2
BARREL_R = 2.9                       # hinge barrel along the rear edge
TAN_W = (H_REAR - H_FRONT) / D       # slope of the deck
ALPHA_W = math.atan(TAN_W)
Y_AXIS = HD - BARREL_R               # hinge axis, in the frame of the closed laptop standing on its feet
Z_AXIS = FOOT_H + H_REAR + GAP + LID_T / 2

CARD = (85.60, 53.98, 0.76)          # ISO ID-1
CARD_R = 3.18
A4 = (297.0, 210.0)
SENSOR_W = 34.6                      # a 4:3 frame with the diagonal of 35 mm film: lens values are equivalents
TILE = (528, 396)
BLUE = (0.0137, 0.133, 0.434)        # #1f66b0 of measuring_figure.png, linear

SECTIONS = [
    ('P01-P04', 'Outline from about 1.5 m (P01–P04)'),
    ('P05-P08', 'Corners from 20–25 cm (P05–P08)'),
    ('P09-P13', 'Sides (P09–P13)'),
    ('P14-P16', 'Edges against the light (P14–P16)'),
    ('P17-P19', 'Hinge (P17–P19)'),
    ('P20-P24', 'Close-ups (P20–P24) and the width by hand'),
]

# Each shot: where the laptop and the props are, where the phone is and what it looks at (mm, the closed
# laptop centred on the origin, x to its right, y to the hinge, z up from the floor or table), and the
# direction from which the 3/4 view looks. 'above' puts the lens that far straight above 'aim'.
UP_Y, UP_Z = (0, 1, 0), (0, 0, 1)
SHOTS = [
    dict(id='P01', sheet='P01-P04', title='Lid up, hinge away from you',
         text='The closed laptop lies on four A4 sheets on the floor, with the card flat on the lid near '
              'its centre. The phone is about 1.5 m straight above, with the telephoto lens (3× here).',
         surface='floor', paper=True, cards=[('flat', 30, -20, 0)],
         phone=dict(aim=(0, 0), above=1500, f=77, up=UP_Y), view=(-0.55, -0.80, 0.95)),
    dict(id='P02', sheet='P01-P04', title='Turned by 180°',
         text='As P01, with the laptop turned by 180° on the paper, so that the hinge is towards you. '
              'The phone stays where it was.',
         surface='floor', paper=True, turn=180, cards=[('flat', -30, 20, 0)],
         phone=dict(aim=(0, 0), above=1500, f=77, up=UP_Y), view=(-0.55, -0.80, 0.95)),
    dict(id='P03', sheet='P01-P04', title='Base up, hinge away from you',
         text='The laptop lies on its lid on a folded cloth, smaller than the laptop, with the card flat '
              'on the base near its centre. Phone as for P01.',
         surface='floor', paper=True, cloth=True, base_up=True, cards=[('flat', 0, -35, 0)],
         phone=dict(aim=(0, 0), above=1500, f=77, up=UP_Y), view=(-0.55, -0.80, 0.95)),
    dict(id='P04', sheet='P01-P04', title='Base up, turned by 180°',
         text='As P03, with the laptop turned by 180°.',
         surface='floor', paper=True, cloth=True, base_up=True, turn=180, cards=[('flat', 0, 35, 0)],
         phone=dict(aim=(0, 0), above=1500, f=77, up=UP_Y), view=(-0.55, -0.80, 0.95)),

    dict(id='P05', sheet='P05-P08', title='Lid, front left corner',
         text='The phone is 20–25 cm straight above the corner, with the main lens (1×). The card lies '
              'flat on the lid, its corner 10 mm in from both edges.',
         surface='floor', paper=True, cards=[('flat', -HL + 37, -HD + 52.8, 90)],
         phone=dict(aim=(-HL + 45, -HD + 45), above=220, f=26, up=UP_Y), view=(-0.60, -0.70, 0.62)),
    dict(id='P06', sheet='P05-P08', title='Lid, rear left corner',
         text='The hinge side, with the card and the phone as for P05.',
         surface='floor', paper=True, cards=[('flat', -HL + 37, HD - 52.8, 90)],
         phone=dict(aim=(-HL + 45, HD - 45), above=220, f=26, up=UP_Y), view=(-0.80, -0.35, 0.62)),
    dict(id='P07', sheet='P05-P08', title='Base, front left corner',
         text='Base up as for P03, card and phone as for P05. The laptop’s left side is now on the right '
              'of the picture.',
         surface='floor', paper=True, cloth=True, base_up=True, cards=[('flat', HL - 37, -HD + 52.8, 90)],
         phone=dict(aim=(HL - 45, -HD + 45), above=220, f=26, up=UP_Y), view=(0.60, -0.70, 0.62)),
    dict(id='P08', sheet='P05-P08', title='Base, rear left corner',
         text='As P07, at the hinge end.',
         surface='floor', paper=True, cloth=True, base_up=True, cards=[('flat', HL - 37, HD - 52.8, 90)],
         phone=dict(aim=(HL - 45, HD - 45), above=220, f=26, up=UP_Y), view=(0.80, -0.35, 0.62)),

    dict(id='P09', sheet='P09-P13', title='Left side',
         text='The laptop stands on its feet on a table. The ruler lies flat against the side, with 0 at '
              'the rear end, and the card stands upright in line with the side, just past the front '
              'corner. The phone is square to the side, about 55 cm away and 10 cm above the table, with '
              'the 2× lens.',
         surface='table', rulers=[((-HL - 0.3, HD), (0, -1, 0))], cards=[('upright', -HL, -HD - 37, (1, 0, 0))],
         phone=dict(lens=(-HL - 550, -32, 100), aim=(-HL, -32, 8), f=52, up=UP_Z), view=(-0.55, -0.80, 0.55)),
    dict(id='P10', sheet='P09-P13', title='Right side',
         text='As P09 on the right side. Here the ruler’s 0 mark is at the front end, so that its numbers '
              'read the right way up from the phone.',
         surface='table', rulers=[((HL + 0.3, -HD), (0, 1, 0))], cards=[('upright', HL, -HD - 37, (-1, 0, 0))],
         phone=dict(lens=(HL + 550, -32, 100), aim=(HL, -32, 8), f=52, up=UP_Z), view=(0.55, -0.80, 0.55)),
    dict(id='P11', sheet='P09-P13', title='Front, left half',
         text='The ruler lies against the front with 0 at the left end, and the card stands just past the '
              'left front corner. The phone is about 40 cm away and 10 cm above the table, with the 2× lens.',
         surface='table', rulers=[((-HL, -HD - 0.3), (1, 0, 0))], cards=[('upright', -HL - 37, -HD, (0, 1, 0))],
         phone=dict(lens=(-120.4, -HD - 400, 100), aim=(-120.4, -HD, 8), f=52, up=UP_Z),
         view=(-0.85, -0.35, 0.80)),
    dict(id='P12', sheet='P09-P13', title='Front, right half',
         text='The ruler lies against the front with its 30 cm mark at the right end, and the card stands '
              'just past the right front corner. Phone as for P11, in front of the right half.',
         surface='table', rulers=[((HL - 300, -HD - 0.3), (1, 0, 0))], cards=[('upright', HL + 37, -HD, (0, 1, 0))],
         phone=dict(lens=(120.4, -HD - 400, 100), aim=(120.4, -HD, 8), f=52, up=UP_Z),
         view=(0.85, -0.35, 0.80)),
    dict(id='P13', sheet='P09-P13', title='Rear',
         text='The phone is about 70 cm behind the laptop, with the 2× lens, and frames the whole rear with '
              'the hinge and the exhaust vents. The ruler’s 0 mark is at the laptop’s right end, on the '
              'left of the picture, and the card stands just past the left rear corner.',
         surface='table', rulers=[((HL, HD + 0.3), (-1, 0, 0))], cards=[('upright', -HL - 37, HD, (0, -1, 0))],
         phone=dict(lens=(-32, HD + 700, 100), aim=(-32, HD, 8), f=52, up=UP_Z), view=(-0.50, 0.85, 0.55)),

    dict(id='P14', sheet='P14-P16', title='Left edge against the light',
         text='A white sheet stands about 20 cm behind the laptop, lit by a lamp or a window. The phone '
              'stands upside down against a mug, its lens about 1 cm above the table and 30 cm in front of '
              'the left front corner, looking straight back, with the 2× lens. The card stands upright '
              'beside the left side, level with the front face.',
         surface='table', backdrop=((-HL, HD + 200), (0, -1, 0)), cards=[('upright', -HL - 37, -HD, (0, 1, 0))],
         phone=dict(lens=(-HL, -HD - 300, 11), aim=(-HL, HD + 200, 11), f=52, up=UP_Z, reach=312, mug=True),
         view=(-0.75, -0.55, 0.50)),
    dict(id='P15', sheet='P14-P16', title='Right edge against the light',
         text='As P14 at the right front corner, with the sheet behind the right end of the rear and the '
              'card beside the right side.',
         surface='table', backdrop=((HL, HD + 200), (0, -1, 0)), cards=[('upright', HL + 37, -HD, (0, 1, 0))],
         phone=dict(lens=(HL, -HD - 300, 11), aim=(HL, HD + 200, 11), f=52, up=UP_Z, reach=312, mug=True),
         view=(0.75, -0.55, 0.50)),
    dict(id='P16', sheet='P14-P16', title='Whole left side against the light',
         text='The sheet stands about 20 cm beyond the right side. The phone, upside down against the mug '
              'as for P14, is 60 cm from the left side, with the 2× lens. The card stands upright in line '
              'with the left side, just past the front corner.',
         surface='table', backdrop=((HL + 200, 30), (-1, 0, 0)), cards=[('upright', -HL, -HD - 37, (1, 0, 0))],
         phone=dict(lens=(-HL - 600, -32, 11), aim=(HL + 200, -32, 11), f=52, up=UP_Z, reach=600, mug=True),
         view=(-0.30, -0.90, 0.50)),

    dict(id='P17', sheet='P17-P19', title='Hinge at 90°',
         text='The base is taped to the table, and the card stands upright in line with the left side, '
              'just past the front corner. The phone, upside down against the mug, is 60 cm from the left '
              'side, with the main lens (1×) at about the height of the hinge.',
         surface='table', open=90, tape=True, cards=[('upright', -HL, -HD - 37, (1, 0, 0))],
         phone=dict(lens=(-HL - 600, 88, 11), aim=(0, 88, 11), f=26, up=UP_Z, reach=600, mug=True),
         view=(-0.50, -0.80, 0.45)),
    dict(id='P18', sheet='P17-P19', title='Hinge at about 135°',
         text='Only the lid moves between P17, P18, and P19.',
         surface='table', open=135, tape=True, cards=[('upright', -HL, -HD - 37, (1, 0, 0))],
         phone=dict(lens=(-HL - 600, 88, 11), aim=(0, 88, 11), f=26, up=UP_Z, reach=600, mug=True),
         view=(-0.50, -0.80, 0.45)),
    dict(id='P19', sheet='P17-P19', title='Hinge at 180°',
         text='The lid opened flat, nothing else moved.',
         surface='table', open=180, tape=True, cards=[('upright', -HL, -HD - 37, (1, 0, 0))],
         phone=dict(lens=(-HL - 600, 88, 11), aim=(0, 88, 11), f=26, up=UP_Z, reach=600, mug=True),
         view=(-0.50, -0.80, 0.45)),

    dict(id='P20', sheet='P20-P24', title='Each rubber foot (P20a, P20b, …)',
         text='Base up on the cloth, with the card flat on the base next to the foot and an edge of the '
              'laptop in the frame. The phone is 20 cm straight above, with the main lens.',
         surface='table', cloth=True, base_up=True, cards=[('flat', HL - 37, -HD + 52.8, 90)],
         phone=dict(aim=(HL - 70, -HD + 50), above=200, f=26, up=UP_Y), view=(0.60, -0.70, 0.65)),
    dict(id='P21', sheet='P20-P24', title='Intake vents',
         text='Set up as P20.',
         surface='table', cloth=True, base_up=True, cards=[('flat', 0, HD - 123, 0)],
         phone=dict(aim=(0, HD - 85), above=200, f=26, up=UP_Y), view=(0.30, -0.85, 0.70)),
    dict(id='P22', sheet='P20-P24', title='Each speaker grille (P22a, P22b)',
         text='Set up as P20.',
         surface='table', cloth=True, base_up=True, cards=[('flat', HL - 169, -HD + 56.8, 90)],
         phone=dict(aim=(HL - 120, -HD + 55), above=200, f=26, up=UP_Y), view=(0.60, -0.70, 0.65)),
    dict(id='P23', sheet='P20-P24', title='Screws (P23a, P23b, …)',
         text='Two or three screws per photo, set up as P20.',
         surface='table', cloth=True, base_up=True, cards=[('flat', HL - 37, HD - 56.8, 90)],
         phone=dict(aim=(HL - 75, HD - 45), above=200, f=26, up=UP_Y), view=(0.75, -0.40, 0.65)),
    dict(id='P24', sheet='P20-P24', title='Finger recess, if there is one',
         text='The laptop stands on its feet. The card stands upright against the front face, beside the '
              'recess, and the phone is 20 cm in front and a little above it, with the main lens.',
         surface='table', cards=[('upright', 57, -HD - 0.8, (0, 1, 0))],
         phone=dict(lens=(0, -HD - 200, 60), aim=(0, -HD, 9), f=26, up=UP_Z), view=(0.75, -0.55, 0.55)),
    dict(id='W', sheet='P20-P24', title='Width and depth by hand',
         text='Press two books, spines upright, against the left and right sides. Lift the laptop out '
              'without moving the books, and measure the gap at the front and at the rear with the tape '
              'measure. Repeat with the books against the front and the hinge for the depth.',
         tiles=['books against the sides', 'laptop lifted out, gap measured'],
         surface='table', books=True, view=(0.40, -0.85, 0.60)),
]


def parse_args():
    argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    ap = argparse.ArgumentParser(prog='measuring_shots.py')
    ap.add_argument('--out', default=os.path.join(tempfile.gettempdir(), 'vivobook_shots'))
    ap.add_argument('--only', default=None, help='comma-separated shot ids, e.g. P01,P14')
    ap.add_argument('--samples', type=int, default=32)
    return ap.parse_args(argv)


# --------------------------------- meshes ------------------------------------
def _dedupe(pts):
    out = []
    for p in pts:
        if not out or abs(p[0] - out[-1][0]) > 1e-7 or abs(p[1] - out[-1][1]) > 1e-7:
            out.append(p)
    if abs(out[0][0] - out[-1][0]) < 1e-7 and abs(out[0][1] - out[-1][1]) < 1e-7:
        out.pop()
    return out


def rrect(w, h, r, cx=0.0, cy=0.0, n=8):
    """Rounded rectangle w x h with corner radius r, centred on (cx, cy)."""
    r = min(r, w / 2, h / 2)
    if r < 1e-6:
        return [(cx - w / 2, cy - h / 2), (cx + w / 2, cy - h / 2), (cx + w / 2, cy + h / 2), (cx - w / 2, cy + h / 2)]
    pts = []
    for sx, sy, a0 in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)):
        ox, oy = cx + sx * (w / 2 - r), cy + sy * (h / 2 - r)
        for k in range(n + 1):
            a = math.radians(a0 + 90.0 * k / n)
            pts.append((ox + r * math.cos(a), oy + r * math.sin(a)))
    return _dedupe(pts)


def rect(u0, u1, v0, v1):
    return [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]


def circle(d, cx=0.0, cy=0.0, n=4):
    return rrect(d, d, d / 2, cx, cy, n)


def _place(u, v, w, axis):
    return {'z': (u, v, w), 'x': (w, u, v), 'y': (u, w, v)}[axis]


def mesh(name, prisms):
    """One mesh from prisms (polygon, w0, w1, axis[, wtop]): the polygon lies in the plane across `axis`
    ((x, y) for z, (y, z) for x, (x, z) for y) and spans w0..w1 along it; wtop(u, v) gives a sloped top."""
    verts, faces = [], []
    for p in prisms:
        poly, w0, w1, axis = p[:4]
        wtop = p[4] if len(p) > 4 else None
        n, k = len(poly), len(verts)
        verts += [_place(u, v, w0, axis) for u, v in poly]
        verts += [_place(u, v, wtop(u, v) if wtop else w1, axis) for u, v in poly]
        faces.append(tuple(k + i for i in range(n - 1, -1, -1)))
        faces.append(tuple(k + n + i for i in range(n)))
        faces += [(k + i, k + (i + 1) % n, k + n + (i + 1) % n, k + n + i) for i in range(n)]
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = True
    me.set_sharp_from_angle(angle=math.radians(40))
    return me


def ellipsoid(name, rx, ry, rz):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=40, v_segments=20, radius=1.0)
    bmesh.ops.scale(bm, vec=(rx, ry, rz), verts=bm.verts)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    return me


def torus(name, R, r, nu=28, nv=10):
    verts, faces = [], []
    for i in range(nu):
        a = 2 * math.pi * i / nu
        for j in range(nv):
            b = 2 * math.pi * j / nv
            verts.append(((R + r * math.cos(b)) * math.cos(a), r * math.sin(b), (R + r * math.cos(b)) * math.sin(a)))
    for i in range(nu):
        for j in range(nv):
            faces.append((i * nv + j, ((i + 1) % nu) * nv + j, ((i + 1) % nu) * nv + (j + 1) % nv, i * nv + (j + 1) % nv))
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    for p in me.polygons:
        p.use_smooth = True
    return me


# --------------------------------- scene -------------------------------------
class Scene:
    """One shot's scene: every object is built in mm under an empty scaled to metres."""

    def __init__(self, samples):
        bpy.ops.wm.read_factory_settings(use_empty=True)
        sc = self.sc = bpy.context.scene
        sc.render.engine = 'CYCLES'
        sc.cycles.device = 'CPU'
        sc.cycles.samples = samples
        sc.cycles.use_denoising = True
        sc.cycles.max_bounces = 6
        sc.render.resolution_x, sc.render.resolution_y = TILE
        sc.render.resolution_percentage = 100
        sc.render.image_settings.file_format = 'PNG'
        sc.view_settings.view_transform = 'AgX'
        sc.view_settings.look = 'AgX - Medium High Contrast'
        world = bpy.data.worlds.new('world')
        sc.world = world
        bg = world.node_tree.nodes.get('Background')
        bg.inputs[0].default_value = (0.90, 0.92, 0.95, 1.0)
        bg.inputs[1].default_value = 0.55
        self.sun = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN'))
        self.sun.data.energy = 2.6
        self.sun.data.angle = math.radians(12)
        sc.collection.objects.link(self.sun)
        self.light_from((-0.30, -0.55, 0.78))
        self.root = self.empty('mm', None, Matrix.Scale(0.001, 4))
        self.m = {k: self.material(k, *v) for k, v in {
            'body': ((0.30, 0.33, 0.40), 0.5, 0.3), 'dark': ((0.010, 0.010, 0.012), 0.6, 0.0),
            'rubber': ((0.020, 0.020, 0.020), 0.85, 0.0), 'screw': ((0.16, 0.16, 0.17), 0.3, 0.9),
            'grille': ((0.05, 0.05, 0.055), 0.6, 0.2), 'screen': ((0.004, 0.004, 0.006), 0.08, 0.0),
            'key': ((0.03, 0.03, 0.035), 0.5, 0.0), 'pad': ((0.30, 0.31, 0.33), 0.25, 0.3),
            'card': ((0.745, 0.198, 0.006), 0.4, 0.0), 'ruler': ((0.82, 0.82, 0.80), 0.35, 0.0),
            'ink': ((0.01, 0.01, 0.01), 0.6, 0.0), 'phone': ((0.035, 0.037, 0.042), 0.3, 0.4),
            'glass': ((0.002, 0.002, 0.003), 0.05, 0.0), 'ring': ((0.55, 0.55, 0.56), 0.25, 1.0),
            'mug': ((0.78, 0.76, 0.72), 0.2, 0.0), 'paper': ((0.80, 0.80, 0.79), 0.95, 0.0),
            'floor': ((0.20, 0.13, 0.075), 0.6, 0.0), 'table': ((0.55, 0.42, 0.28), 0.55, 0.0),
            'cloth': ((0.07, 0.11, 0.19), 1.0, 0.0), 'tape': ((0.72, 0.62, 0.40), 0.8, 0.0),
            'yellow': ((0.80, 0.55, 0.02), 0.45, 0.0), 'red': ((0.32, 0.04, 0.03), 0.6, 0.0),
            'green': ((0.04, 0.16, 0.09), 0.6, 0.0), 'pages': ((0.75, 0.72, 0.64), 0.9, 0.0),
        }.items()}
        self.m['backdrop'] = self.material('backdrop', (0.9, 0.9, 0.9), 0.9, emit=7.0)
        self.m['cone'] = self.material('cone', BLUE, 0.5, emit=0.8, alpha=0.16)
        self.m['cone_edge'] = self.material('cone_edge', BLUE, 0.5, emit=2.0)
        self.supports = set()      # what a card or the phone's aim can rest on
        self.phone_parts = []

    @staticmethod
    def material(name, rgb, rough=0.5, metal=0.0, emit=0.0, alpha=1.0):
        mat = bpy.data.materials.new(name)
        b = mat.node_tree.nodes['Principled BSDF']
        b.inputs['Base Color'].default_value = (*rgb, 1.0)
        b.inputs['Roughness'].default_value = rough
        b.inputs['Metallic'].default_value = metal
        if emit:
            b.inputs['Emission Color'].default_value = (*rgb, 1.0)
            b.inputs['Emission Strength'].default_value = emit
        if alpha < 1:
            b.inputs['Alpha'].default_value = alpha
        return mat

    def light_from(self, towards_sun):
        d = Vector(towards_sun).normalized()
        self.sun.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler()

    def empty(self, name, parent, matrix=Matrix()):
        ob = bpy.data.objects.new(name, None)
        self.sc.collection.objects.link(ob)
        ob.parent = parent
        ob.matrix_basis = matrix
        return ob

    def add(self, name, me, mat, parent=None, matrix=Matrix(), bevel=0.0, support=False):
        ob = bpy.data.objects.new(name, me)
        self.sc.collection.objects.link(ob)
        if mat is not None:
            me.materials.append(mat)
        ob.parent = parent or self.root
        ob.matrix_basis = matrix
        if bevel:
            mod = ob.modifiers.new('bevel', 'BEVEL')
            mod.width, mod.segments = bevel, 3
            mod.limit_method = 'ANGLE'
            mod.angle_limit = math.radians(35)
            mod.harden_normals = True
        if support:
            self.supports.add(name)
        return ob

    def text(self, body, size, parent, loc, mat):
        cu = bpy.data.curves.new('label', 'FONT')
        cu.body, cu.size = body, size
        cu.align_x, cu.align_y = 'CENTER', 'CENTER'
        cu.materials.append(mat)
        ob = bpy.data.objects.new('label', cu)
        self.sc.collection.objects.link(ob)
        ob.parent = parent
        ob.location = loc
        return ob

    def update(self):
        bpy.context.view_layer.update()

    def surface_z(self, x, y):
        """Height (mm) of the highest support under (x, y)."""
        self.update()
        dg = bpy.context.evaluated_depsgraph_get()
        o = Vector((x / 1000, y / 1000, 3.0))
        for _ in range(60):
            hit, loc, _n, _i, ob, _m = self.sc.ray_cast(dg, o, Vector((0, 0, -1)))
            if not hit:
                return 0.0
            if ob.name in self.supports:
                return loc.z * 1000
            o = loc - Vector((0, 0, 1e-6))
        return 0.0

    # ----------------------------- surroundings ------------------------------
    def ground(self, kind):
        self.add(kind, mesh(kind, [(rect(-15000, 15000, -15000, 15000), -5.0, 0.0, 'z')]), self.m[kind], support=True)
        return 0.0

    def paper(self, z):
        for i, (cx, cy, a) in enumerate(((-148, -104, 0.6), (149, -105, -0.4), (-147, 104, -0.3), (148, 105, 0.5))):
            me = mesh('paper', [(rect(-A4[0] / 2, A4[0] / 2, -A4[1] / 2, A4[1] / 2), 0.0, 0.1, 'z')])
            self.add('paper%d' % i, me, self.m['paper'],
                     matrix=Matrix.Translation((cx, cy, z + 0.02 * i)) @ Matrix.Rotation(math.radians(a), 4, 'Z'),
                     support=True)
        return z + 0.18

    def cloth(self, z):
        self.add('cloth', mesh('cloth', [(rrect(230, 170, 25), 0.0, 5.0, 'z')]), self.m['cloth'],
                 matrix=Matrix.Translation((0, 0, z)), bevel=2.0, support=True)
        return z + 5.0

    # ----------------------------- the laptop --------------------------------
    def laptop(self, rest, open_deg=0.0, base_up=False, turn=0.0, tape=False):
        lap = self.empty('laptop', self.root)
        m = self.m
        base = self.add('base', mesh('base', [(rrect(W, D, R_PLAN, n=10), 0.0, H_REAR, 'z',
                                               lambda x, y: H_FRONT + TAN_W * (y + HD))]),
                        m['body'], lap, Matrix.Translation((0, 0, FOOT_H)), bevel=1.4, support=True)
        cut = self.add('recess_cut', ellipsoid('recess_cut', 20, 7, 2.4), None, base,
                       Matrix.Translation((0, -HD, H_FRONT + 0.4)))
        cut.hide_render = True
        boo = base.modifiers.new('recess', 'BOOLEAN')
        boo.operation, boo.object, boo.solver = 'DIFFERENCE', cut, 'EXACT'

        # placeholders on the underside (z = 0 in the base's frame), which no product image shows
        feet = [(rrect(40, 7, 3.5, sx * (HL - 90), y), -FOOT_H, 0.3, 'z') for sx in (-1, 1) for y in (-HD + 25, HD - 20)]
        self.add('feet', mesh('feet', feet), m['rubber'], base, support=True)
        vents = [(rrect(2.4, 30, 1.2, -62.5 + 5 * i, HD - 70), -0.03, 0.2, 'z') for i in range(26)]
        self.add('vents', mesh('vents', vents), m['dark'], base, support=True)
        grille, dots = [], []
        for sx in (-1, 1):
            cx, cy = sx * (HL - 105), -HD + 50
            grille.append((rrect(56, 16, 4, cx, cy), -0.03, 0.2, 'z'))
            dots += [(circle(1.3, cx - 25.3 + 2.3 * i, cy - 5.75 + 2.3 * j, n=2), -0.06, 0.1, 'z')
                     for i in range(23) for j in range(6)]
        self.add('grilles', mesh('grilles', grille), m['grille'], base, support=True)
        self.add('grille_holes', mesh('grille_holes', dots), m['dark'], base, support=True)
        screws = [(sx * (HL - 7), sy * (HD - 7)) for sx in (-1, 1) for sy in (-1, 1)]
        screws += [(sx * (HL - 160), -HD + 8) for sx in (-1, 1)] + [(sx * (HL - 140), HD - 8) for sx in (-1, 1)]
        screws += [(sx * 60, -40) for sx in (-1, 1)]
        self.add('screws', mesh('screws', [(circle(4.5, x, y, n=6), -0.15, 0.2, 'z') for x, y in screws]),
                 m['screw'], base, support=True)
        self.add('screw_slots', mesh('screw_slots', [(circle(2.0, x, y, n=4), -0.17, 0.0, 'z') for x, y in screws]),
                 m['dark'], base, support=True)
        # ports and status lights as ASUS's product images place them (y from the rear end), exhaust
        # slots along the rear face
        ports, lights = [], []
        for side, items in ((-1, ((33, 15, 5.6, 1.0), (54, 8.6, 3.2, 1.5), (68, 8.6, 3.2, 1.5), (89, 12.0, 1.8, 0.4),
                                  (104, 5.5, 5.5, 2.75))),
                            (1, ((32, 12.6, 5.2, 0.6), (53, 12.6, 5.2, 0.6)))):
            for dy, w, h, r in items:
                y = HD - dy
                zc = (H_FRONT + TAN_W * (y + HD)) / 2 + 0.2
                ports.append((rrect(w, h, r, y, zc), side * (HL - 0.6), side * (HL + 0.04), 'x'))
        for dy in (66, 78):
            y = HD - dy
            lights.append((circle(1.6, y, (H_FRONT + TAN_W * (y + HD)) / 2 + 0.2, n=3), HL - 0.6, HL + 0.05, 'x'))
        ports += [(rrect(22, 3.6, 1.2, -121.5 + 27 * i, 5.0), HD - 0.6, HD + 0.04, 'y') for i in range(10)]
        self.add('ports', mesh('ports', ports), m['dark'], base)
        self.add('lights', mesh('lights', lights), m['ruler'], base)
        # deck: keyboard with a number pad, and a wide touchpad, seen with the lid open
        keys = []
        for i in range(19):
            for j in range(6):
                cx, cy = -153 + 17 * i, HD - 29.5 - 17 * j
                deck = H_FRONT + TAN_W * (cy + HD)
                keys.append((rrect(15, 9 if j == 0 else 15, 1.5, cx, cy + (3 if j == 0 else 0)), deck - 0.3, deck + 0.25, 'z'))
        self.add('keys', mesh('keys', keys), m['key'], base)
        self.add('touchpad', mesh('touchpad', [(rrect(150, 100, 6, -24, -HD + 59), H_FRONT - 0.5, 0.0, 'z',
                                                lambda x, y: H_FRONT + TAN_W * (y + HD) + 0.04)]), m['pad'], base)
        # hinge band along the rear edge, between the two hinges
        self.add('barrel', mesh('barrel', [(circle(2 * BARREL_R, Y_AXIS, Z_AXIS - FOOT_H, n=8), -121, 121, 'x')]),
                 m['grille'], base, support=True)
        pivot = self.empty('hinge', lap, Matrix.Translation((0, Y_AXIS, Z_AXIS)) @
                           Matrix.Rotation(ALPHA_W - math.radians(open_deg), 4, 'X'))
        y0, y1 = -(D - BARREL_R), -(BARREL_R + 0.5)
        self.add('lid', mesh('lid', [(rrect(W, y1 - y0, R_PLAN, 0, (y0 + y1) / 2, n=10), -LID_T / 2, LID_T / 2, 'z')]),
                 m['body'], pivot, bevel=1.4, support=True)
        self.add('screen', mesh('screen', [(rrect(W - 12, y1 - y0 - 20, 3, 0, (y0 + 6 + y1 - 14) / 2), -LID_T / 2 - 0.05,
                                            -LID_T / 2 + 0.2, 'z')]), m['screen'], pivot)
        if tape:
            for sx in (-1, 1):
                x = sx * (HL - 40)
                zt = FOOT_H + H_FRONT
                strips = [(rect(x - 9, x + 9, -HD + 1.0, -HD + 18), zt - 0.05, zt + 0.25, 'z'),
                          (rect(x - 9, x + 9, 0.0, zt), -HD - 0.15, -HD + 0.6, 'y'),
                          (rect(x - 9, x + 9, -HD - 28, -HD - 0.15), 0.0, 0.15, 'z')]
                self.add('tape', mesh('tape', strips), m['tape'], lap)

        # pose: turned on the paper, or base up resting on its lid, then dropped onto the surface
        M = Matrix.Rotation(math.radians(turn), 4, 'Z')
        if base_up:
            M = M @ Matrix.Rotation(ALPHA_W, 4, 'X') @ Matrix.Rotation(math.pi, 4, 'Y')
        lap.matrix_basis = M
        self.update()
        dg = bpy.context.evaluated_depsgraph_get()
        zmin = 1e9
        for ob in lap.children_recursive:
            if ob.type == 'MESH' and not ob.hide_render:
                ev = ob.evaluated_get(dg)
                me = ev.to_mesh()
                zmin = min(zmin, min((ob.matrix_world @ v.co).z for v in me.vertices))
                ev.to_mesh_clear()
        lap.matrix_basis = Matrix.Translation((0, 0, rest - zmin * 1000)) @ M
        self.update()
        return lap

    # ------------------------------- props -----------------------------------
    def card_flat(self, x, y, rot):
        a = math.radians(rot)
        hx, hy = CARD[0] / 2, CARD[1] / 2
        pts = [(x, y)] + [(x + sx * hx * math.cos(a) - sy * hy * math.sin(a), y + sx * hx * math.sin(a) + sy * hy * math.cos(a))
                          for sx in (-0.9, 0.9) for sy in (-0.9, 0.9)]
        z = max(self.surface_z(px, py) for px, py in pts) + 0.02
        self.add('card', mesh('card', [(rrect(CARD[0], CARD[1], CARD_R, n=6), 0.0, CARD[2], 'z')]), self.m['card'],
                 matrix=Matrix.Translation((x, y, z)) @ Matrix.Rotation(a, 4, 'Z'), bevel=0.2)

    def card_upright(self, x, y, inward):
        """Standing on its short edge, its front face in the vertical plane through (x, y), facing -inward."""
        n = Vector(inward).normalized()
        along = Vector((n.y, -n.x, 0.0))
        B = Matrix((Vector((0, 0, 1)), along, n)).transposed().to_4x4()
        self.add('card', mesh('card', [(rrect(CARD[0], CARD[1], CARD_R, n=6), 0.0, CARD[2], 'z')]), self.m['card'],
                 matrix=Matrix.Translation((x, y, CARD[0] / 2 + 0.01)) @ B, bevel=0.2)

    def ruler(self, origin, xdir):
        """300 mm ruler lying flat, graduated edge along xdir through `origin` (its 0 mark), numbers upright
        for someone looking across the ruler towards the edge."""
        X = Vector(xdir).normalized()
        Y = Vector((0, 0, 1)).cross(X)
        B = Matrix((X, Y, Vector((0, 0, 1)))).transposed().to_4x4()
        ob = self.add('ruler', mesh('ruler', [(rrect(320, 30, 1.5, 150, -15), 0.0, 1.5, 'z')]), self.m['ruler'],
                      matrix=Matrix.Translation((origin[0], origin[1], 0.0)) @ B, bevel=0.3)
        ticks = []
        for i in range(301):
            L = 6.5 if i % 10 == 0 else 4.5 if i % 5 == 0 else 3.0
            ticks.append((rect(i - 0.13, i + 0.13, -0.5 - L, -0.5), 1.5, 1.53, 'z'))
        self.add('ticks', mesh('ticks', ticks), self.m['ink'], ob)
        for k in range(31):
            self.text(str(k), 3.4, ob, (10 * k, -10.6, 1.53), self.m['ink'])

    def backdrop(self, centre, facing):
        """Two A4 sheets side by side, standing on the table and facing `facing`, with a book behind."""
        n = Vector(facing).normalized()
        along = Vector((-n.y, n.x, 0.0))
        B = Matrix((along, n, Vector((0, 0, 1)))).transposed().to_4x4()
        T = Matrix.Translation((centre[0], centre[1], 0.0)) @ B
        self.add('backdrop', mesh('backdrop', [(rect(-297, 297, 0, 210), 0.0, -0.3, 'y')]), self.m['backdrop'], matrix=T)
        self.add('book', mesh('book', [(rect(-85, 85, -30.5, -0.5), 0.0, 200.0, 'z')]), self.m['green'], matrix=T)

    def books(self):
        for sx, col in ((-1, 'red'), (1, 'green')):
            x0, x1 = sorted((sx * HL, sx * (HL + 32)))
            ins = 2.5 if sx < 0 else -2.5
            covers = [(rect(x0, x0 + 2.5, -85, 85), 0.0, 240.0, 'z'), (rect(x1 - 2.5, x1, -85, 85), 0.0, 240.0, 'z'),
                      (rect(x0, x1, -85, -82.5), 0.0, 240.0, 'z')]
            self.add('book', mesh('book', covers), self.m[col])
            self.add('pages', mesh('pages', [(rect(x0 + 2.5, x1 - 2.5, -82.5, 84), 1.5, 238.0, 'z')]), self.m['pages'])

    def tape_measure(self):
        y = -60.0
        self.add('tape_blade', mesh('tape_blade', [(rect(-HL, HL - 64, y - 9.5, y + 9.5), 0.2, 0.35, 'z')]), self.m['yellow'])
        self.add('tape_ticks', mesh('tape_ticks', [(rect(-HL + 10 * i - 0.25, -HL + 10 * i + 0.25, y + 2, y + 9.5),
                                                    0.35, 0.37, 'z') for i in range(1, 30)]), self.m['ink'])
        self.add('tape_hook', mesh('tape_hook', [(rect(-HL, -HL + 1.2, y - 9.5, y + 9.5), 0.0, 10.0, 'z')]), self.m['ring'])
        self.add('tape_case', mesh('tape_case', [(rrect(64, 64, 12, HL - 32, 32), y - 17, y + 17, 'y')]),
                 self.m['yellow'], bevel=2.0)

    def phone(self, frame, on_mug):
        """Phone with its main lens at the origin of `frame` (the photo camera's frame, mm). On a mug, it
        stands upside down on its long edge, leaning on the mug, and the photo is turned upright later."""
        F = frame @ Matrix.Rotation(math.pi, 4, 'Z') if on_mug else frame
        parts = [
            ('phone_body', [(rrect(150, 72, 9, -55, -25), 0.0, 8.0, 'z')], 'phone', 1.0),
            ('phone_bump', [(rrect(28, 28, 6, -5, -4), -1.2, 0.2, 'z')], 'phone', 0.4),
            ('phone_lens', [(circle(9, 0, 0, n=6), -1.7, -1.0, 'z'), (circle(7, -12, -11, n=6), -1.7, -1.0, 'z')], 'glass', 0.0),
            ('phone_ring', [(circle(11, 0, 0, n=6), -1.5, -1.1, 'z'), (circle(9, -12, -11, n=6), -1.5, -1.1, 'z')], 'ring', 0.0),
            ('phone_screen', [(rrect(146, 68, 7, -55, -25), 7.9, 8.05, 'z')], 'glass', 0.0),
        ]
        for name, prisms, mat, bev in parts:
            self.phone_parts.append(self.add(name, mesh(name, prisms), self.m[mat], matrix=F, bevel=bev))
        if on_mug:
            back = (frame.to_3x3() @ Vector((0, 0, 1)))
            back.z = 0
            c = frame.translation + back.normalized() * (8 + 43)
            M = Matrix.Translation((c.x, c.y, 0.0))
            self.add('mug', mesh('mug', [(circle(84, n=10), 0.0, 95.0, 'z')]), self.m['mug'], matrix=M, bevel=1.5)
            self.add('mug_in', mesh('mug_in', [(circle(76, n=10), 92.0, 95.2, 'z')]), self.m['dark'], matrix=M)
            side = Vector((-back.y, back.x, 0)).normalized()
            H = Matrix.Translation((c.x + side.x * 48, c.y + side.y * 48, 50.0)) @ \
                Matrix.Rotation(math.atan2(side.y, side.x), 4, 'Z')
            self.add('mug_handle', torus('mug_handle', 19, 5), self.m['mug'], matrix=H)

    def cone(self, L, f, r, u, focal, reach):
        th = SENSOR_W / 2 / focal
        tv = th * 3 / 4
        corners = [L + reach * (f + sx * th * r + sy * tv * u) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        verts = [tuple(L)] + [tuple(c) for c in corners]
        faces = [(0, 1, 2), (0, 2, 3), (0, 3, 4), (0, 4, 1)]
        parts = []
        for name, mat in (('cone', 'cone'), ('cone_edges', 'cone_edge')):
            me = bpy.data.meshes.new(name)
            me.from_pydata(verts, [], faces)
            bm = bmesh.new()                             # the part below the floor or table is hidden anyway
            bm.from_mesh(me)
            bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], dist=1e-6,
                                   plane_co=(0, 0, 0), plane_no=(0, 0, 1), clear_inner=True)
            bm.to_mesh(me)
            bm.free()
            ob = self.add(name, me, self.m[mat])
            if name == 'cone_edges':
                wf = ob.modifiers.new('wire', 'WIREFRAME')
                wf.thickness = min(max(reach / 300, 0.7), 4.0)
                wf.use_replace = True
            ob.visible_shadow = False
            ob.visible_diffuse = False
            ob.visible_glossy = False
            parts.append(ob)
        return parts

    # ------------------------------- cameras ---------------------------------
    def camera(self, name, matrix_mm, lens, sensor):
        cam = bpy.data.cameras.new(name)
        cam.lens, cam.sensor_fit, cam.sensor_width = lens, 'HORIZONTAL', sensor
        cam.clip_start, cam.clip_end = 0.002, 60.0
        ob = bpy.data.objects.new(name, cam)
        self.sc.collection.objects.link(ob)
        R = matrix_mm.to_3x3()
        ob.matrix_world = Matrix.Translation(matrix_mm.translation * 0.001) @ R.to_4x4()
        return ob

    def setup_camera(self, direction, lens=40.0, margin=0.86):
        """A camera looking along -direction that frames every object but the ground."""
        self.update()
        pts = []
        for ob in self.sc.objects:
            if ob.type in ('MESH', 'FONT') and not ob.hide_render and ob.name not in ('floor', 'table'):
                corners = [v.co for v in ob.data.vertices] if ob.name.startswith('cone') else ob.bound_box
                pts += [ob.matrix_world @ Vector(c) for c in corners]
        d = Vector(direction).normalized()
        f = -d
        r = f.cross(Vector((0, 0, 1))).normalized()
        u = r.cross(f)
        th, tv = 18.0 / lens * margin, 18.0 / lens * margin * TILE[1] / TILE[0]
        lo, hi = Vector(map(min, zip(*pts))), Vector(map(max, zip(*pts)))
        c = (lo + hi) / 2
        for _ in range(4):
            s = max(max((p - c).dot(d) + abs((p - c).dot(r)) / th, (p - c).dot(d) + abs((p - c).dot(u)) / tv) for p in pts)
            cam = c + d * s
            xs = [(p - cam).dot(r) / (p - cam).dot(f) for p in pts]
            ys = [(p - cam).dot(u) / (p - cam).dot(f) for p in pts]
            c = c + r * (max(xs) + min(xs)) / 2 * s + u * (max(ys) + min(ys)) / 2 * s
        s = max(max((p - c).dot(d) + abs((p - c).dot(r)) / th, (p - c).dot(d) + abs((p - c).dot(u)) / tv) for p in pts)
        M = Matrix((r, u, -f)).transposed().to_4x4()
        M.translation = (c + d * s) * 1000
        return self.camera('setup', M, lens, 36.0)

    def render(self, cam, path):
        self.sc.camera = cam
        self.sc.render.filepath = path
        bpy.ops.render.render(write_still=True)


def frame_matrix(L, A, up):
    f = (A - L).normalized()
    r = f.cross(Vector(up)).normalized()
    u = r.cross(f)
    M = Matrix((r, u, -f)).transposed().to_4x4()
    M.translation = L
    return M, f, r, u


def build(shot, samples, with_laptop=True, extras=True):
    S = Scene(samples)
    z = S.ground(shot['surface'])
    if shot.get('paper'):
        z = S.paper(z)
    if shot.get('cloth'):
        z = S.cloth(z)
    if with_laptop:
        S.laptop(z, shot.get('open', 0.0), shot.get('base_up', False), shot.get('turn', 0.0), shot.get('tape', False))
    for c in shot.get('cards', []):
        if c[0] == 'flat':
            S.card_flat(*c[1:])
        else:
            S.card_upright(*c[1:])
    for origin, xdir in shot.get('rulers', []):
        S.ruler(origin, xdir)
    if shot.get('backdrop'):
        S.backdrop(*shot['backdrop'])
    if shot.get('books'):
        S.books()
    if not with_laptop and extras:
        S.tape_measure()
    photo = None
    ph = shot.get('phone')
    if ph:
        if 'above' in ph:
            zt = S.surface_z(*ph['aim'])
            A = Vector((ph['aim'][0], ph['aim'][1], zt))
            L = A + Vector((0, 0, ph['above']))
        else:
            L, A = Vector(ph['lens']), Vector(ph['aim'])
        M, f, r, u = frame_matrix(L, A, ph['up'])
        S.phone(M, ph.get('mug', False))
        cone = S.cone(L, f, r, u, ph['f'], ph.get('reach', (A - L).length))
        photo = (S.camera('photo', M, ph['f'], SENSOR_W), S.phone_parts + cone)
        # sunlight from behind the phone's shoulder, so that the measured face is lit
        if ph['up'] == UP_Z and not shot.get('backdrop'):
            h = Vector((f.x, f.y, 0)).normalized()
            S.light_from(-h * 0.75 + Vector((-h.y, h.x, 0)) * 0.35 + Vector((0, 0, 0.75)))
    return S, photo


def main():
    a = parse_args()
    os.makedirs(a.out, exist_ok=True)
    only = set(a.only.split(',')) if a.only else None
    for shot in SHOTS:
        if only and shot['id'] not in only:
            continue
        stem = os.path.join(a.out, shot['id'])
        if shot.get('phone'):
            S, (cam, hidden) = build(shot, a.samples)
            S.render(S.setup_camera(shot['view']), stem + '_setup.png')
            for ob in hidden:
                ob.hide_render = True
            for ob in S.sc.objects:                      # the mug stands behind the lens: no shadow in view
                if ob.name.startswith('mug'):
                    ob.visible_shadow = False
            S.render(cam, stem + '_photo.png')
        else:                                   # the width by hand: the set-up, then the laptop lifted out
            S, _ = build(shot, a.samples)
            cam = S.setup_camera(shot['view'])
            M = cam.matrix_world.copy()
            S.render(cam, stem + '_setup.png')
            S, _ = build(shot, a.samples, with_laptop=False)
            cam2 = S.camera('setup', Matrix(), 40.0, 36.0)
            cam2.matrix_world = M
            S.render(cam2, stem + '_photo.png')
    meta = dict(sections=[dict(key=k, title=t) for k, t in SECTIONS],
                shots=[dict(id=s['id'], sheet=s['sheet'], title=s['title'], text=s['text'],
                            tiles=s.get('tiles'), setup=s['id'] + '_setup.png', photo=s['id'] + '_photo.png')
                       for s in SHOTS])
    with open(os.path.join(a.out, 'shots.json'), 'w') as fh:
        json.dump(meta, fh, indent=1, ensure_ascii=False)
    print('measuring_shots: wrote', a.out)


if __name__ == '__main__':
    main()
