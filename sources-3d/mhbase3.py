from lib import *
import json
D='/home/claude/mh/mhr/makehuman/data/'
def load():
    V=[];F=[];G=[];g=''
    for l in open(D+'3dobjs/base.obj'):
        if l.startswith('v '): V.append([float(x) for x in l.split()[1:4]])
        elif l.startswith('g '): g=l.split()[1]
        elif l.startswith('f '): F.append([int(x.split('/')[0])-1 for x in l.split()[1:]]); G.append(g)
    return np.array(V),F,G
def target(V,name,w):
    for l in open(D+'targets/'+name+'.target'):
        q=l.split()
        if len(q)==4 and q[0].isdigit(): V[int(q[0])]+=w*np.array([float(x) for x in q[1:]])
EXPR=[('mouth-corner-puller',.78),('mouth-part-later',.12),('mouth-open',.045),('eye-left-slit',.12),('eye-right-slit',.12),('eyebrows-left-up',.25),('eyebrows-right-up',.25)]
def odile_base():
    V,F,G=load(); m='macrodetails/'
    T=[(m+'caucasian-female-young',1),(m+'universal-female-young-averagemuscle-averageweight',.2),(m+'universal-female-young-averagemuscle-minweight',.8),
       (m+'proportions/female-young-averagemuscle-averageweight-idealproportions',.55),
       ('head/head-round',.75),('head/head-fat-incr',.38),('head/head-scale-vert-decr',.18),('chin/chin-jaw-drop-decr',.3),('head/head-age-decr',.5),('chin/chin-width-incr',.1),('chin/chin-height-decr',.45),('chin/chin-prominent-incr',.1),
       ('nose/nose-scale-horiz-decr',.3),('nose/nose-scale-vert-decr',.3),('nose/nose-point-up',.45),('nose/nose-scale-depth-decr',.3),('nose/nose-curve-concave',.25),
       ('torso/torso-scale-horiz-decr',.45),('torso/torso-vshape-decr',.35),('hip/hip-waist-up',.3),('mouth/mouth-angles-up',.7),('mouth/mouth-scale-vert-decr',.15),('mouth/mouth-scale-horiz-incr',.1),('mouth/mouth-lowerlip-volume-incr',.35),('mouth/mouth-upperlip-volume-incr',.2),('neck/neck-scale-horiz-decr',.25)]
    for s in 'lr': T+=[(f'eyes/{s}-eye-scale-incr',.9),(f'eyes/{s}-eye-height2-incr',.95),(f'eyes/{s}-eye-height1-incr',.55),(f'eyes/{s}-eye-height3-incr',.6),(f'eyes/{s}-eye-bag-decr',.6),(f'eyes/{s}-eye-corner2-up',.35),(f'cheek/{s}-cheek-volume-incr',.6),(f'armslegs/{s}-upperarm-shoulder-muscle-decr',.6),(f'cheek/{s}-cheek-bones-decr',.2)]
    for n,w in T: target(V,n,w)
    V0=V.copy(); X='expression/units/caucasian/'
    for n,w in EXPR: target(V,X+n,w)
    global P0; P0=np.stack([V0[:,0],-V0[:,2],V0[:,1]],1)*.1
    P=np.stack([V[:,0],-V[:,2],V[:,1]],1)*.1
    return P,F,G
if __name__=='__main__':
    P,F,G=odile_base(); body=sorted({i for f,g in zip(F,G) if g=='body' for i in f}); B=P[body]; print('min',B.min(0),'max',B.max(0),len(body))
    sk=json.load(open(D+'rigs/default.mhskel')); J=lambda n:P[sk['joints'][n]].mean(0).round(3).tolist()
    for b in ['spine05','spine04','spine03','spine02','spine01','neck01','neck02','head','clavicle.L','shoulder01.L','upperarm01.L','lowerarm01.L','wrist.L','finger3-1.L','finger3-3.L','finger1-1.L','upperleg01.L','lowerleg01.L','foot.L','toe1-1.L','eye.L']: print(b,J(b+'____head'),J(b+'____tail'),sk['bones'][b]['parent'])
    for g in ['helper-tights','helper-l-eye','helper-hair']:
        ii=sorted({i for f,q in zip(F,G) if q==g for i in f}); print(g,len(ii),P[ii].min(0).round(3),P[ii].max(0).round(3))
    w=json.load(open(D+'rigs/default_weights.mhw'))['weights']; print(max(i for b in w.values() for i,_ in b))
