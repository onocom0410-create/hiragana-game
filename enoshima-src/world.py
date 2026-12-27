"""Shared world: GSI-derived DEM + Overture/OSM map -> local metric rasters & buildings.
x=east, y=north [m], origin = Fujisawa station."""
import numpy as np, math, pyarrow.parquet as pq, shapely, sys, os, pickle
from scipy import ndimage as nd
from rasterio import features
from affine import Affine
D=os.environ.get('ENO_DATA','/tmp/claude-0/s/804391502120/scratchpad/data')
LON0,LAT0=139.4871,35.3383
KX=111320*math.cos(math.radians(LAT0));KY=110950.
X0,X1,Y0,Y1=-4400,4000,-5600,4200; RES=4.
W=int((X1-X0)/RES);Hh=int((Y1-Y0)/RES)      # row 0 = south
def proj(g): return shapely.transform(g,lambda c:np.c_[(c[:,0]-LON0)*KX,(c[:,1]-LAT0)*KY])
AFF=Affine(RES,0,X0,0,RES,Y0)
def rast(gs,val=1): 
    gs=[g for g in gs if not g.is_empty]
    return features.rasterize(((g,val) for g in gs),out_shape=(Hh,W),transform=AFF,fill=0,dtype='uint8',all_touched=False) if gs else np.zeros((Hh,W),'uint8')
def load(n,cols): 
    t=pq.read_table(f'{D}/{n}.parquet',columns=cols).to_pylist()
    for r in t: r['g']=proj(shapely.from_wkb(r.pop('geometry')))
    return t
def build():
    z=np.load(f'{D}/dem.npz');H=z['H'];S=int(z['S']);n=2**int(z['z'])
    xs=X0+(np.arange(W)+.5)*RES;ys=Y0+(np.arange(Hh)+.5)*RES
    lon=LON0+xs/KX;lat=LAT0+ys/KY
    px=((lon+180)/360*n-int(z['x0']))*S-.5
    py=((1-np.arcsinh(np.tan(np.radians(lat)))/math.pi)/2*n-int(z['y0']))*S-.5
    h=nd.map_coordinates(H,np.meshgrid(py,px,indexing='ij'),order=1)
    wat=load('water',['subtype','class','geometry','names'])
    poly=[r for r in wat if 'Polygon' in r['g'].geom_type]
    print('water',{ (r['subtype'],r['class']) for r in poly})
    sea=rast([r['g'] for r in poly if r['subtype']=='ocean'])
    riv=rast([r['g'] for r in poly if r['subtype'] in('river','canal','stream','lake','pond','water','reservoir')])
    lines=[r['g'].buffer(3) for r in wat if 'Line' in r['g'].geom_type and r['subtype']in('river','stream','canal')]
    riv|=rast(lines)
    print('sea frac',sea.mean(),'river',riv.mean())
    lu=load('land_use',['subtype','class','geometry','names']);la=load('land',['subtype','class','geometry','names'])
    from collections import Counter
    print(Counter((r['subtype'],r['class']) for r in la).most_common(20)); print(Counter((r['subtype'],r['class']) for r in lu).most_common(30))
    P=lambda L,f:[r['g'] for r in L if 'Polygon' in r['g'].geom_type and f(r)]
    wood=rast(P(la,lambda r:r['subtype'] in('forest','shrub') and r['class']!='tree'))|rast(P(load('land_cover',['subtype','geometry']),lambda r:r['subtype']=='forest'))
    park=rast(P(lu,lambda r:r['subtype'] in('park','golf','recreation','cemetery','agriculture','managed','horticulture','campground')))|rast(P(la,lambda r:r['subtype']=='grass'))
    sand=rast(P(la,lambda r:r['subtype']=='sand'or r['class'] in('beach','sand')))
    trees=np.array([[r['g'].x,r['g'].y] for r in la if r['class']=='tree' and r['g'].geom_type=='Point'])
    seg=load('segment',['subtype','class','geometry','names','level_rules'])
    wd=dict(motorway=14,trunk=14,primary=12,secondary=10,tertiary=8,residential=5,unclassified=5,living_street=5,pedestrian=5)
    roads=[(r['g'],wd[r['class']],((r['names'] or {}).get('primary') or '')) for r in seg if r['subtype']=='road' and r['class'] in wd]
    rail=[(r['g'],((r['names'] or {}).get('primary') or '')) for r in seg if r['subtype']=='rail']
    print(Counter(n for _,n in rail))
    road=rast([g.buffer(w/2) for g,w,_ in roads]);railm=rast([g.buffer(2.5) for g,_ in rail])
    bl=load('building',['height','num_floors','class','subtype','geometry','names','is_underground'])
    B=[]
    rng=np.random.default_rng(3)
    for r in bl:
        g=r['g']
        if r['is_underground']: continue
        if g.geom_type=='MultiPolygon': g=max(g.geoms,key=lambda q:q.area)
        if g.geom_type!='Polygon' or g.area<18: continue
        c=g.centroid
        if not(X0+40<c.x<X1-40 and Y0+40<c.y<Y1-40): continue
        a=g.area
        ht=r['height'] or (r['num_floors'] and r['num_floors']*3.2)
        if not ht or ht<2.5: ht=rng.uniform(5.2,7.4) if a<220 else rng.uniform(7,14) if a<900 else rng.uniform(9,18)
        g=g.simplify(1.);q=np.array(g.exterior.coords)[:-1]
        if shapely.is_ccw(g.exterior)==False:q=q[::-1]
        rc=np.array(g.minimum_rotated_rectangle.exterior.coords)[:4];
        fill=a/max(1,g.minimum_rotated_rectangle.area)
        B.append(dict(c=(c.x,c.y),q=q,rc=rc,h=float(ht),a=a,fill=fill,n=((r['names'] or {}).get('primary')or''),cls=r['class']))
    # clean heights: sea = 0, rivers sit slightly below their banks
    h[sea>0]=0;h=np.maximum(h,np.where(sea>0,0,.6))
    d_in=nd.distance_transform_edt(sea)*RES   # distance from shore, in sea
    d_sea=nd.distance_transform_edt(sea==0)*RES
    W_=dict(rivl=[(r['g'],((r['names'] or {}).get('primary') or '')) for r in wat if 'Line' in r['g'].geom_type],h=h.astype('f4'),sea=sea,riv=riv,wood=wood,park=park,sand=sand,trees=trees,road=road,rail=railm,B=B,roads=roads,raill=rail,dsea=d_sea.astype('f4'),din=d_in.astype('f4'))
    pickle.dump(W_,open(f'{D}/world.pkl','wb'),4);print('buildings',len(B),'max h',h.max())
    return W_
def get(): return pickle.load(open(f'{D}/world.pkl','rb'))
def season(x,y):
    """weights (spring E, summer S, autumn W, winter N) by bearing from the station"""
    b=np.degrees(np.arctan2(x,y))%360
    def w(c): 
        d=np.abs((b-c+180)%360-180);return np.clip((52-d)/14,0,1)
    s=np.stack([w(90),w(180),w(270),w(0)],-1);return s/np.maximum(s.sum(-1,keepdims=True),1e-6)
def ij(x,y): return np.clip(((np.asarray(y)-Y0)/RES).astype(int),0,Hh-1),np.clip(((np.asarray(x)-X0)/RES).astype(int),0,W-1)
def hat(w,x,y): return nd.map_coordinates(w['h'],[(np.atleast_1d(y)-Y0)/RES-.5,(np.atleast_1d(x)-X0)/RES-.5],order=1,mode='nearest')
if __name__=='__main__':
    w=build()
    from PIL import Image
    s=season(*np.meshgrid(X0+(np.arange(W)+.5)*RES,Y0+(np.arange(Hh)+.5)*RES))
    C=np.array([[236,190,205],[150,200,110],[222,150,70],[232,238,246]],float);im=s@C
    sh=1+np.clip((nd.sobel(w['h'],1)-nd.sobel(w['h'],0))/40,-.5,.5);im*=sh[...,None]
    im[w['wood']>0]*=.75;im[w['road']>0]=im[w['road']>0]*.4+140;im[w['sand']>0]=(235,215,165);im[w['riv']>0]=(70,140,190);im[w['sea']>0]=(50,120,180);im[w['rail']>0]=(60,50,50)
    m=rast([shapely.Polygon(b['q']) for b in w['B'] if len(b['q'])>2]);im[m>0]=(150,90,80)
    Image.fromarray(np.clip(im[::-1],0,255).astype('u1')).save(f'{D}/map.png');Image.open(f'{D}/map.png').resize((W//2,Hh//2)).save(f'{D}/map_s.png')
