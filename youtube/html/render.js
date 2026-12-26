// Rendert ein HTML Video Bild fuer Bild. node render.js <index.html> <timing.json> <aspect 16:9|9:16> <t_von> <t_bis> <out.mp4> [fps]
// Vertrag: die Seite definiert window.setup(T, opts) (async, laedt alles) und window.seek(t) (zeichnet Zeitpunkt t, Sekunden).
const puppeteer=require('puppeteer-core');const {spawn}=require('child_process');const path=require('path');const fs=require('fs');
(async()=>{const [,,page,timing,aspect,a,b,out,fpsA]=process.argv;const fps=+(fpsA||30);
const [W,H]=aspect==='9:16'?[1080,1920]:[1920,1080];const T=JSON.parse(fs.readFileSync(timing,'utf8'));
const exe=process.env.CHROME||['/usr/bin/google-chrome','/usr/bin/google-chrome-stable','/usr/bin/chromium','/usr/bin/chromium-browser'].find(fs.existsSync);
const br=await puppeteer.launch({executablePath:exe,args:['--no-sandbox','--allow-file-access-from-files','--use-gl=swiftshader','--enable-unsafe-swiftshader','--hide-scrollbars','--font-render-hinting=none']});
const p=await br.newPage();await p.setViewport({width:W,height:H});
const errs=[];p.on('pageerror',e=>errs.push(e.message));p.on('console',m=>{if(m.type()==='error')errs.push(m.text())});
await p.goto('file://'+path.resolve(page)+'?aspect='+aspect,{waitUntil:'load'});
await p.waitForFunction('typeof window.setup==="function"&&typeof window.seek==="function"',{timeout:60000});
await p.evaluate(async(T,o)=>{await window.setup(T,o);if(document.fonts)await document.fonts.ready},T,{aspect,width:W,height:H});
const n0=Math.round(+a*fps),n1=Math.round(+b*fps);
const ff=spawn('ffmpeg',['-y','-loglevel','error','-f','image2pipe','-framerate',''+fps,'-i','-','-vf','scale='+W+':'+H,'-c:v','libx264','-preset','veryfast','-crf','20','-pix_fmt','yuv420p','-r',''+fps,out]);
for(let i=n0;i<n1;i++){await p.evaluate(t=>window.seek(t),i/fps);
 if(errs.length){console.error('FEHLER in der Seite:',errs.slice(0,3).join(' | '));process.exit(2)}
 const buf=await p.screenshot({type:'jpeg',quality:88});if(!ff.stdin.write(buf))await new Promise(r=>ff.stdin.once('drain',r));
 if((i-n0)%900===0)console.log('bild',i-n0,'von',n1-n0);}
ff.stdin.end();await new Promise(r=>ff.on('close',r));await br.close();console.log('ok',out,(n1-n0),'bilder');})().catch(e=>{console.error(e);process.exit(1)});
