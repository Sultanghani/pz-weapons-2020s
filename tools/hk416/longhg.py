from load import *
DELTA=0.0935; LO=0.255; HI=0.3715
L,n,V,F=load('H416_orig.x'); out=list(L); moved=0
for i in range(n):
    if LO<=V[i,1]<HI:
        p=L[18+i].split(';'); p[1]=f"{float(p[1])+DELTA:9.6f}"; out[18+i]=';'.join(p); moved+=1
open('H416_Long.x','w',encoding='latin1',newline='\r\n').write('\n'.join(out)); print('moved',moved)
