# -----------------------------------------------------------------------------
# Turntable animation of the Framework Laptop 13 Pro lid shell (Blender, headless)
#
#   blender --background --factory-startup --python HexaCover/render_turntable.py
#   blender --background --factory-startup --python HexaCover/render_turntable.py -- \
#           --frames 96 --samples 16 --res 960x640 --stl HexaCover/stls/FW13Pro_shell_onepiece.stl
#   blender --background --factory-startup --python HexaCover/render_turntable.py -- \
#           --stl FullCover/stls/FullCover_onepiece.stl --out FullCover/animation --roughness 0.7
#
# Run the design's case script first: this script renders its exported one-piece STL.
# The shell stands tilted on a turntable, so one turn shows the outer face and, half a
# turn later, the inside with the skirt and the snap clips.
# Output: animation/turntable.mp4 (H.264) and animation/turntable.gif, both looping.
# -----------------------------------------------------------------------------
import bpy
import math, os, sys, argparse, tempfile, shutil, subprocess
from mathutils import Matrix

HERE = os.path.dirname(os.path.abspath(__file__))
TILT_DEG = 58.0          # tilt of the shell from horizontal, about its long (X) axis
CAM_ELEV_DEG = 14.0      # camera elevation above the turntable centre
CAM_DIST = 0.90          # m, camera distance (the shell is about 0.30 m wide)
CAM_LENS = 60.0          # mm; distance and lens keep the near end in frame when the shell is edge-on
PETG = (0.10, 0.33, 0.72)


def parse_args():
    argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    ap = argparse.ArgumentParser(prog='render_turntable.py')
    ap.add_argument('--stl', default=os.path.join(HERE, 'stls', 'FW13Pro_shell_onepiece.stl'))
    ap.add_argument('--out', default=os.path.join(HERE, 'animation'))
    ap.add_argument('--frames', type=int, default=96, help='frames per full turn (24 fps)')
    ap.add_argument('--samples', type=int, default=16)
    ap.add_argument('--res', default='960x640')
    ap.add_argument('--frame', type=int, default=None, help='render this single frame as a still and stop')
    ap.add_argument('--roughness', type=float, default=0.28, help='PETG surface roughness (0.28 smooth PEI, ~0.7 textured PEI)')
    ap.add_argument('--transmission', type=float, default=0.55, help='PETG translucency, 0 = opaque')
    return ap.parse_args(argv)


def build_scene(stl, frames, roughness=0.28, transmission=0.55):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    bpy.ops.wm.stl_import(filepath=stl)
    ob = bpy.context.selected_objects[0]
    me = ob.data
    # print orientation (outer face down at z = 0) -> outer face up, centred, metres
    me.transform(Matrix.Rotation(math.pi, 4, 'Y'))
    xs = [v.co for v in me.vertices]
    c = [(max(v[i] for v in xs) + min(v[i] for v in xs)) / 2 for i in range(3)]
    me.transform(Matrix.Scale(0.001, 4) @ Matrix.Translation((-c[0], -c[1], -c[2])))
    for p in me.polygons:
        p.use_smooth = False
    ob.rotation_euler = (math.radians(TILT_DEG), 0.0, 0.0)

    pivot = bpy.data.objects.new('turntable', None)
    sc.collection.objects.link(pivot)
    ob.parent = pivot
    pivot.rotation_euler = (0.0, 0.0, 0.0)
    pivot.keyframe_insert('rotation_euler', index=2, frame=1)
    pivot.rotation_euler = (0.0, 0.0, 2 * math.pi)
    pivot.keyframe_insert('rotation_euler', index=2, frame=frames + 1)
    _linear_keys(pivot)
    sc.frame_start, sc.frame_end = 1, frames   # frame frames+1 equals frame 1: seamless loop

    m = bpy.data.materials.new('petg_translucent')
    m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*PETG, 1.0)
    b.inputs['Roughness'].default_value = roughness
    b.inputs['IOR'].default_value = 1.57
    b.inputs['Transmission Weight'].default_value = transmission
    me.materials.clear()
    me.materials.append(m)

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
        lo.rotation_euler = tuple(math.radians(a) for a in rot)
        sc.collection.objects.link(lo)

    w = bpy.data.worlds.new('world')
    w.use_nodes = True
    bg = w.node_tree.nodes['Background']
    bg.inputs['Color'].default_value = (0.86, 0.88, 0.91, 1.0)
    bg.inputs['Strength'].default_value = 0.55
    sc.world = w


def _linear_keys(ob):
    """Constant-speed rotation: set every keyframe of the object to linear interpolation."""
    act = ob.animation_data.action
    curves = []
    if hasattr(act, 'fcurves'):
        curves = list(act.fcurves)
    else:  # layered actions (Blender 4.4+)
        for layer in act.layers:
            for strip in layer.strips:
                for bag in strip.channelbags:
                    curves += list(bag.fcurves)
    for fc in curves:
        for k in fc.keyframe_points:
            k.interpolation = 'LINEAR'


def setup_render(samples, res):
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'
    sc.cycles.device = 'CPU'
    sc.cycles.samples = samples
    sc.cycles.use_denoising = True
    sc.cycles.seed = 0
    sc.render.resolution_x, sc.render.resolution_y = res
    sc.render.resolution_percentage = 100
    sc.render.fps = 24
    sc.view_settings.view_transform = 'AgX'
    sc.render.image_settings.file_format = 'PNG'
    sc.render.image_settings.color_mode = 'RGB'


def encode(frames_dir, out, n):
    ff = shutil.which('ffmpeg')
    if ff is None:
        print('ffmpeg not found: frames left in', frames_dir)
        return
    src = os.path.join(frames_dir, 'f%04d.png')
    mp4 = os.path.join(out, 'turntable.mp4')
    gif = os.path.join(out, 'turntable.gif')
    subprocess.run([ff, '-y', '-loglevel', 'error', '-framerate', '24', '-i', src, '-c:v', 'libx264',
                    '-pix_fmt', 'yuv420p', '-crf', '20', '-movflags', '+faststart', mp4], check=True)
    vf = 'fps=16,scale=640:-1:flags=lanczos,split[a][b];[a]palettegen=max_colors=128[p];[b][p]paletteuse=dither=sierra2_4a'
    subprocess.run([ff, '-y', '-loglevel', 'error', '-framerate', '24', '-i', src, '-vf', vf, '-loop', '0', gif], check=True)
    for p in (mp4, gif):
        print('wrote %s (%.1f MB)' % (p, os.path.getsize(p) / 1e6))


def main():
    a = parse_args()
    if not os.path.exists(a.stl):
        raise SystemExit('%s not found: run the case script first' % a.stl)
    res = tuple(int(x) for x in a.res.lower().split('x'))
    os.makedirs(a.out, exist_ok=True)
    build_scene(a.stl, a.frames, a.roughness, a.transmission)
    setup_render(a.samples, res)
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
    encode(tmp, a.out, a.frames)
    shutil.rmtree(tmp, ignore_errors=True)


if __name__ == '__main__':
    main()
