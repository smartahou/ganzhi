"""从指定书架只导出研究层，不复制源文件或自动识读文本。"""
from pathlib import Path
import argparse,hashlib,json,re,sys

root=Path(__file__).resolve().parent
def read(p):return json.loads(p.read_text('utf-8-sig'))
def write(p,d):
 text=json.dumps(d,ensure_ascii=False,indent=1)+'\n'
 if re.search(r'(?i)(?:[A-Z]:[\\/]|file:/{2}|data:image|base64,|\.pdf\b|\.epub\b|\.jpe?g\b|\.png\b)',text):
  raise ValueError('发现本机文件指向，停止导出 '+p.name)
 p.write_bytes(text.encode())
def slim(v):
 if type(v)==list:return [slim(x)for x in v]
 if type(v)==dict:return {k:slim(x)for k,x in v.items()if k not in {'quote','quotes','image','lines','file','url','book','links','sources','evidence','anchor','textRaw','ocr','blind','epub','member','proof','pdf','srcPath'}}
 return v
def export(s):
 raw=read(s/'总库.json')
 scans=read(s/'页图比对.json')
 d={k:slim(v)for k,v in raw.items()if k in {'names','pages','entries','summary','checks','changes','charts','same','examples','table','months','pairs','questions','hidden','oracle','variants','han','experiments'}}
 d['sources']={k:{a:v[a] for a in ('name','role','count','sha')} for k,v in raw['sources'].items()}
 for x in d['pages'].values():x['url']='index.html#read/'+x['id']
 for x in d['entries']:
  if x['id']=='E0365':x['limit']='讲者未确定天德合应取天干还是地支。'
  if x['id']=='E0482':x['limit']='课堂一处讲己丑，前卷 PDF 321、324 所列年柱为乙丑。'
  if x['kind']=='调候':
   # 两份卡片用了同一条替代用法的短摘，无法从短摘还原表格的三个字。
   if x['title']=='调候 · 丁午':
    x['body']='丁日午月，表中上列壬，下列庚、癸。印332的简释在火成局时另论壬、庚同透，无壬可参癸。只藏壬与壬透干要分开。'
    x['refs']=list(dict.fromkeys(x['refs']+['M51','M328','M332','X209','Y160']))
    continue
   orig=raw['entries'][int(x['id'][1:])-1]
   stems='、'.join(dict.fromkeys(re.findall('[甲乙丙丁戊己庚辛壬癸]',orig['quote'])))
   x['body']=(x['body']+' 'if x['body']else'')+('所涉天干有'+stems+'。取舍与顺序须查原栏。' if stems else '此处保留调候表定位，文字须查原栏。')
  if x['kind'] in ('日时','六法') and not x['body']:x['body']='按干支定位两版表格。具体断语仅在本机书架查阅。'
 for t in d['table']:
  if len(t['actual'])>6:raise ValueError(t['id'])
 d['scans']=[{k:t[k] for k in ('id','k','pdf','w','h','mae','corr','sha256')}for t in scans]
 def book(k):
  path=s.parent/raw['sources'][k]['book']
  return read(path.with_name('双册知识库.json'if k=='A'else '知识库.json'))
 j,a,m,f=map(book,'JAMX')
 themes=[]
 def topic(title,body,refs,kind,limit=''):
  rr=[]
  for ref in refs:
   ref=ref[0]+(ref[1:].zfill(3) if ref[0] in 'AB'else str(int(ref[1:])))
   if ref not in d['pages']:raise ValueError(ref)
   if ref not in rr:rr.append(ref)
  if not rr:raise ValueError(title)
  themes.append(dict(title=title,body=body,refs=rr,kind=kind,limit=limit))
 for t in j['further']:topic(t['title']+' · '+t['question'],t['contrast'],['J'+str(i)for i in t['pages']],'延伸阅读',t['exercise'])
 for t in j['comparisons']:topic(t['title']+' · '+t['question'],t['comment'],['J'+str(i)for i in t['pages']],'延伸阅读',t['limit'])
 for b in a['books']:
  for r in b['sections']:topic(r['name'],r['summary'],[b['key']+str(r['p'])],'讲堂导读')
 for t in a['guide']:
  for p in t['parts']:topic(p['title'],p['body'],p['refs'],'读法')
 for t in a['pairs']:topic(t['title'],'前卷　'+t['left']+'\n后卷　'+t['right']+'\n合读　'+t['answer'],t['refs'],'讲堂对读',t['limit'])
 for t in a['more']:topic(t['title'],t['note'],t['refs'],'延伸阅读',t['book']+' · '+t['at'])
 for t in m['issues']:topic(t['title'],t['body'],['M'+str(i)for i in t['refs']]+[('V' if k=='M'else k)+str(i) for k,i in t.get('more',[])],'主本校记')
 for t in f['topics']:topic(t['title'],t['body'],t.get('old',[])+t['refs'],'跨册专题',t['limit'])
 d['themes']=themes
 d['edition']='research'
 write(root/'总库.json',d)
 print('研究条目',len(d['entries']),'专题与延伸阅读',len(themes))
if __name__=='__main__':
 parser=argparse.ArgumentParser(description=__doc__)
 parser.add_argument('source',type=Path,help='本机六册总库目录')
 export(parser.parse_args().source.resolve())
