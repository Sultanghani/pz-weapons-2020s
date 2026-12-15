"""M4A1 Brita -> handguard M-LOK ramping gaya Geissele URG-I (varian S=11.5", L=14.5").
Buang handguard lama + cap + front sight A2, pasang tabung oktagonal + rail atas, slot M-LOK dilukis di tekstur.
Varian S: laras (bagian tersembunyi dalam handguard) dipadatkan sehingga ujung laras maju->mundur D."""
import sys, numpy as np
from PIL import Image, ImageDraw
from m4lib import load
from build_block2 import pick, comps, write

CZ = 0.0227                       # sumbu laras (Z)
BW, C = 0.0118, 0.0045            # setengah lebar tabung, chamfer
BT, BB = CZ + BW, CZ - BW         # atas / bawah badan
RW, RT = 0.0050, 0.0392           # setengah lebar rail, tinggi atas rail
Y0 = 0.1292                       # belakang handguard (menempel ke barrel nut)
VAR = {'L': dict(y1=0.3075, d=0.0, slots=6), 'S': dict(y1=0.2475, d=0.0600, slots=4)}

PROFILE = [(RW, RT), (RW, BT), (BW, BT - C), (BW, BB + C), (BW - C, BB), (-(BW - C), BB), (-BW, BB + C), (-BW, BT - C), (-RW, BT), (-RW, RT)]
SEG = ['rail_side', 'chamfer', 'side', 'chamfer', 'bottom', 'chamfer', 'side', 'chamfer', 'rail_side', 'rail_top']
# strip tekstur (u0,u1,v0,v1) dalam piksel, semuanya area UV bebas (tidak dipakai face lain)
STRIP = {'side': (547, 577, 250, 682), 'bottom': (547, 577, 250, 682), 'chamfer': (589, 602, 250, 629),
         'rail_top': (980, 991, 385, 993), 'rail_side': (887, 904, 77, 579), 'cap': (609, 621, 200, 230)}


def build(src, dst, var):
    P = VAR[var]; y1 = P['y1']
    L, V, F, UV, N = load(src)
    g = pick(V, F); assert set(g) == {'body', 'cap', 'fsb'}
    T = V[F]
    # laras
    barrel = None
    for fs in comps(V, F):
        Q = T[fs].reshape(-1, 3)
        if abs(Q[:, 1].min() - 0.225) < 2e-3 and Q[:, 1].max() > 0.37: barrel = np.array(fs)
    assert barrel is not None
    V = V.copy()
    if P['d'] > 0:
        idx = np.unique(F[barrel].ravel()); ya, yb, d = 0.225, 0.2912, P['d']
        y = V[idx, 1]
        V[idx, 1] = np.where(y >= yb, y - d, np.where(y > ya, ya + (y - ya) * (yb - ya - d) / (yb - ya), y))
    keep = np.setdiff1d(np.arange(len(F)), np.concatenate([g['body'], g['cap'], g['fsb']]))
    Vo, No, Uo, Fo = [V[F[keep].ravel()]], [N[F[keep].ravel()]], [UV[F[keep].ravel()]], None
    Vo, No, Uo = list(Vo[0]), list(No[0]), list(Uo[0])
    nbase = len(Vo)

    def px(u, v): return (u / 1024.0, v / 1024.0)

    def tri(a, b, c, ta, tb, tc):
        a, b, c = map(np.array, (a, b, c))
        n = np.cross(b - a, c - a); n /= np.linalg.norm(n)
        for p, t in ((a, ta), (b, tb), (c, tc)): Vo.append(p); No.append(n); Uo.append(np.array(t))

    m = len(PROFILE)
    for i in range(m):
        (xa, za), (xb, zb) = PROFILE[i], PROFILE[(i + 1) % m]
        u0, u1, v0, v1 = STRIP[SEG[i]]
        if SEG[i] == 'rail_side' and za < zb: u0, u1 = u1, u0
        A = (xa, Y0, za); B = (xb, Y0, zb); Cc = (xb, y1, zb); D = (xa, y1, za)
        tA, tB, tC, tD = px(u0, v1), px(u1, v1), px(u1, v0), px(u0, v0)
        tri(A, Cc, D, tA, tC, tD); tri(A, B, Cc, tA, tB, tC)
    u0, u1, v0, v1 = STRIP['cap']; cz = (RT + BB) / 2
    for y, front in ((Y0, False), (y1, True)):
        for i in range(m):
            (xa, za), (xb, zb) = PROFILE[i], PROFILE[(i + 1) % m]
            a = (0, y, cz); b = (xa, y, za); c = (xb, y, zb)
            ta = px((u0 + u1) / 2, (v0 + v1) / 2); tb = px(u0, v0); tc = px(u1, v1)
            if front: tri(a, b, c, ta, tb, tc)
            else: tri(a, c, b, ta, tc, tb)
    Vo, No, Uo = np.array(Vo), np.array(No), np.array(Uo)
    nv = len(Vo); Fo = np.arange(nv).reshape(-1, 3)
    # sisi lama (keep) memakai urutan asli per-face: F[keep] dipetakan berurutan; konvensi M4: cross berlawanan dengan normal
    Fo = Fo.copy()
    ntri_old = len(keep)
    Fo[:ntri_old] = Fo[:ntri_old][:, ::-1] if False else Fo[:ntri_old]
    # sisi baru: balik urutan (b<->c) supaya cross searah konvensi M4 (berlawanan normal)
    Fo[ntri_old:] = Fo[ntri_old:][:, [0, 2, 1]]
    # verifikasi konvensi & arah keluar
    TT = Vo[Fo]; gn = np.cross(TT[:, 1] - TT[:, 0], TT[:, 2] - TT[:, 0]); gn /= np.linalg.norm(gn, axis=1, keepdims=True) + 1e-12
    dots = (gn * No[Fo].mean(1)).sum(1)
    assert (dots[:ntri_old] < 0).mean() > 0.99, (dots[:ntri_old] < 0).mean()
    assert (dots[ntri_old:] < 0).all(), 'winding tabung baru tidak sesuai konvensi'
    # tabung: normal harus mengarah keluar dari sumbu
    side = No[ntri_old * 3:][: 3 * 2 * m]; cen = Vo[ntri_old * 3:][: 3 * 2 * m]
    out = ((side[:, :1] * cen[:, :1]) + side[:, 2:3] * (cen[:, 2:3] - CZ)).ravel()
    assert (out > -1e-6).all(), 'normal tabung ke dalam'
    write(L, dst, Vo, Fo, Uo, No)
    return nv, len(Fo)


if __name__ == '__main__':
    for v in 'SL':
        print(v, build('../m4/M4_orig.x', 'M4A1_URGI_%s.x' % v, v))
