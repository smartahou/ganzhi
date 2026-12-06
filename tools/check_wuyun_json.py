import io, json
for f in ["research/wuyun_liuqi_propositions_20261216.json", "research/wuyun_predictions_2026_2035_20261216.json", "research/wuyun_tianfu_tianxing_20261216.json"]:
    d = json.load(io.open(f, encoding="utf-8"))
    print(f, "OK", len(d.get("propositions", d.get("predictions", d.get("rows", [])))))
