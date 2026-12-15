from load import *
import re
DELTA=0.0935; CUT=0.3715
L,n,V,F=load('H416_orig.x')
out=list(L); moved=0
for i in range(n):
    if V[i,1]>=CUT:
        line=L[18+i]; parts=line.split(';')
        # parts: x, y, z, ',' ending
        y=float(parts[1]); parts[1]=f"{y-DELTA:9.6f}"; out[18+i]=';'.join(parts); moved+=1
open('H416.x','w',encoding='latin1',newline='\r\n').write('\n'.join(out))
print('moved',moved)
