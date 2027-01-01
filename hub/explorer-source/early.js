// Illustrations for Figures 1–3. All handlers are local to the current exhibit.
function earlyView(host,fig,mode) {
 const S=host._earlyState || (host._earlyState={
   route:2, sold:500, day:0, flow:0, checks:[true,true,true], age:2,
   yaw:0, tilt:0, moving:!window.matchMedia('(prefers-reduced-motion: reduce)').matches
 });
 const width=Math.max(290,Math.floor(host.getBoundingClientRect().width||800));
 const small=width<650;
 const W=Math.min(1200,width), pad=small?12:28;
 const ink='#08151f',white='#f1f6f6',fog='#b4c9d6',dim='#8eabbc',grid='#294453',
       teal='#4ce4c6',lilac='#bea4ff',gold='#ffb36d',sky='#72baff';
 const enabled=i=>typeof vis==='undefined'||vis[i]!==false;
 const font=small?12.5:15;
 const tx=(x,y,s,n=font,c=white,a='start',b=500)=>`<text x="${x}" y="${y}" font-size="${n}" fill="${c}" text-anchor="${a}" font-weight="${b}">${s}</text>`;
 const path=(d,c,w=1,f='none',ex='')=>`<path d="${d}" stroke="${c}" stroke-width="${w}" fill="${f}" stroke-linecap="round" stroke-linejoin="round" ${ex}/>`;
 const line=(x,y,X,Y,c=grid,w=1,ex='')=>path(`M${x} ${y}L${X} ${Y}`,c,w,'none',ex);
 const dot=(x,y,r,fill,c='none',w=1,ex='')=>`<circle cx="${x}" cy="${y}" r="${r}" fill="${fill}" stroke="${c}" stroke-width="${w}" ${ex}/>`;
 const rect=(x,y,w,h,fill,r=0,ex='')=>`<rect x="${x}" y="${y}" width="${w}" height="${h}" rx="${r}" fill="${fill}" ${ex}/>`;
 const ell=(x,y,rx,ry,c,stroke='none',n=1)=>`<ellipse cx="${x}" cy="${y}" rx="${rx}" ry="${ry}" fill="${c}" stroke="${stroke}" stroke-width="${n}"/>`;
 const palette=[teal,lilac,gold,sky,dim];
 const defs='<defs>'+palette.map((c,i)=>`<radialGradient id="earlyOrb${i}" cx=".30" cy=".19" r=".88"><stop stop-color="${c}" stop-opacity=".85"/><stop offset=".48" stop-color="${c}" stop-opacity=".28"/><stop offset="1" stop-color="#06151e" stop-opacity="1"/></radialGradient><marker id="earlyEnd${i}" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M0 1L10 5L0 9L2 5Z" fill="${c}"/></marker>`).join('')+
  '<linearGradient id="earlyArea" x2="0" y2="1"><stop stop-color="#4ce4c6" stop-opacity=".45"/><stop offset="1" stop-color="#4ce4c6" stop-opacity=".025"/></linearGradient></defs>';
 const svg=(h,parts,label,extra='')=>`<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${W} ${h}" width="${W}" height="${h}" aria-label="${label}" role="group" ${extra}><title>${label}</title>${defs}${parts}</svg>`;
 const flow=(p,c,delay=0,dur=3)=>S.moving?`<circle r="3.3" fill="${c}" stroke="#f5fbff" stroke-width=".9" pointer-events="none"><animateMotion dur="${dur}s" begin="-${delay}s" repeatCount="indefinite" path="${p}"/></circle>`:'';
 const toggles=(arr,sel,key,colors=palette)=>arr.map((t,i)=>`<button type="button" style="--ec:${colors[i%colors.length]}" data-${key}="${i}" aria-pressed="${i===sel}">${t}</button>`).join('');
 const motion=(fig===1||fig===3&&mode===0);
 const pause=motion?`<button type="button" data-pause class="eePause" aria-label="${T('Animate paths','路径动画')}" aria-pressed="${S.moving}">${S.moving?T('Ⅱ Pause','Ⅱ 暂停'):T('▷ Play','▷ 播放')}</button>`:'';
 host.innerHTML=`<style>
 .eeView{--eeText:#e6f2fa;--eeMute:#b4c9d6;color:var(--eeText);line-height:1.45;font-family:Arial,"Helvetica Neue","PingFang SC","Microsoft YaHei",sans-serif;background:radial-gradient(ellipse at 49% 42%,#102c3d 0%,#08151f 74%);border-radius:12px;min-height:520px;width:100%;margin:auto;display:flex;flex-direction:column;justify-content:center;align-items:center;position:relative;isolation:isolate;overflow:hidden;font-size:${small?13:15}px;font-variant-numeric:tabular-nums}
 .eeView *{box-sizing:border-box}
 .eeView .eeHeader,.eeView .eeFoot,.eeView .eeInputs,.eeView .eeViz{width:100%;max-width:1200px}
 .eeView .eeHeader,.eeView .eeFoot,.eeView .eeInputs{padding:12px ${pad}px}
 .eeView .eeHeader,.eeView .eeFoot{display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:10px}
 .eeView .eeHeader{border-bottom:1px solid #223a4a}
 .eeView .eeFoot{background:rgba(6,18,26,.55);border-top:1px solid #2d4451;color:var(--eeMute);padding-block:15px}
 .eeView .eeFoot *{margin:0}
 .eeView .eeFoot strong{display:block;color:var(--eeText);font-size:1.1em;line-height:1.35;margin-bottom:3px}
 .eeView .eeReading{max-width:54em;flex:1 1 370px}
 .eeView .eeTag{color:var(--eeMute);font-weight:600;font-size: .87em;letter-spacing:.05em}
 .eeView .eeTool{display:flex;gap:5px;align-items:center;flex-wrap:wrap}
 .eeView button{background:#102536;color:#d2e3ec;border:1px solid #395564;border-radius:7px;padding:${small?'7px 9px':'8px 14px'};min-height:36px;font-size:inherit;font-weight:500;line-height:1.15;box-shadow:none;cursor:pointer}
 .eeView button[aria-pressed=true]:not(.eePause){color:var(--ec,#4ce4c6);border-color:var(--ec,#4ce4c6);background:#122e40}
 .eeView button:hover{background:#214155;color:#fff}
 .eeView :is(button,input,svg,[tabindex]):focus-visible{outline:2px solid #ffbc74;outline-offset:2px}
 .eeView .eePause{font-size:.86em;min-width:78px;color:#b5d3e1}
 .eeView .eeViz{position:relative;flex:1;display:grid;align-items:center;min-width:0}
 .eeView svg{display:block;width:100%;max-width:100%;height:auto;user-select:none;overflow:hidden}
 .eeView svg text{font-family:inherit;pointer-events:none}
 .eeView svg [data-act]{cursor:pointer}
 .eeView svg [data-act]:hover{filter:brightness(1.2)}
 .eeView .eeInputs:empty{display:none}
 .eeView .eeInputs{padding-top:4px}
 .eeView input[type=range]{width:100%;height:29px;margin:3px 0;accent-color:#4ce4c6;cursor:pointer}
 .eeView .eeInputs label{display:inline-flex;gap:6px;align-items:center}
 .eeView input[type=checkbox]{width:17px;height:17px;accent-color:#4ce4c6;margin:0}
 .eeView .eeGraph{touch-action:none;cursor:grab}
 .eeView .eeGraph:active{cursor:grabbing}
 .eeView .eeInputLine{display:flex;align-items:center;flex-wrap:wrap;gap:8px 19px;justify-content:space-between}
 .eeView .eeMetric{font-size:${small?21:28}px;font-weight:600;line-height:1.2;letter-spacing:-.03em}
 .eeView .eeFoot small{font-size:.9em;color:#b5cde0}
 .eeView .eePress{color:#4ce4c6;font-weight:700}
 </style><section class="eeView"><div class="eeHeader"></div><div class="eeViz"></div><div class="eeInputs"></div><div class="eeFoot" aria-live="polite"></div></section>`;
 const find=s=>host.querySelector(s),header=find('.eeHeader'),chart=find('.eeViz'),inputs=find('.eeInputs'),foot=find('.eeFoot');
 const stateView=(title,body,metric='',note='',color=teal)=>{
   foot.innerHTML=`<div class="eeReading"><strong>${title}</strong>${body}</div>`+(metric?`<div><div class="eeMetric" style="color:${color}">${metric}</div><small>${note}</small></div>`:'');
 };
 const top=(name,tools)=>{header.innerHTML=`<span class="eeTag">${name}</span><div class="eeTool">${tools}</div>`};
 const update=(selector,active)=>host.querySelectorAll('[data-'+selector+']').forEach(b=>b.setAttribute('aria-pressed',+b.dataset[selector]===active));
 function bindMotion(draw){
   const b=find('[data-pause]');if(!b)return;
   b.onclick=()=>{S.moving=!S.moving;b.setAttribute('aria-pressed',S.moving);
     b.textContent=S.moving?T('Ⅱ Pause','Ⅱ 暂停'):T('▷ Play','▷ 播放');draw()};
 }
 function logo(icon,x,y,c,r){
   const iconPath=[
    'M-9 -4L0 -10 9 -4ZM-9 6H9M-10 9H10M-6 -1V4M0 -1V4M6 -1V4',
    'M-7 -10H3L8 -5V10H-7ZM3 -10V-5H8M-4 -1H4M-4 3H4M-4 7H1',
    'M-9 4L-4 -2 1 1 9 -8M4 -8H9V-3M-9 -8V8H9',
    'M-9 -6L0 -10 9 -6V5L0 10 -9 5ZM-9 -6L0 -1 9 -6M0 -1V10',
    'M-9 -4H9L5 -8M9 4H-9L-5 8',
    'M0 -10L9 -6V0Q9 6 0 10Q-9 6 -9 0V-6ZM-4 0L-1 3 5 -3',
    'M-9 -8H-3V-2H-9ZM3 2H9V8H3ZM-3 -5H6V2M3 5H-6V-2',
    'M-9 -7H9M-9 -1H9M-9 5H9M-4 -10V-4M5 -4V2M-1 2V8'
   ][icon];
   return `<g transform="translate(${x} ${y}) scale(${r/12})">${path(iconPath,c,1.65)}</g>`;
 }
 if(fig===1){
  const routes=['IPO','ICO',T('Launch platform','发行平台')];
  const steps=T([
    [['Prospectus','Underwriter'],['Review','Regulator'],['Bookbuild','Underwriter'],['Allocation','Underwriter'],['Exchange','If admitted']],
    [['White paper','Issuer'],['Presale','Issuer'],['Token sale','Contract'],['Listing','Exchange'],['Exchange','If listed']],
    [['Create token','Contract'],['Curve or pool','At creation']]
  ],[
    [['招股书','承销商'],['审核','监管方'],['询价','承销商'],['配售','承销商'],['交易所','获准后']],
    [['白皮书','发行方'],['预售','发行方'],['代币销售','合约'],['挂牌','交易所'],['交易所','挂牌后']],
    [['创建代币','合约'],['曲线或池','创建时开放']]
  ]);
  const icons=[[1,5,2,7,0],[1,7,3,0,4],[3,4]];
  const notes=T([
   ['Underwriters coordinate the offering.','The issuer receives proceeds through an intermediary. Audited reports follow admission.'],
   ['The issuer sets sale terms.','Buyers pay the issuer’s address. An exchange listing and subsequent updates can be separate decisions.'],
   ['A contract can open a market in one transaction.','Pump.fun and Four.meme start on a curve. Clanker opens a pool directly. A new market may attract no trades.']
  ],[
   ['承销商协调发行。','发行方通过中介收取款项，上市后须按期披露审计报告。'],
   ['发行方设定销售条款。','买方将资金付给发行方地址。代币是否挂牌和后续是否披露信息是不同的决定。'],
   ['一笔合约交易即可开市。','Pump.fun 和 Four.meme 从定价曲线开始，Clanker 直接建池。开市并不保证会有成交。']
  ]);
  top(T('Schematic routes · Select a row','发行路径示意 · 选择一行'),toggles(routes,S.route,'route')+pause);
  const draw=()=>{
   const h=small?382:367, lane=small?114:108,start=small?W*.11:Math.max(W<760?174:198,W*.19),last=W-(small?W*.11:W*.102),r=small?13:19;
   const split=last-(last-start)/8;
   let g=line(split,13,split,h-7,grid,1.1,'stroke-dasharray="4 6"');
   g+=tx(pad,20,T('Before trading','交易前'),font,dim,'start',600)+tx(last,20,T('Venue','交易场所'),font,dim,'middle',600);
   routes.forEach((route,i)=>{
     const a=steps[i],selected=i===S.route,c=palette[i],cy=(small?81:79)+lane*i;
     const xs=a.map((v,j)=>i===2?(j?last:(small?start+(last-start)*.18:start)):start+(last-start)*j/4);
     let row=rect(5,cy-(small?48:43),W-10,lane-5,selected?'#153344':'transparent',10);
     row+=tx(pad,small?cy-24:cy+5,route,small?14:W<760?15:18,c,'start',700);
     for(let j=1;j<xs.length;j++){
       const x=xs[j-1],x2=xs[j],p=`M${x+r+3} ${cy}H${x2-r-3}`;
       row+=path(p,c,1.7,'none',`marker-end="url(#earlyEnd${i})"`);
       if(selected)row+=flow(p,c,j*.51,i===2?2.7:1.9);
     }
     if(i===2){
       const midway=(xs[0]+last)/2;
       row+=tx(midway,cy-10,T('One transaction','一次交易'),small?Math.min(11,W/33):14,c,'middle',700);
     }
     a.forEach(([step,actor],j)=>{
       const x=xs[j],f=small?Math.min(12,W/31):Math.min(15,W/55);
       row+=ell(x,cy+7,r+6,r*.67,ink)+dot(x,cy,r,ink,c,1.5)+logo(icons[i][j],x,cy,c,r*.71);
       row+=tx(x,cy+r+17,step,f,white,'middle',700)+tx(x,cy+r+34,actor,f-1,fog,'middle');
     });
     g+=`<g data-act="${i}" opacity="${selected?1:.76}">${row}</g>`;
   });
   chart.innerHTML=svg(h,g,T('Compare IPO, ICO and launch platform steps. Distances show sequence only.','比较 IPO、ICO 和发行平台的步骤，距离仅表示先后顺序。'));
   stateView(...notes[S.route],T('Sequence only','仅为顺序示意'),T('Time varies by route','时间因路径而异'),palette[S.route]);
  };
  function choose(n){S.route=n;update('route',n);draw()}
  chart.onclick=e=>{const g=e.target.closest('[data-act]');if(g)choose(+g.dataset.act)};
  header.querySelectorAll('[data-route]').forEach(b=>b.onclick=()=>choose(+b.dataset.route));
  bindMotion(draw);draw();return;
 }
 if(fig===2&&mode===0){
  // Constant-product illustration from the SOL-paired curve in Figure 2.
  const max=793.1,x0=1073,y0=30;
  const price=q=>(x0/(x0-q))**2,raised=q=>y0*q/(x0-q);
  const left=small?42:68,right=small?W-22:W*.655,topY=small?133:56,bottom=small?355:330;
  const X=q=>left+(right-left)*q/max,Y=q=>bottom-(bottom-topY)*(price(q)-1)/14;
  const graphHeight=bottom+56;
  top(T('Pump.fun · SOL pair · Model without fees','Pump.fun · SOL 交易对 · 不计费用的模型'),
      toggles(T(['Start','500m','Graduate'],['初始','5 亿','毕业']),[0,500,max].indexOf(S.sold),'preset',[teal]));
  inputs.innerHTML=`<div class="eeInputLine"><label for="earlySold">${T('Net tokens sold (millions)','净售出量（百万枚）')}</label><strong class="eePress" id="earlyAmt"></strong></div><input type="range" id="earlySold" min="0" max="${max}" step="0.1" value="${S.sold}">`;
  const slider=find('#earlySold'),amount=find('#earlyAmt');
  const draw=()=>{
   const q=S.sold,atEnd=q>=max,c=atEnd?gold:teal;
   const x=X(q),y=Y(q),sample=Array.from({length:201},(_,j)=>j*max/200);
   const curve=sample.map((v,i)=>(i?'L':'M')+X(v).toFixed(2)+' '+Y(v).toFixed(2)).join('');
   let g=tx(left,topY-23,T('Price relative to launch','价格相对初始值'),font,fog,'start',600);
   for(const k of [1,5,10,15]){
     const yy=bottom-(bottom-topY)*(k-1)/14;
     g+=line(left,yy,right,yy)+tx(left-9,yy+4,k+'×',font,fog,'end');
   }
   for(const v of [0,200,400,600,max]){
     g+=line(X(v),bottom,X(v),bottom+6,fog)+tx(X(v),bottom+23,v,small?11.5:font,fog,'middle');
   }
   g+=tx((left+right)/2,bottom+47,T('Net tokens sold · millions','净售出量 · 百万枚'),font,fog,'middle');
   g+=path(curve+'L'+right+' '+bottom+'Z','none',0,'url(#earlyArea)');
   g+=path(curve,teal,3);
   g+=line(left,y,x,y,c,1.2,'stroke-dasharray="4 5"')+line(x,y,x,bottom,c,1.2,'stroke-dasharray="4 5"');
   g+=dot(right,Y(max),5,gold,ink,2)+dot(x,y,13,c,'none',0,'opacity=".19"')+dot(x,y,6.5,c,ink,2);
   if(!small){
    const x0=right+45;
    g+=line(x0-19,18,x0-19,graphHeight-40);
    g+=tx(x0,57,T('Price multiplier','相对价格'),15,fog)+tx(x0,108,price(q).toFixed(2)+'×',44,c,'start',700);
    g+=tx(x0,163,T('SOL raised','筹集 SOL'),15,fog)+tx(x0,205,raised(q).toFixed(2),36,white,'start',700);
    g+=tx(x0,260,T('Venue','交易场所'),15,fog)+tx(x0,290,atEnd?'PumpSwap':T('Bonding curve','定价曲线'),W<770?18:22,c,'start',700);
    g+=tx(x0,322,T('At 793.1m → pool','售出 7.931 亿枚后迁移至池'),W<770?13:15,dim);
   }else{
    g+=tx(pad,24,T('Price multiplier','相对价格'),13,fog)+tx(pad,61,price(q).toFixed(2)+'×',32,c,'start',700);
    g+=tx(W*.56,24,T('SOL raised','筹集 SOL'),13,fog)+tx(W*.56,61,raised(q).toFixed(2),28,white,'start',700);
    g+=line(pad,79,W-pad,79);
   }
   chart.innerHTML=svg(graphHeight,g,T('Bonding curve. Use the slider to change net tokens sold.','定价曲线。用滑块调整净售出量。'),'style="touch-action:pan-y;cursor:crosshair"');
   amount.textContent=q.toFixed(1);
   slider.setAttribute('aria-valuetext',q.toFixed(1)+T(' million tokens',' 百万枚代币'));
   update('preset',[0,500,max].indexOf(q));
  };
  const explain=()=>stateView(S.sold===max?T('The curve closes and trading can move to PumpSwap.','曲线结束，交易可迁移至 PumpSwap。'):T('A purchase moves the price up. A sale moves it down.','买入推高价格，卖出降低价格。'),
   T('Start with 30 virtual SOL and 1,073 million virtual tokens. At 793.1 million tokens sold, the curve has raised about 85 SOL. Clanker instead opens a pool at launch.','初始虚拟储备为 30 SOL 和 10.73 亿枚代币。净售出 7.931 亿枚时筹集约 85 SOL。Clanker 在创建时直接建池。'));
  function change(q){S.sold=Math.min(max,Math.max(0,Math.round(q*10)/10));slider.value=S.sold;draw();explain()}
  slider.oninput=()=>change(+slider.value);
  header.querySelectorAll('[data-preset]').forEach(b=>b.onclick=()=>change([0,500,max][+b.dataset.preset]));
  let dragging=false;
  const move=e=>{
   const box=chart.querySelector('svg').getBoundingClientRect(),px=(e.clientX-box.left)*W/box.width;
   const py=(e.clientY-box.top)*graphHeight/box.height;
   if(py>=topY-12&&py<=bottom+10)change((px-left)*max/(right-left));
  };
  chart.onpointerdown=e=>{dragging=true;chart.setPointerCapture(e.pointerId);move(e)};
  chart.onpointermove=e=>{if(dragging)move(e)};
  chart.onpointerup=chart.onpointercancel=()=>{dragging=false};
  draw();explain();return;
 }
 if(fig===2&&mode===1){
  const dayLabel=i=>T((8+i)+' October','10 月 '+(8+i)+' 日');
  const choices=D[0].days.map((_,j)=>8+j);
  top(T('October 2026 · UTC · Select a date','2026 年 10 月 · UTC · 选择日期'),toggles(choices,S.day,'date',[teal]));
  if(small)header.querySelectorAll('button').forEach(b=>{b.style.padding='5px';b.style.minWidth='31px'});
  const draw=()=>{
   const col=(W-pad*2)/7,height=small?380:395;
   let g=rect(pad+col*S.day+1,8,col-2,height-39,'#18394a',6);
   const rows=[0,1,2].filter(enabled);
   const lane=(height-44)/rows.length;
   rows.forEach((i,id)=>{
    const data=D[i].days,peak=Math.max(...data),base=11+lane*(id+1)-10,top=base-lane+30;
    const c=palette[i],b=Math.min(col*.53,75),dx=Math.min(9,col*.14),dy=dx*.68;
    g+=tx(pad+4,top,names[i]+' · '+cn[i],small?13.5:16,c,'start',700);
    g+=tx(W-pad-4,top,nums(data[S.day])+T(' launches',' 次发行'),small?13.5:16,white,'end',600);
    g+=line(pad,base,W-pad,base);
    data.forEach((v,j)=>{
     const left=pad+col*(j+.5)-b/2-dx*.42,hh=(lane-58)*v/peak;
     const top=base-hh,sel=S.day===j;
     g+=`<g data-act="${j}" opacity="${sel?1:.61}"><title>${names[i]} · ${dayLabel(j)} · ${nums(v)}</title>`;
     g+=rect(left,top,b,hh,c,0,'fill-opacity=".69"');
     g+=path(`M${left} ${top} l${dx} -${dy}h${b}l-${dx} ${dy}Z`,'none',0,c);
     g+=path(`M${left+b} ${top} l${dx} -${dy}v${hh}l-${dx} ${dy}Z`,'none',0,c,'fill-opacity=".36"');
     if(v===peak)g+=dot(left+b/2+dx/2,top-dy-7,3.5,c,ink,1);
     g+=rect(pad+j*col,base-lane+44,col,lane-39,'transparent')+'</g>';
    });
   });
   choices.forEach((v,j)=>g+=tx(pad+col*(j+.5),height-8,v,font,S.day===j?teal:fog,'middle',700));
   chart.innerHTML=svg(height,g,T('Daily launches. Each row scales to its own maximum.','各平台每日发行量，各行按自身最大值缩放。'));
   const peaks=rows.map(i=>names[i]+' '+dayLabel(D[i].days.indexOf(Math.max(...D[i].days)))).join(' · ');
   stateView(T('Dots mark each platform’s busiest day.','圆点标出各平台发行量最高的一天。'),peaks+(lang?'。':'. ')+T('Each row has its own scale.','每一行独立缩放。'),
    nums(sum(rows.map(i=>D[i].days[S.day]))),T('Launches · ','发行量 · ')+dayLabel(S.day));
   update('date',S.day);
  };
  header.querySelectorAll('button').forEach(b=>b.onclick=()=>{S.day=+b.dataset.date;draw()});
  chart.onclick=e=>{const el=e.target.closest('[data-act]');if(el){S.day=+el.dataset.act;draw()}};
  draw();return;
 }
 if(fig===3&&mode===1){
  top(T('Venue coverage · 70 tokens per platform','交易场所覆盖 · 每平台 70 个代币'),toggles(T(['Day 1','Day 2','Day 3'],['第 1 天','第 2 天','第 3 天']),S.age,'age',[teal]));
  const draw=()=>{
   const a=S.age,rows=[0,1,2].filter(enabled),h=small?380:390,lane=(h-38)/rows.length;
   const left=pad+4,right=W-pad-4;
   let g=tx(left,22,T('Original venue → incl. successors','原场所 → 包括后续池'),font,fog,'start',600)+tx(right,22,(a*24)+'–'+(a+1)*24+' h',font,teal,'end',700);
   rows.forEach((i,k)=>{
     const old=D[i].launch_venue_active[a],all=D[i].active[a],sy=35+k*lane,c=palette[i];
     g+=line(left,sy,right,sy)+tx(left,sy+27,names[i]+' · '+cn[i],small?13.5:16,c,'start',600);
     g+=tx(right,sy+27,old+'  →  '+all+(all>old?'   (+'+(all-old)+')':''),small?16:19,white,'end',700);
     const cols=small?18:35,dx=(right-left)/cols,dy=small?16:26,r=Math.min(dx*.30,dy*.34);
     for(let j=0;j<70;j++){
       const x=left+(j%cols+.5)*dx,y=sy+(small?45:53)+Math.floor(j/cols)*dy;
       g+=dot(x,y,r,j<old?c:j<all?white:'#233c4b',j<all&&j>=old?c:'#142937',1.3);
       if(j>=old&&j<all)g+=dot(x,y,r+2.2,'none',c,1.15);
     }
   });
   chart.innerHTML=svg(h,g,T('One dot per token. Outlined white dots are tokens active only at verified successor venues.','每点代表一个代币。白色描边表示仅在后续池成交。'));
   const old=sum(rows.map(i=>D[i].launch_venue_active[a])),n=sum(rows.map(i=>D[i].active[a]));
   stateView(T('One dot per token. White dots show activity found only at successor pools.','每点对应一个代币，白点表示仅在后续池发现的成交。'),
   T('Colour marks trading on the original venue. Following three verified Solana pools adds no tokens on day one, two on day two and three on day three. Grey dots have no observed trade in this interval.','彩色点表示在原场所成交。追踪三个已核实的 Solana 后续池后，首日没有新增活跃代币，第二天新增两个，第三天新增三个。灰色表示该时段未观察到成交。'),
   old+' → '+n,T('Active tokens shown','所选活跃代币数'));
   update('age',a);
  };
  header.querySelectorAll('button').forEach(b=>b.onclick=()=>{S.age=+b.dataset.age;draw()});
  draw();return;
 }
 // Figure 3a–b. This is an illustrative graph, not a reconstructed wallet graph.
 const types=T(['Purchase','Sale','Transfer','Fee'],['买入','卖出','转账','费用']);
 const colors=[teal,sky,lilac,gold],colorOf=[0,3,1,2];
 top(T('Illustrative payments · Drag to orbit','支付示意 · 拖动旋转'),toggles(types,S.flow,'flow',colors)+pause);
 const tests=T(['Correct venue','Successful transaction','Both legs positive'],['场所匹配','交易成功','两种资产数量均为正']);
 inputs.innerHTML=`<div class="eeInputLine"><div class="eeTool">${tests.map((s,i)=>`<label><input type="checkbox" ${S.checks[i]?'checked':''} data-check="${i}">${s}</label>`).join('')}</div><button type="button" data-center>${T('Centre view','视角复位')}</button></div>`;
 const intro=T([
   ['Wallet B pays the pool.','The buyer must also receive tokens in the same verified exchange.'],
   ['The pool pays wallet B.','A sale requires the reverse token leg from the seller.'],
   ['Wallet B pays C. C pays D.','These transfers move funds between wallets. Neither payment establishes a swap.'],
   ['The pool pays a fee recipient.','Fees can accompany a trade. Counting them as another sale would inflate activity.']
 ],[
   ['钱包 B 向池付款。','同一次已核实的交易中还须有代币转给买方。'],
   ['池向钱包 B 付款。','卖出还需要从卖方到池的反向代币支付。'],
   ['钱包 B 转给 C，C 再转给 D。','转账能证明资金发生转移，无法单独证明成交。'],
   ['池向费用接收方付款。','一笔交易可能产生费用，把费用算作另一笔卖出会夸大活动。']
 ]);
 const h=small?354:364,points=[
  [-.31,-.01,.27], [.21,-.34,.03], [.53,.27,.18], [.78,-.31,-.08],
  [-.78,.34,-.16], [-.64,-.61,-.12],[-.21,.67,-.05],[.17,.57,-.32]
 ];
 const labels=[T('Pool','池'),'B','C','D','A',T('Creator','创建者'),T('Fees','费用'),'E'];
 const arcs=[[1,0,0,1],[0,1,1,1],[1,2,2,1],[2,3,2,1],[0,6,3,1],[5,0,0,0],[4,0,0,0],[0,7,1,0],[7,2,2,0]];
 const cloud=Array.from({length:small?42:98},(_,n)=>{
   const u=2*Math.PI*n*.61803398875,r=Math.sqrt((n+.5)/(small?42:98));
   return [.97*r*Math.sin(u),.98*r*Math.cos(u),.56*Math.sin(1.2+n*3.71)];
 });
 let drag=null,locked=false;
 const details=()=>{
   const yes=S.flow<=1&&S.checks.every(Boolean);
   const verdict=S.flow>1?T('Separate payment','独立支付'):yes?T('Qualifying swap','符合成交条件'):T('Insufficient evidence','证据不足');
   const note=S.flow>1?T('Excluded from trades','不计作成交'):S.checks.filter(Boolean).length+' / 3 '+T('conditions met','项条件成立');
   stateView(intro[S.flow][0],intro[S.flow][1],verdict,note,yes?teal:gold);
   const idx=typeof opt==='number'&&opt<3?opt:0;
   const tokenCount=sum(D.map(d=>[d.creation,d.active[0],d.active_ex_creation[0]][idx]));
   const allowed=T(['At creation','First day','First day outside creation'],['创建时','首日','首日剔除创建交易']);
   foot.querySelector('.eeReading').insertAdjacentHTML('beforeend',`<div style="margin-top:7px;font-size:.92em;color:#a5bfd0">${T('Pilot','试验样本')} · ${allowed[idx]} · ${tokenCount} / 210 ${T('tokens','个代币')}</div>`);
   inputs.querySelectorAll('input').forEach(b=>{b.disabled=S.flow>1;b.parentElement.style.opacity=S.flow>1?.55:1});
  };
 const draw=()=>{
   const project=([x,y,z])=>{
     const a=S.yaw,b=S.tilt,u=Math.cos(a)*x+Math.sin(a)*z,w=Math.cos(a)*z-Math.sin(a)*x;
     const v=Math.cos(b)*y-Math.sin(b)*w,depth=Math.sin(b)*y+Math.cos(b)*w;
     const k=1/(1.2-depth*.21);
     return {x:W/2+W*.535*u*k,y:h*.49+h*.545*v*k,k};
   };
   const anchors=points.map(project);
   const nodeRadius=i=>(i===0?(small?27:34):(i===1||i===2)?(small?20:24):(small?15:18))*anchors[i].k;
   let g='';
   for(let j=3;j>=0;j--){
     g+=ell(W*.47,h*.50,W*(.17+j*.085),h*(.16+j*.077),'none','#172f3e',.8);
   }
   const cloudNodes=cloud.map(project);
   g+='<g opacity=".52">';
   cloudNodes.forEach((p,j)=>{
      const closest=anchors.reduce((s,q,i)=>Math.hypot(p.x-q.x,p.y-q.y)<Math.hypot(p.x-anchors[s].x,p.y-anchors[s].y)?i:s,0);
      const q=anchors[closest],b=cloudNodes[(j+13)%cloudNodes.length];
      if(j%3===0)g+=line(p.x,p.y,b.x,b.y,'#274353',.95);
      g+=line(p.x,p.y,q.x,q.y,'#2b5261',.78);
   });
   cloudNodes.forEach((p,j)=>g+=dot(p.x,p.y,(1.7+j%4)*p.k,'#50778b','#6b9caf',.65));
   g+='</g>';
   for(const [i,j,kind,principal] of arcs.slice().sort((a,b)=>(a[2]===S.flow)-(b[2]===S.flow))){
     const a=anchors[i],b=anchors[j],dx=b.x-a.x,dy=b.y-a.y;
     const x=(a.x+b.x)/2-dy*.35,y=(a.y+b.y)/2+dx*.35;
     const off=(p,r)=>{const d=Math.hypot(x-p.x,y-p.y);return [p.x+(x-p.x)*r/d,p.y+(y-p.y)*r/d]};
     const [sx,sy]=off(a,nodeRadius(i)+4),[ex,ey]=off(b,nodeRadius(j)+5);
     const curve=`M${sx} ${sy}Q${x} ${y} ${ex} ${ey}`,lit=kind===S.flow&&principal;
     const c=colors[kind];
     g+=`<g data-act="${kind}" opacity="${lit?1:principal?.45:.22}"><title>${types[kind]} · ${labels[i]} → ${labels[j]}</title>`;
     if(lit)g+=path(curve,c,11,'none','opacity=".12"');
     g+=path(curve,c,lit?3:1.7,'none',`marker-end="url(#earlyEnd${colorOf[kind]})"`);
     if(principal)g+=path(curve,'transparent',14);
     if(lit&&!drag)g+=flow(curve,c,j===3?1.05:0,2.15);
     g+='</g>';
   }
   const mark=[0,3,1,1,4,0,2,4];
   const focus=[[0,1],[0,1],[1,2,3],[0,6]][S.flow];
   anchors.forEach((p,i)=>{
     const r=nodeRadius(i),on=focus.includes(i),col=on?colors[S.flow]:palette[mark[i]];
     const off=i===5||i===6;
     g+=ell(p.x,p.y+r*.74,r*1.16,r*.44,'#041019');
     if(on)g+=dot(p.x,p.y,r+6,'none',col,1,'stroke-opacity=".5"');
     g+=dot(p.x,p.y,r,ink,col,1.5)+dot(p.x,p.y,r-.8,'url(#earlyOrb'+(on?colorOf[S.flow]:mark[i])+')');
     if(off){
       g+=logo(i===5?3:4,p.x,p.y,white,r*.68);
       g+=tx(Math.max(i===5?28:42,p.x),Math.min(h-37,p.y+(i===5?-r-9:r+19)),i===6?T('Fee recipient','费用接收方'):labels[i],small?12:14,white,'middle',600);
     }else{
       g+=tx(p.x,p.y+(i===0?5:6),labels[i],i===0?(small?13:16):small?15:18,white,'middle',700);
     }
   });
   const route=T(['B → Pool','Pool → B','B → C → D','Pool → Fee recipient'],['B → 池','池 → B','B → C → D','池 → 费用接收方'])[S.flow];
   g+=tx(W-pad,h-11,route,font,colors[S.flow],'end',700);
   const doc=T('Arrows show the direction of payment. Drag or use arrow keys to orbit.','箭头表示支付方向。拖动或按方向键旋转。');
   if(!chart.firstChild)chart.innerHTML=svg(h,g,doc,'class="eeGraph" tabindex="0"');
   else chart.firstChild.innerHTML='<title>'+doc+'</title>'+defs+g;
  };
  const choose=i=>{S.flow=i;update('flow',i);details();draw()};
  header.querySelectorAll('[data-flow]').forEach(b=>b.onclick=()=>choose(+b.dataset.flow));
  inputs.querySelectorAll('input').forEach(b=>b.onchange=()=>{S.checks[+b.dataset.check]=b.checked;details()});
  const turn=(a,b)=>{S.yaw=Math.max(-.43,Math.min(.43,a));S.tilt=Math.max(-.34,Math.min(.34,b));draw()};
  find('[data-center]').onclick=()=>turn(0,0);
  chart.onkeydown=e=>{
    const key=e.key;
    if(!key.startsWith('Arrow')&&key!=='Home')return;
    e.preventDefault();
    if(key==='Home')return turn(0,0);
    turn(S.yaw+(key==='ArrowLeft'?-.075:key==='ArrowRight'?.075:0),S.tilt+(key==='ArrowUp'?-.075:key==='ArrowDown'?.075:0));
  };
  chart.onpointerdown=e=>{
    const edge=e.target.closest('[data-act]');
    drag={x:e.clientX,y:e.clientY,a:S.yaw,b:S.tilt,edge:edge?+edge.dataset.act:-1,id:e.pointerId};
    locked=false;chart.setPointerCapture(e.pointerId);
  };
  chart.onpointermove=e=>{
    if(!drag||e.pointerId!==drag.id)return;
    const x=e.clientX-drag.x,y=e.clientY-drag.y;
    if(!locked&&Math.hypot(x,y)<4)return;
    locked=true;turn(drag.a+x*.004,drag.b+y*.004);
  };
  chart.onpointerup=e=>{
    if(!drag||drag.id!==e.pointerId)return;
    const kind=drag.edge;drag=null;
    if(!locked&&kind!==-1)choose(kind);else draw();
  };
  chart.onpointercancel=()=>{drag=null;draw()};
  bindMotion(draw);details();draw();
}
