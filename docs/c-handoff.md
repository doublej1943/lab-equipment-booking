# C 交给 B 和组长的材料

## 验收交接

待测产品提交为 `5233cb98fef2f92f42ef223ca8e301151e55ea70`。C 的通过记录、命令和原始运行证据见[正式测试报告](test-report.md)、[逐条追溯](test-traceability.md)和[证据](evidence/5233cb9/run-summary.md)。B 可核对 Story 状态及剩余子条件，已收到 B 在 806d393 回传的带来源事后汇总；两次 Sprint 实际边界仍无法核实。C 和组长对报告行使最终签核，阶段复盘见 [retrospective.md](../retrospective.md)。

## 真实人机决策证据

| 触发 | AI 的原建议或发现 | 人工判断及理由 | 修改结果与事后验证 |
| --- | --- | --- | --- |
| 初稿把核心流程 SM-02 误关联性能 | 初稿保留了错误的需求追溯 | 需求负责人和 C 要求按原需求补独立端到端映射 | 重新追溯核心操作，核对失败项和固定分母。见 [D-042](../_bmad-output/planning-artifacts/decision-log.md#d-042) |
| 预约操作提交回执丢失 | 初稿错误提示缺少明确的用户核对边界 | 需求负责人及 C 要求明确提示、经本人 GET 查询且不得误报或自动重发 | AC 与实现调整，C 在真实提交确认丢失用例实测 503 和数据库终态。见 [D-043](../_bmad-output/planning-artifacts/decision-log.md#d-043) |
| 预约资格时刻和事务提交跨开始时刻 | 初稿缺少资格已满足后跨时刻提交的正向回归 | C 确认业务资格依锁后时刻，提交跨界要继续成功 | 增 3.6-AC9，实际创建/取消均 303。见 [D-044](../_bmad-output/planning-artifacts/decision-log.md#d-044) |
| 独立 HTTP 测试发现冲突页显示内部 id | AI 辅助复现并建议沿用设备目录业务编号 | C 发表独立验收记录；B 确认可对应业务设备并修复 | [原始失败证据](evidence/history/c-independent-25ed45b.json) · [修复](https://github.com/doublej1943/lab-equipment-booking/commit/93b137db279ac32220674ff57d1bb59221310ce7) · [C 人工发布的复测](https://github.com/doublej1943/lab-equipment-booking/pull/6#issuecomment-7236986897) · [合并主线复测](evidence/5233cb9/c-independent-http.json) |
| 实验 A 需可比的两个 Story | AI 建议 X 2.1 新增设备、Y 2.2 编辑资料，与等权限的共享起步代码 | C 于 2026-12-03 在本会话回复「确认这组方案」。两项均需相同模块、角色、表单和单数据库事务 | C 已运行两组，X 最终版 4/4、Y 首版 2/4。C 沿用原 Y 会话发出修订，修复版独立复测 4/4。过程偏差与待观察事项已记录。[实验方案](experiment-a/plan.md) · [实验验收](experiment-a/report.md) |

以上保留实际触发、人工审核与复测来源。课程如何认定 AI 建议被否决或修改，由组长按原证据核定。

## 十分钟汇报的 C 部分

- 展示一张正式验收结果。说明 C 的独立数据来自合并提交，列出 6 个端到端、50 个并发轮次、1000 次设备列表样本、18 个入口。
- 演示 409 提示从内部 id 到 `C-SCOPE-A`，同时展示原 POST 和唯一 Confirmed。原始失败与两次修复后复测各有证据。
- 展示课程第 29 页度量表和两个真实差异。X 首版的 HEAD 提示问题已修复。Y 首版存在夹带字段后的部分写入、路由和数据投影问题，修复版已复测通过。报告注明两组首轮 0/1、适用 R 和 ADR 差异、12 Story 盈亏阈值及观察期已满、快照无变化而完整期间事实未知的返工指标。[实验验收](experiment-a/report.md)


## 最终收尾更新（2026-12-05）

[最终交接](c-closeout-handoff.md)取代本文件中较早的待办状态；[Story 3.8/4.5 签核](c-story-signoff.md)、[39条风险处置](closeout-ac-risk.md)及[锁定驱动补测](evidence/closeout-20261205/README.md)已完成整理。B的YAML原件仅作历史保存，由B新增状态提交。实验观察期及人时不足作为明确未知项提交组长，不补造结论。
