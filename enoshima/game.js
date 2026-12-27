import * as T from './three.module.min.js';
const $=i=>document.getElementById(i),D='data/',rnd=(a=1,b)=>b===undefined?Math.random()*a:a+Math.random()*(b-a),ri=(a,b)=>Math.floor(rnd(a,b+1)),cl=(x,a=0,b=1)=>Math.min(b,Math.max(a,x)),mix=(a,b,t)=>a+(b-a)*t,pick=a=>a[ri(0,a.length-1)],shuf=a=>{for(let i=a.length-1;i>0;i--){const j=ri(0,i);[a[i],a[j]]=[a[j],a[i]]}return a};
const V=(x=0,y=0,z=0)=>new T.Vector3(x,y,z),ease=t=>t*t*(3-2*t);
/* ---------- save (own key only) */
const KEY='enoshima_progress_v1';let save={open:1,star:[0,0,0,0,0],lv:0};try{save={...save,...JSON.parse(localStorage.getItem(KEY)||'{}')}}catch{}const store=()=>{try{localStorage.setItem(KEY,JSON.stringify(save))}catch{}};
/* ---------- stages: season = compass direction from Fujisawa station */
const ST=[
 {n:'はる',d:'ひがし',pl:'かしおがわ',f:'sakura',nm:'さくらだま',sky:['#5fb7ea','#bfe6f5','#ffe9ef'],fog:'#e9e6ee',sun:'#fff0d8',c:'#ff8fb3',p:'petal',m:[755,520]},
 {n:'なつ',d:'みなみ',pl:'えのでんの まち',f:'kurage',nm:'くらげだま',sky:['#2f9fe6','#8fd6f5','#e2f7f6'],fog:'#d4eef2',sun:'#fff3cf',c:'#28a7d8',p:'glint',m:[590,850]},
 {n:'あき',d:'にし',pl:'ひきじがわ',f:'kuri',nm:'いがだま',sky:['#5a9bd0','#f6d9a8','#ffc98a'],fog:'#f2d9b8',sun:'#ffdfae',c:'#e07b2e',p:'leaf',m:[215,560]},
 {n:'ふゆ',d:'きた',pl:'ゆぎょうじ',f:'yuki',nm:'ゆきだま',sky:['#7fa9cf','#cfe0ee','#f3f3f7'],fog:'#e6edf5',sun:'#ffeedd',c:'#6f8fb8',p:'snow',m:[690,215]},
 {n:'なつの うみ',d:'みなみの はし',pl:'えのしま',f:'kurage',nm:'くらげだま',sky:['#1f8fe0','#86d2f3','#fff1d2'],fog:'#cfeaf1',sun:'#fff1c9',c:'#e4492f',p:'glint',m:[535,1440]}];
const KZ=['ぜろ','いち','に','さん','よん','ご','ろく','なな','はち','きゅう','じゅう'];
const CNT=['','ひとつ','ふたつ','みっつ','よっつ','いつつ','むっつ','ななつ','やっつ','ここのつ','とお'];
/* ---------- audio: music files + synthesised drum / koto effects + system voice */
let AC,mg,sg,bufs={},cur,mute=false;
function audio(){if(AC){AC.resume();return}try{AC=new(window.AudioContext||webkitAudioContext)();const c=AC.createDynamicsCompressor();c.connect(AC.destination);mg=AC.createGain();mg.gain.value=.5;mg.connect(c);sg=AC.createGain();sg.gain.value=.8;sg.connect(c);for(const k of['bgm','boss'])fetch(D+k+'.mp3').then(r=>r.ok?r.arrayBuffer():Promise.reject()).then(b=>AC.decodeAudioData(b)).then(b=>{bufs[k]=b;if(want===k){want=null;music(k)}}).catch(()=>{})}catch{}}
let want=null;
function music(k){if(want===k)return;want=k;if(!AC)return;if(cur){const o=cur;o.g.gain.setTargetAtTime(0,AC.currentTime,.25);setTimeout(()=>o.s.stop(),1500);cur=null}if(!k||!bufs[k])return;const s=AC.createBufferSource(),g=AC.createGain();s.buffer=bufs[k];s.loop=true;s.loopEnd=bufs[k].duration-.05;g.gain.value=1;s.connect(g).connect(mg);s.start();cur={s,g}}
function tone(f,t0,d,v,type='triangle',f2){if(!AC||mute)return;const t=AC.currentTime+t0,o=AC.createOscillator(),g=AC.createGain();o.type=type;o.frequency.setValueAtTime(f,t);if(f2)o.frequency.exponentialRampToValueAtTime(f2,t+d);g.gain.setValueAtTime(0,t);g.gain.linearRampToValueAtTime(v,t+.004);g.gain.exponentialRampToValueAtTime(.0006,t+d);o.connect(g).connect(sg);o.start(t);o.stop(t+d+.05)}
let nz;function noise(t0,d,v,f,q=1,f2){if(!AC||mute)return;if(!nz){nz=AC.createBuffer(1,AC.sampleRate,AC.sampleRate);const a=nz.getChannelData(0);for(let i=0;i<a.length;i++)a[i]=Math.random()*2-1}const t=AC.currentTime+t0,s=AC.createBufferSource(),b=AC.createBiquadFilter(),g=AC.createGain();s.buffer=nz;b.type='bandpass';b.frequency.setValueAtTime(f,t);if(f2)b.frequency.exponentialRampToValueAtTime(f2,t+d);b.Q.value=q;g.gain.setValueAtTime(v,t);g.gain.exponentialRampToValueAtTime(.0005,t+d);s.connect(b).connect(g).connect(sg);s.start(t,rnd(.5),d+.05)}
const P5=[293.66,329.63,392,440,493.88,587.33,659.26,783.99,880,987.77,1174.7];
const koto=(i,t=0,v=.22)=>{const f=P5[cl(i,0,10)];tone(f,t,1.1,v,'triangle');tone(f*2.003,t,.5,v*.35,'sine');noise(t,.03,v*.6,f*4,2)};
const sfx={throw:()=>noise(0,.22,.35,700,1.2,2200),hit:n=>{tone(150,0,.28,.8,'sine',62);noise(0,.07,.5,1400,.8);koto(1+n,.02)},bonk:()=>{tone(330,0,.16,.2,'sine',210);tone(250,.14,.25,.2,'sine',150)},ok:()=>[2,4,5,7,10].forEach((n,i)=>koto(n,i*.085,.24)),drum:()=>{[0,.16,.32,.44,.52].forEach((t,i)=>{tone(120+i*9,t,.35,.7,'sine',55);noise(t,.05,.25,900)})},shell:()=>{koto(8,0,.18);koto(10,.07,.18)},plop:()=>noise(0,.18,.25,420,1,160),boom:()=>{tone(90,0,.9,.6,'sine',36);noise(.02,.9,.35,500,.5,120)}};
let voice;const getV=()=>{try{voice=speechSynthesis.getVoices().filter(v=>/ja/i.test(v.lang)).sort((a,b)=>/enhanced|premium|kyoko|o-ren|google/i.test(b.name)-/enhanced|premium|kyoko|o-ren|google/i.test(a.name))[0]}catch{}};getV();try{speechSynthesis.onvoiceschanged=getV}catch{}
function speak(t,cut=true,rate=.98){if(mute)return;try{if(cut)speechSynthesis.cancel();const u=new SpeechSynthesisUtterance(t.replace(/<[^>]+>/g,''));u.lang='ja-JP';u.rate=rate;u.pitch=1.22;if(voice)u.voice=voice;if(mg&&AC){mg.gain.setTargetAtTime(.24,AC.currentTime,.1);u.onend=u.onerror=()=>mg.gain.setTargetAtTime(mute?0:.5,AC.currentTime,.3)}speechSynthesis.speak(u)}catch{}}
/* ---------- renderer */
const R=new T.WebGLRenderer({canvas:$('gl'),antialias:true,powerPreference:'high-performance'});let dpr=Math.min(devicePixelRatio||1,2);R.setPixelRatio(dpr);R.shadowMap.enabled=true;R.shadowMap.type=T.PCFSoftShadowMap;R.toneMapping=T.NeutralToneMapping;R.toneMappingExposure=1.04;
const S=new T.Scene(),C=new T.PerspectiveCamera(58,1,.5,7000);S.fog=new T.Fog('#e9e6ee',160,1500);
const hemi=new T.HemisphereLight('#dff0ff','#d9c9aa',2.0),sun=new T.DirectionalLight('#fff0d8',3.1);S.add(hemi,sun,sun.target);sun.castShadow=true;sun.shadow.mapSize.set(2048,2048);sun.shadow.bias=-.0006;sun.shadow.normalBias=.5;const sc=sun.shadow.camera;sc.left=-95;sc.right=95;sc.top=95;sc.bottom=-95;sc.near=10;sc.far=420;const SUN=V(-.62,.72,.42).normalize();
function size(){const w=innerWidth,h=innerHeight;R.setSize(w,h,false);C.aspect=w/h;C.fov=C.aspect<1?mix(66,56,cl((C.aspect-.45)/.55)):50;C.updateProjectionMatrix()}addEventListener('resize',size);size();
/* sky */
const skyU={a:{value:new T.Color()},b:{value:new T.Color()},c:{value:new T.Color()},s:{value:SUN},t:{value:0}};
const NOISE=`float h(vec2 p){p=fract(p*vec2(123.34,456.21));p+=dot(p,p+45.32);return fract(p.x*p.y);}float n(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x),f.y);}`;
const sky=new T.Mesh(new T.SphereGeometry(5000,32,20),new T.ShaderMaterial({side:T.BackSide,depthWrite:false,fog:false,uniforms:skyU,vertexShader:'varying vec3 d;void main(){d=position;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',fragmentShader:NOISE+`varying vec3 d;uniform vec3 a,b,c,s;uniform float t;
float fb(vec2 p){return n(p)*.55+n(p*2.1+7.)*.28+n(p*4.3+3.)*.17;}
void main(){vec3 v=normalize(d);float y=max(v.y,0.);vec3 k=mix(c,b,smoothstep(0.,.16,y));k=mix(k,a,smoothstep(.12,.75,y));float g=max(dot(v,s),0.);k+=vec3(1.,.9,.7)*(pow(g,500.)*1.6+pow(g,14.)*.16);
if(v.y>.015){vec2 p=v.xz/(v.y+.22)*1.5+vec2(t*.006,0.);float q=fb(p);float e=smoothstep(.54,.58,q),e2=smoothstep(.54,.60,fb(p+s.xz*.07));vec3 cw=mix(vec3(1.),mix(b,vec3(.86,.89,.95),.6),e2*.75);k=mix(k,cw,e*smoothstep(.02,.16,v.y)*.94);}
gl_FragColor=vec4(k,1.);
#include <colorspace_fragment>
}`}));sky.renderOrder=-10;S.add(sky);
/* water: shore distance drives colour and foam, sky/sun drive the glitter */
const waters=[];
function waterMat(shore,size,sea){const m=new T.ShaderMaterial({transparent:false,fog:true,uniforms:T.UniformsUtils.merge([T.UniformsLib.fog,{t:{value:0},sz:{value:new T.Vector2(...size)},sun:{value:SUN.clone()},hi:{value:new T.Color()},lo:{value:new T.Color()},sea:{value:sea?1:0},deep:{value:new T.Color(sea?'#0f5f93':'#1f6f86')},shal:{value:new T.Color(sea?'#3cc0c4':'#58b4ad')}}]),
vertexShader:`varying vec3 w;varying vec2 l;
#include <fog_pars_vertex>
void main(){l=position.xz;vec4 q=modelMatrix*vec4(position,1.);w=q.xyz;vec4 mvPosition=viewMatrix*q;gl_Position=projectionMatrix*mvPosition;
#include <fog_vertex>
}`,fragmentShader:NOISE+`varying vec3 w;varying vec2 l;uniform sampler2D sh;uniform float t,sea;uniform vec2 sz;uniform vec3 sun,hi,lo,deep,shal;
#include <fog_pars_fragment>
float ht(vec2 p){return n(p*.11+vec2(t*.22,t*.1))*1.5+n(p*.27-vec2(t*.33,-t*.2))*.75+n(p*.75+vec2(-t*.5,t*.6))*.26;}
void main(){vec2 uv=l/sz+.5;uv.y=1.-uv.y;float d=100.,op=sea;if(uv.x>0.&&uv.x<1.&&uv.y>0.&&uv.y<1.){vec4 q=texture2D(sh,uv);d=q.r*100.-20.;op=sea*q.g;}
vec3 vd=cameraPosition-w;float D=length(vd);vd/=D;float lod=1./(1.+D*.012);
float e=.45+D*.004;vec2 p=l;float h0=ht(p);vec3 N=normalize(vec3(-(ht(p+vec2(e,0.))-h0)/e*.42*lod,1.,-(ht(p+vec2(0.,e))-h0)/e*.42*lod));
float fr=.03+.97*pow(1.-max(dot(N,vd),0.),5.);vec3 r=reflect(-vd,N);vec3 rc=mix(lo,hi,smoothstep(0.,.55,max(r.y,0.)));
vec3 k=mix(shal,deep,smoothstep(0.,mix(16.,75.,sea),d));k*=.86+.2*(h0-.9);k+=shal*.10*smoothstep(1.3,2.,h0)*lod;
k=mix(k,rc,clamp(fr,0.,.85));float gl=pow(max(dot(r,sun),0.),220.);k+=vec3(1.,.95,.8)*gl*1.5*lod;
float wob=n(l*.07+t*.1)*7.+n(l*.33-t*.12)*2.2;float f=0.;float lace=smoothstep(.30,.62,n(l*.85+vec2(t*.12,-t*.1))*.6+n(l*2.3-t*.15)*.4);
if(op>.02){for(int i=0;i<2;i++){float q=fract(t*.085+float(i)*.5);float x=mix(24.,1.5,q);float w1=mix(.7,2.2,q);float s1=smoothstep(w1,0.,abs(d+wob*.7-4.-x));f=max(f,s1*sin(q*3.1416)*mix(.35,.85,lace));float bk=d+wob*.7-4.-x;f=max(f,smoothstep(7.,0.,bk)*step(0.,bk)*lace*.30*q*(1.-q)*4.);}f=max(f,smoothstep(2.6,.4,d+wob*.25-.8)*mix(.5,1.,lace));f*=op;}
f=max(f,(1.-op)*smoothstep(1.5,.2,d+n(l*.9+t*.2)*1.2-.4)*.5*lace);
k=mix(k,vec3(1.),clamp(f,0.,1.)*.88);gl_FragColor=vec4(k,1.);
#include <tonemapping_fragment>
#include <colorspace_fragment>
#include <fog_fragment>
}`});m.uniforms.sh={value:shore};waters.push(m);return m}
/* ---------- packed geometry */
const lin=new Float32Array(256).map((_,i)=>{const c=i/255;return c<=.04045?c/12.92:((c+.055)/1.055)**2.4});
async function pack(n){const j=await(await fetch(D+n+'.json')).json(),b=await(await fetch(D+n+'.bin')).arrayBuffer();j.g={};for(const k in j.geo){const e=j.geo[k],g=new T.BufferGeometry(),q=new Int16Array(b,e.p,e.n*4),c=new Uint8Array(b,e.c,e.n*4),p=new Float32Array(e.n*3),v=new Float32Array(e.n*3);for(let i=0;i<e.n;i++)for(let a=0;a<3;a++){p[i*3+a]=q[i*4+a]*e.sc+e.mid[a];v[i*3+a]=lin[c[i*4+a]]}g.setAttribute('position',new T.BufferAttribute(p,3));g.setAttribute('color',new T.BufferAttribute(v,3));if(e.nr!==undefined){const m=new Int8Array(b,e.nr,e.n*4),r=new Float32Array(e.n*3);for(let i=0;i<e.n;i++)for(let a=0;a<3;a++)r[i*3+a]=m[i*4+a]/127;g.setAttribute('normal',new T.BufferAttribute(r,3))}g.setIndex(new T.BufferAttribute(e.w==2?new Uint16Array(b,e.ix,e.i):new Uint32Array(b,e.ix,e.i),1));g.computeBoundingSphere();j.g[k]=g}return j}
const mFlat=new T.MeshLambertMaterial({vertexColors:true,flatShading:true}),mSm=new T.MeshStandardMaterial({vertexColors:true,roughness:.62}),mLeaf=new T.MeshLambertMaterial({vertexColors:true,side:T.DoubleSide});
mLeaf.onBeforeCompile=s=>{s.uniforms.t=uT;s.vertexShader='uniform float t;\n'+s.vertexShader.replace('#include <begin_vertex>','vec3 transformed=position;\n#ifdef USE_INSTANCING\nfloat ph=instanceMatrix[3][0]*.13+instanceMatrix[3][2]*.17;float k=position.y*position.y;transformed.x+=sin(t*1.5+ph+position.z*3.)*.022*k;transformed.z+=cos(t*1.9+ph+position.x*3.)*.018*k;transformed.y+=sin(t*3.1+ph+position.x*17.)*.006*k;\n#endif')};
const uT={value:0};
let CA,FAR,W=null;const geo=k=>CA.g[k],mesh=(k,m=mSm,sh=true)=>{const o=new T.Mesh(geo(k),m);o.castShadow=sh;return o};
/* ---------- world per stage */
const TL=new T.TextureLoader(),tex=u=>new Promise((r,j)=>TL.load(u,r,undefined,j));
async function world(i){const j=await pack('s'+(i+1)),[im,sh]=await Promise.all([tex(D+`s${i+1}.jpg`),tex(D+`s${i+1}_shore.png`)]);im.colorSpace=T.SRGBColorSpace;im.anisotropy=8;im.generateMipmaps=true;
 if(W){S.remove(W.g);W.g.traverse(o=>{if(o.isInstancedMesh)o.dispose()});W.own.forEach(x=>x.dispose())}waters.length=0;
 const g=new T.Group(),own=[im,sh],[sx,sz]=j.size,A=ST[i];
 const gg=j.g.ground,p=gg.attributes.position,uv=new Float32Array(p.count*2);for(let k=0;k<p.count;k++){uv[k*2]=p.getX(k)/sx+.5;uv[k*2+1]=.5-p.getZ(k)/sz}gg.setAttribute('uv',new T.BufferAttribute(uv,2));gg.computeVertexNormals();const gM=new T.MeshLambertMaterial({map:im});gM.onBeforeCompile=q=>{q.vertexShader='varying vec2 gp;\n'+q.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\ngp=position.xz;');q.fragmentShader='varying vec2 gp;\n'+NOISE+'\n'+q.fragmentShader.replace('#include <map_fragment>',`vec2 wb=(vec2(n(gp*1.7),n(gp*1.7+9.))-.5)*.9/vec2(${sx.toFixed(1)},${sz.toFixed(1)});vec4 tx=texture2D(map,vMapUv+wb);float gr=clamp((tx.g-max(tx.r*.86,tx.b))*5.,0.,1.);float fd=1./(1.+length(vViewPosition)*.02);float q1=n(gp*2.3),q2=n(gp*7.+3.),q3=n(gp*.35+5.);tx.rgb*=1.+((q1-.5)*.16+(q2-.5)*.14*fd+(q3-.5)*.12);tx.rgb=mix(tx.rgb,tx.rgb*vec3(.80,.93,.70),gr*fd*smoothstep(.52,.66,n(gp*vec2(3.1,3.7)+q3*4.)));diffuseColor*=tx;`)};const gm=new T.Mesh(gg,gM);gm.receiveShadow=true;g.add(gm);own.push(gm.material);
 const wu=m=>{m.uniforms.hi.value.set(A.sky[0]);m.uniforms.lo.value.set(A.sky[2]);return m};
 if(j.g.river)g.add(new T.Mesh(j.g.river,wu(waterMat(sh,j.size,false))));
 if(i==1||i==4){const s=new T.PlaneGeometry(12000,12000,1,1).rotateX(-Math.PI/2);const o=new T.Mesh(s,wu(waterMat(sh,j.size,true)));o.position.y=.35;g.add(o);own.push(s)}
 for(const k in j.g){if(k[0]=='h'||k=='bridge'||k=='track'){const o=new T.Mesh(j.g[k],mFlat);o.castShadow=o.receiveShadow=true;g.add(o)}own.push(j.g[k])}
 const f=new T.Group();f.position.set(-j.center[0],-1.5,j.center[1]);for(const k of['far','blocks']){const G=FAR.g[k],q=G.attributes.position,ix=G.index.array,out=[],st=k=='blocks'?30:3,ins=k=='blocks'?0:40;for(let a=0;a<ix.length;a+=3){let n=0;for(let e=0;e<3;e++){const x=q.getX(ix[a+e])-j.center[0],z=q.getZ(ix[a+e])+j.center[1];n+=Math.abs(x)<sx/2-ins&&Math.abs(z)<sz/2-ins}if(n<3)out.push(ix[a],ix[a+1],ix[a+2])}const c=new T.BufferGeometry();c.setAttribute('position',q);c.setAttribute('color',G.attributes.color);c.setIndex(out);c.computeBoundingSphere();f.add(new T.Mesh(c,mFlat))}g.add(f);
 // trees, chunked so that the frustum can drop them
 const path=new T.CatmullRomCurve3(j.path.map(q=>V(...q))),len=path.getLength();path.arcLengthDivisions=600;const b={},m4=new T.Matrix4(),q4=new T.Quaternion(),up=V(0,1,0);
 j.trees.forEach((t,n)=>{const k=[t[6]?'t_':'f_',j.kinds[t[0]],n%2,'|',Math.round(t[1]/170),Math.round(t[3]/170)].join('');(b[k]??=[]).push(t)});
 for(const k in b){const G=geo(k.split('|')[0]),o=new T.InstancedMesh(G,mLeaf,b[k].length);b[k].forEach((t,n)=>o.setMatrixAt(n,m4.compose(V(t[1],t[2],t[3]),q4.setFromAxisAngle(up,t[5]),V(t[4],t[4],t[4]))));o.castShadow=k[0]=='t';o.computeBoundingSphere();g.add(o)}
 W={g,own,path,len,i,j,ex:[]};
 for(const m of j.marks){const o=mesh(m.k,mFlat);o.position.set(...m.p);o.rotation.y=m.r*Math.PI/180;o.scale.setScalar(m.s);o.receiveShadow=true;g.add(o);W[m.k]=o}
 if(i==1){for(let n=0;n<2;n++){const o=new T.Group();for(let c=0;c<2;c++){const q=mesh('train');q.scale.setScalar(1.35);q.userData.o=c*17;o.add(q)}g.add(o);W.ex.push({o,s:n?len*.75:90,v:n?-9:11,off:n?2.2:-0})}W.ex.pop()}
 if(i==4||i==1)for(let n=0;n<(i==4?9:0);n++){const o=mesh(n%2?'boat':'boat2');const a=[[-260,60],[-330,-120],[230,-60],[300,120],[-420,150],[360,-20],[-190,-10],[270,230],[-520,-60]][n];o.scale.setScalar(2.2);o.position.set(a[0]-70,.2,a[1]-230);o.rotation.y=n*1.3;g.add(o);W.ex.push({boat:o,k:n})}
 S.add(g);S.fog.color.set(A.fog);S.fog.near=i==4?320:170;S.fog.far=i==4?3600:1350;skyU.a.value.set(A.sky[0]);skyU.b.value.set(A.sky[1]);skyU.c.value.set(A.fog);sun.color.set(A.sun);hemi.color.set(A.sky[1]).lerp(new T.Color('#fff'),.55);hemi.groundColor.set(i==3?'#dfe6f2':'#cdbb98');setP(A.p)}
/* ---------- hero */
let H;function hero(){H=new T.Group();H.in=new T.Group();H.add(H.in);for(const k of['body','wingR','wingL','tail']){const m=mesh('hero_'+k),p=CA.geo['hero_'+k].piv;m.position.set(...p);H[k]=m;H.in.add(m)}H.bag=mesh('otedama');H.bag.scale.setScalar(1.15);H.bag.position.set(.62,.45,.3);H.in.add(H.bag);H.scale.setScalar(1.5);S.add(H);H.th=0;H.joy=0;H.fl=0}
/* ---------- floating numbers and speech plates */
const font="'Zen Maru Gothic','Hiragino Maru Gothic ProN',sans-serif",plates={};
function plate(n){if(plates[n])return plates[n];const c=document.createElement('canvas');c.width=c.height=256;const x=c.getContext('2d');x.translate(128,128);x.fillStyle='#0003';x.beginPath();x.roundRect(-104,-94,208,208,44);x.fill();x.fillStyle='#fff8e9';x.strokeStyle='#e4492f';x.lineWidth=13;x.beginPath();x.roundRect(-104,-108,208,208,44);x.fill();x.stroke();x.fillStyle='#24324a';x.textAlign='center';x.textBaseline='middle';x.font=`900 ${n>9?118:138}px ${font}`;x.fillText(n,0,-30);
 const r=n>5?2:1;for(let i=0;i<n;i++){const row=i<5?0:1,cnt=row?n-5:Math.min(5,n);x.fillStyle=row?'#2f7fd1':'#e4492f';x.beginPath();x.arc(((i%5)-(cnt-1)/2)*33,(r==2?(row?80:50):64),12,0,7);x.fill()}
 const t=new T.CanvasTexture(c);t.colorSpace=T.SRGBColorSpace;t.anisotropy=4;return plates[n]=new T.SpriteMaterial({map:t,fog:false,toneMapped:false})}
/* ---------- particles */
const PN=420,pg=new T.InstancedBufferGeometry();pg.setAttribute('position',new T.BufferAttribute(new Float32Array([-.5,-.5,0,.5,-.5,0,.5,.5,0,-.5,.5,0]),3));pg.setIndex([0,1,2,0,2,3]);{const a=new Float32Array(PN*4);for(let i=0;i<a.length;i++)a[i]=Math.random();pg.setAttribute('s',new T.InstancedBufferAttribute(a,4))}
const pU={t:uT,c:{value:V()},c1:{value:new T.Color()},c2:{value:new T.Color()},k:{value:0},on:{value:1}},pm=new T.Mesh(pg,new T.ShaderMaterial({uniforms:pU,transparent:true,depthWrite:false,side:T.DoubleSide,vertexShader:`attribute vec4 s;uniform float t,k;uniform vec3 c;varying vec2 u;varying float v,sh;
void main(){u=position.xy;v=s.w;vec3 b=vec3(60.,38.,60.);float sp=k==2.?1.6:2.6;vec3 p=s.xyz*b+vec3(sin(t*.7+s.w*40.)*2.+t*1.7,-t*(sp+s.w*1.5),cos(t*.6+s.x*30.)*2.);p=mod(p-c,b)-b*.5+c;float a=t*(1.+s.w*2.)+s.x*9.;float e=k==2.?0.:sin(a)*1.3;vec3 q=vec3(position.x*cos(a*.7)-position.y*sin(a*.7),position.x*sin(a*.7)+position.y*cos(a*.7),0.);q*=mix(.16,.32,s.y);q=vec3(q.x*cos(e),q.y,q.x*sin(e));sh=.82+.18*cos(e);vec4 m=viewMatrix*vec4(p,1.);float D=-m.z;m.xyz+=q;v=v;gl_Position=projectionMatrix*m;if(D<3.)gl_Position=vec4(2.,2.,2.,1.);}`,
fragmentShader:`varying vec2 u;varying float v,sh;uniform vec3 c1,c2;uniform float k;void main(){float r=length(u);if(k==0.){vec2 q=u;q.y+=.08;float d=length(q*vec2(1.35,1.))-.40+.13*exp(-abs(u.x)*22.)*step(0.,u.y);if(d>0.)discard;}else if(k==1.){float a=atan(u.y,u.x);if(r>.2+.26*pow(abs(cos(a*2.5)),.7))discard;}else if(r>.36)discard;gl_FragColor=vec4(mix(c1,c2,v)*sh,k==2.?.92:1.);
#include <colorspace_fragment>
}`}));pm.frustumCulled=false;S.add(pm);
function setP(p){pm.visible=p!='glint';pU.k.value={petal:0,leaf:1,snow:2}[p]||0;const c={petal:['#ffd6e4','#ff9fc0'],leaf:['#f08a2c','#c93a26'],snow:['#ffffff','#eaf4ff']}[p]||['#fff','#fff'];pU.c1.value.set(c[0]);pU.c2.value.set(c[1])}
const bits=[],bitG=new T.PlaneGeometry(.34,.34),bitM={};function burst(p,cols,n=22,v=7,life=.95,sz=1,grav=9){for(let i=0;i<n;i++){const c=pick(cols),m=new T.Mesh(bitG,bitM[c]??=new T.MeshBasicMaterial({color:c,side:T.DoubleSide,toneMapped:false,fog:false}));m.position.copy(p);m.scale.setScalar(sz*rnd(.6,1.4));const a=rnd(6.283),e=Math.acos(rnd(-1,1));S.add(m);bits.push({m,v:V(Math.sin(e)*Math.cos(a),Math.cos(e),Math.sin(e)*Math.sin(a)).multiplyScalar(v*rnd(.55,1.1)),t:0,l:life*rnd(.7,1.2),g:grav,r:rnd(-9,9),s:m.scale.x})}}
/* ---------- targets */
const act=[];
class Tgt{constructor(k,o={}){this.k=k;Object.assign(this,{v:null,sz:2.3,ph:rnd(9),t:0,st:'in'},o);const g=this.g=new T.Group();this.b=new T.Group();g.add(this.b);
  if(k=='shell'){const m=mesh('otedama');this.b.add(m)}else{this.b.add(mesh(k));this.fa=mesh(k+'_a',mSm,false);this.fh=mesh(k+'_h',mSm,false);this.fh.visible=false;this.b.add(this.fa,this.fh);this.b.children.forEach(m=>m.position.y=-.5)}
  if(this.v!=null&&!o.nop){const s=this.pl=new T.Sprite(plate(this.v));s.scale.setScalar(1.12);s.position.set(0,k=='dragon'?-.95:-.92,.34);g.add(s)}g.scale.setScalar(.001);S.add(g);act.push(this)}
 get pos(){return this.g.getWorldPosition(V())}
 happy(){if(this.fa){this.fa.visible=false;this.fh.visible=true}}
 up(dt,cam){this.t+=dt;const g=this.g,w=this.at();let s=this.sz*Math.min(1,ease(cl(this.t/.45))*(1+.22*Math.sin(cl(this.t/.45)*3.14)));g.position.copy(w);
  g.lookAt(cam.position.x,g.position.y,cam.position.z);this.b.rotation.z=Math.sin(uT.value*2.1+this.ph)*.10;this.b.scale.set(1+.03*Math.sin(uT.value*4.4+this.ph),1-.03*Math.sin(uT.value*4.4+this.ph),1);
  if(this.sk>0){this.sk-=dt;g.position.addScaledVector(rt,Math.sin(this.sk*42)*.28*this.sk/.5)}
  if(this.hint&&this.st!='ok')s*=1+.13*Math.abs(Math.sin(uT.value*4.5));
  if(this.st=='ok'){this.u=(this.u||0)+dt;const u=this.u;this.b.rotation.y=ease(cl(u/.55))*6.283;s*=1+.35*Math.sin(cl(u/.3)*3.14);if(this.stay){}else if(u>.75){const q=(u-.75)/.8;g.position.y+=q*q*24;g.position.addScaledVector(rt,q*6*(this.ph>4.5?1:-1));if(q>1)this.kill()}if(this.pl)this.pl.visible=u<.6}
  if(this.st=='out'){this.u=(this.u||0)+dt;s*=1-cl(this.u/.4);g.position.y+=this.u*7;if(this.u>.42)this.kill()}g.scale.setScalar(Math.max(s,.001))}
 kill(){S.remove(this.g);this.dead=true}}
/* ---------- throwing */
const bags=[],ray=new T.Raycaster(),rt=V(1,0,0),fw=V(0,0,-1);
function shoot(x,y){if(mode!='play'||bags.length>5)return;audio();const nd=new T.Vector2(x/innerWidth*2-1,1-y/innerHeight*2);let best=null,bd=1e9;for(const a of act){if(a.dead||a.st!='in'||a.t<.3)continue;const p=a.pos.project(C);if(p.z>1)continue;const px=(p.x-nd.x)*innerWidth/2,py=(p.y-nd.y)*innerHeight/2,r=a.sz*innerHeight/(2*Math.tan(C.fov*Math.PI/360)*a.pos.distanceTo(C.position)),d=Math.hypot(px,py+ (a.pl?-r*.2:0));if(d<Math.max(r*.86,34)&&d<bd){bd=d;best=a}}
 ray.setFromCamera(nd,C);const to=best?null:ray.ray.at(46,V()),b=mesh('otedama');b.scale.setScalar(1.7);const fr=H.localToWorld(V(.5,.9,.6));b.position.copy(fr);S.add(b);bags.push({b,fr,to,tg:best,t:0,d:best?.36:.6});if(best)best.st2=1;H.th=1;H.aim=nd.x;sfx.throw()}
addEventListener('pointerdown',e=>{if(e.target===$('gl')){e.preventDefault();shoot(e.clientX,e.clientY)}});
/* ---------- questions */
let Q=null,mode='title',s0=0,spd=0,si=0,qi=0,stat={},boss=null,NQ=6,tm=[];const later=(f,t)=>{const o={f,t};tm.push(o);return o};
const frame=(a,b=0,n=5,x=0)=>`<div class="fr" style="grid-template-columns:repeat(${Math.min(5,Math.max(n,a+b+x))},1fr)">${Array.from({length:Math.max(n,a+b+x)},(_,i)=>`<i class="${i<a?'a':i<a+b?'b':i<a+b+x?'x':''}"></i>`).join('')}</div>`;
function ask(t,v,sp){$('askT').innerHTML=t;$('askV').innerHTML=v||'';$('ask').hidden=true;void $('ask').offsetWidth;$('ask').hidden=false;Q.sp=sp||t;speak(Q.sp)}
$('ask').onclick=()=>Q&&speak(Q.sp);
const pop=(t,w)=>{const c=$('count');c.className=w?'w':'';c.textContent=t;void c.offsetWidth;c.classList.add('go')};
function opts(a,lo,hi){const s=new Set([a]);let g=0;while(s.size<3&&g++<60){const v=a+pick([-1,1,-2,2,1,-1]);if(v>=lo&&v<=hi)s.add(v)}return shuf([...s])}
const slot=(x,y,z=0,bob=.35)=>{const ph=rnd(6.28);return()=>V().copy(foc).addScaledVector(rt,x+Math.sin(uT.value*.9+ph)*.4).addScaledVector(fw,z).add(V(0,y+Math.sin(uT.value*1.7+ph)*bob,0))};
const foc=V(),wide=()=>cl(C.aspect/.5,.82,1.9);
function carriers(ans,lo,hi,good){const w=wide()*4.15;opts(ans,lo,hi).forEach((v,i)=>new Tgt(ST[si].f,{v,sz:3.1,at:slot((i-1)*w,[-.6,1.6,-.6][i]),ok:v===ans,hit(t){v===ans?good(t):bad(t,`それは ${KZ[v]}`)}}))}
function bad(t,w){t.sk=.5;Q.miss++;stat.miss++;sfx.bonk();speak(w+'。 もういちど！');if(Q.miss>=2)act.forEach(a=>{if(a.ok)a.hint=true})}
function good(t,say){if(Q.end)return;Q.end=true;act.forEach(a=>{if(a!==t&&a.st=='in'&&!a.keep)a.st='out'});if(t&&t.st=='in'){t.st='ok';t.happy()}sfx.ok();speak(say||'せいかい！');pop(pick(['せいかい！','やったね！','すごい！']),true);H.joy=1.1;if(!Q.miss){stat.first++;save.lv=cl(save.lv+.34,0,3)}else save.lv=cl(save.lv-.4,0,3);store();$('ticks').children[qi]?.classList.add('ok');later(endQ,1.9)}
const f5=()=>$('askV').querySelectorAll('i');
const QS={
 catch(){const n=ri(2,save.lv>1.5?5:save.lv>.6?4:3),m=Math.min(7,n+ri(1,2)),A=ST[si];ask(`${A.nm}を <b>${n}</b>こ つかまえて！`,frame(0,0,5,0,n),`${A.nm}を、${KZ[n]}こ、つかまえてね`);$('askV').innerHTML=frame(0,0,5,n);let c=0;const w=wide();
  for(let i=0;i<m;i++){const r=i%2;new Tgt(A.f,{sz:2.5,ok:true,at:slot(((i-(m-1)/2)*(m>5?1.75:2.2))*w,r?3.2:-.3,rnd(-2,2)),hit(t){if(Q.end)return;c++;t.st='ok';t.happy();stat.fr++;sfx.hit(c);const e=f5()[c-1];if(e)e.className='a pop';pop(c);burst(t.pos,[A.c,'#ffd34e','#fff']);speak(KZ[c],true,1.1);if(c==n){Q.end=true;later(()=>{Q.end=false;good(null,`${CNT[n]}！ ぴったり！`)},.75)}}})}},
 many(){const n=ri(2+(save.lv>1),save.lv>1.5?7:5),A=ST[si];ask(`ぜんぶで いくつ いるかな？`,'','ぜんぶで、いくつ いるかな？ かぞえてみよう');const w=wide();for(let i=0;i<n;i++){const row=n>4?(i%2):0,c=n>4?Math.ceil((n-row)/2):n,j=n>4?(i-row)/2:i;new Tgt(A.f,{sz:2.0,keep:0,at:slot((j-(c-1)/2)*2.35*w,5.6+row*-2.35,1,.12),n:i,hit(t){t.sk=.3;t.cn??=++Q.cn;pop(t.cn);koto(t.cn);speak(KZ[t.cn],true,1.1)}})}Q.cn=0;const w2=wide()*4.0;later(()=>opts(n,1,9).forEach((v,i)=>new Tgt(A.f,{v,sz:2.9,at:slot((i-1)*w2,-2.2),ok:v===n,hit(t){v===n?good(t,`${CNT[n]}！ せいかい！`):bad(t,`それは ${KZ[v]}`)}})),.7)},
 more(){const less=save.lv>1&&Math.random()<.4;let a=ri(1,save.lv>1?6:4),b;do b=ri(1,save.lv>1?6:5);while(b==a||(save.lv<1&&Math.abs(a-b)<2));const A=ST[si];ask(less?`<b>すくない</b> ほうは どっち？`:`<b>おおい</b> ほうは どっち？`,'',less?'すくないほうは、どっちかな？':'おおいほうは、どっちかな？');const w=wide();[a,b].forEach((n,s)=>{const win=less?n<Math.max(a,b)&&n==Math.min(a,b):n==Math.max(a,b);for(let i=0;i<n;i++){const c=i%2,r=Math.floor(i/2);new Tgt(A.f,{sz:1.95,ok:win,at:slot((s?1:-1)*3.5*w+(c-.5)*2.0*(n>1?1:0),4.3-r*2.35,0,.15),hit(t){if(win){act.forEach(q=>{if(q.ok&&q!==t){q.st='ok';q.happy()}});good(t,`${KZ[n]}と ${KZ[n==a?b:a]}。 ${KZ[n]}の ほうが ${less?'すくない':'おおい'}！`)}else bad(t,`こっちは ${KZ[n]}`)}})}})},
 add(mx){mx=mx||(save.lv>2?9:save.lv>1?7:5);const s=ri(Math.max(2,mx-3),mx),a=ri(1,s-1),b=s-a;ask(`<b>${a}</b>と <b>${b}</b>、あわせて いくつ？`,`${frame(a,0,a)}<span class="op">＋</span>${frame(0,b,b)}`,`${KZ[a]}と、${KZ[b]}。 あわせて、いくつ？`);later(()=>carriers(s,1,10,t=>{$('askV').innerHTML=frame(a,b,5);good(t,`${KZ[a]} たす ${KZ[b]} は、${KZ[s]}！`)}),.6)},
 sub(){const a=ri(3,save.lv>1.5?8:5),b=ri(1,Math.min(a-1,3)),r=a-b;ask(`<b>${a}</b>こから <b>${b}</b>こ とんでいった！ のこりは？`,frame(a,0,5),`${KZ[a]}こ あるよ。 ${KZ[b]}こ、とんでいったよ。 のこりは、いくつ？`);const q=Q;for(let i=0;i<b;i++)later(()=>{if(q!==Q)return;const e=f5()[a-1-i];if(e)e.classList.add('go');koto(6-i)},1.6+i*.5);later(()=>q===Q&&carriers(r,0,9,t=>good(t,`${KZ[a]} ひく ${KZ[b]} は、${KZ[r]}！`)),1.9+b*.5)},
 make(n){n=n||(save.lv>1.6?10:5);const a=ri(n==10?4:1,n-1),r=n-a;ask(`あと いくつで <b>${n}</b>に なる？`,frame(a,0,5,r),`いま、${KZ[a]}こ。 あと いくつで、${KZ[n]}に なる？`);later(()=>carriers(r,1,n==10?7:5,t=>{const e=f5();for(let i=a;i<n;i++)later(()=>{if(e[i])e[i].className='b pop';koto(i)},(i-a)*.12);good(t,`${KZ[a]}と ${KZ[r]}で、${KZ[n]}！`)}),.6)}};
const PLAN=[['catch','many','catch','many','catch','many'],['more','catch','more','many','more','more'],['add','catch','add','add','many','add'],['sub','make','sub','make','sub','make'],['more','add','sub','B','B','B','B','B']];
function startQ(){const k=PLAN[si][qi];Q={miss:0,k};if(k=='B')bossQ();else QS[k]()}
function endQ(){act.forEach(a=>{if(a.st=='in'&&!a.keep)a.st='out'});$('ask').hidden=true;Q=null;qi++;prog();if(qi>=NQ){finale();return}if(PLAN[si][qi]=='B'){if(!boss)bossIn();else later(startQ,.5);return}s0=stop[qi];drops()}
function prog(){const p=qi/NQ*100;$('fill').style.width=p+'%';$('tram').style.left=p+'%'}
/* bonus bags to pop while travelling */
function drops(){const a=pos,b=stop[qi];const n=5;for(let i=0;i<n;i++){const s=mix(a+34,b+12,(i+.5)/n);if(b-a<50)break;const x=Math.sin(i*1.4+qi)*3.2*wide(),y=i%2*1.8;new Tgt('shell',{sz:2.6,at:()=>pt(s).add(V(0,y+Math.sin(uT.value*2+i)*.3,0)).addScaledVector(rt,x),world:s,hit(t){t.st='ok';t.stay=0;stat.shell++;sfx.shell();burst(t.pos,['#ffd34e','#e8453c','#2f7fd1','#fff'],14,5);pop(stat.shell)}})}}
/* ---------- boss: Gozu */
const HEADS=[[-1,.2],[-.52,1.05],[0,1.5],[.52,1.05],[1,.2]];
const NM=new T.MeshStandardMaterial({vertexColors:true,roughness:.6,side:T.DoubleSide});
function bossIn(){music('boss');s0=stop[qi];say('うみの りゅう ごずまるだ！ いつつの あたまに おてだまを とどけよう');speak('うみの りゅう、ごずまるだ！ おてだまを とどけて、なかよしに なろう');sfx.boom();boss={h:[],g:new T.Group(),t:0,n:0};S.add(boss.g);
 for(let i=0;i<5;i++){const [x,y]=HEADS[i];const t=new Tgt('dragon',{sz:3.3,keep:1,stay:1,dr:i,at:()=>{const k=ease(cl((boss.t-.3*i)/1.6)),u=uT.value;return V().copy(foc).addScaledVector(rt,(x*6.1*Math.min(wide(),1.35))+Math.sin(u*.8+i)*.35).add(V(0,mix(-16,y*4.1+1.5,k)+Math.sin(u*1.3+i*1.7)*.4,0)).addScaledVector(fw,2+Math.abs(x)*-1.5)},hit(t){if(t.st!='ok'){t.sk=.4;sfx.bonk();speak('こたえの かずを ねらってね')}}});t.st='wait';const g=new T.BufferGeometry(),NS=18,NR=14,p=new Float32Array(NS*NR*3),c=new Float32Array(NS*NR*3),ix=[],c1=new T.Color('#1f9d94'),c2=new T.Color('#ffe9b8'),c3=new T.Color('#157a80');for(let q=0;q<NS;q++)for(let r=0;r<NR;r++){const f=Math.min(r,NR-r)<3.1?(q%2?c2:c2.clone().multiplyScalar(.93)):(q%4<1?c3:c1);c.set([f.r,f.g,f.b],(q*NR+r)*3);if(q<NS-1){const A=q*NR+r,B=q*NR+(r+1)%NR;ix.push(A,B,B+NR,A,B+NR,A+NR)}}g.setAttribute('position',new T.BufferAttribute(p,3));g.setAttribute('color',new T.BufferAttribute(c,3));g.setIndex(ix);const nk=new T.Mesh(g,NM);nk.frustumCulled=false;nk.castShadow=true;boss.g.add(nk);boss.h.push({t,nk,NS,NR})}
 later(()=>{$('say').hidden=true;startQ()},5.2)}
function bossUp(dt){if(!boss)return;boss.t+=dt;const base=V().copy(foc).addScaledVector(fw,7).add(V(0,-26,0));boss.h.forEach(({t,nk,NS,NR},i)=>{const a=t.g.position.clone().add(V(0,-.9,0)).addScaledVector(fw,.9),b=base.clone().addScaledVector(rt,(i-2)*2.6),c=a.clone().lerp(b,.5).addScaledVector(rt,(i-2)*1.3).addScaledVector(fw,4.5),p=nk.geometry.attributes.position,o=V(),d=V(),x=V(),y=V();for(let k=0;k<NS;k++){const u=k/(NS-1),q=1-u;o.set(0,0,0).addScaledVector(a,q*q).addScaledVector(c,2*u*q).addScaledVector(b,u*u);d.set(0,0,0).addScaledVector(a,-2*q).addScaledVector(c,2*q-2*u).addScaledVector(b,2*u).normalize();x.copy(rt).addScaledVector(d,-rt.dot(d)).normalize();y.crossVectors(d,x);const r=mix(.95,2.0,u)*(1+.05*Math.sin(uT.value*2+k*.7+i));for(let e=0;e<NR;e++){const g=e/NR*6.2832,cs=Math.sin(g)*r,sn=Math.cos(g)*r;p.setXYZ(k*NR+e,o.x+x.x*cs+y.x*sn,o.y+x.y*cs+y.y*sn,o.z+x.z*cs+y.z*sn)}}p.needsUpdate=true;nk.geometry.computeVertexNormals()})}
function bossQ(){const i=boss.n,h=boss.h[i].t;const old=good,q=Q;const n=10;const mk=Math.random()<.65;h.hint2=1;(mk?()=>QS.make(save.lv>1?10:5):()=>QS.add(save.lv>1?9:5))();q.boss=()=>{h.st='ok';h.happy();boss.n++;burst(h.pos,['#ff8fb3','#ffd34e','#7fe0d0','#fff'],34,9);sfx.drum()}}
/* ---------- flow */
let pos=0,stop=[],look=0;const pt=s=>{const p=W.path.getPointAt(cl(s/W.len,0,1));if(s>W.len)p.addScaledVector(W.path.getTangentAt(1),s-W.len);p.y+=(W.i==4?17:W.i==3?19:17.5);return p};
function say(t){$('say').innerHTML=t;$('say').hidden=!t}
const fade=async f=>{$('fade').classList.add('on');await new Promise(r=>setTimeout(r,470));await f();$('fade').classList.remove('on')};
const show=(...n)=>{for(const k of['title','movie','map','done'])$(k).hidden=!n.includes(k)};
function clear(){act.splice(0).forEach(a=>a.kill());bags.splice(0).forEach(b=>S.remove(b.b));tm=[];if(boss){S.remove(boss.g);boss=null}Q=null;$('ask').hidden=true;say('');fin=null}
async function play(i){await fade(async()=>{clear();si=i;await world(i);show();$('hud').hidden=false;document.body.classList.add('play');qi=0;NQ=PLAN[i].length;stat={miss:0,first:0,shell:0,fr:0};const n=NQ;const b0=PLAN[i].indexOf('B'),mv=b0<0?n:b0+1;stop=PLAN[i].map((_,k)=>70+(W.len-(i==4?330:150))*Math.min(k,mv-1)/(mv-1));pos=0;s0=stop[0];look=0;$('ticks').innerHTML=PLAN[i].map((_,k)=>`<i style="left:${(k+1)/n*100}%"></i>`).join('');prog();mode='play';music('bgm')});const A=ST[i];say(`${A.d}は <b>${A.n}</b>。 ${A.pl}`);speak(`${A.d}は、${A.n}。 ${A.pl}に しゅっぱつ！`);later(()=>say(''),3.4);drops()}
let fin=null;
function finale(){fin={t:0};H.joy=3;const A=ST[si];sfx.drum();music('bgm');if(boss)boss.h.forEach(h=>h.t.happy());later(()=>{const st=1+(stat.miss<=NQ)+(stat.miss<=2);save.star[si]=Math.max(save.star[si],st);save.open=Math.max(save.open,Math.min(5,si+2));store();const last=si==4;$('dT').textContent=last?'えのしまに ついたよ！':`${A.n}の まち クリア！`;$('stars').innerHTML=[0,1,2].map(k=>`<svg viewBox="0 0 100 100" style="animation-delay:${.25+k*.28}s"><path d="M50 6 63 37l33 3-25 22 8 33-29-18-29 18 8-33L4 40l33-3z" fill="${k<st?'#ffc83d':'#e6dcc6'}" stroke="${k<st?'#e09a1f':'#d5c9ae'}" stroke-width="5" stroke-linejoin="round"/></svg>`).join('');$('dP').textContent=last?'ごずまるとも なかよしに なったよ。':`いっかいで せいかい ${stat.first}かい！`;[0,1,2].forEach(k=>k<st&&setTimeout(()=>koto(5+k*2),300+k*280));speak(last?'えのしまに とうちゃく！ すごい すごい！ さいごまで よく がんばったね':`${A.n}の まち、クリア！ よく かぞえられたね`);show('done')},si==4?7:2.6)}
$('bNext').onclick=()=>{sfx.drum();fade(async()=>{openMap()})};
async function idle(){clear();mode='title';$('hud').hidden=true;document.body.classList.remove('play');if(!W||W.i!=0)await world(0);pos=150}
function openMap(){clear();mode='map';show('map');$('hud').hidden=true;document.body.classList.remove('play');music('bgm');const o=[680,400],P=ST.map(s=>s.m);let d=`<path d="M${o} L${P[0]} M${o} L${P[1]} M${o} L${P[2]} M${o} L${P[3]} M${P[1]} L${P[4]}" stroke="#fff8e9" stroke-width="13" stroke-dasharray="2 26" stroke-linecap="round" fill="none"/><g transform="translate(${o})"><rect x="-104" y="-30" width="208" height="60" rx="30" fill="#1d4f91"/><text text-anchor="middle" y="13" font-size="37" fill="#fff">ふじさわえき</text></g>`;
 ST.forEach((s,i)=>{const lock=i>=save.open,now=i==Math.min(save.open-1,4)&&!save.star[i];d+=`<g class="nd${lock?' lock':''}" data-i="${i}" role="button" tabindex="0" aria-label="${s.n}" transform="translate(${s.m})"><g class="${now?'p':''}"><circle r="92" fill="#0003" cy="10"/><circle r="88" fill="#fff8e9"/><circle r="74" fill="${lock?'#aab6bd':s.c}"/><text text-anchor="middle" y="-8" font-size="${s.n.length>3?34:58}" fill="#fff">${s.n.replace('なつの ','')}</text><text text-anchor="middle" y="38" font-size="27" fill="#fff">${i==4?'ゴール':s.d}</text></g>${[0,1,2].map(k=>`<path transform="translate(${(k-1)*48} 108) scale(.44)" d="M0-44 13-13l33 3-25 22 8 33L0 27l-29 18 8-33-25-22 33-3z" fill="${k<save.star[i]?'#ffc83d':'#fff8e9'}" stroke="#1d4f91" stroke-width="8"/>`).join('')}</g>`});$('mapS').innerHTML=d;$('mapS').querySelectorAll('.nd').forEach(n=>n.onclick=()=>{audio();sfx.shell();play(+n.dataset.i)});speak('どこへ いく？ ひかっている まるを おしてね')}
$('mapS').onkeydown=e=>{if(e.key=='Enter')e.target.onclick?.()};
$('bHome').onclick=()=>fade(async()=>openMap());
$('bSnd').onclick=()=>{mute=!mute;$('bSnd').classList.toggle('off',mute);if(mg)mg.gain.value=mute?0:.5;if(mute)try{speechSynthesis.cancel()}catch{}};
let after;function movie(then){after=then;music(null);show('movie');const v=$('vid');v.muted=mute;v.currentTime=0;v.play().catch(()=>endMovie())}
function endMovie(){if($('movie').hidden)return;$('vid').pause();after()}$('vid').onended=$('bSkip').onclick=$('vid').onerror=endMovie;
$('bPlay').onclick=()=>{audio();speak(' ');let seen;try{seen=sessionStorage.eno;sessionStorage.eno=1}catch{}seen?fade(async()=>openMap()):movie(()=>fade(async()=>openMap()))};
$('bMovie').onclick=()=>{audio();movie(()=>{show('title')})};
document.addEventListener('visibilitychange',()=>{if(document.hidden){AC?.suspend();$('vid').pause()}else{AC?.resume();if(!$('movie').hidden)$('vid').play().catch(()=>{})}});
/* ---------- frame loop */
const cam=V(),lk=V();let ft=16,fc=0;
function step(dt){uT.value+=dt;skyU.t.value+=dt;waters.forEach(m=>m.uniforms.t.value+=dt);if(!W||!H)return;for(const o of tm.slice()){o.t-=dt;if(o.t<=0){tm.splice(tm.indexOf(o),1);o.f()}}
 if(mode=='play'){const d=s0-pos;const v=cl(d*1.1,0,24);spd=mix(spd,v,1-Math.exp(-dt*2.2));pos+=Math.min(spd*dt,Math.max(d,0));if(!Q&&d<3&&!fin&&qi<NQ&&PLAN[si][qi]!='B'&&!tm.some(o=>o.q)){later(()=>startQ(),.15).q=1}}else pos+=dt*5,pos>W.len*.7&&(pos=60);
 const p=pt(pos),a=pt(pos+4),b=pt(pos+30);fw.copy(b).sub(p).setY(0).normalize();rt.set(-fw.z,0,fw.x);foc.copy(p).addScaledVector(fw,27).add(V(0,2.9,0));
 const land=C.aspect>1;const back=land?9.5:10.5;cam.copy(p).addScaledVector(fw,-back).add(V(0,land?3.4:4.6,0));lk.copy(p).addScaledVector(fw,24).add(V(0,land?1.2:2.6,0));
 if(mode=='title'||mode=='map'){cam.copy(p).addScaledVector(fw,8.2).addScaledVector(rt,2.6).add(V(0,2.0,0));lk.copy(p).add(V(0,1.5-.0,0))}
 if(fin){fin.t+=dt;const u=ease(cl(fin.t/2));const an=u*2.6;const q=V().copy(fw).multiplyScalar(-Math.cos(an)*back).addScaledVector(rt,Math.sin(an)*back);if(si!=4){cam.copy(p).add(q).add(V(0,3,0));lk.copy(p).add(V(0,1.1,0)).lerp(lk,1-u)}else{if(fin.t>.8&&Math.random()<dt*3.2){const o=V().copy(p).addScaledVector(fw,rnd(70,150)).addScaledVector(rt,rnd(-55,55)).add(V(0,rnd(26,62),0)),c=pick([['#ffd34e','#ff8a3c','#fff'],['#ff7fae','#ffd0e0','#fff'],['#5fd3ff','#b8f0ff','#fff'],['#8fe07a','#fff6a8','#fff']]);burst(o,c,70,19,1.6,3.4,7);sfx.boom()}lk.add(V(0,9*u,0))}}
 const k=mode=='play'?1-Math.exp(-dt*5):1;C.position.lerp(cam,snap?1:k);if(snap)look0.copy(lk);look0.lerp(lk,snap?1:k);snap=false;C.lookAt(look0);
 // hero
 H.fl+=dt*(spd>3||mode!='play'?9:6.5);const fl=Math.sin(H.fl);H.position.copy(p).add(V(0,Math.sin(uT.value*1.9)*.22,0));if(mode=='play'&&!fin)H.position.addScaledVector(rt,land?-.2:0);const yaw=Math.atan2(fw.x,fw.z);let ry=yaw;if(fin&&si!=4)ry=yaw+Math.PI*0+ease(cl(fin.t/1.6))*0;H.rotation.y=ry;H.in.rotation.set(.34*cl(spd/16)+(H.joy>0?-.1:0),0,Math.sin(uT.value*1.1)*.06);H.wingR.rotation.set(0,0,fl*.62+.12);H.wingL.rotation.set(0,0,-fl*.62-.12);H.tail.rotation.x=.1+Math.sin(H.fl*.5)*.12;
 if(H.th>0){H.th-=dt*3.4;const u=1-H.th;H.wingR.rotation.y=Math.sin(cl(u)*3.14)*1.5;H.wingR.rotation.z=.9*Math.sin(cl(u)*3.14);H.in.rotation.y=(-H.aim*.5+.25)*Math.sin(cl(u)*3.14);H.bag.visible=u>.7}
 if(H.joy>0){H.joy-=dt;H.in.rotation.y=(1-cl(H.joy/1.1))*6.283;H.in.position.y=Math.sin(cl(H.joy/1.1)*3.14)*.9}else H.in.position.y=0;
 for(const t of act){t.up(dt,C);if(t.world!==undefined&&t.world<pos+(Q?9:-2))t.kill()}for(let i=act.length;i--;)if(act[i].dead)act.splice(i,1);
 for(let i=bags.length;i--;){const o=bags[i];o.t+=dt/o.d;const u=cl(o.t),e=o.tg&&!o.tg.dead?o.tg.pos:o.to||o.last;if(o.tg)o.last=e;o.b.position.lerpVectors(o.fr,e,u);o.b.position.y+=Math.sin(u*3.14)*(o.tg?1.7:2.2)-(o.tg?0:u*u*9);o.b.rotation.set(o.t*7,o.t*9,0);if(Math.random()<dt*40)burst(o.b.position,['#fff','#ffe9b0'],1,.6,.35,.6,0);
  if(o.t>=1){S.remove(o.b);bags.splice(i,1);if(o.tg&&!o.tg.dead){const t=o.tg;if(t.st=='in'||t.dr!==undefined){burst(t.pos,['#fff','#ffd34e'],8,4,.5);t.hit(t);if(Q?.end&&Q.boss&&!Q.bd){Q.bd=1;Q.boss()}}}else{sfx.plop();burst(o.b.position,['#fff','#e8dcc0'],6,3,.5)}}}
 for(let i=bits.length;i--;){const o=bits[i];o.t+=dt;if(o.t>o.l){S.remove(o.m);bits.splice(i,1);continue}o.v.y-=o.g*dt;o.v.multiplyScalar(1-dt*1.3);o.m.position.addScaledVector(o.v,dt);o.m.rotation.set(o.t*o.r,o.t*o.r*.7,o.t*3);o.m.scale.setScalar(o.s*(1-(o.t/o.l)**3))}
 bossUp(dt);for(const e of W.ex){if(e.boat){e.boat.position.y=.1+Math.sin(uT.value*1.2+e.k)*.25;e.boat.rotation.z=Math.sin(uT.value*.9+e.k)*.07;e.boat.position.addScaledVector(V(Math.sin(e.boat.rotation.y),0,Math.cos(e.boat.rotation.y)),-dt*.8)}else{const lo=pos-20,hi=pos+190;if(mode=='play'){e.s=mix(e.s,cl(pos+58,20,W.len-30),1-Math.exp(-dt*.8))}else e.s=Math.min(W.len-20,pos+40);e.o.children.forEach(c=>{const s=cl(e.s-c.userData.o,0,W.len-2),q=W.path.getPointAt(s/W.len),t=W.path.getTangentAt(s/W.len);c.position.copy(q);c.position.y+=.25;c.rotation.y=Math.atan2(t.x,t.z)})}}
 sky.position.copy(C.position);pU.c.value.copy(C.position);sun.target.position.copy(p).addScaledVector(fw,38);sun.target.position.y-=10;sun.target.position.set(Math.round(sun.target.position.x/2)*2,Math.round(sun.target.position.y/2)*2,Math.round(sun.target.position.z/2)*2);sun.position.copy(sun.target.position).addScaledVector(SUN,210)}
const look0=V();let snap=true,last=0;
const _play=play;
function loop(t){requestAnimationFrame(loop);const dt=Math.min((t-last)/1000||.016,.05);last=t;if(!$('movie').hidden||manual)return;step(dt);R.render(S,C);
 ft=mix(ft,dt*1000,.05);if(++fc>120&&ft>27&&dpr>1){dpr=Math.max(1,dpr-.35);R.setPixelRatio(dpr);size();fc=0}else if(fc>240&&ft>34&&sun.castShadow&&dpr<=1){sun.castShadow=false;fc=0}}
let manual=false;
/* ---------- boot */
(async()=>{$('title').classList.add('wait');let n=0;const tick=p=>p.then(r=>{$('pct').textContent=Math.round(++n/4*100);return r});try{[CA,FAR]=await Promise.all([tick(pack('cast')),tick(pack('far')),tick(document.fonts?.load(`900 40px 'Zen Maru Gothic'`,'0123').catch(()=>0)||Promise.resolve())]);hero();await tick(world(0));pos=150;$('title').classList.remove('wait');requestAnimationFrame(loop)}catch(e){$('load').textContent='よみこめませんでした。もういちど ひらいてね';console.error(e)}})();
/* test hook */
window.ENO={get s(){return{mode,si,qi,Q:Q&&Q.k,miss:stat.miss,pos,len:W?.len,ft,dpr,calls:R.info.render.calls,tris:R.info.render.triangles,act:act.map(a=>{const p=a.dead?null:a.pos.project(C);return p&&{ok:!!a.ok,v:a.v,st:a.st,k:a.k,x:(p.x+1)/2*innerWidth,y:(1-p.y)/2*innerHeight}}).filter(Boolean)}},play,openMap,save,man(f){manual=true;for(let i=0;i<f;i++)step(1/60);R.render(S,C)},sim(f){manual=true;for(let i=0;i<f;i++)step(1/60)},tap:shoot,auto(){manual=false},at(p){pos=p;snap=true}};
