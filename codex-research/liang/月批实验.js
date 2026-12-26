/* 离线运行。先让模型按年运排月，然后才读入各栏标注。 */
'use strict'
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict')
const {cycle,Z,pair}=require('./model.js'),{sequence,extend}=require('./months.js')
const input=JSON.parse(fs.readFileSync(path.join(__dirname,'月批样本.json'),'utf8'))
const save=(name,content)=>fs.writeFileSync(path.join(__dirname,name),content)
const count=(rows,predicate)=>rows.filter(predicate).length
const sum=values=>values.reduce((a,b)=>a+b,0)
const inc=(s,n=1)=>cycle[(cycle.indexOf(s)+n+60)%60]
const which={运月:r=>!!r.ur,岁月:r=>!!r.yr,并集:r=>!!(r.ur||r.yr)}
const early=r=>r.ur==='运克月'||r.ur==='同柱',late=r=>r.ur==='月克运'
const filters={...which,运克月:r=>r.ur==='运克月',同柱:r=>r.ur==='同柱',月克运:late,双合:r=>r.ur==='双合',前冲或同柱:early,窄触发:r=>r.narrow,宽触发:r=>r.wide}
const by=(map,f)=>Object.fromEntries(Object.entries(map).map(([k,v])=>[k,f(v,k)]))
const rows=[],focus=[],chains=[],triggers=[]
const refs=(id,pages)=>[...new Set(pages.map(p=>id[0]==='M'?'M'+p:'X'+Math.floor((p+4)/2)))]
const strict=r=>!r.excluded
const symbols=[...'进守损兼录']
const tested=(year,luck)=>sequence({year,luck})
for(const c of input.charts){
  let prev
  for(const {year,luck,groups,months} of c.years){
    const s=tested(year,luck)
    if(prev)assert.equal(year,inc(prev))
    prev=year
    assert.equal(months.length,12)
    for(const [a,b]of groups){
      assert(a<b&&a>=1&&b<=12)
      for(let j=a;j<b;j++)for(const k of ['gist','first','repeat'])assert.equal(months[j][k],months[a-1][k])
    }
    s.forEach((r,i)=>{
      const m=months[i],inGroups=groups.filter(([a,b])=>a<=r.n&&r.n<=b)
      assert(inGroups.length<=1)
      const group=inGroups[0]?.join('–')||''
      assert(symbols.includes(m.first)&&symbols.includes(m.repeat))
      const disagree=m.repeat!==null&&m.first!==m.repeat
      assert.equal(!!m.why,disagree)
      const excluded=[group&&'合批',m.first==='录'&&'录',m.issue&&'异文或交运'].filter(Boolean).join('、')
      const id=c.id+'-'+year+'-'+r.n
      rows.push({...r,...extend(r),id,chart:c.id,pillars:c.pillars,refs:refs(c.id,m.pages),group,excluded,disagree,...m})
    })
  }
  const a=rows.filter(r=>r.chart===c.id)
  for(let i=0;i<a.length;i++){
    const s=a.slice(i,i+13)
    if(i)assert.equal(a[i].month,inc(a[i-1].month))
    if(a[i].ur!=='运克月'||s.length<13||!s.every(q=>q.luck===a[i].luck))continue
    assert.equal(s[6].ur,'同柱')
    assert.equal(s[12].ur,'月克运')
    chains.push([0,6,12].map(j=>s[j].id))
  }
}
for(const t of input.focus){
  const seq=tested(t.year,t.luck)
  for(const r of seq){
    const head=t.heads[r.n-1],missing=t.missing.includes(r.n),selected=t.marked.includes(r.n)
    assert.equal(missing,head===null)
    assert.equal(selected,!!t.notes[r.n])
    focus.push({...r,...extend(r),page:t.page,ref:'F180',selected,missing,head,note:t.notes[r.n]||''})
  }
}
const added=r=>which.并集(r)||r.matchU.length>0||r.matchY.length>0||r.triple
const explore={...which,探索:added}
function profile(cohort,loss=r=>r.first==='损'){
  const total=count(cohort,loss)
  return by({...filters,探索:added},p=>{
    const selected=cohort.filter(p),n=selected.length,hits=count(selected,loss)
    return {hits,n,restHits:total-hits,rest:cohort.length-n}
  })
}
function target(cohort){
  return by(explore,p=>{
    const hit=count(cohort,r=>r.selected&&p(r)),extra=count(cohort,r=>!r.selected&&p(r))
    return {hit,miss:count(cohort,r=>r.selected)-hit,extra,other:cohort.length-hit-extra-count(cohort,r=>r.selected&&!p(r))}
  })
}
const main=rows.filter(strict),rep=r=>r.repeat!==null,first3=main.filter(r=>r.chart!=='M2')
const profiles={
 主比较:profile(main),去交运年:profile(main.filter(r=>!(r.chart==="X1"&&r.year==="壬申")&&!(r.chart==="X2"&&r.year==="乙巳"))),四造复读:profile(main,r=>r.repeat==='损'),
 四造一致:profile(main.filter(r=>!r.disagree)),
 复读另取有效月:profile(rows.filter(r=>!r.issue&&!r.group&&r.repeat!=='录'),r=>r.repeat==='损'),
 前三造:profile(first3),前三造复读:profile(first3,r=>r.repeat==='损'),
 前三造一致:profile(first3.filter(r=>!r.disagree)),损兼:profile(main,r=>'损兼'.includes(r.first)),
 展开合批:profile(rows.filter(r=>r.first!=='录'&&!r.issue)),含疑栏:profile(rows.filter(r=>!r.group&&r.first!=='录')),
 ...Object.fromEntries(input.charts.map(c=>[c.id,profile(main.filter(r=>r.chart===c.id))]))
}
const paired=rows.filter(rep)
const clauses=paired.filter(r=>!r.group||Number(r.group.split('–')[0])===r.n)
const agreement={months:paired.length,diff:count(paired,r=>r.disagree),clauses:clauses.length,clauseDiff:count(clauses,r=>r.disagree),
  groups:count(clauses,r=>r.group),joined:count(rows,r=>r.group),unclear:count(rows,r=>r.issue),record:count(rows,r=>r.first==='录'),
  kept:main.length,strictDisagree:count(main,r=>r.disagree)}
const focused={全列:target(focus),实栏:target(focus.filter(r=>!r.missing)),...Object.fromEntries(input.focus.map(v=>[v.year,target(focus.filter(r=>r.year===v.year))]))}
// 只检验干支序列的必然关系。穷举中的组合不当作独立书证。
for(const luck of cycle){
  const matches=cycle.filter(m=>pair(luck,m).tags.includes('干克支冲'))
  assert.deepEqual(new Set(matches),new Set([inc(luck,-6),inc(luck,6)]))
  assert.equal(pair(luck,inc(luck,-6)).direction,'前克后')
  assert.equal(pair(luck,inc(luck,6)).direction,'后克前')
  for(const year of cycle){
    const s=tested(year,luck)
    s.forEach((r,i)=>{
      assert.equal(r.month[1],Z[(i+2)%12])
      if(i)assert.equal(r.month,inc(s[i-1].month))
      if(r.wide){
        assert.equal(year,inc(luck,r.narrow?7:-5))
        triggers.push(r)
      }
    })
  }
}
const shadowYear=tested('乙巳',Array(12).fill('乙巳'))
const tableYear=tested('乙巳',Array(12).fill('丙午'))
assert.deepEqual([shadowYear[4].month,shadowYear[4].ur,tableYear[4].ur],['壬午','',''])
assert.equal(count(triggers,r=>r.narrow),11)
assert.equal(triggers.length,22)
assert.deepEqual(triggers.filter(r=>r.narrow).map(r=>r.n).sort((a,b)=>a-b),Array.from({length:11},(_,i)=>i+1))
const sample=rows.find(r=>r.narrow)
assert.equal(sample.id,'X2-壬子-10')
const change=Array(12).fill(sample.luck);change[10]='甲辰'
assert.equal(tested(sample.year,change)[9].narrow,false)
assert.equal(tested(sample.year,sample.luck)[11].edge,'换年')
assert.throws(()=>tested('甲庚','丙午'))
assert.throws(()=>tested('甲子',['丙午']))
assert.deepEqual([rows.length,new Set(rows.map(r=>r.id)).size,focus.length,count(focus,r=>r.selected)],[300,300,60,15])
assert.equal(sum(input.charts.map(c=>c.years.length)),25)
assert.equal(count(focus,r=>r.head&&r.head!==r.month),1)
const anomaly=focus.find(r=>r.head&&r.head!==r.month)
assert.deepEqual([anomaly.year,anomaly.head,anomaly.month],['壬午','己巳','乙巳'])
const test4=focus.filter(r=>r.year==='丙戌'&&r.selected)
assert.deepEqual(test4.map(r=>r.matchY),[['干克支冲'],['同干隔支'],['同支生月'],['干合支刑']])
// 九月与运还可拱亥，但并不复现所注的同支相生。
assert.deepEqual(test4.map(r=>r.matchU),[[],[],['同干隔支'],[]])
assert.equal(count(focus,r=>r.missing),1)
assert.equal(count(focus,r=>r.ur==='月克运'&&!r.selected&&!r.missing),2)
assert.deepEqual([agreement.kept,agreement.diff,agreement.clauseDiff,chains.length],[222,19,16,5])
for(const [key,hit,n]of [['运月',11,16],['运克月',5,5],['同柱',5,5],['月克运',1,5],['窄触发',0,1]]){
  const a=profiles.主比较[key]
  assert.deepEqual([a.hits,a.n],[hit,n])
}
assert.deepEqual(Object.values(focused.全列.并集),[8,7,7,38])
assert.deepEqual(Object.values(focused.全列.探索),[13,2,12,33])
assert.deepEqual(Object.values(profiles.主比较.探索),[30,66,33,156])
assert.deepEqual([agreement.months,agreement.clauses,agreement.strictDisagree],[300,261,13])
assert.deepEqual(Object.values(profiles.四造一致.运月),[11,16,52,193])
assert.deepEqual(Object.values(profiles.四造复读.运月),[11,16,54,206])
assert.equal(count(rows,r=>r.wide),1)
assert.equal(count(rows,r=>r.first==='损'&&!r.excluded),63)
assert.equal(count(rows,r=>r.ur==='月克运'&&r.first==='损'),1)
assert.equal(count(rows,r=>r.ur==='双合'&&strict(r)&&r.first==='进'),1)

const limits=Object.fromEntries(input.charts.map(c=>[c.id,c.limit]))
const result={rows,focus,chains,profiles,focused,agreement,triggers,limits}
save('月批结果.js','window.MONTHS='+JSON.stringify(result)+';\n')
function csv(name,fields,records){
  const cell=v=>'"'+String(Array.isArray(v)?v.join('、'):v??'').replaceAll('"','""')+'"'
  const line=vals=>vals.map(cell).join(',')+'\n'
  save(name,'\uFEFF'+line(Object.keys(fields))+records.map(r=>line(Object.values(fields).map(k=>r[k]))).join(''))
}
const base={年:'year',大运:'luck',月序:'n',月:'month',运月:'ur',岁月:'yr',下月:'next',边界:'edge'}
csv('月批对照.csv',{编号:'id',四柱:'pillars',...base,窄触发:'narrow',宽触发:'wide',初读:'first',复读:'repeat',意译:'gist',合批:'group',剔除原因:'excluded',疑点:'issue',校读:'note',分歧说明:'why',位置:'refs',印页:'pages'},rows)
csv('法典选月.csv',{...base,年下注明:'selected',原题:'head',月栏缺列:'missing',运月扩查:'matchU',岁月扩查:'matchY',三合:'triple',栏注复核:'note',位置:'ref',印页:'page'},focus)
console.log('逐月',agreement,'完整三点序列',chains.length,'窄与宽回查',count(rows,r=>r.narrow),count(rows,r=>r.wide))
