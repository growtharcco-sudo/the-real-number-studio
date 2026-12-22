import {THREE,RoundedBoxGeometry,clamp,lerp,prog,io,out3,in3,back,bounce,rnd,V,cv,tex,std,billC,billMats,billGeo,strapMats,strapGeo,ST,cashBlock,Stick,backpack,pallet,jet} from './lib.js';
import {RoomEnvironment} from 'three/addons/environments/RoomEnvironment.js';
const W=1080,H=1920,TM=await(await fetch('timing.json')).json();
const P=Object.fromEntries(TM.ph.map(p=>[p.id,p])),S=k=>P[k].s,E=k=>P[k].e;
const DEBT=40858694366824,PERSEC=(40858694366824.34-38375371484790.79)/365/86400;
const FT=.0689094*1/1728; const depth=d=>d/100*(6.14*2.61*.0043)/1728/57600; const FULL=depth(DEBT),L1=depth(1e12);
export const total=TM.total;
const rdr=new THREE.WebGLRenderer({antialias:true,alpha:true,preserveDrawingBuffer:true});rdr.setSize(W,H,false);rdr.shadowMap.enabled=true;rdr.shadowMap.type=THREE.PCFSoftShadowMap;rdr.toneMapping=THREE.ACESFilmicToneMapping;rdr.toneMappingExposure=1.0;rdr.setClearColor(0,0);
const env=new THREE.PMREMGenerator(rdr).fromScene(new RoomEnvironment(),.04).texture;
const cam=new THREE.PerspectiveCamera(35,W/H,1,6000);
const POLES=[],out=document.createElement('canvas');out.width=W;out.height=H;document.body.append(out);const g=out.getContext('2d',{willReadFrequently:true});
const small=document.createElement('canvas');small.width=W/6;small.height=H/6;const sg=small.getContext('2d',{willReadFrequently:true});
const copy=document.createElement('canvas');copy.width=W;copy.height=H;const cg=copy.getContext('2d',{willReadFrequently:true});

// ================= STUDIO (inches)
const A=new THREE.Scene();A.environment=env;A.environmentIntensity=.42;
const key=new THREE.DirectionalLight('#fff1d8',2.2);key.castShadow=true;key.shadow.mapSize.set(2048,2048);key.shadow.radius=6;key.shadow.bias=-.0004;key.shadow.normalBias=.25;A.add(key,key.target);
const rimL=new THREE.DirectionalLight('#7fd4ff',2.1);rimL.position.set(-120,110,-140);const rimR=new THREE.DirectionalLight('#ff8ad0',1.6);rimR.position.set(150,60,-90);A.add(rimL,rimR);
const setKey=(r,x=0,z=0)=>{key.position.set(x+r*.75,r*1.9,z+r*1.15);key.target.position.set(x,0,z);const c=key.shadow.camera;c.left=c.bottom=-r;c.right=c.top=r;c.near=1;c.far=r*5;c.updateProjectionMatrix()};
const floor=new THREE.Mesh(new THREE.PlaneGeometry(4000,4000),new THREE.ShadowMaterial({opacity:.42}));floor.rotation.x=-Math.PI/2;floor.receiveShadow=true;A.add(floor);
const blobT=tex(cv(128,128,(c)=>{const q=c.createRadialGradient(64,64,4,64,64,64);q.addColorStop(0,'rgba(0,0,0,.62)');q.addColorStop(.5,'rgba(0,0,0,.26)');q.addColorStop(1,'rgba(0,0,0,0)');c.fillStyle=q;c.fillRect(0,0,128,128)}));
const blob=()=>{const m=new THREE.Mesh(new THREE.PlaneGeometry(1,1),new THREE.MeshBasicMaterial({map:blobT,transparent:true,depthWrite:false,toneMapped:false}));m.rotation.x=-Math.PI/2;return m};
const host=new Stick(68);A.add(host.g);const hb=blob();hb.scale.set(38,30,1);hb.position.y=.1;host.g.add(hb);
const baby=new Stick(31,{baby:true,shoe:'#5ac8ff',seed:3.3});A.add(baby.g);const bb=blob();bb.scale.set(20,16,1);bb.position.y=.1;baby.g.add(bb);
const hero=new THREE.Mesh(billGeo.clone(),billMats());hero.castShadow=true;A.add(hero);const hero0=hero.geometry.attributes.position.array.slice();
const bills=new THREE.InstancedMesh(billGeo,billMats(),160);bills.castShadow=true;bills.frustumCulled=false;A.add(bills);
const straps=new THREE.InstancedMesh(strapGeo,strapMats(),140);straps.castShadow=straps.receiveShadow=true;straps.frustumCulled=false;A.add(straps);
const plinth=new THREE.Group();{const m=new THREE.Mesh(new THREE.CylinderGeometry(13,13,30,72),std('#fff6e6',{roughness:.35,clearcoat:.5}));m.position.y=15;m.castShadow=m.receiveShadow=true;const r=new THREE.Mesh(new THREE.TorusGeometry(13.1,.5,14,90),new THREE.MeshBasicMaterial({color:'#ffd23c',toneMapped:false}));r.rotation.x=Math.PI/2;r.position.y=26;plinth.add(m,r);const b=blob();b.scale.set(44,44,1);b.position.y=.08;plinth.add(b)}A.add(plinth);
const packs=[0,1,2].map(()=>{const p=backpack();A.add(p);return p});
const pals=[...Array(10)].map(()=>{const p=pallet();const b=blob();b.scale.set(66,72,1);b.position.y=.06;p.add(b);A.add(p);return p});
const pawnN=420,pg=new THREE.InstancedMesh(new THREE.CapsuleGeometry(6.2,24,8,18),std('#ffe0b8',{roughness:.6}),pawnN),ph=new THREE.InstancedMesh(new THREE.SphereGeometry(9.5,24,18),std('#ffe0b8',{roughness:.6}),pawnN),ps=new THREE.InstancedMesh(new THREE.BoxGeometry(6.14,5.13,2.61),strapMats(),pawnN);for(const m of[pg,ph,ps]){m.castShadow=true;m.frustumCulled=false;A.add(m)}
const pc=['#ff6a4d','#ffb02e','#2ec4b6','#5a8bff','#ff6fb5','#9b6bff','#35c46a'];for(let i=0;i<pawnN;i++)pg.setColorAt(i,new THREE.Color(pc[Math.floor(rnd(i)*7)]));
const stackS=[0,1].map(()=>{const G=new THREE.Group();for(let i=0;i<12;i++){const m=new THREE.Mesh(strapGeo,strapMats());m.castShadow=m.receiveShadow=true;G.add(m)}A.add(G);return G});
const cone=new THREE.Mesh(new THREE.CylinderGeometry(6,46,190,60,1,true),new THREE.ShaderMaterial({transparent:true,depthWrite:false,side:THREE.DoubleSide,blending:THREE.AdditiveBlending,uniforms:{o:{value:1}},vertexShader:'varying float y;varying vec3 n,v;void main(){y=uv.y;n=normalize(normalMatrix*normal);vec4 p=modelViewMatrix*vec4(position,1.);v=normalize(-p.xyz);gl_Position=projectionMatrix*p;}',fragmentShader:'varying float y;varying vec3 n,v;uniform float o;void main(){float f=pow(abs(dot(n,v)),2.);float a=f*(.05+.5*y*y)*o;gl_FragColor=vec4(vec3(1.,.93,.72)*a,a*.6);}'}));cone.position.y=95;A.add(cone);
const spotG=new THREE.Mesh(new THREE.CircleGeometry(46,64),new THREE.MeshBasicMaterial({map:tex(cv(256,256,c=>{const q=c.createRadialGradient(128,128,10,128,128,128);q.addColorStop(0,'rgba(255,236,180,.95)');q.addColorStop(.75,'rgba(255,220,140,.55)');q.addColorStop(1,'rgba(255,220,140,0)');c.fillStyle=q;c.fillRect(0,0,256,256)})),transparent:true,toneMapped:false,depthWrite:false}));spotG.rotation.x=-Math.PI/2;spotG.position.y=.04;A.add(spotG);

// ================= FIELD (feet)
const B=new THREE.Scene();B.environment=env;B.environmentIntensity=.3;B.fog=new THREE.Fog('#c65f7c',1300,4200);
const sun=new THREE.DirectionalLight('#ffd9a0',2.5);sun.castShadow=true;sun.shadow.mapSize.set(2048,2048);sun.shadow.bias=-.0006;sun.shadow.normalBias=.8;B.add(sun,sun.target);const fr=new THREE.DirectionalLight('#8f7bff',1.5);fr.position.set(-300,200,-400);B.add(fr,new THREE.HemisphereLight('#ffc2a8','#3a2a66',.75));
const setSun=(r,x=0,y=0,z=0)=>{sun.position.set(x+r*1.0,y+r*1.25,z+r*1.1);sun.target.position.set(x,y,z);const c=sun.shadow.camera;c.left=c.bottom=-r;c.right=c.top=r;c.near=1;c.far=r*4.2;c.updateProjectionMatrix();sun.shadow.normalBias=r/420};
const sky=new THREE.Mesh(new THREE.SphereGeometry(5000,32,24),new THREE.ShaderMaterial({side:THREE.BackSide,depthWrite:false,fog:false,vertexShader:'varying vec3 p;void main(){p=normalize(position);gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',fragmentShader:'varying vec3 p;void main(){float h=p.y;vec3 a=vec3(1.,.60,.36),b=vec3(.80,.28,.50),c=vec3(.22,.13,.45),d=vec3(.05,.05,.20);vec3 k=mix(a,b,smoothstep(-.02,.13,h));k=mix(k,c,smoothstep(.1,.42,h));k=mix(k,d,smoothstep(.4,.95,h));gl_FragColor=vec4(k,1.);}'}));B.add(sky);
const ground=new THREE.Mesh(new THREE.CircleGeometry(5000,64),std('#3b2c5e',{roughness:1}));ground.rotation.x=-Math.PI/2;ground.position.y=-.6;ground.receiveShadow=true;B.add(ground);
const turf=new THREE.Mesh(new THREE.PlaneGeometry(440,240),std('#fff',{roughness:.95,map:(()=>{const t=tex(cv(3520,1920,(c,w,h)=>{const s=8,ox=40*s,oy=40*s;c.fillStyle='#0d5a4e';c.fillRect(0,0,w,h);for(let i=0;i<20;i++){c.fillStyle=i%2?'#11806a':'#0e7160';c.fillRect(ox+(30+i*15)*s,oy,15*s,160*s)}c.fillStyle='#d8433a';c.fillRect(ox,oy,30*s,160*s);c.fillRect(ox+330*s,oy,30*s,160*s);c.strokeStyle='#fff';c.lineWidth=6*2;c.strokeRect(ox,oy,360*s,160*s);for(let i=0;i<=20;i++){c.fillStyle='#fff';c.fillRect(ox+(30+i*15)*s-4,oy,8,160*s)}c.textAlign='center';c.textBaseline='middle';c.font='800 104px Pop';for(let i=1;i<10;i++){const n=(i<=5?i:10-i)*10;for(const y of[24,136]){c.save();c.translate(ox+(30+i*30)*s,oy+y*s);if(y<80)c.rotate(Math.PI);c.fillText(n,0,0);c.restore()}}for(const [x,r] of[[15,-1],[345,1]]){c.save();c.translate(ox+x*s,oy+80*s);c.rotate(r*Math.PI/2);c.font='800 230px Pop';c.fillStyle='#ffe9d6';c.fillText('D E B T',0,14);c.restore()}}));return t})()}));turf.rotation.x=-Math.PI/2;turf.receiveShadow=true;B.add(turf);
{ // stands
 const crowd=tex(cv(1024,512,(c,w,h)=>{c.fillStyle='#2b2350';c.fillRect(0,0,w,h);const k=['#ff6a4d','#ffb02e','#fff4e0','#5a8bff','#ff6fb5','#35c46a','#fff4e0','#e8e0ff'];for(let r=0;r<22;r++){c.fillStyle='rgba(0,0,0,.35)';c.fillRect(0,r*h/22,w,3);for(let i=0;i<64;i++)if(rnd(r*91+i)>.1){c.fillStyle=k[Math.floor(rnd(i*3+r*17)*8)];c.beginPath();c.arc((i+.5+.3*rnd(i+r))*16,(r+.5)*h/22,5.6,0,7);c.fill();c.fillRect((i+.5)*16-5,(r+.55)*h/22,11,10)}}}),16,1);
 const sup=(a,b,th)=>{const n=.55,c=Math.cos(th),s=Math.sin(th);return[a*Math.sign(c)*Math.pow(Math.abs(c),n),b*Math.sign(s)*Math.pow(Math.abs(s),n)]};
 const ring=(r0,r1,y0,y1,m,rx)=>{const N=240,p=[],u=[],ix=[];let acc=[0],pv=null;for(let i=0;i<=N;i++){const b=sup(...r1,i/N*Math.PI*2);if(pv)acc.push(acc[i-1]+Math.hypot(b[0]-pv[0],b[1]-pv[1]));pv=b}for(let i=0;i<=N;i++){const th=i/N*Math.PI*2,a=sup(...r0,th),b=sup(...r1,th);p.push(a[0],y0,a[1],b[0],y1,b[1]);u.push(acc[i]/acc[N],0,acc[i]/acc[N],1)}for(let i=0;i<N;i++){const k=i*2;ix.push(k,k+1,k+2,k+1,k+3,k+2)}const q=new THREE.BufferGeometry();q.setAttribute('position',new THREE.Float32BufferAttribute(p,3));q.setAttribute('uv',new THREE.Float32BufferAttribute(u,2));q.setIndex(ix);q.computeVertexNormals();const o=new THREE.Mesh(q,m);o.receiveShadow=true;o.castShadow=true;B.add(o)};
 const cm=std('#fff',{map:crowd,side:THREE.DoubleSide,roughness:.9,emissive:'#fff',emissiveMap:crowd,emissiveIntensity:.18}),wh=std('#d9ccf2',{side:THREE.DoubleSide,roughness:.6}),fac=std('#fff',{side:THREE.DoubleSide,roughness:.6,map:((x)=>{x.flipY=false;return x})(tex(cv(512,512,(c,w,h)=>{c.fillStyle='#5b46a0';c.fillRect(0,0,w,h);for(let y=0;y<3;y++)for(let x=0;x<4;x++){const X=x*128+22,Y=y*160+36;c.fillStyle='#2a1c5e';c.beginPath();c.roundRect(X,Y,84,118,[42,42,6,6]);c.fill();c.fillStyle=rnd(x+y*5)>.35?'#ffc45e':'#ff8a5e';c.beginPath();c.roundRect(X+10,Y+12,64,106,[32,32,4,4]);c.fill()}c.fillStyle='#8a72d8';for(let y=0;y<4;y++)c.fillRect(0,y*160+8,w,12)}),36,1))}),dk=std('#4b3a86',{side:THREE.DoubleSide,roughness:.7}),led=new THREE.MeshBasicMaterial({color:'#ffcf4a',side:THREE.DoubleSide,toneMapped:false});
 ring([232,134],[232,134],0,7,dk);ring([232,134],[288,188],7,42,cm);ring([288,188],[288,188],42,52,wh);ring([287.5,187.5],[287.5,187.5],44.5,48,led);ring([288,188],[338,238],52,96,cm);ring([338,238],[346,246],96,100,wh);ring([346,246],[332,232],100,0,fac);
 for(const [x,z] of[[-300,-215],[300,-215],[-300,215],[300,215]]){const q=new THREE.Mesh(new THREE.CylinderGeometry(2,3.4,175,12),wh);q.position.set(x,87,z);q.castShadow=true;B.add(q);const f=new THREE.Group();POLES.push([x,z,q,f]);const bx=new THREE.Mesh(new THREE.BoxGeometry(40,24,3),dk);f.add(bx);for(let i=0;i<15;i++){const l=new THREE.Mesh(new THREE.CircleGeometry(3,16),new THREE.MeshBasicMaterial({color:'#fffbe0',toneMapped:false}));l.position.set(-15+(i%5)*7.5,-7.5+Math.floor(i/5)*7.5,1.8);f.add(l)}f.position.set(x,180,z);f.lookAt(0,30,0);B.add(f)}
 const n=520,bm=std('#6a559f',{roughness:.8,emissive:'#fff',emissiveIntensity:.5,emissiveMap:tex(cv(128,256,(c,w,h)=>{c.fillStyle='#000';c.fillRect(0,0,w,h);for(let y=6;y<h;y+=14)for(let x=6;x<w;x+=16)if(rnd(x*3+y*7)>.52){c.fillStyle=rnd(x+y)>.3?'#ffcf80':'#9fd0ff';c.fillRect(x,y,8,7)}}))});const c=new THREE.InstancedMesh(new THREE.BoxGeometry(1,1,1).translate(0,.5,0),bm,n),m=new THREE.Matrix4();for(let i=0;i<n;i++){const a=rnd(i)*6.283,r=640+rnd(i+999)*2300;const hh=30+Math.pow(rnd(i+77),3)*190;m.makeRotationY(Math.round(rnd(i+5)*3)*.4).setPosition(Math.cos(a)*r,-.6,Math.sin(a)*r);m.scale(V(40+rnd(i+1)*60,hh,40+rnd(i+2)*60));c.setMatrixAt(i,m)}B.add(c);
 for(const x of[-180,180]){const y=new THREE.MeshPhysicalMaterial({color:'#ffd23c',roughness:.3});const q=(px,py,pz,a,b,d)=>{const o=new THREE.Mesh(new THREE.BoxGeometry(a,b,d),y);o.position.set(px,py,pz);o.castShadow=true;B.add(o)};q(x,5,0,1.2,10,1.2);q(x,10,0,1,1,18.5);q(x,22,-9,.8,24,.8);q(x,22,9,.8,24,.8)}
}
const slab=cashBlock(360,1,160,1/12);slab.geometry.translate(0,.5,0);B.add(slab);
slab.material.forEach((m,i)=>{const top=i===2||i===3;m.onBeforeCompile=s=>{s.vertexShader=s.vertexShader.replace('#include <common>','#include <common>\nvarying vec3 wp;').replace('#include <begin_vertex>','#include <begin_vertex>\nwp=(modelMatrix*vec4(position,1.)).xyz;');s.fragmentShader=s.fragmentShader.replace('#include <common>','#include <common>\nvarying vec3 wp;float hh(vec2 p){return fract(sin(dot(p,vec2(12.9,78.2)))*43758.5);}').replace('#include <map_fragment>','#include <map_fragment>\n'+(top?'vec2 q=wp.xz/vec2(4.,3.333);vec2 f=abs(fract(q)-.5);float d=length(fwidth(wp.xz));float e=smoothstep(.5-.02-d*.12,.5,max(f.x,f.y));diffuseColor.rgb*=1.-.45*e*exp(-d*.6);diffuseColor.rgb*=.86+.24*hh(floor(q));float far=smoothstep(.12,.5,d);vec2 Q=wp.xz/vec2(12.,6.);vec2 ff=fract(Q);vec2 ww=fwidth(Q);float ee=max(1.-smoothstep(0.,.05+ww.x,min(ff.x,1.-ff.x)),1.-smoothstep(0.,.07+ww.y,min(ff.y,1.-ff.y)));float bd=1.-smoothstep(.09,.11+ww.x,abs(ff.x-.5));vec3 fc=mix(vec3(.17,.46,.20)*(.72+.5*hh(floor(Q))),vec3(.80,.43,.05),bd*.85)*(1.-.5*ee);diffuseColor.rgb=mix(diffuseColor.rgb,fc,far);':`vec2 q=vec2(${i<2?'wp.z/3.333':'wp.x/4.'},wp.y/6.9233);vec2 f=fract(q);vec2 w=fwidth(q);float e=max(1.-smoothstep(0.,.05+w.x,min(f.x,1.-f.x)),1.-smoothstep(0.,.05+w.y*1.2,min(f.y,1.-f.y)));diffuseColor.rgb*=1.-.55*e;diffuseColor.rgb*=.80+.30*hh(floor(q));float far=smoothstep(.12,.5,length(fwidth(wp)));vec2 Q=vec2(${i<2?'wp.z':'wp.x'}/12.,wp.y/6.9233);vec2 ff=fract(Q);vec2 ww=fwidth(Q);float ee=max(1.-smoothstep(0.,.05+ww.x,min(ff.x,1.-ff.x)),1.-smoothstep(0.,.08+ww.y,min(ff.y,1.-ff.y)));float bd=1.-smoothstep(.09,.11+ww.x,abs(ff.x-.5));vec3 fc=mix(vec3(.17,.46,.20)*(.72+.5*hh(floor(Q))),vec3(.80,.43,.05),bd*.85)*(1.-.55*ee);diffuseColor.rgb=mix(diffuseColor.rgb,fc,far);`))}});
const setSlab=h=>{slab.visible=h>.01;slab.scale.y=Math.max(h,.01);slab.material[0].map.repeat.y=slab.material[4].map.repeat.y=h*12/(8*ST);};
const J=jet();B.add(J);
const holo=new THREE.LineSegments(new THREE.EdgesGeometry(new THREE.BoxGeometry(362,FULL,162)),new THREE.LineBasicMaterial({color:'#fff2a0',toneMapped:false,transparent:true,fog:false}));holo.position.y=FULL/2;const holoP=new THREE.Mesh(new THREE.BoxGeometry(362,FULL,162),new THREE.MeshBasicMaterial({color:'#ffe27a',transparent:true,opacity:.1,depthWrite:false,fog:false,side:THREE.DoubleSide}));holoP.position.y=FULL/2;B.add(holo,holoP);
const fhost=new Stick(5.75);B.add(fhost.g);
const loose=new THREE.InstancedMesh(strapGeo.clone().scale(1/12,1/12,1/12),strapMats(),420);loose.castShadow=loose.receiveShadow=true;loose.frustumCulled=false;B.add(loose);
const fly=new THREE.InstancedMesh(billGeo.clone(),billMats(),500);fly.frustumCulled=false;B.add(fly);
// puffs shared
const mkPuff=s=>{const m=new THREE.InstancedMesh(new THREE.IcosahedronGeometry(1,3),std('#fffaf0',{roughness:1}),240);m.frustumCulled=false;s.add(m);return m};const pufA=mkPuff(A),pufB=mkPuff(B);

const M=new THREE.Matrix4(),Q=new THREE.Quaternion(),EU=new THREE.Euler(),Z0=new THREE.Matrix4().makeScale(0,0,0);
const put=(m,i,x,y,z,rx=0,ry=0,rz=0,s=1)=>{EU.set(rx,ry,rz);Q.setFromEuler(EU);m.setMatrixAt(i,M.compose(V(x,y,z),Q,V(s,s,s)))};
const clear=(m,a=0)=>{for(let i=a;i<m.count;i++)m.setMatrixAt(i,Z0);m.instanceMatrix.needsUpdate=true};
function puffs(m,t,list,col){m.material.color.set(col||'#fff4e4');let n=0;for(const [t0,x,y,z,r,sz,cnt=26] of list){const k=(t-t0)/.55;if(k<=0||k>=1)continue;for(let i=0;i<cnt&&n<240;i++){const a=i/cnt*6.283+rnd(i+t0)*.5,d=r*(.75+out3(k)*(.5+.6*rnd(i+3)));const s=sz*.5*(.5+.8*rnd(i+8))*Math.sin(Math.PI*Math.pow(k,.45));put(m,n++,x+Math.cos(a)*d,y+s*.5+sz*k*rnd(i+4)*1.3,z+Math.sin(a)*d,0,0,0,Math.max(.001,s))}}clear(m,n)}

// ================= TIMELINE
const C={prove:4.14,b100:6.27,b10k:7.84,b1m:10.55,b100m:12.55,b1b:15.84,t1:21.8,t2:23.48,t2b:25.35,owe:28.35,up:31.3,jet:34.62,hero:35.72,share:36.3,baby:39.3,grew:42.02,who:45.93};
export const CUTS=C;
const cuts=Object.values(C);
const packT=[43.95,44.4,44.85].map((x,i)=>x+.12*0);
const hits=[ // camera shakes [t,amp]
 [C.b1m+1.25,.8],[S('b100m')+.12,1.3],[14.85,1.4],[S('b1b')+.05,.5],...[...Array(9)].map((_,i)=>[16.35+i*.1,.55]),[S('t1')+.42,1.6],[28.85,1.7],[35.78,1.5],[S('share')+1.0,.5],[40.75,.5],...packT.map((x,i)=>[x,.9+.3*i])];
const shake=t=>{let s=0;for(const [a,b] of hits){const k=t-a;if(k>=0&&k<.5)s+=b*Math.exp(-k*9)}return s};
const HUD=[[S('b100'),'$100'],[S('b10k'),'$10,000'],[S('b1m'),'$1,000,000'],[S('b100m'),'$100,000,000'],[S('b1b'),'$1,000,000,000'],[S('t1')+.4,'$1,000,000,000,000']];
const ambient=(t)=>TM.amp[Math.min(TM.amp.length-1,Math.floor(t*30))]||0;
function amp(t){for(const p of TM.ph)if(t>=p.s-.03&&t<=p.e+.03)return clamp(ambient(t)*1.05);return 0}
const setCam=(p,l,f,r=0,sh=0,t=0)=>{const d=p.distanceTo(l),k=d*.0045*sh;cam.position.copy(p).add(V(Math.sin(t*71)*k+Math.sin(t*1.3)*d*.0025,Math.cos(t*83)*k*1.4+Math.sin(t*1.7)*d*.002,0));cam.fov=f;cam.up.set(Math.sin(r),Math.cos(r),0);cam.lookAt(l);cam.near=Math.max(.05,d*.02);cam.far=B.visible?9000:3000;cam.updateProjectionMatrix();cam.updateMatrixWorld()};
const L3=(a,b,k)=>a.clone().lerp(b,k);
const proj=v=>{const q=v.clone().project(cam);return[(q.x*.5+.5)*W,(-q.y*.5+.5)*H]};
let post=[]; // 2D callouts

function studio(t){
 const a=amp(t);for(const o of[baby.g,hero,plinth,pg,ph,ps,cone,spotG,...packs,...pals,...stackS])o.visible=false;host.g.visible=true;host.g.position.set(0,0,0);host.g.rotation.set(0,0,0);host.beard.visible=false;
 clear(bills);clear(straps);let puf=[];rimL.intensity=1.5;rimR.intensity=1.2;key.intensity=2.2;A.environmentIntensity=.34;let bg=['#6a5cff','#2b1a8f'];const sh=shake(t);let hk,ho={},c;
 if(t<C.b100){const k=prog(t,C.prove,C.b100);bg=['#7a5cff','#2d1590'];setKey(90);
  hk=[[C.prove,'hips','sly'],[C.prove+.55,'point','sly'],[5.35,'cheer','happy']];c=[V(lerp(26,6,out3(k)),52,lerp(150,122,out3(k))),V(0,46,0),34,lerp(.09,0,out3(k))];
 }else if(t<C.b10k){const k=t-S('b100');bg=['#25b7ff','#0b3fb8'];setKey(70);hk=[[C.b100,'present','happy']];
  hero.visible=true;const e=back(prog(t,C.b100,C.b100+.55));const camP=V(0,54,lerp(112,104,prog(t,C.b100,C.b10k)));const from=V(20,44,12),to=V(.6,50.6,72);hero.position.lerpVectors(from,to,e);hero.rotation.set(1.18+Math.sin(t*3)*.08,(1-e)*9+Math.sin(t*2.2)*.22,Math.sin(t*2.7)*.06);
  const p=hero.geometry.attributes.position;for(let i=0;i<p.count;i++)p.setY(i,hero0[i*3+1]+Math.sin(hero0[i*3]*.75+t*7)*.22);p.needsUpdate=true;hero.geometry.computeVertexNormals();
  c=[camP,V(0,51,0),32];
 }else if(t<C.b1m){bg=['#ff5fa2','#9a1467'];setKey(34,0,34);key.position.y+=36;const u=prog(t,C.b10k+.05,C.b10k+.95);hk=[[C.b10k,'hold','happy'],[8.9,'shock','shock']];ho={nod:.12};
  const by=46.5;const sz0=50;const n=Math.floor(u*70);for(let i=0;i<70;i++){const s=i/70*.8,k=prog(u,s,s+.2);if(k<=0||k>=1)continue;const e=in3(k);put(bills,i,lerp((rnd(i)-.5)*34,0,e),lerp(by+22,by+ST*s,e),lerp(sz0+(rnd(i+4)-.5)*20,sz0,e),lerp(rnd(i)*6,0,e),lerp(rnd(i+1)*5,0,e),lerp(rnd(i+2)*4,0,e))}bills.instanceMatrix.needsUpdate=true;
  const g0=prog(u,.02,.95);const pop=u>=1?1+.22*Math.exp(-(t-C.b10k-.95)*8)*Math.cos((t-C.b10k-.95)*26):1;if(g0>0){EU.set(0,Math.sin(t*1.2)*.28-.1,0);Q.setFromEuler(EU);straps.setMatrixAt(0,M.compose(V(0,by+ST*g0/2,sz0),Q,V(pop,Math.max(.02,g0)*pop,pop)));straps.instanceMatrix.needsUpdate=true}
  const z=io(prog(t,8.75,9.35));c=[V(lerp(3,1.5,z),lerp(57,49.4,z),lerp(106,83,z)),V(lerp(0,.8,z),lerp(50,48.4,z),lerp(18,sz0,z)),lerp(35,31,z)];
  if(t>9.3)post.push(['dim',V(3.3,by,sz0+1.3),V(3.3,by+ST,sz0+1.3),'0.43 in',back(prog(t,9.3,9.7))]);
 }else if(t<C.b100m){bg=['#ffb12e','#e0420f'];setKey(75);plinth.visible=true;plinth.position.set(17,0,8);host.g.position.set(-15,0,0);const t0=C.b1m;hk=[[t0,'present','happy'],[t0+1.2,'cheer','happy']];ho={turn:t<t0+1.2?.35:0,look:.6};
  const pt=t0+1.22;for(let i=0;i<100;i++){const la=Math.floor(i/4),k=prog(t,t0+la*.022,t0+la*.022+.26);if(k<=0||t>pt+.06)continue;const x=(i%2-.5)*6.2,z=(Math.floor(i/2)%2-.5)*2.66,e=in3(k);put(straps,i,17+x,30+ST*(la+.5)+(1-e)*36,8+z,(1-e)*2,(1-e)*3,0)}straps.instanceMatrix.needsUpdate=true;
  const p=packs[0];if(t>pt-.28){p.visible=true;const k=prog(t,pt-.28,pt);const q=Math.max(0,t-pt);const sq=Math.exp(-q*9)*Math.cos(q*24)*(t>pt?.2:0);p.position.set(17,30+(1-in3(k))*60,8);p.scale.set(1+sq*.7,1-sq,1+sq*.7);p.rotation.set(0,-.25+(1-k)*2,0)}
  puf.push([pt,17,30,8,13,3.2]);const k=prog(t,t0,C.b100m);c=[V(lerp(-10,16,io(k)),62,lerp(196,172,io(k))),V(2,44,0),33];if(t>pt+.15)post.push(['tag',V(17,50,8),'22 LBS',back(prog(t,pt+.15,pt+.5))]);
 }else if(t<C.b1b){bg=['#1fd1b8','#07606e'];setKey(110);const t0=S('b100m')+.12;const p=pals[0];p.visible=true;const k=prog(t,t0-.3,t0);const h2=14.85;const lift=t>14.35?Math.sin(Math.PI*prog(t,14.4,h2))*26:0;const q=t>=h2?t-h2:Math.max(0,t-t0);const sq=(t>t0&&(t<14.4||t>h2))?Math.exp(-q*10)*Math.cos(q*26)*.09:0;p.position.set(15,(1-in3(k))*140+lift,-8);p.scale.set(1+sq,1-sq,1+sq);p.rotation.y=-.42+lift*.002;
  const jmp=Math.max(0,Math.sin(Math.PI*prog(t,t0,t0+.4)))*9+Math.max(0,Math.sin(Math.PI*prog(t,h2,h2+.45)))*15;host.g.position.set(-20,jmp,34);hk=[[C.b100m,'idle',''],[t0,'shock','shock'],[t0+.8,'present','happy'],[14.35,'shock','shock'],[15.3,'think','flat']];ho={turn:.2,look:.7};
  puf.push([t0,15,0,-8,34,8],[h2,15,0,-8,34,10,40]);const z=prog(t,C.b100m,C.b1b);c=[V(lerp(-30,16,io(z)),lerp(56,72,z),lerp(272,250,z)),V(-1,40,0),33];
  if(t>13.6&&t<14.35)post.push(['tag',V(15,50,0),'10,000 STRAPS',back(prog(t,13.6,13.9))]);if(t>h2)post.push(['tag',V(15,50,0),'1,000 KG',back(prog(t,h2,h2+.3))]);
 }else if(t<C.t1){bg=['#4b7bff','#1a1fae'];setKey(230,0,-40);const t0=S('b1b');
  for(let i=0;i<10;i++){const cx=(i%2-.5)*50+(i%2?6:-6),cz=-Math.floor(i/2)*56-10;const ti=i<1?C.b1b:16.35+(i-1)*.1;const k=i<1?1:prog(t,ti-.26,ti);const p=pals[i];p.visible=k>0;const q=Math.max(0,t-ti),sq=i&&k>=1?Math.exp(-q*11)*Math.cos(q*28)*.1:0;p.position.set(cx,(1-in3(k))*170,cz);p.scale.set(1+sq,1-sq,1+sq);p.rotation.y=0;if(i&&t<18)puf.push([ti,cx,0,cz,30,8,12])}
  const old=prog(t,18.6,21.2);host.g.position.set(0,0,46);hk=[[C.b1b,'shock','shock'],[17.6,'toss','happy'],[19.6,'toss','flat'],[20.9,'shrug','sad']];host.beard.visible=old>.02;host.beard.scale.set(1,lerp(.25,1.55,old),1);host.beard.position.y=lerp(.25,.42,old)*(old>0?1:0);ho={squash:old*.35,nod:old*.12};
  if(t>17.7&&t<21)for(let i=0;i<42;i++){const ts=17.7+i*.078,k=(t-ts)/.75;if(k<=0||k>=1)continue;const sd=1;put(straps,i,20+k*70*sd,60+k*70-k*k*95,58+k*(20+rnd(i)*40),k*9,k*6,rnd(i)*6)}straps.instanceMatrix.needsUpdate=true;
  const z=io(prog(t,C.b1b,17.4)),z2=io(prog(t,17.5,21.6));c=[V(lerp(60,lerp(10,-14,z2),z),lerp(120,lerp(118,72,z2),z),lerp(260,lerp(420,222,z2),z)),V(0,lerp(36,lerp(24,44,z2),z),lerp(0,lerp(-60,20,z2),z)),30];
 }else if(t<C.t2){bg=['#1b1240','#05030f'];setKey(70);key.intensity=t<S('t1')+.4?1.6:3;A.environmentIntensity=.12;rimL.intensity=1.6;cone.visible=spotG.visible=true;cone.material.uniforms.o.value=t<S('t1')-.02?0:1;spotG.visible=t>=S('t1')-.02;hk=[[C.t1,'idle','flat'],[S('t1')+.4,'shock','shock']];ho={look:0};
  const k=prog(t,C.t1,C.t2),pu=out3(prog(t,S('t1')+.4,S('t1')+.7));c=[V(0,lerp(62,50,k),lerp(170,150,k)-pu*28),V(0,lerp(46,48,pu),0),32,pu*.03];
 }else if(t<C.baby){bg=['#9b5cff','#3d0f8f'];setKey(70);hk=[[C.share,'idle',''],[S('share')+.7,'lift','shock'],[38.2,'lift','flat']];const t0=S('share')+1;const G=stackS[0];G.visible=t>t0-.45;const gx=0,gy=43.6,gz=20;G.children.forEach((m,i)=>{const k=prog(t,t0-.4+i*.045,t0-.2+i*.045);m.visible=k>0;const hgt=i<11?1:.94;m.position.set((rnd(i)-.5)*.25,ST*(i+.5)+(1-in3(k))*22,(rnd(i+3)-.5)*.2);m.rotation.y=(rnd(i+9)-.5)*.06+(1-k)*3;m.scale.y=hgt});G.position.set(gx,gy,gz);G.rotation.y=Math.sin(t*1.4)*.18;ho={nod:.12};
  const z=io(prog(t,C.share,38.2));c=[V(lerp(-24,7,z),lerp(60,55,z),lerp(150,104,z)),V(0,lerp(50,52,z),6),32];if(t>38)post.push(['dim',V(3.6,gy,21.3),V(3.6,gy+5.13,21.3),'5.1 in',back(prog(t,38,38.35))]);
 }else if(t<C.grew){bg=['#ff7a59','#a61e4d'];setKey(170,0,-50);rimL.intensity=.5;rimR.intensity=.4;baby.g.visible=true;baby.g.position.set(11,0,24);host.g.position.set(-14,0,6);pg.visible=ph.visible=ps.visible=true;
  for(let i=0;i<pawnN;i++){const r=Math.floor(i/21),q=i%21-10;const x=q*27+(r%2)*13,z=-75-r*36;const k=back(prog(t,C.baby+.1+r*.04,C.baby+.4+r*.04));const jy=Math.max(0,Math.sin(t*7+rnd(i)*6))*2.5;put(pg,i,x,18*k+jy,z,0,0,0,Math.max(.001,k));put(ph,i,x,47*k+jy,z,0,0,0,Math.max(.001,k));put(ps,i,x+1,2.6,z+13,0,(rnd(i)-.5)*.6,0,Math.max(.001,k))}for(const m of[pg,ph,ps])m.instanceMatrix.needsUpdate=true;
  const tb=40.75;for(const [G,x,z,t1] of[[stackS[0],-14,24,0],[stackS[1],11,36,tb]]){G.visible=t>t1-.22;const k=t1?prog(t,t1-.22,t1):1;G.position.set(x,(1-in3(k))*40,z);G.rotation.y=-.2;G.children.forEach((m,i)=>{m.visible=true;m.position.set(0,ST*(i+.5),0);m.rotation.y=(rnd(i+9)-.5)*.08})}puf.push([tb,11,0,36,5,1.8,16]);
  baby.update(t,[[C.baby,'idle',''],[tb,'shock','shock']],0,{turn:-.05,nod:t>tb?.28:0});hk=[[C.baby,'hips',''],[S('baby')+.2,'presentL','happy'],[tb,'presentL','flat'],[41.3,'shrug','sad']];ho={turn:t>tb?.5:0,look:t>tb?.8:0};
  const z=io(prog(t,40.2,41.2));c=[V(lerp(-8,14,z),lerp(86,34,z),lerp(214,134,z)),V(lerp(0,4,z),lerp(42,27,z),lerp(-40,18,z)),lerp(38,32,z)];
 }else{const last=t>=C.who;bg=last?['#7a5cff','#2d1590']:['#ff3d5a','#7d0a2e'];setKey(95);baby.g.visible=true;baby.g.position.set(20,0,20);
  packT.forEach((pt,i)=>{const p=packs[i];const pos=[[-27,0,6],[27,0,-14],[0,64.5,0]][i];const k=prog(t,pt-.24,pt);if(k<=0)return;p.visible=true;const q=Math.max(0,t-pt),sq=k>=1?Math.exp(-q*9)*Math.cos(q*24)*.2:0;const onHead=i===2;p.position.set(pos[0],(onHead?pos[1]-(k>=1?sq*5:0):pos[1])+(1-in3(k))*70,pos[2]);p.scale.set(1.05+sq*.7,1.05-sq,1.05+sq*.7);p.rotation.set(0,[.4,-.3,.1][i]+(1-k)*2,onHead?Math.sin(t*2.1)*.05:0);if(i<2)puf.push([pt,pos[0],0,pos[2],11,3.5,18])});
  const sqh=t>packT[2]?Math.exp(-(t-packT[2])*7)*1.1:0;ho={squash:sqh,look:t<packT[1]+.2&&t>packT[0]?(t<packT[1]?-1:1):0};
  hk=[[C.grew,'up',''],[packT[0],'shock','shock'],[packT[2]+.35,'idle','flat'],[C.who+.1,'shrug','flat'],[47.35,'point','sly']];baby.update(t,[[C.grew,'idle',''],[packT[1],'shock','shock'],[C.who+.1,'idle',''],[47.35,'point','']],0,{turn:-.15});
  const k=prog(t,C.grew,C.who),z=out3(prog(t,C.who,C.who+1.4)),z3=in3(prog(t,48.1,total));c=last?[V(6,lerp(50,44,z),lerp(168,146,z)-z3*60),V(5,lerp(52,50,z),0),34]:[V(lerp(16,-6,k),lerp(48,54,k),lerp(196,184,k)),V(2,51,0),35];}
 host.update(t,hk,a,ho);puffs(pufA,t,puf,bg[0]);
 setCam(c[0],c[1],c[2],c[3]||0,sh,t);return bg}

export function level(t){if(t<C.prove)return lerp(18,186,Math.pow(prog(t,.1,C.prove-.35),1.25));if(t<C.t2b)return L1*io(prog(t,C.t2+.3,C.t2b+.1))*.55;
 if(t<C.owe){return lerp(L1*.22,L1,io(prog(t,C.t2b,27.05)))}
 if(t<C.jet){if(t<29.05)return L1;const n=1+40*Math.pow(prog(t,29.05,34.6),1.35)*.76;const f=n%1,b=Math.floor(n);return L1*(b+out3(clamp(f*1.5)))}
 if(t<C.hero)return lerp(204,236,io(prog(t,C.jet,35.6)));return FULL}
function field(t){const h=level(t);setSlab(h);J.visible=t<C.prove||t>=C.owe;J.position.set(0,0,0);J.rotation.set(0,0,0);holo.visible=holoP.visible=false;fhost.g.visible=false;POLES.forEach(p=>p[2].visible=p[3].visible=!((t>=C.owe&&t<C.jet||t>=C.hero||t<C.prove)&&p[1]>0));clear(loose);clear(fly);let puf=[];const sh=shake(t);let c;sun.intensity=2.5;
 const drift=(n,f)=>{for(let i=0;i<n;i++)f(i);fly.instanceMatrix.needsUpdate=true};
 if(t<C.prove){setSun(330,0,90,0);const k=prog(t,0,C.prove),su=out3(prog(t,S('hook2')-.05,S('hook2')+.35));J.rotation.y=2.55;c=[V(lerp(210,120,io(k))-su*20,lerp(365,300,k)-su*15,lerp(560,470,io(k))-su*70),V(0,lerp(118,172,io(k))+su*14,0),42,lerp(.05,-.03,k)];
  drift(300,i=>{const a=rnd(i)*6.283,r=30+rnd(i+1)*190,y=h+((rnd(i+2)*140+t*(22+30*rnd(i+3)))%140);put(fly,i,Math.cos(a+t*.3)*r,y,Math.sin(a+t*.3)*r*.6,t*3+i,t*2+i,i,.75)});
 }else if(t<C.t2b){setSun(330);const k=io(prog(t,C.t2,C.t2b));c=[V(lerp(-520,-395,k),lerp(520,330,k),lerp(-90,40,k)),V(lerp(0,-20,k),0,0),40,lerp(-.12,.04,k)];fhost.g.visible=true;fhost.g.position.set(0,0,0);fhost.g.scale.setScalar(1);
  drift(400,i=>{const k=((rnd(i)+t*.9)%1);put(fly,i,(rnd(i+1)-.5)*350,h+(1-k)*230,(rnd(i+2)-.5)*150,t*5+i,t*3+i,i,.9)});
 }else if(t<C.owe){setSun(26,0,h*.8,0);const sink=in3(prog(t,27.85,C.owe))*1.9;fhost.g.visible=true;fhost.g.position.set(0,-sink,0);fhost.g.scale.setScalar(1);
  fhost.update(t,[[C.t2b,'shock','shock'],[26.75,'wave','flat']],amp(t),{look:0,nod:-.12,arm:t>26.75?2.1:0});
  const k=prog(t,C.t2b,C.owe);c=[V(lerp(-2.5,1.6,io(k)),lerp(6.6,9.3,io(prog(t,C.t2b,26.8))),lerp(14.5,11.5,k)),V(0,lerp(3.9,7.1,io(prog(t,C.t2b,27))),0),35];
  for(let i=0;i<420;i++){const a=rnd(i)*6.283,r=.75+Math.pow(rnd(i+1),.7)*17;const b=Math.sin(t*6+i)*.09*(1-prog(t,26.7,27.2));put(loose,i,Math.cos(a)*r,h+.0+rnd(i+6)*.12+b,Math.sin(a)*r,(rnd(i+2)-.5)*1.1,rnd(i+3)*6,(rnd(i+4)-.5)*1.1)}loose.instanceMatrix.needsUpdate=true;
  drift(120,i=>{const k=((rnd(i)+t*.55)%1);put(fly,i,(rnd(i+1)-.5)*22,h+(1-k)*14,(rnd(i+2)-.6)*20,t*4+i,t*3+i,i,1/12)});
  if(h>L1-.05&&t>26.75)post.push(['tag',V(-1.9,L1+.1,.4),'6.9 FT DEEP',back(prog(t,26.8,27.1))]);
 }else if(t<C.jet){setSun(360,0,110,0);const jt=28.85;const k=prog(t,C.owe,jt);J.position.y=(1-in3(k))*420;J.rotation.y=2.55+(1-k)*2;puf.push([jt,0,L1,0,22,13,44]);
  const z=io(prog(t,28.9,34.4)),ang=lerp(1.2,.72,z),R=lerp(610,960,z);c=[V(Math.sin(ang)*R,lerp(300,390,z),Math.cos(ang)*R),V(0,lerp(95,140,z),0),lerp(38,42,z)];
  const hv=prog(t,S('up')+.7,S('up')+1.0);if(hv>0){const fl=(t<S('up')+1.15&&Math.floor(t*30)%4<2)?.3:1;holo.visible=holoP.visible=true;holo.material.opacity=fl;holoP.material.opacity=.13*fl;}
  drift(260,i=>{const a=rnd(i)*6.283,r=120+rnd(i+1)*190,y=((rnd(i+2)*360-t*60)%360+360)%360;put(fly,i,Math.cos(a+t*.2)*r,y,Math.sin(a+t*.2)*r*.7,t*4+i,t*2+i,i,1)});
  if(hv>0)post.push(['ruler',V(181,0,-81),V(181,FULL,-81),h,hv]);
 }else if(t<C.hero){setSun(60,0,h,20);J.visible=true;fhost.g.visible=true;fhost.g.position.set(-2.1,h,30);fhost.g.scale.setScalar(1.0);const k=prog(t,C.jet,C.hero);
  fhost.update(t,[[C.jet,'idle','flat'],[C.jet+.35,'wave','sad']],amp(t),{turn:0});c=[V(lerp(-3,0,k),h+5.2,lerp(64,58,k)),V(0,h+4.9,0),lerp(27,25,k)];J.position.set(5,0,-26);J.rotation.y=2.3;
  for(let i=0;i<420;i++){const x=(rnd(i)-.5)*56,z=(rnd(i+1)-.5)*70+14;put(loose,i,x,h+rnd(i+6)*.1,z,(rnd(i+2)-.5)*.9,rnd(i+3)*6,(rnd(i+4)-.5)*.9)}loose.instanceMatrix.needsUpdate=true;
  drift(160,i=>{const k=((rnd(i)+t*.5)%1);put(fly,i,(rnd(i+1)-.5)*60,h+(1-k)*30,(rnd(i+2)-.5)*70,t*4+i,t*3+i,i,1/12)});
 }else{setSun(380,0,130,0);const k=prog(t,C.hero,C.share);c=[V(620,lerp(330,300,k),lerp(790,740,out3(k))),V(0,135,0),43,.02];drift(500,i=>{const a=rnd(i)*6.283,r=60+rnd(i+1)*150+k*220,y=FULL+30-k*130*rnd(i+4)+rnd(i+2)*60+k*60;put(fly,i,Math.cos(a)*r,y,Math.sin(a)*r,t*5+i,t*3+i,i,1.2)})}
 puffs(pufB,t,puf);setCam(c[0],c[1],c[2],c[3]||0,sh,t)}

// ================= 2D
const F=(s,w=800)=>g.font=`${w} ${s}px Pop`;
function paintBG(bg,t,dark){const q=g.createRadialGradient(W/2,H*.46,80,W/2,H*.5,H*.72);q.addColorStop(0,bg[0]);q.addColorStop(1,bg[1]);g.fillStyle=q;g.fillRect(0,0,W,H);if(dark)return;g.save();g.translate(W/2,H*.46);g.rotate(t*.12);g.fillStyle='rgba(255,255,255,.055)';for(let i=0;i<14;i++){g.beginPath();g.moveTo(0,0);const a=i/14*6.283;g.lineTo(Math.cos(a)*2200,Math.sin(a)*2200);g.lineTo(Math.cos(a+.224)*2200,Math.sin(a+.224)*2200);g.fill()}g.restore();
 g.strokeStyle='rgba(255,255,255,.10)';for(let i=0;i<9;i++){const x=rnd(i+3)*W,y=((rnd(i+7)*2300-t*(40+50*rnd(i)))%2300+2300)%2300-190,s=60+rnd(i+11)*90;g.lineWidth=s*.34;g.beginPath();g.ellipse(x,y,s*.62,s,.2,0,7);g.stroke()}
 const f=g.createLinearGradient(0,H*.62,0,H);f.addColorStop(0,'rgba(0,0,0,0)');f.addColorStop(1,'rgba(0,0,0,.28)');g.fillStyle=f;g.fillRect(0,0,W,H)}
function bigText(s,x,y,size,fill='#fff',stroke='#120a2e',sw=.17){F(size);g.textAlign='center';g.textBaseline='middle';g.lineJoin='round';g.lineWidth=size*sw;g.strokeStyle=stroke;g.save();g.shadowColor='rgba(0,0,0,.45)';g.shadowBlur=0;g.shadowOffsetY=size*.07;g.strokeText(s,x,y);g.restore();g.fillStyle=fill;g.fillText(s,x,y)}
function caps(t){const p=TM.ph.find((p,i)=>t>=p.s-.04&&t<(TM.ph[i+1]?Math.min(TM.ph[i+1].s-.04,p.e+.5):p.e+1.6));if(!p)return;
 if(!p.w){let em=false;p.w=p.cap.split(' ').map(w=>{const st=w.startsWith('*');if(st)em=true;const r={w:w.replace(/\*/g,''),em};if(w.endsWith('*'))em=false;return r});const len=p.w.reduce((a,b)=>a+b.w.length+1.5,0);let q=0;for(const w of p.w){w.t=p.s+(p.e-p.s)*q/len;q+=w.w.length+1.5}
  p.ch=[];let cur=[],n=0;for(const w of p.w){if(cur.length&&(n+w.w.length>15||cur.length>=4)){p.ch.push(cur);cur=[];n=0}cur.push(w);n+=w.w.length+1}p.ch.push(cur)}
 let ci=0;for(let i=0;i<p.ch.length;i++)if(t>=p.ch[i][0].t-.04)ci=i;const ch=p.ch[ci];const base=92;let sz=base;const ws=()=>ch.map(w=>{F(w.em?sz*1.16:sz);return g.measureText((w.em?w.w.toUpperCase():w.w)).width});let w=ws(),sp=()=>sz*.27,tot=()=>w.reduce((a,b)=>a+b,0)+sp()*(ch.length-1);while(tot()>930){sz*=.95;w=ws()}
 let x=W/2-tot()/2;const y=t>=C.grew-.05?1225:1392;ch.forEach((q,i)=>{const k=back(prog(t,q.t-.04,q.t+.14));if(k>0){g.save();g.translate(x+w[i]/2,y);g.scale(.55+.45*k,.55+.45*k);g.rotate(q.em?-.025:0);g.globalAlpha=clamp(k*2);bigText(q.em?q.w.toUpperCase():q.w,0,0,q.em?sz*1.16:sz,q.em?'#ffe03d':'#fff');g.restore()}x+=w[i]+sp()})}
function hud(t){let i=-1;HUD.forEach((h,k)=>{if(t>=h[0]-.02)i=k});if(i<0||t>=C.t2)return;const [t0,s]=HUD[i],prev=i?HUD[i-1][1]:'';let size=190;F(size);while(g.measureText(s).width>950){size*=.96;F(size)}
 const cs=[...s],w=cs.map(c=>g.measureText(c).width),tw=w.reduce((a,b)=>a+b,0);let x=W/2-tw/2;const zs=cs.length,nw=zs-prev.length;const y=330;
 cs.forEach((c,j)=>{const isNew=j>=prev.length||!prev;const d=isNew?(j-prev.length)*.045:0;const k=isNew?back(prog(t,t0+d,t0+d+.24)):1;F(size);if(k>0){g.save();g.translate(x+w[j]/2,y-(1-Math.min(1,k))*120);const sc=isNew?lerp(2.2,1,Math.min(1,k))*(k>1?k:1):1;g.scale(sc,sc);g.globalAlpha=clamp(k*1.6);bigText(c,0,0,size,isNew&&t<t0+.7&&prev?'#ffe03d':'#fff','#120a2e',.16);g.restore()}x+=w[j]});
}
function plaque(txt,x,y,k,size=54,bg='#ffe03d',fg='#1a1033'){if(k<=0)return;F(size);const w=g.measureText(txt).width+size*1.1,h=size*1.7;g.save();g.translate(x,y);g.scale(k,k);g.fillStyle='rgba(0,0,0,.35)';g.beginPath();g.roundRect(-w/2,-h/2+9,w,h,h*.32);g.fill();g.fillStyle=bg;g.beginPath();g.roundRect(-w/2,-h/2,w,h,h*.32);g.fill();g.fillStyle=fg;g.textAlign='center';g.textBaseline='middle';g.fillText(txt,0,size*.06);g.restore()}
const cx=(x,m=230)=>clamp(x,m,W-m);
function callouts(t){for(const c of post){if(c[0]==='tag'){const [x,y]=proj(c[1]);const px=cx(x),py=y-92;g.strokeStyle='#ffe03d';g.lineWidth=7;g.beginPath();g.moveTo(x,y-6);g.lineTo(px,py);g.stroke();plaque(c[2],px,py-20,c[3],58)}
  if(c[0]==='dim'){const a=proj(c[1]),b=proj(c[2]),k=c[4],x=Math.max(a[0],b[0])+26;g.strokeStyle='#ffe03d';g.lineWidth=9;g.lineCap='round';g.beginPath();g.moveTo(x-14,a[1]);g.lineTo(x+18,a[1]);g.moveTo(x-14,b[1]);g.lineTo(x+18,b[1]);g.moveTo(x+2,a[1]);g.lineTo(x+2,lerp(a[1],b[1],Math.min(1,k)));g.stroke();plaque(c[3],Math.min(x+150,W-150),(a[1]+b[1])/2,k,58)}
  if(c[0]==='ruler'){const n=6;const [x0]=proj(c[1]);g.strokeStyle='#fff';g.lineCap='round';for(let i=0;i<=5;i++){const ft=i*50;if(!ft)continue;const [x,y]=proj(V(c[1].x,ft,c[1].z));const on=c[3]>=ft;g.strokeStyle=on?'#ffe03d':'rgba(255,255,255,.8)';g.lineWidth=7;g.beginPath();g.moveTo(x,y);g.lineTo(x+34*c[4],y);g.stroke();F(40);g.textAlign='left';g.textBaseline='middle';g.lineWidth=9;g.strokeStyle='#120a2e';if(x+130<W){g.strokeText(ft,x+46,y);g.fillStyle=on?'#ffe03d':'#fff';g.fillText(ft,x+46,y)}}
   const [tx,ty]=proj(V(0,FULL,81));plaque('280 FT',cx(tx)-150,ty+62,back(clamp(c[4])),66)}}}
const fmt=n=>'$'+Math.floor(n).toLocaleString('en-US');
function extra(t){
 if(t<C.prove){const k=1;bigText('$40.86 TRILLION',W/2,300,112,'#ffe03d');bigText('US DEBT, IN $100 BILLS',W/2,400,56,'#fff')}
 if(t>=17.7&&t<C.t1){const k=io(prog(t,17.9,21.3)),y=Math.floor(273*k);const pp=1+.12*Math.max(0,1-(t%.12)/.12)*(k<1?1:0);plaque('YEAR '+y,W/2,505,back(prog(t,17.7,18))*pp,80,'#fff')}
 if(t>=C.t2&&t<C.t2b)bigText('$1 TRILLION',W/2,310,140,'#ffe03d');
 if(t>=C.owe&&t<C.jet){const n=Math.min(41,Math.max(1,Math.ceil(level(t)/L1-.02)));bigText(t<29.05?'$1 TRILLION':'$40.86 TRILLION',W/2,300,112,'#ffe03d');if(t>=29.05)plaque('LAYER '+n+' OF 41',W/2,425,back(prog(t,29.05,29.35))*(1+.1*Math.max(0,1-((level(t)/L1)%1)*4)),58,'#fff')}
 if(t>=C.jet&&t<C.share){bigText('$40.86 TRILLION',W/2,300,112,'#ffe03d')}
 if(t>=C.share&&t<C.baby){bigText('YOUR SHARE',W/2,250,74);const k=out3(prog(t,S('share')+.8,38.2));bigText(fmt(119365*k),W/2,375,170,'#ffe03d')}
 if(t>=C.baby&&t<C.grew){bigText('PER PERSON',W/2,250,74);bigText('$119,365',W/2,375,150,'#ffe03d')}
 if(t>=C.who)plaque('Follow @the_real.number',W/2,1345,back(prog(t,46.9,47.25)),52,'#ffe03d');else if(t>=C.grew){const s=fmt(DEBT+PERSEC*t);let z=104;F(z);while(g.measureText(s).width>960){z*=.97;F(z)}bigText('US DEBT, STILL COUNTING',W/2,235,48);bigText(s,W/2,330,z,'#fff');const pp=1+.05*Math.exp(-((t*4)%1)*6);if(t<C.who){g.save();g.translate(W/2,452);g.scale(pp,pp);plaque('+'+fmt(PERSEC*t)+' since you hit play',0,0,back(prog(t,42.4,42.75)),46,'#ff3d5a','#fff');g.restore()}}
}
export function draw(t){post=[];const inB=t<C.prove||(t>=C.t2&&t<C.share);A.visible=!inB;B.visible=inB;let bg;if(inB)field(t);else bg=studio(t);
 rdr.render(inB?B:A,cam);g.globalAlpha=1;g.globalCompositeOperation='source-over';if(inB){g.fillStyle='#000';g.fillRect(0,0,W,H)}else paintBG(bg,t,t>=C.t1&&t<C.t2);g.drawImage(rdr.domElement,0,0);
 // bloom
 sg.globalCompositeOperation='source-over';sg.filter='brightness(.6) contrast(4) blur(5px)';sg.drawImage(out,0,0,small.width,small.height);sg.filter='none';g.globalCompositeOperation='lighter';g.globalAlpha=.22;g.imageSmoothingQuality='high';g.drawImage(small,0,0,W,H);g.globalAlpha=1;g.globalCompositeOperation='source-over';
 // transition zoom blur
 for(const c of cuts){const d=t-c;if(d>-.1&&d<.14){const s=(d<0?prog(d,-.1,0):1-prog(d,0,.14));cg.drawImage(out,0,0);for(let i=1;i<=7;i++){const z=1+s*.06*i;g.globalAlpha=.42*(1-i/9);g.drawImage(copy,W/2-W*z/2,H/2-H*z/2,W*z,H*z)}g.globalAlpha=s*s*.35;g.fillStyle='#fff';g.fillRect(0,0,W,H);g.globalAlpha=1}}
 for(const h of[S('t1')+.4,C.hero+.05,28.85]){const d=t-h;if(d>=0&&d<.16){g.globalAlpha=.6*(1-d/.16);g.fillStyle='#fff';g.fillRect(0,0,W,H);g.globalAlpha=1}}
 const v=g.createRadialGradient(W/2,H/2,H*.36,W/2,H/2,H*.66);v.addColorStop(0,'rgba(0,0,0,0)');v.addColorStop(1,'rgba(5,0,25,.42)');g.fillStyle=v;g.fillRect(0,0,W,H);
 if(window.COVER){bigText('$40.86 TRILLION',W/2,1130,112,'#ffe03d');bigText('IN CASH LOOKS',W/2,1262,92,'#fff');bigText('LIKE THIS',W/2,1382,120,'#fff');return}callouts(t);hud(t);extra(t);caps(t)}
window.frame=async(t)=>{const a=performance.now();draw(t);const d=g.getImageData(0,0,W,H).data;await fetch('/frame',{method:'POST',body:d});return performance.now()-a};
window.ready=true;
