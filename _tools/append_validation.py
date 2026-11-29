# -*- coding: utf-8 -*-
SECTION = '''
---

## 〇之六、v0.7.2 历法对拍与月干支启用（2026-11-28）

1. 反向验证报表口径统一：朔日与定位日同时输出「历史历」与「推算格里历」两列；三个已吻合的最终事件日期（王莽建新 9-01-08、刘秀建汉 25-08-03、司马炎代魏 266-02-08）不改。新增断言 `event_jdn - month_start_jdn + 1 == lunar_day`（三基准全部 PASS）。「泥始元年」误记已改为「泰始元年」。详见 tools/lunar_reverse_out.txt。
2. 引入廖育栋《中国历代朔闰表》（https://github.com/ytliu0/ChineseCalendar，覆盖 -722..2200）作为新的历法对拍来源。下载源码并以 Node 导出其月朔日表（-105..2200，共 28,521 条）与抽样节气表，与 sxtwl 对拍（tools/cc_compare3.py、tools/cc_jieqi_compare.py）：
   - 月朔日：28,502 条完全一致，19 条仅 ±1 天（ΔT/取整差异），0 条缺漏；
   - 节气：抽样 53 年、1,272 个节气中 1,270 同日、2 条 ±1 天、0 未配对。
   - 注意：两者存在共同学术资料来源（朔闰表学术体系），对拍不应夸大为完全独立校验，但足以作为工具层基准。
3. 月干支启用：85 条「可确定」事件写入 ganzhi.month（month_certainty=computed_exact），并新增 month_scope 区分 single_point / whole_range / single_month_range；交节日无时刻或跨节气月者留空并保留 month_candidates；证据等级（evaluation）与计算确定性（month_certainty）分开标注；区间事件明确「起始月柱≠全过程月柱」。五虎遁（立春年柱）对 85 条全部交叉校验通过（tools/month_gz_wuhu_check.py）。实现：tools/build_sample.py::_fill_month_gz。
4. 考据调整：
   - EVT-0009 黄巾之乱：《后汉书·孝灵帝纪》《资治通鉴》卷五十八仅载光和七年二月起事，不足以支持具体日起事日；降为史载月精度，农历二月经 sxtwl 转换为推测格里区间 184-02-28~184-03-28（不把农历月直接当公历月），月柱仅以起始日之节气月（丙寅）锚定。
   - EVT-0040 尼布楚条约：吉林省地方志编纂委员会《吉林编年史—1689年》原页直读确认「9月7日（七月二十四日）签字仪式」；条约拉丁文本末记俄历8月27日，俄历转格里历为9月6日；保留一日冲突，暂维持 B 级，dispute_date 已标记。
5. 干支日审计扩充：新增 EVT-0018（开皇元年二月甲子）、EVT-0068（正始十年正月甲午）、EVT-0081（至元八年十一月乙亥）史料明载干支入档（gz_day_source）；连同原 5 条共 8 条，经 JDN 复算全部一致（tools/ganzhi_day_audit.py）。
'''

with open('validation.md', 'a', encoding='utf-8') as f:
    f.write(SECTION)
print('validation.md 已追加 〇之六 节')
