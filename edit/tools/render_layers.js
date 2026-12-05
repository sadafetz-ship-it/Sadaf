// Animate each approved storyboard page and render it as layers per frame:
// A = everything under the speaker (or the whole page for full-screen boards), B = everything over the speaker.
const {chromium}=require('playwright');const fs=require('fs');
const [W,only]=process.argv.slice(2);const NOWASH=!!process.env.NOWASH;const OUT=W+(NOWASH?'/build/Lnw':'/build/L');
const sb=JSON.parse(fs.readFileSync(W+'/tools/sb_v24.json'));const TL=JSON.parse(fs.readFileSync(W+'/tools/timeline.json'));
const words=JSON.parse(fs.readFileSync(W+'/words.json'));const FPS=30;
(async()=>{const br=await chromium.launch();const pg=await br.newPage({viewport:{width:1080,height:1920}});
for(const [s,a,b] of TL){ if(only && !only.split(',').includes(String(s))) continue;
 const r=sb.find(x=>x.s===s);const dir=`${OUT}/S${s}`;fs.mkdirSync(dir,{recursive:true});
 await pg.goto('file://'+W+'/frames/'+r.img+'_gsunset.html');await pg.evaluate(()=>document.fonts.ready);await pg.waitForTimeout(700);
 const bw=words.filter(w=>w.s>=a-0.05&&w.s<b).map(w=>({w:w.w.toLowerCase().replace(/[’']/g,'').replace(/[^a-z0-9]/g,''),t:w.s-a}));
 const meta=await pg.evaluate(({bw,dur,NOWASH})=>{
  const st=document.createElement('style');st.textContent='html,body{background:transparent!important}.tag{display:none!important}';document.head.appendChild(st);
  const kids=[...document.body.children];
  const cut=kids.find(e=>e.tagName==='IMG'&&/_cut\.png$/.test(e.getAttribute('src')||'')&&e.classList.contains('bg'));
  const foot=kids.find(e=>e.tagName==='IMG'&&e.classList.contains('bg')&&!/_cut\.png$/.test(e.getAttribute('src')));
  if(foot) foot.style.visibility='hidden'; if(cut) cut.style.visibility='hidden';
  const norm=s=>s.toLowerCase().replace(/[’']/g,'').replace(/[^a-z0-9 ]/g,' ').split(/\s+/).filter(Boolean);
  const wt=txt=>{const ws=norm(txt);for(const w of bw){if(w.w.length>=2&&ws.some(x=>x===w.w||(x.length>=4&&w.w.startsWith(x))))return w.t}return null};
  const skip=e=>['SCRIPT','STYLE'].includes(e.tagName)||e===cut||e===foot||e.classList.contains('tint')||e.classList.contains('grade')||e.classList.contains('tag')||(e.tagName==='DIV'&&e.classList.contains('abs')&&e.children.length===0&&!e.textContent.trim()&&getComputedStyle(e).inset==='0px');
  const isBg=e=>{if(foot)return false;const r=e.getBoundingClientRect();return r.width>=1000&&r.height>=1700&&r.left<=40&&r.top<=40};
  const anim=kids.filter(e=>!skip(e)&&!isBg(e));let ends=[0];let k=0;
  const pop=(el,d,big)=>{const kf=big?[{opacity:0,scale:'1.35'},{opacity:1,scale:'0.97',offset:.6},{opacity:1,scale:'1'}]:[{opacity:0,scale:'0.86',translate:'0 36px'},{opacity:1,scale:'1.03',translate:'0 0',offset:.7},{opacity:1,scale:'1',translate:'0 0'}];
    const du=big?420:620;el.animate(kf,{duration:du,delay:d*1000,fill:'both',easing:'cubic-bezier(.2,.8,.2,1)'});ends.push(d*1000+du)};
  const firstText=Math.min(...anim.map(e=>wt(e.innerText||e.textContent)).filter(x=>x!==null),99);
  const base=firstText<99?Math.max(0,firstText-0.12):0.05;
  // colour-wash beats (S01/S08): wash floods in, glow blocks flicker on and breathe, cursor drifts up and clicks with a ripple
  const washes=kids.filter(e=>e.classList.contains('abs')&&(e.style.mixBlendMode==='color'||e.style.mixBlendMode==='screen'));
  if(washes.length){const K=Math.min(1,dur/1.1);
    // yellow light: colour wash floods in and gently pulses; the glow light flickers on like a lamp, breathes and drifts; a light sweep crosses the frame; both fade out at the end of S08
    const D=dur*1000, out=dur>0.6?220:0;
    const scr=washes.find(w=>w.style.mixBlendMode==='screen'), col=washes.find(w=>w.style.mixBlendMode==='color');
    const kfT=(pts)=>pts.map(([t,o,b])=>({offset:Math.min(1,Math.max(0,t/D)),opacity:o,filter:`brightness(${b})`}));
    if(NOWASH){washes.forEach(w=>w.style.visibility='hidden')}
    if(col&&!NOWASH){const pts=[[0,0,1.8],[130*K,1,1.25],[260*K,1,1]];
      if(dur>0.6){for(let t=260+380;t+380<D-out;t+=760)pts.push([t,.82,1],[t+380,1,1.08]);pts.push([D-out,1,1],[D,0,1])}
      else pts.push([D,1,1]);
      col.animate(kfT(pts),{duration:D,fill:'both',easing:'ease-in-out'});}
    if(scr&&!NOWASH){const pts=[[0,0,2.2],[40*K,1,2],[80*K,.25,1.4],[125*K,1,1.6],[170*K,.45,1.2],[230*K,1,1.3],[300*K,1,1]];
      if(dur>0.6){for(let t=300+330;t+330<D-out;t+=660)pts.push([t,.6,1],[t+330,1,1.2]);pts.push([D-out,1,1],[D,0,1])}
      else pts.push([D,1,1]);
      scr.animate(kfT(pts),{duration:D,fill:'both',easing:'ease-in-out'});
      scr.style.backgroundSize='150% 150%';
      scr.animate([{backgroundPosition:'0% 20%'},{backgroundPosition:'60% 45%',offset:.6},{backgroundPosition:'35% 70%'}],{duration:D,fill:'both',easing:'ease-in-out'});
      const sw=document.createElement('div');
      sw.style.cssText='position:absolute;left:-700px;top:-300px;width:520px;height:2600px;rotate:18deg;background:linear-gradient(90deg,rgba(255,208,0,0),rgba(255,224,90,.55) 35%,rgba(255,250,220,.7) 50%,rgba(255,224,90,.55) 65%,rgba(255,208,0,0));mix-blend-mode:screen;filter:blur(28px);pointer-events:none';
      scr.after(sw);const sd=Math.min(760,D*0.95),s0=dur>0.6?330:0;
      sw.animate([{translate:'0 0',opacity:0},{opacity:1,offset:.15},{opacity:1,offset:.8},{translate:'2300px 0',opacity:0}],{duration:sd,delay:s0,fill:'both',easing:'cubic-bezier(.45,0,.25,1)'});}
    const blocks=anim.filter(e=>e.tagName==='DIV'&&e.offsetWidth===130&&!e.textContent.trim());
    if(NOWASH){blocks.forEach(b=>b.style.visibility='hidden')}  // yellow pixel squares removed from S01/S08 at the user's request
    else blocks.forEach((b,i)=>{const o=parseFloat(b.style.opacity||'1');const d0=(60+i*55)*K;
      b.animate([{opacity:0,translate:'-60px 0',scale:'.6'},{opacity:o,translate:'0 0',scale:'1.08',offset:.25},{opacity:o*.25,offset:.45},{opacity:o,offset:.6},{opacity:o*.45,offset:.8},{opacity:o,translate:'0 0',scale:'1'}],{duration:420*K,delay:d0,fill:'both',easing:'linear'});
      if(dur>0.6)b.animate([{opacity:o},{opacity:o*.55},{opacity:o}],{duration:760,delay:d0+420,iterations:Infinity,easing:'ease-in-out'});});
    const cur=anim.find(e=>e.tagName.toLowerCase()==='svg'&&e.querySelector('path')&&e.getAttribute('viewBox')==='0 0 24 28');
    if(cur&&NOWASH){cur.style.visibility='hidden'}  // cursor removed from S01/S08 at the user's request
    else if(cur){const arrive=(120+520)*K;const r=cur.getBoundingClientRect();
      cur.animate([{opacity:0,translate:'170px 460px',rotate:'12deg'},{opacity:1,offset:.3},{opacity:1,translate:'0 0',rotate:'0deg'}],{duration:520*K,delay:120*K,fill:'both',easing:'cubic-bezier(.2,.8,.2,1)'});
      cur.style.transformOrigin='6px 6px';
      cur.animate([{scale:'1'},{scale:'.78'},{scale:'1'}],{duration:200*K,delay:arrive+60*K,fill:'both',easing:'ease-in-out'});
      const rp=document.createElement('div');
      rp.style.cssText=`position:absolute;left:${r.left-34}px;top:${r.top-34}px;width:80px;height:80px;border-radius:50%;border:4px solid #FFD000;box-shadow:0 0 18px #FFD000;pointer-events:none;z-index:40`;
      cur.after(rp);rp.animate([{opacity:0,scale:'.2'},{opacity:1,scale:'.5',offset:.15},{opacity:0,scale:'2.2'}],{duration:520*K,delay:arrive+120*K,fill:'both',easing:'ease-out'});
      ends.push(arrive+700*K);}
    anim.splice(0,anim.length,...anim.filter(e=>!blocks.includes(e)&&e!==cur));ends.push(dur*1000);}
  const tagI=kids.findIndex(e=>e.classList.contains('tag'));const isFx=e=>tagI>=0&&kids.indexOf(e)>tagI;const slams=[];const fxEls=[];
  anim.forEach(el=>{if(isFx(el)){fxEls.push(el);return}
   if(!foot&&el.tagName==='IMG'){const r=el.getBoundingClientRect();const dx=(r.left+r.width/2)<540?-1:1,dy=(r.top+r.height/2)<960?-1:1;el.animate([{opacity:0,translate:`${dx*150}px ${dy*150}px`,scale:'0.94'},{opacity:1,offset:.45},{opacity:1,translate:'0 0',scale:'1'}],{duration:1200,delay:0,fill:'both',easing:'cubic-bezier(.16,1,.3,1)'});el.animate([{rotate:'0deg'},{rotate:`${dx*dy*1.5}deg`}],{duration:dur*1000,fill:'both',composite:"add"});ends.push(dur*1000);return}let d=el.classList.contains('tg3')?null:wt(el.innerText||el.textContent);d=d===null?Math.min(base+0.09*(k++),dur-0.7):Math.max(0,d-0.12);d=Math.max(0,Math.min(d,dur-0.35));
    // slide-up text (ref “Money can buy Happiness”): letters rise from a mask line, ~1 f apart, each word on its spoken word
    const hasBox=e=>{const cs=getComputedStyle(e);const clipT=cs.webkitBackgroundClip==='text'||cs.backgroundClip==='text';
      return (cs.backgroundColor!=='rgba(0, 0, 0, 0)'&&cs.backgroundColor!=='transparent')||(cs.backgroundImage!=='none'&&!clipT)||parseFloat(cs.borderTopWidth)>0||parseFloat(cs.borderBottomWidth)>0||['IMG','SVG','svg','CANVAS'].includes(e.tagName)||e.classList.contains('tg3')};
    const chain=(c)=>{for(let x=c;x;x=x.parentElement){if(x!==c&&hasBox(x))return false;if(x===c&&(hasBox(x)&&!(getComputedStyle(x).backgroundClip==='text'||getComputedStyle(x).webkitBackgroundClip==='text')))return false;if(x===el)return true}return true};
    const leaves=(el.closest('svg')||el.tagName.toLowerCase()==='svg')?[]:[el,...el.querySelectorAll('*')].filter(c=>!c.closest('svg')&&[...c.childNodes].some(n=>n.nodeType===3&&n.textContent.trim())&&parseFloat(getComputedStyle(c).fontSize)>=30&&chain(c));
    if(!leaves.length){pop(el,d,false);return}
    // everything visual in the container that is not slide text pops in as before
    const vis=[...el.querySelectorAll('*')].filter(c=>hasBox(c)&&!leaves.some(l=>l.contains(c)||c.contains(l)));
    vis.filter(c=>!vis.some(o=>o!==c&&o.contains(c))).forEach(c=>pop(c,d,false));
    if(hasBox(el)&&!leaves.includes(el)){pop(el,d,false);return}
    let ptr=0;
    leaves.forEach(leaf=>{const cs=getComputedStyle(leaf);const clipT=(cs.webkitBackgroundClip==='text'||cs.backgroundClip==='text')&&cs.backgroundImage!=='none';
      const rg=document.createRange();rg.selectNodeContents(leaf);const q=rg.getBoundingClientRect();const gimg=cs.backgroundImage;
      let t0=wt(leaf.innerText||leaf.textContent);t0=t0===null?d:Math.max(d,t0-0.05);let prev=t0-0.07;
      const big=parseFloat(cs.fontSize)>=120;const chars=[];
      [...leaf.childNodes].filter(n=>n.nodeType===3&&n.textContent.trim()).forEach(tn=>{const frag=document.createDocumentFragment();
        tn.textContent.split(/(\s+)/).forEach(w=>{if(!w)return;if(/^\s+$/.test(w)){frag.appendChild(document.createTextNode(w));return}
          const nw=norm(w)[0];let tw=null;if(nw){for(let i=ptr;i<bw.length;i++){const b=bw[i].w;if(b===nw||(nw.length>=4&&b.startsWith(nw))){if(bw[i].t>=t0-0.3){tw=bw[i].t;ptr=i+1;break}}}}
          tw=tw===null?prev+0.07:Math.max(prev+0.04,tw-0.05);const stw=Math.min(60,520/w.length)*w.length/1000;tw=Math.max(0,Math.min(tw,dur-0.62-stw-0.05));prev=tw;
          const wrap=document.createElement('span');wrap.style.cssText='display:inline-block;clip-path:inset(-80% -40% -0.06em -40%);white-space:pre';
          const st=Math.min(60,520/w.length);[...w].forEach((ch,j)=>{const s=document.createElement('span');s.textContent=ch;s.style.display='inline-block';wrap.appendChild(s);chars.push([s,tw+j*st/1000])});
          frag.appendChild(wrap);if(big)slams.push(tw)});
        tn.replaceWith(frag)});
      chars.forEach(([s,t])=>{if(clipT){const r=s.getBoundingClientRect();const P=(k,v)=>s.style.setProperty(k,v,'important');P('background-image',gimg);P('background-repeat','no-repeat');
          P('background-size',`${q.width}px ${q.height}px`);P('background-position',`${q.left-r.left}px ${q.top-r.top}px`);P('-webkit-background-clip','text');P('background-clip','text');P('color','transparent');P('-webkit-text-fill-color','transparent')}});
      if(clipT){leaf.style.setProperty('background-image','none','important')}
      chars.forEach(([s,t])=>{s.animate([{translate:'0 115%'},{translate:'0 0'}],{duration:620,delay:t*1000,fill:'both',easing:'cubic-bezier(.16,1,.3,1)'});ends.push(t*1000+620)});
      // extra bits inside the line (e.g. the orange full stop) land after the last letter
      const lastT=chars.length?chars[chars.length-1][1]:t0;[...leaf.children].filter(c=>!c.querySelector('span[style*="inline-block"]')&&c.style.display!=='inline-block').forEach(c=>pop(c,lastT+0.05,false));
    });});
  const fxT=slams.length?Math.max(...slams)+0.2:base+0.1;fxEls.forEach((el,i)=>pop(el,Math.min(fxT+0.03*i,dur-0.5),false));
  // layer membership
  const idx=cut?kids.indexOf(cut):kids.length;
  kids.forEach((e,i)=>{e.dataset.layer=i<idx?'A':'B'});
  return {hasCut:!!cut,hasFoot:!!foot,end:Math.max(...ends)};},{bw,dur:b-a,NOWASH});
 const n=Math.round(b*FPS)-Math.round(a*FPS);const lastAnim=Math.min(n-1,Math.ceil(meta.end/1000*FPS)+1);
 const layers=meta.hasCut?['A','B']:['A'];
 const hide=await pg.evaluateHandle(()=>{const s=document.createElement('style');document.head.appendChild(s);return s});
 for(const L of layers){await pg.evaluate(([s,L])=>{s.textContent=`body>[data-layer]:not([data-layer="${L}"]){visibility:hidden!important}`},[hide,L]);
  for(let f=0;f<=lastAnim;f++){await pg.evaluate(ms=>{document.getAnimations().forEach(x=>{x.pause();x.currentTime=ms})},f*1000/FPS);
   await pg.screenshot({path:`${dir}/${L}_${String(f).padStart(3,'0')}.png`,omitBackground:true});}}
 fs.writeFileSync(`${dir}/meta.json`,JSON.stringify({...meta,s,a,b,n,lastAnim,layers}));
 console.log('S'+s,JSON.stringify({n,lastAnim,layers,foot:meta.hasFoot}));}
await br.close();})();
