"""离线核对本系列研读本的引文。Python 3.9+，仅使用标准库。"""
import argparse
from bisect import bisect_right
from collections import defaultdict
import hashlib
import json
from pathlib import Path

def load(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))

def digest(path):
    h = hashlib.sha256()
    with path.open('rb') as handle:
        for chunk in iter(lambda: handle.read(1048576), b''):
            h.update(chunk)
    return h.hexdigest()

def require(ok, message):
    if not ok:
        raise ValueError(message)

def positions(lines, term):
    """校读稿的行号与行内字符序号均从 1 起算，包含首尾，保留重叠命中。"""
    require(term and term.strip(), '空引文')
    starts, size = [], 0
    for line in lines:
        starts.append(size)
        size += len(line)
    def point(k):
        row = bisect_right(starts, k) - 1
        return [row+1, k-starts[row]+1]
    text = ''.join(lines)
    k = text.find(term)
    while k != -1:
        yield {'start':point(k), 'end':point(k+len(term)-1)}
        k = text.find(term, k+1)

def audit(root):
    ev = load(root/'研究摘录.json')
    pages = load(root/'逐页索引.json')
    source = ev['source']
    require(pages and source['sha256'], '缺少页索引或底本标识')
    by_page = {}
    for i,p in enumerate(pages,1):
        require(p['p']==i, f'页码跳号或重复，预期 PDF {i}')
        fp = (root/p['src']).resolve()
        require(fp.is_relative_to(root) and digest(fp)==p['sha256'], f'页图变化，PDF {i}')
        by_page[i] = p
    links, seen = defaultdict(list), set()
    for key in ('quotes','questions','conditions'):
        for obj in ev[key]:
            n, text, label = obj['p'], obj['quote'], obj['id']
            require((key,label) not in seen, '重复条目 '+label)
            seen.add((key,label))
            require(n in by_page, '页码越界 '+label)
            p = by_page[n]
            require((obj['image'],obj['imageSha256'],obj['printed']) ==
                    (p['src'],p['sha256'],p['printed']), '来源错位 '+label)
            links[n,text].append({'group':key,'id':label,'kind':obj.get('kind')})
    require(links,'没有引文')
    result, kinds = [], defaultdict(list)
    for (n,text), refs in sorted(links.items()):
        p = by_page[n]
        hits = list(positions(p['lines'],text))
        require(hits,f'PDF {n} 校读稿无此原句，{refs[0]["id"]}')
        kinds[n].extend(r['kind'] for r in refs)
        result.append({'source':source['sha256'], 'title':source['title'], 'p':n,
                       'printed':p['printed'], 'image':p['src'], 'imageSha256':p['sha256'],
                       'quote':text, 'uses':refs, 'matches':hits})
    body = sorted(p['p'] for p in pages if p['mode'] in ('正文','图文','表格'))
    headers = [i for i in body if i in kinds and set(kinds[i])=={'表题或栏名'}]
    missed = [i for i in body if i not in kinds]
    print(source['title'], '·',source['sha256'][:12])
    print(f'共 {len(seen)} 次引用，按底本、PDF 页、完整字串归并后为 {len(result)} 条，涉及 {len(kinds)} 页。')
    print('同页多处命中', [(x['p'],[r['id'] for r in x['uses']],len(x['matches'])) for x in result if len(x['matches'])>1])
    print('只摘表题或栏名的内容页', headers)
    print('没有摘引的内容页', missed)
    print('只检查页图、校读稿与摘引之间的对应关系。表题、重复命中和缺引页均需结合原图判断。')
    return result

def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('folder', type=Path, help='含研究摘录和逐页索引的研读本文件夹')
    ap.add_argument('--out', type=Path, help='可选，生成新的 JSONL 文件，不覆盖旧文件')
    args = ap.parse_args()
    try:
        result = audit(args.folder.resolve())
        if args.out:
            with args.out.open('x', encoding='utf8', newline='\n') as handle:
                for obj in result:
                    handle.write(json.dumps(obj,ensure_ascii=False,separators=(',',':'))+'\n')
    except (ValueError,KeyError,TypeError,OSError) as err:
        ap.exit(1,'未完成。'+str(err)+'\n')
if __name__ == '__main__':
    main()
