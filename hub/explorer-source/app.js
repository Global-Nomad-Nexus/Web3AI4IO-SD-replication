'use strict';
const D=__DATA__, $=id=>document.getElementById(id),G=$('repo').href,H=$('dataset').href;
const cn=['Solana','Base','BSC'],names=['Pump.fun','Clanker','Four.meme'],clr=['#4ce4c6','#bea4ff','#ffb36d'],dark=['#047c6b','#7352b5','#c66419'];
const nums=x=>Number(x).toLocaleString('en-US',{maximumFractionDigits:3}),sum=x=>x.reduce((a,b)=>a+b,0);
const hash=()=>new URLSearchParams(location.hash.slice(1));
let lang=hash().get('lang')==='zh',fig=4,mode=1,opt=0,vis=[true,true,true],flat=false,view,quiz=false;
const T=(a,b)=>lang?b:a, ix=(a,n)=>Math.max(0,Math.min(n,Math.trunc(Number(a))||0));
const buttons=(titles,v,fn)=>titles.map((s,i)=>'<button aria-pressed="'+(v===i)+'" class="'+(v===i?'active':'')+'" data-idx="'+i+'">'+s+'</button>').join('');
function bind(el,f){el.querySelectorAll('button').forEach(b=>b.onclick=()=>f(+b.dataset.idx))}
const modes=()=>[
 [T('Issuance routes','发行路径')],
 [T('Market design','市场设计'),T('Launch week','发行周')],
 [T('Trade evidence','交易证据'),T('Venue migration','交易场所迁移')],
 [T('Individual evolution','个体演化'),T('Collective organisation','集体组织'),T('Environmental change','环境变化')],
 [T('Computer science','计算机科学'),T('Economics','经济学'),T('Behavioural science','行为科学'),T('Finance','金融学'),T('Network science','网络科学')],
 [T('Measurement','测量'),T('Explanation','解释'),T('Prediction','预测'),T('Causal inference','因果推断'),T('Optimisation','优化')]];
const fnames=()=>T(['Issuance','Token life','Trade evidence','Three dimensions','Five disciplines','Five inquiries'],['发行机制','代币生命周期','交易证据','三个维度','五门学科','五种研究']);
const pths=['figures_1_2/source/fig1_issuance_mechanisms.pdf','figures_1_2/source/fig_token_lifecycle.pdf','current/source/inputs/address.pdf','figure4/Web3AI4IO-Figure-4.pdf','current/fig_reuse_gallery.pdf','current/fig_inquiry_examples.pdf'];
function bins(arr,k){let z=[];for(let i=0;i<arr.length;i+=k)z.push(sum(arr.slice(i,i+k)));return z}
let paperMode=false;
function scene(){
 const v={names:cn.slice(),labels:[],series:[],axis:'',tip:'',head:[],rows:[],units:'',question:'',metric:'',finding:'',text:'',limit:'',exp:'',ans:'',controls:[],src:'metadata/table_catalogue.csv',conf:'table-catalogue',kind:'ridge',common:false};
 const set=(q,n,title,body,limit,test,ans)=>Object.assign(v,{question:q,metric:n,finding:title,text:body,limit,exp:test,ans});
 const tab=(h,r)=>{v.head=h;v.rows=r};
 const src=(x,y)=>{v.src=x;v.conf=y};
 const count=T('Tokens','代币数'),day=T(['Day 1','Day 2','Day 3'],['第 1 天','第 2 天','第 3 天']);
 const bars=(series,labels,unit,lim)=>Object.assign(v,{series,labels,axis:unit,kind:'bars',common:true,ceiling:lim});
 const lines=(series,labels,unit)=>Object.assign(v,{series,labels,axis:unit,kind:'ridge'});
 function age(m){
  v.controls=T(['All qualifying trades','Exclude creation','Cumulative'],['全部合格成交','剔除创建交易','累计曾成交']);let k=['active','active_ex_creation','ever'][opt]||'active';
  if(m){v.controls=T(['Original venues','Include successors'],['原场所','含迁移池']);k=opt?'active':'launch_venue_active'}
  bars(D.map(d=>d[k]),day,T('TOKENS WITH A TRADE  /  70 PER CHAIN','有成交的代币  /  每链 70 个'),70);
  src('products/token_age.csv','token-age');
  tab([T('Chain','链'),...day],D.map((p,i)=>[cn[i],...p[k]]));
  if(fig===4&&opt!==2)tab([T('Chain','链'),T('At entry','创建时'),...T(['D1','D2','D3'],['日 1','日 2','日 3'])],D.map((p,i)=>[cn[i],p.creation,...p[k]]));
  set(m?T('What changes when trading moves?','交易迁移以后会怎样？'):T('Which tokens traded after market entry?','哪些代币在进入市场后仍有成交？'),
    m?(opt?'7 / 70':'4 / 70'):nums(sum(D.map(d=>d[k][0])))+' / 210',
    m?T('Solana tokens active on day three','Solana 第三天仍成交的代币'):opt===2?T('Tokens that had traded by 72 hours','72 小时内曾成交的代币'):T('Tokens with a trade on day one','首日有成交的代币'),
    m?T('Three completed curves led to verified successor pools. Following them adds two active tokens on day two and three on day three.','三条曲线迁移到已核实的后续交易池。追踪后续池，第二天增加两个活跃代币，第三天增加三个。'):opt===1?T('84 tokens traded outside the creation transaction on day one, 85 by 72 hours. The entry column is shown separately for comparison.','首日 84 个代币在创建交易之外成交，到 72 小时累计为 85 个。创建时的购买单列作对照。'):opt===2?T('All 168 tokens that traded within 72 hours had already traded on day one. The cumulative count hides a fall in daily activity.','72 小时内有成交的 168 个代币首日均已成交。累计数量掩盖了每日活跃度的下降。'):T('151 tokens had a purchase at creation. Of these, 67 traded again on day one. Another 17 first traded after creation. Each day spans 24 hours from launch.','151 个代币在创建时有购买，其中 67 个当天再次成交。另有 17 个在创建后首次成交。各日按发行后的连续 24 小时划分。'),
    T('Venue-specific indicators. The 210-token sample gives each platform equal weight.','指标只覆盖已核验场所。210 个代币的样本中，三平台等权。'),
    m?T('Toggle the successor pools. Which chain changes?','切换迁移池，哪条链受到影响？'):T('Change from all trades to cumulative activity. What does the flat series hide?','把每日成交切到累计曾成交，平坦的曲线隐藏了什么？'),
    m?T('Only Solana changes in this sample. The migration history supplies a different venue for the same token.','本样本中只有 Solana 变化。迁移记录把同一个代币连接到另一个场所。'):T('168 tokens traded in the first 24 hours. Only 14 traded on day two and ten on day three. The cumulative count stays at 168.','首日有 168 个代币成交，第二天只有 14 个，第三天只有 10 个。累计曾成交一直是 168。'));
 }
 function calendar(){
  v.controls=T(['Bridge notice','US inflation release'],['跨链桥公告','美国通胀发布']);let ev=opt?'cpi':'bridge',n=opt?10:24;
  const s=D.map(d=>bins(d[ev],60));lines(s,Array.from({length:n*2},(_,j)=>(j-n>0?'+':'')+(j-n)+' h'),T('LAUNCHES PER HOUR  /  EVENT TIME','每小时发行数  /  事件相对时间'));v.zero=n;
  let r=s.map((a,i)=>[cn[i],nums(sum(a.slice(0,n))),nums(sum(a.slice(n)))]);tab([T('Chain','链'),T('Prior ','前 ')+n+' h',T('Next ','后 ')+n+' h'],r);
  src('products/calendar_event.csv','calendar-event');
  set(T('What changed around the announcement?','公告前后，市场进入有何变化？'),opt?'39,096':'110,871',T('Launches in this event window','事件窗口内的发行量'),opt?T('14 October at 12:30 UTC. New launches rose on Solana and fell on Base and BSC. The release referred to September.','10 月 14 日 12:30 UTC 发布 9 月通胀数据。Solana 发行增加，Base 和 BSC 减少。'):T('9 October at 13:48 UTC. Base rose from 205 to 249 launches. BSC rose too, while Solana fell.','10 月 9 日 13:48 UTC。Base 从 205 增至 249，BSC 也增加，Solana 减少。'),
  T('Minute zero contains the disclosure. The comparison measures new entry. Exposure and causal effects remain open.','零分钟包含公告。这里只比较新发行，实际暴露和因果效应仍待识别。'),
  T('Would both comparison chains tell the same story about Base?','换一条对照链，关于 Base 的结论还一样吗？'),T('No. The trends differ. Check pre-event behaviour, possible spillovers and the affected service before selecting a control.','两条对照链的走势不同。选择对照要核查事件前走势、外溢和实际服务暴露。'));
 }
 function weekly(){
  v.controls=T(['Address–hour links','Launches'],['地址与小时连接','发行量']);const key=opt?'volume':'links';
  lines(D.map(d=>d[key]),D[0].volume.map((_,j)=>(8+Math.floor(j/24))+' Oct '+String(j%24).padStart(2,'0')+':00'),opt?T('LAUNCHES  /  UTC HOUR','发行量  /  UTC 小时'):T('ISSUING ADDRESSES  /  UTC HOUR','发行地址数  /  UTC 小时'));
  v.stride=24;
  tab([T('Chain','链'),T('Links','连接'),T('Launches','发行量'),'HHI'],D.map((d,i)=>[cn[i],nums(sum(d.links)),nums(sum(d.volume)),d.hhi.toFixed(5)]));
  src('products/temporal_hours.csv','temporal-networks');
  set(T('How concentrated is market entry?','市场进入集中在少数发行地址吗？'),opt?'367,373':'167,136',opt?T('Launches across three chains','三链发行总量'):T('Links between issuing addresses and hours','发行地址与小时之间的连接'),
  T('An address may issue many tokens in one hour. Compare links with launches. HHI sums squared weekly issuance shares by address. A higher value means greater concentration.','一个地址一小时可以多次发行。切换连接数与发行量，比较二者。HHI 是各地址一周发行份额的平方和，数值越高，发行越集中。'),
  T('100,111 platform–address pairs in 502 occupied hours. A role address can represent several people.','100,111 个平台与地址组合，502 个有发行的平台小时。一个地址可能代表多人。'),
  T('One address issues 100 tokens within one hour. What does it contribute to each series?','同一个地址一小时内发行 100 次，两条序列各增加多少？'),
  T('One link and 100 launches. Removing duplicate address–hour combinations changes the question from output to participation.','1 条连接，100 次发行。按地址和小时去重，可以从产出转向参与。'));
 }
 if(fig===1||fig===2&&mode===0){
 const ip=fig===1;v.kind='route';v.names=ip?['IPO','ICO',T('Platform','平台')]:cn;
 v.axis=T('ILLUSTRATION  /  ORDER OF STEPS','机制示意  /  步骤顺序');v.labels=T(['Entry','Allocation','Trade'],['进入','分配','交易']);
 v.series=ip?T([['Prospectus','Underwriting','Exchange'],['White paper','Token sale','Listing'],['Creation','Contract','Curve or pool']],[['招股书','承销','交易所'],['白皮书','代币销售','上市'],['创建','合约','曲线或池']]):T([['Creation','Curve','New pool'],['Creation','Pool','Same pool'],['Creation','Curve','New pool']],[['创建','曲线','迁移至池'],['创建','建池','原池交易'],['创建','曲线','迁移至池']]);
 tab([T('Route','路径'),v.labels[1],v.labels[2]],v.series.map((a,i)=>[v.names[i],a[1],a[2]]));
 set(ip?T('Who sets the rules of entry?','谁来制定进入规则？'):T('Where can the first trade occur?','第一笔交易发生在哪里？'),ip?'3':T('2 paths','2 条路径'),ip?T('Ways to bring an asset to market','发行资产的典型途径'):T('Bonding curve or initial pool','定价曲线或初始池'),
 ip?T('An offering can rely on an intermediary, a project sale or a contract that opens a market at creation. Select a route to trace it.','发行可借助中介、项目销售或在创建时开市的合约。点选路径可以逐一追踪。'):T('Pump.fun and Four.meme can move from a curve to a pool. Clanker opens a pool at creation. The token remains the unit of follow-up.','Pump.fun 与 Four.meme 可由曲线迁移至池，Clanker 创建时即建池。追踪单位始终是代币。'),
 T('Steps are schematic. Spacing does not measure time or probability.','流程图表示顺序，间距不表示时间或概率。'),
 ip?T('Why enrol every successful creation?','为什么纳入全部成功创建的代币？'):T('What happens if you stop watching at migration?','只追踪到迁移发生时会怎样？'),ip?T('Selecting only traded assets drops the markets that never attracted a trade.','仅纳入有成交的资产，会漏掉从未发生成交的市场。'):T('Trades in the next pool disappear from the original venue’s history. Open Figure 3 to test the difference.','后续池成交不会出现在原始场所的记录中。到图 3 检验这个差异。'));
 }else if(fig===2){
 bars(D.map(d=>d.days),D[0].days.map((_,j)=>8+j+' Oct'),T('DAILY LAUNCHES  /  UTC','每日发行  /  UTC'));v.common=false;
 tab([T('Chain','链'),T('Launches','发行量'),T('Addresses','地址')],D.map((d,i)=>[cn[i],nums(sum(d.days)),nums(d.active_any_day)]));
 src('products/entry_days.csv','entry-by-day');
 set(T('How many markets opened?','一共开了多少个市场？'),'367,373',T('Successful creations in seven days','七天内成功创建的代币'),T('Counts include tokens without later trades or usable metadata. Each chain contributes seven UTC dates.','不论之后是否成交、能否获取元数据，成功创建均纳入。每条链覆盖七个 UTC 日期。'),T('One protocol per chain. Chain and platform effects cannot be separated here.','每条链选一个平台，无法单独识别平台效应和链效应。'),T('Which denominator would you use for entry?','衡量进入时应该用什么分母？'),T('Begin with the complete creation registry, including entries that never trade.','从整个创建登记表开始，包括没有后续交易的代币。'));
 }else if(fig===3){if(mode===1)age(true);else{
  age(false);v.controls=T(['At creation','First day','Outside creation'],['创建交易内','首日全部','剔除创建交易']);const j=[0,1,2].map(i=>[D[i].creation,D[i].active[0],D[i].active_ex_creation[0]]);
  bars(j,v.controls,count,70);v.focus=opt;tab([T('Chain','链'),T('At issue','创建时'),T('Day 1','首日'),T('Outside','剔除后')],j.map((a,i)=>[cn[i],...a]));
  set(T('When does a transfer count as a trade?','转账在什么条件下才算成交？'),[151,168,84][opt]+' / 210',v.controls[opt],T('A qualifying swap needs the correct venue, a successful transaction and positive amounts for both assets. A deposit alone is insufficient.','有效成交要求场所匹配、交易成功且两种资产的数量都为正。单独存入流动性不构成成交。'),T('The groups overlap. Removing creation trades does not identify independent buyers.','分组有重叠。剔除创建交易仍不能识别独立买家。'),T('Why is 168 minus 151 different from 84?','为什么 168 减 151 并不等于 84？'),T('67 tokens traded both at creation and later that day. Counting each token once gives 151 + 84 − 67 = 168. Only 17 first traded after creation.','67 个代币在创建时和当天稍后均有成交。去重后为 151 + 84 − 67 = 168，其中只有 17 个在创建后首次成交。'));
 }}else if(fig===4){[()=>age(false),weekly,calendar][mode]()}
 else if(fig===5){
  src('examples/disciplines.csv','discipline-examples');
  if(mode===0){
   v.names=['Solana'];bars([[4197,4182,4181,4176]],['T0','24 h','48 h','72 h'],T('VALID METADATA RESPONSES','成功获取的元数据'),4668);
   tab([T('Age','年龄'),T('Valid','成功'),T('Failed','失败')],v.labels.map((t,i)=>[t,nums(v.series[0][i]),4668-v.series[0][i]]));
   set(T('When is token information visible?','何时能读到代币信息？'),'2,914 / 4,668',T('Usable initial responses by 60 seconds','60 秒内获得有效初始响应'),T('16,736 usable responses out of 18,672 scheduled checks. T0 follows initial decoding.','18,672 次计划检查中，16,736 次返回有效记录。T0 以首次解码为基准。'),T('A separate Solana subset. Retrieval latency includes the observation process.','独立的 Solana 子样本。观测过程也影响延迟。'),T('Does a failed request prove that a field was empty?','请求失败说明字段为空吗？'),T('No. An inaccessible record leaves its fields unobserved.','记录无法访问时，字段的状态未知。'));
   src('products/metadata_checkpoints.csv','metadata-checks');
  }else if(mode===3){
   v.names=[T('Minimum','最小值'),T('Maximum','最大值')];bars([[.72],[4.84]],['%'],T('DAILY REALISED VOLATILITY  /  %','每日已实现波动率  /  %'),5);
   tab([T('21 pair-days','21 个币对日'),T('Minimum','最小值'),T('Maximum','最大值')],[['SOL · ETH · BNB','0.72%','4.84%']]);
   set(T('What price risk surrounded entry?','市场进入时的价格风险怎样？'),'0.72–4.84%',T('Daily reference-market volatility','参考市场每日波动率'),T('Take the square root of the sum of 24 squared hourly log returns. The endpoints summarise 21 pair-days.','将 24 个小时的对数收益平方求和后开根号。这里显示 21 个币对日的两个端点。'),T('These pairs describe the background market. The tokens have their own execution prices.','这些币对反映背景市场。新代币有独立的执行价格。'),T('Can a trader observe today’s full volatility at noon?','中午可以观察到全天波动吗？'),T('Only closed intervals are available. Use the information set at the decision time.','只能使用已经结束的区间。应按决策时刻确定信息集。'));
  }else{
   const x=mode===1,y=mode===2;
   src(x?'products/concentration.csv':'products/participation.csv',x?'concentration':'weekly-participation');
   const vals=D.map(d=>x?[100*d.once/d.active_any_day,100*d.top1_volume/sum(d.volume)]:y?[100*d.active_multiple_days/d.active_any_day,100*d.active_all_days/d.active_any_day]:[100*d.mean_jaccard,100*d.all_days_share]);
   const lab=x?T(['One launch','Top 1% output'],['仅发行一次','前 1% 产出']):y?T(['Returned','All 7 dates'],['跨日返回','七天都在']):T(['Overlap','7-day output'],['相邻日重叠','七天活跃者产出']);
   bars(vals,lab,T('SHARE  /  %','占比 / %'),x?100:y?30:60);
   tab([T('Chain','链'),...lab],vals.map((r,i)=>[cn[i],...r.map(z=>z.toFixed(2)+'%')]));
   set(x?T('How concentrated is issuance?','发行有多集中？'):y?T('Which addresses return?','有多少地址再次出现？'):T('Does continuity mean concentration?','持续参与意味着集中吗？'),x?'2 / 275':y?'7,843':'57.33%',
   x?T('Base administrators behind most launches','Base 多数发行对应的管理员地址'):y?T('Solana addresses active on multiple dates','Solana 上跨日活跃的地址'):T('Base launches by three daily issuers','Base 三个每天活跃的地址贡献的发行占比'),
   x?T('The first column divides one-time issuers by all addresses. The second shows what share of launches the busiest 1% issued.','第一列为仅发行一次的地址占比。第二列为最活跃的 1% 地址贡献的发行占比。'):y?T('70 Base addresses and 385 BSC addresses appear on multiple dates. Late entrants had less time to return.','Base 和 BSC 分别有 70 和 385 个地址跨日出现。晚进入的地址能够返回的时间更短。'):T('BSC has the most overlap on successive dates. Yet addresses active all week account for just 4.39% of its launches.','BSC 相邻日的地址重叠率最高，但七天都出现的地址只贡献了 4.39% 的发行。'),
   T('These are recorded protocol roles. Human identities are unknown.','记录的是协议角色，无法识别背后的个人。'),T('Why might address and output shares differ?','为什么地址占比和产出占比会不同？'),T('Each address counts once. One prolific role can account for hundreds of launches.','一个地址只计一次，但同一角色可贡献数百次发行。'));
  }
 }else if(fig===6){
  if(mode===0)age(false);else if(mode===3)calendar();else if(mode===1){
   bars(D.map(d=>[100*d.fee_mentions/[70,29,22][D.indexOf(d)]]),['%'],T('FEE LANGUAGE  /  % OF RULE STATEMENTS','提及费用的规则占比'),60);
   tab([T('Chain','链'),T('Mentions','提及'),T('Rules','规则')],D.map((d,i)=>[cn[i],d.fee_mentions,[70,29,22][i]]));
   set(T('Could fee disclosures explain entry?','费用披露能解释进入差异吗？'),'44 / 121',T('Rule statements mentioning fees','提及费用的规则条目'),T('Read contracts and dated rules together. Disclosure frequency and the fees paid by traders measure different things.','结合合约与有日期的规则文本阅读。披露频率和交易者实际支付费用是两个指标。'),T('Document dates alone cannot establish activation.','文档日期无法证明规则启用时间。'),T('What must link a rule to a launch?','如何把规则与某次发行关联？'),T('The effective version, its scope and evidence of exposure.','需要有效版本、适用范围和实际暴露证据。'));
  }else if(mode===2){
   bars(D.map(d=>[d.earlier_share,d.later_share]),T(['Early','Later'],['早期','后期']),T('TRADE AT CREATION  /  %','创建时成交占比'),100);
   tab([T('Chain','链'),'8–11 Oct','12–14 Oct'],D.map((d,i)=>[cn[i],nums(d.earlier_share)+'%',d.later_share.toFixed(1)+'%']));
   set(T('Can early trading predict the next cohort?','早期成交能预测下一批代币吗？'),'40 → 30',T('Earlier and later tokens per platform','各平台的早期和后期样本量'),T('Use the first four dates to forecast the share with a trade at creation on the last three. Solana rose by 20 percentage points.','用前四日预测后三日的创建时成交率。Solana 的实际值高出 20 个百分点。'),T('One illustrative time split. Independent validation requires later cohorts.','单个时间切分仅作演示。独立验证需要更新的队列。'),T('Which platform fell below its forecast?','哪个平台低于预测？'),T('Four.meme fell from 77.5% to 60%.','Four.meme 从 77.5% 降至 60%。'));
  }else{
   v.kind='route';v.names=T(['Objective','Constraint','Test'],['目标','约束','验证']);
   v.series=T([['Participation','Fee choice','Response'],['Small order','Cost cap','Feasible?'],['History','Simulator','Validation']],[['参与','费率选择','响应'],['小额交易','成本上限','可行吗'],['历史','模拟器','验证']]);
   v.labels=T(['Specify','Model','Evaluate'],['定义','建模','评估']);v.axis=T('RESEARCH DESIGN  /  NO ESTIMATED POLICY','研究设计  /  无已估计政策');
   tab(T(['Input','Status'],['输入','状态']),T([['Entry counts','Observed'],['Order costs','Needed'],['Policy response','Needed']],[['发行量','已观测'],['订单成本','待补充'],['政策响应','待补充']]));
   set(T('What should a fee rule optimise?','收费规则应优化什么？'),T('Open','待研究'),T('A choice with distributional consequences','具有分配后果的选择'),T('Consider rewarding participation subject to a ceiling on the cost of a small order. Choose whose outcome matters.','例如，在小额订单成本上限内促进参与。需要先明确谁的结果最重要。'),T('No optimal fee or welfare effect was estimated.','尚未估计最优费率或福利影响。'),T('Why leave the cost ceiling blank?','为何把成本上限留空？'),T('It is a design choice. Evaluation needs order-level costs and a validated response model.','这是政策设计参数。评估需要逐笔订单成本和经过验证的响应模型。'));
  }
  if(mode===1||mode===2||mode===4)src('examples/inquiry.csv','inquiry-cases');
 }
 return v
}
function update(reset=true){
 if(reset){vis=[true,true,true];quiz=false;flat=false;resetPose()}
 const figlist=fnames();view=scene();
 if(fig!==4)paperMode=false;
 $('paperBtn').hidden=fig!==4;$('paperBtn').textContent=T('Paper view','论文视图');
 $('paperBtn').setAttribute('aria-pressed',paperMode);
 $('paper').hidden=!paperMode;$('plot').hidden=paperMode;$('flat').hidden=paperMode;
 const pane=$('paper').parentElement;
 pane.classList.toggle('printChart',paperMode);pane.classList.toggle('double',paperMode&&mode===2);
 if(paperMode)paperData(view);
 if(reset){$('paper').scrollTop=0;$('paper').scrollLeft=0}
 document.documentElement.lang=lang?'zh':'en';
 $('menu').innerHTML=buttons(figlist.map((x,i)=>'<i>0'+(i+1)+'</i>'+x),fig-1);bind($('menu'),i=>jump(i+1,i===3?1:0));
 $('modes').innerHTML='<span class="eyebrow subtag">'+T('Explore','探索')+'</span>'+buttons(modes()[fig-1],mode);bind($('modes'),i=>jump(fig,i));
 $('controls').innerHTML=(paperMode?'<span class="exploreLabel">'+T('Open in explorer','返回交互探索')+'</span>':'')+buttons(view.controls,paperMode?-1:opt);bind($('controls'),i=>{if(paperMode){paperMode=false;zoom=1}opt=i;update(false)});
 $('meta').innerHTML='<b>'+T('8–14 October 2026','2026 年 10 月 8–14 日')+'</b><br> '+T('UTC · 3 blockchains · 367,373 launches','UTC · 3 条链 · 367,373 次发行');
 $('super').textContent=T('Market formation   /   Figure ','市场形成   /   图 ')+fig+'  '+T('of 6','共 6 图');
 const markets=T(['Market entry','Market structure','Market dynamics'],['市场进入','市场结构','市场动态']);
 $('step').textContent=(fig===4?markets[mode]+' · ':'')+modes()[fig-1][mode];
 for(let k of ['question','metric','finding','axis'])$(k).textContent=view[k];
 $('summary').textContent=view.text;$('caution').textContent=view.limit;
 $('data').innerHTML='<table><thead><tr>'+view.head.map(h=>'<th>'+h+'</th>').join('')+'</tr></thead><tbody>'+view.rows.map((a,i)=>'<tr'+(paperMode&&!vis[i]?' class="dim"':'')+'>'+a.map((v,j)=>'<td>'+(j===0&&view.rows.length===3?'<span class="dot" style="background:'+dark[i]+'"></span>':'')+v+'</td>').join('')+'</tr>').join('')+'</tbody></table>';
 $('try').textContent=T('Classroom prompt','课堂思考');$('exercise').textContent=view.exp;$('answer').textContent=view.ans;answer();legend();
 $('layerTitle').textContent=T('How do five layers connect?','五层数据如何关联？');
 $('layers').innerHTML=T(['Token information · Anchor successful creations, native roles and metadata observations.','Token economics · Align closed intervals of reference prices and network activity.','Social sentiment · Record dated reports and announcements. Attitudes are unobserved.','Applications · Keep the platform, rule version and scope together.','Macroeconomic environment · Retain the reference period and publication time.'],['代币信息 · 锚定成功创建事件、协议角色及元数据检查。','代币经济 · 对齐已结束的参考价格与网络活动区间。','社会情绪 · 收集新闻与公告，未观测个体态度。','应用规则 · 保留平台、规则版本及适用范围。','宏观环境 · 区分统计参考期与公布时间。']).map((s,i)=>'<div class="layer"><strong>L'+(i+1)+'</strong>'+s+'</div>').join('');
 $('note').textContent=T('42 source tables · 511 fields · 19 distributed source files. The remaining 23 have provenance and reconstruction routes.','42 张来源表，511 个字段。19 张原表可分发，其余 23 张提供来源和重建路径。');
 $('lang').textContent=T('中文','English');$('reset').textContent=T('Reset','重置');
 $('fields').href=G+'/blob/main/hub/dataset/metadata/fields.csv';$('fields').textContent=T('Field dictionary ↗','字段字典 ↗');
 const network=fig===4&&mode===1;
 $('table').href=G+'/blob/main/hub/dataset/'+(network?'products/concentration.csv':view.src);$('table').textContent=network?'HHI ↗':T('Source ↗','数据来源 ↗');
 $('figure').href=G+'/blob/main/gallery/'+pths[fig-1];$('figure').textContent=T('Figure ','图 ')+fig+' ↗';
 $('export').title=T('Download all plotted series, including hidden ones','下载所有绘图序列，包括已隐藏的序列');
 $('hf').href=H+'/viewer/'+view.conf;$('hf').textContent=T('Dataset ↗','数据集 ↗');
 $('bottom').textContent=T('Web3AI4IO  /  Source-specific terms apply. Dataset links may require access.','Web3AI4IO  /  请遵循各来源条款。数据集页面可能需要访问权限。');
 $('next').textContent=fig===6?T('Start again ↗','重新开始 ↗'):T('Next · ','下一站 · ')+figlist[fig]+' →';
 $('plot').setAttribute('aria-label',view.question+' '+T('Drag or use arrow keys to rotate. Numerical summary alongside.','拖动或按方向键旋转。数值摘要见旁表。'));
 $('bubble').style.display='none';$('flat').textContent=flat?'3D':'2D';draw();
 try{history.replaceState(null,'','#fig='+fig+'&mode='+mode+'&option='+opt+'&lang='+(lang?'zh':'en')+(paperMode?'&view=paper':''))}catch{}
}
function jump(f,m){fig=f;mode=m;opt=0;update()}
function answer(){$('answer').hidden=!quiz;$('quizBtn').textContent=quiz?T('Hide answer −','收起答案 −'):T('Reveal answer +','查看答案 +')}
function legend(){
 $('legend').innerHTML=view.names.map((s,i)=>'<button data-idx="'+i+'" aria-pressed="'+vis[i]+'"><span class="dot" style="background:'+clr[i]+'"></span>'+s+'</button>').join('');
 bind($('legend'),i=>{if(vis[i]&&vis.slice(0,view.series.length).filter(Boolean).length===1)vis=[true,true,true];else vis[i]=!vis[i];if(paperMode){update(false);$('legend').children[i].focus({preventScroll:true})}else{legend();draw()}});
}
$('quizBtn').onclick=()=>{quiz=!quiz;answer()};$('lang').onclick=()=>{lang=!lang;update(false)};
$('next').onclick=e=>{e.preventDefault();jump(fig%6+1,fig===3?1:0);$('menu').scrollIntoView({block:'start'})};
$('export').onclick=()=>{
 let rows=[[T('Series','序列'),...view.labels],...view.series.map((r,i)=>[view.names[i],...r])];
 const csv=rows.map(r=>r.map(x=>'"'+String(x).replace(/"/g,'""')+'"').join(',')).join('\r\n');
 const a=document.createElement('a');a.download='web3ai4io-figure'+fig+'-'+mode+'-'+(paperMode?'paper':opt)+'.csv';a.href=URL.createObjectURL(new Blob(['\ufeff'+csv],{type:'text/csv;charset=utf-8'}));a.click();setTimeout(()=>URL.revokeObjectURL(a.href),1000);
};
const canvas=$('plot'),ctx=canvas.getContext('2d');
let yaw=-.26,pitch=.51,zoom=1,hits=[],drag=null;
function resetPose(){yaw=-.26;pitch=.51;zoom=1}
function draw(){
 if(!view)return;
 if(paperMode)return drawPaper();
 let w=canvas.clientWidth,h=canvas.clientHeight;if(w<10||h<10)return;
 let ratio=Math.min(2,window.devicePixelRatio||1);canvas.width=w*ratio;canvas.height=h*ratio;ctx.setTransform(ratio,0,0,ratio,0,0);hits=[];
 let narrow=w<540,small=narrow?10:12,kind=view.kind,n=view.series.length,L=view.series[0].length;
 let ang=flat?0:yaw,cs=Math.cos(ang),sn=Math.sin(ang),p=flat?0:pitch;
 let spanX=w*(narrow?.72:.76),spanZ=Math.min(w*.44,h*.79),alti=(kind==='route'?0:Math.min(h*.30,w*.20));
 let gap=n===1?0:spanZ/(n-1);
 if(kind==='route')spanX=w*.65;
 let rows=view.series.map((s,i)=>({a:s,i,z:gap*(i-(n-1)/2)})).filter(r=>vis[r.i]);
 let ticks=rows.map(r=>Math.max(...r.a.filter(v=>typeof v==='number'),1)),mx=view.ceiling||Math.max(1,...ticks);
 function proj(x,y,z,i){
  if(flat){
   let lane=(h-20)/n,base=lane*(i+.84)+6;
   return [w/2+x*zoom,kind==='route'?base-lane*.25:base-y/Math.max(1,alti)*lane*.6*zoom]
  }
  return [w*.50+(cs*x+sn*z)*zoom,h*.535+(alti*.38+Math.sin(p)*(cs*z-sn*x)-y*Math.cos(p))*zoom];
 }
 function path(a,col,fill=null,lw=1){ctx.beginPath();a.forEach((pt,i)=>i?ctx.lineTo(...pt):ctx.moveTo(...pt));if(fill){ctx.closePath();ctx.fillStyle=fill;ctx.fill()}if(col){ctx.strokeStyle=col;ctx.lineWidth=lw;ctx.stroke()}}
 function dot(x,y,r,c){ctx.beginPath();ctx.arc(x,y,r,0,Math.PI*2);ctx.fillStyle=c;ctx.fill()}
 function label(s,x,y,c='#b8d0d9',size=small,align='center',bold=0){
  ctx.font=(bold?'600 ':'400 ')+size+'px Arial, sans-serif';ctx.textAlign=align;ctx.textBaseline='middle';
  const bw=ctx.measureText(s).width;let a=align==='left'?0:align==='center'?bw/2:bw;
  ctx.fillStyle=c;ctx.fillText(s,Math.min(w-bw+a-3,Math.max(a+3,x)),Math.min(h-size/2-1,Math.max(size/2+1,y)))
 }
 const X=j=>L===1?0:spanX*(j/Math.max(1,L-1)-.5),grid='#58829345';
 if(!flat){
  for(let i=0;i<=12;i++){let u=i/12-.5;path([proj(-spanX/2,0,spanZ*u),proj(spanX/2,0,spanZ*u)],grid);path([proj(spanX*u,0,-spanZ/2),proj(spanX*u,0,spanZ/2)],grid)}
 }
 for(let item of rows){
  let {i,a,z}=item,c=clr[i],m=view.common?mx:Math.max(1,...a.filter(v=>typeof v==='number'));
  let P=(x,y=0,d=0)=>proj(x,y,z+d,i);let A=P(X(0)),B=P(X(L-1));
  let lstart=P(-spanX/2);path([lstart,P(spanX/2)],c+'77');
  if(kind!=='route'){
   label(view.names[i],lstart[0]-(narrow?4:11),lstart[1]-6,c,small,'right',1)
   if(!view.common)label('0–'+nums(m),lstart[0]-(narrow?4:11),lstart[1]+9,'#b8d1db',small-1,'right')
  }else label(view.names[i],lstart[0]-(narrow?10:22),lstart[1],c,small,'right',1)
  const Apts=a.map((x,j)=>P(X(j),kind==='route'?0:x*alti/m));
  if(kind==='ridge'){
   let fill=ctx.createLinearGradient(0,Math.min(...Apts.map(r=>r[1])),0,Math.max(A[1],B[1]));fill.addColorStop(0,c+'bf');fill.addColorStop(1,c+'0c');
   path([A,...Apts,B],null,fill);
   for(let j=0;j<L;j++)path([P(X(j)),Apts[j]],c+(j%6===0?'84':'41'),null,L<60?1.7:1);
   path(Apts,c,null,narrow?1.55:1.85);
   if(view.zero){
    let j=view.zero;ctx.setLineDash([3,4]);path([P(X(j)),P(X(j),alti*1.08)],'#fff');ctx.setLineDash([]);let pt=P(X(j),alti*1.08);label('0 h',pt[0],pt[1]-7,'#fff',small-1)
   }
   const k=a.indexOf(Math.max(...a)),pt=Apts[k];dot(...pt,5,c+'30');dot(...pt,2.8,'white');
   if(!narrow||flat)label(nums(a[k]),pt[0],pt[1]-12,'#f2fafb',small,'center',1);
  }else if(kind==='route'){
   for(let j=0;j<L;j++){
    let [x,y]=Apts[j];dot(x,y,narrow?10:15,c+'23');dot(x,y,narrow?5:7,c);dot(x,y,2.1,'#102834');
    if(j<L-1){let [x1,y1]=Apts[j+1];const t=Math.atan2(y1-y,x1-x);ctx.save();ctx.translate((x+x1)/2,(y+y1)/2);ctx.rotate(t);path([[-3,-4],[2,0],[-3,4]],c,null,2);ctx.restore()}
    label(a[j],x,y+(narrow?18:23),'#f0fbff',narrow?10:13,'center',1)
   }
  }else{
   for(let j=0;j<L;j++){
    let y=a[j]*alti/m,b=X(j),k=Math.min(L===1?50:36,spanX/(L+1)*.25),d=flat?0:k*.48;
    let b0=P(b-k),b1=P(b+k),u0=P(b-k,y),u1=P(b+k,y),u2=P(b+k,y,-d),u3=P(b-k,y,-d);
    ctx.save();ctx.globalAlpha=view.focus===undefined||view.focus===j?1:.39;
    const fill=ctx.createLinearGradient(0,u0[1],0,b0[1]+.1);fill.addColorStop(0,c+'e0');fill.addColorStop(1,c+'55');
    path([b0,b1,u1,u0],c+'99',fill);
    if(!flat){path([b1,P(b+k,0,-d),u2,u1],c+'7f',c+'41');path([u0,u1,u2,u3],c,c)}
    ctx.restore();let [x0,y0]=Apts[j];
    if(!narrow||L<5||flat)label(nums(+a[j].toFixed(2)),x0,y0-(flat?8:d+9),'#ffffff',small,'center',1)
   }
  }
  Apts.forEach(([x,y],j)=>hits.push({x,y,i,j,b:P(X(j))[1]}));
  if(kind!=='route'&&(i===rows.at(-1).i||flat)){
   let times=kind==='bars'?a.map((_,j)=>j):view.zero?[0,Math.floor(view.zero*.5),view.zero,Math.floor(view.zero*1.5),L-1]:[0,24,48,72,96,120,144];
   times.forEach((j,k)=>{let pos=P(X(j)),s=view.stride?(8+j/24)+' Oct':view.labels[j];if(narrow&&times.length>4&&k%2!==0)return;if(L>1||kind!=='bars')label(s,pos[0],pos[1]+(flat?10:17),'#cadce3',narrow?9.5:small)})
  }
 }
 const foot=kind==='route'?T('Sequence only','流程示意'):view.common?T('Common scale','统一尺度')+' 0–'+nums(mx):T('Scale fitted to each chain','各链单独缩放');
 $('scale').textContent=foot+'   ·   '+T('Drag to rotate. Point to inspect. Toggle a series below.','拖动旋转，悬停看数据，点下方图例切换序列。');
}
function inspect(e){
 const r=canvas.getBoundingClientRect(),x=e.clientX-r.left,y=e.clientY-r.top;
 let pick,best=35;
 for(const v of hits){
  let yd=y<Math.min(v.y,v.b)?Math.min(v.y,v.b)-y:Math.max(0,y-Math.max(v.y,v.b));
  let d=Math.hypot(v.x-x,yd)+Math.abs(y-v.y)*.12;
  if(d<best){best=d;pick=v}
 }
 let b=$('bubble');if(!pick){b.style.display='none';return}
 let a=view.series[pick.i][pick.j];b.innerHTML=view.names[pick.i]+' · '+view.labels[pick.j]+'<br><b>'+(typeof a==='number'?nums(a):a)+'</b>';b.style.display='block';b.style.left=Math.max(2,Math.min(x+13,r.width-b.offsetWidth-5))+'px';b.style.top=Math.max(3,y-b.offsetHeight-10)+'px';
}
canvas.onpointerdown=e=>{drag={x:e.clientX,y:e.clientY,a:yaw,b:pitch};canvas.setPointerCapture(e.pointerId)};
function turn(a,b){yaw=Math.max(-.65,Math.min(.65,a));pitch=Math.max(.22,Math.min(1.02,b));$('bubble').style.display='none';draw()}
canvas.onpointermove=e=>{if(!drag)return inspect(e);if(!flat)turn(drag.a+(e.clientX-drag.x)*.004,drag.b+(e.clientY-drag.y)*.004)};
canvas.onpointerup=e=>{if(drag&&Math.hypot(e.clientX-drag.x,e.clientY-drag.y)<6)inspect(e);drag=null};canvas.onpointercancel=()=>drag=null;
canvas.onpointerleave=()=>{$('bubble').style.display='none'};
canvas.onkeydown=e=>{if(e.key.startsWith('Arrow')){e.preventDefault();if(flat){flat=false;$('flat').textContent='2D'}turn(yaw+(e.key==='ArrowRight'?.08:e.key==='ArrowLeft'?-.08:0),pitch+(e.key==='ArrowDown'?.07:e.key==='ArrowUp'?-.07:0))}};
$('zoomIn').onclick=()=>{zoom=Math.min(1.55,zoom+.09);draw()};$('zoomOut').onclick=()=>{zoom=Math.max(.6,zoom-.09);draw()};
$('flat').onclick=()=>{flat=!flat;zoom=1;$('flat').textContent=flat?'3D':'2D';draw()};$('reset').onclick=()=>update(true);
// Figure 4. All aggregates use the same in-memory series as the explorer.
$('paperBtn').onclick=()=>{paperMode=!paperMode;zoom=1;update(false)};
const visibleChains=()=>[0,1,2].filter(i=>vis[i]);
const deltaLabel=n=>(n<0?'−':n>0?'+':'')+Math.abs(n).toFixed(1)+'%';
const eventLabels=()=>T(['Bridge notice','US inflation release'],['跨链桥公告','美国通胀发布']);
function paperData(v){
 const chosen=visibleChains(),chain=T('Chain','链');
 v.axis=['4b  ·  '+T('Token-age panel','代币年龄面板'),'4c  ·  '+T('Temporal networks','时序网络'),'4d  ·  '+T('Calendar-event panel','日历事件面板')][mode];
 if(mode===0){
  // The union is all qualifying activity in [0,24 h). Recover the intersection.
  v.series=D.map(d=>{
   const a=d.creation,b=d.active_ex_creation[0],u=d.active[0],both=a+b-u;
   return [both,a-both,b-both,70-u];
  });
  v.labels=T(['Both','Creation only','Later only','Neither'],['两者都有','仅创建时','仅创建后','都没有']);
  v.head=[chain,...T(['Both','Entry only','Later only','Neither'],['都有','仅创建时','仅创建后','都无'])];
  v.rows=v.series.map((r,i)=>[cn[i],...r]);
  const [both,first,later]=v.labels.map((_,j)=>sum(chosen.map(i=>v.series[i][j])));
  v.metric=both+' / '+(first+both);
  v.finding=T('Tokens bought at creation that traded again on day one','创建时有购买的代币中首日再次成交的数量');
  v.text=T('Of '+(first+both)+' tokens bought at creation, '+both+' traded in another transaction within 24 hours of launch. Another '+later+' first traded after creation. Ribbon width counts tokens.','创建时有购买的 '+(first+both)+' 个代币中，'+both+' 个在发行后 24 小时内另有成交。另有 '+later+' 个首次成交出现在创建交易之后。带宽表示代币数。');
 }else if(mode===1){
  v.labels=[T('Launch share of seven-day issuers (%)','连续七日发行的地址所占发行份额 (%)'),...v.labels.map(s=>s+' UTC')];
  v.series=D.map(d=>[100*d.all_days_share,...d.links]);
  v.metric=nums(sum(chosen.map(i=>sum(D[i].links))));
  v.finding=T('Address–hour links in view','当前显示的地址与小时连接数');
  v.text=T('Each profile counts distinct issuing addresses per hour on its own scale. The ring shows the share of launches from addresses that issued on all seven UTC dates. HHI sums squared weekly issuance shares by address.','各链逐小时统计不同发行地址数，纵轴尺度独立。圆环表示七个 UTC 日期每天都有发行的地址所占的发行份额。HHI 为各地址周发行份额的平方和。');
 }else{
  v.labels=eventLabels().flatMap(e=>T([' before',' after',' change (%)'],[' 前',' 后',' 变化 (%)']).map(s=>e+s));
  v.series=D.map(d=>[d.bridge,d.cpi].flatMap(a=>{
   const n=a.length/2,x=sum(a.slice(0,n)),y=sum(a.slice(n));
   return [x,y,100*(y-x)/x];
  }));
  v.head=[chain,...eventLabels()];v.rows=v.series.map((r,i)=>[cn[i],deltaLabel(r[2]),deltaLabel(r[5])]);
  v.metric=nums(sum(chosen.map(i=>D[i].bridge.length+D[i].cpi.length)));
  v.finding=T('Platform-minutes in view','当前显示的平台分钟数');
  v.text=T('Compare launches in equal windows before and after each announcement. Each percentage divides the change by the earlier count. The bridge notice uses 24 hours per side and the US inflation release uses 10.','分别比较公告前后等长窗口的发行数，以公告前发行数为分母计算变化率。跨链桥公告前后各 24 小时，美国通胀发布前后各 10 小时。');
 }
}
function drawPaper(){
 const host=$('paper'),W=host.clientWidth,H=host.clientHeight,small=W<560,selected=visibleChains();
 if(W<100||H<100)return;
 $('bubble').style.display='none';
 const white='#f1f8fb',pale='#c0d6e1',grid='#406071',base='#0b2334',f=small?11:13;
 const text=(x,y,str,size=f,col=white,a='start',wt=500)=>`<text x="${x}" y="${y}" fill="${col}" text-anchor="${a}" font-size="${size}" font-weight="${wt}">${str}</text>`;
 const rule=(x,y,X,Y,c=grid,w=1)=>`<path d="M${x},${y}L${X},${Y}" stroke="${c}" stroke-width="${w}"/>`;
 const item=(tip,body)=>`<g role="img" tabindex="0" aria-label="${tip}" data-tip="${tip}">${body}</g>`;
 let s='';
 if(mode===0){
  const n=selected.length*70,[a,b,c,d]=view.labels.map((_,j)=>sum(selected.map(i=>view.series[i][j])));
  const left=small?53:W*.15,right=W-left,gap=32,top=70,k=(H-top-gap-38)/n;
  const yes=T('Yes','有'),no=T('No','无'),C=['#85deff','#f6ca77'],pad=small?12:24;
  s+=text(pad,29,T('Purchase at creation','创建时有无购买'),f+1,white,'start',700)+text(W-pad,29,T('Trade after creation','创建后有无成交'),f+1,white,'end',700);
  s+=text(pad,48,n+T(' tokens',' 个代币'),f,pale)+text(W-pad,48,T('First 24 hours','发行后首个 24 小时'),f,pale,'end');
  const left2=top+(a+b)*k+gap,right2=top+(a+c)*k+gap;
  s+='<g class="ribbons">';
  const lineNames=T(['Both','Creation purchase only','Later trade only','Neither'],['两者都有','仅创建时有购买','仅创建后有成交','两者都没有']);
  [a,b,c,d].forEach((v,j)=>{
   if(!v)return;
   const y=[top,top+a*k,left2,left2+c*k][j],Y=[top,right2,top+a*k,right2+b*k][j],h=v*k;
   const x=left,X=right,m=W/2,fill=C[j%2];
   const path=`M${x} ${y} C${m} ${y},${m} ${Y},${X} ${Y}v${h} C${m} ${Y+h},${m} ${y+h},${x} ${y+h}Z`;
   // Place counts near the source, away from the crossing of the bands.
   const pos=x+(small?18:32),cy=y+h/2;
   s+=item(lineNames[j]+' · '+v+' / '+n,`<path class="mark" d="${path}" stroke="${fill}" stroke-opacity=".85" fill="${fill}" fill-opacity=".58"/><rect x="${pos-14}" y="${cy-10}" width="28" height="20" rx="5" fill="${base}"/>`+text(pos,cy+4,v,12,fill,'middle',700));
  });
  s+='</g>';
  [[left,top,a+b,yes],[left,left2,c+d,no],[right,top,a+c,yes],[right,right2,b+d,no]].forEach(([x,y,v,l],j)=>{
   const align=j<2?'end':'start',xx=x+(j<2?-10:10),col=j<2?white:C[j%2],cy=y+v*k/2;
   s+=rule(x,y,x,y+v*k,col,7)+text(xx,cy-5,l,f,col,align)+text(xx,cy+14,v,f+4,col,align,700);
  });
  s+=text(W/2,H-10,T('Each token follows one path.','每个代币只属于一条路径。'),f,pale,'middle');
 }else if(mode===1){
  const l=small?14:24,right=W-(small?106:W*.24),cx=(right+W)/2,mid=(right+l)/2;
  const row=(H-90)/selected.length,top=50,dx=(right-l)/168,r=Math.min(row*.34,(W-right)*.37,54);
  s+=text(l,25,T('Issuing addresses / hour','每小时发行地址数'),f+1,white,'start',700)+text(cx,25,T('Launch share','发行份额'),f+1,white,'middle',700);
  s+=text(l,43,T('Separate scales','各链独立刻度'),f,pale)+text(cx,43,T('7-day issuers','连续七日发行者'),f,pale,'middle');
  for(let j=0;j<=7;j++){
   const x=l+j*dx*24;
   s+=rule(x,top+26,x,H-36);
   if(j<7)s+=text(x+12*dx,H-24,j+8,f,pale,'middle');
  }
  s+=text(mid,H-8,T('October 2026 · UTC','2026 年 10 月 · UTC'),f,pale,'middle');
  selected.forEach((i,j)=>{
   const d=D[i],a=d.links,hi=Math.max(...a),bottom=top+(j+1)*row-3,cy=bottom-row*.415,h=row-33,c=clr[i];
   const path=a.map((v,t)=>(t?'L':'M')+(l+(t+.5)*dx).toFixed(2)+','+(bottom-v*h/hi).toFixed(2)).join('');
   s+=`<defs><linearGradient id="r${i}" x2="0" y2="1"><stop stop-color="${c}" stop-opacity=".65"/><stop offset="1" stop-color="${c}" stop-opacity=".07"/></linearGradient></defs>`;
   s+=rule(l,bottom,right,bottom)+`<path d="${path}L${right},${bottom}H${l}Z" fill="url(#r${i})"/><path d="${path}" stroke="${c}" stroke-width="1.5" fill="none" stroke-linejoin="round"/>`;
   s+=text(l,bottom-row+22,cn[i],f+1,c,'start',700)+text(right,bottom-row+22,'0 – '+nums(hi),f,pale,'end');
   s+=`<rect data-tip="${cn[i]}" data-hour="${i}" tabindex="0" role="slider" aria-label="${cn[i]} UTC" aria-valuemin="0" aria-valuemax="167" aria-valuenow="0" x="${l}" y="${bottom-h}" width="${right-l}" height="${h}" fill="transparent"/><line pointer-events="none" id="cursor${i}" y1="${bottom-h}" y2="${bottom}" stroke="white" visibility="hidden"/>`;
   const part=d.all_days_share,tip=cn[i]+' · '+nums(d.active_all_days)+T(' seven-day issuers',' 个连续七日发行的地址')+' · '+nums(d.all_days_launches)+' / '+nums(sum(d.volume))+T(' launches',' 次发行');
   s+=item(tip,`<circle cx="${cx}" cy="${cy}" r="${r}" stroke="#335060" fill="${base}" stroke-width="8"/><circle class="mark" cx="${cx}" cy="${cy}" r="${r}" stroke="${c}" stroke-width="8" fill="none" pathLength="100" stroke-dasharray="${100*part} 100" transform="rotate(-90 ${cx} ${cy})"/>`+text(cx,cy+5,(100*part).toFixed(2)+'%',f+1,c,'middle',700));
  });
 }else{
  const inset=small?14:24,slot=small?W:W/2,h=small?H/2:H;
  eventLabels().forEach((ev,e)=>{
   const x=(small?0:e*slot)+inset,y=small?e*h:0,l=x+(small?53:61),right=x+slot-2*inset-20,unit=(right-l)/80,zero=l+20*unit,top=y+69,bt=y+h-38;
   if(e)s+=small?rule(inset,y,W-inset,y):rule(slot,18,slot,H-19);
   s+=text(x,y+24,ev,f+2,white,'start',700)+text(x,y+44,(e?'14 Oct · 12:30':'9 Oct · 13:48')+' UTC  ·  ±'+(e?10:24)+' h',f,pale);
   for(let t=-20;t<=60;t+=20){
    const X=zero+t*unit;
    s+=rule(X,top-6,X,bt,t===0?'#b1cbd5':grid,t===0?1.6:1)+text(X,bt+19,(t<0?'−20':t>0?'+'+t:'0')+'%',f-1,pale,'middle');
   }
   selected.forEach((i,j)=>{
    const [a,b,p]=view.series[i].slice(e*3),X=zero+p*unit,Y=top+(j+.5)*(bt-top)/selected.length,c=clr[i],str=deltaLabel(p);
    const details=nums(a)+' → '+nums(b);
    s+=item(cn[i]+' · '+ev+' · '+details+' ('+str+')',text(x,Y+4,cn[i],f,c,'start',700)+rule(zero,Y,X,Y,c,3)+`<circle class="mark" cx="${X}" cy="${Y}" r="5" fill="${c}" stroke="${base}" stroke-width="1.5"/>`+text(p>40?X-8:Math.max(X,zero)+9,Y-6,str,f+1,white,p>40?'end':'start',700)+text(l,Y+18,details,f,pale));
   });
  });
 }
 host.innerHTML=`<svg xmlns="http://www.w3.org/2000/svg" width="${W*zoom}" height="${H*zoom}" viewBox="0 0 ${W} ${H}" role="group" aria-label="${view.axis}"><title>${view.question}</title>${s}</svg>`;
 $('scale').textContent=[T('Band width = tokens','带宽表示代币数'),T('Scale 0 to each chain’s hourly peak','各链纵轴从零至该链每小时最大值'),T('Change in launches = (after − before) / before','发行变化率 =（后 − 前）/ 前')][mode]+T(' · Inspect marks or filter chains below.',' · 悬停或轻点图形查看，点下方图例筛选链。');
}
function clearPaperTip(){
 $('bubble').style.display='none';
 $('paper').querySelectorAll('line').forEach(x=>x.setAttribute('visibility','hidden'));
}
function inspectPaper(e){
 const mark=e.target.closest('[data-tip]');clearPaperTip();if(!mark)return;
 const r=mark.getBoundingClientRect(),host=$('paper').getBoundingClientRect(),box=$('bubble');
 let x=e.clientX??r.left+r.width/2,y=e.clientY??r.top+r.height/2,tip=mark.dataset.tip;
 if(mark.hasAttribute('data-hour')){
  const i=+mark.dataset.hour,c=$('cursor'+i),h=ix(e.clientX===undefined?mark.getAttribute('aria-valuenow'):168*(x-r.left)/r.width,167);
  const pos=+mark.getAttribute('x')+(h+.5)*mark.getAttribute('width')/168;
  c.setAttribute('x1',pos);c.setAttribute('x2',pos);c.setAttribute('visibility','visible');
  tip+=' · '+view.labels[h+1]+' · '+nums(D[i].links[h])+T(' addresses',' 个地址');
  mark.setAttribute('aria-valuenow',h);mark.setAttribute('aria-valuetext',tip);
  x=r.left+(h+.5)*r.width/168;y=r.top;
 }
 box.textContent=tip;box.style.display='block';
 box.style.left=Math.max(2,Math.min(x-host.left+8,host.width-box.offsetWidth-6))+'px';
 box.style.top=Math.max(3,Math.min(y-host.top-box.offsetHeight-9,host.height-box.offsetHeight-3))+'px';
}
const paperHost=$('paper');
paperHost.onpointermove=paperHost.onpointerdown=inspectPaper;
paperHost.addEventListener("focusin",inspectPaper);
paperHost.onpointerleave=paperHost.onscroll=clearPaperTip;
paperHost.addEventListener("focusout",clearPaperTip);
paperHost.onkeydown=e=>{
 if(e.key==='Escape')clearPaperTip();
 if(!e.target.hasAttribute('data-hour'))return;
 const v=+e.target.getAttribute('aria-valuenow'),next={ArrowLeft:v-1,ArrowDown:v-1,ArrowUp:v+1,ArrowRight:v+1,Home:0,End:167}[e.key];
 if(next!==undefined){e.preventDefault();e.target.setAttribute('aria-valuenow',ix(next,167));inspectPaper(e)}
};

fig=ix(hash().get('fig'),6)||4;mode=hash().has('mode')?ix(hash().get('mode'),modes()[fig-1].length-1):fig===4?1:0;
opt=ix(hash().get('option'),Math.max(0,scene().controls.length-1));paperMode=fig===4&&hash().get('view')==='paper';update();new ResizeObserver(()=>draw()).observe(canvas.parentElement);
