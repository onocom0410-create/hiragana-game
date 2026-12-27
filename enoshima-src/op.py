"""Opening film. A picture-scroll world of folded paper: Piro flies from Fujisawa station through the
four compass seasons to Enoshima; houses unfold like a pop-up book. op.py SHOT f0 f1 step w h spp outdir"""
import sys,os,math,time,numpy as np
from blend import *;import assets as A,world as Wd,region as R;from kit import *;from mathutils import Vector,Matrix;from scipy.interpolate import CubicSpline
FPS=24
def seg(p,z): return dict(p=p,z=z)
# each shot: seconds, season, region box, camera keys (x,y,h above datum), look keys, sun, sky, trees
SH={
 'eki':dict(T=8.5,se=None,box=(-560,-420,560,1050),cam=[(200,-300,215),(135,-235,160),(82,-185,112),(48,-150,84),(31,-131.5,71.5)],look=[(0,-20,8),(0,-8,16),(2,-10,26),(14,-60,50),(22,-100,67.5)],fl=30,sun=((.95,0,-.9),(1,.86,.68),3.7),sky=((.42,.62,.95),(1.,.88,.74)),bird=[(-14,-4,46),(-10,-26,52),(0,-60,62),(19,-92,65),(25.500,-115.5,69.2)]),
 'haru':dict(T=6.5,se=0,box=(560,-960,1900,60),route='haru',a=80,b=560,h=27,fl=26,sun=((.80,0,-.5),(1,.92,.84),3.7),sky=((.50,.73,.98),(.98,.90,.93))),
 'natsu':dict(T=6.5,se=1,box=(-820,-2700,120,-1300),route='natsu',a=80,b=480,h=25,fl=24,sun=((.70,0,1.2),(1,.95,.84),4.2),sky=((.27,.60,.98),(.84,.95,1.))),
 'aki':dict(T=6.5,se=2,box=(-2350,-1300,-1250,150),route='aki',a=60,b=540,h=27,fl=26,sun=((1.12,0,1.0),(1,.80,.55),4.0),sky=((.46,.64,.90),(1.,.82,.58))),
 'fuyu':dict(T=6.5,se=3,box=(-420,520,700,1620),route='fuyu',a=660,b=960,h=30,fl=26,sun=((1.0,0,.55),(1,.88,.76),3.2),sky=((.52,.68,.88),(.93,.94,.98))),
 'umi':dict(T=16.0,se=1,box=(-1800,-4800,600,-2850),cam=[(-75,-2985,62),(-215,-3215,46),(-318,-3400,36),(-420,-3570,30),(-520,-3750,40),(-570,-3970,100),(-615,-4085,142),(-642,-4118,150)],look=[(-420,-3560,12),(-560,-3700,14),(-700,-3800,24),(-745,-3830,30),(-745,-3870,32),(-772,-4298,124),(-771,-4301,138),(-771,-4301,142)],fl=26,sun=((.85,0,1.25),(1,.93,.82),4.3),sky=((.20,.55,.97),(.84,.95,1.)),bird=None),
}
ORDER=['eki','haru','natsu','aki','fuyu','umi']
def tex_mat(name,path):
    m=bpy.data.materials.new(name);m.use_nodes=True;n=m.node_tree.nodes;l=m.node_tree.links;b=n['Principled BSDF'];t=n.new('ShaderNodeTexImage');t.image=bpy.data.images.load(path);t.interpolation='Cubic'
    # paper fibre: fine value noise on top of the painted map
    tc=n.new('ShaderNodeTexCoord');q=n.new('ShaderNodeTexNoise');q.inputs['Scale'].default_value=1.4;q.inputs['Detail'].default_value=4;mx=n.new('ShaderNodeMix');mx.data_type='RGBA';mx.blend_type='OVERLAY';mx.inputs[0].default_value=.28
    l.new(tc.outputs['Object'],q.inputs['Vector']);l.new(t.outputs[0],mx.inputs[6]);l.new(q.outputs['Fac'],mx.inputs[7]);l.new(mx.outputs[2],b.inputs[0]);b.inputs['Roughness'].default_value=.95;b.inputs['Specular IOR Level'].default_value=.1;return m
def water_mat(sea):
    m=bpy.data.materials.new('water');m.use_nodes=True;n=m.node_tree.nodes;l=m.node_tree.links;b=n['Principled BSDF'];b.inputs['Roughness'].default_value=.06;b.inputs['IOR'].default_value=1.33
    a=n.new('ShaderNodeAttribute');a.attribute_name='Col';l.new(a.outputs['Color'],b.inputs['Base Color'])
    tc=n.new('ShaderNodeTexCoord');w=n.new('ShaderNodeValue');w.name='time';h=None
    for sc,st,di in((.045,1.0,.55),(.16,.55,1.2),(.55,.20,2.2)):
        if not sea and sc<.1: continue
        q=n.new('ShaderNodeTexNoise');q.noise_dimensions='4D';q.inputs['Scale'].default_value=sc;q.inputs['Detail'].default_value=3;mu=n.new('ShaderNodeMath');mu.operation='MULTIPLY';mu.inputs[1].default_value=di*.35;l.new(w.outputs[0],mu.inputs[0]);l.new(mu.outputs[0],q.inputs['W']);mp=n.new('ShaderNodeMapping');mp.inputs['Scale'].default_value=(1,1.9,1);mp.inputs['Rotation'].default_value=(0,0,.5);l.new(tc.outputs['Object'],mp.inputs[0]);l.new(mp.outputs[0],q.inputs['Vector'])
        k=n.new('ShaderNodeMath');k.operation='MULTIPLY';k.inputs[1].default_value=st*(3.2 if sea else 1.0);l.new(q.outputs['Fac'],k.inputs[0])
        if h is None:h=k
        else: ad=n.new('ShaderNodeMath');l.new(h.outputs[0],ad.inputs[0]);l.new(k.outputs[0],ad.inputs[1]);h=ad
    bp=n.new('ShaderNodeBump');bp.inputs['Strength'].default_value=.55;bp.inputs['Distance'].default_value=1.;l.new(h.outputs[0],bp.inputs['Height']);l.new(bp.outputs[0],b.inputs['Normal']);return m
class Film:
    def __init__(f,name,w,h,spp,quick=False):
        f.n=name;f.c=c=SH[name];s=f.s=scene(w,h,spp);s.view_settings.view_transform='Khronos PBR Neutral';s.view_settings.look='None';s.view_settings.exposure=.12
        clear=lambda x,y:((abs(x)<84)&(abs(y+6)<46))|((x>-50)&(x<75)&(y<-40)&(y>-135))
        W=Wd.get();r=f.r=R.Region(W,c['box'],c['se'],tres=1.,seed=11);
        # the end card needs a clean hillside: no large block right under the camera
        big={tuple(b['c']) for b in r.B if name=='umi' and b['a']>170 and math.hypot(b['c'][0]+690,b['c'][1]+4170)<105}
        lm=[('bigstation',0,-4,4,1.45)] if name=='eki' else [('hall',141,1124,0,1.5)] if name=='fuyu' else [('candle',-773,-4287,0,1.45),('gate',-631,-4194,20,1.6),('torii',-585,-3985,20,1.7),('shrine',-690,-4215,30,1.),('station',-354,-3190,60,1.)] if name=='umi' else []
        clear2=lambda x,y:((x>-170)&(x<90)&(y<-14)&(y>-150))
        skip=lambda x,y:any(math.hypot(x-a,y-b)<(0 if k=='bigstation' else 30 if k=='hall' else 24 if k=='station' else 17)*s_ for k,a,b,_,s_ in lm) or (name=='eki' and clear(x,y)) or (x,y) in big
        import shapely as _sh;r.bm=r.draw([_sh.Polygon(b['q']) for b in r.B if len(b['q'])>2 and not skip(*b['c'])])
        if name=='eki':
            import shapely as _s2;pz=_s2.box(-170,-150,90,-14);r.rails=[(g.difference(pz),n) for g,n in r.rails if not g.difference(pz).is_empty];r.rail=np.where(clear2(r.X,r.Y),0,r.rail)
        r.tidal=name=='umi';r.paved=.9 if name=='eki' else 0;f.mt=mat('paper',.88,.12,grain=1.2);f.sm=mat('soft',.55,.3);tmp=f'{Wd.D}/op_{name}.png'
        if not os.path.exists(tmp): 
            from PIL import Image;Image.fromarray((np.clip(r.texture(),0,1)[::-1]*255).astype('u1')).save(tmp)
        r.S;v,fc,uv=r.ground(5. if name=='umi' else 3.);o=mesh('ground',M(v,fc,'#fff',True));u=o.data.uv_layers.new();u.data.foreach_set('uv',uv[fc].astype('f4').ravel());o.data.materials.append(tex_mat('g',tmp))
        # route
        if 'route' in c:
            import export_game as X;P=X.paths(W)[['haru','natsu','aki','fuyu'].index(c['route'])];L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))];z=nd_g(r.H(P[:,0],P[:,1],True),10);f.route=(L,P,z)
        else:f.route=None
        f.path=P if f.route else np.array([k[:2] for k in c['cam']])
        # houses with hinge animation
        import shapely;ln=shapely.LineString(f.path)
        near=lambda x,y:ln.distance(shapely.Point(x,y))<(230 if name!='eki' else 430)
        h_,idx,keep=r.houses(near,skip);f.hv=h_.v.copy();f.hi=idx;f.hc=np.array([k['c'] for k in keep]);f.hz=r.H(f.hc[:,0],f.hc[:,1])
        rng=np.random.default_rng(5);an=rng.uniform(0,6.283,len(keep));f.hax=np.c_[np.cos(an),np.sin(an)];f.hj=rng.uniform(-.35,.35,len(keep));f.hw=np.array([math.sqrt(k['a'])*.5 for k in keep]);f.ho=mesh('houses',h_,f.mt);tp=np.zeros(len(keep));np.maximum.at(tp,idx,h_.v[:,2]);f.hh=tp-f.hz
        tk=r.tracks(f.path,320)
        if name=='eki' and len(tk.f): ct=tk.v[tk.f].mean(1);k_=~clear2(ct[:,0],ct[:,1]);tk.f=tk.f[k_];tk.c=np.asarray(tk.c)[k_];tk.s=np.asarray(tk.s)[k_]
        br=r.bridges();f.lift=None
        if f.route and len(br.f):  # rise over the decks instead of skimming them
            from scipy.spatial import cKDTree;near_=np.array([len(q_)>0 for q_ in cKDTree(br.v[:,:2]).query_ball_point(f.route[1],16.)],float);f.lift=np.interp(np.arange(0,f.route[0][-1]),f.route[0],nd_g(_nd.maximum_filter1d(near_,9),4.))*7.
        for q in(tk,br):
            if len(q.f): mesh('x',q,f.mt)
        q,ff=r.river(5.)
        if len(ff) and name!='umi':
            d=r.at(r.dw*0+nd_edt(np.maximum(r.riv,r.sea)>.5),q[:,0],q[:,1]);m=M(q,ff,'#fff',True);t=np.clip(d/16,0,1)[ff.ravel()][:,None];f.wr=water_mat(False);o=mesh('river',m,f.wr);cc=lin(hx('#6fb3a4'))*(1-t)+lin(hx('#165a78'))*t;o.data.color_attributes['Col'].data.foreach_set('color',np.c_[cc,np.ones(len(cc))].astype('f4').ravel())
        f.sea=None
        if r.sea.max()>.5: f.make_sea()
        tr=r.trees(wood=.0055,street=.0034 if name=='fuyu' else .0024 if name=='eki' else .0013,maxn=9000);pr={}
        f.tr=[]
        land=nd_g2(np.maximum(r.sea,r.riv),14/r.tres)
        for k,x,y,z,sc,rt in tr:
            if r.at(land,x,y)[0]>.55 or r.at(r.bm,x,y)[0]>.25 or (name=='eki' and clear(x,y)): continue
            if any(math.hypot(x-a,y-b)<(9 if kk=='torii' else 22)*s_ for kk,a,b,_,s_ in lm): continue
            i=int(abs(x)*7)%4;nr=ln.distance(shapely.Point(x,y))<150;key=(k,i,nr)
            if key not in pr:
                tm=A.TREES[k](i,3.4 if nr else 1.1)
                if k=='sakura': tm.c=np.clip(np.asarray(tm.c)*[1.05,.93,.86],0,1)  # bounce sky light turns pink to mauve otherwise
                pr[key]=mesh(k,tm,f.leaf(),False)
            o=bpy.data.objects.new('t',pr[key]);o.location=(x,y,z);o.rotation_euler[2]=rt;bpy.context.collection.objects.link(o);f.tr.append((o,x,y,sc,rng.uniform(0,6.28)))
        FN=dict(bigstation=A.bigstation,hall=lambda:A.hall(snow=True),candle=A.candle,gate=A.gate,torii=A.torii,shrine=lambda:A.hall(20,16,5.5,'#4d8f86','#c8402e'),station=A.station);f.lm={}
        for k,a,b,ro,s_ in lm: o=mesh(k,FN[k](),f.mt);o.location=(a,b,r.H(a,b)[0]-.3);o.rotation_euler[2]=math.radians(ro);o.scale=(s_,)*3;f.lm[k]=(o,s_)
        if name=='eki':  # bus terminal: two planted islands, buses round them
            for cx,cy in((-12,-88),(38,-88)):
                z=r.H(cx,cy)[0];o=mesh('isl',lathe([(0,.5),(11,.5),(12,.25),(12,-1)],'#8fc765',36),f.mt);o.location=(cx,cy,z);o.scale=(1.5,1,1)
                for i,(a_,b_) in enumerate(((-9,-2),(-3,4),(3,-4),(9,2),(0,0))): o=bpy.data.objects.new('t',mesh('t',A.TREES['green'](i,2.),f.leaf(),False));bpy.context.collection.objects.link(o);o.location=(cx+a_,cy+b_,z+.4);f.tr.append((o,cx+a_,cy+b_,7.,i))
                for i in range(3): an=i*math.tau/3+.6;an=an if cx<0 else math.pi-an+1.05;o=mesh('bus',A.bus(['#e4572e','#2a8fbd','#3f9b57','#f0b429'][i]),f.mt);o.location=(cx+22.5*math.cos(an),cy+18.5*math.sin(an),z+.1);o.rotation_euler[2]=math.atan2(18.5*math.cos(an),-22.5*math.sin(an))+math.pi/2;o.scale=(1.5,)*3;f.bus=getattr(f,'bus',[])+[(o,cx,cy,an)]
        # trams
        f.tram=[]
        if name in('natsu','eki'):
            for i in range(2): o=mesh('tram',A.train(),f.sm);o.scale=(1.35,)*3;f.tram.append(o)
        f.boats=[]
        if name=='umi':
            for i,(x,y) in enumerate([(-700,-3560),(-120,-3700),(-1000,-3560),(-240,-3900),(-1000,-3950),(-60,-4100),(-560,-3500),(-900,-3500)]): o=mesh('b',A.boat('#ffffff' if i%2 else '#ffd34e'),f.sm);o.location=(x,y,0);o.scale=(2.4,)*3;o.rotation_euler[2]=i*1.3+.8;f.boats.append(o)
            f.dragon()
        f.bird={k:(mesh(k,m,f.sm),p) for k,(m,p) in A.hero().items()};f.root=bpy.data.objects.new('root',None);bpy.context.collection.objects.link(f.root)
        for k,(o,p) in f.bird.items(): o.parent=f.root;o.location=p;o.rotation_mode='XYZ'
        f.root.scale=(1.7,)*3 if name!='eki' else (3.0,)*3
        f.bits();f.light();cm=bpy.data.cameras.new('c');f.cam=bpy.data.objects.new('c',cm);bpy.context.collection.objects.link(f.cam);cm.lens=c['fl'];cm.clip_end=12000;cm.clip_start=.3;cm.dof.use_dof=True;cm.dof.aperture_fstop=.22;f.s.camera=f.cam
        f.s.render.use_motion_blur=False
    def leaf(f):
        if hasattr(f,'_lf'): return f._lf
        m=mat('leaf',.8,.12);n=m.node_tree.nodes;l=m.node_tree.links;b=n['Principled BSDF'];t=n.new('ShaderNodeBsdfTranslucent');l.new(n['Attribute'].outputs['Color'] if 'Attribute' in n else n['Color Attribute'].outputs[0],t.inputs[0]);mx=n.new('ShaderNodeMixShader');mx.inputs[0].default_value=.32;o=n['Material Output'];l.new(b.outputs[0],mx.inputs[1]);l.new(t.outputs[0],mx.inputs[2]);l.new(mx.outputs[0],o.inputs[0]);f._lf=m;return m
    def light(f):
        c=f.c;w=bpy.data.worlds.new('w');f.s.world=w;w.use_nodes=True;n=w.node_tree.nodes;l=w.node_tree.links;bg=n['Background'];g=n.new('ShaderNodeTexGradient');tc=n.new('ShaderNodeTexCoord');mp=n.new('ShaderNodeSeparateXYZ');cr=n.new('ShaderNodeValToRGB');l.new(tc.outputs['Generated'],mp.inputs[0]);l.new(mp.outputs['Z'],cr.inputs[0]);l.new(cr.outputs[0],bg.inputs[0]);bg.inputs[1].default_value=1.12
        e=cr.color_ramp.elements;e[0].position=.0;e[0].color=(*lin(c['sky'][1]),1);e[1].position=.5;e[1].color=(*lin(c['sky'][0]),1);m_=cr.color_ramp.elements.new(.2);A_,B_=np.array(c['sky'][0]),np.array(c['sky'][1]);m_.color=(*lin(np.clip((A_+B_)/2*.6+.4*np.array([.97,.98,1.]),0,1)),1)
        r,col,en=c['sun'];d=bpy.data.lights.new('s','SUN');d.energy=en;d.color=col;d.angle=.025;o=bpy.data.objects.new('s',d);o.rotation_euler=r;bpy.context.collection.objects.link(o)
        # paper clouds, layered cut-outs
        cm=mat('cloud',.9,.05,emit=.25);rs=np.random.default_rng(len(f.n)+3)
        a0=f.path[-1]-f.path[0];hd=math.atan2(a0[1],a0[0]) if f.n!='eki' else math.pi/2
        if f.n=='umi': hd=-1.9
        done=[]
        for i in range(70):
            an=hd+rs.uniform(-1.05,1.05);D=rs.uniform(1500,3600);el=rs.uniform(.17,.52)
            if len(done)>15 or any(abs(an-a_)<.23 and abs(el-e_)<.085 for a_,e_ in done): continue
            done.append((an,el));p=f.path[-1 if f.n!='umi' else 3]+D*np.array([math.cos(an),math.sin(an)]);m=M();n_=rs.integers(4,8);X=np.linspace(-1,1,n_)
            for x in X: q=ball(1,'#ffffff',26);R_=(1-.55*x*x)*rs.uniform(.75,1.15);q.S(150*R_,16,120*R_).T(x*250,rs.uniform(-9,9),R_*35);m.add(q)
            m.v[:,2]=np.maximum(m.v[:,2],-18+0*m.v[:,2]);o=mesh('cl',m,cm);k=rs.uniform(.55,1.15);o.scale=(k,)*3;o.location=(p[0],p[1],D*el);o.rotation_euler[2]=an+math.pi/2
    def make_sea(f):
        r=f.r;st=9.;b=2600;xs=np.r_[np.linspace(r.x0-5000,r.x0,24)[:-1],np.arange(r.x0,r.x1,st),np.linspace(r.x1,r.x1+4000,20)];ys=np.r_[np.linspace(r.y0-6000,r.y0,24)[:-1],np.arange(r.y0,r.y1,st)];X,Y=np.meshgrid(xs,ys);x,y=X.ravel(),Y.ravel()
        d=nd_edt(np.maximum(r.sea,r.riv)>.5)*r.tres;ins=(x>=r.x0)&(x<=r.x1)&(y>=r.y0);dd=np.where(ins,r.at(d,x,y),160.);op=nd_g2(r.sea,40/r.tres);f.sop=np.where(ins,np.clip(r.at(op,x,y)*2.4-.9,0,1),0)
        nx,ny=len(xs),len(ys);i=(np.arange(ny-1)[:,None]*nx+np.arange(nx-1)).ravel();fc=np.r_[np.c_[i,i+1,i+nx+1],np.c_[i,i+nx+1,i+nx]];m=M(np.c_[x,y,np.full(len(x),.25)],fc,'#fff',True);t=1-np.exp(-np.maximum(dd,0)/55);f.sc=lin(hx('#59d0c6'))[None]*(1-t[:,None])+lin(hx('#0c5f98'))[None]*t[:,None];f.sd=dd;f.sxy=(x,y);f.sf=fc
        f.wm=water_mat(True);f.sea=mesh('sea',m,f.wm);n=f.wm.node_tree.nodes;l=f.wm.node_tree.links;b=n['Principled BSDF']
        # foam lives in the material so that it stays crisp: uses 'shore' and 'open' attributes
        me=f.sea.data;a=me.attributes.new('shore','FLOAT','POINT');a.data.foreach_set('value',dd.astype('f4'));a=me.attributes.new('open','FLOAT','POINT');a.data.foreach_set('value',f.sop.astype('f4'));me.color_attributes['Col'].data.foreach_set('color',np.c_[f.sc[fc.ravel()],np.ones(fc.size)].astype('f4').ravel())
        N=lambda t,**k:(lambda q:[setattr(q,a_,v) for a_,v in k.items()] and q or q)(n.new(t))
        def ma(op,a,b_=None):
            q=n.new('ShaderNodeMath');q.operation=op
            for i,z in enumerate((a,b_)):
                if z is None: continue
                if isinstance(z,(int,float)): q.inputs[i].default_value=z
                else: l.new(z,q.inputs[i])
            return q.outputs[0]
        def at(nm): q=n.new('ShaderNodeAttribute');q.attribute_name=nm;return q.outputs['Fac']
        def noi(sc,de=2.,w=0.):
            q=n.new('ShaderNodeTexNoise');q.noise_dimensions='4D';q.inputs['Scale'].default_value=sc;q.inputs['Detail'].default_value=de;tc=n.new('ShaderNodeTexCoord');l.new(tc.outputs['Object'],q.inputs['Vector']);l.new(ma('MULTIPLY',n['time'].outputs[0],w),q.inputs['W']);return q.outputs['Fac']
        def sm(v,a,b_): q=n.new('ShaderNodeMapRange');q.interpolation_type='SMOOTHSTEP';l.new(v,q.inputs[0]);q.inputs[1].default_value=a;q.inputs[2].default_value=b_;return q.outputs[0]
        d_=ma('ADD',at('shore'),ma('MULTIPLY',ma('SUBTRACT',noi(.03,2,.12),.5),8.));lace=sm(noi(.42,5,.25),.40,.62);tot=None
        for k in(0,.5):
            q=ma('FRACT',ma('ADD',ma('MULTIPLY',n['time'].outputs[0],.105),k));x=ma('SUBTRACT',30.,ma('MULTIPLY',q,29.));e=ma('SUBTRACT',d_,x);env=ma('SINE',ma('MULTIPLY',q,3.1416))
            crest=ma('SUBTRACT',1.,sm(ma('ABSOLUTE',e),.3,2.6));wash=ma('MULTIPLY',ma('MULTIPLY',sm(e,-.1,.2),ma('SUBTRACT',1.,sm(e,0,13.))),ma('MULTIPLY',lace,.6));z=ma('MULTIPLY',ma('MAXIMUM',crest,wash),env);tot=z if tot is None else ma('MAXIMUM',tot,z)
        edge=ma('MULTIPLY',ma('SUBTRACT',1.,sm(d_,.5,5.)),ma('ADD',ma('MULTIPLY',lace,.6),.4));fo=ma('MULTIPLY',ma('MAXIMUM',tot,edge),at('open'));mx=n.new('ShaderNodeMix');mx.data_type='RGBA';l.new(fo,mx.inputs[0]);l.new(n['Attribute'].outputs['Color'],mx.inputs[6]);mx.inputs[7].default_value=(.92,.96,.96,1);l.new(mx.outputs[2],b.inputs['Base Color']);l.new(ma('ADD',ma('MULTIPLY',fo,.6),.07),b.inputs['Roughness'])
    def dragon(f):
        f.dg=[];m,(a,h)=A.dragon_head();hd=m.copy().add(h)
        for i in range(5): f.dg.append((mesh('dh',hd,f.sm),mesh('dn',M([(0,0,0),(1,0,0),(0,1,0)],[[0,1,2]]),f.sm)))
        f.dr=[[mesh('ring',lathe([(.80,0),(1,.02)],'#ffffff',40),mat('foam',.9,.05,emit=.15)) for _ in range(2)] for i in range(5)]
    def bits(f):
        c=dict(haru='#ffc3d8',aki='#e9722c',fuyu='#ffffff').get(f.n);f.bt=None
        if not c: return
        rs=np.random.default_rng(2);n=2600 if f.n=='fuyu' else 1500;f.bp=rs.uniform(-1,1,(n,3))*[70,70,34];f.ba=rs.uniform(0,6.28,(n,3));f.bs=rs.uniform(.10,.2,n)*dict(haru=1.9,aki=1.2,fuyu=1.9)[f.n];q=6;m=M(np.zeros((n*q,3)),(np.arange(n)[:,None,None]*q+np.array([[0,i,i+1] for i in range(1,q-1)])).reshape(-1,3),c);C=np.array([hx(c),np.clip(hx(c)*1.07,0,1),hx('#c93a26') if f.n=='aki' else hx('#ffe2ec') if f.n=='haru' else hx('#f2f7ff')]);m.c=np.repeat(C[rs.integers(0,3,n)],q-2,0);f.bt=mesh('bits',m,f.leaf() if f.n!='fuyu' else mat('snow',.8,.1,emit=.25))
    dry=False;hid=None
    def frame(f,fr):
        if f.hid is None and not f.dry and f.route: f.clear_view()
        c=f.c;t=fr/FPS;T=c['T'];u=t/T;r=f.r
        if f.route:
            L,P,z=f.route;s=c['a']+(c['b']-c['a'])*u;lf=float(np.interp(s+4,np.arange(len(f.lift)),f.lift)) if f.lift is not None else 0;g=lambda q:np.array([np.interp(q,L,P[:,0]),np.interp(q,L,P[:,1]),np.interp(q,L,z)])+(np.r_[(P[-1]-P[-4])/np.linalg.norm(P[-1]-P[-4]),0]*(q-L[-1]) if q>L[-1] else 0);b=g(s+13);b=(g(s+7)+b+g(s+19))/3;h=c['h']+3*math.sin(u*3.1)+lf;cm=(g(s-6)+g(s)+g(s+6))/3+[0,0,h];lk=(g(s+50)+g(s+80)+g(s+110))/3+[0,0,h-15];d=lk-cm;d/=np.linalg.norm(d);bird=cm+d*11.5+[0,0,-1.6+.5*math.sin(t*2.1)];dr=g(s+40)-g(s);side=np.array([-d[1],d[0],0]);bird=bird+side*1.5*math.sin(t*1.25+.6);bank=-.35*math.cos(t*1.25+.6)
            if f.n=='haru':  # meets us face on, then swings past and leads the way up the river
                w_=np.clip((u-.16)/.62,0,1);w_=w_*w_*(3-2*w_);c0=(g(s+24)+g(s+30)+g(s+36))/3;an=.62+(math.pi+.02-.62)*w_;fd=g(s+48)-g(s+12);fd[2]=0;fd=fd/np.linalg.norm(fd);sd=np.array([-fd[1],fd[0],0]);bird=c0+[0,0,h-3+.6*math.sin(t*2.)]+sd*1.0*math.sin(t*1.2);rd=9.5+1.8*w_;cm=bird+fd*rd*math.cos(an)+sd*rd*math.sin(an)+[0,0,1.6+1.6*w_];k_=max(0,-math.cos(an))**4;lk=bird+fd*(-2*(1-k_)+24*k_)+[0,0,.6-6.5*k_];d=lk-cm;d/=np.linalg.norm(d);dr=fd
            if f.n=='aki':
                w_=np.clip((u-.10)/.8,0,1);w_=w_*w_*(3-2*w_);c0=g(s+30);an=-.5+1.25*w_;fd=(g(s+42)-g(s+18));fd=fd/np.linalg.norm(fd);sd=np.array([-fd[1],fd[0],0]);bird=c0+[0,0,c['h']-3+lf+.6*math.sin(t*2.)]+sd*1.2*math.sin(t*1.2);cm=bird+fd*9.5*math.cos(an)+sd*9.5*math.sin(an)+[0,0,2.2+1.2*w_];lk=bird+[0,0,.4]-fd*2;d=lk-cm;d/=np.linalg.norm(d);dr=fd
            if f.n=='natsu':
                # racing the tram: from behind, round its flank, to a face-on finish
                w_=np.clip((u-.12)/.76,0,1);w_=w_*w_*(3-2*w_);c0=(g(s+36)+g(s+42)+g(s+48))/3;fd=g(s+62)-g(s+22);fd[2]=0;fd=fd/np.linalg.norm(fd);sd=np.array([-fd[1],fd[0],0]);an=math.pi-.15-2.25*w_;tq=np.mean([f.rl()(f.tq(t)-1+q_)[0] for q_ in(-6,-3,0,3,6)],0);t2=np.mean([f.rl()(f.tq(t)+11+q_)[0]-f.rl()(f.tq(t)-13+q_)[0] for q_ in(-6,0,6)],0);fd=np.array([t2[0],t2[1],0]);fd/=np.linalg.norm(fd);sd=np.array([-fd[1],fd[0],0]);bird=tq+[0,0,11.5+.6*math.sin(t*2.1)]-sd*(4.+.8*math.sin(t*1.25));rd=14.;cm=bird+fd*rd*math.cos(an)-sd*rd*math.sin(an)*1.+[0,0,7.5-2.5*w_];lk=bird+fd*(6*(1-w_))+sd*2.2+[0,0,-2.6];d=lk-cm;d/=np.linalg.norm(d);dr=fd
            if f.n=='fuyu': bird=bird+side*(1.2+1.6*np.clip((u-.6)/.4,0,1))
        else:
            if f.n=='umi': u=(t/14 if t<10 else 10/14+4/14*(lambda x:1.5*x-.5*x**3)((t-10)/6))
            k=np.linspace(0,1,len(c['cam']));e=u if f.n=='umi' else u*u*(3-2*u);e=e if f.n!='umi' else e+(.05*math.sin(e*math.pi*2))*-1;cm=CubicSpline(k,np.array(c['cam'],float))(e);lk=CubicSpline(k if len(c['look'])==len(k) else np.linspace(0,1,len(c['look'])),np.array(c['look'],float))(e);d=lk-cm;d/=np.linalg.norm(d)
            if f.n=='eki':
                q=np.clip((u-.14)/.72,0,1);q=q*q*(3-2*q);cs=CubicSpline(np.linspace(0,1,5),np.array(c['bird'],float));bird=cs(q);dr=cs(min(1,q+.02),1);bank=0
            else:
                side=np.array([-d[1],d[0],0]);side/=np.linalg.norm(side);e1=np.clip((t-2.2)/1.4,0,1)*np.clip((8.5-t)/1.5,0,1);e2=np.clip((t-9.6)/1.6,0,1);e1,e2=[q*q*(3-2*q) for q in(e1,e2)];f.e2=e2;bird=cm+d*(12.5-4.*e2)+[0,0,-1.9+.5*math.sin(t*2.)-.2*e2]+side*(1.3*math.sin(t*1.1)*(1-e1)*(1-e2)+3.0*e1+2.15*e2);dr=d.copy();bank=-.3*math.cos(t*1.1)*(1-e2);rl_=np.clip((t-6.1)/1.15,0,1);f.roll=2*math.pi*rl_*rl_*(3-2*rl_);bird=bird+np.array([0,0,1.25])*(1-math.cos(f.roll))-side*1.25*math.sin(f.roll)
        if not hasattr(f,'top'):
            f.top=np.zeros(len(f.hc));np.maximum.at(f.top,f.hi,f.hv[:,2])
        nb=np.hypot(f.hc[:,0]-cm[0],f.hc[:,1]-cm[1])<f.hw*1.15+6
        if nb.any() and f.top[nb].max()+4>cm[2]: print('WARN near building',fr,f.top[nb].max(),cm[2],flush=True)
        f.cam.location=cm;f.cam.rotation_euler=Vector(lk-cm).to_track_quat('-Z','Y').to_euler();f.cam.data.dof.focus_distance=max(12.,np.linalg.norm(bird-cm) if f.n!='eki' else np.linalg.norm(lk-cm)*.8);f.cam.data.dof.aperture_fstop=.55 if f.n!='eki' else .16
        if f.dry: f.seen=(cm,bird);return
        # unfolding town
        dist=np.hypot(f.hc[:,0]-cm[0],f.hc[:,1]-cm[1])
        if f.n=='eki': a=np.clip((t*105-15-np.hypot(f.hc[:,0],f.hc[:,1])+f.hj*24)/70,0,1)
        else:
            sp=np.linalg.norm(np.diff(f.path[[0,-1]],axis=0));a=np.clip((330-dist+f.hj*110)/80,0,1) if f.n!='umi' else np.ones(len(dist))
        # houses start as a flat plan printed on the paper, then turn a little and spring up to height
        k=1-(1-a)**3*np.cos(a*math.pi*1.7);k=np.where(a<=0,.004,np.where(a>=1,1,np.maximum(k,.004)));tw=np.sin(np.clip(a*1.6,0,1)*math.pi)*(.5+f.hj*.8)*np.where((f.hw<16)&(f.hh<16),1,0);sq=1-.10*np.sin(np.clip(a*1.3,0,1)*math.pi)
        ca,sa=(np.cos(tw)*sq)[f.hi],(np.sin(tw)*sq)[f.hi];rel=f.hv[:,:2]-f.hc[f.hi];V=np.empty_like(f.hv);V[:,0]=f.hc[f.hi,0]+rel[:,0]*ca-rel[:,1]*sa;V[:,1]=f.hc[f.hi,1]+rel[:,0]*sa+rel[:,1]*ca;zz=f.hv[:,2]-f.hz[f.hi];V[:,2]=f.hz[f.hi]+np.where(zz>0,zz*k[f.hi]+.25*(k[f.hi]<.05),zz)
        if f.hid is not None: V[f.hid[f.hi],2]=-60
        f.ho.data.vertices.foreach_set('co',V.astype('f4').ravel());f.ho.data.update()
        for o,x,y,sc,ph in f.tr:
            dd=math.hypot(x-cm[0],y-cm[1])
            if f.n=='umi': g_=1
            else: q=np.clip(((t*105-20-math.hypot(x,y))/50 if f.n=='eki' else (300-dd+30*math.sin(ph*5))/70),0,1);g_=1-(1-q)**3*math.cos(q*math.pi*1.7) if q>0 else 0
            o.hide_render=g_<=0 or (dd>1500 and f.n!='umi');o.scale=(sc*(.6+.4*g_),sc*(.6+.4*g_),sc*max(g_,.01));o.rotation_euler[0]=.022*math.sin(t*1.7+ph);o.rotation_euler[1]=.018*math.sin(t*1.3+ph*2)
        for k_,(o,s_) in f.lm.items():
            if f.n=='eki': q=np.clip((t-.25)/1.1,0,1)
            elif f.n=='fuyu': q=np.clip((t-2.2)/1.3,0,1)
            else: q=1.
            g_=1-(1-q)**3*math.cos(q*math.pi*1.7) if q<1 else 1;o.scale=(s_*(.8+.2*min(g_,1)),s_*(.8+.2*min(g_,1)),max(.004,s_*g_))
        for q in('wr','wm'):
            if hasattr(f,q): getattr(f,q).node_tree.nodes['time'].outputs[0].default_value=t+3
        # bird: +x right wing; model faces -y
        f.root.location=bird;yaw=math.atan2(dr[1],dr[0])+math.pi/2;pit=.32 if f.n!='eki' else .1+.25*np.clip((u-.14)*5,0,1);f.root.rotation_mode='XYZ';f.root.rotation_euler=(pit,bank*.6,yaw)
        if f.n=='fuyu': w_=np.clip((t-2.0)/.7,0,1)*np.clip((4.3-t)/.7,0,1);w_=w_*w_*(3-2*w_);f.root.rotation_euler=(pit*(1-.7*w_),bank*.6,yaw+2.55*w_)  # looks back at us
        if f.n=='eki':
            w_=np.clip((u-.80)/.10,0,1);w_=w_*w_*(3-2*w_);tc=math.atan2(cm[1]-bird[1],cm[0]-bird[0])+math.pi/2;dy=(tc-yaw+math.pi)%(2*math.pi)-math.pi;f.root.rotation_euler=(pit*(1-w_),0,yaw+dy*w_)
            f.root.hide_render=False
        if f.n=='umi':
            w_=np.clip((t-10.4)/1.1,0,1);w_=w_*w_*(3-2*w_);f.root.rotation_euler=(pit*(1-w_*.8),bank*.6+f.roll,yaw+(math.pi-.32)*w_)
        amp=(1 if f.n!='eki' or u>.14 else .0);ph=t*2*math.pi*(1.9 if f.n!='eki' else 2.4);gl=.45+.55*(.5+.5*math.sin(t*.9+1)) ;fl=math.sin(ph)*amp*gl
        f.bird['wingR'][0].rotation_euler=(0,-(fl*.62+.10),0);f.bird['wingL'][0].rotation_euler=(0,(fl*.62+.10),0)
        if amp==0: f.bird['wingR'][0].rotation_euler=(0,1.1,0);f.bird['wingL'][0].rotation_euler=(0,-1.1,0)
        f.bird['tail'][0].rotation_euler=(-.42-.1*math.sin(ph*.5),0,0)
        for i,o in enumerate(f.tram):
            L=f.rl();q=(60+t*15-i*17) if f.n=='eki' else f.tq(t)-i*17;p,ta=L(q);o.location=(p[0],p[1],(p[2] if len(p)>2 else r.H(p[0],p[1])[0])+.45);o.rotation_euler[2]=math.atan2(ta[1],ta[0])+math.pi/2
        for o,cx,cy,an in getattr(f,'bus',[]): an=an+t*.24*(1 if cx<0 else -1);o.location.x=cx+22.5*math.cos(an);o.location.y=cy+18.5*math.sin(an);o.rotation_euler[2]=math.atan2(18.5*math.cos(an),-22.5*math.sin(an))+math.pi/2*(1 if cx<0 else -1)
        for i,o in enumerate(f.boats): o.location.z=.2+.3*math.sin(t*1.3+i);o.rotation_euler[0]=.05*math.sin(t*1.1+i*2);o.rotation_euler[1]=.07*math.sin(t*.9+i)
        if f.n=='umi':
            END=(-1195,-4698);vv=np.array([(-745 if t<10.4 else END[0])-cm[0],(-3830 if t<10.4 else END[1])-cm[1]]);vv/=np.linalg.norm(vv);ux,uy=vv[1],-vv[0]
            for i,(hd,nk) in enumerate(f.dg):
                DX,DY=(-745,-3830) if t<10.4 else END;q=np.clip((t-3.7-.16*i)/1.15,0,1)*np.clip((9.3-t-.1*i)/1.1,0,1) if t<10.4 else np.clip((t-11.1-.16*i)/1.0,0,1);q=q*q*(3-2*q);kd=1.15 if t<10.4 else 2.2;x0,y0=DX+(i-2)*37*kd*ux,DY+(i-2)*37*kd*uy;zt=-56*kd+q*(56+50-abs(i-2)*12)*kd+1.2*math.sin(t*1.6+i);fc=math.atan2(cm[1]-y0,cm[0]-x0)+math.pi/2;hd.location=(x0+4*math.sin(t*.8+i),y0,zt);hd.scale=(29*kd,)*3;hd.rotation_euler=(.12*math.sin(t*1.5+i),.1*math.sin(t+i),fc)
                e0=i-2;a0=np.array([hd.location.x,hd.location.y,zt+3]);bk=np.array([math.cos(fc+math.pi/2),math.sin(fc+math.pi/2)]);sd=np.array([-bk[1],bk[0]]);sd=sd*(1 if sd[0]>0 else -1);b0=np.array([DX+e0*24*kd*ux,DY+e0*24*kd*uy,-24.]);b0[:2]+=bk*16;up=max(10,a0[2]-b0[2]);c0=a0.copy();c0[:2]+=bk*30-sd*e0*3;c0[2]-=up*.10;c4=b0.copy();c4[2]+=up*.52;c4[:2]+=sd*(e0*13+(14 if e0==0 else 0)+6*math.sin(t*.9+i*1.3))-bk*14
                s_=np.linspace(0,1,30)[:,None];Pn=a0*(1-s_)**3+3*s_*(1-s_)**2*c0+3*s_**2*(1-s_)*c4+s_**3*b0
                NR=16;m=tube(Pn,np.linspace(6.2,12.5,30)*kd,'#1f9d94',NR);ce=m.v[m.f].mean(1);ax_=Pn[np.argmin(((ce[:,None]-Pn[None])**2).sum(2),1)];dv=ce-ax_;dv/=np.linalg.norm(dv,axis=1)[:,None]+1e-9;fr_=-(dv[:,:2]@bk);ring=np.argmin(((ce[:,None]-Pn[None])**2).sum(2),1);m.c[ring%3==0]=hx('#157a80');bl=fr_>.80;m.c[bl]=hx('#ffeab8');m.c[bl&(ring%2==0)]=hx('#f3d596')
                me=mesh('x',m,f.sm,False);old=nk.data;nk.data=me;bpy.data.meshes.remove(old)
                for j,o in enumerate(f.dr[i]): z_=(t*.4+j/2+i*.21)%1;o.location=(*(b0*.62+c4*.38)[:2],.5+.05*j);kk=(12+z_*20)*q;o.scale=(kk,kk,1);o.hide_render=bool(q<.25 or z_>.92)
        if f.bt is not None:
            b=np.array([70,70,34.]);p=f.bp+np.array([t*2.2,t*.8,-t*(2.6 if f.n!='fuyu' else 1.9)])+np.c_[np.sin(t*.8+f.ba[:,0])*1.2,np.cos(t*.7+f.ba[:,1])*1.2,0*f.ba[:,0]];ct=cm+d*42;p=(p-ct+b)%(2*b)-b+ct
            a=f.ba+t*np.array([1.4,1.1,.7]) if f.n!='fuyu' else f.ba;u1=np.c_[np.cos(a[:,0])*np.cos(a[:,2]),np.sin(a[:,2])*np.cos(a[:,0]),np.sin(a[:,0])];u2=np.c_[-np.sin(a[:,2]),np.cos(a[:,2]),0*a[:,0]];V=[]
            for i in range(6): th=i*math.pi/3;rr=1. if f.n!='haru' else (1.25 if i==0 else .85);V.append(p+(u1*math.cos(th)*rr+u2*math.sin(th)*.75)*f.bs[:,None])
            bad=np.linalg.norm(p-cm,axis=1)<9;V=np.stack(V,1);V[bad]=p[bad][:,None];f.bt.data.vertices.foreach_set('co',V.astype('f4').ravel());f.bt.data.update()
    def tq(f,t): c=f.c;return c['a']+(c['b']-c['a'])*t/c['T']+50
    def clear_view(f):
        """drop the few houses that would block the lens or stand between it and the tram / bird"""
        f.dry=True;f.gone=set();h=np.zeros(len(f.hc),bool)
        for fr in range(0,int(f.c['T']*FPS),4):
            f.frame(fr);cm,bd=f.seen;rad=f.hw*.55;tg=[bd]
            if f.n=='natsu':
                for q in(-13,-4,4,11): p=f.rl()(f.tq(fr/FPS)+q)[0];tg.append(np.r_[p[:2],p[2]+2.5])
            dc=np.hypot(*(f.hc-cm[:2]).T);h|=(dc<rad+8)&(f.top>cm[2]-13)
            for a in tg:
                v=a-cm;l2=(v[:2]**2).sum();k=np.clip(((f.hc-cm[:2])@v[:2])/l2,0,1);d2=np.hypot(*(cm[:2]+k[:,None]*v[:2]-f.hc).T);h|=(d2<rad+.8)&(k>.02)&(f.top>cm[2]+k*v[2]-.6)&(np.hypot(*(f.hc-a[:2]).T)>rad)
                if a is bd: continue
                for o,x,y,sc,ph in f.tr:
                    if (x,y) in f.gone: continue
                    w2=np.array([x,y])-cm[:2];k=float(np.clip(w2@v[:2]/l2,0,1));dd=np.hypot(*(k*v[:2]-w2))
                    if dd<3.2*sc*.5+1.5 and k>.02 and np.hypot(x-a[0],y-a[1])>1 and o.location.z+sc*2.6>cm[2]+k*v[2]: f.gone.add((x,y))
        for o,x,y,sc,ph in f.tr: o.hide_viewport=False
        f.tr=[q for q in f.tr if (q[1],q[2]) not in f.gone or (setattr(q[0],'hide_render',True))]
        f.dry=False;f.hid=h;print('cleared trees',len(f.gone));print('cleared houses',h.sum(),flush=True)
    def rl(f):
        if hasattr(f,'_rl'): return f._rl
        if f.n=='natsu':  # the surveyed rails, exported together with the game stage (includes the bridge deck)
            import json;j=json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'../enoshima/data/s2.json')));q=np.array(j['rail']);cx,cy=j['center'];P=np.c_[q[:,0]+cx,cy-q[:,2],q[:,1]];L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P[:,:2],axis=0),axis=1))];k=L[-1]/f.route[0][-1];g=lambda a:np.array([np.interp(a*k,L,P[:,i]) for i in range(3)]);f._rl=lambda a:(g(a),(g(a+2)-g(a-2))[:2]);return f._rl
        P=R.line(f.r.w,'rail',['江ノ島電鉄','Enoden'],(17,-107),(-265,-1550)) if f.n=='eki' else f.route[1]
        if f.n=='eki':P=P[::-1]
        L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]
        if f.n=='eki': off=L[-1]-330
        else: off=0
        g=lambda q:(np.array([np.interp(off+q,L,P[:,0]),np.interp(off+q,L,P[:,1])]));f._rl=lambda q:(g(q),g(q+2)-g(q-2));return f._rl
from scipy import ndimage as _nd
nd_g=lambda a,s:_nd.gaussian_filter1d(a,s,mode='nearest');nd_g2=lambda a,s:_nd.gaussian_filter(a,s);nd_edt=lambda m:_nd.distance_transform_edt(m)
if __name__=='__main__':
    n,f0,f1,st,w,h,spp,out=sys.argv[1:];t=time.time();os.makedirs(out,exist_ok=True);F=Film(n,int(w),int(h),int(spp));N=int(SH[n]['T']*FPS);print(n,'build',round(time.time()-t,1),'frames',N,flush=True)
    for i in range(int(f0),min(int(f1),N),int(st)):
        p=f'{out}/{n}_{i:04d}.png'
        if os.path.exists(p): continue
        t=time.time();F.frame(i);F.s.render.filepath=p;F.s.cycles.seed=i;bpy.ops.render.render(write_still=True);print(n,i,round(time.time()-t,1),flush=True)
