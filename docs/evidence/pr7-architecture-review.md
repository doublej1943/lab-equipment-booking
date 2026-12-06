# PR #7 架构复核与 R-61 修复记录

## A 对 381f2ef 的审核原文

[PR #7 原评论](https://github.com/doublej1943/lab-equipment-booking/pull/7#issuecomment-7438715564)

> A 已对 `381f2ef0ac726074dd05329e1a1f710438430ba5` 完成本次只读架构复核，并读取 C 最新独立复测记录及 `00efc6f` 中的执行元数据、日志和 JUnit。36/36 全量回归、13/13 风险用例、HTTP 1/1 均有可定位证据，元数据明确绑定上述集成提交；证据提交不代表新的产品被测版本。
>
> 相对 `main@5233cb9`，应用源码和数据库迁移无差异；当前 PR 仍为 open/Draft，head 仍为 `381f2ef`，未见 PR 内后续修订。但 R-61 偏差仍未关闭：Devices Route 直接调用 Auth Service 的 `account_info`，与统一 HTTP 认证入口准备本人展示数据的批准边界不一致。C 的功能复测通过不能替代此项架构处理。
>
> 运行角色对 users 整表 SELECT 的权限仍保留，不能将应用投影描述为数据库列级隔离。39 条原部分覆盖 AC 仍按 12 条针对性补测、12 条静态证据、15 条已知限制处理，不等于 98 条 AC 全覆盖。
>
> 最终判断：本次未发现新增产品源码或迁移变更，C 的集成回归证据支持其通过结论；但不能给出无保留的架构一致性签核。请先修正 R-61 或明确记录并接受该架构例外，再由组长结合现存权限限制和 AC 风险决定最终交付及合并。本次 A 未重新运行测试或逐条重算全部原始样本，也未执行 PR 批准或合并。

## 后续修复与验收

B 在 [79ea72d](https://github.com/doublej1943/lab-equipment-booking/commit/79ea72d22dc290842c8376cf7de5c51666f1b4c0) 修正 R-61。应用修改限于统一 HTTP 认证入口和设备目录路由，配套回归见 tests/test_views.py。数据库运行角色对 users 整表的 SELECT 权限仍在。

C 在锁定环境复测 [381f2ef](integration-381f2ef-c/C-review.md) 和 [79ea72d](r61-79ea72d-c/C-review.md)，第二轮含独立 R-61 隐私专项。两轮原始结果分别保存在各自目录。

截至 B 整理本记录时，PR 内可核实的 A 意见为上列对 381f2ef 的审核。组长已[请 A 复核修复提交](https://github.com/doublej1943/lab-equipment-booking/pull/7#issuecomment-7439020414)。请以 PR 中 A 本人后续回复认定最终架构结论。
