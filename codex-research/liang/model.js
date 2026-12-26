/* 六册研读 · 有出处的结构计算。浏览器、Node 共用。本模块不推断现实事件。 */
(function(global){
'use strict'
const G='甲乙丙丁戊己庚辛壬癸',Z='子丑寅卯辰巳午未申酉戌亥',E='木火土金水'
const cycle=Array.from({length:60},(_,i)=>G[i%10]+Z[i%12])
const H={子:'癸',丑:'己辛癸',寅:'甲丙戊',卯:'乙',辰:'乙戊癸',巳:'丙戊庚',午:'丁己',未:'乙丁己',申:'戊庚壬',酉:'辛',戌:'丁戊辛',亥:'壬甲'}
const three=['申子辰水','亥卯未木','寅午戌火','巳酉丑金'],season=['亥子丑水','寅卯辰木','巳午未火','申酉戌金']
const roles=['年柱','月柱','日柱','时柱','大运','流年','流月']
const clean=s=>String(s??'').replace(/[\s,，、/·]+/g,'')
const stem=s=>G.indexOf(s), branch=s=>Z.indexOf(s), element=s=>Math.floor(stem(s)/2)
const ok=s=>typeof s==='string'&&s.length===2&&stem(s[0])>=0&&branch(s[1])>=0
function start(g,z,month){
 if(!G.includes(g)||!Z.includes(z)||g.length!==1||z.length!==1)throw Error('起法需输入一干、一支')
 return G[(stem(g)*2+(month?2+(branch(z)+10)%12:branch(z)))%10]+z
}
function god(day,other){
 if(stem(day)<0||stem(other)<0||day.length!==1||other.length!==1)throw Error('十神需输入两个天干')
 return [['比肩','劫财'],['食神','伤官'],['偏财','正财'],['七杀','正官'],['偏印','正印']][(element(other)-element(day)+5)%5][(stem(day)+stem(other))%2]
}
function pair(a,b){
 if(!ok(a)||!ok(b))throw Error('两柱需分别有一干一支')
 const x=stem(a[0]),y=stem(b[0]),p=branch(a[1]),q=branch(b[1]),s=a[1]+b[1],rev=b[1]+a[1]
 const diff=(element(b[0])-element(a[0])+5)%5
 const heavenly=Math.abs(x-y)===5, join=(p+q)%12===1, clash=Math.abs(p-q)===6
 const tags=[],virtual=[]
 if(a===b)tags.push('同柱复见')
 if(x===y)tags.push('同干')
 if(heavenly)tags.push('干合')
 if(p===q)tags.push('同支')
 if(join)tags.push('六合')
 if(clash)tags.push('六冲')
 if((p+q)%12===7)tags.push('六害')
 if(p===q&&'辰午酉亥'.includes(a[1]))tags.push('自刑重支')
 if(['子卯','卯子'].includes(s))tags.push('子卯刑')
 const punish=['申寅','寅巳','巳申','戌未','未丑','丑戌']
 if(punish.includes(s)||punish.includes(rev))tags.push('刑序'+(punish.includes(s)?s:rev))
 if(heavenly&&join)tags.push('双合')
 if(clash&&[2,3].includes(diff))tags.push('干克支冲')
 if(clash&&x===y)tags.push('天比地冲')
 const halves=[]
 for(const t of three){
  if(p!==q&&t.includes(a[1])&&t.includes(b[1])){
   const missing=[...t.slice(0,3)].find(j=>!s.includes(j))
   if(missing!==t[1])halves.push('含中支 '+t.slice(0,3)+' 缺'+missing)
   else if(x===y)virtual.push({v:missing,why:'同干拱三合中支'})
  }
 }
 if(x===y&&[2,10].includes((q-p+12)%12))virtual.push({v:Z[((q-p+12)%12===2?p+1:q+1)%12],why:'同干隔一支'})
 // 文献旁注独立保存，不参与常规六合与双合判断。
 const readings=['卯申','申卯'].includes(s)?['卯申暗合候选']:[]
 return {a,b,readings,direction:x===y?'同干':['同五行','前生后','前克后','后克前','后生前'][diff],tags,halves,virtual}
}
function solve(o){
 const v=clean(o.pillars),more=['luck','year','month'].map(k=>clean(o[k]))
 if(v&&!/^(?:[甲乙丙丁戊己庚辛壬癸][子丑寅卯辰巳午未申酉戌亥]){4}$/.test(v))throw Error('四柱需按年、月、日、时输入八字。缺字和空圈请回原图核对。')
 if(more.some(p=>p&&!ok(p)))throw Error('大运、流年、流月每项只填一组干支，可以留空。')
 const vals=(v?v.match(/../g):['','','','']).concat(more)
 if(vals.filter(Boolean).length<2)throw Error('请填完整四柱，或至少填入两项运、年、月。')
 const warnings=[],test=[],nodes=[],edges=[],groups=[],hints=[],shadows=[]
 for(const [i,a]of vals.entries())if(a){
  if(!cycle.includes(a))warnings.push(roles[i]+a+'不在六十甲子内')
  const n={i,label:roles[i],v:a,hidden:H[a[1]],god:!v?'':i===2?'日主':god(v[4],a[0])}
  if(v){
   n.roots=vals.slice(0,4).map((q,j)=>H[q[1]].includes(a[0])?roles[j]:null).filter(Boolean)
   n.hiddenGod=[...n.hidden].map(t=>t+god(v[4],t))
  }
  nodes.push(n)
 }
 for(const [i,j,m] of [[0,1,true],[2,3,false],[5,6,true]])if(vals[i]&&vals[j]){
  let want=start(vals[i][0],vals[j][1],m)
  test.push({from:roles[i],key:roles[j],seen:vals[j],want})
  if(want!==vals[j])warnings.push(roles[j]+'原列'+vals[j]+'，按'+roles[i]+'反查得'+want)
 }
 for(const a of nodes)for(const b of nodes)if(a.i<b.i){
  let r=pair(a.v,b.v)
  edges.push({...r,i:a.i,j:b.i,left:a.label,right:b.label})
  for(const q of r.virtual)shadows.push({...q,from:a.label+'与'+b.label,seen:nodes.filter(n=>n.v[1]===q.v).map(n=>n.label),opposed:nodes.filter(n=>Math.abs(branch(n.v[1])-branch(q.v))===6).map(n=>n.label)})
 }
 for(const [list,kind]of [[three,'三合'],[season,'三会'],[['寅巳申','丑戌未'],'三刑'],[['辰戌丑未'],'四库']])for(const t of list){
  const k=kind==='四库'?t:t.slice(0,3)
  const members=[...k].map(z=>({z,at:nodes.filter(n=>n.v[1]===z).map(n=>n.label)}))
  if(members.filter(x=>x.at.length).length<2)continue
  const missing=members.filter(x=>!x.at.length).map(x=>x.z).join('')
  const natal=members.every(x=>x.at.some(a=>roles.slice(0,4).includes(a)))
  let status=!missing?(natal?'原局齐':'合看齐'):kind==='三合'&&missing!==k[1]?'半三合':'未齐'
  groups.push({kind,k,name:k+kind+(kind==='三合'||kind==='三会'?t[3]:''),members,missing,status})
 }
 const yy=edges.find(r=>r.i===5&&r.j===6)
 const special=!!yy&&yy.tags.some(t=>['干克支冲','双合','同柱复见'].includes(t))
 if(more[2]){
  if(special)hints.push({text:'岁月有特殊关系，按《大流年》先列此对。《讲堂》《法典》通常先看月运。《细批》还要查运或原局有无响应。',refs:['M225','M226','B344','F179','X338','X319']})
  else if(more[0])hints.push({text:'按《讲堂》《法典》的通常读法先列月运。由运月引出的暗支另列。',refs:['B343','B344','B348','F179']})
  if(!more[0])hints.push({text:'未给大运，无法按讲堂的月对运路径比较。',refs:['B344']})
  if(yy&&yy.a==='乙酉'&&yy.b==='己卯')hints.push({text:'留意印355的原文所指。书中另与甲申相较，并非把戊子写成双合对象。',refs:['F179','F180']})
  if(!more[1])hints.push({text:'未给流年，未检查月序。',refs:['J27','M38']})
 }
 if(shadows.length)hints.push({text:'候选暗支没有加入实支，不能借它自动补局。',refs:['A144','J208','B348']})
 if(warnings.length)hints.unshift({text:'以下仅展示原字之间的关系。有不合表项，不据此扩展推断。',refs:['J27','J29','M38','M39']})
 if(edges.some(t=>t.readings.length))hints.push({text:'《讲堂》用乙禄在卯、庚禄在申及乙庚合解释卯申暗合。此处列为作者用法的候选，和常规六合分开。若天干又相合，可对照《法典》的两处“双合”。',refs:['B356','B357','A163','A186','A254','F71','F180']})
 // 只调阅读顺序，不赋权。对象的编号和箭头方向保持不变。
 const rank=r=>r.j===6&&(r.i===4||r.i===5)?(r.i===(special?5:4)?2:1):0
 edges.sort((a,b)=>rank(b)-rank(a)||(b.j-a.j)||(b.i-a.i))
 return {nodes,edges,test,warnings,groups,hints,shadows}
}
const api={G,Z,H,cycle,roles,ok,god,start,pair,solve}
if(typeof module!=='undefined'&&module.exports)module.exports=api
else global.Liang=api
})(typeof window==='undefined'?globalThis:window)
