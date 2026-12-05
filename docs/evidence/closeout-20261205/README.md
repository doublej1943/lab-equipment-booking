# C 最终收尾补测记录

2026-12-05 在独立仓库检出 `8acb1d8a9d585e557176f48a132962e02da4d21a`，复用课程锁定环境：Python 3.13.18、Psycopg 3.2.10 **C 实现**、libpq 17.12、真实 PostgreSQL 17.12。Conda 清单 60/60 匹配。`PSYCOPG_IMPL=c` 强制实现；没有使用 B 的 Python 驱动替代。

## 执行与结果

- `python -m pytest -q tests/test_load_evidence.py -p closeout_capture --tb=short --junitxml=<新证据目录>/probes.xml`：**3/3，64.27 秒**。含同数量历史改写、POST 中断、GET 中断；原始临时证据在夹具清理前由只读采集插件复制留存。[汇总](probe-summary.json) · [JUnit](probes.xml) · [日志](probes.log)。
- `python -m pytest -q tests/test_c_closeout.py --tb=short --junitxml=<新证据目录>/risk.xml`：**13/13，11.91 秒**。覆盖认证查询异常、7 种非目标 SQLSTATE、设备双方向真实 COMMIT 确认丢失、9 条不存在资源路径及两个查询异常分支。[逐请求判定](risk-cases.jsonl) · [JUnit](risk.xml)。
- 本次没有重跑完整系统或实验 A。NFR 性能正式结论继续引用 5233cb9 的 1000/1000 正确、P95 56.3943 ms；中断批次不算正式性能通过样本。B 的 35/35 不并入 C 的 33/33 或本次 3+13 项。

## 机制与限制

非目标 SQL 错误通过真实 PostgreSQL `RAISE SQLSTATE` 注入，确认状态分类和安全回滚；40P01/57014/55P03/53300 是受控数据库错误码，不声称实际制造了死锁、超时或连接耗尽。启停两方向发送真实 COMMIT，经独立连接观察终态后关闭未读取回执的原连接，均返回 503 并可 GET 核查。

首轮 C 风险脚本在 SQLAlchemy 事件回调内直接执行故障 SQL，异常未进入 SQLAlchemy 包装边界，导致 7 项脚本失败、4 项通过。已保留 `harness-first-*` 日志；修正为事件替换语句后重新执行并增加两个查询异常用例，13 项通过。此为注入脚本问题，未修改产品实现。

## 复现

在独立副本检出上述精确提交，配置锁定环境和 `LABBOOKING_PG_BIN`，复制 `source/tests/test_c_closeout.py` 到副本 tests，令本目录的采集插件可通过 PYTHONPATH 导入，并设置 `C_CLOSEOUT_EVIDENCE` 为新目录。使用上述命令执行；完整实际命令和环境构造见归档运行器。`source/tests/test_load.py`、`test_load_evidence.py` 是 B 对应提交的原件；仅作复现归档，不替换主分支既有 C 测试脚本。应用和迁移在 8acb1d8 与 5233cb9 间均无修改。
