import sys,os; os.makedirs('jeu',exist_ok=True)
from jardin import *; from exp import sortie
A=(.26,.62,(.3,.3,.36))
D={'pousse':(lambda:radis(0),900,None)}
for s,f in PL.items():
    for k in(1,2,3): D[f'{s}{k}']=((lambda f=f,k=k:f(k)),[0,1300,2600,3600][k],None if s=='radis' else A)
for s,f in ITEMS.items(): D['i_'+s]=((lambda f=f:[f()]),2600,A)
sortie(D,sys.argv[1:])
