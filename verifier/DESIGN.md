# Verifier 设计说明

## 1. 输入与边界

本判分器只通过 HTTP 读取候选 Django 应用的两个公开接口，不导入候选的业务函数，
不读取候选的 `seed_demo` 数据，也不依赖候选自带的测试。测试数据由 `support.py` 用显式主键
直接插入既有表名，因而表中的 ID、金额和时间边界对每种实现都相同。

判分器约束的是接口语义和访问模式：

- HTTP 字段、排序、日期边界、错误码与参数校验；
- 实际执行的 SQL 条数与 SQL 中是否出现集合聚合；
- PostgreSQL 规划器给出的 `EXPLAIN (ANALYZE, FORMAT JSON)` 计划；
- `pg_index` 中真实的列序前缀；
- 插入新行后旧游标是否重复/漏行。

不约束索引名字、SQL 是否用 ORM、游标编码格式或函数命名。`solution-ref` 与 `alt-ref`
在模型索引名、汇总写法、列表 SQL 和游标编码上都不同，同一套 28 例均通过。

## 2. 夹具与独立性

### 2.1 小型精确夹具

`support.py` 中的 `WORKSPACES`、`CUSTOMERS`、`INVOICES`、`PAYMENTS`、`REFUNDS` 是固定的
字面量数据：14 张发票，覆盖

- `void` 发票带收款和退款；
- 多收导致负余额；
- 零金额发票；
- `status=paid` 但按历史日期回溯仍有未收余额；
- 当天 `23:59:59.999999 UTC` 的退款；
- 次日 `00:00:00 UTC` 的付款；
- 1、31、61 天与 0 天账龄分档；
- 名称含 `%` 与 `_`；
- `due_on` 相同的并列排序。

期望值以人工计算的字典写在 `test_contract.py` 中；例如 2026-12-31 汇总的
`313500` 未收、`6` 张逾期、四档 `42000/85000/60000/127000` 可以直接按
夹具逐行复核。`oracle_list`/`oracle_summary` 是纯 Python 的另一条枚举路径，
用于逐行对拍与交叉检查，不是被测实现生成的快照。

### 2.2 规模夹具

`seed_scale()` 生成：

- `perf-600`：600 张发票、20 个客户、非空收款/退款；
- `deep-4000`：4,000 张发票，`page_size=50` 时第 12 页的 OFFSET 约为 550。

每个测试类在 `setUpTestData` 中插入一次，由 Django `TestCase` 包裹并回滚。
`verifier/run.py` 通过 `pytest --create-db` 重建测试库，因此上一个分支留下的索引不会影响下一分支。
`ANALYZE` 在插入后执行，让计划断言受数据分布而不是缓存统计的影响。

## 3. 口径与理由

### 3.1 为什么断言 SQL 条数，不赌毫秒

毫秒受机器、磁盘缓存、并发和数据库统计影响，CI 会抖动。N+1 在查询条数上确定性暴露：
600 张发票的基线汇总为 1,622 条，列表首页为 86 条，深页为 206 条；两种正确实现分别是
3/2/2 与 2/2/2。判分只用可重复的计数、计划节点、实际扫描行数和结果。

`summary` 的额外聚合断言要求存在同时包含 `ledger_invoice` 与 `SUM(` 的语句，
阻止“把全部发票一次读进 Python，用 SUM 在 Python 里算”的规避评分得满分。

### 3.2 为什么看扫描行数，不只看 EXPLAIN 节点

给 OFFSET 加索引后计划节点仍是 `Index Scan`，但第 12 页实际读出 601 行再丢弃 550 行；
键集实现读 51 行。`Actual Rows <= 60` 直接覆盖 `Limit` 之下的真实扫描量，
而不是只检查“有没有索引”。

### 3.3 为什么索引只看列序前缀

不同实现的索引名、ASC/DESC 顺序、是否把 id 放最后可以作为独立设计选择。判分器从
`pg_index` 取 `indkey` 解出的列序并比较前缀，既保证访问路径存在，又不把实现绑死到参考分支。
计划和目录检查同时存在：目录检查覆盖“有索引但没用”，计划检查覆盖“有索引但选择器没有
走到索引/排序路径”。

## 4. 测试分组到工单 AC 的映射

| 工单 AC | 证据 |
|---|---|
| 完整题：说明 + 初始 workspace + 参考解 + verifier | `README.md`、`TASK.md`、`main` 基线、`solution-ref`/`alt-ref`、`verifier/`、`evidence/` |
| 独立启动、稳定复现 | `run.sh`/`run.ps1` → `verifier/run.py` 创建库并 `--create-db`；`evidence/verifier-ledger.txt` 六分支输出；全新 clone 复验见 `SELF-CHECK.md` |
| verifier 覆盖功能/回归/正确性/性能 | 28 例：7 接口契约 + 7 分页/搜索 + 9 访问模式/计划 + 5 参数边界 |
| 不完整与规避不通过，不同正确实现均通过 | 基线 19/28；evade-1/2/3 各 26/28；solution-ref/alt-ref 各 28/28 |
| 来源与授权 | `SOURCES.md`、`LICENSE`、`requirements.txt`、`evidence/versions.txt` |

## 5. 独立复核清单

独立复核者应只拿 `TASK.md` 和本仓库自行重跑，不先看作者结论：

1. 用与仓库无关的临时库运行 `verifier/run.py`，确认 28 例在 `solution-ref`/`alt-ref` 上全过；
2. 在 `main` 上确认至少 9 例失败，并逐条核对失败点与 `TASK.md` 的缺陷描述；
3. 自建 5 个夹具没有覆盖的输入，例如 `as_of` 为闰日、`q` 含反斜杠、所有发票为 `void`、跨币种 workspace、`page_size=1` 连翻 4,000 行，检查响应与期望；
4. 核对 `pg_index`/`EXPLAIN` 断言不是自证，`SUM(` 断言不能用 Python 求和绕过；
5. 核对 `SOURCES.md` 与 `requirements.txt`、`evidence/versions.txt` 一致，抽查依赖许可证；
6. 把结论写入独立审查文件并由工作台记录；作者不代填工程师复核签署。

当前仓库只提供可复核的设计与原始输出，不把作者的自查当作独立工程师复核。
