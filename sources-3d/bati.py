from bestiaire import *
def cubes(L,mat='pierre',rough=.85,jit=.0,**k):
    """beaucoup de boîtes d'un coup : (centre, taille, rotation, couleur)"""
    v=[];f=[];C=[]; rs=random.Random(5)
    for c,s,r,col in L:
        M=Euler(r).to_matrix(); i=len(v); col=srgb(col) if isinstance(col,str) else col; col=col*(1+jit*(rs.random()-.5)*2)
        for a,b,d in((-1,-1,-1),(1,-1,-1),(1,1,-1),(-1,1,-1),(-1,-1,1),(1,-1,1),(1,1,1),(-1,1,1)): v.append(Vector(c)+M@Vector((a*s[0]/2,b*s[1]/2,d*s[2]/2)))
        for q in((0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)): j=len(f); f.append(tuple(i+x for x in q))
        C+=[col*(.86 if z<4 else 1.06) for z in range(8)]
    vv=[];ff=[];cc=[]
    for q in f: i=len(vv); vv+=[v[x] for x in q]; cc+=[C[x] for x in q]; ff.append((i,i+1,i+2,i+3))
    o=from_data(vv,ff); it=iter(cc); return paint(o,lambda p:next(it),mat,shade=False,rough=rough,**k)
BR=['#b4593a','#c56b48','#a64e33','#d07e58','#9c4a32']
def briques(w,h,z0,x0,y,ang=0,d=.06,cols=BR,bw=.3,bh=.135,skip=None,seed=1,cx=0,cy=0):
    rs=random.Random(seed); L=[]; n=int(round(h/bh)); R=Matrix.Rotation(ang,3,'Z')
    for j in range(n):
        x=-w/2-(bw/2 if j%2 else 0)
        while x<w/2-.01:
            a,b=max(x,-w/2),min(x+bw,w/2)
            if b-a>.04 and not(skip and skip((a+b)/2+x0,z0+(j+.5)*bh)): p=R@Vector(((a+b)/2+x0,y-.012*rs.random(),0)); L.append(((p.x+cx,p.y+cy,z0+(j+.5)*bh),(b-a-.018,d,bh-.018),(0,0,ang),rs.choice(cols)))
            x+=bw
    return L
def touffe(cs,dens,size,cols=('#2f6b2f','#5fa53a','#a6d455'),seed=1,flat=.0,mat='feuillage'):
    rs=random.Random(seed); v=[];f=[];C=[];N=[]; c0,c1,c2=map(srgb,cols); zs=[c[0][2]+c[1] for c in cs]; z0=min(c[0][2]-c[1] for c in cs); z1=max(zs)
    for ci,(c,r) in enumerate(cs):
        c=Vector(c); n=int(dens*r*r*360)
        for k in range(n):
            h=1-2*(k+.5)/n; a=k*2.39996+ci; q=math.sqrt(1-h*h); d=Vector((math.cos(a)*q,math.sin(a)*q,h)); p=c+d*r*(.85+.25*rs.random())
            if any(j!=ci and (p-Vector(c_)).length<r_*.72 for j,(c_,r_) in enumerate(cs)): continue
            nn=(d+Vector((0,0,.2))).normalized(); s=size*(.7+.6*rs.random()); u=nn.cross(Vector((rs.gauss(0,1),rs.gauss(0,1),rs.gauss(0,1)))).normalized(); w=nn.cross(u); i=len(v); v+=[p-u*s,p+w*s*.55+nn*s*.2,p+u*s+nn*s*.35-Vector((0,0,s*.3)),p-w*s*.55+nn*s*.2]; f.append((i,i+1,i+2,i+3)); N+=[nn]*4
            t=smooth(z0,z1,p.z)*.6+.4*smooth(-.6,1,d.z); col=(mix(c0,c1,t*2) if t<.5 else mix(c1,c2,t*2-1))*(.85+.3*rs.random()); C+=[col*.82,col,col*1.1,col]
    o=from_data(v,f); it=iter(C); paint(o,lambda p:next(it),mat,rough=.75); o.data.normals_split_custom_set_from_vertices([tuple(n) for n in N]); return o
def lierre(pts,seed=1,s=.085,d=1.5): return touffe([(p,r) for p,r in pts],d,s,('#1f5a30','#4b9238','#93c44e'),seed)
PI=['#d9c8a4','#e6d8b8','#cdb98f','#efe3c6']; ZN=['#7d8f9d','#8d9fac','#6f8190','#9aabb6']
def toit_zinc(w,d,z,h,ov=.12,inset=.62,cols=ZN):
    """comble mansardé à joints debout"""
    A=[(-w/2-ov,-d/2-ov,z),(w/2+ov,-d/2-ov,z),(w/2+ov,d/2+ov,z),(-w/2-ov,d/2+ov,z)]; i=inset; B=[(-w/2+i,-d/2+i,z+h),(w/2-i,-d/2+i,z+h),(w/2-i,d/2-i,z+h),(-w/2+i,d/2-i,z+h)]; L=[]
    v=[];f=[]
    for k in range(4): a,b,c,e=A[k],A[(k+1)%4],B[(k+1)%4],B[k]; j=len(v); v+=[a,b,c,e]; f.append((j,j+1,j+2,j+3))
    j=len(v); v+=B; f.append((j,j+1,j+2,j+3)); o=from_data(v,f); m=o.modifiers.new('s','SUBSURF'); m.subdivision_type='SIMPLE'; m.levels=3; apply(o); L.append(paint(o,lambda p:mix(srgb('#5f7280'),srgb('#a3b4bf'),smooth(z,z+h,p.z)*.7+.35*noise.noise(p*2.2)),'zinc',rough=.42,metal=.35,shade=False))
    for k in range(4):
        a,b,c,e=map(Vector,(A[k],A[(k+1)%4],B[(k+1)%4],B[k])); n=int((b-a).length/.42)
        for q in range(n+1): t=q/n; L.append(paint(tube([a.lerp(b,t)+Vector((0,0,.015)),e.lerp(c,t)+Vector((0,0,.015))],.02,4),'#b4c3cc','zinc'))
    L.append(cubes([((0,0,z+h+.02),(w-2*i+.16,d-2*i+.16,.07),(0,0,0),'#a9bac5'),((0,-d/2-ov,z-.02),(w+2*ov+.06,.09,.1),(0,0,0),'#8294a1'),((0,d/2+ov,z-.02),(w+2*ov+.06,.09,.1),(0,0,0),'#8294a1'),((-w/2-ov,0,z-.02),(.09,d+2*ov,.1),(0,0,0),'#8294a1'),((w/2+ov,0,z-.02),(.09,d+2*ov,.1),(0,0,0),'#8294a1')],'zinc'))
    return L
def tuiles(w,d,z,h,cols,over=.16):
    L=[]; n=7; m=int(w/.24); rs=random.Random(3); s=math.atan2(h,d/2)
    for sg in(-1,1):
        for j in range(n):
            t=(j+.5)/n; y=sg*(d/2+over)*(1-t); zz=z-.0+h*t-(over*h/(d/2))*(1-t)
            for i in range(m+1): x=-w/2-over/2+(i+(.5 if j%2 else 0))*(w+over)/(m+.5); L.append(((x,y,zz+.03),(.235,.3,.04),(-sg*s*-1 if sg>0 else s,0,0) if False else ((s if sg<0 else -s)+(.06 if sg<0 else -.06),0,rs.uniform(-.03,.03)),rs.choice(cols)))
    L.append(((0,0,z+h+.05),(w+over+.2,.16,.1),(0,0,0),cols[0])); return L
def pignon(w,d,z,h,col): 
    v=[(-w/2,-d/2,z),(-w/2,d/2,z),(-w/2,0,z+h),(w/2,-d/2,z),(w/2,d/2,z),(w/2,0,z+h)]; return paint(from_data(v,[(0,2,1),(3,4,5)]),col,'enduit',shade=False)
def fenetre(x,y,z,w,h,ang=0,lit=True):
    R=Matrix.Rotation(ang,3,'Z'); o=lambda a,b,c:tuple(R@Vector((x+a,y+b,0))+Vector((0,0,z+c))) if False else (x+a*math.cos(ang)-b*math.sin(ang),y+a*math.sin(ang)+b*math.cos(ang),z+c); r=(0,0,ang)
    L=[(o(0,-.03,0),(w+.12,.06,h+.12),r,'#f5ecd6'),(o(0,-.065,-h/2-.08),(w+.24,.14,.06),r,'#d9c8a4'),(o(0,-.07,0),(.035,.03,h),r,'#f5ecd6'),(o(0,-.07,.03),(w,.03,.035),r,'#f5ecd6')]
    for s in(-1,1): L.append((o(s*(w/2+.13),-.04,0),(.17,.04,h+.04),r,'#4f8a86')); L+=[(o(s*(w/2+.13),-.065,-h/2+.09+k*.1),(.13,.02,.03),r,'#69a8a2') for k in range(int(h/.1)-1)]
    return [cubes(L,'enduit'),cubes([(o(0,-.062,0),(w,.015,h),r,'#ffd98a')],'vitre',rough=.15,**EM('#ffb850',.35))]
def station():
    L=[]; c=[((0,0,1.3),(4.4,2.4,2.6),(0,0,0),'#e2d2ac')]
    for s in(-1,1):
        for y in(-1.2,1.2):
            for k in range(9): c.append(((s*2.2,y,.15+k*.29),(.42 if k%2 else .3,.42 if not k%2 else .3,.27),(0,0,0),PI[k%4]))
    for k in range(16):
        for j in range(3): c.append(((-2.05+k*.273+(.13 if j%2 else 0),-1.215,.12+j*.2),(.255,.05,.18),(0,0,0),['#b9a884','#c9b993','#a99873'][(k*3+j)%3]))
    c+=[((0,-1.28,2.52),(4.75,.16,.2),(0,0,0),'#efe3c6'),((0,1.28,2.52),(4.75,.16,.2),(0,0,0),'#efe3c6'),((-2.3,0,2.52),(.16,2.6,.2),(0,0,0),'#efe3c6'),((2.3,0,2.52),(.16,2.6,.2),(0,0,0),'#efe3c6')]+[((-2.2+k*.4,-1.36,2.37),(.12,.12,.14),(0,0,0),'#d9c8a4') for k in range(12)]
    c+=[((0,-1.75,.05),(3.5,1.2,.1),(0,0,0),'#cdb98f'),((0,-1.55,.13),(2.9,.8,.1),(0,0,0),'#e0d0a8')]; L.append(cubes(c,'pierre',jit=.05)); L+=toit_zinc(4.6,2.6,2.62,1.25)
    # porte : arche de laiton, grille d'ascenseur
    L.append(cubes([((0,-1.17,1.15),(2.1,.1,2.2),(0,0,0),'#141a26')],'corps')); LA=dict(rough=.28,metal=.8); a=[(-1.12,-1.3,.1),(-1.12,-1.3,1.5)]+[(-1.12*math.cos(t),-1.3,1.5+.78*math.sin(t)) for t in np.linspace(.15,2.99,14)]+[(1.12,-1.3,1.5),(1.12,-1.3,.1)]; L.append(paint(tube(a,.085,9),'#d9a441','laiton',**LA))
    L+=[paint(tube([(x,-1.27,.12),(x,-1.27,1.5+.74*math.sqrt(max(0,1-(x/1.1)**2)))],.026,6),'#e8bd5b','laiton') for x in np.linspace(-.9,.9,9)]
    for z in(.5,1.0,1.5): L.append(paint(tube([(-1.08,-1.29,z),(1.08,-1.29,z)],.024,6),'#c98f3c','laiton'))
    for j in range(2): L+=[T(paint(tor((0,0,0),.085,.014,n=16,m=5),'#f3cf6b','laiton'),(x,-1.3,.75+.5*j),(1.57,0,0)) for x in np.linspace(-.79,.79,8)]
    pl=[(0,-1.36,2.08)]; L.append(paint(ell((0,-1.33,2.36),(.3,.08,.2),seg=20),'#123f86','email',rough=.2)); L.append(T(paint(tor((0,0,0),.24,.022,(0,0,0),(1.25,.84,1),24,7),'#f3cf6b','laiton'),(0,-1.385,2.36),(1.57,0,0)))
    for s in(-1,1): L+=[paint(tube(curve((s*1.6,-1.24,1.6),(s*1.6,-1.6,1.62),(s*1.6,-1.6,1.8),7),.022,6),'#2b3240','fonte',rough=.5,metal=.6),paint(lathe([(.04,1.76),(.1,1.8),(.13,1.98),(.05,2.08),(0,2.09)],(s*1.6,-1.6,0),10),'#ffe2a0','lueurlampe',**EM('#ffb850',.9)),paint(lathe([(.15,1.98),(.09,2.07),(.02,2.14),(0,2.17)],(s*1.6,-1.6,0),10),'#2b3240','fonte')]
    for s in(-1,1): L.append(paint(tube([(s*.95,0,3.7),(s*.12,0,4.72)],.055,7),'#39424f','fonte')); L.append(paint(tube([(s*.95,.35,3.7),(s*.12,.12,4.72)],.045,7),'#39424f','fonte'))
    L.append(lierre([((-2.15,-1.28,.4),.34),((-2.0,-1.3,.9),.3),((-2.2,-1.26,1.4),.3),((-2.05,-1.28,1.9),.26),((-1.85,-1.32,2.4),.24),((2.15,-1.28,.3),.3),((2.25,-1.2,.75),.26),((-2.3,-.6,.6),.34),((-2.3,.1,1.2),.3)],3)); return L
def roue():
    L=[paint(tor((0,0,0),.75,.075,(1.57,0,0),n=40,m=10),lambda p:mix(srgb('#a8321f'),srgb('#ea5a3e'),.5+.6*noise.noise(p*5)),'email',rough=.35),paint(tor((0,.05,0),.75,.03,(1.57,0,0),n=40,m=7),'#7f1f14','email')]
    for k in range(6): a=k*1.047; L.append(paint(tube([(0,0,0),(math.cos(a)*.72,0,math.sin(a)*.72)],lambda t:.05-.016*t,7),'#c9452e','email'))
    L+=[paint(T(lathe([(0,-.15),(.13,-.15),(.16,-.08),(.16,.08),(.13,.15),(0,.15)],n=20),rot=(1.57,0,0)),'#d9a441','laiton',rough=.28,metal=.8)]; return L
def monteplat():
    c=briques(2.0,2.0,0,0,-.72,cols=BR,skip=lambda x,z:abs(x)<.52 and .72<z<1.6)+briques(1.35,2.0,0,0,-1.0,1.5708,seed=2)+briques(1.35,2.0,0,0,-1.0,-1.5708,seed=3)+briques(2.0,2.0,0,0,-.72,3.14159,seed=4)
    L=[cubes([((0,0,1),(1.95,1.4,1.98),(0,0,0),'#8a7a68')],'pierre'),cubes(c,'brique',jit=.06)]; L.append(cubes(tuiles(2.2,1.8,2.02,.55,['#6f8596','#7f95a5','#62788a']),'ardoise',jit=.06)); L.append(pignon(1.95,1.4,2.0,.52,'#e6d8b8'))
    L.append(cubes([((0,-.74,1.16),(1.05,.05,.9),(0,0,0),'#10151e')],'corps')); L.append(cubes([((-.58,-.8,1.16),(.1,.12,1.0),(0,0,0),'#d9a441'),((.58,-.8,1.16),(.1,.12,1.0),(0,0,0),'#d9a441'),((0,-.8,1.67),(1.26,.12,.1),(0,0,0),'#e8bd5b'),((0,-.8,1.45),(1.06,.05,.3),(0,0,0),'#c98f3c'),((0,-.85,1.34),(.3,.05,.035),(0,0,0),'#f3cf6b')],'laiton',rough=.3,metal=.75))
    L.append(cubes([((0,-.98,.66),(1.5,.6,.07),(0,0,0),'#a5764a'),((-.6,-1.0,.33),(.09,.45,.62),(0,0,0),'#7b5a3c'),((.6,-1.0,.33),(.09,.45,.62),(0,0,0),'#7b5a3c')]+[((-.5+.33*k,-.98,.7),(.3,.56,.02),(0,0,0),['#b98656','#c49463','#ad7c4e'][k%3]) for k in range(4)],'bois',jit=.05))
    h=lathe([(.03,0),(.04,.22),(.07,.36),(.16,.5),(.32,.58),(.335,.6),(.3,.59),(.12,.46),(.03,.3)],n=26); L.append(T(paint(h,lambda p:mix(srgb('#a8741f'),srgb('#ffd97a'),smooth(.1,.6,p.z)),'laiton',rough=.22,metal=.85),(1.38,-.55,1.35),(1.15,0,.35))); L.append(paint(tube(curve((1.38,-.5,0),(1.36,-.45,.9),(1.38,-.55,1.38),9),.05,8),'#c98f3c','laiton'))
    L.append(paint(lathe([(.18,0),(.2,.0),(.23,.26),(.2,.27),(.17,.2),(0,.2)],(-.42,-1.0,.7),16),'#c4704a','terre')); L.append(touffe([((-.42,-1.0,.98),.17)],2.2,.07)); L.append(lierre([((.98,-.6,.35),.3),((1.02,-.2,.8),.28),((.95,-.65,1.0),.22),((-1.0,.2,.4),.3)],5)); return L
def puits():
    c=[]
    for j in range(5):
        for k in range(14): a=(k+(.5 if j%2 else 0))/14*6.283; c.append(((math.cos(a)*1.02,math.sin(a)*1.02,.09+j*.165),(.3,.43,.15),(0,0,a),['#a99f92','#bdb3a5','#978d80','#c9bfb0'][(k*5+j)%4]))
    for k in range(12): a=(k+.5)/12*6.283; c.append(((math.cos(a)*1.02,math.sin(a)*1.02,.95),(.42,.56,.13),(0,0,a),['#dbd0bc','#cfc3ad','#e4dac8'][k%3]))
    L=[cubes(c,'pierre',jit=.05),paint(lathe([(.84,0),(.82,.8)],n=24),'#4a4640','pierre'),paint(lathe([(.84,.72),(0,.72)],n=28),lambda p:mix(srgb('#1f6f9c'),srgb('#5fc0e8'),smooth(.8,.2,math.hypot(p.x,p.y))),'eau',rough=.04)]
    w=lambda p:mix(srgb('#5f3f28'),srgb('#a87a50'),.5+.5*noise.noise(Vector((p.x*12,p.y*12,p.z*2))))
    for s in(-1,1): L.append(paint(tube([(s*1.0,0,.9),(s*.98,0,2.3)],.075,9),w,'bois',rough=.8)); L.append(paint(tube([(s*.98,0,1.75),(s*.7,0,2.28)],.05,7),w,'bois'))
    L.append(paint(tube([(-1.1,0,2.08),(1.22,0,2.08)],.07,10),w,'bois')); L.append(paint(tube([(1.2,0,2.08),(1.3,0,2.08),(1.32,-.22,2.0),(1.46,-.22,2.0)],.025,7),'#39424f','fonte',rough=.5,metal=.6)); L.append(paint(tube([(math.sin(t*2.2)*0+(-.2+t*.022),math.cos(t*2.2)*.085,2.08+math.sin(t*2.2)*.085) for t in range(19)],.018,5),'#d9c39a','corde')); L.append(paint(tube([(.05,-.085,2.05),(.05,-.05,1.62)],.016,5),'#d9c39a','corde'))
    L.append(paint(lathe([(0,1.2),(.15,1.2),(.19,1.5),(.17,1.5),(.14,1.26),(0,1.26)],(.05,-.05,0),16),w,'bois')); L+=[paint(tor((.05,-.05,z),r,.012,n=20,m=5),'#6f7d88','fonte') for z,r in((1.27,.163),(1.43,.183))]; L.append(paint(tube(curve((-.12,-.05,1.5),(.05,-.05,1.75),(.22,-.05,1.5),8),.012,5),'#6f7d88','fonte'))
    L.append(cubes(tuiles(2.5,1.7,2.28,.62,['#a8482f','#c05a3c','#93402a']),'tuile',jit=.07)); L.append(lierre([((.95,.35,.3),.3),((.75,.65,.65),.26),((-.9,-.4,.2),.24)],7)); return L
def cheminee():
    c=briques(2.0,1.6,0,0,-.55)+briques(2.0,1.6,0,0,-.55,3.14159,seed=2)+briques(1.05,1.6,0,0,-1.0,1.5708,seed=3)+briques(1.05,1.6,0,0,-1.0,-1.5708,seed=4); L=[cubes([((0,0,.8),(1.96,1.06,1.6),(0,0,0),'#7a6858')],'pierre'),cubes(c,'brique',jit=.07),cubes([((0,0,1.66),(2.3,1.36,.14),(0,0,0),'#e0cfae'),((0,0,1.77),(2.12,1.2,.1),(0,0,0),'#cdb98f')],'pierre')]
    for x,h in((-.66,.75),(0,.9),(.66,.7)): L.append(paint(lathe([(.27,0),(.22,.12),(.185,.5*h),(.2,.84*h),(.265,.88*h),(.265,h),(.2,h),(.17,.8*h),(.17,.6*h),(0,.6*h)],(x,0,1.8),18),lambda p:mix(mix(srgb('#a04a2c'),srgb('#e08a60'),.5+.6*noise.noise(p*6)),srgb('#2a2024'),.8*smooth(2.45,2.72,p.z)),'terre',rough=.8))
    L.append(paint(ell((.0,0,-.02),(1.5,1.1,.22),seg=18),'#6d5a3e','terre')); L.append(lierre([((-1.0,-.45,.35),.34),((-1.05,-.1,.8),.3),((-.85,-.6,1.1),.24),((1.0,.4,.3),.32),((.6,.62,.6),.28)],9)); return L
def ruine(k):
    rs=random.Random(k+3); PC=['#ded0ac','#cbbb94','#efe3c6','#bcab86']; H_=lambda x:(2.7 if x<-.7 else 1.0+.5*math.sin(x*2.2+k) if x<.9 else 1.9-.5*(k%2)); sk=lambda x,z:z>H_(x)+.12*rs.random() or (-.55<x<.75 and .7<z<1.75)
    c=briques(3.5,2.8,0,0,-.17,cols=PC,bw=.42,bh=.22,d=.36,skip=sk,seed=k); L=[cubes(c,'pierre',jit=.06)]
    for i in range(9): a=rs.random()*6.3; d=.6+rs.random()*1.2; s=.13+.16*rs.random(); c2=((math.cos(a)*d*1.3,-.5-abs(math.sin(a))*d,.06),(s*1.6,s,s),(rs.random()*.5,rs.random()*.5,a),rs.choice(PC)); L.append(cubes([c2],'pierre'))
    L.append(cubes([((-1.0,-.05,2.72),(1.2,.6,.14),(0,.05,0),'#efe3c6'),((.1,-.2,.62),(1.5,.55,.1),(0,0,0),'#efe3c6'),((1.3,-.7,.12),(1.3,.12,.1),(.1,.15,.5),'#8a5f3a'),((.6,-.95,.07),(1.0,.12,.09),(.0,.05,-.3),'#7b5434')],'pierre'))
    L.append(lierre([((-1.5,-.3,.4),.34),((-1.3,-.32,1.0),.3),((-1.1,-.33,1.6),.28),((-1.3,-.3,2.2),.26),((-.8,-.3,2.65),.24),((1.35,-.3,.4),.32),((1.5,-.28,1.0),.26),((.1,-.4,.2),.24)],k+11)); L.append(paint(ell((0,-.1,-.05),(2.2,1.0,.16),seg=20),'#5f7a3a','terre')); return L
def maison(k):
    C=[['#4f9a5c','#63ad70','#3f874c'],['#8a5fb0','#9d74c0','#764c9c'],['#3f86a8','#5299ba','#327492'],['#c4552f','#d56a42','#ab4524'],['#7fb7d6','#97c8e2','#6aa3c4'],['#a03a5e','#b45072','#8a2d4e']][k]
    w,d=2.5,2.1; L=[cubes([((0,0,.8),(w,d,1.6),(0,0,0),'#f1e4c6')],'enduit')]; W_='#7b5434'
    t=[((s*w/2,y,.8),(.13,.13,1.62),(0,0,0),W_) for s in(-1,1) for y in(-d/2,d/2)]+[((0,y,z),(w+.1,.11,.12),(0,0,0),W_) for y in(-d/2,d/2) for z in(.1,1.55)]+[((s*w/2,0,z),(.11,d+.1,.12),(0,0,0),W_) for s in(-1,1) for z in(.1,1.55)]+[((s*.52,-d/2,.8),(.1,.1,1.5),(0,0,0),W_) for s in(-1,1)]+[((s*w/2,s2*.55,.8),(.09,.1,1.55),(s2*.38,0,0),W_) for s in(-1,1) for s2 in(-1,1)]; L.append(cubes(t,'bois',jit=.08))
    c=[((-w/2+.13+i*.31,-d/2-.02,.12+.17*(j)),(.28,.07,.15),(0,0,0),['#b0a596','#c4baab','#9a9082'][(i+j)%3]) for i in range(8) for j in range(2) if abs(-w/2+.13+i*.31)>.36]; L.append(cubes(c,'pierre'))
    L.append(cubes([((0,-d/2-.05,.66),(.62,.07,1.2),(0,0,0),C[2])]+[((-.21+.14*i,-d/2-.09,.66),(.125,.03,1.14),(0,0,0),C[i%3]) for i in range(4)]+[((0,-d/2-.35,.05),(1.0,.55,.1),(0,0,0),'#c9bfb0')],'bois')); L.append(paint(ell((.2,-d/2-.12,.64),.035,seg=10),'#f3cf6b','laiton',rough=.3,metal=.8))
    for s in(-1,1): L+=fenetre(s*.88,-d/2,.95,.36,.44)
    L+=fenetre(w/2,0,.95,.5,.5,1.5708)+fenetre(-w/2,0,.95,.5,.5,-1.5708); L.append(pignon(w,d,1.58,1.0,'#f1e4c6')); L.append(cubes(tuiles(w+.1,d,1.6,1.02,C),'tuile',jit=.06))
    L.append(cubes(briques(.42,.95,1.95,0,-.21,cx=.7,cy=.42,bw=.21,bh=.12)+briques(.42,.95,1.95,0,-.21,3.14159,cx=.7,cy=.42,bw=.21,bh=.12)+briques(.42,.95,1.95,0,-.21,1.5708,cx=.7,cy=.42,bw=.21,bh=.12)+briques(.42,.95,1.95,0,-.21,-1.5708,cx=.7,cy=.42,bw=.21,bh=.12)+[((.7,.42,2.95),(.54,.54,.09),(0,0,0),'#e0cfae')],'brique'))
    for s in(-1,1): L.append(cubes([((s*.88,-d/2-.14,.63),(.5,.2,.14),(0,0,0),'#a5764a')],'bois')); L.append(touffe([((s*.88-.13,-d/2-.14,.76),.1),((s*.88+.13,-d/2-.14,.76),.1)],3,.05)); L+=[paint(ell((s*.88-.17+.115*i,-d/2-.2,.82+.02*(i%2)),.032,seg=8),['#ff6f91','#ffe27a','#ffffff','#b48aff'][(i+k)%4],'legume') for i in range(4)]
    L.append(lierre([((-w/2-.02,-.7,.3),.28),((-w/2-.02,-.9,.8),.24),((w/2,.8,.3),.28)],k+21)); return L
def coffre():
    b=[((0,0,.2),(.84,.54,.38),(0,0,0),'#8a5c38')]+[((-.35+.14*i,-.275,.2),(.13,.02,.36),(0,0,0),['#a87248','#9a6640','#b58056'][i%3]) for i in range(6)]; L=[cubes(b,'bois',jit=.05)]; l=lathe([(.28,-.42),(.28,.42)],n=26,rot=(0,1.5708,0)); L.append(T(paint(l,lambda p:mix(srgb('#8f5f3a'),srgb('#c08a5c'),.5+.5*math.sin(math.atan2(p.z,p.y)*13)),'bois'),(0,0,.38))); LA=dict(rough=.3,metal=.8)
    for x in(-.32,.32): L.append(paint(tube([(x,.285*math.cos(a),.38+.285*math.sin(a)) for a in np.linspace(0,3.1416,12)],.032,6),'#e0a93f','laiton',**LA)); L.append(cubes([((x,-.29,.2),(.075,.03,.38),(0,0,0),'#e0a93f'),((x,.28,.2),(.075,.03,.38),(0,0,0),'#e0a93f')],'laiton'))
    L.append(cubes([((0,-.3,.37),(.17,.05,.2),(0,0,0),'#f3cf6b'),((0,-.33,.35),(.04,.02,.08),(0,0,0),'#2a1a10')],'laiton')); return L
def ponton():
    c=[]; rs=random.Random(2)
    for k in range(17): c.append(((rs.uniform(-.03,.03),.1+k*.33,.13+rs.uniform(-.008,.008)),(1.75,.29,.07),(0,0,rs.uniform(-.02,.02)),['#a5764a','#b98656','#97693f','#c49463'][k%4]))
    c+=[((s*.62,2.7,.05),(.12,5.5,.12),(0,0,0),'#7b5434') for s in(-1,1)]; L=[cubes(c,'bois',jit=.06)]
    for y in(.2,2.6,5.2):
        for s in(-1,1): L.append(paint(tube([(s*.88,y,-2.2),(s*.88,y,.55)],.085,9),lambda p:mix(srgb('#4a3424'),srgb('#9a7048'),smooth(-.7,.2,p.z)+.25*noise.noise(p*9)),'bois')); L.append(paint(tor((s*.88,y,.38),.1,.022,n=16,m=6),'#e6d4a8','corde'))
    return L
def feu():
    L=[paint(ell((math.cos(a)*.85,math.sin(a)*.85,.08),(.2,.17,.15),(0,0,a),12),mix(srgb('#7d766c'),srgb('#c0b7aa'),(k*.37)%1),'pierre',rough=.9) for k,a in enumerate(np.linspace(0,6.283,13)[:-1])]+[paint(ell((0,0,.0),(.75,.75,.09),seg=18),'#2f2620','terre')]
    for k in range(5): a=k*1.257; L.append(paint(tube([(math.cos(a)*.6,math.sin(a)*.6,.06),(math.cos(a+.4)*.05,math.sin(a+.4)*.05,.52)],.075,8),lambda p:mix(srgb('#2a1a14'),srgb('#8a5c38'),smooth(.1,.6,math.hypot(p.x,p.y))),'bois'))
    L.append(flamme((0,0,.15),1.9,8,6)); return L
def arroseur():
    LA=dict(rough=.3,metal=.75); return [paint(lathe([(0,0),(.32,0),(.34,.04),(.3,.1),(.12,.15),(.07,.2),(.055,.55),(.09,.6),(.09,.66),(.05,.7),(0,.7)],n=26),lambda p:mix(srgb('#4f6a78'),srgb('#a9bcc8'),smooth(0,.6,p.z)),'acier',rough=.35,metal=.6),paint(tor((0,0,.62),.095,.02,n=20,m=7),'#e0a93f','laiton',**LA),paint(tor((0,0,.05),.33,.02,n=26,m=7),'#e0a93f','laiton')]+[x for k in range(3) for a in[k*2.094] for x in(paint(tube(curve((0,0,.68),(math.cos(a)*.2,math.sin(a)*.2,.76),(math.cos(a)*.36,math.sin(a)*.36,.66),8),.024,7),'#d9a03c','laiton'),paint(T(lathe([(.02,0),(.055,.06),(.06,.075),(0,.08)],n=12),(math.cos(a)*.35,math.sin(a)*.35,.67),(0,2.2,a)),'#1f9a93','email',rough=.25))]
def lanterne():
    v=lambda p:mix(srgb('#14392c'),srgb('#3a7a62'),.5+.6*noise.noise(p*7)); L=[paint(lathe([(0,0),(.27,0),(.27,.06),(.2,.1),(.17,.24),(.09,.3),(.065,.5),(.05,1.3),(.09,1.36),(.05,1.42),(.05,1.46),(.18,1.5),(.18,1.54),(0,1.54)],n=20),v,'fonte',rough=.45,metal=.4)]
    L.append(paint(lathe([(.14,1.54),(.23,1.92),(0,1.92)],n=6),'#ffe9a8','lueurlampe',**EM('#ffbe4a',1.3))); L+=[paint(tube([(math.cos(a)*.145,math.sin(a)*.145,1.54),(math.cos(a)*.235,math.sin(a)*.235,1.92)],.015,5),v,'fonte') for a in np.linspace(0,6.283,7)[:-1]]
    L+=[paint(lathe([(.29,1.91),(.27,1.95),(.12,2.1),(.05,2.14),(.05,2.2),(0,2.24)],n=6),v,'fonte',shade=False),paint(tor((0,0,1.37),.06,.018,n=16,m=6),'#e0a93f','laiton',rough=.3,metal=.8)]; return L
def labour():
    n,m=26,9; v=[];f=[]
    for i in range(n+1):
        for j in range(m+1):
            x,y=j/m*1.24-.62,i/n*1.24-.62; e=max(abs(x),abs(y))/.62; z=.17+.045*math.cos(y*4*math.pi*2/1.24)+.022*noise.noise(Vector((x*7,y*9,1)))-(.12 if e>.985 else .02*smooth(.85,.98,e)); v.append((x,y,z))
    for i in range(n):
        for j in range(m): a=i*(m+1)+j; f.append((a,a+1,a+m+2,a+m+1))
    return [paint(from_data(v,f),lambda p:mix(srgb('#a89a8c'),srgb('#ffffff'),smooth(.1,.225,p.z)+.35*noise.noise(p*13)),'terre',rough=.95)]
def friche():
    n=10; v=[];f=[]
    for i in range(n+1):
        for j in range(n+1): x,y=j/n*1.26-.63,i/n*1.26-.63; e=max(abs(x),abs(y))/.63; v.append((x,y,.11+.03*noise.noise(Vector((x*4,y*4,3)))-(.11 if e>.99 else 0)))
    for i in range(n):
        for j in range(n): a=i*(n+1)+j; f.append((a,a+1,a+n+2,a+n+1))
    L=[paint(from_data(v,f),lambda p:mix(srgb('#7a5f3a'),srgb('#7fa84a'),.5+.9*noise.noise(p*3.2)),'terre',rough=.95)]; rs=random.Random(4); H=[]
    for k in range(9):
        x,y=rs.uniform(-.5,.5),rs.uniform(-.5,.5)
        for q in range(3): a=rs.random()*6.3; h=.1+.08*rs.random(); H.append(tube([(x,y,.1),(x+math.cos(a)*.02,y+math.sin(a)*.02,.1+h*.6),(x+math.cos(a)*.06,y+math.sin(a)*.06,.1+h)],lambda t:.013*(1-t)+.001,3))
    L.append(paint(join(H),g('#4f8a30','#b0d85a',.1,.26),'feuille')); return L
def broussaille():
    L=[touffe([((-.16,.08,.3),.34),((.24,-.12,.24),.27),((.2,.26,.2),.24)],1.15,.13),paint(ell((-.36,-.32,.08),(.2,.17,.14),(0,0,.4),10),lambda p:mix(srgb('#7d766c'),srgb('#b9b0a2'),.5+.7*noise.noise(p*7)),'pierre',shade=False,rough=.9)]; b=tube([(-.1,-.46,.1),(.42,-.38,.12)],.085,9); L.append(paint(b,lambda p:mix(srgb('#4f3524'),srgb('#96694a'),.5+.7*noise.noise(p*9)),'ecorce',rough=.9)); L+=crown(5,.45,.09,1.0,1.0,V3,z=.02,r=.05,crink=.01,seg=7,ac=2)
    L+=[paint(ell(p,.045,seg=8),c,'legume') for p,c in(((-.12,-.22,.5),'#ffc4dc'),((.3,-.34,.36),'#fff0a0'),((-.36,-.05,.46),'#ffc4dc'))]; return L
def tas():
    L=[paint(ell((x,y,s*.42),(s,s*.85,s*.7),(.2*k,.1*k,k),14),lambda p:mix(mix(srgb('#7d766c'),srgb('#c0b7aa'),.5+.8*noise.noise(p*5)),srgb('#6f9a41'),.8*smooth(.0,.35,noise.noise(p*3))*smooth(.15,.35,p.z)),'pierre',shade=False,rough=.9) for k,(x,y,s) in enumerate(((-.12,.1,.44),(.4,-.12,.3),(-.45,-.25,.26),(.1,-.42,.2)))]
    L+=[paint(tube([(-.5,-.1,.35),(.1,-.2,.72),(.55,-.35,.95)],.055,10),lambda p:mix(srgb('#7a4a30'),srgb('#9fb0bc'),smooth(-.1,.25,noise.noise(p*7))),'acier',rough=.5,metal=.6),T(paint(tor((0,0,0),.24,.045,n=20,m=7),'#a8683a','rouille',rough=.7,metal=.3),(.42,.2,.5),(.9,.4,0)),cubes([((-.3,-.35,.5),(.5,.34,.05),(.35,.4,.2),'#c4704a'),((-.1,-.5,.42),(.4,.3,.05),(.5,-.2,.9),'#b05a3a'),((.3,.42,.3),(.7,.12,.09),(.2,.3,.6),'#8a5f3a')],'brique')]
    L+=[paint(T(lathe([(.09,-.03),(.16,-.03),(.16,.03),(.09,.03)],n=12,rad=lambda a,z:1+.14*(math.cos(a*6)>0)),(-.42,.3,.5),(.7,.5,0)),'#8d9aa6','acier',shade=False)]+crown(6,.4,.08,.9,1.0,V3,z=.02,r=.5,crink=.01,seg=7,ac=2); return L
def buissonb():
    L=[touffe([((0,0,.45),.46),((.36,.1,.34),.32),((-.34,.12,.34),.34),((.05,-.3,.32),.32)],1.0,.13)]; rs=random.Random(6)
    for k in range(13): a=k*2.4; h=.3+.6*((k*.381)%1); r=.52*math.sqrt(max(.1,1-((h-.42)/.62)**2)); L.append(paint(ell((math.cos(a)*r,math.sin(a)*r-.02,h),.058,seg=8),mix(srgb('#5a1f78'),srgb('#a34fc4'),rs.random()),'legume',rough=.2))
    return L
def sauvage(): 
    L=crown(8,.45,.13,1.05,1.0,V1,z=0,r=.05,crink=.012,seg=8,ac=4)
    for k in range(6): a=k*1.047; h=.55+.18*(k%3); e=(math.cos(a)*.25,math.sin(a)*.25,h); L+=[stem((0,0,0),(math.cos(a)*.07,math.sin(a)*.07,h*.7),e,.013,.008),bloom(e,6,.12,.09,.4,(('#ff86b0','#ffe0ec','#ffb0cc'),('#ffb52a','#fff0a0','#ffd45a'))[k%2],'#fff3c0' if k%2==0 else '#c4551f',tilt=(-math.sin(a)*.5,math.cos(a)*.5,0))]
    return L
def ampoule(): return [paint(ell((0,0,0),.1,seg=12),'#ffffff','verre',rough=.2),paint(lathe([(.045,.07),(.05,.13),(0,.14)],n=10),'#d9a03c','laiton',rough=.3,metal=.8)]
def cage():
    LA=dict(rough=.3,metal=.75); L=[paint(lathe([(0,.1),(1.5,.1),(1.6,.05),(1.6,0)],n=30),lambda p:mix(srgb('#5f7280'),srgb('#a3b4bf'),.5+.6*noise.noise(p*3)),'zinc',rough=.45,metal=.4),paint(tor((0,0,.1),1.52,.05,n=40,m=8),'#d9a441','laiton',**LA),paint(tor((0,0,2.7),1.5,.06,n=40,m=8),'#d9a441','laiton'),paint(lathe([(1.55,2.72),(1.3,2.95),(.5,3.3),(.2,3.36),(.12,3.5),(0,3.52)],n=30),lambda p:mix(srgb('#5f7280'),srgb('#a3b4bf'),smooth(2.7,3.4,p.z)),'zinc')]
    for a in np.linspace(.5,2.64,13)+math.pi*.0: 
        x,y=math.cos(a)*1.45,math.sin(a)*1.45; L.append(paint(tube([(x,y,.1),(x,y,2.7)],.034,6),'#e8bd5b','laiton'))
    for a in(-.55,3.69): x,y=math.cos(a)*1.45,math.sin(a)*1.45; L.append(paint(tube([(x,y,.1),(x,y,2.7)],.065,8),'#c98f3c','laiton'))
    for z in(.9,1.8): L.append(paint(tube([(math.cos(a)*1.45,math.sin(a)*1.45,z) for a in np.linspace(.0,3.14,20)],.026,6),'#c98f3c','laiton'))
    L+=[paint(tube([(0,0,3.5),(0,0,14)],.05,6),'#39424f','fonte',rough=.6),paint(lathe([(.04,2.5),(.14,2.42),(.13,2.3),(0,2.26)],n=12),'#ffe2a0','lueurlampe',**EM('#ffb850',1.2))]; return L
def caisse():
    c=[((0,0,.36),(.74,.74,.66),(0,0,0),'#7b5434')]
    for a in range(4):
        R=a*1.5708
        for i in range(4): x=-.29+.195*i; c.append(((x*math.cos(R)+.385*math.sin(R),x*math.sin(R)-.385*math.cos(R),.36),(.18,.04,.66),(0,0,R),['#b98656','#a5764a','#c49463','#ad7c4e'][(i+a)%4]))
        for z in(.07,.65): c.append(((.41*math.sin(R),-.41*math.cos(R),z),(.86,.045,.11),(0,0,R),'#8a5f3a'))
        c.append(((.415*math.sin(R),-.415*math.cos(R),.36),(.8,.035,.1),(0,-.62,R),'#8a5f3a'))
    c+=[((-.29+.195*i,0,.71),(.18,.8,.04),(0,0,0),['#b98656','#c49463','#a5764a'][i%3]) for i in range(4)]; return [cubes(c,'bois',jit=.05)]
def cocon():
    rs=random.Random(4); B=[ell((0,0,.75),(.5,.48,.68))]+[ell((math.cos(k*2.4)*.44*math.sqrt(max(.05,1-((k/22-.5)*2)**2)),math.sin(k*2.4)*.42*math.sqrt(max(.05,1-((k/22-.5)*2)**2)),.12+1.25*k/22),.13+.06*rs.random(),seg=10) for k in range(22)]
    L=[corps(B,.034,3,1700,SC(.0,1.4),.02,9,'corps',.95)]
    for k in range(3): L.append(paint(tube([(math.cos(t*.42+k*2)*.58*math.sin(math.pi*(.12+t/30)),math.sin(t*.42+k*2)*.56*math.sin(math.pi*(.12+t/30)),.1+t*.062) for t in range(22)],.03,6),'#0f0c16','corps'))
    L+=[paint(ell((s*.13,-.53,.92),(.055,.04,.075),seg=12),'#a9ecff','lueur',**EM('#5fd0ff',1.4)) for s in(-1,1)]; return L
# ---- murs et accessoires des étages (1 x 1, environ 1,6 de haut)
def mur_ronce(): return [cubes([((0,0,.25),(1,1,.5),(0,0,0),'#5a4632')],'terre'),touffe([((-.2,-.15,.75),.5),((.25,.2,.9),.5),((.1,-.25,1.25),.36),((-.25,.25,1.25),.34)],.42,.21),paint(ell((.3,-.42,1.1),(.09,.05,.09),seg=8),'#ffc4dc','legume'),paint(ell((-.3,-.45,.8),(.08,.05,.08),seg=8),'#fff0a0','legume')]
def mur_sporeux():
    L=[paint(lathe([(.42,0),(.32,.3),(.27,.8),(.3,1.15)],n=12),g('#7d6f94','#e6daf0',0,1.1),'legume',rough=.7),paint(lathe([(.3,1.12),(.66,1.08),(.72,1.2),(.55,1.48),(.25,1.64),(0,1.66)],n=16),lambda p:mix(srgb('#432068'),srgb('#9a62c8'),smooth(1.05,1.6,p.z)+.25*noise.noise(p*4)),'legume',rough=.55)]
    return L+[paint(ell((math.cos(a)*.5,math.sin(a)*.5,1.42),(.1,.1,.05),seg=8),'#7ff0de','lueur',**EM('#3fd8c4',.9)) for a in(.5,2.4,4.6)]+[paint(ell((-.38,-.38,.22),(.16,.16,.1),seg=10),'#5fd6c4','lueur')]
def mur_encrier():
    rs=random.Random(6); c=[((0,0,.86),(.96,.7,1.72),(0,0,0),'#4f3422'),((0,0,1.75),(1.02,1.0,.09),(0,0,0),'#8a5c38'),((0,0,.05),(1.02,1.0,.1),(0,0,0),'#8a5c38'),((-.48,0,.9),(.07,.96,1.7),(0,0,0),'#7a5233'),((.48,0,.9),(.07,.96,1.7),(0,0,0),'#7a5233')]
    for sy in(-1,1):
        for z in(.12,.66,1.2):
            c.append(((0,sy*.42,z),(.92,.2,.045),(0,0,0),'#8a5c38')); x=-.42
            while x<.38: w=.07+.06*rs.random(); h=.3+.14*rs.random(); c.append(((x+w/2,sy*.4,z+.03+h/2),(w*.92,.16,h),(0,rs.choice((0,0,0,.12)),0),rs.choice(['#c4552f','#3f86a8','#e0b04a','#4f9a5c','#8a5fb0','#a8324a','#e8dcc0']))); x+=w
    return [cubes(c,'bois',jit=.07)]
def mur_brasero(): return [cubes([((0,0,.8),(.9,.9,1.6),(0,0,0),'#4a2a22')],'pierre'),cubes(sum([briques(.96,1.55,0,0,-.46,a,bw=.32,bh=.194,seed=i+2,cols=['#a04a30','#b5603f','#8a3a26','#c47050']) for i,a in enumerate((0,1.5708,3.14159,-1.5708))],[])+[((0,0,1.62),(1.04,1.04,.12),(0,0,0),'#d9c3a0')],'brique',jit=.08)]
def mur_glacon(): return [cristal((0,.02,0),1.62,.46,(.03,0,.3)),cristal((-.3,-.22,0),1.05,.28,(.1,-.14,.2)),cristal((.32,.2,0),1.2,.27,(-.1,.16,.8)),cristal((.28,-.32,0),.75,.2,(.2,.2,.1)),paint(ell((0,0,.05),(.62,.6,.2),seg=12),'#ffffff','neige',rough=.8)]
def mur_masque():
    v=[];f=[];n=24
    for j in range(2):
        for i in range(n+1): x=i/n*1.02-.51; v.append((x,-.4+.07*math.sin(x*30),j*1.8+.0))
    for i in range(n): f.append((i,i+1,i+n+2,i+n+1))
    a=from_data(v,f); b=cop(a,rot=(0,0,3.14159)); L=[paint(join([a,b]),lambda p:mix(srgb('#43102a'),srgb('#b03a5c'),.5+.5*math.sin(p.x*30*(1 if p.y<0 else -1)+math.pi)),'velours',rough=.9),cubes([((0,0,.85),(1.0,.62,1.7),(0,0,0),'#2a0c1c')],'corps'),cubes([((0,0,1.82),(1.04,1.0,.13),(0,0,0),'#d9a441'),((0,0,.05),(1.04,1.0,.1),(0,0,0),'#6a4a2a')],'laiton',rough=.4,metal=.5)]
    return L+[paint(ell((-.36+.24*i,-.5,1.72),(.09,.05,.09),seg=8),'#f3cf6b','laiton') for i in range(4)]
def pr_ronce(): return [paint(lathe([(.2,0),(.26,.02),(.33,.38),(.38,.4),(.38,.47),(.33,.48),(.3,.4),(0,.4)],n=18),lambda p:mix(srgb('#a8482a'),srgb('#e08a60'),.5+.6*noise.noise(p*6)),'terre')]+crown(9,.95,.24,1.25,1.5,V1,z=.4,r=.05,crink=.02,seg=10,ac=4)
def pr_sporeux(): return [x for px,py,s in((0,0,1),(.3,-.12,.6),(-.22,-.2,.5)) for x in[T(J_(paint(lathe([(.09,0),(.06,.2),(.07,.42)],n=10),g('#b8a8c8','#fff5ff',0,.4),'legume'),paint(lathe([(.07,.4),(.27,.4),(.28,.46),(.18,.62),(0,.68)],n=16),g('#2fa89a','#a0fff0',.4,.66),'lueur3fd8c4',**EM('#3fd8c4',.55))),(px,py,0),(py*.6,-px*.6,0),s)]]
def pr_encrier():
    rs=random.Random(3); c=[]
    z=0
    for k in range(6): h=.09+.05*rs.random(); r=rs.uniform(-.5,.5); w,d=.62-.03*k,.44-.02*k; col=rs.choice(['#c4552f','#e0b04a','#3f86a8','#4f9a5c','#8a5fb0']); c+=[((0,0,z+h/2),(w,d,h),(0,0,r),'#f0e6cc'),((0,0,z+.012),(w+.03,d+.03,.024),(0,0,r),col),((0,0,z+h-.008),(w+.03,d+.03,.02),(0,0,r),col)]; z+=h+.005
    return [cubes(c,'papier',jit=.05)]+[leaf(1.0,.07,1.35,.5,('#2f6b45','#7fbf6a','#b5e0a0'),rot=a,at=(math.cos(a)*.45,math.sin(a)*.45,0),crink=.004,seg=8,ac=2) for a in(.4,1.1,1.7,2.5)]
def pr_brasero():
    L=[paint(lathe([(0,0),(.26,0),(.3,.08),(.34,.42),(.32,.44),(.29,.38),(0,.38)],n=18),lambda p:mix(srgb('#8a6238'),srgb('#dcb478'),.5+.5*math.sin(math.atan2(p.y,p.x)*16)*math.sin(p.z*60)),'osier',rough=.85)]; b=lambda p:mix(srgb('#a8602a'),srgb('#f3cf8a'),smooth(.35,.62,p.z)+.3*noise.noise(p*8))
    return L+[paint(ell((x,y,.46+.05*i),(.2,.1,.09),(0,.2*i,a),14),b,'pain',rough=.6) for i,(x,y,a) in enumerate(((-.08,0,.3),(.1,.08,1.2),(.05,-.12,-.5)))]+[paint(tube([(.12,.1,.3),(.28,.2,.95)],lambda t:.06-.01*t,9),b,'pain')]
def pr_glacon(): return [cristal((0,0,0),1.1,.2,(.06,.05,0)),cristal((.24,-.06,0),.7,.14,(0,.25,.4)),cristal((-.2,.08,0),.62,.13,(-.1,-.3,.9)),paint(ell((0,0,.0),(.42,.4,.14),seg=14),'#ffffff','neige',rough=.8)]
def pr_masque():
    LA=dict(rough=.28,metal=.8); L=[paint(lathe([(0,0),(.24,0),(.25,.03),(.1,.08),(.035,.14),(.03,.55),(.06,.6),(.03,.65),(.03,1.0)],n=16),'#d9a441','laiton',**LA)]
    for x in(-.24,0,.24): z=1.02 if x else 1.12; L+=[paint(tube(curve((0,0,.92),(x,0,.88),(x,0,z),7),.022,6),'#d9a441','laiton'),paint(lathe([(.03,0),(.055,.03),(.035,.04),(.032,.18),(0,.185)],(x,0,z),10),'#fff6e0','cire'),T(paint(tube([(0,0,0),(0,0,.05),(0,0,.13)],lambda t:.03*math.sin(math.pi*min(1,.3+.7*t))+.001,7),'#ffd45a','flamme',**EM('#ff9a2a',1.8)),(x,0,z+.19))]
    return L
def baie(): return [paint(ell(p,.13,seg=14),lambda q,p=p:mix(srgb('#4a1a68'),srgb('#a04cc8'),smooth(p[2]-.12,p[2]+.12,q.z)),'legume',rough=.15) for p in((0,0,.3),(.2,-.1,.25),(-.18,-.1,.24),(0,-.22,.2),(.08,-.05,.44))]+crown(3,.3,.17,.7,.8,V1,z=.45,crink=.01,seg=7,ac=4)
def poisson():
    b=ell((0,0,.4),(.42,.14,.21),seg=22); c=lambda p:mix(mix(srgb('#eef8fb'),srgb('#6fb4d0'),smooth(.33,.5,p.z)),srgb('#2f6f94'),.6*smooth(.5,.6,p.z)+.25*(math.sin(p.x*60)*math.sin(p.z*60)>.5)); L=[paint(b,c,'legume',rough=.15,metal=.15)]
    L+=[leaf(.26,.34,.0,.1,('#3f86a8','#9ad0e4','#d0eefa'),at=(-.36,0,.4),rot=3.14159,seg=6,ac=4,notch=1.2)]; L[-1]=T(L[-1],(0,0,.4),(1.57,0,0)) if False else L[-1]
    return L+[paint(ell((.29,-.11,.45),(.04,.03,.04),seg=12),'#ffffff','oeil',rough=.1),paint(ell((.3,-.135,.45),(.022,.014,.024),seg=10),'#10131c','oeil'),paint(tube(curve((-.1,0,.6),(.0,0,.74),(.12,0,.61),6),lambda t:.03*math.sin(math.pi*(.1+.8*t)),6,True,.3),'#3f86a8','legume')]
def bois(): return [x for x0,z in((-.17,.14),(.17,.14),(0,.42)) for x in(T(paint(tube([(-.45,0,0),(.45,0,0)],.15,14),lambda p:mix(srgb('#553722'),srgb('#9a6b47'),.5+.7*noise.noise(Vector((p.x*3,p.y*14,p.z*14)))),'ecorce',rough=.9),(0,x0,z)),T(paint(tube([(-.456,0,0),(.456,0,0)],.122,14),lambda p:mix(srgb('#c99a62'),srgb('#f0cf9a'),.5+.5*math.sin(math.hypot(p.y,p.z)*130)),'bois'),(0,x0,z)))]
def ferraille(): return [T(paint(lathe([(.12,-.06),(.25,-.06),(.25,.06),(.12,.06),(.12,-.06)],n=24,rad=lambda a,z:1+.13*(math.cos(a*8)>0)),'#9fb0bc','acier',shade=False,rough=.35,metal=.8),(-.1,0,.32),(1.0,0,.3)),T(paint(tor((0,0,0),.15,.05,n=20,m=8),'#b0703c','rouille',rough=.6,metal=.5),(.24,-.1,.2),(.3,.3,0)),paint(tube([(-.35,-.25,.08),(.4,.1,.16)],.045,8),'#7d8b98','acier'),T(paint(lathe([(0,0),(.11,0),(.11,.08),(.05,.08),(.05,.3),(0,.3)],n=6),'#d0a04a','laiton',shade=False,rough=.35,metal=.7),(.2,.15,.36),(.4,.6,0))]
def cendre(): 
    b=corps([ell((0,0,.12),(.36,.32,.16)),ell((.1,.05,.24),(.2,.18,.12)),ell((-.14,-.05,.2),(.16,.15,.1))],.022,4,900,g('#24212c','#6a6474',.02,.36),.03,9,'corps',.98); return [b]+[paint(ell(p,.035,seg=8),'#ff9a3a','lueur',**EM('#ff6a14',2)) for p in((.12,-.2,.26),(-.2,-.2,.2),(.0,.0,.36),(.26,-.05,.18))]
def jeton(): return [T(J_(paint(lathe([(0,-.04),(.32,-.04),(.35,-.02),(.35,.02),(.32,.04),(.27,.04),(.26,.02),(0,.02)],n=36),lambda p:mix(srgb('#b87a14'),srgb('#ffd65e'),smooth(.0,.35,math.hypot(p.x,p.y))),'laiton',rough=.25,metal=.7),paint(cubes([((0,0,.03),(.08,.3,.03),(0,0,0),'#ffe89a')],'laiton'),'#ffe89a','laiton'),*[paint(cubes([((0,s*.1,.03),(.2,.07,.03),(0,0,s*.0),'#ffe89a')],'laiton'),'#ffe89a','laiton') for s in(-1,1)]),(0,0,.38),(1.25,0,.25))]
def main(): 
    sk=lambda p:mix(srgb('#f0ab8f'),srgb('#d98a6c'),smooth(.5,.1,p.z)); h=fuse([ell((0,0,.32),(.19,.09,.2),seg=20)]+[tube(curve((-.14+.09*i,0,.42),(-.15+.095*i,-.0,.6),(-.15+.1*i,-.02,.7+(.06 if i in(1,2) else 0)),6),.048,10) for i in range(4)]+[tube(curve((.14,0,.28),(.27,-.03,.36),(.3,-.05,.5),6),.052,10)],.022,3,1200); return [paint(h,sk,'peau',rough=.6),paint(lathe([(.13,.0),(.15,.0),(.16,.14),(.13,.15)],n=20),'#dd9a2c','tissu')]
BA={k:globals()[k] for k in 'station roue monteplat puits cheminee coffre ponton feu arroseur lanterne labour friche broussaille tas buissonb sauvage ampoule cage caisse cocon mur_ronce mur_sporeux mur_encrier mur_brasero mur_glacon mur_masque pr_ronce pr_sporeux pr_encrier pr_brasero pr_glacon pr_masque baie poisson bois ferraille cendre jeton main'.split()}
if __name__=='__main__':
    import sys; from exp import sortie
    big=set('station monteplat puits cheminee cage ponton'.split()); D={}
    for k,f in BA.items(): D[k]=(f,{'station':9000,'puits':5000,'monteplat':6000,'cheminee':3600,'broussaille':760,'tas':1500,'buissonb':1300,'sauvage':1200,'cage':3200,'cocon':2200,'mur_ronce':560,'mur_sporeux':460,'mur_glacon':200,'mur_masque':420,'pr_ronce':620,'pr_sporeux':600,'pr_encrier':520,'pr_brasero':700,'pr_masque':620,'feu':2000,'arroseur':1500,'lanterne':1300,'friche':420,'ferraille':900,'main':1100}.get(k,0) if k not in('station','monteplat','puits','cheminee') else 0,None if k in('labour','friche','ampoule') else ((.7 if k in big else .35),.62,(.36,.33,.4),0))
    for k in range(2): D[f'ruine{k}']=((lambda k=k:ruine(k)),0,(.6,.62,(.36,.33,.4),0))
    for k in range(6): D[f'maison{k}']=((lambda k=k:maison(k)),0,(.6,.62,(.36,.33,.4),0))
    D['arrosoir']=((lambda:[arrosoir()]),1700,None); D['beche']=((lambda:[beche()]),0,None); sortie(D,sys.argv[1:])
