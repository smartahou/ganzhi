# -*- coding: utf-8 -*-
"""《钦定协纪辨方书》神煞生成规则的独立形式复算 (2026-12-03).

目标：把原典明文给出的神煞"生成依据"形式化，并核对原书自己给出的取值，
检验这些神煞是否由 三合/十二长生/冲/合 算子作用于 太岁/月建 生成——
即与六爻纳甲共享同一组合底座，而非任意捏造。

证据类型：【文】文本复现（依原典转录复算）+【形】形式推导（不依赖吉凶判断）。
凡原书自陈异说/存疑者，如实并列，不强行统一。

输出：research/zeri_xieji_20261203.json
"""
import json, os

B = ['子','丑','寅','卯','辰','巳','午','未','申','酉','戌','亥']
idx = {b:i for i,b in enumerate(B)}

# 十二长生序
STAGES = ['长生','沐浴','冠带','临官','帝旺','衰','病','死','墓','绝','胎','养']
# 五行长生起点（选择家用：土生于寅；体用并存见文）
CHANGSHENG = {'木':idx['亥'], '火':idx['寅'], '金':idx['巳'], '水':idx['申'], '土':idx['申']}

def stage_branch(wx, stage):
    return B[(CHANGSHENG[wx] + STAGES.index(stage)) % 12]

# 三合局（由长生/帝旺/墓 = stage 0/4/8 派生）
SANHE = {wx:[stage_branch(wx,'长生'), stage_branch(wx,'帝旺'), stage_branch(wx,'墓')] for wx in ['水','木','火','金']}

def chong(b): return B[(idx[b]+6)%12]

# 岁方五行：寅卯辰木 巳午未火 申酉戌金 亥子丑水
def year_branch_wx(b):
    i = idx[b]
    if i in (2,3,4): return '木'
    if i in (5,6,7): return '火'
    if i in (8,9,10): return '金'
    return '水'  # 11,0,1 亥子丑

# 干支对应：给 月建支 定"同五行同阴阳之干"（用于复日）
GAN = ['甲','乙','丙','丁','戊','己','庚','辛','壬','癸']
GAN_WX = {'甲':'木','乙':'木','丙':'火','丁':'火','戊':'土','己':'土','庚':'金','辛':'金','壬':'水','癸':'水'}
GAN_YANG = {'甲':1,'乙':0,'丙':1,'丁':0,'戊':1,'己':0,'庚':1,'辛':0,'壬':1,'癸':0}
ZHI_WX = {'寅':'木','卯':'木','巳':'火','午':'火','申':'金','酉':'金','亥':'水','子':'水',
          '辰':'土','戌':'土','丑':'土','未':'土'}
ZHI_YANG = {b:(idx[b]%2==0) for b in B}  # 子寅辰午申戌为阳

def zhi_to_gan(b):
    wx = ZHI_WX[b]; yang = ZHI_YANG[b]
    for g in GAN:
        if GAN_WX[g]==wx and bool(GAN_YANG[g])==yang:
            return g
    return None

# 五合配对（甲己乙庚丙辛丁壬戊癸）
def he_partner(g):
    pairs = {'甲':'己','己':'甲','乙':'庚','庚':'乙','丙':'辛','辛':'丙','丁':'壬','壬':'丁','戊':'癸','癸':'戊'}
    return pairs[g]

# 月建→月将（寅月将亥，逐月将逆一辰）
# 正月建寅，月将亥(登明); 建卯将戌; ... 即 月将 = 1 - 月建 (mod12)
def month_jiang(month_branch):
    return B[(1 - idx[month_branch]) % 12]

results = {}
checks = []

def check(name, got, want, note=""):
    ok = (got == want)
    checks.append({"name":name, "got":got, "want":want, "ok":ok, "note":note})
    return ok

# ---- 1. 三合：step 4 coset ----
results['三合局'] = SANHE
# 验证：三合恰为 step4 三元组
for wx, trio in SANHE.items():
    ii = sorted(idx[b] for b in trio)
    diffs = {(ii[1]-ii[0])%12, (ii[2]-ii[1])%12, (ii[0]-ii[2])%12}
    assert diffs == {4}, (wx, trio, diffs)

# ---- 2. 大败：三合五行沐浴 ----
DABAI = {wx: stage_branch(wx,'沐浴') for wx in ['水','木','火','金']}
results['大败(三合五行沐浴)'] = DABAI
# 原书：寅午戌(火局)→卯；申子辰(水局)→酉；亥卯未(木局)→子；巳酉丑(金局)→午
check('大败·火局(寅午戌)→卯', DABAI['火'], '卯', '原典：火长生寅沐浴卯')
check('大败·水局(申子辰)→酉', DABAI['水'], '酉')
check('大败·木局(亥卯未)→子', DABAI['木'], '子')
check('大败·金局(巳酉丑)→午', DABAI['金'], '午')

# ---- 3. 九空：三合库地之冲 ----
JIUKONG = {wx: chong(stage_branch(wx,'墓')) for wx in ['水','木','火','金']}
results['九空(三合库冲)'] = JIUKONG
# 原书：寅午戌合火局火库在戌故辰日为九空
check('九空·火局→辰', JIUKONG['火'], '辰', '原典：火库戌，冲辰')
check('九空·水局→戌', JIUKONG['水'], '戌')
check('九空·金局→未', JIUKONG['金'], '未')
check('九空·木局→丑', JIUKONG['木'], '丑')

# ---- 4. 蚕官(养)/蚕命(长生) 由岁方五行 ----
CANGUAN = {}; CANMING = {}
for b in B:
    wx = year_branch_wx(b)
    CANGUAN[b] = stage_branch(wx,'养')
    CANMING[b] = stage_branch(wx,'长生')
results['蚕官(岁五行养地)'] = CANGUAN
results['蚕命(岁五行长生)'] = CANMING
# 原书摘要：岁东方木→蚕官戌蚕命亥；南方火→蚕官丑蚕命寅；西方金→蚕官辰蚕命巳；北方水→蚕官未蚕命申
check('蚕官·岁木(寅卯辰)→戌', CANGUAN['寅'], '戌')
check('蚕官·岁火(巳午未)→丑', CANGUAN['巳'], '丑')
check('蚕官·岁金(申酉戌)→辰', CANGUAN['申'], '辰')
check('蚕官·岁水(亥子丑)→未', CANGUAN['亥'], '未')
check('蚕命·岁木→亥', CANMING['寅'], '亥', '水生于申/木生于亥…')
check('蚕命·岁火→寅', CANMING['巳'], '寅')
check('蚕命·岁金→巳', CANMING['申'], '巳')
check('蚕命·岁水→申', CANMING['亥'], '申')

# 原书自陈："今之蠶命子年未丑年午寅年亥…此恐有悞" —— 历注逐支表与五行派生不一致
almanac_canming = {'子':'未','丑':'午','寅':'亥','卯':'戌','辰':'巳','巳':'丑','午':'寅',
                   '未':'申','申':'卯','酉':'辰','戌':'子','亥':'酉'}
mismatch = {b: (almanac_canming[b], CANMING[b]) for b in B if almanac_canming[b]!=CANMING[b]}
results['蚕命_历注逐支表'] = almanac_canming
results['蚕命_历注与五行派不符'] = mismatch

# ---- 5. 岁德/岁德合 ----
SUIDE = {}; SUIDEHE = {}
for g in GAN:
    if GAN_YANG[g]:
        SUIDE[g] = g           # 阳干自得
    else:
        SUIDE[g] = he_partner(g)  # 阴干取所合阳干
results['岁德'] = SUIDE
# 原书：甲德甲 乙德庚 丙德丙 丁德壬 戊德戊 己德甲 庚德庚 辛德丙 壬德壬 癸德戊
book_suide = {'甲':'甲','乙':'庚','丙':'丙','丁':'壬','戊':'戊','己':'甲','庚':'庚','辛':'丙','壬':'壬','癸':'戊'}
check('岁德表', SUIDE, book_suide, '阳自得/阴从合')

# ---- 6. 岁破 / 丧门 / 太阴 ----
SUIPO = {b: chong(b) for b in B}
SANGMEN = {b: B[(idx[b]+2)%12] for b in B}
TAIYIN = {b: B[(idx[b]-2)%12] for b in B}
results['岁破(冲太岁)'] = SUIPO
results['丧门(岁前二辰)'] = SANGMEN
results['太阴(岁后二辰)'] = TAIYIN
check('岁破甲子年', SUIPO['子'], '午')
check('丧门子年→寅', SANGMEN['子'], '寅')
check('太阴子年→戌', TAIYIN['子'], '戌')

# ---- 7. 复日：月建同干 ----
FURI = {b: zhi_to_gan(b) for b in B}
results['复日(月建同干)'] = FURI
check('复日·正月建寅→甲', FURI['寅'], '甲', '原典：建寅阳木甲亦阳木')
check('复日·七月建申→庚', FURI['申'], '庚')

# ---- 8. 六合：月建×月将 顺逆相值 => b2 = 1-b1 (mod12) ----
LIUHE = {}
for b in B:
    j = month_jiang(b)
    LIUHE[b] = j
    assert (idx[b]+idx[j])%12 == 1 % 12 or (idx[b]+idx[j])==1, (b,j)
results['六合(月建-月将相值)'] = LIUHE
# 六合标准对：子丑 寅亥 卯戌 辰酉 巳申 午未
std_he = [('子','丑'),('寅','亥'),('卯','戌'),('辰','酉'),('巳','申'),('午','未')]
for a,b2 in std_he:
    ok = (LIUHE[a]==b2 and LIUHE[b2]==a)
    check(f'六合 {a}-{b2}', (LIUHE[a],LIUHE[b2]), (b2,a))
# 形式：月建+月将 ≡ 1 (mod12) ⇒ 合算子 x↦(1-x)
six_he_operator = {(idx[b]+idx[LIUHE[b]])%12 for b in B}
results['六合不变量'] = {"sum mod12 set": sorted(six_he_operator),
                       "note": "月建+月将恒≡1(mod12)，即合为对合 b↦1−b，与纳甲六合同构"}

# ---- 9. 土三合的异说 ----
# 淮南子：土生午壮戌死寅；阴阳家只列水火木金四局(书明言土局不传)
huainan_tu = ['午','戌','寅']
results['土三合异说'] = {
    "淮南子生午壮戌死寅": huainan_tu,
    "阴阳家实际四局": list(SANHE.keys()),
    "说明": "协纪明言：阴阳家言三合唯水火木金，不及土；淮南子土局生午壮戌死寅为他书所无。土局不在四局step4陪集内。"
}

# ---- 汇总统计 ----
n_ok = sum(1 for c in checks if c['ok'])
summary = {
    "checks_total": len(checks),
    "checks_ok": n_ok,
    "checks_fail": len(checks)-n_ok,
    "fail_detail": [c for c in checks if not c['ok']],
}

out = {"summary": summary, "checks": checks, "derivations": results}
here = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
path = os.path.join(here, "research", "zeri_xieji_20261203.json")
with open(path, "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, indent=2)

print("=== 校验结果 ===")
print(f"通过 {n_ok}/{len(checks)}")
for c in checks:
    mark = "OK " if c['ok'] else "FAIL"
    print(f"  [{mark}] {c['name']}  got={c['got']} want={c['want']}")
print("\n蚕命 历注逐支表 与 五行派生 不符(原书自陈存疑):")
for b,(a,d) in sorted(mismatch.items(), key=lambda x: idx[x[0]]):
    print(f"  {b}: 历注={a} 五行派={d}")
print("\n六合不变量:", results['六合不变量'])
print("->", path)
