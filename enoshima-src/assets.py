"""Original cast, landmarks and trees. forward = -y, up = z. Units: metres-ish (characters are ~1 unit)."""
from kit import *
rng=np.random.default_rng(7)
def eye(x,y,z,r=.1,look=(0,0),mean=False,happy=False,base='#1d1a22'):
    m=M()
    if happy:
        a=np.linspace(0,math.pi,9);return tube(np.c_[x+np.cos(a)*r*.95,np.full(9,y-r*.25),z+np.sin(a)*r*.8-r*.3],r*.24,base,6)
    m.add(ball(1,'#ffffff',18).S(r*1.12,r*.5,r*1.25).T(x,y,z))
    m.add(ball(1,base,16).S(r*.74,r*.34,r*.88).T(x+look[0]*r,y-r*.28,z+look[1]*r))
    m.add(ball(1,'#ffffff',10).S(r*.24,r*.12,r*.26).T(x+look[0]*r+r*.22,y-r*.57,z+look[1]*r+r*.34))
    if mean: t=np.linspace(-1,1,7);m.add(tube(np.c_[x+t*r*.8,np.full(7,y-r*.4),z+r*1.62+(1-t*t)*r*.32],r*.13,base,5))  # small raised brows: curious, not cross
    return m
def cheeks(x,y,z,r=.08,c='#ff8f8f'): return M().add(*[ball(1,c,12).S(r*1.2,r*.35,r*.8).T(s*x,y,z) for s in(-1,1)])
# ---------- hero: Piro, a black-kite chick (tonbi) with an indigo wave scarf
def hero():
    br,cr,dk='#9a5f34','#f7e3bd','#5d3820'
    body=lambda p: smin(smin(el(p,(0,.02,.50),(.44,.42,.46)),el(p,(0,-.02,1.02),(.40,.38,.36)),.16),smin(cap(p,(0,.05,1.33),(.05,.16,1.52),.07,.025),cap(p,(-.03,.05,1.33),(-.08,.12,1.46),.06,.02),.05),.08)
    B=sdf(body,br,(-.6,-.6,-.05),(.6,.6,1.65),64,3000)
    B.add(sdf(lambda p:np.maximum(body(p)-.014,smin(smin(el(p,(-.15,-.45,1.05),(.19,.42,.20)),el(p,(.15,-.45,1.05),(.19,.42,.20)),.03),smin(el(p,(0,-.45,.92),(.27,.42,.15)),el(p,(0,-.45,.40),(.30,.42,.34)),.02),.03)),cr,(-.6,-.6,0),(.6,.6,1.6),80,2600))
    for s in(-1,1): B.add(eye(s*.165,-.375,1.06,.092,(-s*.08,0)))
    B.add(cheeks(.29,-.335,.93,.062))
    # hooked beak
    B.add(sdf(lambda p:smin(el(p,(0,-.43,.965),(.105,.13,.075)),cap(p,(0,-.50,.955),(0,-.545,.885),.045,.012),.05),'#ffb52e',(-.2,-.65,.8),(.2,-.25,1.1),36,700))
    # scarf + knot tails
    a=np.linspace(0,2*math.pi,33)
    B.add(tube(np.c_[np.sin(a)*.375,-np.cos(a)*.355+.01,.775+.03*np.cos(a)],.075,'#2456a8',8,cap=False))
    for i in range(12):
        t=i*math.pi/6;B.add(ball(.032,'#ffffff',8).T(math.sin(t)*.44,-math.cos(t)*.42+.01,.775+.03*math.cos(t)))
    B.add(ball(1,'#2456a8',12).S(.1,.08,.09).T(.2,-.33,.74))
    for s in(-1,1): B.add(sdf(lambda p:smin(cap(p,(s*.14,-.02,.1),(s*.16,-.06,.0),.035),smin(cap(p,(s*.16,-.05,.0),(s*.16,-.2,-.02),.04,.025),smin(cap(p,(s*.16,-.05,.0),(s*.25,-.17,-.02),.035,.022),cap(p,(s*.16,-.05,.0),(s*.07,-.17,-.02),.035,.022),.02),.02),.02),'#ffb52e',(min(0,s*.4),-.35,-.12),(max(0,s*.4),.1,.2),34,400))
    # wing (right, hinge at 0,0,0 pointing +x): layered feathers
    def wing(s):
        w=M();w.add(sdf(lambda p:smin(el(p,(s*.30,0,0),(.36,.16,.06)),el(p,(s*.10,-.02,0),(.16,.13,.07)),.08),br,(min(0,s*.75),-.3,-.15),(max(0,s*.75),.3,.15),44,900))
        for i,(x,l,an) in enumerate([(.26,.34,0),(.38,.38,-8),(.5,.40,-20),(.6,.40,-36),(.66,.36,-54),(.68,.30,-72)]):
            f=sdf(lambda p:el(p,(0,.2,0),(.085,.25,.02)),dk if i%2 else '#7a4a29',(-.15,-.1,-.06),(.15,.5,.06),30,240).S(1,l/.38,1).R('z',s*an).T(s*x,0,-.012+.006*i);w.add(f)
        w.add(ball(1,cr,10).S(.07,.09,.018).T(s*.5,.1,-.05));return w
    tail=M()
    for i in range(5): t=(i-2);tail.add(sdf(lambda p:el(p,(0,.22,0),(.085,.27,.02)),dk if i%2 else '#7a4a29',(-.15,-.1,-.06),(.15,.55,.06),30,240).S(1,1+.12*abs(t),1).R('z',-t*17).T(t*.03,0,.004*i))
    return dict(body=(B,(0,0,0)),wingR=(wing(1),(.36,.04,.66)),wingL=(wing(-1),(-.36,.04,.66)),tail=(tail,(0,.36,.28)))
# ---------- season sprites ("...だま"): each has a mischievous face and a happy face
def faces(y,z,r=.11,dx=.17,look=0):
    a=M();h=M()
    for s in(-1,1): a.add(eye(s*dx,y,z,r,(-s*.1,-.05),True));h.add(eye(s*dx,y,z,r,happy=True))
    t=np.linspace(-1,1,9);a.add(tube(np.c_[t*.085,np.full(9,y-.04)+.02*t**2,z-.19+.045*t*t],.018,'#3a1c22',6))
    h.add(sdf(lambda p:np.maximum(el(p,(0,y-.01,z-.13),(.12,.06,.12)),p[...,2]-(z-.13)),'#a8323a',(-.2,y-.15,z-.3),(.2,y+.1,z),30,300));h.add(cheeks(dx+.13,y+.05,z-.11,.06))
    return a,h
def sakura():
    b=lambda p:el(p,(0,0,.45),(.46,.42,.42))+.012*np.sin(p[...,0]*24)*np.sin(p[...,1]*24+1)*np.sin(p[...,2]*24)
    m=sdf(b,'#ffb3cb',(-.6,-.6,-.05),(.6,.6,1),60,2200)
    m.add(sdf(lambda p:np.maximum(np.abs(el(p,(0,0,.45),(.485,.445,.44)))-.018,-smin(p[...,1]+.12-np.abs(p[...,0])*.3-(.45-p[...,2])*.55,.86-p[...,2],.05)*1.),'#6f9a45',(-.6,-.6,-.05),(.6,.6,1),70,2200))
    for i in range(5):
        m.add(ball(1,'#fff0f5',10).S(.085,.12,.03).T(0,-.11,0).R('z',i*72).R('x',14).T(.12,-.06,.875))
    m.add(ball(.045,'#ffcf4a',8).T(.12,-.06,.9));f=faces(-.415,.45);return m,f
def kurage():
    d=lambda p:np.maximum(np.abs(el(p,(0,0,.5),(.46,.46,.42)))-.045,-(p[...,2]-.36+.035*np.cos(np.arctan2(p[...,1],p[...,0])*8)))
    m=sdf(d,'#7fd8ee',(-.6,-.6,.1),(.6,.6,1.05),66,2800);m.add(ball(1,'#c9f3fb',20).S(.38,.38,.16).T(0,0,.42))
    for i in range(8):
        a=i*math.pi/4+.2;t=np.linspace(0,1,10);r=.27
        m.add(tube(np.c_[np.cos(a)*r+.045*np.sin(t*7+i),np.sin(a)*r+.045*np.cos(t*7+i),.4-t*(.42+.08*(i%2))],.05*(1-t*.65),'#ff9fc4' if i%2 else '#aee9f6',7))
    # straw hat
    m.add(lathe([(.30,.885),(.42,.86),(.44,.875),(.25,.93),(.235,1.07),(.15,1.11),(0,1.115)],'#f0cf7a',24),lathe([(.262,.925),(.252,.985)],'#e2463f',24));return m,faces(-.44,.56,.1,.16)
def kuri():
    m=sdf(lambda p:el(p,(0,0,.42),(.42,.4,.38)),'#8d9a3b',(-.6,-.6,0),(.6,.6,.95),40,900)
    n=230;k=np.arange(n)+.5;ph=np.arccos(1-2*k/n);th=math.pi*(1+5**.5)*k
    for a,b in zip(ph,th):
        d=np.array([math.cos(b)*math.sin(a),math.sin(b)*math.sin(a),math.cos(a)])
        if d[1]<-.45 and abs(d[0])<.66 and -.55<d[2]<.55: continue
        q=np.array([0,0,.42])+d*[.40,.38,.36];j=d+rng.normal(0,.16,3);m.add(tube([q,q+j*.17],[.026,.002],'#a9b84a' if rng.random()<.6 else '#c9cf6a',4,False,False))
    m.add(sdf(lambda p:el(p,(0,-.17,.42),(.31,.27,.29)),'#a5562c',(-.4,-.5,.1),(.4,.1,.8),44,1200))
    m.add(tube([(0,0,.78),(.03,.02,.92),(.1,.02,1.0)],[.04,.03,.025],'#6d4a2a',7));m.add(ball(1,'#d5622c',10).S(.15,.09,.02).R('y',-20).T(.22,.0,1.0));return m,faces(-.425,.45,.088,.135)
def yuki():
    m=sdf(lambda p:smin(el(p,(0,0,.38),(.46,.44,.38)),el(p,(0,-.0,.70),(.33,.32,.28)),.12),'#eef6fd',(-.6,-.6,-.05),(.6,.6,1.1),56,2200)
    m.add(lathe([(.46,.90),(.47,.92),(.25,1.08),(.03,1.26),(0,1.27)],'#d8b468',20),lathe([(0,1.0),(.45,.905)],'#a98442',20))
    for i in range(20):
        a=i*math.pi/10;m.add(tube([(.46*math.cos(a),.46*math.sin(a),.925),(.04*math.cos(a),.04*math.sin(a),1.265)],.008,'#b38d48',4,False,False))
    a=np.linspace(0,2*math.pi,25);m.add(tube(np.c_[np.cos(a)*.445,np.sin(a)*.425,np.full(25,.44)],.055,'#d8433d',8,cap=False),tube([(.25,-.36,.43),(.29,-.44,.33),(.30,-.44,.16)],[.055,.06,.07],'#d8433d',8))
    for s in(-1,1): m.add(ball(1,'#3b7dc4',12).S(.1,.09,.12).T(s*.47,-.1,.42))
    return m,faces(-.372,.745,.085,.125)
# ---------- boss: Gozu, five gentle sea-dragon heads (from the Enoshima five-headed-dragon folk tale; own design)
def dragon_head():
    t1,t2,cr='#1f9d94','#157a80','#ffe9b8'
    h=lambda p:smin(smin(el(p,(0,.05,.42),(.40,.42,.36)),el(p,(0,-.36,.30),(.30,.30,.20)),.14),smin(el(p,(-.14,-.60,.36),(.1,.09,.08)),el(p,(.14,-.60,.36),(.1,.09,.08)),.02),.08)
    m=sdf(h,t1,(-.6,-.85,-.05),(.6,.6,1),70,3000)
    m.add(sdf(lambda p:np.maximum(h(p)-.012,p[...,2]-.27+.12*np.clip(p[...,1]+.2,0,1)),cr,(-.6,-.85,-.05),(.6,.6,1),70,1500))
    for s in(-1,1):
        m.add(tube([(s*.18,.12,.70),(s*.27,.18,.92),(s*.24,.26,1.10),(s*.32,.30,1.24)],[.07,.055,.04,.012],'#ffc94d',9))
        m.add(tube([(s*.22,.15,.86),(s*.38,.12,.98)],[.04,.01],'#ffc94d',7))
        t=np.linspace(0,1,12);m.add(tube(np.c_[s*(.24+.42*t),-.55+.25*t+.1*np.sin(t*6),.32+.16*np.sin(t*5)],.026*(1-t*.8),'#fff4d2',6))
        m.add(sdf(lambda p:el(p,(s*.44,.2,.45),(.2,.07,.12)),'#57d0c0',(min(0,s*.8),0,.2),(max(0,s*.8),.4,.7),30,300))
        m.add(ball(1,t2,8).S(.03,.02,.025).T(s*.14,-.685,.37))
    for i in range(6):
        y=.10+.10*i;m.add(sdf(lambda p:el(p,(0,0,0),(.045,.13,.17)),'#ff7f5c',(-.1,-.2,-.25),(.1,.2,.25),24,140).R('x',-35).T(0,y,.80-.075*i-.03*i*i*.3))
    A,H=M(),M()
    for s in(-1,1):
        A.add(eye(s*.225,-.25,.56,.115,(-s*.1,0),True));H.add(eye(s*.225,-.27,.57,.115,happy=True))
    H.add(cheeks(.33,-.33,.40,.07));return m,(A,H)
def otedama(cols=('#e8453c','#ffd34e','#2f7fd1','#ffffff')):
    f=lambda p:el(p,(0,0,0),(.2,.2,.165))+.012*np.cos(4*np.arctan2(p[...,1],p[...,0]))
    C=np.array([hx(c) for c in cols]);return sdf(f,'#fff',(-.25,-.25,-.25),(.25,.25,.25),40,900,lambda q:C[((np.arctan2(q[:,1],q[:,0])+math.pi)/(math.pi/2)).astype(int)%4])
# ---------- trees (height ~1, scale in scene). Foliage = clumps of leaf cards on real branches
def leafclump(center,rad,n,cols,size,flat=1.,up=.35,rs=None,double=False):
    rs=rs or rng;d=rs.normal(size=(n,3));d/=np.linalg.norm(d,axis=1,keepdims=True);r=rad*rs.uniform(.55,1,(n,1))**.5
    P=np.array(center)+d*r*[1,1,flat];N=d+rs.normal(0,.5,(n,3))+[0,0,up];N/=np.linalg.norm(N,axis=1,keepdims=True)
    U=np.cross(N,rs.normal(size=(n,3)));U/=np.linalg.norm(U,axis=1,keepdims=True);V=np.cross(N,U);s=size*rs.uniform(.65,1.25,(n,1))
    v=np.stack([P-U*s,P-V*s*.62+N*s*.12,P+U*s,P+V*s*.62+N*s*.12],1).reshape(-1,3);b=np.arange(n)[:,None]*4
    f=np.concatenate([b+[0,1,2],b+[0,2,3]],1).reshape(-1,3);C=np.array([hx(c) for c in cols])
    cc=C[rs.integers(0,len(C),n)]*(.74+.30*np.clip((d[:,2:]*.5+.5),0,1))*rs.uniform(.93,1.07,(n,1))
    m=M(v,f);m.c=np.clip(np.repeat(cc,2,0),0,1);return m
def tree(kind,seed=0,leaves=1.):
    rs=np.random.default_rng(seed*97+hash_(kind));m=M();tips=[];lo=leaves<.15  # lo: seen from afar
    P=dict(sakura=dict(tr='#5b4238',h=.34,sp=.42,cols=['#ffd3e2','#ffc0d6','#ffe6ef','#f7a9c6'],r=.17,fl=.72),
           momiji=dict(tr='#5a4030',h=.32,sp=.36,cols=['#d9402b','#ee6a2a','#f59a2f','#c22f27'],r=.16,fl=.7),
           green=dict(tr='#5b4a34',h=.32,sp=.32,cols=['#3f8f3a','#57a844','#2f7a36','#6fbb4b'],r=.18,fl=.8),
           icho=dict(tr='#6a5640',h=.30,sp=.2,cols=['#ffd23c','#f8bd25','#ffe064','#eaa81c'],r=.16,fl=1.),
           fuyu=dict(tr='#6b5a50',h=.34,sp=.36,cols=[],r=.1,fl=1))[kind]
    def br(a,d,l,r,lv):
        n=2 if lo else 4;pts=[a]
        for i in range(n): d=d+rs.normal(0,.13,3)+[0,0,.05];d/=np.linalg.norm(d);pts.append(pts[-1]+d*l/n)
        m.add(tube(pts,np.linspace(r,r*.62,n+1),P['tr'],(4 if lv<1 else 3) if lo else 6 if lv<2 else 4,True,False))
        if lv==0 or (kind=='fuyu' and lv<(2 if lo else 3)) or lv<2:
            k=5 if lv==0 else 3
            for j in range(k):
                an=2*math.pi*(j/k)+rs.uniform(-.4,.4);sp=P['sp']*2.1
                nd=np.array([math.cos(an)*sp,math.sin(an)*sp,.75+rs.uniform(-.2,.35)]);nd=nd/np.linalg.norm(nd)+d*.4;nd/=np.linalg.norm(nd)
                br(pts[-1 if j%2 else -2],nd,l*(.80 if lv==0 else .66),r*.55,lv+1)
        else: tips.append(pts[-1]);tips.append(pts[2])
    br(np.zeros(3),np.array([0,0,1.]),P['h'],.036,0)
    if kind=='fuyu':
        # snow resting on the upper side of the branches
        s=m.copy();t=s.v[s.f];nn=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]);nn/=np.maximum(np.linalg.norm(nn,axis=1,keepdims=True),1e-9);k=nn[:,2]>.35;s.f=s.f[k];s.c=np.tile(hx('#f6fbff'),(k.sum(),1));s.s=s.s[k];s.T(0,0,.006);m.add(s)
    for q in tips: 
        if P['cols']: m.add(leafclump(q,P['r'],int(26*leaves),P['cols'],.042/ (leaves**.4),P['fl'],rs=rs))
    m.S(1/max(.1,m.v[:,2].max()));return m
def hash_(s): return sum(map(ord,s))
def pine(seed=0,snow=False,leaves=1.):
    rs=np.random.default_rng(seed+5);m=M();P=[np.zeros(3)];d=np.array([.25,.1,1.])
    for i in range(7): d+=rs.normal(0,.22,3)*[1,1,.2];d[2]=1;P.append(P[-1]+d/np.linalg.norm(d)*.125)
    m.add(tube(P,np.linspace(.035,.012,8),'#6b4a38',7,True,False))
    for i in range(3,8):
        for j in range(3 if i<7 else 1):
            a=rs.uniform(0,6.28);r=(.30-.026*(i-3)*1.2)*(1 if i<7 else 0);c=P[i]+[math.cos(a)*r,math.sin(a)*r,.05];
            if i<7:m.add(tube([P[i],c],[.011,.006],'#6b4a38',4,False,False))
            m.add(leafclump(c,.135,int(52*leaves),['#2f6b3f','#3b7d45','#27593a','#4c8f4c'],.036/leaves**.4,.42,.8,rs))
            if snow: m.add(leafclump(c+[0,0,.04],.12,int(30*leaves),['#ffffff','#f0f7ff'],.042/leaves**.4,.3,2.,rs))
    m.S(1/m.v[:,2].max());return m
def bush(cols,seed=0): return leafclump((0,0,.32),.42,90,cols,.11,.7,rs=np.random.default_rng(seed)).add(ball(1,np.clip(hx(cols[0])*.6,0,1),8).S(.34,.34,.26).T(0,0,.27))
def sunflower():
    m=tube([(0,0,0),(.02,0,.5),(0,-.03,.86)],.022,'#4c8b36',5)
    for s,z in((1,.35),(-1,.5)): m.add(ball(1,'#5aa03f',8).S(.14,.07,.015).R('y',-25*s).T(s*.12,0,z))
    h=M()
    for i in range(14): h.add(ball(1,'#ffc91f' if i%2 else '#ffd84d',6).S(.045,.012,.1).T(0,0,.17).R('y',i*360/14))
    h.add(ball(1,'#6b3f1d',12).S(.115,.05,.115));return m.add(h.R('x',-12).T(0,-.06,.9))
# ---------- landmarks, real metres
def candle():
    """Observation lighthouse: a lattice that widens upward like an upturned candle"""
    m=M();w='#f4f6f4';n=16;H=[0,8,16,24,32,38];R=[4.2,4.7,5.6,7.0,8.9,10.4]
    p=lambda i,k:(R[i]*math.cos(k*2*math.pi/n),R[i]*math.sin(k*2*math.pi/n),H[i])
    m.add(cyl(6.5,1.6,'#cfd2cc',n=24),cyl(2.1,44,'#e8ecec',n=16))
    for i in range(5):
        for k in range(n):
            m.add(bar(p(i,k),p(i+1,k+.5),.17,w,5),bar(p(i,k),p(i+1,k-.5),.17,w,5),bar(p(i+1,k+.5*(1)),p(i+1,k+1.5),.12,w,4))
        R_=R;p0=p
        def p(i,k,_i=i): return (R_[i]*math.cos(k*2*math.pi/n),R_[i]*math.sin(k*2*math.pi/n),H[i])
    m.add(lathe([(10.2,37.5),(11.2,38.4),(11.2,39.2),(10.6,39.2)],'#ffffff',32,False),lathe([(10.6,39.2),(10.9,43)],'#5fa9c4',32,False),lathe([(11.2,43),(11.4,43.8),(9.6,44.3),(0,44.6)],'#ffffff',32,False))
    for k in range(24): a=k*math.pi/12;m.add(bar((11*math.cos(a),11*math.sin(a),44),(11*math.cos(a),11*math.sin(a),45.4),.08,w,4))
    m.add(lathe([(11,45.3),(11,45.5)],w,32,False),cyl(4.4,4.4,'#ffffff',4.1,20,z=44.4),cyl(2.6,3.4,'#8fd0e2',2.6,16,z=48.8),lathe([(3.3,52.2),(3.0,53),(1.2,54.4),(.3,55),(.12,60),(0,60)],'#e9eceb',16));return m
def torii(c='#4f8f7c',c2='#3b6f62'):
    m=M()
    for s in(-1,1): m.add(cyl(.42,7.2,c,.36,16).R('y',-s*1.6).T(s*3.2,0,0),cyl(.62,.5,'#b9b5aa',.55,16).T(s*3.2,0,0))
    m.add(box(8.4,.45,.6,c,z=5.3));t=np.linspace(-1,1,13)
    m.add(tube(np.c_[t*4.9,0*t,7.25+.45*t**4],.36,c,8),tube(np.c_[t*5.25,0*t,7.75+.55*t**4],.34,c2,8));m.add(box(.9,.35,1.2,'#d8b64a',y=-.1,z=5.95));return m
def gate():
    """white dragon-palace style gate with vermilion upper floor"""
    m=M();w='#f7f1e6'
    m.add(sdf(lambda p:np.maximum(np.maximum(np.maximum(np.abs(p[...,0])-(5.6-.22*p[...,2]),np.abs(p[...,1])-(2.6-.1*p[...,2])),np.maximum(p[...,2]-5.2,-p[...,2])),-np.minimum(np.linalg.norm((p-[0,0,2.2])[...,[0,2]],axis=-1)-1.9,np.maximum(np.abs(p[...,0])-1.9,p[...,2]-2.2))),w,(-6,-3,-.3),(6,3,5.6),84,2600))
    m.s[:]=False
    m.add(roof(10.6,5.0,1.1,'#5b7f86',.9,.8,5.2,ridge=.9));m.add(box(7.4,3.2,2.6,w,z=6.2))
    for x in np.linspace(-3.6,3.6,5):
        for y in(-1.65,1.65): m.add(cyl(.17,2.7,'#d23a2a',n=8).T(x,y,6.2))
    m.add(box(8.4,4.2,.25,'#d23a2a',z=6.25),box(8.2,4.0,.3,'#d23a2a',z=8.7),roof(7.8,3.6,2.5,'#4d737c',1.5,1.,9.,ridge=.62));return m
def hall(w=26,d=20,h=6.5,rc='#6d7f86',wall='#8a5a3c',snow=False):
    """big temple hall: base, columns, white panels, sweeping hip roof"""
    m=box(w+4,d+4,1.3,'#b7b2a6');m.add(box(w,d,h,'#efe4cf',z=1.3))
    nx=8;ny=6
    for i in range(nx+1):
        for s in(-1,1): m.add(cyl(.34,h,wall,n=8).T((i/nx-.5)*w,s*d/2,1.3))
    for i in range(ny+1):
        for s in(-1,1): m.add(cyl(.34,h,wall,n=8).T(s*w/2,(i/ny-.5)*d,1.3))
    for z in(1.5,3.9,h+.7): m.add(box(w+.5,d+.5,.35,wall,z=z))
    for i in range(nx): 
        if 1<=i<=6: m.add(box(w/nx*.72,.12,2.2,'#6b4028',x=((i+.5)/nx-.5)*w,y=-d/2-.05,z=1.7))
    m.add(roof(w,d,8.8,'#f4f9ff' if snow else rc,3.4,1.,h+1.3,ridge=.5,n=9,thick=.5));m.add(roof(8,5,2.6,'#eef5fd' if snow else rc,1.2,.9,h-.6,ridge=.6).T(0,-d/2-3,0))
    for s in(-1,1): m.add(cyl(.3,h-.8,wall,n=8).T(s*3.6,-d/2-5.2,.6))
    m.add(*[box(8-.0*i,.8,.3*(4-i),'#a9a498',y=-d/2-2.6-.8*i-3) for i in range(4)]);return m
def bus(c='#e4572e'):
    m=M()
    for y0,y1,x,z0,z1,q in((-4.6,4.6,1.25,.5,1.5,c),(-4.6,4.6,1.22,1.5,2.5,'#9fd0e0'),(-4.6,4.6,1.25,2.5,2.95,'#fff6e2')): m.add(box(2*x,y1-y0,z1-z0,q,0,0,z0))
    for y in(-4.6,-2.3,0,2.3,4.6): m.add(box(2.52,.22,1.0,'#fff6e2',0,max(-4.5,min(4.5,y)),1.5))
    for y in(-3,3):
        for x in(-1.1,1.1): m.add(box(.4,1.,1.,'#30343c',x,y,0))
    return m
def train():
    """our own little seaside tram, one car (length 12)"""
    g,c='#2f7d4f','#f4e7b8';m=M()
    prof=[(-1.2,.75),(1.2,.75),(1.25,1.9),(1.22,3.0),(.95,3.45),(-.95,3.45),(-1.22,3.0),(-1.25,1.9)]
    def ext(p,L,c,cap=True):
        n=len(p);v=[(x,y,z) for y in(-L/2,L/2) for x,z in p];f=[t for i in range(n) for t in([i,(i+1)%n+n,(i+1)%n],[i,i+n,(i+1)%n+n])]
        f+=[[0,i,i+1] for i in range(1,n-1)]+[[n,n+i+1,n+i] for i in range(1,n-1)];return M(v,f,c)
    m.add(ext(prof,12,c));m.add(ext([(-1.27,.7),(1.27,.7),(1.29,1.75),(-1.29,1.75)],12.06,g),ext([(-1.0,3.4),(1.0,3.4),(.7,3.62),(-.7,3.62)],11.4,'#7b8b80'))
    for s in(-1,1):
        for i in range(6): m.add(box(.06,1.35,.95,'#9fd6e6',x=s*1.245,y=-4.6+1.84*i,z=1.98))
        m.add(box(1.9,.06,.95,'#9fd6e6',y=s*6.02,z=1.98),ball(.16,'#fff6c8',8).T(-.75,s*6.05,1.25),ball(.16,'#fff6c8',8).T(.75,s*6.05,1.25),box(.9,.05,.32,'#26343a',y=s*6.03,z=3.02))
        for i in(-3.6,3.6): m.add(box(2,2.6,.35,'#444',y=i,z=.35)); 
        for i in(-4.4,-2.8,2.8,4.4): m.add(cyl(.38,.2,'#333',n=12).R('y',90).T(s*.95-.1,i,.4))
    return m
def station():
    """seaside station styled as an undersea palace"""
    m=gate().S(1.5,1.6,1.25)
    for s in(-1,1): m.add(box(11,8,5,'#f7efe0',x=s*13),roof(11,8,3.4,'#3e9a8f',1.4,1.,5,ridge=.55).T(s*13,0,0),box(11.3,8.3,.5,'#d23a2a',x=s*13,z=4.4))
    return m
def bigstation():
    m=box(74,26,9,'#efe9dd');m.add(box(78,30,1.1,'#d9d2c2',z=9),box(40,24,9,'#f7f3ea',x=-10,z=10),box(43,27,1,'#c9bfae',x=-10,z=19))
    for i in range(12): m.add(box(4.4,.3,3.6,'#7fb9cc',x=-31+i*5.7,y=-13.1,z=4.4),box(4.4,.3,2.6,'#7fb9cc',x=-31+i*5.7,y=13.1,z=4.8))
    for i in range(7): m.add(box(3.6,.3,5,'#8cc6d6',x=-26+i*5.3,y=-12.1,z=12),box(3.6,.3,5,'#8cc6d6',x=-26+i*5.3,y=12.1,z=12))
    m.add(box(70,14,.9,'#cfc8ba',y=-21,z=5));[m.add(cyl(.5,5,'#b9b2a4',n=8).T(x,-26,0)) for x in range(-32,33,8)]
    m.add(cyl(2.6,.5,'#fff',n=24).R('x',90).T(22,-13,14).add(cyl(.18,1.9,'#222',n=6).T(22,-13.5,14),cyl(.18,1.4,'#222',n=6).R('y',60).T(22,-13.5,14)));m.add(box(6.5,3,8,'#f3ead8',x=22,z=10));return m
def boat(c='#ffffff',sail=True):
    m=sdf(lambda p:np.maximum(el(p,(0,0,.9),(1.1,3.6,1.1)),p[...,2]-.9),c,(-1.3,-4,-.4),(1.3,4,1.1),50,500);m.s[:]=False
    if sail: m.add(cyl(.06,7.5,'#ddd',n=6,z=.6),M([(0,-.1,1.6),(0,-.1,8),(0,-3.0,1.7),(0,.15,1.6),(0,.15,7.2),(0,3.2,1.6)],[[0,1,2],[2,1,0],[3,5,4],[4,5,3]],'#ffffff'));m.c[-2:]=hx('#ff6b57')
    return m
TREES=dict(sakura=lambda s=0,l=1:tree('sakura',s,l),momiji=lambda s=0,l=1:tree('momiji',s,l),green=lambda s=0,l=1:tree('green',s,l),icho=lambda s=0,l=1:tree('icho',s,l),fuyu=lambda s=0,l=1:tree('fuyu',s,l),pine=lambda s=0,l=1:pine(s,False,l),pinesnow=lambda s=0,l=1:pine(s,True,l))
