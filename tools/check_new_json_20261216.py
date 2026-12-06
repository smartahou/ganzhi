import io, json, os
files = [
 "research/wuyun_liuqi_propositions_20261216.json",
 "research/wuyun_predictions_2026_2035_20261216.json",
 "research/liuren_duanan_index_20261216.json",
 "research/liuren_duanan_unified_20261216.json",
 "research/liuren_duanan_audit60_20261216.json",
 "research/blind_b_inputs_20261216.json",
 "research/blind_b_answers_20261216.json",
 "research/blind_b_predictions_20261216.json",
 "research/liuren_duanan_blind_20261205.json",
]
for f in files:
    d = json.load(io.open(f, encoding="utf-8"))
    n = len(d.get("rows") or d.get("items") or d.get("cases") or d.get("propositions") or [])
    print(f, "OK", n)
