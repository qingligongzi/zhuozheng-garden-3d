import {breezeGLSL} from './air-motion.js';
import {receiveGLSL} from './irradiance.js';
import * as T from 'three';
import {air,climateGLSL} from './sky.js';
export const settings=[
 ['梅雨清晨','湿石 · 薄雾 · 雨滴',0,2],
 ['春日下午','新绿 · 斑驳日影',2,0],
 ['盛夏正午','荷塘 · 浓荫',1,0],
 ['秋日黄昏','红枫 · 斜阳 · 落叶',3,0],
 ['冬日初雪','雪瓦 · 疏枝 · 静水',1,1],
 ['蓝调傍晚','暮蓝 · 亭中暖灯',4,0],
 ['月夜','月光 · 窗影 · 倒映',2,0]
];
export function lighting(k){
 const a=air;a.season.value=k;
 if(k===0){a.haze.value=.016;a.skyRGB.value.multiplyScalar(1.04)}
 if(k===1)a.sunRGB.value.multiplyScalar(1.28);
 if(k===2){a.sunRGB.value.multiplyScalar(1.34);a.skyRGB.value.multiplyScalar(.906);a.sunBlur.value=.75}
 if(k===3){a.sunRGB.value.set(2.57,1.177,.364);a.skyRGB.value.set(.656,.619,.607);a.windScale.value=.52}
 if(k===4){a.windScale.value=.038;a.moisture.value=0;a.haze.value=.012;a.skyRGB.value.set(.896,1.03,1.21)}
 if(k===5){a.skyRGB.value.set(.227,.357,.59);a.horizon.value.set(.601,.642,.821);a.windScale.value=.38}
 if(k===6){
   a.sunVector.value.set(-.423,.903,.411).normalize();
   a.sunRGB.value.set(.229,.354,.59);a.skyRGB.value.set(.133,.196,.334);
   a.zenith.value.set(.073,.141,.268);a.horizon.value.set(.213,.327,.501);
   a.windScale.value=.28;a.sunBlur.value=.72;a.haze.value=.0035;a.afternoon.value=0;
 }
}
export function showSeason(scene,k){
 const lotus=[0,2,5].includes(k);
 for(const o of scene.children){
   if(o.userData.show)o.visible=o.userData.show.includes(k);
   if(/^树叶/.test(o.name))o.visible=k!==4;
   if(/^(鸢尾|花心)/.test(o.name))o.visible=k===0||k===1||k===2;
   if(o.userData.stalks)o.geometry.setDrawRange(0,lotus?Infinity:o.userData.stalks);
   if(/^(莲蓬|菡萏|花蕊|荷叶|荷脉|荷梗)/.test(o.name))o.visible=lotus;
   if(/^(落叶|枯叶)/.test(o.name))o.visible=k!==4;
 }
}
const V=T.Vector3,tau=Math.PI*2,Z=new V(0,0,1);
export function install(scene,clock,gain,common,shadeVP,sunlightMap,clipFloor){

 let seed=64301;
 const R=()=>((seed=Math.imul(seed,1664525)+1013904223>>>0)/4294967296),j=()=>R()-.5;
 let pts=[],tint=[],idx=[];
 const point=(p,c,f=1)=>{pts.push(p.x,p.y,p.z);tint.push(c[0]*f,c[1]*f,c[2]*f);return pts.length/3-1};
 function stick(a,b,w,r,c,n=5){
   const d=b.clone().sub(a).normalize(),u=d.clone().cross(Math.abs(d.z)>.95?new V(1,0,0):Z).normalize(),v=u.clone().cross(d);
   const s=pts.length/3;
   for(let k=0;k<n;k++){
     const t=k*tau/n,m=u.clone().multiplyScalar(Math.cos(t)).addScaledVector(v,Math.sin(t));
     point(a.clone().addScaledVector(m,w),c);point(b.clone().addScaledVector(m,r),c);
     let x=s+2*k,y=s+2*((k+1)%n);idx.push(x,y,x+1,x+1,y,y+1)
   }
 }
 function batch(name,show,glow=false){
   let g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(pts,3));g.setAttribute('hue',new T.Float32BufferAttribute(tint,3));g.setIndex(idx);
   const mode=name==='池边竹'?'BAMBOO':'MAPLE';
   const m=new T.ShaderMaterial({defines:{[mode]:1},side:T.DoubleSide,uniforms:{...air,clock,gain,shadeVP,sunlightMap,clipFloor},
    vertexShader:'uniform float windScale;'+breezeGLSL+`attribute vec3 hue; varying vec3 vW,col;
    void main(){
       col=hue;vW=position;
       #ifdef BAMBOO
       float flex=smoothstep(-.53,4.20,position.z);
       vW+=swayAt(position,.241*flex,.2*sin(position.x));
       vW.z+=.032*flex*windScale*windGain*sin(position.y*3.1+position.x*2.74+position.z*4.2-breezeTime*5.4);
       #else
       float flex=smoothstep(.04,3.7,position.z);
       vW+=swayAt(position,.144*flex,.0);
       if(position.z< -1.38)vW.z+=pondHeight(position.xy,breezeTime);
       #endif
       gl_Position=projectionMatrix*viewMatrix*vec4(vW,1.);
    }`,
    fragmentShader:common+receiveGLSL+`uniform float clipFloor; varying vec3 col;
    void main(){
     if(vW.z< -1.425||clipFloor>.5&&vW.z<clipHeight+.004)discard;
     vec3 n=normalize(cross(dFdx(vW),dFdy(vW)));
     float nl=dot(n,sunVector);
     float lit=sunAt(vW,n*sign(nl),abs(nl),.7);
     vec3 through=season==3.?vec3(1.32,.65,.24):vec3(.84,1.16,.38);
     float viewCos=max(0.,dot(normalize(vW-cameraPosition),sunVector));
     vec3 back=through*max(.0,-nl)*(.83+.75*pow(viewCos,5.));
     vec3 c=col*(skyRGB*(.791+.314*n.z)+radianceField(vW+.214*n).rgb+sunRGB*(.152+max(nl,0.)*1.39+back)*lit);
     `+(glow?'c=col;':'')+`
     gl_FragColor=vec4(film(atmosphere(c,normalize(vW-cameraPosition),distance(vW,cameraPosition))),1.);
    }`});
   const o=new T.Mesh(g,m);o.name=name;o.userData.show=show;scene.add(o);
   pts=[];tint=[];idx=[]
 }
 // A cluster of seven pointed lobes with a folded midrib and toothed tips.
 function maple(p,r,angle,slope){
   let t=R(),c=t<.27?[.63,.111+.11*t,.009]:[.24+t*.29,.009+t*.033,.004];
   let u=new V(Math.cos(angle),Math.sin(angle),0),v=new V(-u.y,u.x,0);
   const z=point(p,c,.641);
   for(let k=-3;k<=3;k++){
     let length=r*(1.02-.068*Math.abs(k)-.032*k*k+.123*j()),a=k*.602+.052*j();
     let mid=p.clone().addScaledVector(u,Math.cos(a)*length).addScaledVector(v,Math.sin(a)*length);mid.z+=length*slope*Math.cos(a);
     let along=v.clone().multiplyScalar(Math.cos(a)).addScaledVector(u,-Math.sin(a));
     let peak=point(mid,c,1.36),center=p.clone().lerp(mid,.51);center.z+=.07*length;
     let vein=point(center,c,1.069);
     for(let h of [-1,1]){
       let l=point(p.clone().lerp(mid,.327).addScaledVector(along,h*length*.144),c,.75+.37*R());
       let m=point(p.clone().lerp(mid,.588).addScaledVector(along,h*length*.138),c,.88+.32*R());
       idx.push(z,l,vein,l,m,vein,vein,m,peak)
     }
   }
 }
 const wood=[.065,.034,.016];
 function twig(a,d,r,order){
   const end=a.clone().add(d);stick(a,end,r,r*.57,wood);
   if(order){
     for(let k=0;k<4;k++){
       const at=a.clone().lerp(end,.4+.195*k);
       let v=d.clone().multiplyScalar(.51).add(new V(j(),j(),j()*.693).multiplyScalar(d.length()*.89));
       twig(at,v,r*.578,order-1)
     }
   }else for(let i=0;i<11;i++){
     const at=end.clone().add(new V(.438*j(),.48*j(),.27*j()));
     stick(end,at,.0017,.00076,wood,3);
     for(let z=0;z<3;z++)maple(at,.053+.064*R(),2.09*z+R(),-.65+1.13*R())
   }
 }
 // Keep season-specific foliage out of the pavilion's line of sight.
 for(const [a,d] of [[[-8.75,-6.6,1.88],[1.11,.14,1.36]],[[5.2,-7.65,1.19],[-.34,-.386,1.36]],[[9.52,3.68,1.67],[-1.092,-.71,1.046]],[[17,4.93,1.6],[.33,.55,1.89]],[[32.81,11.264,1.73],[-.55,-.66,1.55]],[[48.46,16.4,1.45],[.27,-.41,1.89]],[[44.32,30.52,1.07],[.61,.29,2.03]]]){
   let stem=new V(...a);stick(new V(a[0]-.39,a[1]+.2,-.78),stem,.078,.046,wood,9);
   twig(stem,new V(...d),.043,3);
 }
 for(let i=0;i<925;i++){
   let p=i<140?new V(6.9*j(),-10.6+3.851*R(),-.492):i<284?new V(5.98*j()*2,6.26+2.516*j(),.006):new V(-9.51+18.83*R(),8.31+7.42*R(),-1.415);
   if(i>479){
     let x=8.5+R()*30.59,w=(x-8.2)/31,a=w*Math.PI;
     let y=6.54+2.61*w*w*(3-2*w)+(.68*Math.sin(2*a)-.25*Math.sin(4*a))*Math.sin(a)**2;
     p.set(x,y+.983*j(),-.439)
   }
   maple(p,.032+.059*R(),R()*tau,.04*j())
 }
 batch('鸡爪槭',[3]);
 // Bamboo casts actual leaf shadows into the same depth atlas as the roofs.
 for(let i=0;i<24;i++){
   const a=i>=13?new V(-8.19+.53*j(),-1.36+1.28*j(),-.59):new V(8.513+.63*j(),1.43+1.74*j(),-.62);
   let d=new V(.174*j()-.039,.113*j(),.183+.116*R()),c=[.084,.119,.021];
   if(i>=13){d.z*=1.49;d.x+=.046}
   const w=.009+.012*R();
   for(let k=0;k<13;k++){
      let b=a.clone().add(d);stick(a,b,w,w*.964,c);stick(b,b.clone().addScaledVector(d,-.031),w*1.14,w*1.18,[.154,.177,.078]);
      a.copy(b);d.x+=.012*j()-.00088;
      if(k<4||R()<.332)continue;
      let tip=b.clone().add(new V(1.49*j(),.88*j(),.086+.46*R()));
      stick(b,tip,.005,.0019,c);
      for(let l=0;l<22;l++){
        let root=b.clone().lerp(tip,.28+.86*R()),end=root.clone().add(new V(.47*j()+.15*(tip.x-b.x),.293*j(),-.083+.311*j()));
        let middle=root.clone().lerp(end,.489);middle.z+=.047;
        let side=new V(.032*j(),.034*j(),.016*j()),paint=[.019+.041*R(),.049+.096*R(),.011];
        let s=point(root,paint,.614);point(middle.clone().add(side),paint);point(middle.clone().sub(side),paint,.789);point(end,paint,1.28);
        idx.push(s,s+1,s+2,s+1,s+2,s+3)
      }
   }
 }
 batch('池边竹',[0,1,2,3,4,5,6]);
 const g=new T.BufferGeometry(),snow=[];
 for(let i=0;i<5400;i++)snow.push(-15+30*R(),-15+30*R(),R());
 g.setAttribute('position',new T.Float32BufferAttribute(snow,3));
 const flurries=new T.Points(g,new T.ShaderMaterial({uniforms:{...air,clock},transparent:true,depthWrite:false,
 vertexShader:`uniform float clock;varying vec3 at;varying float strength;
 void main(){
   float speed=.053+.046*fract(73.3*position.z);
   at=vec3(cameraPosition.xy+mod(position.xy-cameraPosition.xy+15.,30.)-15.,-1.42+11.5*fract(position.z-clock*speed));
   at.xy+=vec2(.105*at.z+.29*sin(clock*1.041+position.y),.198*cos(position.x+clock*.851));
   float d=distance(cameraPosition,at);strength=.75*smoothstep(.322,1.14,d)*(1.-smoothstep(9.,19.,d));
   gl_Position=projectionMatrix*viewMatrix*vec4(at,1.);
   gl_PointSize=clamp((7.+11.*fract(399.*position.z))/max(.2,d),1.34,14.);
 }`,fragmentShader:climateGLSL+`varying vec3 at;varying float strength;
 void main(){if(at.z<roof(at.xy))discard;gl_FragColor=vec4(.976,.982,1.,strength*(1.-smoothstep(.034,.5,length(gl_PointCoord-.5))));}`}));
 flurries.frustumCulled=false;flurries.userData={show:[4],noSun:true};scene.add(flurries);
}
