'use strict'
const fs=require('node:fs'),assert=require('node:assert/strict'),L=require('./model.js'),home=__dirname+'/'
const D=JSON.parse(fs.readFileSync(home+'总库.json','utf8')),out={}
const stat=(key,f)=>{f();out[key]=(out[key]||0)+1}
assert.deepEqual(L.H,D.hidden)
// 连续节月的一柱周期，起点为大运同柱。前后六步的克向与先后不可拆为两份证据。
for (const [i,luck] of L.cycle.entries()) stat('phase60',()=>{
 const offsets=[]
 for(let t=-29;t<=30;t++){
  const r=L.pair(luck,L.cycle[(i+t+60)%60])
  if(r.tags.includes('同柱复见')||r.tags.includes('干克支冲'))offsets.push([t,r.direction])
 }
 assert.deepEqual(offsets,[[-6,'前克后'],[0,'同干'],[6,'后克前']])
})
let mismatches=[]
for(let [which,key,v,ref] of D.oracle){
 let z=which==='god'?L.god(...key):L.start(...key,which!=='hour')
 if(which==='period'){if(v!==z)mismatches.push([ref,v,z]);continue}
 stat(which,()=>assert.equal(z,v))
}
assert.deepEqual(mismatches,[['M230','己巳','乙巳']])
for(let s of D.months)stat('monthSeries',()=>assert.equal(L.start(s.year[0],s.g[1],true),s.sequenceG))
for(let r of D.pairs)stat('double',()=>assert(L.pair(r.a,r.b).tags.includes('双合')))
for(let a of L.cycle){
 const both=L.cycle.filter(b=>L.pair(a,b).tags.includes('双合'))
 assert.equal(both.length,1)
 for(let b of L.cycle)stat('directed',()=>{
  const t=L.pair(a,b),u=L.pair(b,a)
  assert.deepEqual([...t.tags].sort(),[...u.tags].sort())
  assert.equal(u.direction,({'同干':'同干','同五行':'同五行','前生后':'后生前','后生前':'前生后','前克后':'后克前','后克前':'前克后'})[t.direction])
  if(t.tags.includes('双合'))assert(t.tags.includes('干合')&&t.tags.includes('六合'))
  assert(!(t.tags.includes('六合')&&t.tags.includes('六冲')))
 })
}
for(let t of D.charts){
 if(t.state==='缺项'){stat('missing',()=>assert.throws(()=>L.solve({pillars:t.g})));continue}
 stat('charts',()=>{
  let r=L.solve({pillars:t.g});assert.equal(r.test[0].want,t.month);assert.equal(r.test[1].want,t.hour)
  assert.equal(r.warnings.length===0,t.state==='合表')
 })
}
for(let r of D.table){
 if(r.peer)stat('holdout',()=>{
  let p=r.peers.split(' ');assert(p.length>=3&&new Set(p).size===p.length&&!p.includes(r.source))
  for(let key of p){
   assert.equal(key[1],r.source[1])
   let row=D.table.find(x=>x.name===r.name&&x.source===key)
   let result=row.actual==='無'?'無':row.actual.match(/../g).map(x=>L.G[(L.G.indexOf(x[0])-L.G.indexOf(key[0])+L.G.indexOf(r.source[0])+10)%10]+x[1]).sort().join('')
   assert.equal(result,r.peer==='無'?'無':r.peer.match(/../g).sort().join(''))
  }
 })
}
const res={}
for(let [i,v]of Object.entries(D.examples))stat('examples',()=>{res[i]=L.solve(v);assert(res[i].edges.length)})
const pair=(i,x,y,tag)=>res[i].edges.some(t=>t.i===x&&t.j===y&&t.tags.includes(tag))
const group=(i,key,st)=>res[i].groups.some(t=>t.k===key&&t.status===st)
const controls={
 'J60 亥中甲不能替乙':!res.J60.nodes[1].roots.length&&res.J60.nodes[1].god==='正印',
 'J30 原有寅午戌':group('J30','寅午戌','原局齐'),
 'J208 暗午不作实支':res.J208.shadows.some(r=>r.v==='午')&&group('J208','寅午戌','未齐'),
 'A144 夹寅仍列虚位':res.A144.shadows.some(t=>t.v==='寅'),
 'A236 申酉戌':group('A236','申酉戌','原局齐'),
 'A325 运月双合':pair('A325',4,6,'双合'),
 'B235 双合两组':pair('B235',0,1,'双合')&&pair('B235',2,3,'双合')&&!pair('B235',1,3,'双合'),
 'B348 拱支不入实局':res.B348.shadows.some(t=>t.v==='亥')&&!res.B348.nodes.some(t=>t.v[1]==='亥'),
 'M226 拒绝错误合并':!pair('M226',5,6,'双合')&&pair('M226',5,6,'六合')&&res.M226.test[0].want==='戊辰',
 'M228 干支各有对象':pair('M228',4,6,'干合')&&pair('M228',5,6,'六合')&&!pair('M228',4,6,'双合'),
 'M274 识别冲出生年':pair('M274',0,6,'六冲')&&!pair('M274',5,6,'六冲'),
 'X319 月运同途且冲流年':pair('X319',4,6,'同柱复见')&&pair('X319',5,6,'干克支冲'),
 'F139 与B235同式另加运':group('F139','申子辰','合看齐')&&!group('B235','申子辰','原局齐'),
 'F140 午支同时参与两组':group('F140','寅午戌','原局齐')&&group('F140','巳午未','合看齐'),
 'F180 卯申非六合':pair('F180',1,6,'干合')&&!pair('F180',1,6,'双合')&&pair('F180',5,6,'干克支冲'),
 'F123 与提要各有疑点':res.F123.warnings.length===1&&res.F148.warnings.length===2,
 'B356 卯申旁注不改六合':[['甲申','己卯'],['丁卯','壬申'],['辛卯','丙申'],['庚申','乙卯']].every(([a,b])=>[L.pair(a,b),L.pair(b,a)].every(x=>x.tags.includes('干合')&&x.readings.includes('卯申暗合候选')&&!x.tags.includes('六合')&&!x.tags.includes('双合')))&&!L.pair('甲申','己巳').readings.length,
 '通常月运在前，特殊岁月另列':[['M228',4],['X319',5],['F180',5]].every(([id,i])=>res[id].edges[0].i===i&&res[id].edges[0].j===6),
 'X348 M231 同岁月异局运':['M231','X348'].every(id=>pair(id,5,6,'同柱复见')&&res[id].edges[0].a==='壬子')&&D.examples.X348.luck!==D.examples.M231.luck&&D.examples.X348.pillars!==D.examples.M231.pillars,
 'X341 兼看乙巳时巳午未合看齐':group('X341','巳午未','合看齐'),
 '不接受缺柱或非法输入':[['甲','己卯'],['丙寅丁亥戊子','壬午'],['甲子乙卯丙辰丁卯','正月']].every(([pillars,month])=>{try{L.solve({pillars,month});return false}catch{return true}})
}
for(const [k,t]of Object.entries(controls))stat('controls',()=>assert(t,k))
const results={checks:out,controls,mismatches,experiments:D.experiments}
if(process.argv.includes('--write'))fs.writeFileSync(home+'模型测试结果.json',JSON.stringify(results,null,2)+'\n')
else assert.deepEqual(results,JSON.parse(fs.readFileSync(home+'模型测试结果.json','utf8')))
console.log(out,'原印与月序差异',mismatches)
