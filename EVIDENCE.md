# EVIDENCE — 逐项实测账本（第 6 轮）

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
| 第 5 轮集合聚合断言要求 invoice 金额 SUM + evade-7 | `a99f8a047a6d776c7a41bb30a604dd96f11c0070` |
| 第 6 轮要求 payment/refund 金额 SUM 与禁止行级取回 | `8bd2c9bdb1561e047234802ad16b6b8cd655f5bd`、`fab0b6ee93af647d7b445661f5cdd5337c8972c7` |
| 候选初始 workspace 仓库 | `0e7f24037b6981fb34881695ddffb1d78264be16` @ `vivo21/p18956-ledgerlens-candidate`（历史：`bae996c`、`65e5dae`） |
| 十二分支矩阵、SQL 量测、静态检查的 main 生成树 | `fab0b6ee93af647d7b445661f5cdd5337c8972c7` |
| `solution-ref` | `cc4cb9f3d0b5603bf2dfc85f75264582a82ed75b` |
| `alt-ref` | `accff4d19f61b6653ec31f9f47492bd190d3778c` |
| `sum-space-ref`（`SUM (` 合法空白变体） | `38acc9cb2c1e6843ab88181390365a44ab5cd92c` |
| `evade-1` | `784945b0996e4172f35c3a256adc6c2a07ca29d0` |
| `evade-2` | `868ea98175944f92d97945e4b60c37181f3fc163` |
| `evade-3` | `fffa83a3634f8a18d44134517d7bbbdbc0d5e191` |
| `evade-4`（MIN 代替 SUM） | `15d59d8aa64f116db0e65ee107fc8d9932e05c17` |
| `evade-5`（status 过滤 N+1） | `5b07dd95892e1e52c83390f51cb25781399c32b8` |
| `evade-6`（并列按 id DESC） | `567705b01f3168258d06a3696dfd691a9108ad31` |
| `evade-7`（COUNT + Python 全量求和） | `0f38a6344ef3cefc20f903483e60441cf659e79d` |
| `evade-8`（SQL SUM(total_cents) + Python paid/refunded/aging） | `8dfe6fe66fcfe8556d74f392f3f017ca845274d0` |
| 最终公开审查 HEAD | 远程 `review-p18956` 与 `delivery.json` 的 `commit_sha`；末次文档/证据提交不改代码树 |

`main` 只本地存在，审查仓库远程没有 `refs/heads/main`。审查默认分支是 `review-p18956`，客户/审查方不应 checkout `main`。
**候选交付边界**：候选只拿独立仓库 `vivo21/p18956-ledgerlens-candidate`（见 §7）；本仓库是客户/审查题包，不提供给候选。

## 1. 十二分支最终判分

命令统一为：`python verifier/run.py`。它先用 `verifier/pgruntime.py` 在本机 PostgreSQL 17 的
`initdb`/`pg_ctl` 上启动一个临时隔离集群（随机口令，命令结束停止），再执行
`pytest -p no:cacheprovider --create-db -vv --tb=short`。`--create-db` 每次删除重建测试库。

| 分支 | 完整 commit | 结果 | 原始输出 |
|---|---|---|---|
| `main` | `fab0b6ee93af647d7b445661f5cdd5337c8972c7` | 9 失败 / 27 通过，exit 1（共 36） | [verifier-main.txt](evidence/verifier-main.txt) |
| `solution-ref` | `cc4cb9f3d0b5603bf2dfc85f75264582a82ed75b` | 36 通过，exit 0 | [verifier-solution-ref.txt](evidence/verifier-solution-ref.txt) |
| `alt-ref` | `accff4d19f61b6653ec31f9f47492bd190d3778c` | 36 通过，exit 0 | [verifier-alt-ref.txt](evidence/verifier-alt-ref.txt) |
| `sum-space-ref` | `38acc9cb2c1e6843ab88181390365a44ab5cd92c` | 36 通过，exit 0 | [verifier-sum-space-ref.txt](evidence/verifier-sum-space-ref.txt) |
| `evade-1` | `784945b0996e4172f35c3a256adc6c2a07ca29d0` | 2 失败 / 34 通过，exit 1 | [verifier-evade-1.txt](evidence/verifier-evade-1.txt) |
| `evade-2` | `868ea98175944f92d97945e4b60c37181f3fc163` | 2 失败 / 34 通过，exit 1 | [verifier-evade-2.txt](evidence/verifier-evade-2.txt) |
| `evade-3` | `fffa83a3634f8a18d44134517d7bbbdbc0d5e191` | 3 失败 / 33 通过，exit 1 | [verifier-evade-3.txt](evidence/verifier-evade-3.txt) |
| `evade-4` | `15d59d8aa64f116db0e65ee107fc8d9932e05c17` | 4 失败 / 32 通过，exit 1 | [verifier-evade-4.txt](evidence/verifier-evade-4.txt) |
| `evade-5` | `5b07dd95892e1e52c83390f51cb25781399c32b8` | 1 失败 / 35 通过，exit 1 | [verifier-evade-5.txt](evidence/verifier-evade-5.txt) |
| `evade-6` | `567705b01f3168258d06a3696dfd691a9108ad31` | 1 失败 / 35 通过，exit 1 | [verifier-evade-6.txt](evidence/verifier-evade-6.txt) |
| `evade-7` | `0f38a6344ef3cefc20f903483e60441cf659e79d` | 1 失败 / 35 通过，exit 1 | [verifier-evade-7.txt](evidence/verifier-evade-7.txt) |
| `evade-8` | `8dfe6fe66fcfe8556d74f392f3f017ca845274d0` | 1 失败 / 35 通过，exit 1 | [verifier-evade-8.txt](evidence/verifier-evade-8.txt) |

机器可读汇总：[evidence/verifier-ledger.txt](evidence/verifier-ledger.txt)。

### 1.1 基线失败点（9）

- `test_summary_query_budget_with_six_hundred_invoices`：`1622 not less than or equal to 6`
- `test_summary_uses_set_based_invoice_aggregation`：无对发票/支付/退款金额的 PostgreSQL `SUM`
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

- `evade-1`：`summary query budget`（1622 条）与 `set-based aggregation` 2 红。
- `evade-2`：插入稳定性（OFFSET 导致重复行）与深页计划（`Actual Rows = 601`）2 红。
- `evade-3`：字面搜索 3 红。
- `evade-4`：3 个多笔收款/退款字面求和测试 3 红，另有 `test_summary_uses_set_based_invoice_aggregation`
  （无支付金额 SQL SUM）第 4 红；共 4 failed/32 passed。
- `evade-5`：status 过滤页 42 条 SQL，1 红。
- `evade-6`：top_customers 并列顺序，1 红。
- `evade-7`：COUNT + 全量 rows 回 Python 求和，1 红（集合聚合）。
- `evade-8`：summary 先用 `Invoice.objects.filter(...).aggregate(_billed=Sum("total_cents"))` 让 billed 走 SQL SUM，
  再全量取回有效发票、所有 Payment、所有 Refund 的 values_list 在 Python 累加 paid/refunded、计算 balance/aging/overdue_count/top_customers；
  SQL 共 5 条（<=6），旧断言 36 passed；新断言报 `no SQL statement summed payment amounts in PostgreSQL`，1 failed/35 passed。

## 2. 最新缺陷处置（D-E）

| 项目 | 处置与实测 |
|---|---|
| D-E 高：集合聚合断言只要求任意一条 SQL 含 SUM 金额列，SQL SUM(total_cents) + Python 收款/退款/账龄 36/36 通过 | `verifier/test_performance.py::test_summary_uses_set_based_invoice_aggregation` 扩展为：① `ledger_invoice` 有金额 SQL `SUM`；② `ledger_payment` 有 `\bSUM\s*\([^)]*AMOUNT_CENTS`；③ `ledger_refund` 有同式 `SUM`；④ 不得有 `LEDGER_PAYMENT`/`LEDGER_REFUND` 的 `AMOUNT_CENTS` 行级取回（SQL 无 SUM）；⑤ 不得有 `LEDGER_INVOICE` 的金额列行级取回（SQL 无 SUM）。保留 `SUM (` 空白容忍。新增 `evade-8`（`review-tmp/r5/variant-mixed-sum.patch`）：旧断言下 36 passed（[mixedsum-oldverifier.txt](evidence/mixedsum-oldverifier.txt)），新断言下 1 failed/35 passed（[mixedsum-newverifier.txt](evidence/mixedsum-newverifier.txt)）。`solution-ref`/`alt-ref`/`sum-space-ref` 仍各 36/36；`evade-7` 仍 1 failed/35 passed；`evade-4` 新增第 4 个失败（无支付金额 SQL SUM）。 |

**人工复核状态**：上一轮确认绑定 `7391a5c`。本轮独立审查为 fail（D-E）后，工作台已将该确认置为失效；
本次 verifier 改变后已重新写 `human-review.json`（mode=human）等待新 commit 的用户确认。本轮不声称
已获得新确认，不伪造人工复核或签字。

## 3. SQL 与时间实测

`verifier/measure.py` 在临时集群中创建独立库，迁移、插入规模夹具并调用真实 Django test client。
毫秒是参考值，不作为判分条件；每个分支的 JSON 内写有 `branch` 与 `commit`。

| 分支 | 汇总 SQL（600 张） | 列表首页 SQL | 深页第 12 页 SQL | 汇总参考 ms | 深页 12 页总 ms |
|---|---:|---:|---:|---:|---:|
| `main` | 1622 | 86 | 206 | 931.721 | 1181.373 |
| `solution-ref` | 3 | 2 | 2 | 30.080 | 63.982 |
| `alt-ref` | 2 | 2 | 2 | 29.474 | 22.435 |
| `sum-space-ref` | 3 | 2 | 2 | 30.758 | 67.774 |
| `evade-1` | 1622 | 2 | 2 | 849.305 | 67.024 |
| `evade-2` | 3 | 2 | 2 | 32.527 | 73.824 |
| `evade-3` | 2 | 2 | 2 | 29.936 | 21.873 |
| `evade-4` | 3 | 2 | 2 | 31.185 | 68.068 |
| `evade-5` | 3 | 2 | 2 | 29.921 | 63.133 |
| `evade-6` | 3 | 2 | 2 | 35.675 | 64.986 |
| `evade-7` | 5 | 2 | 2 | 43.448 | 61.075 |
| `evade-8` | 5 | 2 | 2 | 43.513 | 64.093 |

原始 JSON：`evidence/measure-<branch>.json`（十二个文件）。`evade-7`/`evade-8` 的 5 条 SQL 预算本身通过，
证明仅靠 SQL 条数不能失败；它们由集合聚合断言拒绝。

## 4. 静态、兼容性与演示数据稳定性

原始终端输出见 [evidence/static-checks.txt](evidence/static-checks.txt)。十二个分支均：

- `manage.py check` → `System check identified no issues (0 silenced).`
- `manage.py makemigrations --check --dry-run` → `No changes detected`
- `python -m compileall -q ledger ledgerlens verifier` → exit 0

演示种子稳定性见 [evidence/seed-stability.txt](evidence/seed-stability.txt)：
`seed_demo --reset --invoices 300` 连续两次均 exit 0，`counts=(1,5,300,290,22)`，
排除代理 id 后的业务键 MD5 均为 `44b8c33200d9a5beb203410242c91283`，`stable = True`。

## 5. verifier 一致性

`pytest.ini`、`verifier/support.py`、`verifier/pgruntime.py`、`verifier/run.py` 与四个 `test_*.py`
在十二个分支的 blob SHA-256 逐文件相同，见 [evidence/verifier-hashes.txt](evidence/verifier-hashes.txt)。
`verifier/DESIGN.md` 与 `verifier/measure.py` 只在审查 `main`/`review-p18956` 树中，不参与 `pytest` 收集；
候选仓库的 verifier 不含 DESIGN.md。候选仓库 `verifier/test_performance.py` 与审查包逐字节一致，
见 [evidence/candidate-verifier-hash.txt](evidence/candidate-verifier-hash.txt)（match=True）。

## 6. 补丁通道

- `solution/optimize.patch`：`main` → `solution-ref`；
- `alt/fix.patch`：`main` → `alt-ref`；
- `evidence/evasion/evade-1.patch` … `evade-8.patch`：八个规避样本；
- `sum-space-ref` 为正确等价变体，在 `solution-ref` 代码上只把 SQL 中 `SUM(` 改成 `SUM (`。

在 `main` 上 `git apply --check` 全部 exit 0。重新生成命令：
`git diff --no-color --output=<目标> main..<分支> -- ledger/api.py ledger/models.py ledger/migrations`。

## 7. 公开可访问性与全新 clone

两个公开仓库，边界不同：

- 候选初始 workspace：`https://github.com/vivo21/p18956-ledgerlens-candidate`，默认分支 `main`，
  HEAD `0e7f24037b6981fb34881695ddffb1d78264be16`，33 个文件，远程只有 `main`。
  匿名克隆后 `run.ps1` 基线 **9 failed, 27 passed in 26.56s**，见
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
- D-E 已按审查要求修复并复跑，仍等待下一轮独立审查结论；
- 前一轮人工复核确认（绑定 `7391a5c`）已因独立审查未通过失效；本次 verifier 变更后，新一轮
  `human-review.json`（mode=human）已写入，等待工作台用户确认；未确认前不声称完成；
- 本轮未向平台 POST solution，未推送远程 main；
- 毫秒只作参考，不作通过条件；
- 所有合成数据、依赖与许可证依据见 [SOURCES.md](SOURCES.md)。
