# -----------------------------------------------------------------------------
# Turntable animation of the Framework Laptop 13 Pro wearing both full covers (Blender, headless)
#
#   blender --background --factory-startup --python FullCover/render_turntable.py
#   blender --background --factory-startup --python FullCover/render_turntable.py -- \
#           --frames 96 --samples 16 --res 960x640
#   blender --background --factory-startup --python FullCover/render_turntable.py -- --frame 49
#
# Run fullcover_case.py first: this script renders the STLs it exported, put back in place with the
# frames in its report.json, on a stand-in laptop: the base's hull from base_reference.json and a lid of
# the sizes in ../HexaCover/framework13pro_case.py. The closed laptop stands tilted on a turntable, so
# one turn shows the top cover and, half a turn later, the bottom cover with its openings.
# Output: animation/turntable.mp4 (H.264) and animation/turntable.gif, both looping.
# -----------------------------------------------------------------------------
import bpy
import numpy as np
import math, os, sys, json, argparse, tempfile, shutil, importlib.util
from mathutils import Matrix

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)          # library import: the script's main() does not run
    return mod


fc = load('fullcover_case', os.path.join(HERE, 'fullcover_case.py'))
tt = load('hexacover_turntable', os.path.join(REPO, 'HexaCover', 'render_turntable.py'))
hc = fc.hc
TILT_DEG = 58.0          # tilt of the laptop from horizontal, about its long (X) axis
CAM_ELEV_DEG = 14.0      # camera elevation above the turntable centre
CAM_DIST = 0.90          # m, camera distance (the laptop is about 0.30 m wide)
CAM_LENS = 60.0          # mm
ALU = (0.62, 0.63, 0.65)
BEZEL = (0.03, 0.03, 0.035)


def parse_args():
    argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    ap = argparse.ArgumentParser(prog='render_turntable.py')
    ap.add_argument('--dir', default=HERE, help='folder holding stls/ and report.json from fullcover_case.py')
    ap.add_argument('--base', default=os.path.join(HERE, 'base_reference.json'))
    ap.add_argument('--out', default=os.path.join(HERE, 'animation'))
    ap.add_argument('--frames', type=int, default=96, help='frames per full turn (24 fps)')
    ap.add_argument('--samples', type=int, default=16)
    ap.add_argument('--res', default='960x640')
    ap.add_argument('--frame', type=int, default=None, help='render this single frame as a still and stop')
    return ap.parse_args(argv)


def material(name, rgb, rough):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*rgb, 1.0)
    b.inputs['Roughness'].default_value = rough
    return m


def cover_in_place(path, frame):
    """An exported cover (print frame) back in the case frame: p_case = R^T (p_print - offset)."""
    bpy.ops.wm.stl_import(filepath=path)
    ob = bpy.context.selected_objects[0]
    R = Matrix.Rotation(math.radians(frame['rotation_about_Y_deg']), 4, 'Y')
    ob.data.transform(R.transposed() @ Matrix.Translation([-c for c in frame['offset']]))
    return ob


def laptop_stand_in(H, Ht):
    """The closed laptop in the case frame: the base's hull, its rear end (the hull starts at z = 9.5)
    drawn out to the hinge edge, the lid's aluminium rim and the display bezel below it."""
    base = fc.hull_object(H, Ht, 'base')
    z0 = float(H[:, 2].min())
    Q = H[np.abs(H[:, 2] - z0) < 1e-3][:, :2]
    c = Q.mean(0)
    Q = Q[np.argsort(np.arctan2(Q[:, 1] - c[1], Q[:, 0] - c[0]))]
    rear = fc.prism_object('base_rear', Q, 0.0, z0 + 0.01, axis='z')
    for ob in (base, rear):
        ob.data.transform(fc.CAD_TO_CASE)
    lid = fc.prism_object('lid', fc.rrect(hc.LID_W / 2, hc.LID_D / 2, hc.LID_R), -hc.RIM_DEPTH_SIDE, 0.0)
    i = hc.BEZEL_INSET
    bezel = fc.prism_object('bezel', fc.rrect(hc.LID_W / 2 - i, hc.LID_D / 2 - i, hc.LID_R - i),
                            -fc.LID_TOP_Y + 0.02, -hc.RIM_DEPTH_SIDE)
    return [base, rear, lid], [bezel]


def build_scene(a):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    rep = json.load(open(os.path.join(a.dir, 'report.json')))
    ref = json.load(open(a.base))
    covers = [cover_in_place(os.path.join(a.dir, 'stls', name + '.stl'), rep['frames']['parts'][name])
              for name in ('FullCover_top', 'FullCover_bottom')]
    metal, black = laptop_stand_in(np.array(ref['hull_vertices'], float), np.array(ref['hull_triangles'], int))
    mats = {'petg': material('petg_matte', fc.FINISH_RGB, fc.FINISH_ROUGH), 'alu': material('alu', ALU, 0.35),
            'bezel': material('bezel', BEZEL, 0.5)}
    co = np.vstack([np.array([v.co[:] for v in ob.data.vertices]) for ob in covers])
    centre = (co.max(0) + co.min(0)) / 2
    tilt = bpy.data.objects.new('tilt', None)
    sc.collection.objects.link(tilt)
    tilt.rotation_euler = (math.radians(TILT_DEG), 0.0, 0.0)
    for obs, mat in ((covers, 'petg'), (metal, 'alu'), (black, 'bezel')):
        for ob in obs:
            me = ob.data
            me.transform(Matrix.Scale(0.001, 4) @ Matrix.Translation([-c for c in centre]))
            me.materials.clear()
            me.materials.append(mats[mat])
            for p in me.polygons:
                p.use_smooth = False
                p.material_index = 0
            ob.parent = tilt

    pivot = bpy.data.objects.new('turntable', None)
    sc.collection.objects.link(pivot)
    tilt.parent = pivot
    pivot.rotation_euler = (0.0, 0.0, 0.0)
    pivot.keyframe_insert('rotation_euler', index=2, frame=1)
    pivot.rotation_euler = (0.0, 0.0, 2 * math.pi)
    pivot.keyframe_insert('rotation_euler', index=2, frame=a.frames + 1)
    tt._linear_keys(pivot)
    sc.frame_start, sc.frame_end = 1, a.frames   # frame frames+1 equals frame 1: seamless loop

    cam_d = bpy.data.cameras.new('cam')
    cam_d.lens = CAM_LENS
    cam_d.clip_start, cam_d.clip_end = 0.01, 10.0
    cam = bpy.data.objects.new('cam', cam_d)
    sc.collection.objects.link(cam)
    e = math.radians(CAM_ELEV_DEG)
    cam.location = (0.0, -CAM_DIST * math.cos(e), CAM_DIST * math.sin(e))
    cam.rotation_euler = (math.pi / 2 - e, 0.0, 0.0)
    sc.camera = cam
    for name, energy, rot in (('key', 3.2, (40, 0, -30)), ('fill', 0.9, (65, 0, 140))):
        ld = bpy.data.lights.new(name, 'SUN')
        ld.energy = energy
        ld.angle = math.radians(8)
        lo = bpy.data.objects.new(name, ld)
        lo.rotation_euler = tuple(math.radians(x) for x in rot)
        sc.collection.objects.link(lo)
    w = bpy.data.worlds.new('world')
    w.use_nodes = True
    bg = w.node_tree.nodes['Background']
    bg.inputs['Color'].default_value = (0.86, 0.88, 0.91, 1.0)
    bg.inputs['Strength'].default_value = 0.55
    sc.world = w


def main():
    a = parse_args()
    for f in ('report.json', os.path.join('stls', 'FullCover_top.stl'), os.path.join('stls', 'FullCover_bottom.stl')):
        if not os.path.exists(os.path.join(a.dir, f)):
            raise SystemExit('%s not found: run fullcover_case.py first' % os.path.join(a.dir, f))
    res = tuple(int(x) for x in a.res.lower().split('x'))
    os.makedirs(a.out, exist_ok=True)
    build_scene(a)
    tt.setup_render(a.samples, res)
    sc = bpy.context.scene
    if a.frame is not None:
        sc.frame_set(a.frame)
        sc.render.filepath = os.path.join(a.out, 'turntable_frame_%03d.png' % a.frame)
        bpy.ops.render.render(write_still=True)
        print('wrote', sc.render.filepath)
        return
    tmp = tempfile.mkdtemp(prefix='turntable_')
    sc.render.filepath = os.path.join(tmp, 'f####')
    bpy.ops.render.render(animation=True)
    tt.encode(tmp, a.out, a.frames)
    shutil.rmtree(tmp, ignore_errors=True)


if __name__ == '__main__':
    main()
