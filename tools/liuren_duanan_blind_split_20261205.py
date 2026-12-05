import hashlib, io, json, random
p = r"research\liuren_duanan_cases_20261205.json"
d = json.load(io.open(p, encoding="utf-8"))
sel = [c for c in d["cases"] if c["has_judgment"] and c["has_verification_marker"]]
sel.sort(key=lambda c: c["num"])
random.seed(20261205)
random.shuffle(sel)
dev = [c["num"] for c in sel[:15]]
holdout = [c["num"] for c in sel[15:]]
h = hashlib.sha256(io.open(p, "rb").read()).hexdigest()
out = {
    "date": "2026-12-05",
    "source_file": p,
    "sha256": h,
    "n_total": len(d["cases"]),
    "n_with_judgment_and_verification": len(sel),
    "dev_nums": dev,
    "holdout_nums": holdout,
    "protocol": "先在 dev（已知判断与应验）上完成规则冻结；holdout 结果不得在冻结前读取，揭晓后只用于一次性盲测评分。",
}
io.open(r"research\liuren_duanan_blind_20261205.json", "w", encoding="utf-8").write(json.dumps(out, ensure_ascii=False, indent=1))
print(out)
