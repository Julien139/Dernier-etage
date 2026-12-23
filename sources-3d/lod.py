import bpy,sys,glob,os
from lib import tris
def go(n,target):
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=f'jeu/{n}.glb'); L=[o for o in bpy.data.objects if o.type=='MESH']; bpy.ops.object.select_all(action='DESELECT')
    for o in L: o.select_set(True)
    bpy.context.view_layer.objects.active=L[0]
    if len(L)>1: bpy.ops.object.join()
    o=bpy.context.view_layer.objects.active; t0=tris(o); m=o.modifiers.new('w','WELD'); m.merge_threshold=.0006; bpy.ops.object.modifier_apply(modifier='w'); m=o.modifiers.new('d','DECIMATE'); m.ratio=min(1,target/tris(o)); bpy.ops.object.modifier_apply(modifier='d')
    if o.data.color_attributes: o.data.color_attributes.active_color_index=0; o.data.color_attributes.render_color_index=0
    os.makedirs('lod',exist_ok=True); bpy.ops.export_scene.gltf(filepath=f'lod/{n}.glb',export_format='GLB',use_selection=True,export_vertex_color='ACTIVE',export_all_vertex_colors=False,export_texcoords=False,export_animations=False); print('LOD',n,t0,tris(o),flush=True)
IDS='radis navet haricot menthe courge tambour fraise nenuphar mais piment melon givre lune orage'.split()
if 'tout' in sys.argv:
  for k in IDS:
    for s,t in((1,500),(2,760),(3,1000)): go(f'{k}{s}',t)
for k,t in(('tas',320),('sauvage',260),('buissonb',300),('broussaille',260),('labour',120),('friche',110)): go(k,t)
