"""M4A1 Brita -> handguard diperpanjang (gaya Block II): bodi handguard digandakan memanjang, tutup depan digeser maju, front sight A2 dibuang."""
import sys, numpy as np
from collections import defaultdict
from m4lib import load

def comps(V, F):
    T = V[F]; key = lambda p: tuple(np.round(p, 4)); pos = defaultdict(list)
    for i, f in enumerate(T):
        for p in f: pos[key(p)].append(i)
    par = list(range(len(F)))
    def find(a):
        while par[a] != a: par[a] = par[par[a]]; a = par[a]
        return a
    for fs in pos.values():
        for f in fs[1:]: par[find(f)] = find(fs[0])
    c = defaultdict(list)
    for i in range(len(F)): c[find(i)].append(i)
    return list(c.values())

def pick(V, F):
    T = V[F]; out = {}
    for fs in comps(V, F):
        P = T[fs].reshape(-1, 3); y0, y1 = P[:, 1].min(), P[:, 1].max()
        if abs(y0 - 0.1298) < 2e-3 and abs(y1 - 0.2189) < 2e-3: out['body'] = np.array(fs)
        elif abs(y0 - 0.2187) < 2e-3 and abs(y1 - 0.2247) < 2e-3: out['cap'] = np.array(fs)
        elif abs(y0 - 0.2244) < 2e-3 and abs(y1 - 0.2566) < 2e-3: out['fsb'] = np.array(fs)
    return out

def build(src, dst, copies=2, keep_sight=False):
    L, V, F, UV, N = load(src)
    g = pick(V, F); assert set(g) == {'body', 'cap', 'fsb'}, g.keys()
    T = V[F]
    y0 = T[g['body']][:, :, 1].min(); y1 = T[g['body']][:, :, 1].max(); ln = y1 - y0
    extra = ln * (copies - 1)
    V2 = V.copy()
    # tutup depan digeser maju
    cap_v = np.unique(F[g['cap']].ravel()); V2[cap_v, 1] += extra
    # salinan bodi (copies-1 kali)
    Vn, Un, Nn, Fn = [V2], [UV], [N], [F]
    nv = len(V2)
    for k in range(1, copies):
        idx = np.unique(F[g['body']].ravel()); remap = {int(o): nv + j for j, o in enumerate(idx)}
        nvv = V[idx].copy(); nvv[:, 1] += ln * k
        Vn.append(nvv); Un.append(UV[idx]); Nn.append(N[idx])
        Fn.append(np.array([[remap[int(i)] for i in f] for f in F[g['body']]]))
        nv += len(idx)
    V3 = np.vstack(Vn); U3 = np.vstack(Un); N3 = np.vstack(Nn); F3 = np.vstack(Fn)
    # buang front sight
    if not keep_sight:
        keepf = np.setdiff1d(np.arange(len(F3)), g['fsb']); F3 = F3[keepf]
    # kompaksi vertex yang masih dipakai
    used = np.unique(F3.ravel()); remap = -np.ones(len(V3), int); remap[used] = np.arange(len(used))
    V3, U3, N3 = V3[used], U3[used], N3[used]; F3 = remap[F3]
    write(L, dst, V3, F3, U3, N3)
    return len(V3), len(F3), y1 + extra

def write(L, dst, V, F, UV, N):
    iv = next(i for i, l in enumerate(L) if l.strip().startswith('Mesh Object'))
    im = next(i for i, l in enumerate(L) if l.strip() == 'MeshMaterialList {')
    mat0 = next(i for i in range(im, len(L)) if L[i].strip() == 'Material {')
    inn = next(i for i, l in enumerate(L) if l.strip() == 'MeshNormals {')
    iu = next(i for i, l in enumerate(L) if l.strip() == 'MeshTextureCoords {')
    iu_end = next(i for i in range(iu, len(L)) if L[i].strip() == '}')
    nv, nf = len(V), len(F)
    def lst(arr, fmt):
        return [fmt % tuple(r) + (';;' if i == len(arr) - 1 else ';,') for i, r in enumerate(arr)]
    out = L[:iv + 1]
    out.append('        %d;' % nv); out += ['        ' + x for x in lst(V, '%.8f;%.8f;%.8f')]
    out.append('        %d;' % nf)
    out += ['        3;%d,%d,%d;%s' % (f[0], f[1], f[2], ';' if i == nf - 1 else ',') for i, f in enumerate(F)]
    out.append('')
    out += ['        MeshMaterialList {', '          1;', '          %d;' % nf]
    out += ['          0%s' % (';' if i == nf - 1 else ',') for i in range(nf)]
    out += L[mat0:inn]
    out += ['        MeshNormals {', '        %d;' % nv] + ['        ' + x for x in lst(N, '%.8f;%.8f;%.8f')]
    out.append('        %d;' % nf)
    out += ['        3;%d,%d,%d;%s' % (f[0], f[1], f[2], ';' if i == nf - 1 else ',') for i, f in enumerate(F)]
    out += ['        }', '', '        MeshTextureCoords {', '        %d;' % nv] + ['        ' + x for x in lst(UV, '%.8f;%.8f')]
    out += L[iu_end:]
    with open(dst, 'w', encoding='latin1', newline='\n') as fh: fh.write('\n'.join(x.rstrip('\r') for x in out))

if __name__ == '__main__':
    print(build(sys.argv[1], sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else 2))
