# 5233cb9 C 验收证据

## 环境和命令

- 产品提交 `5233cb98fef2f92f42ef223ca8e301151e55ea70`。运行时测试脚本差异的 `git diff --binary | git hash-object --stdin` 为 `fbfaac214a4f44008afe3f6a1bc2908d0ab5b0bf`。差异仅涉及 C 留证测试，产品源码、迁移和锁文件来自 main。
- 运行窗口为 2026-12-03 01:52:25–01:55:10（UTC+08:00）。Windows 11 家庭中文版 22H2 x64（22621），Intel i7-12650H（10 核/16 逻辑），内存约 15.8 GiB。样本使用回环和固定测试进程，与外部部署的实测环境分别对待。
- Conda 26.5.3 以 `conda create --offline --yes --no-default-packages --prefix <新前缀> --file conda-win-64.lock` 从此前校验的缓存创建全新前缀。Python 3.13.18，依赖 60 构建及哈希全部匹配。使用经确认的 EDB PostgreSQL 17.12-2 发行包，PostgreSQL 实际返回 17.12、Asia/Shanghai、C 排序规则。
- 锁定 Node 24.22.3、npm 11.19.1、Tailwind 4.3.5、Lucide Static 1.80.0。执行 `npm.cmd ci --offline --no-audit --no-fund` 和 `tailwindcss.cmd -i assets/app.css -o <临时文件> --minify` 均退出 0，生成 CSS 6500 字节，Lucide SVG 可读取。npm 有 `@parcel/watcher` 可选安装脚本提示，构建通过。
- 设置临时证据目录、合成环境与已校验的 `LABBOOKING_PG_BIN`。依次在锁定环境执行 `python -m pip check`、`python -m tools.verify_runtime`、`python -m pytest -q tests --tb=short --junitxml=<证据目录>/pytest.xml`，以及 `python -m pytest -q <独立脚本位置> --tb=short --junitxml=<证据目录>/c-independent.xml`。全部退出 0。独立脚本归档为 [c_acceptance.py](c_acceptance.py)。复测时复制到隔离运行目录并命名为 `test_c_acceptance.py`，用产品根目录为工作目录。
- 实际 Waitress 两个回环请求为 HTTP 200、READ COMMITTED 并复用一个连接。scrypt 方法 `scrypt:32768:8:3`，24 字符随机盐，正确/错误密码及新盐断言通过。模块测试使用不同开发和测试库以及普通应用、维护角色，测试完临时集群已停止并清理。

## 数据与样本

- [NFR-01 逐轮](nfr-01.json) 与 [JSONL 日记](nfr-01-requests.jsonl) 可对上 50 个预检、50 个写等待观测、1000 个 HTTP、50 个清理终态。[历史前](nfr-01-history-before.json) 与 [历史后](nfr-01-history-after.json) 为同样的 1000 条八字段原始记录。使用同一执行器在全部请求结束后进行逐轮清理。
- [NFR-02 汇总与样本](nfr-02.json) 和 [JSONL 日记](nfr-02-requests.jsonl) 均含完整 1000 次正式请求。按全量排序取第 950 项为 56.3943 ms，最大值为 170.6465 ms。连接方式、预热与并行预算见[冻结计划](../../test-plan.md)。
- [NFR-03 逐入口授权矩阵](nfr-03-matrix.jsonl) 共 70 条记录，覆盖 18 种 method/path，31 次 GET、39 次 POST。有效令牌 23 次、缺失 8 次、无效 8 次。逐请求保存状态码、三表快照是否相同及隐私判定，无用户值或令牌。
- [仓库 JUnit](pytest.xml) 为 33/33，[独立 HTTP JUnit](c-independent.xml) 为 1/1。JUnit 移除了主机名字段，内部运行计时和结果保留。其他数据均使用合成账号。

## 事务和端到端

- [创建等候跨界拒绝](clock-create-True.json)、[取消等候跨界拒绝](clock-cancel-True.json)、[创建已满足时间后提交通关](clock-create-False.json)、[取消已满足时间后提交通关](clock-cancel-False.json)。
- [真实确认丢失创建](commit-wire-create.json)、[真实确认丢失取消](commit-wire-cancel.json)、[已知回滚创建](commit-rollback-create.json)、[已知回滚取消](commit-rollback-cancel.json)、[事后模拟创建](commit-simulated-create.json)、[事后模拟取消](commit-simulated-cancel.json)。
- [C 独立 HTTP](c-independent-http.json) 为固定分母和关键边界的原始脱敏判定。创建、取消、同槽冲突、停用及访问配对通过。故障和并发测试的其他逐事务证据见本目录中相应 JSON 文件。
