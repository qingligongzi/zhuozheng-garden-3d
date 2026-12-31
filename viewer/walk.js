import {receiveGLSL,makeLighting} from './irradiance.js';
let updateGI;
import {breezeGLSL,rootIndex,shadowPatch} from './air-motion.js';
import {settings,lighting,install,showSeason} from './phenology.js';
import {day,weather,setAir,air,climateGLSL,loadVolumes,rainMesh} from './sky.js';
import * as T from 'three';
const $=id=>document.getElementById(id), on=(id,t,fn)=>$(id).addEventListener(t,fn), clamp=T.MathUtils.clamp,V=T.Vector3, rad=Math.PI/180;
const txt=id=>$(id).textContent, pics=JSON.parse(txt('photos')),css=document.documentElement.style;
const turn=(i,n)=>(i+n)%n;
async function resource(path) {
 const response=await fetch('assets/'+path);
 if(!response.ok) throw new Error('载入失败 '+path+' ('+response.status+')');
 return response;
}
async function inflate(id){
 const inline=$(id);
 const name=({geometry:'mesh',models:'scans',scatter:'climate'})[id]||id;
 const stream=inline ? new Blob([Uint8Array.from(atob(txt(id)),c=>c.charCodeAt(0))]).stream()
                     : (await resource(name+'.bin')).body;
 return new Response(stream.pipeThrough(new DecompressionStream('gzip'))).arrayBuffer();
}
async function metadata(id,file){
 if($(id))return;
 const el=document.createElement('script');
 el.id=id; el.type='text/plain'; el.textContent=await (await resource(file+'.json')).text();
 document.body.appendChild(el);
}
const scene=new T.Scene(),cam=new T.PerspectiveCamera(52,1,.113,186);
cam.up.set(0,0,1);scene.background=new T.Color(.89,.93,.98)
let renderer,water,ready=false,playing=false,active='home',dirty=true,previous=0,drag=null,joy=null,yaw=0,pitch=0,lens=27,now=0,ev=0,tx=0,ty=0,speed=0,step=0,baseZ=2.03,levelZ=2.03,crouch=false,current=0,paused=false,photoIndex=0,exhibit=false;
let exposure={value:1},time={value:0},refM={value:new T.Matrix4()},shade={value:0};
air.breezeTime=time;air.windGain={value:1};let targetGain=1;
const impulses=Array.from({length:4},()=>new T.Vector4(0,0,-20,0));
let impulseID=0;
air.impulses={value:impulses};
const nearShadow=shadowPatch(T,air);
let sunChanged=true,mirrorAt=-100,climateTick=0,windMode=0;
const windModes=['自然风','阵风','微风','暂停'];
function cycleWind(){
 windMode=(windMode+1)%4;
 if(windMode!==3)targetGain=[1,1.49,.41][windMode];
 $('wind').textContent='动态 · '+windModes[windMode];$('wind').blur();
 climateTick=0;dirty=true;sunChanged=true;temporal.valid=false;
 tip(windMode===3?'环境动态已暂停　·　按逗号键继续':windModes[windMode]+'　·　按逗号键切换')
}
on('wind','click',cycleWind);
const lightTour=[
 [18,1,'见山楼 · 临水粉墙'],[20,1,'香洲 · 透叶逆光'],[3,2,'北月台 · 浮光荷影'],
 [21,3,'小飞虹 · 夕阳入廊'],[0,1,'远香堂 · 花窗树影'],[23,6,'小沧浪 · 月下水光']
];
let lightIndex=-1;
async function lightStop(first=false){
 if(loading)return;
 lightIndex=first?0:(lightIndex+1)%lightTour.length;
 const [pose,k,label]=lightTour[lightIndex];
 setHabitat(k);if(playing)jump(pose);else await start(pose);
 if(playing)tip(label+'　 '+(lightIndex+1)+' / '+lightTour.length+'　·　句点键换景')
}
on('lightWalk','click',()=>lightStop(true));
on('pondWalk','click',async()=>{
 if(loading)return;
 setHabitat(2);await start(3);
 if(playing)tip('北月台　·　轻点水面泛起涟漪，Q 看荷间')
});
let rt,reflection=cam.clone();
const floorHeight={value:0};air.clipHeight=floorHeight;
const floorVP={value:new T.Matrix4()},floorTexture={value:null},clipFloor={value:0},floorMix={value:0};
let floorRT;
let keys={},captures=[],solved=Array(13).fill(false);
const poses=JSON.parse(txt('spots'));
const titles='见山书斋 香洲茶室 笔砚书架 舱内木梯 拾级登舫 荷间 见山楼 香洲 小飞虹 小沧浪 爬山廊 藕香榭 香洲舫中 水阁北望 远香堂 北月台 南岸石径 梧竹幽居 待霜亭 雪香云蔚亭 荷风四面亭'.split(' ');
$('view').src=pics[0];$('cover').src=pics[7]
function resetKeys(){keys={};drag=null;joy=null;tx=0;ty=0;$('dot').style.transform='none'}
function change(where){active=where;playing=where==='play';resetKeys();document.body.dataset.mode=where;dirty=true;previous=0}
function home(){showMap(false);endTour();document.body.classList.remove('clean');$('clean').innerText='净屏';change('home')}
let loading=false,foreground=true;
async function start(i=0){
 if(!ready){
   if(loading)return;
   loading=true;
   $('enter').disabled=true;$('enter').textContent='载入园林…';
   try{await loadScene()}
   catch(err){window.errorDetail=String(err.stack);console.error(err);$('enter').disabled=false;$('enter').textContent='载入失败 · 检查网络及 WebGL 2 后重试';return}
   finally{loading=false}
   if(active!=='home')return;
 }
 change('play');if(i<0)compose();else jump(i)
}
function gallery(i=0,personal=false){endTour();exhibit=personal;photoIndex=turn(i,personal?captures.length:pics.length);$('view').src=personal?captures[photoIndex].url:pics[photoIndex];$('gt').textContent=personal?captures[photoIndex].label:titles[photoIndex];$('gi').textContent=(personal?'本次留影':'中园  /  实机图')+'　'+('0'+(photoIndex+1)).slice(-2)+'  /  '+(personal?captures.length:String(pics.length).padStart(2,'0'));$('exif').textContent=personal?captures[photoIndex].exif:'';if(active!=='gallery')paused=active==='play';change('gallery')}
function closeGallery(){change(paused?'play':'home')}
function next(i){gallery(photoIndex+i,exhibit)}
function save(){let a=document.createElement('a');a.download='中园_'+$('gt').innerText+(exhibit?'.png':'.jpg');a.href=$('view').src;a.click()}
on('enter','click',()=>start(0));on('album','click',()=>gallery());on('full','click',()=>gallery());on('toHome','click',home);on('gtClose','click',closeGallery);on('next','click',()=>next(1));on('prev','click',()=>next(-1));on('save','click',save)
on('shots','click',()=>captures.length?gallery(captures.length-1,true):tip('按空格或快门拍摄第一张照片'))
on('help','click',()=>{$('guide').showModal();resetKeys()});on('ok','click',()=>$('guide').close())
let note=0;
function tip(msg){$('msg').innerText=msg;$('msg').classList.add('seen');clearTimeout(note);note=setTimeout(()=>$('msg').classList.remove('seen'),2700)}
function updateLens(){lens=clamp(lens,20,85);cam.fov=2*Math.atan(18/(lens*Math.max(1.333,cam.aspect)))/rad;cam.updateProjectionMatrix();$('lens').textContent=Math.round(lens)+' mm';$('ev').textContent='EV '+(ev>0?'+':'')+ev.toFixed(2);exposure.value=Math.pow(2,ev);dirty=true}
function jump(i){temporal.valid=false;endTour();aperture(0);current=i;let [x,y,z,a,p,mm,n]=poses[i];cam.position.set(x,y,z);baseZ=levelZ=z;yaw=a*rad;pitch=(p+(i===0&&cam.aspect>1.6?.7:0))*rad;lens=(true)?mm*Math.min(1,1.48/cam.aspect):mm;step=speed=0;crouch=false;ev=0;updateLens();resetKeys();for(const [k,b] of [...$('places').children].entries())b.classList.toggle('sel',i===+b.dataset.pose);$('place').innerText=n;tip(n+'　·　拖动环视，滚轮变焦')}
poses.forEach((p,i)=>{if([1,4,5,10].includes(i))return;let b=document.createElement('button');b.dataset.pose=i;b.innerHTML='<small>'+(i<10?String((i+1)%10):({12:'J',14:'K',15:'B',18:'Y',20:'U',21:'I',23:'O',25:'N',29:'/',30:'X',31:'Z',32:'Q',33:'E'}[i]||''))+'</small>'+p[6];b.onclick=()=>jump(i);$('places').append(b)})
// The canvas covers the full CSS viewport. Spend pixels at the display's
// sampling rate first. Keep a bounded allocation on oversized displays.
const profiles=[
 {name:'清晰',dpr:2,rest:4850000,move:2350000,mirror:660},
 {name:'精细',dpr:2.5,rest:6500000,move:6500000,mirror:820},
 {name:'省电',dpr:1.28,rest:1590000,move:802000,mirror:470}
];
let quality=0;
try{const saved=localStorage.getItem('zy51.quality');if(['0','1','2'].includes(saved))quality=+saved}catch{}
function rasterRatio(w,h,dpr,moving){
 const q=profiles[quality];
 return Math.min(dpr,q.dpr,Math.sqrt((moving?q.move:q.rest)/w/h),8192/Math.max(w,h))
}
function applyRaster(fast){
 const w=Math.max(1,innerWidth),h=Math.max(1,innerHeight),q=profiles[quality];
 const d=rasterRatio(w,h,devicePixelRatio,fast);
 const size=renderer.getSize(new T.Vector2());
 if(size.x!==w||size.y!==h||Math.abs(renderer.getPixelRatio()-d)>1e-6){
   renderer.setDrawingBufferSize(w,h,d);
   temporal.valid=false;
 }
 const mh=Math.min(q.mirror,Math.ceil(h*d*.62),fast?430:Infinity);
 rt.setSize(Math.min(1580,Math.round(mh*w/h)),mh);
 $('quality').textContent='画质 · '+q.name;
 $('quality').title=$('canvas').width+' × '+$('canvas').height+'　点击切换画质';
 dirty=true;
}
function resize(){
 reduced=false;
 if(!renderer||!rt)return;
 applyRaster(false);cam.aspect=innerWidth/Math.max(1,innerHeight);updateLens()
}
function changeQuality(){
 if(!ready||filmExposure)return;
 quality=(quality+1)%profiles.length;
 try{localStorage.setItem('zy51.quality',String(quality))}catch{}
 reduced=false;temporal.valid=false;applyRaster(false);$('quality').blur();
 tip(profiles[quality].name+'　'+$('canvas').width+' × '+$('canvas').height+['　·　户外移动自适应','　·　固定分辨率','　·　降低负载'][quality])
}
on('quality','click',changeQuality)
const shadeVP={value:new T.Matrix4()},shadowDepth={value:null};
let shadowRT,skydome,rain,volumes,period,forecast,habitat=1;
function atmosphereLabel(){return settings[habitat][0]}
function setHabitat(k){
 const changed=k!==habitat;
 habitat=k;[, ,period,forecast]=settings[k];setAir(period,forecast);lighting(k);
 if(volumes){
   air.solarGI.value=volumes[habitat===6?4:1+Math.min(period,3)];
   if(changed){sunChanged=true;temporal.valid=false;showSeason(scene,k);shadeGarden()}
   rain.visible=forecast===2;
   dirty=true;
 }
 $('climate').textContent='七境 · '+atmosphereLabel()+' ⌄';
 for(let id of ['daytime','seasons'])Array.from($(id).children).forEach((b,i)=>b.setAttribute('aria-pressed',String(i===k)))
}
function compose(){jump([6,0,6,7,2,8,9][habitat]);}
function switchPanel(show){if(show)showMap(false);
 $('almanac').hidden=!show;$('climate').setAttribute('aria-expanded',String(show));
}
settings.forEach(([label,hint],i)=>{
 for(let id of ['daytime','seasons']){
    const b=document.createElement('button');
    b.innerHTML=id==='seasons'?label:'<span>0'+(i+1)+'</span><b>'+label+'</b><small>'+hint+'</small>';
    b.onclick=()=>{if(loading)return;endTour();setHabitat(i);b.blur();switchPanel(false);if(id==='seasons')start(-1);else if($('paired').checked)compose();else tip(label+'　·　'+hint)};
    $(id).append(b)
 }
});
on('climate','click',()=>{switchPanel($('almanac').hidden);$('climate').blur()});
on('restoreLight','click',()=>{compose();switchPanel(false);$('restoreLight').blur()});
on('doneLight','click',()=>switchPanel(false));
document.addEventListener('pointerdown',e=>{if(!e.target.closest('#climate,#almanac'))switchPanel(false)});
on('guided','click',async()=>{if(loading)return;await start(2);if(playing)beginTour()});
const arrival=location.hash.match(/^#garden-([1-7])$/);
setHabitat(arrival?Number(arrival[1])-1:2);

function shadeGarden(){
 const dim=Math.min(4096,renderer.capabilities.maxTextureSize),half=78;
 restoreInstancing();
 const skyWasVisible=skydome?.visible, waterWasVisible=water?.visible, rainWasVisible=rain?.visible;
 if(skydome)skydome.visible=false;
 if(water)water.visible=false;
 if(rain)rain.visible=false;
 const sunCam=new T.OrthographicCamera(-half,half,half,-half,.15,205);
 const target=new V(-4,18,1.92);
 sunCam.up.set(0,0,1);sunCam.position.copy(target).addScaledVector(air.sunVector.value,97);
 sunCam.lookAt(target);sunCam.updateMatrixWorld();
 shadeVP.value.multiplyMatrices(sunCam.projectionMatrix,sunCam.matrixWorldInverse);
 if(!shadowRT){
 const depth=new T.DepthTexture(dim,dim,T.UnsignedIntType);
 depth.compareFunction=T.LessEqualCompare;
 depth.magFilter=depth.minFilter=T.LinearFilter;
 shadowRT=new T.WebGLRenderTarget(dim,dim,{depthTexture:depth,depthBuffer:true});
 shadowDepth.value=depth;
 }
 const depthM=new T.MeshDepthMaterial({side:T.DoubleSide,colorWrite:false});
 const hidden=scene.children.filter(o=>o.visible&&o.userData.noSun);hidden.forEach(o=>o.visible=false);
 const persist=scene.children.map(o=>o.material);
 for(const o of scene.children)o.material=o.userData.depth||depthM;
 renderer.setRenderTarget(shadowRT);renderer.render(scene,sunCam);
 renderer.setRenderTarget(null);scene.children.forEach((o,i)=>o.material=persist[i]);depthM.dispose();hidden.forEach(o=>o.visible=true);
 if(skydome)skydome.visible=skyWasVisible;
 if(water)water.visible=waterWasVisible;
 if(rain)rain.visible=rainWasVisible;
}
const vertex=`uniform float windScale;`+breezeGLSL+`
#ifdef AQUATIC
attribute vec3 rootXYZ;
#endif
#if defined(PAD)||defined(BUD)||defined(BREEZE)
attribute vec2 disk;
varying vec2 vPad;
#endif
varying vec3 vW,rest;
#if defined(BREEZE)||defined(SCAN)
uniform float clock;
#endif
#ifdef SMOOTH_SHAPE
varying vec3 vRock;
#ifdef SCAN
varying vec2 scanned;
#endif
#endif
void main(){
 vW=position;rest=position;
 #if defined(PAD)||defined(BUD)||defined(BREEZE)
 vPad=disk;
 #endif
 #ifdef BREEZE
 float altitude=smoothstep(-1.42,3.6,position.z);
 float kernel=sin(position.z*.62+position.x*.33-position.y*.48);
 vW+=swayAt(position,.139*altitude+.045*smoothstep(-1.42,-.31,position.z),kernel*.26);
 float flick=sin(breezeTime*4.86+dot(position,vec3(2.27,-1.57,1.63)));
 vW.z+=.014*windGain*windScale*flick*altitude*mix(.35,1.,abs(disk.y));
 #endif
 #ifdef AQUATIC
 float rooted=smoothstep(-2.83,rootXYZ.z,position.z);
 float floating=1.-smoothstep(-1.35,-1.13,rootXYZ.z);
 float tilt=sin(dot(rootXYZ.xy,vec2(.91,1.166))-breezeTime*2.65);
 vec3 drift=swayAt(rootXYZ,.022,.15*tilt);
 float strength=waterWind(rootXYZ.xy)*gustAt(rootXYZ.xy,breezeTime);
 vW.xy+=rooted*drift.xy*min(1.,.015/max(.0001,length(drift.xy)));
 float lift=pondHeight(rootXYZ.xy,breezeTime);
 vW.z+=rooted*(lift*mix(.24,1.,floating)+drift.z*.34);
 #ifdef PAD
 float radius=min(1.,length(disk));
 float edge=sin(4.11*breezeTime+disk.x*2.47+disk.y*1.62+rootXYZ.y);
 vW.z+=strength*(tilt*dot(position.xy-rootXYZ.xy,vec2(.073,.031))+.009*edge*radius*radius)*(1.-.72*floating);
 vW.z=max(vW.z,-1.414+pondHeight(position.xy,breezeTime));
 #endif
 #endif
 #ifdef TWIG
 vW+=swayAt(position,.117*smoothstep(1.1,6.8,position.z),0.);
 #endif
 #ifdef LAKE
 vW.z+=pondHeight(position.xy,breezeTime);
 #endif
 #ifdef SMOOTH_SHAPE
 #ifdef SCAN
 vW=(instanceMatrix*vec4(position,1.)).xyz;
 rest=vW;scanned=uv;
 #ifndef ROCK
 vec3 base=instanceMatrix[3].xyz;
 float phase=sin(dot(base.xy,vec2(.68,-.417))+.823*base.z);
 float flutter=sin(5.16*breezeTime+1.51*phase+dot(vW,vec3(2.74,-1.41,1.953)));
 #ifdef CANOPY
 float flex=.126*smoothstep(-.05,4.7,vW.z)+min(.117,.071*length(vW-base));
 vW+=swayAt(vW,flex,.39*phase);
 vW.z+=.016*flutter*windScale*windGain;
 #else
 float flex=smoothstep(.01,.91,vW.z-base.z);
 vW+=swayAt(vW,.093*flex,.41*phase);
 vW.z+=.011*flutter*windScale*windGain*flex;
 #endif
 #endif
 mat3 mat=mat3(instanceMatrix);
 vRock=normalize(mat*(normal/vec3(dot(mat[0],mat[0]),dot(mat[1],mat[1]),dot(mat[2],mat[2]))));
 #ifndef ROCK
 vRock=normalize(vRock+vec3(-.111,.085,.064)*flutter*windScale*windGain);
 #endif
 #else
 vRock=normal;
 #ifdef PAD
 vRock=normalize(vRock-vec3(.073,.031,0.)*tilt*strength*(1.-.72*floating));
 #endif
 #endif
 #endif
 gl_Position=projectionMatrix*viewMatrix*vec4(vW,1.);
}
`;
const clouds=`float cloudAt(vec2 xy,float t){
 vec2 p=(xy-vec2(2.06,.83)*t)*.103;
 float g=sin(p.x+.62*sin(p.y*1.71))+.62*sin(p.y+p.x*.52)+.32*cos(p.x*2.39-p.y*.78);
 return smoothstep(-.46,1.56,g);
}
float passingLight(vec3 p){
 vec2 plane=p.xy+sunVector.xy*((23.-p.z)/max(.22,sunVector.z));
 float shade=cloudAt(plane,breezeTime);
 return 1.-shade*(season==6.?.19:.416);
}

`;
const common=climateGLSL+breezeGLSL+`
uniform highp sampler2DShadow nearShade;
uniform mat4 nearVP;
uniform float patchOn;
`+clouds+`
uniform float clipHeight;uniform mat4 shadeVP;
uniform highp sampler2DShadow sunlightMap;
float sunAt(vec3 p,vec3 n,float nl,float baked){
 vec3 q=(shadeVP*vec4(p+n*(.007+.006*(1.-nl)),1.)).xyz*.5+.5;
 if(max(abs(q.x-.5),abs(q.y-.5))>.49)return baked;
 float pixels=1.25+3.414*(1.-abs(baked*2.-1.));
 float rad=pixels*sunBlur/float(textureSize(sunlightMap,0).x);
 float z=q.z-.000074-.000231*(1.-nl);
 vec2 v=vec2(.739,.674)*rad;
 float s=0.;
 for(int k=0;k<14;++k){
  float f=(float(k)+.5)/14.;
  s+=texture(sunlightMap,vec3(q.xy+v*sqrt(f),z));
  v=mat2(-.73737,.67549,-.67549,-.73737)*v;
 }
 float visibility=mix(s/14.,baked,.015*afternoon);
 if(patchOn>.5){
    vec3 c=(nearVP*vec4(p+n*(.010+.004*(1.-nl)),1.)).xyz*.5+.5;
    float local=1.-smoothstep(.353,.485,max(abs(c.x-.5),abs(c.y-.5)));
    if(local>.0&&c.z>0.&&c.z<1.){
       vec2 axis=vec2(.739,.674)*rad*5.57;
       float lit=0.;
       for(int j=0;j<10;j++){
         lit+=texture(nearShade,vec3(c.xy+axis*sqrt((float(j)+.5)*.1),c.z-.000123-.00046*(1.-nl)));
         axis=mat2(-.73737,.67549,-.67549,-.73737)*axis;
       }
       visibility=mix(visibility,lit*.1,local);
    }
 }
 return visibility*passingLight(p);
}


varying vec3 vW;
uniform float gain;
uniform float captureLinear;
vec3 film(vec3 v){
 // Log encoding in the mirror target keeps its 8-bit allocation and
 // represents scene-linear radiances up to 12 before display exposure.
 if(captureLinear>.5)return log2(1.+max(v,vec3(0.))*16.)/7.592457;
 // Smooth highlight knee before the display transform. Compress luminance
 // and keep a fraction of scene chroma through the brightest plaster.
 v=max(v*gain,vec3(0.0));
 float lightY=dot(v,vec3(.2126,.7152,.0722));
 vec3 low=v*(2.51*v+.03)/(v*(2.43*v+.59)+.14);
 vec3 excess=max(v-.413,vec3(0.));
 vec3 shoulder=.551+.447*(1.-exp(-1.18*log(1.+excess*1.585)));
 vec3 linear=mix(low,shoulder,smoothstep(vec3(.413),vec3(.685),v));
 float peak=max(v.r,max(v.g,v.b));
 vec3 preserved=linear*(.93+.07*v/max(.001,peak));
 linear=mix(linear,preserved,smoothstep(.524,2.75,lightY));
 return pow(clamp(linear,vec3(0.),vec3(1.)),vec3(.45455));
}
`;
const frag=common+receiveGLSL+`
precision highp sampler3D;
varying vec3 rest;
#if defined(PAD)||defined(BUD)||defined(BREEZE)
varying vec2 vPad;
#endif
#ifdef SMOOTH_SHAPE
varying vec3 vRock;
#ifdef SCAN
varying vec2 scanned;
#endif
#endif
float rand2(vec2 p){
 vec3 v=fract(vec3(p.xyx)*vec3(.1031,.1030,.0973));
 v+=dot(v,v.yzx+33.33);
 return fract((v.x+v.y)*v.z);
}
float multi(vec2 p){
 vec2 a=floor(p),b=fract(p);
 b=b*b*(3.-2.*b);
 return mix(mix(rand2(a),rand2(a+vec2(1.,0.)),b.x),mix(rand2(a+vec2(0.,1.)),rand2(a+1.),b.x),b.y);
}
uniform sampler3D sky;
uniform sampler2D paint;
#ifdef ROCK
uniform sampler2D fracture;
#endif
uniform sampler3D bounced,solarGI;
uniform sampler2D furnitureMap,pondMap;
// Trace the inverse specular reflection from the receiving surface to the lake.
// The Jacobian of the reflected footprint concentrates light where rays converge.
vec3 lakeReturn(vec3 p,vec3 n,float contact,float px){
 float h=p.z+1.42;
 float incidence=max(.0,dot(n,vec3(sunVector.xy,-sunVector.z)));
 if(h<.018||h>6.4||sunVector.z<.12||sunRGB.r<.01||incidence<.001)return vec3(0.);
 float path=h/max(.24,sunVector.z);
 vec2 q=p.xy+sunVector.xy*path;
 vec4 mask=landscape(q);
 if(mask.r<.015||path>10.8)return vec3(0.);
 vec2 tilt=pondGradient(q,breezeTime)*waterWind(q);
 vec2 source=q+clamp(2.*path*tilt,vec2(-.48),vec2(.48));
 float vis=landscape(source).r;
 vis*=mix(.05,1.,landscape(mix(p.xy,source,.52)).a);
 // Test both exposed water and the intervening occupied ground.
 vec3 w=vec3(source,-1.399);
 vec3 ls=(shadeVP*vec4(w,1.)).xyz*.5+.5;
 if(max(abs(ls.x-.5),abs(ls.y-.5))>.49)return vec3(0.);
 float sun=texture(sunlightMap,ls)*.4;
 vec2 dx=vec2(.00063,0.);
 sun+=.15*(texture(sunlightMap,ls+dx.xyy)+texture(sunlightMap,ls-dx.xyy)+
           texture(sunlightMap,ls+dx.yxy)+texture(sunlightMap,ls-dx.yxy));
 if(sun<.001)return vec3(0.);
 vec2 x=pondGradient(q+vec2(.078,0.),breezeTime)*waterWind(q)-tilt;
 vec2 y=pondGradient(q+vec2(0.,.078),breezeTime)*waterWind(q)-tilt;
 float focus=abs(determinant(mat2(1.)-mat2(x,y)*(2.*min(path,4.)/.078)));
 float energy=mix(1.,clamp(1.15/(.34+focus),.32,2.84),1.-smoothstep(.031,.103,px));
 float curve=.022+.978*pow(1.-clamp(sunVector.z,0.,1.),5.);
 float roll=(1.-smoothstep(2.,6.4,h))*(1.-smoothstep(6.5,10.8,path));
 return vec3(.85,.962,.882)*sunRGB*passingLight(w)*contact*incidence*vis*roll*sun*
        (curve*1.62+.049)*energy;
}

#ifdef RELIEF
uniform sampler2D relief;
vec3 tangentPerturb(vec3 n,vec2 uv,vec2 slope){
 vec3 U=cross(dFdy(vW),n),V=cross(n,dFdx(vW));
 vec2 gx=dFdx(uv),gy=dFdy(uv);
 vec3 T=U*gx.x+V*gy.x,B=U*gx.y+V*gy.y;
 float f=inversesqrt(max(1.e-18,max(dot(T,T),dot(B,B))));
 return normalize(n+(T*slope.x+B*slope.y)*f);
}
#endif
uniform vec3 tint,rep;
uniform float leaf,shiny,wood,plaster,wet,clipFloor;
#if defined(PAVING)||defined(LAC)
uniform float floorMix,floorHeight,clock;
uniform mat4 floorVP;
uniform sampler2D floorTexture;
#endif
void main(){
 if(vW.z < -1.424||clipFloor>.5&&vW.z<clipHeight+.004)discard;
 vec3 n=normalize(cross(dFdx(vW),dFdy(vW))),V=normalize(cameraPosition-vW);
 #ifdef SMOOTH_SHAPE
 if(dot(vRock,vRock)>.02){
    vec3 nv=normalize(vRock);
    n=normalize(n*.195+.805*nv*sign(dot(nv,n)));
 }
 #endif
 vec3 wt=pow(abs(n),vec3(5));wt/=max(dot(wt,vec3(1)),.0001);
 vec3 uv=vW*rep;
 vec3 c=tint;
 float distanceToEye=length(cameraPosition-vW);
 vec2 uv2=rest.xy+vec2(1.71,.724)*rest.z;
 float surfacePattern=multi(uv2*2.61)*.675+multi(uv2*8.1)*.235+multi(uv2*43.)*.09;
 float footprint=length(fwidth(uv2));
 float pigment=mix(multi(uv2*53.2),.5,smoothstep(.004,.018,footprint));
 float unitTexel=length(fwidth(vW));
 surfacePattern=mix(surfacePattern,multi(uv2*2.61)*.826+.087,smoothstep(.007,.03,unitTexel));
 float micro=mix(.5,multi(uv2*317.),1.-smoothstep(.45,2.15,length(fwidth(vW))*520.));
 #ifdef BARK
 // Separate projections avoid the persistent linear grain on tilted trunks.
 vec3 q3=vW*vec3(1.,1.,.786);
 vec3 gw=pow(abs(n),vec3(1.46));
 gw/=max(dot(gw,vec3(1.)),.001);
 vec3 warp=vec3(multi(q3.yz*6.7),multi(q3.xz*4.7),multi(q3.xy*7.8));
 q3+=warp*.036;
 surfacePattern=dot(vec3(multi(2.8*q3.yz),multi(3.5*q3.xz),multi(4.19*q3.xy)),gw)*.63
 +dot(vec3(multi(11.4*q3.yz),multi(9.21*q3.xz),multi(8.95*q3.xy)),gw)*.37;
 pigment=dot(vec3(multi(23.2*q3.yz),multi(24.75*q3.xz),multi(27.63*q3.xy)),gw)*.68
 +dot(vec3(multi(71.7*q3.yz),multi(69.5*q3.xz),multi(84.95*q3.xy)),gw)*.32;
 uv+=warp*.0154;
 #endif
 float wetness=0.,glaze=0.;
 vec3 origN=n;
 #ifdef SCAN
 vec4 albedo=texture2D(paint,scanned);
 float alphaRamp=clamp(fwidth(albedo.a)*.67,.106,.39);
 float alphaMid=mix(.448,.369,smoothstep(.013,.082,unitTexel));
 float leafAlpha=smoothstep(alphaMid-alphaRamp*1.124,alphaMid+alphaRamp*1.124,albedo.a);
 if(albedo.a<alphaMid-.274)discard;
 c*=pow(max(albedo.rgb,vec3(.001)),vec3(2.18));
 vec3 ngr=texture2D(relief,scanned).rgb;
 ngr.rg=mix(ngr.rg,vec2(.5),leaf*.69*smoothstep(.009,.065,length(fwidth(scanned))));
 n=tangentPerturb(n,scanned,(ngr.rg*2.-1.)*mix(.933,.54,leaf));
 glaze=(.661-ngr.b)*.674;
 #ifdef ROCK
 float algae=smoothstep(.524,.728,surfacePattern+.137*(pigment-.5)+.063*n.z);
 c=mix(c,vec3(.021,.042,.007)*(.362+pigment*1.361),algae*.497);
 wetness=1.-smoothstep(-1.326,-.902,vW.z+.23*(surfacePattern-.5));
 c*=mix(vec3(1.104,1.03,.953),vec3(.309,.433,.33),wetness)*(.59+.77*surfacePattern);
 #else
 c*=mix(vec3(.563,.698,.522),vec3(1.293,1.216,.897),smoothstep(.31,.74,surfacePattern));
 #endif
 #endif
 #ifdef TEX
 vec3 tex=texture2D(paint,uv.yz).rgb*wt.x+texture2D(paint,uv.xz).rgb*wt.y+texture2D(paint,uv.xy).rgb*wt.z;
 c*=pow(max(tex,vec3(.001)),vec3(2.18));
 c*=mix(.601+surfacePattern*.762,.94+.114*surfacePattern,plaster);
 c*=mix(vec3(1.),vec3(1.092,1.166,1.136),wood);
 c=mix(c,mix(c,vec3(.636,.605,.543),.294),plaster);
 vec3 dvx=dFdx(vW),dvy=dFdy(vW);
 vec3 Lx=cross(dvy,n),Ly=cross(n,dvx);
 float det=dot(dvx,Lx);
 float hgt=dot(tex,vec3(.288,.558,.154));
 #ifdef ROCK
 float foot=smoothstep(-1.37,-.96,vW.z+.27*(surfacePattern-.57));
 float moss=smoothstep(.53,.79,surfacePattern+.13*(pigment-.5)+.093*n.z);
 c*=mix(vec3(.283,.327,.23),vec3(1.13,1.105,1.),smoothstep(.278,.66,surfacePattern));
 c=mix(c,vec3(.014,.031,.005)*(.25+1.41*pigment),moss*.633);
 c*=mix(vec3(.204,.256,.168),vec3(1.),foot);
 wetness=1.-foot;
 hgt=(hgt+.11*pigment+.21*surfacePattern)*2.42;
 #elif defined(BARK)
 c*=mix(vec3(.336,.622,.289),vec3(.923,1.092,1.22),smoothstep(.28,.66,surfacePattern));
 c*=.848+.369*pigment;
 c=mix(c,vec3(.015,.024,.005),smoothstep(.49,.765,warp.r*.443+pigment*.557)*.479);
 hgt=(hgt+.079*pigment)*1.542;
 #elif defined(PAVING)
 float stain=multi(uv2*1.872+11.8);
 c*=vec3(.651,.713,.768)*(.823+.317*surfacePattern);
 c*=.823+.374*pigment;
 c*=.825+.352*micro;
 if(abs(vW.x)>6.62||vW.y>7.8||vW.y< -5.5){
    float patina=multi(vW.xy*vec2(.796,2.8)+.41*pigment);
    float gritLine=mix(multi(vW.xy*31.+.18*stain),.5,smoothstep(.014,.044,footprint));
    float scour=smoothstep(.26,.76,multi(vW.xy*vec2(.73,3.4))*.61+.39*gritLine);
    float scar=1.-smoothstep(.007,.053+footprint,abs(multi((vW.xy+stain*.037)*vec2(4.2,17.))-.61));
    c*=.904+.22*scour-.163*scar*scour*(1.-smoothstep(.009,.032,footprint));
    float low=smoothstep(.494,.713,.41*patina+.38*surfacePattern+.21*gritLine);
    c*=mix(vec3(1.19,1.129,.987),vec3(.676,.764,.578),low*.86);
    c*=.914+.182*gritLine;
 }
 wetness=.486*(1.-smoothstep(.21,.64,stain));
 c*=1.-wetness*.319;
 hgt=hgt*.681+.117*pigment+.065*micro;
 #elif defined(TILE)
 float kiln=multi((vW.xy+vW.z*.075)*3.045);
 c*=.557+.63*surfacePattern+.253*kiln;
 c*=mix(vec3(.915,.935,.99),vec3(1.066,1.044,.964),kiln);
 c=mix(c,vec3(.026,.041,.009),smoothstep(.54,.698,surfacePattern)*.128);
 hgt=hgt*.6+pigment*.136;
 #else
 hgt=hgt*.21+.017*pigment;
 c*=mix(vec3(1.),vec3(.817,1.082,1.062),wood);
 #endif
 vec3 slope=(Lx*dFdx(hgt)+Ly*dFdy(hgt))*sign(det)/max(.0000003,abs(det));
 #ifdef RELIEF
 vec3 tx=texture2D(relief,uv.yz).rgb,ty=texture2D(relief,uv.xz).rgb,tz=texture2D(relief,uv.xy).rgb;
 vec3 nx=tangentPerturb(n,uv.yz,2.*tx.xy-1.);
 vec3 ny=tangentPerturb(n,uv.xz,2.*ty.xy-1.);
 vec3 nz=tangentPerturb(n,uv.xy,2.*tz.xy-1.);
 glaze=(.584-dot(vec3(tx.b,ty.b,tz.b),wt))*.613;
 float intensity=.46-.174*plaster-.094*wood;
 #ifdef PAVING
 if(abs(vW.x)>6.6||vW.y>7.8)intensity=.62;
 #endif
 #ifdef BARK
 intensity=1.115;
 c*=mix(.621,1.479,smoothstep(.238,.789,pigment));
 #endif
 #ifdef TILE
 intensity=.292;
 #endif
 n=normalize(mix(n,nx*wt.x+ny*wt.y+nz*wt.z,intensity)-clamp(slope*.0028,vec3(-.21),vec3(.21)));
 #else
 n=normalize(n-clamp(slope*.006,vec3(-.34),vec3(.34)));
 #endif
 #endif
 #ifdef ROCK
 vec3 strat=vW*vec3(3.71,3.41,3.228)+surfacePattern*.032;
 vec3 grit=wt.x*texture2D(fracture,strat.yz).rgb+wt.y*texture2D(fracture,strat.xz).rgb+wt.z*texture2D(fracture,strat.xy).rgb;
 float weather=dot(grit,vec3(.297,.568,.135));
 float pits=clamp(.43+1.597*weather+.523*(pigment-.5),.244,1.714);
 float closeUp=1.-smoothstep(6.,14.,distanceToEye);
 float seep=multi(vec2((vW.x+vW.y)*1.63,vW.z*.52));
 float fold=smoothstep(.26,.69,.43*seep+.32*surfacePattern+.25*weather);
 float patina=(.67+.33*origN.z)*smoothstep(.45,.705,fold)*smoothstep(.36,.65,pigment*.24+seep*.76);
 c=mix(c,c*vec3(.422,.624,.261),.76*patina);
 c*=mix(1.,pits,closeUp*.588);
 c*=.832+.23*fold;
 c*=mix(vec3(1.),vec3(.933,.981,1.02),closeUp);
 vec3 rv1=cross(dFdy(vW),n),rv2=cross(n,dFdx(vW));float area=dot(rv1,dFdx(vW));
 vec3 offset=(rv1*dFdx(weather)+rv2*dFdy(weather))*sign(area)/max(.0000001,abs(area));
 n=normalize(n-clamp(offset*.006,vec3(-.23),vec3(.23))*closeUp);
 #endif
 #ifdef BREEZE
 float tone=multi(rest.xy*vec2(.73,1.26)+vec2(1.34,.757)*rest.z);
 float life=smoothstep(.37,.69,tone*.61+surfacePattern*.39);
 c*=mix(vec3(.48,.652,.505),vec3(1.43,1.19,.797),life);
 c*=.808+pigment*.319;
 if(vPad.x>.01){
   float t=vPad.x,lat=abs(vPad.y);
   float core=1.-smoothstep(.014,.062+fwidth(lat)*.52,lat);
   float crossline=abs(fract((t-lat*(.164+.084*t))*7.93)-.5);
   float veins=(1.-smoothstep(.0,.061+fwidth(t)*.962,crossline))*max(.0,1.-fwidth(t)*9.5);
   c*=.806+.232*t+.17*lat+.181*veins;
   c=mix(c,vec3(.191,.228,.061),core*.443*(1.-smoothstep(.63,.992,t)));
   c*=mix(1.,.508+.471*t,smoothstep(.78,1.,lat)*smoothstep(.48,.81,pigment));
 }
 #endif
 #ifdef PAD
 float radius=length(vPad);
 float angle=atan(vPad.y,vPad.x+.00001);
 float stripe=angle*2.54648+.017*sin(21.*radius+angle*3.);
 float width=max(.009,fwidth(stripe)*.78);
 float line=1.-smoothstep(.002,.018+width,abs(fract(stripe+.5)-.5));
 float veins=line*min(.94,.037/width)*(1.-smoothstep(.43,.99,radius));
 float fall=cos(6.283185*stripe)*(1.-smoothstep(.12,.49,width));
 float fineLine=abs(fract(3.*stripe+radius*.62)-.5);
 float secondary=(1.-smoothstep(.015,.062+width,fineLine))*smoothstep(.225,.613,radius)*max(0.,1.-width*5.3);
 c*=vec3(.717,.809,.713);
 c*=.577+.643*surfacePattern+.218*pigment+.094*fall+.132*secondary;
 c=mix(c,vec3(.269,.346,.086),veins*.72+.73*(1.-smoothstep(.028,.071,radius)));
 c*=1.-.17*smoothstep(.8,1.,radius);
 c=mix(c,vec3(.153,.095,.019),smoothstep(.96,1.02,radius)*smoothstep(.57,.72,surfacePattern)*.95);
 #endif
 #ifdef BUD
 float aPetal=clamp(vPad.x,0.,1.);
 vec3 edge=vec3(.733,.059,.207);
 float path=(vPad.y-.5)*(.27+sin(aPetal*2.17)*.763);
 float trace=multi(vec2(path*79.,aPetal*3.6));
 float veins=(.936+.115*trace+.034*sin(path*163.+aPetal*1.46)+.041*sin(path*45.6-aPetal*4.12));
 vec3 uvNormal=normalize(vRock);
 n=normalize(mix(uvNormal*sign(dot(n,uvNormal)),n,.128));
 float blossom=smoothstep(.19,.64,aPetal);
 vec3 body=mix(vec3(.038,.096,.011),vec3(.916,.566,.553),blossom);
 c=mix(c,mix(body,edge,smoothstep(.561,.992,aPetal+trace*.102)),.667)*veins;
 c*=.871+.202*smoothstep(.0,.35,sin(3.14*vPad.y));
 c*=.904+.19*pigment;
 c=mix(c,vec3(.627,.078,.174),.272*(1.-smoothstep(.01,.31,sin(3.14159*vPad.y))));
 #endif
 #ifdef BREEZE
 if(season==1.)c*=mix(vec3(1.1,1.08,.91),vec3(1.68,1.36,.88),life);
 if(season==2.)c*=vec3(.78,1.06,.92);
 if(season==3.&&(vW.y<6.3||vW.x>8.&&vW.y<15.||vW.y>29.&&vW.x<13.)){
    float variation=multi(vW.xy*.249+vW.z*.218+2.53);
    float red=smoothstep(.274,.675,.53*variation+.32*life+.15*pigment);
    float fade=smoothstep(.8,3.5,vW.z);
    vec3 autumn=mix(vec3(.152,.063,.008),vec3(.547,.032,.004),red);
    autumn=mix(autumn,vec3(.62,.225,.013),smoothstep(.497,.741,variation+.197*(tone-.5)));
    c=mix(c*vec3(1.21,.928,.723),autumn*(.218+2.64*c.g)*(.568+life*.826),fade*.947);
 }
 #endif
 #ifdef SCAN
 if(leaf>0.){
    float canopyAge=multi(rest.xy*.374+rest.z*vec2(.037,.101));
    c*=mix(vec3(.763,.887,.846),vec3(1.283,1.102,.824),smoothstep(.27,.743,canopyAge));
    if(season==1.)c*=vec3(1.136,1.154,.956);
    if(season==3.)c*=mix(vec3(1.21,.877,.633),vec3(2.05,.528,.257),smoothstep(.417,.737,surfacePattern));
    if(season==4.)c=vec3(.036,.063,.037)*(.29+3.*c.g);
 }
 #endif
 #ifdef PAD
 c*=vec3(1.095,.935,.811);
 if(season==2.&&tint.r>.15)c=mix(c,c*vec3(.467,.773,.972),.743);
 if(season==2.){
   float level=dot(c,vec3(.24,.67,.09));
   c=mix(c,level*vec3(.722,1.04,.922),.32)*vec3(.721,.733,1.11);
 }
 float faded=smoothstep(.752,.986,radius)*smoothstep(.44,.718,.64*surfacePattern+.36*pigment);
 c=mix(c,vec3(.199,.136,.033),.58*faded);
 float sunspot=multi(rest.xy*16.13+rest.z*.291);
 float rim=smoothstep(.64,1.012,radius);
 float aged=smoothstep(.559,.737,.54*sunspot+.34*surfacePattern+.12*pigment)*rim;
 c=mix(c,vec3(.246,.139,.028),aged*(season==3.?.92:.515));
 c*=mix(vec3(.772,.863,.989),vec3(1.054,1.073,.949),smoothstep(-1.4,-.59,vW.z));
 c*=.953+.081*micro+.038*line*max(0.,1.-width*7.);
 #endif
 #ifdef LAC
 float stripe=multi(vec2(dot(vW.xy,vec2(1.3,1.5))*28.+surfacePattern*1.6,vW.z*2.4));
 float upright=1.-abs(origN.z);
 float varnish=multi(vec2(vW.z*4.13+.47*surfacePattern,(vW.x+vW.y)*9.69));
 float patina=smoothstep(.492,.75,surfacePattern*.671+.329*varnish);
 float washed=(1.-smoothstep(-.26,.52,vW.z+.18*varnish))*upright;
 float woodZone=clamp((abs(vW.x)+abs(vW.y)-7.)*.21,0.,1.);
 stripe=mix(stripe,.5,smoothstep(.007,.034,unitTexel));
 c*=vec3(1.419,1.327,1.192)*(.772+pigment*.166+.296*stripe);
 c=mix(c,c*vec3(.754,.918,.775),woodZone*washed*.814);
 c=mix(c,vec3(.098,.056,.031),woodZone*patina*(.061+.236*washed));
 float patVar=multi(vW.xy*.727+vW.z*vec2(.18,.238));
 float exposed=smoothstep(.449,.774,.43*varnish+.285*stripe+.285*patVar);
 float cracks=1.-smoothstep(.007,.035+unitTexel*2.4,abs(stripe+.18*varnish-.632));
 float fineWear=cracks*(1.-smoothstep(.007,.024,unitTexel))*exposed;
 float lacquerLoss=clamp(.48*patina+.61*exposed+fineWear*.49,0.,1.);
 c=mix(c,vec3(.19,.095,.042)*(.467+.893*patVar),(.168+.187*woodZone)*lacquerLoss);
 c*=.884+.09*micro+.136*patVar-.145*fineWear;
 n=normalize(mix(origN,n,.125));
 #endif
 #ifdef BOTANY
 c*=.462+surfacePattern*.732+pigment*.463;
 if(season==4.&&tint.r>tint.g*1.55)c=mix(c,vec3(.823,.743,.656),.743);
 #endif
 #ifdef POTTERY
 c*=.677+.225*surfacePattern+.259*pigment+.229*micro;
 #endif
 #ifdef MARBLE
 vec2 q=(abs(n.z)>.7?vW.xy+vec2(.26,.0):vW.xz+vW.y*.617)*6.654;
 q=mat2(.852,-.523,.523,.852)*q;
 float u=multi(q*.667)+.397*multi(q*2.1)+.231*multi(q*6.1);
 float a=multi(vec2(q.x+u*2.88,q.y*.484+u*.91)+3.443);
 float vein=abs(.404-a-.161*(pigment-.5));
 c=mix(vec3(.35,.338,.297),vec3(.731,.708,.629),smoothstep(.144,.722,a+.143*micro));
 c*=.618+.52*surfacePattern+.23*micro;
 c*=.754+.246*smoothstep(.002,.053+.77*fwidth(a),vein);
 c*=.826+.30*mix(multi(q*3.276+u),.5,smoothstep(.009,.034,unitTexel))+.095*(pigment-.5);
 float mineral=multi(q*7.33+u*.65);
 c*=1.-.397*(1.-smoothstep(.003,.043+.486*fwidth(mineral),abs(mineral-.412)))*smoothstep(.29,.56,1.-a);
 #endif
 vec3 texpos=(vW+origN*.104+vec3(76.,54.,2.))/vec3(144.,144.,12.);
 vec2 vis=texture(sky,texpos).rg;
 float skyvis=clamp(vis.r*1.33,0.,1.);
 float coarseSun=mix(skyvis,min(1.,vis.g*1.0625),afternoon);
 vec3 L=sunVector;
 float nl=dot(n,L),cosI=max(nl,0.);
 float block=0.;
 if(sunRGB.r>.001&&(nl>-.03||leaf>.0))block=sunAt(vW,origN*(dot(origN,L)<0.?-1.:1.),abs(dot(origN,L)),coarseSun);
 vec3 offsetGI=origN/vec3(144.,144.,12.);
 vec3 probeA=texpos+.077*offsetGI,probeB=texpos+.47*offsetGI;
 vec4 first=texture(bounced,probeA),other=texture(bounced,probeB);
 float weight=.293+clamp((first.a-other.a)*1.21,-.154,.24);
 vec4 indirect=mix(first,other,weight);
 float contact=1.-smoothstep(.23,.78,indirect.a)*.49;
 float occ=min(1.23,.111+skyvis*1.641)*contact;
 vec3 ambient=vec3(.922,.955,1.)*occ*(.944+.498*n.z);
 vec3 bounce=(indirect.rgb*indirect.rgb*1.25+vec3(.047,.042,.032))*(1.14-.52*n.z)*contact;
 ambient*=vec3(.965,.971,.992);
 vec3 sunBounce=mix(texture(solarGI,probeA).rgb,texture(solarGI,probeB).rgb,weight);
 vec3 directed=sunBounce*sunBounce*sunRGB*(1.14-.52*n.z)*contact*1.32;
 // Preserve the long-range bake and add transported near-field radiance.
 vec4 localGI=radianceField(vW+.32*origN);
 float overcast=passingLight(vW+origN*.71);
 directed*=mix(.63,.91,skyvis)*(.21+.79*overcast);
 directed+=localGI.rgb*(1.47-.57*origN.z)*contact*(1.-.32*localGI.a);
 bounce*=.882+.118*overcast;
 vec3 light=sunRGB*block;
 float thickness=.91;
 #ifdef SCAN
 thickness=mix(1.27,.71,smoothstep(.039,.337,c.g));
 #endif
 #ifdef BREEZE
 thickness=1.18-.35*life+.31*(1.-smoothstep(.012,.12,abs(vPad.y)));
 #endif
 #ifdef PAD
 thickness=1.21+.54*veins-.29*smoothstep(.55,1.,radius);
 #endif
 float forwardScatter=pow(clamp(dot(-V,L),0.,1.),5.);
 float trans=leaf*max(0.,.107-.893*nl)*(.71+.72*forwardScatter);
 #ifdef PAD
 trans*=.482;
 #endif
 #ifdef SCAN
 if(leaf>.5){
    float canopy=.5+.5*sin(1.491*rest.x+2.417*rest.y+surfacePattern*6.);
    c*=mix(vec3(.749,.86,.835),vec3(1.13,1.043,.781),canopy);
    float tip=smoothstep(.378,.738,multi(rest.xy*.481+rest.z*.237));
    c*=mix(vec3(.739,.856,.846),vec3(1.161,1.121,.864),tip);
    ambient+=leaf*vec3(.038,.071,.031)*skyvis;
    trans*=.793+.414*tip;
 }
 #endif
 #ifdef TILE
 ambient*=1.22;
 bounce*=1.18;
 c*=1.12;
 #endif
 vec3 absorb=season==3.?vec3(.29,.75,1.47):vec3(.78,.42,1.48);
 vec3 filteredLeaf=exp(-absorb*thickness*(1.25-.51*abs(nl)));
 vec3 direct=light*(cosI*(1.56-.134*leaf)+trans*2.23*filteredLeaf);
 if(leaf>.5){
    // Thin-leaf transmission of skylight, including shaded leaves.
    ambient+=filteredLeaf*(.117+.25*max(0.,-n.z))*skyvis*contact;
    ambient*=.94;
    direct+=light*filteredLeaf*.091*(1.-abs(nl));
 }
 #ifdef PAVING
 if(abs(vW.x)<6.65&&abs(vW.y)<5.28&&abs(vW.z)<.025){
    vec2 tiled=vW.xy/.662;
    vec2 joinDist=.5-abs(fract(tiled)-.5);
    float border=min(joinDist.x,joinDist.y);
    float joint=1.-smoothstep(.003,.013+unitTexel,border);
    float fleck=multi(uv2*27.001);
    float tileTone=multi(floor(tiled)*4.171);
    c*=.818+.142*tileTone+.194*mix(fleck,.5,smoothstep(.008,.022,unitTexel));
    c*=1.-joint*.194*min(1.,.008/max(.0001,unitTexel));
    ambient=mix(ambient,vec3(.408,.426,.441)*contact,.43);
    directed*=.7;
 }
 #endif
 #ifdef BREEZE
 ambient=mix(ambient,vec3(.892,.971,.921)*occ, .57);
 direct*=.915;
 #endif
 // Soft reciprocal wall–paving fill. Sample the light field at
 // the sill and the floor facing each receiver.
 float span=max(abs(vW.x),abs(vW.y));
 // Diffuse fill from open water and the paving on the southern bank.
 float south=smoothstep(5.2,9.6,vW.x)*(1.-smoothstep(44.,50.,vW.x));
 float edgeLight=south*smoothstep(2.,7.,vW.y)*(1.-smoothstep(10.2,17.,vW.y));
 float facing=.48+.28*origN.y+.21*origN.z;
 float penumbra=(1.-smoothstep(.21,.84,skyvis))*contact;
 ambient+=vec3(.218,.252,.249)*facing*penumbra*edgeLight;
 bounce+=vec3(.093,.088,.059)*(.36+max(.0,-origN.z))*edgeLight*contact;
 ambient+=vec3(.066,.084,.089)*penumbra*(.54+max(0.,origN.z)*.62);
 
 if(abs(vW.x)<6.8&&abs(vW.y)<4.65 && vW.z<4.10 && vW.z>-.5){
    vec2 towards=vW.xy+origN.xy*.477;
    vec4 nearFloor=texture(bounced,vec3((towards+vec2(76.,54.))/144.,.183));
    vec2 opening=texture(sky,vec3((towards+vec2(76.,54.))/144.,.184)).rg;
    float h=max(.0,vW.z);
    vec3 spill=vec3(.972,.836,.659)*(.146*opening.x);
    directed+=.108*sunRGB*opening.y*afternoon/(1.+h*h);
    bounce+=(spill+nearFloor.rgb*nearFloor.rgb*.58)*(1.-max(0.,origN.z))/(1.+.711*h*h);
    float edge=1.-smoothstep(.0,.166,h+.026*(surfacePattern-.5));
    if(vW.z>=0.)c*=1.-.247*edge*(1.-abs(origN.z));
 }
 float baseFade=smoothstep(-.03,.42,vW.z+.238*(surfacePattern-.52));
 c*=mix(1.,.371+.629*baseFade,plaster);
 if(plaster>.0){
    if(span>30.){
      float seep=multi(vec2((vW.x+vW.y)*.46,vW.z*.621))*.68+.32*surfacePattern;
      float wash=smoothstep(.31,.78,seep)*(1.-smoothstep(.63,2.83,vW.z))+.43*smoothstep(2.59,3.18,vW.z);
      c*=mix(vec3(.787,.801,.739),vec3(.295,.36,.261),wash);
    }
    float dirt=multi(vec2((vW.x-vW.y)*13.1,vW.z*3.74));
    float streak=multi(vec2((vW.x-vW.y)*61.3,vW.z*4.91));
    float creep=smoothstep(.04,.67,dirt*.74+streak*.26);
    float stain=(1.-smoothstep(.0,.34,max(vW.z,.0)))*creep;
    c*=mix(vec3(1.),vec3(.596,.657,.505),stain);
    c*=.923+.148*creep;
 }
 c*=1.-plaster*.075;
 c=mix(c,c*vec3(.91,.951,.942),plaster*smoothstep(.23,.69,1.-surfacePattern));
 #ifdef BUD
 ambient+=vec3(.206,.135,.133);
 direct+=light*.32*max(-nl,0.);
 #endif
 float damp=0.;
 if(moisture>.001){
   float openRain=exposureToRain(vW);
   float exposed=mix(.068,1.,openRain)*(.55+.45*max(0.,origN.z));
   float gathered=smoothstep(.165,.733,.59*surfacePattern+.224*pigment+.187*micro);
   damp=moisture*exposed*(.478+.522*gathered);
   #ifdef PAVING
   float pools=smoothstep(.28,.607,(1.-stain)*.73+.27*multi(vW.xy*.876+4.607));
   damp=moisture*exposed*mix(.456,1.,pools);
   #endif
   #ifdef ROCK
   damp=max(damp,wetness*moisture*.594);
   #endif
   c*=1.-damp*mix(.388,.133,max(leaf,plaster));
   wetness=max(wetness,damp);
 }
 if(season==4.){
   float windward=origN.z+.43*(surfacePattern-.5)+.175*(pigment-.5);
   float amount=smoothstep(.332,.708,windward)*exposureToRain(vW);
   #ifdef TILE
   amount=exposureToRain(vW)*smoothstep(.282,.655,windward+.09);
   #endif
   #ifdef BARK
   amount*=.58;
   #endif
   #ifdef PAVING
   amount*=smoothstep(.331,.59,surfacePattern*.67+.33*multi(vW.xy*.998)+.134);
   #endif
   if(leaf>0.)amount*=.73;
   c=mix(c*vec3(.89,.923,.956),vec3(.74,.787,.84)*(.776+.308*pigment+.104*micro),amount);
   ambient+=vec3(.134,.161,.19)*amount;
   bounce+=.059*contact;
 }
 float room=(1.-smoothstep(5.72,6.93,abs(vW.x)))*(1.-smoothstep(3.91,4.93,abs(vW.y)))*(1.-smoothstep(3.88,5.53,vW.z));
 float lamps=season==5.?1.:season==6.?.052:.037;
 float pulse=0.;
 if(room>.001){
    float wrap=.326+.265*abs(n.x)+.433*abs(n.y)+.293*max(n.z,0.);
    ambient+=room*contact*wrap*vec3(.267,.284,.294);
    bounce+=room*(.233+.133*n.z)*contact*(vec3(.314,.268,.201)+.44*sunRGB);
    for(int m=0;m<6;m++){
       vec3 pos=vec3(float(m/2-1)*3.91,(m%2==0?1.:-1.)*1.349,m/2==1?3.071:2.824);
       vec3 ray=pos-vW;
       float l2=dot(ray,ray);
       pulse+=(.086+max(dot(n,normalize(ray)),0.))/(.204+l2)*(1.-smoothstep(9.,30.,l2));
    }
    directed+=vec3(1.,.438,.159)*lamps*room*(pulse*2.655+.177)*contact;
 }
 if(vW.x>43.&&vW.y>6.){
    vec2 nearW=vW.xy-vec2(48.,25.);
    float enclosure=1.-smoothstep(2.75,3.63,max(abs(nearW.x),abs(nearW.y)));
    float indoor=enclosure*(1.-smoothstep(3.49,4.11,vW.z));
    ambient+=vec3(.165,.19,.186)*indoor*contact;
    directed+=vec3(.97,.513,.219)*lamps*indoor*.176;
 }
 float sideSky=1.-abs(origN.z);
 float waterBand=smoothstep(-1.45,-.84,vW.z)*(1.-smoothstep(-.38,3.52,vW.z));
 // Wide-angle skylight returned by actual water. A pier and the underside
 // of a gallery also receive this soft lobe when the sun is behind them.
 float receive=sideSky+.79*max(0.,-origN.z);
 if(waterBand>.001&&receive>.01&&leaf<.5){
    vec2 patchPos=vW.xy+origN.xy*(.64+.61*(vW.z+1.42));
    vec4 basin=landscape(patchPos);
    float access=basin.a*mix(.39,1.,basin.r);
    float openSky=texture(sky,vec3((patchPos+vec2(76.,54.))/144.,.082)).r;
    float source=access*(.22+.78*min(1.,openSky*1.64));
    float lightWave=dot(pondGradient(patchPos,breezeTime),vec2(.82,.62));
    float soft=1.+clamp(lightWave*waterWind(patchPos)*8.2,-.34,.42);
    ambient+=vec3(.141,.196,.179)*source*waterBand*receive*contact*soft;
 }
 if(leaf<.5)directed+=lakeReturn(vW,origN,contact,unitTexel);
 float westRoom=1.-smoothstep(.79,1.09,max(abs(vW.y-53.)/4.13,abs(vW.x+38.)/6.24));
 float cabin=1.-smoothstep(.67,1.2,max(abs(vW.y-8.)/2.13,abs(vW.x+41.)/8.62));
 float riverRoom=1.-smoothstep(.76,1.12,max(abs(vW.y+18.6)/2.154,abs(vW.x+19.25)/5.97));
 float house=max(westRoom,max(cabin,riverRoom));
 directed+=lamps*house*vec3(.476,.208,.081)*contact*(.42+.58*sideSky);
 ambient+=house*vec3(.13,.143,.145)*contact;
 float inStudy=(1.-smoothstep(.92,1.,max(abs(vW.x+38.)/4.82,abs(vW.y-53.62)/2.79)))*smoothstep(3.,3.21,vW.z)*(1.-smoothstep(5.72,6.16,vW.z));
 float inStern=(1.-smoothstep(.901,1.,max(abs(vW.x+47.26)/2.56,abs(vW.y-8.)/2.013)))*(1.-smoothstep(5.03,5.41,vW.z));
 float windowFill=inStudy*exp(-.295*max(0.,vW.y-50.9))+inStern*exp(-.421*max(0.,vW.y-6.08));
 ambient+=windowFill*vec3(.411,.424,.418)*contact*(.731+.36*origN.z-.271*origN.y);
 directed+=lamps*vec3(.74,.411,.148)*windowFill*contact;
 #ifdef LAC
 if(inStudy>.0||inStern>.0){
    float floorBoard=max((1.-smoothstep(.008,.04,abs(vW.z-3.12)))*inStudy,(1.-smoothstep(.008,.04,abs(vW.z-3.188)))*inStern);
    vec2 grainUV=vW.xy*vec2(12.74,.947);
    float plankGrain=multi(grainUV+pigment*.073);
    vec3 plank=vec3(.049,.023,.011)*(.47+.928*plankGrain);
    c=mix(c,plank,.48*floorBoard);
    direct*=1.-.263*floorBoard;
    directed*=1.-.14*floorBoard;
    ambient+=vec3(.033,.041,.055)*floorBoard;
 }
 #endif
 #ifdef SHELL
 ambient+=vec3(.343,.342,.284)*contact;
 c*=.811+.306*surfacePattern;
 #endif
 vec3 color=c*((ambient+bounce)*skyRGB+directed+direct);
 if(season==6.){
    color*=1.37;
    color+=vec3(.037,.058,.113)*c*(.444+skyvis*.523);
 }
 #ifdef POTTERY
 vec3 teaRay=reflect(-V,n);
 color+=vec3(.152,.13,.105)*skyRGB*(.491+micro*.604)*pow(max(0.,dot(teaRay,normalize(vec3(-.66,.733,.29)))),13.);
 color+=vec3(.028,.022,.017)*skyRGB*pow(1.-abs(dot(n,V)),3.);
 color+=lamps*vec3(.23,.076,.027)*pow(max(0.,teaRay.z),27.);
 #endif
 #ifdef SILK
 color+=vec3(1.,.46,.139)*lamps*3.51;
 color+=vec3(.313,.179,.043)*skyRGB;
 color*=.95+.123*micro;
 #endif
 #if defined(GLAZE)||defined(LAC)||defined(MARBLE)
 vec3 specR=reflect(-V,n);
 float stability=1.-smoothstep(.008,.115,length(fwidth(specR)));
 float lumin=.008+.317*pow(1.-abs(dot(n,V)),4.);
 float skyStrip=smoothstep(-.19,.12,specR.z)*(1.-smoothstep(.19,.45,specR.z));
 float bar=abs(fract((specR.x+specR.y)*2.61)-.5);
 float level=.16+.61*skyStrip*mix(.65,smoothstep(.044,.171,bar),stability);
 #ifdef GLAZE
 lumin=lumin*.91+.028;
 #elif defined(MARBLE)
 lumin=lumin*.42+.009;
 #else
 lumin*=.432+.19*surfacePattern;
 #endif
 lumin*=.47+.53*stability;
 color+=lumin*level*skyRGB*(.41+.832*contact);
 color+=lamps*pulse*lumin*vec3(.312,.136,.046);
 float trim=.61*pow(max(0.,sin(12.*specR.y+3.8*specR.z)),4.)*skyStrip*stability;
 color+=skyRGB*(.076*trim+.048*skyStrip)*smoothstep(.416,1.,abs(specR.x)+abs(specR.y))*lumin*1.81*stability;
 #ifdef GLAZE
 color+=skyRGB*vec3(.117,.136,.147)*stability*pow(max(0.,dot(specR,normalize(vec3(-.36,.844,.266)))),128.);
 #endif
 #endif
 vec3 H=normalize(V+L);
 float fres=pow(1.-max(dot(n,V),0.),4.);
 float NdotH=max(.0001,dot(H,n));
 float polish=clamp(shiny+glaze+wetness*.53,0.,1.);
 #ifdef LAC
 polish=.313+.212*surfacePattern-.159*lacquerLoss;
 #endif
 float normalVariance=dot(dFdx(n),dFdx(n))+dot(dFdy(n),dFdy(n));
 float edgeFilter=smoothstep(.016,.225,sqrt(normalVariance));
 polish*=inversesqrt(1.+min(4.,normalVariance*26.));
 float gloss=pow(NdotH,mix(16.,134.,polish)*(1.-.61*edgeFilter))*(1.-.78*edgeFilter);
 color+=skyRGB*vec3(.912,.95,1.)*(.00111+.013*polish+.114*polish*fres)*occ;
 color+=skyRGB*wood*vec3(.0051,.0042,.0038)*(.41+2.9*fres);
 color+=light*gloss*cosI*(.042+.36*polish+leaf*.066)*(.395+pigment);
 if(damp>.001){
   vec3 refl=reflect(-V,n);
   float skySpec=smoothstep(-.22,.69,refl.z);
   vec3 sheen=mix(horizon,zenith,skySpec);
   color+=sheen*sheen*skySpec*damp*(.022+.116*fres)*occ*(.65+.49*pigment);
   color+=light*damp*pow(NdotH,244./(1.+7.*edgeFilter))*.468/(1.+7.*edgeFilter)*cosI;
 }
 // Multi-scale occlusion measured from the furniture on each storey.
 float ao=0.;
 if(room>.001 && abs(vW.z)<.25)
   ao=texture2D(furnitureMap,(vW.xy+8.)/16.).r*room*(1.-smoothstep(.003,.186,abs(vW.z)));
 if(westRoom>.001 && abs(vW.z-3.12)<.25)
   ao=texture2D(furnitureMap,(vW.xy-vec2(-44.,47.))/12.).g*westRoom*(1.-smoothstep(.003,.177,abs(vW.z-3.12)));
 if(inStern>.001){
   vec4 a=texture2D(furnitureMap,(vW.xy-vec2(-51.,4.))/8.);
   ao=inStern*dot(a.ba,1.-smoothstep(vec2(.004),vec2(.178),abs(vW.zz-vec2(3.188,-.418))));
 }
 color*=1.-ao*(.654+.274*max(origN.z,0.))*(1.-.32*block);
 color=atmosphere(color,-V,distanceToEye);
 vec3 composed=film(color*.961);
 #ifdef LAC
 if(clipFloor<.5&&floorMix>.001&&floorHeight>3.&&abs(vW.z-floorHeight)<.01&&origN.z>.85){
   vec4 q=floorVP*vec4(vW,1.);
   vec2 uvf=q.xy/q.w*.5+.5+clamp(n.xy,vec2(-.11),vec2(.11))*.036;
   float grain=multi(vW.xy*vec2(18.,1.6));
   vec3 reflection=textureLod(floorTexture,uvf,2.19+grain*1.667).rgb;
   float grazing=.077+.235*pow(1.-max(.0,dot(V,origN)),2.);
   float weight=grazing*floorMix*(.62+.64*grain)*(1.-.827*ao);
   vec3 softWindow=pow(reflection,vec3(2.2))*vec3(1.,.933,.852);
   composed=pow(mix(pow(composed,vec3(2.2)),softWindow,weight),vec3(1./2.2));
 }
 #endif
 #ifdef PAVING
 if(clipFloor<.5 && floorMix>.001 && abs(vW.z-floorHeight)<.014 && n.z>.75 && (floorHeight<-.3||span<7.92)){
   vec4 coord=floorVP*vec4(vW,1.);
   vec2 fuv=coord.xy/coord.w*.5+.5;
   fuv+=clamp(n.xy,vec2(-.12),vec2(.12))*.029;
   if(shower>.5&&damp>.33){
     vec2 c=vW.xy*3.18,cell=floor(c);
     float age=fract(clock*1.364+rand2(cell+1.53));
     vec2 delta=fract(c)-vec2(.23)-.54*vec2(rand2(cell+.51),rand2(cell+6.17));
     float radius=length(delta);
     float drop=sin(98.*(radius-age*.452))*exp(-144.*pow(abs(radius-age*.452),2.))*(1.-smoothstep(.12,.77,age))*(1.-smoothstep(.222,.301,radius));
     fuv+=delta*drop*.074;
     composed+=vec3(.101,.12,.15)*drop*damp*damp*(1.-smoothstep(3.,10.,distanceToEye));
   }
   float strength=(.139+.316*fres)*floorMix*clamp(1.18-surfacePattern,.25,.854);
   if(floorHeight<-.3)strength=(.178+.663*fres)*damp*floorMix*clamp(1.18-surfacePattern*.563,.35,1.);
   vec3 glossImage=textureLod(floorTexture,fuv,1.516+1.326*surfacePattern-damp*1.625).rgb;
   composed=mix(composed,glossImage,vec3(.984,.949,.911)*strength);
 }
 #endif
 gl_FragColor=vec4(composed,1.);
 #if defined(SCAN) && !defined(ROCK)
 gl_FragColor.a=leafAlpha;
 #endif
}
`;
const waves=common+`
uniform sampler2D reflected,pondMap;
uniform vec4 impulses[4];
uniform float clock;
uniform mat4 projector;
float hash(vec2 p){return fract(sin(dot(p,vec2(17.23,74.62)))*5601.41);}
float noise2(vec2 a){vec2 i=floor(a),f=fract(a);f=f*f*(3.-2.*f);return mix(mix(hash(i),hash(i+vec2(1,0)),f.x),mix(hash(i+vec2(0,1)),hash(i+1.),f.x),f.y);}
uniform highp sampler3D sky;
vec2 capillary(vec2 xy,float t){
 // Five metre patches, staggered falling drops in the lee of the tree.
 vec2 k=floor(xy/3.6);
 float phase=t*.152+hash(k+vec2(.23,1.65));
 float seq=floor(phase),age=fract(phase)*6.57895;
 vec2 ctr=vec2(.26)+.48*vec2(hash(k+seq*1.83),hash(k.yx+seq*2.15+1.67));
 vec2 d=3.6*(fract(xy/3.6)-ctr);
 float r=length(d),x=r-.293*age;
 float signal=sin(94.*x)*exp(-61.*(x+.047)*(x+.047)-age*1.12);
 return d/max(.001,r)*signal*(1.-smoothstep(.58,.855,r))*smoothstep(0.,.144,age);
}
float wind(vec2 x,float t){
 return (noise2(x*vec2(1.,1.48)+t*.27)-.5)*.63+(noise2(x*vec2(2.61,3.77)-t*.416)-.5)*.219+(noise2(x*vec2(8.18,13.81)+vec2(.16,-.52)*t)-.5)*.074;
}
void main(){
 vec4 q=projector*vec4(vW,1.);
 vec2 uv=q.xy/q.w*.5+.5;
 vec2 a=vW.xy;float t=clock;
 vec3 view=normalize(cameraPosition-vW);
 float z=length(cameraPosition-vW);
 // Wave slopes follow omega^2=g*k. Crosswind ripples ride the long swells.
 float swell=gustAt(a,t);
 vec2 normalSlope=pondGradient(a,t);
 vec2 advected=a-vec2(.61,.244)*t;
 vec2 wave=vec2(wind(advected,t*.2),wind(advected.yx+3.21,-t*.26))*(.43+1.06*swell);
 wave-=normalSlope*9.524;

 vec2 jitter=vec2(noise2(a*vec2(9.98,19.17)+.613*t),noise2(a*vec2(26.,10.)-.33*t))-.5;
 vec2 ring=capillary(a,t)*(.153+moisture*.778);
 if(shower>.0){
   ring+=capillary(a*4.12+2.8,t*3.45)*1.306+capillary(a.yx*6.21+5.4,t*4.102).yx*.945;
   ring+=capillary(a*3.24+vec2(5.5,2.7),t*2.91)*.82;
 }
 if(season==4.){jitter*=.056;ring*=.019;}
 wave*=waterWind(a);
 float footprint=max(length(dFdx(a)),length(dFdy(a)));
 wave*=1.-.753*smoothstep(.079,.412,footprint);
 wave+=jitter*.078*(1.-smoothstep(.019,.087,footprint))+ring*.37*(1.-smoothstep(.012,.071,footprint));
 // Superpose damped capillary wave packets on the undisturbed surface.
 for(int i=0;i<4;i++){
   vec4 hit=impulses[i];float age=t-hit.z;
   if(age>=0.&&age<4.2){
     vec2 delta=a-hit.xy;float r=length(delta);float x=r-age*.72;
     float packet=exp(-32.*x*x-.83*age);
     float slope=(sin(39.*x)+.43*sin(66.*x+age*2.1))*packet;
     wave+=delta/max(.01,r)*slope*1.92*hit.w*smoothstep(0.,.095,age)*(1.-smoothstep(.032,.126,footprint));
   }
 }
 vec3 N=normalize(vec3(wave*.105,1.));
 vec3 glint=reflect(-view,N);
 vec4 displaced=projector*vec4(vW+glint*min(8.,z*.53),1.);
 vec2 shifted=displaced.xy/max(.01,displaced.w)*.5+.5;
 float border=min(min(uv.x,uv.y),min(1.-uv.x,1.-uv.y));
 uv+=clamp((shifted-uv)*1.26,vec2(-.048),vec2(.048))*smoothstep(0.,.055,border);
 vec2 texel=1./vec2(textureSize(reflected,0));
 vec2 blur=texel*vec2(.62,1.44)*(.365+windScale*.71+moisture*.512);
 vec3 ref=texture2D(reflected,uv).rgb*.46;
 ref+=.18*(texture2D(reflected,uv+blur).rgb+texture2D(reflected,uv-blur).rgb);
 ref+=.09*(texture2D(reflected,uv+blur*vec2(-.63,2.31)).rgb+texture2D(reflected,uv-blur*vec2(-.63,2.31)).rgb);
 vec2 sh=texture(sky,(vW+vec3(76.,54.,2.07))/vec3(144.,144.,12.)).rg;
 // Air/water interface. March the transmitted ray into the measured
 // shoreline profile, stopping at the bed or a submerged plant.

 float nw=clamp(dot(N,view),.002,1.);
 vec3 ray=refract(-view,N,1./1.333);
 float ct=max(.001,-dot(ray,N));
 float rs=(nw-1.333*ct)/(nw+1.333*ct);
 float rp=(1.333*nw-ct)/(1.333*nw+ct);
 float fres=.5*(rs*rs+rp*rp);
 float sun=sunRGB.r>.001?sunAt(vW,vec3(0,0,1),sunVector.z,mix(sh.r,sh.g,afternoon))*sunRGB.r:0.;
 float path=0.,stem=0.;
 vec2 shift=vec2(76.,54.);
 bool bloom=season==0.||season==2.||season==5.;
 for(int i=0;i<9;i++){
   vec2 lake=texture2D(pondMap,(a+ray.xy*path+shift)/144.).rg;
   float remaining=lake.x*1.59375+ray.z*path;
   if(bloom)stem=max(stem,lake.y*exp(-2.65*path));
   path+=clamp(remaining/max(.66,-ray.z),-.108,.194);
   if(remaining<.008)break;
 }
 vec2 bottom=a+ray.xy*path;
 float silt=noise2(bottom*1.86+noise2(bottom*.65)*2.18);
 float grain=mix(noise2(bottom*33.),.5,smoothstep(.012,.058,footprint));
 vec3 filterRGB=exp(-vec3(2.61,1.42,1.81)*path);
 vec3 sediment=mix(vec3(.065,.056,.038),vec3(.188,.149,.093),silt)*(.67+.58*grain);
 // Cyan-green water body and quieter silt variation at depth.
 vec3 scatter=mix(vec3(.024,.061,.059),vec3(.041,.079,.069),silt);
 filterRGB*=mix(vec3(1.),vec3(.85,.86,.93),smoothstep(.45,1.18,path));
 vec3 under=mix(scatter,sediment,filterRGB);
 under=mix(under,vec3(.027,.051,.014),min(.81,stem*1.09)*(1.-smoothstep(.028,.126,footprint)));
 under*=skyRGB*(.408+.94*sh.r)+sunRGB*sun*.078;
 float rippleLight=clamp(dot(N.xy,vec2(.68,.73))*5.3,-.38,.38);
 under*=1.+rippleLight*(.23+.178*sun);
 under+=vec3(.0028,.0046,.0048)*max(0.,rippleLight)*skyRGB;
 under+=pow(max(0.,dot(glint,sunVector)),381.)*sunRGB*sun*1.13;
 float edge=min(min(uv.x,uv.y),min(1.-uv.x,1.-uv.y));
 ref=(exp2(ref*7.592457)-1.)*.0625;
 vec3 skyFallback=pow(max(vec3(0.),mix(horizon,zenith,clamp(glint.z,0.,1.))),vec3(2.45))*.78;
 ref=mix(skyFallback,ref,smoothstep(-.004,.0,edge));
 // Reflection pixels are already encoded with the camera response downstream.
 vec3 color=film(mix(atmosphere(under,-view,z),ref,fres));
 gl_FragColor=vec4(color,1.);
}
`;
// Group by the spatial bounds of each patch. Buffers are shared by all draw calls.
function patches(g,m,name){
 const idx=g.index.array,xyz=g.attributes.position.array,cell=14;
 if(idx.length<70000||name==='树叶 03'||name.startsWith('菡萏')){
    const o=new T.Mesh(g,m);o.name=name;scene.add(o);return
 }
 const bins=new Map();
 for(let i=0;i<idx.length;i+=3){
    const a=idx[i]*3,k=Math.floor(xyz[a]/cell)+32*Math.floor(xyz[a+1]/cell);
    if(!bins.has(k))bins.set(k,[]);
    bins.get(k).push(idx[i],idx[i+1],idx[i+2])
 }
 for(const list of bins.values()){
    const tile=new T.BufferGeometry();for(const key in g.attributes)tile.setAttribute(key,g.attributes[key]);
    tile.setIndex(new T.BufferAttribute(new Uint32Array(list),1));
    const box=new T.Box3(),v=new V();
    for(const it of list)box.expandByPoint(v.fromArray(xyz,it*3));
    tile.boundingSphere=box.expandByScalar(.47).getBoundingSphere(new T.Sphere());
    let o=new T.Mesh(tile,m);o.name=name;scene.add(o);
 }
}
const forests=[],fr=new T.Frustum(),vp=new T.Matrix4();
function restoreInstancing(){
 for(const {o,list} of forests){
   if(habitat===4&&o.userData.evergreen){let cnt=0;for(let i=0;i<list.length;i++)if(o.userData.evergreen[i])o.instanceMatrix.array.set(list[i],16*cnt++);o.count=cnt;o.instanceMatrix.needsUpdate=true;continue}
   if(o.count===list.length)continue;
   o.count=list.length;for(let i=0;i<list.length;i++)o.instanceMatrix.array.set(list[i],16*i);
   o.instanceMatrix.needsUpdate=true;
 }
}
function trim(view){
 fr.setFromProjectionMatrix(vp.multiplyMatrices(view.projectionMatrix,view.matrixWorldInverse));
 for(const {o,spheres,list} of forests){
    if(!o.visible)continue;
    if(!fr.intersectsSphere(o.boundingSphere)){o.count=0;continue}
    let j=0;
    for(let i=0;i<spheres.length;i++){
      if(habitat===4&&o.userData.evergreen&&!o.userData.evergreen[i])continue;
      let a=spheres[i];if(!fr.intersectsSphere(a))continue;
      o.instanceMatrix.array.set(list[i],16*j++);
    }
    o.count=j;if(j)o.instanceMatrix.needsUpdate=true;
 }
}
function instances(geo,m,depth,key,matrices,species){
 const bins=new Map();
 for(let data of matrices){
    let cell=Math.floor(data[12]/16)+16*Math.floor(data[13]/16);
    if(!bins.has(cell))bins.set(cell,[]);
    bins.get(cell).push(data)
 }
 for(const list of bins.values()){
    const o=new T.InstancedMesh(geo,m,list.length);
    list.forEach((v,i)=>o.setMatrixAt(i,new T.Matrix4().fromArray(v)));
    o.userData.depth=depth;o.name=key;
    if(!geo.boundingSphere)geo.computeBoundingSphere();
    o.computeBoundingSphere();o.boundingSphere.radius+=.52;
    const spheres=list.map(v=>geo.boundingSphere.clone().applyMatrix4(new T.Matrix4().fromArray(v)));
    for(let a of spheres)a.radius+=.51;
    forests.push({o,spheres,list});
    if(key==='春叶'){
       o.userData.show=[0,1,2,3,5,6];
       o.userData.evergreen=list.map(m=>species===1||m[12]<-70||m[12]>56||m[13]<-25||m[13]>68-Math.max(0,(m[12]+24)*.15)||m[13]>52&&m[12]>36);
       if(o.userData.evergreen.some(Boolean))o.userData.show.push(4);
    }
    scene.add(o);
 }
}

async function loadScene(){
 await Promise.all([metadata('petals','petal'),metadata('scans','scans')]);
 renderer=new T.WebGLRenderer({canvas:$('canvas'),antialias:false,powerPreference:'low-power',preserveDrawingBuffer:true});
 renderer.debug.onShaderError=(gl,program,vs,fs)=>{window.shaderLog=(window.shaderLog||"")+gl.getProgramInfoLog(program)+gl.getShaderInfoLog(vs)+gl.getShaderInfoLog(fs)}; 
 const petalData=JSON.parse(txt('petals'));
 let [models,scatter,data,light,paint]=await Promise.all([inflate('models'),inflate('scatter'),inflate('geometry'),inflate('light'),Promise.all(Object.entries(JSON.parse(txt('maps'))).map(async([name,url])=>{
 let t=await new T.TextureLoader().loadAsync(url);t.wrapS=t.wrapT=T.RepeatWrapping;t.anisotropy=8;return [name,t]}))]);
 let sky=new T.Data3DTexture(new Uint8Array(light),320,320,96);sky.format=T.RGFormat;sky.type=T.UnsignedByteType;sky.magFilter=sky.minFilter=T.LinearFilter;sky.unpackAlignment=1;sky.needsUpdate=true;
 volumes=loadVolumes(scatter);
 const extra=await inflate('detail');
 function grid(offset,size,channels){
   const t=new T.DataTexture(new Uint8Array(extra,offset,size*size*channels),size,size,channels===4?T.RGBAFormat:T.RGFormat);
   t.magFilter=t.minFilter=T.LinearFilter;t.needsUpdate=true;return {value:t}
 }
 air.captureLinear={value:0};air.furnitureMap=grid(0,1024,4);air.pondMap=grid(4194304,2048,2);
 let bounced=volumes[0];
 updateGI=makeLighting(T,air,await inflate('field'),shadeVP,shadowDepth,clouds);
 air.solarGI.value=volumes[habitat===6?4:1+Math.min(period,3)];
 const anchor=rootIndex(JSON.parse(txt("roots")),T);
 let textures=Object.fromEntries(paint);let offset=0,view=new DataView(data);
 for(let [name,file,rgb,rep,r] of JSON.parse(txt('meta'))){
 let nv=view.getUint32(offset,true),ni=view.getUint32(offset+4,true);offset+=8;
 const pp=new Float32Array(nv*3),idx=new Uint32Array(ni);
 let pr=[0,0,0],last=0;
 for(let j=0;j<nv*3;j++){let k=j%3;pr[k]+=view.getInt32(offset,true);offset+=4;pp[j]=pr[k]/8000}
 for(let j=0;j<ni;j++){last+=view.getInt32(offset,true);offset+=4;idx[j]=last}
 const g=new T.BufferGeometry();g.setAttribute('position',new T.BufferAttribute(pp,3));g.setIndex(new T.BufferAttribute(idx,1));
 const u=v=>({value:v});
 const defines=file?{TEX:1}:{};
 if(/荷叶|菡萏|树叶/.test(name)){
    const local=new Int8Array(data,offset,nv*2);offset+=nv*2;g.setAttribute('disk',new T.BufferAttribute(new Int8Array(local),2,true));if(name.startsWith('荷叶'))defines.PAD=1;else if(name.startsWith("菡萏"))defines.BUD=1;
 }
 if(defines.BUD){
    const pos=new Float32Array(Uint8Array.from(atob(petalData[name]),c=>c.charCodeAt(0)).buffer);
    const uv=new Float32Array(pos.length/3*2),ids=[];
    for(let k=0;k<pos.length/3;k++){
        let j=Math.floor(k/21)%29,i=k%21;
        uv[2*k]=j/28;uv[2*k+1]=i/20;
        if(i<20&&j<28)ids.push(k,k+1,k+22,k,k+22,k+21)
    }
    g.setAttribute('position',new T.BufferAttribute(pos,3));g.setAttribute('disk',new T.BufferAttribute(uv,2));g.setIndex(ids)
 }
 if(/石凳|铺地|青石/.test(name))defines.PAVING=1;
 if(/脊灰|青瓦/.test(name))defines.TILE=1;
 if(/湖石|荷叶|古树|菡萏|青苔/.test(name)){g.computeVertexNormals();defines.SMOOTH_SHAPE=1;if(name.startsWith("湖石"))defines.ROCK=1}
 if(name.startsWith('树叶'))defines.BREEZE=1;
 if(name.startsWith('古树'))defines.TWIG=1;
 if(/^(荷叶|菡萏|荷梗|花蕊|莲蓬)/.test(name)){defines.AQUATIC=1;anchor(g)}
 if(/花梨|紫檀|枣木|栗壳|乌木/.test(name))defines.LAC=1;
 if(/白瓷|青釉|钴蓝|铜饰|紫砂|灯纱/.test(name)){g.computeVertexNormals();defines.SMOOTH_SHAPE=1;}
 if(/铜饰|白瓷|青釉|钴蓝/.test(name))defines.GLAZE=1;
 if(/盆叶|盆花/.test(name))defines.BOTANY=1;
 if(/紫砂|茶汤/.test(name))defines.POTTERY=1;
 if(/云石/.test(name))defines.MARBLE=1;
 if(/明瓦/.test(name))defines.SHELL=1;
 if(/灯纱/.test(name))defines.SILK=1;
 if(textures['@'+file])defines.RELIEF=1;
 if(name.startsWith('古树'))defines.BARK=1;
 const m=new T.ShaderMaterial({side:T.DoubleSide,defines,vertexShader:vertex,fragmentShader:frag,uniforms:{...air,floorHeight,floorTexture,floorVP,clipFloor,floorMix,shadeVP,sunlightMap:shadowDepth,clock:time,sky:u(sky),bounced:u(bounced),fracture:u(textures['rock_pitted_mossy.jpg']),relief:u(textures['@'+file]||null),paint:u(textures[file]||null),tint:u(new V(...rgb)),rep:u(new V(...rep)),gain:exposure,leaf:u(+/树叶|荷叶|盆叶|盆花/.test(name)),plaster:u(+/粉壁|墙脚/.test(name)),wet:u(+/湖石/.test(name)),wood:u(+/栗壳漆/.test(name)),shiny:u((1-r)**2)}})
 patches(g,m,name)}
 if(offset!==data.byteLength)throw Error('geometry')
 let ptr=0;
 const reg=new Map(), u=v=>({value:v});
 let sapling=0;
 for(const {key,nv,ni,matrices,crown,species} of JSON.parse(txt('scans'))){
   const geo=new T.BufferGeometry(),take=(type,n)=>{let d=new type(models,ptr,n);ptr+=n*4;return d};
   geo.setAttribute('position',new T.BufferAttribute(take(Float32Array,nv*3),3));
   geo.setAttribute('uv',new T.BufferAttribute(take(Float32Array,nv*2),2));
   geo.setIndex(new T.BufferAttribute(take(Uint32Array,ni),1));geo.computeVertexNormals();
   const rock=key.startsWith('rock'),file=key+'_diff.jpg',tex=textures[file];
   const family=crown?key+'_'+species:key;
   if(!reg.has(family)){
     const defines={SCAN:1,SMOOTH_SHAPE:1,RELIEF:1};if(rock)defines.ROCK=1;if(crown)defines.CANOPY=1;
     const rgb=crown?[[.453,.563,.337],[.31,.422,.236],[.543,.487,.259],[.429,.514,.286]][species]:rock?[.711,.751,.697]:key==='shrub_03'?[.464,.53,.311]:key==='fern_02'?[.741,.871,.531]:[.707,.85,.526];
     const m=new T.ShaderMaterial({side:T.DoubleSide,defines,vertexShader:vertex,fragmentShader:frag,uniforms:{...air,clipFloor,shadeVP,sunlightMap:shadowDepth,clock:time,sky:u(sky),bounced:u(bounced),fracture:u(textures['rock_pitted_mossy.jpg']),relief:u(textures['@'+file]),paint:u(tex),tint:u(new V(...rgb)),rep:u(new V(1,1,1)),gain:exposure,leaf:u(+!rock),plaster:u(0),wet:u(+rock),wood:u(0),shiny:u(rock?.091:.04)}});
     m.alphaToCoverage=!rock;
     const depth=rock?null:new T.MeshDepthMaterial({side:T.DoubleSide,colorWrite:false,map:tex,alphaTest:.463});
     reg.set(family,{m,depth})
   }
   const {m,depth}=reg.get(family);instances(geo,m,depth,crown?"春叶":key,matrices,species)
 }
 if(ptr!==models.byteLength)throw Error('instances');
 install(scene,time,exposure,common,shadeVP,shadowDepth,clipFloor);showSeason(scene,habitat);shadeGarden();
 const skyGeo=new T.SphereGeometry(154,48,32);
 const skyMat=new T.ShaderMaterial({side:T.BackSide,depthWrite:false,uniforms:{...air,env:u(textures.clouds),gain:exposure},
 vertexShader:'varying vec3 dir; void main(){dir=position;gl_Position=projectionMatrix*viewMatrix*vec4(position+cameraPosition,1.);}',
 fragmentShader:climateGLSL+breezeGLSL+`varying vec3 dir;uniform sampler2D env;uniform float gain,captureLinear;
 void main(){
 vec3 d=normalize(dir);vec2 uv=vec2(.5-(atan(d.y,d.x)+1.32)/6.283185,.5+asin(d.z)/3.141593);
 vec3 c=textureLod(env,uv+vec2(-.00071,.000055)*breezeTime,0.).rgb;
 vec2 p=(d.xy*(23./max(.16,d.z))-vec2(2.06,.83)*breezeTime)*.103;
 float g=sin(p.x+.62*sin(p.y*1.71))+.62*sin(p.y+p.x*.52)+.32*cos(p.x*2.39-p.y*.78);
 c=mix(c,vec3(.89,.898,.909),.26*smoothstep(-.46,1.56,g)*smoothstep(.08,.39,d.z));
 float high=smoothstep(-.072,.582,d.z);
 float h=pow(max(0.,dot(d,sunVector)),14.);
 vec3 skyTint=mix(horizon,zenith,high);
 float cloudTone=dot(c,vec3(.27,.61,.12));
 vec3 base=(mix(c,vec3(cloudTone),.46)+.71*(cloudTone-.887))*skyTint;
 base=mix(base,base*vec3(.927,.972,1.03),smoothstep(.0,.53,d.z)*.76);
 base*=.961;
 float disc=smoothstep(.999975,.999994,dot(d,sunVector));
 if(season==6.){
   float a=length(d-sunVector);
   float discMoon=1.-smoothstep(.011,.013,a);
   base+=vec3(.786,.881,1.)*(.166*exp(-a*9.)+.243*exp(-a*42.)+.854*discMoon);
 }else base+=sunRGB*(.144*h+.488*pow(h,22.)+disc*1.58);
 if(captureLinear>.5){
    vec3 skyEnergy=pow(max(vec3(0.),base),vec3(2.45))*.904;
    gl_FragColor=vec4(log2(1.+skyEnergy*16.)/7.592457,1.);
    return;
 }
 vec3 radiance=base*pow(gain,.303);
 vec3 skyTop=.764+.234*(1.-exp(-4.285*max(vec3(0.),radiance-.764)));
 gl_FragColor=vec4(clamp(min(vec3(.764),radiance)+skyTop-.764,.014,.998),1.);
 }`});
 const skyDome=new T.Mesh(skyGeo,skyMat);skyDome.frustumCulled=false;skyDome.renderOrder=3;scene.add(skyDome);skydome=skyDome;rain=rainMesh(time);scene.add(rain);
 floorRT=new T.WebGLRenderTarget(600,416,{generateMipmaps:true,minFilter:T.LinearMipmapLinearFilter});
 floorRT.texture.generateMipmaps=true;
 rt=new T.WebGLRenderTarget(896,504);const waterMat=new T.ShaderMaterial({side:T.DoubleSide,defines:{LAKE:1},vertexShader:vertex,fragmentShader:waves,uniforms:{...air,sky:{value:sky},shadeVP,sunlightMap:shadowDepth,reflected:{value:rt.texture},clock:time,projector:refM,gain:exposure}})
 const plane=new T.PlaneGeometry(160,118,400,295);plane.translate(-6,16,-1.42);water=new T.Mesh(plane,waterMat);water.userData.pond=true;scene.add(water);
 resize();window.addEventListener('resize',resize);
 ready=true;$('enter').disabled=false;$('enter').textContent='入园漫游　→';requestAnimationFrame(loop)
}
function roomWeight(){
 const {x,y}=cam.position;
 return 1-smoothBlend(.86,1.11,Math.min(Math.max(Math.abs(x)/7.06,Math.abs(y)/5.56),
  Math.max(Math.abs(x+38)/6.57,Math.abs(y-53)/4.26),Math.max(Math.abs(x+44)/6.844,Math.abs(y-8)/2.417),
  Math.max(Math.abs(x+19.25)/5.58,Math.abs(y+18.6)/2.18)));
}
function smoothBlend(a,b,x){let t=clamp((x-a)/(b-a),0,1);return t*t*(3-2*t)}
function draw(mirror){
 if(!panel.hidden)mapPos();
 const west=cam.position.x< -34.99||cam.position.x< -18&&cam.position.y<26||cam.position.x< -11&&cam.position.y<3;
 $('task').classList.toggle('west',west);
 const island=!west&&(cam.position.y>29.05||cam.position.x< -11);
 $('task').classList.toggle('island',island);
 const eastern=!island&&cam.position.x>=6.62&&cam.position.y>5.38;
 if($('task').classList.contains('outside')!==eastern)$('task').classList.toggle('outside',eastern);
 
 let v=new V(Math.sin(yaw)*Math.cos(pitch),Math.cos(yaw)*Math.cos(pitch),Math.sin(pitch));cam.lookAt(cam.position.clone().add(v));cam.updateMatrixWorld();
 nearShadow(renderer,scene,cam,trim,time.value,quality,sunChanged);
 updateGI(renderer,time.value,quality,sunChanged);sunChanged=false;
 if(mirror||time.value-mirrorAt>[.174,.119,.413][quality]){
 mirrorAt=time.value;
 reflection.copy(cam);reflection.position.z=-2.84-cam.position.z;
 reflection.up.set(0,0,-1);v.z*=-1;reflection.lookAt(reflection.position.clone().add(v));reflection.updateMatrixWorld();
 refM.value.multiplyMatrices(reflection.projectionMatrix,reflection.matrixWorldInverse);
 water.visible=false;rain.visible=false;floorMix.value=0.;
 if(!(Math.abs(cam.position.x)<5.4&&Math.abs(cam.position.y)<3.8&&v.y<-.66)){air.captureLinear.value=1;renderer.setRenderTarget(rt);trim(reflection);renderer.render(scene,reflection);air.captureLinear.value=0;}
 const reach=Math.max(Math.abs(cam.position.x),Math.abs(cam.position.y));
 const footpath=cam.position.x>8.38&&cam.position.y>5.4&&Math.abs(height(cam.position.x,cam.position.y)-1.097)<.02;
 const terrace=air.moisture.value>.2&&(cam.position.y< -5.81||footpath);
 const study=Math.max(Math.abs(cam.position.x+38)/5.14,Math.abs(cam.position.y-53.64)/3.02);
 const boat=Math.max(Math.abs(cam.position.x+47.26)/2.58,Math.abs(cam.position.y-8)/2.13);
 const upper=smoothBlend(3.38,4.02,cam.position.z)*(1-smoothBlend(.95,1.17,Math.min(study,boat)));
 if(reach<7.75||terrace||upper>.001){
    floorHeight.value=upper>.001?(study<boat?3.12:3.188):terrace?(footpath?-.45:-.501):0;
    reflection.position.z=2*floorHeight.value-cam.position.z;
    reflection.lookAt(reflection.position.clone().add(v));reflection.updateMatrixWorld();
    floorVP.value.multiplyMatrices(reflection.projectionMatrix,reflection.matrixWorldInverse);
    clipFloor.value=1;floorTexture.value=null;renderer.setRenderTarget(floorRT);trim(reflection);renderer.render(scene,reflection);clipFloor.value=0;
    floorTexture.value=floorRT.texture;floorMix.value=upper>.001?upper:terrace?1:clamp((7.85-reach)/1.1,0,1);
 }
 renderer.setRenderTarget(null);water.visible=true;rain.visible=forecast===2;
 }
 post();dirty=false
}
const between=(x,a,b)=>x>=a&&x<=b;
function hallWalk(x,y){
 const a=Math.abs(x),b=Math.abs(y);
 if(y< -11.84||y>7.61||a>7.041)return false;
 if(y< -5.13&&a>(y< -6.56?3.87:1.529))return false;
 if(y>5.065&&a>6.314)return false;
 if(b>=3.67&&b<=4.13&&a>=1.657&&a<=6.08)return false;
 if(a>=5.62&&a<=6.07&&b>=.752&&b<=4.12)return false;
 if(a>1.616&&a<6.126&&b>4.74&&b<5.14)return false;
 if(a>6.643&&b>1.626&&b<5.01)return false;
 if(a>1.448&&a<5.925&&b>1.838&&b<3.883)return false;
 if((a-5.49)**2+(b-1.44)**2<.239)return false;
 if(x*x+y*y<.953||((a-.725)**2+(b-.748)**2)<.182)return false;
 return true
}
// Map coordinates match Blender's +Y axis. Opening envelopes include camera clearance.
function lane(x){
 const w=clamp((x-8.2)/31,0,1),a=Math.PI*w;
 return 6.54+2.61*w*w*(3-2*w)+(.68*Math.sin(2*a)-.25*Math.sin(4*a))*Math.sin(a)**2
}
function roadZ(x){return x<8.2?-.45*clamp((x-6.68)/1.35,0,1):-.45+.245*Math.max(0,1-Math.abs(x-43.4)/4.4)**1.25}
const [paths,hubs]=[[["梧竹北岸",1.68,0,[[48,28.94,-0.45],[48,33,-0.45]]],["三曲桥",1.59,1,[[48,33,-0.45],[44,33,-0.35],[42,31.8,-0.33],[39,31.8,-0.32],[37,33,-0.32]]],["东山橘径",1.67,0,[[37,33,-0.32],[34,34,0.17],[31,35.4,1.02],[29.8,39,2.15],[28.4,40.88,2.62],[26,41,2.62]]],["待霜亭西坡",1.67,0,[[26,41,2.62],[23.5,41,2.62],[20,40,1.68],[17.5,38,0.75],[15,38,0.34]]],["两山溪桥",1.57,1,[[15,38,0.34],[10,38,0.34]]],["雪香云蔚东径",1.78,0,[[10,38,0.34],[7.4,38,0.83],[4.4,39,1.93],[0,39,1.93]]],["梅林山径",1.8,0,[[0,39,1.93],[-4.5,39,1.93],[-9,41,1.32],[-14,40,0.79],[-18,37,0.18],[-20,34,-0.29],[-23,32,-0.34],[-25,31,-0.34]]],["荷风东汀",1.84,1,[[-25,31,-0.34],[-28,29,-0.19],[-34,29,-0.19]]],["荷风南汀",1.8,1,[[-34,29,-0.19],[-31,24,-0.19],[-27,23,-0.28],[-24,20,-0.37],[-22,16,-0.4],[-18,14,-0.45],[-15,10,-0.45]]],["倚玉轩",1.97,0,[[-15,10,-0.45],[-14,6.54,-0.45],[-8.28,6.54,-0.45],[-6.24,6.54,0]]],["西曲桥",1.72,1,[[-34,29,-0.19],[-40,29,-0.19],[-43,32,-0.28],[-47,32,-0.29],[-49,35,-0.34],[-53,36,-0.34]]],["柳荫路曲",2.04,0,[[-53,36,-0.34],[-58,38,-0.36],[-60,43,-0.37],[-59,52,-0.36],[-55,55,-0.35],[-51,53,-0.32]]],["见山楼西廊",2.19,2,[[-51,53,-0.32],[-44.15,53,-0.24],[-38,53,-0.24]]],["见山楼北廊",2.13,2,[[-38,53,-0.24],[-38,57,-0.24],[-36,60,-0.28],[-31,65,-0.34]]],["北岸松径",1.85,0,[[-31,65,-0.34],[-20,65,-0.36],[-8,63,-0.38],[4,62,-0.36],[14,60,-0.37],[25,58,-0.38],[35,56,-0.36],[40,54,-0.35]]],["绿漪亭东径",1.77,0,[[40,54,-0.35],[45,53,-0.36],[47,49,-0.39],[48,42,-0.42],[48,33,-0.45]]],["西山北麓",1.57,0,[[-18,37,0.18],[-16,44,0.23],[-10,49,0.33],[-4,50,0.56],[3,49,0.51],[7,46,0.56],[7.4,38,0.83]]],["香洲水岸",1.83,0,[[-53,36,-0.34],[-61,32,-0.41],[-66,26,-0.43],[-65,18,-0.48],[-60,13,-0.49],[-53,11,-0.48],[-51,8,-0.42],[-47,8,-0.42],[-39,8,-0.42],[-34.5,8,-0.42],[-31,8,-0.42]]],["水院西岸",1.88,0,[[-31,8,-0.42],[-30,4,-0.45],[-28,0,-0.48],[-26,-4,-0.5],[-26,-9.5,-0.5],[-24.5,-9.5,-0.5]]],["小飞虹",2.14,2,[[-24.5,-9.5,-0.5],[-21,-9.5,-0.205],[-17.5,-9.5,-0.205],[-14,-9.5,-0.5]]],["堂西夹道",1.94,0,[[-14,6.54,-0.45],[-14,1,-0.46],[-13.01,-7.45,-0.5],[-13.01,-9.5,-0.5],[-14,-9.5,-0.5],[-9,-10,-0.51],[-3.6,-10,-0.5]]],["枇杷园",1.86,0,[[3.6,-10,-0.5],[9,-10,-0.51],[13,-13,-0.51],[15,-17,-0.52],[20,-18,-0.51],[27,-17,-0.52],[33,-13,-0.51],[39,-13,-0.51],[44,-10,-0.49],[48,-6,-0.48],[51.98,1,-0.46],[52.17,5.7,-0.45],[51.57,7.48,-0.45],[51.81,8.94,-0.45]]],["小沧浪西廊",1.88,2,[[-26,-9.5,-0.5],[-26,-18.6,-0.5],[-24.5,-18.6,-0.5]]],["小沧浪",2.59,2,[[-24.5,-18.6,-0.5],[-19.25,-18.6,-0.5],[-14,-18.6,-0.5]]],["水院东廊",1.94,2,[[-14,-18.6,-0.5],[-12.5,-18.6,-0.5],[-12.5,-9.5,-0.5],[-14,-9.5,-0.5]]],["爬山廊",1.66,2,[[-55,55,-0.35],[-53,55.46,-0.28],[-44.42,55.46,3.12],[-42.3,55.15,3.12]]],["藕香榭南廊",1.45,0,[[-43.3,53,-0.24],[-43.3,49.88,-0.24],[-32.7,49.88,-0.24],[-32.7,53,-0.24],[-38,53,-0.24]]],["观桥石矶",1.47,0,[[-28,0,-0.48],[-25,0,-0.48],[-23,1.4,-0.47],[-21,1.4,-0.47]]]],[[26,41,2.62,1.94,"待霜亭"],[0,39,1.93,2.42,"雪香云蔚亭"],[-34,29,-0.19,2.31,"荷风四面亭"],[-53,36,-0.34,1.25,"柳荫路曲"],[-38,53,-0.24,2.18,"见山楼"],[40,54,-0.35,1.87,"绿漪亭"],[-14,6.54,-0.45,1.89,"倚玉轩"],[-39,8,-0.42,1.91,"香洲"],[-19.25,-18.6,-0.5,1.58,"小沧浪"],[27,-17,-0.52,1.84,"玲珑馆"],[39,-13,-0.51,1.56,"听雨轩"]]];
const spans=paths.flatMap(([name,w,k,pts])=>pts.slice(1).map(([x,y,z],i)=>{
 const [a,b,c]=pts[i],u=x-a,v=y-b;
 return {name,a,b,c,u,v,dz:z-c,l:1/(u*u+v*v),r:w*.5-(k===2?.36:k?.28:.214)}
}));
function gardenWay(x,y){
 // The western arcade climbs separately from the lower gallery.
 const upstairs=typeof baseZ==='number'&&baseZ>3.8;
 if(upstairs && x>-42.98&&x<-32.37&&y>49&&y<57.3){
    if(x>-42.615&&x< -41.45&&y>55.293)return null;
    if(x>=-42.32&&x<=-33.72&&y>=51.25&&y<=56.06){
       if((Math.abs(x+38.64)<1.406&&Math.abs(y-52.60)<.612)||
         (Math.abs(x+38.61)<.515&&Math.abs(y-53.436)<.48)||
         (Math.min(Math.abs(x+41.47),Math.abs(x+35.28))<.61&&y<54.185&&y>51.53)||
         (Math.abs(x+38.26)<1.78&&y>55.419)||
         (Math.min(Math.abs(x+42.04),Math.abs(x+34.09))<.53&&y>55.485))return null;
       return [3.12,'见山楼上层'];
    }
    if(x>=-42.32)return null;
 }
 if(x> -43.79&&x< -32.25&&y>49.21&&y<56.77){
    if(!upstairs&&y<54.82&&y>51.18&&x> -41.91&&x<-34.1)return [-.24,'藕香榭'];
 }
 // The half-flight is separated from the walk below it.
 if(x>-50.31&&x<-44.32&&y>5.8&&y<10.15){
    if(y>=9.10&&y<9.56&&x>=-49.29&&x<=-45.254){
       if(x<-48.65&&upstairs)return null;
       return [-.418+3.606*clamp((x+48.65)/2.7,0,1),'香洲木梯'];
    }
    if(upstairs){
       if(x<-49.36||x>-45.16||y<6.48||y>9.56)return null;
       if(x< -45.82&&y>8.71||x> -49.001&&y<7.49&&x< -45.61||x< -48.68&&y<8.73)return null;
       return [3.188,'香洲尾楼'];
    }
    if(y>8.71&&y<9.1&&x>=-49.29&&x< -48.74)return [-.418,"香洲梯脚"];
    if(y>8.73&&!(x>=-49.29&&x< -48.74)||y<7.241)return null;
 }
 if(x>-49.74&&x< -33.07&&Math.abs(y-8)<(x< -39.5? .968:1.28))return [-.42,'香洲'];
 if(x>-24.14&&x< -14.33&&Math.abs(y+18.6)<1.18)return [-.5,'小沧浪'];

 if(y<28.9&&y>19&&x>42)return null;
 if(Math.abs(x)<6.28&&y>4&&y<9)return null;
 let best=null,dist=Infinity;
 for(let s of spans){
   let rx=x-s.a,ry=y-s.b,t=clamp((rx*s.u+ry*s.v)*s.l,0,1),d=(rx-t*s.u)**2+(ry-t*s.v)**2;
   if(d<=s.r*s.r&&d<dist){best=[s.c+t*s.dz,s.name];dist=d}
 }
 for(let [a,b,c,r,name] of hubs){
   let d=(x-a)**2+(y-b)**2;
   if(name==='见山楼'&&Math.abs(x-a)>1.04&&Math.abs(y-b)>1.7)continue;
   if(name==='香洲'||name==='小沧浪')continue;
   if(d<r*r)return [c,name];
 }
 return best
}

function walk(x,y){
 if(gardenWay(x,y))return true;
 if(x<6.3&&hallWalk(x,y))return true;
 if(x>=6.3&&x<6.8&&hallWalk(x,y))return true;
 if(between(x,6,51.989)&&Math.abs(y-lane(x))<(x<39.3?.809:x<47.51?.834:.919))return true;
 if(between(x,48.988,51.86)&&between(y,7.99,10.31))return true;
 if((x-52.06)**2+(y-10.81)**2<.119)return false;
 if(between(x,51.698,52.821)&&between(y,8.18,29.491))return true;
 if(between(x,43.26,52.764)&&between(y,20.967,29.012)){
   let a=Math.abs(x-48),b=Math.abs(y-25);
   if((a>2.63&&a<3.343&&b>.475&&b<3.345)||(b>2.63&&b<3.343&&a>.475&&a<3.345))return false;
   if((between(a,1.61,2.31)&&between(b,.66,2.26))||(between(b,1.61,2.31)&&between(a,.66,2.26)))return false;
   if(a>1.206&&a<1.895&&b>.641&&b<1.783||b>1.206&&b<1.895&&a>.641&&a<1.783)return false;
   if(a>3.36&&b>3.36&&x<51.71)return false;
   if(a>3.32&&b>.55&&x<51.66||b>3.32&&a>.55&&x<51.66)return false;
   return true
 }
 return false
}
function height(x,y){
 const path=gardenWay(x,y);if(path)return path[0]+1.547;
 if(y>16&&x>42)return 1.547-.45*clamp((Math.max(Math.abs(x-48),Math.abs(y-25))-3.038)/.85,0,1);
 if(x>6.39&&y>5.37)return 1.547+roadZ(x);
 return 1.547-.50*clamp((-y-5.25)/1.15,0,1)
}
function district(x,y){
 const path=gardenWay(x,y);if(path)return path[1];
 if(x<6.62)return y< -5.35?'南庭':y>5.16?'北月台':'远香堂';
 if(x<38.3)return '荷塘南岸';
 if(x<47.37&&y<16)return '倚虹桥';
 if(y<11.25)return '倚虹亭';
 if(x>51.54)return '东复廊';
 return '梧竹幽居'
}

let lastWater=0,poseTimer=0;
 // During motion, bound raster cost. Return to full framing on stopping.
 let reduced=false,settleAfter=0;
 function travelRes(fast){
    fast=!!fast&&quality!==1&&roomWeight()<=.012;
    if(reduced===fast||filmExposure)return;
    reduced=fast;applyRaster(fast)
 }
function loop(t){
 requestAnimationFrame(loop);
 if(!playing||!foreground||document.hidden||$('guide').open||!$('almanac').hidden&&!dirty){climateTick=0;return}
 if(t-previous<32)return;let dt=Math.min(.12,(t-(previous||t))*.001);previous=t;
 if(!climateTick)climateTick=t;
 if(windMode!==3){
    const elapsed=Math.min(.24,(t-climateTick)*.001);
    time.value+=elapsed;
    air.windGain.value+=(targetGain-air.windGain.value)*(1.-Math.exp(-elapsed/.49));
 }
 climateTick=t;
 if(auto){travelRes(true);follow(dt);return}
 const axis=(a,b)=>Number(!!keys[a])-Number(!!keys[b]);
 let forward=axis('KeyW','KeyS')+axis('ArrowUp','ArrowDown')-ty,side=axis('KeyD','KeyA')+tx;
 if(forward||side||drag||keys.ArrowRight||keys.ArrowLeft){settleAfter=t+228;travelRes(true)}else if(t>settleAfter)travelRes(false);
 let k=axis('ArrowRight','ArrowLeft');
 if(k){yaw+=k*dt*1.1;dirty=true}
 let len=Math.hypot(forward,side),p=cam.position;
 if(len){
  const v=dt*(keys.ShiftLeft?2.82:1.62)/Math.max(len,1);
  let dx=v*(forward*Math.sin(yaw)+side*Math.cos(yaw)),dy=v*(forward*Math.cos(yaw)-side*Math.sin(yaw));
  if(walk(p.x+dx,p.y)&&Math.abs(height(p.x+dx,p.y)-height(p.x,p.y))<.48)p.x+=dx;
  if(walk(p.x,p.y+dy)&&Math.abs(height(p.x,p.y+dy)-height(p.x,p.y))<.48)p.y+=dy;
  baseZ=height(p.x,p.y);step+=dt*7.3;dirty=true;
  let title=district(p.x,p.y);if($('place').innerText!==title)$('place').innerText=title;
  if(current>=0){current=-1;document.querySelector('#places .sel')?.classList.remove('sel');$('place').innerText=title}
 }
 let z=baseZ-(crouch?.49:0);
 if(Math.abs(levelZ-z)>.001||speed>.01||len){
  speed+=(Math.min(1,len)-speed)*dt*9;levelZ+=(z-levelZ)*(1-Math.exp(-9*dt));p.z=levelZ+(roomWeight()>.1?0:.008)*Math.sin(step)*speed;dirty=true
 }
 if(dirty||(windMode!==3&&t-lastWater>=[54,40,137][quality])){let refresh=dirty;draw(refresh);lastWater=t}
}
// Measure the actual depth under the focus point. A single-pixel texture
// avoids reading back the entire multisampled buffer from the GPU.
let filmExposure=null;
function focusDistance(where=focusPoint){
 const r=new T.WebGLRenderTarget(1,1,{depthBuffer:false});
 const material=new T.ShaderMaterial({uniforms:{depth:{value:fxTarget.depthTexture},target:{value:where}},
 vertexShader:'void main(){gl_Position=vec4(position.xy,0.,1.);}',
 fragmentShader:`uniform sampler2D depth;uniform vec2 target;void main(){
   float z=clamp(.113*186./(186.-texture2D(depth,target).x*(186.-.113)),.35,42.);
   float q=floor(z*1024.+.5);gl_FragColor=vec4(floor(q/256.),mod(q,256.),0.,255.)/255.;
 }`});
 const raw=new Uint8Array(4),quad=fxScene.children[0];quad.material=material;
 try{
    renderer.setRenderTarget(r);renderer.render(fxScene,fxCamera);renderer.readRenderTargetPixels(r,0,0,1,1,raw);
    return clamp((256*raw[0]+raw[1])/1024,.35,42);
 }finally{renderer.setRenderTarget(null);quad.material=fxShader;r.dispose();material.dispose()}
}
// A depth check keeps taps on a rail, leaf or bank from hitting the water behind it.
function tapPond(x,y){
 if(!fxTarget||windMode===3||!playing)return;
 const ray=new V(2*x-1,2*y-1,.5).unproject(cam).sub(cam.position).normalize();
 if(ray.z>-.024)return;
 const d=(-1.42-cam.position.z)/ray.z;
 if(d<.35||d>43)return;
 const point=cam.position.clone().addScaledVector(ray,d);
 const expect=-point.clone().applyMatrix4(cam.matrixWorldInverse).z;
 if(expect>=41.9)return;
 const measured=focusDistance(new T.Vector2(x,y));
 if(Math.abs((measured/expect-1)*(cam.position.z+1.42))>.029)return;
 impulses[impulseID++%4].set(point.x,point.y,time.value,1);
 dirty=true
}
function exposeFrame(){
 if(!renderer.extensions.has('EXT_color_buffer_float'))return;
 const canvas=renderer.domElement, w=canvas.width,h=canvas.height;
 const origin=cam.position.clone(),base=cam.projectionMatrix.clone();
 const right=new V().setFromMatrixColumn(cam.matrixWorld,0),up=new V().setFromMatrixColumn(cam.matrixWorld,1);
 const focus=afMode?focusDistance():10, apertureRadius=afMode?.0005*lens/iris[afMode]:0;
 const samples=afMode?(lens>=60&&focus<5?64:32):5;
 const sum=new T.WebGLRenderTarget(w,h,{type:T.HalfFloatType,depthBuffer:false});
 const finish=new T.ShaderMaterial({uniforms:{total:{value:sum.texture},count:{value:samples}},
 vertexShader:'varying vec2 uv0;void main(){uv0=uv;gl_Position=vec4(position.xy,0.,1.);}',
 fragmentShader:`varying vec2 uv0;uniform sampler2D total;uniform float count;
 void main(){gl_FragColor=vec4(pow(max(texture2D(total,uv0).rgb/count,vec3(0.)),vec3(1./2.2)),1.);}`});
 try{
   renderer.setRenderTarget(sum);renderer.clear();renderer.setRenderTarget(null);
   filmExposure=sum;fxShader.uniforms.still.value=1;fxShader.uniforms.focusZ.value=focus;
   fxShader.transparent=true;fxShader.blending=T.AdditiveBlending;fxShader.depthTest=false;
   for(let i=0;i<samples;i++){
     const d=apertureRadius*Math.sqrt((i+.5)/samples),a=i*2.39996323+.094*Math.sin(29.41*i);
     const x=Math.cos(a)*d,y=Math.sin(a)*d;
     cam.position.copy(origin).addScaledVector(right,x).addScaledVector(up,y);
     const p=cam.projectionMatrix.copy(base).elements;
     const sx=((i*7)%samples+.5)/samples-.5,sy=((i*11)%samples+.5)/samples-.5;
     p[8]+=-x*p[0]/focus+2*sx/w;
     p[9]+=-y*p[5]/focus+2*sy/h;
     cam.projectionMatrixInverse.copy(cam.projectionMatrix).invert();
     fxShader.uniforms.phase.value=i*.61803398875;draw(true);
   }
   fxScene.children[0].material=finish;renderer.setRenderTarget(null);renderer.render(fxScene,fxCamera)
 }finally{
   filmExposure=null;renderer.autoClear=true;renderer.setRenderTarget(null);
   fxShader.transparent=false;fxShader.blending=T.NormalBlending;fxShader.depthTest=true;
   fxShader.uniforms.phase.value=0;fxShader.uniforms.still.value=0;fxScene.children[0].material=fxShader;
   cam.position.copy(origin);cam.projectionMatrix.copy(base);cam.projectionMatrixInverse.copy(base).invert();
   sum.dispose();finish.dispose()
 }
}
function takePicture(){
 const canvas=$('canvas'),hi=$('hires').checked;
 const ratio=renderer.getPixelRatio(),dim=renderer.getSize(new T.Vector2()),rx=rt.width,ry=rt.height;
 try{
  if(hi){
   const k=Math.min(3840/Math.max(dim.x,dim.y),Math.sqrt(11059200/dim.x/dim.y));
   renderer.setPixelRatio(k);
   rt.setSize(Math.ceil(dim.x*k*.5),Math.ceil(dim.y*k*.5));
   draw(true);exposeFrame();
  }
  const id=canvas.toDataURL('image/png');
  if(id.length<2600)throw new Error('No image');
  return [id,canvas.width,canvas.height];
 }finally{
  if(hi){
   rt.setSize(rx,ry);renderer.setPixelRatio(ratio);draw(true);
  }
 }
}
function grid(v){$('guideGrid').checked=v;document.body.classList.toggle('showGrid',v)}
on('guideGrid','change',e=>grid(e.target.checked));
function capture(){
 if(!playing)return;
 travelRes(false);draw(true);const p=cam.position;let label=district(p.x,p.y);
 let picture;
 try{picture=takePicture()}catch(e){$('hires').checked=false;tip('画面未保存，已切换至标准分辨率，请重新拍摄');return}
 const targets=[[[0,3.594,3.614],Math.abs(p.y)<3.89,'堂内题额'],[[3.53,2.18,.866],p.x>1.12&&p.y<2,'云石椅背'],[[0,0,.887],Math.hypot(p.x,p.y)<3.72,'堂心茶席'],
 [[17.18,12.7,-.61],p.x>7&&p.x<29&&p.y<10,'荷岸倒影'],
 [[48.571,9.15,2.39],p.x>34&&p.x<48&&p.y<11,'倚虹亭额'],
 [[45.01,25,1.41],p.x>45&&p.x<50.16&&Math.abs(p.y-25)<2.4,'圆门框景'],
 [[26,41,4.87],p.y>30&&p.x>20&&p.x<36,'待霜橘径'],
 [[0,39,4.11],p.y>26&&Math.abs(p.x)<15,'雪香山亭'],
 [[-34,29,2.19],p.x<-19&&p.y>16&&p.y<38,'四面荷风'],
 [[-38,53,3.7],p.y>28&&p.y<46&&p.x< -32,'隔水见山'],
 [[-40,8,2],p.x< -18&&p.y<26&&p.y>12,'香洲画舫'],
 [[-19.25,-9.5,1.5],p.x< -16&&p.x> -28&&p.y> -5&&p.y<4,'虹桥映水'],
 [[-19.25,-18.6,1.55],Math.abs(p.y+9.5)<1.24&&p.x< -15&&p.x> -24,'水阁听澜']];
 for(let [i,[target,ok,n]] of targets.entries()){
  if(!ok)continue;let q=new V(...target).project(cam);
  if(Math.abs(q.x)<.5&&Math.abs(q.y)<.53&&q.z<1){label=n;solved[i]=true}}
 let count=solved.filter(Boolean).length;$('progress').textContent=count+' / '+solved.length;
 [...$('todos').children].forEach((el,i)=>el.classList.toggle('done',solved[i]));
 let [url,w,h]=picture;
 let exif=atmosphereLabel()+'　·　'+Math.round(lens)+' mm　'+(afMode?'ƒ/'+iris[afMode]:'全景深')+'　EV '+(ev>0?'+':'')+ev.toFixed(2)+'　·　'+w+' × '+h;
 captures.push({url,label,exif});if(captures.length>12)captures.shift();
 $('shots').innerText='相册 '+captures.length;
 $('flash').animate([{opacity:.8},{opacity:0}],{duration:370});tip(label+'　·　已存入本次相册'+(count===solved.length?'　·　十三景集齐':''))
}
const studies=JSON.parse(txt('optics'));
let studyIndex=-1;
function detailLens(){
  studyIndex=(studyIndex+1)%studies.shots.length;
  
  const {title,eye,target,mm,fStop,focus,ev:bias,pond}=studies.shots[studyIndex];
  jump(pond?5:0);
  const [x,y,z]=eye,[u,v,w]=target;
  cam.position.set(x,y,z);levelZ=baseZ=z;
  yaw=Math.atan2(u-x,v-y);pitch=Math.atan2(w-z,Math.hypot(u-x,v-y));
  const sourceRatio=studies.reference[0]/studies.reference[1], framing=Math.max(1.333,cam.aspect);
  lens=mm*Math.min(1,sourceRatio/framing);ev=bias;
  updateLens();aperture(iris.indexOf(fStop));
  const scale=lens/mm*framing/sourceRatio;
  focusPoint.set(.5+(focus[0]-.5)*scale*sourceRatio/cam.aspect,.5+(focus[1]-.5)*scale);
  document.querySelector('#places .sel')?.classList.remove('sel');
  $('place').textContent=title;
  tip(title+'　·　'+(studyIndex+1)+' / 6　　P 换镜　·　1 回堂心')
}
on('prime','click',detailLens);
function changeEV(delta){ev=clamp(ev+delta,-1.5,1.5);updateLens()}
function toggle(){document.body.classList.toggle('clean');$('clean').innerText=document.body.classList.contains('clean')?'显示':'净屏'}
on('snap','click',capture);on('minus','click',()=>changeEV(-.25));on('plus','click',()=>changeEV(.25));on('clean','click',toggle);
window.addEventListener('keydown',e=>{
 if($('guide').open)return;
 if(active==='gallery'){if(e.key==='Escape')closeGallery();if(e.key==='ArrowLeft')next(-1);if(e.key==='ArrowRight')next(1);return}
 if(!playing){if(e.key==='Enter'&&!$('enter').disabled&&document.activeElement?.tagName!=='BUTTON')start(-1);return}
 if(e.metaKey||e.ctrlKey||e.altKey)return;
 if(['BracketLeft','BracketRight'].includes(e.code)){if(!e.repeat){endTour();setHabitat(turn(habitat+(e.code==='BracketLeft'?-1:1),7));tip(atmosphereLabel())}return}
 if(e.code==='Period'){if(!e.repeat)lightStop();return}
 if(e.code==='Comma'){if(!e.repeat)cycleWind();return}
 if(e.code==='Backslash'){if(!e.repeat)changeQuality();return}
 if(e.code==='KeyM'){if(!e.repeat)showMap(panel.hidden);return}
 if(e.key==='Escape'&&!panel.hidden){showMap(false);return}
 if(e.code==='KeyL'){if(!e.repeat)switchPanel($('almanac').hidden);return}
 if(e.key==='Escape'&&!$('almanac').hidden){switchPanel(false);return}
 if(e.code==='KeyH')switchPanel(false);
 if(e.code==='KeyP'){if(!e.repeat)detailLens();return}
 if(e.code==='KeyT'){if(!e.repeat)grid(!$('guideGrid').checked);return}
 if(e.code==='KeyR'&&e.shiftKey){if(!e.repeat)beginTour('study');return}
 if(e.code==='KeyU'&&e.shiftKey){if(!e.repeat)beginTour('cabin');return}
 if(e.code==='KeyV'){if(!e.repeat)beginTour(true);return}
 if(e.code==='KeyG'){if(!e.repeat)beginTour();return}
 if(e.code==='KeyF'&&!e.repeat)irisStep();
 if(auto&&e.code!=='Space'&&e.code!=='KeyH'){endTour();if(e.key==='Escape')return}
 keys[e.code]=true;
 if(e.code==='Space'){e.preventDefault();if(!e.repeat)capture()}
 if(e.repeat)return;
 if(e.key==='Escape'){if(document.body.classList.contains('clean'))toggle();else home()}
 if(/^[0-9]$/.test(e.key))jump(e.key==='0'?9:+e.key-1)
 if(e.code==='KeyH')toggle();if(e.code==='KeyC')crouch=!crouch;
 if(e.code==='Equal')changeEV(.25);if(e.code==='Minus')changeEV(-.25);
 if(e.code==='KeyR')jump(0);
 if(e.code==='KeyN')jump(25);if(e.code==='Slash')jump(29);if(e.code==='KeyX')jump(30);
 if(e.code==='KeyZ')jump(31);if(e.code==='KeyQ')jump(32);if(e.code==='KeyE')jump(33);
 if(e.code==='KeyY')jump(18);if(e.code==='KeyU')jump(20);if(e.code==='KeyI')jump(21);if(e.code==='KeyO')jump(23);
 if(['KeyJ','KeyK','KeyB'].includes(e.code))jump(({KeyJ:12,KeyK:14,KeyB:15})[e.code]);
});
window.addEventListener('keyup',e=>delete keys[e.code]);window.addEventListener('blur',()=>{foreground=false;resetKeys()});
window.addEventListener('focus',()=>{foreground=true;dirty=true;previous=0});
document.addEventListener('visibilitychange',()=>{if(document.hidden)resetKeys();else{dirty=true;previous=0}})
on('canvas','wheel',e=>{e.preventDefault();endTour();lens*=Math.exp(-.0014*e.deltaY);updateLens()});
on('canvas','pointerdown',e=>{endTour();lastDown=[e.clientX,e.clientY];drag=[e.clientX,e.clientY,e.pointerId];$('canvas').setPointerCapture(e.pointerId)})
on('canvas','pointermove',e=>{
 if(!drag||drag[2]!==e.pointerId)return;
 let factor=1.29/innerWidth*(28/lens);yaw-=(e.clientX-drag[0])*factor;pitch=clamp(pitch+(e.clientY-drag[1])*factor,-1.38,1.39);drag=[e.clientX,e.clientY,e.pointerId];dirty=true
})
on('canvas','lostpointercapture',()=>drag=null)
function stick(e){if(joy!==e.pointerId)return;const r=$('stick').getBoundingClientRect();let x=e.clientX-r.left-r.width*.5,y=e.clientY-r.top-r.height*.5,f=Math.max(1,Math.hypot(x,y)/30);tx=x/30/f;ty=y/30/f;$('dot').style.transform='translate('+tx*30+'px,'+ty*30+'px)'}
on('stick','pointerdown',e=>{endTour();joy=e.pointerId;$('stick').setPointerCapture(joy);stick(e)})
on('stick','pointermove',stick);on('stick','lostpointercapture',()=>{joy=null;tx=ty=0;$('dot').style.transform='none'})
on('zoomIn','click',()=>{endTour();lens+=4;updateLens()});on('zoomOut','click',()=>{endTour();lens-=4;updateLens()});
let auto=0,routeIndex=0,afMode=0,focusPoint=new T.Vector2(.5,.5),lastDown,fxTarget,fxCamera,fxScene,fxShader;
const iris=[0,5.6,2.8,1.8];let route=[
[0,.38,-9.74,1.15,-3,10,22],[3.9,.06,-6.5,1.15,-2,13.5,23],
[5.4,0,-5.16,1.64,0,8,24],[7.6,-.52,-3.27,1.53,29,-2,23],
[10,-1.41,-1.73,1.31,42,-5,27],[12.6,-1.76,-.08,1.17,92,-8,33],
[15,-1.813,1.11,1.52,101,-2,24],[17,-.33,1.57,1.51,115,-8,28],
[20,1.527,1.23,1.285,96,-6,29],[22.22,2.635,.546,1.29,35,-3,37],
[24,2.937,.738,1.227,21,-4,39],[26.3,1.785,1.235,1.42,-9,4,23],
[28,.773,2.264,1.51,-29,2,22],[30,.516,4.797,1.54,-9,-4,24],
[32,.51,7.02,1.33,16,-5,25],
[34,1.65,6.82,1.51,62,-7,24],
[37,5.6,6.58,1.53,84,-3,24],
[38.5,6.61,6.54,1.54,86,-9,23],
[40.3,8.39,6.54,1.1,85,-5,23],
[44,13,lane(13),1.18,51,-4,26],
[48.4,18.37,lane(18.37),1.13,32,-8,29],
[51,21.33,lane(21.33),1.05,57,-6,28],
[55,26.19,lane(26.19),1.15,86,1,24],
[60,32.44,lane(32.44),1.11,73,0,25],
[64.8,38.4,9.15,1.16,85,1,27],
[68.9,43.42,9.15,1.36,47,-3,26],
[71,44.68,9.15,1.32,9,-1,31],
[74.6,47.97,9.15,1.1,74,6,24],
[77.5,51.551,9.21,1.115,40,2,23],
[79,52.536,10.43,1.136,1,1,23],
[80.2,52.525,11.71,1.112,0,0,23],
[84,52.108,16.79,1.108,-11,0,24],
[88.6,52.17,22.32,1.115,-29,1,23],
[91.1,52.17,24.98,1.112,-87,3,24],
[92.2,51.847,25,1.108,-90,0,23],
[93.6,50.92,25,1.51,-90,-1,23],
[96.5,48.13,25,1.505,-90,-3,24],
[100,47.91,25,1.39,-88,-3,34]];

// Add the east ascent, two mountain crests and the causeways. Subdivide long
// segments to keep the camera on the same graded path as the player's feet.
{
 const seq=[[48,25,0],[48,28.07,0],...paths.slice(0,10).flatMap(([,w,k,P],i)=>P.slice(i?1:0)),[-3.11,6.54,0],[.45,6.54,0]];
 let time=100,angle=-88;
 function point(dt,x,y,z,b,p=-4,f=25){
    time+=dt;angle+=(b-angle+5400+180)%360-180;
    route.push([time,x,y,1.49+z,angle,p,f])
 }
 point(3.6,48,25,0,0,1,23);
 for(let j=1;j<seq.length;j++){
    let [x,y,z]=seq[j], [a,b,c]=seq[j-1], [u,v]=seq[j+1]||[x,y+3];
    let l=Math.hypot(x-a,y-b),n=Math.ceil(l/1.95);
    const az=Math.atan2(x-a,y-b)/rad, next=Math.atan2(u-x,v-y)/rad;
    let pitch=clamp(Math.atan2(z-c,l)/rad*.64-3,-15,11);
    for(let i=1;i<=n;i++){
      let f=i/n,angle=az+((next-az+540)%360-180)*(i===n?.42:0);
      point(l/(n*(Math.abs(z-c)>.5?.99:1.32)),a+(x-a)*f,b+(y-b)*f,c+(z-c)*f,angle,pitch,23);
    }
    if(x===26||x===0||x===-34){
      point(3.85,x,y,z,x===-34?118:179,-6,28);
      point(3.51,x,y,z,next,-3,23)
    }
 }
 point(3.2,.45,6.54,0,0,-3,28)
}

const mainLine=route;
const westLine=[];
{
 const nodes=[];
 function addStop(p,heading=null,pitch=-3,mm=23,hold=0){
   nodes.push([...p,heading,pitch,mm,hold]);
 }
 function run(n,reverse=false){
   const points=paths[n][3].slice();
   if(reverse)points.reverse();
   for(const p of points){let last=nodes.at(-1);if(!last||Math.hypot(last[0]-p[0],last[1]-p[1])>.015)addStop(p)}
 }
 addStop([-46.36,32,-.29],21,8,37,3.5);
 for(const a of paths[10][3].slice(-3))addStop(a);
 run(11);run(12);
 addStop([-38,53,-.24],-86,-4,25,1.8);
 addStop([-43.3,53,-.24]);
 addStop([-43.3,49.88,-.24],105,0,23,2.1);
 addStop([-38,49.88,-.24],168,-4,27,3.4);
 addStop([-43.3,49.88,-.24]);addStop([-43.3,53,-.24]);
 run(12,true);run(11,true);
 run(17);run(18);
 addStop([-25.98,-9.5,-.5],90,1,24,2.9);
 run(19);
 addStop([-14,-9.5,-.5],-82,1,24,2);
 run(24,true);run(23,true);
 run(22,true);run(19);
 // Finish over the still water framed by the trusses.
 addStop([-19.25,-9.5,-.205],180,0,24,4.2);
 let az=21,t=0;
 function key(dt,x,y,z,a,p,m){
    t+=dt;az+=((a-az+7380)%360)-180;
    westLine.push([t,x,y,z+1.502,az,p,m]);
 }
 let prev=null;
 for(let i=0;i<nodes.length;i++){
    let [x,y,z,a,p,m,pause]=nodes[i];
    if(prev){
      let [u,v,h]=prev,len=Math.hypot(x-u,y-v);
      if(len>.04){
        const heading=Math.atan2(x-u,y-v)/rad;
        let turn=Math.abs((heading-az+7380)%360-180);
        if(turn>23)key(turn/45,u,v,h,heading,-3,23);
        let n=Math.ceil(len/1.95);
        for(let j=1;j<=n;j++){
           let f=j/n;
           key(len/1.53/n,u+(x-u)*f,v+(y-v)*f,h+(z-h)*f,heading,-3,23);
        }
      }
    }else key(0,x,y,z,a,p,m);
    if(a!==null)key(Math.max(1.5,pause),x,y,z,a,p,m);
    prev=[x,y,z]
 }
}

// The stair cameras stay at walking eye height. Repeated positions allow a
// pause before a corner without cutting through the furniture.
const studyLine=[
 [0,-53,55.46,1.233,90,15,23],[2,-53,55.46,1.233,90,15,23],
 [6.25,-48.71,55.46,2.932,90,14,23],[10.5,-44.42,55.29,4.632,90,2,23],
 [12.7,-42.28,55.203,4.632,107,-6,23],[13.87,-41.865,55.15,4.589,125,-9,25],
 [16.6,-41.865,55.15,4.589,125,-9,25],[18.5,-40.48,54.62,4.55,141,-10,26],
 [20.1,-40.41,53.37,4.54,132,-13,24],[22.1,-40.399,51.669,4.51,84,-12,24],
 [24.6,-40.11,51.569,4.552,36,-7,23],[28,-40.11,51.569,4.552,30,-6,25]
];
const cabinLine=[
 [0,-45.488,7.45,1.098,-67,13,21],[1.8,-45.488,7.45,1.098,-67,13,21],
 [3.8,-47.085,7.95,1.098,-100,2,21],[6.1,-49.058,8.047,1.098,-55,2,21],
 [7.9,-49.058,8.047,1.098,0,8,21],[9.5,-49.058,9.351,1.098,38,19,21],
 [10.9,-49.058,9.351,1.098,90,38,21],[11.9,-48.65,9.351,1.11,90,38,21],
 [14.21,-47.30,9.351,2.914,90,34,21],[16.52,-45.95,9.351,4.703,90,2,21],
 [17.62,-45.463,9.351,4.703,134,-7,21],[19.71,-45.463,8.455,4.619,207,-11,21],
 [21.76,-45.48,8.455,4.619,232,-13,21],[24.8,-45.48,8.455,4.619,232,-13,21],
 [26.76,-46.395,8.352,4.492,218,-15,26],[30.1,-46.395,8.352,4.492,214,-16,31]
];
function endTour(){if(!auto)return;auto=0;document.querySelector('#places .sel')?.classList.remove('sel');$('place').textContent='自由漫游';document.body.classList.remove('tour');$('tour').textContent='环池导览';resetKeys()}
function beginTour(west=false){
 switchPanel(false);
 if(auto){endTour();return}showMap(false);route=west==='study'?studyLine:west==='cabin'?cabinLine:west===true?westLine:mainLine;jump(route===studyLine?28:route===cabinLine?30:route===westLine?18:2);clearTimeout(note);$('msg').classList.remove('seen');auto=.001;routeIndex=0;document.body.classList.remove('clean');$('clean').textContent='净屏';document.body.classList.add('tour');$('tour').textContent='结束导览';$('place').textContent=route===studyLine?'登见山楼':route===cabinLine?'入香洲':route===westLine?'西岸导览':'环池导览'
}
function follow(dt){
 auto+=dt;
 while(routeIndex<route.length-2&&auto>route[routeIndex+1][0])routeIndex++;
 const i=routeIndex,a=route[i],b=route[i+1],lo=route[Math.max(0,i-1)],hi=route[Math.min(route.length-1,i+2)],d=b[0]-a[0],t=clamp((auto-a[0])/d,0,1);
 const L=j=>{let m0=(b[j]-lo[j])/(b[0]-lo[0])*d,m1=(hi[j]-a[j])/(hi[0]-a[0])*d;
 if((a[j]-lo[j])*(b[j]-a[j])<=0)m0=0;
 if((hi[j]-b[j])*(b[j]-a[j])<=0)m1=0;
 return (1-t)**2*((1+2*t)*a[j]+t*m0)+t*t*((3-2*t)*b[j]+(t-1)*m1)};
 baseZ=levelZ=L(3);cam.position.set(L(1),L(2),baseZ);yaw=L(4)*rad;pitch=L(5)*rad;lens=L(6);current=-1;updateLens();draw(true);
 if(auto>=route.at(-1)[0]){endTour();$('place').innerText=route===studyLine?"见山书斋":route===cabinLine?"香洲尾楼":route===westLine?"小飞虹":"北月台"}
}
on('tour','click',()=>beginTour());
for(const [id,idx] of [['study',28],['cabin',30]])on(id,'click',async()=>{if(loading)return;await start(idx);if(playing)beginTour(id)});
on('west','click',async()=>{if(loading)return;await start(18);if(playing)beginTour(true)});
on('westMap','click',()=>{if(auto)endTour();beginTour(true)});
function lensPass(){
 fxTarget=new T.WebGLRenderTarget(1,1,{samples:4});fxTarget.depthTexture=new T.DepthTexture(1,1,T.UnsignedIntType);
 fxScene=new T.Scene();fxCamera=new T.OrthographicCamera(-1,1,1,-1,0,1);
 fxShader=new T.ShaderMaterial({uniforms:{inside:{value:0},frustum:{value:new T.Vector2()},colorTex:{value:fxTarget.texture},distTex:{value:fxTarget.depthTexture},resolution:{value:new T.Vector2()},focusAt:{value:focusPoint},mm:{value:lens},ap:{value:5.6},still:{value:0},phase:{value:0},focusZ:{value:10}},
 vertexShader:'varying vec2 fs; void main(){fs=uv;gl_Position=vec4(position.xy,0.,1.);}',
 fragmentShader:`
 varying vec2 fs;
 uniform sampler2D colorTex,distTex;
 uniform float mm,ap,still,focusZ,phase,inside;
 uniform vec2 resolution,focusAt,frustum;
 float zed(vec2 p){return (.113*186.)/(186.-texture2D(distTex,p).x*(186.-.113));}
 // Camera-space horizon estimate, bounded to the scale of the benches.
 vec3 eyePt(vec2 uv,float d){return vec3((uv-.5)*frustum*d,-d);}
 vec3 pos(vec2 uv){return eyePt(uv,zed(uv));}
 vec3 shorter(vec3 a,vec3 b){return dot(a,a)<dot(b,b)?a:b;}
 float contact(float d,float noise,out vec3 bleed){
   bleed=vec3(0.);
   if(d>24.)return 1.;
   vec2 px=1./resolution;
   vec3 P=eyePt(fs,d);
   vec3 vx=shorter(pos(fs+vec2(px.x,0))-P,P-pos(fs-vec2(px.x,0)));
   vec3 vy=shorter(pos(fs+vec2(0,px.y))-P,P-pos(fs-vec2(0,px.y)));
   vec3 N=normalize(cross(vx,vy));
   float theta=noise*mix(1.712,.444,inside);
   vec2 dir=vec2(cos(theta),sin(theta));
   float scale=clamp(.385*resolution.y/(d*frustum.y),3.,.109*resolution.y);
   float sum=0.;
   for(int j=0;j<14;j++){
     float f=(float(j)+.53)*.07142857;
     vec2 a=fs+dir*px*(1.4+scale*f*f);
     vec3 delta=pos(a)-P;
     float len=max(.0001,length(delta));
     float amount=max(0.,(dot(N,delta)-.0023-.00029*d)/len-.118);
     float horizonTerm=amount*max(0.,1.-len*1.93);
     sum+=horizonTerm;
     // Use the already visible neighbours to add local colour transfer.
     if(horizonTerm>.015&&j%2==0&&inside>.0){
       vec3 incoming=texture2D(colorTex,a).rgb;
       bleed+=incoming*incoming*(horizonTerm*.149);
     }
     dir=mat2(-.73737,.67549,-.67549,-.73737)*dir;
   }
   return 1.-min(.63,sum*.181);
 }
 void main(){
   float z=zed(fs),f=still>.5?focusZ:clamp(zed(focusAt),.35,42.);
   float r=ap<.5?0.:clamp(.5*resolution.x*mm*mm/36./ap*abs(z-f)/(z*(1000.*f-mm)),0.,16.);
   if(still>.5)r*=.317;
   vec3 v=texture2D(colorTex,fs).rgb;float w=1.;
   if(r>.68){
     for(int i=0;i<22;i++){float t=float(i)+.5;
       vec2 q=fs+vec2(cos(t*2.39996+phase*6.28319),sin(t*2.39996+phase*6.28319))*r*sqrt(t/22.)/resolution;
       float weight=smoothstep(-.8,.2,zed(q)-z)+.03;
       vec3 other=texture2D(colorTex,q).rgb;
       v+=other*weight;w+=weight;
     }
   }
   vec3 result=v/w;
   float jitter=fract(phase+52.982*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715))));
   vec3 transfer;float occl=contact(z,jitter,transfer);
   vec2 px=1./resolution;
   vec3 soft=(texture2D(colorTex,fs+px*vec2(.64,.64)).rgb+texture2D(colorTex,fs-px*vec2(.64,.64)).rgb+texture2D(colorTex,fs+px*vec2(-.64,.64)).rgb+texture2D(colorTex,fs-px*vec2(-.64,.64)).rgb)*.25;
   float contrast=abs(dot(result-soft,vec3(.24,.67,.09)));
   result=mix(result,soft,(.132+.395*smoothstep(.024,.136,contrast))*(1.-smoothstep(.51,1.72,r)));
   result*=1.+min(vec3(.112),transfer)*inside;
   result*=mix(occl,1.,.399+.53*smoothstep(.54,3.,r)+inside*.095*(1.-smoothstep(.54,3.,r)));
   // Wide-angle scattered light from bright sky and reflected sky only.
   vec3 halo=vec3(0.);
   vec2 spread=vec2(.905,.425);
   for(int i=0;i<16;++i){
     float t=(float(i)+.477)/16.;
     vec3 bright=texture2D(colorTex,fs+px*spread*(1.5+resolution.y*.025*t*t)).rgb;
     halo+=max(vec3(0.),bright-.687);
     spread=mat2(-.73737,.67549,-.67549,-.73737)*spread;
   }
   result+=halo*vec3(.017,.016,.015)*(1.-result*.75);
   result+=vec3(.006,.007,.009)*(1.-result);
   vec3 luma=vec3(.213,.715,.072);
   float shade=1.-smoothstep(.016,.55,dot(result,luma));
   result*=1.+.144*shade;
   vec2 off=fs*2.-1.;
   float d=dot(off,off);
   float noise=fract(52.982*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715))))-.5;
   result*=1.-.033*d-.009*d*d;
   result=mix(vec3(dot(result,vec3(.265,.65,.085))),result,.842);
   result+=.0033*noise;
   if(still>.5)result=pow(clamp(result,0.,1.),vec3(2.2));
   gl_FragColor=vec4(result,1.);
 }`});
 fxScene.add(new T.Mesh(new T.PlaneGeometry(2,2),fxShader));
}
function aperture(mode){temporal.valid=false;afMode=mode;focusPoint.set(.5,.5);$('aperture').innerText=afMode?'ƒ / '+iris[afMode]:'全景深';dirty=true}
function irisStep(){aperture((afMode+1)%4);if(afMode)tip('点选画面对焦，长焦下可见明显虚化')}
on('aperture','click',irisStep)
// Reproject opaque geometry in all districts. Alpha stores log eye depth. Reprojection
// uses the actual current projection (the photographer can also zoom).
const temporal={valid:false,index:0,prev:new T.Matrix4(),buffers:null};
function resolveHall(r){
 const h=temporal;
 if(!h.buffers){
  h.buffers=[0,1].map(()=>new T.WebGLRenderTarget(1,1,{depthBuffer:false}));
  const shader=(fragmentShader,uniforms)=>new T.ShaderMaterial({depthTest:false,depthWrite:false,uniforms,vertexShader:fxShader.vertexShader,fragmentShader});
  h.combine=shader(`varying vec2 fs;
    uniform mat4 remap;
    uniform sampler2D last,frame,depth;
    uniform vec2 px;
    uniform float valid,resetMotion;
    void main(){
      float d=texture2D(depth,fs).r;
      float z=.113*186./(186.-d*(186.-.113));
      vec4 q=remap*vec4(fs*2.-1.,d*2.-1.,1.);
      vec2 uv=q.xy/max(q.w,.001)*.5+.5;
      vec4 old=texture2D(last,uv);
      vec3 current=texture2D(frame,fs).rgb;
      float pick=valid*step(.002,min(min(uv.x,uv.y),min(1.-uv.x,1.-uv.y)))*step(.001,q.w);
      float pred=.155*log2(1.+q.w*z);
      vec2 centerUV=(floor(uv/px-.5)+.5)*px;
      vec2 fraction=clamp((uv-centerUV)/px,0.,1.);
      vec3 sum=vec3(0.);float conf=0.;
      for(int k=0;k<4;k++){
        vec2 offset=vec2(float(k%2),float(k/2));
        vec4 p=texture2D(last,centerUV+offset*px);
        vec2 w=mix(1.-fraction,fraction,offset);
        float amt=w.x*w.y*(1.-smoothstep(.004,.014,abs(pred-p.a)));
        sum+=p.rgb*amt;conf+=amt;
      }
      old.rgb=mix(old.rgb,sum/max(.00001,conf),smoothstep(.245,.65,conf)*.653);
      pick*=smoothstep(.021,.418,conf);
      pick*=1.-smoothstep(39.,77.,z);
      float motionFalloff=1.-smoothstep(.015,.09,abs(d-texture2D(depth,fs+px).r));
      pick*=.824+.176*motionFalloff;
      float speed=length((uv-fs)/px);
      // Moving reflections are not stationary history even if camera depth
      // is unchanged. Reject stale pixels while preserving fixed interior detail.
      float live=1.-smoothstep(.015,.15,speed);
      float residual=length(old.rgb-current);
      pick*=1.-live*smoothstep(.041,.204,residual)*.82;
      // Reuse less interpolated color across depth seams. Suppress one-pixel scintillation.
      float shimmer=(1.-smoothstep(.51,1.35,speed))*smoothstep(.22,.66,conf);
      vec3 anchor=texture2D(last,fs).rgb;
      float sameZ=1.-smoothstep(.002,.013,abs(texture2D(last,fs).a-pred));
      float variance=length(anchor-current);
      old.rgb=mix(old.rgb,anchor,.50*sameZ*shimmer*(1.-smoothstep(.08,.196,variance)));
      pick*=1.-smoothstep(3.,22.,speed);
      vec3 lo=current,hi=current,mu=vec3(0.),sq=vec3(0.);
      for(int i=-1;i<=1;i++)for(int j=-1;j<=1;j++){
         vec3 n=texture2D(frame,fs+vec2(float(i),float(j))*px).rgb;
         hi=max(hi,n);lo=min(lo,n);mu+=n;sq+=n*n;
      }
      mu/=9.;
      vec3 sigma=sqrt(max(sq/9.-mu*mu,vec3(0.)));
      vec3 clipRange=sigma*mix(2.45,1.89,smoothstep(.07,.41,residual))+.006;
      vec3 history=clamp(old.rgb,max(lo-.002,mu-clipRange),min(hi+.002,mu+clipRange));
      float fineEdge=smoothstep(.13,.44,length(hi-lo));
      float thread=fineEdge*(1.-smoothstep(.02,.14,length(mu-current)))*sameZ;
      pick=max(pick,valid*thread*.49*(1.-smoothstep(.26,.73,speed)));
      // Very high local contrast at a silhouette can move from one
      // depth layer to another. Stabilize only the subpixel coverage.
      float edgeCover=smoothstep(.11,.34,length(hi-lo))*(1.-smoothstep(.36,.76,speed));
      float carry=valid*edgeCover*(1.-smoothstep(.228,.478,variance));
      pick=max(pick,.59*carry);
      float diff=length(history-current);
      pick*=1.-smoothstep(.113,.265,diff)*smoothstep(.474,2.33,speed);
      pick*=1.-.69*smoothstep(.152,.451,diff);
      // Reject history on disocclusion. Hold more stable fragments on subpixel motion.
      pick*=1.-smoothstep(.1,.91,diff)*smoothstep(.43,1.85,speed);
      // At a subpixel silhouette the depth of the centre sample can change
      // abruptly. Bound the old coverage by the new 3x3 colour range.
      vec3 filtered=mix(current,history,mix(.852,.32,smoothstep(.52,3.45,speed))*pick*(1.-resetMotion*.523));
      float coverage=smoothstep(.077,.33,length(hi-lo))*(1.-smoothstep(.37,.90,speed));
      float hold=valid*coverage*(1.-live)*(1.-smoothstep(.324,.704,variance));
      float tiny=smoothstep(.03,.21,speed)*(1.-smoothstep(.42,.78,speed));
      float edgeConfidence=smoothstep(.095,.232,variance)*tiny;
      // Broaden coverage weighting only at high-contrast subpixel edges.
      // Clear it on direction changes and as soon as the camera settles.
      filtered=mix(filtered,clamp(anchor,lo,hi),hold*(.405+.126*sameZ+.354*edgeConfidence)*(1.-resetMotion*.47));
      // A covered subpixel can swap depth layers even on a slow pan.
      // Keep a bounded sample in screen space for this narrow speed band.
      float crawl=valid*tiny*(1.-resetMotion*.62);
      float seam=smoothstep(.032,.148,length(hi-lo));
      float stable=1.-smoothstep(.235,.62,variance);
      filtered=mix(filtered,clamp(anchor,lo,hi),crawl*seam*stable*.28);
      gl_FragColor=vec4(filtered,min(1.,.155*log2(z+1.)));
    }`,{remap:{value:new T.Matrix4()},frame:{value:null},last:{value:null},depth:{value:null},px:{value:new T.Vector2()},valid:{value:0},resetMotion:{value:0}});
  h.blit=shader(`varying vec2 fs;uniform sampler2D frame;
    void main(){
      ivec2 dim=textureSize(frame,0),p=ivec2(gl_FragCoord.xy);
      vec3 c=texelFetch(frame,p,0).rgb;
      vec3 a=texelFetch(frame,max(p-ivec2(1,0),ivec2(0)),0).rgb;
      vec3 b=texelFetch(frame,min(p+ivec2(1,0),dim-1),0).rgb;
      vec3 d=texelFetch(frame,max(p-ivec2(0,1),ivec2(0)),0).rgb;
      vec3 e=texelFetch(frame,min(p+ivec2(0,1),dim-1),0).rgb;
      vec3 low=min(min(a,b),min(d,e)),high=max(max(a,b),max(d,e));
      float detail=dot(high-low,vec3(.213,.715,.072));
      float gain=.204*smoothstep(.026,.093,detail)*(1.-smoothstep(.14,.394,detail));
      vec3 correction=clamp((c-(a+b+d+e)*.25)*gain,vec3(-.021),vec3(.021));
      gl_FragColor=vec4(clamp(c+correction,min(c,low),max(c,high)),1.);
    }`,{frame:{value:null}});
  h.raw=new T.WebGLRenderTarget(1,1,{depthBuffer:false});
 }
 let [a,b]=[h.buffers[h.index],h.buffers[1-h.index]];
 if(r.x!==a.width||r.y!==a.height){
    for(const t of [a,b,h.raw])t.setSize(r.x,r.y);
    h.valid=false
 }
 const vp=new T.Matrix4().multiplyMatrices(cam.projectionMatrix,cam.matrixWorldInverse);
 const u=h.combine.uniforms;
 u.remap.value.multiplyMatrices(h.prev,vp.clone().invert());
 u.valid.value=+(h.valid&&habitat===h.sky&&afMode===h.mode&&ev===h.ev);
 // Release accumulated colour for several frames after a reversal.
 const delta=new T.Vector3(0,0,.5).applyMatrix4(u.remap.value);
 const mv=new T.Vector2(delta.x*r.x/2,delta.y*r.y/2);
 if(!u.valid.value)h.turn=0;
 else if(h.motion&&mv.dot(h.motion)<-.019)h.turn=1;
 else h.turn*=.69;
 h.motion=u.valid.value?mv:null;u.resetMotion.value=h.turn;
 u.px.value.set(1/r.x,1/r.y);u.frame.value=h.raw.texture;u.last.value=a.texture;u.depth.value=fxTarget.depthTexture;
 renderer.setRenderTarget(h.raw);renderer.render(fxScene,fxCamera);
 fxScene.children[0].material=h.combine;renderer.setRenderTarget(b);renderer.render(fxScene,fxCamera);
 fxScene.children[0].material=h.blit;h.blit.uniforms.frame.value=b.texture;renderer.setRenderTarget(null);renderer.render(fxScene,fxCamera);
 fxScene.children[0].material=fxShader;
 h.index=1-h.index;h.prev.copy(vp);h.valid=true;h.sky=habitat;h.mode=afMode;h.ev=ev;
}

function post(){
 
 if(!fxTarget)lensPass();
 renderer.getDrawingBufferSize(fxShader.uniforms.resolution.value);
 let r=fxShader.uniforms.resolution.value;
 // On small viewports spend the existing full-frame pixel budget on
 // oversampling in the hall, with one scene pass per frame.
 let scale=!filmExposure&&roomWeight()>.12?
   clamp(Math.sqrt(1620000/(r.x*r.y)),1,1.715):1;
 fxTarget.setSize(Math.round(r.x*scale),Math.round(r.y*scale));
 const hh=2*Math.tan(cam.fov*rad*.5);fxShader.uniforms.frustum.value.set(hh*cam.aspect,hh);
 fxShader.uniforms.inside.value=filmExposure?0:roomWeight();
 fxShader.uniforms.mm.value=lens;fxShader.uniforms.ap.value=iris[afMode];
 renderer.setRenderTarget(fxTarget);trim(cam);renderer.render(scene,cam);
 if(!filmExposure&&r.x*r.y<=6500000){resolveHall(r);return}
 temporal.valid=false;
 renderer.setRenderTarget(filmExposure);
 if(filmExposure)renderer.autoClear=false;
 renderer.render(fxScene,fxCamera);renderer.autoClear=true;renderer.setRenderTarget(null)
}
on('canvas','pointerup',e=>{
 if(!lastDown||Math.hypot(e.clientX-lastDown[0],e.clientY-lastDown[1])>6)return;
 if(!afMode){tapPond(e.clientX/innerWidth,1-e.clientY/innerHeight);return}
 temporal.valid=false;focusPoint.set(e.clientX/innerWidth,1-e.clientY/innerHeight);dirty=true;
 let f=$('focus');f.style.left=e.clientX+'px';f.style.top=e.clientY+'px';f.animate([{opacity:1,transform:'translate(-50%,-50%) scale(1.5)'},{opacity:1,transform:'translate(-50%,-50%) scale(1)',offset:.3},{opacity:0}],{duration:1100});
})


const panel=$('mapPanel'), pin=$('here');
function mapPos(){
 let p=cam.position;
 pin.setAttribute('transform','translate('+(283+p.x*3.96)+' '+(278-p.y*3.96)+') rotate('+(yaw/rad)+')');
 $('myPlace').innerText=district(p.x,p.y);
}
function showMap(v){
 panel.hidden=!v;$('mapBtn').setAttribute('aria-expanded',String(v));
 if(v){switchPanel(false);mapPos()}
}
on('mapBtn','click',()=>{showMap(panel.hidden);$('mapBtn').blur()});
on('fold','click',()=>showMap(false));
on('startWalk','click',()=>{showMap(false);if(!auto)beginTour()});

if(arrival)start(-1);
for(const label of panel.querySelectorAll('[data-point]')){
 const go=()=>{jump(+label.dataset.point);showMap(false)};
 label.onclick=go;
 label.onkeydown=e=>{if(e.key==='Enter'||e.key===' '){e.preventDefault();e.stopPropagation();go()}}
}
$('places').addEventListener('wheel',e=>{if(Math.abs(e.deltaY)>Math.abs(e.deltaX)){e.preventDefault();$('places').scrollLeft+=e.deltaY}},{passive:false});
