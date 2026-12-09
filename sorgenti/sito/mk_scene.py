"""Build new_scene.js: the real-time three.js warehouse of the original prototype, lightened,
plus a loader that prepares the scene behind the splash and benchmarks the device."""
SP = '/tmp/claude-0/s/824075182483/scratchpad/'
lines = open(SP + 'src.before-prerender.html', encoding='utf-8').read().split('\n')
i0 = lines.index('function build3D(){')
i1 = next(i for i in range(i0, len(lines)) if lines[i].startswith(' render(){R.render(scene,cam)}'))
body = '\n'.join(lines[i0 + 1:i1 + 1])

def rep(old, new, count=1):
    global body
    n = body.count(old)
    assert n == count, (n, old[:100])
    body = body.replace(old, new)

# ---- renderer: pixel ratio and shadow map size come from the quality tier ----
rep("R.setPixelRatio(Math.min(devicePixelRatio||1,MOB?1.5:2));\n", "")
rep("{const n=MOB?1024:2048;sun.shadow.mapSize.set(n,n)}", "sun.shadow.mapSize.set(2048,2048);")
# ---- textures: no floor decals, no stretch film ----
rep("/* ---------- procedural textures ---------- */", "await step(.46,'Disegno dei materiali');\n/* ---------- procedural textures ---------- */")
i = body.index("TX.film=ctex("); j = body.index("\n", i); body = body[:i] + body[j + 1:]
i = body.index("TX.dec=ctex("); j = body.index("{font:1,clamp:1});", i); body = body[:i] + body[j + len("{font:1,clamp:1});") + 1:]
rep(""" film:new T.MeshPhysicalMaterial({color:'#eef6fb',map:TX.film,transparent:true,roughness:.12,clearcoat:1,clearcoatRoughness:.08,envMapIntensity:1.8,depthWrite:false,side:T.DoubleSide}),
 filmB:new T.MeshPhysicalMaterial({color:'#2f8fe0',transparent:true,opacity:.62,roughness:.14,clearcoat:1,clearcoatRoughness:.08,envMapIntensity:1.6,depthWrite:false}),""",
    """ filmB:MS('#2f8fe0',{transparent:true,opacity:.6,roughness:.16,metalness:.1,envMapIntensity:1.5,depthWrite:false}),""")
rep(""" decal:MS('#ffffff',Object.assign({map:TX.dec,transparent:true,roughness:.6,depthWrite:false},PO)),\n""", "")
rep("const NOCAST=new Set(['film','filmB','ao','decal',", "const NOCAST=new Set(['filmB','ao',")
# ---- instanced pallets: 4 pieces of wood instead of 17, no film, no beam labels ----
rep("insDef('film',G1,MAT.film,false);", "")
rep("insDef('label',G1,MAT.label,false);", "")
rep(""" for(const q of[-.34,-.17,0,.17,.34])P(0,.133,q,1.2,.022,.11,'wood',wc);for(const q of[-.525,0,.525])P(q,.111,0,.145,.022,.8,'wood',wc);
 for(const a of[-.525,0,.525])for(const b of[-.33,0,.33])P(a,.061,b,.145,.078,.1,'wood',wc);for(const q of[-.33,0,.33])P(0,.011,q,1.2,.022,.1,'wood',wc);""",
    """ P(0,.133,0,1.2,.022,.8,'wood',wc);for(const a of[-.525,0,.525])P(a,.061,0,.145,.122,.8,'wood',wc);""")
rep(""" if(o.film)P(0,.144+ch*lay/2,0,1.22,ch*lay+.02,.82,'film');\n""", "")
# ---- building: fewer floor graphics ----
rep("/* ---------- building ---------- */", "await step(.52,'Costruzione del magazzino');\n/* ---------- building ---------- */")
rep("const decal=(x,z,w,d,c0,c1,ry=0)=>S.add('decal',planeUV(c0/8,c1/8).rotateX(-PI/2),mtx(x,.006,z,0,ry,0,w,1,d));\n", "")
rep("for(let x=-26;x<10;x+=7)decal(x,21.3,.8,.8,3.5,3.5+.75,PI/2);\n", "")
rep("[[-26.3,0],[-19.8,1],[-13.3,2]].forEach(([x,i])=>{decal(x,1.75,1.1,1.1,i,i+1);paint('paintW',x,1.05,4,.16)});", "[-26.3,-19.8,-13.3].forEach(x=>paint('paintW',x,1.05,4,.16));")
rep("decal(14,4.4,.8,1.6,4,5,PI/2);decal(14,7.6,.8,1.6,4,5,-PI/2);decal(-4.2,2.0,1.6,.8,5,7);\n", "")
rep("for(let k=0;k<9;k++)paint('paintW',-6,3.0+k*.9,2.2,.45);\n", "")
# ---- racking: lighter loads ----
rep("/* ---------- racking ---------- */", "await step(.58,'Scaffalature e pallet');\n/* ---------- racking ---------- */")
rep(";for(const o of[-.9,0,.9])put('label',mtx(xc+face*.538,yt-.06,zc+o,0,0,0,.006,.06,.14))}", "}")
rep("if(rnd()<.13)continue;load(xc,yt,zc+o,0,{lay:l?2+Math.floor(rnd()*3):2+Math.floor(rnd()*4),ch:rr(.24,.3),film:rnd()<.28,partial:1,ao:!l})",
    "if(rnd()<.2)continue;load(xc,yt,zc+o,0,{lay:2+Math.floor(rnd()*2),ch:rr(.25,.3),partial:1,ao:!l})")
rep("const n=1+Math.floor(rnd()*3);let y=0;for(let k=0;k<n;k++)y+=load(-25.4+i*1.45,y,13.2+j*2.05,PI/2,{lay:3,ch:.3,ao:!k,film:rnd()<.3})",
    "const n=1+Math.floor(rnd()*2);let y=0;for(let k=0;k<n;k++)y+=load(-25.4+i*1.45,y,13.2+j*2.05,PI/2,{lay:3,ch:.3,ao:!k})")
rep("load(p[0],0,p[1],0,{film:1,lay:4,ch:.29,ao:1})", "load(p[0],0,p[1],0,{lay:3,ch:.29,ao:1})")
rep("load(43.8-i*1.22,0,z+o,0,{film:z<0,lay:z<0?4:3,ch:.28})", "load(43.8-i*1.22,0,z+o,0,{lay:3,ch:.28})")
# small-parts shelving and chargers: removed
i = body.index("/* small parts shelving, chargers */"); j = body.index("/* picking: belt conveyor, packing benches */")
body = body[:i] + body[j:]
rep("/* ---------- trucks (static) ---------- */", "await step(.64,'Mezzi e baie di carico');\n/* ---------- trucks (static) ---------- */")
rep("/* ---------- forklift ---------- */", "await step(.68,'Carrellisti e operatori');\n/* ---------- forklift ---------- */")
# ---- life in the scene: calmer, fewer actors ----
rep("""const PAT=[{f:mkFork({sk:'sk2',ht:'hatY',pallet:{lay:3}}),a:[-26.3,2.2],b:[-26.3,-13.6],th:PI/2,T:26,o:3,lift:3.5},
 {f:mkFork({sk:'sk3',ht:'hatW',pallet:{lay:3,film:'film'}}),a:[-19.8,2.2],b:[-19.8,-9.4],th:PI/2,T:22,o:14,lift:1.8},
 {f:mkFork({sk:'sk1',ht:'hatB',pallet:{lay:4,film:'film',ch:.27}}),a:[10,-3.2],b:[19.5,-3.2],th:0,T:16,o:5}];""",
    """const PAT=[{f:mkFork({sk:'sk2',ht:'hatY',pallet:{lay:3}}),a:[-26.3,2.2],b:[-26.3,-13.6],th:PI/2,T:38,o:3,lift:3.5},
 {f:mkFork({sk:'sk3',ht:'hatW',pallet:{lay:3}}),a:[-19.8,2.2],b:[-19.8,-9.4],th:PI/2,T:32,o:14,lift:1.8}];""")
rep("""const IDLE=[mkWorker('sk3','hatY',28.4,13.1,PI*.82,1),mkWorker('sk1','hatW',28.3,-12.2,PI*.85)];
const WALK=[{w:mkWorker('sk2','hatW',0,0,0),a:[-27,21.3],b:[8,21.3],v:1.25,o:0},{w:mkWorker('sk1','hatY',0,0,0),a:[-24,10.95],b:[-8,10.95],v:1.1,o:9}];
WALK.forEach(W=>W.len=Math.hypot(W.b[0]-W.a[0],W.b[1]-W.a[1]));
""", "")
rep("const PARC=new T.InstancedMesh(G1,CMAT_A,16);", "const NP=10,PARC=new T.InstancedMesh(G1,CMAT_A,NP);")
rep("const PSZ=[...Array(16)].map(()=>[rr(.3,.5),rr(.18,.32),rr(.26,.4)]);for(let i=0;i<16;i++)PARC.setColorAt(i,shade(.86,1.05));",
    "const PSZ=[...Array(NP)].map(()=>[rr(.3,.5),rr(.18,.32),rr(.26,.4)]);for(let i=0;i<NP;i++)PARC.setColorAt(i,shade(.86,1.05));")
i = body.index("const WR=new T.Group();"); j = body.index("/* ---------- the hero pallet's journey")
body = body[:i] + "\n" + body[j:]
rep("function work(w,t,k){const a=.5-.5*Math.cos(t*1.3+k);", "function work(w,t,k){const a=.5-.5*Math.cos(t*.9+k);")
rep("w.body.rotation.y=Math.sin(t*.6+k)*.12;", "w.body.rotation.y=Math.sin(t*.45+k)*.1;")
rep("""function tick(t,dt){TX.belt.offset.x-=2.2*dt;
 for(let i=0;i<16;i++){const q=PSZ[i],x=-.6+((t*1.1+i*1.46)%23.4);""", """function tick(t,dt){TX.belt.offset.x-=1.4*dt;
 for(let i=0;i<NP;i++){const q=PSZ[i],x=-.6+((t*.7+i*2.34)%23.4);""")
rep("""PICK.forEach((w,i)=>work(w,t,i*1.7));IDLE.forEach((w,i)=>work(w,t*.6,i*2));""", "PICK.forEach((w,i)=>work(w,t,i*1.7))}")
i = body.index("\n WALK.forEach(W=>"); j = body.index("Object.assign(W3,{R,scene,cam,tick,story,")
body = body[:i] + "\n" + body[j:]
# ---- camera: calmer smoothing ----
rep("const k=1-Math.exp(-dt*4);cP.lerp(p,k);cT.lerp(t,k)", "const k=1-Math.exp(-dt*3.2);cP.lerp(p,k);cT.lerp(t,k)")
rep("sS=(sS<0||snap)?s:sS+(s-sS)*(1-Math.exp(-dt*6));", "sS=(sS<0||snap)?s:sS+(s-sS)*(1-Math.exp(-dt*4.5));")
# landing-page presets are gone (the landing pages show stills)
i = body.index("const PRE={wide:"); j = body.index("function tick(t,dt)")
body = body[:i] + body[j:]
rep("""Object.assign(W3,{R,scene,cam,tick,story,
 lp(p,t,dt,snap){applyHero(heroState(.5));(PRE[p]||PRE.wide)(t);camTo(gP,gT,dt,snap)},
 render(){R.render(scene,cam)}""", """Object.assign(W3,{R,scene,cam,sun,tick,story,
 render(){R.render(scene,cam)}""")
for bad in ('film:rnd', 'film:1', 'film:z', "'film'", 'decal(', 'IDLE', 'WALK', 'WRT', 'PRE[', 'TX.dec', 'TX.film'):
    assert bad not in body, bad

head = r"""/* ---------- 3D scene: real-time three.js, prepared and tested on this device behind the loading screen ---------- */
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

"""

runtime = r"""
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
"""

out = head + "async function build3D(T,R,step){\n" + body + "\n}\n" + runtime
open(SP + 'new_scene.js', 'w', encoding='utf-8').write(out)
print('new_scene.js', len(out))
