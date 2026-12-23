from jardin import *
EM=lambda c,s=1.6:dict(emit=tuple(srgb(c)),strength=s)
def oeil(x,y,z,r,c1,c2,yaw=0,pup='#1a0c08',cerne='#0f0b12',sl=.32,h=1.25,glow=1.5,mat='lueur'):
    d=Vector((math.sin(yaw),-math.cos(yaw),0)); c=Vector((x,y,z)); R=(0,0,yaw)
    return [paint(ell(c,(r*1.28,r*.75,r*h*1.24),R,16),cerne,'corps'),paint(ell(c+d*r*.42,(r,r*.55,r*h),R,18),g(c1,c2,z-r,z+r*.6),mat+c1[1:],**EM(c1,glow)),paint(ell(c+d*r*.93,(r*sl,r*.2,r*h*.62),R,12),pup,'corps')]
def corps(L,vox,it,n,cf,amp=.012,fr=14,mat='corps',rough=.9,**k):
    b=fuse(fl(L),vox,it,n,.45)
    for v in b.data.vertices: v.co+=v.normal*amp*noise.noise(v.co*fr)
    return paint(b,cf,mat,rough=rough,**k)
def flamme(at,s=1,n=7,seed=1):
    rs=random.Random(seed); L=[]
    for k in range(n):
        a=k/n*6.283; r=.09 if k else 0; h=(.34 if k else .52)*(.8+.4*rs.random()); x,y=math.cos(a)*r,math.sin(a)*r; L.append(paint(tube(curve((x,y,0),(x*1.9+.03,y*1.9,h*.55),(x*.7+.05*math.sin(k),y*.7,h),9),lambda t:.085*math.sin(math.pi*min(1,.3+.7*t))**.8+.002,9),lambda p:mix(srgb('#ffe88a'),srgb('#ff4a12'),smooth(.02,.45,p.z)),'flamme',**EM('#ff7a1c',1.5)))
    return T(J_(L),at,(0,0,seed),s)
def epines(c,r,n,h,col,seed=2,zmin=-.4,sq=1):
    L=[]; 
    for k in range(n):
        z=1-2*(k+.5)/n; q=math.sqrt(1-z*z); a=k*2.4+seed; d=Vector((math.cos(a)*q,math.sin(a)*q,z*sq))
        if z<zmin or d.y<-.72: continue
        p=Vector(c)+Vector((d.x*r,d.y*r,d.z*r)); L.append(tube([p-d*.03,p+d*h*.5+Vector((0,0,.03)),p+d*h+Vector((0,0,.09*h/.3))],lambda t:h*.2*(1-t)+.002,6))
    return paint(join(L),col,'corps')
def escarbille():
    b=ell((0,0,.36),(.22,.2,.2),seg=18); m=b.modifiers.new('d','DECIMATE'); m.ratio=.4; apply(b)
    L=[paint(b,lambda p:mix(srgb('#2a1512'),srgb('#7a3020'),smooth(.18,.5,p.z)+.4*noise.noise(p*9)),'corps',shade=False)]
    for k in range(7): a=.9+k*.75; L.append(paint(tube([(math.sin(a)*.2,.0+math.cos(a)*.185,.27),(math.sin(a+.1)*.222,math.cos(a+.1)*.2,.34),(math.sin(a-.04)*.2,math.cos(a-.04)*.185,.43)],.011,5),'#ffb040','lueur',**EM('#ff7a1c',2)))
    L.append(flamme((0,.02,.48),.95,7,3)); 
    for s in(-1,1): L+=oeil(s*.085,-.155,.38,.05,'#ff9a1f','#fff0a0',s*.45,sl=.4)+[paint(tube(curve((s*.09,-.02,.2),(s*.13,-.04,.1),(s*.12,-.09,.02),6),lambda t:.032-.008*t,8),'#2a1512','corps'),paint(tube(curve((s*.19,0,.33),(s*.3,-.06,.34),(s*.33,-.12,.43),6),lambda t:.028-.01*t,8),'#4a2018','corps')]
    return L
def goudron():
    B=[ell((0,0,.52),(.66,.6,.5)),ell((0,0,.14),(.82,.76,.16)),ell((.42,-.1,.95),.17),ell((-.35,.1,1.02),.22),ell((.05,.1,1.18),.2)]+[ell((math.cos(a)*.78,math.sin(a)*.74,.07),(.17,.15,.075),seg=12) for a in(.3,1.2,2.4,3.4,4.3,5.5)]
    c=lambda p:mix(srgb('#0d0c13'),srgb('#38344c'),smooth(.2,1.35,p.z)*.8+.25*noise.noise(p*4))
    L=[corps(B,.036,6,2400,c,.02,7,'goudron',.16)]
    for x,y,z,r in((.34,-.4,.95,.075),(-.42,-.32,.84,.055),(.5,.2,.8,.09),(-.1,.45,1.0,.08)): L.append(paint(ell((x,y,z),r,seg=14),'#4a4660','goudron'))
    for s in(-1,1): L+=oeil(s*.21,-.5,.72,.095,'#3fd0ff','#d8f8ff',s*.32,'#06222e','#05050a')+[corps([ell((s*.62,-.3,.42),(.15,.17,.14)),ell((s*.68,-.5,.3),(.11,.13,.1)),ell((s*.7,-.56,.16),(.06,.06,.13))],.028,4,360,c,.006,9,'goudron')]
    L.append(paint(tube(curve((-.17,-.565,.45),(0,-.6,.39),(.17,-.565,.45),8),lambda t:.022*math.sin(math.pi*(.1+.8*t)),7),'#05050a','corps')); return L
def fumerolle():
    B=[ell((0,0,1.08),(.32,.29,.3))]+[ell((math.cos(k*2.4)*.24,.03+math.sin(k*2.4)*.2,1.1+.07*(k%4)),.13+.04*(k%3),seg=12) for k in range(9)]+[ell((.05*math.sin(k*1.5),.06*math.cos(k*1.2),.92-k*.12),(.24-.032*k,.21-.028*k,.12),seg=12) for k in range(7)]+[ell((.1,.05,1.5),.1),ell((.17,.05,1.64),.06),ell((.14,.05,1.74),.034)]
    c=lambda p:mix(mix(srgb('#4c4462'),srgb('#a89fbe'),smooth(.35,1.35,p.z)+.2*noise.noise(p*7)),srgb('#d9d2ea'),.4*smooth(1.3,1.7,p.z)); L=[corps(B,.022,3,2300,c,.012,12,'corps',.95)]
    for s in(-1,1): L+=oeil(s*.12,-.275,1.1,.062,'#ff5fae','#ffe0f0',s*.35,'#3a0a22','#2a2438',.34,1.35)+[corps([ell((s*.33,-.12,.93),(.09,.1,.08),seg=12),ell((s*.4,-.22,.9),(.05,.07,.05),seg=10)],.018,3,220,c,.004,12)]
    L.append(paint(ell((0,-.31,.94),(.045,.03,.05),seg=12),'#1d1828','corps')); return L
def _suie(s,z,cf,n=34,seed=11,vis=.72):
    rs=random.Random(seed); B=[ell((0,0,z),(.33*s,.3*s,.3*s))]
    for k in range(n):
        h=1-2*(k+.5)/n; r=math.sqrt(1-h*h); a=k*2.39996; d=Vector((math.cos(a)*r,math.sin(a)*r,h))
        if d.y<-vis and abs(d.z)<.55: continue
        B.append(ell(Vector((0,0,z))+Vector((d.x*.31*s,d.y*.29*s,d.z*.29*s)),(.085+.06*rs.random())*s,seg=12))
    return B
SC=lambda z0,z1:(lambda p:mix(mix(srgb('#17131f'),srgb('#4b4259'),smooth(z0,z1,p.z)+.18*noise.noise(p*4)),srgb('#b0401c'),.5*smooth(z0+.35,z0,p.z)*smooth(-.1,.4,noise.noise(p*4))))
def zinc(p): return mix(srgb('#5e6f7c'),srgb('#a9bac6'),.5+.5*noise.noise(p*5))
def boss():
    c=SC(.1,2.6); L=[corps(_suie(3.6,1.25,None,44,5),.062,3,4200,c,.05,4.5,'corps',.95)]
    L.append(paint(lathe([(.5,2.05),(.46,2.2),(.45,2.95),(.52,3.0),(.52,3.1),(.42,3.12),(.38,2.9)],(.05,.05,0),26,(.0,.1,0)),zinc,'zinc',rough=.35,metal=.6)); L+=[paint(tor((.05+.1*z-.2,.05,z),.475,.035,(0,.1,0),n=26,m=7),'#c98f3c','laiton',rough=.3,metal=.8) for z in(2.3,2.75)]
    L.append(paint(lathe([(.95,2.12),(.9,2.17),(.5,2.2)],(-.0,.05,0),30,(0,.1,0)),zinc,'zinc')); L.append(flamme((.3,.05,3.0),1.0,6,2))
    for s in(-1,1):
        L+=oeil(s*.42,-1.03,1.42,.2,'#ff8a1f','#ffe58a',s*.38)+[paint(tube(curve((s*.16,-1.17,1.66),(s*.42,-1.14,1.76),(s*.74,-.95,1.92)),lambda t:.075*math.sin(math.pi*(.18+.7*t)),8,True,.8),'#0c0910','corps')]
        L.append(corps([ell((s*1.2,-.35,1.1),.34),ell((s*1.42,-.6,.8),.3),ell((s*1.45,-.75,.5),(.4,.38,.34))]+[ell((s*(1.2+.17*i),-1.05,.36),(.11,.16,.11),seg=12) for i in range(4)],.06,3,800,c,.03,5)); L.append(corps([ell((s*.5,-.2,.16),(.36,.46,.2))],.06,3,240,c,.02,5))
    L.append(paint(tube([(-.42+.12*i,-1.2-.03*math.sin(i*.45),.92+(.06 if i%2 else -.05)) for i in range(8)],.042,6),'#ff9a3a','lueur',**EM('#ff7a1c',1.8)))
    for k in range(12): a=.8+k*.41; L.append(paint(ell((math.sin(a)*1.12,.1+math.cos(a)*.95,.7+.5*math.sin(k*2.2)),(.1,.1,.07),(k,k,0),8),'#ff8a2e','lueur',**EM('#ff6a14',2))) 
    return L
def mere():
    c=SC(.1,3.4); L=[corps(_suie(5.2,1.75,None,56,9,.76)+[ell((math.cos(a)*1.75,math.sin(a)*1.6,.3),(.55,.5,.32)) for a in np.linspace(.3,6.5,11)],.085,3,6400,c,.075,3.2,'corps',.95)]
    for x,y,h,t in((-.75,.1,.95,-.25),(0,.15,1.25,0),(.78,.1,.85,.28)):
        L.append(T(J_(paint(lathe([(.4,0),(.33,.12),(.29,.6*h),(.3,.86*h),(.38,.9*h),(.38,h),(.27,h),(.25,.8*h)],n=20),lambda p:mix(srgb('#8a3d22'),srgb('#e0835a'),.5+.6*noise.noise(p*6)),'terre',rough=.8),paint(tor((0,0,.3*h),.325,.035,n=22,m=6),'#6f2f1a','terre'),flamme((0,0,.86*h),1.35,7,int(h*10))),(x,y,3.05-.12*abs(x)),(0,t,0)))
    E=[(-.55,-1.5,2.1,.27,-.33,'#ff4a2a','#ffd0a0'),(.55,-1.5,2.1,.27,.33,'#ff4a2a','#ffd0a0'),(-1.05,-1.2,2.55,.13,-.6,'#ff8a1f','#ffe58a'),(1.05,-1.2,2.55,.13,.6,'#ff8a1f','#ffe58a'),(-.22,-1.42,2.72,.115,-.1,'#ff8a1f','#ffe58a'),(.24,-1.42,2.76,.1,.1,'#ff8a1f','#ffe58a')]
    for x,y,z,r,yw,a,b in E: L+=oeil(x,y,z,r,a,b,yw)
    for s in(-1,1):
        L.append(paint(tube(curve((s*.2,-1.66,2.4),(s*.55,-1.66,2.52),(s*1.0,-1.4,2.72)),lambda t:.1*math.sin(math.pi*(.18+.7*t)),8,True,.8),'#0c0910','corps'))
        for zz,yy in((1.7,-.6),(.95,-.95)): L.append(corps([ell((s*1.75,yy*.5,zz),.36),ell((s*2.1,yy,zz-.25),.33),ell((s*2.2,yy-.4,zz-.45),(.38,.38,.32))]+[ell((s*(2.0+.17*i),yy-.8,zz-.5),(.1,.2,.1),(.3,0,0),12) for i in range(4)],.075,3,620,c,.035,4))
    L.append(paint(tube([(-.75+.15*i,-1.74+.1*abs(i-5)/5,1.35+(.12 if i%2 else -.1)+.05*abs(i-5)/2) for i in range(11)],.06,6),'#ff7a3a','lueur',**EM('#ff5a14',2)))
    for k in range(18): a=.7+k*.29; L.append(paint(ell((math.sin(a)*1.68,.1+math.cos(a)*1.5,1.0+.8*math.sin(k*2.2)),(.14,.14,.1),(k,k,0),8),'#ff8a2e','lueur',**EM('#ff6a14',2)))
    return L
def ronce():
    c=lambda p:mix(srgb('#2c4a24'),srgb('#6f9a3e'),smooth(.1,.95,p.z)+.35*noise.noise(p*7)); L=[corps([ell((0,0,.48),(.36,.33,.34))]+[tube([Vector((0,0,.48))+Vector((math.cos(t*.5+k)*math.cos(.9*math.sin(t*.31+k*2)),math.sin(t*.5+k)*math.cos(.9*math.sin(t*.31+k*2)),math.sin(.9*math.sin(t*.31+k*2))))*.385 for t in range(15)],.055,8) for k in range(5)],.022,2,2000,c,.008,14)]
    L.append(epines((0,0,.48),.4,46,.2,'#d9c98a',1,-.75)); 
    for s in(-1,1): L+=oeil(s*.135,-.36,.54,.07,'#ffc83a','#fff6c0',s*.35,'#2a1a08','#1c2a14')+[paint(tube(curve((s*.05,-.44,.66),(s*.13,-.45,.68),(s*.22,-.38,.74)),lambda t:.02*math.sin(math.pi*(.2+.7*t)),7),'#1c3014','corps'),corps([ell((s*.15,-.08,.1),(.1,.14,.08),seg=12)],.02,3,150,c,.005,14)]
    L.append(bloom((.12,.0,.86),6,.19,.13,.45,('#ff5f9a','#ffc9de','#ff8ab4'),'#ffe27a',tilt=(.2,.2,0))); L+=[leaf(.24,.13,.7,.9,V1,rot=a,at=(.05,.05,.84),seg=7,ac=4,crink=.01) for a in(1.8,3.6,5.3)]; return L
def sporeux():
    st=corps([ell((0,0,.28),(.22,.2,.24)),ell((0,0,.08),(.26,.23,.09))],.02,5,700,g('#d8c3a0','#fff2da',0,.45),.008,14,'legume',.7)
    ca=lathe([(.1,.44),(.34,.42),(.45,.46),(.47,.54),(.4,.71),(.24,.85),(.08,.91),(0,.915)],n=34); ca=T(ca,(0,.03,.1),(-.12,0,0)); 
    for v in ca.data.vertices: v.co+=v.co*.03*noise.noise(v.co*4)
    L=[st,paint(ca,lambda p:mix(srgb('#4f2380'),srgb('#a566dc'),smooth(.55,1.0,p.z)+.2*noise.noise(p*5)) if p.z>.56 else srgb('#cbb0e0'),'legume',rough=.5)]
    for a,t,r in((.4,.9,.075),(1.6,.55,.06),(2.7,1.0,.07),(3.9,.7,.085),(5.1,.95,.06),(4.7,.35,.07),(.9,.3,.055)): z=.57+.47*math.cos(t*1.25); q=.43*math.sin(t*1.25)+.03; L.append(paint(ell((math.cos(a)*q,math.sin(a)*q,z),(r,r,r*.6),(0,0,0),12),'#7ff0de','lueur',**EM('#3fd8c4',.9)))
    for s in(-1,1): L+=oeil(s*.095,-.2,.33,.056,'#ffe05a','#fffbd8',s*.35,'#2a1230','#5a3a50')+[corps([ell((s*.13,-.06,.03),(.09,.12,.05),seg=12)],.018,3,130,g('#b89a78','#e8d4b0',0,.08),.003)]
    L.append(paint(ell((0,-.215,.2),(.028,.02,.034),seg=10),'#4a2030','corps')); return L
def encrier():
    gl=lathe([(.0,.02),(.33,.02),(.41,.08),(.43,.25),(.38,.44),(.22,.56),(.19,.62),(.23,.65),(.23,.7),(.17,.71),(.15,.6)],n=32); L=[paint(gl,lambda p:mix(srgb('#0f1b46'),srgb('#4a68c4'),smooth(.05,.6,p.z)+.12*noise.noise(p*7)),'verre',rough=.1)]
    L.append(paint(tor((0,0,.675),.21,.032,n=28,m=8),'#d9a03c','laiton',rough=.28,metal=.85)); ink=lambda p:srgb('#121c4a')
    L.append(corps([ell((math.cos(a)*.4,math.sin(a)*.38,.03),(.16,.14,.05),seg=12) for a in np.linspace(0,6.283,8)[:-1]]+[ell((0,0,.03),(.42,.4,.04))],.024,3,500,ink,.004,10,'verre'))
    q=curve((.0,.05,.62),(.1,.1,1.05),(.34,.12,1.42),12); L.append(paint(tube(q,lambda t:.017*(1-.6*t),7),'#f4ead2','plume'))
    v=[];f=[]
    for i in range(3,13):
        p=Vector(q[i]); w=.14*math.sin(math.pi*min(1,(i-2)/10.5))**.7
        for s in(-1,0,1): v.append(p+Vector((-.75*s*w,0,.55*s*w))+Vector((0,.02*abs(s),0)))
    for i in range(9):
        for k in(0,1): a=i*3+k; f.append((a,a+1,a+4,a+3))
    L.append(paint(from_data(v,f),lambda p:mix(srgb('#fffaf0'),srgb('#7fb0e0'),smooth(1.0,1.45,p.z)),'plume',rough=.7))
    for s in(-1,1): L+=oeil(s*.15,-.38,.32,.075,'#7fe8ff','#f0ffff',s*.36,'#0a1030','#0a1030')+[corps([ell((s*.43,-.12,.3),(.09,.1,.08),seg=12),ell((s*.5,-.24,.26),(.07,.09,.06),seg=12)],.018,3,220,ink,.003,10,'verre')]
    L.append(paint(tube(curve((-.08,-.435,.19),(0,-.445,.16),(.08,-.435,.19),7),lambda t:.014*math.sin(math.pi*(.1+.8*t)),6),'#7fe8ff','lueur7fe8ff')); return L
def brasero():
    ir=lambda p:mix(srgb('#1f2126'),srgb('#5a5f6a'),smooth(.0,.5,p.z)+.25*noise.noise(p*9)); L=[paint(lathe([(0,.2),(.2,.2),(.33,.3),(.37,.44),(.37,.52),(.33,.52),(.3,.4)],n=26),ir,'fonte',rough=.45,metal=.6)]
    for k in range(3): a=k*2.094+1.57; L.append(paint(tube(curve((math.cos(a)*.2,math.sin(a)*.2,.27),(math.cos(a)*.34,math.sin(a)*.34,.16),(math.cos(a)*.3,math.sin(a)*.3,.0),7),lambda t:.036-.01*t,8),ir,'fonte'))
    L.append(paint(tor((0,0,.52),.36,.03,n=28,m=7),'#8a6a3a','laiton',rough=.4,metal=.7)); rs=random.Random(3)
    for k in range(12): a=k*2.4; r=.27*math.sqrt((k+.5)/12); L.append(paint(ell((math.cos(a)*r,math.sin(a)*r,.51),(.09,.08,.07),(k,k*2,0),8),mix(srgb('#3a1a14'),srgb('#ff7a2a'),rs.random()),'braises',**EM('#ff4a10',.8)))
    L.append(flamme((0,0,.5),1.5,8,4))
    for s in(-1,1): L+=oeil(s*.12,-.345,.4,.062,'#ffb52a','#fff6c0',s*.33,'#2a0a04','#0f0c0c')
    for k in range(5): a=1.2+k*.95; L.append(paint(box((math.sin(a)*.355,math.cos(a)*.355,.36),(.09,.02,.05),(0,0,-a),.008,1),'#ff8a2a','lueur',**EM('#ff6a14',1.8)))
    return L
def cristal(c,h,r,rot,col=('#4fa8dc','#e8fbff')): return paint(lathe([(r*.72,0),(r,h*.6),(r*.55,h*.85),(0,h)],c,6,rot),g(col[0],col[1],c[2],c[2]+h),'glace',shade=False,rough=.08,**EM('#6fc4f0',.12))
def glacon():
    L=[]; b=ell((0,0,.56),(.42,.36,.46),seg=16); m=b.modifiers.new('d','DECIMATE'); m.ratio=.34; apply(b); L.append(paint(b,lambda p:mix(srgb('#5fb0dc'),srgb('#e4f8ff'),smooth(.15,1.0,p.z)+.25*noise.noise(p*4)),'glace',shade=False,rough=.08,**EM('#6fc4f0',.12)))
    for x,y,z,h,r,rt in((0,.05,.88,.5,.13,(.1,0,0)),(.2,.05,.8,.42,.11,(0,.45,0)),(-.21,.04,.8,.38,.1,(0,-.5,0)),(.1,.22,.75,.4,.1,(-.6,.3,0)),(-.12,.24,.7,.36,.1,(-.8,-.3,0))): L.append(cristal((x,y,z),h,r,rt))
    L.append(corps([ell((0,.0,1.0),(.24,.22,.08)),ell((.3,0,.86),(.16,.18,.07)),ell((-.3,0,.84),(.17,.18,.07))],.024,4,420,lambda p:srgb('#ffffff'),.008,12,'neige',.8))
    for s in(-1,1): L+=oeil(s*.145,-.345,.64,.07,'#2f6fd8','#a9e0ff',s*.33,'#04102a','#1a3a5a',glow=1.0)+[cristal((s*.42,-.06,.52),.36,.11,(1.9,0,s*.5)),paint(ell((s*.2,-.08,.08),(.15,.19,.1),seg=10),'#bfe4f6','glace',shade=False)]
    L.append(paint(tube([(-.1+.05*i,-.39,.44+(.018 if i%2 else -.012)) for i in range(5)],.014,5),'#1a3a6a','corps')); return L
def masque():
    m_=ell((0,0,1.02),(.33,.16,.43),seg=30)
    for v in m_.data.vertices:
        p=v.co; 
        if p.y>0: p.y*=.35
        p.x*=1-.28*smooth(1.0,.62,p.z)
    L=[paint(m_,lambda p:mix(mix(srgb('#e8d8c0'),srgb('#fffaf0'),smooth(.6,1.3,p.z)),srgb('#d2384a'),.85*max(math.exp(-(((abs(p.x)-.17)/.055)**2+((p.z-.88)/.055)**2)),0)),'porcelaine',rough=.18)]
    for s in(-1,1):
        L+=[paint(ell((s*.13,-.135,1.1),(.078,.045,.055),(0,s*.35,s*.35),14),'#140a24','corps'),paint(ell((s*.13,-.158,1.1),(.036,.022,.036),seg=12),'#b48aff','lueur',**EM('#8a4dff',2.2)),paint(tube(curve((s*.05,-.165,1.2),(s*.14,-.16,1.27),(s*.24,-.1,1.23)),lambda t:.016*math.sin(math.pi*(.15+.75*t)),7),'#d9a03c','laiton',rough=.3,metal=.8)]
    L.append(paint(tube(curve((-.13,-.13,.84),(0,-.17,.72),(.13,-.13,.84),10),lambda t:.032*math.sin(math.pi*(.08+.84*t)),8),'#2a0f20','corps')); L.append(paint(tube([(math.cos(a)*.335*(1-.2*max(0,-math.sin(a))),.0,1.02+math.sin(a)*.435) for a in np.linspace(.1,3.04,20)],.022,7),'#d9a03c','laiton'))
    cp=lathe([(.1,1.05),(.26,.98),(.33,.75),(.36,.45),(.44,.1),(.47,.02)],(0,.12,0),40,(0,0,0),lambda a,z:1+.1*math.sin(a*9)*smooth(1.0,.1,z)*1.6)
    L.append(paint(cp,lambda p:mix(srgb('#24103c'),srgb('#7a3a9c'),.5+.5*math.sin(math.atan2(p.y-.12,p.x)*9)*.7+.15*noise.noise(p*6)),'velours',rough=.85)); L.append(paint(tor((0,.2,.95),.22,.055,(0,0,0),(1,.8,1),26,8),lambda p:mix(srgb('#c9a24a'),srgb('#fff0b0'),.5+.5*math.sin(math.atan2(p.y,p.x)*20)),'velours'))
    for s,h in((-1,.34),(0,.46),(1,.34)): q=curve((s*.12,.03,1.4),(s*.22,.05,1.4+h*.7),(s*.38,.02,1.36+h),8); L+=[paint(tube(q,lambda t:.075*(1-t)+.018,9),('#7a3a9c','#d2384a','#3f6fc4')[s+1],'velours'),paint(ell(q[-1],.04,seg=10),'#ffd45a','laiton')]
    return L
def mitron():
    te=lambda p:mix(mix(srgb('#a8482a'),srgb('#ec9468'),.5+.5*noise.noise(p*6)),srgb('#7c3520'),.4*smooth(.25,.1,p.z)); L=[paint(lathe([(0,.1),(.2,.1),(.27,.16),(.29,.26),(.255,.4),(.235,.52),(.25,.6),(.31,.64),(.325,.69),(.31,.74),(.25,.745),(.235,.68),(0,.67)],n=32),te,'terre',rough=.75)]
    L.append(paint(tor((0,0,.27),.29,.018,n=30,m=7),'#8a3a22','terre')); L.append(paint(ell((0,0,.67),(.23,.23,.04),seg=18),'#3d2616','terre'))
    L+=crown(6,.34,.13,1.0,1.0,V1,z=.68,r=.04,crink=.01,seg=9,ac=4)+crown(4,.24,.1,1.4,.6,V3,z=.69,r=.02,off=.5,crink=.008,seg=7,ac=4)+[bloom((.05,-.02,.98),5,.09,.08,.4,('#ffd3e0','#ffffff','#ffb0cc'),'#ffcf3f',tilt=(.25,.1,0)),stem((0,0,.68),(.02,0,.85),(.05,-.02,.98),.012,.009)]
    for s in(-1,1):
        L+=[paint(ell((s*.092,-.235,.47),(.052,.035,.066),(0,0,s*.36),16),lambda p:mix(srgb('#2a120c'),srgb('#5a2c18'),smooth(.5,.42,p.z)),'oeil',rough=.08),paint(ell((s*.092-.014,-.266,.495),(.016,.01,.02),seg=10),'#ffffff','eclat',**EM('#ffffff',.6)),paint(ell((s*.092+.018,-.264,.452),(.008,.006,.01),seg=8),'#ffe0c8','eclat'),paint(ell((s*.165,-.205,.4),(.035,.014,.022),(0,0,s*.65),10),'#e8604a','terre')]
        L+=[paint(tube(curve((s*.13,-.02,.16),(s*.14,-.02,.08),(s*.14,-.03,.05),5),.045,9),'#7c3520','terre'),paint(ell((s*.14,-.07,.045),(.075,.115,.05),seg=14),'#5a3420','cuir',rough=.5),paint(tube(curve((s*.26,-.02,.42),(s*.37,-.05,.4),(s*.38,-.13,.3),7),lambda t:.036-.004*t,8),te,'terre'),paint(ell((s*.38,-.14,.285),.048,seg=12),'#e9ddc4','tissu',rough=.9)]
    L.append(paint(tube(curve((-.05,-.262,.385),(0,-.275,.355),(.05,-.262,.385),7),lambda t:.0105*math.sin(math.pi*(.12+.76*t)),6),'#5a1f14','terre')); L.append(paint(tor((0,0,.56),.25,.026,(0,0,0),n=28,m=7),'#1f9a93','tissu')); L.append(paint(ell((.1,-.235,.54),(.04,.03,.045),seg=10),'#1f9a93','tissu')); return L
FO={k:globals()[k] for k in 'escarbille goudron fumerolle boss mere ronce sporeux encrier brasero glacon masque mitron'.split()}
if __name__=='__main__':
    import sys; from exp import sortie
    mx=dict(boss=6500,mere=9000,mitron=3000,masque=3200); sortie({**{k:(f,mx.get(k,2800),(.35 if k not in('boss','mere') else .9,.6,(.32,.26,.38),0)) for k,f in FO.items()},'suie':((lambda:[suie()]),3400,None)},sys.argv[1:])
