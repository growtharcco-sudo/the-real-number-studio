import * as THREE from 'three';
import {RoundedBoxGeometry} from 'three/addons/geometries/RoundedBoxGeometry.js';
export {THREE,RoundedBoxGeometry};
export const clamp=(x,a=0,b=1)=>Math.min(b,Math.max(a,x));
export const lerp=(a,b,k)=>a+(b-a)*k;
export const prog=(t,a,b)=>clamp((t-a)/(b-a));
export const io=x=>x*x*(3-2*x);
export const out3=x=>1-Math.pow(1-x,3);
export const in3=x=>x*x*x;
export const back=x=>{const c=1.9;return x<=0?0:x>=1?1:1+(c+1)*Math.pow(x-1,3)+c*Math.pow(x-1,2)};
export const bounce=x=>{x=clamp(x);const n=7.5625,d=2.75;if(x<1/d)return n*x*x;if(x<2/d)return n*(x-=1.5/d)*x+.75;if(x<2.5/d)return n*(x-=2.25/d)*x+.9375;return n*(x-=2.625/d)*x+.984375};
export const rnd=i=>{const s=Math.sin(i*127.1+311.7)*43758.5453;return s-Math.floor(s)};
export const V=(x,y,z)=>new THREE.Vector3(x,y,z);
export function cv(w,h,f){const c=document.createElement('canvas');c.width=w;c.height=h;f(c.getContext('2d'),w,h);return c}
export function tex(c,rx=1,ry=1){const t=new THREE.CanvasTexture(c);t.colorSpace=THREE.SRGBColorSpace;t.wrapS=t.wrapT=THREE.RepeatWrapping;t.repeat.set(rx,ry);t.anisotropy=8;return t}
export const std=(color,o={})=>new THREE.MeshPhysicalMaterial({color,roughness:.5,metalness:0,...o});

// ---------- original "Real Number" play bill (not a copy of real currency)
export const billC=cv(1024,436,(g,w,h)=>{
  g.fillStyle='#cfe8c4';g.fillRect(0,0,w,h);
  g.strokeStyle='#8fc48a';g.lineWidth=2;
  for(let k=0;k<26;k++){g.beginPath();for(let x=0;x<=w;x+=8){const y=h/2+Math.sin(x/60+k*.5)*(30+k*6);x?g.lineTo(x,y):g.moveTo(x,y)}g.stroke()}
  g.strokeStyle='#1f7a45';g.lineWidth=16;g.strokeRect(20,20,w-40,h-40);g.lineWidth=4;g.strokeRect(40,40,w-80,h-80);
  g.fillStyle='#e6f5dd';g.beginPath();g.ellipse(w/2,h/2,190,150,0,0,7);g.fill();g.lineWidth=10;g.stroke();
  g.fillStyle='#14603a';g.textAlign='center';g.textBaseline='middle';g.font='800 190px Pop';g.fillText('100',w/2,h/2+8);
  g.font='800 92px Pop';for(const [x,y] of [[128,98],[w-128,98],[128,h-88],[w-128,h-88]])g.fillText('100',x,y);
  g.font='800 26px Pop';g.fillText('THE REAL NUMBER',w/2,62);g.fillText('ONE HUNDRED',w/2,h-54);
  g.fillStyle='#e8a317';g.beginPath();g.arc(238,h/2,34,0,7);g.fill();g.fillStyle='#fff3c4';g.font='800 44px Pop';g.fillText('$',238,h/2+3);
});
const strapTop=cv(1024,436,(g,w,h)=>{g.drawImage(billC,0,0);g.fillStyle='#e2a01c';g.fillRect(w/2-95,0,190,h);g.fillStyle='#f6c64f';g.fillRect(w/2-95,0,12,h);g.fillRect(w/2+83,0,12,h);g.fillStyle='#7a4a00';g.textAlign='center';g.textBaseline='middle';g.font='800 52px Pop';g.save();g.translate(w/2,h/2);g.rotate(-Math.PI/2);g.fillText('$10,000',0,0);g.restore()});
const lines=(g,w,h,base='#c3dfb8')=>{g.fillStyle=base;g.fillRect(0,0,w,h);for(let y=0;y<h;y+=3){g.fillStyle=`rgba(${rnd(y)>.5?'20,90,50':'255,255,240'},${.12+.25*rnd(y+9)})`;g.fillRect(0,y,w,1.6)}};
const strapSide=cv(512,64,(g,w,h)=>{lines(g,w,h);g.fillStyle='#e2a01c';g.fillRect(w/2-48,0,96,h);g.fillStyle='rgba(0,0,0,.18)';g.fillRect(0,0,w,3);g.fillRect(0,h-4,w,4)});
const strapEnd=cv(256,64,(g,w,h)=>{lines(g,w,h);g.fillStyle='rgba(0,0,0,.18)';g.fillRect(0,h-4,w,4)});
export const BL=6.14,BW=2.61,ST=.43;
const paper={roughness:.72,envMapIntensity:.7};
let _bm;export function billMats(){return _bm??=(()=>{const e=std('#cfe8c4',paper),f=std('#fff',{...paper,map:tex(billC)});return[e,e,f,f,e,e]})()}
let _sm;export function strapMats(){return _sm??=(()=>{const top=std('#fff',{...paper,map:tex(strapTop)}),s=std('#fff',{...paper,map:tex(strapSide)}),e=std('#fff',{...paper,map:tex(strapEnd)});return[e,e,top,top,s,s]})()}
export const billGeo=new THREE.BoxGeometry(BL,.03,BW,12,1,1);
export const strapGeo=new THREE.BoxGeometry(BL,ST*.97,BW);
// repeated wall of straps. unit = inches or feet via scale k (texture tile = 4 x 8 straps)
const wallL=cv(1024,512,(g,w,h)=>{const cx=2,cy=8,a=w/cx,b=h/cy;for(let y=0;y<cy;y++)for(let x=0;x<cx;x++){g.drawImage(strapSide,x*a,y*b,a-3,b-2);g.fillStyle=`rgba(${rnd(x+y*7)>.5?'0,40,20':'255,255,220'},${rnd(x*3+y)*.14})`;g.fillRect(x*a,y*b,a,b);g.fillStyle='rgba(10,50,30,.55)';g.fillRect(x*a+a-3,y*b,3,b)}});
const wallS=cv(1024,512,(g,w,h)=>{const cx=4,cy=8,a=w/cx,b=h/cy;for(let y=0;y<cy;y++)for(let x=0;x<cx;x++){g.drawImage(strapEnd,x*a,y*b,a-3,b-2);g.fillStyle=`rgba(${rnd(x+y*5)>.5?'0,40,20':'255,255,220'},${rnd(x*5+y)*.16})`;g.fillRect(x*a,y*b,a,b);g.fillStyle='rgba(10,50,30,.55)';g.fillRect(x*a+a-3,y*b,3,b)}});
const topT=cv(1024,870,(g,w,h)=>{const a=w/2,b=h/4;for(let y=0;y<4;y++)for(let x=0;x<2;x++){g.drawImage(strapTop,x*a+1,y*b+1,a-3,b-3);g.fillStyle=`rgba(0,50,20,${rnd(x+y*3)*.14})`;g.fillRect(x*a,y*b,a,b)}});
export function cashBlock(w,h,d,u=1){ // w along bill length, u = size of 1 inch in scene units
  const g=new THREE.BoxGeometry(w,h,d);
  const s=std('#fff',{...paper,map:tex(wallS,d/(4*BW*u),h/(8*ST*u))}),l=std('#fff',{...paper,map:tex(wallL,w/(2*BL*u),h/(8*ST*u))}),t=std('#fff',{...paper,map:tex(topT,w/(2*BL*u),d/(4*BW*u))});
  const m=new THREE.Mesh(g,[s,s,t,t,l,l]);m.castShadow=m.receiveShadow=true;return m}

// ---------- host
const up=V(0,1,0);
function limb(m,a,b,r){const d=b.clone().sub(a),l=d.length();m.position.copy(a).addScaledVector(d,.5);m.quaternion.setFromUnitVectors(up,d.normalize());m.scale.set(r,l,r)}
const cyl=new THREE.CylinderGeometry(1,1,1,20),sph=new THREE.SphereGeometry(1,40,28);
export const POSE={ // [L hand, R hand, lean, headTilt, headTurn, hipDrop]  (viewer's left is -x)
 idle:[[-.2,.4,.06],[.2,.4,.06],0,0,0,0], hips:[[-.13,.47,.05],[.13,.47,.05],0,0,0,0],
 present:[[-.2,.42,.05],[.33,.66,.14],-.03,-.08,.35,0], presentL:[[-.33,.66,.14],[.2,.42,.05],.03,.08,-.35,0],
 hold:[[-.09,.56,.22],[.09,.56,.22],0,0,0,.01], shock:[[-.2,.82,.09],[.2,.82,.09],0,0,0,.02],
 shrug:[[-.31,.62,.12],[.31,.62,.12],0,.16,0,.01], cheer:[[-.26,1.0,.02],[.26,1.0,.02],0,0,0,0],
 wave:[[-.2,.42,.05],[.17,1.0,.05],0,-.1,0,0], point:[[-.15,.46,.05],[.07,.64,.33],.02,.05,0,0], think:[[-.1,.5,.14],[.06,.69,.17],0,.14,.15,0],
 toss:[[-.12,.52,.2],[.3,.86,.1],0,-.1,.3,0], lift:[[-.09,.625,.25],[.09,.625,.25],0,0,0,.01], up:[[-.2,.42,.05],[.24,.95,.05],.03,-.05,.2,0]};
export class Stick{
 constructor(H,o={}){this.H=H;this.g=new THREE.Group();this.b=new THREE.Group();this.g.add(this.b);this.o=o;
  const skin=o.color||'#ffe6c4';this.mat=std(skin,{roughness:.45,clearcoat:.25,clearcoatRoughness:.4});
  this.fc=cv(512,512,()=>{});this.ft=tex(this.fc);this.hm=std('#fff',{roughness:.45,clearcoat:.25,clearcoatRoughness:.4,map:this.ft});this.skin=skin;
  const mk=(geo,m)=>{const x=new THREE.Mesh(geo,m);x.castShadow=x.receiveShadow=true;this.b.add(x);return x};
  this.l={};for(const k of['body','ua0','fa0','ua1','fa1','th0','sh0','th1','sh1'])this.l[k]=mk(cyl,this.mat);
  this.j={};for(const k of['e0','e1','h0','h1','k0','k1','n','hp','s0'])this.j[k]=mk(sph,this.mat);
  const shoe=std(o.shoe||'#ff5a36',{roughness:.35,clearcoat:.8});this.f=[mk(sph,shoe),mk(sph,shoe)];
  this.head=new THREE.Group();this.b.add(this.head);
  const hg=new THREE.SphereGeometry(1,64,48),p=hg.attributes.position,uv=hg.attributes.uv;
  for(let i=0;i<p.count;i++){let x=p.getX(i),y=p.getY(i),z=p.getZ(i);if(z<0){const r=Math.hypot(x,y)||1;x/=r;y/=r}uv.setXY(i,x*.49+.5,y*.49+.5)}
  this.hd=new THREE.Mesh(hg,this.hm);this.hd.castShadow=true;this.head.add(this.hd);
  if(!o.baby){const tie=std('#17b26a',{roughness:.4,clearcoat:.5});this.tie=new THREE.Group();const a=new THREE.Mesh(sph,tie);a.scale.set(.024,.018,.018);const s=new THREE.Shape();s.moveTo(-.013,0);s.lineTo(.013,0);s.lineTo(.03,-.13);s.lineTo(0,-.165);s.lineTo(-.03,-.13);const b=new THREE.Mesh(new THREE.ExtrudeGeometry(s,{depth:.008,bevelEnabled:true,bevelSize:.003,bevelThickness:.003,bevelSegments:2}),tie);a.castShadow=b.castShadow=true;b.position.z=.004;this.tie.add(a,b);this.b.add(this.tie)}
  else{const c=std('#ff7bb0',{roughness:.3,clearcoat:1});const a=new THREE.Mesh(new THREE.TorusGeometry(.2,.05,12,30),c),b=new THREE.Mesh(sph,c);b.scale.set(.24,.17,.08);this.pac=new THREE.Group();a.position.set(0,-.16,.12);a.rotation.x=-.5;this.pac.add(a,b);this.pac.position.set(0,-.42,.93);this.head.add(this.pac);
   const cu=new THREE.CatmullRomCurve3([V(0,.95,0),V(.05,1.25,.05),V(.28,1.38,.05),V(.3,1.18,.1),V(.14,1.16,.1)]);const h=new THREE.Mesh(new THREE.TubeGeometry(cu,40,.045,10),std('#6b3a17'));this.head.add(h)}
  // beard for the 273 years joke
  this.beard=new THREE.Group();const bm=std('#ffffff',{roughness:.9});for(let i=0;i<90;i++){const a=(rnd(i)-.5)*2.5,k=rnd(i+50);const r=.92-.0*k,m=new THREE.Mesh(sph,bm);const y=-.5-.85*k*(1-Math.abs(a)/1.9);m.position.set(Math.sin(a)*r*(1-.35*k),y,Math.cos(a)*r*(.88+.12*(1-k)));m.scale.setScalar(.13+.07*rnd(i+9));m.castShadow=true;this.beard.add(m)}this.beard.visible=false;this.head.add(this.beard);
  this.seed=o.seed||0;
  this.HR=o.baby?.24:.16;}
 face(t,e,amp){const g=this.fc.getContext('2d');g.fillStyle=this.skin;g.fillRect(0,0,512,512);
  g.fillStyle='rgba(255,120,110,.35)';for(const s of[-1,1]){g.beginPath();g.ellipse(256+s*128,296,34,22,0,0,7);g.fill()}
  const bl=((t+this.seed)*.37)%1;let open=bl<.035?.08:1;const big=e==='shock'?1.32:1;const px=(this.look||0)*16;
  g.fillStyle='#16131f';
  for(const s of[-1,1]){const x=256+s*62;if(e==='happy'&&amp<.2){g.strokeStyle='#16131f';g.lineWidth=14;g.lineCap='round';g.beginPath();g.arc(x,236,26,Math.PI*1.1,Math.PI*1.9);g.stroke();continue}
   if(e==='shock'){g.fillStyle='#fff';g.beginPath();g.ellipse(x,218,43,54*open,0,0,7);g.fill();g.lineWidth=7;g.strokeStyle='#16131f';g.stroke();g.fillStyle='#16131f';g.beginPath();g.ellipse(x+px,218,17,21*open,0,0,7);g.fill()}
   else{const sq=e==='flat'?.55:1;g.beginPath();g.ellipse(x+px,224,25,37*open*sq,0,0,7);g.fill();if(open>.5){g.fillStyle='#fff';g.beginPath();g.arc(x+px-8,212,8,0,7);g.fill();g.fillStyle='#16131f'}}
   g.strokeStyle='#16131f';g.lineWidth=11;g.lineCap='round';const by=e==='shock'?140:e==='flat'?186:166;const til=e==='flat'?0:e==='sly'?(s>0?-22:8):e==='sad'?-12:4;g.beginPath();g.moveTo(x-30*s,by+til*.8);g.lineTo(x+30*s,by-til*.4+(e==='sad'?16:0));g.stroke()}
  if(!this.o.baby){const my=334;g.lineWidth=11;g.strokeStyle='#16131f';g.fillStyle='#5b1220';
   if(amp>.09){const h=12+46*amp,w=(e==='shock'?34:52)-10*amp;g.beginPath();g.ellipse(256,my,w,h*.72,0,0,7);g.fill();g.stroke();g.save();g.clip();g.fillStyle='#ff7a86';g.beginPath();g.ellipse(256,my+h*.6,w*.7,h*.45,0,0,7);g.fill();g.fillStyle='#fff';g.fillRect(256-w,my-h*.8,w*2,h*.26);g.restore()}
   else if(e==='shock'){g.beginPath();g.ellipse(256,my,22,28,0,0,7);g.fill();g.stroke()}
   else if(e==='flat'||e==='sad'){g.beginPath();g.moveTo(222,my+(e==='sad'?8:0));g.quadraticCurveTo(256,my-(e==='sad'?16:0),290,my+(e==='sad'?8:0));g.stroke()}
   else{g.beginPath();g.moveTo(208,my-10);g.quadraticCurveTo(256,my+38,304,my-10);g.stroke()}}
  this.ft.needsUpdate=true}
 // keys:[[t,pose,emotion]]
 update(t,keys,amp=0,o={}){let i=0;while(i<keys.length-1&&t>=keys[i+1][0])i++;const A=POSE[keys[Math.max(0,i-1)][1]],B=POSE[keys[i][1]],k=i?back(prog(t,keys[i][0],keys[i][0]+.3)):1;
  const L=(a,b)=>lerp(a,b,k),bob=Math.sin((t+this.seed)*3.2)*.005+amp*.008;const em=keys[i][2]||'';
  const drop=L(A[5],B[5])+(o.squash||0)*.12,hy=.42-drop+bob*.4,ny=.675-drop+bob;const lean=L(A[2],B[2]);
  const hip=V(0,hy,0),neck=V(lean*2,ny,0);const J=this.j,R=.021;
  const set=(m,p,r)=>{m.position.copy(p);m.scale.setScalar(r)};
  limb(this.l.body,hip,neck,R*1.15);set(J.hp,hip,R*1.15);set(J.n,neck,R*1.15);J.s0.visible=false;
  for(const s of[0,1]){const sg=s?1:-1;const a=A[s],b=B[s];const h=V(L(a[0],b[0])+lean,L(a[1],b[1])-drop+bob,L(a[2],b[2]));const nm=keys[i][1];if(nm==='wave'&&s){h.x+=Math.sin(t*13)*.07;if(o.arm)h.y+=.38}if(nm==='cheer')h.y+=Math.sin(t*14+s)*.03;if(nm!=='hold'&&nm!=='shock')h.y+=amp*.02*Math.sin(t*9+s*2);
   const sh=neck.clone().add(V(0,-.02,0));const D=h.clone().sub(sh),ar=(s&&o.arm)||1,d=Math.min(D.length(),.335*ar),l=.17*ar;D.normalize();h.copy(sh).addScaledVector(D,d);const mid=sh.clone().addScaledVector(D,d/2),hh=Math.sqrt(Math.max(0,l*l-d*d/4));
   let bend=V(sg*.8,-.7,-.35);bend.addScaledVector(D,-bend.dot(D)).normalize();const el=mid.addScaledVector(bend,hh);
   limb(this.l['ua'+s],sh,el,R);limb(this.l['fa'+s],el,h,R);set(J['e'+s],el,R);set(J['h'+s],h,.036);this['hand'+s]=h;
   const ft=V(sg*(.085+(o.step?0:0)),.026,.0);const run=o.run?Math.sin(t*18+s*Math.PI)*.1:0;ft.z+=run;ft.y+=Math.max(0,run)*.6;
   const kn=hip.clone().lerp(ft,.5);const df=hip.distanceTo(ft);const kh=Math.sqrt(Math.max(0,.2025*.2025-df*df/4));kn.z+=kh;kn.x+=sg*kh*.25;
   limb(this.l['th'+s],hip,kn,R);limb(this.l['sh'+s],kn,ft,R);set(J['k'+s],kn,R);this.f[s].position.copy(ft).add(V(sg*.008,0,.022));this.f[s].scale.set(.034,.028,.058)}
  if(this.tie){this.tie.position.copy(neck).add(V(0,-.012,.03));this.tie.rotation.x=.03;this.tie.rotation.z=Math.sin(t*3)*.04}
  const r=this.HR;this.head.position.copy(neck).add(V(0,r*.92,0));this.head.scale.set(r*(1+(o.squash||0)*.1),r*(1-(o.squash||0)*.12+amp*.02),r);
  this.head.rotation.set((o.nod||0)+amp*.05,L(A[4],B[4])+(o.turn||0),L(A[3],B[3])+Math.sin(t*2.1+this.seed)*.03);
  this.look=o.look||0;this.face(t,o.em||em,amp);this.b.scale.setScalar(this.H)}
}
// ---------- props
export function backpack(){const g=new THREE.Group(),m=std('#ff6a2b',{roughness:.6}),d=std('#c8431a',{roughness:.6}),y=std('#ffd23c',{metalness:.3,roughness:.3});
 const add=(x,y0,z,w,h,dp,r,mt)=>{const a=new THREE.Mesh(new RoundedBoxGeometry(w,h,dp,6,r),mt);a.position.set(x,y0,z);a.castShadow=a.receiveShadow=true;g.add(a);return a};
 add(0,8.5,0,14.5,17,7.5,3.2,m);add(0,5.8,4.4,11.5,8,3,1.4,d);add(0,13.6,3.75,10.5,1,.7,.3,y);add(0,8.3,5.95,8,.8,.5,.2,y);add(4,7.4,6.2,.5,1.7,.4,.18,y);
 for(const s of[-1,1])add(s*7.4,5.5,0,1.8,7,4.5,.85,d);
 const h=new THREE.Mesh(new THREE.TorusGeometry(2,.42,12,30,Math.PI),d);h.position.set(0,16.7,-1);h.castShadow=true;g.add(h);return g}
export function pallet(){const g=new THREE.Group(),w=std('#c8935a',{roughness:.85}),w2=std('#a87443',{roughness:.85});
 const b=(x,y,z,a,h,d,m)=>{const q=new THREE.Mesh(new THREE.BoxGeometry(a,h,d),m);q.position.set(x,y,z);q.castShadow=q.receiveShadow=true;g.add(q)};
 for(let i=0;i<9;i++)b(0,5,-22.4+i*5.6,40,.8,4.2,i%2?w:w2);for(const x of[-18,0,18])b(x,2.6,0,2.6,4,48,w2);for(const z of[-21,0,21])b(0,.4,z,40,.8,4,w);
 const c=cashBlock(36.84,39.8,46.98,1);c.position.y=5.4+19.9;g.add(c);g.cash=c;
 // straps across
 const st=std('#1c2440',{roughness:.4});for(const z of[-13,13]){b(0,5.4+20,z,37.3,40.2,1.1,st)}return g}
export function jet(){const g=new THREE.Group();const white=std('#dfe6f6',{roughness:.25,clearcoat:1,clearcoatRoughness:.1});
 const T=cv(1024,2048,(c,w,h)=>{c.fillStyle='#dfe6f6';c.fillRect(0,0,w,h);
  // u: around, v: along. two sides
  for(const u of[.25,.75]){const x=u*w;c.fillStyle='#ff5a36';c.fillRect(x-40+(u<.5?70:-70)-10,0,34,h);c.fillStyle='#ffb020';c.fillRect(x-40+(u<.5?112:-100),0,14,h);c.fillStyle='#1b2338';for(let y=h*.2;y<h*.86;y+=15)c.fillRect(x-7+(u<.5?14:-14),y,13,8)}});
 const P=[[0,0],[2.6,1],[5,3.5],[7.4,8],[9.4,15],[10.4,24],[10.6,34],[10.6,158],[9.8,176],[7.6,198],[4.6,218],[2,229],[.6,231.8],[0,231.8]].map(a=>new THREE.Vector2(...a));
 const fu=new THREE.Mesh(new THREE.LatheGeometry(P,64),std('#fff',{map:tex(T),roughness:.25,clearcoat:1,clearcoatRoughness:.1}));g.add(fu);
 const hump=new THREE.Mesh(sph,white);hump.scale.set(7.2,40,8);hump.position.set(0,48,-7);g.add(hump);
 const ck=new THREE.Mesh(sph,std('#10182c',{roughness:.05,clearcoat:1}));ck.scale.set(6.3,3.2,3.4);ck.position.set(0,17.5,-9.6);ck.rotation.x=-.5;g.add(ck);
 const plate=(pts,th,m)=>{const s=new THREE.Shape(pts.map(p=>new THREE.Vector2(...p)));const e=new THREE.ExtrudeGeometry(s,{depth:th,bevelEnabled:true,bevelSize:.8,bevelThickness:.8,bevelSegments:3});e.translate(0,0,-th/2);return new THREE.Mesh(e,m)};
 const wm=std('#b9c6e2',{roughness:.35,clearcoat:.5}),red=std('#ff5a36',{roughness:.3,clearcoat:1});
 for(const s of[-1,1]){g.add(plate([[s*6,72],[s*105,152],[s*105,163],[s*38,134],[s*6,128]],2.2,wm).translateZ(5));
  const wl=plate([[0,150],[-7,158],[-7,164],[0,163]],.6,red);wl.rotation.y=Math.PI/2;wl.position.set(s*105,0,4);g.add(wl);
  g.add(plate([[s*4,196],[s*36,220],[s*36,227],[s*4,218]],1.3,wm).translateZ(-1));
  for(const [x,y] of[[s*39,86],[s*69,112]]){const e=new THREE.Mesh(new THREE.CylinderGeometry(3.4,4.4,17,32),wm);e.position.set(x,y,12.5);g.add(e);const r=new THREE.Mesh(new THREE.TorusGeometry(4.2,.8,12,36),red);r.rotation.x=Math.PI/2;r.position.set(x,y-8.5,12.5);g.add(r);const f=new THREE.Mesh(new THREE.CircleGeometry(4,30),std('#141a2c'));f.rotation.x=Math.PI/2;f.position.set(x,y-8.6,12.5);g.add(f);const py=new THREE.Mesh(new THREE.BoxGeometry(1.4,14,7),wm);py.position.set(x,y+6,8);g.add(py)}}
 const fin=plate([[6,186],[52,221],[52,232],[4,226]],1.6,red);fin.rotation.y=Math.PI/2;g.add(fin);
 g.traverse(m=>{if(m.isMesh){m.castShadow=m.receiveShadow=true}});return g}
