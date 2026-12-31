// All radiance values are in the exposure range of the interactive camera.
// They describe plausible relative conditions, not ephemeris measurements.
import * as T from 'three';
export const day=[
 ['清晨',[.957,-.123,.338],[1.29,.837,.481],[.665,.785,.92],[.66,.788,.902],[1.084,.954,.825],.0094],
 ['正午',[.063,-.334,.941],[1.32,1.259,1.155],[.81,.924,1.06],[.527,.704,.919],[.939,1.011,1.098],.0022],
 ['午后',[-.63,-1.02,.61],[1,.849,.687],[1,1,1],[.674,.797,.933],[1.043,1.029,.99],.0041],
 ['斜阳',[-.955,-.091,.225],[1.69,.783,.305],[.56,.612,.716],[.508,.606,.79],[1.23,.805,.543],.0057],
 ['蓝调',[-.966,.143,-.124],[0,0,0],[.312,.435,.652],[.277,.408,.692],[.792,.754,.859],.0062]
];
export const weather=[
 ['晴间云',1,[1,1,1],0,0,0,.9,1],
 ['阴天',0,[1.115,1.126,1.134],.066,0,.0014,.668,2.4],
 ['细雨',0,[.877,.953,1.046],1,1,.0071,.589,2.5],
 ['雨后',.64,[1.054,1.102,1.096],.832,0,.0039,.434,1.5]
];
const v=x=>new T.Vector3(...x),u=value=>({value});
export const air={season:u(1),sunVector:u(v(day[2][1]).normalize()),sunRGB:u(v(day[2][2])),skyRGB:u(v([1,1,1])),zenith:u(v(day[2][4])),horizon:u(v(day[2][5])),moisture:u(0),shower:u(0),haze:u(.0041),windScale:u(.9),sunBlur:u(1),cloudiness:u(0),afternoon:u(1),solarGI:u(null),roofMap:u(null)};
export function setAir(i,j){
 const [,sun,direct,sky,up,edge,fog]=day[i];
 const [,strength,mul,wet,rain,mist,wind,soft]=weather[j];
 const cover=[.165,1,1,.663][j],t=air;
 t.sunVector.value.copy(v(sun).normalize());
 t.sunRGB.value.copy(v(direct)).multiplyScalar(strength);
 const mid=v([.879,.923,.955]).multiplyScalar([.89,1.14,1,.741,.348][i]);
 t.skyRGB.value.copy(v(sky)).lerp(mid,.513*cover).multiply(v(mul));
 const high=v([.813,.855,.89]).multiplyScalar([.915,1.064,1,.791,.55][i]);
 const low=v([.913,.947,.953]).multiplyScalar([.946,1.04,1,.887,.702][i]);
 t.zenith.value.copy(v(up)).lerp(high,cover).multiplyScalar(1-.015*rain);
 t.horizon.value.copy(v(edge)).lerp(low,.853*cover).multiplyScalar(1-.05*rain);
 t.haze.value=fog*(1.-cover*.397)+mist;
 t.sunBlur.value=soft;
 t.moisture.value=wet;t.shower.value=rain;t.windScale.value=wind;
 t.cloudiness.value=cover;t.afternoon.value=i===2?1:0;
}
export function loadVolumes(buffer){
 const block=160*160*48*4;
 if(buffer.byteLength!==block*5+2048*2048)throw Error("Lighting volume length");
 const layers=[];
 for(let i=0;i<5;i++){
    const vol=new T.Data3DTexture(new Uint8Array(buffer,block*i,block),160,160,48);
    vol.format=T.RGBAFormat;vol.minFilter=vol.magFilter=T.LinearFilter;
    vol.unpackAlignment=1;vol.needsUpdate=true;layers.push(vol)
 }
 const tex=new T.DataTexture(new Uint8Array(buffer,block*5),2048,2048,T.RedFormat);
 tex.minFilter=tex.magFilter=T.NearestFilter;tex.needsUpdate=true;air.roofMap.value=tex;
 return layers
}
export const climateGLSL=`
uniform vec3 sunVector,sunRGB,skyRGB,zenith,horizon;
uniform float season,moisture,shower,haze,windScale,sunBlur,cloudiness,afternoon;
uniform sampler2D roofMap;
float roof(vec2 xy){float z=texture2D(roofMap,(xy-vec2(-4.,18.))/144.+.50024414).r*10.625;return z<.1?-10.:z;}
float exposureToRain(vec3 p){
 vec2 dx=vec2(.146,.083);
 float top=p.z+.104;
 return .52*step(roof(p.xy),top)+.12*(step(roof(p.xy+dx),top)+step(roof(p.xy-dx),top)+step(roof(p.xy+vec2(-dx.y,dx.x)),top)+step(roof(p.xy+vec2(dx.y,-dx.x)),top));
}
vec3 atmosphere(vec3 c,vec3 dir,float dist){
 float forwardSun=pow(max(0.,dot(dir,sunVector)),7.);
 vec3 scatter=horizon*horizon*.383+vec3(1.,.82,.61)*sunRGB*forwardSun*.174;
 float density=haze*(.46+min(1.,haze*32.)*.319);
 float airDepth=max(0.,dist-2.65);
 return mix(c,scatter,1.-exp(-density*airDepth));
}
`;
export function rainMesh(clock){
 // Thin, world-space traces. The opaque scene depth occludes drops, including at the circular openings.
 let seed=16423;
 const rnd=()=>((seed=Math.imul(seed,1664525)+1013904223>>>0)/4294967296);
 const p=[],phase=[];
 for(let i=0;i<13700;i++){
    const x=31*rnd()-15.5,y=31*rnd()-15,z=rnd(),s=.74+.5*rnd();
    p.push(x,y,z,x,y,z);phase.push(s,0,s,1)
 }
 const g=new T.BufferGeometry();
 g.setAttribute('position',new T.Float32BufferAttribute(p,3));
 g.setAttribute('flight',new T.Float32BufferAttribute(phase,2));
 const m=new T.ShaderMaterial({uniforms:{...air,clock},transparent:true,depthWrite:false,depthTest:true,
 vertexShader:`uniform float clock;attribute vec2 flight;varying vec3 where;varying float opacity;
 void main(){
   float f=fract(position.z-clock*.567*flight.x);
   float z=-1.42+11.*f-flight.y*.079*flight.x;
   where=vec3(cameraPosition.xy+mod(position.xy-cameraPosition.xy+15.5,31.)-15.5-vec2(.048,.016)*z,z);
   float d=distance(where,cameraPosition);
   opacity=.195*(1.-smoothstep(4.,17.,d))*smoothstep(.82,2.8,d)*flight.x;
   gl_Position=projectionMatrix*viewMatrix*vec4(where,1.);
 }`,fragmentShader:climateGLSL+`
 varying vec3 where;varying float opacity;
 void main(){
    if(where.z<roof(where.xy)&&roof(where.xy)>.1)discard;
    gl_FragColor=vec4(.918*horizon,opacity);
 }`});
 const lines=new T.LineSegments(g,m);lines.frustumCulled=false;lines.renderOrder=15;lines.visible=false;
 return lines;
}
