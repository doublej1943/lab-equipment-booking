# LabBooking 正式测试追溯

本表对应产品提交 `5233cb9` 和 2026-12-03 独立验收。用例库和关键端到端运行全通过。`已执行` 表示表中列出的主要可观测断言已执行，服务边界等静态约束按备注核对。`部分覆盖` 表示相关用例已通过，备注中的子条件仍缺独立运行证据。Story 整体签核由 C 审核，带缺口的 Story 不自动置 done。

[设计追溯及 R/ADR 依据](../_bmad-output/planning-artifacts/requirements-traceability.md) · [Story/AC 定义](../_bmad-output/planning-artifacts/epics.md) · [实际测试报告](test-report.md)

## 函数与执行证据

| 简称 | 测试入口及函数 | 结果及证据 |
| --- | --- | --- |
| R | [verify_runtime.py](../tools/verify_runtime.py) 的 `check_conda_lock`、`password_probe`、`runtime_probe` | 退出 0，[环境记录](evidence/5233cb9/run-summary.md) |
| F | [test_app_foundation.py](../tests/test_app_foundation.py) 的配置、Session/双库、Alembic 双库、Waitress 四个 `test_*` | 4/4，[JUnit](evidence/5233cb9/pytest.xml) |
| H | [test_history.py](../tests/test_history.py) 的 `test_history_survives_migrations_and_role_changes`、`test_atomic_preset_import` | 2/2，[JUnit](evidence/5233cb9/pytest.xml) |
| W | [test_workflows.py](../tests/test_workflows.py) 的 `test_core_booking_cycle`、`test_admin_maintenance_and_privacy`、`test_session_and_account_boundaries` | 3/3，[JUnit](evidence/5233cb9/pytest.xml) |
| A | [test_workflows.py](../tests/test_workflows.py) 的 `test_authorization_and_csrf_matrix` | 1/1，[逐请求矩阵](evidence/5233cb9/nfr-03-matrix.jsonl) |
| V | [test_views.py](../tests/test_views.py) 的 `test_slot_cutoffs`、`test_filters_pagination_and_history`、`test_catalog_privacy_rendering_and_failures` | 3/3，[JUnit](evidence/5233cb9/pytest.xml) |
| T | [test_transactions.py](../tests/test_transactions.py) 的 `test_lock_then_fresh_clock`、`test_disable_wins_or_rolls_back`、`test_pending_cancellation`、`test_shared_device_lock_and_pending_disable`、`test_commit_outcomes` | 18/18 参数组，[事务记录索引](evidence/5233cb9/run-summary.md#事务和端到端) |
| L | [test_load.py](../tests/test_load.py) 的 `test_load_profiles`、`test_sample_journal_preserves_completed_requests_on_interrupt` | 2/2，[NFR-01 轮次](evidence/5233cb9/nfr-01.json)、[NFR-02 样本](evidence/5233cb9/nfr-02.json) |
| I | [C 独立 HTTP 脚本](evidence/5233cb9/c_acceptance.py) 的 `test_c_acceptance` | 1/1，[逐项证据](evidence/5233cb9/c-independent-http.json) |

## 15 FR 与三项 NFR

| 需求 | 对应 Story | ADR 或其他已批准设计 | 执行证据 |
| --- | --- | --- | --- |
| FR-AUTH-01 | 1.2/1.3/1.4 | ADR-007 | H/R/W/A |
| FR-AUTH-02 | 1.3/3.4/3.5/4.4 | ADR-006/007 | A/W/I |
| FR-DEV-01 | 1.5 | D-025/028 | A/V/L |
| FR-DEV-02 | 2.1/2.2 | D-025/029 | W/A/H |
| FR-DEV-03 | 2.3/3.3/3.6 | ADR-004 | T/W/I |
| FR-BOOK-01 | 3.1/3.2/3.3/3.6 | ADR-004 | V/T/R |
| FR-BOOK-02 | 3.3/3.6/3.7 | ADR-003/004 | W/T/I |
| FR-BOOK-03 | 3.1/3.3/3.6/3.8 | ADR-004/005 | L/T/W/I |
| FR-BOOK-04 | 3.4 | D-014/023/025/026 | V/W/I |
| FR-BOOK-05 | 3.5/3.6/3.7 | ADR-005 | T/W/I/A |
| FR-BOOK-06 | 3.1/3.4/3.5/3.6 | D-007/014/026 | H/T/V/I |
| FR-BOOK-07 | 3.2/3.3 | D-013/015/022/028 | W/V/I |
| FR-ADM-01 | 4.1/4.3 | D-023/028 | W/V/A |
| FR-ADM-02 | 4.2/4.3 | D-005/023 | V/I/A |
| FR-ADM-04 | 3.5/4.3/4.4 | ADR-005/006 | A/I |
| NFR-01 | 3.8 | ADR-004/005 | L/T/I |
| NFR-02 | 4.5 | D-030, R-61/69 | L |
| NFR-03 | 4.4 | ADR-006/007 | A/W/V/I |

## 逐条 AC 审核（98 条）

| AC | 运行函数组 | 覆盖 | 判定和缺口 |
| --- | --- | --- | --- |
| 1.1-AC1 | R,F | 已执行 | 锁定 60 构建、Waitress 和独立环境实测 |
| 1.1-AC2 | F,H | 已执行 | 双库隔离、错误配置和迁移 |
| 1.1-AC3 | R,F | 已执行 | READ COMMITTED、单池复用、请求 Session 清理 |
| 1.1-AC4 | F | 部分覆盖 | 安全配置失败、工厂装配及启动，依赖方向以源代码核对 |
| 1.2-AC1 | H | 部分覆盖 | 合成导入、账号规范化、约束和角色，逐列规格见迁移 |
| 1.2-AC2 | H | 已执行 | 批量失败回滚、重复和非法合成资料 |
| 1.2-AC3 | R,H,W | 已执行 | 正误密码、随机盐、统一 scrypt，认证写入边界源代码核对 |
| 1.2-AC4 | R,H,V | 部分覆盖 | 合成资料、安全输出和日志代表性检查 |
| 1.3-AC1 | W,A,I | 已执行 | 两种角色登录、身份与 303 |
| 1.3-AC2 | W,A | 部分覆盖 | 无效凭据 401；Auth 数据库异常分支缺少专项注入 |
| 1.3-AC3 | W,A | 部分覆盖 | 伪造角色/用户标识拒绝；Service 边界源代码核对 |
| 1.3-AC4 | A | 已执行 | 登录登出和全部业务 POST CSRF，身份独立判定 |
| 1.3-AC5 | A,I | 已执行 | 登出 303、随后受保护访问拒绝且业务数据不变 |
| 1.4-AC1 | W | 部分覆盖 | 固定时刻前及等于截止；多种重签路径未逐一模拟 |
| 1.4-AC2 | W | 部分覆盖 | 会话无手机号/角色、篡改拒绝；Remember-me 边界源码核对 |
| 1.4-AC3 | V | 已执行 | 本地/HTTPS Secure 差异、HttpOnly、SameSite |
| 1.4-AC4 | V,A | 部分覆盖 | 缓存和数据库故障的脱敏代表例；未穷举日志路径 |
| 1.5-AC1 | F,W,A,L | 已执行 | 空/两状态列表、双角色、匿名和角色配对 |
| 1.5-AC2 | A,I,L | 已执行 | 本人账号区，其他账号不显示；所有权分工源码核对 |
| 1.5-AC3 | H,W | 部分覆盖 | 迁移字段、唯一性和大小写；数据库类型规格按迁移核对 |
| 1.5-AC4 | V | 已执行 | 渲染时无 SQL、技术故障不伪装空 |
| 2.1-AC1 | W,A | 部分覆盖 | 合法新增和前导空白/重复拒绝；字段极值未逐一独立检查 |
| 2.1-AC2 | W | 部分覆盖 | 首尾空白和大小写；长度及全部空值组合未逐一执行 |
| 2.1-AC3 | W,H | 部分覆盖 | 重复及大小写区分；未触发两个新增请求竞争同编号 |
| 2.1-AC4 | A | 已执行 | 未认证 GET/POST、普通用户拒绝及合法 admin 配对 |
| 2.2-AC1 | W,A | 部分覆盖 | 合法编辑、原编号和状态，长度极值未单列 |
| 2.2-AC2 | W | 已执行 | 夹带 code/status 的拒绝 |
| 2.2-AC3 | A,W | 部分覆盖 | 未授权/合法对照；不存在设备的 GET/POST 未单列 |
| 2.2-AC4 | W,I,H | 已执行 | 存量预约历史与数据所有权，写入范围源码核对 |
| 2.3-AC1 | W,A,I,T | 已执行 | 两个方向的状态修改、可见性与新约资格 |
| 2.3-AC2 | W | 部分覆盖 | 重复停用不转换；不存在/再次变化未单列 |
| 2.3-AC3 | A | 已执行 | 匿名、角色、无效 CSRF 及合法启停配对 |
| 2.3-AC4 | T,W | 部分覆盖 | 创建与停用竞争/回滚；启停自身未知提交未直接注入 |
| 3.1-AC1 | H,F | 已执行 | 空库到头及前置真实数据升级、字段及角色 |
| 3.1-AC2 | H | 部分覆盖 | 真实外键和父删除；ORM 各种加载状态/集合移除未穷举 |
| 3.1-AC3 | H,W,L | 已执行 | 部分唯一约束、取消占位释放、不同设备和时段 |
| 3.1-AC4 | R,V,H | 部分覆盖 | 业务时区和时段精度；跨主机时区未双机执行 |
| 3.1-AC5 | H,W,T | 已执行 | 状态写入白名单、状态转换及历史 |
| 3.2-AC1 | I,W,A | 已执行 | AM 已占用、PM 可用与隐私，取消后可再次预约 |
| 3.2-AC2 | V,I | 部分覆盖 | 开始等号、时段独立；过去日期一般可见性未逐一判定 |
| 3.2-AC3 | W,I | 部分覆盖 | 非法日期/停用，独立 404 变体未遍历 |
| 3.2-AC4 | A,V | 部分覆盖 | 匿名拒绝；查询故障覆盖目录，未单独注入 availability |
| 3.3-AC1 | W,T,I | 已执行 | 真实锁后取时、合法创建 303 及独立终态 |
| 3.3-AC2 | W,I,T | 已执行 | 可信 actor、陈旧状态、同槽拒绝 |
| 3.3-AC3 | W,I,L | 部分覆盖 | 修复后业务编号、日期、时段及两项拒绝；非目标 SQL 错误未穷举 |
| 3.3-AC4 | V,T,W | 部分覆盖 | 受控起点及偏移、真实跨界和停用；早段样例未逐个复跑 |
| 3.3-AC5 | W,I,A,T | 已执行 | 跨设备/时段、管理员和匿名及 CSRF 对照 |
| 3.3-AC6 | T | 部分覆盖 | 确定回滚、真实确认丢失应用及数据库；不重发按错误模板核对 |
| 3.4-AC1 | V,W,I | 已执行 | 完整历史、取消/已结束及他人过滤 |
| 3.4-AC2 | W,V | 部分覆盖 | 越界页 200、page_size 边界与坏参数；100 边界和所有缺省组合未单列 |
| 3.4-AC3 | A,W | 部分覆盖 | 他人 404、匿名/管理员拒绝；伪造参数细分部分留待核验 |
| 3.4-AC4 | W,I | 已执行 | 当前设备资料与停用提示；完整快照副作用结合 T/H |
| 3.4-AC5 | V | 部分覆盖 | 已结束展示与开始边界；未逐秒测试两个 end_at 翻转 |
| 3.5-AC1 | T,W,I | 已执行 | 锁后取时、403/404 对照、状态及原 POST |
| 3.5-AC2 | V,T | 已执行 | 开始前/等于/之后，真实跨界等待 |
| 3.5-AC3 | A,W | 部分覆盖 | 重复取消、跨用户、管理员和匿名；不存在 id 单列待补 |
| 3.5-AC4 | T,W,I,H | 已执行 | 七字段逐项不变、回滚占位及合法重订 |
| 3.5-AC5 | T | 部分覆盖 | 确定回滚/真实未知分类；无自动重试由请求及源码核对 |
| 3.6-AC1 | T | 已执行 | create-disable、disable-create 顺序、回滚和真实等待 |
| 3.6-AC2 | T,L | 已执行 | 共享锁与独立时段并行、同槽最终唯一 |
| 3.6-AC3 | T | 部分覆盖 | 两次取消及回滚；预载旧 ORM 单独场景未实测 |
| 3.6-AC4 | T,V | 已执行 | 真实跨界后拒绝，AM/PM 受控边界 |
| 3.6-AC5 | T,W | 已执行 | 取消未提交时竞争创建、提交/回滚结果与终态 |
| 3.6-AC6 | H,W,I | 已执行 | 历史、停用及编辑后快照，无状态自动变化 |
| 3.6-AC7 | T,L | 已执行 | 锁证据、原 POST、终态、临时库关闭与清理 |
| 3.6-AC8 | W,I | 已执行 | 启用恢复、新预约 303 |
| 3.6-AC9 | T | 已执行 | 锁后检查先满足、跨界提交成功的创建和取消 |
| 3.7-AC1 | T | 已执行 | 确定提交失败的创建与取消原 POST/终态 |
| 3.7-AC2 | T | 已执行 | 真实 COMMIT 回执未消费、创建 503、本人列表 GET 及独立终态 |
| 3.7-AC3 | T | 已执行 | 真实 COMMIT 回执未消费、取消 503、本人详情 GET、七字段和占位 |
| 3.7-AC4 | T,V,W | 部分覆盖 | 503/500/正常 409 代表例；各类超时/死锁/FK/CHECK 逐项注入未完成 |
| 3.7-AC5 | T | 已执行 | 真实 wire、known rollback 与事后模拟证据分列 |
| 3.8-AC1 | L | 已执行 | 50 轮预检与 PG 20 个真实等待、逐请求起止 |
| 3.8-AC2 | L | 已执行 | 每轮/请求 1/19/1，无部分行 |
| 3.8-AC3 | L | 已执行 | 保留异常样本、不接受其他结果；测试验证留样中断分支 |
| 3.8-AC4 | L,T,I | 已执行 | 轮间终止清理、逐行历史快照、其他时段正向 |
| 3.8-AC5 | L | 已执行 | 提交/资源/配置、2026-12-03 完整可核对样本 |
| 4.1-AC1 | V,W,A | 已执行 | 两状态/历史、列表投影和访问配对 |
| 4.1-AC2 | V,W | 部分覆盖 | 组合条件、闭区间与逆序；单端及异常组合未穷举 |
| 4.1-AC3 | V,W | 部分覆盖 | 并列日期排序和越界；所有页大小临界未逐一覆盖 |
| 4.1-AC4 | A,V | 部分覆盖 | 角色与匿名矩阵；管理员查询故障未单独注入 |
| 4.2-AC1 | V,I | 部分覆盖 | 停用、未来 Confirmed、取消和过去排除；开始等号未精确模拟 |
| 4.2-AC2 | V,I | 已执行 | 排序/分页、无手机号及只读 |
| 4.2-AC3 | V,W,A,I | 部分覆盖 | 可用设备空、拒绝和历史不变；不存在设备未单列 |
| 4.3-AC1 | A,W,I | 部分覆盖 | 合法协调详情显示关联账号/号码；最小 SQL 投影源码核对 |
| 4.3-AC2 | W,A,I | 部分覆盖 | 修改目标参数无效、user 与匿名拒绝；不存在预约未单列 |
| 4.3-AC3 | A,V,I,W | 已执行 | 本人/受限详情投影和列表脱敏、Cookie 与缓存 |
| 4.3-AC4 | A,I | 已执行 | 只读快照不变、admin 不能创建/代取消 |
| 4.4-AC1 | A,W | 已执行 | 18 入口逐项及 4 种身份，有效令牌与合法配对 |
| 4.4-AC2 | A | 已执行 | 拒绝码、安全投影与三表快照逐请求比对 |
| 4.4-AC3 | A | 已执行 | 8 个 POST 的两类 CSRF 及合法身份配对 |
| 4.4-AC4 | W,V,A | 部分覆盖 | 固定期限、篡改、缓存、日志和模板边界代表例 |
| 4.4-AC5 | A,I,V,W | 已执行 | 70 个入口判定、SM-02/03 和配套回归 |
| 4.5-AC1 | L | 已执行 | 冻结场景、机器、样本及连接口径 |
| 4.5-AC2 | L | 已执行 | 回环完整 HTTP 响应、逐请求起止 |
| 4.5-AC3 | L | 已执行 | 1000 条逐响应状态/内容和本人账号校验 |
| 4.5-AC4 | L | 已执行 | 独立复算排序第 950 项，P95 56.394 ms |
| 4.5-AC5 | L | 已执行 | 完整原始证据、错误判定与环境留存 |


## 2026-12-05 B 回传初步核对（已由下方收尾结论更新）

已收到 [B 过程记录和状态核对](evidence/b-sprint-806d393/sprint-records-for-c.md)。59 条 AC 标为已执行，39 条为部分覆盖；B 将全部 21 Story 保留 review，其中 1.1、4.4 已撤回 done。C-001 继续关闭。3.8、4.5 各 5/5 的基线技术测试通过，不自动扩大为所有依赖、共用约定及最终代码审核均已签核。B 的 8acb1d8（35/35）和其三项故障探针尚未由 C 独立复测，不能替代或合并计入本报告 5233cb9（33/33）的结果。测试证据未改变，本次仅补材料审核，不声称新执行。


## 2026-12-05 最终收尾

新增三个故障探针已在锁定 C 驱动独立通过（3/3），另补高风险用例13/13。没有重跑整套测试。[精确提交、机制与证据](evidence/closeout-20261205/README.md)。基线59/39分母保留，39条的补测/静态/已知限制分别为12/12/15，见[风险处置](closeout-ac-risk.md)。[Story 3.8、4.5 验收通过，建议 B 更新 done](c-story-signoff.md)；其他19 Story及最终项目签核不自动关闭。当前意见取代上方初步等待故障探针的状态。
