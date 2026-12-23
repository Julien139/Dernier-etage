import bpy,math,sys,os,numpy as np
from mathutils import Vector,Matrix; from mathutils.bvhtree import BVHTree
from lib import *
bpy.ops.wm.open_mainfile(filepath='/home/claude/m3d/out/odile.blend')
rig=next(o for o in bpy.data.objects if o.type=='ARMATURE'); body=next(o for o in bpy.data.objects if o.type=='MESH' and o.name.startswith('Odile')); sc_=bpy.context.scene; V=Vector
RT={b.name:b.matrix_local.copy() for b in rig.data.bones}; par={b.name:(b.parent.name if b.parent else None) for b in rig.data.bones}; ORD=[b.name for b in rig.data.bones]
hd={n:m.translation.copy() for n,m in RT.items()}; dr={b.name:(b.tail_local-b.head_local).normalized() for b in rig.data.bones}
def rd(a,b): return a.rotation_difference(b).to_matrix()
palm={}
for L in('.l','.r'):
    w_=hd['hand'+L]; n_=(hd['f2a'+L]-w_).cross(hd['f5a'+L]-w_).normalized(); palm[L]=n_*(1 if n_.dot(V((-1 if L=='.l' else 1,0,-.6)))>0 else -1)
def fr3(h,n): h=h.normalized(); n=(n-h*n.dot(h)).normalized(); return Matrix((h,n,h.cross(n))).transposed()
def rot(ax,a): return Matrix.Rotation(a,3,ax)
def cr(K,t,k):   # courbe lisse (Hermite monotone) passant par les poses-clés
    ts=sorted(K); vs=[K[x][k] for x in ts]; n=len(ts)
    def sl(i): return (vs[i+1]-vs[i])/(ts[i+1]-ts[i])
    def tg(i):
        if i in(0,n-1): return 0
        a,b=sl(i-1),sl(i); return 0 if a*b<=0 else 2*a*b/(a+b)
    for i in range(n-1):
        if t<=ts[i+1]+1e-9:
            h=ts[i+1]-ts[i]; u=(t-ts[i])/h; return vs[i]*(2*u**3-3*u*u+1)+tg(i)*h*(u**3-2*u*u+u)+vs[i+1]*(3*u*u-2*u**3)+tg(i+1)*h*(u**3-u*u)
def K_(x=0,f=.36,z=1.05,az=0,el=0,ro=90,p=0,y=0,d=.02,hy=0,tw=0): return dict(x=x,f=f,z=z,az=math.radians(az),el=math.radians(el),ro=math.radians(ro),p=p,y=y,d=d,hy=hy,tw=tw)
def geste(nme,N,K,top='r',g1=-.2,g2=.07,feet=((.02,-.10),(.02,.10)),tool='beche',el_=(.75,.45,-.7)):
    if nme in bpy.data.actions: bpy.data.actions.remove(bpy.data.actions[nme])
    a=bpy.data.actions.new(nme); a.use_fake_user=True; rig.animation_data.action=a; short={}
    for fr in range(N+1):
        t=fr/N; q=lambda k:cr(K,t,k); p,y,dp,hy=q('p'),q('y'),q('d'),q('hy'); M={'root':RT['root'].copy()}; Rb=lambda ky,kp:rot('Z',y*ky)@rot('X',p*kp)
        def setb(n,R=None,at=None):
            b=M[par[n]]@RT[par[n]].inverted()@RT[n]; M[n]=Matrix.Translation(at or b.translation)@((R@RT[n].to_3x3()).to_4x4() if R else b.to_3x3().to_4x4()); return M[n]
        setb('hips',Rb(.35,.3),hd['hips']+V((0,hy,-dp))); setb('spine',Rb(.6,.65)); setb('chest',Rb(1,1)); setb('neck',Rb(.7,.7)); setb('head',Rb(.35,.45))
        for L,(fx,fy) in zip(('.l','.r'),feet):
            s=1 if L=='.l' else -1; n='upperleg'+L; b=setb(n); h_=b.translation; tg=hd['foot'+L]+V((s*fx,fy,0)); l1=(hd['lowerleg'+L]-hd[n]).length; l2=(hd['foot'+L]-hd['lowerleg'+L]).length; v_=tg-h_; ds=min(v_.length,(l1+l2)*.9992); u_=v_.normalized(); kn=V((s*.18,-1,0)); kn=(kn-u_*kn.dot(u_)).normalized(); ca=max(-1,min(1,(l1*l1+ds*ds-l2*l2)/(2*l1*ds))); kp=h_+u_*l1*ca+kn*l1*math.sqrt(1-ca*ca); fp=h_+u_*ds
            tw=lambda d_,b_:rd(dr[b_],d_)@RT[b_].to_3x3(); M[n]=Matrix.Translation(h_)@tw((kp-h_).normalized(),n).to_4x4(); M['lowerleg'+L]=Matrix.Translation(kp)@tw((fp-kp).normalized(),'lowerleg'+L).to_4x4(); M['foot'+L]=Matrix.Translation(fp)@RT['foot'+L].to_3x3().to_4x4(); setb('toes'+L)
        G_=M['chest']@RT['chest'].inverted()@V((q('x'),-q('f'),q('z'))); az,el,ro=q('az'),q('el'),q('ro'); Rz=rot('Z',az); D_=Rz@V((0,-math.cos(el),math.sin(el))); sd=Rz@V((1,0,0)); up=D_.cross(sd); R_=sd*math.cos(ro)+up*math.sin(ro)
        M['outil']=Matrix.Translation(G_)@fr3(D_,R_).to_4x4()
        for L in('.l','.r'):
            s=1 if L=='.l' else -1; setb('clav'+L); sh=setb('upperarm'+L).translation; two=L[1]==top or tool=='beche'; gp=G_+D_*(g1 if L[1]==top else g2) if tool=='beche' else G_
            if two:
                h=gp-sh; ax=D_ if tool=='beche' else Rz@V((0,-1,-math.tan(-el*.5) if 0 else -.25*math.sin(-el))).normalized(); h=(h-ax*h.dot(ax)).normalized(); n_=ax.cross(h) if L=='.r' else h.cross(ax); Rh=fr3(h,n_)@fr3(dr['hand'+L],palm[L]).transposed(); wrp=gp-h*.082-n_*.034
            else: wrp=sh+V((s*.16,-.10+.05*p,-.43)); Rh=None
            n='upperarm'+L; l1=(hd['lowerarm'+L]-hd[n]).length; l2=(hd['hand'+L]-hd['lowerarm'+L]).length; v_=wrp-sh; ds=min(v_.length,(l1+l2)*.998)
            if v_.length>(l1+l2): short[(fr,L)]=round(v_.length-l1-l2,3)
            u_=v_.normalized(); kn=Rb(1,1)@V((s*el_[0],el_[1],el_[2])); kn=(kn-u_*kn.dot(u_)).normalized(); ca=max(-1,min(1,(l1*l1+ds*ds-l2*l2)/(2*l1*ds))); kp=sh+u_*l1*ca+kn*l1*math.sqrt(1-ca*ca); wp=sh+u_*ds
            M[n]=Matrix.Translation(sh)@(rd(dr[n],(kp-sh).normalized())@RT[n].to_3x3()).to_4x4(); M['lowerarm'+L]=Matrix.Translation(kp)@(rd(dr['lowerarm'+L],(wp-kp).normalized())@RT['lowerarm'+L].to_3x3()).to_4x4()
            if Rh is None: setb('hand'+L)
            else: M['hand'+L]=Matrix.Translation(wp)@(Rh@RT['hand'+L].to_3x3()).to_4x4()
            for i in '12345':
                for ph in 'ab':
                    n='f'+i+ph+L; b=M[par[n]]@RT[par[n]].inverted()@RT[n]; ax=dr[n].cross(palm[L]).normalized(); an_=((1.05 if ph=='a' else 1.6) if two else (.25+.05*int(i) if ph=='a' else .45)); an_=(.5 if two else .12) if i=='1' else an_
                    M[n]=b@RT[n].inverted()@Matrix.Translation(hd[n])@Matrix.Rotation(an_,4,ax)@Matrix.Translation(-hd[n])@RT[n]
        for n in ORD:
            pr=par[n]; loc=(RT[pr].inverted()@RT[n]) if pr else RT[n]; B_=loc.inverted()@(M[pr].inverted() if pr else Matrix.Identity(4))@M[n]; pb=rig.pose.bones[n]; pb.rotation_mode='QUATERNION'; q_=B_.to_quaternion()
            if fr>0 and q_.dot(pb.rotation_quaternion)<0: q_.negate()
            pb.rotation_quaternion=q_; pb.keyframe_insert('rotation_quaternion',frame=fr)
            if n in('hips','outil'): pb.location=B_.translation; pb.keyframe_insert('location',frame=fr)
    if short: print('  bras court',nme,{str(k[0])+k[1]:v for k,v in short.items() if v>.012 and k[0]%3==0})
    return a
GE={}
b0=K_(x=-.05,f=.40,z=1.12,az=8,el=-50,p=.12,y=.0,d=.03)
GE['Beche']=dict(N=30,g2=.0,K={0:b0,.24:K_(x=-.05,f=.41,z=1.20,az=8,el=-42,p=.02,y=.02,d=.01),.42:K_(x=-.06,f=.40,z=1.04,az=6,el=-74,p=.42,y=-.04,d=.09,hy=.03),.54:K_(x=-.06,f=.40,z=1.03,az=6,el=-74,p=.44,y=-.04,d=.10,hy=.03),.78:K_(x=-.07,f=.43,z=1.09,az=10,el=-48,p=.34,y=-.02,d=.09,hy=.04),1:b0},feet=((.05,-.16),(.04,.14)),el_=(.95,.3,-.45))
c0=K_(x=-.02,f=.41,z=1.10,az=-50,el=40,ro=0,p=.05,y=-.42,d=.05)
GE['Coup']=dict(N=24,g2=.04,K={0:c0,.26:K_(x=-.03,f=.39,z=1.14,az=-100,el=30,ro=0,p=.02,y=-.85,d=.06),.42:K_(x=0,f=.46,z=1.12,az=-30,el=0,ro=0,p=.14,y=-.25,d=.08),.48:K_(x=0,f=.46,z=1.12,az=8,el=-4,ro=0,p=.16,y=.15,d=.09),.62:K_(x=.0,f=.42,z=1.12,az=66,el=-4,ro=0,p=.14,y=.72,d=.08),.72:K_(x=.0,f=.42,z=1.12,az=76,el=8,ro=0,p=.10,y=.76,d=.07),.87:K_(x=.0,f=.46,z=1.13,az=12,el=44,ro=0,p=.06,y=.12,d=.05),1:c0},feet=((.07,-.14),(.05,.16)))
s0=K_(x=0,f=.455,z=1.12,az=4,el=1,ro=0,p=.12,y=.12,d=.10); s1=K_(x=0,f=.455,z=1.13,az=2,el=3,ro=0,p=.12,y=.10,d=.12)
GE['Toupie']=dict(N=12,g2=.03,K={0:s0,.5:s1,1:s0},feet=((.10,-.08),(.08,.08)))
w=lambda z,el,**k:K_(x=-.25,f=.36,z=z,az=0,el=el,ro=90,**k)
GE['Arrose']=dict(N=36,K={0:w(1.08,-3,p=.05,y=0),.25:w(1.12,-36,p=.12,y=-.04,d=.03),.5:w(1.10,-41,p=.13,y=.02,d=.03),.75:w(1.12,-36,p=.12,y=-.04,d=.03),1:w(1.08,-3,p=.05,y=0)},tool='arrosoir',feet=((.03,-.05),(.03,.08)),el_=(.8,.5,-.5))
vg={g.index:g.name for g in body.vertex_groups}
def wt(pre): return {v.index for v in body.data.vertices if sum(g.weight for g in v.groups if any(vg[g.group].startswith(p) for p in pre))>.3}
hv=wt(['hand','lowerarm']+['f%d'%i for i in range(1,6)]); PB=[tuple(p.vertices) for p in body.data.polygons if not any(i in hv for i in p.vertices)]
def nm(i): v=body.data.vertices[PB[i][0]]; return vg[max(v.groups,key=lambda g:g.weight).group]
only=[a for a in sys.argv[1:] if a in GE] or list(GE)
for n_ in GE:
    g_=GE[n_]; a=geste(n_,**g_); rig.animation_data.action=a
    if a.slots: rig.animation_data.action_slot=a.slots[0]
    bad=[]; mi=9
    for fr in range(g_['N']+1):
        sc_.frame_set(fr); ev=body.evaluated_get(bpy.context.evaluated_depsgraph_get()); me=ev.to_mesh(); T_=BVHTree.FromPolygons([v.co.copy() for v in me.vertices],PB); O=rig.pose.bones['outil'].matrix
        if n_=='Arrose':
            c=lambda h,a,r:O@V((math.cos(a)*r,-.247+h,math.sin(a)*r)); S=[(c(h,a,.12),c(h,a+.785,.12)) for h in(.01,.1,.19) for a in np.arange(0,6.28,.785)]+[(c(.01,a,.12),c(.19,a,.12)) for a in np.arange(0,6.28,.4)]; r=0
        else: S=[(O@V((-.225,0,0)),O@V((.6,0,0))),(O@V((-.23,0,-.1)),O@V((-.23,0,.1)))]+[(O@V((.63,0,z)),O@V((.95,0,z*.5))) for z in(-.13,0,.13)]; r=.024
        hit=False; c_=9; who=''
        for A_,B_ in S:
            d=B_-A_; hh=T_.ray_cast(A_,d.normalized(),d.length); hit|=hh[0] is not None; who=who or (nm(hh[2])+' %.2f'%hh[3] if hh[0] else '')
            for u in np.linspace(0,1,14):
                h_=T_.find_nearest(A_+d*u); 
                if h_[0] and h_[3]-r<c_: c_=h_[3]-r; wc=nm(h_[2])+' u%.2f'%u
        mi=min(mi,c_)
        if hit or c_<0: bad.append((fr,('TRAVERSE '+who) if hit else round(c_,3),wc))
        ev.to_mesh_clear()
    print('COLLISION',n_,bad or 'aucune','marge mini',round(mi,3))
sc_.frame_set(0); export([rig,body],'jeu/odile.glb',True); print('EXPORT',os.path.getsize('jeu/odile.glb'))
