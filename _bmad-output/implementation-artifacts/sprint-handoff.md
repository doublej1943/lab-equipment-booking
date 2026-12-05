# LabBooking Sprint 状态交接

2026-12-05，B 在统一集成分支依据 [C 的最终验收意见](../../docs/c-story-signoff.md) 更新[正式状态文件](sprint-status.yaml)。Story 3.8、4.5 各有 5/5 项 AC 通过，均从 review 更新为 done。其余 19 个 Story 保持 review，四个 Epic 均为 in-progress。C 的锁定环境补测和未覆盖子条件的处置分别见[原始证据](../../docs/evidence/closeout-20261205/README.md)和[风险清单](../../docs/closeout-ac-risk.md)。下列日期保留历次状态判断。

2026-12-04 更新：C 已提交合并基线的独立复测和 98 条 AC 的覆盖表。核对后，1.1 和 4.4 回到 review，3.8 和 4.5 各有 5/5 条 AC 标为已执行，待整体签核。当前 21 个 Story 均为 review；下文保留 12-03 当时的状态与依据。两次 Sprint 的排期证据、状态变化和 C-001 的闭环见[回传给 C 的执行记录](sprint-records-for-c.md)。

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

## B 已提交审核的更新（2026-12-03）

初版状态提交为 `15abe00`。`7c8eb2d` 补充全字段历史比对与异常留样；`8acb1d8` 在写请求中断后等待同轮请求结束，再检查终态并清理该轮时段。35 项回归完成后，3.8、4.5 从 in-progress 更新为 review。当前为 2 个 done、19 个 review；四个 Epic 均为 in-progress。两版 YAML 均通过仓库脚本校验，`valid: true`、`problems: []`。首次建档与本次状态变化可沿 Git 历史分别查到。

| 项目 | B 实际执行和结果 |
| --- | --- |
| 修复前的对照 | 对 `5233cb9` 归档副本执行 `python -m pytest -q tests/test_load_evidence.py --tb=short`，探针取自 `7c8eb2d`。3 项均按预期失败：同数量改写历史后仍进入下一轮；POST 中断时当前轮缺失；GET 中断时没有结果文件。 |
| 修复后的全量回归 | 在 `8acb1d8` 执行 `python -m pytest -q tests --tb=short`，35/35 通过，239.29 秒。50 轮各有 20 个等待、1 次 303、19 次正常冲突、1 条 Confirmed；每轮清理后以及读取结束时，1000 条历史的全部字段摘要与基线一致。1000/1000 个正式读取响应正确，重算第 950 个耗时为 **522.59 ms**。 |
| 故障证据 | 保持总数并修改一条历史能被检出。单个写工作线程异常时保留其他 19 个原始样本，检查并清理其时段；单个读工作线程在第 2 个请求前异常时保留 951 个已完成样本，部分批次的 P95 留空。 |
| 启动及环境 | `python -m tools.verify_runtime` 通过，锁文件匹配 60/60，数据库 17.12、Asia/Shanghai、READ COMMITTED，HTTP 与连接复用通过。另以临时开发库执行 Alembic、文件导入和 Waitress 启动，核实管理员创建设备及用户预约。运行命令见[启动说明](../../docs/development-runtime.md#供组长整合到根-readme-的启动入口)。 |

B 本机 Windows 应用控制对锁定原生驱动报 WinError 4551。以上补充运行显式使用 `PSYCOPG_IMPL=python`、Psycopg 3.2.10 及 EDB libpq 17.12，并把已核验的 EDB bin 放在当前进程 PATH 首位。首次受限的回环连接报 10013（基础测试 1 项通过、3 项环境错误），允许本机回环后 4/4 通过。原始锁定驱动的运行记录属于原产品提交；本次 PR 尚未对外发布。

**请 C 复测**：在正式 Windows 锁定环境检出测试提交 `8acb1d8`，使用新的证据目录，运行全部测试或先运行 `python -m pytest -q tests/test_load.py tests/test_load_evidence.py --tb=short`。请核对逐轮摘要、失败批次的已完成样本数、安全清理及完整读取的 P95，注明驱动实现和提交。请组长确认两次 Sprint 的实际归属和各 Story 尚需补签的范围。B 收到真实结论后再更新 YAML。

[B 的原始样本及逐用例结果](b-selftest-8acb1d8.zip) 内含 `baseline/results.json` 的修复前失败记录、`full/` 的完整请求和事务样本及 `probes/` 的三个故障对照。压缩包 SHA-256 为 `315b7b336cc500b7c1e05f08d48269b95a7306b77879376bb2d118ab1903adea`。该包仅保存合成身份代号、状态、计时及摘要。

## 给组长的 Decision Log 原始材料

| B 开发/拆分稿中的处理 | 人工意见、理由与落地证据 |
| --- | --- |
| `3515fc1` 的初稿把设备列表性能与核心流程完整性关联。 | C 指出 SM-02 需要登录、选槽、创建、取消和冲突的端到端证据；B 在 `8bacfa7` 修订追溯表。[C 原意见](https://github.com/doublej1943/lab-equipment-booking/pull/4#discussion_r4662609525) |
| 初稿对分页上限和 409 的表述使实现边界不清。 | A 要求仅限制 page_size，并区分特定唯一索引冲突和其他技术故障；B 在 `8bacfa7` 修订。已在历史 Decision Log 记录，可直接引用。[A 原意见](https://github.com/doublej1943/lab-equipment-booking/pull/4#issuecomment-7092039611) |
| B 在 `8bacfa7` 中将故障回归 E2E-05 作为关闭授权矩阵的前置。 | C 指出两者是独立验收，B 在 `f54d1a6` 分开证据关联。[C 原意见](https://github.com/doublej1943/lab-equipment-booking/pull/4#issuecomment-7158419208) |
| B 的实现 `25ed45b` 使用内部设备 ID 表示冲突设备。 | C 用目录业务编号复现并提出修改；B 在 `93b137d` 改用同次锁定读取的 Device.code，补测本人重复和跨用户占用。C 独立复测后确认 12/12。[问题](https://github.com/doublej1943/lab-equipment-booking/pull/4#issuecomment-7196368867) · [复测](https://github.com/doublej1943/lab-equipment-booking/pull/6#issuecomment-7236986897) |

上述材料关联 Git 和角色评审账号。是否计入课程“人工否决/实质修改 AI 输出”，由组长对照当时保存的会话和人工参与记录判定；同一条已有记录不重复计数。
