// node render.js [plantilla.html] [carpeta_salida]  → PNG 1080x1350 por lámina
const {chromium}=require('playwright'),path=require('path'),fs=require('fs');
(async()=>{const h=path.resolve(process.argv[2]||path.join(__dirname,'plantilla.html')),o=process.argv[3]||'out';fs.mkdirSync(o,{recursive:true});
const b=await chromium.launch(),p=await b.newPage({viewport:{width:4400,height:1350}});await p.goto('file://'+h);await p.evaluate(()=>document.fonts.ready);
const e=await p.$$('.s');for(let i=0;i<e.length;i++)await e[i].screenshot({path:path.join(o,`0${i+1}.png`)});await b.close()})()
