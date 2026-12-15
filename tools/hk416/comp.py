from load import load
import numpy as np
from collections import defaultdict
def hg_faces(path='H416_orig.x'):
    L,n,V,F=load(path); F=np.array(F); T=V[F]
    ymin=T[:,:,1].min(1); ymax=T[:,:,1].max(1)
    sel=np.where((ymax>0.1150)&(ymin<0.2710))[0]
    key=lambda p: tuple(np.round(p,4))
    pos2f=defaultdict(list)
    for fi in sel:
        for p in T[fi]: pos2f[key(p)].append(fi)
    par={f:f for f in sel}
    def find(a):
        while par[a]!=a: par[a]=par[par[a]]; a=par[a]
        return a
    for fs in pos2f.values():
        for f in fs[1:]: par[find(f)]=find(fs[0])
    comp=defaultdict(list)
    for f in sel: comp[find(f)].append(f)
    best=max(comp.values(), key=lambda fs: (T[fs][:,:,1].max()>0.26 and T[fs][:,:,1].min()>0.115, len(fs)))
    return np.array(sorted(best))
