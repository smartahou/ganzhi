import io, json
d = json.load(io.open("research/wuyun_liuqi_v2_20261206.json", encoding="utf-8"))
print(list(d))
print(json.dumps(d.get("meta", {}), ensure_ascii=False)[:1200])
for k, v in d.items():
    if isinstance(v, dict):
        print(k, list(v)[:20])
