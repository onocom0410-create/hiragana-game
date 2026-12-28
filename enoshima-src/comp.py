"""Cut the rendered shots together: gold-mist wipes, compass, season slips, title. comp.py framesdir step W H font out.mp4 music.wav"""
import sys,os,math,subprocess,numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
D,st,W,H,FT,out,mus=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]),*sys.argv[5:8]
FPS=24;K=W/720
SHOT=[('eki',0,8.5),('haru',8,6.5),('natsu',14,6.5),('aki',20,6.5),('fuyu',26,6.5),('umi',32,16)]
LAB={'haru':('ひがし','はる','#f0709a',90),'natsu':('みなみ','なつ','#1f93cf',180),'aki':('にし','あき','#d9672a',270),'fuyu':('きた','ふゆ','#5f83b5',360)}
F=lambda s:ImageFont.truetype(FT,max(4,int(s*K)));ez=lambda t:(lambda q:q*q*(3-2*q))(min(1,max(0,t)));back=lambda t:(lambda q:1+2.4*(q-1)**3+1.4*(q-1)**2)(min(1,max(0,t)))
def frame(n,i):
    N={'eki':204,'umi':384}.get(n,156);i=min(max(0,i)//st*st,(N-1)//st*st)
    while i>0 and not os.path.exists(f'{D}/{n}_{i:04d}.png'): i-=st
    return Image.open(f'{D}/{n}_{i:04d}.png').convert('RGB').resize((W,H),Image.LANCZOS)
# suyari-gasumi: long rounded mist fingers in four overlapping sheets, each paler at its top lip and casting a soft shadow
def mist(seed):
    r=np.random.default_rng(seed);q=2;w,h=int(W*3.2)//q,H//q;U=W/q
    def fbm(a,b):
        o=np.zeros((h,w),'f4')
        for z,v in ((a,.55),(a//2,.3),(a//4,.15)): o+=v*np.asarray(Image.fromarray((r.random((max(2,h//max(2,b*z//a)),max(2,w//max(2,z))))*255).astype('u1')).resize((w,h),Image.BICUBIC),'f4')/255
        return o
    C=np.ones((h,w,3),'f4')*np.array([.93,.76,.42],'f4');A=np.zeros((h,w),'f4');yy=np.arange(h)[:,None]
    for L in range(4):
        m=Image.new('L',(w,h),0);d=ImageDraw.Draw(m);y=-h*.05*r.random();inset=U*(.10+.16*L)
        while y<h*1.02:
            bh=h*r.uniform(.035,.125)*(1.25-.12*L);a=inset+U*r.uniform(0,.55);b=w-inset-U*r.uniform(0,.55)
            if L==0 or r.random()<.62-.08*L:
                if L>1: a+=U*r.uniform(0,1.1);b-=U*r.uniform(0,1.1)
                if b-a>bh: d.rounded_rectangle([a,y-2,b,y+bh+2],radius=bh/2,fill=255)
            y+=bh
        g=np.asarray(m.filter(ImageFilter.GaussianBlur(max(1,2.2*K/q*2))),'f4')/255
        sh=np.asarray(m.filter(ImageFilter.GaussianBlur(16*K/q)),'f4')/255;sh=np.roll(sh,int(12*K/q),0);sh[:int(12*K/q)+1]=0
        inner=np.asarray(m.filter(ImageFilter.GaussianBlur(24*K/q)),'f4')/255
        C*=(1-.20*sh*(L>0))[...,None]
        n=fbm(int(U*.5),int(U*.09));t=np.clip(.25+.75*inner+(n-.5)*.7,0,1)[...,None]
        col=np.array([.93,.80,.56])*(1-t)+np.array([1.,.975,.915])*t
        k=g*(1 if L==0 else .93);C=C*(1-k[...,None])+col*k[...,None];A=np.maximum(A,g)
    fl=np.clip((r.random((h,w))-.9965)*300,0,1).astype('f4');fl=np.asarray(Image.fromarray((fl*255).astype('u1')).filter(ImageFilter.MaxFilter(3)),'f4')/255*np.clip((fbm(int(U*.6),int(U*.2))-.5)*6,0,1)
    C=C*(1-.75*fl[...,None])+np.array([.86,.62,.22])*.75*fl[...,None]
    z=(int(W*3.2),H);C=C/np.maximum(A,.02)[...,None].clip(0,1) if False else C
    return Image.fromarray((np.clip(C,0,1)*255).astype('u1')).resize(z,Image.BICUBIC),Image.fromarray((A*255).astype('u1')).resize(z,Image.BICUBIC)
MI=[mist(k+2) for k in range(5)];MI=[(c.transpose(Image.FLIP_LEFT_RIGHT),a.transpose(Image.FLIP_LEFT_RIGHT)) if i%2 else (c,a) for i,(c,a) in enumerate(MI)]
def slip(lab,t,T):
    a=back(t/.55)*(1-ez((t-T+1.1)/.45));
    if a<=0: return None
    dr,se,c,ang=lab;w,h=int(148*K),int(420*K);im=Image.new('RGBA',(w+40,h+40),(0,0,0,0));d=ImageDraw.Draw(im);d.rounded_rectangle([14,18,w+14,h+18],radius=14*K,fill=(30,40,70,70));im=im.filter(ImageFilter.GaussianBlur(4*K));d=ImageDraw.Draw(im);d.rounded_rectangle([10,10,w+10,h+10],radius=14*K,fill='#fff8e9');d.rounded_rectangle([10+9*K,10+9*K,w+10-9*K,h+10-9*K],radius=9*K,outline=c,width=max(1,int(4*K)))
    cx=10+w/2;cy=10+82*K;R=52*K;d.ellipse([cx-R,cy-R,cx+R,cy+R],fill='#24324a')
    for k in range(4): b=math.radians(k*90-90);d.line([cx+math.cos(b)*R*.78,cy+math.sin(b)*R*.78,cx+math.cos(b)*R*.94,cy+math.sin(b)*R*.94],fill='#fff8e9',width=max(1,int(4*K)))
    q=math.radians(ang-90-(1-back((t-.25)/1.0))*200);p=lambda r,o:(cx+math.cos(q+o)*r,cy+math.sin(q+o)*r);d.polygon([p(R*.74,0),p(R*.2,1.57),p(R*.2,-1.57)],fill=c);d.polygon([p(-R*.6,0),p(R*.2,1.57),p(R*.2,-1.57)],fill='#fff8e9')
    f=F(76);y=10+150*K
    for ch in se: b=d.textbbox((0,0),ch,font=f,anchor='mt');d.text((cx,y),ch,font=f,fill=c,anchor='mt');y+=80*K
    f=F(30);y=10+(326 if len(dr)==3 else 336)*K;d.text((cx,10+350*K),dr,font=f,fill='#24324a',anchor='mm');return im,a
def outl(d,xy,s,f,fill,sw,sc,**k): d.text(xy,s,font=f,fill=fill,stroke_width=max(1,int(sw*K)),stroke_fill=sc,anchor='mm',**k)
def title(im,t):  # t is film time: the kana land on the drum roll, the whole word pops on the last chord
    L=Image.new('RGBA',(W,H),(0,0,0,0));y0=228*K;s='かぞえるたび';f=F(103);wd=[f.getlength(c) for c in s];x=W/2-sum(wd)/2;d=ImageDraw.Draw(L);a=back((t-41.8)/.4)
    if t>41.8: outl(d,(W/2,y0-98*K-(1-a)*160*K),'ピロの',F(70),'#ffffff',9,'#1d4f91')
    for i,c in enumerate(s):
        q=(t-(42.75+.25*i-.19))/.4
        if q>0: outl(d,(x+wd[i]/2,y0-(1-back(q))*150*K),c,f,'#ffc83d',11,'#1d4f91')
        x+=wd[i]
    p=(t-44.0)/.45
    if 0<p<1:
        z=1+.075*math.sin(p*math.pi);B=L.resize((int(W*z),int(H*z)),Image.LANCZOS);ox,oy=int((B.width-W)/2),int(y0*(z-1));L=B.crop((ox,oy,ox+W,oy+H));g=(1-p)*.55;r_,g_,b_,al=L.split();L=Image.merge('RGBA',[c.point(lambda v:int(v+(255-v)*g)) for c in(r_,g_,b_)]+[al])
    if t>44.35:
        M=Image.new('RGBA',(W,H),(0,0,0,0));outl(ImageDraw.Draw(M),(W/2,y0+92*K),'ふじさわ から えのしま へ',F(36),'#ffffff',6,'#1d4f91');M.putalpha(M.getchannel('A').point(lambda v:int(v*ez((t-44.35)/.5))));L.alpha_composite(M)
    sh=Image.new('RGBA',(W,H),(20,50,100,0));sh.putalpha(L.getchannel('A').filter(ImageFilter.GaussianBlur(5*K)).point(lambda v:int(v*.45)));im.paste(sh,(0,int(7*K)),sh);im.paste(L,(0,0),L)
def credit(im,a):  # data credits on the end card, above the game's skip button; the kana font has no Latin letters
    import re;L=Image.new('RGBA',(W,H),(0,0,0,0));d=ImageDraw.Draw(L);y=H-262*K;d.rounded_rectangle([W*.04,y-14*K,W*.96,y+104*K],radius=16*K,fill=(14,36,66,165))
    J=F(22);E=ImageFont.truetype('LiberationSans-Bold.ttf',int(22*K))
    for i,s in enumerate(('地図データ © OpenStreetMap contributors','openstreetmap.org/copyright (ODbL)','標高 基盤地図情報（国土地理院）、Mapterhorn を加工')):
        r=[(q,E if q[0]<'\u3000' else J) for q in re.findall(r'[ -\u00ff]+|[^ -\u00ff]+',s)];x=W/2-sum(f.getlength(q) for q,f in r)/2
        for q,f in r: d.text((x,y+(29+34*i)*K-6*K),q,font=f,fill='#ffffff',anchor='ls');x+=f.getlength(q)
    L.putalpha(L.getchannel('A').point(lambda v:int(v*a)));im.paste(L,(0,0),L)
def compose(k):
    t=k/FPS;c=[s for s in SHOT if s[1]<=t<s[1]+s[2]]
    if not c: c=[SHOT[-1]]
    im=frame(c[0][0],int((t-c[0][1])*FPS+.5))
    if len(c)>1 : pass
    # wipes are centred on the cut; the picture changes while the mist covers everything
    for j,(n,s,T) in enumerate(SHOT[1:]):
        u=(t-(s-.62))/1.05
        if -.05<u<1.05:
            if t<s-.09: im=frame(SHOT[j][0],int((t-SHOT[j][1])*FPS+.5))
            else: im=frame(n,int((t-s)*FPS+.5))
            q=u if u<.5 else u;e=.5+.5*math.copysign(abs(2*u-1)**1.12,2*u-1);e=1-e if j%2 else e;C,A=MI[j];x=int((A.width-W)*(1-e) + (W*1.0)*(1-2*e));im.paste(C.crop((x,0,x+W,H)),(0,0),A.crop((x,0,x+W,H)))
    for n,s,T in SHOT:
        if n in LAB and s+.35<t<s+T:
            r=slip(LAB[n],t-s-.45,3.9)
            if r: sl,a=r;sl=sl.resize((int(sl.width*.84),int(sl.height*.84)),Image.LANCZOS);im.paste(sl,(int(-sl.width+(sl.width+22*K)*a),int(52*K)),sl)
    if t<1.: im=Image.blend(Image.new('RGB',(W,H),'#fff6e2'),im,ez(t/1.))
    if t>41.7: title(im,t)
    if t>44.4: credit(im,ez((t-44.4)/.4))
    return im
if __name__=='__main__':
    from concurrent.futures import ProcessPoolExecutor
    N=48*FPS
    if len(sys.argv)>8: compose(int(float(sys.argv[8])*FPS)).save(out);sys.exit()
    p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-i',mus,'-t','48','-af','afade=t=out:st=46.6:d=1.4','-c:v','libx264','-preset','slow','-crf','20','-maxrate','4500k','-bufsize','9000k','-pix_fmt','yuv420p','-c:a','aac','-b:a','160k','-movflags','+faststart',out],stdin=subprocess.PIPE)
    with ProcessPoolExecutor(3) as e:
        for im in e.map(compose,range(N),chunksize=8): p.stdin.write(im.tobytes())
    p.stdin.close();p.wait();print(out,os.path.getsize(out)//1024,'KB')
