# R27 · 自检自查（基线锁定 / 三方对账 / 冻结层 / 可复现性）

工具：`tools/r27_audit.py`；结果：`docs/r27_results.json`（`--tests` 时附带全量测试基线）。
本轮只做机械核对与口径修正，不改任何研究结论；冻结层（experimental_r13/14/15/16/17/25、engine、rules、
kb/supplemental、kb/passages、kb/cases）内容 diff 为空（按 `--ignore-cr-at-eol --numstat` 判定，
注意 `--name-only` 会把仅行尾不同的文件也列出，已改用 numstat）。

## 一、三方对账（review ↔ results ↔ tool）
- 统计：148 份 `docs/review_*.md`、68 份 `docs/*_results.json`、95 个 `tools/r*_audit.py`。
- 文档引用缺失：0；坏 JSON：0。
- 工具无独立 results 文件：
  - 预期（直接写台账/队列/审计本身）：`r23_audit.py`（写 corpus_audit_ledger.json）、
    `r26_audit.py`（写 xiji_endpoint_queue.json）、`r27_audit.py`（写 r27_results.json）。
  - 历史形态（r8–r12 共 27 个早期审计工具，未单独落 results 文件）：登记不追改。
- 结果文件未被任何 review 文档引用（36 份）：R13–R14 部分批次（r13a–r13y、r14a，共 32 份）记录在
  RESEARCH_STATUS.md 而非 review 文档；r15b、r16c、r16e、r16f（4 份）亦同。已登记；R25/R26/R27/R28 本轮
  已补齐 review_r25/r26/r27/r28。不补写历史 review，避免伪造当时记录。

## 二、台账与 KB 一致性
- 台账：2436 段 / 2436 行，唯一 id，全部有处置与理由；统计合计 = 2436；待审 0；已处置 2436；
  已建模 72 段 = 统计桶「已建模（规则锚点已引用）」；已建模占比 2.96%。
- 口径修正（重要）：R24 的「100%」指**语料逐段处置**，不是规则算法化 100%。当前真实覆盖：
  已建模锚点 72 段（2.96%）+ 定义/藏干/排盘内置 572 段（23.5%）+ 待建模 1792 段（73.6%）。
  COMPLETION_REPORT.md 已按此改写。
- KB 与 coverage 一致：章节 96、段落 96、算法 31、命例 24 全部相符（coverage.json 为 96/96 已研究）。

## 三、可复现性
- R26 队列输出在 `PYTHONHASHSEED=1` 与 `=2` 两次子进程运行下 sha256 相同：
  `5c5683a45b44ef0e5af6d1f190cf7cfcbd13b540605b8c0cfb6f1cea3927d735`。
- 修复缺陷 R27-D1：`r26_audit.extract_obj` 原按 `len` 排序 set，同长度词顺序随哈希种子变化；
  改为按 `(-len, 词)` 排序，统计字典按键排序。

## 四、缺陷与处理
| 编号 | 状态 | 问题 | 处理 |
|---|---|---|---|
| R27-D1 | 已修 | R26 输出随 set 迭代序不可复现 | 固定排序；跨哈希种子复现通过 |
| R27-D2 | 已修 | R26 否定式误判（不喜/不宜/未必为凶/虚名虚利等） | 先中性化/归一化再判定，扩充词表；统计 喜19/忌39/待裁9/待辨32；见 review_r26 |
| R27-D3 | 记录，不改严格引擎 | `rules.rule_nvming` 对男命仍输出 R-NV-01 女命取象 | 严格引擎冻结不改；`engine/presentation.py` 按性别过滤（仅女命呈现），已加测试 |
| R27-D4 | 记录，口径说明 | 引擎 unresolved 文案写「天乙等已实现」，实际神煞仅日柱/时柱五格，天乙/驿马/桃花等未建模 | 不改冻结文案；在 COMPLETION_REPORT 与覆盖统计中按实际建模口径说明 |
| R27-D5 | 已修（工作区补回） | 基线 4 个测试报 `engine.dayun` 无 `dayun_full`（HEAD 版 dayun.py 缺 direction/start_age/dayun_list/dayun_full） | 工作区 `engine/dayun.py` 已补回该四函数（导入 calendar.JIAZI）；4 个测试恢复通过，需随本轮提交固化 |

## 五、测试基线（`docs/r27_results.json`「测试基线」）
- `Ran 773 tests`，仅 1 个错误：`test_audit (test_r13k.TestR13k)`——`dict | dict` 为 Py3.7 不支持的既有环境问题。
- 原基线 5 个错误中的 4 个（test_engine.TestAnalyzeFull / test_p2 / test_p3 / test_r7）为 `dayun_full` 缺失，
  随 R27-D5 恢复后消解；本轮新增测试（test_r28 8 项、test_presentation 4 项）全部通过。
- 结论：不新增错误，既有唯一环境错误保持。

## 六、自检结论
- 语料处置与假说登记收尾成立；规则算法化仍有 73.6% 段落待建模，不得表述为「已全部算法化」。
- 冻结层未回退；R26 可复现；KB 与 coverage 计数一致；对账缺口均已登记。
- 后续见 COMPLETION_REPORT「下轮（R29+）任务清单」。
