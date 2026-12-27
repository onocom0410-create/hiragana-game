"""Mapterhorn terrain tiles for the same area -> $ENO_DATA/dem.npz (see enoshima/credits.txt)
usage: get_dem.py mapterhorn/mapterhorn/6-56-25.pmtiles 14"""
import math,io,os,sys,numpy as np,urllib.request
from pmtiles.reader import Reader
from PIL import Image
from concurrent.futures import ThreadPoolExecutor
U='https://s3.us-west-2.amazonaws.com/us-west-2.opendata.source.coop/'+sys.argv[1]
cache={}
def get(o,l):
    if (o,l) not in cache:
        cache[o,l]=urllib.request.urlopen(urllib.request.Request(U,headers={'Range':f'bytes={o}-{o+l-1}'}),timeout=40).read()
    return cache[o,l]
r=Reader(get);print(r.header()); print(str(r.metadata())[:600])
z=int(sys.argv[2]);n=2**z
def T(lon,lat): return (lon+180)/360*n,(1-math.asinh(math.tan(math.radians(lat)))/math.pi)/2*n
x0,y0=map(int,T(139.43,35.385));x1,y1=map(int,T(139.54,35.285))
def f(a):
    d=r.get(z,*a)
    return a,(np.asarray(Image.open(io.BytesIO(d)).convert('RGB'),float) if d else None)
with ThreadPoolExecutor(12) as e: R=list(e.map(f,[(x,y) for x in range(x0,x1+1) for y in range(y0,y1+1)]))
S=next(a for _,a in R if a is not None).shape[0]
H=np.full(((y1-y0+1)*S,(x1-x0+1)*S),np.nan,np.float32)
for (x,y),a in R:
    if a is not None: H[(y-y0)*S:(y-y0+1)*S,(x-x0)*S:(x-x0+1)*S]=a[...,0]*256+a[...,1]+a[...,2]/256-32768
np.savez_compressed(os.environ['ENO_DATA']+'/dem.npz',H=H,z=z,x0=x0,y0=y0,S=S);print(H.shape,np.nanmin(H),np.nanmax(H),np.isnan(H).mean())
