"""分段封存。第一步不读取被比较的大运，第二步不知道古籍结论。"""
import json
from pathlib import Path
import sys
from yuanhai.engine import continuity as m, dayun, experimental_r50 as previous
from yuanhai.tools.r9_external_strength import calendar_consistent

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs"
INPUTS = """癸丑 戊午 丙午 壬辰
壬戌 己酉 戊戌 乙卯
乙丑 甲申 甲辰 己巳
丙戌 壬辰 癸巳 甲寅
辛未 辛卯 壬辰 己酉
甲申 丙寅 甲申 庚午
庚戌 戊寅 癸未 癸丑
壬寅 壬子 壬辰 壬寅
癸酉 甲子 戊子 戊午
癸未 丁巳 甲午 庚午""".splitlines()


def _read(name):
    return json.loads((DOCS / ("r51_" + name + ".json")).read_bytes())


def _check(name, data, create=False):
    path = DOCS / ("r51_" + name + ".json")
    if create and not path.exists():
        path.write_bytes((json.dumps(data, ensure_ascii=False, indent=1) + "\n").encode("utf8"))
    if data != _read(name):
        raise ValueError("已有封存改变 " + name)


def _forecast(p, gz, pref, older):
    now = m.inspect(p, gz)
    events = previous.effects(p, gz)
    raw = now["假设"]["保留"]["五行"]
    return {"五行分": sum(previous.evaluate(events, pref).values()),
            "R50": sum(previous.evaluate(events, older).values()),
            "显位": {e:len(row["显"]) for e,row in raw.items()},
            "最少撤位": m.capacities(now)}


def first():
    inputs = _read("natal")
    if len(inputs) != len(INPUTS) or len(set(INPUTS)) != len(inputs):
        raise ValueError("重复或缺少原局")
    rows = []
    for i,(text, guess) in enumerate(zip(INPUTS, inputs), 1):
        p = text.split()
        if not calendar_consistent(p) or guess["四柱"] != p or guess["序"] != i:
            raise ValueError("原局次序或干支不合")
        if (guess["主张"] not in m.LINKS or guess["备选"] not in m.LINKS or guess["主张"] == guess["备选"]
                or not all(guess[k].strip() for k in ("理由","反证","异解"))):
            raise ValueError("需要不同解释与反证")
        pref = previous.weights(guess["取向"])
        old = previous.diagnose(p)[0]["取向"]
        predicted = {g:_forecast(p,g,pref,old) for forward in (True,False)
                     for g in dayun.dayun_sequence(p[1],forward,12)}
        rows.append({"序": i, "四柱": p, "原局试读": guess,
                     "自动": m.assess(p)["观察对象"], "各运": predicted})
    return {"原局与全运": rows, "假设顺序": list(m.WORLDS),
            "试验": "每盘一对完整大运，先看原局定要维持的相生段。主试为AI原局主张配程序撤位检验，"
                   "自主程序选原局最耐撤的段。比较同段只数显位、五行方向加法、旧R50、备选段及早晚基线。"
                   "四种假设按同一种逐对比较，有严格胜出且无反向才分胜负。分歧或全平记弃权。"
                   "第二步把两运同时给试读者，在不换原局主张的前提下直接比较。再交换顺序独立复读，"
                   "两次说法各自保留，只有偏好一致才记稳健答案。所有比较均为评注方向，非现实事件。"
                   "不计重盘、序列不合、半运和结果不明确。分列早晚和所有排除。"}


def decide(a,b,links):
    return m.order(a["最少撤位"], b["最少撤位"], links)


def second(pre):
    pairs = _read("pairs")
    readers = [_read("read_ab"), _read("read_ba")]
    if any(len(items) != len(pre["原局与全运"]) for items in [pairs]+readers):
        raise ValueError("对照不完整")
    rows = []
    for rec,pair,ab,ba in zip(pre["原局与全运"],pairs,*readers):
        u,v = pair
        if u == v or u not in rec["各运"] or v not in rec["各运"]:
            raise ValueError("运不在预判中")
        for item, asked in ((ab,pair),(ba,pair[::-1])):
            if (item["序"] != rec["序"] or item["两运"] != asked or item["偏取"] not in (u,v,"欠定")
                    or not item["依据"].strip() or item["主张"] != rec["原局试读"]["主张"]):
                raise ValueError("试读次序、依据或主张不合")
        a,b = [rec["各运"][x] for x in pair]
        lead,alt = [rec["原局试读"][k] for k in ("主张","备选")]
        def choose(sign):
            return u if sign > 0 else v if sign < 0 else "欠定"
        def count(row):
            return sum(row["显位"][e] for e in lead)
        results = {"锁定主张": choose(decide(a,b,[lead])), "锁定异解": choose(decide(a,b,[alt])),
                   "程序自选": choose(decide(a,b,rec["自动"])), "同段显位加总": choose(count(a)-count(b)),
                   "五行加总": choose(a["五行分"]-b["五行分"]), "R50": choose(a["R50"]-b["R50"]),
                   "直接甲": ab["偏取"], "直接乙": ba["偏取"],
                   "一致才选": ab["偏取"] if ab["偏取"] == ba["偏取"] else "欠定"}
        rows.append({"序":rec["序"], "四柱":rec["四柱"], "两运":pair, "偏取":results})
    return rows


if __name__ == "__main__":
    pre = first()
    _check("frozen", pre, True)
    print("核对原局与全运",len(pre["原局与全运"]))
    if "--pairs" in sys.argv:
        _check("decisions", second(pre), True)
        print("核对两种呈现顺序")
