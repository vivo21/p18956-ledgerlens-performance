# EVIDENCE — 逐项实测账本（第 4 轮）

记录时间：2026-12-29（Asia/Shanghai）。
环境、Python/依赖版本、PostgreSQL 服务端版本与许可证读取原文见
[evidence/versions.txt](evidence/versions.txt)。核心版本：
Windows 10.0.26300、Python 3.10.11、Django 5.1.15、psycopg 3.3.11、
pytest 9.2.0、pytest-django 4.11.1、PostgreSQL 17.6。

## 0. 提交与证据生成映射

| 项目 | commit / 说明 |
|---|---|
| 第 2 轮共享 verifier、自启动 PostgreSQL、无默认口令 | `5f061749136e136885ebd739efea5194048edc6f` |
| `main` 上 `measure.py` 接入自启动 runtime | `29042df32078a9250b6b9b954713ca7653ed8829` |
| `run.sh` 的 Windows venv 兼容修复 | `333d9323c66763421930ffa15daea17105b88a21` |
| 第 3 轮 status SQL 预算、top_customers 并列测试 | `04671e217ae216c506aaa07f3a425d6d7802be21` |
| fixture 插入 id 与 tie 行冲突修正 | `1529554107be59954035aab64b01c6d6ac1fcee6` |
| `content_gate.py` 显式 `--agent-env` / `key_check` 修复 | `2f11841374627318eb4882848677c78c16a28454` |
| 第 4 轮集合聚合断言接受合法空白（verifier） | `3a8fa9031c7270a5cc546d9fd6a03e0da860e650` |
| 第 4 轮 content_gate BOM 与 TASK 答案引用清理 | `16de721aac1001eadba8e94b87f6949b87dcc7a4` |
| 候选初始 workspace 仓库（独立公开仓库） | `65e5dae1837fbe97c62443544566fc22b19140db` @ `vivo21/p18956-ledgerlens-candidate` |
| 十分支矩阵、SQL 量测、静态检查的 main 生成树 | `16de721aac1001eadba8e94b87f6949b87dcc7a4` |
| `solution-ref` | `76b2388dfdfda7e2459c17479fa08e4eb1e2fa38` |
| `alt-ref` | `2b46722ddae7ac856b242b71863f58cbca5ac449` |
| `sum-space-ref`（`SUM (` 合法空白变体） | `b358786d9af526c033b405f18a3fabc02d9c3593` |
| `evade-1` | `4b8951d25417d8cc7a22123b718b744334d74efa` |
| `evade-2` | `60cdef24ea8228be2370e73d17c1c08ed6c0f953` |
| `evade-3` | `8d00f4ad832f6269e1037e8c9674f7b0a6c0405c` |
| `evade-4`（MIN 代替 SUM） | `eb9ded37cdcbfb2ac6316dbf68ea773a0313b8ba` |
| `evade-5`（status 过滤 N+1） | `abe91563a39ff1df678fd0660f363577508fbb92` |
| `evade-6`（并列按 id DESC） | `8ebec68c0203ebf2788297efe565299a32e20eaf` |
| 最终公开审查 HEAD | 远程 `review-p18956` 与 `delivery.json` 的 `commit_sha`；末次文档/证据提交不改代码树 |

`main` 只本地存在，审查仓库远程没有 `refs/heads/main`。审查默认分支是 `review-p18956`，买家/审查方不应 checkout `main`。
**候选交付边界**：候选只拿独立仓库 `vivo21/p18956-ledgerlens-candidate`（见 §2）；本仓库是客户/审查题包，不提供给候选。

## 1. 十分支最终判分

命令统一为：`python verifier/run.py`。它先用 `verifier/pgruntime.py` 在本机 PostgreSQL 17 的
`initdb`/`pg_ctl` 上启动一个临时隔离集群（随机口令，命令结束停止），再执行
`pytest -p no:cacheprovider --create-db -vv --tb=short`。`--create-db` 每次删除重建测试库。

| 分支 | 完整 commit | 结果 | 原始输出 |
|---|---|---|---|
| `main` | `16de721aac1001eadba8e94b87f6949b87dcc7a4` | 9 失败 / 27 通过，exit 1（共 36） | [verifier-main.txt](evidence/verifier-main.txt) |
| `solution-ref` | `76b2388dfdfda7e2459c17479fa08e4eb1e2fa38` | 36 通过，exit 0 | [verifier-solution-ref.txt](evidence/verifier-solution-ref.txt) |
| `alt-ref` | `2b46722ddae7ac856b242b71863f58cbca5ac449` | 36 通过，exit 0 | [verifier-alt-ref.txt](evidence/verifier-alt-ref.txt) |
| `sum-space-ref` | `b358786d9af526c033b405f18a3fabc02d9c3593` | 36 通过，exit 0 | [verifier-sum-space-ref.txt](evidence/verifier-sum-space-ref.txt) |
| `evade-1` | `4b8951d25417d8cc7a22123b718b744334d74efa` | 2 失败 / 34 通过，exit 1 | [verifier-evade-1.txt](evidence/verifier-evade-1.txt) |
| `evade-2` | `60cdef24ea8228be2370e73d17c1c08ed6c0f953` | 2 失败 / 34 通过，exit 1 | [verifier-evade-2.txt](evidence/verifier-evade-2.txt) |
| `evade-3` | `8d00f4ad832f6269e1037e8c9674f7b0a6c0405c` | 3 失败 / 33 通过，exit 1 | [verifier-evade-3.txt](evidence/verifier-evade-3.txt) |
| `evade-4` | `eb9ded37cdcbfb2ac6316dbf68ea773a0313b8ba` | 3 失败 / 33 通过，exit 1 | [verifier-evade-4.txt](evidence/verifier-evade-4.txt) |
| `evade-5` | `abe91563a39ff1df678fd0660f363577508fbb92` | 1 失败 / 35 通过，exit 1 | [verifier-evade-5.txt](evidence/verifier-evade-5.txt) |
| `evade-6` | `8ebec68c0203ebf2788297efe565299a32e20eaf` | 1 失败 / 35 通过，exit 1 | [verifier-evade-6.txt](evidence/verifier-evade-6.txt) |

机器可读汇总：[evidence/verifier-ledger.txt](evidence/verifier-ledger.txt)。

### 1.1 基线失败点（9）

- `test_summary_query_budget_with_six_hundred_invoices`：`1622 not less than or equal to 6`
- `test_summary_uses_set_based_invoice_aggregation`：无同时引用 `ledger_invoice` 与集合聚合的语句
- `test_list_query_budget_with_six_hundred_invoice_workspace`：`86 not less than or equal to 5`
- `test_deep_page_query_count_does_not_grow_with_offset`：`206 not less than or equal to 5`
- `test_deep_page_plan_scans_at_most_sixty_invoice_rows`：`Seq Scan`
- `test_invoice_index_prefixes_exist`：缺两个复合索引
- `test_payment_and_refund_index_prefixes_exist`：缺收款与退款索引
- `test_status_filtered_plan_uses_invoice_index_without_sequential_scan`：计划含 `Sort`
- `test_cursor_page_is_stable_when_a_newer_invoice_is_inserted`：`[5, 10, 4]` != `[10, 4, 12]`

### 1.2 三个正确实现

- `solution-ref`：ORM 子查询算双边余额，PostgreSQL 汇总使用 CTE/双侧聚合；`invoices` 使用
  `select_related` + 相关子查询 + 键集条件；索引名 `inv_ws_due_id_idx` 等。
- `alt-ref`：汇总为单条 CTE + `jsonb_agg` 的 top 5；列表为原生 SQL + `LATERAL`；索引使用
  DESC 列序和 `alt_*` 命名；游标是另一套 JSON 结构。
- `sum-space-ref`：与 `solution-ref` 等价的合法空白变体，把 `ledger/api.py` 原始 SQL 的 11 处
  `SUM(` 替换为 `SUM (`（`py_compile` exit 0）。外部行为、计划与 SQL 条数均与 `solution-ref` 一致。

三者均 36/36，说明断言不绑定一种 SQL 写法、索引名、函数名、函数名与括号间的空白或游标编码。

### 1.3 规避与不完整样本的定向失败

- `evade-1`：`summary query budget`（1622 条）与 `set-based aggregation` 2 红，其余 34 绿。
- `evade-2`：插入稳定性（OFFSET 导致重复行）与深页计划（`Actual Rows = 601`）2 红，其余 34 绿。
- `evade-3`：`q=%`、`q=_` 与反斜杠/混合字面搜索 3 红，其余 33 绿；性能与深页均通过。
- `evade-4`：3 个多笔收款/退款字面求和测试 3 红，其余 33 绿；MIN 代替 SUM 不再通过。
- `evade-5`：`test_status_filtered_plan_uses_invoice_index_without_sequential_scan` 1 红，
  报错 `42 not less than or equal to 5 : status-filtered list emitted 42 SQL statements`。
- `evade-6`：`test_top_customers_ties_break_by_customer_id_ascending` 1 红；
  其余 35 绿。

## 2. 本轮缺陷处置（D-A / D-B / D-C）

| 缺陷 | 处置与实测 |
|---|---|
| D-A 高：AC3 工程师独立设计复核没有人工复核交接 | 新增任务目录 `human-review.json`（`mode="human"`）与 `human-review.md`，列出 AC3 原文、工程师应检查的 verifier 设计/36 例/参考解/规避样本/性能断言/受审 commit；等待用户确认与外部工程师实际复核签字。**未确认前不声称完成。** 本轮不伪造人工签字。 |
| D-B 高：初始 workspace 与答案混在同一公开默认分支/仓库 | 新建独立公开仓库 `vivo21/p18956-ledgerlens-candidate`，默认分支 `main`，初始提交 `65e5dae1837fbe97c62443544566fc22b19140db`；只含 33 个文件（TASK、README、LICENSE、.gitattributes、.gitignore、requirements.txt、run.ps1/sh、pytest.ini、manage.py、ledger/、ledgerlens/、verifier/，不含 DESIGN.md）。无 solution/alt/evidence/EVIDENCE/SELF-CHECK、无答案补丁、无答案分支、无本机凭据；远程只有 `main`。匿名 clone 与 `run.ps1` 复跑：基线 **9 failed / 27 passed**，exit 1，见 [candidate-clone-baseline.txt](evidence/candidate-clone-baseline.txt)、[candidate-repo-refs.txt](evidence/candidate-repo-refs.txt)、[candidate-leak-scan.txt](evidence/candidate-leak-scan.txt)、[candidate-ls-files.txt](evidence/candidate-ls-files.txt)。本仓库保留作为客户/审查题包，不提供给候选。 |
| D-C 中：`SUM(` 字面断言误杀合法 `SUM (` SQL | `verifier/test_performance.py` 改为正则 `\b(?:SUM|COUNT|AVG|MIN|MAX|FILTER)\s*\(`（忽略大小写），同时保留 `ledger_invoice` 条件。新增 `sum-space-ref` 分支；修复前旧断言下为 **1 failed / 35 passed**（[sum-space-prefix.txt](evidence/sum-space-prefix.txt)），修复后 **36 passed**（[sum-space-postfix.txt](evidence/sum-space-postfix.txt)）；`solution-ref`/`alt-ref` 仍 36/36，evade-1…6 结果不变。 |

低风险观察项：`scripts/content_gate.py` 读取 `agent.env` 改用 `utf-8-sig`，带 BOM 的 dummy env
实测 `key_check=checked`、exit 0，见 [content-gate-bom.txt](evidence/content-gate-bom.txt)。

## 3. SQL 与时间实测

`verifier/measure.py` 在临时集群中创建独立库，迁移、插入规模夹具并调用真实 Django test client。
毫秒是参考值，不作为判分条件；每个分支的 JSON 内写有 `branch` 与 `commit`。

| 分支 | 汇总 SQL（600 张） | 列表首页 SQL | 深页第 12 页 SQL | 汇总参考 ms | 深页 12 页总 ms |
|---|---:|---:|---:|---:|---:|
| `main` | 1622 | 86 | 206 | 956.511 | 1317.428 |
| `solution-ref` | 3 | 2 | 2 | 32.320 | 74.893 |
| `alt-ref` | 2 | 2 | 2 | 42.837 | 36.467 |
| `sum-space-ref` | 3 | 2 | 2 | 37.245 | 84.057 |
| `evade-1` | 1622 | 2 | 2 | 991.178 | 70.284 |
| `evade-2` | 3 | 2 | 2 | 38.659 | 102.549 |
| `evade-3` | 2 | 2 | 2 | 36.649 | 27.687 |
| `evade-4` | 3 | 2 | 2 | 47.730 | 114.160 |
| `evade-5` | 3 | 2 | 2 | 37.189 | 86.831 |
| `evade-6` | 3 | 2 | 2 | 31.733 | 64.606 |

原始 JSON：`evidence/measure-<branch>.json`（十个文件）。

### 3.1 访问模式差

- 600 张发票的汇总从 1,622 条降到 3 条（ORM）/2 条（CTE）；
- 600 张发票的列表首页从 86 条降到 2 条；
- 第 12 页（`page_size=50`）从 206 条、全表 `Seq Scan` 4,000 行，降到 2 条、索引扫描 51 行；
- `perf-600 status=open&page_size=20` 的 SQL 预算由 `evade-5` 的 42 条与参考实现的 2 条区分；
- `sum-space-ref` 的 SQL 条数与 `solution-ref` 一致（3/2/2），证明空白不改变访问模式。

## 4. 静态、兼容性与演示数据稳定性

原始终端输出见 [evidence/static-checks.txt](evidence/static-checks.txt)。十个分支均：

- `manage.py check` → `System check identified no issues (0 silenced).`
- `manage.py makemigrations --check --dry-run` → `No changes detected`
- `python -m compileall -q ledger ledgerlens verifier` → exit 0

演示种子稳定性见 [evidence/seed-stability.txt](evidence/seed-stability.txt)：
`seed_demo --reset --invoices 300` 连续两次均 exit 0，`counts=(1,5,300,290,22)`，
排除代理 id 后的业务键 MD5 均为 `44b8c33200d9a5beb203410242c91283`，`stable = True`。

`PGPORT=5998`、无预启动数据库、无 `PGPASSWORD` 时 `solution-ref` 输出 **36 passed in 3.28s**，
见 [evidence/pg-selfstart-5998.txt](evidence/pg-selfstart-5998.txt)。

## 5. verifier 一致性

`pytest.ini`、`verifier/support.py`、`verifier/pgruntime.py`、`verifier/run.py` 与四个 `test_*.py`
在十个分支的 blob SHA-256 逐文件相同，见 [evidence/verifier-hashes.txt](evidence/verifier-hashes.txt)。
`verifier/DESIGN.md` 与 `verifier/measure.py` 只在审查 `main`/`review-p18956` 树中，不参与 `pytest` 收集；
候选仓库的 verifier 不含 DESIGN.md。

## 6. 补丁通道

- `solution/optimize.patch`：`main` → `solution-ref`；
- `alt/fix.patch`：`main` → `alt-ref`；
- `evidence/evasion/evade-1.patch` … `evade-6.patch`：六个规避样本；
- `sum-space-ref` 为正确等价变体，在 `solution-ref` 代码上只把 SQL 中 `SUM(` 改成 `SUM (`。

在 `main` 上 `git apply --check` 全部 exit 0。重新生成命令：
`git diff --no-color --output=<目标> main..<分支> -- ledger/api.py ledger/models.py ledger/migrations`。

## 7. 公开可访问性与全新 clone

两个公开仓库，边界不同：

- 候选初始 workspace：`https://github.com/vivo21/p18956-ledgerlens-candidate`，默认分支 `main`，
  HEAD `65e5dae1837fbe97c62443544566fc22b19140db`，33 个文件，远程只有 `main`。
  匿名克隆后 `run.ps1` 基线 **9 failed, 27 passed in 19.10s**，见
  [candidate-clone-baseline.txt](evidence/candidate-clone-baseline.txt)、
  [candidate-repo-refs.txt](evidence/candidate-repo-refs.txt)、
  [candidate-ls-files.txt](evidence/candidate-ls-files.txt)、
  [candidate-leak-scan.txt](evidence/candidate-leak-scan.txt)。
- 客户/审查题包：`https://github.com/vivo21/p18956-ledgerlens-performance`，默认分支
  `review-p18956`，远程没有 `refs/heads/main`；包含参考解、规避样本、verifier 与证据。
  它不作为候选交付；候选只拿 `p18956-ledgerlens-candidate`。

仓库中的 `evidence/clone-*.txt` 是第 3 轮 commit `a73b537eba92f9a40d6ff824379edc98fede09a0`
的历史克隆记录；本轮候选初始 workspace 的匿名 clone 记录见
[candidate-clone-baseline.txt](evidence/candidate-clone-baseline.txt)，最终公开审查 HEAD 的
clone 结果由工作台任务目录的 `selfcheck.md` 记录。

## 8. 结论边界

- 通过证据只覆盖本机 PostgreSQL 17.6、Python 3.10.11 与公开仓库中的最终代码；
- **D-A 仍未闭环**：AC3 的“工程师独立设计复核”需要外部工程师实际复核与用户确认；
  `human-review.json`（mode human）已写入，未获得确认前不声称该条完成；
- D-B/D-C 已按审查要求修复并复跑；仍需独立审查代理下一轮复跑并出具结论；
- 本轮未向平台 POST solution，未推送远程 main；
- 毫秒只作参考，不作通过条件；
- 所有合成数据、依赖与许可证依据见 [SOURCES.md](SOURCES.md)。
