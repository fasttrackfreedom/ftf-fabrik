window.sleep=ms=>new Promise(r=>setTimeout(r,ms));
window.dlgOpen=()=>{const d=document.querySelector('ytcp-uploads-dialog tp-yt-paper-dialog'); if(!d) return false; const r=d.getBoundingClientRect(); return r.width>0&&getComputedStyle(d).display!='none';};
window.openDlg=async()=>{ const fp=document.querySelector('ytcp-uploads-dialog ytcp-uploads-file-picker'); if(dlgOpen()&&fp&&fp.getBoundingClientRect().width>0) return true;
 let it=[...document.querySelectorAll('[role=menuitem], tp-yt-paper-item')].find(e=>e.offsetParent&&/Videos hochladen/.test(e.textContent));
 if(!it){ const b=[...document.querySelectorAll('ytcp-button, button')].find(e=>e.offsetParent&&e.textContent.trim()=='Erstellen'); b&&b.click(); await sleep(1000);
  it=[...document.querySelectorAll('[role=menuitem], tp-yt-paper-item')].find(e=>e.offsetParent&&/Videos hochladen/.test(e.textContent)); }
 it&&it.click(); for(let i=0;i<20;i++){ const inp=document.querySelector('ytcp-uploads-dialog input[type=file]'); if(inp&&dlgOpen()) return true; await sleep(500);} return false; };
window.getFile=async(urls,name)=>{ const parts=[]; for(const u of urls){ const r=await fetch(u,{cache:'no-store'}); if(!r.ok) throw 'fetch '+r.status+' '+u; parts.push(await r.blob()); } return new File(parts,name,{type:'video/mp4'}); };
window.setTxt=(el,t)=>{ el.focus(); document.execCommand('selectAll'); document.execCommand('delete'); document.execCommand('insertText',false,t); };
window.startUpload=async(file,title,desc)=>{ if(!(await openDlg())) return 'nodlg'; const inp=document.querySelector('ytcp-uploads-dialog input[type=file]'); const dt=new DataTransfer(); dt.items.add(file); inp.files=dt.files; inp.dispatchEvent(new Event('change',{bubbles:true}));
 let tb=[]; for(let i=0;i<60;i++){ tb=[...document.querySelectorAll('ytcp-uploads-dialog #textbox[contenteditable=true]')]; if(tb.length>=2)break; await sleep(500);} if(tb.length<2) return 'notb';
 await sleep(800); setTxt(tb[0],title); await sleep(300); setTxt(tb[1],desc); await sleep(300);
 const nk=document.querySelector('ytcp-uploads-dialog tp-yt-paper-radio-button[name=VIDEO_MADE_FOR_KIDS_NOT_MFK]'); nk&&nk.click();
 for(let i=0;i<3;i++){ document.querySelector('ytcp-uploads-dialog #next-button').click(); await sleep(1500);} return 'ok'; };
window.closeDone=async()=>{ const c=[...document.querySelectorAll('ytcp-button, button, ytcp-icon-button')].find(e=>e.offsetParent&&(/^Schließen$/.test(e.textContent.trim())||/Schließen/.test(e.getAttribute('aria-label')||''))); c&&c.click(); await sleep(1500); return !!c; };
window.pickDay=async(y,m,d)=>{ let dp;
 for(let t=0;t<10;t++){ dp=[...document.querySelectorAll('ytcp-date-picker')].find(e=>e.offsetParent&&e.querySelectorAll('span.calendar-day').length>20);
  if(dp) break; const tr=document.querySelector('ytcp-uploads-dialog ytcp-datetime-picker ytcp-dropdown-trigger'); if(tr&&t%3==0) tr.click(); await sleep(700); }
 if(!dp) return 'bad nopicker';
 const hdr=dp.innerText.match(/([A-ZÄÖÜ]{3})\.? (\d{4})/); const mon={JAN:0,FEB:1,'MÄR':2,MRZ:2,APR:3,MAI:4,JUN:5,JUL:6,AUG:7,SEP:8,OKT:9,NOV:10,DEZ:11};
 const sm=hdr?mon[hdr[1]]:11, sy=hdr?+hdr[2]:2026;
 const spans=[...dp.querySelectorAll('span.calendar-day')].filter(e=>e.textContent.trim()!='');
 const idx=Math.round((Date.UTC(y,m-1,d)-Date.UTC(sy,sm,1))/864e5); const el=spans[idx]; if(!el||el.textContent.trim()!=String(d)) return 'bad '+(el&&el.textContent)+' '+idx; el.click(); await sleep(700); return 'ok'; };
window.setTime=async(time)=>{ const pk=document.querySelector('ytcp-uploads-dialog ytcp-datetime-picker'); const inp=pk.querySelector('tp-yt-paper-input input');
 inp.click(); inp.focus(); await sleep(700);
 const it=[...document.querySelectorAll('tp-yt-paper-item, [role=option]')].find(e=>e.textContent.trim()==time); if(!it) return time+' NOITEM (nur Viertelstunden möglich)'; it.click(); await sleep(700);
 const db=document.querySelector('ytcp-uploads-dialog #done-button'); return inp.value+(db.hasAttribute('disabled')?' DISABLED':' ok'); };
window.sched=async(y,m,d,time)=>{ let pk=document.querySelector('ytcp-uploads-dialog ytcp-datetime-picker'); if(!pk||!pk.offsetParent){ const sec=[...document.querySelectorAll('ytcp-uploads-dialog *')].filter(e=>e.offsetParent&&e.children.length==0&&e.textContent.trim()=='Veröffentlichungszeitpunkt festlegen'); sec[0]&&sec[0].click(); await sleep(1200);} const r=await pickDay(y,m,d); if(r!='ok') return r; return await setTime(time); };
window.ackDlg=async()=>{ const ok=[...document.querySelectorAll('ytcp-button, button, tp-yt-paper-button')].find(e=>{const r=e.getBoundingClientRect(); return r.width>0&&/^OK$/.test(e.textContent.trim());}); if(ok){ok.click(); await sleep(1500); return true;} return false; };
window.finishSched=async()=>{ const db=document.querySelector('ytcp-uploads-dialog #done-button'); if(db.hasAttribute('disabled')) return 'DISABLED'; db.click(); let t='';
 for(let i=0;i<30;i++){ await sleep(1000); if(await ackDlg()){ await sleep(1000); const d2=document.querySelector('ytcp-uploads-dialog #done-button'); if(dlgOpen()&&d2&&!d2.hasAttribute('disabled')) d2.click(); }
  t=[...document.querySelectorAll('tp-yt-paper-dialog, ytcp-dialog')].filter(e=>e.getBoundingClientRect().width>0).map(e=>e.innerText).join(' '); if(!dlgOpen()&&/festgelegt/.test(t)) break; }
 const m=t.match(/am (.*?) auf öffentlich/); const l=t.match(/https:\/\/\S+/); await closeDone(); await sleep(500); return dlgOpen()?'STILL_OPEN':('ok '+(m&&m[1])+' '+(l&&l[0])); };
window.runSet=async(v,y,m,d,longTime,shortTimes,doLong=true,start=0)=>{ window.JOB={v,log:[],done:false}; const B='https://claudeweg.vercel.app/yt/'+v+'/';
 try{ const M=await (await fetch(B+'meta.json',{cache:'no-store'})).json();
  if(doLong){ const f=await getFile([B+'long.part00',B+'long.part01',B+'long.part02'].slice(0,M.parts||2),v+'.mp4'); const u=await startUpload(f,M.title,M.description); JOB.log.push('long '+u); if(u!='ok') throw 'stop'; const r=await sched(y,m,d,longTime); JOB.log.push(r); if(!/ ok$/.test(r)) throw 'stop'; const fr=await finishSched(); JOB.log.push(fr); if(!/^ok/.test(fr)) throw 'stop'; }
  for(let i=start;i<M.shorts.length&&i<shortTimes.length;i++){ const s=M.shorts[i]; const sf=await getFile([B+s.file],s.file); const u=await startUpload(sf,s.title,s.description); JOB.log.push(s.file+' '+u); if(u!='ok') throw 'stop'; const r=await sched(y,m,d,shortTimes[i]); JOB.log.push(r); if(!/ ok$/.test(r)) throw 'stop'; const fr=await finishSched(); JOB.log.push(fr); if(!/^ok/.test(fr)) throw 'stop'; }
 }catch(e){ JOB.log.push('ERR '+e); } JOB.done=true; };
'helpers loaded';

// Thumbnail: auf https://studio.youtube.com/video/<ID>/edit?authuser=support@fasttrackfreedom.de ausführen
window.upThumb=async(v)=>{ let url='https://claudeweg.vercel.app/yt/thumbs/'+v+'.jpg'; if(v.includes('/')) url='https://claudeweg.vercel.app/yt/'+v+'.thumb.jpg'; const r=await fetch(url,{cache:'no-store'}); if(!r.ok) return 'fetch '+r.status; const b=await r.blob(); const f=new File([b],'thumb_'+v+'.jpg',{type:'image/jpeg'}); const inp=document.querySelector('input[type=file][accept*=image]'); if(!inp) return 'noinput'; const dt=new DataTransfer(); dt.items.add(f); inp.files=dt.files; inp.dispatchEvent(new Event('change',{bubbles:true})); await new Promise(r=>setTimeout(r,6000)); document.querySelector('#save').click(); await new Promise(r=>setTimeout(r,5000)); return (document.body.innerText.match(/Änderungen gespeichert|Bestätigung deiner Identität erforderlich/)||['?'])[0]; };

// Verknüpftes Video (Ähnliches Video) für Shorts setzen. Auf der Shorts Liste ausführen:
// linkAll('10 Rätsel der Geschichte') verknüpft alle Shorts, deren Beschreibung "Ausschnitt aus: <Titel>" enthält und die noch kein ähnliches Video haben.
window.go=async(path)=>{ history.pushState({},'',path); dispatchEvent(new PopStateEvent('popstate',{state:{}})); await sleep(1000); };
window.linkShort=async(row)=>{ await go('/video/'+row.id+'/edit'); let ok=false;
 for(let i=0;i<40;i++){ await sleep(500); const tb=document.querySelector('#textbox[contenteditable=true]'); if(tb&&tb.innerText.trim()==row.title){ok=true;break;} }
 if(!ok) return 'noload'; await sleep(3000); const pk=document.querySelector('ytcp-shorts-content-links-picker'); if(!pk) return 'nopicker';
 if(pk.innerText.includes(row.want)) return 'ok';
 (pk.querySelector('[role=button]')||pk.firstElementChild||pk).click(); let card;
 for(let i=0;i<15;i++){ await sleep(800); card=[...document.querySelectorAll('ytcp-entity-card')].find(c=>c.getBoundingClientRect().width>0&&c.innerText.trim().startsWith(row.want)); if(card) break; if(i==5) pk.click(); }
 if(!card) return 'nocard'; card.click(); await sleep(1500); if(!pk.innerText.includes(row.want)) return 'notset';
 document.querySelector('#save').click(); for(let i=0;i<10;i++){ await sleep(1000); if(document.querySelector('#save').hasAttribute('disabled')) return 'gesetzt'; } return 'nosave'; };
window.linkAll=async(longTitlePrefix)=>{ window.LINKJOB={log:[],done:false};
 const rows=[...document.querySelectorAll('ytcp-video-row')].map(r=>{ const a=r.querySelector('a[href*="/video/"]'); const id=a&&a.href.match(/video\/([^/]+)/)[1]; const title=(r.querySelector('#video-title')||{textContent:''}).textContent.trim(); const m=r.innerText.match(/Ausschnitt aus: (10 [^.]*)/); return {id,title,want:(m&&m[1].startsWith(longTitlePrefix))?longTitlePrefix:null}; }).filter(x=>x.id&&x.want);
 for(const r of rows){ let x; try{x=await linkShort(r);}catch(e){x='err '+e;} LINKJOB.log.push(r.id+' '+x); } LINKJOB.done=true; };

// Kanal wechseln in Studio (alle Kanäle liegen unter support@fasttrackfreedom.de). Danach lädt die Seite neu, Helfer erneut einfügen.
// Prüfen: location.pathname enthält die channel_id aus youtube/kanaele.json.
window.switchChannel=async(name)=>{ document.querySelector('#avatar-btn')?.click(); await sleep(1500);
 const sw=[...document.querySelectorAll('tp-yt-paper-item, [role=menuitem], ytd-compact-link-renderer')].find(e=>e.getBoundingClientRect().width>0&&/Kanal wechseln|Konto wechseln/.test(e.textContent)); if(!sw) return 'nomenu'; sw.click(); await sleep(2500);
 const p=[...document.querySelectorAll('ytd-account-item-renderer, tp-yt-paper-item')].find(e=>e.getBoundingClientRect().width>0&&e.textContent.includes(name)); if(!p) return 'nochannel'; p.click(); return 'switching'; };

// Profilbild und Banner setzen. Seite vorher: https://studio.youtube.com/channel/<ID>/editing/profile
// Bilder liegen unter https://claudeweg.vercel.app/yt/branding/<slug>_profil.png und _banner.png
async function setBranding(slug){
  const base='https://claudeweg.vercel.app/yt/branding/'+slug;
  const vis=()=>[...document.querySelectorAll('ytcp-dialog,tp-yt-paper-dialog')].find(d=>d.getBoundingClientRect().height>0);
  async function put(idx,url,name){
    const b=await (await fetch(url,{cache:'no-store'})).blob();
    if(!b.type.startsWith('image')) throw new Error('Bild fehlt: '+url);
    const i=document.querySelectorAll('input[type=file]')[idx]; const dt=new DataTransfer();
    dt.items.add(new File([b],name,{type:'image/png'})); i.files=dt.files; i.dispatchEvent(new Event('change',{bubbles:true}));
    for(let k=0;k<20&&!vis();k++) await sleep(500);
    const d=vis(); if(!d) throw new Error('kein Zuschnitt Dialog');
    [...d.querySelectorAll('ytcp-button,button')].find(b=>b.innerText.trim()==='Fertig').click();
    for(let k=0;k<20&&vis();k++) await sleep(500);
  }
  await put(1,base+'_profil.png','profil.png');   // Eingabe 1 = Profilbild
  await put(0,base+'_banner.png','banner.png');   // Eingabe 0 = Banner
  [...document.querySelectorAll('ytcp-button,button')].find(b=>b.innerText.trim()==='Veröffentlichen').click();
  for(let k=0;k<20;k++){ await sleep(500); if(/Änderungen wurden veröffentlicht/.test(document.body.innerText)) return 'BRANDING OK'; }
  return 'BRANDING UNKLAR, Screenshot pruefen';
}
