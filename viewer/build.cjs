// The online edition streams the heavy meshes only after the visitor enters.
// The offline edition has no external requests and can run directly from disk.
const fs = require('node:fs');
const path = require('node:path');
const {buildSync} = require('esbuild');
const {root, text, bytes, image, materials} = require('./assets.cjs');
const offline = process.argv.includes('--offline');
const target = offline ? path.resolve(__dirname,'../dist/Zhongyuan.html') : path.join(root,'index.html');
const read = name => fs.readFileSync(path.join(__dirname,name),'utf8');
const bundle = buildSync({entryPoints:[path.join(__dirname,'walk.js')], bundle:true, minify:true, write:false});
const data = {
  spots:text('poses'), optics:text('optics'), roots:text('lotus'), meta:text('mesh'),
  maps:JSON.stringify(materials(offline)),
  photos:JSON.stringify(Array.from({length:21},(_,i)=>image('album/'+(i+1)+'.jpg',offline)))
};
if (offline) {
  data.scans=text('scans');
  data.petals=text('petal');
  for(const [id, name] of Object.entries({geometry:'mesh',scatter:'climate',models:'scans',field:'field',light:'light',detail:'detail'})) {
    data[id]=bytes(name).toString('base64');
  }
}
const tags = Object.entries(data).map(([id,value]) => '<script type="text/plain" id="'+id+'">'+value.replaceAll('</script','<\\/script')+'</script>');
tags.push('<!-- '+read('THREE-LICENSE.txt')+' -->','<script>'+bundle.outputFiles[0].text.replaceAll('</script','<\\/script')+'</script>');
fs.mkdirSync(path.dirname(target),{recursive:true});
fs.writeFileSync(target,read('site.html').replace('<!--INSERT-->',()=>tags.join('\n')));
console.log('Built',path.basename(target),fs.statSync(target).size,'bytes');
