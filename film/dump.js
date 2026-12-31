 const stored=new Map(),attributes=[],shaders=[],materials=[],objects=[],geos=[],envs=[];
 const fd=fs.openSync('d.bin','w');let pos=0;
 function saveAttribute(a){
  if(stored.has(a))return stored.get(a);
  let ar=a.array;if(ar instanceof Int8Array)ar=Float32Array.from(ar,x=>x/127);
  const id=attributes.push([pos,ar.byteLength,ar.BYTES_PER_ELEMENT,a.itemSize])-1;stored.set(a,id);
  fs.writeSync(fd,ar);pos+=ar.byteLength;return id
 }
 function saveShader(s){
   let i=shaders.indexOf(s);return i<0?shaders.push(s)-1:i
 }
 function saveMaterial(m){
   if(stored.has(m))return stored.get(m);
   let u={};
   for(let k of ['rep','tint','gain','leaf','plaster','wet','wood','shiny','fracture','paint','relief','env']){
     let v=m.uniforms[k]?.value;
     if(v!=null)u[k]=v.isVector3?v.toArray():v.isTexture?v.file:v
   }
   let id=materials.push([m.defines,saveShader(m.vertexShader),saveShader(m.fragmentShader),u])-1;
   stored.set(m,id);return id
 }
 function saveGeo(g){
  if(stored.has(g))return stored.get(g);
  let attrs={};for(let [n,a] of Object.entries(g.attributes))attrs[n]=saveAttribute(a);
  if(!g.boundingSphere)g.computeBoundingSphere();
  let id=geos.push([attrs,g.index?saveAttribute(g.index):-1,[...g.boundingSphere.center.toArray(),g.boundingSphere.radius]])-1;
  stored.set(g,id);return id
 }
 for(let o of scene.children){
  let g=o.geometry;
  let type=o===water?'water':o===skydome?'sky':o.isPoints?'snow':o.isLine?'rain':'opaque';
  if(type==='rain')continue;
  objects.push({type,name:o.name,g:saveGeo(g),m:saveMaterial(o.material),matrices:o.isInstancedMesh?saveAttribute(o.instanceMatrix):-1,ever:o.userData.evergreen,noSun:o.userData.noSun,ref:o});
 }
 for(let k of [0,1,2,3,4,5,6]){
   setAir(settings[k][2],settings[k][3]);lighting(k);showSeason(scene,k);
   let env={};for(let [key,{value:v}] of Object.entries(air)){if(typeof v==='number')env[key]=v;else if(v?.isVector3)env[key]=v.toArray()}
   env.solar=k===6?4:1+Math.min(3,settings[k][2]);envs.push(env);
   for(let obj of objects){
     if(!obj.counts)obj.counts=[];
     let o=obj.ref;obj.counts.push(!o.visible?0:o.geometry.drawRange.count===Infinity?-1:o.geometry.drawRange.count)
   }
 }
 for(let obj of objects)delete obj.ref;
 const gip=[];
 updateGI({setRenderTarget(){},render(s){gip.push(s.children[0].material.fragmentShader)}},1,0,true);
 fs.closeSync(fd);fs.writeFileSync('d.json',JSON.stringify({attributes,shaders,materials,objects,geos,envs,gip}));
 console.log(objects.length,geos.length,materials.length,pos)
}
loadScene().catch(e=>{console.error(e);process.exit(1)})
