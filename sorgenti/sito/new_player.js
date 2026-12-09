/* ---------- pre-rendered scroll sequence (Cycles frames, scrubbed by scroll) ---------- */
const SEQ={d:{n:121,dir:'f/d/',w:1440,h:810,ox:.66,T:%%TAGS_D%%},m:{n:91,dir:'f/m/',w:720,h:1280,ox:.5,T:%%TAGS_M%%}};
const stage=$('#stage'),tag=$('#tag'),rail=[...document.querySelectorAll('#rail li')];
const cv=document.createElement('canvas');cv.className='seq';cv.setAttribute('aria-hidden','true');stage.prepend(cv);
const cx=cv.getContext('2d');
let SQ=null,IM=[],fS=-1,drawn=-2,dirty=true,cw=0,ch=0,dpr=1,last=performance.now();
function pad(i){return String(i).padStart(3,'0')}
function pickSeq(){const k=(innerWidth<=700||innerWidth/innerHeight<.75)?'m':'d';if(SQ&&SQ.k===k)return;
 SQ=Object.assign({k},SEQ[k]);IM=new Array(SQ.n).fill(null);fS=-1;dirty=true;
 const ord=[],seen=new Set(),add=i=>{if(i>=0&&i<SQ.n&&!seen.has(i)){seen.add(i);ord.push(i)}};
 add(0);for(const st of[24,12,6,3,2,1])for(let i=0;i<SQ.n;i+=st)add(i);add(SQ.n-1);
 const key=SQ.k;let q=0,act=0;
 const next=()=>{while(act<4&&q<ord.length){const i=ord[q++],im=new Image();act++;im.decoding='async';
  im.onload=()=>{act--;if(SQ.k!==key)return;(im.decode?im.decode():Promise.resolve()).catch(()=>{}).then(()=>{IM[i]=im;dirty=true});next()};
  im.onerror=()=>{act--;next()};im.src=SQ.dir+pad(i)+'.webp'}};
 next()}
function fit(){const r=stage.getBoundingClientRect();dpr=Math.min(2,devicePixelRatio||1);const w=Math.round(r.width*dpr),h=Math.round(r.height*dpr);if(w&&h&&(w!==cw||h!==ch)){cw=cv.width=w;ch=cv.height=h;dirty=true}}
function cover(){const s=Math.max(cw/SQ.w,ch/SQ.h),dw=SQ.w*s,dh=SQ.h*s;return{dx:(cw-dw)*SQ.ox,dy:(ch-dh)*.5,dw,dh}}
function near(f){let a=Math.floor(f),b=Math.ceil(f);while(a>=0&&!IM[a])a--;while(b<SQ.n&&!IM[b])b++;return[a,b<SQ.n?b:-1]}
function storyU(){const st=$('#story'),r=st.getBoundingClientRect(),tot=r.height-innerHeight;return Math.min(1,Math.max(0,-r.top/(tot||1)))}
function draw(f,u){const[a,b]=near(f),c=cover();if(a<0&&b<0){cx.clearRect(0,0,cw,ch);tag.style.opacity=0;return}
 const A=a<0?b:a,B=b<0?A:b,k=B===A?0:(f-A)/(B-A);
 cx.globalAlpha=1;cx.drawImage(IM[A],c.dx,c.dy,c.dw,c.dh);if(k>.004){cx.globalAlpha=k;cx.drawImage(IM[B],c.dx,c.dy,c.dw,c.dh);cx.globalAlpha=1}
 const ta=SQ.T[A],tb=SQ.T[B],L=(i)=>ta[i]+(tb[i]-ta[i])*k,x=(c.dx+L(0)*c.dw)/dpr,y=(c.dy+L(1)*c.dh)/dpr,W=cw/dpr;
 const ok=ta[2]>0&&tb[2]>0&&L(0)>.025&&L(0)<.975&&L(1)<.95&&y>(innerWidth<=700?92:80)&&x>24&&x<W-24&&u>.067&&u<.772;
 if(ok){tag.style.opacity=1;tag.style.transform=`translate(${x.toFixed(1)}px,${y.toFixed(1)}px) translate(-50%,-100%)`}else tag.style.opacity=0}
let lu=-1,lt=0;
function frame(now){requestAnimationFrame(frame);const dt=Math.min(.1,(now-last)/1000);last=now;
 if(cur!=='home'||document.hidden||!SQ)return;const r=stage.getBoundingClientRect();if(r.bottom<0||r.top>innerHeight)return;
 const u=storyU();if(u!==lu){lu=u;lt=now}let tgt=u*(SQ.n-1);if(now-lt>140)tgt=Math.round(tgt);fS=(fS<0||RM||window.__snap)?tgt:fS+(tgt-fS)*(1-Math.exp(-dt*7));if(Math.abs(tgt-fS)<.002)fS=tgt;
 stage.style.setProperty('--ov',String(Math.max(0,1-u/.1)));
 rail.forEach((li,i)=>li.classList.toggle('on',u>=[.1,.3,.5,.7][i]&&u<[.3,.5,.7,1.01][i]));
 if(dirty||Math.abs(fS-drawn)>.0015){dirty=false;drawn=fS;draw(fS,u)}}
addEventListener('resize',()=>{pickSeq();fit()});
new ResizeObserver(fit).observe(stage);
pickSeq();fit();requestAnimationFrame(frame);

