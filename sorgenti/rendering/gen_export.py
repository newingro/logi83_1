import re
_h=open('/home/user/logi83-prototipo/src.html').read();S=_h[_h.index('/* ---------- 3D scene ---------- */'):_h.index('/* ---------- render host management ---------- */')]
def rep(a,b,cnt=1):
    global S
    assert S.count(a)==cnt,(a,S.count(a))
    S=S.replace(a,b)
# material names
rep("const NOCAST=new Set(","for(const k in MAT)MAT[k].name=k;\nconst NOCAST=new Set(")
# truck wheels: record only
rep("function wheelS(x,z,r,w,y0=-1.05){","const WHL=[];function wheelS(x,z,r,w,y0=-1.05){WHL.push([x,y0+r,z,r,w]);return;")
# instanced -> merged meshes in export mode
rep("function insBuild(){","""function insMerge(){for(const k in INS){const I=INS[k],n=I.M.length;if(!n||k==='ao')continue;
 const mats=Array.isArray(I.mat)?I.mat:[I.mat];const base=I.geo.index?I.geo.toNonIndexed():I.geo.clone();
 const groups=Array.isArray(I.mat)?base.groups.map(g=>({mi:g.materialIndex,start:g.start,count:g.count})):[{mi:0,start:0,count:base.attributes.position.count}];
 const byMat={};groups.forEach(g=>{(byMat[g.mi]=byMat[g.mi]||[]).push(g)});
 for(const mi in byMat){const gs=byMat[mi];let per=0;gs.forEach(g=>per+=g.count);const tot=per*n;
  const P=new Float32Array(tot*3),N=new Float32Array(tot*3),U=new Float32Array(tot*2),C=new Float32Array(tot*3);let o=0;
  const bp=base.attributes.position,bn=base.attributes.normal,bu=base.attributes.uv,v=new T.Vector3(),nm=new T.Matrix3();
  for(let i=0;i<n;i++){const M=I.M[i];nm.getNormalMatrix(M);const c=I.C[i]||{r:1,g:1,b:1};
   for(const g of gs)for(let j=g.start;j<g.start+g.count;j++){v.fromBufferAttribute(bp,j).applyMatrix4(M);P.set([v.x,v.y,v.z],o*3);v.fromBufferAttribute(bn,j).applyMatrix3(nm).normalize();N.set([v.x,v.y,v.z],o*3);U.set([bu.getX(j),bu.getY(j)],o*2);C.set([c.r,c.g,c.b],o*3);o++}}
  const ge=new T.BufferGeometry();ge.setAttribute('position',new T.BufferAttribute(P,3));ge.setAttribute('normal',new T.BufferAttribute(N,3));ge.setAttribute('uv',new T.BufferAttribute(U,2));ge.setAttribute('color',new T.BufferAttribute(C,3));
  const me=new T.Mesh(ge,mats[mi]);me.name='INS_'+k+'_'+mi;scene.add(me)}}}
function insBuild(){if(window.__export)return insMerge();""")
# forklift state capture + pallet ref
rep("function mkFork(o={}){const g=new T.Group(),B=Bld();","function mkFork(o={}){const ST={x:0,z:0,th:0,d:0,steer:0,h:0};const g=new T.Group(),B=Bld();")
rep("p.position.set(LF,0,0);car.add(p)}","p.position.set(LF,0,0);car.add(p);o.palG=p}")
rep("return{g,lift(h){car.position.y=h;","return{st:ST,pal:o.palG,g,lift(h){ST.h=h;car.position.y=h;")
rep("pose(x,z,th,d,steer){g.position.set(x,0,z);","pose(x,z,th,d,steer){ST.x=x;ST.z=z;ST.th=th;ST.d=d;ST.steer=steer||0;g.position.set(x,0,z);")
# expose internals
rep("Object.assign(W3,{R,scene,cam,tick,story,","Object.assign(W3,{EXP:{HF,HP,PAT,WALK,PICK,IDLE,PARC,PSZ,WR,WRT,WRC,WHL,CZ,LF,cT,gP,gT,heroState,PRE},R,scene,cam,tick,story,")
rep("const WRT=new T.Group();","const WRT=new T.Group();WRT.name='WRT';")
rep("const WRC=new T.Group();","const WRC=new T.Group();WRC.name='WRC';")
rep("const WR=new T.Group();","const WR=new T.Group();WR.name='WR';")
open('/tmp/claude-0/s/824075182483/scratchpad/rp/scene_exp.js','w').write(S)
print(len(S))
