import numpy as np
def load(p):
    L=open(p,encoding='latin1').read().split('\n')
    iv=next(i for i,l in enumerate(L) if l.strip().startswith('Mesh Object'))+1
    n=int(L[iv].strip().rstrip(';'))
    V=np.array([[float(x) for x in L[iv+1+i].strip().rstrip(',;').split(';') if x.strip()][:3] for i in range(n)])
    fl=iv+1+n; nf=int(L[fl].strip().rstrip(';'))
    F=[]
    for i in range(nf):
        s=L[fl+1+i].strip().rstrip(',;'); c,rest=s.split(';',1); F.append([int(x) for x in rest.rstrip(';').split(',')])
    iu=next(i for i,l in enumerate(L) if l.strip()=='MeshTextureCoords {')+2
    UV=np.array([[float(x) for x in L[iu+i].strip().rstrip(',;').split(';') if x.strip()] for i in range(n)])
    inn=next(i for i,l in enumerate(L) if l.strip()=='MeshNormals {')+2
    N=np.array([[float(x) for x in L[inn+i].strip().rstrip(',;').split(';') if x.strip()] for i in range(n)])
    return L,V,np.array(F),UV,N
