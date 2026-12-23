from mhbase3 import *
from mathutils.bvhtree import BVHTree
from mathutils import noise
import random,sys
V0,F,G=load(); sk=json.load(open(D+'rigs/default.mhskel')); WR=json.load(open(D+'rigs/default_weights.mhw'))['weights']; NV=len(V0)
def grp(pred):
    a=np.zeros(NV)
    for b,L in WR.items():
        if pred(b):
            for i,w in L: a[i]+=w
    return a
WT=sum(1 for _ in ()) or np.maximum(grp(lambda b:True),1e-6)
up=lambda b,s:b.endswith('.'+s) and (b.startswith(('upperarm','lowerarm','wrist','metacarpal','finger'))); lo=lambda b,s:b.endswith('.'+s) and b.startswith(('lowerarm','wrist','metacarpal','finger'))
UA={s:grp(lambda b:up(b,s))/WT for s in 'LR'}; LA={s:grp(lambda b:lo(b,s))/WT for s in 'LR'}; HA_={s:grp(lambda b:b.endswith('.'+s) and b.startswith(('wrist','metacarpal','finger')))/WT for s in 'LR'}; HD=grp(lambda b:b in('head','jaw') or b.startswith(('neck0','oris','oculi','levator','eye','orbicularis','temporalis','risorius','special','tongue')))/WT
fz=lambda p,s,x=0:noise.noise(Vector((p[0]*s+x,p[1]*s,p[2]*s)))
def person(c):
    V=V0.copy(); sx,ag,rc=c['sexe'],c['age'],c['type']; m='macrodetails/'; mu,we=c.get('muscle','average'),c.get('poids','average')
    T=[(m+f'{rc}-{sx}-{ag}',1),(m+f'universal-{sx}-{ag}-{mu}muscle-{we}weight',1),('head/head-round',.6),('head/head-fat-incr',c.get('joues',.3)),('nose/nose-point-up',.3),('head/head-age-decr',.3),('mouth/mouth-angles-up',.6)]
    for s in 'lr': T+=[(f'eyes/{s}-eye-scale-incr',.8),(f'eyes/{s}-eye-height2-incr',.7),(f'cheek/{s}-cheek-volume-incr',.5)]
    for n,w in T+c.get('plus',[]): target(V,n,w)
    for n,w in EXPR+[('eyebrows-left-up',.2),('eyebrows-right-up',.2)]: target(V,'expression/units/caucasian/'+n,w)
    P=np.stack([V[:,0],-V[:,2],V[:,1]],1)*.1; J=lambda n,e='head':P[sk['joints'][n+'____'+e]].mean(0)
    # tête un peu plus grande, bras le long du corps
    nk=J('neck01'); HS=c.get('tete',1.24); k=np.array([smooth(nk[2]-.01,nk[2]+.05,z) for z in P[:,2]])*(np.abs(P[:,0])<.14); pv=nk+np.array([0,0,.02]); P=P+((P-pv)*(HS-1))*k[:,None]
    for s,sg in(('L',1),('R',-1)):
        for w,o,a,ax in((UA,J('upperarm01.'+s),sg*(.5 if c.get('jupe') else .62),'Y'),(LA,J('lowerarm01.'+s),-.28,'X')):
            R=np.array(Matrix.Rotation(a,3,ax)); P=P+w[s][:,None]*((P-o)@R.T+o-P)
    body=sorted({i for f,g in zip(F,G) if g=='body' for i in f}); P[:,2]-=P[body][:,2].min(); sc=c['h']/P[body][:,2].max(); P*=sc
    J=lambda n,e='head':Vector(P[sk['joints'][n+'____'+e]].mean(0)); K=sc*HS/1.3
    ec={}
    for s in 'lr':
        q=P[sorted({i for f,g in zip(F,G) if g==f'helper-{s}-eye' for i in f})]; ec[s]=(Vector((q.min(0)+q.max(0))/2),(q.max(0)-q.min(0))[2]/2)
    EK=1.3
    for s in 'lr':
        e=ec[s][0]; d_=np.hypot(P[:,0]-e.x,(P[:,2]-e.z)*1.15); k_=np.array([1-smooth(.024*K,.06*K,x) for x in d_])*(P[:,1]<e.y+.05)*(P[:,2]>e.z-.1)*np.array([smooth(.006,.02,abs(x)/K) for x in P[:,0]]); P[:,0]=e.x+(P[:,0]-e.x)*(1+(EK-1)*k_*.86); P[:,2]=e.z+(P[:,2]-e.z)*(1+(EK-1)*k_); ec[s]=(e,ec[s][1]*EK)
    EZ=ec['l'][0].z; EX=ec['l'][0].x; L=[]; SKN=srgb(c['peau']); RO=mix(SKN,srgb('#d9543f'),.45); LI=mix(SKN,srgb('#b8403f'),.6)
    def grab(ids_ok,g): 
        fs=[f for f,q in zip(F,G) if q==g and all(ids_ok(i) for i in f)]; ids=sorted({i for f in fs for i in f}); mm={i:k for k,i in enumerate(ids)}; return from_data(P[ids],[[mm[i] for i in f] for f in fs])
    NZ=J('neck01').z; hand=lambda i:HA_['L'][i]+HA_['R'][i]; arm=lambda i:LA['L'][i]+LA['R'][i]
    head=grab(lambda i:P[i][2]>NZ-.05*sc and abs(P[i][0])<.125*sc*1.25 and arm(i)<.1,'body'); fy=min(v.co.y for v in head.data.vertices)
    mb=P[sk['joints']['oris05____tail']].mean(0) if 'oris05____tail' in sk['joints'] else np.array([0,fy,EZ-.075*K]); MZ=mb[2]
    def skin(p):
        q=SKN
        if p.y<ec['l'][0].y+.02:
            for s in(-1,1): q=mix(q,RO,.6*math.exp(-(((p.x-s*.056*K)/(.024*K))**2+((p.z-EZ+.047*K)/(.018*K))**2)))
            q=mix(q,LI,.75*smooth(.024,.02,abs(p.x)/K)*smooth(.0085,.006,abs(p.z-MZ)/K)*(p.y<fy+.04*K))
        return q
    L.append(paint(head,skin,'peau',rough=.6)); HB=BVHTree.FromPolygons([v.co.copy() for v in head.data.vertices],[tuple(p.vertices) for p in head.data.polygons]); front=lambda x,z:(HB.ray_cast(Vector((x,-1,z)),Vector((0,1,0)))[0] or Vector((0,fy,0))).y
    ma=c.get('manche','longue'); el={s:J('lowerarm01.'+s) for s in 'LR'}
    hs=grab(lambda i:(hand(i)>.5 or ma=='courte' and arm(i)>.5),'body'); L.append(paint(hs,SKN,'peau',rough=.6))
    for s,sg in(('l',1),('r',-1)):
        e,r=ec[s]; n,mm=16,10; v=[];f=[];C=[]
        for j in range(mm+1):
            a=j/mm*2.0
            for q in range(n):
                b=q/n*6.283; v.append(e+Vector((math.sin(a)*math.cos(b)*r*.95,-math.cos(a)*r*.82,math.sin(a)*math.sin(b)*r))); x=srgb('#120a08') if a<.36 else mix(srgb(c.get('iris','#4a2a12'))*1.1,srgb('#1f0f08'),smooth(.55,.85,a))*(1.15-.4*math.sin(b)) if a<.84 else srgb('#f6efe8')*(.8+.2*smooth(.8,.2,math.sin(b))); C.append(x)
        for j in range(mm):
            for q in range(n): a=j*n+q; b=j*n+(q+1)%n; f.append((a,b,b+n,a+n))
        it=iter(C); L.append(paint(from_data(v,f),lambda p,it=it:next(it),'oeil',rough=.1)); L.append(paint(ell(e+Vector((-.27*r,-.82*r,.33*r)),(r*.17,r*.05,r*.2),seg=8),'#ffffff','eclat',rough=.2,emit=(1,1,1),strength=.7))
        pts=[]
        for i in range(7): t=i/6; x=sg*(.02+.05*t)*K; z=EZ+(.047+.011*math.sin(math.pi*(.1+.7*t))-.004*t)*K; pts.append((x,front(x,z)-.0015,z))
        L.append(paint(tube(pts,lambda t:(.006 if sx=='female' else .0085)*K*math.sin(math.pi*(.18+.72*t))**.7,6,True,.6),c['cheveux'],'cheveux'))
        lp=[(e.x+sg*r*x,e.y-r*.86+abs(x)*r*.18,e.z+r*(.62-.35*x*x)) for x in np.linspace(-.8,.95,6)]; L.append(paint(tube(lp,.0035*K,5),'#2a120c','cils'))
    # cheveux
    HC=srgb(c['cheveux']); hc=lambda p:mix(HC*.55,HC*1.35,.5+.75*fz(p,55)); st=c['coupe']
    def hl(y): return float(np.interp((y-ec['l'][0].y)/K,[-.02,.03,.06,.09,.13,.2],[.092,.075,.035,.01,-.03,-.055]))*K+EZ
    if st!='chauve':
        sp=grab(lambda i:P[i][2]>hl(P[i][1])-.002 and P[i][2]>NZ and abs(P[i][0])<.16 and not(abs(P[i][0])>.084*K and P[i][2]<EZ+.02*K),'body'); me=sp.data; ns=[v.normal.copy() for v in me.vertices]
        th=dict(court=.012,chignon=.012,boucles=.018,carre=.018,bol=.016)[st]*K
        for v,n in zip(me.vertices,ns): v.co+=n*th*(1+.3*fz(v.co,40))
        mo=sp.modifiers.new('s','SOLIDIFY'); mo.thickness=th*.9; mo.offset=-1; apply(sp); L.append(paint(sp,hc,'cheveux',rough=.6))
        B=[]; rs=random.Random(4); hx=lambda p:(lambda q:Vector(q[0])+Vector(q[1])*.006*K)(HB.find_nearest(p)); top=max(v.co.z for v in head.data.vertices)
        if st in('court','bol','chignon'):
            for i in range(11):
                u=i/10*2-1; a=hx(Vector((u*.05*K,ec['l'][0].y+.03*K,top))); b=Vector((u*.082*K,0,EZ+(.062+.02*(1-abs(u))+(.012 if i%2 else 0)-(.012 if st=='bol' else 0))*K)); b.y=(front(b.x,b.z) if abs(b.x)<.07*K else ec['l'][0].y+.01)-.006*K; mi=(a+b)/2+Vector((0,-.022*K,.02*K)); B.append(tube(curve(a,mi,b,7),lambda t:.017*K*math.sin(math.pi*(.25+.68*t))**.8,6,True,.45))
        if st=='chignon': B+=[ell((0,ec['l'][0].y+.17*K,top-.035*K),(.05*K,.045*K,.045*K),seg=14)]
        if st=='boucles':
            for i in range(70):
                h=1-1.25*(i+.5)/70; a=i*2.4; q=math.sqrt(1-h*h) if abs(h)<1 else 0; p=Vector((math.cos(a)*q*.115*K,ec['l'][0].y+.075*K+math.sin(a)*q*.125*K,EZ+.05*K+h*.12*K))
                if p.y<ec['l'][0].y+.035*K and p.z<EZ+.075*K: continue
                B.append(ell(p,.036*K*rs.uniform(.8,1.2),seg=7))
        if st=='carre':
            for s in(-1,1):
                for i in range(9):
                    y=ec['l'][0].y+(.02+.018*i)*K; a=hx(Vector((s*.05*K,y,top))); b=Vector((s*(.098-.004*i)*K,y,EZ-(.075+.008*(i%2))*K)); B.append(tube(curve(a,Vector((s*.125*K,y,EZ+.06*K)),b,8),lambda t:.02*K*math.sin(math.pi*(.2+.6*t)),6,True,.5))
            for i in range(9): u=i/8*2-1; a=hx(Vector((0,ec['l'][0].y+.1*K,top))); b=Vector((u*.085*K,ec['l'][0].y+(.165-.03*abs(u))*K,EZ-.08*K)); B.append(tube(curve(a,Vector((u*.1*K,ec['l'][0].y+.2*K,EZ+.07*K)),b,8),.022*K,6,True,.5))
            for i in range(8): u=i/7*2-1; a=hx(Vector((u*.03*K,ec['l'][0].y+.03*K,top))); b=Vector((u*.075*K,0,EZ+.058*K)); b.y=front(b.x,b.z)-.007*K; B.append(tube(curve(a,(a+b)/2+Vector((0,-.02*K,.018*K)),b,7),.016*K,6,True,.45))
        if B: L.append(paint(join(B),hc,'cheveux'))
    if c.get('moustache'):
        for s in(-1,1): L.append(paint(tube([(s*x*K,front(s*x*K,MZ+.013*K)-.005*K,MZ+(.014-.25*max(0,x-.02)+(1.2*max(0,x-.036)))*K) for x in(.001,.012,.024,.036,.046)],lambda t:.0085*K*math.sin(math.pi*(.35+.6*t)),7),c['cheveux'],'cheveux'))
    if c.get('barbe'): L.append(paint(ell((0,fy+.035*K,MZ-.045*K),(.055*K,.035*K,.045*K),seg=14),hc,'cheveux'))
    L2=[]
    if c.get('lunettes'):
        yg=min(front(s*EX,EZ+.04*K) for s in(-1,1)); yg=min(yg,front(0,EZ))-.006*K
        for s in(-1,1): L2.append(paint(tor((s*EX,yg,EZ),.034*K,.0032*K,(1.57,0,0),n=20,m=5),c['lunettes'],'laiton',rough=.3,metal=.7)); L2.append(paint(tube([(s*(EX+.034*K),yg,EZ),(s*.1*K,ec['l'][0].y+.07*K,EZ+.005*K)],.0028*K,4),c['lunettes'],'laiton'))
        L2.append(paint(tube([(-.012*K,yg,EZ+.004*K),(.012*K,yg,EZ+.004*K)],.003*K,4),c['lunettes'],'laiton'))
    # vêtements
    WZ=J('spine04').z+.03*sc; AZ=J('foot.L').z; HZ=J('upperleg01.L').z; A,B_=srgb(c['haut']),srgb(c['bas']); jupe=c.get('jupe')
    def okc(i):
        z=P[i][2]
        if z>NZ+.02*sc or z<AZ+.03: return False
        if ma=='courte' and arm(i)>.35: return False
        return hand(i)<.35
    cl=grab(okc,'helper-tights'); me=cl.data; m_=cl.modifiers.new('s','SMOOTH'); m_.iterations=4; apply(cl)
    ns=[v.normal.copy() for v in cl.data.vertices]
    for v,n in zip(cl.data.vertices,ns): p=v.co; v.co=p+n*((.013 if p.z>WZ else .015+.012*smooth(WZ,AZ,p.z))+.004*math.sin(p.z*110+fz(p,14)*5)*smooth(.02,.1,abs(p.x))+.003*fz(p,20))
    cl.data.update()
    def cloth(p):
        a=1 if abs(p.x)>.205*sc*(1.12 if c.get('poids')=='max' else 1) and p.z>HZ-.12*sc else smooth(WZ-.012,WZ+.004,p.z); q=mix(B_,A,a)
        if jupe and p.z<HZ: q=srgb(c.get('collant','#5a4a52'))
        return q*(.9+.22*fz(p,16))
    L.append(paint(cl,cloth,'tissu',rough=.9)); CB=BVHTree.FromPolygons([v.co.copy() for v in cl.data.vertices],[tuple(p.vertices) for p in cl.data.polygons])
    if jupe:
        zb=AZ+(WZ-AZ)*jupe; hx_=max(abs(v.co.x) for v in cl.data.vertices if WZ-.12*sc<v.co.z<WZ and abs(v.co.x)<.21*sc); pr=[(hx_*.93,WZ+.01),(hx_*1.24,HZ+.04),(hx_*1.38,(HZ+zb)/2),(hx_*1.5,zb+.034),(hx_*1.505,zb+.03),(hx_*1.52,zb),(hx_*1.46,zb+.004),(hx_*1.2,(HZ+zb)/2),(hx_*.9,WZ-.05)]; sj=lathe(pr,(0,J('spine04').y-.004,0),40,(0,0,0),lambda a,z:1+.075*math.sin(a*9)*smooth(WZ-.05,zb,z))
        for v in sj.data.vertices: v.co.y=(v.co.y-J('spine04').y)*.86+J('spine04').y
        L.append(paint(sj,lambda p:B_*(.8+.3*math.sin(math.atan2(p.y,p.x)*9)*smooth(WZ,zb,p.z)+.2*smooth(zb,WZ,p.z)) if p.z>zb+.032 else B_*.8,'tissu'))
    cy_=lambda x,z:(CB.ray_cast(Vector((x,-1,z)),Vector((0,1,0)))[0] or Vector((0,-.1,0))).y
    def panneau(wf,z0,z1,colr,off=.006,n=6,mm=12):
        v=[];f=[]
        for j in range(mm+1):
            z=z0+(z1-z0)*j/mm; w=wf(z)*sc
            for i in range(n+1): x=(i/n*2-1)*w; v.append((x,cy_(x,z)-off,z))
        for j in range(mm):
            for i in range(n): a=j*(n+1)+i; f.append((a,a+1,a+n+2,a+n+1))
        L.append(paint(from_data(v,f),lambda p:srgb(colr)*(.95+.12*fz(p,22)),'tissu'))
    if c.get('ouvert'): panneau(lambda z:.03+.13*max(0,(z-WZ)/sc-.2),WZ+.0,NZ-.03*sc,c['ouvert'])
    if c.get('tablier'):
        v=[];f=[];n=8;mm=12; z0,z1=HZ-.16*sc,WZ+.26*sc
        for j in range(mm+1):
            z=z0+(z1-z0)*j/mm; w=(.15 if z<WZ else .15-.075*smooth(WZ,WZ+.12*sc,z))*sc
            for i in range(n+1): x=(i/n*2-1)*w; y=min(cy_(x,z),cy_(0,max(z,HZ+.03)) if z<HZ+.03 else 9)-.009; v.append((x,y,z))
        for j in range(mm):
            for i in range(n): a=j*(n+1)+i; f.append((a,a+1,a+n+2,a+n+1))
        o=from_data(v,f); mo=o.modifiers.new('s','SOLIDIFY'); mo.thickness=.006; mo.offset=1; apply(o); L.append(paint(o,lambda p:srgb(c['tablier'])*(.94+.12*fz(p,22)),'tissu'))
    else:
        for i in range(5): z=WZ+(.05+.055*i)*sc; L.append(paint(ell((.0,cy_(0,z)-.002,z),(.007,.004,.007),seg=8),c.get('bouton','#f3cf6b'),'laiton',rough=.35,metal=.5))
    if c.get('ceinture'):
        bw=[Vector((math.cos(a)*1,math.sin(a)*1,0)) for a in np.linspace(0,6.283,25)[:-1]]; r0=[(CB.ray_cast(Vector((0,0,WZ-.004))+d*.225*sc*(1.2 if c.get('poids')=='max' else 1),-d)[0] or Vector((0,0,WZ))) for d in bw]; L.append(paint(tube(r0+[r0[0],r0[1]],.014*sc,6),'#5a3524','cuir'))
    nc=Vector((0,J('neck01').y-.012,NZ+.004)); L.append(paint(tor(nc,.068*sc*(1.12 if sx=='male' else 1),.017*sc,(.16,0,0),(1.05,1.02,.9),26,8),c.get('col',c['haut']),'tissu'))
    if c.get('foulard'): L.append(paint(ell(nc+Vector((.0,-.075*sc,-.012)),(.03,.02,.024),seg=10),c['col'],'tissu'))
    for s,S_ in((1,'L'),(-1,'R')):
        an=J('foot.'+S_); to=J('toe1-1.'+S_); q=lambda b,z:Vector((an.x+s*.008,an.y-b,z)); B=[ell(q(-.02,.05),(.042,.05,.05),seg=14),ell(q(.055,.048),(.043,.075,.04),seg=14),ell(q(.115,.04),(.047,.05,.034),seg=14),tube([an+Vector((0,0,-.01)),an+Vector((0,0,.055))],.052,12)]
        B=[T_(b,sc) for b in B]; o=fuse(B,.011,3,360); L.append(paint(o,lambda p:srgb(c['souliers'])*(1 if p.z>.018 else .45),'cuir',rough=.55))
    if c.get('chapeau')=='beret': tp=max(v.co.z for v in head.data.vertices); L.append(paint(ell((.02*K,ec['l'][0].y+.07*K,tp+.004*K),(.135*K,.14*K,.04*K),(-.18,.14,0),20),c['cchap'],'tissu')); L.append(paint(ell((.02*K,ec['l'][0].y+.075*K,tp+.045*K),(.01*K,.01*K,.012*K),seg=8),c['cchap'],'tissu'))
    if c.get('chapeau')=='toque': tp=max(v.co.z for v in head.data.vertices); yb=ec['l'][0].y+.068*K; L.append(paint(lathe([(.096*K,-.045*K),(.099*K,.03*K),(.14*K,.055*K),(.142*K,.085*K),(.1*K,.12*K),(0,.125*K)],(0,yb,tp-.005),26,(-.1,0,0),lambda a,z:1+.05*math.sin(a*8)*smooth(.03*K,.07*K,z)),'#fffaf0','tissu'))
    from jardin import cap
    o=join(L); ao(o,.13,.62,(.5,.3,.32),0,40); cap(o,c.get('tris',7200)); return join([o]+L2) if L2 else o
def T_(o,s): return o
C=dict(
 voisin0=dict(h=1.55,sexe='female',age='old',type='caucasian',poids='max',tete=1.22,peau='#f2bba0',cheveux='#dcd6d2',coupe='chignon',lunettes='#c98a2c',haut='#c4453a',ouvert='#fff1dc',bas='#4a5a86',jupe=.25,souliers='#5a3524',col='#fff1dc',iris='#4a7a8a'),
 voisin1=dict(h=1.72,sexe='male',age='young',type='caucasian',peau='#eaa583',cheveux='#4a2a1c',coupe='court',moustache=1,ceinture=1,haut='#3a78ad',bas='#53483f',souliers='#3a2a22',chapeau='beret',cchap='#24395e',col='#c4453a',foulard=1),
 voisin2=dict(h=1.66,sexe='female',age='young',type='african',peau='#94583a',cheveux='#2c1a18',coupe='boucles',haut='#4f9a5c',bas='#e8b63e',jupe=.42,collant='#7a4028',manche='courte',souliers='#c4552f',bouton='#fff1dc',iris='#3a2014'),
 voisin3=dict(h=1.22,sexe='female',age='child',type='caucasian',tete=1.1,peau='#f6c3a4',cheveux='#c9732e',coupe='carre',haut='#8a5fb0',bas='#3f6a9a',souliers='#e2523a',iris='#4a7a3a'),
 voisin4=dict(h=1.76,sexe='male',age='old',type='caucasian',poids='max',tete=1.2,peau='#efac8c',cheveux='#eee8e0',coupe='chauve',moustache=1,chapeau='toque',haut='#fff6e6',bas='#7a7f8c',tablier='#d99a2b',souliers='#5a3524',iris='#4a6a8a'),
 voisin5=dict(h=1.68,sexe='male',age='young',type='asian',poids='min',peau='#ecb68e',cheveux='#1f1a22',coupe='bol',lunettes='#33363f',haut='#d9688f',ouvert='#fff6e6',bas='#38425c',souliers='#2a2a33',bouton='#fff1dc'))
if __name__=='__main__':
    for n,c in C.items():
        if sys.argv[1:] and n not in sys.argv[1:]: continue
        reset(); MATS.clear(); o=person(c); t0=tris(o)
        o.name=n; export([o],f'jeu/{n}.glb'); print('OK',n,t0,tris(o),flush=True)
