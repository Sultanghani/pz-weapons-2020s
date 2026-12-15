import numpy as np
from PIL import Image

def rot(yaw, pitch):
    a, b = np.radians(yaw), np.radians(pitch)
    Rz = np.array([[np.cos(a), -np.sin(a), 0], [np.sin(a), np.cos(a), 0], [0, 0, 1]])
    Rx = np.array([[1, 0, 0], [0, np.cos(b), -np.sin(b)], [0, np.sin(b), np.cos(b)]])
    return Rx @ Rz

def render(V, F, uv, tex, yaw=0, pitch=0, size=(900, 400), bounds=None, bg=(235, 235, 235)):
    """Orthographic textured render. View: camera looks along +X after rotation; screen u=Y, v=Z."""
    W, H = size
    R = rot(yaw, pitch)
    P = V @ R.T
    if bounds is None:
        lo, hi = P.min(0), P.max(0)
    else:
        lo, hi = bounds
    sc = min((W - 20) / (hi[1] - lo[1]), (H - 20) / (hi[2] - lo[2]))
    sx = (P[:, 1] - lo[1]) * sc + 10
    sy = H - ((P[:, 2] - lo[2]) * sc + 10)
    depth = P[:, 0]
    img = np.zeros((H, W, 3)) + np.array(bg) / 255.0
    zb = np.full((H, W), np.inf)
    t = np.asarray(tex.convert('RGB'), dtype=float) / 255.0
    th, tw = t.shape[:2]
    light = np.array([-0.5, 0.3, 0.8]); light /= np.linalg.norm(light)
    for f in F:
        f = list(f)
        i0, i1, i2 = f
        x = np.array([sx[i0], sx[i1], sx[i2]]); y = np.array([sy[i0], sy[i1], sy[i2]])
        d = np.array([depth[i0], depth[i1], depth[i2]])
        n = np.cross(P[i1] - P[i0], P[i2] - P[i0]); nn = np.linalg.norm(n)
        if nn == 0:
            continue
        n /= nn
        shade = 0.45 + 0.55 * abs(n @ light)
        xmin, xmax = int(max(0, np.floor(x.min()))), int(min(W - 1, np.ceil(x.max())))
        ymin, ymax = int(max(0, np.floor(y.min()))), int(min(H - 1, np.ceil(y.max())))
        if xmin > xmax or ymin > ymax:
            continue
        den = (y[1] - y[2]) * (x[0] - x[2]) + (x[2] - x[1]) * (y[0] - y[2])
        if abs(den) < 1e-12:
            continue
        gx, gy = np.meshgrid(np.arange(xmin, xmax + 1) + 0.5, np.arange(ymin, ymax + 1) + 0.5)
        w0 = ((y[1] - y[2]) * (gx - x[2]) + (x[2] - x[1]) * (gy - y[2])) / den
        w1 = ((y[2] - y[0]) * (gx - x[2]) + (x[0] - x[2]) * (gy - y[2])) / den
        w2 = 1 - w0 - w1
        m = (w0 >= -1e-6) & (w1 >= -1e-6) & (w2 >= -1e-6)
        if not m.any():
            continue
        z = w0 * d[0] + w1 * d[1] + w2 * d[2]
        sub = zb[ymin:ymax + 1, xmin:xmax + 1]
        m &= z < sub
        if not m.any():
            continue
        u = w0 * uv[i0, 0] + w1 * uv[i1, 0] + w2 * uv[i2, 0]
        v = w0 * uv[i0, 1] + w1 * uv[i1, 1] + w2 * uv[i2, 1]
        tx = np.clip((u * tw).astype(int), 0, tw - 1); ty = np.clip((v * th).astype(int), 0, th - 1)
        col = t[ty, tx] * shade
        sub[m] = z[m]
        img[ymin:ymax + 1, xmin:xmax + 1][m] = col[m]
    return Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8))
