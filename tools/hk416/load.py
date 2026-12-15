import numpy as np
def load(p):
    L=open(p,encoding='latin1').read().split('\n')
    n=int(L[17].strip().rstrip(';'))
    V=np.array([[float(x) for x in L[18+i].strip().rstrip(',;').split(';') if x.strip()][:3] for i in range(n)])
    fl=18+n; nf=int(L[fl].strip().rstrip(';'))
    F=[]
    for i in range(nf):
        s=L[fl+1+i].strip().rstrip(',;'); c,rest=s.split(';',1); F.append([int(x) for x in rest.rstrip(';').split(',')])
    return L,n,V,F
