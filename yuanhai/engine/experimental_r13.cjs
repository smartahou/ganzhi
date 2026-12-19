'use strict';
// R13a experimental, separate from strict Python engine. Input is paipan chart JSON, optional phase pillars with the same fields.
function infer(chart, phasePillars=[]) {
  // R13a experimental group-level hypotheses; no original judgments or case IDs.
  const order=["木","火","土","金","水"];
  const parent=e=>order[(order.indexOf(e)+4)%5];
  const ns=[];
  const add=(p,phase)=>{ns.push({stem:p.stem,element:p.stem_element,god:!phase&&p.stem_is_day_master?"日主":p.stem_ten_god,anchor:true,position:p.position,where:"stem"});
    for(const h of p.hidden)ns.push({stem:h.stem,element:h.element,god:h.ten_god,anchor:h.qi==="本气",position:p.position,where:"hidden"});};
  for(const p of chart.pillars)add(p,false);for(const p of phasePillars)add(p,true);
  const present=new Set(ns.map(n=>n.element)), anchors=new Set(ns.filter(n=>n.anchor).map(n=>n.element));
  const advance=a=>new Set([...a,...[...present].filter(e=>a.has(parent(e)))]);
  const one=advance(anchors);let fixed=anchors;
  for(let i=0;i<5;i++)fixed=advance(fixed);
  const activation={H1:anchors,H2:one,H3:fixed};
  const W=["正财","偏财"],I=["正印","偏印"],S=["食神","伤官"],B=["比肩","劫财"],D=["日主"];
  const relations=[["财生官",W,["正官"]],["财生杀",W,["偏官"]],["财克印",W,I],["印生身",I,D],["食神生财",["食神"],W],["伤官生财",["伤官"],W],["食伤制杀",S,["偏官"]],["官克身",["正官"],D],["杀攻身",["偏官"],D],["官生印",["正官"],I],["杀生印",["偏官"],I],["比劫分财",B,W],["比劫助身",B,D]];
  const models={};
  for(const [id,active] of Object.entries(activation)){
    const effects={};
    for(const [name,src,dst] of relations){
      const a=ns.filter(n=>src.includes(n.god)),b=ns.filter(n=>dst.includes(n.god));
      const exists=a.length>0&&b.length>0;
      const functional=exists&&a.some(n=>active.has(n.element));
      effects[name]={结构:exists,整体功能:!exists?"结构缺失":functional?"实验有效":"实验不足",具体载体:"欠定",程度:"欠定",吉凶:"欠定",源元素:[...new Set(a.map(n=>n.element))],目标元素:[...new Set(b.map(n=>n.element))]};
    }
    models[id]={激活:[...active],作用:effects};
  }
  const day=chart.day_master.element, month=chart.pillars[1].branch_element;
  const support=e=>e===day||e===parent(day);
  const external=ns.filter(n=>n.anchor&&n.god!=="日主");
  const strength=external.length&&support(month)&&external.every(n=>support(n.element))?"实验旺":external.length&&!support(month)&&external.every(n=>!support(n.element))?"实验弱":"欠定";
  const mg=chart.pillars[1].hidden.find(h=>h.qi==="本气")?.ten_god;
  const pattern=["正官","偏官","正财","偏财","正印","偏印","食神","伤官"].includes(mg)?mg:"欠定";
  return {性质:"假说；整体功能，不是逐边事实、作用程度或吉凶",基础:{日主:day,月令:month,存在:[...present],锚定:[...anchors]},旺衰:{结果:strength,依据:"X1 外部锚点一致性；混合态弃权，尚未反例验收"},格局:{试选:pattern,依据:"X2 月支本气单读；不排除其他格，不是成破",成破:"欠定"},模型:models,用神:"欠定",喜忌:"欠定",岁运:{输入:phasePillars.map(p=>p.ganzhi),限制:"只重算阶段激活；未建动态转移、冲合和历史状态"},最终结论:"欠定"};
}
module.exports={infer};
if(require.main===module){const fs=require('node:fs');const x=JSON.parse(fs.readFileSync(0,'utf8'));console.log(JSON.stringify(infer(x.chart||x,x.phasePillars||[]),null,2));}
