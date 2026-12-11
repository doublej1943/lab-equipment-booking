# LabBooking 课程作业最终验收与正式定稿审计

- **审查基线：** `17489130050fd50c526cc540bd1520f7d72f0468`（远程 `origin/main`，2026-12-07 获取）。该提交为 PR #8 的合并提交，并包含 `3331fc1` 的课程交付文档同步。
- **审查范围：** 课程 PPT 第 32–39 页所列门槛、十类产物、Decision Log、实验 A、Git/Sprint 过程材料与根目录交付导航。
- **口径：** `满足`、`部分满足`、`不满足`、`未核实`、`暂缓`、`不适用`。静态核查、历史证据、测试运行、风险接受和组长人工验收彼此不互相替代。

## 1. 选题硬性门槛

| 门槛 | 结论 | 仓库证据与边界 |
| --- | --- | --- |
| 3–4 人团队 | 满足 | README 记录组长、A、B、C 四个责任角色；Git 历史有多作者贡献。原始 Git 作者邮箱存在同成员多身份，不能仅以邮箱计数推导精确人数。 |
| 真实问题与明确用户 | 部分满足 | Product Brief/PRD 定义学生、研究人员和管理员及预约冲突问题；业务场景和痛点明确标为模拟假设，未找到真实用户调研。 |
| 至少 3 Epic、12 Story | 满足 | `epics.md`：4 Epic、21 Story。 |
| 至少 2 条可测量 NFR | 满足 | PRD：NFR-01 并发一致性、NFR-02 完整读取 P95、NFR-03 授权矩阵，共 3 条。 |
| 并发/一致性风险 | 满足 | PRD P0、ADR-004/005、D-015；`79ea72d` 原始 C 证据记录 NFR-01 50/50 轮。 |
| 非静态或换皮项目 | 满足 | Flask/Service/PostgreSQL/Alembic、认证、设备维护、预约事务与测试目录均存在。 |
| 评审机可按 README 运行 | 部分满足 | 已完成本机部署和运行验证：Python 3.13.18，锁定软件包 60/60 SHA-256 校验、60/60 离线安装，`pip check` 通过；PostgreSQL 17.12，迁移至 `0002 (head)`，Waitress 成功启动，登录页面 HTTP 200。该证据不替代全量业务验收。 |
| 四周、两个 Sprint 过程材料 | 部分满足 | 版本控制中有 `sprint-status.yaml` 的多次提交（如 `15abe00`、`7ca412e`、`806d393`、`cdf937b`）；`sprint-handoff.md` 同时说明早期 M2/Sprint 快照无法核实。 |

## 2. 十类必交产物

| 产物 | 结论 | 实际路径 / 说明 |
| --- | --- | --- |
| Product Brief | 满足 | [`product-brief.md`](../_bmad-output/planning-artifacts/briefs/brief-LabBooking-2026-11-11/product-brief.md)；保留模拟场景与真实用户验证限制。 |
| PRD | 满足 | [`prd.md`](../_bmad-output/planning-artifacts/prds/prd-LabBooking-2026-11-12/prd.md)；15 FR、3 NFR、业务规则与范围边界。 |
| Architecture / ADR | 满足 | [`architecture.md`](../_bmad-output/planning-artifacts/architecture/architecture-LabBooking-2026-11-16/architecture.md)；ADR-001～008。A 的最终技术意见见 [`pr7-architecture-review.md`](evidence/pr7-architecture-review.md)。 |
| Epics + Stories | 满足 | [`epics.md`](../_bmad-output/planning-artifacts/epics.md)；4 Epic、21 Story、98 AC。 |
| Project Context | 满足 | [`project-context.md`](../_bmad-output/planning-artifacts/project-context.md)；识别到 70 条 R-xx 规则。 |
| Sprint Status | 部分满足 | [`sprint-status.yaml`](../_bmad-output/implementation-artifacts/sprint-status.yaml) 已跟踪并有多次更新；当前为 2 done、19 review、4 Epic in-progress，早期里程碑材料不完整。 |
| 源码与测试 | 部分满足 | `labbooking/`、`tests/`、`migrations/`、[`test-report.md`](test-report.md)。最终独立回归只对被测提交负责，39 条复合 AC 仍为部分覆盖处置。 |
| Decision Log | 满足（数量）；评分待教师判定 | 根目录 [`decision-log.md`](../decision-log.md) 有连续 D-001～D-046，共 46 条。D-017、D-019 为直接否决；D-040～D-045 为有产物落点的实质修改候选，D-046 为课程 MVP 管理性结项决定。 |
| Retrospective | 满足 | 根目录 [`retrospective.md`](../retrospective.md)，含实验 A、风险处置、最终集成边界及成本/局限。 |
| README 与交付材料 | 已齐备；课程评分待教师判定 | 根目录 [`README.md`](../README.md)、`README.docx`、四份成员交互记录和 [`LabBooking-系统演示视频.zip`](../LabBooking-系统演示视频.zip) 已提供；README 含仓库 ZIP 下载入口及 Releases 备用入口。 |

## 3. 质量、测试与风险边界

- `5233cb9` 的 C 正式报告：33/33，NFR-01 50/50，NFR-02 1000/1000、P95 56.3943 ms，NFR-03 矩阵 70 项；见 [`test-report.md`](test-report.md) 与 `docs/evidence/5233cb9/`。
- `381f2ef` 的 C 集成复测原始 XML 为 36 tests、0 failures、0 errors；汇总 JSON 记录 50/50、1000 正确读取和 P95 39.7893 ms；目录含 52 个文件。
- `79ea72d` 的 C R-61 复测原始 XML 为 37 tests、0 failures、0 errors；汇总 JSON 记录 50/50、1000 正确读取、P95 44.8057 ms、R-61 边界 1/1；目录含 54 个文件。
- B 报告候选 `bc52e03` Windows CI 37/37；A 的架构技术意见适用于该候选。不得把 `79ea72d` 的 C 37/37 自动重述为 `bc52e03` 或合并后 main 的重新运行结果。
- 39 条部分覆盖 AC 保持 12 条针对性补测、12 条静态证据、15 条已知限制的真实分类。组长已接受课程 MVP 剩余风险；接受不等于风险消除、全量通过或生产许可。

### 最终部署、运行与演示证据

组长在本人 Windows 电脑完成了课程交付所需的本机部署和运行验证：Python 3.13.18；锁定软件包 60/60 SHA-256 校验；锁定构建 60/60 离线安装；`pip check` 通过；PostgreSQL 17.12；Alembic 迁移至 `0002 (head)`；配置三个合成演示账号；Waitress 成功启动；登录页面返回 HTTP 200。金晶亲自登录并操作系统，完成演示视频录制。视频已打包为根目录 [`LabBooking-系统演示视频.zip`](../LabBooking-系统演示视频.zip)，并通过 PR #12 合并；Release 和仓库根目录均保留交付入口。上述证据支持本机部署、运行和演示已完成，不宣称 98 条 AC 全部动态验收通过，也不替代教师验收。

本轮还完成课程 PPT 对照审计、规划材料定稿、文档补充、历史证据归档、文件链接修复、四位成员 BMAD 交互记录汇总和最终交付包完整性检查。实验 B 仍不适用、不补做。

## 4. 两条 FR 追溯抽查

| 需求链 | 追溯结论 |
| --- | --- |
| FR-BOOK-03：冲突/重复提交不得产生第二条 Confirmed | PRD FR-BOOK-03 → D-015、ADR-004/005 → Story 3.3 与 NFR-01 Story 3.8 → `labbooking/bookings/` 的 Service/模型/事务实现 → `docs/evidence/5233cb9/nfr-01.json` 与 `docs/evidence/r61-79ea72d-c/verified-summary.json`。`79ea72d` 的 50/50 运行支持该版本的并发结论；其他复合 AC 子条件仍按风险表处理。 |
| FR-AUTH-02：服务端身份、角色和资源所有权 | PRD FR-AUTH-02 → ADR-006/007、Project Context 权限规则 → Story 1.3、1.4、4.4 → `labbooking/auth/`、Route/Service 的可信 Actor 与授权检查 → `docs/evidence/5233cb9/nfr-03-matrix.jsonl` 的 70 项矩阵。该矩阵是原产品基线运行，不等于每个后续提交重新执行 70 项。 |

## 5. 人机决策日志抽查

| 记录 | 类型 | 可核实链条 |
| --- | --- | --- |
| D-017 | 直接否决 AI 建议 | 原生 SQLAlchemy 建议 → A 明确选择 Flask-SQLAlchemy → Architecture/ADR 落点 → 后续实施与测试证据。 |
| D-019 | 直接否决 AI 建议 | 设备级互斥方向 → A 改为共享锁创建与直接 UPDATE 停用 → ADR-003 / 事务验证。 |
| D-040 | 实质修改 AI 工件 | A/C 指出分页上限歧义 → 修正 page 与 page_size 边界 → `epics.md` 3.4-AC2。 |
| D-041 | 实质修改 AI 工件 | A/C 区分业务预检查与唯一约束异常转换 → Story 3.3/3.7、DP-07。 |
| D-042 | 实质修改 AI 工件 | 纠正 SM-02 与性能 Story 关联 → UJ/SM/E2E 追溯。 |
| D-043 | 实质修改 AI 工件 | 503 结果未知 → 本人列表/详情 GET 核查且禁止自动重发。 |
| D-044 | 实质修改 AI 工件 | 补充锁后资格已满足、提交跨开始时刻的正向 AC。 |
| D-045 | 实质修改 AI 工件 | 合成资料用于课程演示/开发/测试；真实资料仅按需导入。 |

以上 8 条是证据较完整的“直接否决或实质修改”候选，满足数量口径，但课程评分仍由教师依据原始交互、评审和产物自行判定。不得把普通采纳或重复修订重复计数。

## 6. 实验 A 核查

[`docs/experiment-a/report.md`](experiment-a/report.md) 记录：X（完整 BMAD）最终验收 4/4；Y（直接 AI 实现）首版 2/4，修复后 4/4；两组首次评审通过率均为 0/1；Project Context 偏离为 X 0、Y 3；ADR 偏离为 X 0、Y 1；done 后返工两组均观察为 0，但完整期间事实未知。实验在同一 Windows 11、锁定 Python 3.13.18、PostgreSQL 17.12 及合成数据下完成。

结论为**部分满足**：原始材料支持一个受控小样本比较，不能据此推导 12 个 Story 的确定净收益、完整工时节省或真实用户价值。实验 B 不在本轮范围，标记为不适用，不补做也不伪造结果。

## 7. 规划文档定稿状态

| 工件 | 定稿前 | 本次状态 | 理由 |
| --- | --- | --- | --- |
| Product Brief、PRD、Architecture、Architecture Spine、Epics、Project Context、Requirements Traceability | `draft` | `final-delivery` | 已形成课程交付基线并有实现/测试/评审索引；明确保留历史阶段说明、开放风险及非教师批准边界。 |
| Development Readiness、Epics Review Pack | `draft` | `archived` | 前者是开发前门槛，后者是 PR #4 历史评审包；不应伪装为当前测试结论或 GitHub APPROVED。 |

## 8. Git、Sprint 与团队协作

审查基线可达历史共 54 个提交。`sprint-status.yaml` 在 Git 历史中有至少四次相关更新，证明并非单一归档快照；但现有交接材料明确说明较早的 M2/Sprint 期内状态无法核实，因此 M1～M4 的教师/平台验收材料为**未核实**。README、Decision Log、架构签核、C 复测和四份成员交互记录共同支持角色分工与交付协作；Git 邮箱别名不能替代团队成员身份核验。

## 9. 本次修复

1. 将可交付的核心规划工件标为 `final-delivery`，并增加不等于教师批准、生产就绪或全量 AC 覆盖的导读。
2. 将 `development-readiness.md` 与 `epics-review-pack.md` 标为 `archived`，以免历史过程材料被误读为当前结论。
3. 修复根目录 `decision-log.md` 中 10 条指向 `epics.md`、`requirements-traceability.md`、`development-readiness.md` 的失效相对链接。
4. 更新 README 的规划产物状态、成员交互记录导航、实验 B 范围说明及已完成的系统演示视频下载入口。
5. 新增本审计报告。
6. 将已完成的系统演示视频 ZIP 放入仓库根目录，在 README.md 和 README.docx 提供下载定位，并保留 GitHub Releases 备用入口。

## 10. 尚未满足、未核实或暂缓

| 事项 | 状态 | 是否阻断材料提交 |
| --- | --- | --- |
| 真实实验室用户验证与业务假设 | 未核实 | 不阻断课程 MVP 材料，但阻断生产化宣称。 |
| 数据库运行角色对 `users` 整表 SELECT 的最小权限 | 已知限制 | 不阻断已接受的课程 MVP 范围；阻断生产安全结论。 |
| 15 条已知限制 AC 与 12 条静态证据 | 部分满足 | 不得声称 98 AC 全覆盖。 |
| 19 Story review、4 Epic in-progress | 部分满足 | 不改写状态；课程最终验收仍需组长判断。 |
| M1–M4 课程系统/教师验收 | 未核实 | 不得声称已经通过里程碑。 |
| 演示视频 | 已完成 | ZIP 位于仓库根目录，README.md 提供相对链接，GitHub Releases 保留备用下载入口。 |
| 实验 B | 不适用 | 本轮明确不开展。 |
| 组长亲自运行系统、登录、操作和演示录制 | 已完成 | 支持课程 MVP 的本机运行与交付演示；不等于全量业务验收、教师验收或生产上线批准。 |

## 11. 审计结论

**课程 MVP 已完成管理性结项，课程交付材料具备提交前审定条件，但项目总体仍只能判定为“部分满足”。** 核心规划、实现、测试、实验 A、Decision Log、风险处置、部署运行、演示和协作材料均已在仓库中形成可追溯入口；本次已将适当文档转为最终交付/归档状态，并消除了已识别的本地链接和说明冲突。技术 Sprint 状态仍为 2 个 Story `done`、19 个 Story `review`、4 个 Epic `in-progress`，不改写为全量技术完成。

该结论不替代教师评分、M1–M4 课程验收、真实用户验证、生产上线批准或 98 条 AC 全覆盖。提交时应同时保留本报告、README、风险处置、部署演示证据和原始测试证据，不以“管理性结项”措辞掩盖上述边界。
