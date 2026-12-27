"""Tiny mesh kit (numpy): solids, lathes, tubes and smooth SDF modelling. z is up."""
import numpy as np, math
from skimage import measure
import fast_simplification as fs
def hx(s):
    s=s.lstrip('#');s=''.join(q*2 for q in s) if len(s)==3 else s;return np.array([int(s[i:i+2],16) for i in(0,2,4)])/255.
class M:
    """triangle soup groups: v(n,3) f(m,3) c(m,3) per-face colour, s(m) smooth flag"""
    def __init__(s,v=None,f=None,c='#ffffff',sm=False):
        s.v=np.zeros((0,3)) if v is None else np.asarray(v,float).reshape(-1,3)
        s.f=np.zeros((0,3),int) if f is None else np.asarray(f,int).reshape(-1,3)
        c=hx(c) if isinstance(c,str) else np.asarray(c,float)
        s.c=np.broadcast_to(c,(len(s.f),3)).copy();s.s=np.full(len(s.f),sm)
    def add(s,*o):
        for a in o:
            s.f=np.r_[s.f,a.f+len(s.v)];s.v=np.r_[s.v,a.v];s.c=np.r_[s.c,a.c];s.s=np.r_[s.s,a.s]
        return s
    def copy(s): m=M();return m.add(s)
    def T(s,x=0,y=0,z=0): s.v=s.v+[x,y,z];return s
    def S(s,x=1,y=None,z=None): s.v=s.v*[x,x if y is None else y,x if z is None else z];return s
    def R(s,ax,deg):
        a=math.radians(deg);c,k=math.cos(a),math.sin(a)
        r={'x':[[1,0,0],[0,c,-k],[0,k,c]],'y':[[c,0,k],[0,1,0],[-k,0,c]],'z':[[c,-k,0],[k,c,0],[0,0,1]]}[ax]
        s.v=s.v@np.array(r).T;return s
    def soup(s):
        """flat arrays: pos(3m,3), nrm(3m,3), col(3m,3); smooth faces share averaged normals"""
        t=s.v[s.f];n=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]);l=np.linalg.norm(n,axis=1,keepdims=True)
        fn=n/np.maximum(l,1e-12);N=np.repeat(fn[:,None],3,1)
        if s.s.any():
            vn=np.zeros_like(s.v)
            for k in range(3): np.add.at(vn,s.f[s.s,k],n[s.s])
            vn/=np.maximum(np.linalg.norm(vn,axis=1,keepdims=True),1e-12);N[s.s]=vn[s.f[s.s]]
        return t.reshape(-1,3),N.reshape(-1,3),np.repeat(s.c,3,0)
def box(w,d,h,c='#fff',x=0,y=0,z=0):      # base at z
    v=np.array([[a*w/2,b*d/2,e*h] for e in(0,1) for a,b in((-1,-1),(1,-1),(1,1),(-1,1))])+[x,y,z]
    f=[[0,2,1],[0,3,2],[4,5,6],[4,6,7]]+[t for i in range(4) for t in([i,(i+1)%4,(i+1)%4+4],[i,(i+1)%4+4,i+4])]
    return M(v,f,c)
def lathe(p,c,n=20,sm=True,a0=0):   # p: [(r,z)...] bottom->top
    p=np.array(p,float);k=len(p);a=np.arange(n)*2*math.pi/n+a0
    v=np.stack([np.outer(p[:,0],np.cos(a)),np.outer(p[:,0],np.sin(a)),np.repeat(p[:,1:],n,1)],-1).reshape(-1,3)
    f=[]
    for i in range(k-1):
        for j in range(n):
            q=(j+1)%n;A,B,C,D=i*n+j,i*n+q,(i+1)*n+q,(i+1)*n+j;f+=[[A,B,C],[A,C,D]]
    m=M(v,f,c,sm);t=m.v[m.f];ok=np.linalg.norm(np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]),axis=1)>1e-10
    m.f=m.f[ok];m.c=m.c[ok];m.s=m.s[ok];return m
def cyl(r,h,c,r2=None,n=12,sm=True,z=0):
    r2=r if r2 is None else r2
    m=lathe([(r,z),(r2,z+h)],c,n,sm);m.add(lathe([(0,z),(r,z)],c,n,False),lathe([(r2,z+h),(0,z+h)],c,n,False));return m
def ball(r,c,n=16,z=0,q=1.):
    t=np.linspace(-math.pi/2,math.pi/2,n//2+1);return lathe([(max(0,r*math.cos(a)),r*q*math.sin(a)+z) for a in t],c,n)
def tube(P,r,c,n=8,sm=True,cap=True):
    P=np.array(P,float);r=np.broadcast_to(r,(len(P),));T=np.gradient(P,axis=0);T/=np.linalg.norm(T,axis=1,keepdims=True)
    u=np.cross(T[0],[0,0,1]);u=np.array([1.,0,0]) if np.linalg.norm(u)<.05 else u/np.linalg.norm(u);V=[]
    for p,t,q in zip(P,T,r):
        u=u-t*(u@t);u/=np.linalg.norm(u);w=np.cross(t,u);a=np.arange(n)*2*math.pi/n
        V.append(p+q*(np.outer(np.cos(a),u)+np.outer(np.sin(a),w)))
    k=len(P);f=[]
    for i in range(k-1):
        for j in range(n): q=(j+1)%n;A,B,C,D=i*n+j,i*n+q,(i+1)*n+q,(i+1)*n+j;f+=[[A,B,C],[A,C,D]]
    v=np.concatenate(V)
    if cap:
        v=np.r_[v,P[:1],P[-1:]]
        for j in range(n): f+=[[k*n,(j+1)%n,j],[k*n+1,(k-1)*n+j,(k-1)*n+(j+1)%n]]
    return M(v,f,c,sm)
def bar(a,b,r,c,n=6): return tube([a,b],r,c,n,False)
def roof(w,d,h,c,over=.5,curve=.0,z=0,ridge=.55,hip=True,n=7,thick=.25):
    """Japanese hip(-gable) roof with an upturned eave; w along x"""
    W_,D_=w/2+over,d/2+over;rx=W_*ridge if hip else W_;rows=[]
    m=M()
    for t in np.linspace(0,1,n):
        k=t;zz=h*(k**(1+curve*1.1));x=W_+(rx-W_)*k;y=D_*(1-k)
        lift=curve*h*.28*(1-k)**3
        rows.append([[-x,-y,zz+lift],[-x*.5,-y,zz],[x*.5,-y,zz],[x,-y,zz+lift],[x,y,zz+lift],[x*.5,y,zz],[-x*.5,y,zz],[-x,y,zz+lift]])
    v=np.array(rows).reshape(-1,3);f=[]
    for i in range(n-1):
        for j in range(8): q=(j+1)%8;A,B,C,D=i*8+j,i*8+q,(i+1)*8+q,(i+1)*8+j;f+=[[A,B,C],[A,C,D]]
    m.add(M(v,f,c))
    lo=v[:8].copy();up=lo.copy();lo[:,2]-=thick
    m.add(M(np.r_[lo,up],[t for j in range(8) for t in([j,(j+1)%8,(j+1)%8+8],[j,(j+1)%8+8,j+8])],np.clip(hx(c)*.7 if isinstance(c,str) else np.array(c)*.7,0,1)))
    k=max(2,n//2+1);un=v[:k*8]-[0,0,thick]  # the soffit follows the roof, so it never cuts through a swept-up corner
    m.add(M(un,[t for i in range(k-1) for j in range(8) for t in([i*8+j,(i+1)*8+(j+1)%8,i*8+(j+1)%8],[i*8+j,(i+1)*8+j,(i+1)*8+(j+1)%8])],'#6b4a35'))
    m.add(box(2*rx+.3,.5*thick*2,thick*1.6,np.clip((hx(c) if isinstance(c,str) else np.array(c))*.82,0,1),z=h-thick*.4))
    return m.T(0,0,z)
# ---------- SDF modelling
def smin(a,b,k): h=np.clip(.5+.5*(b-a)/k,0,1);return b+(a-b)*h-k*h*(1-h)
def el(p,c,r):  # ellipsoid
    q=(p-np.array(c))/np.array(r,float);l=np.linalg.norm(q,axis=-1);g=np.linalg.norm(q/np.array(r,float),axis=-1);return l*(l-1)/np.maximum(g,1e-6)
def cap(p,a,b,r1,r2=None):
    a,b=np.array(a,float),np.array(b,float);r2=r1 if r2 is None else r2;ab=b-a;t=np.clip(((p-a)@ab)/(ab@ab),0,1)
    return np.linalg.norm(p-a-t[...,None]*ab,axis=-1)-(r1+(r2-r1)*t)
def sdf(fn,c,lo,hi,res=56,tris=2500,colfn=None):
    lo,hi=np.array(lo,float),np.array(hi,float);st=(hi-lo).max()/res
    ax=[np.arange(lo[i],hi[i]+st,st) for i in range(3)];g=np.stack(np.meshgrid(*ax,indexing='ij'),-1)
    v,f,_,_=measure.marching_cubes(fn(g),0,spacing=(st,)*3);v=v+lo;f=f[:,::-1]
    # orient outward
    t=v[f];vol=np.einsum('ij,ij->i',t[:,0],np.cross(t[:,1],t[:,2])).sum()
    if vol<0:f=f[:,::-1]
    if len(f)>tris: v,f=fs.simplify(v.astype('f4'),f.astype('i4'),1-tris/len(f))
    m=M(v,f,c,True)
    if colfn is not None: m.c=np.clip(colfn(v[f].mean(1)),0,1)
    return m
