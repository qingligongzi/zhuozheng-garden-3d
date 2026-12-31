// Atlas of 144 x 144 x 12 metre-sized probes. The emitting geometry is
// sampled from 50 cm slices. Only the transport is evaluated at run time.
export const receiveGLSL=`
uniform sampler2D gardenGI;
vec2 atlasUV(vec2 xy,float slice){
 return (clamp(xy+vec2(76.,54.),vec2(.5),vec2(143.5))+144.*vec2(mod(slice,4.),floor(slice*.25)))/vec2(576.,432.);
}
vec4 radianceField(vec3 p){
 float z=clamp(p.z+1.5,0.,10.999);
 vec4 q=mix(texture2D(gardenGI,atlasUV(p.xy,floor(z))),texture2D(gardenGI,atlasUV(p.xy,floor(z)+1.)),fract(z));
 return vec4(q.rgb*q.rgb,q.a);
}
`;
export function makeLighting(T,air,buffer,shadeVP,sunlightMap,clouds){
 const len=144*144*24*4;
 if(buffer.byteLength!==len+1152*1152*4)throw Error('invalid lighting grid');
 const terrain=new T.DataTexture(new Uint8Array(buffer,len),1152,1152);
 terrain.minFilter=terrain.magFilter=T.LinearFilter;terrain.needsUpdate=true;
 air.terrain={value:terrain};
 const cells=new T.Data3DTexture(new Uint8Array(buffer,0,len),144,144,24);
 cells.format=T.RGBAFormat;cells.needsUpdate=true;
 const target=()=>new T.WebGLRenderTarget(576,432,{depthBuffer:false});
 const emit=target(),frames=[target(),target()];
 let index=0,last=-10;
 air.gardenGI={value:frames[0].texture};
 const stage=new T.Scene(),camera=new T.OrthographicCamera(-1,1,1,-1,0,2);
 const uniforms={...air,cells:{value:cells},sunlightMap,shadeVP,previous:{value:null},sourceMap:{value:emit.texture},memory:{value:0}};
 const pass=fragmentShader=>new T.ShaderMaterial({uniforms,depthTest:false,depthWrite:false,
 vertexShader:'void main(){gl_Position=vec4(position.xy,0.,1.);}',fragmentShader});
 const grid=`
 vec3 probeCoord(){
    vec2 tile=floor(gl_FragCoord.xy/144.);
    return vec3(mod(gl_FragCoord.xy,144.)-vec2(76.,54.),tile.x+4.*tile.y-1.5);
 }
 `;
 const light=pass(grid+`
 uniform highp sampler3D cells;
 uniform highp sampler2DShadow sunlightMap,nearShade;
 uniform mat4 shadeVP,nearVP;
 uniform vec3 sunVector,sunRGB;
 uniform float breezeTime,patchOn,season;
 `+clouds+`
 float exposureAt(vec3 p){
   vec3 q=(shadeVP*vec4(p,1.)).xyz*.5+.5;
   float s=texture(sunlightMap,q);
   if(patchOn>.5){
     vec3 nearP=(nearVP*vec4(p,1.)).xyz*.5+.5;
     s=mix(s,texture(nearShade,nearP),1.-smoothstep(.35,.49,max(abs(nearP.x-.5),abs(nearP.y-.5))));
   }
   return s;
 }
 void main(){
    vec3 p=probeCoord();
    ivec3 cell=ivec3(p+vec3(76.,54.,2.));cell.z*=2;
    vec4 a=texelFetch(cells,cell,0),b=texelFetch(cells,cell+ivec3(0,0,1),0);
    float weight=a.a+b.a;
    if(weight<.01){gl_FragColor=vec4(0.);return;}
    vec3 albedo=(a.rgb*a.rgb*a.a+b.rgb*b.rgb*b.a)/weight;
    float cover=min(1.,weight);
    vec3 q=p+.51*sunVector;
    float light=.25*(exposureAt(q+vec3(.295,.22,.09))+exposureAt(q+vec3(.19,-.27,-.16))+
                      exposureAt(q+vec3(-.21,.31,-.07))+exposureAt(q+vec3(-.28,-.18,.2)));
    gl_FragColor=vec4(sqrt(clamp(albedo*sunRGB*light*passingLight(p)*cover,0.,1.)),cover);
 }`);
 const gather=pass(grid+receiveGLSL+`
 uniform sampler2D previous,sourceMap;
 uniform float memory;
 void main(){
   vec3 p=probeCoord();float slice=p.z+1.5;
   vec2 uv=gl_FragCoord.xy/vec2(576.,432.);
   vec3 flux=vec3(0.);float density=0.;
   // Two samples in each octant, reducing far light behind nearby solids.
   for(int i=0;i<8;i++){
     float theta=float(i)*.785398+.392699;
     vec2 offset=vec2(cos(theta),sin(theta));
     float dz=i%2==0?-1.:0.;
     vec2 first=atlasUV(p.xy+.88*offset,max(0.,slice+dz));
     vec4 a=texture2D(sourceMap,first);
     vec2 next=atlasUV(p.xy+2.26*offset,clamp(slice+dz*2.,0.,11.));
     vec4 b=texture2D(sourceMap,next);
     float through=.67*(1.-a.a);
     flux+=a.rgb*a.rgb+through*b.rgb*b.rgb;
     density+=a.a+through*b.a;
   }
   vec4 down=texture2D(sourceMap,atlasUV(p.xy,max(0.,slice-1.)));
   vec4 up=texture2D(sourceMap,atlasUV(p.xy,min(11.,slice+1.)));
   flux+=1.35*down.rgb*down.rgb+.55*up.rgb*up.rgb;
   vec4 outGI=vec4(sqrt(flux*.096),clamp(density*.125,0.,1.));
   gl_FragColor=mix(outGI,texture2D(previous,uv),memory);
 }`);
 const quad=new T.Mesh(new T.PlaneGeometry(2,2),light);quad.frustumCulled=false;stage.add(quad);
 return function update(renderer,time,quality,reset){
    const delta=time-last;
    if(!reset&&delta>=0&&delta<[.143,.102,.381][quality])return;
    uniforms.previous.value=frames[index].texture;
    uniforms.memory.value=reset||delta<=0?0:Math.exp(-delta/.226);
    index=1-index;
    quad.material=light;renderer.setRenderTarget(emit);renderer.render(stage,camera);
    quad.material=gather;renderer.setRenderTarget(frames[index]);renderer.render(stage,camera);
    air.gardenGI.value=frames[index].texture;renderer.setRenderTarget(null);
    last=time
 }
}
