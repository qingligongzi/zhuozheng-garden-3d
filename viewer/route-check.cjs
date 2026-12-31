if(process.argv.includes('west'))process.env.WEST='1';
const fs=require("fs"),code=fs.readFileSync('walk.js','utf8'),poses=require('../docs/walk/assets/poses.json');
const between=(x,a,b)=>x>=a&&x<=b,clamp=(v,a,b)=>Math.min(b,Math.max(a,v)),rad=Math.PI/180;
let auto=.001,routeIndex=0,baseZ,levelZ,yaw,pitch,lens,current,errors=0,distance=0,prev,maxStep=0,track=[];
let cam={position:{set(x,y,z){if(!walk(x,y)){if(errors++%30===0)console.log('collision',auto,x,y)}
 if(prev){let dl=Math.hypot(x-prev.x,y-prev.y);distance+=dl;maxStep=Math.max(dl,maxStep)}
 prev={x,y};track.push([x,y,z])
}}};
function updateLens(){} function draw(){} function endTour(){} function jump(){}function $(){return {}}
eval(code.slice(code.indexOf('function hallWalk'),code.indexOf('let lastWater'))+code.slice(code.indexOf('const iris='),code.indexOf('function endTour'))+code.slice(code.indexOf('function follow'),code.indexOf("on('tour'"))+`
if(process.env.WEST)route=westLine;
if(process.argv.includes('study'))route=studyLine;
if(process.argv.includes('cabin'))route=cabinLine;
for(let i=0;i<route.at(-1)[0]*50;i++)follow(.02);
console.log({errors,distance,maxStep,duration:route.at(-1)[0]});if(errors||maxStep>.065)throw Error("path");
if(process.env.TRACE)fs.writeFileSync('../model/'+(route===studyLine?'study.json':route===cabinLine?'cabin.json':process.env.WEST?'west-trace.json':'trace.json'),JSON.stringify(track));
baseZ=1.25;let start=[0,-98],points=[start];let seen=new Set();
for(let i=0;i<points.length;i++){let [x,y]=points[i];for(let [a,b] of [[x-1,y],[x+1,y],[x,y+1],[x,y-1]]){let k=a+':'+b;if(seen.has(k)||!walk(a*.1,b*.1))continue;seen.add(k);points.push([a,b])}}
for(let [name,w,k,P] of paths)for(let [x,y] of P)if(!seen.has(Math.round(x*10)+":"+Math.round(y*10)))throw Error(name+" unreachable "+x+" "+y);
for(let [x,y,z,a,b,mm,n] of poses){
 if(z>4&&x<-32)continue;
 if(!seen.has(Math.round(x*10)+':'+Math.round(y*10)))throw Error(n+' unreachable '+x+' '+y)
}
for(let [x,y] of [[0,9],[23,12],[41,6],[45,13],[52.99,13],[45,26],[47,28],[0,0]])if(walk(x,y))throw Error('unsafe '+x+' '+y);
baseZ=1.26;
for(let dir of [1,-1]){
 for(let i=0;i<=250;i++){
  let x=-53+.05*(dir>0?i:250-i),y=55.46-.25*clamp((x+44.7)/1.81,0,1),h=height(x,y);
  if(!walk(x,y)||Math.abs(h-baseZ)>.48)throw Error('stair '+x+' '+baseZ+' -> '+h);
  baseZ=h;
 }
 if(dir===1&&baseZ<4.6||dir===-1&&baseZ>1.6)throw Error('landing');
}
if(district(-37,53)!=='藕香榭')throw Error('lower storey');
baseZ=4.64;
if(district(-37,53)!=='见山楼上层')throw Error('upper storey');
// Verify connected upper storeys independently of the 2-D ground plan.
function floorScan(x,y,key){
 let points=[[x,y]],seen=new Set();
 for(let i=0;i<points.length;i++){let [x,y]=points[i];for(let [a,b] of [[x-1,y],[x+1,y],[x,y+1],[x,y-1]]){
    let k=a+':'+b;if(seen.has(k)||!walk(a*.05,b*.05)||height(a*.05,b*.05)<4.55)continue;
    seen.add(k);points.push([a,b]);
 }}
 for(let [x,y,z,a,b,mm,n] of poses)if(z>4&&x<-32&&((y>40)===key)&&!seen.has(Math.round(x*20)+':'+Math.round(y*20)))throw Error(n+' upstairs');
 console.log('upper grid',seen.size)
}
floorScan(-810,1109,true);
baseZ=1.085;
for(let dir of [1,-1]){
 for(let i=0;i<=180;i++){
   let x=-49.06+.02*(dir===1?i:180-i),y=9.34,h=height(x,y);
   if(!walk(x,y)||Math.abs(h-baseZ)>.48)throw Error('boat stair '+x+' '+baseZ+' -> '+h);
   baseZ=h;
 }
 if(dir===1)floorScan(-909,187,false);
 if(dir===1&&baseZ<4.65||dir===-1&&baseZ>1.2)throw Error('boat landing');
}
if(walk(-47.28,6.91))throw Error('console');console.log('both stairs connected');
console.log('connected cells',seen.size,'poses',poses.length);
`)
