# LabBooking Sprint 状态交接

首次建档于 2026-12-03（上海），基线为 [PR #6 合并提交 5233cb9](https://github.com/doublej1943/lab-equipment-booking/commit/5233cb98fef2f92f42ef223ca8e301151e55ea70)。已核对远程分支及可达提交历史，未发现以前的正式状态文件。老师《BMAD讲义+作业》第 33、38 页分别要求状态文件进 Git 并保留多次更新、M2 提交状态文件。本次是合并后的首次补录，无法作为当时已经提交 M2 的证明。

## 组长需要确认的排期

| 课程阶段 | 已有候选目标和 Story | 仍需确认 |
| --- | --- | --- |
| Sprint 1（核心演示） | 登录、设备目录、必要设备资料，以及创建、查看、取消预约。1.3–1.5、2.1、3.1–3.5 | 实际归属及两次 Sprint 的起止日期 |
| Sprint 2（管理、可靠性与复盘） | 设备编辑与启停、事务竞争和故障、管理查询与协调。2.2–2.3、3.6–3.7、4.1–4.3 | 实际归属、验收和复盘记录 |
| 原计划仅标明阶段 | 1.1、1.2 为首批准备；3.8、4.4、4.5 为正式验收候选 | 请组长按当时记录分配到实际 Sprint |

以上覆盖 21 个 Story，候选顺序来自 [Epics 的依赖表](../planning-artifacts/epics.md#依赖关系与建议实施顺序)。PR 合并日期只能证明交付顺序。M3 要求的变更分析及 M4 的课程实验与复盘由各责任人另行核对。

## 初版状态的依据

生成输入为已批准的 PRD、架构和单份 epics.md。对照需求追溯表及已合并的实现，规划覆盖 15 FR、3 NFR、4 Epic、21 Story、98 AC，满足生成条件。BMAD 对“Epic 列表与覆盖”“Story 共用约定”两个说明标题给出提示；编号条目已逐项核对。正式文件使用仓库配置的目录和状态值。[状态文件](sprint-status.yaml) · [验收入口](../../docs/acceptance.md)

| Story | 初版状态 | 判定依据和待办 |
| --- | --- | --- |
| 1.1、4.4 | done | C 明确确认 1.1 环境、独立授权矩阵和端到端合法/禁止配对，后续确认 SM-02 为 12/12；A 完成静态复核，需求负责人同意合并。 |
| 3.8、4.5 | in-progress | C 原批次 NFR-01 为 50/50，NFR-02 为 1000/1000、P95 124.609 ms。B 本次在补查历史内容及异常样本留存，修复后应由 C 独立复测。 |
| 1.2–1.5、2.1–2.3、3.1–3.7、4.1–4.3 | review | 实现、自测和 PR #6 审核已有记录。C 已核实多条跨 Story 场景，明确关闭 3.3-AC3；公开材料未逐项给出这些 Story 完整 AC 的签核。请 C 对照已有证据标明可关闭项及例外。 |

四个 Epic 尚有待核对的子项，均记为 in-progress。四个 retrospective 暂保留 optional，待实际复盘后更新。上述状态用于交付跟踪，不影响已批准的产品合并。

原始记录：[C 初验](https://github.com/doublej1943/lab-equipment-booking/pull/4#issuecomment-7196368867) · [C 独立复测](https://github.com/doublej1943/lab-equipment-booking/pull/6#issuecomment-7236986897) · [A 最终复核](https://github.com/doublej1943/lab-equipment-booking/pull/6#issuecomment-7237088927) · [需求负责人批准](https://github.com/doublej1943/lab-equipment-booking/pull/6#issuecomment-7315561336)。

组长审核实际排期及状态；C 提供余下 Story 的证据对应关系或待办；B 在修复完成、收到独立复测或组长确认后，按真实日期提交状态变化。可用 `git log --follow -- _bmad-output/implementation-artifacts/sprint-status.yaml` 查看每次更新。
