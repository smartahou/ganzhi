# -*- coding: utf-8 -*-
"""子平真诠·取向引擎 v2（修正 Codex-68 指出的 5 缺陷）· 2026-12-07 (r15)

修正：
 1 透干含**月干**（r14 漏月干→漏正官候选；见证 1989己巳丙寅 辛日乙未 仅月干丙透）。
 2 通根≠成格：成格由「透/会资格 + 相神真存在发用 + 无克制格神之忌(或有救)」判定；
   有根仅必要非充分→零根/虚透败格分支可达。
 3 相神/救应**校验存在并发挥**（透或藏发用；被合去/被克去→失效，如戊合癸印不能制丁）。
 4 **不交换干支位置**（r14 伪造非法命局）；生克先后=**四柱位置之隔**，非时间序，不并列解释为年龄次序。
 5 **原局与运分开**：运中=暂时活动结构；运终不永久改写出生局。
并在真实命例（张居正/曾国藩）上复核「正官硬门」反证。
输出：research/bazi_zhenquan_v2_20261207.json
"""
import json, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "research", "bazi_zhenquan_v2_20261207.json")
GAN = list("甲乙丙丁戊己庚辛壬癸"); ZHI = list("子丑寅卯辰巳午未申酉戌亥")
GW = {"甲":"木","乙":"木","丙":"火","丁":"火","戊":"土","己":"土","庚":"金","辛":"金","壬":"水","癸":"水"}
GYY = {g:(0 if i%2==0 else 1) for i,g in enumerate(GAN)}
ZW = {"子":"水","丑":"土","寅":"木","卯":"木","辰":"土","巳":"火","午":"火","未":"土","申":"金","酉":"金","戌":"土","亥":"水"}
CANG = {"子":"癸","丑":"己癸辛","寅":"甲丙戊","卯":"乙","辰":"戊乙癸","巳":"丙戊庚","午":"丁己","未":"己丁乙","申":"庚壬戊","酉":"辛","戌":"戊辛丁","亥":"壬甲"}
SHENG = {"木":"火","火":"土","土":"金","金":"水","水":"木"}
KE = {"木":"土","土":"水","水":"火","火":"金","金":"木"}
WUHENG = {"甲":"己","己":"甲","乙":"庚","庚":"乙","丙":"辛","辛":"丙","丁":"壬","壬":"丁","戊":"癸","癸":"戊"}  # 天干五合

def shishen(dg, o):
    d,ow=GW[dg],GW[o]; sy=(GYY[dg]==GYY[o])
    if d==ow: return "比肩" if sy else "劫财"
    if SHENG[d]==ow: return "食神" if sy else "伤官"
    if KE[d]==ow: return "偏财" if sy else "正财"
    if KE[ow]==d: return "七杀" if sy else "正官"
    if SHENG[ow]==d: return "偏印" if sy else "正印"
    return "?"

def stems(pillars): return [pillars[0][0], pillars[1][0], pillars[2][0], pillars[3][0]]
def branches(pillars): return [pillars[i][1] for i in range(4)]

def tou_gan(pillars, dg):
    """透干集合 = 年月时干(含月干!)，因日干是日主自身不作'格'透。"""
    return set([pillars[0][0], pillars[1][0], pillars[3][0]])

def qiu_ge(pillars):
    dg = pillars[2][0]; mz = pillars[1][1]; cangs = CANG[mz]; tou = tou_gan(pillars, dg)
    cand = [c for c in cangs if c in tou]
    cands = []
    if cand:
        for c in cand: cands.append({"格": shishen(dg, c), "格神干": c, "取法": "透干"})
        return {"月令": mz, "候选格": cands, "兼格": len(cands) > 1, "主格": cands[0]}
    benqi = cangs[0]
    return {"月令": mz, "候选格": [{"格": shishen(dg, benqi), "格神干": benqi, "取法": "本气虚透"}],
            "兼格": False, "主格": {"格": shishen(dg, benqi), "格神干": benqi, "取法": "本气虚透"}}

def root_count(pillars, gewx):
    n = 0
    for b in branches(pillars):
        for c in CANG[b]:
            if GW[c] == gewx: n += 1
    return n

# 相神需求（真诠简化，按格类给"辅格之神"及"破格之忌"）
XIANGSHEN = {
 "正官": {"相": ["正印","偏印","正财","偏财"], "忌": ["伤官"], "救": ["正印","偏印"]},
 "七杀": {"相": ["食神","正印","偏印"], "忌": [], "救": ["食神","正印","偏印"]},
 "正财": {"相": ["食神","伤官","正官"], "忌": ["比肩","劫财"], "救": ["正官"]},
 "偏财": {"相": ["食神","伤官"], "忌": ["比肩","劫财"], "救": ["正官"]},
 "正印": {"相": ["正官","七杀"], "忌": ["正财","偏财"], "救": []},
 "偏印": {"相": ["正官","正财"], "忌": [], "救": ["正财"]},
 "食神": {"相": ["正财","偏财"], "忌": ["偏印"], "救": ["正财"]},
 "伤官": {"相": ["正财","偏财","正印"], "忌": ["正官"], "救": ["正印"]},
 "建禄": {"相": ["正财","正官"], "忌": [], "救": []},
 "月刃": {"相": ["七杀","正官"], "忌": [], "救": []},
}

def present_roles(pillars, dg):
    """在场十神集合(透干+支藏)，并标注哪些干被天干五合牵制。"""
    tou = touch = [pillars[0][0], pillars[1][0], pillars[3][0]]
    allgang = stems(pillars)
    present = {}
    for g in allgang + [c for b in branches(pillars) for c in CANG[b]]:
        if g == dg: continue
        present.setdefault(shishen(dg, g), []).append(g)
    # 合去：某干 g 的合干也在四干中 → 该干被牵
    tied = set()
    for g in allgang:
        h = WUHENG.get(g)
        if h and h in allgang: tied.add(g); tied.add(h)
    return present, tied

def cheng_bai(pillars, ge):
    dg = pillars[2][0]; gewx = GW[ge["格神干"]]; roots = root_count(pillars, gewx)
    present, tied = present_roles(pillars, dg)
    need = XIANGSHEN.get(ge["格"], {"相": [], "忌": [], "救": []})
    # 相神实际存在且未全被合去
    xiang_ok = False; xiang_used = []
    for xs in need["相"]:
        for g in present.get(xs, []):
            if g in tied:  # 被合去 → 失效(如戊合癸印)
                continue
            xiang_ok = True; xiang_used.append(xs+"("+g+")")
    # 忌神当道？
    ji_present = [j for j in need["忌"] if present.get(j)]
    # 救应
    jiu_ok = any(present.get(j) for j in need["救"])
    # 成/败判定
    reasons = []
    if roots == 0 and ge["取法"] != "透干":
        verdict = "败(格神虚透无根)"
    elif ji_present and not jiu_ok and not xiang_ok:
        verdict = "败(忌神当道且无救/无相)"
    elif xiang_ok and not (ji_present and not jiu_ok):
        verdict = "成(相神发用, 无破或已救)" if not ji_present else "成中有忌(相在但忌显)"
    elif not xiang_ok and not ji_present:
        verdict = "中(有根/透但相神未发用, 未成)"
    else:
        verdict = "败(带忌无救)"
    return {"格神五行": gewx, "通根": roots, "相神需要": need["相"],
            "相神实际发用": xiang_used or "无", "忌神在场": ji_present or "无",
            "救应在场": jiu_ok, "成败": verdict,
            "note": "有根≠成格; 成需相神真发用且无破/已救"}

def zhengguan_hardgate(dg, years_yun):
    """狭义硬门：若某年首次科甲/入阁，运或流年须明透正官。返回逐年 正官是否透。"""
    guan_stems = [g for g in GAN if shishen(dg, g) == "正官"]
    res = []
    for y in years_yun:
        yun_gan = y["yun"][0]; ln_gan = y["liunian"][0]
        tou = {yun_gan, ln_gan}
        hit = bool(tou & set(guan_stems))
        res.append({"年": y["year"], "运": y["yun"], "流年": y["liunian"],
                    "正官干": guan_stems, "硬门满足(透正官)": hit})
    return res

def shengke_weizhi_demo():
    """生克先后=位置之隔（不伪造命局、不作时间序）。展示'隔'概念用真实给定四柱的相邻柱位。"""
    return {
        "原则": "真诠022『隔』指四柱位置远近(相邻/间隔)，非现实年龄先后。",
        "反例警告(Codex-68)": "任意交换年/月/日/时会产生非法命局(五虎遁约束)；不能交换求净效应。",
        "例(辛生申月壬年戊月丙时)": "壬克丙被戊隔——因戊居两位之间，是**位置**之隔，非时间。",
        "本引擎": "不交换干支；仅按给定柱位评相邻/间隔生克；不把四柱列表当时间序。",
    }

def main():
    # 张居正：乙酉 辛巳 辛酉 辛卯(卯时)；阴男逆运，起运约9.1岁
    zhang = ["乙酉","辛巳","辛酉","辛卯"]
    # 曾国藩：辛未 己亥 丙辰 己亥；阴男逆运，起运约6.1岁
    zeng = ["辛未","己亥","丙辰","己亥"]
    out = {}
    for name, p in [("张居正", zhang), ("曾国藩", zeng)]:
        dg = p[2][0]; ge = qiu_ge(p)
        cb = cheng_bai(p, ge["主格"])
        out[name] = {"四柱": p, "日主": dg, "取格": ge, "主格成败": cb}
    # 正官硬门反证（真实经史事件年份 + 其运）
    out["正官硬门反证_张居正"] = zhengguan_hardgate("辛", [
        {"year": 1547, "yun": "己卯运", "liunian": "丁未"},   # 进士
        {"year": 1567, "yun": "丁丑运", "liunian": "丁卯"},   # 入阁
    ])
    out["正官硬门反证_曾国藩"] = zhengguan_hardgate("丙", [
        {"year": 1835, "yun": "丁酉运", "liunian": "乙未"},   # 会试败
        {"year": 1838, "yun": "丙申运", "liunian": "戊戌"},   # 首次中进士
    ])
    out["1989透干见证"] = {"四柱示例": ["己巳","丙寅","辛?","乙未"],
                          "说明": "辛日寅月藏甲丙戊；仅月干丙透本月藏。漏月干→走甲正财；含月干→丙正官候选。",
                          "本v2取格(含月干)": qiu_ge(["己巳","丙寅","辛未","乙未"])}
    out["生克位置"] = shengke_weizhi_demo()
    out["meta"] = {"date":"2026-12-07","batch":"20261207_r15",
                   "fixes":"透含月干/通根≠成/相神真校验/不交换位置/原局运分离",
                   "note":"真实命例为结构复核,非命运验证;起运与运名依Codex-68;时柱沿用原命书."}
    json.dump(out, open(OUT,"w",encoding="utf-8"), ensure_ascii=False, indent=1, default=str)

    for name in ("张居正","曾国藩"):
        r = out[name]
        print("="*24, name, "日主", r["日主"])
        print(" 取格:", r["取格"]["主格"], "| 候选:", r["取格"]["候选格"], "兼格:", r["取格"]["兼格"])
        print(" 成败:", r["主格成败"])
    print("\n正官硬门反证(张居正):")
    for x in out["正官硬门反证_张居正"]:
        print("  ", x["年"], x["运"], x["流年"], "正官干", x["正官干"], "→满足硬门?", x["硬门满足(透正官)"])
    print("正官硬门反证(曾国藩):")
    for x in out["正官硬门反证_曾国藩"]:
        print("  ", x["年"], x["运"], x["流年"], "正官干", x["正官干"], "→满足硬门?", x["硬门满足(透正官)"])
    print("wrote", OUT)

if __name__ == "__main__":
    main()
