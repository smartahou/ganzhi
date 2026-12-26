"""按四柱完全相等审计留一册切分。仅依赖 Python 3.10+ 标准库。"""
import argparse
import csv
import json
import re
from collections import Counter, defaultdict
from pathlib import Path

HOME = Path(__file__).resolve().parent
BOOKS = "JABMXF"


def ref(code):
    return f"[{code}](index.html#search/{code})"


def audit(data):
    source = data["charts"]
    rows = []
    by_book = {b: Counter() for b in BOOKS}
    refs = defaultdict(list)
    for n, rec in enumerate(source, 1):
        if rec["eligible"] is not True:
            continue
        page, key = rec["id"], rec["g"]
        if not re.fullmatch(r"[JABMXF][0-9]+", page) or not re.fullmatch(
            r"(?:[甲乙丙丁戊己庚辛壬癸][子丑寅卯辰巳午未申酉戌亥]){4}", key
        ):
            raise ValueError(f"请核查 charts 第 {n} 项的编号或柱式")
        rows.append((n, page, key))
        by_book[page[0]][key] += 1
        refs[key].append(page)
    if len(rows) != data["summary"]["eligible"]:
        raise ValueError("eligible 明细与总库汇总不一致")
    if not all(by_book.values()):
        raise ValueError("留出册没有合格记录")
    # 分组只用完整八字。输出用组号与来源索引，避免复制原始内容。
    groups = {g: f"P{i:03}" for i, g in enumerate(sorted(refs), 1)}
    shared = {g for g, pages in refs.items() if len({p[0] for p in pages}) > 1}
    affected = sum(len(refs[g]) for g in shared)
    unique = len(groups)
    eligible = len(rows)
    folds = []
    for b, valid in by_book.items():
        train = Counter(g for _, page, g in rows if page[0] != b)
        overlap = train.keys() & valid.keys()
        isolated_train = train.keys() - overlap
        novel = valid.keys() - overlap
        if isolated_train & valid.keys() or novel & train.keys():
            raise RuntimeError(f"{b} 折隔离失败")
        if overlap != shared & valid.keys() or len(isolated_train) + len(valid) != unique:
            raise RuntimeError(f"{b} 折分组不完整")
        folds.append((b, sum(valid.values()), len(valid), sum(valid[g] for g in overlap),
                      len(overlap), len(novel), len(train), len(isolated_train)))
    per_book = sum(f[2] for f in folds)
    hit_groups = sum(f[4] for f in folds)
    novel_total = sum(f[5] for f in folds)
    if sum(f[3] for f in folds) != affected or novel_total != unique - len(shared):
        raise RuntimeError("六折合计与全库计数不一致")
    details, seen = [], set()
    for n, page, g in rows:
        b = page[0]
        elsewhere = [p for p in refs[g] if p[0] != b]
        first = (b, g) not in seen
        seen.add((b, g))
        details.append((n, page, b, groups[g], len(refs[g]), by_book[b][g],
                        len(elsewhere), " ".join(elsewhere), int(first),
                        int(first and not elsewhere), int(g not in shared)))
    lines = [
        "# 同式隔离与留一册审计", "",
        f"逐册留出时，**{affected} / {eligible} 条验证记录（{affected/eligible:.1%}）**"
        f"在其余五册中有相同四柱，涉及 **{len(shared)} 组**。"
        "这是按册切分仍可能重复见到同一输入的范围，未测量模型表现。", "",
        "## 先区分三种计数", "",
        f"- 总库 `charts` 有 {len(source)} 条，仅取 `eligible` 为真的 {eligible} 条。"
        "按年月日时顺序逐字比较四柱，不交换柱位，不加入大运、流年、流月，也不按页码合并。",
        f"- 册内同式各留一条后共 {per_book} 个「册、式」组合，其中 {hit_groups} 个跨册重复。"
        f"全库按式合并得 {unique} 组，含 {sum(len(v)==1 for v in refs.values())} 组单次出现的式。",
        f"- 若把所有跨册组从两边都排除，剩 **{eligible-affected} 条、{novel_total} 组**。"
        "同式仅表示四柱文本相同，不能据此推断同一人或独立事件。", "",
        "## 逐册留出", "",
        "全库汇总的唯一数可能包含未入选图式。此处先筛选，再对入选记录重新分组。", "",
        "每轮以一册验证，其余五册训练。重复指在该轮训练册中也出现的验证式。"
        "验证侧去重后，每册每式取总库中最先出现的一条。", "",
        "| 留出 | 验证条数 | 验证组 | 重复条数 | 重复组 | 验证独有组 | 训练组 | 剔除验证同式后训练组 |",
        "|---|---:|---:|---:|---:|---:|---:|---:|",
    ]
    lines.extend("| " + " | ".join(map(str, f)) + " |" for f in folds)
    lines += [
        f"| 六折合计 | {eligible} | {per_book} | {affected} | {hit_groups} | {novel_total} | — | — |",
        "",
        "**若要检验新式**，保留完整训练册，验证只用「验证独有组」。"
        f"六折共 {novel_total} 组，不重复计同式。",
        "",
        "**若要保留整册验证**，先从训练侧剔除该折所有验证式，再按式去重。"
        f"每折末列加验证组都等于 {unique}。训练集在折间重用，不能将末两列跨折相加。"
        "同一式可能在多折验证中出现，汇总时还需按组计权。", "",
        "## 跨册复查", "",
        "同一组内页码重现时标明记录次数。组号按入选记录的四柱字符串排序分配，"
        "仅用于本次输出内关联。M 用印页，其余五册用扫描张号。", "",
        "| 组号 | 记录数 | 复查位置 |", "|---|---:|---|",
    ]
    for key in sorted(shared):
        pages = refs[key]
        loc = "、".join(ref(page) + (f" × {cnt}" if cnt > 1 else "")
                       for page, cnt in Counter(pages).items())
        lines.append(f"| {groups[key]} | {len(pages)} | {loc} |")
    lines += ["", "## 复跑和查账", "",
              "运行 `python 同式隔离.py` 读取脚本同级的 `总库.json`，"
              "也可用 `--data` 指定总库文件。结果写在脚本目录。", "",
              "[下载逐条明细](同式隔离.csv)。数组序号从 1 起，按筛选前的顺序编号。"
              "「训练同式条数」大于零即表示存在跨册重复。末三列用 1 表示保留，"
              "依次对应册内去重、验证独有且去重、全局排除跨册组但尚未去重。", ""]
    return "\n".join(lines), details


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--data", type=Path, default=HOME / "总库.json", help="总库 JSON 文件")
    path = cli.parse_args().data
    report, details = audit(json.loads(path.read_text(encoding="utf-8-sig")))
    with (HOME / "同式隔离.csv").open("w", encoding="utf-8-sig", newline="") as f:
        out = csv.writer(f,lineterminator='\n')
        out.writerow(["数组序号", "验证位置", "留出册", "组号", "全库条数", "本册条数",
                      "训练同式条数", "训练同式位置", "册内首条", "验证独有首条", "全局隔离后保留"])
        out.writerows(details)
    (HOME / "同式隔离.md").write_bytes(report.encode("utf-8"))
    print(report.splitlines()[2])


if __name__ == "__main__":
    main()
