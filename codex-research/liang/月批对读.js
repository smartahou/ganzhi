'use strict'
const {rows,focus,chains,profiles,focused,triggers,limits}=window.MONTHS
const $=s=>document.querySelector(s),root=$('#months'),one=id=>rows.find(r=>r.id===id)
const join=(list,f)=>list.map(f).join('')
const home=location.protocol==='file:'&&new URLSearchParams(location.search).get('shelf')==='1'?'本机研读.html':'index.html'
$('#back').href=home
try{document.documentElement.dataset.t=localStorage.getItem('book6theme')||'light'}catch{}
$('.theme').onclick=()=>{
  const x=document.documentElement.dataset
  x.t=x.t==='dark'?'light':'dark'
  try{localStorage.setItem('book6theme',x.t)}catch{}
}
const book=id=>`<a href="${home}#read/${id}">${id} ↗</a>`
const refs=r=>r.refs.map(book).join(' ')+' <small>印'+r.pages.join('、')+'</small>'
const lead=(title,info)=>`<div class="lead"><div><h1>${title}</h1><p>${info}</p></div><a class="btn" href="月批复验.html">读复验报告 →</a></div>`
const charts={X1:'甲子日',X2:'辛亥日',M1:'庚戌日',M2:'丙戌日'}
const tag=r=>r.chart.startsWith('X')?'细批':'大流年'
const text=r=>r.first+' · '+(r.id==='X2-壬子-10'?'据下月改守成':r.gist)
const sel=(key,label,obj,initial)=>`<label>${label}<select id="${key}">${join(Object.entries(obj),([k,v])=>`<option value="${k}" ${initial===k?'selected':''}>${v}</option>`)}</select></label>`
function table(head,body,style='stack'){
  return `<div class="table" tabindex="0"><table class="${style}"><thead><tr>${join(head,t=>'<th>'+t+'</th>')}</tr></thead><tbody>${join(body,([fields,active])=>`<tr class="${active?'target':''}">${join(fields,(v,i)=>`<td data-k="${head[i]}"><div>${v}</div></td>`)}</tr>`)}</tbody></table></div>`
}
function compare(){
  root.innerHTML=lead('同是辛亥月，十月怎么断？','先看年月和大运。前两例来自同一命造，后两例有相同的流年。')+`
    <section class="card panel">
    <div class="row"><div><h2>哪一例会借十一月改判？</h2><div class="helptext">十月辛亥 → 十一月壬子　·　先选一例，再展开书中判断。</div></div><button id="answer" class="solid" aria-expanded="false">展开三例</button></div>
    <div id="cases" class="triptych"></div><div id="reason" aria-live="polite"></div></section>
    <section class="card panel"><div class="row"><h2>五段相隔半年的月批</h2><a href="#browse/运月">查全部运月三项 →</a></div>
    <p class="helptext">大运不变时，运克月、同柱、月克运依次相隔六个月。暖色标出写损的月份。点任一格查看两次读法和页码。</p>
    <div class="matrix"><div></div>${join(['前六个月<br>运克月','同柱月<br>月运同途','后六个月<br>月克运'],h=>'<div class="cap">'+h+'</div>')}
    ${join(chains,seq=>{
      const a=one(seq[0])
      return `<div class="day"><b>${charts[a.chart]}</b><small>${a.luck}运</small></div>`+join(seq,id=>{
        const r=one(id)
        return `<a href="#browse/${id}" ${r.first==='损'?'data-loss':''}><b>${r.year}年${r.n}月</b><span>${r.month} · ${r.group?'合批':r.first}</span></a>`
      })
    })}</div>
    <p class="helptext">五段来自三造，前两列都写损。最后一列出现余忧、春季合批、得失、改守和机会。克向与前后顺序同时变化，不能分开解释。</p>
    </section>`
  const cases=['X2-丁未-10','X2-壬子-10','M1-壬子-10'].map(one)
  function show(open,guess){
    $('#answer').textContent=open?'重新遮住':'展开三例'
    $('#answer').setAttribute('aria-expanded',String(open))
    $('#cases').innerHTML=join(cases,(a,i)=>{
      const b=one(a.id.slice(0,-2)+'11')
      return `<article class="case"><div class="eyebrow">${tag(a)}　／　${charts[a.chart]}</div><h2>${a.year}年 · ${a.luck}运</h2>
      <small>${a.pillars.match(/../g).join('　')}</small>${join([a,b],r=>`<div class="mline"><strong>${r.n}月　${r.month}</strong><small>${r.ur||'运月三项未见'}　${r.yr?'岁月'+r.yr:'岁月三项未见'}</small>${open?`<div class="point">${text(r)}</div>`:''}</div>`)}
      ${open?`<div class="fall">${refs(a)}${i===0?'　'+book('X344')+' <small>印684</small>':''}</div>`:`<button data-pick="${i}">选这一例</button>`}</article>`
    })
    $('#reason').innerHTML=open?`<p><b>${guess==null?'':guess===1?'选对了。':'再看第二例。'}只有辛亥日、壬子年这一例明确回改十月。</b>作者先将十一月解作姻缘可期，再据此把十月减为守成。第一例借次年调低年末喜度，第三例的十一月反而接连写到财损。</p><a href="#targets">这样的条件还出现了几次？ →</a>`:''
    if(open&&matchMedia('(max-width:760px)').matches)$('#reason').scrollIntoView({block:'center'})
    $('#answer').onclick=()=>show(!open)
    root.querySelectorAll('[data-pick]').forEach(b=>b.onclick=()=>show(true,Number(b.dataset.pick)))
  }
  show(false)
}
const filters={全部:()=>true,主比较:r=>!r.excluded,运月:r=>r.ur,岁月:r=>r.yr,月克运:r=>r.ur==='月克运',运克月:r=>r.ur==='运克月',同柱:r=>r.ur==='同柱',双合:r=>r.ur==='双合',分歧:r=>r.disagree,合批:r=>r.group,疑栏:r=>r.issue,回查:r=>r.narrow}
function browse(key){
  const selected=one(key),source=/^[MX]\d+$/.test(key)&&rows.some(r=>r.refs.includes(key))?key:''
  const choices=Object.fromEntries(Object.keys(filters).map(k=>[k,k]))
  const form=sel('chart','命造',{'全部':'全部',...charts},selected?.chart)+sel('mode','范围',choices,Object.hasOwn(filters,key)?key:'全部')
  const initial=source||(selected?selected.year+'年':'')
  root.innerHTML=lead('四造逐月表','25 年共 300 月。初读与复读分别列在斜线两侧。19 个月读法有别。浅色行标出从图中打开的月份。')+`
    <section class="card panel"><div class="controls">${form}<label>查找<input id="q" type="search" placeholder="年、月、位置或用语" size="18" value="${initial}"></label><button id="reset">重置</button></div>
    <div id="limit" class="helptext"></div><div id="result"></div><div class="filterline"><button id="prev">上一页</button><span id="count" aria-live="polite"></span><button id="next">下一页</button></div></section>
    <section class="card panel"><div class="row"><h2>换一组样本复算</h2>${sel('profile','计数',Object.fromEntries(Object.keys(profiles).map(k=>[k,charts[k]||k])),'主比较')}</div>
    <p class="helptext">此表使用单独的计数条件。分数为明确写损的月数除以该组月数。损兼选项将两类合记，展开合批会重复使用批语。四造均有复读。四造复读沿用初读有效范围，另取有效月按复读的“录”重定范围。</p>
    <div id="profileTable"></div></section>`
  let page=0,keep=true
  function run(){
    const c=$('#chart').value,m=$('#mode').value,q=$('#q').value.trim()
    const matches=r=>{
      if(!q)return true
      if(/^[MX]\d{3}$/.test(q))return r.refs.includes(q)
      if(/^..年$/.test(q))return q===r.year+'年'
      if(/^..月$/.test(q))return q===r.month+'月'
      if(/^..运$/.test(q))return q===r.luck+'运'
      return [r.pillars,r.year,r.luck,r.month,r.gist,r.note,r.issue,r.why,...r.refs].some(s=>s?.includes(q))
    }
    const list=rows.filter(r=>(c==='全部'||c===r.chart)&&filters[m](r)&&matches(r))
    const pages=Math.max(1,Math.ceil(list.length/12))
    $('#limit').textContent=(limits[c]||'按寅月起排。合批、仅作记录及疑栏剔出主比较。')+' “运月”“岁月”各查同柱、干克支冲和双合。'
    const slice=list.slice(page*12,(page+1)*12)
    $('#result').innerHTML=!slice.length?'<p>没有符合当前条件的月份。可重置后再查。</p>':table(['出处','年运','月序','运月／岁月','初读／复读','批语意译与校记'],slice.map(r=>[[
      charts[r.chart]+'<br>'+refs(r),r.year+'年<br>'+r.luck+'运',r.n+'月<br><b>'+r.month+'</b>',(r.ur||'—')+' ／ '+(r.yr||'—'),
      `<b class="${r.disagree?'mark':''}">${r.first} ／ ${r.repeat||'未复读'}</b>`+(r.group?'<br>合批 '+r.group:'')+(r.excluded?'<br><small>剔除 · '+r.excluded+'</small>':''),
      r.gist+join([r.note,r.issue,r.why].filter(Boolean),t=>'<br><small>'+t+'</small>')],keep&&r.id===key]),'stack findings')
    $('#count').textContent=`共 ${list.length} 月　${page+1} / ${pages} 页`
    $('#prev').disabled=page===0;$('#next').disabled=page===pages-1
  }
  const refresh=()=>{page=0;keep=false;run()}
  $('#chart').onchange=$('#mode').onchange=$('#q').oninput=refresh
  $('#reset').onclick=()=>{$('#chart').value=$('#mode').value='全部';$('#q').value='';refresh()}
  for(const [id,n]of [['prev',-1],['next',1]])$('#'+id).onclick=()=>{page+=n;run();$('#limit').scrollIntoView()}
  function profile(){
    const p=profiles[$('#profile').value]
    const ratio=(k,n)=>n?`${k} / ${n}<meter min="0" max="${n}" value="${k}"></meter>`:'无样本'
    $('#profileTable').innerHTML=table(['比较范围','选中组','其余月份'],Object.entries(p).map(([k,v])=>[[k,ratio(v.hits,v.n),ratio(v.restHits,v.rest)]]),'compact')
  }
  $('#profile').onchange=profile
  run();profile()
}
function focusView(){
  root.innerHTML=lead('《流年法典》怎样选月？','五个年栏，年下注明 15 个月。按月序复算，原题和缺栏另存。')+`<section class="card panel">
  <div class="filterline"><div class="controls">${sel('fyear','取样',Object.fromEntries(Object.keys(focused).map(s=>[s,s==='全列'?'全部 60 月':s==='实栏'?'剔除缺栏':s+'年'])))}
  ${sel('method','筛选法',{运月:'运月三项',岁月:'岁月三项',并集:'两者并集',探索:'加项探索'},'并集')}${sel('outcome','对照',{全部:'全部',找回:'找回',多列:'多列',漏列:'漏列',未选:'双方均未选'})}</div><div>${book('F180')}　${book('G180')}</div></div>
  <div id="focusStats"></div>
  <p class="helptext">探索项在看过注文后加入同干隔支、同支生月、干合支刑、同干支冲和运岁月三合。缺题仍保留年下注明的事实。未点名的栏位不推断吉凶。</p>
  <div id="focusRows"></div></section>`
  function run(){
    const y=$('#fyear').value,m=$('#method').value,o=$('#outcome').value
    $('#focusStats').innerHTML=table(['方法','找回','漏列','多列','均未选'],Object.entries(focused[y]).map(([key,v])=>[[key,...Object.values(v)],key===m]),'compact')
    const body=focus.filter(r=>y==='全列'||(y==='实栏'?!r.missing:r.year===y)).map(r=>{
      const ok={运月:r.ur,岁月:r.yr,并集:r.ur||r.yr,探索:r.ur||r.yr||r.matchU.length||r.matchY.length||r.triple}[m]
      const t=ok?(r.selected?'找回':'多列'):(r.selected?'漏列':'未选')
      const rel=(v,w)=>[...new Set([v,...(m==='探索'?w:[])].filter(Boolean))].join('、')||'—'
      return [t,[r.year+'年<br>'+r.luck+'运',r.n+'月 '+r.month+(r.head===r.month?'':r.missing?'<br>缺栏':'<br>原题 '+r.head),rel(r.ur,r.matchU),rel(r.yr,r.matchY),r.triple&&m==='探索'?'三合':'—',t,'印'+r.page+'　'+(r.note||'年下未点名')]]
    }).filter(([t])=>o==='全部'||o===t)
    $('#focusRows').innerHTML='<h3>当前显示 '+body.length+' 个月</h3>'+(body.length?table(['年运','月序','运月','岁月','运岁月','对照','复核说明'],body.map(([t,f])=>[f,t==='漏列']),'stack findings'):'<p>当前条件下没有对应月份。</p>')
  }
  root.querySelectorAll('select').forEach(s=>s.onchange=run)
  run()
}
function targets(){
  root.innerHTML=lead('还有哪些年份值得回查？','60 种流年 × 60 种大运 × 11 个年内相邻位置。每次只改一个筛选条件。')+`
    <section class="card panel"><div class="row"><h2>下月与流年同柱</h2>${sel('scope','本月条件',{窄:'月克运',宽:'干克支冲，不分克向'})}</div>
    <div class="track" style="margin-top:18px"><span>流年壬子</span><span>大运乙巳</span><span>十月辛亥 · 月克运</span><span>十一月壬子 · 与岁同柱</span></div>
    <div id="candidates"></div></section>`
  function run(){
    const wide=$('#scope').value==='宽'
    const subset=triggers.filter(t=>wide||t.narrow).sort((a,b)=>a.n-b.n)
    $('#candidates').innerHTML=`<p>39,600 个位置中有 <b>${subset.length}</b> 个结构符合。四造里只见提出问题的原例，独立复现 <b>0</b> 次。这里只列同年同运的相邻月。</p>`+table(['月序','流年','大运','本月','克向','下月','现有书例'],subset.map(t=>{
      const row=rows.find(r=>r.year===t.year&&r.luck===t.luck&&r.n===t.n&&r.wide)
      return [[t.n+' → '+(t.n+1),t.year,t.luck,t.month,t.ur,t.next,row?refs(row):'待找书证'],!!row]
    }))
  }
  $('#scope').onchange=run;run()
}
function render(){
  let hash
  try{hash=decodeURIComponent(location.hash.slice(1))}catch{hash=''}
  let [mode,key]=hash.split('/')
  const views={compare,browse,focus:focusView,targets}
  if(!Object.hasOwn(views,mode))mode='compare'
  document.querySelectorAll('nav a').forEach(a=>a.classList.toggle('on',a.hash==='#'+mode))
  views[mode](key)
  const here=root.querySelector('#result tr.target')
  if(here)here.scrollIntoView({block:'center'})
  else scrollTo(0,0)
}
addEventListener('hashchange',render)
render()
