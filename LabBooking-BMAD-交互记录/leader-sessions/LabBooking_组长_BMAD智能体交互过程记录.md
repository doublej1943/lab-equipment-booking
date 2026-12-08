# LabBooking 组长与 BMAD 智能体交互过程记录

## 1. 项目背景与个人职责

LabBooking 是一个面向实验室学生、研究人员和管理员的设备预约系统课程项目。项目要解决的核心问题，是让用户能查看设备和时段、提交预约并管理本人记录，同时保证同一设备、同一日期、同一半天最多只有一条有效预约。项目按四人团队、约四周和两个 Sprint 的课程范围推进，目标是形成可运行、可验证、可演示的 MVP，而非生产上线系统。

我承担组长和产品需求负责人的职责，负责 Product Brief、PRD、产品决策及 Decision Log，并在最终阶段汇总团队成果、审视风险和准备课程交付。团队分工为：A 负责 Architecture、ADR、Project Context 和架构审核；B 负责 Epic/Story、开发、Sprint、CI 和集成；C 负责测试、NFR 验证、实验 A、独立复测和复盘。成员姓名在本稿中暂以角色标识，待最终提交时补充。

我使用 BMAD 6.12.4 的流程和工具协助完成工作，各者职责不同：BMAD 提供结构化的软件工程工作流和阶段规范；Codex 按要求执行工作流、读取项目文件、生成或定向修改产物；ChatGPT 辅助需求分析、方案审核、任务提示词完善及项目管理；DeepSeek 提供补充分析视角和备选建议。组长负责产品决策、范围控制、人工确认、团队协调和最终交付；A/B/C 分别承担架构、开发和测试方面的主要工作。上述分工不表示我使用了所有 BMAD 角色 Agent；没有实际使用证据的角色 Agent 不列为已使用工具。

## 2. BMAD 环境准备与工作方式

项目开始时，我先通过 `bmad-help` 了解可用工作流，并选择 Coaching Path。Product Brief 阶段先进行 Discovery；PRD 阶段再采用 `Vision + Features` 推进，不把它误写成 Brief 阶段方法。A 负责 Architecture、ADR 和 Project Context 的设计及审核，相关架构成果归入团队分工，不记为组长独立完成。这样的安排保留了阶段边界，也让前一阶段的假设可以被下游审查，而不被误写成已经验证的事实。

我按任务分开进行会话，例如 Product Brief Discovery、PRD Discovery/Review、Architecture 讨论和课程审计，不把一个长对话视作唯一事实来源。不同会话通过 Brief、PRD、Decision Log、Architecture、Story、状态文件和证据目录传递上下文。Human-in-the-loop 的实际含义是：智能体可以提问、归纳、提出备选方案和生成草稿；我负责选择业务范围、决定采用或保留哪些建议；A/B/C 负责各自专业复核；测试结论由实际执行记录支撑。没有证据的历史、团队批准或测试结果不通过事后补写来填空。

```mermaid
flowchart TD
    L[组长提出任务与约束] --> C[Codex 调用适用的 BMAD 工作流]
    C --> Q[Coaching Path：提问、澄清或生成方案]
    Q --> X[ChatGPT / DeepSeek 辅助分析与备选建议]
    X --> H[组长人工判断、修改或确认]
    H --> E[Codex 定向修改并记录到项目产物]
    E --> R[A / B / C 按职责评审]
    R -->|需调整| H
    R -->|通过当前阶段审核| D[阶段交付并作为后续会话上下文]
    D --> L
```

图中“通过当前阶段审核”只表示相应阶段的意见或技术验收，不自动等于组长风险接受或课程最终批准。

## 3. Product Brief 阶段

2026 年 11 月 11 日，我从产品 Discovery 开始。智能体协助把模糊的“实验室设备预约”拆成用户、痛点、目标、成功度量、功能范围、非目标、假设和开放问题。我需要先判断哪些是产品事实，哪些只是模拟场景推导。例如设备数量、现有登记方式、冲突频率和管理员协调负担并无真实访谈支持，因此作为假设保留，而没有写成调研结论。

我将核心产品目标确定为预约一致性：同一设备、同一日期、同一时段最多只有一条有效预约。Brief 将防止双重有效预约列为 P0。此时它表达的是产品结果目标，并未把后来形成的精确并发请求数和轮次写成已经确定的正式验收条件；具体请求数、逐轮成功/拒绝比例和终态证据，是 PRD 与测试计划阶段进一步细化的验收标准。数据库锁、事务和唯一约束等实现方式留给 A 负责的 Architecture 阶段。

我也明确了 MVP 的范围边界：普通预约由系统自动判断冲突，不设置管理员逐条审批；不做 No-Show 处罚、复杂审批、通知、分钟级预约、设备物理删除或停用后自动改约。停用设备保留已有预约，由管理员识别受影响记录并线下协调。这些选择旨在控制课程项目范围并保护历史记录，不代表真实实验室已确认采用相同流程。

预约时段采用半天粒度，暂定上午 08:00–12:00、下午 13:30–17:30。此时段及 `Asia/Shanghai` 是课程实施假设，实际使用者适用性仍待验证。我保留了成功指标 SM-01（并发一致性）、SM-02（核心流程完整性）和 SM-03（标准预约自动判定），并明确实际节省的人工协调时间没有数据，不能预先宣称收益。最终形成的 [Product Brief](./_bmad-output/planning-artifacts/briefs/brief-LabBooking-2026-11-11/product-brief.md) 仍标记为 draft；D-001 至 D-005 记录了 Brief 阶段的初步产品决定及其待确认状态。

## 4. PRD 阶段

2026 年 11 月 12 日，我使用 `bmad-prd` 从 Brief 推进到 Vision + Features。我的明确工作方式选择记录为 D-006：以 Brief 为输入形成可追溯的 PRD 草稿，不覆盖 Brief 原文，不走 Fast Path，并区分组长暂定规则、团队待确认事项和 `[ASSUMPTION]`。这样做保留了需求来源，也使下游能看出“课程实施选择”与“真实用户验证”之间的差别。

PRD 将范围组织为 15 条功能需求和 3 条非功能需求。功能需求覆盖身份与权限、设备管理、预约及管理员查询；NFR-01 描述并发唯一性，NFR-02 描述完整设备列表查询的性能和正确性，NFR-03 描述服务端授权、身份和资源所有权边界。需求阶段把业务规则写成可验收结果，同时将 HTTP 状态、数据库锁和具体组件等技术选择留给 Architecture。

在交互中，我确认预约持久化状态只使用 `Confirmed` 和 `Cancelled`，不引入 `Completed` 或停用后的额外待确认状态；“已结束”从时间计算展示。用户只能取消本人、尚未开始的有效预约。重复提交按已有有效预约冲突处理，不在需求阶段指定幂等令牌或锁方案。管理员不能代用户取消预约，越权请求必须由服务端拒绝且不能改变目标数据或泄露他人信息。

我把上午/下午边界、业务时区和 NFR 规模保留为课程暂定值，并在 D-007 至 D-010 中分别记录状态和验证要求。特别是 13:30 是下午预约创建和取消截止；17:30 用于结束状态和展示，不作为取消截止。以上是组长选择的课程实施输入，并非真实用户确认或教师 M1 批准。PRD 阶段随后把产品目标细化为可执行条件：在满足资格的真实数据库并发竞争中，50 轮各由 20 个有效请求竞争，每轮恰有 1 个原始请求成功、其余 19 个作为正常冲突被拒绝，最终仅有一条 `Confirmed` 记录。这个验收口径属于后续细化，不回写成 Brief 阶段已明确的事实。PRD 文档当前可作为下游设计基线，但没有因此变成正式批准版。

## 5. 团队评审与需求修订

PRD 草稿进入 Draft PR #1 后，A、B、C 分别从架构职责、实现可行性、测试可判定性角度提出意见。Decision Log 记载了 A1–A6、B1–B4 及 C 的测试要求意见；部分逐条评论链接或独立批准状态没有在本地材料中完整归档，因此我没有把评审摘要扩写成未发生的正式 Approve。

我审核并确认的需求澄清包括：同一用户可以在同日同半天预约不同设备；停用设备使用统一状态提示，不强制增加停用原因字段；管理员可以看到必要的预约人标识，但不默认展示联系方式；设备目录和时段查询要求登录。C 对 NFR-01 提出每轮应明确前置检查、同步起跑、逐轮判定、请求完成后再清理及历史数据不受影响；对 NFR-02 提出保留完整正确性样本并明确计时/P95 口径；对 NFR-03 要求合法与禁止场景配对且将 CSRF 单独验证。我接受这些验收方面的修改，测试规模仍按暂定假设管理。

PRD 的 BMAD Validate 历史结果为 Fair／有条件通过，记录为 Critical 0、High 3、Medium 5、Low 1。该结果揭示了决策准备度、正式批准证据、NFR 参数和追溯等缺口；后续形成的 M1 收尾摘要修订了问题说明，但不是重新运行 Validate，也没有把报告改写成最终通过。PRD 修订与意见摘要见 [m1-closeout-summary.md](./_bmad-output/planning-artifacts/prds/prd-LabBooking-2026-11-12/m1-closeout-summary.md)、[validation-report.md](./_bmad-output/planning-artifacts/prds/prd-LabBooking-2026-11-12/validation-report.md) 和 Decision Log 的 PR #1 影响记录。

## 6. 典型人机交互与人工决策案例

以下案例说明我如何把智能体输出、人工判断和团队审查转成可追溯成果。它们包括产品选择和验收修订，不以“否决 AI”作为唯一价值标准。

| 案例 | 性质 | 主要人工/协作环节 |
|---|---|---|
| 一：并发一致性 P0 | 产品目标决策、后续验收细化 | 组长定义业务结果；PRD/C 后续形成量化验收 |
| 二：不做逐条审批 | MVP 范围控制 | 组长取舍并记录非目标 |
| 三：停用后保留预约 | 业务规则决策、范围控制 | 组长确认，团队评审后进入 FR 和 E2E 验收 |
| 四：时间和时区 | 假设管理 | 组长选择课程值，同时保留真实环境待验证状态 |
| 五：NFR 验收 | 团队评审、测试验收修订 | C 提出可判定性要求，组长确认，C 执行 |
| 六：权限与隐私 | 业务边界决策 | 组长确定服务端授权结果，技术机制留给架构 |
| 七：Epic/Story 修订 | 跨角色协作、测试验收修订 | A/C/需求负责人评审，B 定向修改，组长确认范围 |
| 八：R-61 与集成 | 跨角色协作、质量管理 | A 架构审核、B 修复与 CI、C 独立复测、组长审定交付边界 |

此分类用于描述交互性质，不等同于课程 AI 否决或修改计分结论。

### 案例一：把并发一致性定为 P0，并在后续细化验收

**任务背景：** 项目需要在多人同时预约时防止双重有效记录。**智能体输出或问题：** Discovery 将并发冲突作为核心风险，提示先定义用户可观察的业务目标，再在下游把目标转为测试标准。**我的反馈与决定：** 在 Brief 阶段，我只确定产品目标为同一设备、同一日期、同一时段最多一条有效预约；没有把正式请求数和轮数冒充为当时已确定的验收。**队友意见与后续细化：** PRD/C 阶段将暂定 NFR-01 细化为 20 个请求、50 轮及每轮 1 成功/19 冲突/1 条有效终态，并要求真实数据库等待和历史保护证据。**Codex 处理与成果：** Codex 将经组长确认的目标写入 Brief/PRD，并在后续文档中保留阶段来源；A 的锁和事务方案属于架构工作。**证据：** Product Brief、PRD、Decision Log D-010、`docs/test-plan.md` 与 `docs/evidence/5233cb9/`。

### 案例二：控制 MVP 范围，不做逐条审批

**任务背景：** 四周课程项目需要压缩不直接保护核心预约体验的工作。**智能体输出或问题：** Discovery 将审批流程、No-Show 和通知等候选范围提出来澄清，并帮助比较状态与操作成本。**我的反馈与决定：** 我选择普通预约自动确认、冲突自动拒绝，不引入管理员逐条审批；No-Show 惩罚、通知、分钟级预约和复杂审批留在 MVP 之外。**队友意见：** 此阶段的决定作为初步产品范围进入后续团队评审，没有把初步选择自动写成全体批准。**Codex 处理与成果：** Codex 将选择整理到 Brief 的 In Scope/Out of Scope，并在 PRD 保留相应非目标。**证据：** Product Brief Preliminary Decision Notes、Decision Log D-001、D-003、PR #1 评审摘要。

### 案例三：设备停用时保留已有预约

**任务背景：** 停用设备可能影响未来预约，但自动改变用户预约会产生未经确认的业务后果。**智能体输出或问题：** 交互把停用后的取消、改约、提示和管理员协调列为需澄清的边界。**我的反馈与决定：** 我选择禁止新预约但保留已有记录，不自动取消、改约或通知；管理员查看未来受影响预约后线下协调，不新增复杂状态或原因必填项。**队友意见：** PR #1 评审对停用提示和管理员数据可见范围提出澄清，我确认采用统一状态提示并限制联系方式展示。**Codex 处理与成果：** Codex 将已确认边界定向写入 PRD，后续 C 在 E2E-04 检查停用影响流程。**证据：** Decision Log D-005 与 PR #1 评审影响记录、PRD FR-DEV-03/FR-ADM-02、`docs/test-report.md`。

### 案例四：把时间边界和时区留作假设

**任务背景：** 可实现的演示时段不等于真实实验室的运营时间。**智能体输出或问题：** 需求讨论要求明确半天粒度、开始/结束语义和业务时区，并提示确认其来源和状态。**我的反馈与决定：** 我选定课程演示值为上午 08:00–12:00、下午 13:30–17:30 和 `Asia/Shanghai`，同时保留 `[ASSUMPTION]`；13:30 是下午创建/取消截止，17:30 用于结束状态和展示。**队友意见与处理：** 后续 PRD/测试评审细化了时刻边界的服务端验收，但并未由此证明真实实验室采用该时段。**Codex 处理与成果：** 文档分别标出实施输入、待确认问题和测试证据，避免改写历史状态。**证据：** Decision Log D-002、D-008、PRD Open Questions、M1 收尾摘要 A–C、`docs/test-report.md`。

### 案例五：将并发和性能指标变成可判定验收

**任务背景：** “系统快且没有双订”不足以支持独立复测。**智能体初始输出：** PRD 草稿给出 NFR 方向，但样本、失败判定和历史数据保护仍需明确。**队友意见：** C 要求 NFR-01 记录真实数据库等待、同步起跑、逐轮结果、失败请求是否产生部分数据及清理边界；NFR-02 保留所有正式请求并核对完整响应和 P95。**我的反馈与决定：** 我接受验收细化，但将规模继续标为暂定，测试执行由 C 负责。**Codex 修改与成果：** Codex 按意见定向修改 PRD 的通过条件和追溯，C 后续形成 JSONL/JUnit 证据。**证据：** Decision Log D-010、PR #1 影响记录、`docs/test-plan.md`、`docs/evidence/5233cb9/run-summary.md`。

### 案例六：明确服务端权限与隐私边界

**任务背景：** 隐藏前端按钮不能阻止直接请求或 ID 篡改。**智能体建议：** 需求交互提出身份、角色和资源所有权必须在服务端检查。**我的反馈与决定：** 我确认管理员不可代取消、他人预约不可被读取或修改、冲突提示不能泄露预约人信息；具体 HTTP 状态留给 API/Architecture。**队友意见：** A/B/C 后续分别落实架构边界、代码和配对验收，PR #1 期间对管理员预约人信息范围也进行了澄清。**Codex 处理与成果：** Codex 将业务约束整理为 FR/NFR 验收点；服务端实现由 B 负责、授权矩阵由 C 执行。**证据：** Decision Log D-009、PRD、`docs/evidence/5233cb9/nfr-03-matrix.jsonl`、Architecture ADR-006/007。

### 案例七：由团队评审修正 Epic/Story 的验收表达

**任务背景：** PR #4 的 Epic/Story 初稿需要让需求和验收保持一致。**智能体初始输出：** B/Codex 起草的 15 FR、3 NFR 被拆成四个 Epic、21 个 Story；评审发现若干验收歧义和追溯问题。**队友意见：** A 澄清分页边界和数据库冲突转换语义；需求负责人和 C 补充 SM/UJ 追溯及未知提交的用户核查；C 要求增加资格已满足后提交跨时刻的正向回归。**我的反馈与决定：** 我确认定向修订，保留现有 21 个 Story，不扩展新产品模块。**Codex/B 的修改与成果：** Codex 按评审要求定向调整文档，B 将意见落实到 AC 和追溯表；更新后为 98 条 AC。**证据：** [epics-review-pack.md](./_bmad-output/planning-artifacts/epics-review-pack.md)、`epics.md`、Decision Log D-039 至 D-045 及 PR #4 评论链接。

### 案例八：最终集成中的架构修复和风险审核

**任务背景：** PR #7 集成审核发现设备目录的本人账号数据准备边界存在 R-61 架构偏差。**团队输出：** A 对 `381f2ef` 的初次复核指出偏差未关闭，同时明确运行角色仍有对 `users` 整表 SELECT 的权限，且 39 条部分覆盖 AC 不能视为全覆盖。**我的反馈与协调：** 我协调 B 修复 R-61，并安排 C 在修复版本独立复测；组长最终确认 A 已对修复版本 `79ea72d` 和最终集成候选 `bc52e034fb04b30a3fc7edadca56b25958a0575e` 给出架构审核通过意见。**各成员处理结果：** B 提交修复并报告最终候选 Windows CI 37/37；C 对 `79ea72d` 独立执行全量回归 37/37，另行记录 NFR 和 R-61 专项结果。C 两轮复测证据目录分别有 52 和 54 个文件，共 106 个文件。**成果与边界：** R-61 架构偏差可关闭；A 的技术签核不等同于组长接受数据库权限限制或 15 条已知限制，也不等同于课程全部验收完成。运行角色对 `users` 整表 SELECT 的限制、39 条部分覆盖 AC 的分类和待组长审定状态继续保留。**证据：** `docs/evidence/pr7-architecture-review.md`、`docs/evidence/integration-381f2ef-c/C-review.md`、`docs/evidence/r61-79ea72d-c/C-review.md`、`docs/evidence/integration-20261205/README.md`、`docs/c-story-signoff.md`、`docs/closeout-ac-risk.md`。最终候选 CI 数值依据组长确认的最终集成记录；C 的 37/37 仅绑定 `79ea72d`。

## 7. 团队协调与最终交付

我把需求、架构、开发和测试的责任分开处理：Brief/PRD 决定“用户需要什么、范围到哪里”；A 的 Architecture/ADR 负责技术取舍；B 的集成和 Sprint 材料负责实现状态；C 的测试与独立复测负责说明哪些结果在何种版本上实际成立。评审意见进入文档后，我仍区分“提出意见”“组长确认”“团队已批准”和“实际验证通过”，不把其中一个状态自动推导成另一个。

最终技术阶段，A 对 `381f2ef` 初审指出 R-61 尚未关闭，B 修复后由 C 在 `79ea72d` 独立复测。C 的 37/37 全量回归、50/50 并发轮次、1000/1000 性能样本（P95 44.8057 ms）及 R-61 专项结果均绑定 `79ea72d`。B 报告的最终集成候选 `bc52e034fb04b30a3fc7edadca56b25958a0575e` Windows CI 为 37/37；这是 B/CI 对最终候选的结果，不与 C 对 `79ea72d` 的独立测试合并。A 已对 `79ea72d` 和 `bc52e03` 给出最终架构审核通过意见，故 R-61 架构偏差可关闭。C 的两轮独立复测证据分别为 52 和 54 个文件，共 106 个文件，见对应证据目录。

这些技术结果不自动接受数据库运行角色对 `users` 整表 SELECT 的剩余权限限制，也不自动把 39 条原部分覆盖 AC 改判为全覆盖。15 条已知限制仍待组长审定。A 的技术签核、B 的 CI 结果、C 的独立验收和组长的最终风险决定属于不同职责；技术交付已完成不等于课程全部验收或教师批准完成。

在最终文档阶段，我核查了课程十项交付物、Decision Log、Sprint 状态、风险处置和测试版本边界，并编写根 README 初稿。README 说明了 Windows 运行方法、用户操作、架构、测试证据、课程文档路径、AI 使用和待补录屏。它仍是待组长审核的交付初稿，不表示 15 条已知限制已被接受、所有 Story/Epic 已关闭或项目取得生产上线许可。

我还根据最新 ZIP 快照核对了根目录缺少 README、Decision Log 的正式位置、四个 Epic/21 个 Story/98 条 AC 的追溯口径，以及测试证据各自绑定的版本。README 中引用的 25 个本地相对链接均可解析。该快照没有 Git 元数据；我没有把候选版本写成已合并 main，也没有因文档整理重新运行测试或实验。

## 8. 个人成果与经验总结

我实际承担了产品问题定义、范围取舍、需求文件、NFR 目标、团队评审意见整合、Decision Log 维护、风险边界审查和最终交付整理。项目形成了 Product Brief、15 FR/3 NFR 的 PRD、架构与 8 条 ADR、4 个 Epic/21 个 Story/98 条 AC、Project Context、Sprint 状态、Decision Log、实验 A、测试报告、复盘和 README 初稿。团队还交付了运行源码、迁移、自动化测试和可定位的测试证据。

这段协作让我认识到 BMAD 的价值不只是生成文档，而是把需求发现、决策、架构、故事拆分和验收连接起来，让不同成员围绕共同约束工作。Coaching Path 和独立会话帮助我逐步回答问题并保留阶段责任；Human-in-the-loop 则要求我对范围、假设和风险承担最终判断。

同时，BMAD 输出本身不能证明需求真实、团队批准或实现正确。一个复合 AC 可能只被部分观察；静态代码审查不能替代运行测试；测试通过也不意味着生产安全。AI 会提出有用结构，也可能遗漏边界或表达不清，需要队友提出异议、人工作判断，再由文档差异和执行证据验证。对无法复原的历史和未知投入，诚实保留未知比编造完整叙事更可靠。

## 9. 证据索引

### 组长 BMAD 交互记录

以下阶段记录由组长保存，可用于核对时间线与交互内容；本报告是依据记录和项目产物整理的过程叙述，不是逐字聊天导出。

- `D:\LabBooking-BMAD-交互记录\leader-sessions\2026-11-11-product-brief-session.md`：Product Brief Discovery。
- `D:\LabBooking-BMAD-交互记录\leader-sessions\2026-11-12-prd-review-and-test-acceptance-session.md`：PRD、团队评审和测试验收。
- `D:\LabBooking-BMAD-交互记录\leader-sessions\2026-12-06-prd-discovery-and-review.md`：后续 PRD 交互整理。
- `D:\LabBooking-BMAD-交互记录\leader-sessions\2026-12-06-conversation-history-and-evidence.md`：会话历史及证据整理。

### 统一交互截图

组长将截图统一保存在当前项目根目录 `evidence/`。本报告不嵌入截图；以下列出实际文件名，供读者按需打开。文件名为摘要值，故仅凭文件名不推定其逐张对应哪个案例；案例的主要事实仍以相应 Decision Log、PR 评论和项目产物为准。

`evidence/061dde31bf569e4c39b08795189ae6e3.png` · `evidence/0cdc43a417ff495bac55b9eeed7031d4.png` · `evidence/1d8482b5f5701024f5cb3d3cf27c7d8b.png` · `evidence/29ade66624f06078af1e00dfcc0ba0f1.png` · `evidence/2f49346125372293b47806707fe29d72.png` · `evidence/36bcc3f2c07b29faa09656fa40d293cb.png` · `evidence/5bd09692cc33e08209bdd5f85a28d282.png` · `evidence/5d1c49da58e44e30d6c6f848298ca379.png` · `evidence/66ee637922b4da3508322f61c4f2c456.png` · `evidence/696c6bb672baf0f07260346995515b78.png` · `evidence/70417bbcc43fe8a50c5fa808c2314581.png` · `evidence/71371240f5cba9b95249ce5e8641bc28.png` · `evidence/9279d7afc49180d30e525013651b75d3.png` · `evidence/9feb41b7c401b53ae3d83c5e40ab424c.png` · `evidence/a6a2141ed3b450151d02db78bdf78b93.png` · `evidence/aee66b95297fcbcc84f23aa03cebd3d0.png` · `evidence/b14f5e72b473977087b3ba388271c0a0.png` · `evidence/b54505c6a71058704a237f75c935d7f6.png` · `evidence/bf3e5e05ba036aca2408b680b341e21b.png` · `evidence/c74f3287ab92e9eb6f90d1043ecabf31.png` · `evidence/d0769ce5369f24d1c43a1315c7757b3f.png` · `evidence/d427bc39b13fa6303bccb3c71d2b1f79.png` · `evidence/e38d19096bc0f46c3675abf2c676d07b.png`。

### 主要项目产物与过程日志

| 阶段/材料 | 项目相对路径 | 关联内容 |
|---|---|---|
| Product Brief | `_bmad-output/planning-artifacts/briefs/brief-LabBooking-2026-11-11/product-brief.md` | 初始产品目标、用户、范围与假设。 |
| Brief memlog | `_bmad-output/planning-artifacts/briefs/brief-LabBooking-2026-11-11/.memlog.md` | Brief 阶段过程补充。 |
| PRD 与 Validate | `_bmad-output/planning-artifacts/prds/prd-LabBooking-2026-11-12/prd.md`、`review-rubric.md`、`validation-report.md`、`m1-closeout-summary.md` | 15 FR、3 NFR、评审与 Validate 历史结果。 |
| PRD memlog | `_bmad-output/planning-artifacts/prds/prd-LabBooking-2026-11-12/.memlog.md` | PRD 阶段过程补充。 |
| Decision Log | `_bmad-output/planning-artifacts/decision-log.md` | D-001 至 D-045；Brief/PRD 选择、PR #1 反馈及 PR #4 修订。 |
| Architecture memlog | `_bmad-output/planning-artifacts/architecture/architecture-LabBooking-2026-11-16/.memlog.md` | A 的架构讨论过程补充。 |
| Architecture / ADR / Spine | `_bmad-output/planning-artifacts/architecture/architecture-LabBooking-2026-11-16/architecture.md`、`ARCHITECTURE-SPINE.md` | A 负责的架构决定及稳定约束。 |
| Epic/Story 评审 | `_bmad-output/planning-artifacts/epics-review-pack.md`、`epics.md`、`requirements-traceability.md` | PR #4 团队意见、21 Story 和 AC 追溯。 |
| PR #7 架构复核 | `docs/evidence/pr7-architecture-review.md` | R-61 初审与后续修复说明；最终通过意见按组长确认记录。 |
| C 两轮独立复测 | `docs/evidence/integration-381f2ef-c/`、`docs/evidence/r61-79ea72d-c/` | 分别 52、54 个证据文件；后者绑定 R-61 修复版本 `79ea72d`。 |
| B 最终集成与 CI | `docs/evidence/integration-20261205/README.md`、`integration-results.zip` | B 的集成结果及 Windows CI 证据；最终候选 CI 37/37。 |
| C 验收与风险 | `docs/c-story-signoff.md`、`docs/closeout-ac-risk.md`、`docs/test-report.md`、`docs/test-traceability.md` | Story 3.8/4.5 技术签核、AC 覆盖分层及测试结论。 |
| 实验 A 与复盘 | `docs/experiment-a/report.md`、`retrospective.md` | X/Y 实验、证据边界和复盘。 |
| 最终交付文档 | `README.md`、`LabBooking_组长_BMAD智能体交互过程记录.md` | README 初稿及本交互报告。 |

### PR 与课程交付边界

- PR #1：Product/PRD 阶段团队评审及合并；意见摘要见 PRD M1 收尾摘要和 Decision Log。部分评审原文、身份或 Review 状态不完整的内容不扩写为正式批准。
- PR #4：Epic/Story 审核和定向修订；PR 评论链接见 `epics-review-pack.md` 和 Decision Log D-040 至 D-045。
- PR #7：R-61 修复及最终集成。A 的最终架构通过意见、B 对最终候选的 CI 37/37、C 对 `79ea72d` 的 37/37 独立回归分别记录，不混为同一次验收。
- 技术签核不等于组长接受剩余风险；当前记录仍保留 `users` 整表 SELECT 权限限制和 39 条部分覆盖 AC（12 条针对性补测子条件、12 条静态证据、15 条已知限制）。实验 B 无执行报告或教师免做证明，不宣称已完成或免做。

### 集中说明

本报告按组长要求以阶段记录和项目成果作最终整理，不重新收集会话或恢复逐字对话。组长阶段记录、截图、正式文件、PR、memlog 和测试证据应结合阅读；角色姓名及各 AI 产品在不同历史会话中的完整模型版本仍以组长可核实的课程材料为准。报告没有统计或预判课程 AI 否决/修改计分数量。
