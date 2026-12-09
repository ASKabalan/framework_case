"""
ASUS Vivobook S 15 OLED (S5506WA): measurements from the user's phone photos.

    python3 VivobookS15/read_photos.py --photos DIR [--points VivobookS15/photo_points.json]
                                       [--out VivobookS15/measurements.json]

The photos stay with their owner. DIR holds them under the shot names of MEASURING.md (P01.jpg ...),
and the repository keeps only the approximate pixel positions picked on them (photo_points.json)
and the numbers measured from them (measurements.json).

Camera: Pixel 7 Pro, 4032 x 2268 px (16:9 crop of the 4:3 frame), pinhole model with the principal
point at the image centre. The main camera (6.81 mm, 24 mm equivalent on the 4:3 frame) gives
f = 24 / 43.27 * 5040 = 2795 px. Digital zoom multiplies f. The ultra-wide camera is used only through
homographies of the card in its own plane.

Method:
  - every edge is located to sub-pixel accuracy on intensity profiles across an approximate segment
    (Gaussian derivative, parabola through the peak), and fitted robustly
  - the card (ISO ID-1, 85.60 x 53.98 x 0.76 mm) gives the homography of its plane, and with the
    intrinsics, the pose of the phone
  - image points off the card's plane are back-projected to the plane at their height
Frame of measurements.json: x across (+ right, seen from above with the front towards the viewer),
y up from the base's underside, z forwards from the base's rearmost point.
"""
import argparse, json, math, os, sys
import numpy as np
from scipy import ndimage, optimize
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
CARD_W, CARD_H, CARD_T, CARD_R = 85.60, 53.98, 0.76, 3.18      # ISO/IEC 7810 ID-1
IMG_W, IMG_H = 4032, 2268
F_MAIN = 24.0 / math.hypot(36.0, 24.0) * math.hypot(4032.0, 3024.0)


# ------------------------------------------------------------------------------------------------ images

_CACHE = {}


def load(path):
    """RGB float32 image in [0, 1], cached."""
    if path not in _CACHE:
        _CACHE[path] = np.asarray(Image.open(path).convert('RGB'), np.float32) / 255.0
    return _CACHE[path]


def plane(I, mode='gray'):
    """One intensity plane of an RGB image: 'gray', 'r', 'g', 'b', or a weight triple."""
    if isinstance(mode, str):
        if mode == 'gray':
            w = (0.299, 0.587, 0.114)
        else:
            w = {'r': (1, 0, 0), 'g': (0, 1, 0), 'b': (0, 0, 1)}[mode]
    else:
        w = mode
    return I[..., 0] * w[0] + I[..., 1] * w[1] + I[..., 2] * w[2]


def sample(P, x, y):
    return ndimage.map_coordinates(P, [np.asarray(y, float).ravel(), np.asarray(x, float).ravel()],
                                   order=1, mode='nearest').reshape(np.shape(x))


# ------------------------------------------------------------------------------------------------ edges

def edge_points(P, p0, p1, step=2.0, half=10.0, polarity=0, sigma=1.2, dt=0.25, min_grad=0.004,
                trim=0.0, pick='max', frac=0.4):
    """Sub-pixel edge points across the segment p0 -> p1.

    Profiles run along the normal n = (-dy, dx)/|d|, from -half to +half px. polarity +1 keeps
    edges whose intensity increases along n, -1 decreasing, 0 either. pick 'max' takes the strongest
    edge, 'first' the first local maximum along n above frac of the strongest. Returns (N, 3):
    x, y, |grad|. trim (0..0.5) drops that fraction of the segment at both ends.
    """
    p0, p1 = np.asarray(p0, float), np.asarray(p1, float)
    d = p1 - p0
    L = np.hypot(*d)
    u = d / L
    n = np.array([-u[1], u[0]])
    ts = np.arange(trim * L, (1 - trim) * L + 1e-9, step)
    ss = np.arange(-half, half + 1e-9, dt)
    X = p0[0] + ts[:, None] * u[0] + ss[None, :] * n[0]
    Y = p0[1] + ts[:, None] * u[1] + ss[None, :] * n[1]
    prof = sample(P, X, Y)
    g = ndimage.gaussian_filter1d(prof, sigma / dt, axis=1, order=1) / dt
    out = []
    for i in range(len(ts)):
        gi = g[i] if polarity >= 0 else -g[i]
        if polarity == 0:
            gi = np.abs(g[i])
        k = int(np.argmax(gi[2:-2])) + 2
        if gi[k] < min_grad:
            continue
        if pick == 'first':
            thr = frac * gi[k]
            for j in range(2, len(gi) - 2):
                if gi[j] >= thr and gi[j] >= gi[j - 1] and gi[j] >= gi[j + 1]:
                    k = j
                    break
        a, b, c = gi[k - 1], gi[k], gi[k + 1]
        den = a - 2 * b + c
        off = 0.5 * (a - c) / den if den < 0 else 0.0
        s = ss[k] + off * dt
        out.append((p0[0] + ts[i] * u[0] + s * n[0], p0[1] + ts[i] * u[1] + s * n[1], gi[k]))
    return np.array(out).reshape(-1, 3)


def fit_line(P, k=3.0, iters=8, min_keep=0.3, tol=0.6, seed=0):
    """Robust total-least-squares line through points P (N, 2+): RANSAC start (inliers within tol px),
    then iterated rejection beyond k MAD. Returns dict with point c, unit direction u, unit normal n,
    rms, inlier mask and the homogeneous line l (l . [x, y, 1] = 0)."""
    Q = np.asarray(P, float)[:, :2]
    rng = np.random.default_rng(seed)
    best = None
    for _ in range(300):
        i, j = rng.choice(len(Q), 2, replace=False)
        d = Q[j] - Q[i]
        if np.hypot(*d) < 1e-6:
            continue
        nn = np.array([-d[1], d[0]]) / np.hypot(*d)
        inl = np.abs((Q - Q[i]) @ nn) < tol
        if best is None or inl.sum() > best.sum():
            best = inl
    keep = best if best is not None and best.sum() >= 2 else np.ones(len(Q), bool)
    for _ in range(iters):
        c = Q[keep].mean(0)
        _, _, Vt = np.linalg.svd(Q[keep] - c)
        u, n = Vt[0], Vt[1]
        r = (Q - c) @ n
        mad = np.median(np.abs(r[keep] - np.median(r[keep]))) * 1.4826 + 1e-6
        new = np.abs(r) < max(k * mad, 0.15)
        if new.sum() < min_keep * len(Q):
            break
        if np.array_equal(new, keep):
            break
        keep = new
    c = Q[keep].mean(0)
    _, _, Vt = np.linalg.svd(Q[keep] - c)
    u, n = Vt[0], Vt[1]
    r = (Q - c) @ n
    return {'c': c, 'u': u, 'n': n, 'rms': float(np.sqrt(np.mean(r[keep] ** 2))), 'keep': keep,
            'l': np.array([n[0], n[1], -n @ c]), 'resid': r}


def intersect(l1, l2):
    p = np.cross(l1, l2)
    return p[:2] / p[2]


# ------------------------------------------------------------------------------------------------ geometry

def homography(src, dst):
    """DLT with Hartley normalisation: dst ~ H src, both (N, 2)."""
    src, dst = np.asarray(src, float), np.asarray(dst, float)

    def norm(P):
        c = P.mean(0)
        s = math.sqrt(2) / np.mean(np.hypot(*(P - c).T))
        return np.array([[s, 0, -s * c[0]], [0, s, -s * c[1]], [0, 0, 1]])
    Ts, Td = norm(src), norm(dst)
    S = (Ts @ np.c_[src, np.ones(len(src))].T).T
    D = (Td @ np.c_[dst, np.ones(len(dst))].T).T
    A = []
    for (x, y, w), (u, v, z) in zip(S, D):
        A.append([0, 0, 0, -z * x, -z * y, -z * w, v * x, v * y, v * w])
        A.append([z * x, z * y, z * w, 0, 0, 0, -u * x, -u * y, -u * w])
    _, _, Vt = np.linalg.svd(np.array(A))
    H = Vt[-1].reshape(3, 3)
    H = np.linalg.inv(Td) @ H @ Ts
    return H / H[2, 2]


def apply_h(H, P):
    P = np.asarray(P, float)
    Q = (H @ np.c_[P, np.ones(len(P))].T).T
    return Q[:, :2] / Q[:, 2:3]


def K_matrix(f, cx=IMG_W / 2 - 0.5, cy=IMG_H / 2 - 0.5):
    return np.array([[f, 0, cx], [0, f, cy], [0, 0, 1.0]])


def K_for(I, zoom=1.0):
    """Intrinsics of the main camera for image I (landscape or portrait), with the digital zoom of
    the shot: f = zoom * F_MAIN, principal point at the image centre."""
    h, w = I.shape[:2]
    return K_matrix(F_MAIN * zoom, w / 2 - 0.5, h / 2 - 0.5)


def rodrigues(w):
    th = np.linalg.norm(w)
    if th < 1e-12:
        return np.eye(3)
    k = w / th
    Kx = np.array([[0, -k[2], k[1]], [k[2], 0, -k[0]], [-k[1], k[0], 0]])
    return np.eye(3) + math.sin(th) * Kx + (1 - math.cos(th)) * Kx @ Kx


def rot_to_vec(R):
    th = math.acos(max(-1.0, min(1.0, (np.trace(R) - 1) / 2)))
    if th < 1e-12:
        return np.zeros(3)
    w = np.array([R[2, 1] - R[1, 2], R[0, 2] - R[2, 0], R[1, 0] - R[0, 1]]) / (2 * math.sin(th))
    return w * th


def project(K, R, t, X):
    Xc = (R @ np.asarray(X, float).T).T + t
    x = (K @ Xc.T).T
    return x[:, :2] / x[:, 2:3]


def pose_from_h(H, K):
    """Pose (R, t) of the plane z = 0 (plane coordinates in mm) from its homography, camera in front."""
    A = np.linalg.inv(K) @ H
    lam = 2.0 / (np.linalg.norm(A[:, 0]) + np.linalg.norm(A[:, 1]))
    if (A[:, 2] * lam)[2] < 0:
        lam = -lam
    r1, r2, t = A[:, 0] * lam, A[:, 1] * lam, A[:, 2] * lam
    U, _, Vt = np.linalg.svd(np.c_[r1, r2, np.cross(r1, r2)])
    R = U @ Vt
    if np.linalg.det(R) < 0:
        R = U @ np.diag([1, 1, -1]) @ Vt
    return R, t


def refine_pose(K, R, t, X, x, fix_f=True):
    """Least-squares pose (and optionally f) from 3D points X (N, 3) and pixels x (N, 2)."""
    w0 = rot_to_vec(R)

    def unpack(p):
        Kp = K.copy()
        if not fix_f:
            Kp[0, 0] = Kp[1, 1] = p[6]
        return rodrigues(p[:3]), p[3:6], Kp

    def res(p):
        Rr, tt, Kp = unpack(p)
        return (project(Kp, Rr, tt, X) - x).ravel()
    p0 = np.r_[w0, t] if fix_f else np.r_[w0, t, K[0, 0]]
    sol = optimize.least_squares(res, p0, x_scale='jac')
    Rr, tt, Kp = unpack(sol.x)
    return Rr, tt, Kp, float(np.sqrt(np.mean(sol.fun ** 2)))


def ray_to_plane(K, R, t, x, n, d):
    """Intersect the rays of pixels x (N, 2) with the plane n . X = d (plane frame of the pose)."""
    C = -R.T @ t
    rays = (R.T @ np.linalg.inv(K) @ np.c_[x, np.ones(len(x))].T).T
    s = (d - C @ n) / (rays @ n)
    return C + s[:, None] * rays


# ------------------------------------------------------------------------------------------------ card

def arc_points(P, centre, r, a0, a1, step_deg=2.0, half=8.0, polarity=0, sigma=1.2, dt=0.25,
               min_grad=0.004):
    """Sub-pixel edge points on radial profiles from centre, at radius r +- half, angles a0..a1 (deg,
    image frame: 0 = +x, 90 = +y). polarity +1 keeps edges brighter outwards."""
    out = []
    for a in np.arange(a0, a1 + 1e-9, step_deg):
        u = np.array([math.cos(math.radians(a)), math.sin(math.radians(a))])
        p0 = np.asarray(centre, float) + u * (r - half)
        p1 = np.asarray(centre, float) + u * (r + half)
        ss = np.arange(0.0, 2 * half + 1e-9, dt)
        X, Y = p0[0] + ss * u[0], p0[1] + ss * u[1]
        prof = sample(P, X[None, :], Y[None, :])[0]
        g = ndimage.gaussian_filter1d(prof, sigma / dt, order=1) / dt
        gi = np.abs(g) if polarity == 0 else g * polarity
        k = int(np.argmax(gi[2:-2])) + 2
        if gi[k] < min_grad:
            continue
        a_, b_, c_ = gi[k - 1], gi[k], gi[k + 1]
        den = a_ - 2 * b_ + c_
        off = 0.5 * (a_ - c_) / den if den < 0 else 0.0
        s = ss[k] + off * dt
        out.append((p0[0] + s * u[0], p0[1] + s * u[1], gi[k]))
    return np.array(out).reshape(-1, 3)


def fit_circle(P):
    """Algebraic (Kasa) circle fit refined by geometric least squares: centre (2,), radius, rms."""
    Q = np.asarray(P, float)[:, :2]
    A = np.c_[2 * Q, np.ones(len(Q))]
    b = (Q ** 2).sum(1)
    sol = np.linalg.lstsq(A, b, rcond=None)[0]
    c0, r0 = sol[:2], math.sqrt(max(sol[2] + sol[:2] @ sol[:2], 1e-9))

    def res(p):
        return np.hypot(*(Q - p[:2]).T) - p[2]
    s = optimize.least_squares(res, np.r_[c0, r0], loss='soft_l1', f_scale=0.5)
    return s.x[:2], float(s.x[2]), float(np.sqrt(np.mean(res(s.x) ** 2)))


def card_lines(P, corners, polarity=-1, half=10.0, trim=0.12, step=1.5, sigma=1.2):
    """Fit the four straight edges of a card from its approximate corners (clockwise in the image,
    the card darker than its surroundings when polarity is -1: intensity drops going inwards).
    polarity may also be a list of four, one per edge (corner i -> i+1), for an edge where the card's
    thickness shows as a band, and half a list of four half-widths.
    Returns the four lines and the four sharp corners (line intersections), in the order given."""
    C = np.asarray(corners, float)
    centre = C.mean(0)
    pols = list(polarity) if np.ndim(polarity) else [polarity] * 4
    halves = list(half) if np.ndim(half) else [half] * 4
    lines, fits = [], []
    for i in range(4):
        a, b = C[i], C[(i + 1) % 4]
        d = b - a
        n = np.array([-d[1], d[0]])
        # profiles run along n, from outside to inside when n points into the card
        inward = (centre - (a + b) / 2) @ n > 0
        pol = pols[i] if inward else -pols[i]
        pts = edge_points(P, a, b, step=step, half=halves[i], polarity=pol, sigma=sigma, trim=trim)
        f = fit_line(pts)
        fits.append((pts, f))
        lines.append(f['l'])
    corners_fit = np.array([intersect(lines[(i - 1) % 4], lines[i]) for i in range(4)])
    return corners_fit, fits


def solve_card(P, corners_px, K, polarity=-1, half=10.0, trim=0.12):
    """Card pose from approximate image corners in clockwise image order, with the card's long side
    first (corner 0 -> 1 along the 85.60 mm edge). Returns a dict with H (card mm -> px), R, t, the
    refined corners, the reprojection rms and the per-edge line rms."""
    cf, fits = card_lines(P, corners_px, polarity=polarity, half=half, trim=trim)
    Lx = np.hypot(*(cf[1] - cf[0])) + np.hypot(*(cf[2] - cf[3]))
    Ly = np.hypot(*(cf[2] - cf[1])) + np.hypot(*(cf[3] - cf[0]))
    M = np.array([[0, 0], [CARD_W, 0], [CARD_W, CARD_H], [0, CARD_H]], float)
    if Ly > Lx:
        raise ValueError('corner 0 -> 1 must run along the long edge of the card')
    H = homography(M, cf)
    R, t = pose_from_h(H, K)
    X = np.c_[M, np.zeros(4)]
    R, t, _, rms = refine_pose(K, R, t, X, cf)
    return {'H': H, 'R': R, 't': t, 'corners': cf, 'rms': rms, 'fits': fits,
            'line_rms': [f['rms'] for _, f in fits], 'n_pts': [len(p) for p, _ in fits]}


# ------------------------------------------------------------------------------------------------ top views

SIDE_LINES = {  # 3D line of each side of a W x D rectangle at height z: point(W, D, z), direction
    'left': (lambda W, D, z: np.array([-W / 2, 0.0, z]), np.array([0.0, 1.0, 0.0])),
    'right': (lambda W, D, z: np.array([W / 2, 0.0, z]), np.array([0.0, 1.0, 0.0])),
    'rear': (lambda W, D, z: np.array([0.0, -D / 2, z]), np.array([1.0, 0.0, 0.0])),
    'front': (lambda W, D, z: np.array([0.0, D / 2, z]), np.array([1.0, 0.0, 0.0])),
}


def image_line(K, R, t, A, u):
    a, b = project(K, R, t, np.array([A, A + 100.0 * u]))
    l = np.cross(np.r_[a, 1.0], np.r_[b, 1.0])
    return l / np.hypot(l[0], l[1])


def fit_rect_view(K, card, sides, h_sil, card_weight=5.0, free_f=False, free_delta=False):
    """Pose of a laptop's top surface and the size of its outline in one top view.

    Plane frame: origin at the outline's centre, x from the left side to the right side, y from the
    rear to the front, z away from the camera, z = 0 on the surface under the card. The card's top face
    lies at z = -CARD_T, and each side's silhouette at z = h_sil[side] (mm below the surface).
    card: result of solve_card. sides: dict side -> (N, 2) edge pixels. Returns W, D, the pose, the
    card's place, and the rms of each side (px)."""
    R0, t0 = card['R'], card['t']
    C0 = -R0.T @ t0
    if C0[2] > 0:
        raise ValueError('camera expected on the -z side of the card frame')
    # initial rectangle: back-project each side to its height in the card frame
    L = {}
    for s, px in sides.items():
        X = ray_to_plane(K, R0, t0, px, np.array([0, 0, 1.0]), CARD_T + h_sil[s])
        L[s] = fit_line(X[:, :2])
    def mid(a, b):
        return (L[a]['c'] + L[b]['c']) / 2
    ex = L['right']['c'] - L['left']['c']
    ex -= (ex @ L['left']['u']) * L['left']['u']
    ex /= np.linalg.norm(ex)
    ey = np.array([-ex[1], ex[0]])
    if (L['front']['c'] - L['rear']['c']) @ ey < 0:
        ey = -ey
    o = np.r_[(mid('left', 'right') + mid('rear', 'front')) / 2]
    W0 = abs((L['right']['c'] - L['left']['c']) @ ex)
    D0 = abs((L['front']['c'] - L['rear']['c']) @ ey)
    B = np.c_[np.r_[ex, 0], np.r_[ey, 0], np.cross(np.r_[ex, 0], np.r_[ey, 0])]
    if B[2, 2] < 0:
        raise ValueError('rear/front and left/right sides make a left-handed frame')
    o3 = np.r_[o, CARD_T]
    R1, t1 = R0 @ B, R0 @ o3 + t0
    Mc = np.array([[0, 0, 0], [CARD_W, 0, 0], [CARD_W, CARD_H, 0], [0, CARD_H, 0]], float)
    Mp = (B.T @ (Mc - o3).T).T                   # card corners in the plane frame
    phi0 = math.atan2(Mp[1, 1] - Mp[0, 1], Mp[1, 0] - Mp[0, 0])
    names = list(sides)

    def unpack(p):
        Kp = K.copy()
        i = 11
        if free_f:
            Kp[0, 0] = Kp[1, 1] = p[i]
            i += 1
        delta = p[i] if free_delta else 0.0
        return rodrigues(p[:3]), p[3:6], p[6:8], p[8], p[9], p[10], Kp, delta

    def card_pts(c, phi, delta):
        Rz = np.array([[math.cos(phi), -math.sin(phi)], [math.sin(phi), math.cos(phi)]])
        M2 = Mc[:, :2] + np.array([[-1, -1], [1, -1], [1, 1], [-1, 1]]) * delta
        P2 = (Rz @ M2.T).T + c
        return np.c_[P2, np.full(4, -CARD_T)]

    def res(p):
        Rr, tt, c, phi, W, D, Kp, delta = unpack(p)
        out = [card_weight * (project(Kp, Rr, tt, card_pts(c, phi, delta)) - card['corners']).ravel()]
        for s in names:
            A, u = SIDE_LINES[s][0](W, D, h_sil[s]), SIDE_LINES[s][1]
            l = image_line(Kp, Rr, tt, A, u)
            out.append((np.c_[sides[s], np.ones(len(sides[s]))] @ l))
        return np.concatenate(out)
    p0 = np.r_[rot_to_vec(R1), t1, Mp[0, :2], phi0, W0, D0]
    if free_f:
        p0 = np.r_[p0, K[0, 0]]
    if free_delta:
        p0 = np.r_[p0, 0.0]
    sol = optimize.least_squares(res, p0, loss='soft_l1', f_scale=1.0, x_scale='jac')
    Rr, tt, c, phi, W, D, Kp, delta = unpack(sol.x)
    r = res(sol.x)
    out = {'W': W, 'D': D, 'R': Rr, 't': tt, 'K': Kp, 'card_c': c, 'card_phi': phi, 'cost': sol.cost,
           'card_delta': delta}
    i = 8
    out['card_rms'] = float(np.sqrt(np.mean((r[:8] / card_weight) ** 2)))
    for s in names:
        n = len(sides[s])
        out['rms_' + s] = float(np.sqrt(np.mean(r[i:i + n] ** 2)))
        i += n
    # covariance from the Jacobian (pixel noise from the residuals)
    J = sol.jac
    dof = max(1, len(r) - len(sol.x))
    s2 = float(np.sum(np.minimum(r ** 2, 9.0)) / dof)
    try:
        cov = np.linalg.inv(J.T @ J) * s2
        out['sd_W'], out['sd_D'] = float(math.sqrt(cov[9, 9])), float(math.sqrt(cov[10, 10]))
    except np.linalg.LinAlgError:
        out['sd_W'] = out['sd_D'] = float('nan')
    tilt = math.degrees(math.acos(abs(Rr[2, 2])))
    out['tilt_deg'] = tilt
    out['camera'] = -Rr.T @ tt
    return out


# ------------------------------------------------------------------------------------------------ box views

BOX_SIDES = {  # sides of the lid's top rectangle at y = 0: point(W, D), direction. Frame: x right, y up, z front
    'left': (lambda W, D: np.array([-W / 2, 0.0, 0.0]), np.array([0.0, 0.0, 1.0])),
    'right': (lambda W, D: np.array([W / 2, 0.0, 0.0]), np.array([0.0, 0.0, 1.0])),
    'rear': (lambda W, D: np.array([0.0, 0.0, -D / 2]), np.array([1.0, 0.0, 0.0])),
    'front': (lambda W, D: np.array([0.0, 0.0, D / 2]), np.array([1.0, 0.0, 0.0])),
}
FACE_OUT = {'left': np.array([-1.0, 0, 0]), 'right': np.array([1.0, 0, 0]),
            'rear': np.array([0, 0, -1.0]), 'front': np.array([0, 0, 1.0])}


def fit_box_view(K, rect, W, D, face=None, face_lines=None, face_dx=0.0, sides_h=None, R0=None, t0=None,
                 insets=None):
    """Camera pose from the lid's top rectangle (W x D at y = 0, centred), and the heights of horizontal
    lines on one side face.

    Frame: x across (+ right), y up (y = 0 on the lid's top surface), z forwards (+ front).
    rect: dict side -> (N, 2) image points on that side of the top rectangle (three or four sides).
    sides_h: optional dict side -> height (mm, negative below the top) of each rectangle side's line.
    insets: optional dict side -> inset (mm) of each side's line from the W x D outline.
    face: 'left', 'right', 'rear' or 'front'. face_lines: dict name -> (N, 2) image points on a horizontal
    line of that face, which lies face_dx mm outside the rectangle's side. The fit returns the height of each line.
    Returns R, t, the heights (mm, negative below the top), the rms of every line (px), and their sd."""
    face_lines = face_lines or {}
    sides_h = sides_h or {}
    insets = insets or {}
    names = list(rect)

    def side_line(s):
        A, u = BOX_SIDES[s][0](W, D), BOX_SIDES[s][1]
        return A - FACE_OUT[s] * insets.get(s, 0.0) + np.array([0.0, sides_h.get(s, 0.0), 0.0]), u
    fnames = list(face_lines)
    if R0 is None:
        L = {s: fit_line(p)['l'] for s, p in rect.items()}
        if len(L) < 4:
            raise ValueError('initial pose needs all four sides')
        il, ir = insets.get('left', 0.0), insets.get('right', 0.0)
        ib, i_f = insets.get('rear', 0.0), insets.get('front', 0.0)
        c = {('left', 'rear'): (-W / 2 + il, -D / 2 + ib), ('right', 'rear'): (W / 2 - ir, -D / 2 + ib),
             ('right', 'front'): (W / 2 - ir, D / 2 - i_f), ('left', 'front'): (-W / 2 + il, D / 2 - i_f)}
        src = np.array(list(c.values()), float)
        dst = np.array([intersect(L[a], L[b]) for a, b in c])
        H = homography(src, dst)                 # plane coords (X, Y) = (x, z), Z = -y
        Rp, tp = pose_from_h(H, K)
        M = np.array([[1.0, 0, 0], [0, 0, 1.0], [0, -1.0, 0]])
        R0, t0 = Rp @ M, tp
        X = np.array([[x, 0.0, z] for x, z in src])
        R0, t0, _, _ = refine_pose(K, R0, t0, X, dst)
        C = -R0.T @ t0
        if C[1] < 0:
            raise ValueError('camera below the top rectangle: check the sides')
    out_dir = FACE_OUT.get(face, np.zeros(3))
    up = np.array([0.0, 1.0, 0.0])

    def face_line(h):
        A, u = BOX_SIDES[face][0](W, D), BOX_SIDES[face][1]
        return A + out_dir * face_dx + up * h, u

    def res(p):
        Rr, tt = rodrigues(p[:3]), p[3:6]
        out = []
        for s in names:
            A, u = side_line(s)
            l = image_line(K, Rr, tt, A, u)
            out.append(np.c_[rect[s], np.ones(len(rect[s]))] @ l)
        for i, f in enumerate(fnames):
            A, u = face_line(p[6 + i])
            l = image_line(K, Rr, tt, A, u)
            out.append(np.c_[face_lines[f], np.ones(len(face_lines[f]))] @ l)
        return np.concatenate(out)
    # initial heights: back-project each face line's points to the face plane
    h0 = []
    for f in fnames:
        A, u = face_line(0.0)
        n = out_dir
        X = ray_to_plane(K, R0, t0, face_lines[f], n, n @ A)
        h0.append(float(np.median(X[:, 1])))
    p0 = np.r_[rot_to_vec(R0), t0, h0]
    sol = optimize.least_squares(res, p0, loss='soft_l1', f_scale=1.0, x_scale='jac')
    r = res(sol.x)
    Rr, tt = rodrigues(sol.x[:3]), sol.x[3:6]
    out = {'R': Rr, 't': tt, 'camera': -Rr.T @ tt, 'heights': dict(zip(fnames, sol.x[6:]))}
    i = 0
    for s in names + fnames:
        n = len(rect[s]) if s in rect else len(face_lines[s])
        out['rms_' + s] = float(np.sqrt(np.mean(r[i:i + n] ** 2)))
        i += n
    J = sol.jac
    dof = max(1, len(r) - len(sol.x))
    s2 = float(np.sum(np.minimum(r ** 2, 9.0)) / dof)
    try:
        cov = np.linalg.inv(J.T @ J) * s2
        out['sd_heights'] = dict(zip(fnames, np.sqrt(np.diag(cov)[6:])))
    except np.linalg.LinAlgError:
        out['sd_heights'] = {f: float('nan') for f in fnames}
    C = out['camera']
    out['elevation_deg'] = math.degrees(math.atan2(C[1], math.hypot(C[0], C[2])))
    return out


def face_points(K, R, t, px, face, W, D, dx=0.0):
    """Back-project pixels px (N, 2) onto a side face of the W x D box (dx mm outside the outline), in the
    frame of fit_box_view. Returns (N, 2): position along the face (z for 'left'/'right', x for 'rear'/
    'front') and height y (mm, negative below the lid's top)."""
    A = BOX_SIDES[face][0](W, D) + FACE_OUT[face] * dx
    n = FACE_OUT[face]
    X = ray_to_plane(K, R, t, np.asarray(px, float), n, n @ A)
    along = X[:, 2] if face in ('left', 'right') else X[:, 0]
    return np.c_[along, X[:, 1]]


# ------------------------------------------------------------------------------------------------ corners

def corner_template(c, u1, u2, r, step=2.0, L1=None, L2=None):
    """Points and outward normals along a rounded corner in the image: sharp corner c, edge directions
    u1 and u2 pointing away from the corner along the two sides, radius r (px), straight lengths L1, L2."""
    c, u1, u2 = np.asarray(c, float), np.asarray(u1, float), np.asarray(u2, float)
    u1, u2 = u1 / np.linalg.norm(u1), u2 / np.linalg.norm(u2)
    L1 = L1 if L1 is not None else 3 * r
    L2 = L2 if L2 is not None else 3 * r
    pts, nrm = [], []
    for s in np.arange(L1, r, -step):                       # side 1, towards the corner
        pts.append(c + u1 * s); nrm.append(-u2)
    centre = c + (u1 + u2) * r
    a1 = math.atan2(-u2[1], -u2[0])
    a2 = math.atan2(-u1[1], -u1[0])
    da = (a2 - a1 + math.pi) % (2 * math.pi) - math.pi
    n_arc = max(3, int(abs(da) * r / step))
    for k in range(n_arc + 1):
        a = a1 + da * k / n_arc
        v = np.array([math.cos(a), math.sin(a)])
        pts.append(centre + v * r); nrm.append(v)
    for s in np.arange(r, L2, step):                        # side 2, away from the corner
        pts.append(c + u2 * s); nrm.append(-u1)
    return np.array(pts), np.array(nrm)


def profile_points(P, pts, nrm, half=10.0, polarity=0, sigma=1.2, dt=0.25, min_grad=0.004, pick='max',
                   frac=0.5):
    """Sub-pixel edge points on profiles through pts along the normals nrm (from inside to outside).
    polarity +1 keeps edges brighter outwards. Returns (N, 3): x, y, |grad|."""
    ss = np.arange(-half, half + 1e-9, dt)
    X = pts[:, 0:1] + ss[None, :] * nrm[:, 0:1]
    Y = pts[:, 1:2] + ss[None, :] * nrm[:, 1:2]
    prof = sample(P, X, Y)
    g = ndimage.gaussian_filter1d(prof, sigma / dt, axis=1, order=1) / dt
    out = []
    for i in range(len(pts)):
        gi = np.abs(g[i]) if polarity == 0 else g[i] * polarity
        k = int(np.argmax(gi[2:-2])) + 2
        if gi[k] < min_grad:
            continue
        if pick == 'first':
            thr = frac * gi[k]
            for j in range(2, len(gi) - 2):
                if gi[j] >= thr and gi[j] >= gi[j - 1] and gi[j] >= gi[j + 1]:
                    k = j
                    break
        a, b, c = gi[k - 1], gi[k], gi[k + 1]
        den = a - 2 * b + c
        off = 0.5 * (a - c) / den if den < 0 else 0.0
        s = ss[k] + off * dt
        out.append((pts[i, 0] + s * nrm[i, 0], pts[i, 1] + s * nrm[i, 1], gi[k]))
    return np.array(out).reshape(-1, 3)


def rounded_corner_dist(Q, p):
    """Signed distance (positive outside) of points Q (N, 2) from a rounded right-angled corner:
    p = (cx, cy, phi, r). The body occupies u >= 0, v >= 0 in the frame at (cx, cy) rotated by phi."""
    cx, cy, phi, r = p
    cph, sph = math.cos(phi), math.sin(phi)
    d = Q - np.array([cx, cy])
    u = d[:, 0] * cph + d[:, 1] * sph
    v = -d[:, 0] * sph + d[:, 1] * cph
    out = np.empty(len(Q))
    arc = (u < r) & (v < r)
    out[arc] = np.hypot(u[arc] - r, v[arc] - r) - r
    out[~arc] = np.where(u[~arc] >= r, -v[~arc], -u[~arc])
    return out


def fit_rounded_corner(Q, p0, f_scale=0.1):
    """Least-squares rounded corner (cx, cy, phi, r) through the points Q (mm). Returns p, rms, sd of r."""
    Q = np.asarray(Q, float)[:, :2]
    sol = optimize.least_squares(lambda p: rounded_corner_dist(Q, p), p0, loss='soft_l1', f_scale=f_scale,
                                 x_scale='jac')
    r = rounded_corner_dist(Q, sol.x)
    J = sol.jac
    s2 = float(np.sum(np.minimum(r ** 2, 9 * f_scale ** 2)) / max(1, len(r) - 4))
    try:
        sd = np.sqrt(np.diag(np.linalg.inv(J.T @ J) * s2))
    except np.linalg.LinAlgError:
        sd = np.full(4, np.nan)
    return sol.x, float(np.sqrt(np.mean(r ** 2))), sd


# ------------------------------------------------------------------------------------------------ recipes

def side_points(P, a, b, half1=14.0, half2=7.0, frac=0.35, step=3.0, sigma=1.0, polarity=0):
    """Edge pixels of an outline side near the segment a -> b, in two passes: the strongest edge in a wide
    window, then the outermost edge within a narrow window round the line of the first pass."""
    p1 = edge_points(P, a, b, step=step, half=half1, polarity=polarity, sigma=sigma, pick='first', frac=0.5)
    f1 = fit_line(p1)
    a2 = np.asarray(a, float) - ((np.asarray(a, float) - f1['c']) @ f1['n']) * f1['n']
    b2 = np.asarray(b, float) - ((np.asarray(b, float) - f1['c']) @ f1['n']) * f1['n']
    p2 = edge_points(P, a2, b2, step=step, half=half2, polarity=polarity, sigma=sigma, pick='first', frac=frac)
    f2 = fit_line(p2)
    return p2[f2['keep']][:, :2]


def segment_points(P, a, b, polarity, half=8.0, step=3.0, sigma=1.0):
    """Edge pixels of a face line near the segment a -> b (strongest edge, then a narrow second pass)."""
    p = edge_points(P, a, b, step=step, half=half, polarity=polarity, sigma=sigma)
    f = fit_line(p)
    a2 = np.asarray(a, float) - ((np.asarray(a, float) - f['c']) @ f['n']) * f['n']
    b2 = np.asarray(b, float) - ((np.asarray(b, float) - f['c']) @ f['n']) * f['n']
    p = edge_points(P, a2, b2, step=step, half=min(half, 4.0), polarity=polarity, sigma=sigma)
    f = fit_line(p)
    return p[f['keep']][:, :2]


def screw_centre(P, p, win=22, dark=0.06):
    """Centre and radius (px) of a screw recess near p: centroid of the dark blob, then a circle through
    the edges on radial profiles. Returns centre (2,), radius, rms."""
    x0, y0 = int(p[0]) - win, int(p[1]) - win
    Wn = ndimage.gaussian_filter(P[y0:y0 + 2 * win + 1, x0:x0 + 2 * win + 1], 1.0)
    m = np.median(Wn)
    lab, n = ndimage.label(Wn < m - dark)
    c, r = np.asarray(p, float), 6.0
    if n:
        coms = [np.array(ndimage.center_of_mass(lab == i)) for i in range(1, n + 1)]
        i = int(np.argmin([np.hypot(*(q - win)) for q in coms])) + 1
        cy, cx = ndimage.center_of_mass(m - Wn, lab, i)
        c, r = np.array([x0 + cx, y0 + cy]), math.sqrt((lab == i).sum() / math.pi)
    best = None
    for r0 in (r, 1.3 * r, 1.7 * r):
        E = arc_points(P, c, r0, 0, 355, step_deg=5, half=max(3.0, 0.5 * r0), polarity=0, sigma=1.0)
        if len(E) < 20:
            continue
        cc, rr, rms = fit_circle(E)
        if best is None or rms < best[2]:
            best = (cc, rr, rms)
    return best


def slot_centres(P, a, b, across=15.0, prominence=0.08, min_px=20):
    """Centres (px) and widths (px, full width at half depth) of dark slots crossed by the segment a -> b,
    from an intensity profile averaged over +-across px."""
    from scipy import signal
    a, b = np.asarray(a, float), np.asarray(b, float)
    L = np.hypot(*(b - a))
    u = (b - a) / L
    n = np.array([-u[1], u[0]])
    ts = np.arange(0.0, L, 0.25)
    prof = np.mean([sample(P, a[0] + ts * u[0] + s * n[0], a[1] + ts * u[1] + s * n[1])
                    for s in np.arange(-across, across + 0.1, 1.0)], 0)
    sm = ndimage.gaussian_filter1d(prof, 2.0)
    pk, props = signal.find_peaks(-sm, prominence=prominence, distance=min_px)
    w = signal.peak_widths(-sm, pk, rel_height=0.5)[0] * 0.25
    return a + ts[pk, None] * u, w


class PlaneMap:
    """Pixels -> laptop millimetres on the surface of a top view: x across (+ right), z forwards from the
    outline's rear side. frame: {'x': +1 or -1, 'z': +1 or -1} maps the fitted plane's axes to the laptop's."""

    def __init__(self, fit, frame):
        self.o, self.sx, self.sz = fit, frame['x'], frame['z']

    def mm(self, px, h=0.0):
        X = ray_to_plane(self.o['K'], self.o['R'], self.o['t'], np.atleast_2d(np.asarray(px, float)),
                         np.array([0, 0, 1.0]), -h)
        return np.c_[self.sx * X[:, 0], self.sz * X[:, 1] + self.o['D'] / 2]

    def px_per_mm(self, px):
        a = self.mm(px)[0]
        b = self.mm(np.asarray(px, float) + [1.0, 0])[0]
        return 1.0 / np.hypot(*(b - a))


def run_top_view(I, rec):
    """Card, outline sides and rectangle fit of one top view (P01-P04)."""
    P = plane(I, 'gray')
    K = K_for(I, rec.get('zoom', 1.0))
    card = solve_card(P, rec['card'], K, polarity=rec.get('card_polarity', -1))
    sides = {s: side_points(P, *seg) for s, seg in rec['sides'].items()}
    o = fit_rect_view(K, card, sides, {s: rec['h_sil'] for s in sides})
    if rec.get('turned'):                         # image rows along the depth: swap to the laptop's axes
        o['W'], o['D'], o['sd_W'], o['sd_D'] = o['D'], o['W'], o['sd_D'], o['sd_W']
    o['card_corner_rms'] = card['rms']
    o['n_side_px'] = {s: len(v) for s, v in sides.items()}
    return o


def run_corner(I, rec):
    """Plan radius of one rounded corner in the plane of the card lying beside it (P05-P08)."""
    P = plane(I, 'gray')
    K = K_for(I, rec.get('zoom', 1.0))
    cd = solve_card(P, rec['card'], K, polarity=rec.get('card_polarity', -1), half=rec.get('card_half', 10.0))
    c, u1, u2, r = rec['c'], rec['u1'], rec['u2'], rec['r_px']
    pts, nrm = corner_template(c, u1, u2, r, L1=rec['L'], L2=rec['L'])
    E = profile_points(P, pts, nrm, half=10.0, polarity=0, pick=rec.get('pick', 'max'), frac=0.5)
    Hi = np.linalg.inv(cd['H'])
    Q = apply_h(Hi, E[:, :2])
    c_mm = apply_h(Hi, np.array([c], float))[0]
    a_mm = apply_h(Hi, np.array([np.asarray(c, float) + np.asarray(u1, float) / np.linalg.norm(u1) * 50]))[0]
    b_mm = apply_h(Hi, np.array([np.asarray(c, float) + np.asarray(u2, float) / np.linalg.norm(u2) * 50]))[0]
    e1, e2 = (a_mm - c_mm) / np.linalg.norm(a_mm - c_mm), (b_mm - c_mm) / np.linalg.norm(b_mm - c_mm)
    phi0 = math.atan2(e1[1], e1[0]) if e1[0] * e2[1] - e1[1] * e2[0] >= 0 else math.atan2(e2[1], e2[0])
    scale = np.linalg.norm(a_mm - c_mm) / 50
    p, rms, sd = fit_rounded_corner(Q, (c_mm[0], c_mm[1], phi0, r * scale))
    return {'r': float(p[3]), 'sd_fit': float(sd[3]), 'rms_mm': rms, 'n': len(Q), 'card_rms': cd['rms'],
            'px_per_mm': 1 / scale}


def run_side_view(I, rec, W, D, f_scale):
    """Pose of an oblique side view from the lid's top rectangle, and the extents of the openings on the
    side face along z (mm from the lid's rear side)."""
    P = plane(I, 'gray')
    K = K_for(I, f_scale)
    rect = {s: segment_points(P, a, b, pol) for s, (a, b, pol) in rec['sides'].items()}
    o = fit_box_view(K, rect, W, D, insets=rec['insets'])
    out = {'elevation_deg': o['elevation_deg'], 'rms': {s: o['rms_' + s] for s in rect}, 'openings': {}}
    for name, (x0, y0, x1, y1) in rec['openings'].items():
        F = face_points(K, o['R'], o['t'], np.array([[x0, y0], [x1, y0], [x1, y1], [x0, y1]], float),
                        rec['face'], W, D)
        z = F[:, 0] + D / 2
        out['openings'][name] = {'z': (float(z.min()), float(z.max())),
                                 'h': float(F[:, 1].max() - F[:, 1].min())}
    return out


def run_focal_test(I, rec):
    """Focal length free in the pose of a card seen obliquely at close range (ratio to the EXIF value)."""
    P = plane(I, 'gray')
    K = K_for(I, rec.get('zoom', 1.0))
    c = solve_card(P, rec['card'], K, polarity=rec['polarity'], half=rec['half'])
    M = np.array([[0, 0, 0], [CARD_W, 0, 0], [CARD_W, CARD_H, 0], [0, CARD_H, 0]], float)
    _, t2, K2, rms = refine_pose(K, c['R'], c['t'], M, c['corners'], fix_f=False)
    return {'f_ratio': float(K2[0, 0] / K[0, 0]), 'rms': rms, 'distance_mm': float(np.linalg.norm(t2))}


def run_base_features(I, rec, fit, frame):
    """Features of the base's underside in one top view. Paired features are measured at both ends of the
    base and averaged: the mean cancels a shear of the plane map along the hinge (see measurements.json)."""
    P = plane(I, 'gray')
    M = PlaneMap(fit, frame)
    out = {'screws': {}, 'features': {}, 'checks': {}}
    for name, (pr, pl) in rec['screws'].items():
        (cr, rr, er), (cl, rl, el) = screw_centre(P, pr), screw_centre(P, pl)
        mr, ml = M.mm(cr)[0], M.mm(cl)[0]
        out['screws'][name] = {'x': (abs(mr[0]) + abs(ml[0])) / 2, 'z': (mr[1] + ml[1]) / 2,
                               'd': (rr / M.px_per_mm(cr) + rl / M.px_per_mm(cl)),
                               'skew_z': float(ml[1] - mr[1]), 'centre_x': float((mr[0] + ml[0]) / 2)}
    for name, p in rec['holes'].items():
        c, r, _ = screw_centre(P, p)
        m = M.mm(c)[0]
        out['features'][name] = {'x': float(m[0]), 'z': float(m[1]), 'd': 2 * r / M.px_per_mm(c)}
    for name, f in rec['paired'].items():
        res = {}
        for key in ('x_in', 'x_out', 'z_rear', 'z_front'):
            if key in f['right']:
                a, b = M.mm(f['right'][key])[0], M.mm(f['left'][key])[0]
                res[key] = (abs(a[0]) + abs(b[0])) / 2 if key[0] == 'x' else (a[1] + b[1]) / 2
                res[key + '_lr'] = (float(a[0] if key[0] == 'x' else a[1]), float(b[0] if key[0] == 'x' else b[1]))
        out['features'][name] = res
    for name, f in rec['central'].items():
        xr, xl = M.mm(f['x_right'])[0][0], M.mm(f['x_left'])[0][0]
        out['features'][name] = {'x_left': float(xl), 'x_right': float(xr),
                                 'z_rear': float(M.mm(f['z_rear'])[0][1]), 'z_front': float(M.mm(f['z_front'])[0][1])}
    for name, row in rec['slot_rows'].items():
        C, w = slot_centres(P, *row['line'])
        X = M.mm(C)
        dx = np.abs(np.diff(X[:, 0]))
        gap = dx > 1.5 * np.median(dx)
        zr = (M.mm(row['right']['z_rear'])[0][1] + M.mm(row['left']['z_rear'])[0][1]) / 2
        zf = (M.mm(row['right']['z_front'])[0][1] + M.mm(row['left']['z_front'])[0][1]) / 2
        out['features'][name] = {
            'n': int(len(C)), 'groups': int(gap.sum() + 1), 'pitch': float(np.mean(dx[~gap])),
            'group_gap': float(np.mean(dx[gap])), 'x_outer': float((abs(X[:, 0].max()) + abs(X[:, 0].min())) / 2),
            'centre_x': float((X[:, 0].max() + X[:, 0].min()) / 2), 'z_rear': float(zr), 'z_front': float(zf),
            'width': float(np.median([wi / M.px_per_mm(ci) for wi, ci in zip(w, C)]))}
    return out


# ------------------------------------------------------------------------------------------------ output

def dumps(o, ind=0):
    """JSON with one key per line and short lists of numbers on one line."""
    pad = ' ' * (ind + 1)
    if isinstance(o, dict):
        if not o:
            return '{}'
        flat = json.dumps(o, ensure_ascii=False)
        if all(not isinstance(v, (dict, list, tuple)) for v in o.values()) and len(flat) <= 400:
            return flat
        items = [pad + json.dumps(k) + ': ' + dumps(v, ind + 1) for k, v in o.items()]
        return '{\n' + ',\n'.join(items) + '\n' + ' ' * ind + '}'
    if isinstance(o, (list, tuple)):
        flat = json.dumps(o, ensure_ascii=False)
        if len(flat) <= 100 and all(not isinstance(x, dict) for x in o):
            return flat
        return '[\n' + ',\n'.join(pad + dumps(x, ind + 1) for x in o) + '\n' + ' ' * ind + ']'
    return json.dumps(o, ensure_ascii=False)


def _v(v, sd, src, status='photo', **kw):
    out = {'v': round(float(v), 2), 'sd': round(float(sd), 2), 'src': src, 'status': status}
    out.update(kw)
    return out


def build_measurements(pts, R):
    """measurements.json from the recipe results R and the decisions of photo_points.json."""
    dec = pts['decisions']
    m = {'_about': {
        'frame': 'x across (+ right, seen from above with the front towards the viewer), y up from the '
                 "base's underside, z forwards from the base's rear outline. Millimetres and degrees.",
        'value': '{v, sd, src, status}: value, standard deviation, evidence, and status: photo (measured on '
                 "the photos), asus (maker's figure), answer (the user's answer), assumed (open until the "
                 'measuring kit reads it), fitted (set from the kit, later).',
        'made_by': 'python3 VivobookS15/read_photos.py --photos DIR'}}

    # views: one line per shot, for the record
    m['views'] = {}
    for shot, o in R['top'].items():
        m['views'][shot] = {'W': round(o['W'], 2), 'D': round(o['D'], 2), 'sd_W': round(o['sd_W'], 2),
                            'sd_D': round(o['sd_D'], 2), 'tilt_deg': round(o['tilt_deg'], 2),
                            'card_rms_px': round(o['card_corner_rms'], 2),
                            'side_rms_px': {s: round(o['rms_' + s], 2) for s in ('rear', 'right', 'front', 'left')},
                            'used': pts['top_views'][shot].get('use', True)}
    for shot, o in R['corners'].items():
        m['views'][shot] = {'r': round(o['r'], 2), 'sd_fit': round(o['sd_fit'], 2), 'rms_mm': round(o['rms_mm'], 3),
                            'card_rms_px': round(o['card_rms'], 2), 'px_per_mm': round(o['px_per_mm'], 1)}
    for shot, o in R['sides'].items():
        m['views'][shot] = {'elevation_deg': round(o['elevation_deg'], 1),
                            'side_rms_px': {s: round(v, 2) for s, v in o['rms'].items()}}
    for shot, o in R['focal'].items():
        m['views'][shot] = {'f_ratio': round(o['f_ratio'], 4), 'card_rms_px': round(o['rms'], 2),
                            'distance_mm': round(o['distance_mm'])}

    # outline
    m['outline'] = {}
    for part, sd_floor in (('lid', 0.5), ('base', 0.8)):
        shots = [s for s, rec in pts['top_views'].items() if rec['part'] == part and rec.get('use', True)]
        Ws, Ds = [R['top'][s]['W'] for s in shots], [R['top'][s]['D'] for s in shots]
        src = ', '.join(shots) + ': outline in the card plane, silhouette 1.2 mm below the surface'
        m['outline'][part] = {
            'width': _v(np.mean(Ws), max(sd_floor, np.std(Ws)), src),
            'depth': _v(np.mean(Ds), max(sd_floor, np.std(Ds)), src)}
        for shot, rec in pts['corners'].items():
            if rec['part'] == part:
                o = R['corners'][shot]
                m['outline'][part]['r_plan_' + rec['corner']] = _v(
                    o['r'], rec['sd'], '%s: rounded corner in the plane of the card beside it (%s)' % (shot, rec['label']))
    m['outline']['lid']['front_film'] = "a white factory film on the lid's front edge comes off and is not part of the outline"
    lean = {shot: math.degrees(math.atan2(s['skew_z'], 2 * s['x'])) for shot, s in
            [(pts['base_features']['shot'] + ' ' + k, v) for k, v in R['base']['screws'].items()]}
    m['outline']['base']['rear_note'] = (
        "In the base-up views, small parts of the lid's hinge end show beyond the base's rear edge. Against "
        'the rectangle fitted to the outline, the screw pairs of the base lean by %s deg, growing towards the '
        'hinge (0.13 deg for the rear pair in P04). Features measured at both ends of the base are averaged, '
        'which cancels the lean.' % ', '.join('%.2f (%s)' % (v, k.split()[1]) for k, v in lean.items()))

    # thicknesses, profile, hinge
    for group in ('thickness', 'profile', 'hinge', 'feet'):
        m[group] = {k: dict(v) for k, v in dec[group].items() if not k.startswith('_')}

    # underside
    F = R['base']
    src = pts['base_features']['shot'] + ': '
    sx, sz = 0.6, 0.5
    u = {}
    for name, s in F['screws'].items():
        u['screw_' + name] = {'x': _v(s['x'], sx, src + 'circle fits, mean of both sides, at +-x'),
                              'z': _v(s['z'], sz, src + 'mean of both sides (left minus right %.2f mm)' % s['skew_z'])}
    for name in pts['base_features']['holes']:
        h = F['features'][name]
        u[name] = {'x': _v(h['x'], sx, src + 'circle fit'), 'z': _v(h['z'], sz, src + 'circle fit'),
                   'd': _v(h['d'], 0.4, src + 'circle fit')}
    for name, rec in pts['base_features']['paired'].items():
        f = F['features'][name]
        e = {'shape': rec['shape'], 'note': rec.get('note', '')}
        for k in ('x_in', 'x_out', 'z_rear', 'z_front'):
            if k in f:
                e[k] = _v(f[k], sx if k[0] == 'x' else sz,
                          src + 'mean of both sides (right %.2f, left %.2f)' % f[k + '_lr'])
        u[name] = e
    for name, rec in pts['base_features']['central'].items():
        f = F['features'][name]
        u[name] = {'shape': rec['shape'],
                   'x_left': _v(f['x_left'], sx, src + 'pick'), 'x_right': _v(f['x_right'], sx, src + 'pick'),
                   'z_rear': _v(f['z_rear'], sz, src + 'pick'), 'z_front': _v(f['z_front'], sz, src + 'pick')}
    for name in pts['base_features']['slot_rows']:
        f = F['features'][name]
        u[name] = {'slots': f['n'], 'groups': f['groups'], 'slots_per_group': f['n'] // max(1, f['groups']),
                   'pitch': _v(f['pitch'], 0.05, src + 'centres of every slot along the row'),
                   'group_gap': _v(f['group_gap'], 0.1, src + 'spacing across the gaps between groups'),
                   'x_outer': _v(f['x_outer'], sx, src + 'centres of the outermost slots, mean of both sides'),
                   'width': _v(f['width'], 0.2, src + 'width at half depth of the profile'),
                   'z_rear': _v(f['z_rear'], sz, src + 'slot ends, mean of both sides'),
                   'z_front': _v(f['z_front'], sz, src + 'slot ends, mean of both sides')}
    m['underside'] = u

    # side openings
    zoff = dec['ports']['z_offset']['v']
    m['openings'] = {'y_centre': dict(dec['ports']['y_centre'])}
    for shot, o in R['sides'].items():
        face = pts['side_views'][shot]['face']
        for name, ext in o['openings'].items():
            z0, z1 = ext['z'][0] + zoff, ext['z'][1] + zoff
            m['openings'][name] = {'face': face,
                                   'z_rear': _v(z0, 0.8, shot + ': oblique side view, focal length x%.2f' % pts['camera']['f_scale_oblique']),
                                   'z_front': _v(z1, 0.8, shot + ': as z_rear'),
                                   'height': _v(ext['h'], 0.5, shot + ': height of the opening on the side face')}

    m['camera'] = {'f_main_px': _v(F_MAIN, 0.0, 'EXIF: 24 mm equivalent, 4032 x 3024 frame'),
                   'f_scale_oblique': _v(pts['camera']['f_scale_oblique'], 0.02, pts['camera']['f_scale_note'])}
    m['answers'] = dict(pts['answers'])
    m['maker'] = dict(pts['maker'])
    m['open_points'] = [
        "Port heights above the underside: assumed centred in the side's flat band (y_centre).",
        "Base rear: the hinge end of the lid forms part of the rear outline in the base-up views, and the "
        'base rear corner radius is uncertain (sd 1 mm).',
        'Lid edge profile and the groove between lid and base: from one low side view (S52). The profile '
        'templates and clip samples of the kit settle them.',
        'Hinge axis (sd 1.5-2 mm) and the base lift at 180 deg: the rear corner pieces of the kit test the sweep.',
        "Height of the rubber feet below the underside: assumed (feet.height). The kit's step gauge reads it.",
        'Width and depth of lid and base to about 0.5-0.8 mm: the ring and the frame of the kit read them to '
        'about 0.1 mm.']
    return m


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[1])
    ap.add_argument('--photos', required=True, help='folder with the photos, named by shot (P01.jpg ...)')
    ap.add_argument('--points', default=os.path.join(HERE, 'photo_points.json'))
    ap.add_argument('--out', default=os.path.join(HERE, 'measurements.json'))
    args = ap.parse_args(argv)
    pts = json.load(open(args.points))

    def photo(shot):
        return load(os.path.join(args.photos, shot + '.jpg'))

    R = {'top': {}, 'corners': {}, 'sides': {}, 'focal': {}}
    for shot, rec in pts['top_views'].items():
        o = R['top'][shot] = run_top_view(photo(shot), rec)
        print('%s %-4s W %7.2f +- %.2f  D %7.2f +- %.2f  tilt %.2f deg  card %.2f px  sides %s%s' % (
            shot, rec['part'], o['W'], o['sd_W'], o['D'], o['sd_D'], o['tilt_deg'], o['card_corner_rms'],
            {s: round(o['rms_' + s], 2) for s in ('rear', 'right', 'front', 'left')},
            '' if rec.get('use', True) else '  (not used)'))
    for shot, rec in pts['corners'].items():
        o = R['corners'][shot] = run_corner(photo(shot), rec)
        print('%s %-16s r %.2f +- %.2f mm  rms %.3f mm  card %.2f px' % (shot, rec['label'], o['r'], o['sd_fit'],
                                                                        o['rms_mm'], o['card_rms']))
    lid = [s for s, rec in pts['top_views'].items() if rec['part'] == 'lid' and rec.get('use', True)]
    Wl, Dl = np.mean([R['top'][s]['W'] for s in lid]), np.mean([R['top'][s]['D'] for s in lid])
    for shot, rec in pts['side_views'].items():
        o = R['sides'][shot] = run_side_view(photo(shot), rec, Wl, Dl, pts['camera']['f_scale_oblique'])
        print('%s %s face, elevation %.1f deg: %s' % (shot, rec['face'], o['elevation_deg'], ', '.join(
            '%s z %.1f-%.1f' % (k, *v['z']) for k, v in o['openings'].items())))
    for shot, rec in pts['focal_test'].items():
        o = R['focal'][shot] = run_focal_test(photo(shot), rec)
        print('%s card with free focal length: x%.4f at %.0f mm, rms %.2f px' % (shot, o['f_ratio'], o['distance_mm'], o['rms']))
    bf = pts['base_features']
    R['base'] = run_base_features(photo(bf['shot']), bf, R['top'][bf['shot']], pts['top_views'][bf['shot']]['frame'])
    for name, s in R['base']['screws'].items():
        print('%s screw %-11s x +-%.2f z %.2f (left - right %.2f)' % (bf['shot'], name, s['x'], s['z'], s['skew_z']))
    m = build_measurements(pts, R)
    with open(args.out, 'w') as f:
        f.write(dumps(m) + '\n')
    print('wrote', args.out)


if __name__ == '__main__':
    main()
