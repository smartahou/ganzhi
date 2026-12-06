import json, sys

path = sys.argv[1]
d = json.load(open(path, encoding='utf-8'))
print(json.dumps(d, ensure_ascii=False, indent=1))
