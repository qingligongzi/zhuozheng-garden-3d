// One travelling gust field shared by the grove, pond, and shadow passes.
export const breezeGLSL=`
uniform float breezeTime,windGain;
uniform sampler2D terrain;
vec4 landscape(vec2 xy){return textureLod(terrain,(xy+vec2(76.,54.))/144.,0.);}
float gustAt(vec2 p,float t){
 // Advect broad fronts and smaller cross-stream eddies at different speeds.
 vec2 q=p-vec2(2.06,.83)*t;
 vec2 e=p-vec2(1.23,.43)*t;
 float front=sin(dot(q,vec2(.376,.142))+.71*sin(.28*q.y-.22*q.x));
 float band=sin(dot(q,vec2(.264,-.376))-.16*t+.65*cos(.42*e.x));
 float pulse=sin(dot(e,vec2(.674,.44))+.53*sin(.68*e.y));
 return max(.16,.67+.245*front+.16*band+.115*pulse+.13*front*band);
}
vec3 swayAt(vec3 p,float flexibility,float phase){
 vec4 env=landscape(p.xy);
 float wake=env.b-.5;
 float freeWind=smoothstep(1.,8.4,p.z);
 float shelter=mix(.14+.86*env.g,1.,freeWind);
 float lag=.093*max(0.,p.z)+.32*(1.-shelter);
 float t=breezeTime-lag;
 float w=gustAt(p.xy,t);
 float heading=.378+.161*sin(.374*t+.117*p.y)+wake*1.78*(1.-freeWind);
 vec2 dir=vec2(cos(heading),sin(heading));
 float theta=1.53*t+dot(p.xy,vec2(-.39,-.174))+phase;
 float bend=.22+.53*sin(theta+.34*sin(t*.73+phase))+.16*sin(theta*1.59+.64*p.z);
 float flutter=sin(3.41*t-dot(p.xy,vec2(.65,.51))+phase);
 float flex=flexibility*windScale*windGain*shelter*w;
 vec2 dx=dir*(bend+.136*flutter)+vec2(-dir.y,dir.x)*(.195*sin(theta*.84+.32*p.z)+wake*.47*flutter);
 return vec3(dx,-.165*dot(dx,dx)+.061*flutter)*flex;
}
float waterWind(vec2 p){return (.42+.58*landscape(p).g)*windScale*windGain;}
float pondHeight(vec2 p,float t){
 return waterWind(p)*(.007*sin(dot(p,vec2(2.11,.81))-4.712*t)
        +.0043*sin(dot(p,vec2(1.16,2.67))-5.344*t+.7)
        +.0026*sin(dot(p,vec2(3.86,-2.35))-6.66*t+1.5));
}
vec2 pondGradient(vec2 p,float t){
 float w=gustAt(p,t);
 return vec2(2.11,.81)*.007*cos(dot(p,vec2(2.11,.81))-4.712*t)
       +vec2(1.16,2.67)*.0043*cos(dot(p,vec2(1.16,2.67))-5.344*t+.7)
       +vec2(3.86,-2.35)*.0026*cos(dot(p,vec2(3.86,-2.35))-6.66*t+1.5)
       -vec2(.01754,.00661)*cos(dot(p,vec2(8.84,3.21))-9.61*t+1.6*w)*w;
}
`;

// Each petiole, blade, bud and flower uses the same plant anchor. The
// disjoint enclosing disks let us look it up without duplicating geometry.
export function rootIndex(plants,T){
 const bins=new Map();
 for(const a of plants){
    const [x,y,r]=a;
    for(let i=Math.floor(x-r-.002);i<=Math.floor(x+r+.002);i++)
     for(let j=Math.floor(y-r-.002);j<=Math.floor(y+r+.002);j++){
      const id=i+j*256;if(!bins.has(id))bins.set(id,[]);bins.get(id).push(a)
     }
 }
 return g=>{
  const p=g.attributes.position.array,data=new Float32Array(p.length);
  for(let k=0;k<p.length;k+=3){
    const x=p[k],y=p[k+1],arr=bins.get(Math.floor(x)+256*Math.floor(y));
    let found=false;
    if(arr)for(const a of arr){
      if((a[0]-x)**2+(a[1]-y)**2>(a[2]+.001)**2)continue;
      data[k]=a[0];data[k+1]=a[1];data[k+2]=a[7];found=true;break;
    }
    if(!found)throw Error('Unassigned lotus vertex '+k);
  }
  g.setAttribute('rootXYZ',new T.BufferAttribute(data,3))
 }
}

// Near directional shadow camera. Snapshot a limited footprint of the
// moving scene, reusing colour-pass deformation and alpha-cutout UVs.
export function shadowPatch(T,air){
 const cam=new T.OrthographicCamera(-14,14,14,-14,.15,116);
 const n=1024,depth=new T.DepthTexture(n,n,T.UnsignedIntType);
 depth.compareFunction=T.LessEqualCompare;depth.magFilter=depth.minFilter=T.LinearFilter;
 const surface=new T.WebGLRenderTarget(n,n,{depthTexture:depth,depthBuffer:true});
 const flat=new T.MeshDepthMaterial({colorWrite:false,side:T.DoubleSide});
 const casts=new WeakMap();
 const mid=new T.Vector3(),goal=mid.clone(),look=mid.clone();
 let last=-100;
 air.nearShade={value:depth};air.nearVP={value:new T.Matrix4()};air.patchOn={value:0};
 function caster(m){
   const f=m.defines||{};
   if(!(f.AQUATIC||f.BREEZE||f.SCAN&&!f.ROCK||f.BAMBOO||f.MAPLE||f.TWIG))return flat;
   if(!casts.has(m)){
     const mask=f.SCAN?'varying vec2 scanned; uniform sampler2D paint;':'';
     const cutoff=f.SCAN?'if(texture2D(paint,scanned).a<.41)discard;':'';
     casts.set(m,new T.ShaderMaterial({uniforms:m.uniforms,defines:f,vertexShader:m.vertexShader,
       fragmentShader:mask+'void main(){'+cutoff+'gl_FragColor=vec4(1.);}',colorWrite:false,side:T.DoubleSide}));
   }
   return casts.get(m)
 }
 return function update(renderer,scene,view,trim,t,quality,sunChanged){
   if(air.sunRGB.value.x<.01){air.patchOn.value=0;last=-100;return}
   view.getWorldDirection(look);look.z=0;
   goal.copy(view.position).addScaledVector(look,6.4);goal.z=Math.round(goal.z);
   if(!sunChanged&&t-last<[.089,.061,.29][quality]&&goal.distanceToSquared(mid)<12)return;
   // Keep light projection fixed as the camera turns in place.
   if(sunChanged||last<0||goal.distanceToSquared(mid)>11){
     mid.copy(goal);
     // Quantise the two light-space axes so camera pans preserve shadow texels.
     const forward=air.sunVector.value;
     const right=new T.Vector3(-forward.y,forward.x,0).normalize();
     const up=new T.Vector3().crossVectors(forward,right);
     for(const axis of [right,up]){
       const pos=mid.dot(axis);mid.addScaledVector(axis,Math.round(pos*n/28)*28/n-pos);
     }
   }
   cam.up.set(0,0,1);cam.position.copy(mid).addScaledVector(air.sunVector.value,52);
   cam.lookAt(mid);cam.updateMatrixWorld();
   air.nearVP.value.multiplyMatrices(cam.projectionMatrix,cam.matrixWorldInverse);
   const saved=[];
   for(const o of scene.children){
     if(!o.visible)continue;
     saved.push([o,o.material]);
     if(o.userData.noSun||o.isPoints||o.isLine||o.geometry?.type==='SphereGeometry'||o.userData.pond)o.visible=false;
     else o.material=caster(o.material)
   }
   try{
     trim(cam);renderer.setRenderTarget(surface);renderer.render(scene,cam);
   }finally{
     renderer.setRenderTarget(null);
     for(const [o,m] of saved){o.visible=true;o.material=m}
   }
   last=t;air.patchOn.value=1
 }
}
