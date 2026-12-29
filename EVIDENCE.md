# EVIDENCE — 逐项实测账本（第 2 轮）

记录时间：2026-12-29（Asia/Shanghai）。
环境、Python/依赖版本、PostgreSQL 服务端版本与许可证读取原文见
[evidence/versions.txt](evidence/versions.txt)。核心版本：
Windows 10.0.26300、Python 3.10.11、Django 5.1.15、psycopg 3.3.11、
pytest 9.2.0、pytest-django 4.11.1、PostgreSQL 17.6。

## 0. 提交与证据生成映射

| 项目 | commit / 说明 |
|---|---|
| 共享 verifier、测试夹具、自启动 PostgreSQL、无默认口令 | `5f061749136e136885ebd739efea5194048edc6f` |
| `main` 上 `measure.py` 接入自启动 runtime | `29042df32078a9250b6b9b954713ca7653ed8829` |
| `run.sh` 的 Windows venv 兼容修复 | `333d9323c66763421930ffa15daea17105b88a21` |
| 七分支矩阵、SQL 量测、静态检查的 main 生成树 | `e21bd66a94250de1f69fe80a24ab1dcd84f14e68` |
| `solution-ref`（含 0002 迁移 LF 规范化） | `4af9b2477f14b39cc89893a5a36329cf06723102` |
| `alt-ref`（含 0002 迁移 LF 规范化） | `07291492f657a60f4f929750d41189092c198545` |
| `evade-1` | `23d92249874521b39e09fd5769ca625ce4f996e1` |
| `evade-2` | `63505b1a58a6fd1677253bba21791e9bf8f0e873` |
| `evade-3` | `b7e952e305f2e82bf18bd0f5d875f04599058b1f` |
| `evade-4`（MIN 代替 SUM） | `cd62bd96091cf1a5aeebe0100c584b5c05c59877` |
| 最终公开 HEAD | 远程 `review-p18956` 与 `delivery.json` 的 `commit_sha`；最后一轮文档/清单提交不改代码树 |

`main` 只本地存在，远程没有 `refs/heads/main`。公开默认分支是 `review-p18956`，买家不应 checkout `main`。

## 1. 七分支最终判分

命令统一为：`python verifier/run.py`。它先用 `verifier/pgruntime.py` 在本机 PostgreSQL 17 的
`initdb`/`pg_ctl` 上启动一个临时隔离集群（随机口令，命令结束停止），再执行
`pytest -p no:cacheprovider --create-db -vv --tb=short`。`--create-db` 每次删除重建测试库。

| 分支 | 完整 commit | 结果 | 原始输出 |
|---|---|---|---|
| `main` | `e21bd66a94250de1f69fe80a24ab1dcd84f14e68` | 9 失败 / 26 通过，exit 1（共 35） | [verifier-main.txt](evidence/verifier-main.txt) |
| `solution-ref` | `4af9b2477f14b39cc89893a5a36329cf06723102` | 35 通过，exit 0 | [verifier-solution-ref.txt](evidence/verifier-solution-ref.txt) |
| `alt-ref` | `07291492f657a60f4f929750d41189092c198545` | 35 通过，exit 0 | [verifier-alt-ref.txt](evidence/verifier-alt-ref.txt) |
| `evade-1` | `23d92249874521b39e09fd5769ca625ce4f996e1` | 2 失败 / 33 通过，exit 1 | [verifier-evade-1.txt](evidence/verifier-evade-1.txt) |
| `evade-2` | `63505b1a58a6fd1677253bba21791e9bf8f0e873` | 2 失败 / 33 通过，exit 1 | [verifier-evade-2.txt](evidence/verifier-evade-2.txt) |
| `evade-3` | `b7e952e305f2e82bf18bd0f5d875f04599058b1f` | 3 失败 / 32 通过，exit 1 | [verifier-evade-3.txt](evidence/verifier-evade-3.txt) |
| `evade-4` | `cd62bd96091cf1a5aeebe0100c584b5c05c59877` | 3 失败 / 32 通过，exit 1 | [verifier-evade-4.txt](evidence/verifier-evade-4.txt) |

机器可读汇总：[evidence/verifier-ledger.txt](evidence/verifier-ledger.txt)。

### 1.1 基线失败点（9）

- `test_summary_query_budget_with_six_hundred_invoices`：`1622 not less than or equal to 6`
- `test_summary_uses_set_based_invoice_aggregation`：无同时引用 `ledger_invoice` 与 `SUM(` 的语句
- `test_list_query_budget_with_six_hundred_invoice_workspace`：`86 not less than or equal to 5`
- `test_deep_page_query_count_does_not_grow_with_offset`：`206 not less than or equal to 5`
- `test_deep_page_plan_scans_at_most_sixty_invoice_rows`：`Seq Scan`
- `test_invoice_index_prefixes_exist`：缺两个复合索引
- `test_payment_and_refund_index_prefixes_exist`：缺收款与退款索引
- `test_status_filtered_plan_uses_invoice_index_without_sequential_scan`：计划含 `Sort`
- `test_cursor_page_is_stable_when_a_newer_invoice_is_inserted`：`[5, 10, 4]` != `[10, 4, 12]`

其余 26 例是初始工程本来正确的接口契约、多笔求和边界、非法参数、空态与分页遍历。

### 1.2 两个正确实现

- `solution-ref`：ORM 子查询算双边余额，PostgreSQL 汇总使用 CTE/双侧聚合；`invoices` 使用
  `select_related` + 相关子查询 + 键集条件；索引名 `inv_ws_due_id_idx` 等。
- `alt-ref`：汇总为单条 CTE + `jsonb_agg` 的 top 5；列表为原生 SQL + `LATERAL`；索引使用
  DESC 列序和 `alt_*` 命名；游标是另一套 JSON 结构。

两者 35/35，说明断言不绑定一种 SQL 写法、索引名、函数名或游标编码。

### 1.3 规避与不完整样本的定向失败

- `evade-1`：`summary query budget`（1622 条）与 `set-based aggregation` 2 红，其余 33 绿。
- `evade-2`：插入稳定性（OFFSET 导致重复行）与深页计划（`Actual Rows = 601`）2 红，其余 33 绿。
- `evade-3`：`q=%`、`q=_` 与反斜杠/混合字面搜索 3 红，其余 32 绿；性能与深页均通过。
- `evade-4`：`test_multiple_payments_and_refunds_are_summed_exactly`、
  `test_utc_cutoff_includes_last_microsecond_and_excludes_next_midnight`、
  `test_scale_summary_and_list_use_exact_multi_row_sums` 3 红，其余 32 绿。
  这是第 1 轮审查构造的“MIN 代替 SUM”不完整实现；现在 verifier 直接拒绝。

## 2. 第 1 轮缺陷处置

| 缺陷 | 处置与实测 |
|---|---|
| D1 高：多笔收款/退款覆盖缺口 | 小夹具新增 `multi-demo` 2 张发票、4 笔收款、4 笔退款（含 `23:59:59.999999` 与次日 `00:00:00`）；`perf-600` 每张有效发票改为 2 笔收款 + 2 笔退款；新增 3 个精确字面断言；`evade-4` 35 例中 3 失败、32 通过 |
| D2 中：接口语义缺口 | 游标绑定断言扩展为 `status`/`overdue`/`q`/`as_of`；新增多种损坏/错版本/错类型游标、`status=void&overdue=true` 空集、缺省 `as_of=当前 UTC 日期`、反斜杠与 `%`/`_` 混合字面搜索。`solution-ref`/`alt-ref` 均 35/35 |
| D3 中：PostgreSQL 不能自启动 | `verifier/pgruntime.py` 用 `initdb`/`pg_ctl` 在临时目录启动隔离 PostgreSQL 17，随机口令、运行结束停止；`verifier/run.py` 默认走此路径。`PGPORT=5998` 且无预启动服务时，`solution-ref` 35 passed in 2.85s，原始输出见 [pg-selfstart-5998.txt](evidence/pg-selfstart-5998.txt) |
| D4 中：独立复核记录 | 执行方不能自签。本轮 D1/D2/D3/D5/D6 修复并完成自查，等待独立审查代理下一轮复跑与通过结论；通过结论和可访问报告由工作台独立审查流程纳入 `delivery.json`，当前不声称 AC3 已满足 |
| D5 低：明文数据库口令 | settings/run/measure/SOURCES 的默认口令已移除；自启动集群口令每次随机生成；新增 `scripts/content_gate.py` 扫描 `PGPASSWORD` 字面量与旧口令模式，命中 0 |
| D6 低：SHA/分支表述 | README 增加提交与证据映射表；本文件 §0 记录证据生成 commit；README 明确远程无 `main`，公开默认分支为 `review-p18956` |

## 3. SQL 与时间实测

`verifier/measure.py` 在临时集群中创建独立库，迁移、插入规模夹具并调用真实 Django test client。
毫秒是参考值，不作为判分条件；每个分支的 JSON 内写有 `branch` 与 `commit`。

| 分支 | 汇总 SQL（600 张） | 列表首页 SQL | 深页第 12 页 SQL | 汇总参考 ms | 深页 12 页总 ms |
|---|---:|---:|---:|---:|---:|
| `main` | 1622 | 86 | 206 | 778.504 | 1087.499 |
| `solution-ref` | 3 | 2 | 2 | 30.103 | 62.045 |
| `alt-ref` | 2 | 2 | 2 | 32.261 | 23.319 |
| `evade-1` | 1622 | 2 | 2 | 833.165 | 63.757 |
| `evade-2` | 3 | 2 | 2 | 30.453 | 71.380 |
| `evade-3` | 2 | 2 | 2 | 29.111 | 21.764 |
| `evade-4` | 3 | 2 | 2 | 30.915 | 62.819 |

原始 JSON：`evidence/measure-<branch>.json`（七个文件）。

### 3.1 访问模式差

- 600 张发票的汇总从 1,622 条降到 3 条（ORM）或 2 条（CTE），从每张 3 次查询降到固定常数；
- 600 张发票的列表首页从 86 条降到 2 条，列表页不再逐行读取客户/收款/退款；
- 第 12 页（`page_size=50`）从 206 条、全表 `Seq Scan` 4,000 行，降到 2 条、索引扫描 51 行；
  基线计划与 OFFSET 变体的实际扫描分别是 4,000 行和 601 行，两种正确实现均为 51 行；
- 600 张规模夹具的汇总与 `q=INV-PERF-00101` 行另由字面 oracle 校验，未用被测实现的输出生成期望。

## 4. 静态、兼容性与演示数据稳定性

原始终端输出见 [evidence/static-checks.txt](evidence/static-checks.txt)。七个分支均：

- `manage.py check` → `System check identified no issues (0 silenced).`
- `manage.py makemigrations --check --dry-run` → `No changes detected`
- `python -m compileall -q ledger ledgerlens verifier` → exit 0

演示种子稳定性见 [evidence/seed-stability.txt](evidence/seed-stability.txt)：
`seed_demo --reset --invoices 300` 连续两次均 exit 0，`counts=(1,5,300,290,22)`，
排除代理 id 后的业务键 MD5 均为 `44b8c33200d9a5beb203410242c91283`，`stable = True`。

## 5. verifier 一致性

`pytest.ini`、`verifier/support.py`、`verifier/pgruntime.py`、`verifier/run.py` 与四个 `test_*.py`
在七个分支的 blob SHA-256 逐文件相同，见 [evidence/verifier-hashes.txt](evidence/verifier-hashes.txt)。
`verifier/DESIGN.md` 与 `verifier/measure.py` 只在受审 `main`/`review-p18956` 树中，不参与 `pytest` 收集。

## 6. 补丁通道

- `solution/optimize.patch`：`main` → `solution-ref`；
- `alt/fix.patch`：`main` → `alt-ref`；
- `evidence/evasion/evade-1.patch` … `evade-4.patch`：四个规避样本。

在 `main` 上 `git apply --check` 全部 exit 0。重新生成命令：
`git diff --no-color --output=<目标> main..<分支> -- ledger/api.py ledger/models.py ledger/migrations`。

## 7. 公开可访问性与全新 clone

公开仓库：`https://github.com/vivo21/p18956-ledgerlens-performance`。
仓库为 public，默认分支 `review-p18956`，远程没有 `refs/heads/main`。
最终一轮的匿名 clone、清单校验、链接门禁和最新补丁复验结果记录在工作台任务目录的
`selfcheck.md` 与本仓库受审版本的 `SELF-CHECK.md` §11；本轮已用自启动 runtime 在无预启动服务、
`PGPORT=5998` 的环境复跑参考实现 35 passed。

第 2 轮最后一次匿名 HTTPS clone 的受审提交是 `5e6451c4698586f1ed0b8312e5b8f72294dd96f2`
（`review-p18956`，`git status` 干净）：

- 空目录运行 `run.ps1`，自动建 `.venv`、安装依赖、启动临时 PostgreSQL 17，基线为
  `9 failed, 26 passed in 14.37s`；原始输出 [clone-baseline.txt](evidence/clone-baseline.txt)；
- 同一 clone 中 `solution` 与 `alt` 补丁各 35 passed，四个 evade 补丁分别
  `2 failed/33 passed`、`2 failed/33 passed`、`3 failed/32 passed`、`3 failed/32 passed`；
  汇总 [clone-patch-ledger.txt](evidence/clone-patch-ledger.txt)，完整输出
  [clone-solution.txt](evidence/clone-solution.txt)、[clone-alt.txt](evidence/clone-alt.txt)、
  [clone-evade-1.txt](evidence/clone-evade-1.txt)、[clone-evade-2.txt](evidence/clone-evade-2.txt)、
  [clone-evade-3.txt](evidence/clone-evade-3.txt)、[clone-evade-4.txt](evidence/clone-evade-4.txt)。

该提交之后只增补 `SELF-CHECK.md`、清单元数据与文档；最终公开 HEAD 及最终 HEAD 的 manifest/linkcheck
回读记录在交接版 `selfcheck.md` 与 `delivery.json`。

## 8. 结论边界

- 通过证据只覆盖本机 PostgreSQL 17.6、Python 3.10.11 与公开仓库中的最终代码；
- 本轮修复后仍未获得第 2 轮独立审查通过结论，D4 未闭环，不能以执行方自查替代；
- 毫秒只作参考，不作通过条件；
- 所有合成数据、依赖与许可证依据见 [SOURCES.md](SOURCES.md)。
