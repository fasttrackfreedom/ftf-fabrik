// Standbilder zur Kontrolle. node stills.js <index.html> <timing.json> <aspect> <out_prefix> <t1,t2,...>
const puppeteer=require('puppeteer-core');const path=require('path');const fs=require('fs');
(async()=>{const [,,page,timing,aspect,pre,ts]=process.argv;const [W,H]=aspect==='9:16'?[1080,1920]:[1920,1080];
const exe=process.env.CHROME||['/usr/bin/google-chrome','/usr/bin/google-chrome-stable','/usr/bin/chromium','/usr/bin/chromium-browser'].find(fs.existsSync);
const br=await puppeteer.launch({executablePath:exe,args:['--no-sandbox','--allow-file-access-from-files','--use-gl=swiftshader','--enable-unsafe-swiftshader','--hide-scrollbars']});
const p=await br.newPage();await p.setViewport({width:W,height:H});const errs=[];p.on('pageerror',e=>errs.push(e.message));p.on('console',m=>{if(m.type()==='error')errs.push(m.text())});
await p.goto('file://'+path.resolve(page)+'?aspect='+aspect);await p.waitForFunction('typeof window.setup==="function"&&typeof window.seek==="function"',{timeout:30000});
await p.evaluate(async(T,o)=>{await window.setup(T,o);if(document.fonts)await document.fonts.ready},JSON.parse(fs.readFileSync(timing,'utf8')),{aspect,width:W,height:H});
let i=0;for(const t of ts.split(',').map(Number)){await p.evaluate(t=>window.seek(t),t);await p.screenshot({path:`${pre}${String(i++).padStart(3,'0')}.jpg`,type:'jpeg',quality:80})}
if(errs.length)console.log('FEHLER in der Seite:',errs.slice(0,5).join(' | '));await br.close();console.log('ok',i);})();
