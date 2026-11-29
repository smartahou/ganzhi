# -*- coding: utf-8 -*-
"""从 Wikidata Query Service 抓取“中国建制/政权建立”类的正面事件（P17=中国 + 起始年代）。
仅 1 次/分钟（WDQS 故障期限速）。合法开放数据（Wikidata CC0）。"""
import urllib.request, urllib.parse, ssl, json, time, sys
ctx = ssl.create_default_context(); ctx.check_hostname=False; ctx.verify_mode=ssl.CERT_NONE

QUERY = '''SELECT DISTINCT ?item ?itemLabel ?date ?typeLabel ?typeQ WHERE {
  ?item wdt:P17 wd:Q148 .
  ?item wdt:P585 ?date .
  ?item wdt:P31 ?type .
  FILTER(YEAR(?date)>=-900 && YEAR(?date)<=1911)
  ?type rdfs:label ?typeLabel . FILTER(LANG(?typeLabel)="zh")
  BIND(STRAFTER(STR(?type),"entity/") AS ?typeQ)
  SERVICE wikibase:label { bd:serviceParam wikibase:language "zh,en". }
} LIMIT 9000'''

def run(query, outpath):
    u = 'https://query.wikidata.org/sparql?format=json&query=' + urllib.parse.quote(query)
    for attempt in range(4):
        try:
            r = urllib.request.Request(u, headers={'User-Agent':'ganzhi-research/1.0 (academic research)',
                                                    'Accept':'application/sparql-results+json'})
            b = urllib.request.urlopen(r, timeout=120, context=ctx).read()
            d = json.loads(b); rows = d['results']['bindings']
            json.dump(rows, open(outpath, 'w', encoding='utf-8'), ensure_ascii=False)
            from collections import Counter
            c = Counter(x.get('typeLabel',{}).get('value','?') for x in rows)
            print('OK rows', len(rows), 'types', c.most_common(15))
            for x in rows[:6]:
                print('  e.g.', x.get('itemLabel',{}).get('value'), x.get('inception',{}).get('value'), x.get('typeLabel',{}).get('value'))
            return True
        except Exception as e:
            print('try', attempt, 'ERR', str(e)[:100]); time.sleep(75)
    return False

if __name__ == '__main__':
    run(QUERY, sys.argv[1] if len(sys.argv) > 1 else r'C:\projects\ganzhi\_tools\wd_establish.json')
