"""用公开研究数据离线复算和构建下载文件。无需原书或网络。"""
from pathlib import Path
import csv,sys,re,json,subprocess,sqlite3
from collections import Counter,defaultdict
if not __debug__:raise RuntimeError('请保留断言')
root=Path(__file__).resolve().parent
data=json.loads((root/'总库.json').read_text('utf-8'))
P,R,tab,docs,sources,charts,cases,audit,same=(data[k]for k in 'pages entries table scans sources charts examples checks same'.split())
g='甲乙丙丁戊己庚辛壬癸';z='子丑寅卯辰巳午未申酉戌亥'
cy=[g[j%10]+z[j%12]for j in range(60)]
def pack(d):return json.dumps(d,ensure_ascii=False,separators=(',',':'))
def write(n,s):(root/n).write_bytes(s.encode('utf-8'))
def save(n,d):write(n,pack(d)+'\n')
def outcsv(n,head,rows):
 with (root/(n+'.csv')).open('w',encoding='utf-8-sig',newline='')as f:
  w=csv.writer(f,lineterminator='\n');w.writerow(head);w.writerows(rows)
# 只对能精确定义的表栏提出候选。凡有多个关系都分别取值。
def cand(a,name):
 i=cy.index(a);b=z.index(a[1]);n=g.index(a[0]);j=n//2
 if name=='伏吟':return [a]
 if name in ['空亡','沖空']:
  return [z[(b-n-2+d+(6 if name=='沖空'else 0))%12]for d in range(2)]
 ops={'天合地合':(5,1),'天合地沖':(5,6),'天比地沖':(0,6),'天克地沖':(4,6),'克天地沖':(-4,6),'天生地沖':(2,6),'生天地沖':(-2,6),'天生地合':(2,1),'生天地合':(-2,1),'地比天克':(4,0),'地比克天':(-4,0),'地比天合':(5,0)}
 if name not in ops:
  if name=='天比地合':
   t=next(x for x in ['申子辰','亥卯未','寅午戌','巳酉丑']if a[1]in x)
   return [a[0]+r for r in t if r!=a[1] and t[1]in [a[1],r]]
  if not name.endswith('地刑'):return None
  def punish(x,y):
   if x==y:return x in '辰午酉亥'
   return any(x in w and y in w for w in ['子卯','寅巳申','丑未戌'])
  def hit(x):
   return {'天合':abs(n-g.index(x))==5,'天比':x==a[0],'天克':(g.index(x)//2-j)%5==2,'克天':(g.index(x)//2-j)%5==3,'天生':(g.index(x)//2-j)%5==1,'生天':(g.index(x)//2-j)%5==4}[name[:2]]
  return [v for v in cy if hit(v[0]) and punish(a[1],v[1])]
 step,mode=ops[name];bz=z[(1-b)%12 if mode==1 else (b+mode)%12]
 def match(x):
  if abs(step)in [0,5]:return x==g[(n+step)%10]
  return g.index(x)//2==(j+step//2)%5
 return [v for v in cy if v[1]==bz and match(v[0])]

for t in tab:
 want=cand(t['source'],t['name']);actual=t['actual']
 v=''.join(want)or'無'if want is not None else ''
 status='未建模' if want is None else '一致'if actual==v else '异序' if len(v)>2 and sorted(actual[i:i+2]for i in range(0,len(actual),2))==sorted(want)else'差异'
 assert (v,status)==(t['predicted'],t['state']), t['pos']
prior=[t.copy()for t in tab]
def unpack(v):
 if v=='無':return []
 if not v or len(v)%2:return None
 vals=[v[i:i+2]for i in range(0,len(v),2)]
 return vals if all(a in cy for a in vals)else None
def score(v,u):
 if not u:return '弃答'
 if v==u:return '命中'
 if unpack(v)!=None and unpack(u)!=None and sorted(unpack(v))==sorted(unpack(u)):return '命中'
 return '未中'
groups=defaultdict(list)
for r in tab:
 if r['name'] in ['空亡','沖空','反吟']:continue
 p=r['source'];val=unpack(r['actual'])
 if val is not None:
  pattern=tuple(sorted(((g.index(t[0])-g.index(p[0]))%10,t[1])for t in val))
  groups[r['name'],p[1]].append((p,pattern))
for r in tab:
 p=r['source'];name=r['name']
 r.update(peer='',peerStatus='不参评',peers='',narrow='',narrowStatus='不参评')
 if name.endswith('地刑'):
  accepted=[a for a in unpack(r['predicted']) if ''.join(sorted([p[1],a[1]]))not in {''.join(sorted(x))for x in ['丑未','寅申','巳申']}]
  r['narrow']=''.join(accepted)or'無';r['narrowStatus']=score(r['actual'],r['narrow'])
 if name in ['空亡','沖空','反吟']:continue
 by=defaultdict(set)
 for src,pattern in groups[name,p[1]]:
  if p!=src:by[src].add(pattern)
 votes=Counter(next(iter(t)) for t in by.values() if len(t)==1)
 if votes and votes.most_common(1)[0][1]>=3:
  winner=votes.most_common(1)[0][0]
  r['peer']=''.join(g[(g.index(p[0])+diff)%10]+bb for diff,bb in winner)or'無'
  r['peers']=' '.join(a for a,t in by.items()if t=={winner})
  assert p not in r['peers'].split()
 r['peerStatus']=score(r['actual'],r['peer'])
stats=dict(scored=Counter(t['peerStatus']for t in tab),narrow=Counter(t['narrowStatus']for t in tab))
for label,arr in [('all',tab),('刑',[t for t in tab if t['name'].endswith('地刑')]),('compare',[t for t in tab if t['peer']])]:
 stats[label]=dict(n=len(arr),base=sum(t['state']in ['异序','一致']for t in arr),peer=sum(t['peerStatus']=='命中'for t in arr),strict=sum(t['narrowStatus']=='命中'for t in arr))
stats['flags']=sum(t['peerStatus']=='未中'and t['state']=='差异'and score(t['peer'],t['predicted'])=='命中'for t in tab)
stats['gain']=sum(t['state']=='差异' and t['narrowStatus']=='命中' for t in tab)
stats['lost']=sum(t['state']in ['一致','异序'] and t['narrowStatus']=='未中' for t in tab)
stats['shared']=sum(t['peerStatus']=='未中'and t['state']=='差异'and score(t['peer'],t['predicted'])=='命中'and t['id']=='M213'for t in tab)
for t in tab:
 t['flag']=t['peerStatus']=='未中'and t['state']=='差异'and score(t['peer'],t['predicted'])=='命中'
 t['audit']=t['state'] in ['差异','异序']
print('留表',stats)


assert tab==prior and data['experiments']==stats
save('修订履历.json',data['changes'])
save('页图比对.json',docs)
write('统一知识卡.jsonl',''.join(pack(r)+'\n'for r in R))
outcsv('四柱复核',['位置','年到时','来源','对表','反查月','反查时','可作常规复算','跨册同式'],([r[k]for k in ['id','g','kind','state','month','hour','eligible','cross']]for r in charts))
outcsv('逐项对表',['印页','起柱','序号','栏名','原列','层次','候选值','判别','武陵位置','武陵异读','武陵异题','武陵栏数字形暂读','说明'],([r[k]for k in ['id','source','seq','name','actual','tier','predicted','state','other','alt','title2','dubious','note']]for r in tab))
outcsv('同式对读',['年到时','定位','涉及册数'],([v,' '.join(ids),len(set(i[0]for i in ids))]for v,ids in same.items()))
outcsv('回图抽核',['位置','栏位','类型','核对说明','扫描定位'],([t['id'],t['where'],t['status'],t['finding'],P[t['id']]['scan']]for t in audit))


outcsv('留表实验',['来源','起柱','栏名','项','原列','基础或探索','原判','半刑排除后','排除后比对','其他表推得','支持起柱','留表比对'],([r[k]for k in 'id source name seq actual predicted state narrow narrowStatus peer peers peerStatus'.split()]for r in tab))
write('data.js','window.STUDY='+pack(data)+';')
subprocess.run(['node',str(root/'月批实验.js')],check=True)
month_source=(root/'月批结果.js').read_text('utf-8').strip()
monthly=json.loads(month_source.removeprefix('window.MONTHS=').removesuffix(';'))
db=root/'构建中.sqlite'
if db.exists():raise FileExistsError(db)
con=sqlite3.connect(db)
con.executescript("""
PRAGMA foreign_keys=ON;
CREATE TABLE source(code TEXT PRIMARY KEY, title,pages,sha256,role);
CREATE TABLE scan(id TEXT PRIMARY KEY, source TEXT REFERENCES source(code), pdf INTEGER, sha256,mae,correlation, UNIQUE(source,pdf));
CREATE TABLE page(ref TEXT PRIMARY KEY, scan TEXT REFERENCES scan(id), mark,side,title,comment,notes,reader);
CREATE TABLE entry(id TEXT PRIMARY KEY,category,title,body,boundary);
CREATE TABLE origin(id TEXT PRIMARY KEY REFERENCES entry(id), reader_code, line INTEGER);
CREATE TABLE theme(idx INTEGER PRIMARY KEY, category, title, body, boundary, refs);
CREATE TABLE evidence(id TEXT REFERENCES entry(id), ref TEXT REFERENCES page(ref),seq INTEGER, PRIMARY KEY(id,ref));
CREATE INDEX link_page ON evidence(ref);
CREATE TABLE chart(idx INTEGER PRIMARY KEY, ref TEXT REFERENCES page(ref), pillars,kind,state,month_expected,hour_expected,eligible);
CREATE INDEX chart_pillars ON chart(pillars);
CREATE TABLE relation(idx INTEGER PRIMARY KEY, ref TEXT REFERENCES page(ref), start,field,seq,printed,tier,candidate,verdict,peer,peerStatus,voters,narrow,narrowStatus);
CREATE TABLE audit(ref TEXT PRIMARY KEY REFERENCES page(ref), area, verdict,review);
CREATE TABLE example(id TEXT PRIMARY KEY, pillars,luck,year,month,expected,refs);
CREATE VIEW repeated AS SELECT pillars,count(*) AS occurrences,group_concat(ref,' ') AS refs FROM chart WHERE state!='缺项' GROUP BY pillars HAVING count(distinct substr(ref,1,1))>1;
CREATE VIEW trace AS SELECT e.id,e.category,e.title,l.seq,p.ref,p.reader,p.mark,s.source,s.[pdf],s.id AS scan FROM entry e JOIN evidence l ON e.id=l.id JOIN page p ON p.ref=l.ref JOIN scan s ON s.id=p.scan;
""")
def push(t,vals):
 rows=list(vals);con.executemany('INSERT INTO '+t+' VALUES('+','.join('?'for _ in rows[0])+')',rows)
push('source',[(k,t['name'],t['count'],t['sha'],t['role'])for k,t in sources.items()])
push('scan',[[t[k]for k in 'id k pdf sha256 mae corr'.split()]for t in docs])
push('page',[[t[k]for k in 'id scan mark side title text note url'.split()]for t in P.values()])
push('entry',[[r[k]for k in 'id kind title body limit'.split()]for r in R])
push('origin',[(t['id'],*t['src'].split('#'))for t in R if t['src']])
push('theme',[(i,t['kind'],t['title'],t['body'],t['limit'],' '.join(t['refs']))for i,t in enumerate(data['themes'],1)])
push('evidence',[(t['id'],v,j)for t in R for j,v in enumerate(t['refs'],1)])
push('chart',[[i]+[t[k]for k in 'id g kind state month hour eligible'.split()]for i,t in enumerate(charts,1)])
push('relation',[[i]+[t[k]for k in 'id source name seq actual tier predicted state peer peerStatus peers narrow narrowStatus'.split()]for i,t in enumerate(tab,1)])
push('audit',[[t[k]for k in 'id where status finding'.split()]for t in audit])
push('example',[[i]+[t[k]for k in 'pillars luck year month expect'.split()]+[' '.join(t['refs'])]for i,t in cases.items()])
assert con.execute('pragma integrity_check').fetchone()[0]=='ok'and not con.execute('pragma foreign_key_check').fetchall()
assert con.execute('select count(*) from repeated').fetchone()[0]==len(same)
con.executescript('''
CREATE TABLE monthly(id TEXT PRIMARY KEY,seq INTEGER UNIQUE,chart,pillars,year,luck,n INTEGER,month,ur,yr,edge,next,narrow INTEGER,wide INTEGER,
  first_read,second_read,gist,batch,excluded,issue,note,disagreement,ref TEXT REFERENCES page(ref),print_pages);
CREATE TABLE month_source(id TEXT REFERENCES monthly(id),ref TEXT REFERENCES page(ref),PRIMARY KEY (id,ref));
CREATE TABLE month_focus(year,luck,n INTEGER,month,head,ur,yr,selected INTEGER,missing INTEGER,
  match_u,match_y,triple INTEGER,note,ref TEXT REFERENCES page(ref),print_page INTEGER,PRIMARY KEY (year,luck,n));
CREATE INDEX monthly_relation ON monthly(ur,yr);
''')
push('monthly',[[r['id'],i,*[r.get(k) for k in 'chart pillars year luck n month ur yr edge next narrow wide first repeat gist group excluded issue note why'.split()],
  r['refs'][0],' '.join(map(str,r['pages']))] for i,r in enumerate(monthly['rows'],1)])
push('month_source',[(r['id'],ref) for r in monthly['rows']for ref in r['refs']])
push('month_focus',[[*[r[k]for k in 'year luck n month head ur yr selected missing'.split()],
  ' '.join(r['matchU']),' '.join(r['matchY']),r['triple'],r['note'],r['ref'],r['page']]for r in monthly['focus']])
# 同造相隔五年的两个月按月序对齐。原样保留因换运、合批等原因未进入主比较的配对。
con.executescript('''
CREATE TABLE reading_scope(topic TEXT PRIMARY KEY, print_pages, given_info, assumptions, reading, boundary, followup);
CREATE TABLE scope_ref(topic TEXT REFERENCES reading_scope(topic), ref TEXT REFERENCES page(ref), PRIMARY KEY(topic,ref));
CREATE VIEW month_repeat AS
WITH pairs AS (
 SELECT a.seq, a.chart, a.n, a.month, a.year year_a, b.year year_b, a.luck luck_a, b.luck luck_b,
        a.yr year_tag_a, b.yr year_tag_b, a.ur luck_tag_a, b.ur luck_tag_b,
        a.first_read label_a, b.first_read label_b, a.second_read repeat_a, b.second_read repeat_b,
        a.gist text_a, b.gist text_b, a.ref ref_a, b.ref ref_b,
        a.print_pages print_a, b.print_pages print_b, a.excluded excluded_a, b.excluded excluded_b,
        a.first_read=b.first_read label_equal, a.yr=b.yr tag_equal,
        CASE WHEN a.luck<>b.luck THEN '大运不同'
             WHEN a.excluded<>'' OR b.excluded<>'' THEN '合批、录或疑栏'
             WHEN a.first_read IS NOT a.second_read OR b.first_read IS NOT b.second_read THEN '复读分歧'
             ELSE '' END reason
 FROM monthly a JOIN monthly b ON a.chart=b.chart AND b.seq=a.seq+60
)
SELECT *, reason='' kept FROM pairs;
''')
with (root/'取象证据.csv').open(encoding='utf-8-sig',newline='')as f:
 notes=list(csv.reader(f))[1:]
push('reading_scope',[[v[0],*v[2:]]for v in notes])
push('scope_ref',[(v[0],ref)for v in notes for ref in v[1].split()])
head='顺序 命例 月序 月柱 前次流年 后次流年 前次大运 后次大运 前岁月 后岁月 前运月 后运月 前次初读 后次初读 前次复读 后次复读 前次意译 后次意译 前次位置 后次位置 前次印页 后次印页 前次疑项 后次疑项 两次同类 岁月三项相同 首项剔除原因 主比较'.split()
pairs=con.execute('SELECT * FROM month_repeat ORDER BY seq')
assert len(pairs.description)==len(head)
outcsv('五年同月',head,pairs)
con.commit();con.close()
db.replace(root/'研读总库.sqlite')


subprocess.run(['node',str(root/'模型测试.js')],check=True)
subprocess.run([sys.executable,str(root/'同式隔离.py')],check=True)
# 研读报告和规范的离线阅读稿。只支持本库所用的标题、段落、列表、表格和代码。
import html
def doclink(m):
 label,dest=m.groups()
 if dest.endswith('.md')and dest!='README.md':dest=dest[:-3]+'.html'
 if not re.fullmatch(r'[\w.]+(?:#[\w/]+)?',dest):raise ValueError(dest)
 return '<a href="'+dest+'">'+label+'</a>'
def inline(s):
 s=html.escape(s)
 s=re.sub(r'\[([^\]]+)\]\(([^)]+)\)',doclink,s)
 s=re.sub(r'\*\*([^*]+)\*\*',r'<strong>\1</strong>',s)
 return re.sub(r'`([^`]+)`',r'<code>\1</code>',s)
def formatdoc(name,other):
 body=[];nav=[];lines=(root/(name+'.md')).read_text('utf-8-sig').splitlines();i=0
 while i<len(lines):
  s=lines[i].strip();i+=1
  if not s:continue
  if s.startswith('```'):
   j=lines.index('```',i)
   body.append('<pre><code>'+html.escape('\n'.join(lines[i:j]))+'</code></pre>');i=j+1;continue
  if s.startswith('|'):
   i+=1;body.append('<div class="table" tabindex="0"><table>')
   cells=lambda line:[inline(t.strip()) for t in line.strip().strip('|').split('|')]
   heads=cells(s);body.append('<thead><tr>'+''.join('<th>'+h+'</th>'for h in heads)+'</tr></thead><tbody>')
   while i<len(lines)and lines[i].startswith('|'):
    v=cells(lines[i]);assert len(v)==len(heads)
    body.append('<tr>'+''.join('<td>'+q+'</td>'for q in v)+'</tr>');i+=1
   body.append('</tbody></table></div>');continue
  if s.startswith('#'):
   a,t=s.split(' ',1);k=len(a);n='h'+str(i)
   if k==2:nav.append('<a href="#'+n+'">'+inline(t)+'</a>')
   body.append(f'<h{k} id="{n}">{inline(t)}</h{k}>');continue
  if re.match(r'^(-|\d+\.) ',s):
   tag='ul'if s.startswith('-')else'ol';exp=r'^- 'if tag=='ul'else r'^\d+\. '
   i-=1;body.append('<'+tag+'>')
   while i<len(lines)and re.match(exp,lines[i]):
    body.append('<li>'+inline(re.sub(exp,'',lines[i]))+'</li>');i+=1
   body.append('</'+tag+'>');continue
  body.append('<p>'+inline(s)+'</p>')
 txt='''<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>'''+name+''' · 梁湘润六册研读库</title><link rel="stylesheet" href="style.css"><style>
 .article{display:grid;grid-template-columns:218px minmax(0,1fr);gap:34px;align-items:start;padding-top:34px}
 .article aside{position:sticky;top:16px;font-size:14px}.article aside a{display:block;padding:8px 0}
 .article article{min-width:0;padding:clamp(16px,3vw,42px);font-size:16px;line-height:1.95}
 .article p,.article li{margin:0 0 14px}.article h2{border-top:1px solid var(--line);margin-top:34px;padding-top:24px}.article h3{margin:24px 0 12px}
 .article li::marker{color:var(--deep)}.article ul,.article ol{padding-left:1.5em}.article pre{background:var(--bg);padding:14px;overflow:auto;font-size:14px}
 .article .table{margin:16px 0 24px}.article td,.article th{min-width:65px;padding:9px;line-height:1.75}.article td:first-child{min-width:122px}
 .article td:only-child,.article td:first-child:nth-last-child(2){min-width:108px;width:23%}.article td:nth-child(2):last-child{min-width:178px}
 .article table:has(th:nth-child(7)) td:first-child{min-width:165px}.article article a{text-decoration:underline;text-underline-offset:4px}
 .article h2{scroll-margin-top:16px}header .shell.row{min-height:66px;padding:10px 0}
 @media(max-width:940px){.article{grid-template-columns:minmax(0,1fr);gap:14px;padding-top:14px}.article aside{position:static;padding:10px 16px}.article aside a{display:inline-block;margin-right:13px;padding:3px 0}.article article{font-size:15px}.article article h1{font-size:24px}}
 @media print{.article{display:block;padding:0;width:100%}.article aside,header,footer{display:none}.article .table,.article pre{white-space:normal;overflow:visible}.article th,.article td{min-width:0;font-size:10pt;white-space:normal}.article tr{break-inside:avoid}}
 </style></head><body><header><div class="shell row"><a class="brand" href="index.html"><span>六</span>梁湘润研读库</a><div class="tags"><a href="'''+other+'''.html">'''+other+'''</a><a href="'''+name+'''.md" download>保存文稿 ↓</a><button class="theme" aria-label="切换明暗主题">◐</button></div></div></header>
 <main class="shell article"><aside class="card">''' +''.join(nav)+'''</aside><article class="card">'''+''.join(body)+'''</article></main><footer class="shell"><a href="index.html">回到六册总库</a>　／　<a href="#">回到页首 ↑</a></footer>
 <script>const theme=document.documentElement.dataset;try{theme.t=localStorage.getItem('book6theme')||'light'}catch{}document.querySelector('.theme').onclick=()=>{theme.t=theme.t==='dark'?'light':'dark';try{localStorage.setItem('book6theme',theme.t)}catch{}}</script></body></html>'''
 write(name+'.html',txt)
formatdoc('复核报告','研读与建模规范')
formatdoc('研读与建模规范','复核报告')



formatdoc('同式隔离','复核报告')

formatdoc('月批复验','月批检验约定')
formatdoc('月批检验约定','月批复验')

formatdoc('从冲合到人事','月批复验')
