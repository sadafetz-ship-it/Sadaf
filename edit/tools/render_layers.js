// Animate each approved storyboard page and render it as layers per frame:
// A = everything under the speaker (or the whole page for full-screen boards), B = everything over the speaker.
const {chromium}=require('playwright');const fs=require('fs');
const [W,only]=process.argv.slice(2);const OUT=W+'/build/L';
const sb=JSON.parse(fs.readFileSync(W+'/tools/sb_v24.json'));const TL=JSON.parse(fs.readFileSync(W+'/tools/timeline.json'));
const words=JSON.parse(fs.readFileSync(W+'/words.json'));const FPS=30;
(async()=>{const br=await chromium.launch();const pg=await br.newPage({viewport:{width:1080,height:1920}});
for(const [s,a,b] of TL){ if(only && !only.split(',').includes(String(s))) continue;
 const r=sb.find(x=>x.s===s);const dir=`${OUT}/S${s}`;fs.mkdirSync(dir,{recursive:true});
 await pg.goto('file://'+W+'/frames/'+r.img+'_gsunset.html');await pg.evaluate(()=>document.fonts.ready);await pg.waitForTimeout(700);
 const bw=words.filter(w=>w.s>=a-0.05&&w.s<b).map(w=>({w:w.w.toLowerCase().replace(/[’']/g,'').replace(/[^a-z0-9]/g,''),t:w.s-a}));
 const meta=await pg.evaluate(({bw,dur})=>{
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
    const du=big?240:340;el.animate(kf,{duration:du,delay:d*1000,fill:'both',easing:'cubic-bezier(.2,.8,.2,1)'});ends.push(d*1000+du)};
  const firstText=Math.min(...anim.map(e=>wt(e.innerText||e.textContent)).filter(x=>x!==null),99);
  const base=firstText<99?Math.max(0,firstText-0.12):0.05;
  const tagI=kids.findIndex(e=>e.classList.contains('tag'));const isFx=e=>tagI>=0&&kids.indexOf(e)>tagI;const slams=[];const fxEls=[];
  anim.forEach(el=>{if(isFx(el)){fxEls.push(el);return}
   if(!foot&&el.tagName==='IMG'){const r=el.getBoundingClientRect();const dx=(r.left+r.width/2)<540?-1:1,dy=(r.top+r.height/2)<960?-1:1;el.animate([{opacity:0,translate:`${dx*150}px ${dy*150}px`,scale:'0.94'},{opacity:1,offset:.45},{opacity:1,translate:'0 0',scale:'1'}],{duration:700,delay:0,fill:'both',easing:'cubic-bezier(.16,1,.3,1)'});el.animate([{rotate:'0deg'},{rotate:`${dx*dy*1.5}deg`}],{duration:dur*1000,fill:'both',composite:"add"});ends.push(dur*1000);return}let d=el.classList.contains('tg3')?null:wt(el.innerText||el.textContent);d=d===null?Math.min(base+0.05*(k++),dur-0.5):Math.max(0,d-0.12);d=Math.max(0,Math.min(d,dur-0.35));pop(el,d,false);
    // big words slam in on their own spoken word
    el.querySelectorAll('*').forEach(c=>{if(c.closest('svg'))return;const fs=parseFloat(getComputedStyle(c).fontSize);const own=[...c.childNodes].some(n=>n.nodeType===3&&n.textContent.trim());
      if(fs>=120&&own){let t=wt(c.innerText||c.textContent);if(t!==null&&t>d+0.1){pop(c,Math.min(t,dur-0.3),true);slams.push(Math.min(t,dur-0.3))}}});});
  const fxT=slams.length?Math.max(...slams)+0.2:base+0.1;fxEls.forEach((el,i)=>pop(el,Math.min(fxT+0.02*i,dur-0.3),false));
  // layer membership
  const idx=cut?kids.indexOf(cut):kids.length;
  kids.forEach((e,i)=>{e.dataset.layer=i<idx?'A':'B'});
  return {hasCut:!!cut,hasFoot:!!foot,end:Math.max(...ends)};},{bw,dur:b-a});
 const n=Math.round(b*FPS)-Math.round(a*FPS);const lastAnim=Math.min(n-1,Math.ceil(meta.end/1000*FPS)+1);
 const layers=meta.hasCut?['A','B']:['A'];
 const hide=await pg.evaluateHandle(()=>{const s=document.createElement('style');document.head.appendChild(s);return s});
 for(const L of layers){await pg.evaluate(([s,L])=>{s.textContent=`body>[data-layer]:not([data-layer="${L}"]){visibility:hidden!important}`},[hide,L]);
  for(let f=0;f<=lastAnim;f++){await pg.evaluate(ms=>{document.getAnimations().forEach(x=>{x.pause();x.currentTime=ms})},f*1000/FPS);
   await pg.screenshot({path:`${dir}/${L}_${String(f).padStart(3,'0')}.png`,omitBackground:true});}}
 fs.writeFileSync(`${dir}/meta.json`,JSON.stringify({...meta,s,a,b,n,lastAnim,layers}));
 console.log('S'+s,JSON.stringify({n,lastAnim,layers,foot:meta.hasFoot}));}
await br.close();})();
