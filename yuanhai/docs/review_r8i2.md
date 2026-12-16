# R8i2：接入历法与推演

实现提交 2a240a643ad412806721443d89abb7f17b3bc1fe。calendar.pillars_from_datetime 在 jie_ctx 增真实 birth_jd 及中气精确 jd。R-YL-01 新增 month_depth 和 seasonal_tendency，S2 同步输出；旧中气前后及月令结构检查保留。对给定四柱无时刻情形返回欠定。进退气为竞争假说，未改变实际旺衰、用神、取格、吉凶等判定。

新增3项引擎集成测试，覆盖无时刻、有真实历法数据、推演报告接口，尚未执行。独立模块的5项测试已实际运行通过（见 R8i1）。本轮容器确认 github.com DNS 解析失败，sxtwl 未安装，故不声称引擎回归完成。知识库和覆盖清单按变更增量同步；官版 Python 生成器未执行。
