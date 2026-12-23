import mhbase3
from mhbase3 import *
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
from mathutils import noise, Quaternion
reset()
# ---------- animations source
bpy.ops.import_scene.gltf(filepath='/home/claude/kk/adv/addons/kaykit_character_pack_adventures/Characters/gltf/Rogue.glb')
src=[o for o in bpy.data.objects if o.type=='ARMATURE'][0]
for o in list(bpy.data.objects):
    if o.type!='ARMATURE': bpy.data.objects.remove(o,do_unlink=True)
if src.animation_data:
    for t in list(src.animation_data.nla_tracks): src.animation_data.nla_tracks.remove(t)
KEEP={'Idle':'Repos','Walking_A':'Marche','Running_A':'Course','1H_Melee_Attack_Slice_Horizontal':'Coup','2H_Melee_Attack_Chop':'Beche','Use_Item':'Arrose','PickUp':'Cueille','Hit_A':'Touche','2H_Melee_Attack_Spinning':'Toupie','Cheer':'Joie','Death_A':'KO','Interact':'Agit'}
SA={KEEP[a.name]:a for a in bpy.data.actions if a.name in KEEP and KEEP[a.name] not in('Coup','Beche','Toupie','Arrose')}
# ---------- anatomie
P,F,G=odile_base(); S=.8186; P[:,2]+=S; HS=1.30; pv=np.array([0,-.03,.625+S])
k=np.array([smooth(.60+S,.665+S,z) for z in P[:,2]])[:,None]; P=pv*k+(P-pv)*(1+(HS-1)*k)+(P*0) if False else np.where(k>0,P+(pv+(P-pv)*HS-P)*k,P)
_e={s:P[sorted({i for f,g in zip(F,G) if g==f'helper-{s}-eye' for i in f})] for s in 'lr'}; EK=1.38
for s in 'lr':
    c_=(_e[s].min(0)+_e[s].max(0))/2; d_=np.hypot(P[:,0]-c_[0],(P[:,2]-c_[2])*1.15); k_=np.array([1-smooth(.024,.062,x) for x in d_])*(P[:,1]<-.05)*(P[:,2]>1.3)*np.array([smooth(.006,.02,abs(x)) for x in P[:,0]]); P[:,0]=c_[0]+(P[:,0]-c_[0])*(1+(EK-1)*k_*.86); P[:,2]=c_[2]+(P[:,2]-c_[2])*(1+(EK-1)*k_)
_z0=((_e['l'].min(0)+_e['l'].max(0))/2)[2]
for i,(x,y,z) in enumerate(P):
    if y<.02 and z<_z0 and z>_z0-.2 and abs(x)<.12:
        dz=_z0-z; f_=smooth(_z0-.19,_z0-.135,z)*smooth(.02,-.04,y); P[i][2]=z+.13*max(0,dz-.03)*f_
        zz=P[i][2]; mzz=_z0-.0805
        for s in(-1,1): g_=math.exp(-(((x-s*.031)/.012)**2+((zz-mzz)/.011)**2))*smooth(-.03,-.07,y); P[i][2]+=.0016*g_
sk=json.load(open(D+'rigs/default.mhskel')); J=lambda n,e='head':Vector(P[sk['joints'][n+'____'+e]].mean(0))
WM={}
def mapb(b):
    s='.'+b[-1].lower() if b.endswith(('.L','.R')) else ''; n=b[:-2] if s else b
    if n in('root','pelvis','spine05','spine04'): return 'hips'
    if n=='spine03': return 'spine'
    if n in('spine02','spine01','breast'): return 'chest'
    if n in('clavicle','shoulder01'): return 'clav'+s
    if n.startswith('upperarm'): return 'upperarm'+s
    if n.startswith('lowerarm'): return 'lowerarm'+s
    if n=='wrist' or n.startswith('metacarpal'): return 'hand'+s
    if n.startswith('finger'): return 'f'+n[6]+('a' if n[-1]=='1' else 'b')+s
    if n.startswith('neck'): return 'neck'
    if n.startswith('upperleg'): return 'upperleg'+s
    if n.startswith('lowerleg'): return 'lowerleg'+s
    if n=='foot': return 'foot'+s
    if n.startswith('toe'): return 'toes'+s
    return 'head'
W=[{} for _ in P]
for b,L in json.load(open(D+'rigs/default_weights.mhw'))['weights'].items():
    for i,w in L: W[i][mapb(b)]=W[i].get(mapb(b),0)+w
for q in W:
    t=sum(q.values()) or 1
    for b in q: q[b]/=t
# ---------- outils
PARTS=[]
def grab(faces,cols=None):
    ids=sorted({i for f in faces for i in f}); m={i:k for k,i in enumerate(ids)}; o=from_data(P[ids],[[m[i] for i in f] for f in faces]); wt([W[i] for i in ids],o); return o
def wt(L,o):
    o.vertex_groups.clear()
    for i,q in enumerate(L):
        for b,w in q.items():
            if w>.003: (o.vertex_groups.get(b) or o.vertex_groups.new(name=b)).add([i],float(w),'REPLACE')
    return o
def getw(o): n=[g.name for g in o.vertex_groups]; return [{n[g.group]:g.weight for g in v.groups} for v in o.data.vertices]
def push(o,f):
    me=o.data; N=[v.normal.copy() for v in me.vertices]
    for v,n in zip(me.vertices,N): v.co+=n*(f(v.co) if callable(f) else f)
    me.update(); return o
def smoothv(o,it,fac=.5,keep=None):
    m=o.modifiers.new('s','SMOOTH'); m.iterations=it; m.factor=fac; return apply(o)
def bvh(o): return BVHTree.FromPolygons([v.co.copy() for v in o.data.vertices],[tuple(p.vertices) for p in o.data.polygons])
def near(o,ref,cache={}):
    k=ref.name
    if k not in cache:
        t=KDTree(len(ref.data.vertices)); [t.insert(v.co,i) for i,v in enumerate(ref.data.vertices)]; t.balance(); cache[k]=(t,getw(ref))
    t,w=cache[k]; return wt([w[t.find(v.co)[1]] for v in o.data.vertices],o)
def out(o): PARTS.append(o); return o
SKN,SKR,SKS=srgb('#f0ab8f'),srgb('#e5705c'),srgb('#cd8064'); MO,MO2,MO3=srgb('#dd9a2c'),srgb('#b06f1a'),srgb('#efb851'); TE,TE2,CR=srgb('#1f9a93'),srgb('#0d5f63'),srgb('#f7ead2')
HA,HA2,HA3=srgb('#9a3c1c'),srgb('#571d0e'),srgb('#cc6a34'); NA,NA2=srgb('#2a4a7c'),srgb('#152848'); LE,LE2=srgb('#80502f'),srgb('#4a2a18')
fz=lambda p,s,x=0:noise.noise(Vector((p.x*s+x,p.y*s,p.z*s)))
# ---------- peau : tête, cou, avant-bras
wr={s:J('wrist.'+s.upper()) for s in 'lr'}; el={s:J('lowerarm01.'+s.upper()) for s in 'lr'}
def tarm(p):
    s='l' if p[0]>0 else 'r'; d=wr[s]-el[s]; return (Vector(p)-el[s]).dot(d)/d.dot(d)
def isarm(i): return sum(w for b,w in W[i].items() if b[:4] in('lowe','hand') and 'arm' in b or b[:4]=='hand' or b[0]=='f' and b[1] in '12345')
bodyF=[f for f,g in zip(F,G) if g=='body']; NZ=J('neck01').z
headF=[f for f in bodyF if min(P[i][2] for i in f)>NZ-.075 and max(abs(P[i][0]) for i in f)<.125]
armF=[f for f in bodyF if all(isarm(i)>.4 and .12<tarm(P[i])<1.1 for i in f)]
eyeC={}
for s in 'lr':
    ii=sorted({i for f,g in zip(F,G) if g==f'helper-{s}-eye' for i in f}); q=P[ii]; c=(q.min(0)+q.max(0))/2; eyeC[s]=(Vector(c),(q.max(0)-q.min(0))[2]/2)
E,ER=eyeC['l']; EZ=E.z; print('oeil',E,ER)
head=grab(headF)
_ez=E.z
def msk(p):
    if p.y>-.03: return 0
    e=min(math.hypot((p.x-s*E.x),(p.z-_ez)*(1.05 if p.z>_ez else 1.5)) for s in(-1,1)); m=smooth(.030,.041,e); m*=1-math.exp(-((p.x/.046)**2+((p.z-(_ez-.08))/.026)**2)**2); return m*(1-.75*math.exp(-((p.x/.02)**2+((p.z-(_ez-.035))/.02)**2)**2))
nbr={}
for e_ in head.data.edges: a_,b_=e_.vertices; nbr.setdefault(a_,[]).append(b_); nbr.setdefault(b_,[]).append(a_)
mk=[msk(v.co) for v in head.data.vertices]; co=[v.co.copy() for v in head.data.vertices]
for _ in range(16):
    co=[c.lerp(sum((co[j] for j in nbr[i]),Vector())/len(nbr[i]),.55*mk[i]) if mk[i]>.01 and i in nbr else c for i,c in enumerate(co)]
for v,c in zip(head.data.vertices,co): v.co=c
head.data.update(); HB=bvh(head)
def front(x,z,B=None,off=0,y0=-.6):
    r=(B or HB).ray_cast(Vector((x,y0,z)),Vector((0,1,0))); return (r[0].y if r[0] else 0)-off
MZ=J('oris05','tail').z if 'oris05____tail' in sk['joints'] else EZ-.07
lips=[(MZ)]
prof=[(z,front(0,z)) for z in np.linspace(EZ-.13,EZ,66)]
# commissure des lèvres : creux du profil sous le nez
nose=min(prof,key=lambda q:q[1]); mz=max([q for q in prof if EZ-.105<q[0]<nose[0]-.018],key=lambda q:q[1]+0*q[0])[0]
cand=[q for q in prof if nose[0]-.05<q[0]<nose[0]-.016]; print('nez',nose,'MZ',MZ,[(round(a-EZ,4),round(b,4)) for a,b in prof[::3]])
mc=[P[i] for i in range(len(P)) if False]
MO0=MZ
def skin(p):
    c=SKN; c=mix(c,SKS,.35*smooth(EZ-.09,EZ-.14,p.z)*smooth(-.02,-.1,p.y)*0+.3*smooth(EZ-.12,EZ-.16,p.z))
    if p.y<-.03:
        for s in(-1,1): c=mix(c,SKR,.62*math.exp(-(((p.x-s*.058)/.024)**2+((p.z-(EZ-.047))/.018)**2)))
        c=mix(c,SKR,.45*math.exp(-((p.x/.012)**2+((p.z-nose[0])/.01)**2)))
        for s in(-1,1): c=mix(c,srgb('#c4785a'),.3*math.exp(-(((p.x-s*E.x)/.028)**2+((p.z-(EZ+.022))/.007)**2)))
        dx=9; up=.0062*(1-dx**2.2)*(1-.28*math.exp(-(p.x/.0035)**2)); lo=.0088*(1-dx**2.4); dz=p.z-MO0-.002*dx*dx
        if dx<1.05: m=smooth(up+.0016,up-.0008,dz)*smooth(-lo-.0018,-lo+.0008,dz)*smooth(1.05,.9,dx); c=mix(c,srgb('#d0605a'),.62*m); c=mix(c,srgb('#8a3a34'),.55*math.exp(-(dz/.0011)**2)*smooth(1.04,.92,dx))
        q=fz(p,230); c=mix(c,srgb('#c07a50'),.6*smooth(.42,.6,q)*math.exp(-(((abs(p.x)-.036)/.028)**2+((p.z-(EZ-.041))/.013)**2)))
    return c
paint(head,skin,'peau',rough=.58)
_ids=sorted({i for f in headF for i in f}); Q0=mhbase3.P0; m0=np.array([Q0[i] for i in sk['joints']['oris05____tail']]).mean(0) if 'oris05____tail' in sk['joints'] else None
_ey=Q0[sorted({i for f,g in zip(F,G) if g=='helper-l-eye' for i in f})].mean(0); _rs=[i for i in _ids if abs(Q0[i][0])<.002 and _ey[2]-.09<Q0[i][2]<_ey[2]-.035]
fyz=sorted((Q0[i][2],Q0[i][1]) for i in _rs); LZ=_ey[2]-.0578; LY=min(Q0[i][1] for i in _ids if abs(Q0[i][0])<.012 and abs(Q0[i][2]-LZ)<.008)
_at=head.data.color_attributes['Col']; _c=np.empty(len(_ids)*4,dtype=np.float32); _at.data.foreach_get('color',_c); _c=_c.reshape(-1,4)
for k_,i in enumerate(_ids):
    x,y,z=Q0[i]; dx=abs(x)/.0235; dz=z-LZ-.0012*dx*dx
    if dx<1.15 and abs(dz)<.02 and y<LY+.022:
        up=.0066*max(0,1-dx**2.2)+.0006; lo=.0092*max(0,1-dx**2.4)+.0006; mm=smooth(up+.0016,up-.0006,dz)*smooth(-lo-.0018,-lo+.0006,dz)*smooth(1.08,.94,dx); _c[k_,:3]=mix(_c[k_,:3],srgb('#cf5f58'),.72*mm); _c[k_,:3]=mix(_c[k_,:3],srgb('#5a1d1f'),.9*smooth(LY+.0095,LY+.0125,y)*mm)
_at.data.foreach_set('color',_c.ravel()); out(head)
_t=[f for f,g in zip(F,G) if g=='helper-upper-teeth']; out(paint(bones(grab(_t),'head') or grab(_t),'#fff8ef','eclat',rough=.25))
out(paint(grab(armF),lambda p:mix(SKN,SKR,.12+.15*fz(p,20)),'peau'))
# yeux
for s in 'lr':
    c,r=eyeC[s]; sg=1 if s=='l' else -1; n,m=26,16; v=[];f=[];C=[]
    tilt=Euler((0,0,sg*.04)).to_matrix()
    for j in range(m+1):
        a=j/m*2.0
        for k in range(n): b=k/n*2*math.pi; bul=1+.055*smooth(.55,.0,a); d=Vector((math.sin(a)*math.cos(b),-math.cos(a)*bul,math.sin(a)*math.sin(b))); v.append(c+tilt@Vector((d.x*r*.95,d.y*r*.80-r*.0,d.z*r)))
        ir=.78; t=a/ir
        for k in range(n):
            b=k/n*2*math.pi
            if a<.34: q=srgb('#120a08')
            elif a<ir: q=mix(mix(srgb('#4a2a12'),srgb('#a9692b'),smooth(.3,.8,t)*(.6+.4*math.sin(b*9)**2)),srgb('#1f0f08'),smooth(.82,1,t)); q=mix(q,srgb('#d99a4a'),.45*smooth(.1,-1,math.sin(b))*smooth(1,.6,t)); q=q*mix(.45,1.1,smooth(.7,-.4,math.sin(b)))
            else: q=mix(srgb('#f6efe8'),srgb('#cfa99a'),smooth(.9,1.5,a)); q=q*mix(.62,1,smooth(.75,.25,math.sin(b)*math.sin(a)))
            C.append(q)
    for j in range(m):
        for k in range(n): a=j*n+k;b=j*n+(k+1)%n; f.append((a,b,b+n,a+n))
    o=from_data(v,f); it=iter(C); out(bones(paint(o,lambda p,it=it:next(it),'oeil',rough=.08),'head'))
    hl=c+tilt@Vector((-.27*r,-.80*r,.33*r)); out(bones(paint(ell(hl,(r*.17,r*.05,r*.2),(0,0,0),12),'#ffffff','eclat',rough=.2,emit=(1,1,1),strength=.7),'head'))
    hl=c+tilt@Vector((.27*r,-.81*r,-.24*r)); out(bones(paint(ell(hl,(r*.07,r*.05,r*.08),(0,0,0),8),'#ffe9d2','eclat'),'head'))
for n in ('1','2'):
    for s in 'lr':
        L=[f for f,g in zip(F,G) if g==f'helper-{s}-eyelashes-{n}']
        if L and np.mean([P[i][2] for f in L for i in f])>EZ: o=grab(L); bones(o,'head'); out(paint(o,'#2a120c','cils',rough=.8))
# trait de cil supérieur + sourcils
for s in(-1,1):
    pts=[]
    for i in range(9): t=i/8; x=s*(.021+.05*t); z=EZ+.0475+.0125*math.sin(math.pi*(.1+.68*t))-.005*t; pts.append((x,front(x,z,off=.0012),z))
    out(bones(paint(tube(pts,lambda t:.0052*(math.sin(math.pi*(.16+.8*t))**.7),8,True,.6),lambda p:mix(HA2,HA,.35+.4*fz(p,300)),'cheveux',rough=.5),'head'))
# ---------- cheveux
R3=random.Random(8); HN=lambda p,o:(lambda q:q[0]+q[1]*o)(HB.find_nearest(p))
hy=[-.17,-.125,-.085,-.06,-.035,.0,.04,.12]; hzv=[.768,.765,.745,.715,.70,.672,.64,.628]
sc=lambda z:pv[2]+(z+S-pv[2])*HS
hl=lambda y:float(np.interp(y,[v*HS for v in hy],[sc(z) for z in hzv]))
scalpF=[f for f in headF if all(P[i][2]>hl(P[i][1])-.002 for i in f)]
ears=[i for i in range(len(P)) if False]
sp=grab([f for f in scalpF if not(all(abs(P[i][0])>.083 and P[i][2]<EZ+.03 for i in f))]); smoothv(sp,5); push(sp,.0095); bones(sp,'head')
hc=lambda p:mix(mix(HA2,HA,.55+.45*smooth(-.2,.35,fz(Vector((p.x*1.2,p.y*.35,p.z*1.2)),62))),HA3,.65*smooth(.15,.5,fz(Vector((p.x,p.y*.25,p.z)),105)))
out(paint(sp,hc,'cheveux'))
bunC=Vector((0,.108,sc(.672))); ST=[]
def strand(a,b,mid,r,fl=.45,lift=.012,n=9,tip=.5):
    pts=[]
    for i in range(n+1):
        t=i/n; p=(1-t)**2*a+2*t*(1-t)*mid+t*t*b; q=HB.find_nearest(p); h=q[0]+q[1]*(lift*(.55+.6*math.sin(math.pi*min(1,t*1.1)))); w=smooth(.72,1,t); pts.append(h*(1-w)+p*w)
    ST.append(tube(pts,lambda t:r*(math.sin(math.pi*(.12+.8*t))**.6)*(1-tip*t),7,True,fl))
for s in(-1,1):
    for i in range(17):
        u=i/16; y=(-.105+.15*u)*HS; z=hl(y)+.006+.004*R3.random(); x=s*(.075 if y<-.03 else .08-.02*smooth(.02,.06,y)); a=HB.find_nearest(Vector((x,y,z)))[0]; b=bunC+Vector((s*.012*R3.random(),-.018,.018-.045*u)); mid=Vector((s*(.105-.02*u),.03+.02*u,(a.z+b.z)/2+.012)); strand(a,b,mid,.0115+.003*R3.random(),.5,.013)
    for i in range(6): # au-dessus de l'oreille, sous la casquette
        y=(-.09+.028*i)*HS; a=HB.find_nearest(Vector((s*.1,y+.018,sc(.752)+.004*i)))[0]; strand(a,bunC+Vector((s*.02,-.015,.02)),Vector((s*.112,.045,sc(.715))),.0135,.5,.016)
out(bones(paint(join(ST),hc,'cheveux'),'head')); ST=[]
FR=[]
def lock(a,b,c,r,fl=.36): FR.append(tube(curve(a,b,c,10),lambda t:r*(math.sin(math.pi*(.2+.76*t))**.75)+.0004,8,True,fl))
for x0,x1,z1,r in((.022,-.012,.733,.0135),(.02,-.03,.729,.015),(.014,-.046,.722,.0155),(.006,-.059,.711,.0145),(-.006,-.069,.698,.0125),(-.02,-.075,.683,.0105),(.026,.006,.739,.0125),(.028,.022,.736,.0135),(.03,.039,.729,.0145),(.034,.054,.717,.0145),(.04,.066,.702,.0125),(.046,.074,.686,.0105)):
    X=x1*HS; Z=sc(z1); Y=min(front(X,Z),-.03) if abs(X)<.074*HS else -.075; A=Vector((x0*HS,front(x0*HS,sc(.757))+.004,sc(.759))); M_=Vector((X*.72,min(front(X*.72,sc(.75)),A.y)-.009,sc(.754))); lock(A,M_,Vector((X,Y-.0055,Z)),r*HS)
for s in(-1,1):
    [lock(Vector((s*(.069-.002*i)*HS,-.074+.014*i,sc(.752))),Vector((s*(.088-.001*i)*HS,-.112+.017*i,sc(.697-.004*i))),Vector((s*(.0665+.003*i)*HS,-.116+.013*i,sc(.632+.012*((i*2)%3)))),.0088) for i in range(3)]; lock(Vector((s*.069*HS,-.05,sc(.75))),Vector((s*.093*HS,-.07,sc(.69))),Vector((s*.074*HS,-.085,sc(.642))),.0115)
    lock(Vector((s*.045,.06,sc(.64))),Vector((s*.062,.075,sc(.615))),Vector((s*.05,.062,sc(.585))),.007)
out(bones(paint(join(FR),hc,'cheveux'),'head'))
bu=[ell(bunC+Vector((0,.012,0)),(.036,.032,.036))]
for k in range(4): a0=k*1.57; bu.append(tube([bunC+Vector((math.cos(a0+q*.42)*(.036-.0025*q),.004+.0062*q,math.sin(a0+q*.42)*(.036-.0025*q))) for q in range(9)],lambda t:.0145*math.sin(math.pi*(.2+.7*t)),8))
out(bones(paint(join(bu),hc,'cheveux'),'head')); out(bones(paint(tor(bunC+Vector((0,-.012,0)),.03,.0075,(1.57,0,0),n=22,m=8),TE,'tissu',rough=.9),'head'))
# ---------- casquette
cz=sc(.752); rr=[]
for k in range(24):
    a=k/24*6.283; q=HB.ray_cast(Vector((math.cos(a)*.5,-.03+math.sin(a)*.5,cz)),Vector((-math.cos(a),-math.sin(a),0))); rr.append(q[0] or Vector((0,0,0)))
x0=max(p.x for p in rr); y0,y1=min(p.y for p in rr),max(p.y for p in rr); rx=x0+.013; ry=(y1-y0)/2+.014; cy=(y0+y1)/2; print('tour de tête',rx,ry,cy)
def capo(prof,n=56,tl=-.13,m=None):
    o=lathe(prof,(0,0,0),n,(0,0,0),m)
    for q in o.data.vertices:
        p=q.co; x,y,z=p; z+=.012*smooth(-.2,1,y)*z*8*0; p.x=x*rx; p.y=y*ry; p.y,p.z=p.y*math.cos(tl)-z*math.sin(tl)*1, z*math.cos(tl)+p.y*math.sin(tl); p.y+=cy; p.z+=cz+.004
    return o
cr=capo([(1.0,.012),(1.05,.02),(1.17,.034),(1.225,.05),(1.18,.067),(.97,.081),(.62,.09),(.3,.094),(0,.095)],m=lambda a,z:1+.012*math.cos(a*8)+.012*math.sin(a*3+1)); cr=sub(cr,1)
out(bones(paint(cr,lambda p:mix(NA,NA2,max(.7*smooth(.955,1,abs(math.cos(math.atan2(p.y-cy,p.x)*4))),.5*smooth(cz+.05,cz+.018,p.z))+.12*fz(p,90)),'tissu'),'head'))
out(bones(paint(capo([(1.005,-.016),(1.045,-.014),(1.055,.012),(1.03,.017),(1.0,.015)]),lambda p:mix(NA2,NA,.25+.15*fz(p,120)),'tissu'),'head'))
v=[];f=[];n=22
for j in range(7):
    for i in range(n+1):
        a=math.pi*(1.17+.66*i/n); e=math.sin(math.pi*i/n)**.55; q=1.03+.52*(j/6)*e; zz=-.008-.021*(j/6)**1.5*e; x,y=math.cos(a)*q*rx,math.sin(a)*q*ry; tl=-.13; v.append((x,y*math.cos(tl)-zz*math.sin(tl)+cy,zz*math.cos(tl)+y*math.sin(tl)+cz+.004-.010*math.cos(a)**2*(1+j/6)))
for j in range(6):
    for i in range(n): a=j*(n+1)+i; f.append((a,a+1,a+n+2,a+n+1))
vi=from_data(v,f); m=vi.modifiers.new('s','SOLIDIFY'); m.thickness=.0055; m.offset=0; m=vi.modifiers.new('b','SUBSURF'); m.levels=1; apply(vi); out(bones(paint(vi,NA2*.9,'cuir',rough=.4),'head'))
CB=bvh(cr); py=CB.ray_cast(Vector((0,-.6,cz+.052)),Vector((0,1,0)))[0]
if py: out(bones(paint(lathe([(0,0),(.0155,0),(.0165,.003),(.0125,.0055),(0,.006)],py+Vector((0,-.001,0)),20,(1.72,0,0)),'#f2c14e','laiton',rough=.28,metal=.85),'head'))
# ---------- combinaison, à partir de l'enveloppe ajustée du corps
tF=[f for f,g in zip(F,G) if g=='helper-tights']; anZ=J('foot.L').z
def okc(i):
    p=P[i]
    if p[2]>NZ+.022 or p[2]<anZ+.105: return False
    return not(isarm(i)>.35 and tarm(p)>.30)
cl=grab([f for f in tF if all(okc(i) for i in f)]); 
for q in cl.data.vertices: q.co.y=q.co.y if q.co.y<0 else q.co.y
smoothv(cl,5); cl=sub(cl,1); WZ=J('spine04').z+.055
def loose(p):
    if abs(p.x)>.17 and p.z>WZ+.12: return .0125
    if p.z>WZ: return .0095+.013*math.exp(-((p.z-WZ-.05)/.035)**2)
    return .0105+.012*smooth(WZ-.05,WZ-.35,p.z)+.007*math.exp(-((p.z-(anZ+.13))/.05)**2)
push(cl,loose); smoothv(cl,4)
KZ=J('lowerleg01.L').z
def pli(p):
    e=.0
    e+=.0042*math.sin(p.z*150+fz(p,14)*5+math.atan2(p.y,abs(p.x)-.12)*1.3)*(math.exp(-((p.z-KZ)/.07)**2)+.9*math.exp(-((p.z-anZ-.15)/.055)**2))*(p.z<WZ)
    e+=.0034*math.sin(p.z*170+fz(p,16)*5+p.x*20)*math.exp(-((p.z-WZ-.05)/.05)**2)
    e+=.0036*math.sin((abs(p.x)*1.0-p.z)*105+fz(p,18)*4)*smooth(.2,.27,abs(p.x))*(p.z>WZ+.1)
    e+=.003*math.sin((p.z*1.1+abs(p.x)*1.5)*120+fz(p,12)*4)*math.exp(-((p.z-J('upperleg01.L').z+.03)/.07)**2)
    return e+.0025*fz(p,22)
push(cl,pli); m=cl.modifiers.new('d','DECIMATE'); m.ratio=.62; apply(cl); cl.name='combi'; CL=bvh(cl)
def cloth(p):
    c=mix(MO,MO2,.35*smooth(-.1,.4,fz(p,17))+.2*smooth(WZ,anZ,p.z)); return mix(c,MO3,.3*smooth(.1,.4,fz(p,30,5)))
out(paint(cl,cloth,'tissu',rough=.88))
cy_=lambda x,z:front(x,z,CL)
def patch(xa,xb,za,zb,off=.004,th=.005,n=7,mm=7,c=MO3,mat='tissu',rnd=.25):
    v=[];f=[]
    for j in range(mm+1):
        for i in range(n+1):
            u,w=i/n*2-1,j/mm*2-1; sx=1-rnd*.5*max(0,abs(w)-.6)**1*(abs(u)); x=(xa+xb)/2+(xb-xa)/2*u*sx; z=(za+zb)/2+(zb-za)/2*w; e=max(abs(u),abs(w)); v.append((x,cy_(x,z)-off+.003*smooth(.8,1,e),z))
    for j in range(mm):
        for i in range(n): a=j*(n+1)+i; f.append((a,a+1,a+n+2,a+n+1))
    o=from_data(v,f); m=o.modifiers.new('s','SOLIDIFY'); m.thickness=th; m.offset=1; apply(o); return out(near(paint(o,c,mat),cl))
CZ=J('spine02','tail').z-.075
out(near(paint(tube([(0,cy_(0,z)-.002,z) for z in np.linspace(WZ+.02,NZ-.05,16)],.0032,6),'#d9b45a','laiton'),cl))
for s in(-1,1):
    patch(*sorted((s*.035,s*.098)),CZ-.05,CZ+.014,c=MO*.97); patch(*sorted((s*.032,s*.101)),CZ+.006,CZ+.026,.0065,.005,mm=3,c=MO2*1.05)
    x=s*.0665; out(near(paint(ell((x,cy_(x,CZ+.013)-.013,CZ+.013),(.0042,.003,.0042),seg=10),'#f2c14e','laiton'),cl))
def band(c,ax,hh,off,th,B=CL,n=34,flare=0,rmax=.3):
    """anneau qui épouse le vêtement"""
    ax=ax.normalized(); u=ax.cross(Vector((0,1,.01))).normalized(); w=ax.cross(u); v=[];f=[]; R0=[]
    for k in range(n):
        a=k/n*6.2832; d=u*math.cos(a)+w*math.sin(a); r=B.ray_cast(c+d*rmax,-d,rmax); R0.append((r[0]-c).dot(d) if r[0] else None)
    md=sorted(x for x in R0 if x); md=md[len(md)//2] if md else .05; R0=[min(x,md*1.22) if x and x<md*1.6 else md for x in R0]
    R0=[(R0[k-1]+R0[k]*2+R0[(k+1)%n])/4 for k in range(n)]
    sec=[(-hh,0),(-hh*.92,th),(0,th*1.15),(hh*.92,th),(hh,0)]
    for h,t in sec:
        for k in range(n): a=k/n*6.2832; d=u*math.cos(a)+w*math.sin(a); v.append(c+ax*h+d*(R0[k]+off+t+flare*h))
    for j in range(4):
        for k in range(n): a=j*n+k;b=j*n+(k+1)%n; f.append((a,b,b+n,a+n))
    return from_data(v,f)
bc=Vector((0,(cy_(0,WZ)+.0)/2+.0,WZ)); out(near(paint(band(bc,Vector((0,.06,1)),.017,.002,.0065),lambda p:mix(LE,LE2,.3+.4*fz(p,60)),'cuir'),cl))
fy=cy_(0,WZ)-.013
out(near(paint(box((0,fy,WZ),(.046,.007,.036),bev=.003),'#f2c14e','laiton'),cl)); out(near(paint(box((0,fy-.004,WZ),(.028,.005,.019),bev=.002),LE2,'cuir'),cl))
def side(s,z,y=0):
    r=CL.ray_cast(Vector((s*.6,y,z)),Vector((-s,0,0))); return r[0].x
xs=side(1,WZ-.045,-.03); out(near(paint(box((xs+.02,-.03,WZ-.05),(.036,.075,.075),(0,.12,0),.011),LE,'cuir'),cl)); out(near(paint(box((xs+.024,-.03,WZ-.022),(.04,.081,.026),(0,.12,0),.008),LE2,'cuir'),cl))
xs=side(-1,WZ-.05,-.02); w1=[box((xs-.012,-.02,WZ-.075),(.008,.017,.11),(0,-.1,0),.003),tor((xs-.006,-.02,WZ-.012),.013,.0055,(0,1.47,0),n=16,m=6)]; out(near(paint(join(w1),'#b9c6d2','acier',rough=.3,metal=.9),cl))
for s,L in((1,'l'),(-1,'r')):
    d=wr[L]-el[L]; c=el[L]+d*.27
    for t_,o_ in((.262,.003),(.205,.0045)): out(near(paint(band(el[L]+d*t_,d,.0115,o_,.006,n=26,rmax=.12),MO3*(1 if t_>.25 else .93),'tissu'),cl))
    # poche de cuisse
    z=KZ+.17; xx=side(s,z,-.03); v=[];f=[]
    for j in range(7):
        for i in range(7): y=-.075+.09*i/6; zz=z-.05+.1*j/6; e=max(abs(i-3),abs(j-3))/3; v.append((side(s,zz,y)+s*(.005-.003*smooth(.8,1,e)),y,zz))
    for j in range(6):
        for i in range(6): a=j*7+i; f.append((a,a+1,a+8,a+7))
    o=from_data(v,f); m=o.modifiers.new('s','SOLIDIFY'); m.thickness=.006; m.offset=1; apply(o); out(near(paint(o,MO*.96,'tissu'),cl))
# ---------- gants
def okg(i): return isarm(i)>.4 and tarm(P[i])>.93
gl=grab([f for f in bodyF if all(okg(i) for i in f)]); push(gl,.0035); smoothv(gl,1,.4); push(gl,.001); GB=None
out(paint(gl,lambda p:mix(LE*1.15,LE2,.35*smooth(-.1,.4,fz(p,45))),'cuir'))
AB=BVHTree.FromPolygons([Vector(p) for p in P],[tuple(f) for f in bodyF])
for s,L in((1,'l'),(-1,'r')):
    d=wr[L]-el[L]; out(bones(paint(band(el[L]+d*.93,d,.02,.002,.0045,AB,24,.18,.08),LE2*1.2,'cuir'),{'l':'lowerarm.l','r':'lowerarm.r'}[L]))
# ---------- bottes
for s,L in((1,'l'),(-1,'r')):
    an=J('foot.'+L.upper()); kn=J('lowerleg01.'+L.upper()); to=J('toe1-1.'+L.upper()); fd=Vector((to.x-an.x,to.y-an.y,0)); fd=Vector((s*.10,-1,0)).normalized(); sh=(kn-an).normalized(); sd=Vector((0,0,1)).cross(fd); q=lambda a,b,c:Vector((an.x,an.y,0))+fd*a+sd*b+Vector((0,0,c)); rot=(0,0,math.atan2(fd.x,-fd.y))
    B=[tube([an+sh*h-Vector((0,0,0)) for h in(-.01,.04,.09,.14)],lambda t:.047+.013*t,18),ell(q(-.025,0,.05),(.039,.045,.05),rot,18),ell(q(.05,0,.055),(.038,.07,.042),rot,18),ell(q(.118,.002*s,.043),(.0455,.055,.036),rot,18),ell(q(.02,0,.085),(.037,.055,.035),rot,18)]
    b=fuse(B,.0075,4,1500); 
    for v_ in b.data.vertices:
        if v_.co.z<.012: v_.co.z=.012
    push(b,lambda p:.0016*math.sin(p.z*210+fz(p,20)*4)*math.exp(-((p.z-.115)/.035)**2)+.001*fz(p,40))
    def fw(p,L=L,an=an): a=smooth(.10,.155,p.z); t=smooth(-.095,-.125,p.y); return {'lowerleg.'+L:a,'foot.'+L:(1-a)*(1-t),'toes.'+L:(1-a)*t}
    out(bones(paint(b,lambda p:mix(LE,LE2,.35+.35*smooth(.05,.015,p.z)+.3*fz(p,30)),'cuir'),fw))
    so=lathe([(0,0),(.97,0),(1,.004),(1,.0135),(.96,.017),(0,.017)],n=36)
    for v_ in so.data.vertices:
        x,y,z=v_.co; w_=.040+.0095*smooth(-.1,-.7,y)-.004*math.exp(-((y+.0)/.25)**2); p=q(-y*.119+.052,x*w_,z+.0005+(.007*z/.017 if y>.35 else 0)); v_.co=p
    out(bones(paint(so,'#33211a','semelle',rough=.95),fw))
    out(bones(paint(band(an+sh*.142,sh,.0125,.0015,.0055,bvh(b),24,0,.12),LE2*1.15,'cuir'),fw))
    BB=bvh(b)
    for i in range(5):
        a_=.032+.0155*i; h=.105-.0125*i; pp=[]
        for w_ in(-.021,-.01,0,.01,.021):
            o_=q(a_+.02,w_,h+.05+.03*0); r=BB.ray_cast(o_+fd*.05,(Vector((0,0,-1))*.75-fd*.66).normalized()); pp.append((r[0] or o_)+Vector((0,0,.0016))-fd*-.0016)
        out(bones(paint(tube(pp,.0025,6),CR*.9,'tissu'),fw))
# ---------- écharpe
nc=Vector((0,-.012,NZ+.012)); sf=[]
for k_,(z,R1,r1,t1,t2) in enumerate(((-.012,.080,.025,.20,.03),(.016,.069,.0225,-.02,-.07),(.034,.062,.016,.1,.05))): sf.append(tor(nc+Vector((0,0,z)),R1,r1,(t1,t2,0),(1.06,1.02,.95),40,12))
sf.append(ell(nc+Vector((.022,-.083,-.016)),(.021,.017,.02))); sf=fuse(sf,.0068,2,2300)
tc=lambda p:mix(TE,TE2,.75*smooth(-.05,.45,math.sin(p.z*330+math.atan2(p.y+.01,p.x)*3+fz(p,25)*5)*.5+.25*fz(p,60)))
push(sf,lambda p:.0022*math.sin(p.z*330+math.atan2(p.y+.01,p.x)*3+fz(p,25)*5)); out(bones(paint(sf,tc,'tissu'),lambda p:(lambda a:{'chest':1-a,'neck':a})(.6*smooth(NZ,NZ+.05,p.z))))
for x,dx,l in((.018,.03,.155),(.03,-.022,.115)):
    pts=[]
    for i in range(10): t=i/9; z=nc.z-.02-l*t; xx=x+dx*t+.006*math.sin(t*5); pts.append((xx,min(cy_(xx,z),-.03)-.017+.004*math.sin(t*6),z))
    v=[];f=[]
    for i,p in enumerate(pts):
        t=i/9; w_=.015+.011*t
        for k_ in range(7): u=k_/6*2-1; v.append((p[0]+u*w_,p[1]-.005*math.cos(u*4.5)*(1-.3*t),p[2]+.003*u*(1 if dx>0 else -1)))
    for i in range(9):
        for k_ in range(6): a=i*7+k_; f.append((a,a+1,a+8,a+7))
    o=from_data(v,f); m=o.modifiers.new('s','SOLIDIFY'); m.thickness=.007; m=o.modifiers.new('b','SUBSURF'); m.levels=1; apply(o); zb=nc.z-.02-l; out(bones(paint(o,lambda p,zb=zb:mix(tc(p),CR,.9 if zb+.012<p.z<zb+.02 or zb+.028<p.z<zb+.034 else 0),'tissu'),'chest'))
FACE=PARTS[0]; vis=PARTS.pop(0); vc=np.empty(len(vis.data.vertices)*4,dtype=np.float32); vis.data.color_attributes['Col'].data.foreach_get('color',vc); nv=len(vis.data.vertices); PARTS.insert(0,vis)
KR={'cheveux':.42,'tissu':.46,'cuir':.42,'laiton':.5,'acier':.5,'semelle':.5}
for o_ in PARTS[1:]:
    r_=KR.get(o_.data.materials[0].name.split('.')[0])
    if r_ and tris(o_)>90: m=o_.modifiers.new('d','DECIMATE'); m.ratio=r_; apply(o_)
body=join(PARTS); body.name='Odile'; print('TRIS odile',tris(body),'hauteur',max(v.co.z for v in body.data.vertices)); ao(body,.13,.7,(.5,.3,.32),ground=0,samples=56)
_a=body.data.color_attributes['Col']; _q=np.empty(len(body.data.vertices)*4,dtype=np.float32); _a.data.foreach_get('color',_q); _k=np.array([ .25 if (v.co.y<-.03 and v.co.z>EZ-.115) else 1 for v in body.data.vertices[:nv]],dtype=np.float32).repeat(4); _q[:nv*4]=vc+(_q[:nv*4]-vc)*_k; _a.data.foreach_set('color',_q)
# ---------- squelette
rig=bpy.data.objects.new('Rig',bpy.data.armatures.new('Rig')); bpy.context.collection.objects.link(rig); act(rig); bpy.ops.object.mode_set(mode='EDIT'); eb=rig.data.edit_bones
def nb(n,h,t,p=None): b=eb.new(n); b.head=h; b.tail=t; b.roll=0; b.parent=eb[p] if p else None
hp=(J('upperleg01.L')+J('upperleg01.R'))/2; nb('root',(0,0,0),(0,0,.1)); nb('hips',hp,J('spine03'),'root'); nb('spine',J('spine03'),J('spine02'),'hips'); nb('chest',J('spine02'),J('neck01'),'spine'); nb('neck',J('neck01'),J('head'),'chest'); nb('head',J('head'),J('head')+Vector((0,0,.15)),'neck')
for L in 'lr':
    U='.'+L.upper(); L='.'+L; nb('clav'+L,J('clavicle'+U),J('upperarm01'+U),'chest'); nb('upperarm'+L,J('upperarm01'+U),J('lowerarm01'+U),'clav'+L); nb('lowerarm'+L,J('lowerarm01'+U),J('wrist'+U),'upperarm'+L); nb('hand'+L,J('wrist'+U),J('finger3-1'+U),'lowerarm'+L)
    for i in '12345': nb('f'+i+'a'+L,J(f'finger{i}-1'+U),J(f'finger{i}-2'+U),'hand'+L); nb('f'+i+'b'+L,J(f'finger{i}-2'+U),J(f'finger{i}-3'+U,'tail'),'f'+i+'a'+L)
    nb('upperleg'+L,J('upperleg01'+U),J('lowerleg01'+U),'hips'); nb('lowerleg'+L,J('lowerleg01'+U),J('foot'+U),'upperleg'+L); an=J('foot'+U); nb('foot'+L,an,Vector((an.x*1.05,an.y-.11,.03)),'lowerleg'+L); nb('toes'+L,Vector((an.x*1.05,an.y-.11,.03)),Vector((an.x*1.1,an.y-.19,.03)),'foot'+L)
nb('outil',(0,-.3,1),(0,-.3,1.2),'root')
bpy.ops.object.mode_set(mode='OBJECT')
RT={b.name:b.matrix_local.copy() for b in rig.data.bones}; RS={b.name:b.matrix_local.copy() for b in src.data.bones}; par={b.name:(b.parent.name if b.parent else None) for b in rig.data.bones}; ORD=[b.name for b in rig.data.bones]
hd={n:m.translation.copy() for n,m in RT.items()}; dr={b.name:(b.tail_local-b.head_local).normalized() for b in rig.data.bones}
MAPS={'hips':'hips','spine':'spine','chest':'chest','head':'head'}
for L in('.l','.r'):
    for b in('upperarm','lowerarm','hand','upperleg','lowerleg','foot','toes'): MAPS[b+L]=b+L
def rd(a,b): return a.rotation_difference(b).to_matrix()
A={}
for L,s in(('.l',1),('.r',-1)):
    X=Vector((s,0,0))
    for b in('upperarm','lowerarm','hand'): A[b+L]=rd(dr[b+L],X)
    for b in('upperleg','lowerleg'): A[b+L]=rd(dr[b+L],Vector((0,0,-1)))
palm={}
for L in('.l','.r'):
    w_=hd['hand'+L]; n_=(hd['f2a'+L]-w_).cross(hd['f5a'+L]-w_).normalized(); th=hd['f1b'+L]-w_; palm[L]=n_*(1 if n_.dot(Vector((-1 if L=='.l' else 1,0,-.6)))>0 else -1)
LR=(hd['upperleg.l'].z-hd['foot.l'].z)/(.519-.145); print('échelle jambes',LR)
for pb in rig.pose.bones: pb.rotation_mode='QUATERNION'
rig.animation_data_create()
if not src.animation_data: src.animation_data_create()
GR={'Arrose':('r',),'Beche':('r','l'),'Coup':('r','l'),'Toupie':('r','l')}
def setact(o,a):
    o.animation_data.action=a
    try:
        if a.slots: o.animation_data.action_slot=a.slots[0]
    except Exception as e: print('slot',e)
sc_=bpy.context.scene; NEW=[]
for nme,sa in SA.items():
    setact(src,sa); a=bpy.data.actions.new('T_'+nme); NEW.append((a,nme)); rig.animation_data.action=a; f0,f1=map(int,sa.frame_range)
    for fr in range(f0,f1+1):
        sc_.frame_set(fr); Ps={b:src.pose.bones[b].matrix.copy() for b in set(MAPS.values())}; Dl={b:Ps[b].to_3x3()@RS[b].to_3x3().inverted() for b in Ps}; M={}
        for n in ORD:
            p=par[n]; base=(M[p]@RT[p].inverted()@RT[n]) if p else RT[n].copy(); R=None
            if n in('hips','spine','chest','head'): R=Dl[n]@RT[n].to_3x3()
            elif n=='neck': R=(Dl['chest'].to_quaternion().slerp(Dl['head'].to_quaternion(),.5)).to_matrix()@RT[n].to_3x3()
            elif n[:-2] in('upperarm','lowerarm','hand'):
                L=n[-2:]; d=Dl['upperarm'+L]@Vector((1 if L=='.l' else -1,0,0)); k_=smooth(-.05,-.6,d.z)*.9; d2=Vector((d.x*(1-k_),d.y,d.z)).normalized(); R=rd(d,d2)@Dl[n]@A[n]@RT[n].to_3x3()
            if R is not None: base=Matrix.Translation(base.translation)@R.to_4x4()
            if n=='hips':
                dv=Ps['hips'].translation-RS['hips'].translation; base.translation=hd['hips']+Vector((dv.x*LR*.55,dv.y*LR*.8,dv.z*LR*(.9 if dv.z>-.12 else 1)))
            if n[:-2]=='upperleg':
                L=n[-2:]; dv=Ps['foot'+L].translation-RS['foot'+L].translation; tg=hd['foot'+L]+Vector((dv.x*LR*.55-(.062 if L=='.l' else -.062),dv.y*LR,dv.z*LR)); h_=base.translation; l1=(hd['lowerleg'+L]-hd[n]).length; l2=(hd['foot'+L]-hd['lowerleg'+L]).length; v_=tg-h_; ds=min(v_.length,(l1+l2)*.9992); u_=v_.normalized()
                kn=Dl['lowerleg'+L]@Vector((0,-1,0))+Dl['upperleg'+L]@Vector((0,-1,0))+Vector((0,-.4,0)); kn=(kn-u_*kn.dot(u_)).normalized(); ca=max(-1,min(1,(l1*l1+ds*ds-l2*l2)/(2*l1*ds))); kp=h_+u_*l1*ca+kn*l1*math.sqrt(1-ca*ca); fp=h_+u_*ds
                tw=lambda d_,b_:(lambda r_:r_@RT[b_].to_3x3())(rd(dr[b_],d_))
                base=Matrix.Translation(h_)@tw((kp-h_).normalized(),n).to_4x4(); M['_k'+L]=Matrix.Translation(kp)@tw((fp-kp).normalized(),'lowerleg'+L).to_4x4()
            if n[:-2]=='lowerleg': base=M['_k'+n[-2:]]
            if n[:-2] in('foot','toes'): base=Matrix.Translation(base.translation)@(Dl[n]@RT[n].to_3x3()).to_4x4()
            if n[0]=='f' and n[1] in '12345':
                L=n[-2:]; g_=L[1] in GR.get(nme,()); i_=int(n[1]); ax=dr[n].cross(palm[L]).normalized(); an_=(1.15 if n[2]=='a' else 1.75) if g_ else (.22+.05*i_ if n[2]=='a' else .42+.04*i_)
                if i_==1: an_=.55 if g_ else .12
                base=base@RT[n].inverted()@Matrix.Translation(hd[n])@Matrix.Rotation(an_,4,ax)@Matrix.Translation(-hd[n])@RT[n]
            M[n]=base; loc=(RT[p].inverted()@RT[n]) if p else RT[n]; B_=loc.inverted()@(M[p].inverted() if p else Matrix.Identity(4))@base; pb=rig.pose.bones[n]; q_=B_.to_quaternion()
            if fr>f0 and q_.dot(pb.rotation_quaternion)<0: q_.negate()
            pb.rotation_quaternion=q_; pb.keyframe_insert('rotation_quaternion',frame=fr-f0)
            if n=='hips': pb.location=B_.translation; pb.keyframe_insert('location',frame=fr-f0)
body.parent=rig; _m=body.modifiers.new('arm','ARMATURE'); _m.object=rig
for a_ in list(bpy.data.actions):
    if a_ not in [x for x,_ in NEW]: bpy.data.actions.remove(a_)
for a_,n in NEW: a_.name=n; a_.use_fake_user=True
bpy.data.objects.remove(src,do_unlink=True); bpy.ops.wm.save_as_mainfile(filepath='/home/claude/m3d/out/odile.blend'); print('BLEND')
