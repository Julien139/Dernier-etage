import bpy, math, random, numpy as np
from mathutils import Vector, Matrix, Euler
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s=bpy.context.scene; s.render.engine='CYCLES'; s.cycles.samples=48; s.cycles.device='CPU'
    w=bpy.data.worlds.new('w'); s.world=w
def srgb(h):
    h=h.lstrip('#'); v=[int(h[i:i+2],16)/255 for i in(0,2,4)]
    return np.array([x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4 for x in v])
def mix(a,b,t): t=min(1,max(0,t)); return a*(1-t)+b*t
def smooth(a,b,x): t=min(1,max(0,(x-a)/(b-a))); return t*t*(3-2*t)
def act(o):
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active=o; return o
def freeze(o): act(o); bpy.ops.object.transform_apply(location=True,rotation=True,scale=True); return o
def ell(c,r,rot=(0,0,0),seg=24):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg,ring_count=max(6,seg*2//3),location=c,rotation=rot)
    o=bpy.context.object; o.scale=r if hasattr(r,'__len__') else (r,r,r); return freeze(o)
def box(c,s,rot=(0,0,0),bev=.02,seg=3):
    bpy.ops.mesh.primitive_cube_add(size=1,location=c,rotation=rot); o=bpy.context.object; o.scale=s; freeze(o)
    if bev:
        m=o.modifiers.new('b','BEVEL'); m.width=bev; m.segments=seg; apply(o)
    return o
def tor(c,R,r,rot=(0,0,0),sc=(1,1,1),n=32,m=10):
    bpy.ops.mesh.primitive_torus_add(major_radius=R,minor_radius=r,major_segments=n,minor_segments=m,location=c,rotation=rot); o=bpy.context.object; o.scale=sc; return freeze(o)
def from_data(v,f,name='m'):
    me=bpy.data.meshes.new(name); me.from_pydata([tuple(map(float,p)) for p in v],[],f); me.update(); o=bpy.data.objects.new(name,me); bpy.context.collection.objects.link(o); return o
def lathe(prof,c=(0,0,0),n=32,rot=(0,0,0),rad=None):
    v=[];f=[]
    for i,(r,z) in enumerate(prof):
        for k in range(n):
            a=k/n*2*math.pi; q=r*(rad(a,z) if rad else 1); v.append((q*math.cos(a),q*math.sin(a),z))
    for i in range(len(prof)-1):
        for k in range(n): a=i*n+k;b=i*n+(k+1)%n; f.append((a,b,b+n,a+n))
    o=from_data(v,f); o.location=c; o.rotation_euler=rot; return freeze(o)
def tube(pts,rad,n=10,close=True,flat=1):
    """tube le long de points, rayon variable"""
    P=[Vector(p) for p in pts]; v=[];f=[]; up=Vector((0,0,1)); prev=None
    for i,p in enumerate(P):
        t=(P[min(i+1,len(P)-1)]-P[max(i-1,0)]).normalized()
        if prev is None: x=t.cross(up); x=x if x.length>.05 else t.cross(Vector((0,1,0)))
        else: x=prev-t*prev.dot(t)
        x.normalize(); prev=x; y=t.cross(x); r=rad(i/(len(P)-1)) if callable(rad) else rad
        for k in range(n):
            a=k/n*2*math.pi; v.append(p+x*math.cos(a)*r+y*math.sin(a)*r*flat)
    for i in range(len(P)-1):
        for k in range(n): a=i*n+k;b=i*n+(k+1)%n; f.append((a,b,b+n,a+n))
    if close: f.append(tuple(range(n))[::-1]); f.append(tuple(range((len(P)-1)*n,len(P)*n)))
    return from_data(v,f)
def curve(a,b,c,n=10): # bezier quadratique
    a,b,c=map(Vector,(a,b,c)); return [(1-t)**2*a+2*t*(1-t)*b+t*t*c for t in [i/n for i in range(n+1)]]
def apply(o):
    act(o)
    for m in list(o.modifiers): bpy.ops.object.modifier_apply(modifier=m.name)
    return o
def join(L):
    L=[o for o in L if o]; bpy.ops.object.select_all(action='DESELECT')
    for o in L: o.select_set(True)
    bpy.context.view_layer.objects.active=L[0]
    if len(L)>1: bpy.ops.object.join()
    return bpy.context.object
def fuse(L,vox=.02,it=6,tris=1500,fac=.5):
    o=join(L); m=o.modifiers.new('r','REMESH'); m.mode='VOXEL'; m.voxel_size=vox; apply(o)
    m=o.modifiers.new('s','SMOOTH'); m.iterations=it; m.factor=fac; apply(o)
    n=len(o.data.polygons)*2
    if n>tris: m=o.modifiers.new('d','DECIMATE'); m.ratio=tris/n; apply(o)
    return o
def sub(o,l=1): m=o.modifiers.new('s','SUBSURF'); m.levels=l; return apply(o)
MATS={}
def material(name,rough=.8,metal=0,emit=None,strength=1):
    if name in MATS and MATS[name].name in bpy.data.materials: return MATS[name]
    m=bpy.data.materials.new(name); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']; b.inputs['Roughness'].default_value=rough; b.inputs['Metallic'].default_value=metal
    if emit is not None: b.inputs['Emission Color'].default_value=(*emit,1); b.inputs['Emission Strength'].default_value=strength
    a=m.node_tree.nodes.new('ShaderNodeVertexColor'); a.layer_name='Col'; m.node_tree.links.new(a.outputs['Color'],b.inputs['Base Color']); MATS[name]=m; return m
def paint(o,c,mat='mat',shade=True,**k):
    me=o.data
    for a in list(me.color_attributes): me.color_attributes.remove(a)
    at=me.color_attributes.new('Col','FLOAT_COLOR','POINT'); f=c if callable(c) else (lambda p,cc=(srgb(c) if isinstance(c,str) else c):cc)
    A=np.ones((len(me.vertices),4),dtype=np.float32)
    for i,v in enumerate(me.vertices): A[i,:3]=f(v.co)
    at.data.foreach_set('color',A.ravel()); me.materials.clear(); me.materials.append(material(mat,**k))
    me.polygons.foreach_set('use_smooth',[shade]*len(me.polygons)); return o
def bones(o,f):
    G={}
    for i,v in enumerate(o.data.vertices):
        for b,w in (f(v.co) if callable(f) else {f:1}).items():
            if w>.004:
                if b not in G: G[b]=o.vertex_groups.get(b) or o.vertex_groups.new(name=b)
                G[b].add([i],float(w),'REPLACE')
    return o
def ao(o,dist=.35,strength=.75,tint=(.42,.28,.36),ground=None,samples=64):
    """occlusion calculée par lancer de rayons, cuite dans les couleurs"""
    from mathutils.bvhtree import BVHTree
    me=o.data; me.update(); V=[v.co.copy() for v in me.vertices]; Nn=[v.normal.copy() for v in me.vertices]
    F=[tuple(p.vertices) for p in me.polygons]; VV=list(V)
    if ground is not None: k=len(VV); VV+= [Vector((-9,-9,ground)),Vector((9,-9,ground)),Vector((9,9,ground)),Vector((-9,9,ground))]; F=F+[(k,k+1,k+2,k+3)]
    T=BVHTree.FromPolygons(VV,F); rs=random.Random(3); D=[]
    while len(D)<samples:
        d=Vector((rs.gauss(0,1),rs.gauss(0,1),rs.gauss(0,1))); D.append(d.normalized())
    at=me.color_attributes['Col']; A=np.empty(len(V)*4,dtype=np.float32); at.data.foreach_get('color',A); A=A.reshape(-1,4); t=np.array(tint)
    for i,(p,n) in enumerate(zip(V,Nn)):
        h=0;w=0
        for d in D:
            c=d.dot(n)
            if c<0: d=-d;c=-c
            w+=c; r=T.ray_cast(p+n*.006+d*.004,d,dist)
            if r[0] is not None: h+=c*(1-(r[3]/dist)**1.5*.6)
        q=min(1,h/max(w,1e-6))*strength; A[i,:3]*=(1-q)+q*t
    at.data.foreach_set('color',A.ravel()); return o
def export(objs,path,anim=False):
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs: o.select_set(True)
    bpy.context.view_layer.objects.active=objs[0]
    for o in objs:
        if o.type=='MESH': o.data.color_attributes.active_color=o.data.color_attributes['Col']; o.data.color_attributes.render_color_index=0
    bpy.ops.export_scene.gltf(filepath=path,export_format='GLB',use_selection=True,export_yup=True,export_vertex_color='ACTIVE',export_all_vertex_colors=False,export_animations=anim,export_def_bones=anim,export_force_sampling=True,export_optimize_animation_size=True,export_texcoords=False,export_animation_mode='ACTIONS')
def tris(o): return sum(len(p.vertices)-2 for p in o.data.polygons)
