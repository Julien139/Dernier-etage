import re
src=open('gestes.py').read(); i=src.index("GE={}"); exec(src[:i])
import random
bpy.ops.object.select_all(action='DESELECT')
F_=[]; PB=[tuple(p.vertices) for p in body.data.polygons]
for a,n in(('Course',5),('Marche',4),('Repos',2),('Cueille',5),('Joie',5),('Agit',3),('Touche',2),('Arrose',2)):
    act_=bpy.data.actions[a] if a in bpy.data.actions else None
    if not act_: print('absent',a); continue
    rig.animation_data.action=act_
    if act_.slots: rig.animation_data.action_slot=act_.slots[0]
    f0,f1=act_.frame_range
    for k in range(n):
        sc_.frame_set(int(f0+(f1-f0)*k/n)); ev=body.evaluated_get(bpy.context.evaluated_depsgraph_get()); me=ev.to_mesh(); T_=BVHTree.FromPolygons([v.co.copy() for v in me.vertices],PB); C=rig.pose.bones['chest'].matrix@RT['chest'].inverted(); F_.append((a,k,T_,C)); ev.to_mesh_clear()
S=1.0
def segs(x,y,z,ti,yw,sc):   # espace Blender : x = gauche du perso, y = dos, z = haut
    R=Matrix.Translation(Vector((x,y,z)))@Matrix.Rotation(yw,4,'Z')@Matrix.Rotation(ti,4,'Y'); p=lambda a,b,c=0:R@Vector((b*sc,c*sc,-a*sc))
    return [(p(-.21,0),p(.6,0))]+[(p(-.21,-.1),p(-.21,.1))]+[(p(.6,w),p(.88,w*.55)) for w in(-.12,0,.12)],R
def score(q,full=False):
    L,_=segs(*q); m=9; w=''
    for a,k,T_,C in F_:
        for A_,B_ in L:
            A2,B2=C@A_,C@B_; d=B2-A2
            if T_.ray_cast(A2,d.normalized(),d.length)[0]: return (-1,a,k)
            for u in np.linspace(0,1,9):
                h=T_.find_nearest(A2+d*u,.4)
                if h[0] and h[3]<m: m=h[3]; w=(a,k)
    return (m,)+tuple(w or())
rs=random.Random(2); best=(-9,);bq=None
for t in range(260):
    q=(rs.uniform(-.15,.15),rs.uniform(.17,.27),rs.uniform(1.05,1.35),rs.uniform(-1.3,1.3)+(3.1416 if rs.random()<.35 else 0),rs.uniform(-.15,.15),.82); s=score(q)
    pen=s[0]-(max(0,q[1]-.2)*.35)
    if pen>best[0]: best=(pen,)+s; bq=q; print(best,[round(v,3) for v in q],flush=True)
