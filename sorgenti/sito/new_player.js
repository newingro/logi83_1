/* ---------- scene video: Cycles frames encoded as one video per layout, scrubbed by scroll ---------- */
function vidExt(){const v=document.createElement('video');return v.canPlayType('video/mp4; codecs="avc1.640028"')?'mp4':'webm'}
const EXT=vidExt();
const SEQ={d:{v:'v/d.'+EXT,j:'v/d.json',p:'f/d/000.webp',w:1440,h:810,ox:.66},m:{v:'v/m.'+EXT,j:'v/m.json',p:'f/m/000.webp',w:720,h:1280,ox:.5}};
const stage=$('#stage'),tag=$('#tag'),rail=[...document.querySelectorAll('#rail li')],LDV=$('#load'),LDB=$('#lbar'),LDP=$('#lpc');
const vid=document.createElement('video');vid.className='seq';vid.muted=true;vid.playsInline=true;vid.preload='auto';vid.disablePictureInPicture=true;
['muted','playsinline','aria-hidden'].forEach(a=>vid.setAttribute(a,a==='aria-hidden'?'true':''));stage.prepend(vid);
let SQ=null,M=null,ready=false,fS=-1,want=-1,shown=-1,last=performance.now(),lu=-1,lt=0,gen=0,url='';
const kind=()=>(innerWidth<=700||innerWidth/innerHeight<.75)?'m':'d';
function prog(p){if(LDV&&LDV.isConnected){LDB.style.width=(p*100).toFixed(1)+'%';LDP.textContent=Math.round(p*100)+'%'}}
function done(){if(LDV&&LDV.isConnected&&!LDV.classList.contains('out')){LDV.classList.add('out');document.documentElement.classList.remove('loading');setTimeout(()=>LDV.remove(),700)}}
async function bytes(src,g){const r=await fetch(src);if(!r.ok)throw new Error(r.status);const tot=+r.headers.get('content-length')||0;
 if(!r.body||!tot)return r.blob();const rd=r.body.getReader(),parts=[];let got=0;
 for(;;){const x=await rd.read();if(x.done)break;parts.push(x.value);got+=x.value.length;if(g===gen)prog(Math.min(.98,got/tot))}
 return new Blob(parts,{type:'video/'+EXT})}
async function load(){const k=kind();if(SQ&&SQ.k===k)return;const g=++gen;SQ=Object.assign({k},SEQ[k]);M=null;ready=false;shown=want=fS=-1;
 tag.style.opacity=0;vid.poster=SQ.p;vid.style.objectPosition=(SQ.ox*100)+'% 50%';
 try{const[mj,blob]=await Promise.all([fetch(SQ.j).then(r=>r.json()),bytes(SQ.v,g)]);if(g!==gen)return;
  if(url)URL.revokeObjectURL(url);url=URL.createObjectURL(blob);M=mj;
  await new Promise((res,rej)=>{vid.onloadeddata=res;vid.onerror=()=>rej(vid.error);vid.src=url;vid.load()});
  try{await vid.play();vid.pause()}catch(e){}
  if(g===gen)ready=true}catch(e){console.warn('scene video',e)}
 if(g===gen){prog(1);setTimeout(done,250)}}
function uToF(u){const U=M.u,n=U.length-1;if(u<=U[0])return 0;if(u>=U[n])return n;let lo=0,hi=n;while(hi-lo>1){const m=(lo+hi)>>1;if(U[m]<=u)lo=m;else hi=m}return lo+(u-U[lo])/((U[hi]-U[lo])||1)}
function nearReal(f){const R=M.r;let lo=0,hi=R.length-1;while(hi-lo>1){const m=(lo+hi)>>1;if(R[m]<=f)lo=m;else hi=m}return Math.abs(R[lo]-f)<=Math.abs(R[hi]-f)?R[lo]:R[hi]}
function storyU(){const st=$('#story'),r=st.getBoundingClientRect(),tot=r.height-innerHeight;return Math.min(1,Math.max(0,-r.top/(tot||1)))}
function placeTag(u){const t=M&&shown>=0?M.t[shown]:0;if(!t){tag.style.opacity=0;return}
 const W=stage.clientWidth,H=stage.clientHeight,s=Math.max(W/SQ.w,H/SQ.h),dw=SQ.w*s,dh=SQ.h*s,x=(W-dw)*SQ.ox+t[0]*dw,y=(H-dh)*.5+t[1]*dh;
 const ok=t[2]>0&&t[0]>.025&&t[0]<.975&&t[1]<.95&&y>(innerWidth<=700?92:80)&&x>24&&x<W-24&&u>.067&&u<.772;
 if(ok){tag.style.opacity=1;tag.style.transform=`translate(${x.toFixed(1)}px,${y.toFixed(1)}px) translate(-50%,-100%)`}else tag.style.opacity=0}
vid.addEventListener('seeked',()=>{shown=want;placeTag(lu)});
function frame(now){requestAnimationFrame(frame);const dt=Math.min(.1,(now-last)/1000);last=now;
 if(cur!=='home'||document.hidden)return;const r=stage.getBoundingClientRect();if(r.bottom<0||r.top>innerHeight)return;
 const u=storyU();if(u!==lu){lu=u;lt=now}
 stage.style.setProperty('--ov',String(Math.max(0,1-u/.1)));
 rail.forEach((li,i)=>li.classList.toggle('on',u>=[.1,.3,.5,.7][i]&&u<[.3,.5,.7,1.01][i]));
 if(!ready)return;
 let tgt=uToF(u);if(now-lt>180)tgt=nearReal(tgt);
 fS=(fS<0||RM||window.__snap)?tgt:fS+(tgt-fS)*(1-Math.exp(-dt*9));if(Math.abs(tgt-fS)<.3)fS=tgt;
 const i=Math.round(fS);
 if(i!==shown&&!vid.seeking){const tt=(i+.5)/M.fps;want=i;if(Math.abs(vid.currentTime-tt)<1e-3){shown=i;placeTag(u)}else vid.currentTime=tt}}
let rz=0;addEventListener('resize',()=>{clearTimeout(rz);rz=setTimeout(load,200)});
if(!/^#lp-/.test(location.hash)){document.documentElement.classList.add('loading');setTimeout(done,25000)}else done();
window.__scene=()=>({ext:EXT,n:M&&M.n,real:M&&M.r.length,isReal:!!(M&&M.r.includes(shown)),shown,ready,t:vid.currentTime});
load();requestAnimationFrame(frame);

