/* ---------- 3D scene: real-time three.js, prepared and tested on this device behind the loading screen ---------- */
const stage=$('#stage'),tag=$('#tag'),rail=[...document.querySelectorAll('#rail li')],LDV=$('#load'),LDB=$('#lbar'),LDP=$('#lpc'),LDT=LDV&&LDV.querySelector('p');
const QS=new URLSearchParams(location.search),W3={},SC={state:'idle',tier:-1,tiers:[],runs:[],why:''};let R=null,T=null,pShown=0;
window.__scene=()=>Object.assign({},SC,R?{calls:R.info.render.calls,tris:R.info.render.triangles,dpr:R.getPixelRatio()}:{});
const nextFrame=()=>new Promise(r=>requestAnimationFrame(r)),sleep=ms=>new Promise(r=>setTimeout(r,ms));
function prog(p,t){p=Math.max(pShown,Math.min(1,p));pShown=p;if(!LDV)return;LDB.style.width=(p*100).toFixed(1)+'%';LDP.textContent=Math.round(p*100)+'%';if(t&&LDT)LDT.textContent=t}
function splash(on){if(!LDV)return;LDV.classList.toggle('out',!on);document.documentElement.classList.toggle('loading',on)}
const kind=()=>(innerWidth<=700||innerWidth/innerHeight<.75)?'m':'d';
function still(why){SC.state='still';SC.why=why;if(R){try{R.dispose();R.forceContextLoss()}catch(e){}R.domElement.remove();R=null}
 let im=stage.querySelector('img.still');if(!im){im=new Image();im.className='still';im.alt='';im.decoding='async';stage.prepend(im)}
 const k=kind();im.src='f/'+k+'/000.webp';im.style.objectPosition=k==='d'?'66% 50%':'50% 50%';tag.style.opacity=0;prog(1);setTimeout(()=>splash(false),250)}
function gpuOK(){try{const c=document.createElement('canvas'),gl=c.getContext('webgl2',{failIfMajorPerformanceCaveat:!QS.has('gpu')});if(!gl)return false;const x=gl.getExtension('WEBGL_lose_context');if(x)x.loseContext();return true}catch(e){return false}}
async function getThree(){if(window.THREE)return window.THREE;const TOT=%%THREE_SIZE%%,r=await fetch('js/three.min.js');if(!r.ok)throw Error('three '+r.status);let b;
 if(r.body&&r.body.getReader){const rd=r.body.getReader(),parts=[];let got=0;for(;;){const x=await rd.read();if(x.done)break;parts.push(x.value);got+=x.value.length;prog(.06+.32*Math.min(1,got/TOT),'Caricamento del motore 3D')}b=new Blob(parts,{type:'text/javascript'})}else b=await r.blob();
 const u=URL.createObjectURL(b);await new Promise((res,rej)=>{const s=document.createElement('script');s.src=u;s.onload=res;s.onerror=rej;document.head.append(s)});URL.revokeObjectURL(u);return window.THREE}

/* quality tiers: pixel ratio first (sharpness on 4K and retina screens), then shadow map size */
function mkTiers(){const top=Math.min(devicePixelRatio||1,2),out=[];for(const d of[top,1.75,1.5,1.25,1,.8])if(d<=top+1e-3&&!out.some(t=>Math.abs(t.dpr-d)<.05))out.push({dpr:d,sh:d>=1.25?2048:1024});return out}
function applyTier(i){SC.tier=i;const t=SC.tiers[i],sun=W3.sun;R.setPixelRatio(t.dpr);size();
 if(sun.shadow.mapSize.x!==t.sh){sun.shadow.mapSize.set(t.sh,t.sh);if(sun.shadow.map){sun.shadow.map.dispose();sun.shadow.map=null}}}
function size(){if(!R)return;const w=stage.clientWidth,h=stage.clientHeight;if(!w||!h)return;R.setSize(w,h,false);frameCam(lastU<0?0:lastU)}
function frameCam(u){const c=W3.cam,w=stage.clientWidth,h=stage.clientHeight;if(!c||!w||!h)return;
 if(w>700){c.aspect=w*1.32/h;c.fov=36;c.setViewOffset(w*1.32,h,0,0,w,h)}
 else{const k=Math.min(1,u/.15),cy=.68+(.34-.68)*k;c.aspect=w/(h*1.5);c.fov=66;c.setViewOffset(w,h*1.5,0,h*(.75-cy),w,h)}
 c.updateProjectionMatrix()}
const MAP_U=[0,.2,.4,.6,.8,1],MAP_S=[0,.06,.52,.875,.99,1];
function storyS(){const st=$('#story'),r=st.getBoundingClientRect(),tot=r.height-innerHeight;const u=Math.min(1,Math.max(0,-r.top/(tot||1)));
 let i=0;while(i<MAP_U.length-2&&u>MAP_U[i+1])i++;const k=(u-MAP_U[i])/(MAP_U[i+1]-MAP_U[i]);return[u,MAP_S[i]+(MAP_S[i+1]-MAP_S[i])*k]}

/* frame-time test: the real scene, camera sweeping the whole story, every frame a new view */
async function measure(n){const d=[];let t0=await nextFrame();for(let k=0;k<n;k++){const t=await nextFrame();d.push(t-t0);t0=t}return d}
const mean=a=>a.reduce((x,y)=>x+y,0)/(a.length||1),pct=(a,q)=>{const s=[...a].sort((x,y)=>x-y);return s[Math.min(s.length-1,Math.floor(q*s.length))]||0};
async function bench(i,base,p0,p1){applyTier(i);const N=44,d=[];let t0=await nextFrame();
 for(let k=0;k<N;k++){const s=k/(N-1);frameCam(.5);W3.tick(k*.05,.05);W3.story(s,.016,true);W3.render();const t=await nextFrame();d.push(t-t0);t0=t;prog(p0+(p1-p0)*(k+1)/N);
  if((k===6&&mean(d.slice(2))>base*6)||(k===14&&mean(d.slice(4))>base*3))break}
 const m=d.slice(4),r={dpr:SC.tiers[i].dpr,avg:+mean(m).toFixed(2),p90:+pct(m,.9).toFixed(2),n:m.length};r.ok=r.n>=30&&r.avg<=Math.max(base*1.15,18.5)&&r.p90<=Math.max(base*1.7,base+9,26);SC.runs.push(r);return r}

async function boot(){if(SC.state!=='idle')return;SC.state='boot';prog(.02,'Verifica della scheda grafica');
 const force=QS.get('q');
 if(force==='still')return still('forced');
 if(navigator.connection&&navigator.connection.saveData)return still('save-data');
 if(!gpuOK())return still('no-gpu');
 try{T=await getThree();
  prog(.4,'Costruzione del magazzino');await Promise.race([document.fonts?document.fonts.ready:0,sleep(2500)]);
  R=new T.WebGLRenderer({antialias:true,powerPreference:'high-performance',failIfMajorPerformanceCaveat:!QS.has('gpu')});
  R.domElement.setAttribute('aria-hidden','true');stage.prepend(R.domElement);
  R.domElement.addEventListener('webglcontextlost',e=>{e.preventDefault();if(SC.state!=='still')still('context-lost')});
  SC.tiers=mkTiers();R.setPixelRatio(SC.tiers[0].dpr);
  await build3D(T,R,async(p,t)=>{prog(p,t);await nextFrame()});
  size();
  prog(.72,'Compilazione degli shader');await nextFrame();R.compile(W3.scene,W3.cam);
  for(const s of[0,.13,.3,.42,.6,.79,.85,.95,1]){frameCam(.5);W3.story(s,0,true);W3.render();prog(.72+.1*s);await nextFrame()}
  prog(.84,'Test di fluidità su questo dispositivo');
  const base=Math.max(6.5,pct(await measure(12),.5));SC.base=+base.toFixed(2);
  let i=0,f=force!=null&&force!==''?Math.min(SC.tiers.length-1,Math.max(0,+force|0)):-1;
  if(f>=0){applyTier(f);await bench(f,base,.86,1)}
  else for(;;){const r=await bench(i,base,.86+.13*i/SC.tiers.length,.86+.13*(i+1)/SC.tiers.length);if(r.ok)break;
   if(i>=SC.tiers.length-1)return still('slow');
   const want=SC.tiers[i].dpr*SC.tiers[i].dpr*base/r.avg;let j=i+1;while(j<SC.tiers.length-1&&SC.tiers[j].dpr*SC.tiers[j].dpr>want*1.1)j++;i=j}
  SC.state='run';snapNext=true;W3.tick(0,0);prog(1,'Pronto');setTimeout(()=>splash(false),300)}
 catch(e){console.warn('scene',e);still('error')}}

async function build3D(T,R,step){
T.ColorManagement.legacyMode=false;
R.outputEncoding=T.sRGBEncoding;R.toneMapping=T.ACESFilmicToneMapping;R.toneMappingExposure=.86;
R.shadowMap.enabled=true;R.shadowMap.type=T.PCFSoftShadowMap;
const scene=new T.Scene();scene.background=new T.Color('#dbe6ee');scene.fog=new T.Fog('#cfdbe4',140,320);
const cam=new T.PerspectiveCamera(36,1,.2,600);
const PI=Math.PI;
let sd=7;const rnd=()=>(sd=sd*16807%2147483647)/2147483647,rr=(a,b)=>a+(b-a)*rnd();
const clamp=(v,a=0,b=1)=>Math.min(b,Math.max(a,v)),lerp=(a,b,u)=>a+(b-a)*u,sm=u=>u*u*(3-2*u),sm5=u=>u*u*u*(u*(u*6-15)+10);
const AN=Math.min(8,R.capabilities.getMaxAnisotropy());

/* image-based light: a neutral studio room, as in three.js RoomEnvironment */
function roomEnv(){const s=new T.Scene(),g=new T.BoxGeometry();g.deleteAttribute('uv');const rm=new T.MeshStandardMaterial({side:T.BackSide}),bm=new T.MeshStandardMaterial();
 const pl=new T.PointLight(0xffffff,5,28,2);pl.position.set(.418,16.199,.3);s.add(pl);
 const add=(m,p,r,c)=>{const o=new T.Mesh(g,m);o.position.set(p[0],p[1],p[2]);o.rotation.set(0,r,0);o.scale.set(c[0],c[1],c[2]);s.add(o)};
 add(rm,[-.757,13.219,.717],0,[31.713,28.305,28.591]);
 add(bm,[-10.906,2.009,1.846],-.195,[2.328,7.905,4.651]);add(bm,[-5.607,-.754,-.758],.994,[1.97,1.534,3.955]);add(bm,[6.167,.857,7.803],.561,[3.927,6.285,3.687]);add(bm,[-2.017,.018,6.124],.333,[2.002,4.566,2.064]);add(bm,[2.291,-.756,-2.621],-.286,[1.546,1.552,1.496]);add(bm,[-2.193,-.369,-5.547],.516,[3.875,3.487,2.986]);
 const L=(i,p,c)=>{const m=new T.MeshBasicMaterial();m.color.setScalar(i);add(m,p,0,c)};
 L(50,[-16.116,14.37,8.208],[.1,2.428,2.739]);L(50,[-16.109,18.021,-8.207],[.1,2.425,2.751]);L(17,[14.904,12.198,-1.832],[.15,4.265,6.331]);L(43,[-.462,8.89,14.52],[4.38,5.441,.088]);L(20,[3.235,11.486,-12.541],[2.5,2,.1]);L(100,[0,20,0],[1,.1,1]);
 return s}
{const pm=new T.PMREMGenerator(R);scene.environment=pm.fromScene(roomEnv(),.04).texture;pm.dispose()}
scene.add(new T.HemisphereLight('#e6f0f7','#8a8070',.2));
const sun=new T.DirectionalLight('#fff1de',2.1);sun.castShadow=true;sun.shadow.mapSize.set(2048,2048);
sun.shadow.bias=-.0003;sun.shadow.normalBias=.03;sun.shadow.camera.near=1;sun.shadow.camera.far=280;scene.add(sun,sun.target);
const SUN=new T.Vector3(.36,.82,.45).normalize();
function shadowAt(t,r){const c=sun.shadow.camera;r=clamp(r,11,64);if(Math.abs(c.right-r)>.05){c.left=-r;c.right=r;c.top=r;c.bottom=-r;c.updateProjectionMatrix()}sun.target.position.copy(t);sun.position.copy(t).addScaledVector(SUN,130)}

await step(.46,'Disegno dei materiali');
/* ---------- procedural textures ---------- */
const LATE=[];
function ctex(w,h,fn,o={}){const c=document.createElement('canvas');c.width=w;c.height=h;const x=c.getContext('2d'),t=new T.CanvasTexture(c);
 const draw=()=>{x.clearRect(0,0,w,h);fn(x,w,h);t.needsUpdate=true};draw();
 if(o.srgb!==false)t.encoding=T.sRGBEncoding;t.wrapS=t.wrapT=o.clamp?T.ClampToEdgeWrapping:T.RepeatWrapping;if(o.rep)t.repeat.set(o.rep[0],o.rep[1]);t.anisotropy=AN;if(o.font)LATE.push(draw);return t}
function grain(x,w,h,a){const id=x.getImageData(0,0,w,h),d=id.data;for(let i=0;i<d.length;i+=4){const n=(rnd()-.5)*a;d[i]+=n;d[i+1]+=n;d[i+2]+=n}x.putImageData(id,0,0)}
function blot(x,w,h,n,r0,r1,col,a0,a1){for(let i=0;i<n;i++){const px=rnd()*w,py=rnd()*h,r=rr(r0,r1),a=rr(a0,a1);for(const ox of[-w,0,w])for(const oy of[-h,0,h]){const cx=px+ox,cy=py+oy;if(cx+r<0||cx-r>w||cy+r<0||cy-r>h)continue;const g=x.createRadialGradient(cx,cy,0,cx,cy,r);g.addColorStop(0,`rgba(${col},${a})`);g.addColorStop(1,`rgba(${col},0)`);x.fillStyle=g;x.fillRect(cx-r,cy-r,2*r,2*r)}}}
function mark(x,ox,oy,s,col){x.save();x.translate(ox,oy);x.scale(s,s);x.fillStyle=col;const P=q=>{x.beginPath();q.forEach((p,i)=>i?x.lineTo(p[0]-100,p[1]-153):x.moveTo(p[0]-100,p[1]-153));x.closePath();x.fill()};P([[265,153],[289,195],[173,397],[220,397],[196,440],[100,440]]);P([[321,245],[345,287],[229,489],[461,489],[486,532],[156,532]]);x.restore()}
const TX={};
TX.conc=ctex(1024,1024,(x,w,h)=>{x.fillStyle='#c3c6c3';x.fillRect(0,0,w,h);blot(x,w,h,140,60,240,'255,255,255',.03,.08);blot(x,w,h,110,40,200,'74,76,72',.03,.07);blot(x,w,h,36,8,40,'64,60,52',.05,.12);grain(x,w,h,16);x.fillStyle='rgba(74,78,80,.55)';x.fillRect(0,0,w,2);x.fillRect(0,0,2,h)},{rep:[60.8/8,45/8]});
TX.asph=ctex(512,512,(x,w,h)=>{x.fillStyle='#575c61';x.fillRect(0,0,w,h);blot(x,w,h,60,30,120,'30,32,35',.08,.18);blot(x,w,h,40,20,90,'150,150,145',.04,.08);grain(x,w,h,40)},{rep:[26/6,52/6]});
const kraft=(x,w,h)=>{x.fillStyle='#c39a5f';x.fillRect(0,0,w,h);blot(x,w,h,40,20,90,'255,230,190',.05,.12);blot(x,w,h,30,20,80,'120,80,40',.04,.08);for(let i=0;i<220;i++){x.fillStyle=`rgba(120,82,40,${rr(.04,.1)})`;x.fillRect(rnd()*w,rnd()*h,rr(8,40),1)}grain(x,w,h,10)};
const tape='rgba(226,204,160,.9)',edge=(x,w,h)=>{x.strokeStyle='rgba(90,60,30,.35)';x.lineWidth=3;x.strokeRect(1,1,w-2,h-2)};
TX.cTop=ctex(256,256,(x,w,h)=>{kraft(x,w,h);x.fillStyle='rgba(90,60,30,.45)';x.fillRect(0,h*.5-1,w,2);x.fillStyle=tape;x.fillRect(0,h*.42,w,h*.16);x.fillStyle='rgba(255,255,255,.3)';x.fillRect(0,h*.42,w,2);edge(x,w,h)});
TX.cSA=ctex(256,256,(x,w,h)=>{kraft(x,w,h);x.fillStyle=tape;x.fillRect(w*.42,0,w*.16,h*.15);x.fillStyle='#f3f1ea';x.fillRect(w*.55,h*.5,w*.36,h*.32);x.fillStyle='#222';for(let i=0;i<24;i++)x.fillRect(w*.58+i*3.1,h*.66,rnd()<.5?1:2,h*.12);x.fillRect(w*.58,h*.54,w*.22,3);x.fillRect(w*.58,h*.59,w*.15,3);
 x.strokeStyle='rgba(30,30,30,.7)';x.lineWidth=4;for(const a of[.13,.25]){x.beginPath();x.moveTo(w*a,h*.44);x.lineTo(w*a,h*.24);x.moveTo(w*a-9,h*.31);x.lineTo(w*a,h*.22);x.lineTo(w*a+9,h*.31);x.stroke()}edge(x,w,h)});
TX.cSB=ctex(256,256,(x,w,h)=>{kraft(x,w,h);x.fillStyle=tape;x.fillRect(w*.42,0,w*.16,h*.15);x.fillStyle='rgba(40,40,40,.65)';x.font='600 20px Inter,sans-serif';x.fillText('ART. 40-218',w*.1,h*.82);x.fillText('24 PZ',w*.1,h*.9);x.strokeStyle='rgba(40,40,40,.6)';x.lineWidth=3;x.beginPath();x.moveTo(w*.78,h*.7);x.lineTo(w*.86,h*.84);x.lineTo(w*.7,h*.84);x.closePath();x.stroke();edge(x,w,h)},{font:1});
TX.wood=ctex(256,64,(x,w,h)=>{x.fillStyle='#caa679';x.fillRect(0,0,w,h);for(let i=0;i<26;i++){x.strokeStyle=`rgba(${rnd()<.5?'130,90,50':'235,205,160'},${rr(.12,.3)})`;x.lineWidth=rr(.6,2);x.beginPath();const y=rnd()*h;x.moveTo(0,y);for(let k=1;k<=8;k++)x.lineTo(k*w/8,y+Math.sin(k*1.3+i)*rr(.5,3));x.stroke()}for(let i=0;i<2;i++){x.fillStyle='rgba(110,70,35,.5)';x.beginPath();x.ellipse(rnd()*w,rnd()*h,5,3,0,0,7);x.fill()}grain(x,w,h,12)});
TX.up=ctex(32,256,(x,w,h)=>{x.fillStyle='#1b63b0';x.fillRect(0,0,w,h);x.fillStyle='rgba(255,255,255,.1)';x.fillRect(0,0,3,h);x.fillStyle='#08182a';for(let i=0;i<10;i++)x.fillRect(w*.32,i*h/10+6,w*.36,h/10*.42)},{rep:[1,14]});
TX.haz=ctex(128,128,(x,w,h)=>{x.fillStyle='#f2c200';x.fillRect(0,0,w,h);x.fillStyle='#1d1d1d';for(let i=-3;i<4;i++){x.beginPath();x.moveTo(i*64,0);x.lineTo(i*64+32,0);x.lineTo(i*64+32+128,h);x.lineTo(i*64+128,h);x.closePath();x.fill()}});
TX.clad=ctex(256,256,(x,w,h)=>{x.fillStyle='#e8ebed';x.fillRect(0,0,w,h);for(let i=0;i<8;i++){const g=x.createLinearGradient(i*32,0,i*32+32,0);g.addColorStop(0,'rgba(0,0,0,.08)');g.addColorStop(.22,'rgba(255,255,255,.14)');g.addColorStop(.5,'rgba(0,0,0,0)');g.addColorStop(.85,'rgba(0,0,0,.05)');g.addColorStop(1,'rgba(0,0,0,.1)');x.fillStyle=g;x.fillRect(i*32,0,32,h)}x.fillStyle='rgba(0,0,0,.12)';x.fillRect(0,0,w,2);grain(x,w,h,5)});
TX.door=ctex(256,256,(x,w,h)=>{x.fillStyle='#dfe3e6';x.fillRect(0,0,w,h);for(let i=0;i<5;i++){const y=i*h/5;x.fillStyle='rgba(0,0,0,.2)';x.fillRect(0,y,w,3);x.fillStyle='rgba(255,255,255,.45)';x.fillRect(0,y+3,w,2);for(let k=0;k<7;k++){x.fillStyle='rgba(0,0,0,.05)';x.fillRect(0,y+9+k*6,w,1)}}x.fillStyle='#3d4a55';for(let k=0;k<4;k++)x.fillRect(22+k*56,h*.43,38,16)});
TX.ply=ctex(256,256,(x,w,h)=>{x.fillStyle='#d0aa77';x.fillRect(0,0,w,h);for(let i=0;i<40;i++){x.strokeStyle=`rgba(140,95,50,${rr(.08,.2)})`;x.lineWidth=rr(.5,2);x.beginPath();const y=rnd()*h;x.moveTo(0,y);x.bezierCurveTo(w*.3,y+rr(-6,6),w*.7,y+rr(-6,6),w,y);x.stroke()}x.fillStyle='rgba(80,50,20,.35)';x.fillRect(0,0,3,h);grain(x,w,h,8)});
TX.belt=ctex(64,64,(x,w,h)=>{x.fillStyle='#2a2e33';x.fillRect(0,0,w,h);x.fillStyle='rgba(255,255,255,.07)';for(let i=0;i<4;i++)x.fillRect(i*16,0,3,h);grain(x,w,h,14)},{rep:[52,1]});
TX.scr=ctex(128,80,(x,w,h)=>{x.fillStyle='#0e2a40';x.fillRect(0,0,w,h);x.fillStyle='#2f8fd6';x.fillRect(6,6,w-12,10);x.fillStyle='#9fd0f2';for(let i=0;i<5;i++)x.fillRect(8,22+i*10,rr(40,110),4);x.fillStyle='#f2c200';x.fillRect(w-30,h-18,22,10)},{clamp:1});
TX.spot=ctex(128,128,(x,w,h)=>{const g=x.createRadialGradient(64,64,0,64,64,64);g.addColorStop(0,'rgba(150,205,255,1)');g.addColorStop(.3,'rgba(40,130,255,.9)');g.addColorStop(1,'rgba(0,80,255,0)');x.fillStyle=g;x.fillRect(0,0,w,h)},{clamp:1});
TX.ao=ctex(128,128,(x,w,h)=>{x.shadowColor='#000';x.shadowBlur=22;x.shadowOffsetX=1000;x.fillStyle='#000';x.fillRect(30-1000,30,68,68)},{srgb:false,clamp:1});
TX.asg=ctex(512,128,(x,w,h)=>{['A','B','C'].forEach((c,i)=>{x.fillStyle='#0f6fb0';x.fillRect(i*128+4,4,120,120);x.strokeStyle='#fff';x.lineWidth=4;x.strokeRect(i*128+12,12,104,104);x.fillStyle='#fff';x.font='700 76px Inter,sans-serif';x.textAlign='center';x.textBaseline='middle';x.fillText(c,i*128+64,70)})},{font:1,clamp:1});
TX.sign=ctex(2048,256,(x,w,h)=>{mark(x,40,28,.53,'#0f7dc2');x.fillStyle='#14364f';x.font='500 150px Outfit, Inter, sans-serif';x.textBaseline='middle';x.fillText('LOGI83',270,122);x.fillStyle='#4b5b69';x.font='400 62px Inter, sans-serif';x.fillText('Progettiamo efficienza, insieme.',900,128)},{font:1,clamp:1});
const trailerTex=brand=>ctex(2048,424,(x,w,h)=>{x.fillStyle='#f3f5f6';x.fillRect(0,0,w,h);for(let i=1;i<12;i++){x.fillStyle='rgba(0,0,0,.05)';x.fillRect(i*w/12,0,3,h)}x.fillStyle='rgba(0,0,0,.07)';x.fillRect(0,8,w,3);x.fillRect(0,h-12,w,3);
 if(brand){x.fillStyle='#0f7dc2';x.fillRect(0,h*.82,w,h*.18);mark(x,150,34,.76,'#0f7dc2');x.fillStyle='#14364f';x.font='500 190px Outfit, Inter, sans-serif';x.textBaseline='middle';x.fillText('LOGI83',520,h*.36);x.fillStyle='#4b5b69';x.font='400 64px Inter, sans-serif';x.fillText('Progettiamo efficienza, insieme.',530,h*.64)}
 else{x.fillStyle='#8f9ca6';x.fillRect(0,h*.84,w,h*.05)}},{font:brand,clamp:1});

/* ---------- materials ---------- */
const MS=(c,o)=>new T.MeshStandardMaterial(Object.assign({color:c,roughness:.8,metalness:0},o||{}));
const PO={polygonOffset:true,polygonOffsetFactor:-2,polygonOffsetUnits:-2};
const MAT={
 floor:MS('#d9d9d6',{map:TX.conc,roughness:.5,envMapIntensity:.45}),slab:MS('#b2b6b6',{roughness:.95}),ground:MS('#ccd3d5',{roughness:1}),asph:MS('#ffffff',{map:TX.asph,roughness:.92}),
 clad:MS('#ffffff',{map:TX.clad,roughness:.55,metalness:.1}),blue:MS('#0f74b8',{roughness:.4,metalness:.15}),win:MS('#a7c4d6',{roughness:.12,metalness:.5}),col:MS('#6c7a85',{roughness:.5,metalness:.4}),
 haz:MS('#ffffff',{map:TX.haz,roughness:.55}),up:MS('#ffffff',{map:TX.up,roughness:.45,metalness:.3}),brace:MS('#1b63b0',{roughness:.45,metalness:.3}),beam:MS('#ee7712',{roughness:.38,metalness:.25}),
 plate:MS('#7b858d',{roughness:.6,metalness:.4}),label:MS('#f5f5f0',{roughness:.7}),wood:MS('#ffffff',{map:TX.wood,roughness:.85}),
 cTop:MS('#ffffff',{map:TX.cTop,roughness:.82}),cSA:MS('#ffffff',{map:TX.cSA,roughness:.82}),cSB:MS('#ffffff',{map:TX.cSB,roughness:.82}),cBot:MS('#a98250',{roughness:.9}),kraftP:MS('#c29a62',{roughness:.85}),
 filmB:MS('#2f8fe0',{transparent:true,opacity:.6,roughness:.16,metalness:.1,envMapIntensity:1.5,depthWrite:false}),
 yel:MS('#f6b400',{roughness:.3,metalness:.05}),dk:MS('#2b3036',{roughness:.5,metalness:.2}),rub:MS('#1b1d20',{roughness:.92}),rim:MS('#c7ccd1',{roughness:.3,metalness:.75}),
 steel:MS('#a3adb5',{roughness:.36,metalness:.65}),mast:MS('#30353b',{roughness:.42,metalness:.5}),seat:MS('#1d2024',{roughness:.65}),glass:MS('#18262f',{roughness:.04,metalness:.65}),
 lamp:MS('#fff6dc',{emissive:'#fff1c8',emissiveIntensity:1.3,roughness:.3}),tail:MS('#6a0c0c',{emissive:'#ff2a1a',emissiveIntensity:.9,roughness:.3}),
 beacon:MS('#ff8a00',{emissive:'#ff7a00',emissiveIntensity:1,roughness:.3}),
 vis:MS('#d3ee2b',{emissive:'#3a4800',roughness:.62}),refl:MS('#d6dce1',{roughness:.2,metalness:.85}),navy:MS('#1e2938',{roughness:.78}),
 sk1:MS('#e3b393',{roughness:.6}),sk2:MS('#b77f59',{roughness:.6}),sk3:MS('#7b4f35',{roughness:.6}),hatW:MS('#f3f3f0',{roughness:.32}),hatY:MS('#f4c400',{roughness:.32}),hatB:MS('#1e74c6',{roughness:.32}),shoe:MS('#24211f',{roughness:.7}),
 belt:MS('#ffffff',{map:TX.belt,roughness:.7}),frame:MS('#8a9aa6',{roughness:.38,metalness:.55}),top:MS('#c3ccd2',{roughness:.32,metalness:.45}),
 screen:MS('#0e2a40',{map:TX.scr,emissive:'#ffffff',emissiveMap:TX.scr,emissiveIntensity:.9,roughness:.2}),black:MS('#141618',{roughness:.95}),door:MS('#ffffff',{map:TX.door,roughness:.45,metalness:.2}),
 green:MS('#0c3',{emissive:'#13d63c',emissiveIntensity:1.6}),red:MS('#a00',{emissive:'#ff2a1a',emissiveIntensity:1.6}),
 trW:MS('#f3f5f6',{roughness:.34,metalness:.1}),trA:MS('#ffffff',{map:trailerTex(1),roughness:.34,metalness:.1}),trB:MS('#ffffff',{map:trailerTex(0),roughness:.34,metalness:.1}),ply:MS('#ffffff',{map:TX.ply,roughness:.8}),
 chas:MS('#23272b',{roughness:.6,metalness:.3}),cabB:MS('#0f6fb0',{roughness:.2,metalness:.25}),cabW:MS('#f2f4f5',{roughness:.2,metalness:.15}),grille:MS('#2b3035',{roughness:.4,metalness:.6}),
 paintY:MS('#efbf00',Object.assign({roughness:.6},PO)),paintW:MS('#f2f2ee',Object.assign({roughness:.6},PO)),paintG:MS('#2e8a57',Object.assign({roughness:.6},PO)),
 ao:new T.MeshBasicMaterial(Object.assign({map:TX.ao,color:'#000',transparent:true,opacity:.42,depthWrite:false},PO)),
 spot:new T.MeshBasicMaterial({map:TX.spot,transparent:true,blending:T.AdditiveBlending,depthWrite:false,toneMapped:false,opacity:.8}),
 sign:MS('#ffffff',{map:TX.sign,transparent:true,roughness:.5}),asg:MS('#ffffff',{map:TX.asg,roughness:.4}),
 bin:MS('#1f6fc0',{roughness:.5}),binY:MS('#f2b200',{roughness:.5}),orange:MS('#f08a1c',{roughness:.4,metalness:.2}),red2:MS('#c8201a',{roughness:.35}),white:MS('#f2f4f5',{roughness:.45}),cab:MS('#5d6a73',{roughness:.45,metalness:.35})};
const NOCAST=new Set(['filmB','ao','paintY','paintW','paintG','spot','label','floor','asph','ground','sign','screen']);

/* ---------- geometry helpers ---------- */
const G1=new T.BoxGeometry(1,1,1);
const _p=new T.Vector3(),_s=new T.Vector3(),_q=new T.Quaternion(),_e=new T.Euler();
const mtx=(x,y,z,rx=0,ry=0,rz=0,sx=1,sy=1,sz=1)=>new T.Matrix4().compose(_p.set(x,y,z),_q.setFromEuler(_e.set(rx,ry,rz,'YXZ')),_s.set(sx,sy,sz));
function boxUV(w,h,d,t){const g=new T.BoxGeometry(w,h,d),uv=g.attributes.uv,f=[[d,h],[d,h],[w,d],[w,d],[w,h],[w,h]];for(let i=0;i<24;i++){const k=f[i>>2];uv.setXY(i,uv.getX(i)*k[0]/t,uv.getY(i)*k[1]/t)}return g}
function rbox(w,h,d,r,seg=2){seg=seg*2+1;r=Math.min(w/2,h/2,d/2,r);const g=new T.BoxGeometry(1,1,1,seg,seg,seg).toNonIndexed(),P=g.attributes.position.array,N=g.attributes.normal.array,b=new T.Vector3(w,h,d).divideScalar(2).subScalar(r),p=new T.Vector3(),n=new T.Vector3(),hs=.5/seg;
 for(let i=0;i<P.length;i+=3){p.fromArray(P,i);n.copy(p);n.x-=Math.sign(n.x)*hs;n.y-=Math.sign(n.y)*hs;n.z-=Math.sign(n.z)*hs;n.normalize();P[i]=b.x*Math.sign(p.x)+n.x*r;P[i+1]=b.y*Math.sign(p.y)+n.y*r;P[i+2]=b.z*Math.sign(p.z)+n.z*r;N[i]=n.x;N[i+1]=n.y;N[i+2]=n.z}return g}
const GC={};const cached=(k,f)=>GC[k]||(GC[k]=f());
const tireG=(r,w)=>cached('t'+r+w,()=>{const g=new T.LatheGeometry([[r*.6,w/2],[r*.9,w/2],[r*.985,w*.38],[r,w*.2],[r,-w*.2],[r*.985,-w*.38],[r*.9,-w/2],[r*.6,-w/2]].map(a=>new T.Vector2(a[0],a[1])),28);g.rotateX(PI/2);return g});
const rimG=(r,w)=>cached('r'+r+w,()=>new T.CylinderGeometry(r*.6,r*.6,w*.84,20).rotateX(PI/2));
const hubG=(r,w)=>cached('h'+r+w,()=>new T.CylinderGeometry(r*.22,r*.22,w*1.04,12).rotateX(PI/2));
const FP=new T.PlaneGeometry(1,1).rotateX(-PI/2);
function planeUV(u0,u1,v0=0,v1=1){const g=new T.PlaneGeometry(1,1),uv=g.attributes.uv;for(let i=0;i<uv.count;i++)uv.setXY(i,lerp(u0,u1,uv.getX(i)),lerp(v0,v1,uv.getY(i)));return g}
function mergeG(list){let n=0;const gs=list.map(([g,m])=>{const q=g.index?g.toNonIndexed():g.clone();q.applyMatrix4(m);n+=q.attributes.position.count;return q});
 const P=new Float32Array(n*3),N=new Float32Array(n*3),U=new Float32Array(n*2);let o=0;
 for(const q of gs){P.set(q.attributes.position.array,o*3);N.set(q.attributes.normal.array,o*3);if(q.attributes.uv)U.set(q.attributes.uv.array,o*2);o+=q.attributes.position.count;q.dispose()}
 const r=new T.BufferGeometry();r.setAttribute('position',new T.BufferAttribute(P,3));r.setAttribute('normal',new T.BufferAttribute(N,3));r.setAttribute('uv',new T.BufferAttribute(U,2));r.computeBoundingSphere();return r}
function Bld(){const m={},o={add(k,g,M){if(!MAT[k])throw Error('material '+k);(m[k]=m[k]||[]).push([g,M]);return o},box(k,w,h,d,x,y,z,rx,ry,rz){return o.add(k,G1,mtx(x,y,z,rx||0,ry||0,rz||0,w,h,d))},
 build(p){for(const k in m){const me=new T.Mesh(mergeG(m[k]),MAT[k]);me.castShadow=!NOCAST.has(k);me.receiveShadow=true;p.add(me)}return p}};return o}
const _a=new T.Vector3(),_b=new T.Vector3(),_up=new T.Vector3(0,1,0);
function tube(B,k,a,b,r,cap){_a.set(a[0],a[1],a[2]);_b.set(b[0],b[1],b[2]);const d=_b.clone().sub(_a),L=d.length();const g=cap?new T.CapsuleGeometry(r,Math.max(.001,L),4,10):new T.CylinderGeometry(r,r,L,12);
 B.add(k,g,new T.Matrix4().compose(_a.clone().add(_b).multiplyScalar(.5),new T.Quaternion().setFromUnitVectors(_up,d.normalize()),new T.Vector3(1,1,1)))}
const arc=(cx,cz,r,a0,a1,n)=>{const o=[];for(let i=0;i<=n;i++){const a=lerp(a0,a1,i/n);o.push([cx+r*Math.cos(a),cz+r*Math.sin(a)])}return o};
const INS={};
const insDef=(k,geo,mat,cast=true)=>INS[k]={geo,mat,M:[],C:[],cast};
const put=(k,M,c)=>{INS[k].M.push(M);INS[k].C.push(c||null)};
function insBuild(){for(const k in INS){const I=INS[k],n=I.M.length;if(!n)continue;const im=new T.InstancedMesh(I.geo,I.mat,n);I.M.forEach((m,i)=>im.setMatrixAt(i,m));
 if(I.C.some(c=>c)){const w=new T.Color(1,1,1);I.C.forEach((c,i)=>im.setColorAt(i,c||w))}im.castShadow=I.cast;im.receiveShadow=true;im.frustumCulled=false;scene.add(im)}}
const CMAT_A=[MAT.cSA,MAT.cSA,MAT.cTop,MAT.cBot,MAT.cSA,MAT.cSA],CMAT_B=[MAT.cSB,MAT.cSB,MAT.cTop,MAT.cBot,MAT.cSB,MAT.cSB];
insDef('wood',G1,MAT.wood);insDef('cA',G1,CMAT_A);insDef('cB',G1,CMAT_B);insDef('ao',FP,MAT.ao,false);
insDef('up',G1,MAT.up);insDef('brace',G1,MAT.brace);insDef('beam',G1,MAT.beam);insDef('plate',G1,MAT.plate);insDef('ug',G1,MAT.yel);
const shade=(a,b)=>new T.Color().setScalar(rr(a,b));

/* a EUR pallet 1.2 x 0.8 (long side on local x) with a carton load */
function load(x,y,z,ry,o={}){const c=Math.cos(ry),s=Math.sin(ry),P=(lx,ly,lz,sx,sy,sz,k,col,rj=0)=>put(k,mtx(x+lx*c+lz*s,y+ly,z-lx*s+lz*c,0,ry+rj,0,sx,sy,sz),col);
 const wc=shade(.8,1.08);
 P(0,.133,0,1.2,.022,.8,'wood',wc);for(const a of[-.525,0,.525])P(a,.061,0,.145,.122,.8,'wood',wc);
 if(o.empty)return .144;
 const lay=o.lay||2+Math.floor(rnd()*2),six=rnd()<.6,nx=six?3:2,cw=six?.4:.6,ch=o.ch||rr(.24,.33);
 for(let l=0;l<lay;l++)for(let i=0;i<nx;i++)for(let j=0;j<2;j++){if(l===lay-1&&o.partial&&rnd()<.4)continue;P(-.6+cw/2+i*cw,.144+ch*(l+.5),-.2+j*.4,cw-.012,ch-.005,.388,rnd()<.5?'cA':'cB',shade(.84,1.06),(rnd()-.5)*.03)}
 if(o.ao)put('ao',mtx(x,.006,z,0,ry,0,1.8,1,1.3));
 return .144+ch*lay}
function palB(B,o){const W=(lx,ly,lz,sx,sy,sz)=>B.box('wood',sx,sy,sz,lx,ly,lz);
 for(const q of[-.34,-.17,0,.17,.34])W(0,.133,q,1.2,.022,.11);for(const q of[-.525,0,.525])W(q,.111,0,.145,.022,.8);
 for(const a of[-.525,0,.525])for(const b of[-.33,0,.33])W(a,.061,b,.145,.078,.1);for(const q of[-.33,0,.33])W(0,.011,q,1.2,.022,.1);
 const lay=o.lay||3,ch=o.ch||.3;for(let l=0;l<lay;l++)for(let i=0;i<3;i++)for(let j=0;j<2;j++)B.box(o.cm||'cSA',.388,ch-.005,.388,-.4+i*.4,.144+ch*(l+.5),-.2+j*.4);
 if(o.film)B.box(o.film,1.22,ch*lay+.02,.82,0,.144+ch*lay/2,0)}

await step(.52,'Costruzione del magazzino');
/* ---------- building ---------- */
const S=Bld(),H=9;
S.add('ground',new T.PlaneGeometry(440,440),mtx(0,-1.1,0,-PI/2));S.box('slab',60.8,1.1,45,-.1,-.55,0);
S.add('floor',new T.PlaneGeometry(60.8,45),mtx(-.1,.001,0,-PI/2));S.add('asph',new T.PlaneGeometry(26,52),mtx(43.3,-1.048,0,-PI/2));
S.add('clad',boxUV(61,H,.3,2),mtx(0,H/2,-22.15));S.add('clad',boxUV(.3,H,45,2),mtx(-30.35,H/2,0));
const DZ=[16,10.5,-1,-6,-16],OPEN=new Set([16,-6]);
{const zs=[-22.3];[...DZ].sort((a,b)=>a-b).forEach(z=>zs.push(z-1.6,z+1.6));zs.push(22.5);for(let i=0;i<zs.length;i+=2)S.add('clad',boxUV(.3,3.4,zs[i+1]-zs[i],2),mtx(30.15,1.7,(zs[i]+zs[i+1])/2))}
S.add('clad',boxUV(.3,H-3.4,44.8,2),mtx(30.15,3.4+(H-3.4)/2,.1));
S.box('win',61,.9,.34,0,7.2,-22.15);S.box('win',.34,.9,45,-30.35,7.2,0);S.box('win',.34,.9,44.8,30.15,7.2,.1);
S.box('blue',61.1,.6,.36,0,8.7,-22.15);S.box('blue',.36,.6,45,-30.35,8.7,0);S.box('blue',.36,.6,44.8,30.15,8.7,.1);
for(let x=-22.5;x<=22.5;x+=7.5){S.box('col',.32,H,.32,x,H/2,-21.84);S.box('haz',.48,.8,.48,x,.4,-21.84)}
for(let z=-15;z<=15;z+=7.5)S.box('col',.32,H,.32,-30.04,H/2,z);
for(const z of[-11,4.5,19.5]){S.box('col',.32,H,.32,29.84,H/2,z);S.box('haz',.48,.8,.48,29.84,.4,z)}
for(const x of[-7.5,7.5,22.5]){S.add('red2',new T.CylinderGeometry(.09,.09,.5,14),mtx(x+.34,.95,-21.8));S.box('red2',.28,.28,.01,x+.34,1.6,-21.98+.31)}
S.add('sign',new T.PlaneGeometry(24,3),mtx(-4,5.4,-21.6));
/* docks */
for(const z of DZ){const op=OPEN.has(z);
 S.box('steel',.12,3.5,.1,29.95,1.75,z-1.65);S.box('steel',.12,3.5,.1,29.95,1.75,z+1.65);S.box('steel',.12,.12,3.4,29.95,3.45,z);
 S.box('plate',1.6,.03,2.9,29.2,.015,z);S.box('haz',.14,.032,2.9,28.33,.016,z);
 if(op){S.box('plate',.9,.03,2.4,30.5,.015,z);S.add('door',G1,mtx(28.2,3.66,z,0,0,PI/2,3.3,.06,3.1));S.box('steel',3.6,.08,.06,28.2,3.72,z-1.6);S.box('steel',3.6,.08,.06,28.2,3.72,z+1.6)}
 else S.box('door',.08,3.4,3.2,30.02,1.7,z);
 S.box('dk',.1,.32,.18,29.92,2.4,z+1.95);S.box(op?'green':'red',.04,.09,.1,29.86,2.46,z+1.95);
 S.box('rub',.14,.42,.28,30.37,-.42,z-1.1);S.box('rub',.14,.42,.28,30.37,-.42,z+1.1);
 S.box('black',.6,.6,3.8,30.6,3.72,z);S.box('black',.6,3.9,.35,30.6,1.55,z-1.75);S.box('black',.6,3.9,.35,30.6,1.55,z+1.75);
 S.add('paintW',FP,mtx(41.7,-1.044,z-1.85,0,0,0,20.5,1,.12));S.add('paintW',FP,mtx(41.7,-1.044,z+1.85,0,0,0,20.5,1,.12))}
for(const z of[-14,13]){S.add('col',new T.CylinderGeometry(.09,.13,10,10),mtx(55,3.95,z));S.box('col',1.6,.1,.12,54.3,8.9,z);S.box('dk',.6,.16,.4,53.6,8.85,z);S.box('lamp',.5,.02,.3,53.6,8.76,z)}
/* floor marking */
const paint=(k,x,z,w,d,ry=0)=>S.add(k,FP,mtx(x,.004,z,0,ry,0,w,1,d));
const rect=(x,z,w,d,t=.07)=>{paint('paintY',x,z-d/2,w+t,t);paint('paintY',x,z+d/2,w+t,t);paint('paintY',x-w/2,z,t,d);paint('paintY',x+w/2,z,t,d)};
paint('paintY',-6.3,2.4,46.6,.12);paint('paintY',-9.8,10.8,39.6,.12);
for(let x=-11;x<9;x+=2)paint('paintW',x,6,1,.1);
paint('paintG',-9.8,21.3,39.6,1.3);paint('paintW',-9.8,20.62,39.6,.07);paint('paintW',-9.8,21.98,39.6,.07);
[-26.3,-19.8,-13.3].forEach(x=>paint('paintW',x,1.05,4,.16));
for(let i=0;i<5;i++)rect(19+i*2,11.6,1.5,1.1);for(let i=0;i<4;i++)rect(13+i*2,20.2,1.5,1.1);
[[23,-9.6],[25,-9.6],[27,-9.6],[24.5,-2.4],[26.5,-2.4],[1.5,-12],[6,-12.3],[12.5,-12],[17.5,-12]].forEach(p=>rect(p[0],p[1],1.5,1.1));
for(const z of DZ)rect(28.3,z,3.2,3.4,.1);
rect(11.5,-15.75,27.5,5.7,.1);

await step(.58,'Scaffalature e pallet');
/* ---------- racking ---------- */
const ROWS=[[-28.95,1],[-23.65,-1],[-22.45,1],[-17.15,-1],[-15.95,1],[-10.65,-1]],Z0=-18,NB=7,BL=2.7,BEAMS=[1.75,3.45,5.15],UH=6.6;
for(const [xc,face] of ROWS){
 for(let k=0;k<=NB;k++){const z=Z0+k*BL;
  for(const sx of[-1,1]){put('up',mtx(xc+sx*.51,UH/2,z,0,0,0,.08,UH,.085));put('plate',mtx(xc+sx*.51,.012,z,0,0,0,.17,.024,.17))}
  put('ug',mtx(xc+face*.51,.22,z,0,0,0,.15,.44,.15));
  for(const y of[.25,UH-.25])put('brace',mtx(xc,y,z,0,0,0,.94,.035,.03));
  for(let j=0;j<7;j++){const y0=.25+j*.87,dx=j%2?-.94:.94;put('brace',mtx(xc,y0+.435,z,0,0,Math.atan2(.87,dx),Math.hypot(.94,.87),.03,.03))}}
 for(let b=0;b<NB;b++){const zc=Z0+b*BL+BL/2;
  for(const yt of BEAMS){for(const sx of[-1,1])put('beam',mtx(xc+sx*.51,yt-.06,zc,0,0,0,.05,.12,BL-.09))}
  [0,...BEAMS].forEach((yt,l)=>{for(const o of[-.9,0,.9]){if(xc===-10.65&&l===2&&b===4&&o===0)continue;if(rnd()<.2)continue;load(xc,yt,zc+o,0,{lay:2+Math.floor(rnd()*2),ch:rr(.25,.3),partial:1,ao:!l})}})}}
[[-28.95,1.1],[-23.05,2.3],[-16.55,2.3],[-10.65,1.1]].forEach(([x,w])=>{S.box('haz',w+.1,.4,.12,x,.32,1.35);S.box('haz',.12,.55,.12,x-w/2,.27,1.35);S.box('haz',.12,.55,.12,x+w/2,.27,1.35)});
[[-26.3,0],[-19.8,1],[-13.3,2]].forEach(([x,i])=>{S.box('steel',4.3,.08,.08,x,6.55,.9);S.box('steel',.03,.4,.03,x-.3,6.33,.92);S.box('steel',.03,.4,.03,x+.3,6.33,.92);S.add('asg',planeUV(i/4,(i+1)/4),mtx(x,5.85,.95,0,0,0,.75,.75,1))});
/* block stacking, staging, trailers */
for(let i=0;i<10;i++)for(let j=0;j<3;j++){if(rnd()<.12)continue;const n=1+Math.floor(rnd()*2);let y=0;for(let k=0;k<n;k++)y+=load(-25.4+i*1.45,y,13.2+j*2.05,PI/2,{lay:3,ch:.3,ao:!k})}
for(let i=0;i<5;i++)if(i!==2)load(19+i*2,0,11.6,0,{ao:1,partial:1});for(let i=0;i<4;i++)load(13+i*2,0,20.2,0,{ao:1,lay:2+Math.floor(rnd()*3)});
[[23,-9.6],[25,-9.6],[27,-9.6],[24.5,-2.4],[26.5,-2.4]].forEach(p=>load(p[0],0,p[1],0,{lay:3,ch:.29,ao:1}));
[[1.5,-12],[12.5,-12],[17.5,-12]].forEach(p=>load(p[0],0,p[1],0,{partial:1,lay:2,ao:1}));
for(const z of[16,-6])for(let i=0;i<5;i++)for(const o of[-.82,0,.82])load(43.8-i*1.22,0,z+o,0,{lay:3,ch:.28});
/* picking: belt conveyor, packing benches */
const CZ=-16.4,CX0=-1.5,CX1=24.5,CL=CX1-CX0,CXM=(CX0+CX1)/2;
S.box('frame',CL,.16,.05,CXM,.8,CZ-.34);S.box('frame',CL,.16,.05,CXM,.8,CZ+.34);S.box('belt',CL,.03,.62,CXM,.86,CZ);
S.box('steel',CL,.03,.03,CXM,.99,CZ-.36);S.box('steel',CL,.03,.03,CXM,.99,CZ+.36);
for(let x=CX0+.6;x<CX1;x+=2.5){for(const dz of[-.3,.3]){S.box('frame',.06,.78,.06,x,.39,CZ+dz);S.box('steel',.02,.14,.02,x,.92,CZ+dz*1.2)}S.box('frame',.05,.05,.6,x,.2,CZ)}
S.add('white',rbox(2,1.7,1.3,.06),mtx(-.8,.85,CZ));S.box('blue',2.02,.18,1.32,-.8,1.5,CZ);S.box('black',.02,.46,.72,.21,1.0,CZ);
S.add('white',rbox(2.2,1.7,1.2,.06),mtx(23.7,.85,CZ));S.box('blue',2.22,.18,1.22,23.7,1.5,CZ);S.box('black',.02,.46,.72,22.59,1.0,CZ);S.add('screen',new T.PlaneGeometry(.34,.22),mtx(23.2,1.2,CZ+.61));
for(const tx of[1.5,8,13,18]){S.box('top',2,.04,.9,tx,.9,-14.6);for(const [lx,lz] of[[-.95,-.4],[.95,-.4],[-.95,.4],[.95,.4]])S.box('frame',.05,.88,.05,tx+lx,.44,-14.6+lz);S.box('frame',1.95,.03,.8,tx,.25,-14.6);
 S.box('dk',.5,.32,.04,tx-.5,1.33,-14.98);S.add('screen',new T.PlaneGeometry(.46,.28),mtx(tx-.5,1.33,-14.958));S.box('dk',.04,.3,.04,tx-.5,1.06,-15.0);
 S.box('dk',.06,.04,.16,tx+.3,.94,-14.4);S.box('kraftP',.6,.18,.45,tx+.55,1.01,-14.8);S.box('cSA',.4,.3,.3,tx-.05,1.07,-14.55);S.box('dk',.12,.1,.06,tx-.35,.97,-14.3)}

await step(.64,'Mezzi e baie di carico');
/* ---------- trucks (static) ---------- */
function wheelS(x,z,r,w,y0=-1.05){const y=y0+r;S.add('rub',tireG(r,w),mtx(x,y,z));S.add('rim',rimG(r,w),mtx(x,y,z));S.add('dk',hubG(r,w),mtx(x,y,z))}
function truck(z,o){const x0=30.95,L=13.6,W=2.55,Hh=2.75,xf=x0+L;
 S.box('chas',L,.12,W-.05,x0+L/2,-.06,z);for(const s of[-1,1]){S.box('chas',L-.4,.28,.14,x0+L/2+.2,-.26,z+s*.5);S.box('steel',6,.08,.05,x0+7.4,-.6,z+s*1.22);S.box('steel',6,.08,.05,x0+7.4,-.4,z+s*1.22)}
 for(const s of[-1,1]){S.box('trW',L,Hh+.1,.05,x0+L/2,(Hh+.1)/2,z+s*(W/2-.025));S.add(o.brand?'trA':'trB',new T.PlaneGeometry(L,Hh+.1),mtx(x0+L/2,(Hh+.1)/2,z+s*(W/2+.003),0,s>0?0:PI,0));
  S.add('ply',new T.PlaneGeometry(L-.1,Hh),mtx(x0+L/2,Hh/2,z+s*(W/2-.053),0,s>0?PI:0,0));
  S.box('trW',1.26,Hh-.05,.04,x0+.66,Hh/2,z+s*(W/2+.03));S.box('steel',.03,Hh-.2,.03,x0+.45,Hh/2,z+s*(W/2+.06));S.box('steel',.03,Hh-.2,.03,x0+.95,Hh/2,z+s*(W/2+.06));
  S.box('steel',.1,Hh+.1,.1,x0+.05,(Hh+.1)/2,z+s*(W/2-.05));S.box('tail',.04,.14,.32,x0+.03,-.28,z+s*(W/2-.3));S.box('rub',.02,.5,.5,x0+5.9,-.75,z+s*.95);
  for(const ax of[x0+2.6,x0+3.9,x0+5.2])wheelS(ax,z+s*1.0,.47,.38);
  S.box('chas',.12,.85,.12,xf-2.4,-.5,z+s*.75);S.box('chas',.3,.05,.3,xf-2.4,-.92,z+s*.75)}
 S.box('trW',L,.08,W,x0+L/2,Hh+.12,z);S.box('trW',.08,Hh+.1,W,xf-.04,(Hh+.1)/2,z);S.add('ply',new T.PlaneGeometry(W-.1,Hh),mtx(xf-.09,Hh/2,z,0,-PI/2,0));
 S.add('ply',new T.PlaneGeometry(L-.1,W-.12),mtx(x0+L/2,.003,z,-PI/2,0,0));S.box('steel',.1,.15,W,x0+.05,Hh+.08,z);S.box('steel',.12,.12,W-.3,x0+.25,-.64,z);
 /* tractor */
 const cm=o.brand?'cabB':'cabW';
 S.box('chas',6.2,.26,.9,xf+.9,-.55,z);S.add('black',new T.CylinderGeometry(.9,.9,.06,24),mtx(xf-1.2,-.38,z));
 for(const s of[-1,1]){wheelS(xf-1.0,z+s*.78,.5,.3);wheelS(xf-1.0,z+s*1.1,.5,.3);wheelS(xf+2.6,z+s*1.02,.5,.32);S.box('chas',1.2,.06,.5,xf-1.0,-.02,z+s*.95)}
 S.add(cm,rbox(2.3,2.75,2.5,.14,3),mtx(xf+2.65,1.15,z));S.add(cm,rbox(1.7,.5,2.3,.2,3),mtx(xf+2.4,2.72,z,0,0,-.08));
 S.box('glass',.04,1.0,2.2,xf+3.81,1.5,z,0,0,.06);S.box('grille',.03,.85,1.5,xf+3.81,.3,z);S.box('dk',.28,.36,2.5,xf+3.72,-.45,z);
 for(const s of[-1,1]){S.box('glass',1.0,.8,.02,xf+3.15,1.6,z+s*1.255);S.box('lamp',.04,.18,.4,xf+3.82,-.15,z+s*.85);S.box('dk',.06,.06,.4,xf+3.5,1.9,z+s*1.4);S.box('dk',.1,.48,.08,xf+3.55,1.55,z+s*1.62);
  S.add('steel',new T.CylinderGeometry(.3,.3,1.2,18).rotateZ(PI/2),mtx(xf+.9,-.5,z+s*.98));S.box('dk',.5,.08,.3,xf+3.4,-.25,z+s*1.2)}}
truck(16,{brand:0});truck(-6,{brand:1});
/* rigid box truck at the closed dock */
{const z=-16,x0=31.0,L=6.4;S.box('trW',L,2.4,2.4,x0+L/2,1.2+.1,z);for(const s of[-1,1])S.add('trB',new T.PlaneGeometry(L,2.4),mtx(x0+L/2,1.3,z+s*1.203,0,s>0?0:PI,0));
 S.box('chas',L+2.6,.22,.9,x0+(L+2.6)/2,-.2,z);S.add('cabW',rbox(1.9,2.2,2.3,.14,3),mtx(x0+L+1.1,.75,z));S.box('glass',.04,.85,2.0,x0+L+2.06,1.15,z,0,0,.08);
 for(const s of[-1,1]){wheelS(x0+1.6,z+s*.95,.42,.28);wheelS(x0+L+1.2,z+s*.95,.42,.28);S.box('glass',.8,.6,.02,x0+L+1.3,1.2,z+s*1.155);S.box('lamp',.04,.15,.35,x0+L+2.06,-.05,z+s*.75)}}
S.build(scene);

await step(.68,'Carrellisti e operatori');
/* ---------- forklift ---------- */
const LF=1.6;
function mkFork(o={}){const g=new T.Group(),B=Bld();
 B.add('yel',rbox(1.75,.62,1.08,.08),mtx(-.42,.62,0));B.add('dk',rbox(.56,.8,1.14,.14),mtx(-1.27,.84,0));B.add('yel',rbox(.5,.06,1.12,.02),mtx(-1.27,1.25,0));
 B.box('seat',.44,.12,.48,-.72,1.0,0);B.add('seat',rbox(.12,.5,.46,.05),mtx(-.95,1.26,0,0,0,.12));B.box('dk',.36,.28,.56,-.18,1.06,0);
 B.add('dk',new T.TorusGeometry(.17,.025,8,22),mtx(-.32,1.42,0,0,PI/2,.55));tube(B,'dk',[-.15,1.15,0],[-.3,1.4,0],.03);
 for(const s of[-1,1]){tube(B,'dk',[.12,.9,s*.5],[.02,2.15,s*.48],.035);tube(B,'dk',[-1.05,1.2,s*.5],[-1.05,2.15,s*.48],.035);B.box('dk',1.15,.05,.06,-.5,2.17,s*.48);
  B.box('lamp',.05,.09,.12,.06,2.02,s*.5);B.box('tail',.04,.08,.1,-1.56,1.05,s*.45);tube(B,'steel',[.1,.8,s*.42],[.56,1.0,s*.38],.04);
  B.box('mast',.1,2.45,.12,.62,1.3,s*.34)}
 B.box('dk',.06,.05,1.0,.02,2.17,0);B.box('dk',.06,.05,1.0,-1.05,2.17,0);for(let i=0;i<4;i++)B.box('dk',.04,.04,.96,-.82+i*.2,2.17,0);
 B.box('mast',.1,.12,.8,.62,2.47,0);B.box('mast',.1,.1,.8,.62,.25,0);B.add('steel',new T.CylinderGeometry(.05,.05,2.0,12),mtx(.56,1.15,0));
 B.add('beacon',new T.CylinderGeometry(.06,.07,.1,12),mtx(-1.0,2.25,.3));
 if(o.driver!==false){const sk=o.sk||'sk1',ht=o.ht||'hatW';
  B.add('navy',new T.CapsuleGeometry(.14,.26,4,12),mtx(-.74,1.38,0,0,0,.1,1,1,.75));B.add('vis',new T.CapsuleGeometry(.15,.22,4,12),mtx(-.74,1.4,0,0,0,.1,1,1,.78));
  B.add('refl',new T.CylinderGeometry(.152,.152,.03,16,1,true),mtx(-.74,1.33,0,0,0,.1,1,1,.78));B.add(sk,new T.SphereGeometry(.1,16,12),mtx(-.7,1.83,0,0,0,0,.95,1.12,1));
  B.add(ht,new T.SphereGeometry(.118,16,8,0,PI*2,0,PI/2),mtx(-.7,1.87,0));B.add(ht,new T.CylinderGeometry(.13,.13,.012,18),mtx(-.68,1.87,0));
  for(const s of[-1,1]){tube(B,'navy',[-.72,1.55,s*.2],[-.5,1.3,s*.2],.05,1);tube(B,'navy',[-.5,1.3,s*.2],[-.33,1.42,s*.14],.045,1);B.add(sk,new T.SphereGeometry(.045,10,8),mtx(-.32,1.43,s*.13));
   tube(B,'navy',[-.72,1.12,s*.11],[-.36,1.14,s*.12],.065,1);tube(B,'navy',[-.36,1.14,s*.12],[-.3,.78,s*.12],.055,1);B.box('shoe',.24,.08,.11,-.25,.76,s*.12)}}
 B.build(g);
 const inner=new T.Group(),car=new T.Group(),BI=Bld(),BC=Bld();
 for(const s of[-1,1]){BI.box('mast',.08,2.45,.09,.7,1.3,s*.27);BI.box('dk',.02,2.2,.04,.66,1.3,s*.12);BC.box('steel',.05,.5,.12,.83,.27,s*.26);BC.box('steel',1.15,.045,.12,1.42,.05,s*.26)}
 BI.box('mast',.08,.1,.62,.7,2.47,0);BC.box('mast',.06,.5,.95,.78,.3,0);for(let i=0;i<5;i++)BC.box('mast',.03,.75,.03,.78,.92,-.4+i*.2);BC.box('mast',.03,.04,.95,.78,1.3,0);
 BI.build(inner);BC.build(car);g.add(inner,car);
 const wheels=[],wh=(x,z,r,w,steer)=>{const piv=new T.Group(),wg=new T.Group();piv.position.set(x,r,z);const BW=Bld();BW.add('rub',tireG(r,w),new T.Matrix4());BW.add('rim',rimG(r,w),new T.Matrix4());BW.add('dk',hubG(r,w),new T.Matrix4());BW.build(wg);piv.add(wg);g.add(piv);const q={piv,wg,r,steer};wheels.push(q);return q};
 wh(.2,-.47,.31,.24);wh(.2,.47,.31,.24);wh(-1.12,-.4,.25,.2,1);wh(-1.12,.4,.25,.2,1);
 const spot=new T.Mesh(new T.PlaneGeometry(1.1,1.1).rotateX(-PI/2),MAT.spot);spot.position.set(4.2,.012,0);g.add(spot);
 const ao=new T.Mesh(FP,MAT.ao);ao.scale.set(3.4,1,1.7);ao.position.set(-.4,.007,0);g.add(ao);
 if(o.pallet){const p=new T.Group(),BP=Bld();palB(BP,o.pallet);BP.build(p);p.position.set(LF,0,0);car.add(p)}
 scene.add(g);
 return{g,lift(h){car.position.y=h;inner.position.y=Math.max(0,h-.95)},pose(x,z,th,d,steer){g.position.set(x,0,z);g.rotation.y=th;for(const w of wheels){w.wg.rotation.z=-d/w.r;if(w.steer)w.piv.rotation.y=steer||0}}}}

/* ---------- people ---------- */
function mkWorker(sk,ht,x,z,th,tool){const g=new T.Group(),body=new T.Group();g.add(body);const B=Bld();
 B.add('navy',new T.CapsuleGeometry(.15,.3,4,12),mtx(0,1.22,0,0,0,0,1,1,.72));B.add('vis',new T.CapsuleGeometry(.158,.26,4,12),mtx(0,1.25,0,0,0,0,1,1,.75));
 for(const y of[1.13,1.31])B.add('refl',new T.CylinderGeometry(.162,.162,.032,16,1,true),mtx(0,y,0,0,0,0,1,1,.75));
 B.add('navy',new T.CapsuleGeometry(.13,.1,4,10),mtx(0,.98,0,0,0,0,1,1,.8));B.add(sk,new T.CylinderGeometry(.05,.055,.1,10),mtx(0,1.53,0));
 B.add(sk,new T.SphereGeometry(.1,16,12),mtx(.01,1.66,0,0,0,0,.95,1.12,1));B.add(ht,new T.SphereGeometry(.118,16,8,0,PI*2,0,PI/2),mtx(0,1.7,0));B.add(ht,new T.CylinderGeometry(.128,.128,.012,18),mtx(.02,1.7,0));B.box(ht,.1,.012,.16,.13,1.7,0);
 B.build(body);
 const leg=sz=>{const hip=new T.Group();hip.position.set(0,.95,sz);Bld().add('navy',new T.CapsuleGeometry(.068,.32,4,10),mtx(0,-.22,0)).build(hip);const knee=new T.Group();knee.position.y=-.44;Bld().add('navy',new T.CapsuleGeometry(.058,.32,4,10),mtx(0,-.22,0)).box('shoe',.26,.08,.11,.05,-.46,0).build(knee);hip.add(knee);body.add(hip);return{hip,knee}};
 const arm=sz=>{const sh=new T.Group();sh.position.set(0,1.43,sz);Bld().add('navy',new T.CapsuleGeometry(.05,.22,4,8),mtx(0,-.15,0)).build(sh);const el=new T.Group();el.position.y=-.3;const BE=Bld().add('navy',new T.CapsuleGeometry(.045,.2,4,8),mtx(0,-.13,0)).add(sk,new T.SphereGeometry(.048,10,8),mtx(0,-.29,0));if(tool&&sz>0)BE.box('dk',.2,.02,.14,.05,-.33,0);BE.build(el);sh.add(el);body.add(sh);return{sh,el}};
 const w={g,body,L:[leg(-.1),leg(.1)],A:[arm(-.21),arm(.21)]};const ao=new T.Mesh(FP,MAT.ao);ao.scale.set(.9,1,.7);ao.position.y=.007;g.add(ao);
 g.position.set(x,0,z);g.rotation.y=th;scene.add(g);return w}
function walk(w,ph){const s=Math.sin(ph),c=Math.cos(ph);w.L[0].hip.rotation.z=s*.42;w.L[1].hip.rotation.z=-s*.42;w.L[0].knee.rotation.z=-Math.max(0,c)*.75;w.L[1].knee.rotation.z=-Math.max(0,-c)*.75;
 w.A[0].sh.rotation.z=-s*.35;w.A[1].sh.rotation.z=s*.35;w.A[0].el.rotation.z=.25;w.A[1].el.rotation.z=.25;w.body.position.y=Math.abs(c)*.025}
function work(w,t,k){const a=.5-.5*Math.cos(t*.9+k);w.A[1].sh.rotation.z=.25+a*.85;w.A[1].el.rotation.z=.35+a*.5;w.A[0].sh.rotation.z=.15+a*.25;w.A[0].el.rotation.z=.5;w.body.rotation.y=Math.sin(t*.45+k)*.1;w.body.rotation.z=-a*.08}

/* ---------- dynamic objects ---------- */
insBuild();
const HF=mkFork({sk:'sk1',ht:'hatW'}),HP=new T.Group();{const B=Bld();palB(B,{film:'filmB',lay:4,ch:.27});B.build(HP)}scene.add(HP);
const PAT=[{f:mkFork({sk:'sk2',ht:'hatY',pallet:{lay:3}}),a:[-26.3,2.2],b:[-26.3,-13.6],th:PI/2,T:38,o:3,lift:3.5},
 {f:mkFork({sk:'sk3',ht:'hatW',pallet:{lay:3}}),a:[-19.8,2.2],b:[-19.8,-9.4],th:PI/2,T:32,o:14,lift:1.8}];
PAT.forEach(p=>p.len=Math.hypot(p.b[0]-p.a[0],p.b[1]-p.a[1]));
function patrol(P,t){const c=((t+P.o)%P.T)/P.T;let u,h=.12;if(c<.35)u=sm5(c/.35);else if(c<.62){u=1;if(P.lift){const k=(c-.35)/.27;h=k<.5?lerp(.12,P.lift,sm(k*2)):lerp(P.lift,.12,sm(k*2-1))}}else u=1-sm5((c-.62)/.38);
 P.f.pose(lerp(P.a[0],P.b[0],u),lerp(P.a[1],P.b[1],u),P.th,u*P.len,0);P.f.lift(h)}
const PICK=[1.5,8,13,18].map((x,i)=>mkWorker(['sk1','sk2','sk3','sk2'][i],['hatW','hatY','hatW','hatB'][i],x-.3+(i===1?-.1:0),-13.72,PI/2));
const NP=10,PARC=new T.InstancedMesh(G1,CMAT_A,NP);PARC.castShadow=true;PARC.receiveShadow=true;PARC.frustumCulled=false;scene.add(PARC);const PSZ=[...Array(NP)].map(()=>[rr(.3,.5),rr(.18,.32),rr(.26,.4)]);for(let i=0;i<NP;i++)PARC.setColorAt(i,shade(.86,1.05));

/* ---------- the hero pallet's journey: forklift origin path (front axle), pallet 1.6 m ahead ---------- */
const MV=[{s:[0,.012],h:[0,.12]},
 {s:[.012,.085],rev:1,p:[[31,16],[28.6,16],[26.8,16.15],[25.7,16.8],[25.15,17.9],[25.1,19]]},
 {s:[.085,.30],p:[[25.1,19],[24.8,17],[23.6,15.4],[21,14.7],[17.5,14.5],[13.5,13.6],[10.6,11.2],[8.4,7.6],[5,6.2],[0,6],[-8,6],[-11.4,6.1],[-13.5,5.2],[-14.3,3.4],[-14.35,1],...arc(-13.45,-4.95,.9,PI,1.5*PI,8)]},
 {s:[.30,.36],h:[.12,3.5]},{s:[.36,.43],p:[[-13.45,-5.85],[-12.25,-5.85]]},{s:[.43,.47],h:[3.5,3.45]},
 {s:[.58,.60],h:[3.45,3.5]},{s:[.60,.65],rev:1,p:[[-12.25,-5.85],[-13.45,-5.85]]},{s:[.65,.69],h:[3.5,.12]},
 {s:[.69,.72],rev:1,p:arc(-13.45,-6.75,.9,PI/2,PI,8)},
 {s:[.72,.845],p:[[-14.35,-6.75],[-14.35,-1],[-14.35,2.6],[-13.4,4.9],[-11,6],[-4,6],[1.5,6],[4.6,5.2],[5.9,3],[6,0],[6,-10.7]]},
 {s:[.845,.856],h:[.12,0]},{s:[.856,.87],rev:1,drop:1,p:[[6,-10.7],[6,-9.1]]},{s:[.885,.898],drop:1,p:[[6,-9.1],[6,-10.7]]},{s:[.898,.906],h:[0,.12]},
 {s:[.906,.925],rev:1,p:[[6,-10.7],[6,-10.1],...arc(4.9,-9.6,1.1,0,PI/2,8)]},
 {s:[.925,.994],p:[[4.9,-8.5],[9,-8.5],[14,-8.4],[19,-7.9],[23,-6.6],[26.5,-6.08],[30,-6],[34.9,-6]]},
 {s:[.994,1],h:[.12,0]}];
{let st={x:31,z:16,th:0,h:0,d:0},dp=null;
 MV.forEach(m=>{m.a=Object.assign({},st);if(m.drop){if(!dp){const c=Math.cos(st.th),s=Math.sin(st.th);dp={x:st.x+c*LF,y:st.h,z:st.z-s*LF,th:st.th}}m.dp=dp}else dp=null;
  if(m.p){m.c=new T.CatmullRomCurve3(m.p.map(q=>new T.Vector3(q[0],0,q[1])),false,'centripetal');m.len=m.c.getLength();const tg=m.c.getTangentAt(1),e=m.p[m.p.length-1];st={x:e[0],z:e[1],th:Math.atan2(-tg.z,tg.x)+(m.rev?PI:0),h:st.h,d:st.d+(m.rev?-1:1)*m.len}}
  else st=Object.assign({},st,{h:m.h[1]});m.b=Object.assign({},st)})}
const ang=v=>Math.atan2(-v.z,v.x);
function heroState(s){let m=null;for(const q of MV){if(s<q.s[0])break;m=q}
 if(!m)return Object.assign({steer:0,carry:true},MV[0].a);
 if(s>=m.s[1])return Object.assign({steer:0,carry:!m.drop,dp:m.dp},m.b);
 const u=sm5((s-m.s[0])/(m.s[1]-m.s[0]));
 if(!m.p)return Object.assign({},m.a,{h:lerp(m.h[0],m.h[1],u),steer:0,carry:!m.drop,dp:m.dp});
 const P=m.c.getPointAt(u),u0=Math.max(0,u-.01),u1=Math.min(1,u+.01);let dth=ang(m.c.getTangentAt(u1))-ang(m.c.getTangentAt(u0));dth=(dth+3*PI)%(2*PI)-PI;
 return{x:P.x,z:P.z,th:ang(m.c.getTangentAt(u))+(m.rev?PI:0),h:m.a.h,d:m.a.d+(m.rev?-1:1)*m.len*u,steer:clamp(-Math.atan(1.35*dth/(m.len*(u1-u0)||1))*(m.rev?-1:1),-.9,.9),carry:!m.drop,dp:m.dp}}
function applyHero(st){HF.pose(st.x,st.z,st.th,st.d,st.steer);HF.lift(st.h);
 if(st.carry){HP.position.set(st.x+Math.cos(st.th)*LF,st.h,st.z-Math.sin(st.th)*LF);HP.rotation.y=st.th}else{HP.position.set(st.dp.x,st.dp.y,st.dp.z);HP.rotation.y=st.dp.th}}

/* ---------- camera ---------- */
const CK=[{s:0,p:[58,44,62],t:[4,0,0]},{s:.06,p:[17.5,5.8,23.2],t:[29,1.3,15.8]},{s:.13,f:[-4,6.5,9],t:[0,1,0]},{s:.22,f:[5,8,10],t:[0,1,0]},{s:.30,f:[4,9.5,11],t:[0,1.5,0]},
 {s:.42,p:[-14.7,5.3,.8],t:[-10.9,3.2,-6.2]},{s:.60,p:[-14.7,5.3,.8],t:[-10.9,3.2,-6.2]},{s:.68,f:[4,9,11],t:[0,1,0]},{s:.79,f:[6,8,9],t:[0,1,0]},
 {s:.85,p:[15,6.6,-2.2],t:[6,1,-13.2]},{s:.905,p:[15,6.6,-2.2],t:[6,1,-13.2]},{s:.95,f:[-3,5.5,8],t:[0,1,0]},{s:.975,p:[26.5,12,7],t:[32.5,.5,-5.5]},{s:1,p:[54.5,12.5,24],t:[43.5,1.8,-6],mp:[53,30,13],mt:[39,1.5,-6]}];
const cP=new T.Vector3(),cT=new T.Vector3(),gP=new T.Vector3(),gT=new T.Vector3(),kP=new T.Vector3(),kT=new T.Vector3();let camInit=false,sS=-1;
function key(k,o,t){if(k.f){o.copy(HP.position).add(_p.set(k.f[0],k.f[1],k.f[2]));t.copy(HP.position).add(_p.set(k.t[0],k.t[1],k.t[2]))}else{const m=k.mp&&innerWidth<=700;o.fromArray(m?k.mp:k.p);t.fromArray(m?k.mt:k.t)}}
function camTo(p,t,dt,snap){if(!camInit||snap){cP.copy(p);cT.copy(t);camInit=true}else{const k=1-Math.exp(-dt*3.2);cP.lerp(p,k);cT.lerp(t,k)}cam.position.copy(cP);cam.lookAt(cT);shadowAt(cT,cP.distanceTo(cT)*.8)}
function story(s,dt,snap){sS=(sS<0||snap)?s:sS+(s-sS)*(1-Math.exp(-dt*4.5));applyHero(heroState(sS));
 let i=0;while(i<CK.length-2&&sS>CK[i+1].s)i++;const a=CK[i],b=CK[i+1],u=sm(clamp((sS-a.s)/(b.s-a.s)));key(a,gP,gT);key(b,kP,kT);gP.lerp(kP,u);gT.lerp(kT,u);camTo(gP,gT,dt,snap)}
function tick(t,dt){TX.belt.offset.x-=1.4*dt;
 for(let i=0;i<NP;i++){const q=PSZ[i],x=-.6+((t*.7+i*2.34)%23.4);PARC.setMatrixAt(i,mtx(x,.875+q[1]/2,CZ+(i%3-1)*.06,0,(i%5)*.05,0,q[0],q[1],q[2]))}PARC.instanceMatrix.needsUpdate=true;
 PAT.forEach(P=>patrol(P,t));PICK.forEach((w,i)=>work(w,t,i*1.7))}
Object.assign(W3,{R,scene,cam,sun,tick,story,
 render(){R.render(scene,cam)},tagPos(){return HP.position.clone().add(_a.set(0,1.45,0))},sNow(){return sS},reset(){camInit=false;sS=-1}});
}

/* ---------- run loop: only on the home page, only while the scene is on screen ---------- */
let clock=0,last=0,lastR=0,lastU=-1,lastMove=0,snapNext=true,rendered=false,flip=0;const FT=[];
function guard(gap){FT.push(gap);if(FT.length<120)return;const a=mean(FT.slice(10));FT.length=0;
 if(a>Math.max(SC.base||16.7,16.7)*1.4&&SC.tier<SC.tiers.length-1){applyTier(SC.tier+1);SC.drops=(SC.drops||0)+1}}
function loop(now){requestAnimationFrame(loop);const gap=now-last;last=now;
 if(cur!=='home'||document.hidden){snapNext=true;rendered=false;return}
 const r=stage.getBoundingClientRect();if(r.bottom<=0||r.top>=innerHeight){snapNext=true;rendered=false;return}
 const[u,s]=storyS();if(u!==lastU){lastU=u;lastMove=now}
 stage.style.setProperty('--ov',String(Math.max(0,1-u/.1)));
 rail.forEach((li,i)=>li.classList.toggle('on',u>=[.1,.3,.5,.7][i]&&u<[.3,.5,.7,1.01][i]));
 if(SC.state!=='run'||!R)return;
 const calm=now-lastMove>2500&&!snapNext;
 if(calm&&(flip^=1)){rendered=false;return}
 if(rendered&&!calm)guard(gap);
 const dt=Math.min(.05,(now-lastR)/1000||0);lastR=now;if(!RM)clock+=dt;
 const snap=RM||snapNext||!!window.__snap;snapNext=false;
 W3.tick(clock,RM?0:dt);frameCam(u);W3.story(s,dt,snap);W3.render();rendered=true;
 const v=W3.tagPos();v.project(W3.cam);const w=stage.clientWidth,h=stage.clientHeight,x=(v.x+1)/2*w,y=(1-v.y)/2*h,sn=W3.sNow();
 if(v.z<1&&v.x>-.95&&v.x<.95&&v.y>-.9&&y>(MOB?92:80)&&sn>.02&&sn<.974){tag.style.opacity=1;tag.style.transform=`translate(${x.toFixed(1)}px,${y.toFixed(1)}px) translate(-50%,-100%)`}else tag.style.opacity=0}
function sceneHome(){snapNext=true;if(SC.state==='idle'){pShown=0;prog(0);splash(true);boot()}else if(SC.state==='still')still(SC.why)}
new ResizeObserver(()=>{if(SC.state==='still')still(SC.why);else size()}).observe(stage);
if(/^#lp-/.test(location.hash))splash(false);else document.documentElement.classList.add('loading');
setTimeout(()=>{if(SC.state==='boot'){console.warn('scene: timeout');still('timeout')}},40000);
requestAnimationFrame(loop);
