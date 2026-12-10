/* ---------- 3D scene: lighting computed offline with Cycles (sun, sky, bounces, soft shadows) and stored in
   lightmaps; the browser only shows it, in real time, behind a loading screen that also tests this device ---------- */
const stage=$('#stage'),tag=$('#tag'),rail=[...document.querySelectorAll('#rail li')],LDV=$('#load'),LDB=$('#lbar'),LDP=$('#lpc'),LDT=LDV&&LDV.querySelector('p');
const QS=new URLSearchParams(location.search),W3={},SC={state:'idle',tier:-1,tiers:[],runs:[],why:'',lm:0};let R=null,T=null,pShown=0;
const AS=%%ASSETS%%;
window.__scene=()=>Object.assign({},SC,R?{calls:R.info.render.calls,tris:R.info.render.triangles,dpr:R.getPixelRatio(),tex:R.info.memory.textures}:{});
const nextFrame=()=>new Promise(r=>requestAnimationFrame(r)),sleep=ms=>new Promise(r=>setTimeout(r,ms));
let pD=0,pRun=false;
function pTick(){const k=matchMedia('(prefers-reduced-motion: reduce)').matches?1:.16;pD+=(pShown-pD)*k;if(pShown-pD<.002)pD=pShown;
 LDB.style.transform='scaleX('+pD.toFixed(4)+')';LDP.textContent=Math.round(pD*100);if(pD<pShown)requestAnimationFrame(pTick);else pRun=false}
function prog(p,t){p=Math.max(pShown,Math.min(1,p));pShown=p;if(!LDV)return;if(!pRun&&pD<p){pRun=true;requestAnimationFrame(pTick)}
 if(p===0){pD=0;LDB.style.transform='scaleX(0)';LDP.textContent='0'}if(t&&LDT&&LDT.textContent!==t){LDT.classList.remove('in');void LDT.offsetWidth;LDT.textContent=t;LDT.classList.add('in')}}
function splash(on){if(!LDV)return;LDV.classList.toggle('out',!on);document.documentElement.classList.toggle('loading',on)}
const kind=()=>(innerWidth<=700||innerWidth/innerHeight<.75)?'m':'d';
function still(why){SC.state='still';SC.why=why;if(R){try{R.dispose();R.forceContextLoss()}catch(e){}R.domElement.remove();R=null}
 let im=stage.querySelector('img.still');if(!im){im=new Image();im.className='still';im.alt='';im.decoding='async';stage.prepend(im)}
 const k=kind();im.src='f/'+k+'/000.webp';im.style.objectPosition=k==='d'?'66% 50%':'50% 50%';tag.style.opacity=0;prog(1);setTimeout(()=>splash(false),250)}
function gpuInfo(){try{const c=document.createElement('canvas'),gl=c.getContext('webgl2',{failIfMajorPerformanceCaveat:!QS.has('gpu')});if(!gl)return null;
 const r={maxTex:gl.getParameter(gl.MAX_TEXTURE_SIZE)},x=gl.getExtension('WEBGL_lose_context');if(x)x.loseContext();return r}catch(e){return null}}

/* downloads with one progress bar for all of them (sizes known at build time) */
let GOT=0,TOT=1;const dlp=t=>prog(.04+.62*Math.min(1,GOT/TOT),t);
async function dl(url,t){const r=await fetch(url);if(!r.ok)throw Error(url+' '+r.status);
 if(!r.body||!r.body.getReader){const b=await r.blob();GOT+=b.size;dlp(t);return b}
 const rd=r.body.getReader(),parts=[];for(;;){const x=await rd.read();if(x.done)break;parts.push(x.value);GOT+=x.value.length;dlp(t)}return new Blob(parts)}
async function getThree(){if(window.THREE){GOT+=AS.three;return window.THREE}const b=await dl('js/three.min.js','Caricamento del motore 3D');
 const u=URL.createObjectURL(new Blob([b],{type:'text/javascript'}));await new Promise((res,rej)=>{const s=document.createElement('script');s.src=u;s.onload=res;s.onerror=rej;document.head.append(s)});URL.revokeObjectURL(u);return window.THREE}
async function getImg(url,t){const b=await dl(url,t),u=URL.createObjectURL(b),im=new Image();im.decoding='async';im.src=u;await im.decode();im._u=u;return im}
const GZ=typeof DecompressionStream!=='undefined';
async function getBin(){const b=await dl(GZ?'3d/scene.bgz':'3d/scene.bin','Caricamento del magazzino');
 return GZ?await new Response(b.stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer():await b.arrayBuffer()}

/* quality tiers: pixel ratio (sharpness on 4K and retina screens) and the hero's shadow map */
/* phones: at most 1.5x pixel ratio and a 1024 shadow map; the difference is hard to see on a small screen and it halves the pixels */
const PHONE=matchMedia('(pointer: coarse)').matches&&Math.min(screen.width,screen.height)<=900;
const IOS=/iP(hone|ad|od)/.test(navigator.userAgent)||(navigator.platform==='MacIntel'&&navigator.maxTouchPoints>1);
function mkTiers(){const top=Math.min(devicePixelRatio||1,PHONE?1.5:2),out=[];for(const d of[top,1.75,1.5,1.25,1,.8])if(d<=top+1e-3&&!out.some(t=>Math.abs(t.dpr-d)<.05))out.push({dpr:d,sh:d>=1.25&&!PHONE?2048:1024});return out}
function applyTier(i){SC.tier=i;const t=SC.tiers[i],sun=W3.sun;R.setPixelRatio(t.dpr);size();
 if(sun.shadow.mapSize.x!==t.sh){sun.shadow.mapSize.set(t.sh,t.sh);if(sun.shadow.map){sun.shadow.map.dispose();sun.shadow.map=null}}}
function size(){if(!R)return;const w=stage.clientWidth,h=stage.clientHeight;if(!w||!h)return;R.setSize(w,h,false);frameCam(lastU<0?0:lastU)}
function frameCam(u){const c=W3.cam,w=stage.clientWidth,h=stage.clientHeight;if(!c||!w||!h)return;
 if(w>700){c.aspect=w*1.32/h;c.fov=36;c.setViewOffset(w*1.32,h,0,0,w,h)}
 else{const k=Math.min(1,u/.15),cy=.68+(.34-.68)*k;c.aspect=w/(h*1.5);c.fov=66;c.setViewOffset(w,h*1.5,0,h*(.75-cy),w,h)}
 c.updateProjectionMatrix()}
const MAP_U=[0,.2,.4,.6,.8,1],MAP_S=[0,.06,.52,.875,.99,1];
function storyS(){const st=$('#story'),r=st.getBoundingClientRect(),tot=r.height-innerHeight;const u=Math.min(1,Math.max(0,-r.top/Math.max(1,tot)));
 let i=0;while(i<MAP_U.length-2&&u>MAP_U[i+1])i++;const k=(u-MAP_U[i])/(MAP_U[i+1]-MAP_U[i]);return[u,MAP_S[i]+(MAP_S[i+1]-MAP_S[i])*k]}

/* frame-time test: the real scene, camera sweeping the whole story, every frame a new view */
async function measure(n){const d=[];let t0=await nextFrame();for(let k=0;k<n;k++){const t=await nextFrame();d.push(t-t0);t0=t}return d}
const mean=a=>a.reduce((x,y)=>x+y,0)/(a.length||1),pct=(a,q)=>{const s=[...a].sort((x,y)=>x-y);return s[Math.min(s.length-1,Math.floor(q*s.length))]||0};
async function bench(i,base,p0,p1){applyTier(i);const N=44,d=[];let t0=await nextFrame();
 for(let k=0;k<N;k++){const s=k/(N-1);frameCam(.5);W3.story(s,.016,true);W3.render();const t=await nextFrame();d.push(t-t0);t0=t;prog(p0+(p1-p0)*k/N);
  if((k===6&&mean(d.slice(2))>base*6)||(k===14&&mean(d.slice(4))>base*3))break}
 const m=d.slice(4),r={dpr:SC.tiers[i].dpr,avg:+mean(m).toFixed(2),p90:+pct(m,.9).toFixed(2),n:m.length};r.ok=r.n>=30&&r.avg<=Math.max(base*1.15,18.5)&&r.p90<=Math.max(base*1.7,base+9,26);SC.runs.push(r);return r}

async function boot(){if(SC.state!=='idle')return;SC.state='boot';prog(.02,'Verifica della scheda grafica');
 const force=QS.get('q');
 if(force==='still')return still('forced');
 if(navigator.connection&&navigator.connection.saveData)return still('save-data');
 const gi=gpuInfo();if(!gi)return still('no-gpu');
 /* lightmap resolution: 4096 where the device can hold it comfortably, 2048 otherwise */
 const mem=navigator.deviceMemory||8,hi=QS.get('lm')?QS.get('lm')==='4096':(gi.maxTex>=4096&&mem>=4&&kind()==='d'&&Math.min(screen.width,screen.height)*(devicePixelRatio||1)>=1000);
 SC.lm=hi?4096:2048;const gs=hi?2048:1024;
 TOT=(window.THREE?0:AS.three)+(GZ?AS.bgz:AS.bin)+AS.lm.W[SC.lm]+AS.lm.E[SC.lm]+AS.lm.G[gs]+AS.texAll+AS.json;
 try{
  const jP=dl('3d/scene.json').then(b=>b.text()).then(JSON.parse);
  const tP=getThree();
  const bP=getBin();
  const lP=Promise.all([getImg('3d/lm/W_'+SC.lm+'.webp'),getImg('3d/lm/E_'+SC.lm+'.webp'),getImg('3d/lm/G_'+gs+'.webp')]);
  const J=await jP;const xP=Promise.all(Object.keys(J.tex).map(k=>getImg('3d/tex/'+k+'.webp').then(im=>[k,im])));
  T=await tP;
  const [buf,lms,txs]=await Promise.all([bP,lP,xP]);
  await Promise.race([document.fonts?document.fonts.ready:0,sleep(2500)]);
  prog(.68,'Preparazione della scena');
  /* Safari on iOS drops a WebGL frame it has already shown when its toolbars slide in or out; keeping the buffer avoids a blank scene */
  R=new T.WebGLRenderer({antialias:true,powerPreference:'high-performance',preserveDrawingBuffer:IOS,failIfMajorPerformanceCaveat:!QS.has('gpu')});
  R.domElement.setAttribute('aria-hidden','true');stage.prepend(R.domElement);
  R.domElement.addEventListener('webglcontextlost',e=>{e.preventDefault();if(SC.state!=='still')still('context-lost')});
  SC.tiers=mkTiers();R.setPixelRatio(SC.tiers[0].dpr);
  await build3D(T,R,J,buf,{W:lms[0],E:lms[1],G:lms[2]},Object.fromEntries(txs),async(p,t)=>{prog(p,t);await nextFrame()});
  [...lms,...txs.map(x=>x[1])].forEach(im=>URL.revokeObjectURL(im._u));
  size();
  prog(.8,'Compilazione degli shader');await nextFrame();R.compile(W3.scene,W3.cam);
  for(const s of[0,.13,.3,.42,.6,.79,.85,.95,1]){frameCam(.5);W3.story(s,0,true);W3.render();prog(.8+.06*s);await nextFrame()}
  prog(.86,'Test di fluidità su questo dispositivo');
  const base=Math.max(6.5,pct(await measure(12),.5));SC.base=+base.toFixed(2);
  let i=0,f=force!=null&&force!==''?Math.min(SC.tiers.length-1,Math.max(0,+force|0)):-1;
  if(f>=0){applyTier(f);await bench(f,base,.87,1)}
  else for(;;){const r=await bench(i,base,.87+.12*i/SC.tiers.length,.87+.12*(i+1)/SC.tiers.length);if(r.ok)break;
   if(i>=SC.tiers.length-1)return still('slow');
   const want=SC.tiers[i].dpr*SC.tiers[i].dpr*base/r.avg;let j=i+1;while(j<SC.tiers.length-1&&SC.tiers[j].dpr*SC.tiers[j].dpr>want*1.1)j++;i=j}
  SC.state='run';snapNext=true;const px=Math.round(stage.clientWidth*R.getPixelRatio());SC.px=px;
  prog(1,'Pronto · '+(px>=3600?'Ultra HD':px>=2400?'QHD':px>=1800?'Full HD':'HD')+' in tempo reale');setTimeout(()=>splash(false),700)}
 catch(e){console.warn('scene',e);still('error')}}

%%MESHOPT%%

async function build3D(T,R,J,BUF,LMI,TXI,step){
T.ColorManagement.legacyMode=false;
/* the same view transform as the Cycles renders: Khronos PBR Neutral, exposure -1.85 */
T.ShaderChunk.tonemapping_pars_fragment=T.ShaderChunk.tonemapping_pars_fragment.replace('vec3 CustomToneMapping( vec3 color ) { return color; }',
 'vec3 CustomToneMapping( vec3 color ) { color *= toneMappingExposure; float x = min( color.r, min( color.g, color.b ) ); float o = x < 0.08 ? x - 6.25 * x * x : 0.04; color -= o;'+
 ' float pk = max( color.r, max( color.g, color.b ) ); if ( pk < 0.76 ) return color; float d = 0.24; float np = 1.0 - d * d / ( pk + d - 0.76 ); color *= np / pk;'+
 ' float g = 1.0 - 1.0 / ( 0.15 * ( pk - np ) + 1.0 ); return mix( color, vec3( np ), g ); }');
R.outputEncoding=T.sRGBEncoding;R.toneMapping=T.CustomToneMapping;R.toneMappingExposure=Math.pow(2,-1.85);R.physicallyCorrectLights=true;
R.shadowMap.enabled=true;R.shadowMap.type=T.PCFSoftShadowMap;R.shadowMap.autoUpdate=true;
const scene=new T.Scene();scene.background=new T.Color().setRGB(.93,.94,.87);scene.fog=new T.Fog(scene.background.clone(),190,430);
const cam=new T.PerspectiveCamera(36,1,.25,700);
const PI=Math.PI,clamp=(v,a=0,b=1)=>Math.min(b,Math.max(a,v)),lerp=(a,b,u)=>a+(b-a)*u,sm=u=>u*u*(3-2*u),sm5=u=>u*u*u*(u*(u*6-15)+10);
const AN=Math.min(8,R.capabilities.getMaxAnisotropy()),_p=new T.Vector3(),_a=new T.Vector3();
await MeshoptDecoder.ready;await step(.7,'Preparazione della scena');

/* ---------- textures ---------- */
const TX={};for(const k in TXI){const t=new T.Texture(TXI[k]);t.encoding=T.sRGBEncoding;t.wrapS=t.wrapT=T.RepeatWrapping;t.anisotropy=AN;t.needsUpdate=true;TX[k]=t}
const LM={};for(const k in LMI){const t=new T.Texture(LMI[k]);t.encoding=T.sRGBEncoding;t.generateMipmaps=false;t.minFilter=T.LinearFilter;t.magFilter=T.LinearFilter;t.wrapS=t.wrapT=T.ClampToEdgeWrapping;t.needsUpdate=true;LM[k]=t;R.initTexture(t)}
/* RGBE light probe (rows bottom-up) -> half-float equirect -> prefiltered environment for the moving forklift */
const ENV=!J.env?null:(()=>{const w=J.env.w,h=J.env.h,d=new Uint8Array(BUF,J.env.data[0],J.env.data[1]),o=new Uint16Array(w*h*4);for(let i=0;i<w*h;i++){const e=d[i*4+3];const f=e?Math.pow(2,e-136):0;
  o[i*4]=T.DataUtils.toHalfFloat((d[i*4]+.5)*f);o[i*4+1]=T.DataUtils.toHalfFloat((d[i*4+1]+.5)*f);o[i*4+2]=T.DataUtils.toHalfFloat((d[i*4+2]+.5)*f);o[i*4+3]=15360}
 const t=new T.DataTexture(o,w,h,T.RGBAFormat,T.HalfFloatType);t.mapping=T.EquirectangularReflectionMapping;t.magFilter=t.minFilter=T.LinearFilter;t.needsUpdate=true;
 const pm=new T.PMREMGenerator(R),r=pm.fromEquirectangular(t).texture;pm.dispose();t.dispose();return r})();
await step(.72,'Preparazione della scena');

/* ---------- geometry (meshopt-compressed, quantized) ---------- */
const dec=(ref,n)=>{const o=new Uint8Array(n*ref[2]);MeshoptDecoder.decodeVertexBuffer(o,n,ref[2],new Uint8Array(BUF,ref[0],ref[1]));return o};
const decI=(ref,n)=>{const o=new Uint32Array(n);MeshoptDecoder.decodeIndexBuffer(new Uint8Array(o.buffer),n,4,new Uint8Array(BUF,ref[0],ref[1]));return o};
function geo(g,real){const G=new T.BufferGeometry(),n=g.nv,q=new Uint16Array(dec(g.pos,n).buffer);
 if(real){const P=new Float32Array(n*3);for(let i=0;i<n;i++)for(let a=0;a<3;a++)P[i*3+a]=g.bmin[a]+q[i*4+a]/65535*g.bsize[a];G.setAttribute('position',new T.BufferAttribute(P,3))}
 else G.setAttribute('position',new T.InterleavedBufferAttribute(new T.InterleavedBuffer(q,4),3,0,true));
 if(g.lm)G.setAttribute('uv2',new T.BufferAttribute(new Uint16Array(dec(g.lm,n).buffer),2,true));
 if(g.uv0)G.setAttribute('uv',new T.BufferAttribute(new Uint16Array(dec(g.uv0,n).buffer),2,true));
 if(g.col)G.setAttribute('color',new T.InterleavedBufferAttribute(new T.InterleavedBuffer(dec(g.col,n),4),3,0,true));
 if(g.n)G.setAttribute('normal',new T.InterleavedBufferAttribute(new T.InterleavedBuffer(new Int8Array(dec(g.n,n).buffer),4),3,0,true));
 const I=decI(g.idx,g.ni);G.setIndex(new T.BufferAttribute(n<65536?new Uint16Array(I):I,1));
 if(real)G.computeBoundingSphere();else{G.boundingBox=new T.Box3(new T.Vector3(),new T.Vector3(1,1,1));G.boundingSphere=new T.Sphere(new T.Vector3(.5,.5,.5),.8661)}
 return G}
/* vertex colours are stored as sRGB bytes (precision in the darks): decode in the shader */
const srgbVC=m=>{m.onBeforeCompile=s=>{s.vertexShader=s.vertexShader.replace('#include <color_vertex>','#include <color_vertex>\n#ifdef USE_COLOR\n vColor.rgb = pow( vColor.rgb, vec3( 2.2 ) );\n#endif')};m.customProgramCacheKey=()=>'srgbvc';return m};
/* a texture whose transform maps the group's quantized range back to the source UVs (and Blender's Mapping node) */
function tmap(src,umin,usize,S,L){const t=src.clone();t.repeat.set(usize[0]*S[0],usize[1]*S[1]);t.offset.set(umin[0]*S[0]+L[0],umin[1]*S[1]+L[1]);t.needsUpdate=true;return t}
const K=J.lmK,root=new T.Group();scene.add(root);let nTri=0;
for(const g of J.groups){const G=geo(g,false);let m;
 if(g.kind==='emit'){const e=g.emit;m=new T.MeshBasicMaterial({color:e.c?new T.Color().setRGB(e.c[0],e.c[1],e.c[2]):new T.Color().setScalar(e.s)});if(e.map)m.map=tmap(TX[e.map],g.umin,g.usize,[1,1],[0,0])}
 else{const lmT=LM[g.atlas].clone();lmT.repeat.set(g.lsize[0],g.lsize[1]);lmT.offset.set(g.lmin[0],g.lmin[1]);lmT.needsUpdate=true;
  m=srgbVC(new T.MeshBasicMaterial({vertexColors:true,lightMap:lmT,lightMapIntensity:PI*K[g.atlas]}));
  if(g.kind==='tex'){m.map=tmap(TX[g.map.tex],g.umin,g.usize,g.map.S,g.map.L);if(g.alphaTest){m.alphaTest=.5;m.side=T.DoubleSide}}}
 /* flat floors and yards sit a few mm under paint, plates and pallets: push them back in depth so they never z-fight from afar */
 if(g.kind!=='emit'&&g.bsize[1]<1e-3){m.polygonOffset=true;m.polygonOffsetFactor=1.5;m.polygonOffsetUnits=4}
 const me=new T.Mesh(G,m);me.position.fromArray(g.bmin);me.scale.set(Math.max(g.bsize[0],1e-4),Math.max(g.bsize[1],1e-4),Math.max(g.bsize[2],1e-4));
 me.matrixAutoUpdate=false;me.updateMatrix();root.add(me);nTri+=g.ni/3}
SC.tris0=nTri;await step(.76,'Preparazione della scena');

/* ---------- the hero forklift: the same model, lit by the sun, the light probe and its own shadow ---------- */
const sunDir=new T.Vector3().fromArray(J.sun.dir).normalize();
const sun=new T.DirectionalLight(new T.Color().setRGB(1,.863,.693),36.5);sun.castShadow=true;sun.shadow.mapSize.set(2048,2048);
const SCAM=sun.shadow.camera;SCAM.left=-5.5;SCAM.right=5.5;SCAM.top=5.5;SCAM.bottom=-5.5;SCAM.near=1;SCAM.far=60;sun.shadow.bias=-.0004;sun.shadow.normalBias=.02;
scene.add(sun,sun.target);
const HF=new T.Group(),HP=new T.Group();scene.add(HF,HP);const NODE={};
function node(k){if(NODE[k])return NODE[k];const r=J.hero.rig[k],b=new T.Group(),a=new T.Group();b.matrix.fromArray(r.m);b.matrixAutoUpdate=false;b.add(a);
 (r.parent?node(r.parent).a:(k==='pal'?HP:HF)).add(b);return NODE[k]={b,a,r}}
const HMAT={};
for(const g of J.hero.groups){const G=geo(g,true),M=g.mat,key=g.name+(g.col?'+vc':'');let m=HMAT[key];
 if(!m){m=new T.MeshStandardMaterial({color:new T.Color().setRGB(M.color[0],M.color[1],M.color[2]),roughness:M.rough,metalness:M.metal,envMap:ENV,vertexColors:!!g.col});
  if(g.col)srgbVC(m);
  if(M.map){m.map=tmap(TX[M.map.tex],g.umin,g.usize,M.map.S,M.map.L)}
  if(M.emit){if(M.emit.c){m.emissive.setRGB(M.emit.c[0],M.emit.c[1],M.emit.c[2])}else{m.emissive.setScalar(1);m.emissiveIntensity=M.emit.s;m.emissiveMap=TX[M.emit.map]}}
  if(M.alphaTest)m.alphaTest=.5;if(!M.map)HMAT[key]=m}
 const me=new T.Mesh(G,m);me.castShadow=true;me.receiveShadow=true;node(g.node).a.add(me)}
for(const k in J.hero.rig)node(k);
/* its shadow on the baked floor, a soft contact shadow and the blue safety spot ahead */
const blob=(w,h,a)=>{const c=document.createElement('canvas');c.width=c.height=128;const x=c.getContext('2d'),gr=x.createRadialGradient(64,64,4,64,64,62);gr.addColorStop(0,'rgba(0,0,0,'+a+')');gr.addColorStop(.55,'rgba(0,0,0,'+a*.55+')');gr.addColorStop(1,'rgba(0,0,0,0)');x.fillStyle=gr;x.fillRect(0,0,128,128);
 const t=new T.CanvasTexture(c);const m=new T.Mesh(new T.PlaneGeometry(w,h).rotateX(-PI/2),new T.MeshBasicMaterial({map:t,transparent:true,depthWrite:false,toneMapped:false,color:0x000000}));m.renderOrder=1;return m};
const aoF=blob(3.6,1.9,.62);aoF.position.set(-.45,.006,0);HF.add(aoF);const aoP=blob(1.9,1.4,.5);aoP.position.set(0,.007,0);HP.add(aoP);
const shPlane=new T.Mesh(new T.PlaneGeometry(16,16).rotateX(-PI/2),new T.ShadowMaterial({opacity:.72,depthWrite:false}));shPlane.receiveShadow=true;shPlane.renderOrder=2;scene.add(shPlane);
const spot=(()=>{const c=document.createElement('canvas');c.width=c.height=128;const x=c.getContext('2d'),gr=x.createRadialGradient(64,64,0,64,64,64);gr.addColorStop(0,'rgba(30,125,255,.42)');gr.addColorStop(.4,'rgba(30,125,255,.2)');gr.addColorStop(1,'rgba(30,125,255,0)');x.fillStyle=gr;x.fillRect(0,0,128,128);
 const m=new T.Mesh(new T.PlaneGeometry(1.1,1.1).rotateX(-PI/2),new T.MeshBasicMaterial({map:new T.CanvasTexture(c),transparent:true,depthWrite:false,toneMapped:false}));m.position.set(4.2,.012,0);m.renderOrder=3;return m})();HF.add(spot);
/* direct sun on the forklift: blocked by racks, walls and trucks (precomputed along the path) */
const SV=J.sunvis,SVD=new Uint8Array(BUF,SV.data[0],SV.data[1]);
function sunAt(x,z){const fx=clamp((x-SV.x0)/SV.step,0,SV.nx-1.001),fz=clamp((z-SV.z0)/SV.step,0,SV.nz-1.001),i=Math.floor(fx),j=Math.floor(fz),u=fx-i,v=fz-j,g=(a,b)=>SVD[b*SV.nx+a]/255;
 return lerp(lerp(g(i,j),g(i+1,j),u),lerp(g(i,j+1),g(i+1,j+1),u),v)}
const W=J.hero.rig;let sunV=1;
function pose(st){HF.position.set(st.x,0,st.z);HF.rotation.y=st.th;NODE.car.a.position.y=st.h;NODE.inner.a.position.y=Math.max(0,st.h-.95);
 /* three-stage mast: the middle stage travels half as far as the inner one; the chains run from the carriage over the inner pulleys */
 if(NODE.mid)NODE.mid.a.position.y=Math.max(0,st.h-.95)/2;if(NODE.chn){NODE.chn.a.position.y=st.h+.55;NODE.chn.a.scale.y=1.75-Math.min(st.h,.95)}
 for(const k in NODE){const n=NODE[k];if(!k.startsWith('tire'))continue;const r=n.r,pv=NODE['piv'+k.slice(4)];if(r.steer)pv.a.rotation.y=st.steer;n.a.rotation.set(0,r.side<0?PI:0,-(st.d/r.r*r.side),'YZX')}}
await step(.78,'Preparazione della scena');

/* ---------- the hero pallet's journey: forklift origin path (front axle), pallet 1.6 m ahead ---------- */
const LF=1.6;
const arc=(cx,cz,r,a0,a1,n)=>{const o=[];for(let i=0;i<=n;i++){const a=lerp(a0,a1,i/n);o.push([cx+r*Math.cos(a),cz+r*Math.sin(a)])}return o};
%%MV%%
function applyHero(st){pose(st);
 if(st.carry){HP.position.set(st.x+Math.cos(st.th)*LF,st.h,st.z-Math.sin(st.th)*LF);HP.rotation.y=st.th}else{HP.position.set(st.dp.x,st.dp.y,st.dp.z);HP.rotation.y=st.dp.th}
 aoP.visible=HP.position.y<.3;
 const v=sunAt(st.x-.3*Math.cos(st.th),st.z+.3*Math.sin(st.th));sunV=v;sun.intensity=36.5*(.04+.96*v);shPlane.material.opacity=.72*v;shPlane.position.set(st.x,.003,st.z);
 sun.target.position.set(st.x,1,st.z);sun.position.copy(sun.target.position).addScaledVector(sunDir,30)}

/* ---------- camera ---------- */
%%CK%%
Object.assign(W3,{R,scene,cam,sun,story,
 render(){R.render(scene,cam)},tagPos(){return HP.position.clone().add(_a.set(0,1.45,0))},sNow(){return sS},reset(){camInit=false;sS=-1}});
}

/* ---------- run loop: only on the home page, only while the scene is on screen ---------- */
let last=0,lastR=0,lastU=-1,lastMove=0,snapNext=true,rendered=false,flip=0;const FT=[];
function guard(gap){FT.push(gap);if(FT.length<120)return;const a=mean(FT.slice(10));FT.length=0;
 if(a>Math.max(SC.base||16.7,16.7)*1.4&&SC.tier<SC.tiers.length-1){applyTier(SC.tier+1);SC.drops=(SC.drops||0)+1}}
function loop(now){requestAnimationFrame(loop);const gap=now-last;last=now;
 if(cur!=='home'||document.hidden){snapNext=true;rendered=false;return}
 const r=stage.getBoundingClientRect();if(r.bottom<=0||r.top>=innerHeight){snapNext=true;rendered=false;return}
 const[u,s]=storyS();if(u!==lastU){lastU=u;lastMove=now}
 stage.style.setProperty('--ov',String(Math.max(0,1-u/.1)));
 rail.forEach((li,i)=>li.classList.toggle('on',u>=[.1,.3,.5,.7][i]&&u<[.3,.5,.7,1.01][i]));
 if(SC.state!=='run'||!R)return;
 /* nothing moves on its own: once the camera has settled, stop drawing */
 const settled=now-lastMove>1800&&!snapNext&&W3.settled();
 if(settled&&rendered)return;
 if(rendered&&now-lastMove<300)guard(gap);
 const dt=Math.min(.05,(now-lastR)/1000||0);lastR=now;
 const snap=RM||snapNext||!!window.__snap;snapNext=false;
 frameCam(u);W3.story(s,dt,snap);W3.render();rendered=true;
 const v=W3.tagPos();v.project(W3.cam);const w=stage.clientWidth,h=stage.clientHeight,x=(v.x+1)/2*w,y=(1-v.y)/2*h,sn=W3.sNow();
 if(v.z<1&&v.x>-.95&&v.x<.95&&v.y>-.9&&y>(MOB?92:80)&&sn>.02&&sn<.974){tag.style.opacity=1;tag.style.transform=`translate(${x.toFixed(1)}px,${y.toFixed(1)}px) translate(-50%,-100%)`}else tag.style.opacity=0}
function sceneHome(){snapNext=true;rendered=false;if(SC.state==='idle'){pShown=0;prog(0);splash(true);boot()}else if(SC.state==='still')still(SC.why)}
new ResizeObserver(()=>{rendered=false;if(SC.state==='still')still(SC.why);else size()}).observe(stage);
/* the browser's own toolbars change the viewport without resizing the stage: draw again anyway */
const redraw=()=>{rendered=false};addEventListener('resize',redraw);if(window.visualViewport){visualViewport.addEventListener('resize',redraw);visualViewport.addEventListener('scroll',redraw)}
if(/^#lp-/.test(location.hash))splash(false);else document.documentElement.classList.add('loading');
setTimeout(()=>{if(SC.state==='boot'){console.warn('scene: timeout');still('timeout')}},90000);
requestAnimationFrame(loop);
