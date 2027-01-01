from design import *
def explorer():
    from html import escape
    tpl="""<!doctype html>
<html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>三平台的发行核心 | Figure 5a3</title>
<style>
*{box-sizing:border-box}body{margin:0;background:#f1f5f9;color:#152d48;font-family:Inter,Arial,"PingFang SC","Microsoft YaHei",sans-serif}main{max-width:1170px;margin:0 auto;background:white;min-height:100vh}
nav{background:white;position:sticky;top:0;z-index:5;padding:12px 2.2% 8px;border-bottom:1px solid #d3dfe8}header,#dlist,#mode,#toolbar{display:flex;align-items:center;gap:5px;flex-wrap:wrap}h1{font-size:19px;margin:0 0 0 1px;letter-spacing:-.25px}header{justify-content:space-between;margin-bottom:10px}
button{border:1px solid #d3dfe8;background:white;border-radius:6px;text-align:center;color:#274057;font:500 14px/1.2 inherit;font-size:14px;cursor:pointer;padding:7px 12px}
button:focus-visible,button:hover{background:#e9f4f6}button[aria-pressed=true]{background:#152d48;color:white;border-color:#152d48}
#toolbar{justify-content:space-between}#dlist span{font-size:13px;margin-right:5px;color:#455f77}
#desc{font-size:14px;line-height:1.65;margin-top:9px;padding:8px 12px;background:#f1f6fa;border-left:3px solid #00837c;font-variant-numeric:tabular-nums}
.wrap{overflow-x:auto}svg{width:100%;height:auto;display:block; min-width:780px}.address{cursor:crosshair}.address:focus-visible{outline:none;stroke:#152d48;stroke-width:2px}.tie{pointer-events:none}.address.faint{opacity:.09}.tie.faint{opacity:.035}.tie.lit{stroke-opacity:.9;stroke-width:1.65px}.address.lit{stroke:#152d48;stroke-width:1.2}.day{cursor:pointer}.day.active{fill:#006960;stroke:#52c6b3;stroke-width:2}text.day,text.day.active{fill:white;stroke:none;stroke-width:0}
section{font-size:14px;line-height:1.75;padding:15px 2.3% 23px;border-top:1px solid #d3dfe8}section p{margin:5px 0 12px}section h2{margin:0;font-size:16px}a{color:#006960}#follow{margin:0}#sum{font-size:13px;display:flex;gap:20px;flex-wrap:wrap}#sum strong{font-size:13px}
@media(max-width:730px){nav{position:static}button{padding:7px}#sum{gap:4px;display:block}#sum div{margin-top:3px}#dlist span{display:none}header{margin-bottom:8px}#desc{font-size:13px}}@media print{nav,section{display:none} .wrap{display:block!important;page-break-after:always}svg{min-width:0}.faint{opacity:1!important}}
</style>
<main>
<nav><header><h1>谁构成了发行网络的核心？</h1>
<div><button id="network" aria-pressed="true">整周网络与集中度</button> <button id="time" aria-pressed="false">逐时活动与核心更替</button></div></header>
<div id="toolbar"><div id="dlist"><span>2026 年 10 月 · UTC</span></div><div id="mode"><button data-mode="all" aria-pressed="true">全部地址</button><button data-mode="core">周核心</button><button data-mode="noncore">其余地址</button></div></div>
<div id="desc" aria-live="polite"></div></nav>
<div class="wrap" id="top">__ONE__</div><div class="wrap" id="follow" hidden>__TWO__</div>
<section><h2>怎样判定核心</h2>
<p>每个平台分别建图。一个登记地址在某个小时内至少发行一次，就连接到这个小时。反复删除连接数小于 k 的地址和小时，能保留非空网络的最大 k 决定最内层。深色方块标记日期，内圈彩色圆点代表周核心组，外圈灰点代表其余组。圆点只合并同属一层且活跃日期组合一致的地址，位置用于排版。发行份额按全部发行计，HHI 以万分制展示。地址角色由协议定义，不能据此识别自然人或推断共同控制。</p>
<h2>两种时间尺度</h2><p>第一页固定全周识别出的地址，观察每天的发行份额。第二页顶部每行是一条周核心地址的小时活动轨迹，中间每天用当天全部活跃地址重新识别核心。带宽表示相邻两天都在日核心内的地址数，不代表资金流动。识别整周核心使用了本周全部记录，不能回填为各日当时可知的预测特征。</p>
<h2>对照怎样读</h2><p>每个平台进行了两组各 99 次随机重连。全周交换保留每个地址的活跃小时总数，以及每小时活跃地址总数。仅在同日内交换，另外保留每个地址每天的活跃小时数。表内给出每组的最小值与最大值。这是敏感性检查，不能视为置信区间、因果效应或存在协调行为的证据。</p>
<p><a href="https://github.com/Global-Nomad-Nexus/Web3AI4IO-SD-Template/tree/379fa57b7a29d1a69693ab3b8d17f3943933acb8">发行登记数据 379fa57b</a>　<a href="https://networkx.org/documentation/stable/reference/algorithms/generated/networkx.algorithms.core.k_core.html">NetworkX k-core</a>　<a href="https://papers.nips.cc/paper_files/paper/2005/hash/b19aa25ff58940d974234b48391b9549-Abstract.html">Alvarez-Hamelin et al. (2005)</a>　<a href="https://doi.org/10.1145/1297332.1297338">Gionis et al. (2007)</a></p></section>
</main>
<script>
const plans=__STATS__,q=s=>document.querySelector(s),many=s=>[...document.querySelectorAll(s)],D=q('#desc'),N=many('.address,.tie'),dec=x=>Number(x).toLocaleString('en-US');
let day=-1,mode='all',pin=null,time=false;
function bt(b,on){b.setAttribute('aria-pressed',String(on))}
function datePattern(t){return t.split('').map((v,i)=>v=='1'?i+8:null).filter(Boolean).join('、')}
function summary(){
 if(time)return '上图按每个平台的周核心地址展开 168 小时。下图逐日重新建网。相邻两天共同留在核心的地址越多，连接带越宽。';
 if(day<0 && mode=='all')return '选择日期可同时查看三个平台。点选一个圆点，查看这一组的地址数、发行量和活跃日期。再次点选或按 Esc 取消。';
 return '<div id="sum">'+plans.map((p,j)=>{
 let r=day<0?p:p.daily[day],a=day<0?p.n:r.addresses,ca=day<0?p.n_core:r.weekly_core_active,cv=day<0?p.core_issues:r.weekly_core_launches,v=r.launches;
 let value=mode=='core'?cv:mode=='noncore'?v-cv:v,num=mode=='core'?ca:mode=='noncore'?a-ca:a;
 return '<div><strong style="color:'+['#006960','#58319E','#A04D00'][j]+'">'+p.name+'</strong>　'+dec(num)+' 个地址，'+dec(value)+' 次发行'+(mode=='all'?'，HHI '+(r.hhi*10000).toFixed(1):'，占 '+(100*value/v).toFixed(1)+'%')+'</div>';
 }).join('')+'</div>';
}
function draw(opt=null){
 const pick=opt||pin;
 N.forEach(n=>{
 let active=(mode=='all'||n.classList.contains(mode))&&(day<0||(n.classList.contains('tie')?Number(n.dataset.day)===day:n.dataset.pattern[day]=='1'));
 if(pick)active=pick.closest('g')==n.closest('g')&&pick.dataset.pattern==n.dataset.pattern&&pick.classList.contains('core')==n.classList.contains('core');
 n.classList.toggle('faint',!active);n.classList.toggle('lit',!!pick&&active);
 });
 many('.day').forEach(n=>n.classList.toggle('active',Number(n.dataset.id)==day));
 if(!pick){D.innerHTML=summary();D.style.borderColor='#00837c';return}
 const v=pick.dataset.v.split(',').map(Number),name=plans[+pick.closest('g').id.slice(-1)].name;
 D.style.borderColor=pick.getAttribute('fill');
 D.innerHTML='<b>'+name+' · '+(pick.classList.contains('core')?'周核心':'其他组')+'</b>　'+dec(pick.dataset.n)+' 个地址在 '+datePattern(pick.dataset.pattern)+' 日活跃，合计 '+dec(v.reduce((a,b)=>a+b,0))+' 次发行。逐日发行量为 '+v.map(dec).join(' / ')+'。';
}
function refresh(){pin=null;many('[data-nth]').forEach(b=>bt(b,Number(b.dataset.nth)==day));many('[data-mode]').forEach(b=>bt(b,b.dataset.mode===mode));draw()}
for(let i=-1;i<7;i++){let b=document.createElement('button');b.dataset.nth=i;b.innerText=i<0?'整周':String(8+i)+'日';b.onclick=()=>{day=i;refresh()};q('#dlist').appendChild(b)}
many('[data-mode]').forEach(b=>b.onclick=()=>{mode=b.dataset.mode;refresh()});
for(let j=0;j<3;j++)for(const tag of ['rect','text'])many('#net-'+j+' '+tag).forEach((e,i)=>{e.classList.add('day');e.dataset.id=i;e.onclick=()=>{day=day==i?-1:i;refresh()}});
many('.address').forEach(e=>{
 e.tabIndex=0;e.setAttribute('role','button');e.setAttribute('aria-label',plans[+e.closest('g').id.slice(-1)].name+' '+e.dataset.n+' 个地址，活跃于 '+datePattern(e.dataset.pattern)+' 日');
 e.onmouseenter=()=>{if(!pin&&!e.classList.contains('faint'))draw(e)};
 e.onmouseleave=()=>draw();e.onfocus=()=>draw(e);e.onblur=()=>draw();e.onclick=()=>{pin=pin===e?null:e;draw()};
 e.onkeydown=ev=>{if(ev.key=='Enter'||ev.key==' '){ev.preventDefault();e.onclick()}};
});
function select(t){time=t;q('#top').hidden=t;q('#follow').hidden=!t;q('#toolbar').style.display=t?'none':'flex';bt(q('#network'),!t);bt(q('#time'),t);day=-1;mode='all';refresh();window.scrollTo(0,0)}
q('#network').onclick=()=>select(false);q('#time').onclick=()=>select(true);document.onkeydown=e=>{if(e.key=='Escape'){day=-1;mode='all';refresh()}};refresh()
</script></html>"""
    trimmed=[{k:v for k,v in x.items() if k in ('n','name','core_issues','launches','daily','n_core')}for x in data]
    page=tpl.replace('__ONE__',(OUT/'Core-and-concentration.svg').read_text()).replace('__TWO__',(OUT/'Core-through-time.svg').read_text()).replace('__STATS__',json.dumps(trimmed))
    (OUT/'Web3AI4IO-5a3-Explorer.html').write_text(page)
if __name__=='__main__':explorer()

