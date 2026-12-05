# B 的最终集成自测记录

2026-12-05（北京时间）测试集成提交 `cdf937b8460634857fc065a16d67b63ad270fb30`。B 的原始提交为 `806d3939b41f7f243a77b07f598cd0373a48c381`，C 的原始提交为 `55b92256330f446cf68218b2bb80e933fd0bf5e8`。产品基线为 `5233cb98fef2f92f42ef223ca8e301151e55ea70`。本次测试使用临时 PostgreSQL 17.12 数据库与合成账号。

| 执行批次 | 结果 | 运行入口 |
| --- | --- | --- |
| B 本机全量回归 | 36/36，319.85 秒 | `python -m pytest -q tests` |
| C 归档的风险用例，由 B 在集成提交重跑 | 13/13，22.59 秒 | `python -m pytest -q -p tests.conftest docs/evidence/closeout-20261205/source/tests/test_c_closeout.py` |
| C 归档的独立 HTTP 脚本，由 B 在集成提交重跑 | 1/1，18.53 秒 | `python -m pytest -q docs/evidence/5233cb9/c_acceptance.py` |
| GitHub Actions 锁定 Windows 环境 | 环境核验及仓库回归通过 | [运行 47514593904 及其原始证据](https://github.com/doublej1943/lab-equipment-booking/actions/runs/47514593904) |

B 本机锁定的原生组件受 Windows 应用控制限制，使用 Python 3.13.18、Psycopg 3.2.10 的 Python 实现及 EDB libpq 17.12。GitHub Actions 在独立 Windows runner 上按仓库锁文件还原。复跑本机批次时，让 `LABBOOKING_PG_BIN` 指向 EDB bin，并为 `LABBOOKING_EVIDENCE_DIR` 与风险用例所需的 `C_CLOSEOUT_EVIDENCE` 提供各自可写的新目录。C 的原始签核与本轮 B 复跑分开记录。

## 两方测试合并后的实测

- 50/50 轮均观察到 20 个数据库锁等待；每轮 1 个原 POST 返回 303、19 个返回正常占用 409。写入收敛后每轮仅一条 Confirmed，清理后测试时段为零条。每轮 SHA-256 与基线相同，1000 条历史记录的八字段前后快照逐行相等。
- 1000/1000 个读取响应正确。逐请求 JSONL 与批次 JSON 中的样本逐条匹配；排序后第 950 个耗时为 **832.4679 ms**，门槛 1000 ms。
- 历史行数不变但内容被改写时，在首轮结束即检出。注入 POST 中断后保留其余 19 个样本，并完成终态检查与清理。注入 GET 中断后保留 951 个已完成样本，P95 为空。GET 专项探针跳过写入阶段。
- 授权矩阵 70 项的 HTTP 状态和隐私断言均符合预期。风险脚本覆盖数据库错误分类、启停提交回执丢失及异常查询等；详见[风险清单](../../closeout-ac-risk.md)。

[下载本机证据包](integration-results.zip)。含三个批次的逐用例 JUnit、并发与读取的逐请求日志和汇总、历史快照、三项故障探针、授权矩阵及两份独立脚本结果，共 24 个文件。JUnit 移除了主机名。SHA-256 为 `69a2b70918634b5eeabdfde7fb36c0ab72229d85f3a65ac437cc7a4750f224f2`。

## 文件和状态核对

B 的 9 个变更路径与 C 的 118 个变更路径交集仅为 `tests/test_load.py`，共 126 个交付路径。C 独有的 117 个文件与最终版 Git 文件对象一致。B 独有的 8 个文件中，仅正式 YAML 及状态交接说明随 C 签核更新。应用、数据库迁移和产品配置均继承主线，实验 A 保存在课程材料目录。后续证据提交仅新增本页及证据包。

[正式 Sprint 状态](../../../_bmad-output/implementation-artifacts/sprint-status.yaml) · [C 对 3.8、4.5 的签核](../../c-story-signoff.md) · [C 的最终交接](../../c-closeout-handoff.md)
