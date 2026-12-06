import io, json
files = [
 "liuren_duanan_deepseek_213_20261206.json",
 "liuren_duanan_index_20261206.json",
 "liuren_duanan_holdout_input_20261206.json",
 "liuren_duanan_holdout_answers_20261206.json",
 "c2_holdout_registry_20261206.json",
]
for f in files:
    print("\n###", f)
    d = json.load(io.open("research/" + f, encoding="utf-8"))
    print("keys", list(d)[:15])
    print("meta", json.dumps(d.get("meta", {}), ensure_ascii=False)[:700])
    for k in ("cases", "rows", "items"):
        if k in d:
            print("n_" + k, len(d[k]))
            if d[k]:
                print("sample", json.dumps(d[k][0], ensure_ascii=False)[:500])
            break
