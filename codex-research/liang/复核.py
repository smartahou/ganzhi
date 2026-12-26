"""在临时目录干净重建并比对公开成果，不访问私人书架。"""
from pathlib import Path
from urllib.parse import unquote
import csv, json, re, shutil, sqlite3, subprocess, sys, tempfile
from collections import Counter
if not __debug__:raise RuntimeError('请保留断言')
root=Path(__file__).resolve().parent
def read(n):return (root/n).read_text('utf-8-sig')
def obj(n):return json.loads(read(n))
def approved():
    return {s[1:] for s in read('.gitignore').splitlines()if s.startswith('!')}
def privacy():
    allowed=approved()
    if (root.parent.parent/'.git').exists():
        git=subprocess.run(['git','ls-files','-z','--','.'],cwd=root,check=True,stdout=subprocess.PIPE)
        tracked=set(git.stdout.decode('utf-8').strip('\0').split('\0'))-{''}
        assert not tracked-allowed,('非清单文件',tracked-allowed)
    for f in allowed:
        assert not (root/f).is_symlink() and (root/f).is_file(),f
        assert not re.search(r'\.(?:pdf|epub|png|jpg|webp|tiff?|zip|7z|rar|txt)$',f,re.I),f
        if f=='研读总库.sqlite':continue
        text=read(f)
        forbidden=r'(?i)(?:\b[a-z]:[\\/]|file:/{3}[A-Z]:|data[:]image/|;base64[,]|%PDF-\d|/[U]sers/|/[h]ome/|[\w）)]\.(?:pdf|epub|jpe?g|png)\b)'
        assert not re.search(forbidden,text),('需检查文件路径或媒体',f)
        assert not re.search(r'[A-Za-z0-9+/]{1024,}',text),('异常载荷',f)
    print('文件范围及路径检查通过。核验清单不包含本机入口。',flush=True)
def check_data():
    d=obj('总库.json');p=d['pages'];rows=d['entries'];meta=d['summary']
    assert d['edition']=='research'
    def fields(v):
        if type(v)==dict:
            for k,u in v.items():
                assert k not in {'image','lines','quote','quotes','raw_json','ocr','pdfPath','localPath','file','rawText','base64','blind','proof','anchor'},k
                fields(u)
        elif type(v)==list:
            for u in v:fields(u)
    fields(d)
    assert len({t['id']for t in rows})==len(rows)==meta['total']
    ding=[r for r in rows if r['kind']=='调候' and r['title']=='调候 · 丁午']
    assert len(ding)==2
    for r in ding:
        assert all(stem in r['body'] for stem in '壬庚癸')
        assert {'M51','M328','M332','X209','Y160'}<=set(r['refs'])
    assert len(p)==meta['positions']
    scans={s['id']:s for s in d['scans']}
    assert len(scans)==meta['physical'] and set(scans)=={v['scan'] for v in p.values()}
    for key,src in d['sources'].items():
        assert {v['pdf'] for v in scans.values() if v['k']==key}==set(range(1,src['count']+1))
    for v in scans.values():
        assert v['id']==v['k']+'@'+str(v['pdf']) and v['mae']<8 and (v['corr'] is None or v['corr']>.70)
    for i,t in p.items():assert t['id']==i and t['url']=='index.html#read/'+i
    for v in rows+d['themes']+list(d['examples'].values()):
        assert v['refs']and all(r in p for r in v['refs']),v
    assert len(d['checks'])==len({r['id']for r in d['checks']})==meta['inspect']
    assert len(set(r['id']for r in d['changes']))==meta['corrections']
    assert all(t['id']in p for t in d['changes']+d['checks'])
    assert Counter(t['state']for t in d['table'])==meta['table']
    for v in d['table']:
        for f,i in [('rect','id'),('rect2','other')]:
            s=scans[p[v[i]]['scan']]
            x,y,X,Y=v[f];assert 0<=x<X<=s['w']and 0<=y<Y<=s['h']
    db=sqlite3.connect((root/'研读总库.sqlite').as_uri()+'?mode=ro',uri=True)
    assert db.execute('PRAGMA integrity_check').fetchone()==('ok',)
    assert not db.execute('PRAGMA foreign_key_check').fetchall()
    assert db.execute('select count(*) from origin').fetchone()[0]==meta['cards']
    assert db.execute('select count(*) from trace').fetchone()[0]==sum(len(v['refs']) for v in rows)
    assert db.execute('select count(*) from theme').fetchone()[0]==len(d['themes'])
    for sql in re.search(r'```sql\n(.+?)```',read('研读与建模规范.md'),re.S).group(1).split(';'):
        if sql.strip():assert db.execute(sql).fetchall(),sql
    def result(sql):return db.execute(sql).fetchone()
    assert result('select count(*),sum(narrow),sum(wide) from monthly')==(300,1,1)
    assert result("select count(*),sum(first_read='损') from monthly where excluded='' and ur!=''")==(16,11)
    assert result("select count(*),sum(first_read='损') from monthly where excluded='' and ur=''")==(206,52)
    assert result('select count(*),sum(selected),sum(missing),sum(head<>month) from month_focus')==(60,15,1,1)
    assert result('select count(distinct id) from month_source')==(300,)
    assert result('select count(second_read),sum(first_read<>second_read) from monthly')==(300,19)
    assert result("select count(*),sum(first_read='损') from monthly where excluded='' and first_read=second_read and ur!=''")==(16,11)
    assert result("select count(*) from reading_scope")== (14,)
    assert result("select count(distinct topic) from scope_ref")== (14,)
    assert result("select count(*) from monthly a join monthly b on a.chart=b.chart and b.seq=a.seq+60 where a.n<>b.n or a.month<>b.month or a.pillars<>b.pillars")== (0,)
    for condition,expected in [
        ('1',(120,44)),('luck_a=luck_b',(67,31)),
        ("luck_a=luck_b and excluded_a='' and excluded_b=''",(42,21)),
        ('kept',(39,21)),('kept and tag_equal',(33,18)),
        ("kept and chart='X1'",(5,4)),("kept and chart='X2'",(34,17)),
        ("kept and not ((chart='X1' and year_a='壬申') or (chart='X2' and year_a='乙巳'))",(30,14))]:
        assert result('select count(*),sum(label_equal) from month_repeat where '+condition)==expected
    assert result("select count(*) from month_repeat where kept and tag_equal and year_tag_a<>''")== (0,)
    repeated=set()
    for case in obj('月批样本.json')['charts']:
        years=case['years']
        for a,b in zip(years,years[5:]):
            for n,(x,y) in enumerate(zip(a['months'],b['months'],strict=True),1):
                luck=lambda t:t['luck'][n-1]if isinstance(t['luck'],list)else t['luck']
                ok=lambda t,r:not any(i<=n<=j for i,j in t['groups']) and not r.get('issue') and r['first']!='录' and r['first']==r['repeat']
                kept=luck(a)==luck(b)and ok(a,x)and ok(b,y)
                repeated.add((case['id'],n,a['year'],b['year'],x['first'],y['first'],int(kept)))
    assert repeated==set(db.execute('select chart,n,year_a,year_b,label_a,label_b,kept from month_repeat'))
    counts=Counter(db.execute('select label_a,label_b from month_repeat where kept'))
    assert [[counts[x,y] for y in '进守损兼']for x in '进守损兼']==[[11,2,2,1],[4,3,3,0],[1,1,7,1],[1,2,0,0]]
    sql=re.search(r'```sql\n(.+?)```',read('从冲合到人事.md'),re.S).group(1)
    assert len(db.execute(sql).fetchall())==3
    for ref in ['M279','M280','X345','X348','X349','F62','F63','F71']:
        history=[r for r in d['changes']if r['id']==ref]
        assert history[-1]['after']==p[ref]['text'] and history[-1]['after']!=history[-1]['before']
        for prior,later in zip(history,history[1:]):assert prior['after']==later['before']
        assert any(r['body']==p[ref]['text']and ref in r['refs']for r in rows)
    print('14 组书证、120 对同月、39 对主比较与八条校订核对通过。')
    for item,ref,pg in db.execute('select id,ref,print_pages from monthly'):
        sources={k for k, in db.execute('select ref from month_source where id=?',(item,))}
        assert ref in sources
        for n in pg.split():
            k='M'+n if ref.startswith('M')else 'X'+str((int(n)+4)//2)
            assert k in sources and n in str(p[k]['mark']),(k,n)
    sql=re.search(r'```sql\n(.+?)```',read('月批复验.md'),re.S).group(1)
    assert len(db.execute(sql).fetchall())==6
    for f in ['months.js','月批对读.js','app.js','月批结果.js']:
        subprocess.run(['node','--check',str(root/f)],check=True)
    print('300 月、60 个选月位置、页号及月批结果复算通过。')
    db.close()
    for name in approved():
        if not name.endswith(('.html','.md')):continue
        text=read(name)
        links=re.findall('href="([^"]+)"',text) if name.endswith('.html')else re.findall(r'\]\(([^)]+)\)',text)
        for v in links:
            file,_,anchor=unquote(v).partition('#')
            if file:assert file in approved(),(name,v)
            if anchor.startswith(('search/','read/')) and re.fullmatch('[A-Z][0-9]+',anchor.split('/')[1]):
                assert anchor.split('/')[1]in p,(name,v)
            if anchor.startswith('lab/'):assert anchor[4:]in d['examples'],(name,v)
    print(len(rows),'条知识记录，',len(d['themes']),'条专题，',len(p),'个位置，引用、坐标、报告和数据库校验通过。',flush=True)
def rebuild():
    with tempfile.TemporaryDirectory(prefix='liang-rebuild-')as tmp:
        path=Path(tmp)
        for f in ['取象证据.csv','从冲合到人事.md','月批复验.md','月批检验约定.md','月批样本.json','months.js','月批实验.js','总库.json','模型测试.js','model.js','模型测试结果.json','构建.py','同式隔离.py','复核报告.md','研读与建模规范.md']:
            shutil.copyfile(root/f,path/f)
        subprocess.run([sys.executable,str(path/'构建.py')],cwd=path,check=True,stdout=subprocess.PIPE)
        db=sqlite3.connect((root/'研读总库.sqlite').as_uri()+'?mode=ro',uri=True)
        new=sqlite3.connect(path/'研读总库.sqlite')
        assert list(db.iterdump())==list(new.iterdump()),'SQLite 重建不一致'
        db.close();new.close()
        for f in path.iterdir():
            if f.suffix=='.sqlite' or f.is_dir():continue
            assert f.read_bytes()==(root/f.name).read_bytes(),f.name
        with (path/'同式隔离.csv').open(encoding='utf-8-sig',newline='')as f:folds=list(csv.reader(f))[1:]
        assert len(folds)==637 and sum(int(v[-2])for v in folds)==429 and sum(int(v[-1])for v in folds)==572
        print('干净重建与发布文件一致。60 组月序、双向关系、留表实验、49 组例及同式隔离回归通过。')
if __name__=='__main__':privacy();check_data();rebuild()
