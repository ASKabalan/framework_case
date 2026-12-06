"""
Framework Laptop 13 Pro: reference data for the bottom cover, measured on Framework's CAD.

    python3 FullCover/measure_base.py "Framework Laptop 13 Pro CAD.stp" [-o FullCover/base_reference.json]

Needs Python 3 with numpy, scipy, pillow and OCP (pip install cadquery-ocp). The STEP file comes from
https://github.com/FrameworkComputer/Framework-Laptop-13 (commit 9680262, CC BY 4.0). fullcover_case.py
reads only the JSON this script writes, so Blender never needs the STEP file.

Written to base_reference.json:
  hull      the convex hull of the base's outer skin (the bottom cover LFP30_LOG_D_AL and the top case
            SAKURA_LOG_UP_AL), cut at z = Z_CUT, without the foot bosses below the flat bottom: its vertices
            (rounded to 0.001 mm) and its triangles (vertex indices, counter-clockwise seen from outside)
  features  feet, card-release buttons, intake slots, card bays, screws and the openings in the side walls

Frame (CAD, mm): x = width (+x right; the audio jack is on the left), y = up (deck top y = 0),
z = depth (hinge edge 0, front edge +).
"""
import argparse, json, os, re, time
import numpy as np
from scipy.spatial import ConvexHull
from scipy import ndimage
from PIL import Image, ImageDraw
from OCP.STEPCAFControl import STEPCAFControl_Reader
from OCP.TDocStd import TDocStd_Document
from OCP.XCAFDoc import XCAFDoc_DocumentTool
from OCP.TDF import TDF_Label
from OCP.collections import Sequence_TDF_Label as TDF_LabelSequence
from OCP.TCollection import TCollection_ExtendedString
from OCP.TDataStd import TDataStd_Name
from OCP.IFSelect import IFSelect_RetDone
from OCP.BRepMesh import BRepMesh_IncrementalMesh
from OCP.TopExp import TopExp_Explorer
from OCP.TopAbs import TopAbs_FACE, TopAbs_REVERSED
from OCP.BRep import BRep_Tool
from OCP.TopLoc import TopLoc_Location
from OCP.TopoDS import TopoDS

PART_BOTTOM = 'LFP30_LOG_D_AL'                 # aluminium bottom cover
PART_TOP = 'SAKURA_LOG_UP_AL'                  # aluminium top case (keyboard deck)
PART_FOOT_REAR = 'LFP30_D_FOOT_RUB_R_R'
PART_FOOT_FRONT = 'LFP30_D_FOOT_RUB_F_R'
PART_BUTTON = 'LFP30_LOG_LOW_IO_LATCH_COVER'   # expansion-card release buttons
WANTED = (PART_BOTTOM, PART_TOP, PART_FOOT_REAR, PART_FOOT_FRONT, PART_BUTTON)
DEFLECTION = 0.02                              # mesh chord tolerance (mm)
Z_CUT = 9.5                                    # the hull keeps z >= Z_CUT (the cover starts behind the hinge)
FOOT_LEVELS = np.round(np.arange(-10.55, -12.551, -0.10), 2)   # plan sections of the feet


# ------------------------------------------------------------------ STEP reading
def read_parts(path):
    doc = TDocStd_Document(TCollection_ExtendedString('doc'))
    rd = STEPCAFControl_Reader()
    rd.SetNameMode(True)
    if rd.ReadFile(path) != IFSelect_RetDone:
        raise SystemExit('cannot read %s' % path)
    rd.Transfer(doc)
    st = XCAFDoc_DocumentTool.ShapeTool_s(doc.Main())

    def name_of(label):
        attr = TDataStd_Name()
        return attr.Get().ToExtString() if label.FindAttribute(TDataStd_Name.GetID_s(), attr) else '?'

    found = {k: [] for k in WANTED}

    def walk(label, loc):
        if st.IsReference_s(label):
            ref = TDF_Label()
            st.GetReferredShape_s(label, ref)
            walk(ref, loc.Multiplied(st.GetLocation_s(label)))
            return
        if st.IsAssembly_s(label):
            comps = TDF_LabelSequence()
            st.GetComponents_s(label, comps)
            for i in range(1, comps.Length() + 1):
                walk(comps.Value(i), loc)
            return
        nm = name_of(label)
        if nm in found:
            found[nm].append(mesh_shape(st.GetShape_s(label).Moved(loc)))

    roots = TDF_LabelSequence()
    st.GetFreeShapes(roots)
    for i in range(1, roots.Length() + 1):
        walk(roots.Value(i), TopLoc_Location())
    for k, v in found.items():
        if not v:
            raise SystemExit('part %s not found in %s' % (k, path))
    return found


def mesh_shape(shape):
    BRepMesh_IncrementalMesh(shape, DEFLECTION, False, 0.2, True)
    Vs, Fs, off = [], [], 0
    exp = TopExp_Explorer(shape, TopAbs_FACE)
    while exp.More():
        face = TopoDS.Face(exp.Current())
        loc = TopLoc_Location()
        tri = BRep_Tool.Triangulation_s(face, loc)
        if tri is not None:
            trsf = loc.Transformation()
            n = tri.NbNodes()
            V = np.array([[p.X(), p.Y(), p.Z()] for p in (tri.Node(k).Transformed(trsf) for k in range(1, n + 1))])
            T = np.array([[tri.Triangle(k).Value(j) for j in (1, 2, 3)] for k in range(1, tri.NbTriangles() + 1)]) - 1
            if face.Orientation() == TopAbs_REVERSED:
                T = T[:, [0, 2, 1]]
            Vs.append(V)
            Fs.append(T + off)
            off += n
        exp.Next()
    return np.vstack(Vs), np.vstack(Fs)


# ------------------------------------------------------------------ geometry helpers
def triangles(meshes):
    return np.concatenate([V[F] for V, F in meshes])


def normals(T):
    n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])
    return n / (np.linalg.norm(n, axis=1)[:, None] + 1e-15)


def plane_points(T, axis, c):
    """Points where the triangle edges cross the plane coordinate[axis] = c."""
    out = []
    for a, b in ((0, 1), (1, 2), (2, 0)):
        pa, pb = T[:, a], T[:, b]
        da, db = pa[:, axis] - c, pb[:, axis] - c
        m = (da * db < 0)
        t = da[m] / (da[m] - db[m])
        out.append(pa[m] + t[:, None] * (pb[m] - pa[m]))
    return np.vstack(out)


def raster_holes(T, u, v, box, res, min_area):
    """Rasterise triangles on the (u, v) plane; list the enclosed holes as bbox, centroid and area."""
    u0, v0, u1, v1 = box
    img = Image.new('L', (int(round((u1 - u0) / res)), int(round((v1 - v0) / res))), 0)
    dr = ImageDraw.Draw(img)
    for t in T:
        dr.polygon([((p[u] - u0) / res, (p[v] - v0) / res) for p in t], fill=255)
    A = ndimage.binary_closing(np.array(img) > 0, iterations=1)
    holes = ndimage.binary_fill_holes(A) & ~A
    lab, _ = ndimage.label(holes)
    out = []
    for k, sl in enumerate(ndimage.find_objects(lab), 1):
        mask = lab[sl] == k
        area = mask.sum() * res * res
        if area < min_area:
            continue
        rr, cc = np.nonzero(mask)
        out.append({'u': [u0 + sl[1].start * res, u0 + sl[1].stop * res],
                    'v': [v0 + sl[0].start * res, v0 + sl[0].stop * res],
                    'centre': [u0 + (sl[1].start + cc.mean() + 0.5) * res, v0 + (sl[0].start + rr.mean() + 0.5) * res],
                    'area': area})
    return out, A


def r3(x):
    return [round(float(a), 3) for a in x]


# ------------------------------------------------------------------ measurements
def measure(parts):
    bottom, top = parts[PART_BOTTOM], parts[PART_TOP][:1]
    Tb, Tt = triangles(bottom), triangles(top)
    nb = normals(Tb)
    # flat bottom: the most common height of the bottom cover's down-facing vertices
    down = Tb[nb[:, 1] < -0.99].reshape(-1, 3)[:, 1]
    vals, counts = np.unique(np.round(down, 3), return_counts=True)
    y_bottom = float(vals[counts.argmax()])

    # hull of the outer skin
    V = np.vstack([np.vstack([v for v, _ in bottom]), np.vstack([v for v, _ in top])])
    V = V[V[:, 2] >= Z_CUT]
    V = np.vstack([V, plane_points(np.vstack([Tb, Tt]), 2, Z_CUT)])
    V = V[V[:, 1] >= y_bottom - 0.01]           # foot bosses below the flat bottom are inside the feet
    P = np.round(V[ConvexHull(V).vertices], 3) + 0.0     # + 0.0 makes -0.0 into 0.0
    H = ConvexHull(P)                           # hull of the rounded points: drops the ones rounding left inside
    order = H.vertices[np.lexsort((P[H.vertices, 1], P[H.vertices, 0], P[H.vertices, 2]))]
    hull = P[order]
    index = np.full(len(P), -1)
    index[order] = np.arange(len(order))
    tri = index[H.simplices]
    a, b, c = hull[tri[:, 0]], hull[tri[:, 1]], hull[tri[:, 2]]
    flip = np.einsum('ij,ij->i', np.cross(b - a, c - a), H.equations[:, :3]) < 0
    tri[flip] = tri[flip][:, ::-1]              # counter-clockwise seen from outside
    tri = tri[np.lexsort((tri[:, 2], tri[:, 1], tri[:, 0]))]
    lo, hi = hull.min(0), hull.max(0)
    print('hull: %d of %d points, %d triangles, x %.3f..%.3f, y %.3f..%.3f, z %.3f..%.3f'
          % (len(hull), len(V), len(tri), lo[0], hi[0], lo[1], hi[1], lo[2], hi[2]))

    F = {'side_wall_x': float(max(-lo[0], hi[0])), 'bottom_y': y_bottom, 'deck_y': float(hi[1]),
         'front_z': float(hi[2]), 'hull_z_cut': Z_CUT}

    # feet: plan sections of the rubber at FOOT_LEVELS (x0, x1, z0, z1); every foot is a stadium
    feet = []
    for name, kind in ((PART_FOOT_REAR, 'rear'), (PART_FOOT_FRONT, 'front')):
        for Vf, Ff in parts[name]:
            T = Vf[Ff]
            levels = []
            for y in FOOT_LEVELS:
                if y <= Vf[:, 1].min() + 0.02:
                    break
                P = plane_points(T, 1, y - 1e-4)
                levels.append([float(y)] + r3([P[:, 0].min(), P[:, 0].max(), P[:, 2].min(), P[:, 2].max()]))
            feet.append({'kind': kind, 'y_lowest': round(float(Vf[:, 1].min()), 3), 'sections_y_x0_x1_z0_z1': levels})
    F['feet'] = sorted(feet, key=lambda f: (f['kind'], f['sections_y_x0_x1_z0_z1'][0][1]))

    # card-release buttons: part bounding boxes
    F['release_buttons'] = sorted(
        [{'x': r3([v[:, 0].min(), v[:, 0].max()]), 'z': r3([v[:, 2].min(), v[:, 2].max()]),
          'y_lowest': round(float(v[:, 1].min()), 3)} for v, _ in parts[PART_BUTTON]], key=lambda b: b['x'][0])

    # bottom skin (down-facing, below y = -9.8, so the screw counterbore floors stay out and the screw
    # holes show at their full diameter): intake slots, screws and the card bays
    skin = Tb[(nb[:, 1] < -0.5) & (Tb[:, :, 1].mean(1) < -9.8)]
    holes, A = raster_holes(skin, 0, 2, (-150.0, -2.0, 150.0, 232.0), 0.1, 0.5)
    slots = [h for h in holes if (h['u'][1] - h['u'][0]) < 1.2 and (h['v'][1] - h['v'][0]) > 10]
    F['intake_slots'] = {'count': len(slots), 'slot_size': r3([slots[0]['u'][1] - slots[0]['u'][0], slots[0]['v'][1] - slots[0]['v'][0]]),
                         'x': r3([min(h['u'][0] for h in slots), max(h['u'][1] for h in slots)]),
                         'z': r3([min(h['v'][0] for h in slots), max(h['v'][1] for h in slots)])}
    screws = [h for h in holes if 4.0 < h['u'][1] - h['u'][0] < 6.5 and 4.0 < h['v'][1] - h['v'][0] < 6.5]
    F['screws_under_cover'] = [{'x': round(h['centre'][0], 2), 'z': round(h['centre'][1], 2),
                                'hole_d': round(float(np.mean([h['u'][1] - h['u'][0], h['v'][1] - h['v'][0]])), 2)}
                               for h in sorted(screws, key=lambda h: (h['centre'][1], h['centre'][0]))]
    # card bays: z rows where the skin stops well short of the side wall
    rows = np.arange(A.shape[0]) * 0.1 - 2.0 + 0.05
    bays = []
    for side in (-1, 1):
        cols = np.arange(A.shape[1]) * 0.1 - 150.0 + 0.05
        reach = np.array([(cols[r] * side).max() if r.any() else np.nan for r in A])
        open_ = (reach < 140.0) & (rows > 20.0) & (rows < 120.0)
        lab, n = ndimage.label(open_)
        for k in range(1, n + 1):
            zz = rows[lab == k]
            if np.ptp(zz) < 20:
                continue
            bays.append({'side': 'right' if side > 0 else 'left', 'z': r3([zz.min() - 0.05, zz.max() + 0.05]),
                         'skin_edge_abs_x': round(float(np.nanmedian(reach[lab == k])), 2)})
    F['card_bays'] = bays

    # side walls: openings in the outward-facing wall faces, rasterised on the (z, y) plane
    side_open = {}
    for side, label in ((-1, 'left'), (1, 'right')):
        T = np.vstack([Tb, Tt])
        n = normals(T)
        wall = T[(n[:, 0] * side > 0.3) & (np.abs(T[:, :, 0]).min(1) > 147.5) & (T[:, :, 0].mean(1) * side > 0)]
        hs, _ = raster_holes(wall, 2, 1, (-1.0, -11.0, 231.0, 0.5), 0.05, 0.3)
        out = {}
        for h in hs:
            dz, dy = h['u'][1] - h['u'][0], h['v'][1] - h['v'][0]
            if h['area'] > 30:
                out['speaker'] = {'z': r3(h['u']), 'y': r3(h['v'])}
            elif h['area'] > 5:
                out['audio_jack'] = {'z': round(h['centre'][0], 2), 'y': round(h['centre'][1], 2), 'd': round(0.5 * (dz + dy), 2)}
            else:
                out['led'] = {'z': round(h['centre'][0], 2), 'y': round(h['centre'][1], 2), 'd': round(0.5 * (dz + dy), 2)}
        side_open[label] = out
    F['side_openings'] = side_open
    return hull, tri, F


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('step', help='Framework Laptop 13 Pro CAD.stp')
    ap.add_argument('-o', '--out', default=os.path.join(os.path.dirname(os.path.abspath(__file__)), 'base_reference.json'))
    a = ap.parse_args()
    t0 = time.time()
    parts = read_parts(a.step)
    print('read and meshed %s in %.0f s' % (', '.join('%s x%d' % (k, len(v)) for k, v in parts.items()), time.time() - t0))
    hull, tri, F = measure(parts)
    doc = {'source': {'file': os.path.basename(a.step), 'repository': 'https://github.com/FrameworkComputer/Framework-Laptop-13',
                      'commit': '9680262', 'licence': 'CC BY 4.0, Framework Laptop 13 (c) Framework Computer Inc.',
                      'parts': {'hull': [PART_BOTTOM, PART_TOP], 'feet': [PART_FOOT_REAR, PART_FOOT_FRONT], 'buttons': PART_BUTTON},
                      'mesh_deflection_mm': DEFLECTION},
           'frame': 'CAD frame, mm: x width (+ right, audio jack on the left), y up (deck top 0), z depth (hinge 0, front +)',
           'features': F,
           'hull_vertices': hull.tolist(), 'hull_triangles': tri.tolist()}
    head = json.dumps({k: v for k, v in doc.items() if not k.startswith('hull_')}, indent=1)
    head = re.sub(r'\[\s+([^\[\]{}]*?)\s+\]', lambda m: '[' + ' '.join(m.group(1).split()) + ']', head)
    T = doc['hull_triangles']
    with open(a.out, 'w') as f:                 # one hull vertex per line, eight triangles per line
        f.write(head[:-2] + ',\n "hull_vertices": [\n' + ',\n'.join('  ' + json.dumps(v) for v in doc['hull_vertices'])
                + '\n ],\n "hull_triangles": [\n'
                + ',\n'.join('  ' + ', '.join(json.dumps(t) for t in T[i:i + 8]) for i in range(0, len(T), 8))
                + '\n ]\n}\n')
    print(json.dumps(F, indent=1))
    print('wrote %s (%.0f kB) in %.0f s' % (a.out, os.path.getsize(a.out) / 1024, time.time() - t0))


if __name__ == '__main__':
    main()
