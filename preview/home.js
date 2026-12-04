/* Preview home page. The lake scene below is copied unchanged from js/site.js. */
(function(){
const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
const ROOT=document.documentElement.dataset.root||'';
const lerp=(a,b,t)=>a+(b-a)*t, clamp=(v,a,b)=>Math.max(a,Math.min(b,v));
function mixHex(a,b,t){const pa=parseInt(a.slice(1),16),pb=parseInt(b.slice(1),16);const r=Math.round(lerp(pa>>16,pb>>16,t)),g=Math.round(lerp(pa>>8&255,pb>>8&255,t)),bl=Math.round(lerp(pa&255,pb&255,t));return '#'+((1<<24)|(r<<16)|(g<<8)|bl).toString(16).slice(1)}

/* nav: solid once the hero has passed; menu toggle */
const nav=document.getElementById('nav'), hero=document.getElementById('top');
if(nav&&hero&&'IntersectionObserver' in window) new IntersectionObserver(e=>nav.classList.toggle('solid',!e[0].isIntersecting),{rootMargin:'-72px 0px 0px 0px'}).observe(hero);
const menu=document.getElementById('menu'), links=document.getElementById('navLinks');
if(menu&&links){const set=o=>{nav.classList.toggle('open',o);menu.setAttribute('aria-expanded',o);menu.querySelector('span').textContent=o?'Close':'Menu'};
  menu.addEventListener('click',()=>{const o=!nav.classList.contains('open');set(o);if(o)links.querySelector('a').focus()});
  addEventListener('keydown',e=>{if(e.key==='Escape'&&nav.classList.contains('open')){set(false);menu.focus()}});
  links.addEventListener('click',e=>{if(e.target.closest('a'))set(false)});}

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
})();
