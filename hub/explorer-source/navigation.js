function artLesson(){
 const lessons=[
  [
   ['Which route can open a market at creation?', 'The launch contract can open a curve or a pool immediately. A buyer still has to trade.', '哪条路径可以在创建时开市？', '发行合约可立即开启定价曲线或交易池。是否有买家成交还需另行观察。']
  ],[
   ['Move the slider twice by the same amount. Is the price change constant?', 'No. The curve steepens as the token reserve falls. In this model, the same purchase moves the price more near graduation.', '两次把滑块向右移动相同的距离，价格变化相同吗？', '不同。代币储备越少，曲线越陡。在这一模型里，越接近毕业，同样的购买量带来的价格变化越大。'],
   ['Can two peaks of equal height represent different launch counts?', 'Yes. Each platform is scaled to its own peak. Select the date and compare the counts.', '两个同样高的峰值代表相同的发行量吗？', '每个平台按自己的峰值缩放。选择同一日期，比较实际发行量。']
  ],[
   ['Why exclude the fee payment from the trade count?', 'A single swap can include a fee transfer. Counting both records as swaps would count the same exchange twice.', '为什么成交数不包括手续费支付？','一笔兑换可能同时产生费用转账。若两条记录都算成交，就会重复计数。'],
   ['On which day does following successor pools make the biggest difference?', 'Day three. Three more sampled tokens have observed trades when the verified successor pools are included.', '跟踪后续交易池对哪一天的结果影响最大？', '第三天。加入已核实的后续池后，多观察到三个样本代币有成交。']
  ],[],
  [
   ['What can a failed metadata request tell us?', 'It records a retrieval failure at the observer. The token may still have had metadata elsewhere.', '元数据请求失败说明什么？', '它仅记录观察者此次读取失败，代币信息仍有可能在别处存在。'],
   ['Do the line and the rings measure concentration among the same units?', 'The line compares platforms. Each ring measures the share of launches issued by the top 1% of addresses within one platform.', '折线和圆环的集中度以同一对象为单位吗？', '折线比较各平台的发行份额。每个圆环衡量一个平台内发行量前 1% 的地址贡献了多少发行。'],
   ['Can a small group account for a large share of issuance?', 'Compare the share of returning addresses with the share of launches by addresses active every day. Their denominators differ.', '一小群地址能贡献很大一部分发行吗？', '比较多日活跃地址占比与连续七天活跃地址的发行贡献。前者按地址计，后者按发行量计。'],
   ['Can these curves tell us what a newly launched token was worth?', 'They summarise daily volatility in reference pairs. A token price would require its own trade or quote data.', '这些曲线能说明新代币的价格吗？', '曲线汇总参考币对的日波动率。新代币的价格需要该代币的成交或报价记录。'],
   ['Why calculate the core before grouping addresses?', 'The core depends on shared hours. Grouping activity by date first would discard which hours connected the issuers.', '为什么先计算网络核心，再对地址分组？', '核心取决于发行地址在哪些小时共同活跃。先按日期汇总会丢失这种小时级关联。']
  ],[
   ['Why do the two highlighted windows differ in width?', 'The Base notice has 24 hours on either side. The CPI release has ten. Compare rates or use matched windows when comparing the events.', '为什么两段高亮区间的宽度不同？', 'Base 公告前后各 24 小时，CPI 发布前后各 10 小时。跨事件比较时应使用发生率或等长窗口。'],
   ['How can 28 Polymarket mappings give 38 links?', 'Five shared mappings each apply to three chains. The links describe exposure to a question. They provide no evidence of a token sale.', '为什么 28 项 Polymarket 映射会产生 38 条连接？', '其中五项共同事件分别关联三条链。连接表示预测问题的适用范围，无法据此认定代币成交。'],
   ['Does strong one-hour autocorrelation guarantee that AR(1) wins?', 'On Pump.fun, the previous hour gives slightly lower forecast error than AR(1). Compare the errors on the held-out hours.', '一阶自相关高，就能保证 AR(1) 的预测最好吗？', '在 Pump.fun 上，用上一小时预测的误差略低于 AR(1)。请比较留出时段的预测误差。'],
   ['What does the pre-event placebo tell us?', 'A gap already appears before the Base notice. The result is sensitive to the comparison and cannot establish the causal effect of the notice.', '事前安慰剂检验告诉我们什么？', 'Base 公告前已经出现差距，结果对对照方式敏感。仅凭这一比较无法识别公告的因果效应。'],
   ['What changes when you lower the weekly cap?', 'Large issuers receive fewer eligible listings. This can lower concentration at the cost of coverage. Actual exposure and changes in issuer behaviour are unknown.', '调低每周上限会改变什么？', '高频发行地址可进入列表的项目减少。集中度可能下降，同时覆盖率也会降低。实际曝光及发行者的行为反应仍未知。']
  ]
 ];
 const lesson=lessons[fig-1][mode];
 if(lesson){$('exercise').textContent=lesson[lang?2:0];$('answer').textContent=lesson[lang?3:1]}
}
function previews() {
 const cc=clr;
 function path(d,i=0,w=2,o=1){return '<path d="'+d+'" fill="none" stroke="'+cc[i]+'" stroke-width="'+w+'" opacity="'+o+'" stroke-linejoin="round" stroke-linecap="round"/>'}
 function dot(x,y,r,i=0){return '<circle cx="'+x+'" cy="'+y+'" r="'+r+'" fill="'+cc[i]+'"/>'}
 const target=[];
 target.push([0,1,2].map((k,i)=>path('M8 26 Q30 26 48 '+(9+17*i)+' H119',i,1.7)+dot(119,9+17*i,3,i)+dot(48,9+17*i,3,i)).join('')+dot(8,26,4));
 target.push(path('M6 46 H129 M6 45V6',0,1,.4)+path('M9 42 Q54 41 77 30 T114 5 M8 6 Q14 38 113 44',1,2)+dot(77,30,3.6,0)+dot(114,5,3.6,1));
 const nd=[[7,26],[37,6],[42,44],[78,26],[109,7],[122,40]];
 target.push([[0,1],[0,2],[1,3],[1,2],[2,3],[3,4],[3,5],[4,5],[2,5]].map(([i,j])=>path('M'+nd[i]+' L'+nd[j],1,1.3,.6)).join('')+nd.map(([x,y],i)=>dot(x,y,i===3?6:3.5,i%3)).join(''));
 target.push([[12,9,12],[26,33,13],[39,18,6],[45,46,4]].map(([y,z,w],i)=>path('M10 '+y+' C72 '+y+' 55 '+z+' 121 '+z,i%3,w,.8)).join(''));
 target.push([0,1,2].map((i)=>{let xy=Array.from({length:30},(_,j)=>[5+j*4.2,16+i*14-([3,8,6,4,9,13,4,7,6,3,13,9,6,5,3][(j+6*i)%15]*.93)]);return path('M'+xy.join('L'),i,1.45,.91)}).join(''));
 target.push(path('M8 5 V46 H128',0,1,.5)+path('M12 43Q85 43 118 5',0,2.3)+dot(70,34,3.1,1)+dot(96,24,4,2)+dot(118,5,3.1,0));
 return target.map(svg=>'<svg aria-hidden="true" viewBox="0 0 134 52">'+svg+'</svg>');
}
const covers=previews();
function fillCover(){
 $('lDate').textContent=T('8–14 October 2026  ·  UTC','2026 年 10 月 8–14 日 · UTC');
 $('lTitle').innerHTML=T('How do token <em>markets form?</em>','代币市场<em>如何形成？</em>');
 $('lIntro').innerHTML=T('Follow <strong>367,373 launches</strong> across three blockchains. Explore who enters, how issuance concentrates and what changes around public events.','沿三条区块链追踪 <strong>367,373 次发行</strong>。观察谁进入市场、发行如何集中，以及公共事件前后的变化。');
 $('explore').firstChild.textContent=T('Explore the figures','探索六张图');
 $('trace').firstChild.textContent=T('Trace a trade','追踪一笔交易');
 $('atlasLabel').textContent=T('Six interactive figures','六张交互图');
 $('galleryScope').textContent=T('Five layers  /  Two panels  /  Temporal networks','五层数据 · 两个面板 · 时序网络');
 $('atlasLinks').innerHTML=fnames().map((f,j)=>'<button style="--col:'+clr[j%3]+'" data-idx="'+j+'"><span>0'+(j+1)+'</span><i aria-hidden="true">↗︎</i>'+covers[j]+'<b>'+f+'</b></button>').join('');
 bind($('atlasLinks'),j=>visit(j+1,0,true,true));
 $('cover').setAttribute('aria-label',T('Market Observatory','市场观测站'));
 $('atlasLinks').setAttribute('aria-label',T('Choose a figure','选择图片'));
}
let isHome=true,artMode=false,routeReady=false;
function chromeLabels(){
 document.documentElement.lang=lang?'zh':'en';
 $('lang').textContent=lang?'English':'中文';$('dataset').textContent=T('Dataset ↗','数据集 ↗');
 $('brand').lastElementChild.textContent=T('Market Observatory','市场观测站');
 $('expand').title=$('expand').ariaLabel=T('Full screen','全屏');
 $('goHome').textContent=T('← Overview','← 总览');
 $('chapterNo').textContent=T('Figure ','图 ')+fig+' / 6';
 $('artTab').textContent=T('Interactive figure','交互图');$('dataTab').textContent=T('3D & data','3D 与数据');
 $('original').textContent=T('Paper figure ↗','论文原图 ↗');
}
function showHome(push){
 isHome=true;artMode=false;$('inside').hidden=true;$('cover').hidden=false;
 $('art').replaceChildren();$('art').hidden=true;chromeLabels();fillCover();intro.set(true);
 if(routeReady)try{history[push?'pushState':'replaceState'](null,'','#home&lang='+(lang?'zh':'en'))}catch{}
 window.scrollTo(0,0);
}
function drawFeature(){
 if(isHome||!artMode||fig===4)return;
 let host=$('art');host.replaceChildren();
 if(fig<=3)earlyView(host,fig,mode);else if(fig===5)fiveView(host,fig,mode);else sixView(host,fig,mode);
}
let remembered=0;
new ResizeObserver(entries=>{
 const wide=entries[0].contentRect.width;
 if(wide>20&&Math.abs(wide-remembered)>1){remembered=wide;drawFeature()}
}).observe($('art'));
function artHeading(){
 const titles=[
 [T('Who opens the market?','谁开启市场？')],
 [T('How does a bonding curve set the price?','定价曲线如何决定价格？'),T('When did launches peak on each platform?','各平台哪一天发行最多？')],
 [T('Which payments belong to a trade?','哪些支付属于交易？'),T('What changes when trading moves?','交易迁移后会怎样？')],
 [view.question,view.question,view.question],
 [T('How quickly could we retrieve metadata?','多久能读到代币信息？'),T('How concentrated is issuance?','发行有多集中？'),T('Who returns to issue again?','哪些地址再次发行？'),T('When did reference markets fluctuate most?','参考市场何时波动最大？'),T('Who sustains the network?','谁维系发行网络？')],
 [T('What was public at launch?','发行时已公开哪些信息？'),T('Which rules and expectations might shape entry?','哪些规则和预期可能影响进入？'),T('Can past launches predict the next hour?','历史发行量能预测下一小时吗？'),T('What changed after the Base bridge notice?','Base 跨链桥公告后有何变化？'),T('Who gets a place in the discovery feed?','哪些发行能获得推荐机会？')]
 ];return titles[fig-1][mode];
}
function afterUpdate(){
 if(isHome)return;
 chromeLabels();$('chapterNo').textContent=T('Figure ','图 ')+fig+' / 6';
 $('artTab').setAttribute('aria-pressed',artMode);$('dataTab').setAttribute('aria-pressed',!artMode);
 $('original').href=$('figure').href;
 const special=artMode&&fig!==4;
 $('art').hidden=!special;document.querySelector('.panel').hidden=special;
 $('paperBtn').hidden=fig!==4||artMode;
 $('f6More').classList.toggle('worked',special);
 $('question').textContent=artMode?artHeading():view.question;
 if(special){artLesson();drawFeature();remembered=$('art').getBoundingClientRect().width-2}
 else {$('art').replaceChildren();draw()}
 let frag='#fig='+fig+'&mode='+mode+'&option='+opt+'&lang='+(lang?'zh':'en')+(artMode?'&view=figure':paperMode?'&view=paper':'');
 try{history.replaceState(null,'',frag)}catch{}
}
function visit(f,m,art,push=false){
 if(push)try{history.pushState(null,'','#fig='+f)}catch{}
 intro.set(false);isHome=false;$('cover').hidden=true;$('inside').hidden=false;
 fig=f;mode=m;opt=0;artMode=art;paperMode=art&&f===4;$('f6More').open=false;update();
 window.scrollTo(0,0);
}
function readPage(){
 let a=hash();lang=a.get('lang')==='zh';
 if(!a.has('fig')){showHome(false);return}
 let f=ix(a.get('fig'),6)||4,m=ix(a.get('mode'),modes()[f-1].length-1);
 visit(f,m,a.get('view')==='figure');opt=ix(a.get('option'),Math.max(0,scene().controls.length-1));
 if(!artMode)paperMode=f===4&&a.get('view')==='paper';
 update();
}
$('brand').onclick=$('goHome').onclick=()=>showHome(!isHome);
$('explore').onclick=()=>visit(1,0,true,true);
$('trace').onclick=()=>visit(3,0,true,true);
$('artTab').onclick=()=>visit(fig,mode,true);
$('dataTab').onclick=()=>visit(fig,mode,false);
$('lang').onclick=()=>{lang=!lang;if(isHome)showHome(false);else update(false)};
$('expand').onclick=async()=>{try{
 if(document.fullscreenElement)await document.exitFullscreen();else await document.documentElement.requestFullscreen()
 }catch{document.body.classList.toggle('focus-mode');$('expand').setAttribute('aria-pressed',document.body.classList.contains('focus-mode'))}};
$('expand').hidden=!document.fullscreenEnabled;
window.addEventListener('popstate',readPage);
readPage();routeReady=true;
