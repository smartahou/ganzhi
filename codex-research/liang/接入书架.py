"""仅读本机目录并创建一个被 Git 忽略的入口。不复制原书或摘录。"""
import argparse,json,hashlib
from pathlib import Path

def main():
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('source',type=Path,help='六册总库所在目录，内有总库.json')
    args=cli.parse_args()
    src=args.source.resolve()
    base=src.parent
    root=Path(__file__).resolve().parent
    pub=json.loads((root/'总库.json').read_text('utf-8'))
    data=json.loads((src/'总库.json').read_text('utf-8-sig'))
    if data.get('edition')=='research':raise ValueError('请指定含原册定位的本机总库')
    def uri(rel,digest=None):
        name,_,anchor=rel.partition('#')
        path=(base/name).resolve()
        if not path.is_relative_to(base) or not path.is_file():raise FileNotFoundError(path)
        if digest:
            h=hashlib.sha256()
            with path.open('rb')as f:
                for chunk in iter(lambda:f.read(1024*1024),b''):h.update(chunk)
            if h.hexdigest()!=digest:raise ValueError('书架材料与复核版本不一致 '+name)
        return path.as_uri()+('#'+anchor if anchor else '')
    docs={k:uri(data['sources'][k]['file'],v['sha']) for k,v in pub['sources'].items()}
    scans={r['id']:r['sha256'] for r in pub['scans']}
    images={}
    pages={}
    for i,ref in pub['pages'].items():
        x=data['pages'][i]
        if x['scan']!=ref['scan']:raise ValueError(i+' 的扫描定位不同')
        if x['scan'] not in images:images[x['scan']]=uri(x['image'],scans[x['scan']])
        pages[i]={'image':images[x['scan']],'url':uri(x['url'])}
    payload=json.dumps(dict(pages=pages,docs=docs),ensure_ascii=False,separators=(',',':')).replace('<',r'\u003c')
    html=(root/'index.html').read_text('utf-8')
    html=html.replace('</head>',"""<meta name="robots" content="noindex,nofollow"></head>""")
    html=html.replace('<script src="app.js">',"""<script>if(location.protocol==='file:')window.LOCAL_SHELF="""+payload+'</script><script src="app.js">')
    target=root/'本机研读.html'
    target.write_bytes(html.encode())
    print('已校验',len(docs),'份底本和',len(images),'张扫描。请用文件方式打开',target.name)
if __name__=='__main__':main()
