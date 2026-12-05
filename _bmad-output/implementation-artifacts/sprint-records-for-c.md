# LabBooking 两次 Sprint 执行记录核对与 B 回传材料

整理于 2026-12-04（北京时间）。本文根据当时的规划文件、Git 提交、PR 人工评论及 C 的独立验收记录补写。C 可直接引用带来源的结论更新 retrospective.md，组长审核最终交付。[C 的索取记录](https://github.com/doublej1943/lab-equipment-booking/pull/6#issuecomment-7355561303)

## 两次 Sprint 可核实到什么程度

| Sprint | 实际开始／结束 | 规划时建议的目标与 Story | 可核实的实际结果 | 调整与原因 |
| --- | --- | --- | --- | --- |
| Sprint 1 | 两个日期均无法核实 | 完成登录、设备目录及创建、查看、取消预约的核心演示。候选 1.3–1.5、2.1、3.1–3.5，共 9 项 | 合并基线的独立验收覆盖核心流程，含创建和取消。实际纳入清单、期末完成数及逐项完成日期无法核实 | 原始范围快照和移入移出记录未找到 |
| Sprint 2 | 两个日期均无法核实 | 设备编辑和启停、事务竞争与故障恢复、管理员查询和协调。候选 2.2–2.3、3.6–3.7、4.1–4.3，共 7 项 | 合并基线中已实测管理、竞争和故障恢复场景。实际纳入清单、期末完成数及逐项完成日期无法核实 | 原始范围快照和移入移出记录未找到 |

另有 1.1、1.2 列为首批准备，3.8、4.4、4.5 列为正式验收候选。规划给出了 21 项的依赖与建议阶段。当前材料中未找到 Sprint 当时的任务板导出、两份承诺清单、开始／结束纪要或逐日状态历史。新增、推迟、移入、移出分别发生几次、涉及哪些 Story、具体日期与决定人均无法核实。组长若留有当时的会议记录或任务板，可据此补齐。[原始建议顺序](https://github.com/doublej1943/lab-equipment-booking/blob/5233cb98fef2f92f42ef223ca8e301151e55ea70/_bmad-output/planning-artifacts/epics.md#依赖关系与建议实施顺序) · [C 的阶段复盘](https://github.com/doublej1943/lab-equipment-booking/blob/2846a64bd468a4212f58b7ce3faeb03365f34b5c/retrospective.md)

## 当时记录下来的决定、开发与返工

以下时间均为 2026 年北京时间，Git 时间代表提交，PR 时间代表公开评审。多项功能共同提交时，只能核实它们最迟已在该版本出现。

| 时间 | Story 或范围 | 发生的事与原始证据 |
| --- | --- | --- |
| 11-22 23:10 至 11-25 13:29 | 21 项拆分、3.3–3.5 核心闭环、4.1 分页 | B 提交初稿。需求负责人提出核心流程优先，A 明确分页和冲突分类，C 要求独立追溯 SM-02；B 修订拆分和决策记录。[`3515fc1`](https://github.com/doublej1943/lab-equipment-booking/commit/3515fc1)、[需求负责人](https://github.com/doublej1943/lab-equipment-booking/pull/4#issuecomment-7081800080)、[A](https://github.com/doublej1943/lab-equipment-booking/pull/4#issuecomment-7092039611)、[C](https://github.com/doublej1943/lab-equipment-booking/pull/4#discussion_r4662609525)、[`8bacfa7`](https://github.com/doublej1943/lab-equipment-booking/commit/8bacfa7) |
| 11-25 17:30 至 18:16 | 3.7、4.4 | C 要求将故障恢复 E2E-05 与授权 NFR-03 的关闭条件分开。B 于 18:04 修订，C 随后确认。[意见](https://github.com/doublej1943/lab-equipment-booking/pull/4#issuecomment-7158419208)、[`f54d1a6`](https://github.com/doublej1943/lab-equipment-booking/commit/f54d1a6)、[确认](https://github.com/doublej1943/lab-equipment-booking/pull/4#issuecomment-7159470787) |
| 11-25 18:42 至 11-26 17:59 | 1.1、1.2、开发准备 | Windows 依赖与 scrypt 校验落地；11-26 17:58 合并规划，17:59 合并运行准备。[`284634a`](https://github.com/doublej1943/lab-equipment-booking/commit/284634a)、[PR #4](https://github.com/doublej1943/lab-equipment-booking/pull/4)、[PR #5](https://github.com/doublej1943/lab-equipment-booking/pull/5) |
| 11-26 20:46、20:49 | 1.1 | 应用与隔离数据库骨架提交，随后修正 Windows 临时库访问。[`a93f086`](https://github.com/doublej1943/lab-equipment-booking/commit/a93f086)、[`e3d0e7e`](https://github.com/doublej1943/lab-equipment-booking/commit/e3d0e7e) |
| 11-26 21:16 至 21:30 | 账户、设备、预约、管理员功能；可靠性测试 | 21:16 集中提交工作流，21:19 并发与读取测试，21:22 事务恢复，21:25 历史、隐私与时段，21:30 形成首轮验收版本。无逐 Story 独立开发完成时间。[`70af750`](https://github.com/doublej1943/lab-equipment-booking/commit/70af750)、[`7fff9b9`](https://github.com/doublej1943/lab-equipment-booking/commit/7fff9b9)、[`c84fc43`](https://github.com/doublej1943/lab-equipment-booking/commit/c84fc43)、[`cc70091`](https://github.com/doublej1943/lab-equipment-booking/commit/cc70091)、[`25ed45b`](https://github.com/doublej1943/lab-equipment-booking/commit/25ed45b) |
| 11-26 23:30 | 3.3-AC3，缺陷 C-001 | 首轮 E2E 5/6、SM-02 10/12。两个真实冲突均返回 409，唯一性及隐私断言通过，但页面显示内部 ID，用户无法对应目录业务编号。[C 初验](https://github.com/doublej1943/lab-equipment-booking/pull/4#issuecomment-7196368867)、[失败样本](https://github.com/doublej1943/lab-equipment-booking/blob/2846a64bd468a4212f58b7ce3faeb03365f34b5c/docs/evidence/history/c-independent-25ed45b.json) |
| 11-26 23:42、23:46 | 3.3-AC3 | B 改用锁定读取的业务编号并补测本人重复提交和另一账号占用，然后请 C 复测。[`93b137d`](https://github.com/doublej1943/lab-equipment-booking/commit/93b137d)、[复测请求](https://github.com/doublej1943/lab-equipment-booking/pull/6#issuecomment-7196727960) |
| 11-28 17:03、17:12 | E2E-03、产品架构 | C 确认两种冲突均显示合成编号 C-SCOPE-A、日期和时段，保护身份信息，最终只有一条 Confirmed；SM-02 12/12。A 完成架构复核。[C 复测](https://github.com/doublej1943/lab-equipment-booking/pull/6#issuecomment-7236986897)、[A 复核](https://github.com/doublej1943/lab-equipment-booking/pull/6#issuecomment-7237088927) |
| 12-01 23:13、12-02 01:21 | 产品交付 | 需求负责人同意将 93b137d 合并，PR #6 随后合入 main。[批准](https://github.com/doublej1943/lab-equipment-booking/pull/6#issuecomment-7315561336)、[`5233cb9`](https://github.com/doublej1943/lab-equipment-booking/commit/5233cb9) |
| 12-03 00:20 至 00:35 | 3.8、4.5 | B 建立首份状态文件；7c8eb2d、8acb1d8 增强历史完整性和中断留样的测试。B 本地回归 35/35 后在 7ca412e 提交第二版状态。B 的驱动与 C 的独立环境分别留有说明。[B 原始交接](sprint-handoff.md) |
| 12-03 01:52:25 至 01:55:10 | 产品合并基线 | C 独立执行仓库回归 33/33（原有 32 项加 1 项中断留样）、独立 HTTP 1/1、E2E 6/6。NFR-01 50/50 轮，NFR-02 1000/1000、P95 56.3943 ms，NFR-03 全部 18 个入口、70 项判定通过。C-001 在合并版本再次通过。[测试报告](https://github.com/doublej1943/lab-equipment-booking/blob/2846a64bd468a4212f58b7ce3faeb03365f34b5c/docs/test-report.md) · [运行索引](https://github.com/doublej1943/lab-equipment-booking/blob/2846a64bd468a4212f58b7ce3faeb03365f34b5c/docs/evidence/5233cb9/run-summary.md) |

以上规划改动有具体人工意见，C-001 有可复现的产品修复闭环。没有证据能把这些事件归为某次 Sprint 的范围调整。C-001 已关闭；同属 3.3-AC3 的非目标 SQL 错误分类仍有未逐项执行的子条件。C 的本次产品验收报告未列出其他新发现的可复现产品缺陷。[逐条追溯](https://github.com/doublej1943/lab-equipment-booking/blob/2846a64bd468a4212f58b7ce3faeb03365f34b5c/docs/test-traceability.md)

## 状态文件与 98 条 AC 的对照

状态文件位于 `_bmad-output/implementation-artifacts/sprint-status.yaml`，由 B 在本地交付分支 `delivery/b-sprint-closeout` 维护。三版 YAML 随包提供。Git 可按文件路径查看更新历史。

| 快照 | Story 状态 | 变化依据 |
| --- | --- | --- |
| 12-03 00:20，15abe00 | 2 done、17 review、2 in-progress | 首次事后补录。1.1、4.4 记 done；3.8、4.5 尚在补查。此前的 M2 和 Sprint 期内快照均无法核实。 |
| 12-03 00:35，7ca412e | 2 done、19 review | 3.8、4.5 在 B 自测后改为 review。 |
| 12-04，本次核对 | 21 review | 1.1-AC4、4.4-AC4 在 C 正式追溯表均为部分覆盖，1.1、4.4 回到 review。3.8、4.5 各 5/5 AC 均标为已执行，C 报告仍待整体签核，保留 review 供确认。 |

三版均为四个 Epic 处于 in-progress，四个回顾条目为 optional。规划覆盖 15 FR、3 NFR。C 的 98 条 AC 中，59 条标为“已执行”，39 条标为“部分覆盖”，分布在 19 个 Story。“部分覆盖”表示有子条件缺专项证据。下表分子为“已执行”的条数，每个缺口的判定与原始测试入口详见 [C 的覆盖表](https://github.com/doublej1943/lab-equipment-booking/blob/2846a64bd468a4212f58b7ce3faeb03365f34b5c/docs/test-traceability.md)；整体签核范围见 [C 的交接](https://github.com/doublej1943/lab-equipment-booking/blob/2846a64bd468a4212f58b7ce3faeb03365f34b5c/docs/c-handoff.md)。

| Story | 已执行／全部 AC | 部分覆盖的 AC | B 当前状态 |
| --- | ---: | --- | --- |
| 1.1 | 3/4 | AC4 | review |
| 1.2 | 2/4 | AC1、AC4 | review |
| 1.3 | 3/5 | AC2、AC3 | review |
| 1.4 | 1/4 | AC1、AC2、AC4 | review |
| 1.5 | 3/4 | AC3 | review |
| 2.1 | 1/4 | AC1、AC2、AC3 | review |
| 2.2 | 2/4 | AC1、AC3 | review |
| 2.3 | 2/4 | AC2、AC4 | review |
| 3.1 | 3/5 | AC2、AC4 | review |
| 3.2 | 1/4 | AC2、AC3、AC4 | review |
| 3.3 | 3/6 | AC3、AC4、AC6 | review |
| 3.4 | 2/5 | AC2、AC3、AC5 | review |
| 3.5 | 3/5 | AC3、AC5 | review |
| 3.6 | 8/9 | AC3 | review |
| 3.7 | 4/5 | AC4 | review |
| 3.8 | 5/5 | 无；待整体签核 | review |
| 4.1 | 1/4 | AC2、AC3、AC4 | review |
| 4.2 | 1/3 | AC1、AC3 | review |
| 4.3 | 2/4 | AC1、AC2 | review |
| 4.4 | 4/5 | AC4 | review |
| 4.5 | 5/5 | 无；待整体签核 | review |

## 交付基线与实验 A 人工投入

B 的 35/35 对应测试提交 `8acb1d8`，C 的 33/33 对应产品基线及 C 增补的验收用例。两批分别计数。目前无法核实 C 是否在 `8acb1d8` 上独立执行过 B 的三项故障探针。[B 的证据说明](sprint-handoff.md) · [C 的运行记录](https://github.com/doublej1943/lab-equipment-booking/blob/2846a64bd468a4212f58b7ce3faeb03365f34b5c/docs/test-report.md)

- 12-04 核对远程 main 仍为 `5233cb98fef2f92f42ef223ca8e301151e55ea70`。该提交后主线没有产品变更。B 的补充提交涉及测试、验收材料和状态记录；C 的独立分支 `test/final-acceptance` 截至 `2846a64` 提供复测、实验和复盘材料。两分支与产品基线相比，应用目录 labbooking/ 和迁移目录 migrations/ 均无变更。[产品提交](https://github.com/doublej1943/lab-equipment-booking/commit/5233cb98fef2f92f42ef223ca8e301151e55ea70) · [C 的证据版本](https://github.com/doublej1943/lab-equipment-booking/tree/2846a64bd468a4212f58b7ce3faeb03365f34b5c)
- 实验 A 单独记录。X 最终版 4/4；Y 首版 2/4，修复后 4/4。实验实现和观察期数据均按 C 的实验报告引用。[实验 A 报告](https://github.com/doublej1943/lab-equipment-booking/blob/2846a64bd468a4212f58b7ce3faeb03365f34b5c/docs/experiment-a/report.md)
- 12 Story 成本分析所需的历史规划、人工评审、人工修订人时分别为**未知**。现有提交与评论可证明确实发生过这些活动，缺少个人投入时长记录，无法给出可靠估计。C 实验中的会话墙钟时长覆盖的活动不同。按 C 的公式，净收益为 12 × 每 Story 人工投入差 − 前期规划人工投入，目前无法判定正负。[规划评审](https://github.com/doublej1943/lab-equipment-booking/pull/4) · [实验成本口径](https://github.com/doublej1943/lab-equipment-booking/blob/2846a64bd468a4212f58b7ce3faeb03365f34b5c/docs/experiment-a/report.md)

C 可以据此更新阶段复盘，列出 39 条部分覆盖 AC，并确认 3.8、4.5 的整体签核意见。若组长持有原始排期、任务板或工时记录，请补交来源再修订对应字段；组长据现有证据审核最终交付。
