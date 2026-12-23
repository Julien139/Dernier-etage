from reste import *
from mathutils import noise
GL=dict(emit=tuple(srgb('#ff7a1f')),strength=1.4)
def T(o,loc=(0,0,0),rot=(0,0,0),s=1): o.location=loc; o.rotation_euler=rot; o.scale=(s,s,s) if not hasattr(s,'__len__') else s; return freeze(o)
def fl(*L):
    r=[]
    for x in L: r+= fl(*x) if isinstance(x,(list,tuple)) else [x]
    return r
def J_(*L): return join(fl(*L))
def cop(o,**k): act(o); bpy.ops.object.duplicate(); return T(bpy.context.object,**k)
def cap(o,n):
    t=tris(o)
    if t>n: m=o.modifiers.new('d','DECIMATE'); m.ratio=n/t; apply(o)
    return o
g=lambda a,b,z0,z1:(lambda p,a=srgb(a),b=srgb(b):mix(a,b,smooth(z0,z1,p.z)))
def crown(n,L,w,up,bend,cols,z=0,r=.02,off=0,jit=.1,**k):
    rs=random.Random(int(off*100)+n); return [leaf(L*(1+jit*(rs.random()-.5)*2),w,up+jit*(rs.random()-.5),bend,cols,rot=off+i/n*6.283+jit*(rs.random()-.5),at=(math.cos(off+i/n*6.283)*r,math.sin(off+i/n*6.283)*r,z),seed=i,**k) for i in range(n)]
def bloom(at,n,L,w,up,cols,heart,s=1,tilt=(0,0,0),bend=.3,**k):
    P_=[leaf(L,w,up,bend,cols,crink=.003,seg=5,ac=4,rot=i/n*6.283,notch=.85,base=.18,**k) for i in range(n)]+[paint(ell((0,0,L*.1),(L*.22,L*.22,L*.16),seg=10),heart,'legume')]; return T(J_(P_),at,tilt,s)
V1=('#2c6b2c','#79bb45','#c4e78c'); V2=('#1f5a3a','#5aa85c','#a9dc98'); V3=('#4a7a2a','#a5c94a','#e4f09a'); BL=('#e9d6ff','#ffffff','#c9a8f0')
stem=lambda a,b,c,r0,r1,c1='#3f7a34',c2='#8cc455',n=9:paint(tube(curve(a,b,c,n),lambda t:r0+(r1-r0)*t,8),g(c1,c2,min(a[2],c[2]),max(a[2],c[2])+.01),'feuille',rough=.6)
def trefle(at,s,rot,cols=V1,up=.3,**k): return [leaf(.16*s,.14*s,up,.6,cols,rot=rot+d,at=at,crink=.006,seg=7,ac=4,notch=.8,base=.2,**k) for d in(0,1.35,-1.35)]
def vrille(at,s=1,rot=0): return T(paint(tube([(math.cos(t*.9)*.03*(1-t/26),math.sin(t*.9)*.03*(1-t/26),t*.008) for t in range(22)],.006,5),'#a4cc5a','feuille'),at,(.5,.4,rot),s)
# ---------------- légumes seuls
def i_navet():
    b=lathe([(0,-.3),(.012,-.24),(.03,-.17),(.09,-.08),(.2,.0),(.27,.09),(.29,.18),(.33,.2),(.34,.25),(.31,.3),(.2,.335),(.08,.345),(0,.34)],n=34)
    for v in b.data.vertices: a=math.atan2(v.co.y,v.co.x); k=1+.02*noise.noise(Vector((math.cos(a)*2,math.sin(a)*2,v.co.z*5))); v.co.x*=k; v.co.y*=k
    L=[paint(b,lambda p:mix(mix(srgb('#f1ecf4'),srgb('#a7a2bd'),.5+.5*noise.noise(p*11)),mix(srgb('#8246ad'),srgb('#4b2470'),smooth(.24,.34,p.z)),smooth(.13,.2,p.z)),'legume',rough=.35)]
    h=tube(curve((.24,0,.25),(.45,0,.27),(.62,0,.33),12),lambda t:.1*(1-t)**.8+.012,14); L.append(paint(h,lambda p:mix(srgb('#7a3fa6'),srgb('#dccfe8'),smooth(.35,.6,p.x)),'legume')); L.append(paint(box((-.33,0,.255),(.16,.24,.085),bev=.025),'#6a3494','legume'))
    L.append(paint(tor((0,0,.185),.3,.017,n=34,m=8),'#c9ccd8','acier',rough=.3,metal=.85)); L+=[paint(ell((math.cos(a)*.312,math.sin(a)*.312,.185),.02,seg=8),'#e9ecf4','acier') for a in np.linspace(0,6.283,9)[:-1]]
    return J_(L)
def i_haricot():
    n=54; pts=[]
    for i in range(n+1): t=i/n; r=.15*(1 if .08<t<.92 else .9); a=t*3.4*6.283; pts.append((math.cos(a)*r,math.sin(a)*r,t*.6))
    b=tube(pts,lambda t:.043*(math.sin(math.pi*min(1,max(0,.06+.9*t)))**.35)*(1+.16*math.sin(t*88)),9)
    return J_(paint(b,lambda p:mix(srgb('#2f8a2f'),srgb('#b7ea5a'),smooth(-.05,.65,p.z)+.2*noise.noise(p*14)),'legume',rough=.35),paint(tube(curve(pts[-1],(pts[-1][0]*1.2,pts[-1][1]*1.2,.66),(pts[-1][0]*.7,pts[-1][1]*.7,.74),5),lambda t:.018*(1-t)+.004,6),'#d8f09a','legume'),leaf(.16,.1,.7,.8,V1,crink=.004,seg=6,ac=3,at=pts[-1],rot=2.2))
def i_menthe(h=.62,n=5):
    L=[stem((0,0,0),(.02,.01,h*.5),(0,0,h),.02,.009,'#2b7a60','#8fe0c0')]
    for i in range(n):
        z=h*(.14+.8*i/n); s=1-.62*i/n
        for d in(0,3.14159): L.append(leaf(.26*s,.16*s,.55+.1*i,.9,('#157a62','#4fcaa4','#c4fbe6'),saw=.16,crink=.014,seg=10,ac=6,rot=i*1.571+d,at=(0,0,z),notch=.75,base=.12,seed=i))
    L+=[paint(ell((0,0,h+.01+i*.03),(.024-.004*i,.024-.004*i,.022),seg=8),mix(srgb('#a98af0'),srgb('#f0e8ff'),i/4),'legume') for i in range(5)]; return J_(L)
def i_courge(s=1):
    b=ell((0,0,.3),(.4,.4,.3),seg=64)
    for v in b.data.vertices:
        p=v.co; a=math.atan2(p.y,p.x); k=abs(math.cos(a*4.5))**.55; f=1-.17*(1-k); r=math.hypot(p.x,p.y)/.4; p.x*=f;p.y*=f; p.z-=.1*math.exp(-(r/.28)**2)*(1 if p.z>.3 else -.6)
    L=[paint(b,lambda p:mix(mix(srgb('#c94f0a'),srgb('#ff9a1f'),abs(math.cos(math.atan2(p.y,p.x)*4.5))**.7),srgb('#ffc450'),.45*smooth(.35,.58,p.z)+.12*noise.noise(p*12)),'legume',rough=.38)]
    for k in range(9):
        a=(k+.5)/4.5*3.14159; pts=[]
        for j in range(8): t=-.75+1.35*j/7; r=.4*.835*math.cos(t)+.004; pts.append((math.cos(a)*r,math.sin(a)*r,.3+.3*math.sin(t)))
        L.append(paint(tube(pts,lambda t:.026*math.sin(math.pi*(.08+.84*t)),6),'#ffd45a','lueur',emit=tuple(srgb('#ffa526')),strength=1.2))
    L.append(paint(tube(curve((0,0,.48),(.01,.0,.62),(.12,.03,.7),8),lambda t:.052*(1-t)+.026,9),g('#4f6a2a','#a3b45c',.48,.7),'feuille')); L.append(T(paint(tor((0,0,0),.12,.013,n=24,m=7),'#c98f3c','laiton',rough=.3,metal=.85),(.03,0,.73),(1.57,0,.5))); return T(J_(L),s=s)
def i_tambour(s=1):
    st=lathe([(.15,0),(.12,.05),(.095,.16),(.105,.27),(.2,.31)],n=20); L=[paint(st,lambda p:mix(srgb('#d9c39c'),srgb('#fff5e0'),smooth(0,.25,p.z)+.25*noise.noise(p*16)),'legume',rough=.7)]
    L.append(paint(lathe([(.2,.3),(.31,.325),(.365,.39),(.375,.47),(.36,.53)],n=32),lambda p:mix(srgb('#7d1530'),srgb('#e0485a'),smooth(.3,.5,p.z)+.15*noise.noise(p*9)),'legume',rough=.45))
    for z,r in((.315,.262),(.535,.36)): L.append(paint(tor((0,0,z),r,.024,n=34,m=8),'#edb23a','laiton',rough=.3,metal=.8))
    L.append(paint(lathe([(.35,.54),(.2,.557),(0,.562)],n=30),lambda p:mix(srgb('#fffaf0'),srgb('#e6cf9f'),smooth(.12,.34,math.hypot(p.x,p.y))),'legume')); L.append(paint(ell((0,0,.562),(.075,.075,.02),seg=14),'#d8404f','legume'))
    for k in range(14): a=k/14*6.283; b_=a+.224*(1 if k%2 else -1); L.append(paint(tube([(math.cos(a)*.27,math.sin(a)*.27,.32),(math.cos((a+b_)/2)*.36,math.sin((a+b_)/2)*.36,.41),(math.cos(b_)*.378,math.sin(b_)*.378,.53)],.0085,5),'#fff0cc','legume'))
    return T(J_(L),s=s)
def i_fraise(s=1):
    b=lathe([(0,0),(.05,.012),(.13,.09),(.205,.2),(.235,.31),(.215,.39),(.13,.435),(0,.44)],n=24); L=[paint(b,lambda p:mix(srgb('#ff4f78'),srgb('#ffd3db'),smooth(.0,.36,p.z)+.12*noise.noise(p*10)),'legume',rough=.3)]
    prof=[(0,0),(.012,.05),(.09,.13),(.2,.205),(.31,.235),(.39,.215)]
    for k in range(26): z=.06+.3*((k*.381966)%1); a=k*2.39996; r=float(np.interp(z,[q[0] for q in prof],[q[1] for q in prof])); L.append(paint(ell((math.cos(a)*r,math.sin(a)*r,z),(.013,.013,.019),seg=6),'#fff3b0','legume'))
    L.append(paint(fuse([ell((x,y,z),r,seg=12) for x,y,z,r in((0,0,.48,.12),(.11,.03,.46,.085),(-.1,.05,.46,.09),(.02,-.11,.46,.085),(.03,.11,.46,.08),(-.04,-.02,.55,.08),(.06,.02,.54,.065))],.02,3,520),g('#c9dcf4','#ffffff',.4,.55),'nuage',rough=.95)); L+=crown(3,.15,.07,.9,.8,V1,z=.55,crink=.003,seg=5,ac=3); return T(J_(L),s=s)
def pad(r=.42,c=('#1c6a48','#58bb78')):
    v=[(0,0,.0)];f=[];n=30;m=5
    for j in range(1,m+1):
        for i in range(n+1): a=.22+i/n*5.84; q=r*j/m*(1+.03*math.sin(a*7)); v.append((math.cos(a)*q,math.sin(a)*q,.035*(j/m)**6+.006*math.sin(a*9)*(j/m)))
    for i in range(n): f.append((0,1+i,2+i))
    for j in range(m-1):
        for i in range(n): a=1+j*(n+1)+i; f.append((a,a+n+1,a+n+2,a+1))
    return paint(from_data(v,f),lambda p:mix(mix(srgb(c[0]),srgb(c[1]),smooth(.0,r,math.hypot(p.x,p.y))),srgb('#a9e6a0'),.5*smooth(.93,1,abs(math.cos(math.atan2(p.y,p.x)*6)))),'feuille',rough=.4)
def lotus(): 
    c=('#ff5fa6','#fff0f8','#ff8cc0'); return [crown(9,.27,.13,.45,-.55,c,z=.03,r=.03,crink=.003,seg=7,ac=4,notch=1.0),crown(7,.23,.115,.9,-.35,c,z=.04,r=.025,off=.35,crink=.003,seg=7,ac=4,notch=1.0),crown(5,.18,.1,1.25,-.15,('#ff78b4','#ffffff','#ffa6d0'),z=.05,r=.015,off=.1,crink=.002,seg=6,ac=4,notch=1.0),paint(lathe([(0,.0),(.05,.02),(.06,.07),(.045,.085),(0,.088)],n=14),'#ffd45a','legume'),paint(ell((0,0,.2),(.05,.05,.062),seg=16),g('#4fb8ff','#e6fbff',.14,.25),'eau',rough=.05,emit=tuple(srgb('#3aa0f0')),strength=.35)]
def i_nenuphar(): return J_(pad(.36),lotus())
def i_mais(s=1):
    b=lathe([(.03,0),(.1,.04),(.125,.12),(.128,.3),(.115,.44),(.07,.54),(0,.57)],n=36)
    m=b.modifiers.new('s','SUBSURF'); m.levels=1; apply(b)
    for v in b.data.vertices:
        p=v.co; a=math.atan2(p.y,p.x); k=1+.07*abs(math.sin(a*6))*abs(math.sin(p.z*42))*smooth(.02,.08,p.z); p.x*=k;p.y*=k
    L=[paint(b,lambda p:mix(srgb('#ffb52a'),srgb('#fff2a4'),abs(math.sin(math.atan2(p.y,p.x)*6))*abs(math.sin(p.z*42))),'legume',rough=.35)]
    L.append(paint(lathe([(.134,.1),(.139,.13),(.139,.29),(.134,.32)],n=26),lambda p:mix(srgb('#b3201c'),srgb('#ee4a34'),.5+.5*math.sin(p.z*30)),'legume')); L+=[paint(tor((0,0,z),.138,.011,n=26,m=7),'#f3c04a','laiton',rough=.3,metal=.8) for z in(.1,.21,.32)]
    L+=crown(4,.44,.16,1.32,.55,V3,z=0,r=.06,crink=.008,seg=9,ac=4); L.append(paint(tube([(0,0,.55),(.02,0,.62),(-.01,.02,.68),(.03,.01,.74)],.0095,6),'#c9ab74','feuille')); L.append(paint(ico_star((.03,.01,.77),.055),'#fff0a0','lueur',emit=tuple(srgb('#ffc030')),strength=1.8)); return T(J_(L),s=s)
def ico_star(c,r,n=9):
    L=[]
    for k in range(n): h=1-2*(k+.5)/n; a=k*2.4; q=math.sqrt(1-h*h); d=Vector((math.cos(a)*q,math.sin(a)*q,h)); L.append(tube([Vector(c),Vector(c)+d*r],lambda t:r*.28*(1-t)+.001,4))
    return join(L)
def i_piment(s=1):
    pts=curve((0,0,.0),(.03,0,-.34),(.24,0,-.5),16); b=tube(pts,lambda t:.088*(1-t)**.62*(1-.25*math.exp(-(t/.08)**2))+.004,14)
    L=[paint(b,lambda p:mix(srgb('#b5140f'),srgb('#ff8a1e'),smooth(-.18,-.5,p.z)+.1*noise.noise(p*12)),'legume',rough=.18)]
    for k in range(5): a=k*1.35; L.append(paint(tube([Vector(pts[int(9+j)])+Vector((0,math.cos(a+j*.3),math.sin(a+j*.3)))*(.088*(1-(9+j)/16)**.62+.002) for j in range(5)],lambda t:.006*math.sin(math.pi*(.1+.8*t)),5),'#ffd05a','lueur',emit=tuple(srgb('#ff8a1f')),strength=1.6))
    L.append(paint(lathe([(.0,.035),(.05,.03),(.09,.0),(.085,-.03)],n=14,rad=lambda a,z:1+.12*math.cos(a*5)),V2[1],'feuille')); L.append(paint(tube(curve((0,0,.02),(-.01,0,.12),(-.07,0,.17),6),lambda t:.022-.006*t,7),'#6d9a3a','feuille')); return T(J_(L),(0,0,.5*s),s=s)
def i_melon(s=1):
    b=lathe([(.0,.02),(.3,.0),(.345,.01),(.35,.035),(.3,.1),(.25,.2),(.225,.32),(.2,.42),(.14,.5),(.06,.53),(0,.535)],n=48); 
    for v in b.data.vertices: a=math.atan2(v.co.y,v.co.x); k=1+.028*abs(math.cos(a*5))**.6*smooth(.02,.12,v.co.z); v.co.x*=k;v.co.y*=k
    L=[paint(b,lambda p:mix(mix(srgb('#1f6f60'),srgb('#8fd8b8'),abs(math.cos(math.atan2(p.y,p.x)*5))**1.4*.8+.2*noise.noise(p*14)),srgb('#d8f0c0'),.35*smooth(.35,.52,p.z)),'legume',rough=.32,metal=.15)]
    for z,r in((.045,.335),(.1,.306),(.41,.212)): L.append(paint(tor((0,0,z),r,.017,n=40,m=8),'#d9a03c','laiton',rough=.28,metal=.85))
    L.append(paint(ell((0,0,-.03),(.07,.07,.065),seg=14),'#e8b84e','laiton')); L.append(T(paint(tor((0,0,0),.075,.02,n=20,m=8),'#c98a2c','laiton'),(0,0,.59),(1.57,0,.4))); L+=crown(3,.2,.13,.5,.8,V2,z=.53,lobes=1,crink=.006,seg=7,ac=4); return T(J_(L),(0,0,.03),s=s)
def i_givre(s=1):
    c1,c2,c3=('#3a97cf','#c4ecfb','#f4fdff'),('#6cbbe4','#e2f7ff','#ffffff'),('#a8dcf4','#ffffff','#ffffff')
    L=[crown(8,.42,.32,.32,-.6,c1,z=.02,r=.04,crink=.034,seg=12,ac=8,notch=.9),crown(7,.35,.28,.75,-.5,c2,z=.04,r=.035,off=.4,crink=.034,seg=11,ac=8,notch=.9),crown(5,.27,.22,1.15,-.3,c3,z=.06,r=.02,off=.9,crink=.026,seg=9,ac=6,notch=.9)]
    for x,y,h,r in((0,0,.36,.05),(.07,.03,.26,.034),(-.05,.06,.24,.032),(-.02,-.07,.27,.034)): L.append(paint(lathe([(r*.7,0),(r,h*.62),(0,h)],(x,y,.05),6,(y*2,-x*2,0)),g('#8fd4f4','#ffffff',.05,.36),'cristal',shade=False,rough=.06,emit=tuple(srgb('#7fd0ff')),strength=.18))
    return T(J_(L),s=s)
def i_lune(s=1):
    c=('#2f4fc4','#c9d8ff','#86a4ff'); L=[crown(13,.24,.1,.22,.25,c,z=0,r=.17,crink=.004,seg=6,ac=4,notch=.95,jit=.03),crown(13,.17,.09,.55,.2,('#4a6cdc','#f4f8ff','#a9c0ff'),z=.015,r=.16,off=.24,crink=.003,seg=5,ac=4,notch=.95,jit=.03)]
    L.append(paint(lathe([(.19,.0),(.18,.035),(.12,.055),(0,.06)],n=30),lambda p:mix(srgb('#131c4f'),srgb('#2d3d9a'),smooth(.02,.19,math.hypot(p.x,p.y))),'legume',rough=.5))
    L.append(paint(tube([(math.cos(a)*.088-.01,math.sin(a)*.088,.062) for a in np.linspace(.75,5.5,18)],lambda t:.034*math.sin(math.pi*(.03+.94*t))+.002,8,True,.6),'#fff6c8','lueur',emit=tuple(srgb('#ffe9a0')),strength=1.0)); L+=[paint(ell((x,y,.057),.0095,seg=6),'#ffffff','lueur') for x,y in((.09,.06),(.1,-.05),(.04,.0),(-.0,.13),(-.03,-.14))]; return T(J_(L),s=s)
def i_orage(s=1):
    L=[paint(ell((0,0,.2),(.17,.17,.21),seg=16),'#2d2068','legume')]
    for k in range(6): L+=crown(9-k,.25-.012*k,.2-.016*k,.5+.17*k,-1.15-.1*k,('#271a62','#8470ee','#c4b4ff'),z=.03+.065*k,r=.15-.021*k,off=k*.4,crink=.002,seg=6,ac=4,notch=.8,base=.35,jit=.03)
    L.append(paint(tube([(0,0,-.1),(0,0,.04)],lambda t:.05+.03*t,9),'#5f8a4a','feuille'))
    for a,h in((0,.72),(2.1,.64),(4.2,.6)):
        x,y=math.cos(a)*.05,math.sin(a)*.05; L.append(paint(tube([(x*.5,y*.5,.4),(x*1.5,y*1.5,.48),(x*.4,y*.4,.5),(x*1.6,y*1.6,h-.05),(x*1.9,y*1.9,h)],lambda t:.013*(1-t*.7),4),'#fff48a','lueur',emit=tuple(srgb('#ffe23a')),strength=2.2))
    return T(J_(L),s=s)
def i_radis(): return J_(bulbe(1,0),crown(6,.4,.16,1.15,.9,RC,z=.5,saw=.2,lobes=2,crink=.014))
ITEMS={k[2:]:v for k,v in globals().items() if k.startswith('i_')}
# ---------------- plantes entières, k = 1 jeune, 2 en fleurs, 3 mûre
def feuil_courge(at,s,rot,cols=V1): 
    h=at[2]; p=(at[0]+math.cos(rot)*.1*s,at[1]+math.sin(rot)*.1*s,h+.2*s); return [stem((at[0]*.4,at[1]*.4,.02),(at[0],at[1],h+.12),p,.016,.011),leaf(.34*s,.36*s,.4,1.0,cols,rot=rot,at=p,lobes=1.4,saw=.1,crink=.016,seg=11,ac=8,notch=.55,base=.3)]
def p_navet(k):
    L=terre(.32,2); L+=crown([0,5,7,8][k],[0,.32,.5,.56][k],[0,.15,.21,.23][k],1.1,1.15,V2,z=[0,.03,.12,.36][k],r=.04,crink=.02,seg=11,ac=6,saw=.08)
    if k>1: L+=crown(4,.32,.13,1.42,.7,V1,z=.13 if k==2 else .37,r=.02,off=.5,crink=.012,seg=8,ac=4)
    if k==2: L.append(T(i_navet(),(0,0,-.1),(0,0,.4),.62)); L+=[stem((0,0,.1),(.03*x,.03*y,.4),(.08*x,.08*y,.6),.011,.007,'#5a8a3a','#a4cc5a') for x,y in((1,0),(-.6,.8))]+[bloom((.08*x,.08*y,.6),4,.08,.07,.5,('#fff0a0','#ffe04a','#fff8d0'),'#e8a01f') for x,y in((1,0),(-.6,.8))]
    if k==3: L.append(T(i_navet(),(0,0,.02),(.05,-.04,.5),1.0))
    return L
def p_haricot(k):
    L=terre(.32,3); h=[0,.6,1.15,1.4][k]
    for a in(0,2.094,4.189): L.append(paint(tube([(math.cos(a)*.24,math.sin(a)*.24,-.05),(math.cos(a)*.03,math.sin(a)*.03,1.45),(-math.cos(a)*.03,-math.sin(a)*.03,1.6)],.0165,7),lambda p:mix(srgb('#7a5230'),srgb('#cfa268'),.5+.5*noise.noise(p*18)),'bois',rough=.8))
    L.append(paint(tor((0,0,1.46),.045,.016,n=14,m=6),'#e6d4a8','bois')); n=int(h*34); q=lambda t:Vector((math.cos(t*h*7.2)*(.235-.13*t*h/1.45),math.sin(t*h*7.2)*(.235-.13*t*h/1.45),.02+t*h)); L.append(paint(tube([q(i/n) for i in range(n+1)],lambda t:.017*(1-.55*t),7),g('#3a7a2e','#9ad45c',0,h),'feuille'))
    for i in range([0,5,10,11][k]): t=(i+.7)/[1,5,10,11][k]; p=q(min(1,t)); a=math.atan2(p.y,p.x); L+=trefle(p,1.15-.35*t,a+.35*math.sin(i*2),V1 if i%2 else V3,.35,seed=i)
    if k==2: L+=[bloom(q(t)+Vector((q(t).x*.35,q(t).y*.35,0)),5,.075,.06,.5,BL,'#ffe27a',tilt=(math.sin(t*9)*.7,.5,0)) for t in(.35,.5,.65,.8,.95)]
    if k==3: 
        for t,s in((.22,.62),(.42,.66),(.62,.6),(.84,.5)): p=q(t); L.append(T(i_haricot(),(p.x*1.5,p.y*1.5,p.z-.32*s*1.2),(.1,.12,t*9),s))
    return L
def p_menthe(k):
    L=terre(.32,4); n=[0,3,6,8][k]
    for i in range(n): a=i/n*6.283+.4*(i%2); r=.06 if i%3==0 else .19; s=[0,.55,.8,1.0][k]*(.8+.32*((i*.618)%1)); m=i_menthe(.6,4 if k==1 else 5) if k>1 else J_(*[x for x in [i_menthe(.6,4)]]); L.append(T(m,(math.cos(a)*r,math.sin(a)*r,-.01),(-math.sin(a)*r*1.5,math.cos(a)*r*1.5,a),s))
    if k==3: L.append(paint(tube([(math.cos(t*.42)*(.36-.005*t),math.sin(t*.42)*(.36-.005*t),.32+t*.013) for t in range(34)],lambda t:.011*math.sin(math.pi*(.04+.92*t)),6),'#dffff6','lueur',emit=tuple(srgb('#7ff0d0')),strength=.6))
    return L
def p_courge(k,cols=V1,item=None,fc=('#ff8f14','#ffe04a','#ffb52a')):
    L=terre(.34,5); n=[0,4,6,7][k]
    for i in range(n): a=i/n*6.283+.3; r=[0,.05,.2,.26][k]; L+=feuil_courge((math.cos(a)*r,math.sin(a)*r,.0 if i%2 else .05),[0,.75,1.0,1.1][k],a,cols if i%3 else V3)
    if k>1: L+=[paint(tube([(math.cos(a+.05*j)*.09*j,math.sin(a+.05*j)*.09*j,.03+.018*math.sin(j*1.3)) for j in range(7)],lambda t:.018-.009*t,7),g('#3f7030','#93bf52',0,.08),'feuille') for a in(1.0,3.1,5.2)]+[vrille((.42,.24,.05),1.3),vrille((-.44,.1,.05),1.2,2)]
    if k==2: L+=[bloom((.24,-.26,.36),5,.19,.13,1.0,fc,'#ffcf4a',tilt=(.35,.25,0),bend=1.0),bloom((-.28,.12,.38),5,.17,.12,1.05,fc,'#ffcf4a',tilt=(-.2,-.3,0),bend=1.0)]
    if k==3: L.append(item() if item else T(i_courge(1.05),(0,-.02,.0),(.05,.03,.3)))
    return L
def p_tambour(k):
    L=terre(.34,6); D=[(0,0,1),(.3,-.12,.5),(-.27,-.2,.42),(-.14,.29,.38),(.2,.25,.3)]
    if k==1: L+=[T(J_(paint(tube([(0,0,0),(0,0,.24)],lambda t:.055-.012*t,9),g('#d9c39c','#fff5e0',0,.24),'legume',rough=.7),paint(lathe([(0,.2),(.1,.2),(.125,.235),(.1,.3),(.05,.335),(0,.34)],n=16),g('#7d1530','#e0485a',.2,.33),'legume')),(x*.8,y*.8,0),(y*.4,-x*.4,0),s) for x,y,s in((0,0,1),(.24,-.1,.66),(-.2,.14,.72))]
    else: L+=[T(i_tambour(),(x,y,0),(y*.5,-x*.5,x*3),s*(.78 if k==2 else 1.12)) for x,y,s in D[:3 if k==2 else 5]]
    L+=crown(5 if k<3 else 7,.24,.1,.75,.9,('#2f5f4a','#74bb88','#b8ecc8'),z=.0,r=.3,crink=.006,seg=7,ac=4); return L
def p_fraise(k):
    L=terre(.32,7); n=[0,5,8,9][k]
    for i in range(n): a=i/n*6.283+.2; r=[0,.16,.25,.28][k]*(.7+.5*(i%2)); h=[0,.16,.28,.3][k]*(1.15-.35*(i%2)); p=(math.cos(a)*r,math.sin(a)*r,h); L.append(stem((0,0,.02),(p[0]*.35,p[1]*.35,h*.9),p,.011,.008)); L+=trefle(p,1.25 if k>1 else 1.0,a,V2 if i%2 else V1,.15,saw=.18,seed=i)
    if k==2: L+=[x for a in(.6,2.2,3.7,5.2) for x in(stem((0,0,.05),(math.cos(a)*.08,math.sin(a)*.08,.4),(math.cos(a)*.2,math.sin(a)*.2,.42),.008,.006),bloom((math.cos(a)*.2,math.sin(a)*.2,.42),5,.08,.085,.3,('#ffd3e0','#ffffff','#ffffff'),'#ffcf3f',tilt=(-math.sin(a)*.4,math.cos(a)*.4,0)))]
    if k==3: 
        for a,s in((.3,.68),(1.75,.6),(3.2,.7),(4.7,.62)): L+=[stem((0,0,.05),(math.cos(a)*.16,math.sin(a)*.16,.52),(math.cos(a)*.35,math.sin(a)*.35,.38*s+.05),.009,.007),T(i_fraise(),(math.cos(a)*.35,math.sin(a)*.35,.01),(-math.sin(a)*.18,math.cos(a)*.18,a),s)]
    return L
def p_nenuphar(k):
    L=[paint(lathe([(.36,-.02),(.47,.0),(.5,.07),(.49,.11),(.455,.115),(.445,.08)],n=32),lambda p:mix(srgb('#7a4a2c'),srgb('#c98a58'),smooth(-.02,.11,p.z)+.25*noise.noise(p*13)),'terre',rough=.85),paint(lathe([(.455,.088),(0,.088)],n=28),'#3f9fd0','eau',rough=.05)]
    P_=[(0,.02,.58),(.2,-.18,.36)] if k==1 else [(.17,.13,.6),(-.2,.1,.54),(0,-.24,.5)]
    L+=[T(pad(),(x,y,.094+.006*i),(0,0,i*2.1),s) for i,(x,y,s) in enumerate(P_)]
    if k==2: L+=[stem((0,0,.09),(.02,0,.25),(0,0,.36),.018,.016,'#2f7a4a','#7cc884'),crown(6,.2,.12,1.35,-.4,('#ff5fa6','#ffd6ea','#ff8cc0'),z=.34,r=.02,crink=.002,seg=6,ac=4,notch=1.0)]
    if k==3: L.append(T(J_(lotus()),(0,0,.12),s=1.25))
    return L
def p_mais(k):
    L=terre(.3,8); h=[0,.55,1.2,1.5][k]; L.append(paint(tube([(0,0,-.02),(.01,0,h*.5),(0,.01,h)],lambda t:.05-.026*t,10),lambda p:mix(srgb('#4a7a2a'),srgb('#b4d464'),smooth(0,h,p.z)+.25*(math.sin(p.z*34)>.93)),'feuille'))
    for i in range([0,5,9,10][k]): t=(i+.4)/[1,5,9,10][k]; L.append(leaf([0,.42,.72,.78][k]*(1-.35*t),.115,1.2,1.95,V3 if i%2 else V1,rot=i*2.4,at=(0,0,.06+t*h*.82),crink=.01,seg=14,ac=4,notch=.5,base=.35,twist=.5,seed=i))
    if k>1: L+=[paint(tube(curve((0,0,h-.03),(math.cos(a)*.03,math.sin(a)*.03,h+.13),(math.cos(a)*.13,math.sin(a)*.13,h+.22),6),lambda t:.009+.004*math.sin(t*20),5),g('#b98a34','#ffe9a4',h,h+.2),'feuille') for a in np.linspace(0,6.283,8)[:-1]]
    if k==2: L+=[T(J_(paint(ell((0,0,.13),(.06,.06,.16),seg=14),g('#5f9a3a','#cfe88a',0,.28),'legume'),*[paint(tube(curve((0,0,.27),(.0,0,.33),(math.cos(a)*.05,math.sin(a)*.05,.36),4),.004,4),'#ffd9a0','feuille') for a in(0,1.6,3.1,4.7)]),(x*.05,0,z),(0,x*.4,0)) for x,z in((1,.45),(-1,.68))]
    if k==3: L+=[T(i_mais(),(x*.07,y*.07,z),(-y*.42,x*.42,0),.68) for x,y,z in((1,0,.36),(-.8,.5,.6),(.1,-1,.8))]
    return L
def p_piment(k):
    L=terre(.3,9); h=[0,.3,.5,.52][k]; L.append(stem((0,0,0),(.02,0,h*.6),(0,0,h),.036,.022,'#5a6a34','#7fae52')); tips=[(Vector((0,0,h)),0)]
    if k>1:
        for i in range(6): a=i*1.05+.2; e=Vector((math.cos(a)*.27,math.sin(a)*.27,h+.14+.07*(i%3))); L.append(stem((0,0,h*(.55+.07*i)),(math.cos(a)*.12,math.sin(a)*.12,h+.02),e,.017,.009,'#5a7a34','#9acc5a')); tips.append((e,a))
    for e,a in tips: L+=[T(x,e) for x in crown(5 if k>1 else 7,.24,.115,.5,.95,V2,z=0,off=a,crink=.007,seg=8,ac=4,notch=.7)]
    if k==2: L+=[bloom(e+Vector((math.cos(a)*.06,math.sin(a)*.06,-.02)),6,.07,.05,.2,('#fff4d8','#ffffff','#fff'+'0c0'),'#7a5ac0',tilt=(-math.sin(a)*1.1,math.cos(a)*1.1,0)) for e,a in tips[1:]]
    if k==3: L+=[T(i_piment(),(math.cos(a)*.3,math.sin(a)*.3,e.z-.36-.03*(i%2)),(0,0,a),.62) for i,(e,a) in enumerate(tips[1:])]
    return L
def p_melon(k): return p_courge(k,('#22604a','#6cbb82','#b9ecc0'),lambda:T(i_melon(1.12),(0,-.02,.0),(.06,-.04,.4)),('#ffc23d','#fff3a8','#ffe06a'))
def p_givre(k):
    b=ell((0,0,-.02),(.4,.4,.075),seg=24)
    for v in b.data.vertices: v.co.z+=.02*noise.noise(v.co*9)
    L=[paint(b,g('#a9cbe0','#ffffff',-.03,.05),'neige',rough=.7)]
    if k==1: L.append(i_givre(.52))
    else: L.append(i_givre(.82 if k==2 else 1.22))
    L+=[paint(lathe([(.022,0),(.03,.07),(0,.12+.04*(i%3))],(math.cos(i*.9)*.38,math.sin(i*.9)*.38,-.01),6,(math.sin(i*.9)*-.3,math.cos(i*.9)*.3,0)),'#c4ecff','cristal',shade=False,rough=.06,emit=tuple(srgb('#7fd0ff')),strength=.18) for i in range(3+2*k)]; return L
def p_lune(k):
    L=terre(.3,10); h=[0,.42,.95,1.12][k]; pts=curve((0,0,0),(-.06,0,h*.62),(.1,0,h),12); C=('#25357c','#7090e0','#c9d8ff'); L.append(paint(tube(pts,lambda t:.042-.012*t,9),g('#2c3f8a','#8aa8ee',0,h),'feuille'))
    for i in range([0,4,7,8][k]): t=(i+.3)/[1,4,7,8][k]*.8; p=pts[int(t*12)]; L.append(leaf([0,.3,.42,.46][k]*(1-.4*t),.22*(1-.35*t),.75,1.2,C,rot=i*2.4+1.2,at=p,crink=.012,seg=10,ac=6,notch=.58,base=.2,seed=i))
    e=pts[-1]
    if k==2: L+=[T(J_(paint(ell((0,0,.12),(.1,.1,.15),seg=16),g('#3a58cc','#dfe8ff',0,.26),'legume'),*crown(6,.16,.08,1.35,-.5,C,z=0,crink=.002,seg=5,ac=3)),e,(0,.35,0))]
    if k==3: L+=[T(i_lune(),(e.x+.03,-.03,e.z+.02),(1.05,0,.12),1.32)]+[x for a,z in((2.4,.5),(4.4,.72)) for x in(stem((0,0,z-.15),(math.cos(a)*.1,math.sin(a)*.1,z),(math.cos(a)*.2,math.sin(a)*.2,z+.08),.014,.01,'#2c3f8a','#8aa8ee'),paint(ell((math.cos(a)*.2,math.sin(a)*.2,z+.14),(.05,.05,.075),seg=12),g('#3a58cc','#dfe8ff',z+.06,z+.2),'legume'))]
    return L
def p_orage(k):
    L=terre(.32,11); C=('#3a4a74','#9db4d4','#e4eefc'); L+=crown([0,6,8,9][k],[0,.36,.56,.62][k],[0,.13,.19,.21][k],.9,1.3,C,z=.03,r=.05,lobes=3,saw=.22,crink=.014,seg=15,ac=6,notch=.6)
    if k>1: L+=crown(5,.4,.14,1.25,1.0,C,z=.05,r=.03,off=.4,lobes=3,saw=.2,crink=.01,seg=12,ac=4,notch=.6); L.append(stem((0,0,0),(0,0,.2),(0,0,.36 if k==2 else .46),.05,.045,'#4a6a4a','#8aae84'))
    if k==2: L.append(T(i_orage(),(0,0,.36),s=.62))
    if k==3: L+=[T(i_orage(),(0,0,.46),s=1.08)]+[x for a in(.8,3.6) for x in(stem((0,0,.1),(math.cos(a)*.14,math.sin(a)*.14,.3),(math.cos(a)*.3,math.sin(a)*.3,.36),.026,.022,'#4a6a4a','#8aae84'),T(i_orage(),(math.cos(a)*.3,math.sin(a)*.3,.38),(-math.sin(a)*.4,math.cos(a)*.4,0),.5))]
    return L
def p_radis(k): return [radis(k)]
PL={k[2:]:v for k,v in list(globals().items()) if k.startswith('p_')}
