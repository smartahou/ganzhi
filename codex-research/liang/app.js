'use strict'
const D=STUDY,P=D.pages,S=D.summary,L=Liang,$=s=>document.querySelector(s),join=(a,f)=>a.map(f).join(''),e=x=>String(x??'').replace(/[&<>"']/g,m=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[m]))
const menu={desk:'总览',lab:'复算',test:'对表',search:'检索',audit:'校勘'},norm=s=>[...String(s)].map(v=>D.han[v]||v).join('').replace(/\s+/g,'').toLowerCase(),n=v=>v.toLocaleString('en-US'),link=(url,text,cls='btn')=>`<a class="${cls}" href="${e(url)}">${e(text)}</a>`
const localShelf=location.protocol==='file:'?window.LOCAL_SHELF:null
function localLink(url,label,cl='btn'){
 return url?.startsWith('file:///')?`<a href="${e(url)}" target="_blank" rel="noopener" class="${cl}">${e(label)}</a>`:''
}
function ref(i){
 const p=P[i];if(!p)throw Error(i)
 return `<a class="ref" href="${go('read',i)}" title="${e(p.title+' · '+p.scan+' · '+p.mark)}">${e(i)} →</a>`
}
const viewImage=(i,label)=>localLink(localShelf?.pages[i].image,label,'mini')
const startPage={J:'J8',A:'A025',B:'B006',M:'M1',X:'X8',F:'F3',G:'G3',W:'W1',Y:'Y8'}
const monthly=(hash='compare')=>'月批实验.html'+(localShelf?'?shelf=1':'')+'#'+hash
function showReading(id){
 if(!Object.hasOwn(P,id))id='J8'
 const entry=P[id],k=id[0],source=k==='V'?'M':k,group=Object.keys(P).filter(i=>i[0]===k),at=group.indexOf(id)
 const related=D.entries.filter(t=>t.refs.includes(id)),themes=D.themes.filter(t=>t.refs.includes(id))
 const nav=`<div class="find">
 <select id="volume" aria-label="册别">${opt({...D.names,V:'大流年卷首'},k)}</select>
 <select id="position" class="grow" aria-label="位置">${opt(Object.fromEntries(group.map(i=>[i,i+'　'+P[i].title])),id)}</select>
 ${at?link(go('read',group[at-1]),'上一页'):''}${at+1<group.length?link(go('read',group[at+1]),'下一页'):''}</div>`
 const other=localShelf?.pages[id]
 const from=D.examples[id]?link(go('lab',id),'用本例复算','btn solid'):''
 const monthRoute=/^(F|G)180$/.test(id)?'focus':/^(X30[3-8]|X34[1-9]|X350|M2(2[789]|3[01]|8[4-9]))$/.test(id)?'browse/'+id:''
 const txt=entry.text||related.find(r=>r.kind==='摘记')?.body
 let action=localShelf?localLink(other.url,'打开原册 ↗')+localLink(other.image,'查看整图 ↗'):''
 if(monthRoute)action+=link(monthly(monthRoute),'查看本页逐月对照')
 const r=related.filter(row=>!txt||row.body!==txt||(row.limit&&row.limit!==entry.note))
 return `<div class="gap">${nav}</div><section class="card"><div class="row"><span class="eyebrow">${id}　／　${D.names[source]}</span><small>${entry.kind}　${entry.scan}　${e(entry.mark)} ${e(String(entry.mark).includes('、')?'':entry.side)}</small></div>
 <h1>${e(entry.title)}</h1><p class="large">${e(txt||'本位置保留页序和出处。可继续查看相邻位置及关联条目。')}</p>
 ${entry.note?`<div class="warn">${e(entry.note)}</div>`:''}
 <div class="tags gap">${from}${action}${link('#search///'+source,'查本册条目')}${link('#desk','返回书架')}</div></section>`+
 (themes.length?sub('专题与延伸阅读')+`<div class="grid">${join(themes,fromEntry)}</div>`:'')+
 (r.length?sub('关联条目 · '+r.length,link('#search/'+id,'在检索中查看'))+`<div class="group">${join(r,fromEntry)}</div>`:'')
}
function bindReading(){
 $('#volume').onchange=()=>location.hash=go('read',startPage[$('#volume').value]||'V1')
 $('#position').onchange=()=>location.hash=go('read',$('#position').value)
}


const refs=rr=>`<div class="tags">${join([...new Set(rr)],ref)}</div>`,path=s=>encodeURIComponent(s),go=(k,c='')=>'#'+k+(c?'/'+path(c):''),sub=(title,right='')=>`<div class="row sep"><h2>${title}</h2>${right}</div>`,lead=(title,body)=>`<div class="lead"><h1>${title}</h1><p>${body}</p></div>`
const stats=items=>`<div class="metrics">${join(items,([v,k])=>`<div><strong>${n(v)}</strong><small>${k}</small></div>`)}</div>`
const opt=(o,k)=>join(Object.entries(o),([i,t])=>`<option value="${e(i)}" ${k===i?'selected':''}>${e(t)}</option>`)
const downloads=['从冲合到人事.md','五年同月.csv','取象证据.csv','月批复验.md','月批对照.csv','法典选月.csv','同式隔离.md','同式隔离.csv','扫描书研读手册.md','首册复盘.md','双书互校复盘.md','全书提要.md','研读与建模规范.md','复核报告.md','研读总库.sqlite','统一知识卡.jsonl','总库.json','四柱复核.csv','同式对读.csv','回图抽核.csv','逐项对表.csv','留表实验.csv','修订履历.json','模型测试结果.json','复核.py']
const files=()=>`<div class="tags">${join(downloads,k=>`<a href="${k}" class="btn" download>${k} ↓</a>`)}</div>`
const words={J:['先辨一个字有没有根','查支藏、十神及起月起时，再分开格局条件与例内判断。','J60','J33'],A:['一对干支，换个对象再算','乙酉大运分别遇己卯、庚辰和乙酉月，检查冲、合与重见。','A325','A324'],B:['同一命式，课堂问了什么','先找两组干支各合，再和《法典》加入运年的例子对读。','B235','B344'],M:['逐月批语的比较对象','六十表保留方向。检验年月优先项、月序与分论之间的异文。','M228','M226'],X:['一处双冲够不够','甲子年、庚午月人人相同，再看大运和原局是否另有响应。','X319','X338'],F:['图、注文和提要各自怎么写','把四七式和六八则并排读。区分图上的日时双合和下栏的月时。','F139','F148']}
function desk(){
return lead('梁湘润六册合读','按出处读提要、比异文，逐步复算干支关系。'+(localShelf?'本机书架已接入，可回看原图。':'项目版只收研读成果。原书与扫描留在本机。')+'')+`<div class="split"><section class="card cover"><div class="eyebrow">对读示例　／　流月</div><h2>甲子年遇庚午月，<br>还要看哪几柱？</h2><div class="block"><div class="row"><span>甲子年</span><b class="good">干克支冲</b><span>庚午月</span></div><div class="row"><span>庚午运</span><b class="good">月运同途</b><span>庚午月</span></div></div><div class="row">${link('#lab/X319','逐柱复算 →','btn solid')}${link(monthly(),'四造月批对读')}${refs(['M225','X319','X338'])}</div></section>
<section class="card"><div class="eyebrow">合读范围　／　九份扫描</div>${stats([[S.physical,'PDF 页图'],[S.cards,'源知识卡'],[S.qa,'研读问答'],[S.cross,'跨册同式']])}<div class="segment gap"><h3>先读三条校记</h3>${join([['M226','原书说双合，按表却不合'],['F180','甲申到底是大运还是月柱'],['F123','正图和提要能拼成一造吗']],([id,s])=>`<div class="relation">${link(go('lab',id),s,'')}${ref(id)}</div>`)}</div></section></div>`+
sub('六册书架',link('#search','查全库 →'))+`<div class="trio">${join(Object.entries(words),([k,[h,s,id,read]])=>`<article class="card book"><div class="row"><span class="eyebrow">${k}　${D.names[k]}</span><small>${D.sources[k].count} 张</small></div><h3>${h}</h3><p class="help">${s}</p><div class="row">${link(go('read',startPage[k]),'分册研读')}${link(go('lab',id),'试算')}${ref(read)}</div></article>`)}</div>
<div class="grid gap"><div class="card"><h3>定位约定</h3><p class="help">M 后接主本印页，J、A、B、X、F 后接 PDF 张号。Y 是《细批》利源重排本，G 是《法典》同版复扫，W 是武陵男命本。V 指《大流年》卷首影像。M30、M31 原缺，只列武陵参读。</p>${link('复核报告.html','复核报告')} ${link('研读与建模规范.html','研读规范')}</div><div class="card"><h3>从书里学到的规则能否复现原表？</h3><p class="help">基础规则复现 844 / 899 项。同名栏目在不同起柱下也可能不同。点开异文，看公式、其他表和两种底本分别给出了什么。</p>${link('#test','查看对表实验')}</div></div>`+`<div class="card gap"><div class="row"><h3>跨册验证时，有多少命式已经见过？</h3>${link('同式隔离.html','查看同式隔离实验')}</div><p class="help">637 条可复算记录中，65 条在别册也有相同四柱。将验证册内的命式去重，再排除其余五册已见的命式，六轮共得 429 组。</p></div>`+`<div class="card gap"><div class="row"><h3>同样一个冲，凭什么断到一件事？</h3>${link('从冲合到人事.html','读原问与判词')}</div><p class="help">同一造、同一运、同一月柱相隔五年再见，39 对中有 18 对的批语分类不同。回看问句与原页，分清来客已知的事和作者的推断。</p></div>`+sub('资料与复核',link('#audit/source','底本与资料'))+files()
}
const sampleNames={F71:'甲申年与己卯运',X348:'壬子年十一月 · 辛亥日',M231:'壬子年十一月 · 庚戌日',X341:'五月兼看乙巳运',X319:'甲子年与庚午月',J60:'乙透而支中无乙',A325:'月运双合',B235:'两组双合',M228:'干合与支合分取',F139:'双合后补三合',F180:'书中甲申如何落位',F140:'同支兼入三合与三会',F139乙:'缺少年干时留空',M226:'双合标记的反例',M230异文:'原印己巳，月序乙巳',B348:'月运拱亥',F123:'第22则 · 正图',F148:'第22则 · 提要'}
function lab(id='X319'){
 let c=D.examples[id],custom=!c
 if(!c)c={pillars:/^[甲乙丙丁戊己庚辛壬癸子丑寅卯辰巳午未申酉戌亥]{8}$/.test(id)?id:'',refs:D.charts.filter(t=>t.g===id).map(t=>t.id)}
 const options=Object.fromEntries([...new Set([...Object.keys(sampleNames),...Object.keys(D.examples)])].map(k=>[k,k+'　'+(sampleNames[k]||P[k]?.title||k)]))
 const input=(k,t,p)=>`<label>${t}<input autocomplete="off" id="${k}" placeholder="${p}" value="${e(c[k]||'')}"></label>`
 return lead('逐柱复算','选择书例或输入已排好的干支。保留原字，不填补缺项。仅计算文本里的结构关系。')+`<div class="lab"><aside class="card"><label>研读例 · ${S.cases} 组<select id="example">${opt({new:'自填命式',...options},custom?'new':id)}</select></label><form id="form">${input('pillars','四柱　年、月、日、时','可空，或输入八个字')}${input('luck','大运','可空')}<div class="twin">${input('year','流年','可空')}${input('month','流月','可空')}</div><div class="row"><button type="submit" class="solid grow">复算</button>${link('#lab/new','清空')}</div></form><div class="action mini">十神与同字透藏按《基础》表，命式按年、月、日、时排列。流年和出生年分开输入。${refs(['J16','J17','J27','J29','J35'])}</div></aside><div id="output" aria-live="polite"></div></div>`
}
function bindLab(id='X319'){
 $('#example').onchange=()=>location.hash=go('lab',$('#example').value)
 function run(){
  const raw=Object.fromEntries(['pillars','luck','year','month'].map(k=>[k,$('#'+k).value.trim()])),base=D.examples[id],fixed=base&&Object.keys(raw).every(k=>raw[k]===(base[k]||'')),dest=$('#output')
  if(!Object.values(raw).some(Boolean)){dest.innerHTML='<div class="card empty">填入四柱，或在大运、流年、流月中任选两项。<br>例如大运甲子、流月甲戌。</div>';return}
  let r
  try{r=L.solve(raw)}catch(x){dest.innerHTML=`<div class="warn">${e(x.message)}</div>`;return}
  const txt=raw.pillars.replace(/[\s,，、/·]+/g,''),same=D.charts.filter(t=>t.g===txt).map(t=>t.id)
  const tag=t=>`<div class="slot ${t.i>=4?'extra':''}"><small>${t.label}</small><strong>${t.v}</strong><small>${t.god}</small></div>`
  function edge(t){
   const first=`<b>${t.left} ${t.a}　→　${t.right} ${t.b}</b>`
   return `<div class="relation">${first}<span>${[...new Set([t.direction,...t.tags,...t.halves,...t.readings])].join(' · ')}</span></div>`
  }
  let key=r.edges.filter(t=>t.j>=4||t.tags.length||t.halves.length||t.readings.length),others=r.edges.filter(t=>!key.includes(t))
  const peerCase=({F71:"F180",F180:"F71",X348:"M231",M231:"X348"})[id]
  dest.innerHTML=`<section class="card"><div class="row"><h2>${fixed?e(sampleNames[id]||id+' · 书例'):'自填复算'}</h2>${fixed?ref(base.refs[0]):''}</div><div class="track">${join(r.nodes,tag)}</div>
  ${r.warnings.length?`<div class="warn">${r.warnings.join('。')}。原字未改。</div>`:''}
  <p class="mini">${join(r.test,t=>`${t.key}应排 ${t.want} ${t.seen===t.want?'✓':'≠ '+t.seen}　`)}</p>
  ${fixed?`<div class="segment gap"><h3>据页核读</h3><p>${e(base.expect)}</p>${refs(base.refs)}${peerCase?'<div class="gap">'+link('#lab/'+peerCase,id.startsWith('F')?'换一例看甲申、己卯 →':'换一造看同年同月 →')+'</div>':''}</div>`:''}
  ${same.length?`<div class="segment"><b>按八字原序查到 ${new Set(same).size} 处</b>${refs(same)}</div>`:''}
  <div class="segment"><h3>两端分别取哪一柱</h3><p class="mini">前、后按箭头次序。干克支冲可由任一方克另一方。合、冲、刑单列，不能由此直接定吉凶。</p>${join(key,edge)}${others.length?`<details class="gap"><summary>其余 ${others.length} 对</summary>${join(others,edge)}</details>`:''}</div>
  ${r.groups.length?`<div class="segment"><h3>实支成组</h3>${join(r.groups,t=>`<div class="relation"><b>${t.name}　${t.status}</b><small>${join(t.members,u=>u.z+' '+(u.at.join('、')||'缺')+'　')}</small></div>`)}${refs(['J17','J86','J88'])}</div>`:''}
  ${r.shadows.length?`<div class="segment"><h3>拱、夹候选</h3>${join(r.shadows,t=>`<p>${t.from} · ${t.why}　<b>${t.v}</b>　${t.seen.length?'已见于'+t.seen.join('、'):'未明见'}${t.opposed.length?'，与'+t.opposed.join('、')+'支冲':''}</p>`)}</div>`:''}
  ${txt?`<div class="segment"><h3>十神与同字藏干</h3><p class="mini">各支藏干按日主取十神。末栏仅查四个原支是否含有本行天干，不代替取格。</p>${join(r.nodes,t=>`<div class="relation"><b>${t.label} ${t.v}</b><span>${t.hiddenGod.join('　')}</span><small>${t.v[0]} · ${t.roots.join('、')||'无同字'}</small></div>`)}</div>`:''}
  ${join(r.hints,h=>`<div class="segment">${e(h.text)}${refs(h.refs)}</div>`)}</section>`
 }
 $('#form').onsubmit=x=>{x.preventDefault();run()}
 $('#form a[href="#lab/new"]').onclick=evt=>{if(location.hash==='#lab/new'){evt.preventDefault();render()}}
 $('#form').oninput=()=>{$('#output').innerHTML='<div class="card">输入已变更。按「复算」查看新结果。</div>'}
 run()
}

const pager=(a,page,len,fn)=>{const hi=Math.max(1,Math.ceil(a.length/len)),p=Math.min(hi,Math.max(1,+page||1));return (a.length?fn(a.slice((p-1)*len,p*len)):'<div class="card empty">这个组合没有记录。可以清空条件再查。</div>')+`<div class="row paging"><small>${n(a.length)} 条　${p} / ${hi} 页</small><button data-page="${p-1}" ${p===1?'disabled':''}>上一页</button><button data-page="${p+1}" ${p===hi?'disabled':''}>下一页</button></div>`}
const fromEntry=r=>`<article class="paper"><div class="row"><span class="eyebrow">${e(r.kind)}</span><small>${r.id}</small></div><h3>${e(r.title)}</h3>${r.quote?`<blockquote>${e(r.quote)}</blockquote>`:''}${r.body?`<p>${e(r.body)}</p>`:''}${r.limit?`<p class="muted">${e(r.limit)}</p>`:''}<div class="row">${refs(r.refs)}${r.kind==='命式'&&!/[□○]/.test(r.title)?link(go('lab',r.title),'按原字复算'):''}</div></article>`
function findView(q='',cat='',k=''){
 const cats=[...new Set(items.map(t=>t.kind))]
 return lead('全库检索','检索六册的摘记、问答、命式、校记和原表。输入定位码可查看该页提要。空格分隔的词须同时出现。')+
 `<div class="find"><input id="q" aria-label="检索" type="search" value="${e(q)}" placeholder="如 月运同途、甲子 庚午、M226"><select id="cat" aria-label="类型">${opt({'':'全部类型',...Object.fromEntries(cats.map(t=>[t,t]))},cat)}</select><select id="book" aria-label="筛选册别">${opt({'':'全部册别',...D.names},k)}</select><button id="clear">清空</button></div><div id="results"></div>`
}
const items=[...D.entries,...D.themes.map((v,i)=>({...v,id:'T'+(i+1)}))]
let indexed
function bindFind(q,cat,k,p){
 indexed??=items.map(v=>norm([v.title,v.body,v.quote,v.limit,v.refs.join(' ')].join(' ')))
 function locate(pg=1){
  const raw=$('#q').value.trim(),cat=$('#cat').value,k=$('#book').value
  let tokens=raw.split(/\s+/).filter(Boolean),id=tokens.filter(t=>/^[JABMXFYGWV]\d+$/i.test(t)).map(t=>t.toUpperCase()).map(i=>i[0]+('AB'.includes(i[0])?String(+i.slice(1)).padStart(3,'0'):+i.slice(1)))
  let words=tokens.filter(t=>!/^[JABMXFYGWV]\d+$/i.test(t)).map(norm)
  const hit=items.filter((r,i)=>(!cat||r.kind===cat)&&(!k||r.refs.some(t=>t[0]===k))&&id.every(a=>r.refs.includes(a))&&words.every(w=>indexed[i].includes(w)))
  let extra=id.filter(t=>P[t]).map(t=>`<div class="card entry"><h3>${t}　${e(P[t].title)}</h3>${e(P[t].text)}<div class="source">${ref(t)}　${viewImage(t,'看原图')} ${P[t].scan}　${e(P[t].mark)} ${e(P[t].kind)}</div></div>`).join('')
  $('#results').innerHTML=extra+pager(hit,pg,12,a=>`<div class="group gap">${join(a,fromEntry)}</div>`)
  remember(['search',raw,cat,k,pg])
  pages(locate)
 }
 $('#q').oninput=()=>locate();for(let id of ['#cat','#book'])$(id).onchange=()=>locate()
 $('#clear').onclick=()=>{$('#q').value=$('#cat').value=$('#book').value='';locate();$('#q').focus()};locate(p)
}
function remember(a){try{history.replaceState(null,'','#'+a.map(v=>path(v||'')).join('/'))}catch{}}
function pages(fn){document.querySelectorAll('[data-page]').forEach(b=>b.onclick=()=>{fn(+b.dataset.page);$('.find')?.scrollIntoView({block:'start'})})}
const bar=(k,v,d,c='')=>`<div class="row"><span>${k}</span><b>${v} / ${d}</b></div><div class="band"><i class="${c}" style="width:${v/d*100}%"></i></div>`
function testView(q='',filter='all',src=''){
 const t=D.experiments,x=t['刑'],c=t.compare
 return lead('哪些表项能被复现？','逐项比较《大流年批道法》六十张表。每一行保留原列，计算值另列。这里的命中仅指写法相同。')+`<div class="grid">
 <article class="card"><div class="eyebrow">实验一　／　半刑的边界</div><h3>先论冲合，能解释更多原表吗？</h3><p class="help">先把同刑组的两支列入。再依《基础》排除丑未、寅申、巳申，其他规则不变。</p>${bar('宽口径',x.base,x.n,'alt')}${bar('排除三对后',x.strict,x.n)}
 <p class="mini">改用窄口径后，97 项转为相符，12 项反而不合。例如乙丑表「天比地刑」仍列乙未。</p>${refs(['J88','M160','M161'])}</article>
 <article class="card"><div class="eyebrow">实验二　／　轮流遮住一张表</div><h3>同地支的另外四表能推出这一栏吗？</h3><p class="help">在同名栏比较相对干距和结果支。至少三张表同意才回答。下列两行只比较都出答案的 ${c.n} 项。</p>${bar('原规则与探索规则',c.base,c.n,'alt')}${bar('另四表投票',c.peer,c.n)}<p class="mini">另有 ${t.scored['弃答']} 项弃答，${t.scored['不参评']} 项不参评。两法同向偏离原表 ${t.flags} 项，优先回图检查。</p>${refs(['M180','W104'])}</article></div>
 <div class="card gap"><div class="row"><h3>戊午表为何集中出现差异？</h3>${refs(['M213','M214','W120'])}</div><p class="help">两法同向偏离的 77 项中，有 15 项来自戊午表。按编号同下一张己未表逐项对齐，20 项有 17 项结果相同，仅第 1、6、15 项不同。此处保留原题及原列。</p>${link('#test//all/戊午','单看戊午表')} ${link('#test//flag','查看 77 项')}</div>${sub('回查原表',link('研读与建模规范.html','查看口径'))}
 <div class="find"><input id="query" type="search" aria-label="起柱或栏名" value="${e(q)}" placeholder="起柱或栏名，如 乙酉、天比地刑"><select aria-label="差异类别" id="filter">${opt({all:'全部表项',diff:'原规则差异',flag:'两法同向偏离',strict:'排除后才相符',loss:'排除后反而不合',weak:'投票证据不足',alt:'武陵另有读法',open:'未建模'},filter)}</select><select aria-label="起柱" id="start">${opt({'':'全部起柱',...Object.fromEntries(L.cycle.map(i=>[i,i]))},src)}</select><button id="clear">清空</button></div>
 <div id="results"></div><p class="mini">基础栏按干支的合、冲、生克或同字复算。地刑和天比地合为探索规则。双值异序分列。武陵栏未另录的项以链接为准。原印「無」是一个有内容的表项。</p>`
}
function bindTest(q,f,s,p){
 function show(pg=1){
  let a=$('#query').value.trim(),q=norm(a),src=$('#start').value,k=$('#filter').value
  const hit=D.table.filter(t=>(!src||t.source===src)&&norm(t.source+t.name).includes(q)&&({all:true,diff:t.state==='差异',flag:t.state==='差异'&&t.peerStatus==='未中'&&t.peer.split(/(?=(?:..)*$)/u).sort().join('')===t.predicted.split(/(?=(?:..)*$)/u).sort().join(''),strict:t.state==='差异'&&t.narrowStatus==='命中',loss:t.state!=='差异'&&t.narrowStatus==='未中',weak:t.peerStatus==='弃答',alt:t.alt||t.title2||t.dubious,open:t.state==='未建模'})[k])
  $('#results').innerHTML=pager(hit,pg,15,arr=>`<div class="table"><table><thead><tr><th>起柱与栏次</th><th>主本原列</th><th>规则复算</th><th>排除三对后</th><th>留表推得</th><th>原页与参照</th></tr></thead><tbody>${join(arr,t=>`<tr><td><b>${t.source}</b>　${t.seq||''}<br>${t.name}</td><td><span class="pill">${t.actual}</span>${t.alt?'<br>武陵 '+e(t.alt):''}${t.dubious?'<br>暂读 '+e(t.dubious):''}${t.title2?'<br>异题 '+e(t.title2):''}</td><td class="${t.state==='差异'?'red':''}">${t.predicted||'—'}<br><small>${t.tier} · ${t.state}</small></td><td>${t.narrow||'—'}<br>${t.narrowStatus==='不参评'?'':t.narrowStatus}</td><td>${t.peer||'—'}　${t.peerStatus}${t.peers?'<br><small>'+t.peers+'</small>':''}</td><td><button class="btn cropbtn" data-slot="${t.pos}">${localShelf?'看两版':'看依据'}</button><br>${ref(t.id)} ${ref(t.other)}</td></tr>`)}</tbody></table></div>`)
  document.querySelectorAll('[data-slot]').forEach(b=>b.onclick=()=>compare(D.table[+b.dataset.slot]))
  pages(show);remember(['test',a,k,src,pg])
 }
 $('#clear').onclick=()=>{$('#query').value=$('#start').value='';$('#filter').value='all';show()}
 $('#query').oninput=()=>show();$('#filter').onchange=$('#start').onchange=()=>show();show(p)
}

function auditView(mode='compare',p=1){
 const tabs={compare:'跨册同式',diff:'合表异常',verify:'抽核记录',change:'修订履历',source:'底本与资料'}
 const heading=lead('校勘与追溯','同一式在不同册中出现，只说明八个字按相同次序排列。每处记录标明来源，保留书中疑点。')+
 `<div class="card"><div class="eyebrow">命式索引　／　含复见</div>${stats([[S.charts,'记录'],[S.partial,'缺项或局部'],[S.issues,'与起法不合'],[S.unique,'字齐去重后']])}<div class="action mini">${S.regular} 处合表，其中 M320 的第二造据印杀标识推排。X28 的先天换算式也已另标。合表只能检查结构，不能裁定原字。</div></div><div class="switch sep">${join(Object.entries(tabs),([k,t])=>link('#audit/'+k,t,k===mode?'on':''))}</div>`
 if(mode==='source')return heading+`<div class="group">${join(Object.entries(D.sources),([k,v])=>`<section class="paper"><h3>${k}　${v.name}　<small>${v.role} · ${v.count} 张</small></h3>${link(go('read',startPage[k]),'查阅定位')} ${localLink(localShelf?.docs[k],'本机底本 ↗')}<div class="mini">SHA-256　${v.sha}</div></section>`)}</div>`+sub('下载与复核')+files()
 let body=''
 if(mode==='compare')body=join(Object.entries(D.same),([g,ids])=>`<section class="paper"><div class="row"><h3 class="pill">${g}</h3>${link(go('lab',g),'复算')}</div>${join(ids,i=>`<div class="relation"><span>${D.names[i[0]]}　${e(P[i].title)}</span>${ref(i)}</div>`)}<details class="gap"><summary>并看各处提要</summary>${join(ids,i=>`<p>${ref(i)} ${e(P[i].text||D.entries.find(t=>t.kind==='摘记'&&t.refs[0]===i)?.body||P[i].title)}</p>`)}</details></section>`)
 if(mode==='change')body=join(D.changes,t=>`<section class="paper">${ref(t.id)}<div class="grid gap"><div><small>修订前 · 仅供追溯</small><p class="muted">${e(t.before)}</p></div><div><small>已回写</small><p>${e(t.after)}</p></div></div></section>`)
 if(mode==='diff')body=join(D.charts.filter(t=>!['合表','缺项'].includes(t.state)),t=>`<article class="paper"><div class="row"><h3>${ref(t.id)}　${t.g}　<small>${t.kind}</small></h3>${link(go('lab',t.g),'按原字复算')}</div><p class="red">${t.state}　·　反查月 ${t.month}　时 ${t.hour}</p><p>${e(D.checks.find(s=>s.id===t.id)?.finding)}</p>${viewImage(t.id,'放大原图 ↗')}</article>`)
 if(mode==='verify')body=join(D.checks,t=>`<article class="paper"><div class="row"><span>${ref(t.id)}　${e(t.where)}</span><span class="eyebrow">${e(t.status)}</span></div><p>${e(t.finding)}</p><div class="row">${viewImage(t.id,'原图 ↗')}${t.model?link(go('lab',t.id),'本例复算'):''}</div></article>`)
 return heading+`<div class="group">${body}</div>`
}
function compare(t){
 const m=$('#compare')
 function pane(id,r,tag){
  if(!localShelf)return `<section class="paper"><h3>${tag}　${ref(id)}</h3><p>${e(P[id].title)} · ${P[id].scan}</p><p>${e(tag==='主本'?t.actual:t.alt||t.dubious||'仅列参照位置，未另录异读。')}</p></section>`
  const [x,y,u,v]=r
  return `<section><div class="row">${ref(id)}<span>${tag}</span></div><div class="cut"><canvas aria-label="${e(tag)}原图" data-scan="${id}" data-bounds="${[x,y,u,v]}"></canvas></div></section>`
 }
 m.innerHTML=`<div class="row"><h2>${t.source}　${t.name}　${t.seq||''}</h2><button id="exit" aria-label="关闭对读">关闭</button></div><div class="grid gap">${pane(t.id,t.rect,'主本')+pane(t.other,t.rect2,'武陵')}</div><p>主本原列　<b>${t.actual}</b>　${t.alt?'武陵另列 '+e(t.alt):''} ${t.dubious?'武陵暂读 '+e(t.dubious):''}</p><p class="help">${e(t.note)} ${e(t.nameStatus)} ${t.audit?'本轮已回看主本原栏。':''} ${localShelf?"可点页码查阅研读本。":"项目版保留栏位与复算结果，本机版可并排放大两版影像。"}</p>`
 $('#exit').onclick=()=>m.close()
 m.querySelectorAll('canvas').forEach(c=>{
  let img=new Image(),[x,y,u,v]=c.dataset.bounds.split(',').map(Number)
  img.onload=()=>{x=Math.max(0,x-6);y=Math.max(0,y-10);c.width=Math.min(u+6,img.width)-x;c.height=Math.min(v+24,img.height)-y;c.getContext('2d').drawImage(img,x,y,c.width,c.height,0,0,c.width,c.height)}
  img.onerror=()=>c.parentElement.textContent='未能打开本机页图，请重新接入书架。'
  img.src=localShelf.pages[c.dataset.scan].image
 })
 m.showModal()
}
function render(){
 if($('#compare')?.open)$('#compare').close()
 let [page,...args]=location.hash.slice(1).split('/').map(s=>{try{return decodeURIComponent(s)}catch{return ''}})
 if(page!=='read'&&!Object.hasOwn(menu,page))page='desk'
 $('nav').innerHTML=join(Object.entries(menu),([k,v])=>link('#'+k,v,k===page?'on':''))
 $('#app').innerHTML=({desk,read:showReading,lab,test:testView,search:findView,audit:auditView})[page](...args)
 if(page==='read')bindReading()
 if(page==='test')bindTest(...args)
 if(page==='lab')bindLab(...args)
 if(page==='search')bindFind(...args)
 document.title=(menu[page]||"分册研读")+' · 梁湘润六册研读库'
 window.scrollTo(0,0)
}
try{document.documentElement.dataset.t=localStorage.getItem('book6theme')||'light'}catch{}
$('.theme').onclick=()=>{const x=document.documentElement.dataset;x.t=x.t==='dark'?'light':'dark';try{localStorage.setItem('book6theme',x.t)}catch{}}
window.onhashchange=render;render()
