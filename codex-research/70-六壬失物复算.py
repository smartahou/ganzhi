# -*- coding: utf-8 -*-
"""《断案》亡盗段的失金银复得复算，以及互不代用的捕盗检查。"""

import argparse
import json
import sys
from collections import Counter
from functools import lru_cache
from pathlib import Path


sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import liuren_foundations_20261203 as foundation
import liuren_nine_v03 as nine


BRANCHES = foundation.BRANCHES
INDEX = foundation.BIDX
DAYS = {foundation.jiazi(n): n for n in range(60)}
CONFIGS = nine.make_configs()
CONFIG = CONFIGS[0]  # 顺数、计起点、计本气、己寄未（团队既有口径）
DAY_HOURS = "卯辰巳午未申"
GENERALS = "贵人 螣蛇 朱雀 六合 勾陈 青龙 天空 白虎 太常 玄武 太阴 天后".split()
GUIREN = dict(zip("甲乙丙丁戊己庚辛壬癸", "丑未 子申 亥酉 亥酉 丑未 子申 丑未 午寅 巳卯 巳卯".split()))

SOURCE = "https://shuyuan.zhiming.life/read/六壬断案/"
BIFA = "https://zh.wikisource.org/zh-hant/六壬大全/11"
GUANYUE = "https://www.shidianguji.com/book/SK1599/chapter/1m1g2f0ecxc8i"
SHENSHU = "https://shuyuan.zhiming.life/read/六壬神课金口诀/28"

# 输入仅含日、月将、时、原问。两次再占的物类继承可见的前问。
INPUTS = {
    184: ("壬午", "丑", "卯", "占失马"),
    191: ("癸卯", "寅", "辰", "占捕逃有罪人"),
    192: ("辛卯", "寅", "巳", "占失盗"),
    193: ("甲寅", "卯", "丑", "官人寓寺中失婢而占"),
    194: ("己酉", "酉", "未", "占失婢"),
    195: ("己未", "子", "戌", "占婢走失"),
    196: ("庚辰", "酉", "辰", "亲事筵会失银而求占"),
    197: ("庚辰", "酉", "午", "同日失银寻未见，其子再占"),
    198: ("己丑", "寅", "戌", "某妇占失金耳环"),
    199: ("辛卯", "酉", "辰", "僧占失度牒"),
    200: ("癸丑", "卯", "卯", "知县宴同僚反失去银物衣物而占"),
    201: ("庚午", "子", "丑", "占失银子"),
    202: ("庚午", "子", "酉", "同日失银寻未见，再占"),
    203: ("壬午", "丑", "卯", "占失舡"),
    204: ("丁卯", "卯", "戌", "占失麦面"),
}

# 以下内容仅在判完之后配对。盘式比较读原书四课/三传图，观察与断语各自登记。
REFERENCES = {
    184: ("寅子戌", "申酉", "申", "丑", "午", "马被骑去而未见，文末仅作果然。"),
    191: ("丑亥酉", "辰巳", "申", "丑", None, "原断可以往擒，条内无实获记载。"),
    192: ("子未子", "午未", "酉", "寅", None, "原断捉贼不得，后识为家人盗钱谷，未明捕获或复得。"),
    193: ("辰午申", "子丑", "戌", "卯", None, "次日擒之。主问为失婢。"),
    194: ("丑卯巳", "寅卯", "卯", "申", None, "在东方六里内寻到失路之婢。"),
    195: ("酉酉酉", "子丑", "亥", "辰", None, "原断当日自归，条内无应验。"),
    196: ("寅未子", "申酉", "辰", "酉", "酉", "实得，厕坑之侧。"),
    197: ("寅巳申", "申酉", "辰", "酉", "申", "实得，厕坑附近。与196同一失银事件。"),
    198: ("酉丑巳", "午未", "巳", "子", "酉", "实得，炉下。原断自失。"),
    199: ("卯申丑", "午未", "卯", "戌", "朱雀", "后知外弟盗，无法从条文独立核实火焚或捕获。"),
    200: ("丑戌未", "寅卯", "申", "丑", None, "原文合称遗物于神龛下寻见，识出更人，未列各件清单。"),
    201: ("午巳辰", "子丑", "戌", "卯", "酉", "实得，灶边水缸下。"),
    202: ("酉子卯", "子丑", "辰", "酉", "酉", "原条称后果然。与201按同一事件去重。"),
    203: ("寅子戌", "申酉", "申", "丑", "卯", "实得，初八东南方。原文明确与184同式。"),
    204: ("巳戌卯", "戌亥", "午", "丑", "申", "后知店伙合偷。条内无麦面复得记载。"),
}


def rotate(branch, offset):
    return BRANCHES[(INDEX[branch] + offset) % 12]


@lru_cache(maxsize=720)
def relative_plate(day, offset):
    number = DAYS[day]
    lessons = foundation.lessons(number, offset)
    transmissions = nine.classify_with(CONFIG, number, offset)
    variants = sorted({nine.classify_with(config, number, offset)["sanc"] or () for config in CONFIGS})
    return lessons, transmissions, foundation.kongwang(number), variants


def cast(day, month_general, hour):
    offset = (INDEX[month_general] - INDEX[hour]) % 12
    lessons, transmissions, empty, variants = relative_plate(day, offset)
    daytime = hour in DAY_HOURS
    # 《直指》卷上第一组贵人歌。壬癸和仓库旧脚本的方向相反。
    guiren = GUIREN[day[0]][not daytime]
    guiren_earth = rotate(guiren, -offset)
    step = 1 if guiren_earth in "亥子丑寅卯辰" else -1
    generals = {name: rotate(guiren, step * n) for n, name in enumerate(GENERALS)}
    xuanwu = generals["玄武"]
    gouchen = generals["勾陈"]
    xuanwu_earth = rotate(xuanwu, -offset)
    assert rotate(hour, offset) == month_general
    chain = [rotate(xuanwu, offset * place) for place in range(3)]
    return {
        "日": day, "将": month_general, "时": hour, "盘差": offset,
        "天地盘": "".join(rotate(branch, offset) for branch in BRANCHES),
        "四课": [lesson["upper"] + lesson["lower_label"] for lesson in lessons],
        "干支上神": [lessons[k]["upper"] for k in (0, 2)],
        "九宗门": transmissions["rule"], "三传": transmissions["sanc"], "三传候选": variants,
        "旬空": [b for b in BRANCHES if b in empty],
        "坐空之天支": [b for b in BRANCHES if rotate(b, -offset) in empty],
        "昼夜代号": "昼" if daytime else "夜", "贵人所乘": guiren, "贵人所临": guiren_earth,
        "天将所乘": generals, "玄武所乘": xuanwu, "玄武所临": xuanwu_earth,
        "玄武专传": chain, "勾陈所乘": gouchen, "勾陈所临": rotate(gouchen, -offset),
    }


def object_roles(question):
    identifies_loss = any(marker in question for marker in ("失", "遗落", "丢", "复得", "寻"))
    if identifies_loss and any(marker in question for marker in ("金耳环", "失银", "银物", "银器", "白银")):
        primary = ("酉",)
        expanded = ("酉", "申") if "银" in question else primary
        return primary, expanded
    return (), ()


def recovery(plate, question):
    primary, expanded = object_roles(question)
    if not primary:
        return {"结论": "超出事类", "理由": "原问未明确失去金耳环或银物"}
    ordinary = plate["三传"]
    top = plate["干支上神"]
    positions = {}
    for branch in expanded:
        earth = rotate(branch, -plate["盘差"])
        positions[branch] = {
            "加临地支": earth, "旬空": branch in plate["旬空"],
            "坐空": earth in plate["旬空"], "金长生": earth == "巳", "临火墓": earth == "戌",
            "三传位置": [k for k, item in enumerate(ordinary or (), 1) if item == branch],
            "干支上位置": [name for name, item in zip(("干", "支"), top) if item == branch],
        }
    scoped = {b for b, x in positions.items() if x["三传位置"] or x["干支上位置"]}
    born = {b for b, x in positions.items() if x["金长生"]}
    # 酉是原典明确的正类。申入传、加干支或坐巳时成为补充证据。
    primary_hits = (scoped | born) & set(primary)
    extended_hits = primary_hits | (scoped & {"申"}) | (born & {"申"})
    independent_hits = (born | set(top)) & set(expanded)
    variant_supports = [independent_hits | (set(candidate) & set(expanded)) for candidate in plate["三传候选"]]
    unstable = any(variant_supports) and not all(variant_supports)
    if unstable:
        verdict = "拒判"
        reason = "是否有可寻证据取决于尚未确定的三传口径"
    elif extended_hits:
        verdict = "有可寻证据"
        reason = "类神入传、加干支或坐金长生"
    else:
        verdict = "拒判"
        reason = "三传未裁定且已知证据不足" if ordinary is None else "未形成可寻证据"
    if "衣物" in question:
        verdict, reason = "拒判", "原问含银物与衣物，整批复得不可由同一物类外推"
    return {
        "结论": verdict, "理由": reason, "类神": positions,
        "三传异解会翻转复得证据": unstable,
        "单取酉触发": bool(primary_hits), "酉及申有条件触发": bool(extended_hits),
        "有证据的类神": [b for b in expanded if b in extended_hits],
        "首选类神": next((b for b in expanded if b in extended_hits), None) if verdict == "有可寻证据" else None,
        "空亡一票否决后的触发": any(not positions[b]["旬空"] for b in extended_hits),
        "仅长生规则触发": bool(born), "酉火墓藏留线索": positions["酉"]["临火墓"],
    }


def branch_overcomes(first, second):
    return foundation.ke(foundation.BRANCH_ELEM[INDEX[first]], foundation.BRANCH_ELEM[INDEX[second]])


def capture_checks(plate):
    same_sun = plate["玄武所乘"] == plate["将"]
    # 玄武坐月将的地盘宫，等价于玄武乘将。加时盘的月将恒为时支的上神。
    assert same_sun == (plate["玄武所临"] == plate["时"])
    daylight = plate["昼夜代号"] == "昼"
    # 《毕法》要求按季定出入，无地点与确切时刻时卯酉边界保留。
    daylight_gate = "未构成照武"
    if same_sun:
        daylight_gate = ("需日出入资料" if plate["时"] in "卯酉" else
                         "昼例支持自败" if daylight else "夜例阻断照武")
    return {
        "勾陈乘支制玄武乘支": branch_overcomes(plate["勾陈所乘"], plate["玄武所乘"]),
        "勾陈所临制玄武所临": branch_overcomes(plate["勾陈所临"], plate["玄武所临"]),
        "勾陈临日干": plate["勾陈所乘"] == plate["干支上神"][0],
        "照武裸条件": same_sun, "照武判据": daylight_gate,
    }


def compare_cases():
    # 所有预测生成后，再读取原典三传、类神及应验参照。
    predictions = {}
    for index, (day, month_general, hour, question) in INPUTS.items():
        plate = cast(day, month_general, hour)
        predictions[index] = {"原问": question, "盘": plate, "复得": recovery(plate, question),
                              "捕盗条件展示": capture_checks(plate)}
    for index, row in predictions.items():
        ordinary, empty, xuanwu, gouchen, role, outcome = REFERENCES[index]
        plate = row["盘"]
        row["原典核对"] = {
            "来源": SOURCE + ("25" if index < 200 else "26"),
            "三传": ordinary, "三传吻合": tuple(ordinary) == plate["三传"],
            "旬空": empty, "旬空吻合": set(empty) == set(plate["旬空"]),
            "玄武所乘": xuanwu, "玄武吻合": xuanwu == plate["玄武所乘"],
            "勾陈所乘": gouchen, "勾陈吻合": gouchen == plate["勾陈所乘"],
            "作者类神": role, "记录": outcome,
            "复得结论": "得" if index in (196, 197, 198, 201, 202, 203) else
                        "合称寻见，未分件" if index == 200 else "未见" if index == 184 else "未独立载明",
        }
    return predictions


def compare_sources():
    tests = []
    for source, day, month_general, hour, expected in (
        (GUANYUE, "乙卯", "亥", "午", ("卯", "戌", "申")),
        (SHENSHU, "丙申", "未", "巳", ("寅", "子", "辰")),
    ):
        plate = cast(day, month_general, hour)
        values = (plate["玄武所乘"], plate["玄武所临"], plate["玄武专传"][1])
        assert values == expected
        tests.append({"来源": source, "三元组(武乘、武临、武阴)": values, "盘": plate})
    for day, month_general, hour in (("壬申", "寅", "申"), ("辛亥", "亥", "戌")):
        plate = cast(day, month_general, hour)
        checks = capture_checks(plate)
        assert checks["照武裸条件"]
        tests.append({"来源": BIFA, "盘": plate, "照武": checks})
    assert tests[2]["照武"]["照武判据"] == "昼例支持自败"
    assert tests[3]["照武"]["照武判据"] == "夜例阻断照武"
    return tests


def exhaust_grid():
    counts = Counter()
    same_plates = {}
    first = {}
    for day in DAYS:
        for month_general in BRANCHES:
            for hour in BRANCHES:
                plate = cast(day, month_general, hour)
                recover = recovery(plate, "占失银")
                catch = capture_checks(plate)
                counts["总格"] += 1
                counts["三传未裁定"] += plate["三传"] is None
                counts["单取酉触发"] += recover["单取酉触发"]
                counts["酉申有条件触发"] += recover["酉及申有条件触发"]
                counts["加申新增"] += not recover["单取酉触发"] and recover["酉及申有条件触发"]
                counts["三传异解会翻转复得证据"] += recover["三传异解会翻转复得证据"]
                counts["空亡一票否决会删除"] += recover["酉及申有条件触发"] and not recover["空亡一票否决后的触发"]
                counts["长生规则触发"] += recover["仅长生规则触发"]
                counts["酉坐火墓而无复得判据"] += recover["酉火墓藏留线索"] and not recover["酉及申有条件触发"]
                counts[catch["照武判据"]] += 1
                counts["勾陈所乘制武"] += catch["勾陈乘支制玄武乘支"]
                counts["勾陈所临制武"] += catch["勾陈所临制玄武所临"]
                counts["乘临判据相异"] += catch["勾陈乘支制玄武乘支"] != catch["勾陈所临制玄武所临"]
                if plate["三传"] is not None:
                    different = set(plate["三传"]) != set(plate["玄武专传"])
                    counts["两套三传集合不同"] += different
                    if different:
                        first.setdefault("两套三传集合不同", plate)
                key = (day, plate["盘差"], plate["昼夜代号"])
                same_plates.setdefault(key, {}).setdefault(catch["照武裸条件"], (day, month_general, hour))
    counts["同日干支盘差昼夜而照武不一的组"] = sum(len(outcomes) == 2 for outcomes in same_plates.values())
    pair = next(outcomes for key, outcomes in same_plates.items()
                if len(outcomes) == 2 and key[2] == "昼" and outcomes[True][2] != "卯")
    first["同日干支盘差昼夜而照武不一"] = [cast(*raw) for raw in pair.values()]
    assert counts["总格"] == 8640
    return {"计数": dict(counts), "见证": first}


def shehai_exception():
    day, month_general, hour, _ = INPUTS[191]
    offset = (INDEX[month_general] - INDEX[hour]) % 12
    by_direction = {"顺数": Counter(), "逆数": Counter()}
    for config in CONFIGS:
        calculated = "".join(nine.classify_with(config, DAYS[day], offset)["sanc"])
        by_direction["顺数" if config["forward"] else "逆数"][calculated] += 1
    return {"例": 191, "其余约定穷举": by_direction,
            "同书同式旁证": {"例": 150, "原问": "曹将仕占谋干", "原传": "丑亥酉", "来源": SOURCE + "20"}}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--write", action="store_true", help="更新同目录 JSON 底稿")
    mode.add_argument("--case", nargs=4, metavar=("日", "将", "时", "原问"), help="复算单例")
    args = parser.parse_args()
    if args.case:
        day, month_general, hour, question = args.case
        if day not in DAYS or month_general not in INDEX or hour not in INDEX:
            parser.error("日须为有效干支，将和时须各为一个地支")
        plate = cast(day, month_general, hour)
        print(json.dumps({"盘": plate, "复得": recovery(plate, question),
                          "捕盗条件展示": capture_checks(plate)}, ensure_ascii=False, indent=2))
        return
    originals = compare_cases()
    source_tests = compare_sources()
    aggregate = exhaust_grid()
    result = {"版本": "70", "原例": originals, "原典算例": source_tests, "结构穷举": aggregate,
              "涉害异例": shehai_exception()}
    assert originals[184]["盘"] == originals[203]["盘"]
    assert originals[196]["复得"]["单取酉触发"]
    assert not originals[196]["复得"]["空亡一票否决后的触发"]
    assert not originals[197]["复得"]["单取酉触发"]
    assert originals[197]["复得"]["酉及申有条件触发"]
    assert originals[201]["复得"]["结论"] == "拒判"
    assert originals[201]["复得"]["酉火墓藏留线索"]
    assert originals[202]["复得"]["结论"] == "有可寻证据"
    if args.write:
        destination = Path(__file__).with_name("70-六壬失物复算结果.json")
        destination.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    keys = ("三传吻合", "旬空吻合", "玄武吻合", "勾陈吻合")
    for key in keys:
        print(key, sum(row["原典核对"][key] for row in originals.values()), "/", len(originals),
              "异例", [index for index, row in originals.items() if not row["原典核对"][key]])
    for index, row in originals.items():
        print(index, row["盘"]["九宗门"], "".join(row["盘"]["三传"] or ()),
              row["复得"]["结论"], row["原典核对"]["复得结论"])
    print(json.dumps(aggregate["计数"], ensure_ascii=False))


if __name__ == "__main__":
    main()
