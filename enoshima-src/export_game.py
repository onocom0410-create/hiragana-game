"""world -> compact binaries for the browser game (three.js space: X=east, Y=up, Z=-north)"""
import base64, numpy as np, json, math, os, sys, shapely, shapely.ops
from concurrent.futures import ProcessPoolExecutor
from PIL import Image
import world as Wd, region as R, assets as A
from kit import hx,M
OUT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','enoshima','data');os.makedirs(OUT,exist_ok=True)
class Bin:
    def __init__(s): s.b=bytearray();s.ix={}
    def put(s,a): 
        while len(s.b)%4: s.b+=b'\0'
        o=len(s.b);s.b+=a.tobytes();return o
    def geo(s,name,p,c,n=None,uv=None,extra=None):
        """indexed geometry, int16 positions"""
        lo,hi=p.min(0),p.max(0);mid=(lo+hi)/2;sc=max((hi-lo).max()/2,1e-3)/32000
        q=np.zeros((len(p),4),'i2');q[:,:3]=np.round((p-mid)/sc);cols=[q.view('u1').reshape(len(p),8)]
        C=np.full((len(p),4),255,'u1');C[:,:3]=np.clip(c,0,1)*255;cols.append(C)
        if n is not None: N=np.zeros((len(p),4),'i1');N[:,:3]=np.round(n*127);cols.append(N.view('u1').reshape(-1,4))
        a=np.concatenate(cols,1);u,ix,inv=np.unique(a,axis=0,return_index=True,return_inverse=True);inv=inv.ravel()
        # keep first-seen order for vertex cache friendliness
        r=np.argsort(ix);rk=np.empty_like(r);rk[r]=np.arange(len(r));u=u[r];inv=rk[inv]
        e=dict(n=len(u),i=len(inv),sc=float(sc),mid=[float(x) for x in mid],p=s.put(np.ascontiguousarray(u[:,:8])),c=s.put(np.ascontiguousarray(u[:,8:12])))
        if n is not None: e['nr']=s.put(np.ascontiguousarray(u[:,12:16]))
        e['w']=2 if len(u)<65536 else 4;e['ix']=s.put(inv.astype('u2' if e['w']==2 else 'u4'));s.ix[name]=e;return e
    def save(s,f,meta={}): open(f'{OUT}/{f}.b64.txt','w').write(base64.b64encode(bytes(s.b)).decode());json.dump(dict(geo=s.ix,**meta),open(f'{OUT}/{f}.json','w'),separators=(',',':'));print(f,len(s.b)//1024,'KB')
def yup(v): return np.c_[v[:,0],v[:,2],-v[:,1]]
def cast():
    b=Bin()
    def m(name,q): p,n,c=q.soup();b.geo(name,yup(p),c,yup(n))
    for k,(q,piv) in A.hero().items(): m('hero_'+k,q);b.ix['hero_'+k]['piv']=[piv[0],piv[2],-piv[1]]
    for k,f in dict(sakura=A.sakura,kurage=A.kurage,kuri=A.kuri,yuki=A.yuki,dragon=A.dragon_head).items():
        q,(a,h)=f();m(k,q);m(k+'_a',a);m(k+'_h',h)
    m('otedama',A.otedama());m('sunflower',A.sunflower());m('boat',A.boat());m('boat2',A.boat('#ffd34e'))
    for k,f in A.TREES.items():
        for i in range(2): m(f't_{k}{i}',f(i+1,.9));m(f'f_{k}{i}',f(i+1,.11))
    m('bush0',A.bush(['#57a844','#3f8f3a','#6fbb4b'],1));m('train',A.train());m('torii',A.torii());m('candle',A.candle());m('gate',A.gate());m('hall',A.hall(snow=True));m('shrine',A.hall(20,16,5.5,'#4d8f86','#c8402e'));m('station',A.station());m('bigstation',A.bigstation())
    b.save('cast')
def paths(w):
    L=lambda p,a,b:(lambda q:np.array([q.interpolate(t).coords[0] for t in np.arange(a,min(b,q.length),6)]))(shapely.LineString(p))
    p1=L(R.line(w,'riv',['柏尾川'],(700,-330),(2000,-560)),180,1130)
    p2=L(R.line(w,'rail',['江ノ島電鉄','Enoden'],(-265,-1550),(6,-3001)),0,1000)
    p3=L(R.line(w,'riv',['引地川'],(-1600,0),(-2200,-1300)),120,1090)
    p4=R.smooth([(20,60),(-10,250),(-60,480),(-40,640),(40,800),(110,930),(138,1040)],6,8)
    p5=R.smooth([(-120,-3060),(-230,-3240),(-330,-3420),(-430,-3640),(-510,-3830),(-560,-3930),(-600,-4040),(-625,-4110)],6,8)
    return [p1,p2,p3,p4,p5]
MARK=[[],[],[],[('hall',141,1124,180,1.15)],[('candle',-773,-4287,0,1.35),('gate',-631,-4194,20,1.5),('torii',-585,-3985,20,1.6),('shrine',-690,-4215,30,1.),('station',-354,-3190,60,1.)]]
def stage(i):
    w=Wd.get();P=paths(w)[i];se=[0,1,2,3,1][i];pad=290 if i<4 else 420
    lo,hi=P.min(0)-pad,P.max(0)+pad
    if i==4: lo=np.array([-1500,-4750]);hi=np.array([350,-2850])
    sz=(hi-lo).max();r=R.Region(w,(*lo,*hi),se,tres=.5 if sz<1700 else .625,seed=i+1);r.tidal=i==4;b=Bin();cx,cy=(lo+hi)/2
    loc=lambda v:np.c_[v[:,0]-cx,v[:,1]-cy,v[:,2]]
    ln=shapely.LineString(P)
    im=r.texture();img=Image.fromarray((np.clip(im,0,1)[::-1]*255).astype('u1'));k=3072/max(img.size);img=img.resize((int(img.width*k),int(img.height*k)),Image.LANCZOS);img.save(f'{OUT}/s{i+1}.jpg',quality=80,optimize=True)
    v,f,uv=r.ground(6.);b.geo('ground',yup(loc(v))[f].reshape(-1,3),np.ones((f.size,3)))
    q,ff=r.river(8.)
    if len(ff) and i!=4:b.geo('river',yup(loc(q))[ff].reshape(-1,3),np.ones((ff.size,3)))
    br=r.bridges()
    if len(br.f): p_,n_,c_=br.soup();b.geo('bridge',yup(loc(p_)),c_)
    tk=r.tracks(P)
    if len(tk.f): p_,n_,c_=tk.soup();b.geo('track',yup(loc(p_)),c_)
    # shore distance (8 bit) for river + sea foam
    from scipy import ndimage as nd
    wat=np.maximum(r.riv,r.sea)>.5;d=nd.distance_transform_edt(wat)*r.tres;d[~wat]=-np.minimum(nd.distance_transform_edt(~wat)[~wat]*r.tres,20)
    op=np.clip(nd.gaussian_filter(r.sea[::4,::4],60/(4*r.tres))*2.6-1.1,0,1).repeat(4,0).repeat(4,1)[:r.ny,:r.nx];enc=np.zeros((r.ny,r.nx,3),'u1');enc[...,0]=np.clip((d+20)/100*255,0,255);enc[...,1]=op*255;Image.fromarray(enc[::-1]).resize((int(r.nx*r.tres/2),int(r.ny*r.tres/2)),Image.BILINEAR).save(f'{OUT}/s{i+1}_shore.png',optimize=True)
    skip=lambda x,y:any(math.hypot(x-a,y-c)<(26 if n=='hall' else 24 if n=='station' else 17)*s for n,a,c,_,s in MARK[i])
    # nothing may stand in the flight path, in front of the answer cards, or on the railway
    pz=nd.gaussian_filter1d(r.H(P[:,0],P[:,1],True),6);fly=[17.5,17.5,17.5,19,17][i];cum=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]
    raw=shapely.unary_union([g for g,n in r.rails if '江ノ島電鉄' in n or 'Enoden' in n]) if i==1 else None
    ban=set()
    for bb in r.B:
        if len(bb['q'])<3: continue
        q=shapely.Polygon(bb['q']);d_=ln.distance(q)
        if d_>32 and not(raw is not None and raw.distance(q)<5): continue
        top=float(r.H(*bb['c'])[0])+bb['h']*R.BH+2.5;lim=float(np.interp(ln.project(q.centroid),cum,pz))+fly
        if (d_<17 and top>lim-6) or (d_<32 and top>lim+(d_-17)*.5) or (raw is not None and raw.distance(q)<5): ban.add(tuple(bb['c']))
    print('cleared',len(ban));sk0=skip;skip=lambda x,y:sk0(x,y) or (x,y) in ban
    h,idx,keep=r.houses(lambda x,y:ln.distance(shapely.Point(x,y))<110,skip,290 if i<4 else 380,P)
    zb=r.H([k['c'][0] for k in keep],[k['c'][1] for k in keep]);cent=np.array([k['c'] for k in keep]);hv=h.v
    shade=np.clip(.74+.26*(hv[:,2]-zb[idx])/3.5,.74,1)
    fi=idx[h.f[:,0]];t=np.array([ln.project(shapely.Point(*c)) for c in cent]);side=np.array([1 if (lambda a,bb:(bb.x-a.x)*(c[1]-a.y)-(bb.y-a.y)*(c[0]-a.x)>0)(ln.interpolate(tt),ln.interpolate(tt+5)) else 0 for c,tt in zip(cent,t)]);ch=(t//130).astype(int)*2+side
    for g in np.unique(ch):
        sel=ch[fi]==g;vv=yup(loc(hv))[h.f[sel]].reshape(-1,3);cc=np.repeat(h.c[sel],3,0)*shade[h.f[sel]].reshape(-1,1);b.geo(f'h{g}',vv,cc)
    T=[x for x in r.trees(wood=.0045,street=.0011) if ln.distance(shapely.Point(x[1],x[2]))<300]
    dist=np.array([ln.distance(shapely.Point(x[1],x[2])) for x in T]);pr=np.where(dist<18,2,1)*np.exp(-dist/170)*np.random.default_rng(1).random(len(T))**.35;o=np.argsort(-pr)[:1150]
    kinds=sorted({x[0] for x in T});TT=[[kinds.index(T[j][0]),round(T[j][1]-cx,1),round(T[j][3],1),round(cy-T[j][2],1),round(T[j][4],1),round(T[j][5],1),int(dist[j]<42)] for j in o]
    z=nd.gaussian_filter1d(r.H(P[:,0],P[:,1],True),6)
    mk=[dict(k=n,p=[a-cx,float(r.H(a,c)[0]),cy-c],r=ro,s=s) for n,a,c,ro,s in MARK[i]]
    rl=None
    if raw is not None:  # the tram follows the surveyed rails themselves
        import networkx as nx;G=nx.Graph()
        for g,n in r.rails:
            if '江ノ島電鉄' in n or 'Enoden' in n:
                for h_ in(g.geoms if hasattr(g,'geoms') else[g]):
                    c=[tuple(np.round(v[:2],1)) for v in np.array(h_.segmentize(3.).coords)]
                    for u_,v_ in zip(c,c[1:]):
                        if u_!=v_:G.add_edge(u_,v_,weight=math.dist(u_,v_)*(1+.02*ln.distance(shapely.Point(*u_))))
        N=np.array(G.nodes);dg=[G.degree(tuple(v)) for v in N]
        for a_ in np.nonzero(np.array(dg)==1)[0]:  # close gaps only at loose ends, never hop between parallel tracks
            e_=np.linalg.norm(N-N[a_],axis=1);k_=np.argsort(e_)[1:8]
            for z_ in k_:
                if e_[z_]<6: G.add_edge(tuple(N[a_]),tuple(N[z_]),weight=1+4*e_[z_])
        comp=max(nx.connected_components(G),key=len);print('rail net',len(N),'main part',len(comp));Nc=np.array([v for v in comp]);ne=lambda q_:tuple(Nc[np.argmin(np.linalg.norm(Nc-q_,axis=1))])
        q=np.array(nx.shortest_path(G,ne(P[0]),ne(P[-1]),weight='weight'));lq=shapely.LineString(q);q=np.array([lq.interpolate(t).coords[0] for t in np.arange(0,lq.length,3.)]);Pf=np.array([ln.interpolate(ln.project(shapely.Point(*a))).coords[0] for a in q])
        q=nd.gaussian_filter1d(q,1.5,axis=0);hz=r.H(q[:,0],q[:,1])
        if len(br.f):  # ride the deck where the line crosses water (parapets stand .95 above it)
            from scipy.spatial import cKDTree
            for j,nb in enumerate(cKDTree(br.v[:,:2]).query_ball_point(q,5.)):
                if nb and br.v[nb,2].max()-.95>hz[j]+.6: hz[j]=br.v[nb,2].max()-.95
            hz=nd.gaussian_filter1d(nd.maximum_filter1d(hz,3),1.2)
        print('rail offset max',np.abs(np.linalg.norm(q-Pf,axis=1)).max());rl=[[round(float(x-cx),2),round(float(z_),2),round(float(cy-y),2)] for (x,y),z_ in zip(q,hz)]
    b.save(f's{i+1}',dict(path=[[round(float(x-cx),2),round(float(q),2),round(float(cy-y),2)] for (x,y),q in zip(P,z)],trees=TT,kinds=kinds,size=[float(hi[0]-lo[0]),float(hi[1]-lo[1])],center=[float(cx),float(cy)],marks=mk,rail=rl))
    return i,len(h.f),len(T),[int(x) for x in(*lo,*hi)]
def far():
    w=Wd.get();b=Bin();st=75.;xs=np.arange(Wd.X0,Wd.X1+1,st);ys=np.arange(Wd.Y0,Wd.Y1+1,st);X,Y=np.meshgrid(xs,ys);from scipy import ndimage as nd
    i,j=Wd.ij(X,Y);h=nd.gaussian_filter(w['h'],5)[i,j]*R.ZX;s=Wd.season(X,Y);wd=nd.gaussian_filter(w['wood'].astype('f4'),6)[i,j][...,None];bd=nd.gaussian_filter(np.zeros(1),1)
    c=(s@R.GROUND)*(1-wd)+(s@R.WOOD)*wd*.94;sea=w['sea'][i,j]>0;h=np.where(sea,-9,h-3.);nx=len(xs);ny=len(ys)
    q=(np.arange(ny-1)[:,None]*nx+np.arange(nx-1)).ravel();f=np.r_[np.c_[q,q+1,q+nx+1],np.c_[q,q+nx+1,q+nx]];v=yup(np.c_[X.ravel(),Y.ravel(),h.ravel()]);c=c.reshape(-1,3);b.geo('far',v[f].reshape(-1,3),c[f].reshape(-1,3))
    # distant blocks: bigger buildings only
    B=[x for x in w['B'] if x['a']>420];bx=M()
    P=[]
    for x in B:
        a=x['rc'];zz=Wd.hat(w,*x['c'])[0]*R.ZX;hh=zz+x['h']*R.BH;v8=np.r_[np.c_[a,np.full(4,zz-3)],np.c_[a,np.full(4,hh)]];P.append((v8,Wd.season(*x['c'])@np.array([hx('#ecdcd6'),hx('#e9ebe2'),hx('#dcc3a5'),hx('#f4f8fc')])))
    fb=np.array([[4,5,6],[4,6,7]]+[t for i in range(4) for t in([i,(i+1)%4,(i+1)%4+4],[i,(i+1)%4+4,i+4])])
    ccw=lambda a:(a[1,0]-a[0,0])*(a[2,1]-a[1,1])-(a[1,1]-a[0,1])*(a[2,0]-a[1,0])>0
    V=np.concatenate([(v8 if ccw(v8) else np.r_[v8[3::-1],v8[:3:-1]]) for v8,_ in P]);F=np.concatenate([fb+8*i for i in range(len(P))]);C=np.repeat(np.array([c*np.ones(3) for _,c in P]),30,0)
    sh=np.tile(np.r_[np.ones(6),np.full(24,.86)],len(P))[:,None];b.geo('blocks',yup(V)[F].reshape(-1,3),C[:]*sh)
    b.save('far')
    s=Wd.season(*np.meshgrid(Wd.X0+(np.arange(Wd.W)+.5)*4,Wd.Y0+(np.arange(Wd.Hh)+.5)*4))
def mapimg():
    w=Wd.get();r=R.Region(w,(-2700,-4900,2100,1660),None,tres=3.2);im=r.texture();gy,gx=np.gradient(r.hh);im=im*np.clip(1+(gx-gy)*.09,.72,1.25)[...,None]
    water=np.maximum(r.riv,r.sea)[...,None];from scipy import ndimage as nd
    d=nd.distance_transform_edt(r.sea>.5)*r.tres;sea=hx('#3aa6c4')*(1-np.clip(d/900,0,1))[...,None]+hx('#1f6f9f')*np.clip(d/900,0,1)[...,None];sea=np.where((np.abs(np.sin(d/42))<.10)[...,None]&(d<420)[...,None],sea*.75+.25,sea);im=im*(1-water)+np.where(r.sea[...,None]>.3,sea,hx('#4fb0c8'))*water
    b=r.draw([shapely.Polygon(q['q']) for q in r.B if len(q['q'])>2]);s=r.S(r.X,r.Y);im=im*(1-b[...,None]*.75)+(s@np.array([hx('#c9708a'),hx('#d9674f'),hx('#8c4a32'),hx('#a9bccd')]))*b[...,None]*.75
    im[r.rail>.4]=hx('#5a4a44');Image.fromarray((np.clip(im,0,1)[::-1]*255).astype('u1')).resize((1200,1640),Image.LANCZOS).save(f'{OUT}/map.jpg',quality=86)
if __name__=='__main__':
    a=sys.argv[1:] or ['cast','far','map','0','1','2','3','4']
    with ProcessPoolExecutor(4) as e:
        for f in [e.submit(cast) if k=='cast' else e.submit(far) if k=='far' else e.submit(mapimg) if k=='map' else e.submit(stage,int(k)) for k in a]: print(f.result())
