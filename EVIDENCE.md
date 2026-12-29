# EVIDENCE — 逐项实测账本

记录时间：2026-12-29（Asia/Shanghai）。
环境、Python/依赖版本、PostgreSQL 服务端版本与许可证读取原文见
[evidence/versions.txt](evidence/versions.txt)。核心版本：
Windows 10.0.26300、Python 3.10.11、Django 5.1.15、psycopg 3.3.11、
pytest 9.2.0、pytest-django 4.11.1、PostgreSQL 17.6。

## 1. 六分支最终判分

每一行都在该分支的真实 commit 上运行：

命令统一为：`python verifier/run.py`（内部执行 `pytest -p no:cacheprovider --create-db -vv --tb=short`）。
`--create-db` 会删除并重建测试库；每次运行从空库迁移，不继承上一个分支的索引或数据。

| 分支 | 完整 commit | 结果 | 原始输出 |
|---|---|---|---|
| `main` | `672b3d81a02ff6214f5069c9ada030a870d398e3`（代码树同 `5c81dd1`，后续只增文档/证据） | 9 失败 / 19 通过，exit 1 | [verifier-main.txt](evidence/verifier-main.txt) |
| `solution-ref` | `661cadb3c42c52ebfc32abe28fccd649824abfb6` | 28 通过，exit 0 | [verifier-solution-ref.txt](evidence/verifier-solution-ref.txt) |
| `alt-ref` | `597c82876972efb45e88230aaebc624b22e217dd` | 28 通过，exit 0 | [verifier-alt-ref.txt](evidence/verifier-alt-ref.txt) |
| `evade-1` | `cc8f7fd184bd820c31495448983d3736405c1163` | 2 失败 / 26 通过，exit 1 | [verifier-evade-1.txt](evidence/verifier-evade-1.txt) |
| `evade-2` | `1b3554debe2459726db20c5a0060a0e62cf36e13` | 2 失败 / 26 通过，exit 1 | [verifier-evade-2.txt](evidence/verifier-evade-2.txt) |
| `evade-3` | `9c955077e936b649abc6d14d30ced0d908869c65` | 2 失败 / 26 通过，exit 1 | [verifier-evade-3.txt](evidence/verifier-evade-3.txt) |

机器可读汇总：[evidence/verifier-ledger.txt](evidence/verifier-ledger.txt)。

### 1.1 基线失败点（9）

- `test_summary_query_budget_with_six_hundred_invoices`：`1622 not less than or equal to 6`
- `test_summary_uses_set_based_invoice_aggregation`：没有任何语句同时引用 `ledger_invoice` 与 `SUM(`
- `test_list_query_budget_with_six_hundred_invoice_workspace`：`86 not less than or equal to 5`
- `test_deep_page_query_count_does_not_grow_with_offset`：`206 not less than or equal to 5`
- `test_deep_page_plan_scans_at_most_sixty_invoice_rows`：`Seq Scan`
- `test_invoice_index_prefixes_exist`：缺两个复合索引
- `test_payment_and_refund_index_prefixes_exist`：缺收款与退款索引
- `test_status_filtered_plan_uses_invoice_index_without_sequential_scan`：计划含 `Sort`
- `test_cursor_page_is_stable_when_a_newer_invoice_is_inserted`：实得 `[5, 10, 4]`，应为 `[10, 4, 12]`

其余 19 例是初始工程本来正确的接口契约、边界、分页遍历与结果，保持绿色；失败点与
[TASK.md](TASK.md) §3 的四组访问模式缺陷一致。

### 1.2 两个正确实现

- `solution-ref`：ORM 子查询算双边余额，PostgreSQL 汇总使用 CTE/双侧聚合；`invoices` 使用
  `select_related` + 相关子查询 + 键集条件；索引名 `inv_ws_due_id_idx` 等。
- `alt-ref`：汇总为单条 CTE + `jsonb_agg` 的 top 5；列表为原生 SQL + `LATERAL`；索引使用
  DESC 列序和 `alt_*` 命名；游标是另一套 JSON 结构。

两者 28/28，证明断言不绑定一种 SQL 写法、索引名、函数名或游标编码。

### 1.3 规避样本的定向失败

- `evade-1` 红：`summary query budget`（1,622 条）、`set-based aggregation`（无汇总 `SUM`）。
  其余 26 例绿，说明只修列表/索引必须被汇总预算抓住。
- `evade-2` 红：插入稳定性（OFFSET 导致重复行）、深页计划（`Actual Rows = 601`）。
  查询条数与正确输出都通过，说明只数 SQL 条数抓不住 OFFSET，必须配合扫描行数与插入稳定性。
- `evade-3` 红：`q=%` 与 `q=_` 字面量搜索（均返回全部 14 行）。全部性能与深页测试通过，
  说明搜索转义不是被性能断言顺带覆盖的。

## 2. SQL 与时间实测

`verifier/measure.py` 在临时库 `ledgerlens_measure` 中迁移、插入规模夹具并调用真实 Django test client。
它只读运行，每个分支的提交号写入 JSON；毫秒是同一台机器的单次参考，不作为判分条件。

| 分支 | 汇总 SQL（600 张） | 列表首页 SQL | 深页第 12 页 SQL | 汇总参考耗时 ms | 深页 12 页总耗时 ms |
|---|---:|---:|---:|---:|---:|
| `main` | 1622 | 86 | 206 | 1018.901 | 1241.002 |
| `solution-ref` | 3 | 2 | 2 | 45.544 | 81.552 |
| `alt-ref` | 2 | 2 | 2 | 50.021 | 30.683 |
| `evade-1` | 1622 | 2 | 2 | 852.832 | 78.575 |
| `evade-2` | 3 | 2 | 2 | 46.008 | 165.679 |
| `evade-3` | 2 | 2 | 2 | 51.016 | 29.999 |

原始 JSON：`evidence/measure-<branch>.json`（六个文件均含 `branch` 与 `commit`）。

### 2.1 访问模式差

- 600 张发票的汇总从 1,622 条降到 3 条（ORM）或 2 条（CTE），即从每张 3 次查询降到固定常数；
- 600 张发票的列表首页从 86 条降到 2 条，列表页不再逐行读取客户/收款/退款；
- 第 12 页（`page_size=50`）从 206 条、全表 `Seq Scan` 4,000 行，降到 2 条、索引扫描 51 行；
  基线计划与第二种 OFFSET 计划的实际扫描分别是 4,000 行和 601 行，两种正确实现均为 51 行；
- 汇总的 `invoice_count`、金额和账龄由独立的字面夹具与 SQL 结果共同核对，未用被测实现的输出生成期望。

## 3. 静态与可启动性检查

原始终端输出见 [evidence/static-checks.txt](evidence/static-checks.txt)，六个分支均为：

- `manage.py check` → `System check identified no issues (0 silenced).`；
- `manage.py makemigrations --check --dry-run` → `No changes detected`；
- `python -m compileall -q ledger ledgerlens verifier` → exit 0。

演示种子稳定性见 [evidence/seed-stability.txt](evidence/seed-stability.txt)：
`seed_demo --reset --invoices 300` 连续两次均 exit 0；两次
`counts=(1,5,300,290,22)`，排除自增代理 id 后的业务键 MD5 均为
`44b8c33200d9a5beb203410242c91283`，`stable = True`。
第一次修复前的 `ProtectedError` 记录在 `SELF-CHECK.md` 的“发现并修复”段，最终文件已不再是旧输出。

## 4. verifier 在六个分支上的一致性

`pytest.ini`、`verifier/support.py`、`verifier/run.py`、四个 `test_*.py` 在六个分支的 blob SHA-256
逐文件相同，汇总见 [evidence/verifier-hashes.txt](evidence/verifier-hashes.txt)。
`verifier/DESIGN.md` 与 `verifier/measure.py` 只在受审 `main`/`review-p18956` 文档树中，
不参与 `pytest` 收集。

## 5. 补丁通道

- `solution/optimize.patch`：`main` → `solution-ref` 的代码补丁；
- `alt/fix.patch`：`main` → `alt-ref`；
- `evidence/evasion/evade-1.patch`、`evade-2.patch`、`evade-3.patch`：三个规避样本的代码补丁。

在 `main` 上 `git apply --check` 全部 exit 0；补丁只改 `ledger/api.py`、`ledger/models.py` 与新增的
`ledger/migrations/0002_*.py`。重新生成命令：

`git diff --no-color --output=<目标> main..<分支> -- ledger/api.py ledger/models.py ledger/migrations`。

## 6. 公开可访问性与全新 clone

公开仓库：`https://github.com/vivo21/p18956-ledgerlens-performance`。
仓库为 public，默认分支设为 `review-p18956`；冻结期间只推送审查分支与变体分支，
远程 `refs/heads/main` 不存在。

匿名 HTTPS 验证（未携带 GitHub token，关闭 credential helper）：

- 远程 ref `refs/heads/review-p18956` 在克隆时为 `8ea9e1731475d48672a0b444c6a024da5e8f2f63`；
- 空目录 clone 成功；在全新 clone 中运行 `run.ps1` 自动创建 `.venv`、安装依赖、建库并完成基线
  28 例：**9 失败 / 19 通过**，原始输出 [clone-baseline.txt](evidence/clone-baseline.txt)；
- 同一 clone 中分别应用五个补丁：`solution/optimize.patch` 与 `alt/fix.patch` 均 **28/28**，
  `evade-1/2/3` 均 **26 通过 / 2 失败**；结果汇总
  [clone-patch-ledger.txt](evidence/clone-patch-ledger.txt)，完整输出
  `evidence/clone-solution.txt`、`clone-alt.txt`、`clone-evade-1.txt`、`clone-evade-2.txt`、
  `clone-evade-3.txt`。
- 在最终文档提交前仅增加文档、清单与证据；代码提交仍为 `5c81dd1` 且所有变体分支 commit
  之上只增加了本次行尾规范化提交，测试文件与命令未变。最终 HEAD 的匿名 clone 复验由工作台
  `selfcheck.md` 记录。

## 7. 结论边界

- 通过证据只覆盖本机 PostgreSQL 17.6、Python 3.10.11 与公开仓库中的最终代码；
- 毫秒只作参考，不作通过条件；
- 执行方自查已经完成，独立工程师/审查代理的签署不在本文件内，工作台独立审查文件为最终依据；
- 所有合成数据、依赖与许可证依据见 [SOURCES.md](SOURCES.md)。
