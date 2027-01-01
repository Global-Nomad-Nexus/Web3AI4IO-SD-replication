// Seven days of hourly issuance. Only the heights encode the measure.
// In the depth direction the same series is tapered to show a ridge in 3D.
const intro=(()=>{
 const c=$('ocean'),g=c.getContext('2d'),reduced=matchMedia('(prefers-reduced-motion: reduce)');
 let play=!reduced.matches,frame=0,last=0,clock=0,progress=55,offset=0,elevation=0,selected=-1,camera=true,hitHour=null,lens=0,holding=null,active=true,prev=-1;
 const series=[D.map(d=>d.volume),D.map(d=>d.links)],peaks=series.map(z=>z.map(row=>Math.max(...row)));
 const btns=cn.map((chain,i)=>{
  let b=document.createElement('button');b.style.setProperty('--c',clr[i]);b.innerHTML='<i></i><b>'+chain+'</b><output></output>';b.dataset.band=i;
  b.onclick=()=>{selected=selected===i?-1:i;drawHome()};b.setAttribute('aria-pressed','false');
  $('bands').appendChild(b);return b;
 });
 const pin=h=>Math.max(0,Math.min(167,Math.round(h)));
 function move(h){progress=pin(h);play=false;sync();drawHome()}
 function sync(){
  let b=$('runOcean'),text=play?T('Pause replay','暂停回放'):T('Play week','播放本周');
  b.setAttribute('aria-label',text);b.title=text;
  b.innerHTML='<svg viewBox="0 0 24 24">'+(play?'<path d="M6 4h4v16H6zM14 4h4v16h-4z"/>':'<path d="M6 3l15 9-15 9z"/>')+'</svg>';prev=-1;
 }
 function label(){
  let h=pin(progress),day=8+Math.floor(h/24);
  if(prev===h)return;prev=h;
  let stamp=String(h%24).padStart(2,'0')+':00';
  $('hourLabel').innerHTML=T(day+' Oct ', '10月'+day+'日 ')+'<b>'+stamp+'</b> UTC';
  $('hr').value=h;$('hr').setAttribute('aria-valuetext',$('hourLabel').textContent);$('hr').style.setProperty('--time',100*h/167+'%');
  btns.forEach((b,i)=>b.lastElementChild.textContent=nums(series[lens][i][h]));
  [...$('dates').children].forEach((b,j)=>b.setAttribute('aria-current',day===j+8));
 }
 let fixed=document.createElement('canvas'),back=fixed.getContext('2d'),W=0,Ht=0,dpr=1,oldLayer='';
 let rnd=793;function noise(){rnd=(1664525*rnd+1013904223)>>>0;return rnd/4294967296}
 const motes=Array.from({length:286},()=>[noise(),noise(),noise(),noise()]);
 function drawHome(){
  if(!active || $('cover').hidden)return;
  let w=c.clientWidth,h=c.clientHeight,ratio=Math.min(window.devicePixelRatio||1,2,2400/w);
  if(!w||!h)return;
  if(w!==W||h!==Ht||ratio!==dpr){
   W=w;Ht=h;dpr=ratio;fixed.width=c.width=Math.round(w*ratio);fixed.height=c.height=Math.round(h*ratio);
   g.setTransform(ratio,0,0,ratio,0,0);back.setTransform(ratio,0,0,ratio,0,0);oldLayer='';
  }
  label();
  const small=w<600;
  const base=small?.226:w<800?.228:.207,reach=small?.69:w<800?.69:.714;
  // Orbit around the data, without changing the heights or the selected hour.
  const turn=clock/21000*Math.PI*2;
  const yaw=.105+offset+(camera?.082*Math.sin(turn):0),pitch=.68+elevation+(camera?.026*Math.sin(turn*2):0);
  const amp=h*.204*Math.cos(pitch)/.765,tilt=Math.sin(pitch);
  // An oblique projection of time, normalised height and chain depth.
  function P(t,y,z){
   const dx=(t-.5)*reach, dz=(z-1)*.185;
   const x=base+.5*reach+dx*Math.cos(yaw)+dz*Math.sin(yaw);
   const yy=.561+(z-1)*.271*tilt/.644-(t-.5)*Math.sin(yaw)*.55*tilt/.644;
   return [x*w,yy*h-y*amp];
  }
  const get=(i,t)=>series[lens][i][t]/peaks[lens][i];
  const curve=(i,t)=>{let u=Math.min(166.99999,Math.max(0,t)),j=Math.floor(u);return get(i,j)+(get(i,j+1)-get(i,j))*(u-j)};
  const taper=x=>Math.pow(Math.max(0,Math.cos(x*Math.PI/2)),1.42);
  const line=(ctx,pts,col,lw)=>{ctx.beginPath();for(let j=0;j<pts.length;j++)ctx[j?'lineTo':'moveTo'](pts[j][0],pts[j][1]);ctx.strokeStyle=col;ctx.lineWidth=lw;ctx.stroke()};
  const dot=(ctx,x,y,r,col)=>{ctx.beginPath();ctx.arc(x,y,r,0,Math.PI*2);ctx.fillStyle=col;ctx.fill()};
  const glow=(ctx,x,y,r,col,s)=>{
   const bg=ctx.createRadialGradient(x,y,0,x,y,r);bg.addColorStop(0,col+s);bg.addColorStop(1,col+'00');ctx.fillStyle=bg;ctx.fillRect(x-r,y-r,2*r,2*r);
  };
  hitHour=(x,y)=>{
    let distance=Infinity,best=0;
    for(let i=0;i<3;i++){
     if(selected>=0&&selected!==i)continue;
     const t=pin(((x/w-base-.5*reach-(i-1)*.185*Math.sin(yaw))/(reach*Math.cos(yaw))+.5)*167);
     let gap=Math.abs(y-P(t/167,get(i,t)*.55,i)[1]);
     if(gap<distance){distance=gap;best=t}
    }
    return best;
  };
  const key=[w,h,yaw,pitch,lens,selected].join(',');
  if(key!==oldLayer){
   oldLayer=key;const ctx=back;ctx.clearRect(0,0,w,h);
   for(let j=0;j<=7;j++){
    let t=(j*24)/167;line(ctx,[P(t,0,-.35),P(t,0,2.4)],'#97d6de21',.8);
   }
   for(let i=0;i<3;i++){
    let color=clr[i],dim=selected>=0&&i!==selected;
    ctx.globalAlpha=dim?.18:1;
    let a=P(0,.24,i);
    const b=btns[i];b.style.left=Math.max(0,a[0]-b.offsetWidth-w*.024)+'px';b.style.top=a[1]+'px';
    b.setAttribute('aria-pressed',i===selected);
    line(ctx,[[a[0]-.031*w,a[1]],[a[0]-.009*w,a[1]],P(0,0,i)],color+'89',1);
    line(ctx,[P(-.015,0,i),P(1.05,0,i)],color+'77',.9);
    let mid=P(.55,.25,i);
    ctx.save();ctx.translate(...mid);ctx.scale(1,.26*h/w*1.9);glow(ctx,0,0,w*.54,color,'25');ctx.restore();
    for(let k=0;k<=14;k++)line(ctx,[P(k/14,0,i-.34),P(k/14,0,i+.34)],color+'44',.7);
    // Each strip repeats the profile at constant depth, tapering to the base.
    const num=small?10:15;
    for(let j=-num;j<=num;j++){
     const d=j/num,l=taper(d),row=series[lens][i].map((x,k)=>P(k/167,l*x/peaks[lens][i],i+d*.34));
     if(j===0){
      ctx.beginPath();ctx.moveTo(...P(0,0,i));for(let pt of row)ctx.lineTo(...pt);ctx.lineTo(...P(1,0,i));ctx.closePath();
      const fill=ctx.createLinearGradient(...P(.5,1,i),...P(.5,-.1,i));fill.addColorStop(0,color+'b8');fill.addColorStop(.56,color+'5b');fill.addColorStop(1,color+'00');ctx.fillStyle=fill;ctx.fill();
      ctx.save();ctx.shadowColor=color;ctx.shadowBlur=9;line(ctx,row,color,small?1.4:2.1);ctx.restore();
     }else{
      line(ctx,row,color+(j<0?'38':'69'),small?.48:.74);
      if(j%3===0){for(let k=0;k<168;k+=2)dot(ctx,...row[k],w>1350?1:.68,color+'96')}
     }
    }
    for(let k=0;k<168;k+=small?4:2){
     const pts=Array.from({length:19},(_,j)=>P(k/167,taper((j-9)/9)*get(i,k),i+(j-9)*.34/9));
     line(ctx,pts,color+(k%12===0?'7a':'37'),k%12===0?.9:.55);
    }
    for(let k=0;k<168;k++){
     const height=get(i,k),p0=P(k/167,height,i);
     if(k%6===0||height>.74)line(ctx,[p0,P(k/167,0,i)],color+'44',.68);
     if(k%3===0||height>.74)dot(ctx,...p0,height>.76?1.55:1,color);
     if(height===1){glow(ctx,...p0,18,color,'8f');dot(ctx,...p0,2.65,'#f9ffff')}
    }
    ctx.globalAlpha=1;
   }
  }
  g.clearRect(0,0,w,h);g.drawImage(fixed,0,0,w,h);
  const f=Math.min(1,progress/167),now=clock/1000;
  if(selected<0)line(g,[P(f,0,-.33),P(f,0,2.34)],'#d4ffff71',.9);
  for(let i=0;i<3;i++){
   if(selected>=0&&i!==selected)continue;
   let color=clr[i],p0=P(f,0,i),pt=P(f,curve(i,progress),i);
   g.save();g.globalCompositeOperation='lighter';
   let scan=[],n=22;
   for(let j=0;j<=n;j++){
    let zz=j/n*2-1;scan.push(P(f,curve(i,progress)*taper(zz),i+zz*.34));
   }
   line(g,scan,color+'ea',1.7);line(g,[p0,pt],'#efffff',1.5);dot(g,...p0,2.1,color);
   for(let j=0;j<22;j++){
    let a=progress-j*.44;
    if(a<.5)break;
    let p=P(a/167,curve(i,a),i);g.globalAlpha=(1-j/22)*.68;glow(g,...p,small?5:9,color,'5c')
   }
   g.globalAlpha=1;glow(g,...pt,small?15:27,color,'cc');dot(g,...pt,small?3:4,'#f4ffff');
   g.beginPath();g.arc(...pt,6+3*Math.sin(now*2.7)**2,0,Math.PI*2);g.strokeStyle=color+'cb';g.lineWidth=.9;g.stroke();
   for(let j=i;j<motes.length;j+=3){
    let [s,z,r,o]=motes[j],iv=(s+now*.022*(1+r))%1,depth=(z-.5)*.67;
    let p=P(iv,curve(i,iv*167)*taper(depth/.34)+.09*o,i+depth);
    g.globalAlpha=.38+.45*Math.sin(o*19+now*2)**2;dot(g,...p,.7+r*(small?.8:1.2),color);
   }
   g.restore();
  }
 }
 function animate(ms){
  frame=0;if(!active||!play||document.hidden)return;
  let dt=Math.min(180,ms-last);if(dt<40){frame=requestAnimationFrame(animate);return}
  last=ms;if(!holding){clock+=dt;progress=(progress+dt*168/21000)%168}
  drawHome();frame=requestAnimationFrame(animate);
 }
 function start(){if(!frame&&active&&play&&!document.hidden){last=performance.now();frame=requestAnimationFrame(animate)}}
 function setLens(n){lens=n;[0,1].forEach(i=>$(i?'addressLens':'launchLens').setAttribute('aria-pressed',i===n));prev=-1;localLabels();drawHome()}
 function localLabels(){
  $('normText').textContent=T('Hourly '+(lens?'issuing addresses':'launches')+' · Each ridge is scaled to its own peak. Select a chain to isolate it.',(lens?'每小时发行地址数':'每小时发行量')+' · 各链按自身峰值缩放。点击链名可单独查看。');
  $('ocean').setAttribute('aria-label',T('Three hourly profiles. Drag to change the viewing angle, use left and right arrow keys to move one hour.', '三条链的小时曲线。拖动旋转，左右方向键逐小时查看。'));
 }
 $('runOcean').onclick=()=>{play=!play;sync();drawHome();start()};
 $('hr').oninput=e=>move(e.target.value);$('launchLens').onclick=()=>setLens(0);$('addressLens').onclick=()=>setLens(1);
 c.onkeydown=e=>{
  if(e.key===' '){e.preventDefault();$('runOcean').click();return}
  if(e.key==='ArrowRight'||e.key==='ArrowLeft'){e.preventDefault();move(pin(progress)+(e.key==='ArrowRight'?1:-1))}
  if(e.key==='Home'){offset=elevation=0;move(0)}
 };
 c.onpointerdown=e=>{holding=[e.clientX,e.clientY,offset,elevation,false];c.setPointerCapture(e.pointerId)};
 c.onpointermove=e=>{if(!holding)return;
  if(!holding[4]&&Math.hypot(e.clientX-holding[0],e.clientY-holding[1])<4)return;
  if(camera){camera=false;holding[2]+=.082*Math.sin(clock/21000*2*Math.PI);holding[3]+=.026*Math.sin(clock/21000*4*Math.PI)}
  holding[4]=true;
  offset=Math.max(-.263,Math.min(.13,holding[2]+(e.clientX-holding[0])*.0017));
  elevation=Math.max(-.09,Math.min(.063,holding[3]+(e.clientY-holding[1])*.0015));drawHome()};
 c.onpointercancel=c.onlostpointercapture=()=>{holding=null};
 c.onpointerup=e=>{
   if(holding&&!holding[4]&&hitHour){
    const b=c.getBoundingClientRect();move(hitHour(e.clientX-b.left,e.clientY-b.top));
   }
   holding=null;
 };
 c.ondblclick=()=>{offset=elevation=0;camera=true;drawHome()};
 new ResizeObserver(()=>{oldLayer='';drawHome()}).observe(c);document.addEventListener('visibilitychange',start);
 reduced.addEventListener?.('change',e=>{if(e.matches){play=false;sync();drawHome()}});
 return {set(on){active=on;if(!active){cancelAnimationFrame(frame);frame=0;return}
  $('launchLens').textContent=T('Launches','发行量');$('addressLens').textContent=T('Issuing addresses','发行地址');
  $('dates').innerHTML=Array.from({length:7},(_,i)=>'<button data-idx="'+i+'" aria-label="'+T('October '+(8+i), '10月'+(8+i)+'日')+'">'+(i===0?T('8 Oct','10月8日'):i+8)+'</button>').join('');
  bind($('dates'),j=>move(j*24));$('hr').setAttribute('aria-label',T('Hour of the week','本周的小时序号'));
  $('orbitHint').lastChild.textContent=T('Drag to rotate · Tap an hour','拖动旋转 · 点选时刻');
  sync();localLabels();oldLayer='';drawHome();start();
 }};
})();
