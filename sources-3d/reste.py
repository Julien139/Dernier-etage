from lib import *
def leaf(L,w,up,bend,cols,saw=.0,lobes=0,crink=.02,seg=12,ac=6,twist=0,seed=0,base=.1,rot=0,at=(0,0,0),notch=.62):
    rs=random.Random(seed); v=[];f=[];C=[];x=0;z=0;ph=rs.random()*6
    for i in range(seg+1):
        t=i/seg
        if i: a=up-bend*(i-.5)/seg; x+=math.cos(a)*L/seg; z+=math.sin(a)*L/seg
        an=up-bend*t; q=max(base*(1-t*3),math.sin(math.pi*min(1,t**notch))**.8)*w/2
        if lobes: q*=1+.22*math.cos(t*lobes*6.283+1)
        if i==seg: q=.004
        for k in range(ac+1):
            s=k/ac*2-1; e=1-saw*(i%2)*abs(s)**3; y=s*q*e; h=.34*abs(s)*q+crink*math.sin(t*17+ph+s*2.3)*abs(s)+crink*.6*math.sin(s*9+t*8+ph); ty=twist*t*s*q
            v.append((x-math.sin(an)*(h+ty),y,z+math.cos(an)*(h+ty)))
            c=mix(srgb(cols[0]),srgb(cols[1]),smooth(.05,.8,t)); vein=max(math.exp(-(s/.13)**2),.55*math.exp(-((((t*6-abs(s)*1.3)%1)-.5)/.13)**2)*smooth(.05,.2,abs(s))); C.append(mix(c,srgb(cols[2]),vein*.62)*(1-.18*abs(s)**4))
    for i in range(seg):
        for k in range(ac): a=i*(ac+1)+k; f.append((a,a+1,a+ac+2,a+ac+1))
    o=from_data(v,f); C2=[c for c in C]; it=iter(C2); paint(o,lambda p,it=it:next(it),'feuille',rough=.55); o.rotation_euler=(0,0,rot); o.location=at; return freeze(o)
def terre(r=.34,seed=1):
    from mathutils import noise
    o=ell((0,0,-.02),(r,r,.085),seg=28)
    for q in o.data.vertices: q.co.z+=.03*noise.noise(q.co*9+Vector((seed,0,0)))+.012*noise.noise(q.co*28)
    L=[paint(o,lambda p:mix(srgb('#4a2d1b'),srgb('#85583a'),smooth(-.02,.09,p.z)+.5*noise.noise(p*22)),'terre',rough=.95)]
    rs=random.Random(seed)
    for k in range(9): a=rs.random()*6.3; d=r*(.6+.45*rs.random()); s=.014+.018*rs.random(); L.append(paint(ell((math.cos(a)*d,math.sin(a)*d,.02),(s,s*.9,s*.7),seg=8),mix(srgb('#6b4329'),srgb('#a5886a'),rs.random()),'terre'))
    return L
RC=('#7d2a26','#6db43e','#f0623f'); RC2=('#94382a','#93cf4c','#ff7c4a')
def bulbe(s=1,z=0,tilt=(0,0,0)):
    from mathutils import noise
    prof=[(.0,-.46),(.008,-.38),(.018,-.3),(.05,-.2),(.12,-.1),(.22,.0),(.295,.11),(.32,.23),(.30,.35),(.235,.45),(.15,.505),(.09,.52),(0,.515)]
    from numpy import interp
    ts=np.linspace(0,len(prof)-1,34); pr=[(float(interp(t,range(len(prof)),[p[0] for p in prof])),float(interp(t,range(len(prof)),[p[1] for p in prof]))) for t in ts]
    b=lathe(pr,n=44); m=b.modifiers.new('s','SMOOTH'); m.iterations=3; apply(b)
    for q in b.data.vertices:
        p=q.co; a=math.atan2(p.y,p.x); k=1+.035*noise.noise(Vector((math.cos(a)*2,math.sin(a)*2,p.z*3)))-.02*smooth(.93,1,math.sin(p.z*60+noise.noise(p*4)*3)); p.x*=k;p.y*=k
    def c(p):
        a=math.atan2(p.y,p.x); q=mix(srgb('#ffe9c9'),srgb('#ff8a3a'),smooth(-.16,.03,p.z)); q=mix(q,srgb('#e2331f'),smooth(.0,.17,p.z)); q=mix(q,srgb('#9c1626'),smooth(.33,.52,p.z)*.85); return mix(q,srgb('#ffb45a'),.3*smooth(.8,1,math.sin(a*7+noise.noise(p*5)*2))*smooth(.38,.1,p.z))
    L=[paint(b,c,'legume',rough=.32)]; rs=random.Random(4)
    for k in range(9): # braises : craquelures lumineuses à fleur de peau
        a=k/9*6.283+rs.random()*.4; z0=.1+.16*rs.random(); pts=[]
        for j in range(6): zz=z0+j*.036; aa=a+.07*math.sin(j*1.7+k*2)+.05*math.sin(j*.7); r=float(interp(zz,[p[1] for p in prof],[p[0] for p in prof]))+.003; pts.append((math.cos(aa)*r,math.sin(aa)*r,zz))
        L.append(paint(tube(pts,lambda t:.0062*math.sin(math.pi*(.1+.8*t)),6),'#ff9a2e','braise',emit=tuple(srgb('#ff6a14')),strength=1.1))
    for k in range(5): a=k*1.3; L.append(paint(tube(curve((0,0,-.3+.03*k),(math.cos(a)*.07,math.sin(a)*.07,-.32+.03*k),(math.cos(a)*.13,math.sin(a)*.13,-.4+.03*k),5),lambda t:.007*(1-t)+.002,5),'#f3dcb8','legume'))
    o=join(L); o.scale=(s,s,s); o.location=(0,0,z); o.rotation_euler=tilt; return freeze(o)
def fleur(at,s=1,rot=0):
    L=[leaf(.11*s,.1*s,.5,.5,('#ff9f5a','#ffe9cf','#ff7f3f'),crink=.004,seg=5,ac=4,rot=rot+k*1.571,at=at,notch=.8,base=.2) for k in range(4)]; L.append(paint(ell((at[0],at[1],at[2]+.012),(.02*s,)*3,seg=10),'#ffb02e','braise',emit=tuple(srgb('#ff7a1f')),strength=2.2)); return L
def radis(k):
    L=terre(.3+.02*k,k)
    if k==0:
        L.append(paint(tube(curve((0,0,.03),(.01,0,.12),(.0,.01,.2)),lambda t:.017-.005*t,8),lambda p:mix(srgb('#d9604a'),srgb('#9ed36a'),smooth(.05,.18,p.z)),'feuille'))
        L+=[leaf(.2,.17,.62,.75,('#5fae3f','#a4e066','#d8f7a0'),crink=.004,seg=8,ac=4,rot=r,at=(0,.01,.19),notch=.95,base=.12,seed=i) for i,r in enumerate((.3,3.35))]; L.append(leaf(.09,.05,1.3,.3,('#7cc24c','#c4f084','#e4ffb8'),crink=.002,seg=5,ac=2,rot=1.7,at=(0,.01,.19)))
    if k==1: L+=[leaf(.36+.05*(i%3),.15,1.12-.1*(i%2),1.0,RC,saw=.2,lobes=2,crink=.012,rot=i*1.2566+.2,at=(0,0,.05),seed=i) for i in range(5)]+[leaf(.24,.1,1.4,.5,RC2,crink=.008,seg=8,ac=4,rot=i*2.1+.7,at=(0,0,.06),seed=9+i) for i in range(3)]
    if k==2:
        L.append(bulbe(.62,-.16)); z=.15
        L+=[leaf(.5+.06*(i%3),.2,1.12-.12*(i%2),1.15,RC,saw=.2,lobes=2,crink=.016,rot=i*.8976,at=(0,0,z),seed=i) for i in range(7)]+[leaf(.33,.13,1.38,.7,RC2,saw=.15,crink=.01,seg=10,ac=4,rot=i*1.571+.4,at=(0,0,z+.01),seed=20+i) for i in range(4)]
        for i in range(3): a=i*2.1+.5; e=(math.cos(a)*.11,math.sin(a)*.11,.62+.07*i); L.append(paint(tube(curve((0,0,z),(math.cos(a)*.03,math.sin(a)*.03,.45),e),lambda t:.012-.004*t,7),'#a5533a','feuille')); L+=fleur(e,1.25,i)
    if k==3:
        L.append(bulbe(1.0,-.03,(.07,-.05,0))); z=.485
        L+=[leaf(.56+.07*(i%3),.23,1.05-.16*(i%2),1.25,RC,saw=.2,lobes=2,crink=.018,rot=i*.7854+.1,at=(math.cos(i*.785)*.04,math.sin(i*.785)*.04,z),seed=i) for i in range(8)]+[leaf(.4,.15,1.4,.85,RC2,saw=.15,crink=.012,seg=10,ac=4,rot=i*1.2566+.5,at=(0,0,z+.01),seed=20+i) for i in range(5)]
    o=join(L); return ao(o,.28,.68,(.3,.26,.34),ground=None)
def suie():
    from mathutils import noise
    rs=random.Random(11); B=[ell((0,0,.42),(.33,.3,.3))]
    for k in range(34):
        a=k*2.39996; h=1-2*(k+.5)/34; r=math.sqrt(1-h*h); d=Vector((math.cos(a)*r,math.sin(a)*r,h));
        if d.y<-.72 and abs(d.z)<.5: continue
        s=.085+.06*rs.random(); B.append(ell(Vector((0,0,.42))+Vector((d.x*.31,d.y*.29,d.z*.28)),(s,s,s),seg=12))
    for x,y,z,r in((.03,.02,.76,.1),(.09,.03,.86,.075),(.05,.05,.95,.05),(-.02,.06,1.01,.03)): B.append(ell((x,y,z),r,seg=12)) # panache de fumée
    b=fuse(B,.02,3,3800,.45)
    for q in b.data.vertices: q.co+=q.normal*.014*noise.noise(q.co*16)
    def c(p): q=mix(srgb('#1c1824'),srgb('#4a4257'),smooth(.15,.85,p.z+.12*noise.noise(p*7))); q=mix(q,srgb('#7a6f8c'),.8*smooth(.8,1.0,p.z)); return mix(q,srgb('#a33a1c'),.55*smooth(.3,.12,p.z)*smooth(-.1,.4,noise.noise(p*9)))
    L=[paint(b,c,'suie',rough=.95)]
    for s in(-1,1):
        L.append(paint(ell((s*.125,-.318,.47),(.082,.05,.1),(.0,s*-.12,s*.3)),'#120d14','suie'))
        L.append(paint(ell((s*.125,-.345,.468),(.062,.036,.078),(.0,s*-.12,s*.3)),lambda p:mix(srgb('#ff8a1f'),srgb('#ffe58a'),smooth(.42,.52,p.z)),'lueur',emit=tuple(srgb('#ff8a24')),strength=1.6))
        L.append(paint(ell((s*.118,-.378,.462),(.02,.012,.042),(0,0,s*.3),12),'#2a0f0a','suie'))
        L.append(paint(tube(curve((s*.055,-.352,.548),(s*.115,-.352,.566),(s*.182,-.318,.588)),lambda t:.0165*math.sin(math.pi*(.2+.68*t)),8,True,.8),'#0f0b12','suie')) # sourcils froncés
        h=fuse([ell((s*.37,-.12,.3),.075,seg=12)]+[ell((s*(.40+.02*i),-.17-.01*i,.27+.035*i),.032,seg=8) for i in range(3)],.014,2,340); L.append(paint(h,c,'suie'))
        L.append(paint(fuse([ell((s*.14,-.06,.07),(.095,.125,.065),seg=14),ell((s*.14,.0,.13),.07,seg=12)],.018,3,300),'#2a2430','suie'))
    L.append(paint(tube([(-.1+.04*i,-.352-.012*math.sin(i*.63),.335+(.018 if i%2 else -.012)) for i in range(6)],.0125,6),'#ff9a3a','lueur'))
    for k in range(7):
        a=.6+k*.75; p=Vector((math.sin(a)*.31,.1+math.cos(a)*.2,.3+.12*math.sin(k*2.2))); hit=p; L.append(paint(ell(p,(.035,.035,.025),(k,k,0),8),'#ff8a2e','braise',emit=tuple(srgb('#ff6a14')),strength=2.2))
    return ao(join(L),.25,.6,(.35,.25,.4),ground=0)
def arrosoir():
    A,B2=srgb('#2ea79c'),srgb('#14696b'); L=[]
    L.append(paint(lathe([(0,0),(.15,0),(.162,.012),(.165,.03),(.158,.05),(.15,.16),(.142,.24),(.148,.25),(.15,.262),(.142,.272),(.128,.268),(.125,.22),(0,.215)],n=36),lambda p:mix(B2,A,smooth(0,.2,p.z)),'email',rough=.25,metal=.1))
    for z,r in((.032,.166),(.258,.151)): L.append(paint(tor((0,0,z),r,.0095,n=36,m=8),'#e8b04a','laiton',rough=.28,metal=.85))
    L.append(paint(lathe([(0,.222),(.124,.222)],n=30),'#8fe0ff','eau',rough=.08))
    L.append(paint(tube(curve((0,-.14,.07),(0,-.28,.09),(0,-.36,.30),12),lambda t:.036-.015*t,14),lambda p:mix(B2,A,smooth(0,.25,p.z)),'email'))
    L.append(paint(lathe([(.02,0),(.028,.02),(.068,.055),(.07,.064),(0,.07)],(0,-.352,.285),22,(.62,0,0)),'#e8b04a','laiton'))
    L.append(paint(tube(curve((0,.14,.05),(0,.33,.17),(0,.13,.245),14),.0145,10),'#e8b04a','laiton')); L.append(paint(tube(curve((0,-.12,.265),(0,.0,.42),(0,.12,.265),14),.0145,10),'#e8b04a','laiton')); L.append(paint(tube(curve((-.0,-.02,.335),(0,.0,.343),(0,.03,.334),6),.022,10),'#8a5532','bois'))
    return ao(join(L),.2,.6)
def beche():
    L=[paint(tube([(0,0,z) for z in np.linspace(-.2,.62,8)],lambda t:.021+.004*math.sin(t*9),10),lambda p:mix(srgb('#7c4d2b'),srgb('#b98452'),.5+.5*math.sin(p.x*160+p.z*14)),'bois',rough=.7)]
    L.append(paint(tube([(-.09,0,-.21),(0,0,-.222),(.09,0,-.21)],.021,10),'#8a5532','bois')); L.append(paint(lathe([(.03,0),(.034,.02),(.031,.13),(.026,.14)],(0,0,.5),16),'#7f8d99','acier',rough=.32,metal=.9))
    v=[];f=[];n=10
    for j in range(9):
        t=j/8; w=.125*(1-.0*t)*(1 if t<.55 else math.sqrt(max(0,1-((t-.55)/.45)**2))*.98+.02)
        for i in range(n+1): s=i/n*2-1; v.append((s*w,.02*(1-s*s)-.03*t+.02,.6+.3*t))
    for j in range(8):
        for i in range(n): a=j*(n+1)+i; f.append((a,a+1,a+n+2,a+n+1))
    b=from_data(v,f); m=b.modifiers.new('s','SOLIDIFY'); m.thickness=.014; apply(b); L.append(paint(b,lambda p:mix(srgb('#8796a3'),srgb('#dfe7ee'),smooth(.8,.9,p.z)),'acier')); return ao(join(L),.15,.5)
def arbre(seed=5):
    rs=random.Random(seed); from mathutils import noise
    T=[tube(curve((0,0,-.1),(.12,.03,1.1),(-.05,.05,2.1),14),lambda t:.24*(1-t)**.8+.075,16)]
    for k in range(6): a=k*1.05+.3; T.append(tube(curve((math.cos(a)*.1,math.sin(a)*.1,.32),(math.cos(a)*.26,math.sin(a)*.26,.08),(math.cos(a)*(.5+.1*rs.random()),math.sin(a)*.5,-.08),7),lambda t:.1*(1-t)+.03,9))
    tips=[]
    for k in range(8):
        a=k*2.4+.4; z=1.25+.12*k; e=Vector((math.cos(a)*(1.42-.12*k),math.sin(a)*(1.42-.12*k),z+.72)); tips.append(e); T.append(tube(curve((.03,.03,z),(math.cos(a)*.45,math.sin(a)*.45,z+.15),e,9),lambda t:.085*(1-t)+.022,9))
    t=fuse(T,.034,4,3000)
    for q in t.data.vertices: q.co+=q.normal*.03*noise.noise(Vector((q.co.x*9,q.co.y*9,q.co.z*1.6)))
    L=[paint(t,lambda p:mix(mix(srgb('#5b3b28'),srgb('#9c7350'),smooth(-.25,.35,noise.noise(Vector((p.x*11,p.y*11,p.z*2.2))))),srgb('#6f9140'),.6*smooth(.35,.0,p.z)*smooth(-.1,.3,noise.noise(p*5))),'ecorce',rough=.92)]
    ao(L[0],.6,.6)
    cl=[(e+Vector((0,0,.12)),.6+.16*rs.random()) for e in tips]+[(Vector((.05,0,2.95)),.74),(Vector((.35,-.25,2.45)),.6),(Vector((-.4,.2,2.4)),.62),(Vector((.05,.4,2.25)),.6),(Vector((-.1,-.45,2.2)),.58)]
    v=[];f=[];C=[];Nn=[]; dark,mid,hi,sun=srgb('#245c30'),srgb('#3d8a30'),srgb('#74b638'),srgb('#b9d64c')
    ctr=Vector((0,0,2.2))
    for ci,(c,r) in enumerate(cl):
        n=int(520*r*r/.36)
        for k in range(n):
            h=1-2*(k+.5)/n; a=k*2.39996+ci; q=math.sqrt(1-h*h); d=Vector((math.cos(a)*q,math.sin(a)*q,h)); p=c+Vector((d.x*r,d.y*r,d.z*r*.82))*(.86+.2*rs.random())
            if any(j!=ci and (p-c2).length<r2*.74 for j,(c2,r2) in enumerate(cl)): continue
            nn=(d*.7+(p-ctr).normalized()*.45+Vector((0,0,.12))).normalized(); s=.115+.055*rs.random(); u=(nn.cross(Vector((rs.gauss(0,1),rs.gauss(0,1),rs.gauss(0,1))))).normalized(); w=nn.cross(u); lift=nn*(s*.45*rs.random()); dn=Vector((0,0,-s*.35))
            i=len(v); v+=[p-u*s*.9,p+w*s*.5+lift*.6,p+u*s+lift+dn*.4,p-w*s*.5+lift*.6]; f+=[(i,i+1,i+2,i+3)]; Nn+=[nn]*4
            t=smooth(1.5,3.35,p.z)*.55+smooth(-.7,1,d.z)*.45; col=mix(mix(dark,mid,min(1,t*1.9)),hi,smooth(.5,1,t)); col=mix(col,sun,.55*smooth(.72,1,t)*rs.random())*(.86+.28*rs.random()); C+=[col*.8,col,col*1.12,col]
    o=from_data(v,f); it=iter(C); paint(o,lambda p:next(it),'feuillage',rough=.75); o.data.normals_split_custom_set_from_vertices([tuple(n) for n in Nn]); L.append(o); return join(L)
def herbe():
    rs=random.Random(2); v=[];f=[];C=[]
    for k in range(11):
        a=rs.random()*6.3; d=rs.random()*.09; h=.2+.2*rs.random(); b=.08+.12*rs.random(); w=.013; x0,y0=math.cos(a)*d,math.sin(a)*d; dx,dy=math.cos(a),math.sin(a); i=len(v)
        for j in range(4): t=j/3; q=w*(1-t**1.6)+.0008; v+=[(x0+dx*b*t*t-dy*q,y0+dy*b*t*t+dx*q,h*t),(x0+dx*b*t*t+dy*q,y0+dy*b*t*t-dx*q,h*t)]; C+=[mix(srgb('#2f6d24'),srgb('#86bb3c'),t**.8*(.75+.4*rs.random()))]*2
        for j in range(3): a0=i+j*2; f.append((a0,a0+1,a0+3,a0+2))
    o=from_data(v,f); it=iter(C); paint(o,lambda p:next(it),'herbe'); o.data.normals_split_custom_set_from_vertices([(0,0,1)]*len(v)); return o
def pierre():
    from mathutils import noise
    L=[]
    for k,(x,y,s) in enumerate(((0,0,.34),(.36,.1,.2),(-.2,.27,.15))):
        o=ell((x,y,s*.35),(s,s*.85,s*.66),(0,.15*k,k*1.1),30)
        for q in o.data.vertices: d=noise.noise(q.co*3.4+Vector((k*7,0,0))); c=noise.cell(q.co*5.5+Vector((k,k,0))); q.co+=q.normal*(.08*d+.035*c)*s/.3
        m=o.modifiers.new('d','DECIMATE'); m.ratio=.42; apply(o); L.append(paint(o,lambda p:mix(mix(srgb('#7d7a80'),srgb('#b9b1a6'),smooth(-.3,.35,noise.noise(p*6))),srgb('#6f9a41'),.85*smooth(.1,.4,noise.noise(p*3.1+Vector((3,1,0))))*smooth(.1,.25,p.z)),'pierre',rough=.9))
    return ao(join(L),.4,.7,ground=0)
if __name__=='__main__':
    R=[('radis%d'%k,lambda k=k:radis(k)) for k in range(4)]+[('suie',suie),('arrosoir',arrosoir),('beche',beche),('arbre',arbre),('herbe',herbe),('pierre',pierre)]
    for n,fn in R:
        reset(); MATS.clear(); o=fn(); o.name=n; print('TRIS',n,tris(o)); export([o],f'out/{n}.glb')
