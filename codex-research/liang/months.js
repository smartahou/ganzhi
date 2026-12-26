/* 先排结构。此模块没有读入书例或判词的接口。n = 1 为寅月。 */
'use strict'
const {cycle,Z,start,pair}=require('./model.js')
function relation(a,b,role){
  const {tags,direction}=pair(a,b)
  if(tags.includes('同柱复见'))return '同柱'
  if(tags.includes('双合'))return '双合'
  if(tags.includes('干克支冲'))return direction==='前克后'?role+'克月':'月克'+role
  return ''
}
function sequence({year,luck}){
  const u=Array.isArray(luck)?luck:Array(12).fill(luck)
  if(!cycle.includes(year)||u.length!==12||!Array.from(u).every(k=>cycle.includes(k)))throw Error('年或月运输入有误')
  const months=Array.from({length:12},(_,i)=>start(year[0],Z[(i+2)%12],true))
  return months.map((month,i)=>{
    const a=u[i],ur=relation(a,month,'运'),yr=relation(year,month,'岁')
    const edge=i===11?'换年':a!==u[i+1]?'换运':''
    const next=edge?'':months[i+1],echo=next===year
    // 主检验不跨年、不跨运。只提示核读，不读用语，也不替原书改判。
    const narrow=echo&&ur==='月克运',wide=echo&&ur.includes('克')
    return {year,luck:a,n:i+1,month,ur,yr,edge,next,narrow,wide}
  })
}
// 探索项按月逐项比较同一对柱。三合必须运、岁、月的三支俱在。
function signatures(base,month){
  const {tags,direction,virtual}=pair(base,month)
  return [tags.includes('干克支冲')&&'干克支冲',
    virtual.some(v=>v.why==='同干隔一支')&&'同干隔支',
    tags.includes('同支')&&direction==='前生后'&&'同支生月',
    tags.includes('干合')&&tags.some(t=>t.startsWith('刑序')||t==='子卯刑')&&'干合支刑',
    tags.includes('天比地冲')&&'同干支冲'].filter(Boolean)
}
function extend({year,luck,month}){
  const matchU=signatures(luck,month),matchY=signatures(year,month)
  const z=[luck[1],year[1],month[1]]
  const triple=new Set(z).size===3&&['寅午戌','巳酉丑','申子辰','亥卯未'].some(s=>z.every(k=>s.includes(k)))
  return {matchU,matchY,triple}
}
module.exports={relation,sequence,extend}
