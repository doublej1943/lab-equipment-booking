# LabBooking

LabBooking 是一套面向实验室学生、研究人员和管理员的设备预约系统课程 MVP。它把设备目录、半天时段可用性、预约记录和设备维护集中在一个 Web 应用中；核心一致性目标是同一设备、同一日期、同一时段最多只有一条有效预约。

> 本 README 是课程 MVP 的当前交付说明。测试结论均绑定到对应的被测版本；39 条部分覆盖 AC 按风险清单分类，组长已于 2026-12-06 接受本次课程范围内的剩余风险。课程 MVP 的交付状态不代表生产上线许可。

## 项目范围

普通用户可以登录、查询设备和 AM/PM 时段、创建预约、查看本人记录，以及在预约开始前取消本人预约。管理员可以新增和编辑设备、启用或停用设备、查询预约，并查看停用设备影响的未来预约以便线下协调。

冲突预约由系统拒绝；设备停用不会自动取消既有预约。预约和用户操作由服务端检查身份、角色及资源归属。课程演示使用合成账号和数据，不导入真实个人资料。

## 技术栈与架构

- Python 3.13.18、Flask 3.1.3、Flask-SQLAlchemy 3.1.1、SQLAlchemy 2.0.54。
- PostgreSQL 17.12、Psycopg 3.2.10、Alembic 1.20.1；Windows Conda 锁文件固定 60 个构建及校验值。
- Flask/Jinja2 服务端渲染、Waitress 同步 WSGI 服务；Tailwind CSS 4.3.5 和 Lucide Static 1.80.0 用于静态资源构建。
- 轻量分层单体按 Auth、Devices、Bookings 划分：Route 处理 HTTP，Service 承担业务规则、授权与事务，SQLAlchemy/PostgreSQL 负责数据访问和完整性。

预约并发控制由数据库和事务共同保障：创建预约与停用设备通过 ADR-004 的设备行锁协调；数据库部分唯一索引对 `Confirmed` 预约提供最终唯一性约束；取消先锁定 Booking，再检查取消资格（ADR-005）。应用不自动重试结果未知的写请求，用户可通过本人预约列表或详情查询最终状态。

更多设计见 [Architecture 与 ADR](./_bmad-output/planning-artifacts/architecture/architecture-LabBooking-2026-11-16/architecture.md)、[Architecture Spine](./_bmad-output/planning-artifacts/architecture/architecture-LabBooking-2026-11-16/ARCHITECTURE-SPINE.md) 和 [Project Context](./_bmad-output/planning-artifacts/project-context.md)。

## Windows 环境配置与启动

完整版本清单、PostgreSQL EDB 包校验值、环境复现说明和故障排查见 [Windows 开发与运行说明](./docs/development-runtime.md)。以下是本机合成数据演示的入口。连接串和口令只放在当前 PowerShell 会话或仓库外的受控文件中，不要提交到仓库。

### 1. 准备环境

在 Windows x64 上安装 Micromamba，并准备已运行的 PostgreSQL 17.12 实例。以下按开发运行说明下载 EDB PostgreSQL 17.12-2 二进制包、校验 SHA-256 并设置本机工具路径；这一步提供运行时检查和临时测试所需的二进制，不会替你安装或启动长期运行的数据库服务。然后创建锁定 Python 环境：

```powershell
$pgRoot = Join-Path $env:LOCALAPPDATA 'LabBookingPrep\edb-verified'
$pgArchive = Join-Path $env:TEMP 'postgresql-17.12-2-windows-x64-binaries.zip'
curl.exe -fLsS --retry 2 -o $pgArchive https://get.enterprisedb.com/postgresql/postgresql-17.12-2-windows-x64-binaries.zip
if ($LASTEXITCODE -ne 0) { throw 'PostgreSQL download failed' }
if ((Get-FileHash $pgArchive -Algorithm SHA256).Hash -ne '520c8c6f19abb3b31fa83ec5e486e2f769eedd7593d94e60a7cda8a5bfb4df91') { throw 'PostgreSQL checksum mismatch' }
New-Item -ItemType Directory -Force $pgRoot | Out-Null
tar.exe -xf $pgArchive -C $pgRoot pgsql/bin pgsql/lib pgsql/share
if ($LASTEXITCODE -ne 0) { throw 'PostgreSQL extraction failed' }
$env:LABBOOKING_PG_BIN = Join-Path $pgRoot 'pgsql\bin'

micromamba create -y -n labbooking -f conda-win-64.lock
micromamba activate labbooking
python -m pip check
npm.cmd ci --no-audit --no-fund
```

`LABBOOKING_PG_BIN` 应指向包含 PostgreSQL 可执行文件的 `bin` 目录。Node 只用于安装和构建本地静态资源；应用运行时直接读取生成的静态文件。

### 2. 创建开发数据库

首次使用时，在 PostgreSQL 管理会话中为开发和测试分别创建数据库与角色，并交互设置口令。开发库和测试库必须使用不同数据库名：

```sql
CREATE ROLE labbooking_app LOGIN;
CREATE ROLE labbooking_migrator LOGIN;
\password labbooking_app
\password labbooking_migrator
CREATE DATABASE labbooking_dev OWNER labbooking_migrator;
CREATE DATABASE labbooking_test OWNER labbooking_migrator;
```

在项目根目录的 PowerShell 会话中配置开发环境、迁移并检查版本：

```powershell
function Read-DatabaseUrl($prompt) {
    [System.Net.NetworkCredential]::new('', (Read-Host $prompt -AsSecureString)).Password
}
$env:LABBOOKING_ENV = 'development'
$env:LABBOOKING_SECRET_KEY = python -c "import secrets; print(secrets.token_urlsafe(48))"
$env:LABBOOKING_DEV_DATABASE_URL = Read-DatabaseUrl '开发库普通角色连接串'
$env:LABBOOKING_MIGRATION_DATABASE_URL = Read-DatabaseUrl '同一开发库维护角色连接串'
$env:LABBOOKING_TRANSPORT = 'local-http'
python -m alembic upgrade head
python -m alembic current
```

连接串格式为 `postgresql+psycopg://用户名:编码后口令@127.0.0.1:5432/数据库名`。普通角色和迁移角色应指向同一主机、端口及数据库，但必须使用不同账号。

### 3. 准备合成账号并启动

在仓库外准备仅供本地使用的 UTF-8 JSON 文件。顶层为非空数组，每项包含四个字符串字段：`username`、`password`、`phone`、`role`；`role` 为 `user` 或 `admin`。使用合成账号和符合字段格式的合成手机号，不使用真实用户资料。

```powershell
$accountFile = Read-Host '输入仓库外合成账号 JSON 文件的完整路径'
python -m flask --app labbooking:create_app init-users "$accountFile"
if ($LASTEXITCODE -ne 0) { throw '账号初始化未完成，请核对后再启动' }
Remove-Item Env:LABBOOKING_MIGRATION_DATABASE_URL
python -m waitress --listen=127.0.0.1:8080 --call labbooking:create_app
```

浏览器打开 [http://127.0.0.1:8080/login](http://127.0.0.1:8080/login)。停止服务请在运行窗口按 `Ctrl+C`。本地回环 HTTP 使用 `LABBOOKING_TRANSPORT=local-http`；部署到 HTTPS 环境应使用默认安全传输配置，并另行管理密钥、账号和数据库。

### 4. 运行环境检查和测试

按开发运行说明设置 PostgreSQL 程序路径和新的证据目录后，可执行：

```powershell
python -m tools.verify_runtime
if ($LASTEXITCODE -ne 0) { throw '运行环境验证失败' }
python -m pytest -q tests --tb=short
if ($LASTEXITCODE -ne 0) { throw '测试出现失败' }
```

此处是复现入口，不表示本 README 编写期间重新运行了测试。已归档的正式结果和被测版本见下文。

## 使用指南

### 普通用户

1. 使用 `user` 角色账号登录。
2. 在设备目录选择设备和未来日期，查看上午 AM 或下午 PM 的可用情况。
3. 提交无冲突的预约；成功后在“我的预约”或预约详情中核对设备编号和状态。
4. 在预约开始前取消本人预约。若提交响应表示结果尚未确认，先从本人预约列表或详情查询状态，不要假定写请求已成功或失败。

用户不能查看他人的预约信息，也不能取消他人的预约。

### 管理员

使用 `admin` 角色账号登录后，可从设备目录新增设备、编辑名称和位置、启用或停用设备。停用设备仍保留并显示已有预约；管理员应查看受影响预约并线下协调。管理员可以筛选和查看预约，也可以打开受限的具体预约协调详情；系统不允许管理员代替用户取消预约。

## 测试结果与版本边界

下表区分产品基线、集成版本、R-61 修复后的独立复测，以及组长提供的最终集成候选。不同版本的结果不合并计数。

| 版本 | 证据与结果 | 解释 |
|---|---|---|
| `5233cb98fef2f92f42ef223ca8e301151e55ea70` | [C 正式测试报告](./docs/test-report.md)、[原始汇总和样本](./docs/evidence/5233cb9/run-summary.md)：仓库测试 33/33；NFR-01 50/50；NFR-02 1000/1000，P95 56.3943 ms；NFR-03 70 项授权矩阵通过。 | 原产品基线的正式独立结果。 |
| `381f2ef0ac726074dd05329e1a1f710438430ba5` | [C 集成复测](./docs/evidence/integration-381f2ef-c/C-review.md)：36/36；NFR-01 50/50；NFR-02 1000/1000，P95 39.7893 ms；另有风险用例 13/13、独立 HTTP 1/1。 | R-61 修复前集成版本；当时 A 指出架构偏差尚未关闭。 |
| `79ea72d22dc290842c8376cf7de5c51666f1b4c0` | [C 对 R-61 修复版本的独立验收](./docs/evidence/r61-79ea72d-c/C-review.md)：全量回归 37/37；NFR-01 50/50；NFR-02 1000/1000，P95 44.8057 ms；独立 R-61 隐私专项 1/1；另有风险用例 13/13 和 HTTP 1/1。 | C 的最终独立复测版本。NFR 和专项结果均只对记录中的运行及环境负责。 |
| `bc52e034fb04b30a3fc7edadca56b25958a0575e` | 组长提供的 PR #7 最终集成候选标识；A 的最终架构技术意见为通过，适用于该候选。 | 该候选与 `79ea72d` 的产品、测试代码及数据库迁移一致；A 未重新运行测试。不得把 `79ea72d` 的 37/37 自动归到该候选。 |
| `f8810d7` | 组长提供的 GitHub 页面显示 PR #7 已合并 main，合并提交为该版本。 | 此信息来自组长提供的页面记录；当前 ZIP 不含 `.git`，本轮未独立执行 Git 或访问 GitHub 核验。 |

R-61 修复涉及统一 HTTP 认证入口和设备目录路由；C 对 `79ea72d` 的专项检查确认页面只显示当前用户资料、伪造参数无效，相关拒绝路径不加载账号展示数据。数据库运行角色仍有对 `users` 整表的 `SELECT` 权限，应用投影不等同于数据库列级隔离。A 的最终架构通过意见待正式归档，参见 [PR #7 架构复核记录](./docs/evidence/pr7-architecture-review.md)。

原追溯表共 98 条 AC，其中 59 条标为已执行、39 条为部分覆盖。收尾处置将 39 条分为 12 条针对性补测子条件、12 条静态证据、15 条已知限制待组长审定；静态核对不是实际测试，针对子条件的补测也不代表整条复合 AC 全覆盖。详情见 [测试追溯](./docs/test-traceability.md) 和 [部分覆盖 AC 风险处置](./docs/closeout-ac-risk.md)。

最新 Sprint 文件记录 4 个 Epic 均为 `in-progress`；21 个 Story 中 3.8、4.5 为 `done`，其余 19 个为 `review`。这表示课程交付状态仍需人工审定，不等于生产上线许可。

## BMAD 课程交付物索引

| 交付物 | 仓库相对路径 | 当前说明 |
|---|---|---|
| Product Brief | [`_bmad-output/planning-artifacts/briefs/brief-LabBooking-2026-11-11/product-brief.md`](./_bmad-output/planning-artifacts/briefs/brief-LabBooking-2026-11-11/product-brief.md) | 文档存在，状态为 draft。 |
| PRD | [`_bmad-output/planning-artifacts/prds/prd-LabBooking-2026-11-12/prd.md`](./_bmad-output/planning-artifacts/prds/prd-LabBooking-2026-11-12/prd.md) | 15 FR、3 NFR；Validate 结果为有条件通过/Fair，团队正式确认材料仍需核实。 |
| Architecture 与 ADR | [`architecture.md`](./_bmad-output/planning-artifacts/architecture/architecture-LabBooking-2026-11-16/architecture.md) | 含 ADR-001 至 ADR-008。 |
| Architecture Spine | [`ARCHITECTURE-SPINE.md`](./_bmad-output/planning-artifacts/architecture/architecture-LabBooking-2026-11-16/ARCHITECTURE-SPINE.md) | 架构约束索引。 |
| Epics 和 Stories | [`epics.md`](./_bmad-output/planning-artifacts/epics.md) | 4 Epic、21 Story、98 AC；Story 内容集中在 Epics 文档。 |
| Project Context | [`project-context.md`](./_bmad-output/planning-artifacts/project-context.md) | 规则和实现约束；文件仍标为部分草稿。 |
| Sprint 状态 | [`sprint-status.yaml`](./_bmad-output/implementation-artifacts/sprint-status.yaml) | 2 done、19 review；4 Epic in-progress。 |
| 源码和测试 | [`labbooking/`](./labbooking/)、[`tests/`](./tests/)、[`migrations/`](./migrations/) | 见上述版本绑定的报告和原始证据。 |
| Decision Log | [`decision-log.md`](./decision-log.md) | D-001 至 D-045；D-017、D-019 为 2 条有证据的 AI 建议否决；D-040～D-045 为 6 条有证据的 AI 输出实质修改；合计 8 条批判性介入案例。 |
| Retrospective | [`retrospective.md`](./retrospective.md) | 已追加 2026-12-06 组长风险处置与最终状态；组长亲自运行系统后的最终验收仍待确认。 |
| Word README | [`README.docx`](./README.docx) | BMAD 交互过程、团队分工、人工决策案例、项目文件结构及 PPT 作业核查。 |
| README 文档 | [`README.md`](./README.md)、[`README.docx`](./README.docx) | Markdown 说明运行与测试；Word 说明 BMAD 交互过程、人工决策与最终文件结构。按教师最新说明，本组无需提交演示录屏。 |

实验 B 按教师最新说明对本组免做；无需提供执行报告或影响分析，不作为本组缺交项。PPT 原始通用说明仍列有实验 B，项目状态按教师最新要求执行。

## 教师最新补充说明（本组适用）

- **实验 B：** 根据团队收到的教师最新明确说明，本组免做实验 B；无需提交变更注入记录、影响分析或实验 B 报告，因此不作为本组缺交项。PPT 原始通用说明第 35 页仍列有实验 B 流程，本项目按教师最新要求执行。`retrospective.md` 保留“按批准范围不开展”的历史记录。
- **演示录屏：** 根据教师最新说明，当前无需提交演示录屏。PPT 原始交付物表第 33 页曾列“README.md + 演示录屏”；本项目按教师最新要求执行。
- 本说明记录团队提供的最新教师口径；当前 ZIP 不含教师书面通知附件，不声称存在未提供的书面证明。

## 实验 A 与真实环境边界

[实验 A 报告](./docs/experiment-a/report.md)记录 X（完整 BMAD）与 Y（直接实现）各一个 Story 的受控比较及独立复测。报告保留了工作流、时间线、首轮缺陷、权限差异和观察窗口限制；规划人时、完整期间返工事实和 12 个 Story 的净收益方向均未被虚构。该实验不是对真实实验室用户或生产部署的评估。

本系统的业务量、用户痛点和管理收益源于课程模拟场景；仓库没有可引用的真实用户访谈、真实生产数据或外部部署结果。受控 SQLSTATE 注入也不等于实际制造死锁、超时或连接耗尽。其余未验证条件与风险应按测试报告逐项审定。

## 团队分工

| 角色 | 负责范围 | 成员 |
|---|---|---|
| 组长 | Product Brief、PRD、产品决策、Decision Log、最终交付 | 金晶 |
| A | Architecture、ADR、Project Context、架构审核 | 刘燕玲 |
| B | Epic、Story、系统开发、Sprint、CI、最终集成 | 陈衍杰 |
| C | 测试、NFR 验证、实验 A、独立复测及复盘 | 朱乃哲 |

## 人机决策日志评分口径说明

Decision Log 共 D-001 至 D-045（45 条），超过 PPT 的 15 条记录要求。经逐条核对原始 AI 初稿、人工评审意见及实际产物修改落点，本项目将以下记录认定为有证据的批判性人机介入：

- **AI 建议否决 2 条：** D-017（否决原生 SQLAlchemy + Session 工厂方案，改用 Flask-SQLAlchemy）；D-019（否决创建端互斥排队方向，改为共享锁创建与设备停用直接 UPDATE 的协调方案）。
- **AI 输出实质修改 6 条：** D-040（分页 page/page_size 校验边界）；D-041（业务预检查与数据库唯一索引异常转换边界）；D-042（纠正 SM-02 指标映射并补齐 UJ/SM 到 E2E 的追溯）；D-043（提交结果未知时的用户提示与 GET 核查路径）；D-044（新增跨预约开始时刻的正向验收条件）；D-045（澄清合成资料可用于课程演示、开发和自动化，真实资料仅用于按需导入）。

**自评统计：8 条有证据的批判性介入案例（2 条否决 + 6 条实质修改），达到 PPT 至少 5 条的要求。** D-040～D-045 不重复计为新的独立业务/架构决策；其计分依据是对 AI 初稿的实质修改，而非新增编号本身。每条均有初稿、人工意见和修改落点，详见 [`decision-log.md`](./decision-log.md) 的“课程评分自评认定”附录。此自评不代表相关功能测试已经通过，也不替代教师最终评分。

## AI 使用声明

项目记录显示，团队在需求、架构、Story、实现和测试材料中使用过 AI 辅助；产品范围、人工决策、代码审查、测试判定和风险处置仍由团队成员负责。可追溯的过程摘要见 [Decision Log](./decision-log.md)、阶段审核记录和各项证据报告。未归档的 AI 原始会话不在此补写。

项目整体使用的 AI 模型及版本尚未完整核实，待组长补充。实验 A 的报告单独记录 X/Y 会话使用 `gpt-6.2-sol / xhigh`；该记录不代表项目其他阶段的模型版本。

## 已知限制与交付状态

- 组长已于 2026-12-06 明确接受课程 MVP 范围内的剩余风险，包括 15 条已知限制 AC；风险接受不表示缺口消除或生产环境适用。
- 数据库运行角色对 `users` 整表的 SELECT 权限仍在；不得将应用层字段投影描述为数据库列级权限。
- 39 条部分覆盖 AC 未全部通过；证据分类与处置见风险清单。
- Product Brief、PRD 和 Project Context 保留 draft/草稿状态；正式团队批准及教师验收凭据需按课程要求归档。
- 最终候选 `bc52e03`、C 独立复测提交 `79ea72d` 和合并后的 main `f8810d7` 是不同版本。PR #7 已合并的状态来自组长提供的 GitHub 页面；不把 `79ea72d` 的测试结果自动归到最终候选或合并后的 main。
- 按教师最新说明，本组实验 B 免做，当前无需提交演示录屏；真实数据导入、外部生产部署及生产上线审批不属于已验证交付。

**当前交付状态：** 主要源码、测试、课程文档及证据已形成；A 对最终候选的架构技术意见为通过，组长已于 2026-12-06 接受课程 MVP 剩余风险，PR #7 已按组长提供记录合并至 main（`f8810d7`）。实验 B 免做、当前无需演示录屏，均按教师最新说明执行。Sprint 状态仍为 2 个 Story `done`、19 个 `review`、4 个 Epic `in-progress`；组长亲自运行系统后的最终验收仍待确认，不宣称生产就绪。
