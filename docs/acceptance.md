# 四个 Epic 的开发交付与 C 验收入口

PR #6 已将 21 个 Story 的实现合入 main。预设用户可登录、查设备、选择半天、预约和取消；管理员可维护设备、识别停用影响、打开具体预约进行线下协调。B 提供开发与自测证据，C 使用合成账号独立验收。A 已复核架构，需求负责人已批准该产品版本。本轮追加的负载证据回归交 C 独立复测。

## Story 与需求对照

| Story | 可验收结果 | 对应需求 | 自测文件 |
| --- | --- | --- | --- |
| 1.1–1.2 | 从锁文件启动，隔离开发库及测试库；维护角色原子导入账号，规范化后重复会回滚 | FR-AUTH-01/02 | test_app_foundation、test_history |
| 1.3–1.5 | 登录、退出、两小时固定会话、用户与管理员各自的设备目录和本人账号区域 | FR-AUTH-01/02、FR-DEV-01、NFR-03 | test_workflows、test_views |
| 2.1–2.3 | 管理员新增设备、编辑名称位置、启停；已有预约保留，重新启用可接受合法预约 | FR-DEV-02/03、FR-AUTH-02 | test_workflows、test_transactions |
| 3.1–3.3 | 单链迁移、上海时区 AM/PM 快照、分别查询可用性、合法创建、同槽唯一 | FR-BOOK-01/02/03/06/07 | test_history、test_views、test_workflows、test_load |
| 3.4–3.5 | 本人完整历史及详情，开始前本人可取消；取消后的原记录保留，原时段可再订 | FR-BOOK-04/05/06、FR-AUTH-02 | test_workflows、test_views、test_transactions |
| 3.6–3.8 | 真实行锁竞争、锁后取时、已知回滚、提交确认丢失、独立查询、50 轮逐轮核对 | FR-BOOK-01/02/03/05/06、NFR-01 | test_transactions、test_load |
| 4.1–4.3 | 管理员闭区间和组合筛选、分页、未来受影响清单、授权协调详情；管理员不能代取消 | FR-ADM-01/02/04、FR-DEV-03、FR-AUTH-02 | test_views、test_workflows |
| 4.4–4.5 | 18 个业务入口的身份及所有权对照、全部 POST 的 CSRF、设备列表完整响应和 P95 | NFR-02/03、FR-AUTH-02 | test_workflows、test_views、test_load |

原需求编号、各 Story 的开发范围、验收标准及依赖以 [Epics / Stories](../_bmad-output/planning-artifacts/epics.md) 为准。跨步骤场景见[需求追溯矩阵](../_bmad-output/planning-artifacts/requirements-traceability.md)。

## C 的复测顺序

1. 原始验收可检出 `93b137d`。本次证据留存修复应检出后文列出的 B 测试提交。记录提交号、机器、驱动实现、版本和运行时间。[环境配置和运行命令](development-runtime.md)
2. 用两个普通账号、一个管理员走六条路径。E2E-01 登录、看时段、提交并在本人记录找到预约；E2E-02 取消并重订；E2E-03 重复提交与跨设备预约；E2E-04 停用、检查影响、核实对应联系方式；E2E-05 提交确认丢失后从本人列表或详情核实；E2E-06 为每个适用的权限拒绝配对一次合法访问。确认原始 POST 的状态，再跟随跳转。
3. 执行完整测试，保留终端摘要和证据目录。失败时记录发生在哪个 Story/AC、提交号、步骤、预期、实际、原始状态码以及独立查库结果。隐私用例只记录“本人可见／他人不可见”等判定。
4. 在 PR #6 下集中回复通过及未通过的项、阻塞项和证据。SM-01 对照 NFR-01 全部 50 轮；SM-02 在测试前冻结 E2E-01/02/03/06 的细化场景及分母；SM-03 另行冻结合法预约与正常冲突的自动判定集合及分母。C 分别给出通过数/总数，保留失败、未知和未执行项。

## 可复现的非功能验证

| 项目 | B 使用的条件和判定 | 证据 |
| --- | --- | --- |
| NFR-01 并发唯一性 | 20 个已登录身份携有效 CSRF；每轮预检后由隔离事务临时占位，确认 PostgreSQL 实际观察到 20 个等待写入的连接再回滚占位。50 轮各须 1 次原始 303、19 次目标时段冲突、最终仅 1 条 Confirmed；回收本轮数据，保留 1000 条既有历史。 | nfr-01.json 的 50 组样本，含状态、冲突标记、每次起止时间、实际等待数、终态和清理结果 |
| NFR-02 设备查询 | 100 台设备、1000 条历史、20 个独立账号。预热后每人请求完整 /devices 50 次。每次新建回环 HTTP 连接，计时从发起连接前到读取完整响应，逐行检查编号、名称、位置、状态及本人手机号。1000 条均正确且按升序第 950 个耗时 ≤1000 ms。 | nfr-02.json 保留全部正式样本及 P95 |
| NFR-03 授权与隐私 | 匿名、两个 user、一个 admin；授权验证带有效 CSRF，缺失和无效令牌另测。核对数据库前后状态、所有权和角色边界、完整手机号的展示位置、Cookie、缓存与数据库故障下的输出。 | test_authorization_and_csrf_matrix 及同文件的合法业务路径，配合 test_views 的展示和错误检查 |

单进程 Waitress 24 线程，SQLAlchemy 池 24、溢出 0，PostgreSQL 17.12 最大连接 100。锁观测使用独立连接；测试数据准备、维护和登录预热排除在读延迟之外。设备列表测试使用 Python 标准库 HTTP 客户端和单调高精度时钟。每次完整运行在隔离库执行，不需课程真实账号。

事务证据中的 `clock-*` 记录锁后读取的 PostgreSQL 当前时间、开始边界、原始 HTTP 和独立查询结果。受控边界另测严格小于、等于和大于开始时刻。`commit-rollback-*` 在提交前让数据库返回确定的 SQL 错误；`commit-wire-*` 通过 libpq 发送真实 COMMIT，由另一连接观察提交，可见后关闭尚未读取确认的原连接；`commit-simulated-*` 在正常提交后由测试代码抛异常。后两类分别验证 503 后用 GET 核实。测试控制仅在隔离测试进程中生效。

## 开发准备交付

| 清单 | 实际材料与证据 | 待跟进 |
| --- | --- | --- |
| DP-01/02 | [C 的独立复现](https://github.com/doublej1943/lab-equipment-booking/pull/4#issuecomment-7188231836) 确认 60 个包、PostgreSQL 版本、前端构建及 scrypt 参数。 | 保留复现记录。 |
| DP-03 | `init-users`、合成角色及管理员创建设备见[启动说明](development-runtime.md)及 `test_atomic_preset_import`。 | 若实际部署需要真实账号，再由需求负责人私下提供。 |
| DP-04/05 | 0000 账号和设备 → 0001 预约与部分唯一索引 → 0002 列级授权；`test_history_survives_migrations_and_role_changes` 核对升级、外键和历史。A 已核对迁移与权限。 | 备份恢复操作见运行文档；没有实际生产恢复记录。 |
| DP-06/07 | 可信身份、Cookie/缓存、锁后取时、确定回滚和两种确认丢失情形分别有回归。C 初验明确记录 E2E-05、06 及时间边界。 | 按 C 的实际覆盖核对其余 Story 的 AC。 |
| DP-08 | 严格日期、分页和组合筛选的实现约定及原始依据见[准备清单](../_bmad-output/planning-artifacts/development-readiness.md)。`test_filters_pagination_and_history` 和 `test_core_booking_cycle` 覆盖主要边界。 | C 对照完整输入表补标已验证及待验证条件。 |
| DP-09/10 | C 已冻结 SM-02 的 12 个单元、SM-03 的 6 个请求，并报告 NFR-01 的 50/50 轮和 NFR-02 的 1000/1000 次。B 的新测试提交为 `8acb1d8`。 | C 独立复测新增的历史内容对照和中断留样，见下表与 Sprint 交接。 |
| DP-11 | 本轮任务书指定 A 负责实验 A，B 提供合并版本、运行环境和下列开发决策证据，C 提供测试记录。旧清单保留原分工。 | 组长确认本轮分工并收集 A 的实验方案、原始数据及结论；此处没有独立实验结果。 |

B 的数据均来自课程合成场景。课程实验的正式指标、真实用户结果和真实账号导入分别由对应负责人记录。

## 教师抽查入口

[需求追溯矩阵](../_bmad-output/planning-artifacts/requirements-traceability.md)给出全部 15 FR、3 NFR 对应的 Story/AC 和架构条目。下表把关键断言接到可执行函数。表中的 AC 为本行可抽查的范围；逐项签核进度见 [Sprint 交接](../_bmad-output/implementation-artifacts/sprint-handoff.md)。

| 抽查项 | 架构及验收标准 | 测试文件与函数 | 可查的结果 |
| --- | --- | --- | --- |
| FR-BOOK-02/03 创建、重复提交、跨用户冲突 | ADR-003/004/005、D-015；3.3-AC1/2/3/5/6 | [test_workflows.py](../tests/test_workflows.py) 的 `test_core_booking_cycle`；[test_transactions.py](../tests/test_transactions.py) 的 `test_commit_outcomes` | [C 复核 93b137d](https://github.com/doublej1943/lab-equipment-booking/pull/6#issuecomment-7236986897)：本人重复、他人占用均 409，显示业务编号，终态各 1 条 Confirmed，SM-02 12/12。 |
| FR-BOOK-05 本人取消 | ADR-005/006；3.5-AC1～5，3.6-AC3/4/5/9，3.7-AC1/3 | `test_core_booking_cycle`、`test_pending_cancellation`、`test_lock_then_fresh_clock`、`test_commit_outcomes`；[test_views.py](../tests/test_views.py) 的 `test_slot_cutoffs` | [C 初验](https://github.com/doublej1943/lab-equipment-booking/pull/4#issuecomment-7196368867)记录状态以外七字段不变、重订、跨开始时刻及 503 后 GET 核实。 |
| NFR-01 并发与历史保护 | ADR-002/004、D-015；3.8-AC1～5 | [test_load.py](../tests/test_load.py) 的 `test_load_profiles`；[test_load_evidence.py](../tests/test_load_evidence.py) 的 `test_history_change_with_same_count_is_reported` 和 `test_worker_failure_keeps_completed_samples[POST]` | C 原轮为 50/50；新样本按主键排序，对全部 Booking 列计算 SHA-256。每轮清理后比较摘要及总数，发生异常时保留本轮所有已采集的原始响应。 |
| NFR-02 完整设备列表 | ADR-002/008；4.5-AC1～5 | `test_load_profiles`、`test_worker_failure_keeps_completed_samples[GET]` | C 原轮 P95 为 124.609 ms，1000/1000 正确；新采集器在所有工作线程结束后落盘，中断时保留已完成样本且不计算部分 P95。 |
| NFR-03 / FR-AUTH-02 权限与隐私 | ADR-006/007；4.4-AC1～5 | `test_authorization_and_csrf_matrix`、`test_core_booking_cycle`、`test_admin_maintenance_and_privacy`、`test_session_and_account_boundaries`、`test_catalog_privacy_rendering_and_failures` | C 初验的授权与隐私矩阵通过；E2E-05 单列在 Story 3.7。 |
| FR-AUTH-01 预设账号与登录 | ADR-007；1.2-AC1～4、1.3-AC1/2/5、1.4-AC1/2 | [test_history.py](../tests/test_history.py) 的 `test_atomic_preset_import`、`test_session_and_account_boundaries` | C 初验 E2E-01/06；账号导入用例见原产品 CI。 |
| FR-DEV-01/02/03 目录与维护 | D-025、ADR-004；1.5-AC1～4、2.1/2.2-AC1～4、2.3-AC1～4 | `test_catalog_privacy_rendering_and_failures`、`test_admin_maintenance_and_privacy`、`test_disable_wins_or_rolls_back` | C 初验 E2E-04/06；涉及资料校验和启停竞争的断言见原产品 CI。 |
| FR-BOOK-01/07 日期与两个时段 | ADR-004、D-013/014；3.1-AC4、3.2-AC1～3、3.6-AC4/9 | `test_slot_cutoffs`、`test_lock_then_fresh_clock`、`test_core_booking_cycle` | C 初验 E2E-01、锁后取时与提交跨界。 |
| FR-BOOK-04/06 本人历史与状态 | D-014、ADR-001/005；3.4-AC1～5、3.5-AC4、3.6-AC6 | `test_filters_pagination_and_history`、`test_history_survives_migrations_and_role_changes`、`test_core_booking_cycle` | C 初验 E2E-02/04；迁移和状态约束见原产品 CI。 |
| FR-ADM-01/02/04 管理查询、协调及禁止代取消 | D-023、ADR-006/007；4.1-AC1～4、4.2-AC1～3、4.3-AC1～4、4.4-AC1～3 | `test_filters_pagination_and_history`、`test_admin_maintenance_and_privacy`、`test_authorization_and_csrf_matrix`、`test_core_booking_cycle` | C 初验 E2E-04/06，A 最终核对受限协调的读取范围。 |

原产品的测试运行及合并批准：[32 项 Windows CI](https://github.com/doublej1943/lab-equipment-booking/actions/runs/45851793399) · [C 的初验](https://github.com/doublej1943/lab-equipment-booking/pull/4#issuecomment-7196368867) · [A 的结论](https://github.com/doublej1943/lab-equipment-booking/pull/6#issuecomment-7237088927) · [需求负责人同意合并](https://github.com/doublej1943/lab-equipment-booking/pull/6#issuecomment-7315561336)。

本轮 B 补充回归含 35 项，原始样本及故障对照可从[证据包](../_bmad-output/implementation-artifacts/b-selftest-8acb1d8.zip)读取。复测步骤、环境差异及待 C 确认项见 [Sprint 交接](../_bmad-output/implementation-artifacts/sprint-handoff.md)。
