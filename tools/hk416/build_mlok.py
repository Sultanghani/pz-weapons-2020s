"""Replace Brita H416 quad-rail handguard with a slim octagonal M-LOK handguard (Geissele-style)."""
import sys
import numpy as np
from load import load

HG = np.load('hg_faces.npy')          # face indices of the original handguard (same in all variants)
NRM0 = np.load('nrm.npy')
NOSIGHT = True

# ---- cross-section profile (X, Z), counter-clockwise seen from the front (+Y) ----
RW, RT, RB = 0.0050, 0.0543, 0.0490   # top Picatinny: half-width, top Z, base Z (top Z = original rail height)
BW, BT, BB, C = 0.0093, 0.0490, 0.0125, 0.0043   # body half-width, top Z, bottom Z, chamfer
PROFILE = [
    (RW, RT),            # 0 rail top right
    (RW, RB),            # 1 rail base right
    (BW, BT - C),        # 2 upper chamfer -> side
    (BW, BB + C),        # 3 side bottom
    (BW - C, BB),        # 4 lower chamfer -> bottom
    (-(BW - C), BB),     # 5
    (-BW, BB + C),       # 6
    (-BW, BT - C),       # 7
    (-RW, RB),           # 8
    (-RW, RT),           # 9
]
# segment i goes PROFILE[i] -> PROFILE[i+1]; texture strip per segment (u0,u1 in pixels), v range shared
REG_V = (163, 619)       # pixel rows of the free texture regions (both A and B are ~this tall)
STRIP = {
    'rail_side': (749, 775, 563, 1014),
    'chamfer':   (779, 813, 563, 1014),
    'side':      (3, 72, 163, 619),
    'bottom':    (75, 111, 163, 619),
    'rail_top':  (709, 745, 563, 1014),
    'cap':       (850, 898, 230, 260),
}
SEG_KIND = ['rail_side', 'chamfer', 'side', 'chamfer', 'bottom', 'chamfer', 'side', 'chamfer', 'rail_side', 'rail_top']


def build(src, dst, y0=0.1154):
    L, n, V, F = load(src)
    F = np.array(F)
    UV = np.array([[float(x) for x in L[19 + n + len(F) + 1 + 2 + n + 1 + len(F) + 2 + i].strip().rstrip(',;').split(';') if x.strip()]
                   for i in range(n)]) if False else None
    # parse UV + normals by locating headers (robust)
    iu = next(i for i, l in enumerate(L) if 'MeshTextureCoords' in l) + 2
    UV = np.array([[float(x) for x in L[iu + i].strip().rstrip(',;').split(';') if x.strip()] for i in range(n)])
    inn = next(i for i, l in enumerate(L) if 'MeshNormals' in l) + 2
    N = np.array([[float(x) for x in L[inn + i].strip().rstrip(',;').split(';') if x.strip()] for i in range(n)])

    T = V[F]
    y1 = T[HG][:, :, 1].max()
    DROP = np.load('sight_faces.npy') if NOSIGHT else np.array([],int)
    keep = np.setdiff1d(np.arange(len(F)), np.concatenate([HG, DROP]))
    Vo, No, Uo = [], [], []
    for fi in keep:
        for k in F[fi]:
            Vo.append(V[k]); No.append(N[k]); Uo.append(UV[k])

    def px(u, v):
        return (u / 1024.0, v / 1024.0)

    def tri(a, b, c, ua, ub, uc):
        nrm = np.cross(np.array(b) - a, np.array(c) - a)
        nrm = nrm / np.linalg.norm(nrm)
        for p, t in ((a, ua), (b, ub), (c, uc)):
            Vo.append(np.array(p)); No.append(nrm); Uo.append(np.array(t))

    # ---- tube sides ----
    m = len(PROFILE)
    for i in range(m):
        (xa, za), (xb, zb) = PROFILE[i], PROFILE[(i + 1) % m]
        u0, u1, v0, v1 = STRIP[SEG_KIND[i]]
        if SEG_KIND[i] == 'rail_side' and za < zb:
            u0, u1 = u1, u0
        # v: rear (y0) at bottom of strip (v1), front (y1) at top (v0)
        A = (xa, y0, za); B = (xb, y0, zb); Cc = (xb, y1, zb); D = (xa, y1, za)
        tA, tB, tC, tD = px(u0, v1), px(u1, v1), px(u1, v0), px(u0, v0)
        # winding so that (b-a)x(c-a) points outward; profile is CCW seen from +Y (front)
        tri(A, Cc, D, tA, tC, tD)
        tri(A, B, Cc, tA, tB, tC)
    # fix outward orientation check
    # ---- end caps (fan) ----
    u0, u1, v0, v1 = STRIP['cap']
    cx, cz = 0.0, (RT + BB) / 2
    for y, front in ((y0, False), (y1, True)):
        for i in range(m):
            (xa, za), (xb, zb) = PROFILE[i], PROFILE[(i + 1) % m]
            a = (cx, y, cz); b = (xa, y, za); c = (xb, y, zb)
            ta = px((u0 + u1) / 2, (v0 + v1) / 2); tb = px(u0, v0); tc = px(u1, v1)
            if front:
                tri(a, b, c, ta, tb, tc)
            else:
                tri(a, c, b, ta, tc, tb)

    Vo = np.array(Vo); No = np.array(No); Uo = np.array(Uo)
    # sanity: make every new face outward (centroid-relative) for the tube part
    nv = len(Vo); nf = nv // 3
    out = []
    head = L[:17]
    out += head
    out.append('      %d;' % nv)
    for i, p in enumerate(Vo):
        out.append('      %9.6f;%9.6f;%9.6f;%s' % (p[0], p[1], p[2], ';' if i == nv - 1 else ','))
    out.append('      %d;' % nf)
    for i in range(nf):
        out.append('      3;%d,%d,%d;%s' % (3 * i, 3 * i + 1, 3 * i + 2, ';' if i == nf - 1 else ','))
    out.append('      MeshNormals { // _028 normals')
    out.append('        %d;' % nv)
    for i, p in enumerate(No):
        out.append('        %9.6f;%9.6f;%9.6f;%s' % (p[0], p[1], p[2], ';' if i == nv - 1 else ','))
    out.append('        %d;' % nf)
    for i in range(nf):
        out.append('        3;%d,%d,%d;%s' % (3 * i, 3 * i + 1, 3 * i + 2, ';' if i == nf - 1 else ','))
    out.append('      } // End of _028 normals')
    out.append('      MeshTextureCoords { // _028 UV coordinates')
    out.append('        %d;' % nv)
    for i, t in enumerate(Uo):
        out.append('        %9.6f;%9.6f;%s' % (t[0], t[1], ';' if i == nv - 1 else ','))
    out.append('      } // End of _028 UV coordinates')
    out.append('      MeshMaterialList { // _028 material list')
    out.append('        1;')
    out.append('        %d;' % nf)
    for i in range(nf):
        out.append('        0%s' % (';' if i == nf - 1 else ','))
    im = next(i for i, l in enumerate(L) if 'Material _055' in l)
    out += L[im:]
    with open(dst, 'w', encoding='latin1', newline='\r\n') as fh:
        fh.write('\n'.join(x.rstrip('\r') for x in out))
    return y1, nv, nf


if __name__ == '__main__':
    print(build(sys.argv[1], sys.argv[2]))
