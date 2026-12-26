// Hilfen fuer HTML Videos. Vertrag siehe youtube/html/ANLEITUNG.md
const K = {
  cl:(x,a=0,b=1)=>Math.max(a,Math.min(b,x)),
  seg:(t,a,b)=>K.cl((t-a)/(b-a)),
  eo:x=>1-Math.pow(1-x,3), eio:x=>x<.5?4*x*x*x:1-Math.pow(-2*x+2,3)/2,
  back:x=>{const c=1.7;return 1+(c+1)*Math.pow(x-1,3)+c*Math.pow(x-1,2)},
  lerp:(a,b,x)=>a+(b-a)*x,
  rng:seed=>()=>{seed=(seed*16807)%2147483647;return (seed-1)/2147483646}, // nie Math.random
  T:null, opts:null,
  // aktueller Teil: {i, part, p (0..1 im Teil), local (Sekunden seit Teilstart)}
  part(t){const P=K.T.parts;let i=P.findIndex(p=>t<p.end+0.3);if(i<0)i=P.length-1;const p=P[i];
    return {i,part:p,local:t-p.start,p:K.cl((t-p.start)/Math.max(0.01,p.end-p.start))}},
  // aktueller Satz im Teil: {j, line, p, local} oder null
  line(t){const {part}=K.part(t);for(let j=0;j<part.lines.length;j++){const l=part.lines[j];if(t>=l.start-0.05&&t<l.end+0.2)return {j,line:l,local:t-l.start,p:K.cl((t-l.start)/(l.end-l.start))}}return null},
  portrait(){return innerHeight>innerWidth},
  // Untertitel auf ein Canvas 2D: Satz des Moments, Wort fuer Wort hervorgehoben
  caption(ctx,t,{y=null,size=null,color='#fff',hi='#ffd23f',box='rgba(0,0,0,.55)',maxw=null}={}){
    const L=K.line(t);if(!L)return;const W=ctx.canvas.width,H=ctx.canvas.height,por=H>W;
    size=size||(por?54:46);maxw=maxw||W*(por?0.84:0.7);y=y??(por?H*0.8:H*0.88);
    ctx.font=`800 ${size}px "DM Sans",sans-serif`;const words=L.line.text.split(' ');const rows=[];let r=[];
    for(const w of words){const tt=[...r,w].join(' ');if(ctx.measureText(tt).width>maxw&&r.length){rows.push(r);r=[w]}else r.push(w)}rows.push(r);
    const lh=size*1.25,h=rows.length*lh+size*0.6;const k=Math.floor(L.p*words.length);
    ctx.fillStyle=box;ctx.beginPath();ctx.roundRect(W/2-maxw/2-30,y-h/2,maxw+60,h,size*0.5);ctx.fill();
    let n=0;rows.forEach((row,ri)=>{const tw=ctx.measureText(row.join(' ')).width;let x=W/2-tw/2;const yy=y-h/2+size*0.3+lh*(ri+0.5)+size*0.35;
      row.forEach(w=>{ctx.fillStyle=n<=k?hi:color;ctx.textAlign='left';ctx.fillText(w,x,yy);x+=ctx.measureText(w+' ').width;n++})});
  }
};
window.K=K;
