# 可提升月日精度的候选清单（任务 2，不虚构精度，不入库）

说明：仅标注“原始史料已载明确月日，可按 sxtwl 计算月干支”的候选；不直接修改 events.sample.json，不凭空补足日期，不虚构精度。
候选条数：92

| ID | 事件 | 时期 | 证据等级 | 现精度 | 语义 | 农历月 | 农历日 | 现月干支 | 现日干支 | 建议 |
|---|---|---|---|---|---|---|---|---|---|---|
| EVT-0009 | 黄巾之乱爆发 | 东汉 | B | range | month_window | 二月 | — | — | — | 原文载有农历月(二月)/日(None)，可按 sxtwl 计算月干支（候选，不入库） |
| EVT-0018 | 隋朝建立(杨坚称帝) | 隋 | A | day | single_point | — | — | — | 甲子 | 日精度、月干支为空；若 original_date 载明农历月日，可按 sxtwl 计算月干支（候选，不入库） |
| EVT-0027 | 唐朝灭亡(朱温称帝建后梁) | 唐末五代 | A | day | single_point | — | — | — | 甲子 | 日精度、月干支为空；若 original_date 载明农历月日，可按 sxtwl 计算月干支（候选，不入库） |
| EVT-0040 | 尼布楚条约签订 | 清 | B | day | single_point | — | — | — | 戊午 | 日精度、月干支为空；若 original_date 载明农历月日，可按 sxtwl 计算月干支（候选，不入库） |
| EVT-0051 | 七七事变(卢沟桥事变) | 民国 | B | day | single_point | — | — | — | 乙未 | 日精度、月干支为空；若 original_date 载明农历月日，可按 sxtwl 计算月干支（候选，不入库） |
| EVT-0058 | 王莽建新 | 西汉 | A | day | single_point | 十一月 | 二十五 | — | 戊辰 | 日精度、月干支为空；若 original_date 载明农历月日，可按 sxtwl 计算月干支（候选，不入库） |
| EVT-0065 | 刘备称帝(蜀汉建立) | 三国 | B | range | month_window | 四月 | — | — | — | 原文载有农历月(四月)/日(None)，可按 sxtwl 计算月干支（候选，不入库） |
| EVT-0067 | 孙权称帝(孙吴建立) | 三国 | B | range | month_window | 四月 | — | — | — | 原文载有农历月(四月)/日(None)，可按 sxtwl 计算月干支（候选，不入库） |
| EVT-0068 | 高平陵之变 | 三国 | A | day | single_point | — | — | — | 甲午 | 日精度、月干支为空；若 original_date 载明农历月日，可按 sxtwl 计算月干支（候选，不入库） |
| EVT-0080 | 采石之战 | 南宋 | B | range | month_window | 十一月 | — | — | — | 原文载有农历月(十一月)/日(None)，可按 sxtwl 计算月干支（候选，不入库） |
| EVT-0082 | 临安降元 | 南宋 | B | range | month_window | 正月 | — | — | — | 原文载有农历月(正月)/日(None)，可按 sxtwl 计算月干支（候选，不入库） |
| EVT-0085 | 迁都北京 | 明 | B | range | month_window | 正月 | — | — | — | 原文载有农历月(正月)/日(None)，可按 sxtwl 计算月干支（候选，不入库） |
| EVT-0090 | 郑成功收复台湾 | 明郑 | B | day | single_point | — | — | — | 戊午 | 日精度、月干支为空；若 original_date 载明农历月日，可按 sxtwl 计算月干支（候选，不入库） |
| EVT-0109 | 辛丑条约签订 | 清 | A | day | single_point | — | — | — | 戊子 | 日精度、月干支为空；若 original_date 载明农历月日，可按 sxtwl 计算月干支（候选，不入库） |
| EVT-0118 | 北伐誓师 | 民国 | B | day | single_point | — | — | — | 己亥 | 日精度、月干支为空；若 original_date 载明农历月日，可按 sxtwl 计算月干支（候选，不入库） |
| EVT-0137 | 北京奥运会开幕 | 当代 | A | day | single_point | — | — | — | 庚辰 | 日精度、月干支为空；若 original_date 载明农历月日，可按 sxtwl 计算月干支（候选，不入库） |
| EVT-0153 | 司马炎代魏(西晋建立) | 西晋 | B | day | single_point | 十二月 | — | — | 丙寅 | 日精度、月干支为空；若 original_date 载明农历月日，可按 sxtwl 计算月干支（候选，不入库） |
| EVT-0166 | 神龙政变 | 唐 | B | range | month_window | 正月 | — | — | — | 原文载有农历月(正月)/日(None)，可按 sxtwl 计算月干支（候选，不入库） |
| EVT-0168 | 两税法推行 | 唐 | A | range | month_window | 正月 | — | — | — | 原文载有农历月(正月)/日(None)，可按 sxtwl 计算月干支（候选，不入库） |
| EVT-0171 | 甘露之变 | 唐 | B | range | month_window | 十一月 | — | — | — | 原文载有农历月(十一月)/日(None)，可按 sxtwl 计算月干支（候选，不入库） |
| EVT-0173 | 后唐灭后梁 | 唐末五代 | B | range | month_window | 十月 | — | — | — | 原文载有农历月(十月)/日(None)，可按 sxtwl 计算月干支（候选，不入库） |
| EVT-0179 | 西夏建立 | 北宋 | B | range | month_window | 十月 | — | — | — | 原文载有农历月(十月)/日(None)，可按 sxtwl 计算月干支（候选，不入库） |
| EVT-0183 | 郾城大捷 | 南宋 | B | range | month_window | 七月 | — | — | — | 原文载有农历月(七月)/日(None)，可按 sxtwl 计算月干支（候选，不入库） |
| EVT-0184 | 野狐岭之战 | 金 | B | range | month_window | 八月 | — | — | — | 原文载有农历月(八月)/日(None)，可按 sxtwl 计算月干支（候选，不入库） |
| EVT-0185 | 蒙古攻占金中都 | 金 | B | range | month_window | 五月 | — | — | — | 原文载有农历月(五月)/日(None)，可按 sxtwl 计算月干支（候选，不入库） |
| EVT-0190 | 红巾军起义 | 元 | B | range | month_window | 五月 | — | — | — | 原文载有农历月(五月)/日(None)，可按 sxtwl 计算月干支（候选，不入库） |
| EVT-0192 | 朱元璋灭张士诚 | 元 | B | range | month_window | 九月 | — | — | — | 原文载有农历月(九月)/日(None)，可按 sxtwl 计算月干支（候选，不入库） |
| EVT-0193 | 胡惟庸案 | 明 | B | range | month_window | 正月 | — | — | — | 原文载有农历月(正月)/日(None)，可按 sxtwl 计算月干支（候选，不入库） |
| EVT-0196 | 庚戌之变 | 明 | B | range | month_window | 八月 | — | — | — | 原文载有农历月(八月)/日(None)，可按 sxtwl 计算月干支（候选，不入库） |
| EVT-0198 | 萨尔浒之战 | 明 | B | range | month_window | 二月 | — | — | — | 原文载有农历月(二月)/日(None)，可按 sxtwl 计算月干支（候选，不入库） |
| EVT-0199 | 改国号大清 | 明 | B | range | month_window | 四月 | — | — | — | 原文载有农历月(四月)/日(None)，可按 sxtwl 计算月干支（候选，不入库） |
| EVT-0200 | 清军入北京(定鼎中原) | 清 | B | day | single_point | — | — | — | 己丑 | 日精度、月干支为空；若 original_date 载明农历月日，可按 sxtwl 计算月干支（候选，不入库） |
| EVT-0210 | 中华苏维埃共和国成立 | 民国 | B | day | single_point | — | — | — | 丙寅 | 日精度、月干支为空；若 original_date 载明农历月日，可按 sxtwl 计算月干支（候选，不入库） |
| EVT-0217 | 粉碎四人帮(文革结束) | 当代 | A | day | single_point | — | — | — | 辛卯 | 日精度、月干支为空；若 original_date 载明农历月日，可按 sxtwl 计算月干支（候选，不入库） |
| EVT-0225 | 黄河铜瓦厢决口改道 | 清 | B | range | month_window | 六月 | — | — | — | 原文载有农历月(六月)/日(None)，可按 sxtwl 计算月干支（候选，不入库） |
| EVT-0230 | 1970年通海大地震 | 当代 | B | day | single_point | — | — | — | 乙酉 | 日精度、月干支为空；若 original_date 载明农历月日，可按 sxtwl 计算月干支（候选，不入库） |
| EVT-0243 | 宋神宗即位(王安石入对) | 北宋 | B | range | month_window | 正月 | — | — | — | 原文载有农历月(正月)/日(None)，可按 sxtwl 计算月干支（候选，不入库） |
| EVT-0247 | 孝宗即位(弘治中兴) | 明 | B | range | month_window | 八月 | — | — | — | 原文载有农历月(八月)/日(None)，可按 sxtwl 计算月干支（候选，不入库） |
| EVT-0308 | 废五铢钱·行开元通宝钱 | 唐 | A | range | month_window | 七月 | — | — | — | 原文载有农历月(七月)/日(None)，可按 sxtwl 计算月干支（候选，不入库） |
| EVT-0313 | 北周铸布泉钱(以一当五) | 北周 | A | range | month_window | 七月 | — | — | — | 原文载有农历月(七月)/日(None)，可按 sxtwl 计算月干支（候选，不入库） |
| EVT-0314 | 北周铸五行大布钱(以一当十) | 北周 | A | range | month_window | 六月 | — | — | — | 原文载有农历月(六月)/日(None)，可按 sxtwl 计算月干支（候选，不入库） |
| EVT-0324 | 宋颁应天历 | 北宋 | A | range | month_window | 四月 | — | — | — | 原文载有农历月(四月)/日(None)，可按 sxtwl 计算月干支（候选，不入库） |
| EVT-0325 | 宋颁仪天历 | 北宋 | A | range | month_window | 三月 | — | — | — | 原文载有农历月(三月)/日(None)，可按 sxtwl 计算月干支（候选，不入库） |
| EVT-0327 | 宋元丰改制（肇新官制） | 北宋 | A | range | month_window | 八月 | — | — | — | 原文载有农历月(八月)/日(None)，可按 sxtwl 计算月干支（候选，不入库） |
| EVT-0333 | 宋颁淳祐敕令格式 | 南宋 | A | range | month_window | 四月 | — | — | — | 原文载有农历月(四月)/日(None)，可按 sxtwl 计算月干支（候选，不入库） |
| EVT-0335 | 元仁宗定科举条制(复科举) | 元 | A | range | month_window | 十月 | — | — | — | 原文载有农历月(十月)/日(None)，可按 sxtwl 计算月干支（候选，不入库） |
| EVT-0336 | 元立京师蒙古国子学 | 元 | A | range | month_window | 正月 | — | — | — | 原文载有农历月(正月)/日(None)，可按 sxtwl 计算月干支（候选，不入库） |
| EVT-0344 | 唐广德放丁庸调·地税每亩二升 | 唐 | A | range | month_window | 七月 | — | — | — | 原文载有农历月(七月)/日(None)，可按 sxtwl 计算月干支（候选，不入库） |
| EVT-0345 | 唐永泰京兆行什一之税(第五琦) | 唐 | A | range | month_window | 五月 | — | — | — | 原文载有农历月(五月)/日(None)，可按 sxtwl 计算月干支（候选，不入库） |
| EVT-0349 | 唐政事堂移于中书省 | 唐 | A | range | month_window | 七月 | — | — | — | 原文载有农历月(七月)/日(None)，可按 sxtwl 计算月干支（候选，不入库） |
| EVT-0371 | 元置诸路蒙古字学 | 元 | A | range | month_window | 七月 | — | — | — | 原文载有农历月(七月)/日(None)，可按 sxtwl 计算月干支（候选，不入库） |
| EVT-0372 | 元置诸路阴阳学 | 元 | A | range | month_window | 六月 | — | — | — | 原文载有农历月(六月)/日(None)，可按 sxtwl 计算月干支（候选，不入库） |
| EVT-0374 | 元议兴医学(太医院) | 元 | A | range | month_window | 五月 | — | — | — | 原文载有农历月(五月)/日(None)，可按 sxtwl 计算月干支（候选，不入库） |
| EVT-0375 | 元命云南诸路建学 | 元 | A | range | month_window | 四月 | — | — | — | 原文载有农历月(四月)/日(None)，可按 sxtwl 计算月干支（候选，不入库） |
| EVT-0376 | 元定国子生岁贡 | 元 | A | range | month_window | 十二月 | — | — | — | 原文载有农历月(十二月)/日(None)，可按 sxtwl 计算月干支（候选，不入库） |
| EVT-0377 | 元复置回回国子监 | 元 | A | range | month_window | 四月 | — | — | — | 原文载有农历月(四月)/日(None)，可按 sxtwl 计算月干支（候选，不入库） |
| EVT-0387 | 北周开蒲州河渠·同州龙首渠 | 北周 | A | range | month_window | 正月 | — | — | — | 原文载有农历月(正月)/日(None)，可按 sxtwl 计算月干支（候选，不入库） |
| EVT-0425 | 元首科廷试进士 | 元 | A | range | month_window | 三月 | — | — | — | 原文载有农历月(三月)/日(None)，可按 sxtwl 计算月干支（候选，不入库） |
| EVT-0426 | 元下第举人授教官 | 元 | A | range | month_window | 三月 | — | — | — | 原文载有农历月(三月)/日(None)，可按 sxtwl 计算月干支（候选，不入库） |
| EVT-0427 | 元置回回国子学(亦思替非文字) | 元 | A | range | month_window | 五月 | — | — | — | 原文载有农历月(五月)/日(None)，可按 sxtwl 计算月干支（候选，不入库） |
| EVT-0429 | 唐禁恶钱(五恶酬一好) | 唐 | A | range | month_window | 九月 | — | — | — | 原文载有农历月(九月)/日(None)，可按 sxtwl 计算月干支（候选，不入库） |
| EVT-0430 | 唐出米粟糶以纳恶钱 | 唐 | A | range | month_window | 四月 | — | — | — | 原文载有农历月(四月)/日(None)，可按 sxtwl 计算月干支（候选，不入库） |
| EVT-0432 | 徐有贞塞沙湾·渠名广济 | 明 | A | range | month_window | 七月 | — | — | — | 原文载有农历月(七月)/日(None)，可按 sxtwl 计算月干支（候选，不入库） |
| EVT-0434 | 明筑塞黄陵冈等口 | 明 | A | range | month_window | 正月 | — | — | — | 原文载有农历月(正月)/日(None)，可按 sxtwl 计算月干支（候选，不入库） |
| EVT-0457 | 隋许年五十免役收庸 | 隋 | A | range | month_window | 五月 | — | — | — | 原文载有农历月(五月)/日(None)，可按 sxtwl 计算月干支（候选，不入库） |
| EVT-0466 | 明宣德官田减租 | 明 | A | range | month_window | 二月 | — | — | — | 原文载有农历月(二月)/日(None)，可按 sxtwl 计算月干支（候选，不入库） |
| EVT-0543 | 《新修本草》颁行 | 唐 | B | range | month_window | 正月 | — | — | — | 原文载有农历月(正月)/日(None)，可按 sxtwl 计算月干支（候选，不入库） |
| EVT-0565 | 隋大兴城建成 | 隋 | B | range | month_window | 三月 | — | — | — | 原文载有农历月(三月)/日(None)，可按 sxtwl 计算月干支（候选，不入库） |
| EVT-0566 | 隋营建东都洛阳 | 隋 | B | range | month_window | 三月 | — | — | — | 原文载有农历月(三月)/日(None)，可按 sxtwl 计算月干支（候选，不入库） |
| EVT-0574 | 冯道奏请雕印九经 | 五代十国 | B | range | month_window | 二月 | — | — | — | 原文载有农历月(二月)/日(None)，可按 sxtwl 计算月干支（候选，不入库） |
| EVT-0576 | 吴越钱镠筑捍海石塘 | 唐末五代 | B | range | month_window | 八月 | — | — | — | 原文载有农历月(八月)/日(None)，可按 sxtwl 计算月干支（候选，不入库） |
| EVT-0705 | 《申报》创刊 | 清 | B | range | month_window | 三月 | — | — | — | 原文载有农历月(三月)/日(None)，可按 sxtwl 计算月干支（候选，不入库） |
| EVT-0731 | 蔡元培出任北京大学校长 | 民国 | B | day | single_point | — | — | — | 丙午 | 日精度、月干支为空；若 original_date 载明农历月日，可按 sxtwl 计算月干支（候选，不入库） |
| EVT-0735 | 故宫博物院成立 | 民国 | B | day | single_point | — | — | — | 丁卯 | 日精度、月干支为空；若 original_date 载明农历月日，可按 sxtwl 计算月干支（候选，不入库） |
| EVT-0782 | 葛洲坝大江截流 | 当代 | B | day | single_point | — | — | — | 壬午 | 日精度、月干支为空；若 original_date 载明农历月日，可按 sxtwl 计算月干支（候选，不入库） |
| EVT-0784 | 『银河一号』巨型计算机研制成功 | 当代 | B | day | single_point | — | — | — | 甲申 | 日精度、月干支为空；若 original_date 载明农历月日，可按 sxtwl 计算月干支（候选，不入库） |
| EVT-0806 | 嫦娥一号发射 | 当代 | B | day | single_point | — | — | — | 辛卯 | 日精度、月干支为空；若 original_date 载明农历月日，可按 sxtwl 计算月干支（候选，不入库） |
| EVT-0818 | C919大型客机首飞 | 当代 | B | day | single_point | — | — | — | 壬辰 | 日精度、月干支为空；若 original_date 载明农历月日，可按 sxtwl 计算月干支（候选，不入库） |
| EVT-0821 | 『双碳』目标提出 | 当代 | B | day | single_point | — | — | — | 戊辰 | 日精度、月干支为空；若 original_date 载明农历月日，可按 sxtwl 计算月干支（候选，不入库） |
| EVT-0889 | 虢季子白盘铸成 | 西周 | B | range | month_window | 正月 | — | — | — | 原文载有农历月(正月)/日(None)，可按 sxtwl 计算月干支（候选，不入库） |
| EVT-0890 | 《乙瑛碑》立石 | 东汉 | B | range | month_window | 六月 | — | — | — | 原文载有农历月(六月)/日(None)，可按 sxtwl 计算月干支（候选，不入库） |
| EVT-0893 | 《曹全碑》立石 | 东汉 | B | range | month_window | 十月 | — | — | — | 原文载有农历月(十月)/日(None)，可按 sxtwl 计算月干支（候选，不入库） |
| EVT-0899 | 怀仁集王书《圣教序》立石 | 唐 | B | day | single_point | 十二月 | 初八 | — | 乙丑 | 日精度、月干支为空；若 original_date 载明农历月日，可按 sxtwl 计算月干支（候选，不入库） |
| EVT-0901 | 颜真卿书《多宝塔碑》 | 唐 | B | range | month_window | 四月 | — | — | — | 原文载有农历月(四月)/日(None)，可按 sxtwl 计算月干支（候选，不入库） |
| EVT-0902 | 怀素书《自叙帖》 | 唐 | B | day | single_point | 十月 | 廿八 | — | 丙午 | 日精度、月干支为空；若 original_date 载明农历月日，可按 sxtwl 计算月干支（候选，不入库） |
| EVT-0906 | 黄庭坚书《松风阁诗帖》 | 北宋 | B | range | month_window | 九月 | — | — | — | 原文载有农历月(九月)/日(None)，可按 sxtwl 计算月干支（候选，不入库） |
| EVT-0911 | 废两改元 | 民国 | B | day | single_point | — | — | — | 壬寅 | 日精度、月干支为空；若 original_date 载明农历月日，可按 sxtwl 计算月干支（候选，不入库） |
| EVT-0946 | 首批全国重点文物保护单位公布 | 当代 | B | day | single_point | — | — | — | 丙申 | 日精度、月干支为空；若 original_date 载明农历月日，可按 sxtwl 计算月干支（候选，不入库） |
| EVT-0984 | 中国全功能接入互联网 | 当代 | B | day | single_point | — | — | — | 丙子 | 日精度、月干支为空；若 original_date 载明农历月日，可按 sxtwl 计算月干支（候选，不入库） |
| EVT-0996 | 南海一号整体打捞 | 当代 | B | day | single_point | — | — | — | 庚寅 | 日精度、月干支为空；若 original_date 载明农历月日，可按 sxtwl 计算月干支（候选，不入库） |
| EVT-1002 | 舟曲特大山洪泥石流 | 当代 | B | day | single_point | — | — | — | 庚寅 | 日精度、月干支为空；若 original_date 载明农历月日，可按 sxtwl 计算月干支（候选，不入库） |
| EVT-1022 | 风云一号气象卫星发射 | 当代 | B | day | single_point | — | — | — | 乙丑 | 日精度、月干支为空；若 original_date 载明农历月日，可按 sxtwl 计算月干支（候选，不入库） |

原则：只在原始史料已载明确公历/农历月日且不跨节气/跨年时，方按节气月界计算月干支；其余保留现精度，不补不推。