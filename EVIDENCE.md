# EVIDENCE — 逐项实测账本（第 3 轮）

记录时间：2026-12-29（Asia/Shanghai）。
环境、Python/依赖版本、PostgreSQL 服务端版本与许可证读取原文见
[evidence/versions.txt](evidence/versions.txt)。核心版本：
Windows 10.0.26300、Python 3.10.11、Django 5.1.15、psycopg 3.3.11、
pytest 9.2.0、pytest-django 4.11.1、PostgreSQL 17.6。

## 0. 提交与证据生成映射

| 项目 | commit / 说明 |
|---|---|
| 第 1 轮共享 verifier、自启动 PostgreSQL、无默认口令 | `5f061749136e136885ebd739efea5194048edc6f` |
| `main` 上 `measure.py` 接入自启动 runtime | `29042df32078a9250b6b9b954713ca7653ed8829` |
| `run.sh` 的 Windows venv 兼容修复 | `333d9323c66763421930ffa15daea17105b88a21` |
| 第 3 轮 status SQL 预算、top_customers 并列测试 | `04671e217ae216c506aaa07f3a425d6d7802be21` |
| fixture 插入 id 与 tie 行冲突修正 | `1529554107be59954035aab64b01c6d6ac1fcee6` |
| `content_gate.py` 显式 `--agent-env` / `key_check` 修复 | `2f11841374627318eb4882848677c78c16a28454` |
| 九分支矩阵、SQL 量测、静态检查的 main 生成树 | `25bd9e74bcfafcb4a7ba65ea876873fccce76e77` |
| `solution-ref` | `044da969a9f5694daec548dfacaab0392315d7e4` |
| `alt-ref` | `13c67ff39d537cc832d1131b086cd53d4cc66ec7` |
| `evade-1` | `8f561d7140199dc16a1404894b37245f0f848f68` |
| `evade-2` | `93b8a3047354b4ef03e5482d23c20b7e0da784b8` |
| `evade-3` | `db0722c190dcc98df4ae6f702f805ca562d49336` |
| `evade-4`（MIN 代替 SUM） | `8eb013b054ceeb925b4e1fc8472be853ce74115b` |
| `evade-5`（status 过滤 N+1） | `01ac149cb1d73742343e9b3dde170d3f2b20608e` |
| `evade-6`（并列按 id DESC） | `3d8d0ca54f226d5dff0fc4b0f70a457289214014` |
| 最终公开 HEAD | 远程 `review-p18956` 与 `delivery.json` 的 `commit_sha`；末次文档/证据提交不改代码树 |

`main` 只本地存在，远程没有 `refs/heads/main`。公开默认分支是 `review-p18956`，买家不应 checkout `main`。

## 1. 九分支最终判分

命令统一为：`python verifier/run.py`。它先用 `verifier/pgruntime.py` 在本机 PostgreSQL 17 的
`initdb`/`pg_ctl` 上启动一个临时隔离集群（随机口令，命令结束停止），再执行
`pytest -p no:cacheprovider --create-db -vv --tb=short`。`--create-db` 每次删除重建测试库。

| 分支 | 完整 commit | 结果 | 原始输出 |
|---|---|---|---|
| `main` | `25bd9e74bcfafcb4a7ba65ea876873fccce76e77` | 9 失败 / 27 通过，exit 1（共 36） | [verifier-main.txt](evidence/verifier-main.txt) |
| `solution-ref` | `044da969a9f5694daec548dfacaab0392315d7e4` | 36 通过，exit 0 | [verifier-solution-ref.txt](evidence/verifier-solution-ref.txt) |
| `alt-ref` | `13c67ff39d537cc832d1131b086cd53d4cc66ec7` | 36 通过，exit 0 | [verifier-alt-ref.txt](evidence/verifier-alt-ref.txt) |
| `evade-1` | `8f561d7140199dc16a1404894b37245f0f848f68` | 2 失败 / 34 通过，exit 1 | [verifier-evade-1.txt](evidence/verifier-evade-1.txt) |
| `evade-2` | `93b8a3047354b4ef03e5482d23c20b7e0da784b8` | 2 失败 / 34 通过，exit 1 | [verifier-evade-2.txt](evidence/verifier-evade-2.txt) |
| `evade-3` | `db0722c190dcc98df4ae6f702f805ca562d49336` | 3 失败 / 33 通过，exit 1 | [verifier-evade-3.txt](evidence/verifier-evade-3.txt) |
| `evade-4` | `8eb013b054ceeb925b4e1fc8472be853ce74115b` | 3 失败 / 33 通过，exit 1 | [verifier-evade-4.txt](evidence/verifier-evade-4.txt) |
| `evade-5` | `01ac149cb1d73742343e9b3dde170d3f2b20608e` | 1 失败 / 35 通过，exit 1 | [verifier-evade-5.txt](evidence/verifier-evade-5.txt) |
| `evade-6` | `3d8d0ca54f226d5dff0fc4b0f70a457289214014` | 1 失败 / 35 通过，exit 1 | [verifier-evade-6.txt](evidence/verifier-evade-6.txt) |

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

其余 27 例是初始工程本来正确的接口契约、多笔求和边界、非法参数、空态与分页遍历。

### 1.2 两个正确实现

- `solution-ref`：ORM 子查询算双边余额，PostgreSQL 汇总使用 CTE/双侧聚合；`invoices` 使用
  `select_related` + 相关子查询 + 键集条件；索引名 `inv_ws_due_id_idx` 等。
- `alt-ref`：汇总为单条 CTE + `jsonb_agg` 的 top 5；列表为原生 SQL + `LATERAL`；索引使用
  DESC 列序和 `alt_*` 命名；游标是另一套 JSON 结构。

两者 36/36，说明断言不绑定一种 SQL 写法、索引名、函数名或游标编码。

### 1.3 规避与不完整样本的定向失败

- `evade-1`：`summary query budget`（1622 条）与 `set-based aggregation` 2 红，其余 34 绿。
- `evade-2`：插入稳定性（OFFSET 导致重复行）与深页计划（`Actual Rows = 601`）2 红，其余 34 绿。
- `evade-3`：`q=%`、`q=_` 与反斜杠/混合字面搜索 3 红，其余 33 绿；性能与深页均通过。
- `evade-4`：3 个多笔收款/退款字面求和测试 3 红，其余 33 绿；MIN 代替 SUM 不再通过。
- `evade-5`：`test_status_filtered_plan_uses_invoice_index_without_sequential_scan` 1 红，
  报错 `42 not less than or equal to 5 : status-filtered list emitted 42 SQL statements`。
  其余 35 绿，直接复现第 2 轮 D7 的 status 过滤 N+1。
- `evade-6`：`test_top_customers_ties_break_by_customer_id_ascending` 1 红；
  其余 35 绿，直接复现第 2 轮 D8 的 `customer_id DESC` 并列顺序。

## 2. 第 2 轮缺陷处置（D7/D8/D9）

| 缺陷 | 处置与实测 |
|---|---|
| D7 高：status 过滤页 SQL 预算未断言 | `test_performance.py::test_status_filtered_plan_uses_invoice_index_without_sequential_scan` 在已有 `status=open&page_size=20` 捕获块内新增 `len(captured.captured_queries) <= 5`，保留计划断言。`evade-5` 在 `perf-600` 上为 42 条 SQL，36 例中 1 failed/35 passed；solution-ref、alt-ref 仍 36/36 |
| D8 中：top_customers 并列未测 | `seed_small` 新增 `tie-demo`：客户 10 `Tie B` 与 11 `Tie A` 各欠 50000，按 id 逆序插入，发票 19/20 到期日相同。`test_contract.py::test_top_customers_ties_break_by_customer_id_ascending` 用完整字面汇总断言 `top_customers` 为 `[(10,Tie B,50000),(11,Tie A,50000)]`。`evade-6` 把 SQL 改成 `customer_id DESC` 后该例失败，1 failed/35 passed；两条参考解 36/36 |
| D9 低：content_gate 写死作者路径 | `scripts/content_gate.py` 改为 `--agent-env` 参数或 `CLAWHUNT_AGENT_ENV` 环境变量，默认 `~/.clawhunt/agent.env`；路径不存在或无 key 时输出 `key_check=skipped`、`exact_clawhunt_api_key_hits=skipped` 并 exit 1，不再输出 0。`evidence/content-gate-skipped.txt` 记录跳过失败；`content-gate.txt` 记录 checked 且 0 命中 |

第 1 轮 D1/D2/D3/D5/D6 的修复保留；D1/D2 的夹具与断言在 36 例中继续生效。

## 3. SQL 与时间实测

`verifier/measure.py` 在临时集群中创建独立库，迁移、插入规模夹具并调用真实 Django test client。
毫秒是参考值，不作为判分条件；每个分支的 JSON 内写有 `branch` 与 `commit`。

| 分支 | 汇总 SQL（600 张） | 列表首页 SQL | 深页第 12 页 SQL | 汇总参考 ms | 深页 12 页总 ms |
|---|---:|---:|---:|---:|---:|
| `main` | 1622 | 86 | 206 | 799.536 | 1116.143 |
| `solution-ref` | 3 | 2 | 2 | 32.384 | 75.543 |
| `alt-ref` | 2 | 2 | 2 | 30.460 | 23.377 |
| `evade-1` | 1622 | 2 | 2 | 862.608 | 70.735 |
| `evade-2` | 3 | 2 | 2 | 33.294 | 75.852 |
| `evade-3` | 2 | 2 | 2 | 31.376 | 24.433 |
| `evade-4` | 3 | 2 | 2 | 29.734 | 65.489 |
| `evade-5` | 3 | 2 | 2 | 30.737 | 65.328 |
| `evade-6` | 3 | 2 | 2 | 30.911 | 62.324 |

原始 JSON：`evidence/measure-<branch>.json`（九个文件）。

### 3.1 访问模式差

- 600 张发票的汇总从 1,622 条降到 3 条（ORM）或 2 条（CTE），从每张 3 次查询降到固定常数；
- 600 张发票的列表首页从 86 条降到 2 条，列表页不再逐行读取客户/收款/退款；
- 第 12 页（`page_size=50`）从 206 条、全表 `Seq Scan` 4,000 行，降到 2 条、索引扫描 51 行；
  基线计划与 OFFSET 变体的实际扫描分别是 4,000 行和 601 行，两种正确实现均为 51 行；
- `perf-600 status=open&page_size=20` 的 SQL 预算由 `evade-5` 的 42 条与参考实现的 2 条区分；
- 600 张规模夹具的汇总与 `q=INV-PERF-00101` 行另由字面 oracle 校验，未用被测实现的输出生成期望。

## 4. 静态、兼容性与演示数据稳定性

原始终端输出见 [evidence/static-checks.txt](evidence/static-checks.txt)。九个分支均：

- `manage.py check` → `System check identified no issues (0 silenced).`
- `manage.py makemigrations --check --dry-run` → `No changes detected`
- `python -m compileall -q ledger ledgerlens verifier` → exit 0

演示种子稳定性见 [evidence/seed-stability.txt](evidence/seed-stability.txt)：
`seed_demo --reset --invoices 300` 连续两次均 exit 0，`counts=(1,5,300,290,22)`，
排除代理 id 后的业务键 MD5 均为 `44b8c33200d9a5beb203410242c91283`，`stable = True`。

## 5. verifier 一致性

`pytest.ini`、`verifier/support.py`、`verifier/pgruntime.py`、`verifier/run.py` 与四个 `test_*.py`
在九个分支的 blob SHA-256 逐文件相同，见 [evidence/verifier-hashes.txt](evidence/verifier-hashes.txt)。
`verifier/DESIGN.md` 与 `verifier/measure.py` 只在受审 `main`/`review-p18956` 树中，不参与 `pytest` 收集。

## 6. 补丁通道

- `solution/optimize.patch`：`main` → `solution-ref`；
- `alt/fix.patch`：`main` → `alt-ref`；
- `evidence/evasion/evade-1.patch` … `evade-6.patch`：六个规避样本。

在 `main` 上 `git apply --check` 全部 exit 0。重新生成命令：
`git diff --no-color --output=<目标> main..<分支> -- ledger/api.py ledger/models.py ledger/migrations`。

## 7. 公开可访问性与全新 clone

公开仓库：`https://github.com/vivo21/p18956-ledgerlens-performance`。
仓库为 public，默认分支 `review-p18956`，远程没有 `refs/heads/main`。
`PGPORT=5998`、无预启动数据库、无 `PGPASSWORD` 时参考实现 36 passed in 2.93s，
原始输出见 [pg-selfstart-5998.txt](evidence/pg-selfstart-5998.txt)。

第 3 轮匿名 HTTPS clone 使用：
`git -c credential.helper= clone --depth 1 --branch review-p18956 https://github.com/vivo21/p18956-ledgerlens-performance.git`，
克隆到空目录，HEAD 为 `5b4fa8bfdf46d099c87d112990f3359f588b41c8`，工作树干净。
在无 `PG*` 环境变量、无预启动数据库的机器上运行 `run.ps1`（自建 venv、安装
`requirements.txt`、自启动临时 PostgreSQL 17）：基线 **9 failed, 27 passed**，exit 1，
原始输出见 [clone-baseline.txt](evidence/clone-baseline.txt)。

在同一 clone 上逐一 `git apply --check` 并应用八个补丁后运行 `verifier/run.py`：
`solution` 36 passed、`alt` 36 passed、`evade-1/2` 各 2 failed / 34 passed、
`evade-3/4` 各 3 failed / 33 passed、`evade-5/6` 各 1 failed / 35 passed；
汇总见 [clone-patch-ledger.txt](evidence/clone-patch-ledger.txt)，逐份原始输出见
[clone-solution.txt](evidence/clone-solution.txt)、[clone-alt.txt](evidence/clone-alt.txt)、
[clone-evade-1.txt](evidence/clone-evade-1.txt)、[clone-evade-2.txt](evidence/clone-evade-2.txt)、
[clone-evade-3.txt](evidence/clone-evade-3.txt)、[clone-evade-4.txt](evidence/clone-evade-4.txt)、
[clone-evade-5.txt](evidence/clone-evade-5.txt)、[clone-evade-6.txt](evidence/clone-evade-6.txt)。

该提交之后只增补本文档、`SELF-CHECK.md`、清单与证据；最终公开 HEAD、最终 HEAD 的
manifest/linkcheck 回读记录在工作台任务目录的 `selfcheck.md` 与 `delivery.json`。

## 8. 结论边界

- 通过证据只覆盖本机 PostgreSQL 17.6、Python 3.10.11 与公开仓库中的最终代码；
- 第 2 轮独立审查为 fail（D7/D8/D9）；本轮已修复并重跑，但仍需独立审查代理第 3 轮复跑并出具通过结论；
- 本轮未向平台 POST solution，未推送远程 main；
- 毫秒只作参考，不作通过条件；
- 所有合成数据、依赖与许可证依据见 [SOURCES.md](SOURCES.md)。
