"""Turn the real map around a route into paper-craft geometry (ground, water, houses, trees)."""
import numpy as np, math, shapely
from shapely import ops
from PIL import Image,ImageDraw,ImageFilter
from scipy import ndimage as nd
import world as Wd
cr2=lambda a,b:a[0]*b[1]-a[1]*b[0]
from kit import hx,M
ZX=1.35      # relief exaggeration
BH=1.25      # building height exaggeration
SEAS=['haru','natsu','aki','fuyu']
GROUND=np.array([hx('#cfe3a1'),hx('#a8d67c'),hx('#e3c98d'),hx('#f3f7fc')])
PARK=np.array([hx('#a9d27c'),hx('#7cc25c'),hx('#d9a556'),hx('#e6eef6')])
WOOD=np.array([hx('#8fbf6e'),hx('#5da04b'),hx('#c67f3c'),hx('#d5e1ec')])
ROOFS=[['#d98a8f','#8d7f9e','#c96f5f','#7e93ab','#e8b7a4','#a56f62','#f0d9c8'],
       ['#2f80a8','#e06a4f','#4aa3a0','#f2f2ec','#c65b4a','#5d86b8','#f0b75a'],
       ['#8c4a32','#b5693a','#6b5548','#a63f2c','#c98f4f','#7a6a5c','#d9b27a'],
       ['#ffffff','#f3f8fd','#f9fcff','#eaf2fa','#ffffff','#f6faff','#fdfeff']]
WALLS=['#fbf3e4','#f4e6d0','#ffffff','#e9dcc8','#f6e2d3','#e7ebe6','#f3d9c0','#dfe8ec']
def line(w,kind,name,a,b,step=6.):
    """follow real lines (rail/river) from a to b"""
    if kind=='rail': L=[g for g,n in w['raill'] if n in name]
    else: L=[g for g,n in w['rivl'] if n in name]
    L=[q for g in L for q in (g.geoms if hasattr(g,'geoms') else [g])]
    import networkx as nx
    G=nx.Graph();
    for g in L:
        c=[tuple(np.round(p,0)) for p in np.array(g.segmentize(12).coords)[:,:2]]
        for p,q in zip(c,c[1:]):
            if p!=q:G.add_edge(p,q,weight=math.dist(p,q))
    N=np.array(G.nodes)
    # stitch small gaps between ways
    from scipy.spatial import cKDTree
    for i,j in cKDTree(N).query_pairs(14.): G.add_edge(tuple(N[i]),tuple(N[j]),weight=2+math.dist(N[i],N[j])*1.5)
    na,nb=[tuple(N[np.argmin(((N-p)**2).sum(1))]) for p in(a,b)]
    P=shapely.LineString(nx.shortest_path(G,na,nb,weight='weight'));return smooth(P,step)
def smooth(P,step=6.,s=9):
    if not hasattr(P,'length'):P=shapely.LineString(P)
    n=max(8,int(P.length/step));q=np.array([P.interpolate(t,normalized=True).coords[0][:2] for t in np.linspace(0,1,n)])
    return np.c_[nd.gaussian_filter1d(q[:,0],s,mode='nearest'),nd.gaussian_filter1d(q[:,1],s,mode='nearest')]
class Region:
    def __init__(r,w,box,season=None,tres=1.,seed=1):
        r.w=w;r.x0,r.y0,r.x1,r.y1=map(float,box);r.season=season;r.rng=np.random.default_rng(seed);r.tres=tres
        r.nx=int((r.x1-r.x0)/tres);r.ny=int((r.y1-r.y0)/tres);r.box=shapely.box(*box);r.masks()
    def S(r,x,y):
        if r.season is not None: s=np.zeros(np.shape(x)+(4,));s[...,r.season]=1;return s
        return Wd.season(np.asarray(x,float),np.asarray(y,float))
    def draw(r,shapes,ss=1):
        im=Image.new('L',(r.nx*ss,r.ny*ss));d=ImageDraw.Draw(im);k=ss/r.tres
        for g in shapes:
            for q in (g.geoms if hasattr(g,'geoms') else [g]):
                if q.geom_type!='Polygon' or q.is_empty: continue
                d.polygon([((x-r.x0)*k,(y-r.y0)*k) for x,y,*_ in q.exterior.coords],fill=255)
                for h in q.interiors: d.polygon([((x-r.x0)*k,(y-r.y0)*k) for x,y,*_ in h.coords],fill=0)
        if ss>1: im=im.resize((r.nx,r.ny),Image.BOX)
        return np.asarray(im,'f4')/255
    def up(r,a,order=1):
        ys=(r.y0+(np.arange(r.ny)+.5)*r.tres-Wd.Y0)/Wd.RES-.5;xs=(r.x0+(np.arange(r.nx)+.5)*r.tres-Wd.X0)/Wd.RES-.5
        return nd.map_coordinates(a.astype('f4'),np.meshgrid(ys,xs,indexing='ij'),order=order,mode='nearest')
    def masks(r):
        w=r.w;clip=lambda L:[g for g in L if g.intersects(r.box)]
        r.roads=[(g,k,n) for g,k,n in w['roads'] if g.intersects(r.box)]
        r.rails=[(g,n) for g,n in w['raill'] if g.intersects(r.box)]
        r.sea=np.clip(nd.gaussian_filter(r.up(w['sea']),1.6)*3-1,0,1);r.riv=np.clip(nd.gaussian_filter(r.up(w['riv']),1.5)*2.4-.6,0,1)
        if r.sea.max()>.5:  # slivers of land left in the water are survey noise at this scale
            land=np.maximum(r.riv,r.sea)<.6;e=nd.distance_transform_edt(land)*r.tres>11;thin=land&(nd.distance_transform_edt(~e)*r.tres>13);r.sea=np.maximum(r.sea,nd.gaussian_filter(nd.maximum_filter(thin.astype('f4'),5),1.))
        r.road=r.draw([g.buffer(k/2+.6,cap_style=2) for g,k,n in r.roads],2)
        r.rail=r.draw([g.buffer(2.4,cap_style=2) for g,n in r.rails],2)
        r.B=[b for b in w['B'] if r.x0+8<b['c'][0]<r.x1-8 and r.y0+8<b['c'][1]<r.y1-8]
        r.bm=r.draw([shapely.Polygon(b['q']) for b in r.B if len(b['q'])>2])
        r.wood=r.up(w['wood']);r.park=r.up(w['park']);r.sand=np.maximum(r.up(w['sand']),0)
        X=r.x0+(np.arange(r.nx)+.5)*r.tres;Y=r.y0+(np.arange(r.ny)+.5)*r.tres;r.X,r.Y=np.meshgrid(X,Y)
        ds=r.up(w['dsea']);h=r.up(w['h'])
        r.sand=np.maximum(r.sand,((ds<70)&(ds>0)&(h<4.5)&(r.Y>-3560)&(r.Y<-2300)).astype('f4')*np.clip((70-ds)/14,0,1)*(1-r.road))
        r.hh=h
        d=nd.distance_transform_edt(np.maximum(r.riv,r.sea)<.5)*r.tres;r.dw=d;r.carve=np.clip(nd.gaussian_filter(r.riv,4.5/r.tres)*1.25,0,1)
    def H(r,x,y,water=False):
        """ground height; river beds are carved below their banks"""
        x=np.atleast_1d(np.asarray(x,float));y=np.atleast_1d(np.asarray(y,float));h=Wd.hat(r.w,x,y)*ZX
        if not water: h=h-4.2*r.at(r.carve,x,y)*(1-r.at(r.sea,x,y))-3.*r.at(r.sea,x,y)
        if getattr(r,'tidal',False) and not water: k=np.clip(np.maximum(r.at(r.carve,x,y),r.at(r.sea,x,y))*1.4,0,1);h=h*(1-k)+np.minimum(h,-2.6)*k
        return h
    def at(r,a,x,y): return nd.map_coordinates(a,[(np.atleast_1d(y)-r.y0)/r.tres-.5,(np.atleast_1d(x)-r.x0)/r.tres-.5],order=1,mode='nearest')
    def texture(r):
        s=r.S(r.X,r.Y);n=lambda k,q:nd.zoom(r.rng.normal(size=(int(r.ny/k)+3,int(r.nx/k)+3)),k,order=1)[:r.ny,:r.nx]*q
        im=s@GROUND
        def mix(m,c): nonlocal im;m=np.clip(m,0,1)[...,None];im=im*(1-m)+c*m
        mix(np.clip(n(60,.5)+n(17,.35),0,.6),s@PARK);
        if getattr(r,'paved',0): mix(r.paved*np.clip(.92+n(40,.10),0,1),s@np.array([hx('#e9ddc6'),hx('#e7dfcd'),hx('#dcc6a2'),hx('#f4f4f6')]))
        mix(r.park*.9,s@PARK);mix(r.wood,s@WOOD)
        mix(r.sand,hx('#f3dfae'))
        bank=np.clip(1-np.abs(r.dw-3.5)/3.5,0,1)*(r.dw>0);mix(bank*.75*(1-r.sand),s@np.array([hx('#8fc765'),hx('#79bb58'),hx('#cf9a48'),hx('#ffffff')]))
        edge=r.draw([g.buffer(k/2+1.7,cap_style=2) for g,k,n_ in r.roads if k>5],2);mix(edge,hx('#efe6d6')*(1-s[...,3:])+hx('#ffffff')*s[...,3:])
        rc=s@np.array([hx('#d8ccc0'),hx('#cfc9bd'),hx('#c9b8a2'),hx('#d3dce6')]);mix(r.road,rc)
        im8=Image.new('L',(r.nx*2,r.ny*2));d=ImageDraw.Draw(im8);k=2/r.tres
        for g,wd,n_ in r.roads:
            if wd<10: continue
            for q in(g.geoms if hasattr(g,'geoms') else[g]):
                for t in np.arange(0,q.length,9.):
                    a,b=q.interpolate(t),q.interpolate(min(t+4.5,q.length));d.line([((a.x-r.x0)*k,(a.y-r.y0)*k),((b.x-r.x0)*k,(b.y-r.y0)*k)],fill=255,width=max(1,int(.5*k)))
        mix(np.asarray(im8.resize((r.nx,r.ny),Image.BOX),'f4')/255,hx('#ffffff'))
        mix(r.rail,s@np.array([hx('#a8967f'),hx('#a5937c'),hx('#94795c'),hx('#c3c6cc')]))
        im8=Image.new('L',(r.nx*2,r.ny*2));d=ImageDraw.Draw(im8);im9=Image.new('L',(r.nx*2,r.ny*2));d9=ImageDraw.Draw(im9)
        for g,n_ in r.rails:
            for q in(g.geoms if hasattr(g,'geoms') else[g]):
                for t in np.arange(0,q.length-.5,1.6):
                    a,b=q.interpolate(t),q.interpolate(t+.4);u=np.array([-(b.y-a.y),b.x-a.x]);u=u/(np.linalg.norm(u)+1e-9)*1.35;d.line([((a.x-u[0]-r.x0)*k,(a.y-u[1]-r.y0)*k),((a.x+u[0]-r.x0)*k,(a.y+u[1]-r.y0)*k)],fill=255,width=1)
                for o in(-.72,.72):
                    try:c=q.parallel_offset(abs(o),'left' if o>0 else 'right')
                    except Exception: continue
                    for e in(c.geoms if hasattr(c,'geoms') else[c]): d9.line([((x-r.x0)*k,(y-r.y0)*k) for x,y,*_ in e.coords],fill=255,width=1)
        sz=(r.nx,r.ny);mix(np.asarray(im8.resize(sz,Image.BOX),'f4')/255*.9,hx('#6e4f3a'));mix(np.asarray(im9.resize(sz,Image.BOX),'f4')/255*1.3,hx('#5a5f68'))
        # soft contact shade around houses, woods; wet sand
        ao=nd.gaussian_filter(r.bm,3/r.tres);im*=(1-.30*ao)[...,None];mix(np.clip(1-r.up(r.w['dsea'])/7,0,1)*(r.sand>.2),hx('#d9bf8a'))
        mix(np.clip(np.maximum(r.riv,r.sea)*1.6-.7,0,1),hx('#8fa77a')*(1-s[...,3:])+hx('#c9d6dc')*s[...,3:])
        im*=(1+n(3,.012)+n(1,.012))[...,None] if r.tres>=1 else 1
        return np.clip(im,0,1)
    def ground(r,step=4.):
        xs=np.arange(r.x0,r.x1+step*.5,step);ys=np.arange(r.y0,r.y1+step*.5,step);X,Y=np.meshgrid(xs,ys);z=r.H(X.ravel(),Y.ravel())
        nx,ny=len(xs),len(ys);i=(np.arange(ny-1)[:,None]*nx+np.arange(nx-1)).ravel()
        f=np.r_[np.c_[i,i+1,i+nx+1],np.c_[i,i+nx+1,i+nx]];uv=np.c_[(X.ravel()-r.x0)/(r.x1-r.x0),(Y.ravel()-r.y0)/(r.y1-r.y0)]
        return np.c_[X.ravel(),Y.ravel(),z],f,uv
    def level(r,x,y):
        """height of the river surface"""
        if not hasattr(r,'_wh'): r._wh=nd.gaussian_filter(np.where(r.w['riv']>0,r.w['h'],0),4)/np.maximum(nd.gaussian_filter((r.w['riv']>0).astype('f4'),4),1e-3)
        return nd.map_coordinates(r._wh,[(np.atleast_1d(y)-Wd.Y0)/Wd.RES-.5,(np.atleast_1d(x)-Wd.X0)/Wd.RES-.5],order=1,mode='nearest')*ZX-.9
    def river(r,step=4.):
        """river surface only (sea is a separate plane)"""
        xs=np.arange(r.x0,r.x1+.1,step);ys=np.arange(r.y0,r.y1+.1,step);X,Y=np.meshgrid(xs,ys);m=(r.at(nd.maximum_filter(r.riv,int(20/r.tres)),X.ravel(),Y.ravel())>.25)&(r.at(r.sea,X.ravel(),Y.ravel())<.9)
        z=r.level(X.ravel(),Y.ravel())
        nx,ny=len(xs),len(ys);i=(np.arange(ny-1)[:,None]*nx+np.arange(nx-1)).ravel();f=np.r_[np.c_[i,i+1,i+nx+1],np.c_[i,i+nx+1,i+nx]];f=f[m[f].any(1)]
        u,inv=np.unique(f,return_inverse=True);return np.c_[X.ravel(),Y.ravel(),z][u],inv.reshape(-1,3)
    def houses(r,detail=None,skip=None,maxd=None,path=None):
        """returns M plus per-vertex house index & hinge; detail(x,y)->True adds windows"""
        V=[];F=[];C=[];I=[];n=0;rs=r.rng;P=None if path is None else shapely.LineString(path)
        keep=[]
        for b in r.B:
            cx,cy=b['c']
            if P is not None and maxd and P.distance(shapely.Point(cx,cy))>maxd: continue
            if skip is not None and skip(cx,cy): continue
            keep.append(b)
        zb=r.H([b['c'][0] for b in keep],[b['c'][1] for b in keep]) if keep else []
        def put(v,f,c,i):
            nonlocal n;v=np.asarray(v,float);f=np.asarray(f,int);V.append(v);F.append(f+n);C.append(np.broadcast_to(c,(len(f),3)));I.append(np.full(len(v),i));n+=len(v)
        for i,(b,z) in enumerate(zip(keep,zb)):
            cx,cy=b['c'];s=r.S(cx,cy);k=int(rs.choice(4,p=s/s.sum()));sn=k==3
            wall=hx(WALLS[rs.integers(8)])*(1-.06*sn);rcol=hx(ROOFS[k][rs.integers(7)]);h=b['h']*BH;z0=z-1.5;z1=z+h
            near=detail is None or detail(cx,cy)
            if b['fill']>.72 and b['a']<420 and b['h']<11:
                q=b['rc'];a,bb=np.linalg.norm(q[1]-q[0]),np.linalg.norm(q[2]-q[1])
                if a<bb:q=np.roll(q,-1,0);a,bb=bb,a
                if cr2(q[1]-q[0],q[2]-q[1])<0:q=q[::-1];
                if np.linalg.norm(q[1]-q[0])<np.linalg.norm(q[2]-q[1]):q=np.roll(q,-1,0)
                c0=q.mean(0);q=c0+(q-c0)*.93;zw=z+h*.70;ex=(q[1]-q[0])/a;ey=(q[2]-q[1])/bb
                v=[[*p,z0] for p in q]+[[*p,zw] for p in q];f=[t for j in range(4) for t in([j,(j+1)%4,(j+1)%4+4],[j,(j+1)%4+4,j+4])]
                rh=bb*.30+.8;m1,m2=(q[0]+q[3])/2,(q[1]+q[2])/2;v+=[[*m1,zw+rh*.92],[*m2,zw+rh*.92]];f+=[[3,0+0,8]] if 0 else [[7,4,8],[5,6,9]]
                put(v,f,wall,i)
                o=.75;hip=rs.random()<.35;ins=bb*.45 if hip else -o
                e=[q[0]-ex*o-ey*o,q[1]+ex*o-ey*o,q[2]+ex*o+ey*o,q[3]-ex*o+ey*o];r1,r2=m1+ex*ins,m2-ex*ins;ze=zw-rh*.12
                T=.42;top=[[*p,ze+T] for p in e]+[[*r1,zw+rh+T],[*r2,zw+rh+T]];bot=[[*p,ze] for p in e]+[[*r1,zw+rh],[*r2,zw+rh]]
                fr=[[0,1,5],[0,5,4],[2,3,4],[2,4,5]];put(top,fr,rcol,i)
                sd=[[3,0,4],[1,2,5]];put(top,sd,rcol if hip else rcol*.8,i) if hip else None
                eq=[(0,1),(1,2),(2,3),(3,0)] if hip else[(0,1),(1,5),(5,2),(2,3),(3,4),(4,0)]
                put(np.r_[bot,top],[t for A,B in eq for t in([A,B,B+6],[A,B+6,A+6])],hx('#8fa3b8') if sn else rcol*.72,i)
                put(bot,[[a_,c_,b_] for a_,b_,c_ in fr],wall*.62,i)
                if near:
                    fl=2 if b['h']>5 else 1
                    for (A,B) in((0,1),(1,2),(2,3),(3,0)):
                        L=np.linalg.norm(q[B]-q[A]);m=max(1,int(L/3.6));t=(q[B]-q[A])/L;nn=np.array([t[1],-t[0]])*.06
                        for l in range(fl):
                            zz=z+(zw-z)*(l+.32)/fl;hh=(zw-z)/fl*.44
                            for j in range(m):
                                if rs.random()<.12: continue
                                p=q[A]+t*L*(j+.5)/m+nn;ww=.85;c=hx('#ffd98a') if sn and rs.random()<.6 else hx('#86b9cd') if rs.random()<.8 else hx('#c9dfe2')
                                put([[*(p-t*ww),zz],[*(p+t*ww),zz],[*(p+t*ww),zz+hh],[*(p-t*ww),zz+hh]],[[0,1,2],[0,2,3]],c,i)
            else:
                q=b['q'];m=len(q)
                if m<3: continue
                try: tri=[np.array(t.exterior.coords)[:3] for t in shapely.constrained_delaunay_triangles(shapely.Polygon(q)).geoms]
                except Exception: tri=[np.array(t.exterior.coords)[:3] for t in ops.triangulate(shapely.Polygon(q)) if shapely.Polygon(q).contains(t.centroid)]
                v=[[*p,z0] for p in q]+[[*p,z1] for p in q];put(v,[t for j in range(m) for t in([j,(j+1)%m,(j+1)%m+m],[j,(j+1)%m+m,j+m])],wall,i)
                tv=[];
                for t in tri:
                    if cr2(t[1]-t[0],t[2]-t[0])<0:t=t[::-1]
                    tv+=[[*p,z1] for p in t]
                flat=hx('#fbfdff') if sn else rcol*.35+hx('#d9d6cc')*.65
                put(tv,np.arange(len(tv)).reshape(-1,3),flat*.97,i)
                # parapet band
                c0=np.array(b['c']);qo=q+(q-c0)/np.maximum(np.linalg.norm(q-c0,axis=1,keepdims=True),1)*.35
                put([[*p,z1-.5] for p in qo]+[[*p,z1+.7] for p in qo]+[[*p,z1+.7] for p in q],[t for j in range(m) for t in([j,(j+1)%m,(j+1)%m+m],[j,(j+1)%m+m,j+m],[j+m,(j+1)%m+m,(j+1)%m+2*m],[j+m,(j+1)%m+2*m,j+2*m])],hx('#ffffff')if sn else rcol,i)
                if near and h>5:
                    fl=max(1,int(b['h']/3.3))
                    for j in range(m):
                        A,B=q[j],q[(j+1)%m];L=np.linalg.norm(B-A)
                        if L<4: continue
                        t=(B-A)/L;nn=np.array([t[1],-t[0]])*.07;k2=min(12,int(L/4.2))
                        for l in range(fl):
                            zz=z+h*(l+.28)/fl;hh=h/fl*.46;c=hx('#86b9cd')*rs.uniform(.92,1.06)
                            for e_ in range(k2):
                                p=A+t*L*(e_+.5)/k2+nn;ww=L/k2*.34;put([[*(p-t*ww),zz],[*(p+t*ww),zz],[*(p+t*ww),zz+hh],[*(p-t*ww),zz+hh]],[[0,1,2],[0,2,3]],np.clip(c,0,1) if not(sn and rs.random()<.4) else hx('#ffd98a'),i)
        m=M(np.concatenate(V),np.concatenate(F));m.c=np.concatenate(C).astype(float);return m,np.concatenate(I),keep
    def free(r,x,y,pad=2.5): 
        if not hasattr(r,'_fr'): r._fr=nd.gaussian_filter(np.maximum.reduce([r.bm,r.road,r.rail,r.riv,r.sea]),pad*.6/r.tres)
        return r.at(r._fr,x,y)<.22
    def trees(r,wood=.004,street=.0009,rowdist=None,row=9.,maxn=20000):
        """returns list (kind,x,y,z,scale,rot): riverside rows, woods and gardens"""
        rs=r.rng;out=[];A=(r.x1-r.x0)*(r.y1-r.y0)
        def kind(x,y,where):
            s=r.S(x,y);k=rs.choice(4,p=s/s.sum())
            if where=='row': return ['sakura','green','momiji' if rs.random()<.6 else 'icho','fuyu'][k]
            if where=='wood': return [('green','sakura')[rs.random()<.3],('green','pine')[rs.random()<.35],('momiji','icho','pine')[rs.integers(3)],('pinesnow','fuyu')[rs.random()<.35]][k]
            return [('sakura','green')[rs.random()<.45],('green','pine')[rs.random()<.3],('momiji','icho')[rs.random()<.4],('fuyu','pinesnow')[rs.random()<.5]][k]
        n=int(A*wood*3);x=rs.uniform(r.x0,r.x1,n);y=rs.uniform(r.y0,r.y1,n);ok=(r.at(r.wood,x,y)>.5)&r.free(x,y)&(rs.random(n)<.34)
        out+=[(kind(a,b,'wood'),a,b,rs.uniform(9,15)) for a,b in zip(x[ok],y[ok])]
        n=int(A*street);x=rs.uniform(r.x0,r.x1,n);y=rs.uniform(r.y0,r.y1,n);ok=(r.at(r.wood,x,y)<.5)&r.free(x,y)&(r.at(r.sand,x,y)<.3)
        out+=[(kind(a,b,'g'),a,b,rs.uniform(5,9)) for a,b in zip(x[ok],y[ok])]
        # river rows
        d=r.dw*(r.up(r.w['dsea'])>60);yy,xx=np.nonzero((np.abs(d-5.5)<1.1)&(nd.gaussian_filter(r.riv,6)>.02));o=rs.permutation(len(xx));grid={}
        for i in o:
            a=r.x0+(xx[i]+.5)*r.tres;b=r.y0+(yy[i]+.5)*r.tres;g=(int(a//row),int(b//row))
            if any((a-p)**2+(b-q)**2<row*row for u in(-1,0,1) for v in(-1,0,1) for p,q in grid.get((g[0]+u,g[1]+v),[])): continue
            if r.at(r.road,a,b)[0]>.5 and r.at(r.bm,a,b)[0]>.2: continue
            grid.setdefault(g,[]).append((a,b));out.append((kind(a,b,'row'),a,b,rs.uniform(8.5,12)))
        rs.shuffle(out);out=out[:maxn] if len(out)>maxn else out
        z=r.H([float(o[1]) for o in out],[float(o[2]) for o in out])
        return [(o[0],float(o[1]),float(o[2]),float(q)-.15,float(o[3]),float(rs.uniform(0,6.28))) for o,q in zip(out,z)]
def bridges(r):
    """decks wherever a real road / railway crosses water"""
    out=M();import shapely;rl_=shapely.unary_union([g for g,n in r.rails]) if r.rails else shapely.Point(1e7,1e7)
    for g,wd,n in [(g,k,n) for g,k,n in r.roads if k>=5]+[(g,5,'rail') for g,n in r.rails]:
        for q in(g.geoms if hasattr(g,'geoms') else[g]):
            L=q.length
            if L<6: continue
            t=np.arange(0,L+.1,2.);p=np.array([q.interpolate(a).coords[0][:2] for a in t]);wet=np.maximum(r.at(r.riv,p[:,0],p[:,1]),r.at(r.sea,p[:,0],p[:,1]))>.35
            lab,m=nd.label(wet)
            for i in range(1,m+1):
                k=np.nonzero(lab==i)[0];a,b=max(0,k[0]-5),min(len(t)-1,k[-1]+5)
                if b-a<3: continue
                P=p[a:b+1:2] if (b-a)<200 else p[a:b+1:4]
                if len(P)<2: continue
                if n!='rail' and np.mean([rl_.distance(shapely.Point(*q_))<4.5 for q_ in P])>.3: continue  # do not lay a road deck through the railway deck
                za,zb=[max(1.2,float(r.H(*p[j],True)[0])) for j in(a,b)];T=np.linspace(0,1,len(P));ln=(b-a)*2.
                sea=r.at(r.sea,*P[len(P)//2])[0]>.5
                z=za+(zb-za)*T+np.sin(T*math.pi)*min(3.5 if not sea else 5.,ln*.03)+.35+(1.8*np.minimum(1,np.sin(T*math.pi)*4) if sea else 0)
                d=np.gradient(P,axis=0);d/=np.linalg.norm(d,axis=1,keepdims=True)+1e-9;nn=np.c_[-d[:,1],d[:,0]];w_=wd/2+1.2
                cb=.95 if n!='rail' else .1;prof=[(-w_,-.9),(w_,-.9),(w_,cb),(w_-.4,cb),(w_-.4,0),(-w_+.4,0),(-w_+.4,cb),(-w_,cb)];K=len(prof)
                v=np.concatenate([[[*(c+u*o),zz+h] for o,h in prof] for c,u,zz in zip(P,nn,z)]);f=[];c=[]
                col=[hx('#b8b2a6'),hx('#e8e0d0'),hx('#f7f2e8'),hx('#e8e0d0'),hx('#c9c4bb'),hx('#e8e0d0'),hx('#f7f2e8'),hx('#e8e0d0')]
                if n=='rail': col[4]=hx('#8d7a66');col[2]=col[6]=hx('#84725c');col[1]=col[7]=col[3]=col[5]=hx('#7f9aa0')
                for a_ in range(len(P)-1):
                    for j in range(K): A,B,C,D=a_*K+j,a_*K+(j+1)%K,(a_+1)*K+(j+1)%K,(a_+1)*K+j;f+=[[A,C,B],[A,D,C]];c+=[col[j]]*2
                mm=M(v,f);mm.c=np.array(c)
                tt=mm.v[mm.f[8]];  # orient: road surface must face up
                if np.cross(tt[1]-tt[0],tt[2]-tt[0])[2]<0: mm.f=mm.f[:,::-1]
                out.add(mm);from kit import cyl
                for a_ in range(3,len(P)-2,6 if ln<150 else 5):
                    out.add(cyl(min(1.1,w_*.3),z[a_]+4.2,'#cfc8ba',n=8,z=-5).T(P[a_][0],P[a_][1],0))
                    wv=max(.35 if r.at(r.sea,*P[a_])[0]>.2 else -9,float(r.level(*P[a_])[0]) if r.at(r.riv,*P[a_])[0]>.2 else -9)
                    if wv>-9 and getattr(r,"tidal",False): wv=.35
                    if wv>-9: out.add(cyl(min(1.1,w_*.3)*1.7,.3,'#eefaf8',n=14,z=wv-.12).T(P[a_][0],P[a_][1],0))  # foam collar where the pier meets the water
    return out
Region.bridges=bridges

def tracks(r,path=None,maxd=60):
    """ballast, sleepers and rails as real geometry near the route"""
    V=[];F=[];C=[];n=0;P=None if path is None else shapely.LineString(path)
    def bx(c,u,a,b,z,h,col):
        nonlocal n;w=np.array([-u[1],u[0]]);p=[c-u*a-w*b,c+u*a-w*b,c+u*a+w*b,c-u*a+w*b];V.append([[*q,z] for q in p]+[[*q,z+h] for q in p]);F.append(np.array([[4,5,6],[4,6,7]]+[t for i in range(4) for t in([i,(i+1)%4,(i+1)%4+4],[i,(i+1)%4+4,i+4])])+n);C.append(np.tile(col,(10,1)));n+=8
    done=[]
    for g,nm in r.rails:
        for q in(g.geoms if hasattr(g,'geoms') else[g]):
            t=np.arange(0,q.length-.6,.95);pt=np.array([q.interpolate(a).coords[0][:2] for a in t]) if len(t)>2 else np.zeros((0,2))
            if len(pt)<3: continue
            d=np.gradient(pt,axis=0);d/=np.linalg.norm(d,axis=1,keepdims=True)+1e-9;wet=np.maximum(r.at(r.riv,pt[:,0],pt[:,1]),r.at(r.sea,pt[:,0],pt[:,1]))>.2
            z=nd.gaussian_filter1d(r.H(pt[:,0],pt[:,1],True),6)
            for i in range(len(pt)):
                if (P is not None and P.distance(shapely.Point(*pt[i]))>maxd) or wet[i]: continue
                bx(pt[i],d[i],.5,1.75,z[i]-.5,.78,hx('#b3a28b'));bx(pt[i],d[i],.17,1.25,z[i]+.2,.2,hx('#6e4f3a'))
                for o in(-.72,.72): bx(pt[i]+np.array([-d[i][1],d[i][0]])*o,d[i],.52,.07,z[i]+.38,.16,hx('#7c828b'))
    if not V: return M()
    m=M(np.concatenate(V),np.concatenate(F));m.c=np.concatenate(C);return m
Region.tracks=tracks
