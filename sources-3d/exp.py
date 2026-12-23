import sys
def sortie(D,only=None):
    from lib import tris,export,reset,MATS,ao
    for n,(fn,mx,aok) in D.items():
        if only and not any(n.startswith(x) for x in only): continue
        from jardin import J_,cap
        reset(); MATS.clear(); o=J_(fn()); t0=tris(o)
        if aok: ao(o,*aok)
        if mx: cap(o,mx)
        o.name=n; export([o],f'jeu/{n}.glb'); print('OK',n,t0,tris(o),flush=True)
