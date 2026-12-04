# LabBooking C 正式系统测试报告

基线为 [main `5233cb9`](https://github.com/doublej1943/lab-equipment-booking/commit/5233cb98fef2f92f42ef223ca8e301151e55ea70)，合并自 [PR #6](https://github.com/doublej1943/lab-equipment-booking/pull/6)。2026-12-03 01:52:25–01:55:10（Asia/Shanghai）完成独立运行。**六条端到端场景、三项 NFR 均通过本次运行，等待 C 和组长签核。** 逐条覆盖审计中仍有复合 AC 的子条件缺少专项运行证据。

| 范围 | 本次独立结果 | 证据 |
| --- | --- | --- |
| 环境、Story 1.1、DP-01/02 | 新 Conda 前缀从锁文件还原 60/60；`pip check`、独立 PG、IANA、scrypt、Waitress 回环和前端构建通过 | [运行记录](evidence/5233cb9/run-summary.md) |
| 仓库回归 | 33/33，86.68 秒。复用原有 32 项，并新增 1 项验证中断留样 | [pytest JUnit](evidence/5233cb9/pytest.xml) |
| 功能与 E2E | E2E-01～06 为 6/6，独立 HTTP 1/1（8.48 秒）。SM-02 12/12、SM-03 6/6 | [独立 HTTP 结果](evidence/5233cb9/c-independent-http.json) · [追溯](test-traceability.md) |
| NFR-01 / SM-01 | 50/50；每轮 20 个实际 PostgreSQL 写等待，原 POST 1 个 303、19 个正常占用 409，终态 1 条 Confirmed。历史 1000 条八字段逐行相同 | [逐轮摘要](evidence/5233cb9/nfr-01.json) · [逐请求](evidence/5233cb9/nfr-01-requests.jsonl) |
| NFR-02 | 1000/1000 次 HTTP 完整响应正确；20 独立身份、100 台设备及 1000 条历史；Nearest Rank P95 为 **56.3943 ms**（门槛 1000 ms） | [全量样本](evidence/5233cb9/nfr-02.json) · [逐请求](evidence/5233cb9/nfr-02-requests.jsonl) |
| NFR-03 | 18 个既定 GET/POST 入口、70 个逐请求判定，全部响应、业务数据与隐私符合契约。所有 8 个 POST 缺失和无效 CSRF 分别拒绝，合法配对通过 | [逐入口矩阵](evidence/5233cb9/nfr-03-matrix.jsonl) |

## 端到端场景与事务

| 场景 | 本次判定 |
| --- | --- |
| E2E-01 | 登录后可看目录与 AM/PM，空槽原 POST 303，独立数据库终态 Confirmed，列表与本人详情可见。 |
| E2E-02 | 本人取消 303，旧行 Cancelled，另外七字段逐一相同；同槽合法重订 303，新行 Confirmed。 |
| E2E-03 | 本人重复提交及另一账号占用拒绝均为 409，有设备业务编号、日期和 AM，不暴露内部设备 ID 或预约人信息。每次仍仅原 Confirmed，同用户跨设备、同设备另一半天可合法创建。 |
| E2E-04 | 停用后仍显示设备，不能新约，历史快照保留。受影响清单仅有未来 Confirmed，普通列表无手机号，授权协调详情仅返回关联号码。启用后可重新合法预约。 |
| E2E-05 | 通过真实 PostgreSQL 发出 COMMIT，由独立连接先观察行提交，再关闭未读取回执的原连接。创建和取消原 POST 503，由本人列表或详情 GET 核实，独立终态分别为 Confirmed 和 Cancelled。确定回滚和事后模拟抛出异常各自单列。用应用测试客户端重放请求，自动重发边界结合错误模板和数据库终态核对。 |
| E2E-06 | 合法登录、本人路径和管理员路径与匿名、角色拒绝、跨用户访问配对；授权用有效 CSRF，缺失与无效单列。 |

AM/PM 决策时间严格小于开始时刻。创建和取消都复验了阻塞跨开始后拒绝，也复验了锁后已满足时间条件、提交跨开始仍返回 303 的 3.6-AC9。详情见[事务原始记录](evidence/5233cb9/run-summary.md#事务和端到端)。

## 缺陷与交接

| 缺陷 | 严重度和影响 | 状态 |
| --- | --- | --- |
| C-001 · FR-BOOK-03 / 3.3-AC3 / E2E-03 | 中。设备目录业务编号与 409 提示无法对应，数据库唯一性及隐私断言仍通过。 | `25ed45b` 复现。新建编号 C-SCOPE-A 的设备并先预约，再从同一账号和另一账号重复提交。预期显示业务编号、日期、AM，实际显示内部 id，只有一条 Confirmed。[修复 `93b137d`](https://github.com/doublej1943/lab-equipment-booking/commit/93b137db279ac32220674ff57d1bb59221310ce7) 后两项均通过，本合并提交再次实测通过。 |

本次运行未发现新的可复现产品缺陷。测试补强只改验收脚本，新增逐请求留样、历史八字段前后快照，以及逐入口授权证据。通过测试不替代人审，相关 Story 的剩余子条件见[逐条覆盖](test-traceability.md)。本次已核对 15 FR、3 NFR、21 Story、98 AC。真实个人资料导入、外部生产部署和课程实验分别由对应负责人处理。

- B 可用上述结果维护 Story 状态，保留部分覆盖说明。当前分支未检出 `sprint-status.yaml`，Sprint 事实以 B 的原始记录为准。
- C 和组长审核本报告、原始记录和实验材料。根目录复盘是阶段稿，实验 A 数据及 Sprint 证据到齐后定稿。
