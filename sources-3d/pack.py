import json,struct,glob,os,numpy as np
def acc(j,b,i):
    a=j['accessors'][i]; v=j['bufferViews'][a['bufferView']]; dt={5126:'<f4',5123:'<u2',5125:'<u4',5121:'u1'}[a['componentType']]; n={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}[a['type']]; o=v.get('byteOffset',0)+a.get('byteOffset',0); r=np.frombuffer(b,dt,a['count']*n,o).reshape(-1,n); return (r/65535. if dt=='<u2' else r/255. if dt=='u1' else r.astype('f8')) if n>1 else r
def glb(f):
    b=open(f,'rb').read(); n=struct.unpack('<I',b[12:16])[0]; j=json.loads(b[20:20+n]); B=b[28+n:]; Q=[];k=0
    assert len(j['nodes'])==1 and not any(x in j['nodes'][0] for x in('translation','rotation','scale','matrix')),(f,j['nodes'])
    for p in j['meshes'][0]['primitives']:
        P=acc(j,B,p['attributes']['POSITION']); N=acc(j,B,p['attributes']['NORMAL']); C=acc(j,B,p['attributes']['COLOR_0'])[:,:3]; I=acc(j,B,p['indices']).ravel().astype(int)+k; m=j['materials'][p['material']]; pb=m.get('pbrMetallicRoughness',{}); e=max(m.get('emissiveFactor',[0]))*m.get('extensions',{}).get('KHR_materials_emissive_strength',{}).get('emissiveStrength',1)
        Q.append((P,N,C,np.tile([pb.get('metallicFactor',1),pb.get('roughnessFactor',1),e],(len(P),1)),I)); k+=len(P)
    return dict(p=np.concatenate([q[0] for q in Q]),n=np.concatenate([q[1] for q in Q]),c=np.concatenate([q[2] for q in Q]),m=np.concatenate([q[3] for q in Q]),i=np.concatenate([q[4] for q in Q]).reshape(-1,3))
def weld(d):
    q=[np.round(d['p']/np.abs(d['p']).max()*32767),np.round(d['n']*127),np.round(np.sqrt(d['c'].clip(0,1))*255),np.round(np.c_[d['m'][:,:2],d['m'][:,2]/4].clip(0,1)*255)]
    if 'u' in d: q.append(np.round(d['u']*65535))
    a=np.concatenate(q,1); _,ix,inv=np.unique(a,axis=0,return_index=True,return_inverse=True); inv=inv.ravel(); 
    # ordre de première apparition dans l'index : meilleur cache
    I=inv[d['i'].ravel()]; u,f=np.unique(I,return_index=True); o=u[np.argsort(f)]; mp=np.full(len(ix),-1); mp[o]=np.arange(len(o)); s=ix[o]; I=mp[I].reshape(-1,3); I=I[(I[:,0]!=I[:,1])&(I[:,1]!=I[:,2])&(I[:,0]!=I[:,2])]
    return [x[s] for x in q],I
OUT={}
def add(n,d):
    q,I=weld(d); s=float(np.abs(d['p']).max()); v=len(q[0]); OUT[n]=(v,I,s,q)
for f in sorted(glob.glob('jeu/*.glb')):
    n=os.path.basename(f)[:-4]
    if n in('odile',): continue
    add(n,glb(f))
for f in sorted(glob.glob('lod/*.glb')): add(os.path.basename(f)[:-4]+'_l',glb(f))
for n,d in np.load('pk/nature.npy',allow_pickle=True).item().items(): add(n,d)
H={};B=bytearray()
SEEN={}
def put(a,t):
    global B
    k=np.asarray(a).astype(t).tobytes()
    if k in SEEN: return SEEN[k]
    while len(B)%4: B.append(0)
    o=len(B); B+=k; SEEN[k]=o; return o
for n,(v,I,s,q) in OUT.items(): H[n]=[v,I.size,round(s,5),put(q[0],'<i2'),put(q[1],'i1'),put(q[2],'u1'),put(q[3],'u1'),put(I.ravel(),'<u2'),put(q[4],'<u2') if len(q)>4 else -1]; assert v<65536
while len(B)%4: B.append(0)
bin2=open('pk/feuillage.webp','rb').read(); img=len(B); B+=bin2
while len(B)%4: B.append(0)
js=json.dumps(dict(asset=dict(version='2.0',generator='Dernier étage'),extras=dict(m=H,atlas=[img,len(bin2)])),separators=(',',':')).encode(); js+=b' '*(-len(js)%4)
open('pk/modeles.glb','wb').write(struct.pack('<4sII',b'glTF',2,28+len(js)+len(B))+struct.pack('<I4s',len(js),b'JSON')+js+struct.pack('<I4s',len(B),b'BIN\0')+bytes(B))
print(len(H),'modèles',os.path.getsize('pk/modeles.glb')/1e6,'Mo'); print({k:h[1]//3 for k,h in H.items() if h[1]>9000})
