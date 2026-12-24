import * as T from 'three';
import {RoundedBoxGeometry} from 'three/addons/geometries/RoundedBoxGeometry.js';
import {mergeGeometries} from 'three/addons/utils/BufferGeometryUtils.js';
// X-frame indoor quad: LiDAR on top, stereo camera at the front, ducted rotors. Units: 1 = body length.
export function materials(){return{
  shell:new T.MeshPhysicalMaterial({color:0x17191d,roughness:.38,metalness:.25,clearcoat:.7,clearcoatRoughness:.25}),
  carbon:new T.MeshStandardMaterial({color:0x0c0d0f,roughness:.5,metalness:.4}),
  metal:new T.MeshStandardMaterial({color:0xb9bec6,roughness:.28,metalness:1}),
  copper:new T.MeshStandardMaterial({color:0xb8622d,roughness:.35,metalness:1}),
  prop:new T.MeshStandardMaterial({color:0x202328,roughness:.45,metalness:.1,side:T.DoubleSide}),
  glass:new T.MeshPhysicalMaterial({color:0x05070a,roughness:.06,metalness:.2,clearcoat:1}),
  accent:new T.MeshStandardMaterial({color:0xff4a1f,emissive:0xff4a1f,emissiveIntensity:.9,roughness:.5}),
  blur:new T.MeshBasicMaterial({color:0xaab4c4,transparent:true,opacity:.07,side:T.DoubleSide,depthWrite:false})}}
function blade(){const g=new T.BufferGeometry(),p=[],ix=[],n=18;for(let i=0;i<=n;i++){const t=i/n,r=.045+t*.335,c=(.018+.05*Math.sin(Math.min(1,t*1.5+.15)*Math.PI*.62))*(t>.93?(1-t)/.07*.8+.2:1),a=.5*(1-t)+.12;for(const s of[-1,-.3,.4,1]){const q=s*c*.62;p.push(r,Math.sin(a)*q+(1-s*s)*.006,Math.cos(a)*q)}}
 for(let i=0;i<n;i++)for(let j=0;j<3;j++){const a=i*4+j;ix.push(a,a+4,a+1,a+1,a+4,a+5)}g.setAttribute('position',new T.Float32BufferAttribute(p,3));g.setIndex(ix);g.computeVertexNormals();return g}
export function drone(m=materials(),{guards=true}={}){
  const root=new T.Group(),parts={};const part=n=>parts[n]=root.add(Object.assign(new T.Group(),{name:n})).children.at(-1);
  const add=(g,geo,mat,x=0,y=0,z=0,rx=0,ry=0,rz=0)=>{const o=new T.Mesh(geo,mat);o.position.set(x,y,z);o.rotation.set(rx,ry,rz);o.castShadow=o.receiveShadow=true;g.add(o);return o};
  const cyl=(a,b,h,s=40)=>new T.CylinderGeometry(a,b,h,s);
  // frame: bottom plate, arms, legs
  const f=part('frame');add(f,new RoundedBoxGeometry(.5,.035,.72,4,.016),m.carbon,0,-.085,0);
  const arms=[[1,1],[-1,1],[1,-1],[-1,-1]],A=.62;
  for(const[x,z]of arms){const ang=Math.atan2(z,x),L=Math.hypot(A,A);
    const a=add(f,new RoundedBoxGeometry(L-.2,.05,.075,4,.02),m.carbon,x*(A/2+.09),-.045,z*(A/2+.09),0,-ang,0);
    add(f,cyl(.052,.052,.085),m.metal,x*.215,-.045,z*.215);add(f,cyl(.034,.034,.1),m.carbon,x*.215,-.045,z*.215);
    add(f,cyl(.018,.012,.24,16),m.carbon,x*A,-.2,z*A);add(f,new T.SphereGeometry(.024,16,12),m.accent,x*A,-.32,z*A)}
  // battery
  const b=part('battery');add(b,new RoundedBoxGeometry(.27,.115,.46,5,.022),m.shell,0,-.17,-.03);add(b,new RoundedBoxGeometry(.274,.022,.3,2,.004),m.accent,0,-.17,-.03);
  // electronics board
  const e=part('brain');add(e,new RoundedBoxGeometry(.38,.014,.52,2,.004),m.carbon,0,-.045,0);
  for(const[x,z,w,d,h]of[[0,.02,.15,.15,.03],[-.12,.16,.07,.09,.022],[.12,.16,.06,.06,.018],[.12,-.13,.08,.12,.02],[-.11,-.15,.09,.05,.026]])add(e,new RoundedBoxGeometry(w,h,d,2,.004),m.metal,x,-.038+h/2,z);
  // canopy
  const c=part('canopy');const pts=[];const s=new T.Shape();const W=.235,D=.37,R=.13;s.moveTo(-W+R,-D);s.lineTo(W-R,-D);s.quadraticCurveTo(W,-D,W,-D+R);s.lineTo(W*.86,D-R);s.quadraticCurveTo(W*.8,D,W*.8-R*.8,D);s.lineTo(-W*.8+R*.8,D);s.quadraticCurveTo(-W*.8,D,-W*.86,D-R);s.lineTo(-W,-D+R);s.quadraticCurveTo(-W,-D,-W+R,-D);
  const sh=new T.ExtrudeGeometry(s,{depth:.045,bevelEnabled:true,bevelThickness:.062,bevelSize:.052,bevelSegments:10,curveSegments:20});sh.rotateX(-Math.PI/2);sh.scale(1,1,-1);sh.computeVertexNormals();{const ix=sh.index;}
  const cm=m.shell.clone();cm.side=T.DoubleSide;add(c,sh,cm,0,.01,0);parts.canopy.userData.mat=cm;
  for(const x of[-1,1])add(c,new RoundedBoxGeometry(.012,.02,.3,2,.004),m.accent,x*.283,.028,-.05);
  for(let i=0;i<5;i++)add(c,new RoundedBoxGeometry(.13,.008,.012,2,.003),m.carbon,0,.119,-.2-i*.03);
  // lidar
  const l=part('lidar');add(l,cyl(.105,.115,.03),m.metal,0,.13,.08);add(l,cyl(.098,.098,.075,64),m.glass,0,.182,.08);add(l,cyl(.1,.1,.007,64),m.accent,0,.186,.08);add(l,cyl(.09,.101,.024,64),m.shell,0,.231,.08);
  // camera
  const k=part('camera');add(k,new RoundedBoxGeometry(.3,.095,.09,5,.035),m.shell,0,-.005,.445);
  for(const x of[-.085,.085]){add(k,cyl(.036,.036,.03),m.metal,x,-.005,.487,Math.PI/2);add(k,new T.SphereGeometry(.031,24,16),m.glass,x,-.005,.492)}add(k,cyl(.011,.011,.02,16),m.accent,0,-.005,.488,Math.PI/2);
  // rotors
  const ro=part('rotors');parts.props=[];const bl=blade(),b2=bl.clone().rotateY(Math.PI);
  for(const[i,[x,z]]of arms.entries()){const g=new T.Group();g.position.set(x*A,0,z*A);ro.add(g);
    add(g,cyl(.062,.066,.03),m.carbon,0,-.01,0);add(g,cyl(.055,.055,.03),m.copper,0,.018,0);add(g,cyl(.064,.064,.042),m.metal,0,.052,0);add(g,cyl(.02,.028,.03,20),m.carbon,0,.088,0);
    const p=new T.Group();p.position.y=.094;g.add(p);add(p,bl,m.prop);add(p,b2,m.prop);p.rotation.y=i*.9+.5;p.userData.dir=(x*z>0?1:-1);parts.props.push(p);
    const d=new T.Mesh(new T.CircleGeometry(.375,64),m.blur);d.rotation.x=-Math.PI/2;d.position.y=.096;g.add(d);
    if(guards){const t=new T.TorusGeometry(.41,.0135,14,96);t.scale(1,1,1.9);add(g,t,m.shell,0,.085,0,Math.PI/2);for(let q=0;q<3;q++){const an=q*2.094+Math.atan2(z,x)+Math.PI;add(g,new RoundedBoxGeometry(.33,.012,.016,2,.004),m.carbon,Math.cos(an)*.235,.03,Math.sin(an)*.235,0,-an,0)}}}
  for(const x of[-1,1]){add(c,cyl(.007,.009,.2,12),m.carbon,x*.13,.13,-.37,-.5,0,x*.25)}
  root.userData=parts;return root}
