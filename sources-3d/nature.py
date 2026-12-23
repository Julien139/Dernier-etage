import json,math,numpy as np,bpy
from PIL import Image
from lib import srgb,mix,smooth
GD='/home/claude/mega/glTF/'
def acc(j,b,i):
    a=j['accessors'][i]; v=j['bufferViews'][a['bufferView']]; dt={5126:'f4',5123:'u2',5125:'u4',5121:'u1',5122:'i2',5120:'i1'}[a['componentType']]; n={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}[a['type']]; o=v.get('byteOffset',0)+a.get('byteOffset',0); st=v.get('byteStride',0); sz=np.dtype(dt).itemsize*n
    if st and st!=sz: r=np.stack([np.frombuffer(b,dt,n,o+k*st) for k in range(a['count'])])
    else: r=np.frombuffer(b,dt,a['count']*n,o).reshape(-1,n)
    r=r.astype('f8') if n>1 else r
    if n>1 and dt=='u2': r=r/65535
    if n>1 and dt=='u1': r=r/255
    return r
def prims(f):
    j=json.load(open(GD+f+'.gltf')); b=open(GD+j['buffers'][0]['uri'],'rb').read(); D={}
    for m in j['meshes']:
        for p in m['primitives']: at=p['attributes']; D[j['materials'][p['material']]['name']]=dict(p=acc(j,b,at['POSITION']),n=acc(j,b,at['NORMAL']),u=acc(j,b,at['TEXCOORD_0']),c=acc(j,b,at['COLOR_0'])[:,:3].clip(0,1) if 'COLOR_0' in at else None,i=acc(j,b,p['indices']).reshape(-1,3).astype(int))
    return D
_t={}
def sample(t,u,blur=24):
    if t not in _t: im=Image.open(GD+t+'.png').convert('RGB'); im=im.resize((im.width//blur,im.height//blur),Image.BOX); a=np.asarray(im)/255.; _t[t]=np.where(a<=.04045,a/12.92,((a+.055)/1.055)**2.4)
    a=_t[t]; h,w=a.shape[:2]; return a[(u[:,1]%1*h).astype(int).clip(0,h-1),(u[:,0]%1*w).astype(int).clip(0,w-1)]
def comps(i,n,p=None):
    r=np.arange(n)
    def f(a):
        while r[a]!=a: r[a]=r[r[a]]; a=r[a]
        return a
    for t in i:
        a=f(t[0])
        for q in t[1:]: r[f(q)]=a
    return np.array([f(k) for k in range(n)])
def deci(p,i,c,target):
    me=bpy.data.meshes.new('m'); me.from_pydata(p.tolist(),[],i.tolist()); at=me.color_attributes.new('Col','FLOAT_COLOR','POINT'); at.data.foreach_set('color',np.c_[c,np.ones(len(c))].astype('f4').ravel()); o=bpy.data.objects.new('m',me); bpy.context.collection.objects.link(o); bpy.context.view_layer.objects.active=o; o.select_set(True)
    m=o.modifiers.new('w','WELD'); m.merge_threshold=1e-4; bpy.ops.object.modifier_apply(modifier='w'); n=len(o.data.polygons)
    if target<n: m=o.modifiers.new('d','DECIMATE'); m.ratio=target/n; bpy.ops.object.modifier_apply(modifier='d')
    m=o.modifiers.new('t','TRIANGULATE'); bpy.ops.object.modifier_apply(modifier='t'); me=o.data; me.polygons.foreach_set('use_smooth',[True]*len(me.polygons)); me.update()
    P=np.array([v.co for v in me.vertices]); N=np.array([v.normal for v in me.vertices]); a=np.empty(len(P)*4,'f4'); me.color_attributes['Col'].data.foreach_get('color',a); I=np.array([q.vertices for q in me.polygons]).reshape(-1,3); bpy.data.objects.remove(o); return dict(p=P,n=N,c=a.reshape(-1,4)[:,:3],i=I)
def H(h): return np.array(srgb(h))
OUT={}
def mrg(n,m=0,r=.8,g=0): return np.tile([m,r,g],(n,1))
CELL=dict(NormalTree=(0,0),Pine=(.5,0),Flowers=(0,.5),Leaves=(.5,.5)); PAD=.004
def uvat(u,cell): x,y=CELL[cell]; return np.c_[x+PAD+u[:,0].clip(0,1)*(.5-2*PAD),y+PAD+u[:,1].clip(0,1)*(.5-2*PAD)]
def kmeans(x,k,rs):
    c=x[rs.choice(len(x),k,replace=False)]
    for _ in range(14): l=((x[:,None]-c[None])**2).sum(2).argmin(1); c=np.array([x[l==q].mean(0) if (l==q).any() else c[q] for q in range(k)])
    return c,l
def feuilles(L,cell,cols,k,keep=1,grow=1,seed=1,up=.35):
    """cartes de feuillage : garde une carte sur `keep`, l'agrandit, normales douces, dégradé de couleur"""
    rs=np.random.RandomState(seed); r=comps(L['i'],len(L['p'])); ids=np.unique(r); cen=np.array([L['p'][r==a].mean(0) for a in ids]); C,l=kmeans(cen,k,np.random.RandomState(3)); rad=np.array([np.linalg.norm(cen[l==q]-C[q],axis=1).max() for q in range(k)])
    order=rs.permutation(len(ids)); sel=set(order[:max(6,int(len(ids)/keep))].tolist()); P=[];N=[];U=[];Cc=[];I=[];n=0; y0,y1=L['p'][:,1].min(),L['p'][:,1].max(); c0,c1,c2=map(H,cols)
    for q,a in enumerate(ids):
        if q not in sel: continue
        m=np.where(r==a)[0]; mp={x:n+z for z,x in enumerate(m)}; p=cen[q]+(L['p'][m]-cen[q])*grow; u=L['u'][m]; u=u-np.floor(u.min(0)+1e-4); d=p-C[l[q]]; nn=d/(np.linalg.norm(d,axis=1)[:,None]+1e-6); nn=nn*(1-up)+np.array([0,up,0]); nn/=np.linalg.norm(nn,axis=1)[:,None]
        o=np.linalg.norm(d,axis=1)/rad[l[q]]; t=.45*(p[:,1]-y0)/(y1-y0)+.35*(nn[:,1]*.5+.5)+.25*o.clip(0,1.1)-.05+.16*(rs.rand()-.5); t=t.clip(0,1)[:,None]; col=np.where(t<.5,c0+(c1-c0)*t*2,c1+(c2-c1)*(t*2-1))*(.9+.2*rs.rand())
        for tr in L['i'][r[L['i'][:,0]]==a]: I.append([mp[x] for x in tr])
        P.append(p);N.append(nn);U.append(u);Cc.append(col);n+=len(m)
    p=np.concatenate(P); return dict(p=p,n=np.concatenate(N),c=np.concatenate(Cc),u=uvat(np.concatenate(U),cell),i=np.array(I),m=mrg(len(p),0,.72))
def put(name,d,s=1,y=0):
    d=dict(d); d['p']=d['p']*s+np.array([0,y,0]); 
    if 'm' not in d: d['m']=mrg(len(d['p']))
    OUT[name]=d; print(name,len(d['p']),len(d['i']))
def tronc(L,target,tint=None):
    c=sample('Bark_NormalTree',L['u'])*(.35+.65*L['c'])*1.25
    if tint is not None: g=c.mean(1)[:,None]; c=H(tint)*(g/g.mean())**.8
    d=deci(L['p'],L['i'],c.clip(0,1),target); d['m']=mrg(len(d['p']),0,.9); return d
V1=('#174a1a','#3f8a26','#8cc63c'); V2=('#22581c','#56982a','#a8d042'); VB=('#7a7414','#bda424','#ecd052'); VP=('#0f3f33','#2a7450','#6fb06a')
for nm,f,sc,cols,ce,k,tt,tint in(('arbre0','CommonTree_1',.72,V1,'NormalTree',7,560,None),('arbre1','CommonTree_5',.8,V2,'NormalTree',6,460,None),('bouleau0','CommonTree_3',.62,VB,'NormalTree',5,420,'#a8a090'),('pin0','Pine_1',.78,VP,'Pine',1,460,None),('pin1','Pine_3',.8,VP,'Pine',1,420,None)):
    D=prims(f); B=D['Bark_NormalTree']; L=D.get('Leaves_NormalTree') or D['Leaves_Pine']; y=-.05
    if ce=='Pine':   # normales du sapin : cône
        pass
    for suf,tg,kp,gr in(('',tt,1.5 if ce!='Pine' else 1,1.18 if ce!='Pine' else 1),('_l',70,8 if ce!='Pine' else 2.4,2.5 if ce!='Pine' else 1.35)):
        d=feuilles(L,ce,cols,k,kp,gr,2,.35)
        if ce=='Pine': q=d['p'].copy(); q[:,1]=0; q/=np.linalg.norm(q,axis=1)[:,None]+1e-6; nn=q*.8+np.array([0,.6,0]); d['n']=nn/np.linalg.norm(nn,axis=1)[:,None]
        put(nm+suf+'.f',d,sc,y); put(nm+suf,tronc(B,tg,tint),sc,y)
D=prims('Bush_Common_Flowers'); d=feuilles(D['Leaves_NormalTree'],'NormalTree',('#1c4f2c','#3f8a3a','#8cc852'),4,1.5,1.2); e=D['Flowers']; e=dict(p=e['p'],n=e['n'],c=np.ones((len(e['p']),3)),u=uvat(e['u'],'Flowers'),i=e['i'],m=mrg(len(e['p']),0,.6))
def cat(a,b): return dict(p=np.r_[a['p'],b['p']],n=np.r_[a['n'],b['n']],c=np.r_[a['c'],b['c']],u=np.r_[a['u'],b['u']],m=np.r_[a['m'],b['m']],i=np.r_[a['i'],b['i']+len(a['p'])])
put('buisson.f',d,.72,-.05); put('fleuri.f',cat(d,e),.72,-.05); put('buisson_l.f',feuilles(D['Leaves_NormalTree'],'NormalTree',('#1c4f2c','#3f8a3a','#8cc852'),4,6,2.2),.72,-.05)
for nm,f,sc in(('fleur0','Flower_3_Single',.42),('fleur1','Flower_4_Single',.36),('fleur2','Plant_7',.8),('trefle','Clover_1',.45),('fougere','Fern_1',.24),('plante','Plant_1',.55)):
    D=prims(f); r=None
    for mt,L in D.items():
        c=np.ones((len(L['p']),3)) if L['c'] is None else .35+.65*L['c']; ce='Flowers' if mt=='Flowers' else 'Leaves'; nn=L['n']*.4+np.array([0,.6,0]); nn/=np.linalg.norm(nn,axis=1)[:,None]; q=dict(p=L['p'],n=nn,c=c,u=uvat(L['u'],ce),i=L['i'],m=mrg(len(c),0,.7)); r=cat(r,q) if r else q
    put(nm+'.f',r,sc)
for nm,f,sc,c0,c1 in(('herbe0','Grass_Common_Short',.42,'#3f8a2a','#b9e25e'),('herbe1','Grass_Wispy_Tall',.46,'#5b9a34','#dcec86')):
    L=prims(f)['Grass']; r=comps(L['i'],len(L['p'])); ids=np.unique(r); y=L['p'][:,1]/L['p'][:,1].max()
    if len(ids)>14: ids=np.random.RandomState(2).permutation(ids)[:13]
    m=np.isin(r,ids); ix=np.cumsum(m)-1; I=L['i'][m[L['i'][:,0]]]; t=y.clip(0,1)[:,None]; c=H(c0)*.55*(1-t)+H(c1)*t; d=deci(L['p'][m],ix[I],c[m],44 if nm=='herbe0' else 56); d['n']=np.tile([0,1.,0],(len(d['p']),1)); d['m']=mrg(len(d['p']),0,.75); put(nm,d,sc)
for nm,f,sc in(('pierre0','Rock_Medium_1',.42),('pierre1','Rock_Medium_2',.42),('pierre2','Rock_Medium_3',.42)):
    L=list(prims(f).values())[0]; c=sample('Rocks_Diffuse',L['u'],32); g=c.mean(1)[:,None]; w=(L['n'][:,1:2]).clip(0,1)**3; c=(g*np.array([1.25,1.18,1.08])*1.6).clip(0,1)*(1-w*.55)+H('#5f8f3a')*w*.55; put(nm,dict(p=L['p'],n=L['n'],c=c,i=L['i'],m=mrg(len(c),0,.9)),sc)
L=list(prims('Mushroom_Common').values())[0]; put('champi',dict(p=L['p'],n=L['n'],c=sample('Mushrooms',L['u'],32),i=L['i'],m=mrg(len(L['p']),0,.6)),.8)
np.save('pk/nature.npy',OUT,allow_pickle=True)
# ---- atlas de feuillage
from scipy import ndimage
A=np.zeros((1024,1024,4),'f4')
for t,ce in(('Leaves_NormalTree_C','NormalTree'),('Leaf_Pine_C','Pine'),('Flowers','Flowers'),('Leaves','Leaves')):
    im=Image.open(GD+t+'.png').convert('RGBA').resize((504,504),Image.LANCZOS); a=np.asarray(im).astype('f4')
    if ce in('NormalTree','Pine'):
        a=a.copy(); l=np.asarray(Image.open(GD+('Leaves_NormalTree' if ce=='NormalTree' else 'Leaf_Pine')+'.png').convert('RGBA').resize((504,504),Image.LANCZOS)).astype('f4'); g=l[...,:3].mean(2); a[...,:3]=np.clip(g/np.percentile(g[a[...,3]>200],80),.55,1)[...,None]*255; h=np.linspace(1.0,.88,504)[:,None,None]; a[...,:3]*=h
    idx=ndimage.distance_transform_edt(a[...,3]<200,return_distances=False,return_indices=True); a[...,:3]=a[...,:3][idx[0],idx[1]]
    x,y=CELL[ce]; A[int(y*1024)+4:int(y*1024)+508,int(x*1024)+4:int(x*1024)+508]=a
Image.fromarray(A.clip(0,255).astype('u1')).save('pk/feuillage.webp',quality=88,exact=True,alpha_quality=90,method=6)
import os; print('atlas',os.path.getsize('pk/feuillage.webp'))
