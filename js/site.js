(function(){
const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
const ROOT=document.documentElement.dataset.root||'';
const menu=document.getElementById('menu'), links=document.getElementById('navLinks');
if(menu&&links){const set=o=>{links.classList.toggle('open',o);menu.setAttribute('aria-expanded',o);menu.setAttribute('aria-label',o?'Close menu':'Menu');menu.textContent=o?'\u00d7':'\u2630'};
  menu.addEventListener('click',()=>{const o=!links.classList.contains('open');set(o);if(o)links.querySelector('a').focus()});
  addEventListener('keydown',e=>{if(e.key==='Escape'&&links.classList.contains('open')){set(false);menu.focus()}});
  document.addEventListener('click',e=>{if(links.classList.contains('open')&&!e.target.closest('#nav'))set(false)});}
const lerp=(a,b,t)=>a+(b-a)*t, clamp=(v,a,b)=>Math.max(a,Math.min(b,v));
function mixHex(a,b,t){const pa=parseInt(a.slice(1),16),pb=parseInt(b.slice(1),16);const r=Math.round(lerp(pa>>16,pb>>16,t)),g=Math.round(lerp(pa>>8&255,pb>>8&255,t)),bl=Math.round(lerp(pa&255,pb&255,t));return '#'+((1<<24)|(r<<16)|(g<<8)|bl).toString(16).slice(1)}

/* ---------- scroll: dawn → dusk accent, nav, booking bar, parallax ---------- */
const nav=document.getElementById('nav'), bar=document.getElementById('bookbar'), root=document.documentElement;
const plx=[...document.querySelectorAll('.plx')];
let heroScroll=0;
let lastAc='', barBlock=false; const TONE=root.dataset.tone;
function onScroll(){
  const y=scrollY, h=document.body.scrollHeight-innerHeight;
  const t=clamp(y/Math.max(1,h),0,1);
  if(!TONE){const ac=mixHex('#f2bd77','#ee8262', clamp((t-.15)/.7,0,1)); if(ac!==lastAc){lastAc=ac; root.style.setProperty('--accent',ac);}}
  nav.classList.toggle('solid', y>40);
  if(bar) bar.classList.toggle('show', !barBlock && y>innerHeight*.8 && y < h-200);
  heroScroll=clamp(y/innerHeight,0,1);
  if(!reduce) for(const im of plx){const r=im.parentElement.getBoundingClientRect(); if(r.bottom<0||r.top>innerHeight) continue; const p=(r.top+r.height/2-innerHeight/2)/innerHeight; im.style.setProperty('--py', (-p*40-20).toFixed(1)+'px');}
}
let ticking=false; addEventListener('scroll',()=>{if(ticking) return; ticking=true; requestAnimationFrame(()=>{ticking=false; onScroll();});},{passive:true}); onScroll();
if(bar&&'IntersectionObserver' in window){const seen=new Set(); const o=new IntersectionObserver(es=>{es.forEach(e=>e.isIntersecting?seen.add(e.target):seen.delete(e.target)); barBlock=seen.size>0; onScroll();});
  document.querySelectorAll('.cta,#inq,footer.site,.house-foot,.hero-ctas').forEach(el=>o.observe(el));}

/* reveal (content is visible at rest; only rises when seen) */
if(!reduce && 'IntersectionObserver' in window){
  const els=[...document.querySelectorAll('.rv')];
  const io=new IntersectionObserver(es=>es.forEach(e=>{if(e.isIntersecting){e.target.classList.remove('pre');io.unobserve(e.target)}}),{rootMargin:'0px 0px -8% 0px'});
  els.forEach(el=>{const r=el.getBoundingClientRect(); if(r.top>innerHeight){el.classList.add('pre'); io.observe(el);}});
}

/* ---------- hero: WebGL water ---------- */
(function hero(){
  const host=document.getElementById('heroMedia'), img=document.getElementById('heroImg');
  if(!host||!img||reduce) return;
  const cv=document.createElement('canvas'); const gl=cv.getContext('webgl',{premultipliedAlpha:false,antialias:false});
  if(!gl) return;
  const vs=`attribute vec2 p;varying vec2 v;void main(){v=p*.5+.5;gl_Position=vec4(p,0.,1.);}`;
  const fs=`precision highp float;varying vec2 v;uniform sampler2D T;uniform vec2 R,I;uniform float t,s;uniform vec3 W[8];
  vec2 cover(vec2 u){float rs=R.x/R.y,ri=I.x/I.y;vec2 k=rs>ri?vec2(1.,ri/rs):vec2(rs/ri,1.);return (u-.5)*k+.5;}
  void main(){
    vec2 u=v; vec2 q=cover(u);
    q=(q-.5)*(1.-.035-.025*sin(t*.07)-.05*s)+.5+vec2(.01*sin(t*.05),0.);
    float band=smoothstep(.355,.40,q.y)*smoothstep(.51,.465,q.y);
    vec2 off=band*vec2(sin(q.y*260.+t*1.7)*.0016+sin(q.x*34.+t*.8)*.0009, sin(q.x*60.+t*1.1)*.0012);
    float asp=R.x/R.y; float glow=0.;
    for(int i=0;i<8;i++){vec3 w=W[i]; float age=t-w.z; if(age<0.||age>4.) continue; vec2 d=(u-w.xy)*vec2(asp,1.); float r=length(d);
      float front=age*.32; float env=exp(-abs(r-front)*14.)*exp(-age*1.1); float wv=sin(r*70.-age*9.)*env;
      off+=normalize(d+1e-5)*wv*.016/asp; glow+=max(wv,0.)*.35;}
    vec3 c=texture2D(T,clamp(q+off,0.,1.)).rgb;
    float sp=pow(max(0.,sin(q.x*120.+t*2.1)*sin(q.y*420.-t*1.4)),14.)*band;
    c+=vec3(1.,.82,.55)*(sp*.35+glow*.25);
    float vig=smoothstep(1.25,.35,length((v-.5)*vec2(1.2,1.)));
    c*=mix(.72,1.,vig); c=mix(c,c*vec3(1.04,.97,.9),.25); c*=1.-.35*s;
    gl_FragColor=vec4(c,1.);
  }`;
  function sh(type,src){const o=gl.createShader(type);gl.shaderSource(o,src);gl.compileShader(o);if(!gl.getShaderParameter(o,gl.COMPILE_STATUS)){throw new Error(gl.getShaderInfoLog(o))}return o}
  let pr; try{pr=gl.createProgram();gl.attachShader(pr,sh(gl.VERTEX_SHADER,vs));gl.attachShader(pr,sh(gl.FRAGMENT_SHADER,fs));gl.linkProgram(pr);}catch(e){return}
  gl.useProgram(pr);
  const b=gl.createBuffer();gl.bindBuffer(gl.ARRAY_BUFFER,b);gl.bufferData(gl.ARRAY_BUFFER,new Float32Array([-1,-1,1,-1,-1,1,1,1]),gl.STATIC_DRAW);
  const loc=gl.getAttribLocation(pr,'p');gl.enableVertexAttribArray(loc);gl.vertexAttribPointer(loc,2,gl.FLOAT,false,0,0);
  const U=n=>gl.getUniformLocation(pr,n), uR=U('R'),uI=U('I'),ut=U('t'),us=U('s'),uW=U('W');
  const waves=new Float32Array(24).fill(-99); let wi=0;
  function start(){
    const tex=gl.createTexture();gl.bindTexture(gl.TEXTURE_2D,tex);gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL,true);
    try{gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA,gl.RGBA,gl.UNSIGNED_BYTE,img);}catch(e){return}
    gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,gl.LINEAR);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MAG_FILTER,gl.LINEAR);
    gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_S,gl.CLAMP_TO_EDGE);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_T,gl.CLAMP_TO_EDGE);
    gl.uniform2f(uI,img.naturalWidth,img.naturalHeight);
    host.appendChild(cv); img.style.visibility='hidden';
    const t0=performance.now(); let vis=true, last=0;
    new IntersectionObserver(e=>{vis=e[0].isIntersecting}).observe(cv);
    function size(){const d=Math.min(devicePixelRatio||1,1.75);const w=Math.round(cv.clientWidth*d),h=Math.round(cv.clientHeight*d);if(cv.width!==w||cv.height!==h){cv.width=w;cv.height=h;gl.viewport(0,0,w,h);gl.uniform2f(uR,w,h);}}
    function addWave(x,y){const now=(performance.now()-t0)/1000; if(now-last<.08) return; last=now; waves[wi*3]=x;waves[wi*3+1]=y;waves[wi*3+2]=now;wi=(wi+1)%8;}
    function pt(e){const r=cv.getBoundingClientRect();addWave((e.clientX-r.left)/r.width,1-(e.clientY-r.top)/r.height);const th=document.getElementById('touchHint'); if(th) th.style.opacity=.4}
    host.parentElement.addEventListener('pointermove',e=>{if(e.pointerType==='mouse')pt(e)},{passive:true});
    host.parentElement.addEventListener('pointerdown',pt,{passive:true});
    let auto=0;
    function frame(){
      requestAnimationFrame(frame); if(!vis) return; size();
      const now=(performance.now()-t0)/1000;
      if(!reduce && now-auto>3.2){auto=now; addWave(.3+Math.random()*.5,.25+Math.random()*.15);}
      gl.uniform1f(ut,reduce?0:now); gl.uniform1f(us,heroScroll); gl.uniform3fv(uW,waves);
      gl.drawArrays(gl.TRIANGLE_STRIP,0,4);
    }
    frame();
  }
  if(img.complete && img.naturalWidth) start(); else img.addEventListener('load',start,{once:true});
})();

/* ---------- 3D lake ---------- */
function initLake(){
  const stage=document.getElementById('lakeStage'), fb=document.getElementById('lakeFallback');
  if(!stage||!window.THREE) return;
  let renderer; try{renderer=new THREE.WebGLRenderer({antialias:true,alpha:false});}catch(e){return}
  renderer.setPixelRatio(Math.min(devicePixelRatio||1,1.75)); renderer.outputEncoding=THREE.sRGBEncoding;
  stage.prepend(renderer.domElement); stage.classList.remove('nofx'); fb.hidden=true;
  const scene=new THREE.Scene(); const cam=new THREE.PerspectiveCamera(38,1,.1,400);
  scene.fog=new THREE.Fog(0x9ab,95,230);
  const hemi=new THREE.HemisphereLight(0xffffff,0x334433,.6); scene.add(hemi);
  const sun=new THREE.DirectionalLight(0xffffff,1.2); scene.add(sun);
  const amb=new THREE.AmbientLight(0xffffff,.15); scene.add(amb);

  // lake outline: irregular blob
  const R=th=>13+2.4*Math.sin(3*th+1.1)+1.5*Math.sin(5*th+2.3)+.9*Math.sin(7*th+.4);
  const lakeD=(x,z)=>{const th=Math.atan2(z,x);return Math.hypot(x,z)-R(th)};
  const n2=(x,z)=>Math.sin(x*.21+z*.13)*Math.cos(z*.17-x*.07)+.5*Math.sin(x*.5+1.3)*Math.sin(z*.43);

  // terrain
  const tg=new THREE.PlaneGeometry(120,120,140,140); tg.rotateX(-Math.PI/2);
  const pos=tg.attributes.position, cols=[]; const cA=new THREE.Color('#4f6b34'), cB=new THREE.Color('#2b4a2a'), cS=new THREE.Color('#8a7f62'), tmp=new THREE.Color();
  for(let i=0;i<pos.count;i++){const x=pos.getX(i),z=pos.getZ(i),d=lakeD(x,z);let y;
    if(d<0) y=-1.6+Math.min(0,d)*.04; else y=Math.min(d*.22,4.5)+n2(x,z)*.9*Math.min(1,d/6)+Math.max(0,d-18)*.12;
    pos.setY(i,y);
    tmp.copy(d<1.6?cS:cA).lerp(cB,clamp((d-4)/22,0,1)); cols.push(tmp.r,tmp.g,tmp.b);}
  tg.setAttribute('color',new THREE.Float32BufferAttribute(cols,3)); tg.computeVertexNormals();
  scene.add(new THREE.Mesh(tg,new THREE.MeshLambertMaterial({vertexColors:true})));

  // water
  const wg=new THREE.PlaneGeometry(44,44,36,36); wg.rotateX(-Math.PI/2);
  const wmat=new THREE.MeshPhongMaterial({color:0x2a5560,specular:0xffffff,shininess:80,transparent:true,opacity:.93});
  const water=new THREE.Mesh(wg,wmat); water.position.y=-.15; scene.add(water);
  const wpos=wg.attributes.position, wbase=Float32Array.from(wpos.array);

  // trees (instanced)
  const treeG=new THREE.ConeGeometry(.9,3.2,6); treeG.translate(0,1.6,0);
  const trees=new THREE.InstancedMesh(treeG,new THREE.MeshLambertMaterial({color:0x2f5a2c}),420);
  const m=new THREE.Matrix4(), q=new THREE.Quaternion(), s=new THREE.Vector3(), p=new THREE.Vector3(); let k=0, seed=7;
  const rnd=()=>{seed=(seed*16807)%2147483647;return seed/2147483647};
  const houseAng={sunrise:2.55,sunset:-0.55};
  while(k<420){const th=rnd()*Math.PI*2, rr=R(th)+2.4+Math.pow(rnd(),1.4)*20, x=Math.cos(th)*rr, z=Math.sin(th)*rr;
    let near=false; for(const a of Object.values(houseAng)){const hx=Math.cos(a)*(R(a)+4),hz=Math.sin(a)*(R(a)+4); if(Math.hypot(x-hx,z-hz)<6.5) near=true;} if(near) continue;
    const d=lakeD(x,z); const y=Math.min(d*.22,4.5)+n2(x,z)*.9*Math.min(1,d/6)+Math.max(0,d-18)*.12;
    const sc=.55+rnd()*.6; p.set(x,y-.2,z); s.set(sc,sc*(.8+rnd()*.7),sc); m.compose(p,q,s); trees.setMatrixAt(k++,m);}
  scene.add(trees);

  // houses
  const winMats=[];
  function house(name,ang,w,dpt,floors,col){
    const g=new THREE.Group(); const r=R(ang)+4.2; g.position.set(Math.cos(ang)*r, 0, Math.sin(ang)*r);
    const ground=Math.min((r-R(ang))*.22,4.5); g.position.y=ground-.05; g.lookAt(0,g.position.y,0);
    const body=new THREE.Mesh(new THREE.BoxGeometry(w,1.5*floors,dpt),new THREE.MeshLambertMaterial({color:col})); body.position.y=.75*floors; g.add(body);
    const roof=new THREE.Mesh(new THREE.ConeGeometry(Math.hypot(w,dpt)/2*1.05,1.7,4),new THREE.MeshLambertMaterial({color:0x3a3330})); roof.rotation.y=Math.PI/4; roof.scale.set(1,1,dpt/w); roof.position.y=1.5*floors+.85; g.add(roof);
    const wm=new THREE.MeshBasicMaterial({color:0xffc977}); winMats.push(wm);
    for(let f=0;f<floors;f++) for(let i=0;i<4;i++){const wn=new THREE.Mesh(new THREE.PlaneGeometry(.55,.6),wm); wn.position.set(-w/2+.8+i*(w-1.6)/3, .75+f*1.5, dpt/2+.01); g.add(wn);}
    const deck=new THREE.Mesh(new THREE.BoxGeometry(w*1.1,.15,1.6),new THREE.MeshLambertMaterial({color:0x6b5440})); deck.position.set(0,.9,dpt/2+.8); g.add(deck);
    scene.add(g); return g;
  }
  const hSunrise=house('sunrise',houseAng.sunrise,5.2,3.4,2,0x8a6f5a);
  const hSunset=house('sunset',houseAng.sunset,6,3.6,2,0x5a4d45);
  // pool + dock at Sunrise
  const pool=new THREE.Mesh(new THREE.BoxGeometry(3.2,.12,1.7),new THREE.MeshPhongMaterial({color:0x37c0e0,emissive:0x0b4b5a,shininess:100}));
  pool.position.set(0,.05,4.3); hSunrise.add(pool);
  const dockA=houseAng.sunrise+.18, dock=new THREE.Mesh(new THREE.BoxGeometry(.9,.12,4.5),new THREE.MeshLambertMaterial({color:0x7a6046}));
  dock.position.set(Math.cos(dockA)*(R(dockA)-1.2),.05,Math.sin(dockA)*(R(dockA)-1.2)); dock.lookAt(0,.05,0); scene.add(dock);

  // sun disc
  const sunDisc=new THREE.Mesh(new THREE.SphereGeometry(2.6,24,16),new THREE.MeshBasicMaterial({color:0xffe2a8,fog:false})); scene.add(sunDisc);

  // pins
  const pins={};
  const info={sunrise:{c:'var(--dawn)',title:'Sunrise',text:'Heated pool, hot tub, dock and gym. 5 bedrooms, sleeps 14.'},sunset:{c:'var(--dusk)',title:'Sunset',text:'Covered balcony, hot tub, fireplace, pet friendly. 6 bedrooms, sleeps 16.'}};
  const card=document.getElementById('lakeCard');
  function select(key){for(const k in pins) pins[k].el.classList.toggle('on',k===key); const i=info[key]; card.innerHTML=`<h3 style="color:${i.c}">${i.title}</h3><p>${i.text}</p><a href="${ROOT}${key}/" style="color:${i.c}">View ${i.title}</a>`;}
  for(const [key,g] of [['sunrise',hSunrise],['sunset',hSunset]]){
    const el=document.createElement('div'); el.className='pin'; el.style.setProperty('--c',info[key].c);
    el.innerHTML=`<button type="button" aria-label="Show ${info[key].title}"><span class="lab">${info[key].title}</span><span class="stem"></span></button>`;
    el.querySelector('button').addEventListener('click',()=>{select(key); target=Math.atan2(g.position.z,g.position.x)+.0001; autoSpin=false;});
    stage.appendChild(el); pins[key]={el,g};
  }
  select('sunrise');

  // time of day
  const tod=document.getElementById('tod'), out=document.getElementById('todOut'), lab=stage.querySelector('.lake-ui label');
  const keys=[ // t, sky, fog, sunColor, intensity, hemiSky, water
    [0, '#f2b98a','#e7b99a','#ffb070',.9,'#f5c9a0','#4a5f6a'],
    [.3,'#a9cfe6','#b8d3df','#fff3dc',1.25,'#cfe6f5','#2f6672'],
    [.7,'#9fc3d9','#b4ccd6','#ffe9c4',1.15,'#d0e2ee','#2c5f6c'],
    [1, '#e98f6c','#a98aa6','#ff8a5c',.85,'#e8a58e','#484a68']];
  function sample(t,idx){let a=keys[0],b=keys[keys.length-1];for(let i=0;i<keys.length-1;i++){if(t>=keys[i][0]&&t<=keys[i+1][0]){a=keys[i];b=keys[i+1];break}}const f=(t-a[0])/((b[0]-a[0])||1);return typeof a[idx]==='number'?lerp(a[idx],b[idx],f):mixHex(a[idx],b[idx],f)}
  function setTod(t){
    const sky=sample(t,1); scene.background=new THREE.Color(sky); scene.fog.color.set(sample(t,2));
    sun.color.set(sample(t,3)); sun.intensity=sample(t,4); hemi.color.set(sample(t,5)); wmat.color.set(sample(t,6));
    const ang=lerp(.08,Math.PI-.08,t); const el=Math.sin(ang);
    sun.position.set(Math.cos(ang)*-60, 6+el*50, -30+el*-10); sunDisc.position.copy(sun.position).multiplyScalar(1.6); sunDisc.material.color.set(sample(t,3));
    const night=1-Math.min(1,el*2.2); winMats.forEach(w=>w.color.setRGB(.25+.75*night,.2+.6*night,.12+.35*night));
    const mins=Math.round(lerp(6.6*60,20.2*60,t)); let h=Math.floor(mins/60),mm=mins%60; const ap=h>=12?'PM':'AM'; h=h%12||12;
    out.textContent=`${h}:${String(mm).padStart(2,'0')} ${ap}`; tod.setAttribute('aria-valuetext',out.textContent); lab.textContent=t<.12?'Dawn':t<.4?'Morning':t>.88?'Dusk':t>.6?'Evening':'Midday';
    if(t<.3) select('sunrise'); else if(t>.7) select('sunset');
  }
  tod.addEventListener('input',()=>setTod(tod.value/1000)); setTod(tod.value/1000);

  // camera orbit
  let yaw=2.2, target=yaw, pitch=.82, dist=74, autoSpin=!reduce, drag=null;
  const cv=renderer.domElement;
  cv.addEventListener('pointerdown',e=>{drag={x:e.clientX,y:e.clientY,yaw:target,pitch,horiz:null}; autoSpin=false;});
  addEventListener('pointermove',e=>{if(!drag) return; const dx=e.clientX-drag.x, dy=e.clientY-drag.y;
    if(drag.horiz===null && Math.hypot(dx,dy)>6) drag.horiz=Math.abs(dx)>Math.abs(dy) || e.pointerType==='mouse';
    if(drag.horiz){target=drag.yaw-dx*.006; if(e.pointerType==='mouse') pitch=clamp(drag.pitch+dy*.003,.3,1.1);}},{passive:true});
  addEventListener('pointerup',()=>{drag=null});
  addEventListener('pointercancel',()=>{drag=null});

  let vis=false; new IntersectionObserver(e=>{vis=e[0].isIntersecting},{rootMargin:'100px'}).observe(stage);
  const v3=new THREE.Vector3(); let t0=performance.now();
  function size(){const w=stage.clientWidth,h=stage.clientHeight; if(cv.width!==Math.round(w*renderer.getPixelRatio())||cv.height!==Math.round(h*renderer.getPixelRatio())){renderer.setSize(w,h,false); cam.aspect=w/h; cam.fov=w<600?54:36; cam.updateProjectionMatrix();}}
  function frame(){
    requestAnimationFrame(frame); if(!vis) return; size();
    const time=(performance.now()-t0)/1000;
    if(autoSpin) target+=.0016; yaw+=(target-yaw)*.06;
    cam.position.set(Math.cos(yaw)*dist*Math.cos(pitch), Math.sin(pitch)*dist, Math.sin(yaw)*dist*Math.cos(pitch)); cam.lookAt(0,0,0);
    if(!reduce){for(let i=0;i<wpos.count;i++){const x=wbase[i*3],z=wbase[i*3+2]; wpos.setY(i,Math.sin(x*.55+time*1.1)*.06+Math.cos(z*.45+time*.8)*.06);} wpos.needsUpdate=true; wg.computeVertexNormals();}
    renderer.render(scene,cam);
    const w=stage.clientWidth,h=stage.clientHeight;
    for(const k in pins){const {el,g}=pins[k]; v3.copy(g.position); v3.y+=5.4; v3.project(cam); const on=v3.z<1; el.style.display=on?'':'none'; el.style.transform=`translate(${((v3.x+1)/2*w).toFixed(1)}px,${((1-v3.y)/2*h).toFixed(1)}px) translate(-50%,-100%)`;}
  }
  frame();
}
(function(){const st=document.getElementById('lakeStage'); if(!st) return;
  const load=()=>{const s=document.createElement('script'); s.src=ROOT+'js/three.min.js'; s.onload=initLake; document.head.appendChild(s);};
  if('IntersectionObserver' in window) new IntersectionObserver((e,o)=>{if(!e[0].isIntersecting) return; o.disconnect(); load();},{rootMargin:'700px'}).observe(st); else load();
})();

/* ---------- gallery + lightbox (photos are in the HTML; this adds filters and the viewer) ---------- */
(function(){
const grid=document.getElementById('grid'); if(!grid) return;
const figs=[...grid.querySelectorAll('figure')];
document.querySelectorAll('.filters button').forEach(b=>b.addEventListener('click',()=>{
  document.querySelectorAll('.filters button').forEach(x=>x.setAttribute('aria-pressed',x===b)); const f=b.dataset.f;
  figs.forEach(fg=>fg.hidden=!(f==='all'||fg.dataset.tags.split(' ').includes(f)));}));
const lb=document.getElementById('lb'), lbImg=document.getElementById('lbImg'), lbCap=document.getElementById('lbCap'); let cur=null,last=null;
const behind=()=>document.querySelectorAll('main,nav.nav,footer.site,#bookbar');
const vis=()=>figs.filter(f=>!f.hidden);
function show(f){cur=f; const im=f.querySelector('img'); lbImg.src=im.dataset.full||im.currentSrc||im.src; lbImg.alt=im.alt; lbCap.textContent=im.alt; lb.hidden=false; document.body.style.overflow='hidden'; behind().forEach(e=>e.inert=true); if(!lb.contains(document.activeElement)) lb.querySelector('.x').focus();}
function step(d){const v=vis(); show(v[(v.indexOf(cur)+d+v.length)%v.length]);}
function close(){lb.hidden=true; document.body.style.overflow=''; behind().forEach(e=>e.inert=false); if(last){last.focus();last=null}}
grid.addEventListener('click',e=>{const f=e.target.closest('figure'); if(f){last=f;show(f)}});
grid.addEventListener('keydown',e=>{if(e.key==='Enter'||e.key===' '){const f=e.target.closest('figure'); if(f){e.preventDefault(); last=f; show(f)}}});
lb.querySelector('.x').onclick=close; lb.querySelector('.pv').onclick=()=>step(-1); lb.querySelector('.nx').onclick=()=>step(1);
lb.addEventListener('click',e=>{if(e.target===lb) close()});
addEventListener('keydown',e=>{if(lb.hidden) return; if(e.key==='Escape') close(); if(e.key==='ArrowRight') step(1); if(e.key==='ArrowLeft') step(-1);
  if(e.key==='Tab'){const b=[...lb.querySelectorAll('button')]; const i=b.indexOf(document.activeElement); e.preventDefault(); b[(i+(e.shiftKey?-1:1)+b.length)%b.length].focus();}});
let sx=null; lb.addEventListener('touchstart',e=>{sx=e.touches[0].clientX},{passive:true}); lb.addEventListener('touchend',e=>{if(sx===null) return; const dx=e.changedTouches[0].clientX-sx; if(Math.abs(dx)>50) step(dx<0?1:-1); sx=null;});
})();

/* copy buttons */
document.querySelectorAll('.copy').forEach(b=>b.addEventListener('click',()=>{const el=document.getElementById(b.dataset.copy), t=el.textContent;
  const done=()=>{b.textContent='Copied';setTimeout(()=>b.textContent='Copy',1600)};
  const pick=()=>{const r=document.createRange();r.selectNodeContents(el);const s=getSelection();s.removeAllRanges();s.addRange(r);b.textContent='Selected'};
  if(navigator.clipboard) navigator.clipboard.writeText(t).then(done).catch(pick); else pick();
}));

/* inquiry form: opens the guest's email app with the details filled in */
const inq=document.getElementById('inq');
if(inq) inq.addEventListener('submit',e=>{e.preventDefault(); const n=document.getElementById('formNote');
  const el=id=>document.getElementById(id), v=id=>el(id).value.trim();
  const fail=(msg,id)=>{n.textContent=msg; n.classList.remove('ok'); n.classList.add('err'); el(id).setAttribute('aria-invalid','true'); el(id).focus();};
  ['f-name','f-email','f-out','f-guests'].forEach(id=>el(id).removeAttribute('aria-invalid'));
  if(!v('f-name')) return fail('Please add your name so we can reply.','f-name');
  if(!/^\S+@\S+\.\S+$/.test(v('f-email'))) return fail('Please add a valid email so we can reply.','f-email');
  if(v('f-in')&&v('f-out')&&v('f-out')<=v('f-in')) return fail('Your departure date needs to be after your arrival date.','f-out');
  if(v('f-guests')&&(+v('f-guests')<1||+v('f-guests')>30)) return fail('The two homes together sleep up to 30 guests.','f-guests');
  const body=`Name: ${v('f-name')}\nEmail: ${v('f-email')}\nHouse: ${v('f-house')}\nGuests: ${v('f-guests')}\nArrive: ${v('f-in')}\nDepart: ${v('f-out')}\n\n${v('f-msg')}`;
  location.href='mailto:schermatt@gmail.com?subject='+encodeURIComponent('Stay inquiry: '+v('f-house'))+'&body='+encodeURIComponent(body);
  n.textContent='Your email app should open with your details filled in. If it does not, call or email us using the details on this page.'; n.classList.remove('err'); n.classList.add('ok');});
})();
