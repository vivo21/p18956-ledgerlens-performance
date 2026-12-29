# EVIDENCE — 逐项实测账本（第 5 轮）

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
| 第 5 轮集合聚合断言收紧为 SUM 金额列 + evade-7 | `a99f8a047a6d776c7a41bb30a604dd96f11c0070` |
| 候选初始 workspace 仓库 | `bae996ceaf2e529e3915b3aa0eb2851f79912c8d` @ `vivo21/p18956-ledgerlens-candidate`（初始提交 `65e5dae`） |
| 十一分支矩阵、SQL 量测、静态检查的 main 生成树 | `a99f8a047a6d776c7a41bb30a604dd96f11c0070` |
| `solution-ref` | `8d3d137b87b899fec403ce1d42ab1bfb2b04d711` |
| `alt-ref` | `3ee987b013698f8c6cc8ce2c9a3aae54658d6312` |
| `sum-space-ref`（`SUM (` 合法空白变体） | `adf572cf36a71fc53815cb8480918e29bed91e72` |
| `evade-1` | `efd574fe9646012ac2f0303bc777c95dc2fbbbbf` |
| `evade-2` | `8c547b99789c8a9e9de51a783634e22e21466d58` |
| `evade-3` | `be2693a1b7560f2a4d609c91d2bdd9de9851760c` |
| `evade-4`（MIN 代替 SUM） | `d0a16bc5ea3a3d9918a5d40bd23481fa77e41a18` |
| `evade-5`（status 过滤 N+1） | `f61ef9a307b3f0e2118ed92f8cdadddc7f3ef289` |
| `evade-6`（并列按 id DESC） | `215f8ee24972927ec38f122cf30a7dd2cf9b54d9` |
| `evade-7`（COUNT + Python 全量求和） | `3b20d57e81d448c59668c657cab410a435f73374` |
| 最终公开审查 HEAD | 远程 `review-p18956` 与 `delivery.json` 的 `commit_sha`；末次文档/证据提交不改代码树 |

`main` 只本地存在，审查仓库远程没有 `refs/heads/main`。审查默认分支是 `review-p18956`，客户/审查方不应 checkout `main`。
**候选交付边界**：候选只拿独立仓库 `vivo21/p18956-ledgerlens-candidate`（见 §7）；本仓库是客户/审查题包，不提供给候选。

## 1. 十一分支最终判分

命令统一为：`python verifier/run.py`。它先用 `verifier/pgruntime.py` 在本机 PostgreSQL 17 的
`initdb`/`pg_ctl` 上启动一个临时隔离集群（随机口令，命令结束停止），再执行
`pytest -p no:cacheprovider --create-db -vv --tb=short`。`--create-db` 每次删除重建测试库。

| 分支 | 完整 commit | 结果 | 原始输出 |
|---|---|---|---|
| `main` | `a99f8a047a6d776c7a41bb30a604dd96f11c0070` | 9 失败 / 27 通过，exit 1（共 36） | [verifier-main.txt](evidence/verifier-main.txt) |
| `solution-ref` | `8d3d137b87b899fec403ce1d42ab1bfb2b04d711` | 36 通过，exit 0 | [verifier-solution-ref.txt](evidence/verifier-solution-ref.txt) |
| `alt-ref` | `3ee987b013698f8c6cc8ce2c9a3aae54658d6312` | 36 通过，exit 0 | [verifier-alt-ref.txt](evidence/verifier-alt-ref.txt) |
| `sum-space-ref` | `adf572cf36a71fc53815cb8480918e29bed91e72` | 36 通过，exit 0 | [verifier-sum-space-ref.txt](evidence/verifier-sum-space-ref.txt) |
| `evade-1` | `efd574fe9646012ac2f0303bc777c95dc2fbbbbf` | 2 失败 / 34 通过，exit 1 | [verifier-evade-1.txt](evidence/verifier-evade-1.txt) |
| `evade-2` | `8c547b99789c8a9e9de51a783634e22e21466d58` | 2 失败 / 34 通过，exit 1 | [verifier-evade-2.txt](evidence/verifier-evade-2.txt) |
| `evade-3` | `be2693a1b7560f2a4d609c91d2bdd9de9851760c` | 3 失败 / 33 通过，exit 1 | [verifier-evade-3.txt](evidence/verifier-evade-3.txt) |
| `evade-4` | `d0a16bc5ea3a3d9918a5d40bd23481fa77e41a18` | 3 失败 / 33 通过，exit 1 | [verifier-evade-4.txt](evidence/verifier-evade-4.txt) |
| `evade-5` | `f61ef9a307b3f0e2118ed92f8cdadddc7f3ef289` | 1 失败 / 35 通过，exit 1 | [verifier-evade-5.txt](evidence/verifier-evade-5.txt) |
| `evade-6` | `215f8ee24972927ec38f122cf30a7dd2cf9b54d9` | 1 失败 / 35 通过，exit 1 | [verifier-evade-6.txt](evidence/verifier-evade-6.txt) |
| `evade-7` | `3b20d57e81d448c59668c657cab410a435f73374` | 1 失败 / 35 通过，exit 1 | [verifier-evade-7.txt](evidence/verifier-evade-7.txt) |

机器可读汇总：[evidence/verifier-ledger.txt](evidence/verifier-ledger.txt)。

### 1.1 基线失败点（9）

- `test_summary_query_budget_with_six_hundred_invoices`：`1622 not less than or equal to 6`
- `test_summary_uses_set_based_invoice_aggregation`：无对发票金额的 PostgreSQL `SUM`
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
  `SUM(` 替换为 `SUM (`（`py_compile` exit 0）。

三者均 36/36，说明断言不绑定一种 SQL 写法、索引名、函数名、函数名与括号间的空白或游标编码。

### 1.3 规避与不完整样本的定向失败

- `evade-1`：`summary query budget`（1622 条）与 `set-based aggregation` 2 红，其余 34 绿。
- `evade-2`：插入稳定性（OFFSET 导致重复行）与深页计划（`Actual Rows = 601`）2 红，其余 34 绿。
- `evade-3`：`q=%`、`q=_` 与反斜杠/混合字面搜索 3 红，其余 33 绿。
- `evade-4`：3 个多笔收款/退款字面求和测试 3 红，其余 33 绿。
- `evade-5`：status 过滤页 42 条 SQL，1 红，其余 35 绿。
- `evade-6`：top_customers 并列顺序，1 红，其余 35 绿。
- `evade-7`：summary 先 `COUNT("id")`，再全量取回发票、收款、退款在 Python 累加；SQL 仅 5 条，
  但新断言要求 `ledger_invoice` 上的 `SUM` 金额聚合，报 1 failed/35 passed，失败在
  `test_summary_uses_set_based_invoice_aggregation`；其余 35 绿。

## 2. 最新缺陷处置（D-D）与人工复核状态

| 项目 | 处置与实测 |
|---|---|
| D-D 高：集合聚合断言过宽，COUNT + Python 全量求和 36/36 通过 | 收紧 `verifier/test_performance.py::test_summary_uses_set_based_invoice_aggregation`：要求同一条 SQL 引用 `ledger_invoice`、包含 `\bSUM\s*\(`（允许 `SUM (` 空白）且引用金额列（`total_cents`/`amount_cents`/`paid_cents`/`refunded_cents`/`balance_cents`）。新增 `evade-7`（受审 `review-tmp/r4/variant-pythonsum-count.patch`，summary 先 COUNT 再全量取回三表 Python 求和）。**修复前旧断言下 evade-7 为 36 passed**（[pythonsum-oldverifier.txt](evidence/pythonsum-oldverifier.txt)）；**修复后为 1 failed / 35 passed**（[pythonsum-newverifier.txt](evidence/pythonsum-newverifier.txt)，也见 [verifier-evade-7.txt](evidence/verifier-evade-7.txt)）。`solution-ref`/`alt-ref`/`sum-space-ref` 仍各 36/36。 |
| D-A 历史人工复核确认 | 前一轮工作台用户确认绑定 commit `da7c6ba2c2c68e47f5b4a27d02e04cdb210749d7`；本轮独立审查（D-D）为 fail 后，工作台将 `human-review-confirmation.json` 置为 `confirmed=false`（`invalidatedAt=2026-12-29T13:49:35.360Z`，原因“独立审查未通过，修复后需重新人工复核”）。修复 D-D 改变了 verifier，已按工作台流程重新写 `human-review.json`（mode=human）等待新 commit 的确认；本轮不声称已重新确认。 |

## 3. SQL 与时间实测

`verifier/measure.py` 在临时集群中创建独立库，迁移、插入规模夹具并调用真实 Django test client。
毫秒是参考值，不作为判分条件；每个分支的 JSON 内写有 `branch` 与 `commit`。

| 分支 | 汇总 SQL（600 张） | 列表首页 SQL | 深页第 12 页 SQL | 汇总参考 ms | 深页 12 页总 ms |
|---|---:|---:|---:|---:|---:|
| `main` | 1622 | 86 | 206 | 1050.145 | 1415.348 |
| `solution-ref` | 3 | 2 | 2 | 35.887 | 79.818 |
| `alt-ref` | 2 | 2 | 2 | 36.860 | 28.406 |
| `sum-space-ref` | 3 | 2 | 2 | 32.968 | 67.036 |
| `evade-1` | 1622 | 2 | 2 | 858.232 | 64.110 |
| `evade-2` | 3 | 2 | 2 | 32.090 | 71.982 |
| `evade-3` | 2 | 2 | 2 | 36.763 | 29.576 |
| `evade-4` | 3 | 2 | 2 | 39.092 | 88.994 |
| `evade-5` | 3 | 2 | 2 | 37.603 | 74.187 |
| `evade-6` | 3 | 2 | 2 | 32.141 | 63.883 |
| `evade-7` | 5 | 2 | 2 | 45.139 | 65.614 |

原始 JSON：`evidence/measure-<branch>.json`（十一个文件）。
`evade-7` 的 5 条 SQL 预算本身通过，证明仅靠 SQL 条数不能失败；它由集合聚合断言拒绝。

## 4. 静态、兼容性与演示数据稳定性

原始终端输出见 [evidence/static-checks.txt](evidence/static-checks.txt)。十一个分支均：

- `manage.py check` → `System check identified no issues (0 silenced).`
- `manage.py makemigrations --check --dry-run` → `No changes detected`
- `python -m compileall -q ledger ledgerlens verifier` → exit 0

演示种子稳定性见 [evidence/seed-stability.txt](evidence/seed-stability.txt)：
`seed_demo --reset --invoices 300` 连续两次均 exit 0，`counts=(1,5,300,290,22)`，
排除代理 id 后的业务键 MD5 均为 `44b8c33200d9a5beb203410242c91283`，`stable = True`。

`PGPORT=5998`、无预启动数据库、无 `PGPASSWORD` 时 `solution-ref` 输出 **36 passed in 3.82s**，
见 [evidence/pg-selfstart-5998.txt](evidence/pg-selfstart-5998.txt)。

## 5. verifier 一致性

`pytest.ini`、`verifier/support.py`、`verifier/pgruntime.py`、`verifier/run.py` 与四个 `test_*.py`
在十一个分支的 blob SHA-256 逐文件相同，见 [evidence/verifier-hashes.txt](evidence/verifier-hashes.txt)。
`verifier/DESIGN.md` 与 `verifier/measure.py` 只在审查 `main`/`review-p18956` 树中，不参与 `pytest` 收集；
候选仓库的 verifier 不含 DESIGN.md。候选仓库 `verifier/test_performance.py` 与审查包逐字节一致，
见 [evidence/candidate-verifier-hash.txt](evidence/candidate-verifier-hash.txt)（match=True）。

## 6. 补丁通道

- `solution/optimize.patch`：`main` → `solution-ref`；
- `alt/fix.patch`：`main` → `alt-ref`；
- `evidence/evasion/evade-1.patch` … `evade-7.patch`：七个规避样本；
- `sum-space-ref` 为正确等价变体，在 `solution-ref` 代码上只把 SQL 中 `SUM(` 改成 `SUM (`。

在 `main` 上 `git apply --check` 全部 exit 0。重新生成命令：
`git diff --no-color --output=<目标> main..<分支> -- ledger/api.py ledger/models.py ledger/migrations`。

## 7. 公开可访问性与全新 clone

两个公开仓库，边界不同：

- 候选初始 workspace：`https://github.com/vivo21/p18956-ledgerlens-candidate`，默认分支 `main`，
  HEAD `bae996ceaf2e529e3915b3aa0eb2851f79912c8d`，33 个文件，远程只有 `main`。
  匿名克隆后 `run.ps1` 基线 **9 failed, 27 passed in 18.37s**，见
  [candidate-clone-baseline.txt](evidence/candidate-clone-baseline.txt)、
  [candidate-repo-refs.txt](evidence/candidate-repo-refs.txt)、
  [candidate-ls-files.txt](evidence/candidate-ls-files.txt)、
  [candidate-leak-scan.txt](evidence/candidate-leak-scan.txt)。
- 客户/审查题包：`https://github.com/vivo21/p18956-ledgerlens-performance`，默认分支
  `review-p18956`，远程没有 `refs/heads/main`；包含参考解、规避样本、verifier 与证据。
  它不作为候选交付；候选只拿 `p18956-ledgerlens-candidate`。

仓库中的 `evidence/clone-*.txt` 是第 3 轮 commit `a73b537eba92f9a40d6ff824379edc98fede09a0`
的历史克隆记录；候选仓库核验见 `evidence/candidate-*`。最终公开审查 HEAD 的 clone 结果由
工作台任务目录的 `selfcheck.md` 记录。

## 8. 结论边界

- 通过证据只覆盖本机 PostgreSQL 17.6、Python 3.10.11 与公开仓库中的最终代码；
- D-D 已按审查要求修复并复跑，仍等待下一轮独立审查结论；
- 前一轮人工复核确认（绑定 `da7c6ba`）已因独立审查未通过失效；本次 verifier 变更后，新一轮
  `human-review.json`（mode=human）已写入，等待工作台用户确认；未确认前不声称完成；
- 本轮未向平台 POST solution，未推送远程 main；
- 毫秒只作参考，不作通过条件；
- 所有合成数据、依赖与许可证依据见 [SOURCES.md](SOURCES.md)。
