const fs=require('fs'),read=f=>fs.readFileSync('../viewer/'+f,'utf8'),w=read('walk.js'),pick=(a,b)=>w.slice(w.indexOf(a),w.indexOf(b,w.indexOf(a)+1));
const assets=require('../viewer/assets.cjs');
fs.mkdirSync('bundle',{recursive:true});
for(const name of ['scans','mesh','climate','light','detail','field'])fs.writeFileSync('bundle/'+name+'.gz',assets.bytes(name));
for(const name of ['scans','mesh','lotus','petal'])fs.writeFileSync('bundle/'+name+'.json',assets.text(name));
fs.writeFileSync('bundle/.packed-materials.json',JSON.stringify(assets.materials(true)));
fs.copyFileSync('cinema.py','bundle/film.py');
let code=pick('import {receiveGLSL','const $=').replaceAll("from './","from '../viewer/")+ `
import fs from 'node:fs';import {gunzipSync} from 'node:zlib';
const V=T.Vector3,scene=new T.Scene(),airtime={value:0},time=airtime,exposure={value:1},habitat=1,period=2;
const zero={value:0},floorHeight=zero,clipFloor=zero,floorMix=zero,shadeVP={},shadowDepth={},floorTexture={},floorVP={},refM={};
const near=shadowPatch(T,air);
air.breezeTime=time;air.windGain={value:1};air.clipHeight=zero;
let volumes,water,rain,skydome,floorRT,rt;
const txt=k=>fs.readFileSync(({meta:'mesh',roots:'lotus',petals:'petal',maps:'.packed-materials'})[k]?(({meta:'mesh',roots:'lotus',petals:'petal',maps:'.packed-materials'})[k]+'.json'):k+'.json','utf8');
const inflate=async id=>{let d=gunzipSync(fs.readFileSync((({models:'scans',geometry:'mesh',scatter:'climate'})[id]||id)+'.gz'));return d.buffer.slice(d.byteOffset,d.byteOffset+d.byteLength)};
`+pick('const vertex=','// Group by the spatial bounds')+pick('function patches(','async function loadScene()')+
'async function loadScene(){'+pick('const petalData=JSON.parse(',' resize();window.addEventListener').replace('let t=await new T.TextureLoader().loadAsync(url);','let t=new T.Texture(); t.file=name;').replace('showSeason(scene,habitat);shadeGarden();','showSeason(scene,habitat);')+'\n'+fs.readFileSync('dump.js','utf8');
fs.writeFileSync('extract.js',code);
require('esbuild').buildSync({entryPoints:['extract.js'],platform:'node',bundle:true,minify:true,outfile:'bundle/scene.cjs'})
