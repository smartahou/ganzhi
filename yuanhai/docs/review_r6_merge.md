# R6 合并与复检记录（单分支 / 单目录）

## 结构变更

- 用户决定：项目作为一个整体，不再保留 `yuanhai-platform` / `yuanhai-subping` 双分支，也不再保留 `C:\projects\ganzhi-yuanhai` 独立 worktree 与 `research_snapshot`。
- 执行：以 `main` 为唯一主线，合入平台（原 `yuanhai-platform`）与研究 R6（`6f72374`）；平台文件与 `engine/`、`kb/` 同处 `yuanhai/`。
- 保留：平台轮次冻结工具改名 `tools/holdout_round_freeze.py`；引擎侧通用冻结工具仍为 `tools/holdout_freeze.py`（两者分工不同）。
- 删除：`research_snapshot/`、`tools/sync_research_snapshot.py`、环境变量 `YUANHAI_DATA_SOURCE` 的双源切换。
- 历史：`docs/review_r4_platform.md`、`review_r5_platform.md` 保留为历史记录；其中的“快照/dev”描述不再代表当前结构。

## R6 复检（原 20 项预期不变）

结果：**18 通过 / 2 失败**。R5 的 6 项剩余失败中，R6 修复 4 项：

| 项 | R6 |
| --- | --- |
| `calendar_late_zi_jie` | **PASS**：101 个 23 点交节临界点 0 不一致 |
| `heju_conclusion` | **PASS**：结论直接写“成局受破(被冲)” |
| `cong_ge_zhuanwang` | **PASS**：专旺不再并列“从格破格主凶” |
| `shensha_dekuigang` | **PASS**：庚辰日同柱日德/魁罡互忌已出 |
| `cong_ge_normal` | 仍 FAIL：普通有根命 R-CG-01 仍 triggered，check 仍出“从财破格主凶（似从实不从）” |
| `engine_kb_wiring` | 仍 FAIL：YH-A-019/023/026/030 未接线 |

原 20 项合计：R4 的 7 项失败 → R5 修 1 → R6 再修 4，现余 2。

## 扩展 47 项

结果：**31 通过 / 16 失败**（R5 为 24/23）。

- 修复：`calendar_late_zi_jie`、`heju_conclusion`、`cong_ge_zhuanwang`、`shensha_dekuigang`；版本已升 `0.2.0`（`r5_version` 通过）。
- 仍失败：
  - `late_zi_qiyun`：年/月判界已修，但起运锚点仍用移位后时刻；1951-02-04 23:10 男，独立算 9.83 岁，引擎 0.00 岁。
  - `cong_ge_normal` / `cong_normal_explicit` / `cong_not_established`：普通有根、财旺有根仍 triggered 并出“破格主凶”。
  - `cong_hidden_yin`：申藏壬（偏印）仍不阻止从杀/从财“成立”。
  - `yuqi_root_label`：乙见辰余气根仍只写“有根/本气根支”，未标欠定。
  - `hidden_break_reason`：藏干伤官/官星破格仍未标“藏支/欠定”。
  - `huagi_cong_conflict`：化气与从格并列仍 `conflicts=[]`。
  - `suiyun_h04_poyin_path`：H-04 岁运死绝/引动已可算，但“庚申破印”仍未进入原局/引动路径；R-TS-01 吉候选与 R-GJ-01 最高风险并列无裁决。
  - `tege_gonglu` / `tege_yueshang_over_one` / `tege_shishang_weak` / `tege_jinglan_broken`：拱禄拱贵无条目；月上偏官多杀仍成立；时上一位贵无根仍成立；井栏叉遇寅冲申仍成立。
  - `r5_sample_sync`：协议样例仍 14 条 / 引擎 17 条。
  - `r5_citation_exact`：YH-P-066 引文仍含“丙（”插入语。

### H-02 预期修正（有原典依据）

R6 将 H-02 的 R-SS-01 改为“财印并见（仅中余气财·存疑）”，并在 check 里写明“若依原文‘无财星’（无透干/无本气之财）口径，则财印并不并见；此处并列两读，不赋能权重”。

原测试“不得出现财印并见”过于字面；正确要求是“不得无保留地把藏干余气当成等价财星”。R6 已满足该意图，故测试改为：出现“财印并见”时必须同时出现“存疑/两读/仅中余气”。依据：YH-P-047“月生日干无天财，乃印綬之名”；H-02“缘无财星相助”。

## 当前结论

- R6 修掉了最危险的历法判界、受破结论、专旺破格、日德魁罡与七杀别名问题；命名格局与十二长生可运行。
- 仍未解决：起运锚点、普通有根命的从格破格误报、藏印/余气根层间、化气/从格竞争、岁运破印路径、命名格部分条件、协议样例与引文。
- 平台页面保持“实际规则状态”呈现；不把 17 条规则可运行等同于能复现原典综合判断。
