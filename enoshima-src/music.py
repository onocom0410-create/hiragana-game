"""Original score. Orchestra: sampled SoundFont via fluidsynth. Koto, shamisen, taiko: synthesised here."""
import numpy as np, mido, subprocess, soundfile as sf, sys, os
from scipy.signal import lfilter,fftconvolve,butter,sosfilt
SR=44100;BPM=120;BT=60/BPM;rng=np.random.default_rng(4);TMP=os.environ.get('TMPDIR','/tmp/claude-0')
SF='/usr/share/sounds/sf3/MuseScore_General_Full.sf3'
hz=lambda m:440*2**((m-69)/12)
def pluck(f,d,v,br=.5,pos=.13,damp=.996,buzz=0.):
    """Karplus-Strong with pick position, fractional tuning and body colour"""
    n=int(SR*d);P=SR/f;N=int(P-.5);fr=P-.5-N;x=rng.uniform(-1,1,N);a=np.exp(-3*(1-br)*1.2);x=lfilter([1-a*.6],[1,-a*.6],x);k=max(1,int(N*pos));x=x-np.roll(x,k)
    e=np.zeros(n);e[:N]=x;c=(1-fr)/(1+fr);g=damp**(P/100)
    # loop: y[n]=e+g*(allpass(avg(y[n-N])))
    b=np.zeros(N+3);  # y = e + g*AP(z)*.5(1+z^-1) z^-N y ; AP=(c+z^-1)/(1+c z^-1)
    num=np.array([1,c]);den=np.zeros(N+3);den[0]=1;den[1]=c;q=.5*g*np.array([c,1+c,1]);den[N:N+3]-=q
    y=lfilter(num,den,e)
    if buzz: y=y+buzz*np.tanh(y*6)*np.exp(-np.arange(n)/SR*5)
    y*=np.minimum(1,(n-np.arange(n))/(.03*SR));return y/np.max(np.abs(y))*v
def body(x,fs): 
    y=x*.75
    for f,q,g in fs: w=2*np.pi*f/SR;r=np.exp(-np.pi*f/q/SR);y=y+g*lfilter([1-r],[1,-2*r*np.cos(w),r*r],x)*6
    return y
def koto(m,v=.5,d=2.2): return body(pluck(hz(m),d,v,.62,.11,.9975),[(260,6,.12),(520,8,.10),(1150,8,.05)])
def shami(m,v=.5,d=.7):
    y=body(pluck(hz(m),d,v,.9,.07,.987,.16),[(420,5,.18),(900,6,.16),(1700,7,.08)]);k=int(.03*SR);c=rng.normal(size=k)*np.exp(-np.arange(k)/SR*240);y[:k]+=sosfilt(butter(2,[500,3800],'band',fs=SR,output='sos'),c)*v*.9;return y
def drum(f,d,v,sk=.6,click=1500):
    n=int(SR*d);t=np.arange(n)/SR;ph=2*np.pi*np.cumsum(f*(1+sk*np.exp(-t*28)))/SR;y=np.sin(ph)*np.exp(-t*4.2/d)+.45*np.sin(ph*1.59+.4)*np.exp(-t*9/d)+.25*np.sin(ph*2.14)*np.exp(-t*13/d);k=rng.normal(size=n)*np.exp(-t*70);y+=.55*sosfilt(butter(2,[180,click],'band',fs=SR,output='sos'),k);return np.tanh(y*1.4)*v
odaiko=lambda v:drum(58,1.7,v,.5,900);naga=lambda v:drum(98,.75,v,.5,1600);shime=lambda v:drum(330,.16,v*.7,.25,5000)
def kane(v): t=np.arange(int(.5*SR))/SR;return v*.35*sum(np.sin(2*np.pi*f*t)*np.exp(-t*k) for f,k in((2380,11),(3610,15),(5240,20)))
def fuchi(v): n=int(.07*SR);t=np.arange(n)/SR;return v*.5*(np.sin(2*np.pi*1150*t)+.6*np.sin(2*np.pi*1870*t))*np.exp(-t*75)
class Song:
    def __init__(s,bars): s.L=int(SR*(bars*4*BT+4));s.jp=np.zeros((s.L,2));s.mid=[];s.bars=bars
    def put(s,y,b,pan=0.):
        i=int(max(0,b*BT+rng.normal(0,.0025))*SR);y=y[:s.L-i];s.jp[i:i+len(y),0]+=y*np.cos((pan+1)*np.pi/4);s.jp[i:i+len(y),1]+=y*np.sin((pan+1)*np.pi/4)
    def o(s,prog,notes,vel=80,ch_pan=64):   # notes: (beat, midi, dur[, vel])
        s.mid.append((prog,notes,vel,ch_pan))
    def render(s,out,peak=.89,loop=False,orch=1.,jp=1.):
        t=mido.MidiFile(ticks_per_beat=480);TR=mido.MidiTrack();t.tracks.append(TR);ev=[]
        for c,(p,ns,v,pan) in enumerate(s.mid):
            ch=c if c<9 else c+1;assert ch<16;ev+=[(0,0,mido.Message('program_change',channel=ch,program=p)),(0,0,mido.Message('control_change',channel=ch,control=10,value=pan)),(0,0,mido.Message('control_change',channel=ch,control=91,value=58))]
            for n in ns:
                b,m,d=n[:3];w=int(np.clip((n[3] if len(n)>3 else 1)*v*rng.uniform(.95,1.05),1,127));a=int(b*480+rng.integers(0,7));ev+=[(a,2,mido.Message('note_on',channel=ch,note=int(m),velocity=w)),(a+int(d*480*.97),1,mido.Message('note_off',channel=ch,note=int(m)))]
        ev.sort(key=lambda e:(e[0],e[1]));TR.append(mido.MetaMessage('set_tempo',tempo=mido.bpm2tempo(BPM)));q=0
        for a,_,m in ev: TR.append(m.copy(time=a-q));q=a
        f=f'{TMP}/{os.path.basename(out)}';t.save(f+'.mid');subprocess.run(['fluidsynth','-ni','-q','-g','.7','-r',str(SR),'-F',f+'.o.wav',SF,f+'.mid'],check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
        o,_=sf.read(f+'.o.wav');o=o[:s.L];x=np.zeros((s.L,2));x[:len(o)]+=o*orch/max(1e-6,np.abs(o).max())*.75
        # shared hall for the synthesised instruments
        n=int(1.9*SR);tt=np.arange(n)/SR;ir=rng.normal(size=(n,2))*np.exp(-tt*3.6)[:,None];ir=sosfilt(butter(1,[250,5200],'band',fs=SR,output='sos'),ir,axis=0);ir/=np.sqrt((ir**2).sum(0));j=s.jp;wet=np.stack([fftconvolve(j[:,k],ir[:,k])[:s.L] for k in(0,1)],1);j=j+wet*.20;x+=j/max(1e-6,np.abs(j).max())*.72*jp
        if loop: E=int(s.bars*4*BT*SR);y=x[:E].copy();r=x[E:];y[:len(r)]+=r[:E];x=y
        x=sosfilt(butter(2,32,'high',fs=SR,output='sos'),x,axis=0);env=np.sqrt(lfilter([.0006],[1,-.9994],(x**2).mean(1)));g=np.minimum(1,(.20/np.maximum(env,1e-4))**.45);x*=g[:,None];x=np.tanh(x/np.abs(x).max()*1.25);x*=peak/np.abs(x).max();sf.write(f+'.wav',x,SR);return f+'.wav',x
# ---- material. D yo scale (D E G A B): a skipping "counting" motif that climbs 1-2-3 then turns
D,E_,G,A_,B=62,64,67,69,71
M1=[(0,D,1),(1,E_,1),(2,G,1.5),(3.5,A_,.5),(4,B,1.5),(5.5,A_,.5),(6,G,2)]
M2=[(0,A_,1),(1,B,.5),(1.5,D+12,1.5),(3,B,1),(4,A_,1),(5,G,.5),(5.5,E_,.5),(6,D,2)]
M3=[(0,D+12,1.5),(1.5,E_+12,.5),(2,D+12,1),(3,B,1),(4,A_,1),(5,B,1),(6,D+12,2)]
M4=[(0,E_+12,1),(1,D+12,1),(2,B,1),(3,A_,1),(4,G,1),(5,A_,1),(6,D,2)]
sh=lambda n,b,t=0,v=1:[(x[0]+b,x[1]+t,x[2],(x[3] if len(x)>3 else 1)*v) for x in n]
CH=dict(G=(43,59,62,67),D=(38,57,62,66),Em=(40,59,64,67),C=(36,60,64,67),Bm=(47,59,62,66),A=(45,57,61,64),Am=(45,57,60,64))
def pad(cs,b,d=4.,v=1.): return [(b+i*d,m,d,v) for i,c in enumerate(cs) for m in CH[c][1:]]
def bass(cs,b,d=4.,v=1.): return [(b+i*d,CH[c][0],d,v) for i,c in enumerate(cs)]
def ost(cs,b,pat=(0,1,2,1,3,1,2,1),st=.5,oct=0,v=1.): return [(b+4*i+j*st,CH[c][pat[j%len(pat)]]+oct+(12 if pat[j%len(pat)]==0 else 0),st,v*(1 if j%4==0 else .78)) for i,c in enumerate(cs) for j in range(int(4/st))]
def matsuri(s,b,bars,v=1.,big=True):
    for i in range(bars):
        q=b+4*i
        for x,w in((0,1),(1.5,.6),(2,.85),(3,.7),(3.5,.55)): s.put(naga(.55*w*v),q+x,-.15)
        for x in np.arange(0,4,.5): s.put(shime(.34*v*(1 if x%1==0 else .6)),q+x,.35)
        if i%2: [s.put(shime(.3*v),q+3+k*.25,.35) for k in range(4)]
        for x in(0,2.5): s.put(kane(.25*v),q+x,.5)
        if big and i%2==0: s.put(odaiko(.95*v),q,0)
def kline(s,n,v=.42,t=0,pan=-.3,inst=koto,**k): [s.put(inst(x[1]+t,v*(x[3] if len(x)>3 else 1),**k),x[0],pan) for x in n]
def arp(s,cs,b,v=.26,pan=.25,t=12): kline(s,[(b+4*i+j*.5,CH[c][[1,2,3,2,1,3,2,3][j]]+t,1,1 if j%2==0 else .75) for i,c in enumerate(cs) for j in range(8)],v,0,pan)
def gliss(s,b,up=True,v=.22): 
    n=[50,52,55,57,59,62,64,67,69,71,74,76,79,81,83,86];n=n if up else n[::-1];[s.put(koto(m,v*(.6+.4*i/16),1.6),b+i*.0625*1.3,-.5+i/16) for i,m in enumerate(n)]
def opening():
    s=Song(23);b=lambda k:4*k
    # 0-3 station: morning koto, breath of strings, the town unfolds
    kline(s,[(0,50,2),(0,57,2,.8),(1,62,2),(2,64,1),(3,67,2)],.5);arp(s,['G','D','Em','C'],b(0)+.0,.18);gliss(s,b(1)-.8);[s.put(fuchi(.4),b(1)+x,.3) for x in(0,1,1.5,2,3,3.25,3.5)];[s.put(fuchi(.5),b(2)+x*.5,.3) for x in range(8)]
    for j in range(16): s.put(naga(.14+.032*j),b(3)+j*.25,-.1)
    s.put(odaiko(.6),b(1));s.put(odaiko(.75),b(2));s.put(odaiko(.85),b(3))
    st=pad(['G','D','Em','C'],0,4,.62);cel=bass(['G','D','Em','C'],0,4,.7);fl=sh(M1[:4],b(1),12,.8)+[(b(1)+4,B+12,4,.8)];hn=[(b(3),62,2),(b(3)+2,64,1),(b(3)+3,66,1)];hp=ost(['Em','C'],b(2),oct=12,v=.6);br=[];tb=[];cy=[];pz=[];ob=[];gl=[];hv=[];tim=[(b(3)+j*.25,43,.25,.3+.045*j) for j in range(16)]
    gliss(s,b(4)-1.1)
    # 4-6 spring: koto + flute dance
    k=b(4);kline(s,sh(M1,k)+sh(M2[:5],k+8,0),.5);kline(s,sh(M1,k,12,.5)+sh(M2[:5],k+8,12,.5),.3,0,.3);fl+=sh(M1,k,12)+sh(M2[:5],k+8,12);st+=pad(['G','C','D'],k,4,.6);pz+=ost(['G','C','D'],k,v=.8);cel+=bass(['G','C','D'],k,4,.7);matsuri(s,k,3,.55,True);gliss(s,b(7)-1.1)
    # 7-9 summer: shamisen drives the tram, horns
    k=b(7);dr=[(k+i*.5,[62,62,69,62,67,69,71,67][i%8]+(0 if i<8 else 2 if i<16 else 5)-0,.5,1 if i%4==0 else .7) for i in range(24)];kline(s,dr,.44,0,-.2,shami);kline(s,sh(M3,k,-12)+sh(M4[:4],k+8,-12),.4,12,.15,shami);matsuri(s,k,3,.85);hn+=sh(M3,k,-12+12*0,.95)+sh(M4[:4],k+8,-12,.95);br+=sh(M3,k,0,.7)+sh(M4[:4],k+8,0,.7);st+=pad(['Bm','G','A'],k,4,.8);cel+=ost(['Bm','G','A'],k,(0,0,0,0,0,0,0,0),v=.8)
    # 10-12 autumn: broad oboe & cello
    k=b(10);s.put(odaiko(.6),k);ob+=[(k,B,2),(k+2,A_,1),(k+3,G,1),(k+4,E_,3),(k+7,G,1),(k+8,A_,2),(k+10,B,.75),(k+10.75,A_,.25),(k+11,G,1)];cel+=[(k,52,4),(k+4,48,4),(k+8,50,4)]+[(k+2,59,2,.8),(k+6,55,2,.8),(k+10,57,2,.8)];st+=pad(['Em','C','D'],k,4,.62);arp(s,['Em','C','D'],k,.30,-.25,0);hp+=ost(['Em','C','D'],k,oct=12,v=.5);[s.put(kane(.16),k+x,.5) for x in(0,4,8)]
    # 13-15 winter: celesta, harmonics, soft drum
    k=b(13);gl+=sh(M1,k,24,.9)+sh([(0,A_,1),(1,B,1),(2,D+12,1),(3,E_+12,1)],k+8,12,.9);kline(s,sh(M1,k,12,.6),.32,0,.3);hv+=pad(['Em','Bm','C'],k,4,.75);st+=[(q[0],q[1]+12,q[2],q[3]*.7) for q in pad(['Em','Bm','C'],k,4,.7)];cel+=bass(['Em','Bm','C'],k,4,.55);[s.put(naga(.10+.028*j),k+8+j*.25,0) for j in range(16)];[s.put(shime(.12+.02*j),k+8+j*.25,.3) for j in range(16)];tim+=[(k+8+j*.25,45,.25,.25+.05*j) for j in range(16)];gliss(s,b(16)-1.1,True,.3)
    # 16-22 sea & island: everyone
    k=b(16);tune=sh(M1,k)+sh(M3,k+8)+sh(M4,k+16);cs=['G','D','Em','C','G','D'];br+=tune+[(x[0],x[1]-5 if x[1]%12 in(2,9) else x[1]-4,x[2],.7) for x in tune if x[2]>=1];hn+=[(x[0],x[1]-12,x[2],1) for x in tune];st+=[(x[0],x[1]+12,x[2],1.) for x in tune]+pad(cs,k,4,.9);cel+=ost(cs,k,(0,0,0,0,0,0,0,0),v=.9);tb+=bass(cs,k,4,.9);fl+=ost(cs,k,(1,2,3,2,1,2,3,2),.5,24,.6);matsuri(s,k,5,1.);kline(s,ost(cs[:5],k,(0,2,3,2,1,2,3,2),.5,0,1),.34,0,-.35,shami);kline(s,tune,.5,12,.3);cy+=[(k,49,3),(k+8,49,3,.8),(k+16,49,3)]
    [s.put(naga(.2+.04*j),k+20+j*.25,0) for j in range(12)];[s.put(odaiko(.9),k+20+x) for x in(0,1.5)]
    k=b(22);
    for q,m in((0,1),): 
        fin=[(k,43,4),(k,50,4),(k,59,4),(k,62,4),(k,67,4),(k,71,4),(k,74,4)];st+=fin;br+=[(k,m_,3.5) for m_ in(62,67,71,74)];hn+=[(k,m_,3.5) for m_ in(55,59,62)];tb+=[(k,43,3.5),(k,31,3.5)];cel+=[(k,43,4)];s.put(odaiko(1.1),k);gliss(s,k,True,.35);kline(s,[(k+1.5,86,3),(k+1.75,79,3),(k+2,91,3)],.3);cy+=[(k,49,4)];tim+=[(k,43,3)]
    s.o(48,st,82,58);s.o(42,cel,88,78);s.o(73,fl,88,52);s.o(60,hn,92,44);s.o(56,br,84,74);s.o(57,tb,88,82);s.o(46,hp,80,30);s.o(45,pz,84,60);s.o(68,ob,92,68);s.o(8,gl,96,50);s.o(52,hv,64,64);s.o(47,tim,96,64)
    return s.render('opening',orch=1.,jp=.95)
def bgm():
    s=Song(32);A8=['G','C','D','G','Em','C','D','G'];B8=['C','G','Am','D','C','G','D','G'];st=[];ce=[];fl=[];pz=[];cl=[];gl=[];hn=[];tune=sh(M1,0)+sh(M2,8)+sh(M1,16)+sh(M4,24)
    for r,cs in enumerate((A8,A8,B8,A8)):
        k=32*r;pz+=ost(cs,k,v=.75);ce+=bass(cs,k,4,.7);matsuri(s,k,8,[.32,.42,.36,.5][r],r!=2)
        if r in(0,1,3): kline(s,sh(tune,k),.46 if r!=1 else .34);
        if r==1: fl+=sh(tune,k,12,.8);arp(s,cs,k,.16)
        if r==2: fl+=sh(M3,k,12,.7)+sh(M4,k+16,12,.7);kline(s,sh(M3,k+8)+sh(M2,k+24),.42,0,-.2,shami);st+=pad(cs,k,4,.6);gl+=sh(M3,k+8,12,.5)
        if r==3: kline(s,ost(cs,k,(0,2,3,2,1,2,3,2)),.22,0,.3,shami);cl+=sh(tune,k,0,.8);fl+=sh(tune,k,12,.7);st+=pad(cs,k,4,.6);hn+=bass(cs,k,4,.5)
        gliss(s,k+30.9,v=.14)
    s.o(48,st,64);s.o(42,ce,76,78);s.o(73,fl,80,50);s.o(45,pz,78,60);s.o(71,cl,76,74);s.o(9,gl,70);s.o(60,hn,70,44);return s.render('bgm',.8,True,.8,1.)
def boss():
    s=Song(16);cs=['Em','Em','C','D','Em','Am','Bm','Em']*2;m=lambda t:sh([(0,E_,1),(1,G,1),(2,A_,1.5),(3.5,B,.5),(4,A_,1),(5,G,1),(6,E_,2)],t);n=lambda t:sh([(0,B,1),(1,D+12,1),(2,E_+12,1.5),(3.5,D+12,.5),(4,B,1),(5,A_,1),(6,E_,2)],t);t=m(0)+n(8)+m(16)+n(24)+n(32)+m(40)+n(48)+m(56);matsuri(s,0,16,.62);[s.put(odaiko(.7),4*i+2.5) for i in range(16)];kline(s,t,.46,0,-.2,shami);kline(s,sh(t[len(t)//2:],0),.36,12,.3);kline(s,ost(cs,0,(0,0,1,0,2,0,1,0)),.2,0,.35,shami)
    s.o(48,pad(cs,0,4,.7)+[(x[0],x[1],x[2],.8) for x in t if x[0]>=32],72);s.o(42,ost(cs,0,(0,0,0,0,0,0,0,0)),84,78);s.o(60,[(x[0],x[1]-12,x[2],.9) for x in t if x[0]>=32]+bass(cs,0,4,.5),80,44);s.o(57,bass(cs,0,4,.8),74,82);s.o(47,[(4*i+x,40,.5) for i in range(16) for x in(0,2.5)],76);return s.render('boss',.8,True,.85,1.)
if __name__=='__main__':
    O=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','enoshima','data')
    for f in(opening,bgm,boss):
        if len(sys.argv)>1 and f.__name__ not in sys.argv[1:]: continue
        w,x=f();print(f.__name__,len(x)/SR,'rms',np.sqrt((x**2).mean()).round(3),'per 2s',np.sqrt((x[:len(x)//88200*88200]**2).mean(1).reshape(-1,88200).mean(1)).round(2).tolist())
        if f.__name__!='opening': subprocess.run(['ffmpeg','-v','error','-y','-i',w,'-b:a','128k',f'{O}/{f.__name__}.mp3'],check=True)
