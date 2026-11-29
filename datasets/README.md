# 独立专题数据集（datasets/）

本目录存放**独立专题库**，与 300 条综合历史事件库（根目录 `events.sample.json`）**分离**，
不混入、不覆盖主库。记录结构复用主库 schema 的子集（`id / name / period / category /
original_date / gregorian / ganzhi / evaluation / evidence_grade / sources` 等），可被
`tools/ganzhi.py::validate_events` 直接校验。重建脚本：`tools/build_libraries.py`。

## war/（战争专题库）
- 来源：中国人民解放军军事科学院编《中国历代战争年表》上/下卷（解放军出版社 2003/2010），
  结构化镜像 <https://chinawarfare.pages.dev/>（`data/battles-master.xlsx`）。
- 许可：**For research and non-commercial use**（研究 + 非商业，需署名）。
- 原始数据：`war/raw/battles-master.xlsx`；产出：`war/war.events.json`、`war/manifest.json`。
- 规模：3,735 条战役记录。
- 精度：**仅年/世纪/区间年**，无月日；一律 `precision=year|range`，**不补足月日**。
- 质检：世纪级 3、区间年 4、传说时代 5、公元前 782；重名 73 组（`possible_duplicate_name` 标记，保留全部）；
  `record_type=battle`（战役/交战级，非全部等同"战争"）；地点置信 high/medium/low。

## earthquake/（地震专题库）
- 来源：NOAA/NCEI Significant Earthquake Database（HAZEL API），中国子集 1000–1911。
- 许可：美国政府作品/公有领域；但 NOAA 官方提示历史目录存在**儒略/格里混用、重复收录、密度不均**。
- 原始数据：`earthquake/raw/noaa_cn_p1.json`、`noaa_cn_p2.json`；产出：`earthquake.events.json`、`manifest.json`。
- 规模：229 条。
- 历法口径：**1582 年前历法口径未经确认，不预设儒略、不无条件批量转换**（`source_calendar=unconfirmed`，
  `conversion_status=pending_calendar`，历法待确认，日干支留空待定）；1582 后为格里口径并按 JDN 算日干支。
- 质检：日精度 192 / 月 23 / 年 14；1582 前历法待确认 73；重复 0；疑似主余震 2（`possible_aftershock_of` 启发式标记）。

## quake_gujin/（国家地震科学数据中心·顾功叙《中国历史地震目录》预览样本）
- 来源：国家地震科学数据中心/中国地震台网中心，顾功叙主编，前1831–1969，M≥4.0，**协议共享**。
- 状态：完整目录（5,163条）需登录/签约，本环境未开放批量下载；仅取得公开在线查询页服务端渲染的**前20条**作预览样本。
- 字段：序号｜发震时刻(年月日)｜时分秒｜经度(度-分)｜纬度(度-分)｜震源深度(km)｜震级｜烈度｜精确度。
- 日期精度：逐条不同（年/年月/年月日；公元前不加前导零，宽度不定）；历法未明示→`unconfirmed`（待确认）。
- 数量差异：数据源页 5136、摘要 5163、查询页 6055（三处不一），以正式下载为准。
- 产出：`quake_gujin/gujin_preview.events.json`、`manifest.json`、`raw/preview_first20.json`。

## achievements/（正面/建设性历史事件库）
- 目的：**纠正综合/专题库过度集中于战争与灾害**。58 条，五类：政权建立22／制度改革11／科技发明11／文化成就9／经济发展5。
- 口径：教科书级确证**年**级事件（少数“约年”），不虚构月日；来源为标准参考（通行史著/百科），证据多为 B 级；`stats_eligible=False`，不入主库严格统计。
- 凭证：`tools/build_achievements.py` → `achievements.events.json` + `manifest.json`。
- 综合大事年表的“批量外部源”尝试：Wikidata（CC0，开放）在 wdqs 故障期限速 1/分钟，且 `P17=中国 + P585` 事件稀疏、同样偏战争/灾害、日期缺失多，暂不可用于批量大年表；本库作为**正面事件**的可用补充，后续可在 WDQS 恢复后重试更大查询。

## inventions88/（中科院《中国古代重要科技发明创造》88 项）
- 来源：中国科学院自然科学史研究所《中国古代重要科技发明创造》，新华网 2016-07-15 公布 88 项（权威清单）。
- 构成：科学发现与创造 30／技术发明 45／工程成就 13 = 88。
- **日期模型（短语日期，绝不强行转确定年份）**：exact_year 11／no_later_than 35／century 11／period 10／description 8／approx_bp 8／range 5。
- **节点区分** `milestone_type`：发明／首次记载／改进／推广／建成(贯通/始建)／成熟定型／科学发现／工程建成。
- **证据等级**：exact_year(权威确认单年)评 **A**；no_later_than/century/period/range 评 B；approx_bp 评 C。成就类**不预设正面评分**，`stats_eligible=False`。
- 特点：`tools/build_inventions88.py` 构建；`tools/validate_inventions88.py` 专用校验（不改主校验/历法，错误0）。
- 关联：`overlaps.json`（与主库/成就库同名近名 17 条，仅登记不合并，多为同一对象不同节点）；`crosscheck_main.json`（用 88 项权威年代**旁证**主库相关 10 事件，如地动仪132 exact_match；不改主库年份/等级）。
- 《中国科学技术史·年表卷》（艾素珍、宋正海主编，677页）：`book.sciencereading.cn` 可访问书目页但**正文需机构订阅/登录，暂缓**（未绕过）。

## 主库增量机制（tools/main_augment.json）
- `tools/build_sample.py` 在组装后读取 `tools/main_augment.json`（由 `tools/gen_main_augment.py` 生成）做两件事：
  1. **patches**：用中科院88项权威源对主库**同一事件**补入来源与 verification.checks；证据充分者升级 A（日期精度与等级独立：世纪/区间/年精度亦可 A，但不进“需确定年份”的严格统计）。
     本轮升级：地动仪132、灵渠、大运河、都江堰(approx)、活字(approx)；不同节点（造纸/火药/指南针/本草/雕版）仅记节点区分，不合并。
  2. **new_events**：逐步纳入“具独立历史意义、不重复”的事件：
     - 中科院88项中的科技/文化事件（年精度，B 级）；
     - **正史“志”篇原文事件**（`tools/zhengshi_batch.py`，食货/选举等，原文直读，年精度、A 级、单份已核验正史原文即确证）。
- **证据政策（2026-06-16）**：A 级可由“≥2 条独立来源”或“**≥1 条已核验的一手/权威记录**”确证（一份直接且充分的权威原始记录即可）；日期精度与等级独立（approx 亦可 A，但不入严格统计）。
- 增量为数据驱动、幂等（按 id/source 去重）；主库由 300→**500**（正史志篇+史記/晉書/方技多批：食货/选举/刑法/律历/天文/河渠/职官/礼乐/艺文；跨先秦·秦汉·魏晋·隋唐·宋元·明清·近现代；经济·货币·税制·官制·教育·法律·水利·科技·民生），A 级 47→246，已核验(stats_verified) 43→242。
- 构建支持“年号+序数→公元”自动换算（内置年号表 + 简体别名），并对同名年号（至元/上元等）按政权上下文或显式公元归位，不虚增精度。
- **冲突处理**：发现实质纪年冲突时保留冲突（如黄河源考察《元史》1280 vs《宋史》1290，记入 `verification.conflicts`、`disputes.date=true`、降为 B 且不入严格统计），不机械认定唯一年份。
- **统计自动生成**：`tools/audit.py` 直接输出 `category` 分布与“战争/灾害/非战灾”计数（不再手算）。

## quake_sd/（新版中国强震目录 M≥4.7, 2300BC–2024AD · Scientific Data 2026）
- 来源：figshare DOI 10.6084/m9.figshare.31054762，**许可 CC BY 4.0**，共 **16,403** 条，M≥4.7，跨度 4,324 年。
- 历法：论文明确 **格里历(proleptic Gregorian)+北京时间** → 日干支按格里历 JDN 计算（不涉儒略假设）。
- 覆盖中国**及邻区**(65–141E,3–57N)；本库以 `region`(china_core_or_near 粗判 73–135E/18–54N vs adjacent)区分，不可全计中国境内。
- 三表：`Catalog_Pre-1900`/`Catalog_Post-1900`/`Sources`；字段含 ID/Source/Year.Month.Day/时分秒/经纬/震级类型/震级/深度/烈度(现代表另含 Macro 经纬)。
- 日期精度逐条不同（年/年.月/年.月.日），缺失以 `--`（日期）、`00-00-00.0`（时刻）、`0`（深度/烈度）标记。
- **下载状态**：figshare `ndownloader` 域在本网络(含真实浏览器)全域 403（区域封锁）；已核对元数据/许可/字段/精度/缺失/历法，并以查看器样本(Pre49+Post11)建**预览库**；`tools/build_sd_quake.py` 在可访问网络可解析全量。
- 交叉核对：`quake_sd/crosswalk.json` 与 NOAA/顾目/主库按(年月日+经纬±0.5°)去重，统计时避重复计数与重复换历。

## links.json（综合库 ↔ 专题库 关联）
- 由 `tools/link_datasets.py` 生成，**指针式关联、不改各库原始资料**。
- 主库 A 级已核验日期经 `reuse_date_evidence` 登记，专题库据此复用、避免重复考据。
- 地震：年份+省 匹配(high)；战争：年份+名称≥3字 token(medium)。

## 使用约定
- 各库均为**参考/校验层**，不进入主库严格统计（主库 `stats_eligible/stats_verified` 口径不变）。
- 所有量化结论以各自 `manifest.json` 的 `qc` 为准；每条记录 `sources` 保留原始出处与链接。
- 初步研究报告见根目录 `research/`（`tools/research_report.py` 生成）。
