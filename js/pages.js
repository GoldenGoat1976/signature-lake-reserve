/* Inner pages: reveal, photo viewer, photo strip, copy buttons and the inquiry form. home.js handles nav, lake, bar and tracking. */
(function(){
const reduce=matchMedia('(prefers-reduced-motion: reduce)').matches;
const track=(n,p)=>{if(window.slrTrack) window.slrTrack(n,p||{});};

/* reveal: content is visible at rest and only rises when it scrolls in */
if(!reduce&&'IntersectionObserver' in window){
  const io=new IntersectionObserver(es=>es.forEach(e=>{if(e.isIntersecting){e.target.classList.remove('pre');io.unobserve(e.target);}}),{rootMargin:'0px 0px -8% 0px'});
  document.querySelectorAll('.rv').forEach(el=>{if(el.getBoundingClientRect().top>innerHeight){el.classList.add('pre');io.observe(el);}});
}

/* ---------- motion ---------- */
if(!reduce&&'IntersectionObserver' in window){
  /* staggered entrances */
  const groups=['.mosaic','.gallery','.features','.rooms','.steps','.route','.notes','.q-row','.strip','.stats','.faq-list','.pair','.reach'];
  const io2=new IntersectionObserver(es=>es.forEach(e=>{if(e.isIntersecting){e.target.classList.add('in');io2.unobserve(e.target);}}),{rootMargin:'0px 0px -6% 0px'});
  groups.forEach(sel=>document.querySelectorAll(sel).forEach(g=>{
    g.classList.remove('rv','pre');
    [...g.children].forEach((c,i)=>{if(c.getBoundingClientRect().top<innerHeight*0.9) return; c.classList.add('st'); c.style.setProperty('--i',Math.min(i%9,8)); io2.observe(c);});
  }));
  /* count the big numbers up */
  const nums=[...document.querySelectorAll('.stats b, .route b')].filter(b=>/^~?\d+(\.\d+)?$/.test(b.firstChild&&b.firstChild.nodeType===3?b.firstChild.textContent.trim():''));
  const io3=new IntersectionObserver(es=>es.forEach(e=>{if(!e.isIntersecting) return; io3.unobserve(e.target);
    const node=e.target.firstChild, raw=node.textContent.trim(), pre=raw.startsWith('~')?'~':'', end=parseFloat(raw.replace('~','')), dec=(raw.split('.')[1]||'').length, t0=performance.now(), dur=1400;
    const step=now=>{const k=Math.min(1,(now-t0)/dur), v=end*(1-Math.pow(1-k,3)); node.textContent=pre+v.toFixed(dec); if(k<1) requestAnimationFrame(step); else node.textContent=raw;};
    node.textContent=pre+(0).toFixed(dec); requestAnimationFrame(step);}),{threshold:.4});
  nums.forEach(b=>io3.observe(b));
  /* gentle parallax on wide photo bands */
  const bands=[...document.querySelectorAll('.bleed, .split-band figure, .other figure, .story-photo, .dates')].filter(el=>el.querySelector('img'));
  bands.forEach(b=>b.classList.add('plx'));
  let ticking=false, vis=new Set();
  const io4=new IntersectionObserver(es=>es.forEach(e=>e.isIntersecting?vis.add(e.target):vis.delete(e.target)));
  bands.forEach(b=>io4.observe(b));
  const upd=()=>{ticking=false; vis.forEach(b=>{const r=b.getBoundingClientRect(); const p=(r.top+r.height/2-innerHeight/2)/(innerHeight+r.height); b.style.setProperty('--py',(p*-60).toFixed(1)+'px');});};
  addEventListener('scroll',()=>{if(!ticking){ticking=true;requestAnimationFrame(upd);}},{passive:true}); upd();
}

/* photo viewer across every photo grid on the page */
const lb=document.getElementById('lb');
if(lb){
  const figs=[...document.querySelectorAll('.gallery figure')], lbImg=document.getElementById('lbImg'), lbCap=document.getElementById('lbCap');
  let cur=null,last=null;
  const behind=()=>document.querySelectorAll('main,nav.nav,footer.site,#bookbar');
  function show(f){cur=f; const im=f.querySelector('img'); lbImg.src=im.dataset.full||im.currentSrc||im.src; lbImg.alt=im.alt; lbCap.textContent=im.alt;
    lb.hidden=false; document.body.style.overflow='hidden'; behind().forEach(e=>e.inert=true); if(!lb.contains(document.activeElement)) lb.querySelector('.x').focus();}
  function step(d){show(figs[(figs.indexOf(cur)+d+figs.length)%figs.length]);}
  function close(){lb.hidden=true; lbImg.removeAttribute('src'); document.body.style.overflow=''; behind().forEach(e=>e.inert=false); if(last){last.focus();last=null;}}
  figs.forEach(f=>f.addEventListener('click',()=>{last=f.querySelector('.open')||f;show(f);}));
  lb.querySelector('.x').onclick=close; lb.querySelector('.pv').onclick=()=>step(-1); lb.querySelector('.nx').onclick=()=>step(1);
  lb.addEventListener('click',e=>{if(e.target===lb||e.target.tagName==='FIGURE') close();});
  addEventListener('keydown',e=>{if(lb.hidden) return; if(e.key==='Escape') close(); if(e.key==='ArrowRight') step(1); if(e.key==='ArrowLeft') step(-1);
    if(e.key==='Tab'){const b=[...lb.querySelectorAll('button')]; const i=b.indexOf(document.activeElement); e.preventDefault(); b[(i+(e.shiftKey?-1:1)+b.length)%b.length].focus();}});
  let sx=null; lb.addEventListener('touchstart',e=>{sx=e.touches[0].clientX},{passive:true});
  lb.addEventListener('touchend',e=>{if(sx===null) return; const dx=e.changedTouches[0].clientX-sx; if(Math.abs(dx)>50) step(dx<0?1:-1); sx=null;});
}

/* photo strip: buttons and arrow keys */
const strip=document.getElementById('strip');
if(strip){const go=d=>{const w=strip.querySelector('figure').getBoundingClientRect().width+20; strip.scrollBy({left:d*w,behavior:reduce?'auto':'smooth'});};
  document.querySelectorAll('.strip-nav button').forEach(b=>b.addEventListener('click',()=>go(+b.dataset.dir)));
  strip.addEventListener('keydown',e=>{if(e.key==='ArrowRight'){e.preventDefault();go(1);} if(e.key==='ArrowLeft'){e.preventDefault();go(-1);}});}

/* copy buttons */
document.querySelectorAll('.copy').forEach(b=>b.addEventListener('click',()=>{const el=document.getElementById(b.dataset.copy), t=el.textContent;
  const done=()=>{b.textContent='Copied';setTimeout(()=>b.textContent='Copy',1600)};
  const pick=()=>{const r=document.createRange();r.selectNodeContents(el);const s=getSelection();s.removeAllRanges();s.addRange(r);b.textContent='Selected'};
  if(navigator.clipboard) navigator.clipboard.writeText(t).then(done).catch(pick); else pick();}));

/* inquiry form: opens the guest's email app with the details filled in */
const inq=document.getElementById('inq');
if(inq){const email=(document.getElementById('email')||{}).textContent||'';
  inq.addEventListener('submit',e=>{e.preventDefault(); const n=document.getElementById('formNote');
  const el=id=>document.getElementById(id), v=id=>el(id).value.trim();
  const fail=(msg,id)=>{n.textContent=msg; n.classList.remove('ok'); n.classList.add('err'); el(id).setAttribute('aria-invalid','true'); el(id).focus();};
  ['f-name','f-email','f-out','f-guests'].forEach(id=>el(id).removeAttribute('aria-invalid'));
  if(!v('f-name')) return fail('Please add your name so we can reply.','f-name');
  if(!/^\S+@\S+\.\S+$/.test(v('f-email'))) return fail('Please add a valid email so we can reply.','f-email');
  if(v('f-in')&&v('f-out')&&v('f-out')<=v('f-in')) return fail('Your departure date needs to be after your arrival date.','f-out');
  if(v('f-guests')&&(+v('f-guests')<1||+v('f-guests')>30)) return fail('The two homes together sleep up to 30 guests.','f-guests');
  const body=`Name: ${v('f-name')}\nEmail: ${v('f-email')}\nHouse: ${v('f-house')}\nGuests: ${v('f-guests')}\nArrive: ${v('f-in')}\nDepart: ${v('f-out')}\n\n${v('f-msg')}`;
  track(v('f-house')==='Both homes'?'book_both_inquiry':'inquiry_submit',{placement:'contact_form',house:v('f-house')});
  location.href='mailto:'+email+'?subject='+encodeURIComponent('Stay inquiry: '+v('f-house'))+'&body='+encodeURIComponent(body);
  n.textContent='Your email app should open with your details filled in. If it does not, call or email us using the details on this page.'; n.classList.remove('err'); n.classList.add('ok');});}
})();
