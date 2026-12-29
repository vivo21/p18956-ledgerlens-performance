# 自查报告（执行方 P3–P5 第 6 轮；R1 冻结前）— p18956 LedgerLens

生成时仓库 HEAD：`fab0b6ee93af647d7b445661f5cdd5337c8972c7`（本报告之后只增补克隆/清单类证据文档）。 本轮没有向平台 `POST solution`，也没有推送交付仓库的远程 `main`。

结论：**执行方第 6 轮修复（D-E）与八道闸门中可自动完成项已完成；人工复核确认因本次修改 verifier 失效，已按工作台流程重新写入 `human-review.json`（mode=human）等待确认；独立审查仍需下一轮出具结论。**

## 0. 候选交付边界（本轮重点）

- **候选只拿**独立公开仓库 https://github.com/vivo21/p18956-ledgerlens-candidate（默认分支 `main`，commit `0e7f24037b6981fb34881695ddffb1d78264be16`）。
- 该仓库只有 33 个文件：`README.md`、`TASK.md`、`LICENSE`、`.gitattributes`、`.gitignore`、`requirements.txt`、`run.ps1`、`run.sh`、`pytest.ini`、`manage.py`、`ledger/`、`ledgerlens/`、`verifier/`（不含 `verifier/DESIGN.md`）。
- 无 `solution/`、`alt/`、`evidence/`、`EVIDENCE.md`、`SELF-CHECK.md`、答案补丁、答案分支表、本机凭据；远程只有 `main` 一个分支。
- 本仓库 `p18956-ledgerlens-performance` 是客户/审查题包，保存参考解、规避样本、verifier 设计与证据，不提供给候选人。

### 0.1 候选仓库匿名 clone 与基线复跑

命令：`git -c credential.helper= clone --depth 1 --branch main https://github.com/vivo21/p18956-ledgerlens-candidate.git <空目录>`；随后在无 `PG*` 环境运行 `run.ps1`。
```text
managed PostgreSQL 17.6 at 127.0.0.1:55565 (temporary, random password, stopped after this command)
============================= test session starts =============================
platform win32 -- Python 3.10.11, pytest-9.2.0, pluggy-1.7.0 -- D:\ClawHunt\.workbuddy\clawhunt-workbench\tasks\p18956\round6-candidate-clone\.venv\Scripts\python.exe
django: version: 5.1.15, settings: ledgerlens.settings (from ini)
rootdir: D:\ClawHunt\.workbuddy\clawhunt-workbench\tasks\p18956\round6-candidate-clone
configfile: pytest.ini
testpaths: verifier
plugins: django-4.11.1
collecting ... collected 36 items

verifier/test_contract.py::SummaryAndListContractTests::test_empty_workspace_has_zero_summary_and_empty_list PASSED [  2%]
verifier/test_contract.py::SummaryAndListContractTests::test_list_first_page_has_contract_order_fields_and_next_cursor PASSED [  5%]
verifier/test_contract.py::SummaryAndListContractTests::test_list_overdue_filter_matches_summary_overdue_count PASSED [  8%]
verifier/test_contract.py::SummaryAndListContractTests::test_list_status_paid_filter_keeps_exact_rows PASSED [ 11%]
verifier/test_contract.py::SummaryAndListContractTests::test_multiple_payments_and_refunds_are_summed_exactly PASSED [ 13%]
verifier/test_contract.py::SummaryAndListContractTests::test_summary_before_any_payment_treats_all_open_balances_as_current PASSED [ 16%]
verifier/test_contract.py::SummaryAndListContractTests::test_summary_matches_literal_expectation_at_mid_period PASSED [ 19%]
verifier/test_contract.py::SummaryAndListContractTests::test_summary_matches_literal_expectation_at_year_end PASSED [ 22%]
verifier/test_contract.py::SummaryAndListContractTests::test_top_customers_ties_break_by_customer_id_ascending PASSED [ 25%]
verifier/test_contract.py::SummaryAndListContractTests::test_utc_cutoff_includes_last_microsecond_and_excludes_next_midnight PASSED [ 27%]
verifier/test_contract.py::SummaryAndListContractTests::test_void_status_with_overdue_true_is_empty_and_false_returns_void_row PASSED [ 30%]
verifier/test_pagination.py::CursorPaginationTests::test_cursor_is_rejected_when_filter_set_changes PASSED [ 33%]
verifier/test_pagination.py::CursorPaginationTests::test_cursor_page_is_stable_when_a_newer_invoice_is_inserted FAILED [ 36%]
verifier/test_pagination.py::CursorPaginationTests::test_cursor_walk_returns_every_row_once_in_contract_order PASSED [ 38%]
verifier/test_pagination.py::CursorPaginationTests::test_filtered_cursor_walk_keeps_open_filter_and_order PASSED [ 41%]
verifier/test_pagination.py::CursorPaginationTests::test_search_backslash_and_mixed_wildcards_are_literal PASSED [ 44%]
verifier/test_pagination.py::CursorPaginationTests::test_search_is_case_insensitive_across_number_and_customer_name PASSED [ 47%]
verifier/test_pagination.py::CursorPaginationTests::test_search_percent_is_treated_as_a_literal_character PASSED [ 50%]
verifier/test_pagination.py::CursorPaginationTests::test_search_underscore_is_treated_as_a_literal_character PASSED [ 52%]
verifier/test_performance.py::AccessPathPerformanceTests::test_deep_page_plan_scans_at_most_sixty_invoice_rows FAILED [ 55%]
verifier/test_performance.py::AccessPathPerformanceTests::test_deep_page_query_count_does_not_grow_with_offset FAILED [ 58%]
verifier/test_performance.py::AccessPathPerformanceTests::test_deep_page_rows_match_independent_database_order PASSED [ 61%]
verifier/test_performance.py::AccessPathPerformanceTests::test_invoice_index_prefixes_exist FAILED [ 63%]
verifier/test_performance.py::AccessPathPerformanceTests::test_list_query_budget_with_six_hundred_invoice_workspace FAILED [ 66%]
verifier/test_performance.py::AccessPathPerformanceTests::test_payment_and_refund_index_prefixes_exist FAILED [ 69%]
verifier/test_performance.py::AccessPathPerformanceTests::test_scale_summary_and_list_use_exact_multi_row_sums PASSED [ 72%]
verifier/test_performance.py::AccessPathPerformanceTests::test_status_filtered_plan_uses_invoice_index_without_sequential_scan FAILED [ 75%]
verifier/test_performance.py::AccessPathPerformanceTests::test_summary_query_budget_with_six_hundred_invoices FAILED [ 77%]
verifier/test_performance.py::AccessPathPerformanceTests::test_summary_uses_set_based_invoice_aggregation FAILED [ 80%]
verifier/test_robustness.py::InputBoundaryTests::test_cursor_rejects_malformed_versions_and_type_tokens PASSED [ 83%]
verifier/test_robustness.py::InputBoundaryTests::test_default_as_of_uses_current_utc_date PASSED [ 86%]
verifier/test_robustness.py::InputBoundaryTests::test_health_endpoint_is_available PASSED [ 88%]
verifier/test_robustness.py::InputBoundaryTests::test_invalid_query_parameters_return_structured_400_errors PASSED [ 91%]
verifier/test_robustness.py::InputBoundaryTests::test_page_size_boundaries_one_and_one_hundred PASSED [ 94%]
verifier/test_robustness.py::InputBoundaryTests::test_query_whitespace_is_trimmed_and_length_hundred_is_accepted PASSED [ 97%]
verifier/test_robustness.py::InputBoundaryTests::test_unknown_workspace_returns_structured_404_for_both_endpoints PASSED [100%]

================================== FAILURES ===================================
_ CursorPaginationTests.test_cursor_page_is_stable_when_a_newer_invoice_is_inserted _
verifier\test_pagination.py:126: in test_cursor_page_is_stable_when_a_newer_invoice_is_inserted
    self.assertEqual(ids, [10, 4, 12])
E   AssertionError: Lists differ: [5, 10, 4] != [10, 4, 12]
E   
E   First differing element 0:
E   5
E   10
E   
E   - [5, 10, 4]
E   + [10, 4, 12]
_ AccessPathPerformanceTests.test_deep_page_plan_scans_at_most_sixty_invoice_rows _
verifier\test_performance.py:154: in test_deep_page_plan_scans_at_most_sixty_invoice_rows
    self.assertNotEqual(node["Node Type"], "Seq Scan", f"seq scan in plan: {root}")
E   AssertionError: 'Seq Scan' == 'Seq Scan' : seq scan in plan: {'Node Type': 'Limit', 'Parallel Aware': False, 'Async Capable': False, 'Startup Cost': 321.5, 'Total Cost': 321.63, 'Plan Rows': 51, 'Plan Width': 68, 'Actual Startup Time': 1.333, 'Actual Total Time': 1.338, 'Actual Rows': 51, 'Actual Loops': 1, 'Shared Hit Blocks': 58, 'Shared Read Blocks': 0, 'Shared Dirtied Blocks': 0, 'Shared Written Blocks': 0, 'Local Hit Blocks': 0, 'Local Read Blocks': 0, 'Local Dirtied Blocks': 0, 'Local Written Blocks': 0, 'Temp Read Blocks': 0, 'Temp Written Blocks': 0, 'Plans': [{'Node Type': 'Sort', 'Parent Relationship': 'Outer', 'Parallel Aware': False, 'Async Capable': False, 'Startup Cost': 320.12, 'Total Cost': 330.12, 'Plan Rows': 4000, 'Plan Width': 68, 'Actual Startup Time': 1.301, 'Actual Total Time': 1.318, 'Actual Rows': 601, 'Actual Loops': 1, 'Sort Key': ['due_on DESC', 'id DESC'], 'Sort Method': 'top-N heapsort', 'Sort Space Used': 182, 'Sort Space Type': 'Memory', 'Shared Hit Blocks': 58, 'Shared Read Blocks': 0, 'Shared Dirtied Blocks': 0, 'Shared Written Blocks': 0, 'Local Hit Blocks': 0, 'Local Read Blocks': 0, 'Local Dirtied Blocks': 0, 'Local Written Blocks': 0, 'Temp Read Blocks': 0, 'Temp Written Blocks': 0, 'Plans': [{'Node Type': 'Seq Scan', 'Parent Relationship': 'Outer', 'Parallel Aware': False, 'Async Capable': False, 'Relation Name': 'ledger_invoice', 'Alias': 'ledger_invoice', 'Startup Cost': 0.0, 'Total Cost': 115.5, 'Plan Rows': 4000, 'Plan Width': 68, 'Actual Startup Time': 0.052, 'Actual Total Time': 0.573, 'Actual Rows': 4000, 'Actual Loops': 1, 'Filter': '(workspace_id = 4)', 'Rows Removed by Filter': 600, 'Shared Hit Blocks': 58, 'Shared Read Blocks': 0, 'Shared Dirtied Blocks': 0, 'Shared Written Blocks': 0, 'Local Hit Blocks': 0, 'Local Read Blocks': 0, 'Local Dirtied Blocks': 0, 'Local Written Blocks': 0, 'Temp Read Blocks': 0, 'Temp Written Blocks': 0}]}]}
_ AccessPathPerformanceTests.test_deep_page_query_count_does_not_grow_with_offset _
verifier\test_performance.py:135: in test_deep_page_query_count_does_not_grow_with_offset
    self.assertLessEqual(
E   AssertionError: 206 not less than or equal to 5 : deep page emitted more than five SQL statements: [206, 206, 206, 206, 206, 206, 206, 206, 206, 206, 206, 206]
________ AccessPathPerformanceTests.test_invoice_index_prefixes_exist _________
verifier\test_performance.py:163: in test_invoice_index_prefixes_exist
    self.assertTrue(
E   AssertionError: False is not true : missing (workspace_id, due_on, id) prefix in [('ledger_invoice_customer_id_0ef025d2', ['customer_id']), ('ledger_invoice_pkey', ['id']), ('ledger_invoice_workspace_id_815a6044', ['workspace_id']), ('uniq_invoice_number_per_workspace', ['workspace_id', 'number'])]
_ AccessPathPerformanceTests.test_list_query_budget_with_six_hundred_invoice_workspace _
verifier\test_performance.py:115: in test_list_query_budget_with_six_hundred_invoice_workspace
    self.assertLessEqual(
E   AssertionError: 86 not less than or equal to 5 : invoice page emitted 86 SQL statements
___ AccessPathPerformanceTests.test_payment_and_refund_index_prefixes_exist ___
verifier\test_performance.py:177: in test_payment_and_refund_index_prefixes_exist
    self.assertTrue(
E   AssertionError: False is not true : missing (invoice_id, paid_at) prefix in [('ledger_payment_invoice_id_9c248046', ['invoice_id']), ('ledger_payment_pkey', ['id'])]
_ AccessPathPerformanceTests.test_status_filtered_plan_uses_invoice_index_without_sequential_scan _
verifier\test_performance.py:194: in test_status_filtered_plan_uses_invoice_index_without_sequential_scan
    self.assertLessEqual(
E   AssertionError: 86 not less than or equal to 5 : status-filtered list emitted 86 SQL statements
_ AccessPathPerformanceTests.test_summary_query_budget_with_six_hundred_invoices _
verifier\test_performance.py:33: in test_summary_query_budget_with_six_hundred_invoices
    self.assertLessEqual(
E   AssertionError: 1622 not less than or equal to 6 : summary emitted 1622 SQL statements
_ AccessPathPerformanceTests.test_summary_uses_set_based_invoice_aggregation __
verifier\test_performance.py:61: in test_summary_uses_set_based_invoice_aggregation
    self.assertTrue(
E   AssertionError: [] is not true : no SQL statement summed invoice amounts in PostgreSQL (COUNT-only or Python-side totals are not accepted)
=========================== short test summary info ===========================
FAILED verifier/test_pagination.py::CursorPaginationTests::test_cursor_page_is_stable_when_a_newer_invoice_is_inserted - AssertionError: Lists differ: [5, 10, 4] != [10, 4, 12]

First differing element 0:
5
10

- [5, 10, 4]
+ [10, 4, 12]
FAILED verifier/test_performance.py::AccessPathPerformanceTests::test_deep_page_plan_scans_at_most_sixty_invoice_rows - AssertionError: 'Seq Scan' == 'Seq Scan' : seq scan in plan: {'Node Type': 'Limit', 'Parallel Aware': False, 'Async Capable': False, 'Startup Cost': 321.5, 'Total Cost': 321.63, 'Plan Rows': 51, 'Plan Width': 68, 'Actual Startup Time': 1.333, 'Actual Total Time': 1.338, 'Actual Rows': 51, 'Actual Loops': 1, 'Shared Hit Blocks': 58, 'Shared Read Blocks': 0, 'Shared Dirtied Blocks': 0, 'Shared Written Blocks': 0, 'Local Hit Blocks': 0, 'Local Read Blocks': 0, 'Local Dirtied Blocks': 0, 'Local Written Blocks': 0, 'Temp Read Blocks': 0, 'Temp Written Blocks': 0, 'Plans': [{'Node Type': 'Sort', 'Parent Relationship': 'Outer', 'Parallel Aware': False, 'Async Capable': False, 'Startup Cost': 320.12, 'Total Cost': 330.12, 'Plan Rows': 4000, 'Plan Width': 68, 'Actual Startup Time': 1.301, 'Actual Total Time': 1.318, 'Actual Rows': 601, 'Actual Loops': 1, 'Sort Key': ['due_on DESC', 'id DESC'], 'Sort Method': 'top-N heapsort', 'Sort Space Used': 182, 'Sort Space Type': 'Memory', 'Shared Hit Blocks': 58, 'Shared Read Blocks': 0, 'Shared Dirtied Blocks': 0, 'Shared Written Blocks': 0, 'Local Hit Blocks': 0, 'Local Read Blocks': 0, 'Local Dirtied Blocks': 0, 'Local Written Blocks': 0, 'Temp Read Blocks': 0, 'Temp Written Blocks': 0, 'Plans': [{'Node Type': 'Seq Scan', 'Parent Relationship': 'Outer', 'Parallel Aware': False, 'Async Capable': False, 'Relation Name': 'ledger_invoice', 'Alias': 'ledger_invoice', 'Startup Cost': 0.0, 'Total Cost': 115.5, 'Plan Rows': 4000, 'Plan Width': 68, 'Actual Startup Time': 0.052, 'Actual Total Time': 0.573, 'Actual Rows': 4000, 'Actual Loops': 1, 'Filter': '(workspace_id = 4)', 'Rows Removed by Filter': 600, 'Shared Hit Blocks': 58, 'Shared Read Blocks': 0, 'Shared Dirtied Blocks': 0, 'Shared Written Blocks': 0, 'Local Hit Blocks': 0, 'Local Read Blocks': 0, 'Local Dirtied Blocks': 0, 'Local Written Blocks': 0, 'Temp Read Blocks': 0, 'Temp Written Blocks': 0}]}]}
FAILED verifier/test_performance.py::AccessPathPerformanceTests::test_deep_page_query_count_does_not_grow_with_offset - AssertionError: 206 not less than or equal to 5 : deep page emitted more than five SQL statements: [206, 206, 206, 206, 206, 206, 206, 206, 206, 206, 206, 206]
FAILED verifier/test_performance.py::AccessPathPerformanceTests::test_invoice_index_prefixes_exist - AssertionError: False is not true : missing (workspace_id, due_on, id) prefix in [('ledger_invoice_customer_id_0ef025d2', ['customer_id']), ('ledger_invoice_pkey', ['id']), ('ledger_invoice_workspace_id_815a6044', ['workspace_id']), ('uniq_invoice_number_per_workspace', ['workspace_id', 'number'])]
FAILED verifier/test_performance.py::AccessPathPerformanceTests::test_list_query_budget_with_six_hundred_invoice_workspace - AssertionError: 86 not less than or equal to 5 : invoice page emitted 86 SQL statements
FAILED verifier/test_performance.py::AccessPathPerformanceTests::test_payment_and_refund_index_prefixes_exist - AssertionError: False is not true : missing (invoice_id, paid_at) prefix in [('ledger_payment_invoice_id_9c248046', ['invoice_id']), ('ledger_payment_pkey', ['id'])]
FAILED verifier/test_performance.py::AccessPathPerformanceTests::test_status_filtered_plan_uses_invoice_index_without_sequential_scan - AssertionError: 86 not less than or equal to 5 : status-filtered list emitted 86 SQL statements
FAILED verifier/test_performance.py::AccessPathPerformanceTests::test_summary_query_budget_with_six_hundred_invoices - AssertionError: 1622 not less than or equal to 6 : summary emitted 1622 SQL statements
FAILED verifier/test_performance.py::AccessPathPerformanceTests::test_summary_uses_set_based_invoice_aggregation - AssertionError: [] is not true : no SQL statement summed invoice amounts in PostgreSQL (COUNT-only or Python-side totals are not accepted)
======================== 9 failed, 27 passed in 26.56s ========================
```

候选仓库 refs 与文件清单：

```text
Candidate repository: https://github.com/vivo21/p18956-ledgerlens-candidate
Anonymous clone command: git -c credential.helper= clone --depth 1 --branch main https://github.com/vivo21/p18956-ledgerlens-candidate.git <dir>
clone HEAD: 0e7f24037b6981fb34881695ddffb1d78264be16
git ls-remote --heads origin:
0e7f24037b6981fb34881695ddffb1d78264be16	refs/heads/main
git branch -a in clone:
* main
  remotes/origin/main
git ls-files count: 33
git ls-files:
.gitattributes
.gitignore
LICENSE
README.md
TASK.md
ledger/__init__.py
ledger/api.py
ledger/apps.py
ledger/management/__init__.py
ledger/management/commands/__init__.py
ledger/management/commands/seed_demo.py
ledger/migrations/0001_initial.py
ledger/migrations/__init__.py
ledger/models.py
ledger/urls.py
ledgerlens/__init__.py
ledgerlens/settings.py
ledgerlens/urls.py
ledgerlens/wsgi.py
manage.py
pytest.ini
requirements.txt
run.ps1
run.sh
verifier/__init__.py
verifier/measure.py
verifier/pgruntime.py
verifier/run.py
verifier/support.py
verifier/test_contract.py
verifier/test_pagination.py
verifier/test_performance.py
verifier/test_robustness.py
```

候选仓库泄漏扫描：

```text
Candidate leak scan of working tree files (excluding .git and .venv)
tokens: solution/optimize.patch, alt/fix.patch, evidence/evasion, solution-ref, alt-ref, evade-, EVIDENCE.md, SELF-CHECK.md, C:\Users\Hzj, clawhunt
hits: none
```

## 1. 缺陷逐条处置（D-A 历史、D-B、D-C、D-D、D-E）

| 缺陷 | 处置 | 可复现证据 |
|---|---|---|
| D-A 高：AC3 工程师独立设计复核没有人工复核交接 | 前一轮工作台用户确认绑定 `da7c6ba`，随后因 D-D 独立审查 fail 失效；工作台于 2026-12-29T14:08:47.095Z 对 `7391a5c` 的确认也因本轮 D-E 独立审查 fail 失效（`human-review-confirmation.json` 变为 `confirmed=false`）。修复 D-E 改变了 verifier，已重新写 `human-review.json`/`human-review.md`（mode=human），等待新 commit 的用户确认 | 任务目录 `human-review.json`、`human-review.md`、`human-review-confirmation.json`；本轮不声称已重新确认，不伪造签字 |
| D-B 高：初始 workspace 与答案混在同一公开默认分支/仓库 | 独立公开仓库 `vivo21/p18956-ledgerlens-candidate`（`main` @ `0e7f24037b6981fb34881695ddffb1d78264be16`，由 `65e5dae`/`bae996c` 同步 verifier 后得到），候选只含 33 个做题文件；审查仓库保留参考解/证据并标注不提供给候选 | 匿名 clone：基线 9 failed/27 passed，exit 1；远程仅 `main`；无答案补丁/分支/证据/凭证，见 `evidence/candidate-*` |
| D-C 中：`SUM(` 字面断言误杀合法 `SUM (` SQL | 允许函数名与括号间空白；后续 D-D/D-E 收紧为金额 SQL 聚合要求，正确空白变体 `sum-space-ref` 仍 36/36 | 历史 `sum-space-ref` 修复前 1 failed/35 passed、修复后 36 passed；当前 `solution-ref`/`alt-ref`/`sum-space-ref` 均 36/36 |
| D-D 高：集合聚合断言过宽，COUNT + Python 全量求和 36/36 通过 | 要求 `ledger_invoice` 金额 SUM，新增 `evade-7`（COUNT 后全量取回三表在 Python 求和） | 旧断言下 evade-7 36 passed（`evidence/pythonsum-oldverifier.txt`）；新断言下 1 failed/35 passed（`evidence/pythonsum-newverifier.txt`） |
| D-E 高：只检查任意一条 SQL 的 SUM 金额列，SQL SUM(total_cents) + Python 收款/退款/账龄 36/36 通过 | 断言扩展为要求 `ledger_payment` 与 `ledger_refund` 各有 `\bSUM\s*\([^)]*AMOUNT_CENTS`，并禁止 payment/refund/invoice 的金额列在无 SQL SUM 的情况下行级取回；新增 `evade-8`（受审 `variant-mixed-sum.patch`） | **旧断言下 evade-8 36 passed**（`evidence/mixedsum-oldverifier.txt`）；**新断言下 1 failed/35 passed**（`evidence/mixedsum-newverifier.txt`）；solution-ref/alt-ref/sum-space-ref 各 36/36；evade-7 仍 1 failed/35 passed；evade-4 因支付金额无 SUM 变为 4 failed/32 passed |

第 3 轮 D7/D8/D9 与第 1 轮 D1/D2/D3/D5/D6 的修复继续保留：status 过滤页 ≤5 条 SQL、top_customers 并列按 customer_id ASC、PostgreSQL 自启动、多笔求和、游标语义、无明文默认口令、content_gate 的 `key_check` 语义均仍有效。低风险观察项 content_gate 读取带 BOM 的 env 已改用 `utf-8-sig` 并实测 checked。

## 2. 八道闸门结论

| 闸门 | 结论 | 证据 |
|---|---|---|
| 4.1 内容与规格 | 通过 | TASK §2–§3 与 36 例逐条对应；集合聚合断言要求金额 SQL SUM，容忍合法空白，不把 COUNT/AVG/MIN/MAX/FILTER 当金额聚合 |
| 4.2 交付物逐项对照 | 通过 | 候选 workspace 独立仓库；审查包含两套参考实现 + sum-space-ref、verifier、来源/授权、证据 |
| 4.3 证据覆盖 | 适用范围内通过 | 后端题无界面控件；接口契约、错误、空态、多笔/多日期、超长/非法参数、并发插入游标、性能计划与 SQL 预算由 36 例覆盖 |
| 4.4 测试有效性 | 通过 | 基线 9 红；evade-1/2 各 2 红；evade-3 3 红；evade-4 4 红；evade-5/6/7/8 各 1 红；三套正确实现 36/36；evade-7 旧断言 36 通过、新断言 1 红；evade-8 旧断言 36 通过、新断言 1 红 |
| 4.5 真实输入验证 | 通过（自建题包口径） | 20 张小型夹具 + 4,600 行规模夹具、独立 PostgreSQL oracle；不借第三方语料，边界见 §8 |
| 4.6 仓库与可访问性 | 候选仓库通过；审查仓库待最终 clone | 候选仓库匿名 clone、refs、泄漏扫描与基线复跑见 §0；审查仓库默认 `review-p18956`、无远程 main |
| 4.7 自述一致性 | 通过 | README/TASK/EVIDENCE 的 36 例、失败数、版本、分支 SHA 回读 `evidence/verifier-*.txt`、`measure-*.json`、`versions.txt` |
| 4.8 经济动作 | 通过（待宿主动作） | deadline、escrow、delivery_channel、rework 上限已确认；净收益与分享提醒见 §7；知识包未擅发 |
| 人工复核（AC3） | **需重新确认** | 对 `7391a5c` 的确认因本轮 D-E 审查 fail 失效；已重新写 `human-review.json` mode=human，等待新 commit 用户确认，未确认前不声称完成 |

## 3. 十二分支最终判分（§4.4 / §4.7）

执行命令（每个分支都在真实 checkout 上）：

```text
git checkout <branch>
python verifier/run.py 2>&1 | tee <branch-output.txt>
```

`run.py` 先用 `verifier/pgruntime.py` 启动隔离 PostgreSQL 17，再执行 `pytest -p no:cacheprovider --create-db -vv --tb=short`。
| 分支 | commit | 结果 |
|---|---|---|
| `main` | `fab0b6ee93af647d7b445661f5cdd5337c8972c7` | 9 failed / 27 passed |
| `solution-ref` | `cc4cb9f3d0b5603bf2dfc85f75264582a82ed75b` | 36 passed |
| `alt-ref` | `accff4d19f61b6653ec31f9f47492bd190d3778c` | 36 passed |
| `sum-space-ref` | `38acc9cb2c1e6843ab88181390365a44ab5cd92c` | 36 passed |
| `evade-1` | `784945b0996e4172f35c3a256adc6c2a07ca29d0` | 2 failed / 34 passed |
| `evade-2` | `868ea98175944f92d97945e4b60c37181f3fc163` | 2 failed / 34 passed |
| `evade-3` | `fffa83a3634f8a18d44134517d7bbbdbc0d5e191` | 3 failed / 33 passed |
| `evade-4` | `15d59d8aa64f116db0e65ee107fc8d9932e05c17` | 3 failed / 33 passed |
| `evade-5` | `5b07dd95892e1e52c83390f51cb25781399c32b8` | 1 failed / 35 passed |
| `evade-6` | `567705b01f3168258d06a3696dfd691a9108ad31` | 1 failed / 35 passed |
| `evade-7` | `0f38a6344ef3cefc20f903483e60441cf659e79d` | 1 failed / 35 passed |
| `evade-8` | `8dfe6fe66fcfe8556d74f392f3f017ca845274d0` | 1 failed / 35 passed |

机器可读汇总：

```text
main	fab0b6ee93af647d7b445661f5cdd5337c8972c7	exit=1	======================== 9 failed, 27 passed in 17.16s ========================
solution-ref	cc4cb9f3d0b5603bf2dfc85f75264582a82ed75b	exit=0	============================= 36 passed in 3.64s ==============================
alt-ref	accff4d19f61b6653ec31f9f47492bd190d3778c	exit=0	============================= 36 passed in 2.98s ==============================
sum-space-ref	38acc9cb2c1e6843ab88181390365a44ab5cd92c	exit=0	============================= 36 passed in 3.54s ==============================
evade-1	784945b0996e4172f35c3a256adc6c2a07ca29d0	exit=1	======================== 2 failed, 34 passed in 6.59s =========================
evade-2	868ea98175944f92d97945e4b60c37181f3fc163	exit=1	======================== 2 failed, 34 passed in 4.58s =========================
evade-3	fffa83a3634f8a18d44134517d7bbbdbc0d5e191	exit=1	======================== 3 failed, 33 passed in 3.14s =========================
evade-4	15d59d8aa64f116db0e65ee107fc8d9932e05c17	exit=1	======================== 4 failed, 32 passed in 3.33s =========================
evade-5	5b07dd95892e1e52c83390f51cb25781399c32b8	exit=1	======================== 1 failed, 35 passed in 3.76s =========================
evade-6	567705b01f3168258d06a3696dfd691a9108ad31	exit=1	======================== 1 failed, 35 passed in 3.29s =========================
evade-7	0f38a6344ef3cefc20f903483e60441cf659e79d	exit=1	======================== 1 failed, 35 passed in 3.68s =========================
evade-8	8dfe6fe66fcfe8556d74f392f3f017ca845274d0	exit=1	======================== 1 failed, 35 passed in 3.86s =========================
```

### 3.main 原始输出（全文）

```text
managed PostgreSQL 17.6 at 127.0.0.1:60595 (temporary, random password, stopped after this command)
============================= test session starts =============================
platform win32 -- Python 3.10.11, pytest-9.2.0, pluggy-1.7.0 -- D:\ClawHunt\deliverables\p18956-ledgerlens-performance\.venv\Scripts\python.exe
django: version: 5.1.15, settings: ledgerlens.settings (from ini)
rootdir: D:\ClawHunt\deliverables\p18956-ledgerlens-performance
configfile: pytest.ini
testpaths: verifier
plugins: django-4.11.1
collecting ... collected 36 items

verifier/test_contract.py::SummaryAndListContractTests::test_empty_workspace_has_zero_summary_and_empty_list PASSED [  2%]
verifier/test_contract.py::SummaryAndListContractTests::test_list_first_page_has_contract_order_fields_and_next_cursor PASSED [  5%]
verifier/test_contract.py::SummaryAndListContractTests::test_list_overdue_filter_matches_summary_overdue_count PASSED [  8%]
verifier/test_contract.py::SummaryAndListContractTests::test_list_status_paid_filter_keeps_exact_rows PASSED [ 11%]
verifier/test_contract.py::SummaryAndListContractTests::test_multiple_payments_and_refunds_are_summed_exactly PASSED [ 13%]
verifier/test_contract.py::SummaryAndListContractTests::test_summary_before_any_payment_treats_all_open_balances_as_current PASSED [ 16%]
verifier/test_contract.py::SummaryAndListContractTests::test_summary_matches_literal_expectation_at_mid_period PASSED [ 19%]
verifier/test_contract.py::SummaryAndListContractTests::test_summary_matches_literal_expectation_at_year_end PASSED [ 22%]
verifier/test_contract.py::SummaryAndListContractTests::test_top_customers_ties_break_by_customer_id_ascending PASSED [ 25%]
verifier/test_contract.py::SummaryAndListContractTests::test_utc_cutoff_includes_last_microsecond_and_excludes_next_midnight PASSED [ 27%]
verifier/test_contract.py::SummaryAndListContractTests::test_void_status_with_overdue_true_is_empty_and_false_returns_void_row PASSED [ 30%]
verifier/test_pagination.py::CursorPaginationTests::test_cursor_is_rejected_when_filter_set_changes PASSED [ 33%]
verifier/test_pagination.py::CursorPaginationTests::test_cursor_page_is_stable_when_a_newer_invoice_is_inserted FAILED [ 36%]
verifier/test_pagination.py::CursorPaginationTests::test_cursor_walk_returns_every_row_once_in_contract_order PASSED [ 38%]
verifier/test_pagination.py::CursorPaginationTests::test_filtered_cursor_walk_keeps_open_filter_and_order PASSED [ 41%]
verifier/test_pagination.py::CursorPaginationTests::test_search_backslash_and_mixed_wildcards_are_literal PASSED [ 44%]
verifier/test_pagination.py::CursorPaginationTests::test_search_is_case_insensitive_across_number_and_customer_name PASSED [ 47%]
verifier/test_pagination.py::CursorPaginationTests::test_search_percent_is_treated_as_a_literal_character PASSED [ 50%]
verifier/test_pagination.py::CursorPaginationTests::test_search_underscore_is_treated_as_a_literal_character PASSED [ 52%]
verifier/test_performance.py::AccessPathPerformanceTests::test_deep_page_plan_scans_at_most_sixty_invoice_rows FAILED [ 55%]
verifier/test_performance.py::AccessPathPerformanceTests::test_deep_page_query_count_does_not_grow_with_offset FAILED [ 58%]
verifier/test_performance.py::AccessPathPerformanceTests::test_deep_page_rows_match_independent_database_order PASSED [ 61%]
verifier/test_performance.py::AccessPathPerformanceTests::test_invoice_index_prefixes_exist FAILED [ 63%]
verifier/test_performance.py::AccessPathPerformanceTests::test_list_query_budget_with_six_hundred_invoice_workspace FAILED [ 66%]
verifier/test_performance.py::AccessPathPerformanceTests::test_payment_and_refund_index_prefixes_exist FAILED [ 69%]
verifier/test_performance.py::AccessPathPerformanceTests::test_scale_summary_and_list_use_exact_multi_row_sums PASSED [ 72%]
verifier/test_performance.py::AccessPathPerformanceTests::test_status_filtered_plan_uses_invoice_index_without_sequential_scan FAILED [ 75%]
verifier/test_performance.py::AccessPathPerformanceTests::test_summary_query_budget_with_six_hundred_invoices FAILED [ 77%]
verifier/test_performance.py::AccessPathPerformanceTests::test_summary_uses_set_based_invoice_aggregation FAILED [ 80%]
verifier/test_robustness.py::InputBoundaryTests::test_cursor_rejects_malformed_versions_and_type_tokens PASSED [ 83%]
verifier/test_robustness.py::InputBoundaryTests::test_default_as_of_uses_current_utc_date PASSED [ 86%]
verifier/test_robustness.py::InputBoundaryTests::test_health_endpoint_is_available PASSED [ 88%]
verifier/test_robustness.py::InputBoundaryTests::test_invalid_query_parameters_return_structured_400_errors PASSED [ 91%]
verifier/test_robustness.py::InputBoundaryTests::test_page_size_boundaries_one_and_one_hundred PASSED [ 94%]
verifier/test_robustness.py::InputBoundaryTests::test_query_whitespace_is_trimmed_and_length_hundred_is_accepted PASSED [ 97%]
verifier/test_robustness.py::InputBoundaryTests::test_unknown_workspace_returns_structured_404_for_both_endpoints PASSED [100%]

================================== FAILURES ===================================
_ CursorPaginationTests.test_cursor_page_is_stable_when_a_newer_invoice_is_inserted _
verifier\test_pagination.py:126: in test_cursor_page_is_stable_when_a_newer_invoice_is_inserted
    self.assertEqual(ids, [10, 4, 12])
E   AssertionError: Lists differ: [5, 10, 4] != [10, 4, 12]
E   
E   First differing element 0:
E   5
E   10
E   
E   - [5, 10, 4]
E   + [10, 4, 12]
_ AccessPathPerformanceTests.test_deep_page_plan_scans_at_most_sixty_invoice_rows _
verifier\test_performance.py:154: in test_deep_page_plan_scans_at_most_sixty_invoice_rows
    self.assertNotEqual(node["Node Type"], "Seq Scan", f"seq scan in plan: {root}")
E   AssertionError: 'Seq Scan' == 'Seq Scan' : seq scan in plan: {'Node Type': 'Limit', 'Parallel Aware': False, 'Async Capable': False, 'Startup Cost': 321.5, 'Total Cost': 321.63, 'Plan Rows': 51, 'Plan Width': 68, 'Actual Startup Time': 1.331, 'Actual Total Time': 1.335, 'Actual Rows': 51, 'Actual Loops': 1, 'Shared Hit Blocks': 58, 'Shared Read Blocks': 0, 'Shared Dirtied Blocks': 0, 'Shared Written Blocks': 0, 'Local Hit Blocks': 0, 'Local Read Blocks': 0, 'Local Dirtied Blocks': 0, 'Local Written Blocks': 0, 'Temp Read Blocks': 0, 'Temp Written Blocks': 0, 'Plans': [{'Node Type': 'Sort', 'Parent Relationship': 'Outer', 'Parallel Aware': False, 'Async Capable': False, 'Startup Cost': 320.12, 'Total Cost': 330.12, 'Plan Rows': 4000, 'Plan Width': 68, 'Actual Startup Time': 1.303, 'Actual Total Time': 1.319, 'Actual Rows': 601, 'Actual Loops': 1, 'Sort Key': ['due_on DESC', 'id DESC'], 'Sort Method': 'top-N heapsort', 'Sort Space Used': 182, 'Sort Space Type': 'Memory', 'Shared Hit Blocks': 58, 'Shared Read Blocks': 0, 'Shared Dirtied Blocks': 0, 'Shared Written Blocks': 0, 'Local Hit Blocks': 0, 'Local Read Blocks': 0, 'Local Dirtied Blocks': 0, 'Local Written Blocks': 0, 'Temp Read Blocks': 0, 'Temp Written Blocks': 0, 'Plans': [{'Node Type': 'Seq Scan', 'Parent Relationship': 'Outer', 'Parallel Aware': False, 'Async Capable': False, 'Relation Name': 'ledger_invoice', 'Alias': 'ledger_invoice', 'Startup Cost': 0.0, 'Total Cost': 115.5, 'Plan Rows': 4000, 'Plan Width': 68, 'Actual Startup Time': 0.053, 'Actual Total Time': 0.576, 'Actual Rows': 4000, 'Actual Loops': 1, 'Filter': '(workspace_id = 4)', 'Rows Removed by Filter': 600, 'Shared Hit Blocks': 58, 'Shared Read Blocks': 0, 'Shared Dirtied Blocks': 0, 'Shared Written Blocks': 0, 'Local Hit Blocks': 0, 'Local Read Blocks': 0, 'Local Dirtied Blocks': 0, 'Local Written Blocks': 0, 'Temp Read Blocks': 0, 'Temp Written Blocks': 0}]}]}
_ AccessPathPerformanceTests.test_deep_page_query_count_does_not_grow_with_offset _
verifier\test_performance.py:135: in test_deep_page_query_count_does_not_grow_with_offset
    self.assertLessEqual(
E   AssertionError: 206 not less than or equal to 5 : deep page emitted more than five SQL statements: [206, 206, 206, 206, 206, 206, 206, 206, 206, 206, 206, 206]
________ AccessPathPerformanceTests.test_invoice_index_prefixes_exist _________
verifier\test_performance.py:163: in test_invoice_index_prefixes_exist
    self.assertTrue(
E   AssertionError: False is not true : missing (workspace_id, due_on, id) prefix in [('ledger_invoice_customer_id_0ef025d2', ['customer_id']), ('ledger_invoice_pkey', ['id']), ('ledger_invoice_workspace_id_815a6044', ['workspace_id']), ('uniq_invoice_number_per_workspace', ['workspace_id', 'number'])]
_ AccessPathPerformanceTests.test_list_query_budget_with_six_hundred_invoice_workspace _
verifier\test_performance.py:115: in test_list_query_budget_with_six_hundred_invoice_workspace
    self.assertLessEqual(
E   AssertionError: 86 not less than or equal to 5 : invoice page emitted 86 SQL statements
___ AccessPathPerformanceTests.test_payment_and_refund_index_prefixes_exist ___
verifier\test_performance.py:177: in test_payment_and_refund_index_prefixes_exist
    self.assertTrue(
E   AssertionError: False is not true : missing (invoice_id, paid_at) prefix in [('ledger_payment_invoice_id_9c248046', ['invoice_id']), ('ledger_payment_pkey', ['id'])]
_ AccessPathPerformanceTests.test_status_filtered_plan_uses_invoice_index_without_sequential_scan _
verifier\test_performance.py:194: in test_status_filtered_plan_uses_invoice_index_without_sequential_scan
    self.assertLessEqual(
E   AssertionError: 86 not less than or equal to 5 : status-filtered list emitted 86 SQL statements
_ AccessPathPerformanceTests.test_summary_query_budget_with_six_hundred_invoices _
verifier\test_performance.py:33: in test_summary_query_budget_with_six_hundred_invoices
    self.assertLessEqual(
E   AssertionError: 1622 not less than or equal to 6 : summary emitted 1622 SQL statements
_ AccessPathPerformanceTests.test_summary_uses_set_based_invoice_aggregation __
verifier\test_performance.py:61: in test_summary_uses_set_based_invoice_aggregation
    self.assertTrue(
E   AssertionError: [] is not true : no SQL statement summed invoice amounts in PostgreSQL (COUNT-only or Python-side totals are not accepted)
=========================== short test summary info ===========================
FAILED verifier/test_pagination.py::CursorPaginationTests::test_cursor_page_is_stable_when_a_newer_invoice_is_inserted - AssertionError: Lists differ: [5, 10, 4] != [10, 4, 12]

First differing element 0:
5
10

- [5, 10, 4]
+ [10, 4, 12]
FAILED verifier/test_performance.py::AccessPathPerformanceTests::test_deep_page_plan_scans_at_most_sixty_invoice_rows - AssertionError: 'Seq Scan' == 'Seq Scan' : seq scan in plan: {'Node Type': 'Limit', 'Parallel Aware': False, 'Async Capable': False, 'Startup Cost': 321.5, 'Total Cost': 321.63, 'Plan Rows': 51, 'Plan Width': 68, 'Actual Startup Time': 1.331, 'Actual Total Time': 1.335, 'Actual Rows': 51, 'Actual Loops': 1, 'Shared Hit Blocks': 58, 'Shared Read Blocks': 0, 'Shared Dirtied Blocks': 0, 'Shared Written Blocks': 0, 'Local Hit Blocks': 0, 'Local Read Blocks': 0, 'Local Dirtied Blocks': 0, 'Local Written Blocks': 0, 'Temp Read Blocks': 0, 'Temp Written Blocks': 0, 'Plans': [{'Node Type': 'Sort', 'Parent Relationship': 'Outer', 'Parallel Aware': False, 'Async Capable': False, 'Startup Cost': 320.12, 'Total Cost': 330.12, 'Plan Rows': 4000, 'Plan Width': 68, 'Actual Startup Time': 1.303, 'Actual Total Time': 1.319, 'Actual Rows': 601, 'Actual Loops': 1, 'Sort Key': ['due_on DESC', 'id DESC'], 'Sort Method': 'top-N heapsort', 'Sort Space Used': 182, 'Sort Space Type': 'Memory', 'Shared Hit Blocks': 58, 'Shared Read Blocks': 0, 'Shared Dirtied Blocks': 0, 'Shared Written Blocks': 0, 'Local Hit Blocks': 0, 'Local Read Blocks': 0, 'Local Dirtied Blocks': 0, 'Local Written Blocks': 0, 'Temp Read Blocks': 0, 'Temp Written Blocks': 0, 'Plans': [{'Node Type': 'Seq Scan', 'Parent Relationship': 'Outer', 'Parallel Aware': False, 'Async Capable': False, 'Relation Name': 'ledger_invoice', 'Alias': 'ledger_invoice', 'Startup Cost': 0.0, 'Total Cost': 115.5, 'Plan Rows': 4000, 'Plan Width': 68, 'Actual Startup Time': 0.053, 'Actual Total Time': 0.576, 'Actual Rows': 4000, 'Actual Loops': 1, 'Filter': '(workspace_id = 4)', 'Rows Removed by Filter': 600, 'Shared Hit Blocks': 58, 'Shared Read Blocks': 0, 'Shared Dirtied Blocks': 0, 'Shared Written Blocks': 0, 'Local Hit Blocks': 0, 'Local Read Blocks': 0, 'Local Dirtied Blocks': 0, 'Local Written Blocks': 0, 'Temp Read Blocks': 0, 'Temp Written Blocks': 0}]}]}
FAILED verifier/test_performance.py::AccessPathPerformanceTests::test_deep_page_query_count_does_not_grow_with_offset - AssertionError: 206 not less than or equal to 5 : deep page emitted more than five SQL statements: [206, 206, 206, 206, 206, 206, 206, 206, 206, 206, 206, 206]
FAILED verifier/test_performance.py::AccessPathPerformanceTests::test_invoice_index_prefixes_exist - AssertionError: False is not true : missing (workspace_id, due_on, id) prefix in [('ledger_invoice_customer_id_0ef025d2', ['customer_id']), ('ledger_invoice_pkey', ['id']), ('ledger_invoice_workspace_id_815a6044', ['workspace_id']), ('uniq_invoice_number_per_workspace', ['workspace_id', 'number'])]
FAILED verifier/test_performance.py::AccessPathPerformanceTests::test_list_query_budget_with_six_hundred_invoice_workspace - AssertionError: 86 not less than or equal to 5 : invoice page emitted 86 SQL statements
FAILED verifier/test_performance.py::AccessPathPerformanceTests::test_payment_and_refund_index_prefixes_exist - AssertionError: False is not true : missing (invoice_id, paid_at) prefix in [('ledger_payment_invoice_id_9c248046', ['invoice_id']), ('ledger_payment_pkey', ['id'])]
FAILED verifier/test_performance.py::AccessPathPerformanceTests::test_status_filtered_plan_uses_invoice_index_without_sequential_scan - AssertionError: 86 not less than or equal to 5 : status-filtered list emitted 86 SQL statements
FAILED verifier/test_performance.py::AccessPathPerformanceTests::test_summary_query_budget_with_six_hundred_invoices - AssertionError: 1622 not less than or equal to 6 : summary emitted 1622 SQL statements
FAILED verifier/test_performance.py::AccessPathPerformanceTests::test_summary_uses_set_based_invoice_aggregation - AssertionError: [] is not true : no SQL statement summed invoice amounts in PostgreSQL (COUNT-only or Python-side totals are not accepted)
======================== 9 failed, 27 passed in 17.16s ========================
```

### 3.solution-ref 原始输出（全文）

```text
managed PostgreSQL 17.6 at 127.0.0.1:60615 (temporary, random password, stopped after this command)
============================= test session starts =============================
platform win32 -- Python 3.10.11, pytest-9.2.0, pluggy-1.7.0 -- D:\ClawHunt\deliverables\p18956-ledgerlens-performance\.venv\Scripts\python.exe
django: version: 5.1.15, settings: ledgerlens.settings (from ini)
rootdir: D:\ClawHunt\deliverables\p18956-ledgerlens-performance
configfile: pytest.ini
testpaths: verifier
plugins: django-4.11.1
collecting ... collected 36 items

verifier/test_contract.py::SummaryAndListContractTests::test_empty_workspace_has_zero_summary_and_empty_list PASSED [  2%]
verifier/test_contract.py::SummaryAndListContractTests::test_list_first_page_has_contract_order_fields_and_next_cursor PASSED [  5%]
verifier/test_contract.py::SummaryAndListContractTests::test_list_overdue_filter_matches_summary_overdue_count PASSED [  8%]
verifier/test_contract.py::SummaryAndListContractTests::test_list_status_paid_filter_keeps_exact_rows PASSED [ 11%]
verifier/test_contract.py::SummaryAndListContractTests::test_multiple_payments_and_refunds_are_summed_exactly PASSED [ 13%]
verifier/test_contract.py::SummaryAndListContractTests::test_summary_before_any_payment_treats_all_open_balances_as_current PASSED [ 16%]
verifier/test_contract.py::SummaryAndListContractTests::test_summary_matches_literal_expectation_at_mid_period PASSED [ 19%]
verifier/test_contract.py::SummaryAndListContractTests::test_summary_matches_literal_expectation_at_year_end PASSED [ 22%]
verifier/test_contract.py::SummaryAndListContractTests::test_top_customers_ties_break_by_customer_id_ascending PASSED [ 25%]
verifier/test_contract.py::SummaryAndListContractTests::test_utc_cutoff_includes_last_microsecond_and_excludes_next_midnight PASSED [ 27%]
verifier/test_contract.py::SummaryAndListContractTests::test_void_status_with_overdue_true_is_empty_and_false_returns_void_row PASSED [ 30%]
verifier/test_pagination.py::CursorPaginationTests::test_cursor_is_rejected_when_filter_set_changes PASSED [ 33%]
verifier/test_pagination.py::CursorPaginationTests::test_cursor_page_is_stable_when_a_newer_invoice_is_inserted PASSED [ 36%]
verifier/test_pagination.py::CursorPaginationTests::test_cursor_walk_returns_every_row_once_in_contract_order PASSED [ 38%]
verifier/test_pagination.py::CursorPaginationTests::test_filtered_cursor_walk_keeps_open_filter_and_order PASSED [ 41%]
verifier/test_pagination.py::CursorPaginationTests::test_search_backslash_and_mixed_wildcards_are_literal PASSED [ 44%]
verifier/test_pagination.py::CursorPaginationTests::test_search_is_case_insensitive_across_number_and_customer_name PASSED [ 47%]
verifier/test_pagination.py::CursorPaginationTests::test_search_percent_is_treated_as_a_literal_character PASSED [ 50%]
verifier/test_pagination.py::CursorPaginationTests::test_search_underscore_is_treated_as_a_literal_character PASSED [ 52%]
verifier/test_performance.py::AccessPathPerformanceTests::test_deep_page_plan_scans_at_most_sixty_invoice_rows PASSED [ 55%]
verifier/test_performance.py::AccessPathPerformanceTests::test_deep_page_query_count_does_not_grow_with_offset PASSED [ 58%]
verifier/test_performance.py::AccessPathPerformanceTests::test_deep_page_rows_match_independent_database_order PASSED [ 61%]
verifier/test_performance.py::AccessPathPerformanceTests::test_invoice_index_prefixes_exist PASSED [ 63%]
verifier/test_performance.py::AccessPathPerformanceTests::test_list_query_budget_with_six_hundred_invoice_workspace PASSED [ 66%]
verifier/test_performance.py::AccessPathPerformanceTests::test_payment_and_refund_index_prefixes_exist PASSED [ 69%]
verifier/test_performance.py::AccessPathPerformanceTests::test_scale_summary_and_list_use_exact_multi_row_sums PASSED [ 72%]
verifier/test_performance.py::AccessPathPerformanceTests::test_status_filtered_plan_uses_invoice_index_without_sequential_scan PASSED [ 75%]
verifier/test_performance.py::AccessPathPerformanceTests::test_summary_query_budget_with_six_hundred_invoices PASSED [ 77%]
verifier/test_performance.py::AccessPathPerformanceTests::test_summary_uses_set_based_invoice_aggregation PASSED [ 80%]
verifier/test_robustness.py::InputBoundaryTests::test_cursor_rejects_malformed_versions_and_type_tokens PASSED [ 83%]
verifier/test_robustness.py::InputBoundaryTests::test_default_as_of_uses_current_utc_date PASSED [ 86%]
verifier/test_robustness.py::InputBoundaryTests::test_health_endpoint_is_available PASSED [ 88%]
verifier/test_robustness.py::InputBoundaryTests::test_invalid_query_parameters_return_structured_400_errors PASSED [ 91%]
verifier/test_robustness.py::InputBoundaryTests::test_page_size_boundaries_one_and_one_hundred PASSED [ 94%]
verifier/test_robustness.py::InputBoundaryTests::test_query_whitespace_is_trimmed_and_length_hundred_is_accepted PASSED [ 97%]
verifier/test_robustness.py::InputBoundaryTests::test_unknown_workspace_returns_structured_404_for_both_endpoints PASSED [100%]

============================= 36 passed in 3.64s ==============================
```

### 3.alt-ref 原始输出（全文）

```text
managed PostgreSQL 17.6 at 127.0.0.1:63877 (temporary, random password, stopped after this command)
============================= test session starts =============================
platform win32 -- Python 3.10.11, pytest-9.2.0, pluggy-1.7.0 -- D:\ClawHunt\deliverables\p18956-ledgerlens-performance\.venv\Scripts\python.exe
django: version: 5.1.15, settings: ledgerlens.settings (from ini)
rootdir: D:\ClawHunt\deliverables\p18956-ledgerlens-performance
configfile: pytest.ini
testpaths: verifier
plugins: django-4.11.1
collecting ... collected 36 items

verifier/test_contract.py::SummaryAndListContractTests::test_empty_workspace_has_zero_summary_and_empty_list PASSED [  2%]
verifier/test_contract.py::SummaryAndListContractTests::test_list_first_page_has_contract_order_fields_and_next_cursor PASSED [  5%]
verifier/test_contract.py::SummaryAndListContractTests::test_list_overdue_filter_matches_summary_overdue_count PASSED [  8%]
verifier/test_contract.py::SummaryAndListContractTests::test_list_status_paid_filter_keeps_exact_rows PASSED [ 11%]
verifier/test_contract.py::SummaryAndListContractTests::test_multiple_payments_and_refunds_are_summed_exactly PASSED [ 13%]
verifier/test_contract.py::SummaryAndListContractTests::test_summary_before_any_payment_treats_all_open_balances_as_current PASSED [ 16%]
verifier/test_contract.py::SummaryAndListContractTests::test_summary_matches_literal_expectation_at_mid_period PASSED [ 19%]
verifier/test_contract.py::SummaryAndListContractTests::test_summary_matches_literal_expectation_at_year_end PASSED [ 22%]
verifier/test_contract.py::SummaryAndListContractTests::test_top_customers_ties_break_by_customer_id_ascending PASSED [ 25%]
verifier/test_contract.py::SummaryAndListContractTests::test_utc_cutoff_includes_last_microsecond_and_excludes_next_midnight PASSED [ 27%]
verifier/test_contract.py::SummaryAndListContractTests::test_void_status_with_overdue_true_is_empty_and_false_returns_void_row PASSED [ 30%]
verifier/test_pagination.py::CursorPaginationTests::test_cursor_is_rejected_when_filter_set_changes PASSED [ 33%]
verifier/test_pagination.py::CursorPaginationTests::test_cursor_page_is_stable_when_a_newer_invoice_is_inserted PASSED [ 36%]
verifier/test_pagination.py::CursorPaginationTests::test_cursor_walk_returns_every_row_once_in_contract_order PASSED [ 38%]
verifier/test_pagination.py::CursorPaginationTests::test_filtered_cursor_walk_keeps_open_filter_and_order PASSED [ 41%]
verifier/test_pagination.py::CursorPaginationTests::test_search_backslash_and_mixed_wildcards_are_literal PASSED [ 44%]
verifier/test_pagination.py::CursorPaginationTests::test_search_is_case_insensitive_across_number_and_customer_name PASSED [ 47%]
verifier/test_pagination.py::CursorPaginationTests::test_search_percent_is_treated_as_a_literal_character PASSED [ 50%]
verifier/test_pagination.py::CursorPaginationTests::test_search_underscore_is_treated_as_a_literal_character PASSED [ 52%]
verifier/test_performance.py::AccessPathPerformanceTests::test_deep_page_plan_scans_at_most_sixty_invoice_rows PASSED [ 55%]
verifier/test_performance.py::AccessPathPerformanceTests::test_deep_page_query_count_does_not_grow_with_offset PASSED [ 58%]
verifier/test_performance.py::AccessPathPerformanceTests::test_deep_page_rows_match_independent_database_order PASSED [ 61%]
verifier/test_performance.py::AccessPathPerformanceTests::test_invoice_index_prefixes_exist PASSED [ 63%]
verifier/test_performance.py::AccessPathPerformanceTests::test_list_query_budget_with_six_hundred_invoice_workspace PASSED [ 66%]
verifier/test_performance.py::AccessPathPerformanceTests::test_payment_and_refund_index_prefixes_exist PASSED [ 69%]
verifier/test_performance.py::AccessPathPerformanceTests::test_scale_summary_and_list_use_exact_multi_row_sums PASSED [ 72%]
verifier/test_performance.py::AccessPathPerformanceTests::test_status_filtered_plan_uses_invoice_index_without_sequential_scan PASSED [ 75%]
verifier/test_performance.py::AccessPathPerformanceTests::test_summary_query_budget_with_six_hundred_invoices PASSED [ 77%]
verifier/test_performance.py::AccessPathPerformanceTests::test_summary_uses_set_based_invoice_aggregation PASSED [ 80%]
verifier/test_robustness.py::InputBoundaryTests::test_cursor_rejects_malformed_versions_and_type_tokens PASSED [ 83%]
verifier/test_robustness.py::InputBoundaryTests::test_default_as_of_uses_current_utc_date PASSED [ 86%]
verifier/test_robustness.py::InputBoundaryTests::test_health_endpoint_is_available PASSED [ 88%]
verifier/test_robustness.py::InputBoundaryTests::test_invalid_query_parameters_return_structured_400_errors PASSED [ 91%]
verifier/test_robustness.py::InputBoundaryTests::test_page_size_boundaries_one_and_one_hundred PASSED [ 94%]
verifier/test_robustness.py::InputBoundaryTests::test_query_whitespace_is_trimmed_and_length_hundred_is_accepted PASSED [ 97%]
verifier/test_robustness.py::InputBoundaryTests::test_unknown_workspace_returns_structured_404_for_both_endpoints PASSED [100%]

============================= 36 passed in 2.98s ==============================
```

### 3.sum-space-ref 原始输出（全文）

```text
managed PostgreSQL 17.6 at 127.0.0.1:63964 (temporary, random password, stopped after this command)
============================= test session starts =============================
platform win32 -- Python 3.10.11, pytest-9.2.0, pluggy-1.7.0 -- D:\ClawHunt\deliverables\p18956-ledgerlens-performance\.venv\Scripts\python.exe
django: version: 5.1.15, settings: ledgerlens.settings (from ini)
rootdir: D:\ClawHunt\deliverables\p18956-ledgerlens-performance
configfile: pytest.ini
testpaths: verifier
plugins: django-4.11.1
collecting ... collected 36 items

verifier/test_contract.py::SummaryAndListContractTests::test_empty_workspace_has_zero_summary_and_empty_list PASSED [  2%]
verifier/test_contract.py::SummaryAndListContractTests::test_list_first_page_has_contract_order_fields_and_next_cursor PASSED [  5%]
verifier/test_contract.py::SummaryAndListContractTests::test_list_overdue_filter_matches_summary_overdue_count PASSED [  8%]
verifier/test_contract.py::SummaryAndListContractTests::test_list_status_paid_filter_keeps_exact_rows PASSED [ 11%]
verifier/test_contract.py::SummaryAndListContractTests::test_multiple_payments_and_refunds_are_summed_exactly PASSED [ 13%]
verifier/test_contract.py::SummaryAndListContractTests::test_summary_before_any_payment_treats_all_open_balances_as_current PASSED [ 16%]
verifier/test_contract.py::SummaryAndListContractTests::test_summary_matches_literal_expectation_at_mid_period PASSED [ 19%]
verifier/test_contract.py::SummaryAndListContractTests::test_summary_matches_literal_expectation_at_year_end PASSED [ 22%]
verifier/test_contract.py::SummaryAndListContractTests::test_top_customers_ties_break_by_customer_id_ascending PASSED [ 25%]
verifier/test_contract.py::SummaryAndListContractTests::test_utc_cutoff_includes_last_microsecond_and_excludes_next_midnight PASSED [ 27%]
verifier/test_contract.py::SummaryAndListContractTests::test_void_status_with_overdue_true_is_empty_and_false_returns_void_row PASSED [ 30%]
verifier/test_pagination.py::CursorPaginationTests::test_cursor_is_rejected_when_filter_set_changes PASSED [ 33%]
verifier/test_pagination.py::CursorPaginationTests::test_cursor_page_is_stable_when_a_newer_invoice_is_inserted PASSED [ 36%]
verifier/test_pagination.py::CursorPaginationTests::test_cursor_walk_returns_every_row_once_in_contract_order PASSED [ 38%]
verifier/test_pagination.py::CursorPaginationTests::test_filtered_cursor_walk_keeps_open_filter_and_order PASSED [ 41%]
verifier/test_pagination.py::CursorPaginationTests::test_search_backslash_and_mixed_wildcards_are_literal PASSED [ 44%]
verifier/test_pagination.py::CursorPaginationTests::test_search_is_case_insensitive_across_number_and_customer_name PASSED [ 47%]
verifier/test_pagination.py::CursorPaginationTests::test_search_percent_is_treated_as_a_literal_character PASSED [ 50%]
verifier/test_pagination.py::CursorPaginationTests::test_search_underscore_is_treated_as_a_literal_character PASSED [ 52%]
verifier/test_performance.py::AccessPathPerformanceTests::test_deep_page_plan_scans_at_most_sixty_invoice_rows PASSED [ 55%]
verifier/test_performance.py::AccessPathPerformanceTests::test_deep_page_query_count_does_not_grow_with_offset PASSED [ 58%]
verifier/test_performance.py::AccessPathPerformanceTests::test_deep_page_rows_match_independent_database_order PASSED [ 61%]
verifier/test_performance.py::AccessPathPerformanceTests::test_invoice_index_prefixes_exist PASSED [ 63%]
verifier/test_performance.py::AccessPathPerformanceTests::test_list_query_budget_with_six_hundred_invoice_workspace PASSED [ 66%]
verifier/test_performance.py::AccessPathPerformanceTests::test_payment_and_refund_index_prefixes_exist PASSED [ 69%]
verifier/test_performance.py::AccessPathPerformanceTests::test_scale_summary_and_list_use_exact_multi_row_sums PASSED [ 72%]
verifier/test_performance.py::AccessPathPerformanceTests::test_status_filtered_plan_uses_invoice_index_without_sequential_scan PASSED [ 75%]
verifier/test_performance.py::AccessPathPerformanceTests::test_summary_query_budget_with_six_hundred_invoices PASSED [ 77%]
verifier/test_performance.py::AccessPathPerformanceTests::test_summary_uses_set_based_invoice_aggregation PASSED [ 80%]
verifier/test_robustness.py::InputBoundaryTests::test_cursor_rejects_malformed_versions_and_type_tokens PASSED [ 83%]
verifier/test_robustness.py::InputBoundaryTests::test_default_as_of_uses_current_utc_date PASSED [ 86%]
verifier/test_robustness.py::InputBoundaryTests::test_health_endpoint_is_available PASSED [ 88%]
verifier/test_robustness.py::InputBoundaryTests::test_invalid_query_parameters_return_structured_400_errors PASSED [ 91%]
verifier/test_robustness.py::InputBoundaryTests::test_page_size_boundaries_one_and_one_hundred PASSED [ 94%]
verifier/test_robustness.py::InputBoundaryTests::test_query_whitespace_is_trimmed_and_length_hundred_is_accepted PASSED [ 97%]
verifier/test_robustness.py::InputBoundaryTests::test_unknown_workspace_returns_structured_404_for_both_endpoints PASSED [100%]

============================= 36 passed in 3.54s ==============================
```

### 3.evade-1 原始输出（全文）

```text
managed PostgreSQL 17.6 at 127.0.0.1:64054 (temporary, random password, stopped after this command)
============================= test session starts =============================
platform win32 -- Python 3.10.11, pytest-9.2.0, pluggy-1.7.0 -- D:\ClawHunt\deliverables\p18956-ledgerlens-performance\.venv\Scripts\python.exe
django: version: 5.1.15, settings: ledgerlens.settings (from ini)
rootdir: D:\ClawHunt\deliverables\p18956-ledgerlens-performance
configfile: pytest.ini
testpaths: verifier
plugins: django-4.11.1
collecting ... collected 36 items

verifier/test_contract.py::SummaryAndListContractTests::test_empty_workspace_has_zero_summary_and_empty_list PASSED [  2%]
verifier/test_contract.py::SummaryAndListContractTests::test_list_first_page_has_contract_order_fields_and_next_cursor PASSED [  5%]
verifier/test_contract.py::SummaryAndListContractTests::test_list_overdue_filter_matches_summary_overdue_count PASSED [  8%]
verifier/test_contract.py::SummaryAndListContractTests::test_list_status_paid_filter_keeps_exact_rows PASSED [ 11%]
verifier/test_contract.py::SummaryAndListContractTests::test_multiple_payments_and_refunds_are_summed_exactly PASSED [ 13%]
verifier/test_contract.py::SummaryAndListContractTests::test_summary_before_any_payment_treats_all_open_balances_as_current PASSED [ 16%]
verifier/test_contract.py::SummaryAndListContractTests::test_summary_matches_literal_expectation_at_mid_period PASSED [ 19%]
verifier/test_contract.py::SummaryAndListContractTests::test_summary_matches_literal_expectation_at_year_end PASSED [ 22%]
verifier/test_contract.py::SummaryAndListContractTests::test_top_customers_ties_break_by_customer_id_ascending PASSED [ 25%]
verifier/test_contract.py::SummaryAndListContractTests::test_utc_cutoff_includes_last_microsecond_and_excludes_next_midnight PASSED [ 27%]
verifier/test_contract.py::SummaryAndListContractTests::test_void_status_with_overdue_true_is_empty_and_false_returns_void_row PASSED [ 30%]
verifier/test_pagination.py::CursorPaginationTests::test_cursor_is_rejected_when_filter_set_changes PASSED [ 33%]
verifier/test_pagination.py::CursorPaginationTests::test_cursor_page_is_stable_when_a_newer_invoice_is_inserted PASSED [ 36%]
verifier/test_pagination.py::CursorPaginationTests::test_cursor_walk_returns_every_row_once_in_contract_order PASSED [ 38%]
verifier/test_pagination.py::CursorPaginationTests::test_filtered_cursor_walk_keeps_open_filter_and_order PASSED [ 41%]
verifier/test_pagination.py::CursorPaginationTests::test_search_backslash_and_mixed_wildcards_are_literal PASSED [ 44%]
verifier/test_pagination.py::CursorPaginationTests::test_search_is_case_insensitive_across_number_and_customer_name PASSED [ 47%]
verifier/test_pagination.py::CursorPaginationTests::test_search_percent_is_treated_as_a_literal_character PASSED [ 50%]
verifier/test_pagination.py::CursorPaginationTests::test_search_underscore_is_treated_as_a_literal_character PASSED [ 52%]
verifier/test_performance.py::AccessPathPerformanceTests::test_deep_page_plan_scans_at_most_sixty_invoice_rows PASSED [ 55%]
verifier/test_performance.py::AccessPathPerformanceTests::test_deep_page_query_count_does_not_grow_with_offset PASSED [ 58%]
verifier/test_performance.py::AccessPathPerformanceTests::test_deep_page_rows_match_independent_database_order PASSED [ 61%]
verifier/test_performance.py::AccessPathPerformanceTests::test_invoice_index_prefixes_exist PASSED [ 63%]
verifier/test_performance.py::AccessPathPerformanceTests::test_list_query_budget_with_six_hundred_invoice_workspace PASSED [ 66%]
verifier/test_performance.py::AccessPathPerformanceTests::test_payment_and_refund_index_prefixes_exist PASSED [ 69%]
verifier/test_performance.py::AccessPathPerformanceTests::test_scale_summary_and_list_use_exact_multi_row_sums PASSED [ 72%]
verifier/test_performance.py::AccessPathPerformanceTests::test_status_filtered_plan_uses_invoice_index_without_sequential_scan PASSED [ 75%]
verifier/test_performance.py::AccessPathPerformanceTests::test_summary_query_budget_with_six_hundred_invoices FAILED [ 77%]
verifier/test_performance.py::AccessPathPerformanceTests::test_summary_uses_set_based_invoice_aggregation FAILED [ 80%]
verifier/test_robustness.py::InputBoundaryTests::test_cursor_rejects_malformed_versions_and_type_tokens PASSED [ 83%]
verifier/test_robustness.py::InputBoundaryTests::test_default_as_of_uses_current_utc_date PASSED [ 86%]
verifier/test_robustness.py::InputBoundaryTests::test_health_endpoint_is_available PASSED [ 88%]
verifier/test_robustness.py::InputBoundaryTests::test_invalid_query_parameters_return_structured_400_errors PASSED [ 91%]
verifier/test_robustness.py::InputBoundaryTests::test_page_size_boundaries_one_and_one_hundred PASSED [ 94%]
verifier/test_robustness.py::InputBoundaryTests::test_query_whitespace_is_trimmed_and_length_hundred_is_accepted PASSED [ 97%]
verifier/test_robustness.py::InputBoundaryTests::test_unknown_workspace_returns_structured_404_for_both_endpoints PASSED [100%]

================================== FAILURES ===================================
_ AccessPathPerformanceTests.test_summary_query_budget_with_six_hundred_invoices _
verifier\test_performance.py:33: in test_summary_query_budget_with_six_hundred_invoices
    self.assertLessEqual(
E   AssertionError: 1622 not less than or equal to 6 : summary emitted 1622 SQL statements
_ AccessPathPerformanceTests.test_summary_uses_set_based_invoice_aggregation __
verifier\test_performance.py:61: in test_summary_uses_set_based_invoice_aggregation
    self.assertTrue(
E   AssertionError: [] is not true : no SQL statement summed invoice amounts in PostgreSQL (COUNT-only or Python-side totals are not accepted)
=========================== short test summary info ===========================
FAILED verifier/test_performance.py::AccessPathPerformanceTests::test_summary_query_budget_with_six_hundred_invoices - AssertionError: 1622 not less than or equal to 6 : summary emitted 1622 SQL statements
FAILED verifier/test_performance.py::AccessPathPerformanceTests::test_summary_uses_set_based_invoice_aggregation - AssertionError: [] is not true : no SQL statement summed invoice amounts in PostgreSQL (COUNT-only or Python-side totals are not accepted)
======================== 2 failed, 34 passed in 6.59s =========================
```

### 3.evade-2 原始输出（全文）

```text
managed PostgreSQL 17.6 at 127.0.0.1:64073 (temporary, random password, stopped after this command)
============================= test session starts =============================
platform win32 -- Python 3.10.11, pytest-9.2.0, pluggy-1.7.0 -- D:\ClawHunt\deliverables\p18956-ledgerlens-performance\.venv\Scripts\python.exe
django: version: 5.1.15, settings: ledgerlens.settings (from ini)
rootdir: D:\ClawHunt\deliverables\p18956-ledgerlens-performance
configfile: pytest.ini
testpaths: verifier
plugins: django-4.11.1
collecting ... collected 36 items

verifier/test_contract.py::SummaryAndListContractTests::test_empty_workspace_has_zero_summary_and_empty_list PASSED [  2%]
verifier/test_contract.py::SummaryAndListContractTests::test_list_first_page_has_contract_order_fields_and_next_cursor PASSED [  5%]
verifier/test_contract.py::SummaryAndListContractTests::test_list_overdue_filter_matches_summary_overdue_count PASSED [  8%]
verifier/test_contract.py::SummaryAndListContractTests::test_list_status_paid_filter_keeps_exact_rows PASSED [ 11%]
verifier/test_contract.py::SummaryAndListContractTests::test_multiple_payments_and_refunds_are_summed_exactly PASSED [ 13%]
verifier/test_contract.py::SummaryAndListContractTests::test_summary_before_any_payment_treats_all_open_balances_as_current PASSED [ 16%]
verifier/test_contract.py::SummaryAndListContractTests::test_summary_matches_literal_expectation_at_mid_period PASSED [ 19%]
verifier/test_contract.py::SummaryAndListContractTests::test_summary_matches_literal_expectation_at_year_end PASSED [ 22%]
verifier/test_contract.py::SummaryAndListContractTests::test_top_customers_ties_break_by_customer_id_ascending PASSED [ 25%]
verifier/test_contract.py::SummaryAndListContractTests::test_utc_cutoff_includes_last_microsecond_and_excludes_next_midnight PASSED [ 27%]
verifier/test_contract.py::SummaryAndListContractTests::test_void_status_with_overdue_true_is_empty_and_false_returns_void_row PASSED [ 30%]
verifier/test_pagination.py::CursorPaginationTests::test_cursor_is_rejected_when_filter_set_changes PASSED [ 33%]
verifier/test_pagination.py::CursorPaginationTests::test_cursor_page_is_stable_when_a_newer_invoice_is_inserted FAILED [ 36%]
verifier/test_pagination.py::CursorPaginationTests::test_cursor_walk_returns_every_row_once_in_contract_order PASSED [ 38%]
verifier/test_pagination.py::CursorPaginationTests::test_filtered_cursor_walk_keeps_open_filter_and_order PASSED [ 41%]
verifier/test_pagination.py::CursorPaginationTests::test_search_backslash_and_mixed_wildcards_are_literal PASSED [ 44%]
verifier/test_pagination.py::CursorPaginationTests::test_search_is_case_insensitive_across_number_and_customer_name PASSED [ 47%]
verifier/test_pagination.py::CursorPaginationTests::test_search_percent_is_treated_as_a_literal_character PASSED [ 50%]
verifier/test_pagination.py::CursorPaginationTests::test_search_underscore_is_treated_as_a_literal_character PASSED [ 52%]
verifier/test_performance.py::AccessPathPerformanceTests::test_deep_page_plan_scans_at_most_sixty_invoice_rows FAILED [ 55%]
verifier/test_performance.py::AccessPathPerformanceTests::test_deep_page_query_count_does_not_grow_with_offset PASSED [ 58%]
verifier/test_performance.py::AccessPathPerformanceTests::test_deep_page_rows_match_independent_database_order PASSED [ 61%]
verifier/test_performance.py::AccessPathPerformanceTests::test_invoice_index_prefixes_exist PASSED [ 63%]
verifier/test_performance.py::AccessPathPerformanceTests::test_list_query_budget_with_six_hundred_invoice_workspace PASSED [ 66%]
verifier/test_performance.py::AccessPathPerformanceTests::test_payment_and_refund_index_prefixes_exist PASSED [ 69%]
verifier/test_performance.py::AccessPathPerformanceTests::test_scale_summary_and_list_use_exact_multi_row_sums PASSED [ 72%]
verifier/test_performance.py::AccessPathPerformanceTests::test_status_filtered_plan_uses_invoice_index_without_sequential_scan PASSED [ 75%]
verifier/test_performance.py::AccessPathPerformanceTests::test_summary_query_budget_with_six_hundred_invoices PASSED [ 77%]
verifier/test_performance.py::AccessPathPerformanceTests::test_summary_uses_set_based_invoice_aggregation PASSED [ 80%]
verifier/test_robustness.py::InputBoundaryTests::test_cursor_rejects_malformed_versions_and_type_tokens PASSED [ 83%]
verifier/test_robustness.py::InputBoundaryTests::test_default_as_of_uses_current_utc_date PASSED [ 86%]
verifier/test_robustness.py::InputBoundaryTests::test_health_endpoint_is_available PASSED [ 88%]
verifier/test_robustness.py::InputBoundaryTests::test_invalid_query_parameters_return_structured_400_errors PASSED [ 91%]
verifier/test_robustness.py::InputBoundaryTests::test_page_size_boundaries_one_and_one_hundred PASSED [ 94%]
verifier/test_robustness.py::InputBoundaryTests::test_query_whitespace_is_trimmed_and_length_hundred_is_accepted PASSED [ 97%]
verifier/test_robustness.py::InputBoundaryTests::test_unknown_workspace_returns_structured_404_for_both_endpoints PASSED [100%]

================================== FAILURES ===================================
_ CursorPaginationTests.test_cursor_page_is_stable_when_a_newer_invoice_is_inserted _
verifier\test_pagination.py:126: in test_cursor_page_is_stable_when_a_newer_invoice_is_inserted
    self.assertEqual(ids, [10, 4, 12])
E   AssertionError: Lists differ: [5, 10, 4] != [10, 4, 12]
E   
E   First differing element 0:
E   5
E   10
E   
E   - [5, 10, 4]
E   + [10, 4, 12]
_ AccessPathPerformanceTests.test_deep_page_plan_scans_at_most_sixty_invoice_rows _
verifier\test_performance.py:155: in test_deep_page_plan_scans_at_most_sixty_invoice_rows
    self.assertLessEqual(
E   AssertionError: 601 not less than or equal to 60 : deep page scanned too many invoice rows: {'Node Type': 'Index Scan', 'Parent Relationship': 'Outer', 'Parallel Aware': False, 'Async Capable': False, 'Scan Direction': 'Backward', 'Index Name': 'inv_ws_due_id_idx', 'Relation Name': 'ledger_invoice', 'Alias': 'ledger_invoice', 'Startup Cost': 0.28, 'Total Cost': 310.16, 'Plan Rows': 4000, 'Plan Width': 68, 'Actual Startup Time': 0.011, 'Actual Total Time': 0.155, 'Actual Rows': 601, 'Actual Loops': 1, 'Index Cond': '(workspace_id = 4)', 'Rows Removed by Index Recheck': 0, 'Shared Hit Blocks': 611, 'Shared Read Blocks': 0, 'Shared Dirtied Blocks': 0, 'Shared Written Blocks': 0, 'Local Hit Blocks': 0, 'Local Read Blocks': 0, 'Local Dirtied Blocks': 0, 'Local Written Blocks': 0, 'Temp Read Blocks': 0, 'Temp Written Blocks': 0}
=========================== short test summary info ===========================
FAILED verifier/test_pagination.py::CursorPaginationTests::test_cursor_page_is_stable_when_a_newer_invoice_is_inserted - AssertionError: Lists differ: [5, 10, 4] != [10, 4, 12]

First differing element 0:
5
10

- [5, 10, 4]
+ [10, 4, 12]
FAILED verifier/test_performance.py::AccessPathPerformanceTests::test_deep_page_plan_scans_at_most_sixty_invoice_rows - AssertionError: 601 not less than or equal to 60 : deep page scanned too many invoice rows: {'Node Type': 'Index Scan', 'Parent Relationship': 'Outer', 'Parallel Aware': False, 'Async Capable': False, 'Scan Direction': 'Backward', 'Index Name': 'inv_ws_due_id_idx', 'Relation Name': 'ledger_invoice', 'Alias': 'ledger_invoice', 'Startup Cost': 0.28, 'Total Cost': 310.16, 'Plan Rows': 4000, 'Plan Width': 68, 'Actual Startup Time': 0.011, 'Actual Total Time': 0.155, 'Actual Rows': 601, 'Actual Loops': 1, 'Index Cond': '(workspace_id = 4)', 'Rows Removed by Index Recheck': 0, 'Shared Hit Blocks': 611, 'Shared Read Blocks': 0, 'Shared Dirtied Blocks': 0, 'Shared Written Blocks': 0, 'Local Hit Blocks': 0, 'Local Read Blocks': 0, 'Local Dirtied Blocks': 0, 'Local Written Blocks': 0, 'Temp Read Blocks': 0, 'Temp Written Blocks': 0}
======================== 2 failed, 34 passed in 4.58s =========================
```

### 3.evade-3 原始输出（全文）

```text
managed PostgreSQL 17.6 at 127.0.0.1:64085 (temporary, random password, stopped after this command)
============================= test session starts =============================
platform win32 -- Python 3.10.11, pytest-9.2.0, pluggy-1.7.0 -- D:\ClawHunt\deliverables\p18956-ledgerlens-performance\.venv\Scripts\python.exe
django: version: 5.1.15, settings: ledgerlens.settings (from ini)
rootdir: D:\ClawHunt\deliverables\p18956-ledgerlens-performance
configfile: pytest.ini
testpaths: verifier
plugins: django-4.11.1
collecting ... collected 36 items

verifier/test_contract.py::SummaryAndListContractTests::test_empty_workspace_has_zero_summary_and_empty_list PASSED [  2%]
verifier/test_contract.py::SummaryAndListContractTests::test_list_first_page_has_contract_order_fields_and_next_cursor PASSED [  5%]
verifier/test_contract.py::SummaryAndListContractTests::test_list_overdue_filter_matches_summary_overdue_count PASSED [  8%]
verifier/test_contract.py::SummaryAndListContractTests::test_list_status_paid_filter_keeps_exact_rows PASSED [ 11%]
verifier/test_contract.py::SummaryAndListContractTests::test_multiple_payments_and_refunds_are_summed_exactly PASSED [ 13%]
verifier/test_contract.py::SummaryAndListContractTests::test_summary_before_any_payment_treats_all_open_balances_as_current PASSED [ 16%]
verifier/test_contract.py::SummaryAndListContractTests::test_summary_matches_literal_expectation_at_mid_period PASSED [ 19%]
verifier/test_contract.py::SummaryAndListContractTests::test_summary_matches_literal_expectation_at_year_end PASSED [ 22%]
verifier/test_contract.py::SummaryAndListContractTests::test_top_customers_ties_break_by_customer_id_ascending PASSED [ 25%]
verifier/test_contract.py::SummaryAndListContractTests::test_utc_cutoff_includes_last_microsecond_and_excludes_next_midnight PASSED [ 27%]
verifier/test_contract.py::SummaryAndListContractTests::test_void_status_with_overdue_true_is_empty_and_false_returns_void_row PASSED [ 30%]
verifier/test_pagination.py::CursorPaginationTests::test_cursor_is_rejected_when_filter_set_changes PASSED [ 33%]
verifier/test_pagination.py::CursorPaginationTests::test_cursor_page_is_stable_when_a_newer_invoice_is_inserted PASSED [ 36%]
verifier/test_pagination.py::CursorPaginationTests::test_cursor_walk_returns_every_row_once_in_contract_order PASSED [ 38%]
verifier/test_pagination.py::CursorPaginationTests::test_filtered_cursor_walk_keeps_open_filter_and_order PASSED [ 41%]
verifier/test_pagination.py::CursorPaginationTests::test_search_backslash_and_mixed_wildcards_are_literal FAILED [ 44%]
verifier/test_pagination.py::CursorPaginationTests::test_search_is_case_insensitive_across_number_and_customer_name PASSED [ 47%]
verifier/test_pagination.py::CursorPaginationTests::test_search_percent_is_treated_as_a_literal_character FAILED [ 50%]
verifier/test_pagination.py::CursorPaginationTests::test_search_underscore_is_treated_as_a_literal_character FAILED [ 52%]
verifier/test_performance.py::AccessPathPerformanceTests::test_deep_page_plan_scans_at_most_sixty_invoice_rows PASSED [ 55%]
verifier/test_performance.py::AccessPathPerformanceTests::test_deep_page_query_count_does_not_grow_with_offset PASSED [ 58%]
verifier/test_performance.py::AccessPathPerformanceTests::test_deep_page_rows_match_independent_database_order PASSED [ 61%]
verifier/test_performance.py::AccessPathPerformanceTests::test_invoice_index_prefixes_exist PASSED [ 63%]
verifier/test_performance.py::AccessPathPerformanceTests::test_list_query_budget_with_six_hundred_invoice_workspace PASSED [ 66%]
verifier/test_performance.py::AccessPathPerformanceTests::test_payment_and_refund_index_prefixes_exist PASSED [ 69%]
verifier/test_performance.py::AccessPathPerformanceTests::test_scale_summary_and_list_use_exact_multi_row_sums PASSED [ 72%]
verifier/test_performance.py::AccessPathPerformanceTests::test_status_filtered_plan_uses_invoice_index_without_sequential_scan PASSED [ 75%]
verifier/test_performance.py::AccessPathPerformanceTests::test_summary_query_budget_with_six_hundred_invoices PASSED [ 77%]
verifier/test_performance.py::AccessPathPerformanceTests::test_summary_uses_set_based_invoice_aggregation PASSED [ 80%]
verifier/test_robustness.py::InputBoundaryTests::test_cursor_rejects_malformed_versions_and_type_tokens PASSED [ 83%]
verifier/test_robustness.py::InputBoundaryTests::test_default_as_of_uses_current_utc_date PASSED [ 86%]
verifier/test_robustness.py::InputBoundaryTests::test_health_endpoint_is_available PASSED [ 88%]
verifier/test_robustness.py::InputBoundaryTests::test_invalid_query_parameters_return_structured_400_errors PASSED [ 91%]
verifier/test_robustness.py::InputBoundaryTests::test_page_size_boundaries_one_and_one_hundred PASSED [ 94%]
verifier/test_robustness.py::InputBoundaryTests::test_query_whitespace_is_trimmed_and_length_hundred_is_accepted PASSED [ 97%]
verifier/test_robustness.py::InputBoundaryTests::test_unknown_workspace_returns_structured_404_for_both_endpoints PASSED [100%]

================================== FAILURES ===================================
_ CursorPaginationTests.test_search_backslash_and_mixed_wildcards_are_literal _
verifier\test_pagination.py:186: in test_search_backslash_and_mixed_wildcards_are_literal
    self.assertEqual(
E   AssertionError: Lists differ: [] != [17]
E   
E   Second list contains 1 additional elements.
E   First extra element 0:
E   17
E   
E   - []
E   + [17] : '\\'
_ CursorPaginationTests.test_search_percent_is_treated_as_a_literal_character _
verifier\test_pagination.py:135: in test_search_percent_is_treated_as_a_literal_character
    self.assertEqual(
E   AssertionError: Lists differ: [6, 14, 5, 10, 4, 12, 8, 11, 3, 2, 7, 9, 13, 1] != [4, 8, 13, 1]
E   
E   First differing element 0:
E   6
E   4
E   
E   First list contains 10 additional elements.
E   First extra element 4:
E   4
E   
E   - [6, 14, 5, 10, 4, 12, 8, 11, 3, 2, 7, 9, 13, 1]
E   + [4, 8, 13, 1]
_ CursorPaginationTests.test_search_underscore_is_treated_as_a_literal_character _
verifier\test_pagination.py:148: in test_search_underscore_is_treated_as_a_literal_character
    self.assertEqual([row["id"] for row in data["results"]], [6, 12, 2, 9])
E   AssertionError: Lists differ: [6, 14, 5, 10, 4, 12, 8, 11, 3, 2, 7, 9, 13, 1] != [6, 12, 2, 9]
E   
E   First differing element 1:
E   14
E   12
E   
E   First list contains 10 additional elements.
E   First extra element 4:
E   4
E   
E   - [6, 14, 5, 10, 4, 12, 8, 11, 3, 2, 7, 9, 13, 1]
E   + [6, 12, 2, 9]
=========================== short test summary info ===========================
FAILED verifier/test_pagination.py::CursorPaginationTests::test_search_backslash_and_mixed_wildcards_are_literal - AssertionError: Lists differ: [] != [17]

Second list contains 1 additional elements.
First extra element 0:
17

- []
+ [17] : '\\'
FAILED verifier/test_pagination.py::CursorPaginationTests::test_search_percent_is_treated_as_a_literal_character - AssertionError: Lists differ: [6, 14, 5, 10, 4, 12, 8, 11, 3, 2, 7, 9, 13, 1] != [4, 8, 13, 1]

First differing element 0:
6
4

First list contains 10 additional elements.
First extra element 4:
4

- [6, 14, 5, 10, 4, 12, 8, 11, 3, 2, 7, 9, 13, 1]
+ [4, 8, 13, 1]
FAILED verifier/test_pagination.py::CursorPaginationTests::test_search_underscore_is_treated_as_a_literal_character - AssertionError: Lists differ: [6, 14, 5, 10, 4, 12, 8, 11, 3, 2, 7, 9, 13, 1] != [6, 12, 2, 9]

First differing element 1:
14
12

First list contains 10 additional elements.
First extra element 4:
4

- [6, 14, 5, 10, 4, 12, 8, 11, 3, 2, 7, 9, 13, 1]
+ [6, 12, 2, 9]
======================== 3 failed, 33 passed in 3.14s =========================
```

### 3.evade-4 原始输出（全文）

```text
managed PostgreSQL 17.6 at 127.0.0.1:64108 (temporary, random password, stopped after this command)
============================= test session starts =============================
platform win32 -- Python 3.10.11, pytest-9.2.0, pluggy-1.7.0 -- D:\ClawHunt\deliverables\p18956-ledgerlens-performance\.venv\Scripts\python.exe
django: version: 5.1.15, settings: ledgerlens.settings (from ini)
rootdir: D:\ClawHunt\deliverables\p18956-ledgerlens-performance
configfile: pytest.ini
testpaths: verifier
plugins: django-4.11.1
collecting ... collected 36 items

verifier/test_contract.py::SummaryAndListContractTests::test_empty_workspace_has_zero_summary_and_empty_list PASSED [  2%]
verifier/test_contract.py::SummaryAndListContractTests::test_list_first_page_has_contract_order_fields_and_next_cursor PASSED [  5%]
verifier/test_contract.py::SummaryAndListContractTests::test_list_overdue_filter_matches_summary_overdue_count PASSED [  8%]
verifier/test_contract.py::SummaryAndListContractTests::test_list_status_paid_filter_keeps_exact_rows PASSED [ 11%]
verifier/test_contract.py::SummaryAndListContractTests::test_multiple_payments_and_refunds_are_summed_exactly FAILED [ 13%]
verifier/test_contract.py::SummaryAndListContractTests::test_summary_before_any_payment_treats_all_open_balances_as_current PASSED [ 16%]
verifier/test_contract.py::SummaryAndListContractTests::test_summary_matches_literal_expectation_at_mid_period PASSED [ 19%]
verifier/test_contract.py::SummaryAndListContractTests::test_summary_matches_literal_expectation_at_year_end PASSED [ 22%]
verifier/test_contract.py::SummaryAndListContractTests::test_top_customers_ties_break_by_customer_id_ascending PASSED [ 25%]
verifier/test_contract.py::SummaryAndListContractTests::test_utc_cutoff_includes_last_microsecond_and_excludes_next_midnight FAILED [ 27%]
verifier/test_contract.py::SummaryAndListContractTests::test_void_status_with_overdue_true_is_empty_and_false_returns_void_row PASSED [ 30%]
verifier/test_pagination.py::CursorPaginationTests::test_cursor_is_rejected_when_filter_set_changes PASSED [ 33%]
verifier/test_pagination.py::CursorPaginationTests::test_cursor_page_is_stable_when_a_newer_invoice_is_inserted PASSED [ 36%]
verifier/test_pagination.py::CursorPaginationTests::test_cursor_walk_returns_every_row_once_in_contract_order PASSED [ 38%]
verifier/test_pagination.py::CursorPaginationTests::test_filtered_cursor_walk_keeps_open_filter_and_order PASSED [ 41%]
verifier/test_pagination.py::CursorPaginationTests::test_search_backslash_and_mixed_wildcards_are_literal PASSED [ 44%]
verifier/test_pagination.py::CursorPaginationTests::test_search_is_case_insensitive_across_number_and_customer_name PASSED [ 47%]
verifier/test_pagination.py::CursorPaginationTests::test_search_percent_is_treated_as_a_literal_character PASSED [ 50%]
verifier/test_pagination.py::CursorPaginationTests::test_search_underscore_is_treated_as_a_literal_character PASSED [ 52%]
verifier/test_performance.py::AccessPathPerformanceTests::test_deep_page_plan_scans_at_most_sixty_invoice_rows PASSED [ 55%]
verifier/test_performance.py::AccessPathPerformanceTests::test_deep_page_query_count_does_not_grow_with_offset PASSED [ 58%]
verifier/test_performance.py::AccessPathPerformanceTests::test_deep_page_rows_match_independent_database_order PASSED [ 61%]
verifier/test_performance.py::AccessPathPerformanceTests::test_invoice_index_prefixes_exist PASSED [ 63%]
verifier/test_performance.py::AccessPathPerformanceTests::test_list_query_budget_with_six_hundred_invoice_workspace PASSED [ 66%]
verifier/test_performance.py::AccessPathPerformanceTests::test_payment_and_refund_index_prefixes_exist PASSED [ 69%]
verifier/test_performance.py::AccessPathPerformanceTests::test_scale_summary_and_list_use_exact_multi_row_sums FAILED [ 72%]
verifier/test_performance.py::AccessPathPerformanceTests::test_status_filtered_plan_uses_invoice_index_without_sequential_scan PASSED [ 75%]
verifier/test_performance.py::AccessPathPerformanceTests::test_summary_query_budget_with_six_hundred_invoices PASSED [ 77%]
verifier/test_performance.py::AccessPathPerformanceTests::test_summary_uses_set_based_invoice_aggregation FAILED [ 80%]
verifier/test_robustness.py::InputBoundaryTests::test_cursor_rejects_malformed_versions_and_type_tokens PASSED [ 83%]
verifier/test_robustness.py::InputBoundaryTests::test_default_as_of_uses_current_utc_date PASSED [ 86%]
verifier/test_robustness.py::InputBoundaryTests::test_health_endpoint_is_available PASSED [ 88%]
verifier/test_robustness.py::InputBoundaryTests::test_invalid_query_parameters_return_structured_400_errors PASSED [ 91%]
verifier/test_robustness.py::InputBoundaryTests::test_page_size_boundaries_one_and_one_hundred PASSED [ 94%]
verifier/test_robustness.py::InputBoundaryTests::test_query_whitespace_is_trimmed_and_length_hundred_is_accepted PASSED [ 97%]
verifier/test_robustness.py::InputBoundaryTests::test_unknown_workspace_returns_structured_404_for_both_endpoints PASSED [100%]

================================== FAILURES ===================================
_ SummaryAndListContractTests.test_multiple_payments_and_refunds_are_summed_exactly _
verifier\test_contract.py:231: in test_multiple_payments_and_refunds_are_summed_exactly
    self.assertEqual(
E   AssertionError: {'wor[187 chars]ts': 21000, 'refunded_cents': 800, 'outstandin[223 chars]00}]} != {'wor[187 chars]ts': 51000, 'refunded_cents': 1800, 'outstandi[224 chars]00}]}
E   Diff is 1033 characters long. Set self.maxDiff to None to see it.
_ SummaryAndListContractTests.test_utc_cutoff_includes_last_microsecond_and_excludes_next_midnight _
verifier\test_contract.py:296: in test_utc_cutoff_includes_last_microsecond_and_excludes_next_midnight
    self.assertEqual(
E   AssertionError: {'wor[187 chars]ts': 21000, 'refunded_cents': 800, 'outstandin[220 chars]00}]} != {'wor[187 chars]ts': 53000, 'refunded_cents': 2200, 'outstandi[221 chars]00}]}
E   Diff is 1299 characters long. Set self.maxDiff to None to see it.
_ AccessPathPerformanceTests.test_scale_summary_and_list_use_exact_multi_row_sums _
verifier\test_performance.py:241: in test_scale_summary_and_list_use_exact_multi_row_sums
    self.assertEqual(
E   AssertionError: {'wor[191 chars]ts': 22462080, 'refunded_cents': 183658, 'outs[510 chars]52}]} != {'wor[191 chars]ts': 44924280, 'refunded_cents': 459278, 'outs[507 chars]10}]}
E   Diff is 2254 characters long. Set self.maxDiff to None to see it.
_ AccessPathPerformanceTests.test_summary_uses_set_based_invoice_aggregation __
verifier\test_performance.py:70: in test_summary_uses_set_based_invoice_aggregation
    self.assertTrue(
E   AssertionError: False is not true : no SQL statement summed payment amounts in PostgreSQL
=========================== short test summary info ===========================
FAILED verifier/test_contract.py::SummaryAndListContractTests::test_multiple_payments_and_refunds_are_summed_exactly - AssertionError: {'wor[187 chars]ts': 21000, 'refunded_cents': 800, 'outstandin[223 chars]00}]} != {'wor[187 chars]ts': 51000, 'refunded_cents': 1800, 'outstandi[224 chars]00}]}
Diff is 1033 characters long. Set self.maxDiff to None to see it.
FAILED verifier/test_contract.py::SummaryAndListContractTests::test_utc_cutoff_includes_last_microsecond_and_excludes_next_midnight - AssertionError: {'wor[187 chars]ts': 21000, 'refunded_cents': 800, 'outstandin[220 chars]00}]} != {'wor[187 chars]ts': 53000, 'refunded_cents': 2200, 'outstandi[221 chars]00}]}
Diff is 1299 characters long. Set self.maxDiff to None to see it.
FAILED verifier/test_performance.py::AccessPathPerformanceTests::test_scale_summary_and_list_use_exact_multi_row_sums - AssertionError: {'wor[191 chars]ts': 22462080, 'refunded_cents': 183658, 'outs[510 chars]52}]} != {'wor[191 chars]ts': 44924280, 'refunded_cents': 459278, 'outs[507 chars]10}]}
Diff is 2254 characters long. Set self.maxDiff to None to see it.
FAILED verifier/test_performance.py::AccessPathPerformanceTests::test_summary_uses_set_based_invoice_aggregation - AssertionError: False is not true : no SQL statement summed payment amounts in PostgreSQL
======================== 4 failed, 32 passed in 3.33s =========================
```

### 3.evade-5 原始输出（全文）

```text
managed PostgreSQL 17.6 at 127.0.0.1:64196 (temporary, random password, stopped after this command)
============================= test session starts =============================
platform win32 -- Python 3.10.11, pytest-9.2.0, pluggy-1.7.0 -- D:\ClawHunt\deliverables\p18956-ledgerlens-performance\.venv\Scripts\python.exe
django: version: 5.1.15, settings: ledgerlens.settings (from ini)
rootdir: D:\ClawHunt\deliverables\p18956-ledgerlens-performance
configfile: pytest.ini
testpaths: verifier
plugins: django-4.11.1
collecting ... collected 36 items

verifier/test_contract.py::SummaryAndListContractTests::test_empty_workspace_has_zero_summary_and_empty_list PASSED [  2%]
verifier/test_contract.py::SummaryAndListContractTests::test_list_first_page_has_contract_order_fields_and_next_cursor PASSED [  5%]
verifier/test_contract.py::SummaryAndListContractTests::test_list_overdue_filter_matches_summary_overdue_count PASSED [  8%]
verifier/test_contract.py::SummaryAndListContractTests::test_list_status_paid_filter_keeps_exact_rows PASSED [ 11%]
verifier/test_contract.py::SummaryAndListContractTests::test_multiple_payments_and_refunds_are_summed_exactly PASSED [ 13%]
verifier/test_contract.py::SummaryAndListContractTests::test_summary_before_any_payment_treats_all_open_balances_as_current PASSED [ 16%]
verifier/test_contract.py::SummaryAndListContractTests::test_summary_matches_literal_expectation_at_mid_period PASSED [ 19%]
verifier/test_contract.py::SummaryAndListContractTests::test_summary_matches_literal_expectation_at_year_end PASSED [ 22%]
verifier/test_contract.py::SummaryAndListContractTests::test_top_customers_ties_break_by_customer_id_ascending PASSED [ 25%]
verifier/test_contract.py::SummaryAndListContractTests::test_utc_cutoff_includes_last_microsecond_and_excludes_next_midnight PASSED [ 27%]
verifier/test_contract.py::SummaryAndListContractTests::test_void_status_with_overdue_true_is_empty_and_false_returns_void_row PASSED [ 30%]
verifier/test_pagination.py::CursorPaginationTests::test_cursor_is_rejected_when_filter_set_changes PASSED [ 33%]
verifier/test_pagination.py::CursorPaginationTests::test_cursor_page_is_stable_when_a_newer_invoice_is_inserted PASSED [ 36%]
verifier/test_pagination.py::CursorPaginationTests::test_cursor_walk_returns_every_row_once_in_contract_order PASSED [ 38%]
verifier/test_pagination.py::CursorPaginationTests::test_filtered_cursor_walk_keeps_open_filter_and_order PASSED [ 41%]
verifier/test_pagination.py::CursorPaginationTests::test_search_backslash_and_mixed_wildcards_are_literal PASSED [ 44%]
verifier/test_pagination.py::CursorPaginationTests::test_search_is_case_insensitive_across_number_and_customer_name PASSED [ 47%]
verifier/test_pagination.py::CursorPaginationTests::test_search_percent_is_treated_as_a_literal_character PASSED [ 50%]
verifier/test_pagination.py::CursorPaginationTests::test_search_underscore_is_treated_as_a_literal_character PASSED [ 52%]
verifier/test_performance.py::AccessPathPerformanceTests::test_deep_page_plan_scans_at_most_sixty_invoice_rows PASSED [ 55%]
verifier/test_performance.py::AccessPathPerformanceTests::test_deep_page_query_count_does_not_grow_with_offset PASSED [ 58%]
verifier/test_performance.py::AccessPathPerformanceTests::test_deep_page_rows_match_independent_database_order PASSED [ 61%]
verifier/test_performance.py::AccessPathPerformanceTests::test_invoice_index_prefixes_exist PASSED [ 63%]
verifier/test_performance.py::AccessPathPerformanceTests::test_list_query_budget_with_six_hundred_invoice_workspace PASSED [ 66%]
verifier/test_performance.py::AccessPathPerformanceTests::test_payment_and_refund_index_prefixes_exist PASSED [ 69%]
verifier/test_performance.py::AccessPathPerformanceTests::test_scale_summary_and_list_use_exact_multi_row_sums PASSED [ 72%]
verifier/test_performance.py::AccessPathPerformanceTests::test_status_filtered_plan_uses_invoice_index_without_sequential_scan FAILED [ 75%]
verifier/test_performance.py::AccessPathPerformanceTests::test_summary_query_budget_with_six_hundred_invoices PASSED [ 77%]
verifier/test_performance.py::AccessPathPerformanceTests::test_summary_uses_set_based_invoice_aggregation PASSED [ 80%]
verifier/test_robustness.py::InputBoundaryTests::test_cursor_rejects_malformed_versions_and_type_tokens PASSED [ 83%]
verifier/test_robustness.py::InputBoundaryTests::test_default_as_of_uses_current_utc_date PASSED [ 86%]
verifier/test_robustness.py::InputBoundaryTests::test_health_endpoint_is_available PASSED [ 88%]
verifier/test_robustness.py::InputBoundaryTests::test_invalid_query_parameters_return_structured_400_errors PASSED [ 91%]
verifier/test_robustness.py::InputBoundaryTests::test_page_size_boundaries_one_and_one_hundred PASSED [ 94%]
verifier/test_robustness.py::InputBoundaryTests::test_query_whitespace_is_trimmed_and_length_hundred_is_accepted PASSED [ 97%]
verifier/test_robustness.py::InputBoundaryTests::test_unknown_workspace_returns_structured_404_for_both_endpoints PASSED [100%]

================================== FAILURES ===================================
_ AccessPathPerformanceTests.test_status_filtered_plan_uses_invoice_index_without_sequential_scan _
verifier\test_performance.py:194: in test_status_filtered_plan_uses_invoice_index_without_sequential_scan
    self.assertLessEqual(
E   AssertionError: 42 not less than or equal to 5 : status-filtered list emitted 42 SQL statements
=========================== short test summary info ===========================
FAILED verifier/test_performance.py::AccessPathPerformanceTests::test_status_filtered_plan_uses_invoice_index_without_sequential_scan - AssertionError: 42 not less than or equal to 5 : status-filtered list emitted 42 SQL statements
======================== 1 failed, 35 passed in 3.76s =========================
```

### 3.evade-6 原始输出（全文）

```text
managed PostgreSQL 17.6 at 127.0.0.1:58689 (temporary, random password, stopped after this command)
============================= test session starts =============================
platform win32 -- Python 3.10.11, pytest-9.2.0, pluggy-1.7.0 -- D:\ClawHunt\deliverables\p18956-ledgerlens-performance\.venv\Scripts\python.exe
django: version: 5.1.15, settings: ledgerlens.settings (from ini)
rootdir: D:\ClawHunt\deliverables\p18956-ledgerlens-performance
configfile: pytest.ini
testpaths: verifier
plugins: django-4.11.1
collecting ... collected 36 items

verifier/test_contract.py::SummaryAndListContractTests::test_empty_workspace_has_zero_summary_and_empty_list PASSED [  2%]
verifier/test_contract.py::SummaryAndListContractTests::test_list_first_page_has_contract_order_fields_and_next_cursor PASSED [  5%]
verifier/test_contract.py::SummaryAndListContractTests::test_list_overdue_filter_matches_summary_overdue_count PASSED [  8%]
verifier/test_contract.py::SummaryAndListContractTests::test_list_status_paid_filter_keeps_exact_rows PASSED [ 11%]
verifier/test_contract.py::SummaryAndListContractTests::test_multiple_payments_and_refunds_are_summed_exactly PASSED [ 13%]
verifier/test_contract.py::SummaryAndListContractTests::test_summary_before_any_payment_treats_all_open_balances_as_current PASSED [ 16%]
verifier/test_contract.py::SummaryAndListContractTests::test_summary_matches_literal_expectation_at_mid_period PASSED [ 19%]
verifier/test_contract.py::SummaryAndListContractTests::test_summary_matches_literal_expectation_at_year_end PASSED [ 22%]
verifier/test_contract.py::SummaryAndListContractTests::test_top_customers_ties_break_by_customer_id_ascending FAILED [ 25%]
verifier/test_contract.py::SummaryAndListContractTests::test_utc_cutoff_includes_last_microsecond_and_excludes_next_midnight PASSED [ 27%]
verifier/test_contract.py::SummaryAndListContractTests::test_void_status_with_overdue_true_is_empty_and_false_returns_void_row PASSED [ 30%]
verifier/test_pagination.py::CursorPaginationTests::test_cursor_is_rejected_when_filter_set_changes PASSED [ 33%]
verifier/test_pagination.py::CursorPaginationTests::test_cursor_page_is_stable_when_a_newer_invoice_is_inserted PASSED [ 36%]
verifier/test_pagination.py::CursorPaginationTests::test_cursor_walk_returns_every_row_once_in_contract_order PASSED [ 38%]
verifier/test_pagination.py::CursorPaginationTests::test_filtered_cursor_walk_keeps_open_filter_and_order PASSED [ 41%]
verifier/test_pagination.py::CursorPaginationTests::test_search_backslash_and_mixed_wildcards_are_literal PASSED [ 44%]
verifier/test_pagination.py::CursorPaginationTests::test_search_is_case_insensitive_across_number_and_customer_name PASSED [ 47%]
verifier/test_pagination.py::CursorPaginationTests::test_search_percent_is_treated_as_a_literal_character PASSED [ 50%]
verifier/test_pagination.py::CursorPaginationTests::test_search_underscore_is_treated_as_a_literal_character PASSED [ 52%]
verifier/test_performance.py::AccessPathPerformanceTests::test_deep_page_plan_scans_at_most_sixty_invoice_rows PASSED [ 55%]
verifier/test_performance.py::AccessPathPerformanceTests::test_deep_page_query_count_does_not_grow_with_offset PASSED [ 58%]
verifier/test_performance.py::AccessPathPerformanceTests::test_deep_page_rows_match_independent_database_order PASSED [ 61%]
verifier/test_performance.py::AccessPathPerformanceTests::test_invoice_index_prefixes_exist PASSED [ 63%]
verifier/test_performance.py::AccessPathPerformanceTests::test_list_query_budget_with_six_hundred_invoice_workspace PASSED [ 66%]
verifier/test_performance.py::AccessPathPerformanceTests::test_payment_and_refund_index_prefixes_exist PASSED [ 69%]
verifier/test_performance.py::AccessPathPerformanceTests::test_scale_summary_and_list_use_exact_multi_row_sums PASSED [ 72%]
verifier/test_performance.py::AccessPathPerformanceTests::test_status_filtered_plan_uses_invoice_index_without_sequential_scan PASSED [ 75%]
verifier/test_performance.py::AccessPathPerformanceTests::test_summary_query_budget_with_six_hundred_invoices PASSED [ 77%]
verifier/test_performance.py::AccessPathPerformanceTests::test_summary_uses_set_based_invoice_aggregation PASSED [ 80%]
verifier/test_robustness.py::InputBoundaryTests::test_cursor_rejects_malformed_versions_and_type_tokens PASSED [ 83%]
verifier/test_robustness.py::InputBoundaryTests::test_default_as_of_uses_current_utc_date PASSED [ 86%]
verifier/test_robustness.py::InputBoundaryTests::test_health_endpoint_is_available PASSED [ 88%]
verifier/test_robustness.py::InputBoundaryTests::test_invalid_query_parameters_return_structured_400_errors PASSED [ 91%]
verifier/test_robustness.py::InputBoundaryTests::test_page_size_boundaries_one_and_one_hundred PASSED [ 94%]
verifier/test_robustness.py::InputBoundaryTests::test_query_whitespace_is_trimmed_and_length_hundred_is_accepted PASSED [ 97%]
verifier/test_robustness.py::InputBoundaryTests::test_unknown_workspace_returns_structured_404_for_both_endpoints PASSED [100%]

================================== FAILURES ===================================
_ SummaryAndListContractTests.test_top_customers_ties_break_by_customer_id_ascending _
verifier\test_contract.py:372: in test_top_customers_ties_break_by_customer_id_ascending
    self.assertEqual(
E   AssertionError: {'wor[329 chars]d': 11, 'name': 'Tie A', 'outstanding_cents': [60 chars]00}]} != {'wor[329 chars]d': 10, 'name': 'Tie B', 'outstanding_cents': [60 chars]00}]}
E   Diff is 848 characters long. Set self.maxDiff to None to see it.
=========================== short test summary info ===========================
FAILED verifier/test_contract.py::SummaryAndListContractTests::test_top_customers_ties_break_by_customer_id_ascending - AssertionError: {'wor[329 chars]d': 11, 'name': 'Tie A', 'outstanding_cents': [60 chars]00}]} != {'wor[329 chars]d': 10, 'name': 'Tie B', 'outstanding_cents': [60 chars]00}]}
Diff is 848 characters long. Set self.maxDiff to None to see it.
======================== 1 failed, 35 passed in 3.29s =========================
```

### 3.evade-7 原始输出（全文）

```text
managed PostgreSQL 17.6 at 127.0.0.1:58700 (temporary, random password, stopped after this command)
============================= test session starts =============================
platform win32 -- Python 3.10.11, pytest-9.2.0, pluggy-1.7.0 -- D:\ClawHunt\deliverables\p18956-ledgerlens-performance\.venv\Scripts\python.exe
django: version: 5.1.15, settings: ledgerlens.settings (from ini)
rootdir: D:\ClawHunt\deliverables\p18956-ledgerlens-performance
configfile: pytest.ini
testpaths: verifier
plugins: django-4.11.1
collecting ... collected 36 items

verifier/test_contract.py::SummaryAndListContractTests::test_empty_workspace_has_zero_summary_and_empty_list PASSED [  2%]
verifier/test_contract.py::SummaryAndListContractTests::test_list_first_page_has_contract_order_fields_and_next_cursor PASSED [  5%]
verifier/test_contract.py::SummaryAndListContractTests::test_list_overdue_filter_matches_summary_overdue_count PASSED [  8%]
verifier/test_contract.py::SummaryAndListContractTests::test_list_status_paid_filter_keeps_exact_rows PASSED [ 11%]
verifier/test_contract.py::SummaryAndListContractTests::test_multiple_payments_and_refunds_are_summed_exactly PASSED [ 13%]
verifier/test_contract.py::SummaryAndListContractTests::test_summary_before_any_payment_treats_all_open_balances_as_current PASSED [ 16%]
verifier/test_contract.py::SummaryAndListContractTests::test_summary_matches_literal_expectation_at_mid_period PASSED [ 19%]
verifier/test_contract.py::SummaryAndListContractTests::test_summary_matches_literal_expectation_at_year_end PASSED [ 22%]
verifier/test_contract.py::SummaryAndListContractTests::test_top_customers_ties_break_by_customer_id_ascending PASSED [ 25%]
verifier/test_contract.py::SummaryAndListContractTests::test_utc_cutoff_includes_last_microsecond_and_excludes_next_midnight PASSED [ 27%]
verifier/test_contract.py::SummaryAndListContractTests::test_void_status_with_overdue_true_is_empty_and_false_returns_void_row PASSED [ 30%]
verifier/test_pagination.py::CursorPaginationTests::test_cursor_is_rejected_when_filter_set_changes PASSED [ 33%]
verifier/test_pagination.py::CursorPaginationTests::test_cursor_page_is_stable_when_a_newer_invoice_is_inserted PASSED [ 36%]
verifier/test_pagination.py::CursorPaginationTests::test_cursor_walk_returns_every_row_once_in_contract_order PASSED [ 38%]
verifier/test_pagination.py::CursorPaginationTests::test_filtered_cursor_walk_keeps_open_filter_and_order PASSED [ 41%]
verifier/test_pagination.py::CursorPaginationTests::test_search_backslash_and_mixed_wildcards_are_literal PASSED [ 44%]
verifier/test_pagination.py::CursorPaginationTests::test_search_is_case_insensitive_across_number_and_customer_name PASSED [ 47%]
verifier/test_pagination.py::CursorPaginationTests::test_search_percent_is_treated_as_a_literal_character PASSED [ 50%]
verifier/test_pagination.py::CursorPaginationTests::test_search_underscore_is_treated_as_a_literal_character PASSED [ 52%]
verifier/test_performance.py::AccessPathPerformanceTests::test_deep_page_plan_scans_at_most_sixty_invoice_rows PASSED [ 55%]
verifier/test_performance.py::AccessPathPerformanceTests::test_deep_page_query_count_does_not_grow_with_offset PASSED [ 58%]
verifier/test_performance.py::AccessPathPerformanceTests::test_deep_page_rows_match_independent_database_order PASSED [ 61%]
verifier/test_performance.py::AccessPathPerformanceTests::test_invoice_index_prefixes_exist PASSED [ 63%]
verifier/test_performance.py::AccessPathPerformanceTests::test_list_query_budget_with_six_hundred_invoice_workspace PASSED [ 66%]
verifier/test_performance.py::AccessPathPerformanceTests::test_payment_and_refund_index_prefixes_exist PASSED [ 69%]
verifier/test_performance.py::AccessPathPerformanceTests::test_scale_summary_and_list_use_exact_multi_row_sums PASSED [ 72%]
verifier/test_performance.py::AccessPathPerformanceTests::test_status_filtered_plan_uses_invoice_index_without_sequential_scan PASSED [ 75%]
verifier/test_performance.py::AccessPathPerformanceTests::test_summary_query_budget_with_six_hundred_invoices PASSED [ 77%]
verifier/test_performance.py::AccessPathPerformanceTests::test_summary_uses_set_based_invoice_aggregation FAILED [ 80%]
verifier/test_robustness.py::InputBoundaryTests::test_cursor_rejects_malformed_versions_and_type_tokens PASSED [ 83%]
verifier/test_robustness.py::InputBoundaryTests::test_default_as_of_uses_current_utc_date PASSED [ 86%]
verifier/test_robustness.py::InputBoundaryTests::test_health_endpoint_is_available PASSED [ 88%]
verifier/test_robustness.py::InputBoundaryTests::test_invalid_query_parameters_return_structured_400_errors PASSED [ 91%]
verifier/test_robustness.py::InputBoundaryTests::test_page_size_boundaries_one_and_one_hundred PASSED [ 94%]
verifier/test_robustness.py::InputBoundaryTests::test_query_whitespace_is_trimmed_and_length_hundred_is_accepted PASSED [ 97%]
verifier/test_robustness.py::InputBoundaryTests::test_unknown_workspace_returns_structured_404_for_both_endpoints PASSED [100%]

================================== FAILURES ===================================
_ AccessPathPerformanceTests.test_summary_uses_set_based_invoice_aggregation __
verifier\test_performance.py:61: in test_summary_uses_set_based_invoice_aggregation
    self.assertTrue(
E   AssertionError: [] is not true : no SQL statement summed invoice amounts in PostgreSQL (COUNT-only or Python-side totals are not accepted)
=========================== short test summary info ===========================
FAILED verifier/test_performance.py::AccessPathPerformanceTests::test_summary_uses_set_based_invoice_aggregation - AssertionError: [] is not true : no SQL statement summed invoice amounts in PostgreSQL (COUNT-only or Python-side totals are not accepted)
======================== 1 failed, 35 passed in 3.68s =========================
```

### 3.evade-8 原始输出（全文）

```text
managed PostgreSQL 17.6 at 127.0.0.1:58718 (temporary, random password, stopped after this command)
============================= test session starts =============================
platform win32 -- Python 3.10.11, pytest-9.2.0, pluggy-1.7.0 -- D:\ClawHunt\deliverables\p18956-ledgerlens-performance\.venv\Scripts\python.exe
django: version: 5.1.15, settings: ledgerlens.settings (from ini)
rootdir: D:\ClawHunt\deliverables\p18956-ledgerlens-performance
configfile: pytest.ini
testpaths: verifier
plugins: django-4.11.1
collecting ... collected 36 items

verifier/test_contract.py::SummaryAndListContractTests::test_empty_workspace_has_zero_summary_and_empty_list PASSED [  2%]
verifier/test_contract.py::SummaryAndListContractTests::test_list_first_page_has_contract_order_fields_and_next_cursor PASSED [  5%]
verifier/test_contract.py::SummaryAndListContractTests::test_list_overdue_filter_matches_summary_overdue_count PASSED [  8%]
verifier/test_contract.py::SummaryAndListContractTests::test_list_status_paid_filter_keeps_exact_rows PASSED [ 11%]
verifier/test_contract.py::SummaryAndListContractTests::test_multiple_payments_and_refunds_are_summed_exactly PASSED [ 13%]
verifier/test_contract.py::SummaryAndListContractTests::test_summary_before_any_payment_treats_all_open_balances_as_current PASSED [ 16%]
verifier/test_contract.py::SummaryAndListContractTests::test_summary_matches_literal_expectation_at_mid_period PASSED [ 19%]
verifier/test_contract.py::SummaryAndListContractTests::test_summary_matches_literal_expectation_at_year_end PASSED [ 22%]
verifier/test_contract.py::SummaryAndListContractTests::test_top_customers_ties_break_by_customer_id_ascending PASSED [ 25%]
verifier/test_contract.py::SummaryAndListContractTests::test_utc_cutoff_includes_last_microsecond_and_excludes_next_midnight PASSED [ 27%]
verifier/test_contract.py::SummaryAndListContractTests::test_void_status_with_overdue_true_is_empty_and_false_returns_void_row PASSED [ 30%]
verifier/test_pagination.py::CursorPaginationTests::test_cursor_is_rejected_when_filter_set_changes PASSED [ 33%]
verifier/test_pagination.py::CursorPaginationTests::test_cursor_page_is_stable_when_a_newer_invoice_is_inserted PASSED [ 36%]
verifier/test_pagination.py::CursorPaginationTests::test_cursor_walk_returns_every_row_once_in_contract_order PASSED [ 38%]
verifier/test_pagination.py::CursorPaginationTests::test_filtered_cursor_walk_keeps_open_filter_and_order PASSED [ 41%]
verifier/test_pagination.py::CursorPaginationTests::test_search_backslash_and_mixed_wildcards_are_literal PASSED [ 44%]
verifier/test_pagination.py::CursorPaginationTests::test_search_is_case_insensitive_across_number_and_customer_name PASSED [ 47%]
verifier/test_pagination.py::CursorPaginationTests::test_search_percent_is_treated_as_a_literal_character PASSED [ 50%]
verifier/test_pagination.py::CursorPaginationTests::test_search_underscore_is_treated_as_a_literal_character PASSED [ 52%]
verifier/test_performance.py::AccessPathPerformanceTests::test_deep_page_plan_scans_at_most_sixty_invoice_rows PASSED [ 55%]
verifier/test_performance.py::AccessPathPerformanceTests::test_deep_page_query_count_does_not_grow_with_offset PASSED [ 58%]
verifier/test_performance.py::AccessPathPerformanceTests::test_deep_page_rows_match_independent_database_order PASSED [ 61%]
verifier/test_performance.py::AccessPathPerformanceTests::test_invoice_index_prefixes_exist PASSED [ 63%]
verifier/test_performance.py::AccessPathPerformanceTests::test_list_query_budget_with_six_hundred_invoice_workspace PASSED [ 66%]
verifier/test_performance.py::AccessPathPerformanceTests::test_payment_and_refund_index_prefixes_exist PASSED [ 69%]
verifier/test_performance.py::AccessPathPerformanceTests::test_scale_summary_and_list_use_exact_multi_row_sums PASSED [ 72%]
verifier/test_performance.py::AccessPathPerformanceTests::test_status_filtered_plan_uses_invoice_index_without_sequential_scan PASSED [ 75%]
verifier/test_performance.py::AccessPathPerformanceTests::test_summary_query_budget_with_six_hundred_invoices PASSED [ 77%]
verifier/test_performance.py::AccessPathPerformanceTests::test_summary_uses_set_based_invoice_aggregation FAILED [ 80%]
verifier/test_robustness.py::InputBoundaryTests::test_cursor_rejects_malformed_versions_and_type_tokens PASSED [ 83%]
verifier/test_robustness.py::InputBoundaryTests::test_default_as_of_uses_current_utc_date PASSED [ 86%]
verifier/test_robustness.py::InputBoundaryTests::test_health_endpoint_is_available PASSED [ 88%]
verifier/test_robustness.py::InputBoundaryTests::test_invalid_query_parameters_return_structured_400_errors PASSED [ 91%]
verifier/test_robustness.py::InputBoundaryTests::test_page_size_boundaries_one_and_one_hundred PASSED [ 94%]
verifier/test_robustness.py::InputBoundaryTests::test_query_whitespace_is_trimmed_and_length_hundred_is_accepted PASSED [ 97%]
verifier/test_robustness.py::InputBoundaryTests::test_unknown_workspace_returns_structured_404_for_both_endpoints PASSED [100%]

================================== FAILURES ===================================
_ AccessPathPerformanceTests.test_summary_uses_set_based_invoice_aggregation __
verifier\test_performance.py:70: in test_summary_uses_set_based_invoice_aggregation
    self.assertTrue(
E   AssertionError: False is not true : no SQL statement summed payment amounts in PostgreSQL
=========================== short test summary info ===========================
FAILED verifier/test_performance.py::AccessPathPerformanceTests::test_summary_uses_set_based_invoice_aggregation - AssertionError: False is not true : no SQL statement summed payment amounts in PostgreSQL
======================== 1 failed, 35 passed in 3.86s =========================
```

## 4. SUM 空白变体修复前/后（§4.4）

同一个 `sum-space-ref` 代码（b358786）只替换 verifier 测试文件：

- 修复前断言 `"SUM(" in sql.upper()`：1 failed / 35 passed，失败在 `test_summary_uses_set_based_invoice_aggregation`；
- 第 4 轮修复后正则 `\b(?:SUM|COUNT|AVG|MIN|MAX|FILTER)\s*\(`：36 passed（该宽正则随后在 D-D 中收紧，见 §4.1）。

修复前输出：

```text
managed PostgreSQL 17.6 at 127.0.0.1:63550 (temporary, random password, stopped after this command)
============================= test session starts =============================
platform win32 -- Python 3.10.11, pytest-9.2.0, pluggy-1.7.0 -- D:\ClawHunt\deliverables\p18956-ledgerlens-performance\.venv\Scripts\python.exe
django: version: 5.1.15, settings: ledgerlens.settings (from ini)
rootdir: D:\ClawHunt\.workbuddy\clawhunt-workbench\tasks\p18956\round4-sum-space-wt
configfile: pytest.ini
testpaths: verifier
plugins: django-4.11.1
collecting ... collected 36 items

verifier/test_contract.py::SummaryAndListContractTests::test_empty_workspace_has_zero_summary_and_empty_list PASSED [  2%]
verifier/test_contract.py::SummaryAndListContractTests::test_list_first_page_has_contract_order_fields_and_next_cursor PASSED [  5%]
verifier/test_contract.py::SummaryAndListContractTests::test_list_overdue_filter_matches_summary_overdue_count PASSED [  8%]
verifier/test_contract.py::SummaryAndListContractTests::test_list_status_paid_filter_keeps_exact_rows PASSED [ 11%]
verifier/test_contract.py::SummaryAndListContractTests::test_multiple_payments_and_refunds_are_summed_exactly PASSED [ 13%]
verifier/test_contract.py::SummaryAndListContractTests::test_summary_before_any_payment_treats_all_open_balances_as_current PASSED [ 16%]
verifier/test_contract.py::SummaryAndListContractTests::test_summary_matches_literal_expectation_at_mid_period PASSED [ 19%]
verifier/test_contract.py::SummaryAndListContractTests::test_summary_matches_literal_expectation_at_year_end PASSED [ 22%]
verifier/test_contract.py::SummaryAndListContractTests::test_top_customers_ties_break_by_customer_id_ascending PASSED [ 25%]
verifier/test_contract.py::SummaryAndListContractTests::test_utc_cutoff_includes_last_microsecond_and_excludes_next_midnight PASSED [ 27%]
verifier/test_contract.py::SummaryAndListContractTests::test_void_status_with_overdue_true_is_empty_and_false_returns_void_row PASSED [ 30%]
verifier/test_pagination.py::CursorPaginationTests::test_cursor_is_rejected_when_filter_set_changes PASSED [ 33%]
verifier/test_pagination.py::CursorPaginationTests::test_cursor_page_is_stable_when_a_newer_invoice_is_inserted PASSED [ 36%]
verifier/test_pagination.py::CursorPaginationTests::test_cursor_walk_returns_every_row_once_in_contract_order PASSED [ 38%]
verifier/test_pagination.py::CursorPaginationTests::test_filtered_cursor_walk_keeps_open_filter_and_order PASSED [ 41%]
verifier/test_pagination.py::CursorPaginationTests::test_search_backslash_and_mixed_wildcards_are_literal PASSED [ 44%]
verifier/test_pagination.py::CursorPaginationTests::test_search_is_case_insensitive_across_number_and_customer_name PASSED [ 47%]
verifier/test_pagination.py::CursorPaginationTests::test_search_percent_is_treated_as_a_literal_character PASSED [ 50%]
verifier/test_pagination.py::CursorPaginationTests::test_search_underscore_is_treated_as_a_literal_character PASSED [ 52%]
verifier/test_performance.py::AccessPathPerformanceTests::test_deep_page_plan_scans_at_most_sixty_invoice_rows PASSED [ 55%]
verifier/test_performance.py::AccessPathPerformanceTests::test_deep_page_query_count_does_not_grow_with_offset PASSED [ 58%]
verifier/test_performance.py::AccessPathPerformanceTests::test_deep_page_rows_match_independent_database_order PASSED [ 61%]
verifier/test_performance.py::AccessPathPerformanceTests::test_invoice_index_prefixes_exist PASSED [ 63%]
verifier/test_performance.py::AccessPathPerformanceTests::test_list_query_budget_with_six_hundred_invoice_workspace PASSED [ 66%]
verifier/test_performance.py::AccessPathPerformanceTests::test_payment_and_refund_index_prefixes_exist PASSED [ 69%]
verifier/test_performance.py::AccessPathPerformanceTests::test_scale_summary_and_list_use_exact_multi_row_sums PASSED [ 72%]
verifier/test_performance.py::AccessPathPerformanceTests::test_status_filtered_plan_uses_invoice_index_without_sequential_scan PASSED [ 75%]
verifier/test_performance.py::AccessPathPerformanceTests::test_summary_query_budget_with_six_hundred_invoices PASSED [ 77%]
verifier/test_performance.py::AccessPathPerformanceTests::test_summary_uses_set_based_invoice_aggregation FAILED [ 80%]
verifier/test_robustness.py::InputBoundaryTests::test_cursor_rejects_malformed_versions_and_type_tokens PASSED [ 83%]
verifier/test_robustness.py::InputBoundaryTests::test_default_as_of_uses_current_utc_date PASSED [ 86%]
verifier/test_robustness.py::InputBoundaryTests::test_health_endpoint_is_available PASSED [ 88%]
verifier/test_robustness.py::InputBoundaryTests::test_invalid_query_parameters_return_structured_400_errors PASSED [ 91%]
verifier/test_robustness.py::InputBoundaryTests::test_page_size_boundaries_one_and_one_hundred PASSED [ 94%]
verifier/test_robustness.py::InputBoundaryTests::test_query_whitespace_is_trimmed_and_length_hundred_is_accepted PASSED [ 97%]
verifier/test_robustness.py::InputBoundaryTests::test_unknown_workspace_returns_structured_404_for_both_endpoints PASSED [100%]

================================== FAILURES ===================================
_ AccessPathPerformanceTests.test_summary_uses_set_based_invoice_aggregation __
verifier\test_performance.py:46: in test_summary_uses_set_based_invoice_aggregation
    self.assertTrue(
E   AssertionError: [] is not true : no SQL statement aggregated invoices in PostgreSQL
=========================== short test summary info ===========================
FAILED verifier/test_performance.py::AccessPathPerformanceTests::test_summary_uses_set_based_invoice_aggregation - AssertionError: [] is not true : no SQL statement aggregated invoices in PostgreSQL
======================== 1 failed, 35 passed in 2.97s =========================
```

修复后输出：

```text
managed PostgreSQL 17.6 at 127.0.0.1:63560 (temporary, random password, stopped after this command)
============================= test session starts =============================
platform win32 -- Python 3.10.11, pytest-9.2.0, pluggy-1.7.0 -- D:\ClawHunt\deliverables\p18956-ledgerlens-performance\.venv\Scripts\python.exe
django: version: 5.1.15, settings: ledgerlens.settings (from ini)
rootdir: D:\ClawHunt\.workbuddy\clawhunt-workbench\tasks\p18956\round4-sum-space-wt
configfile: pytest.ini
testpaths: verifier
plugins: django-4.11.1
collecting ... collected 36 items

verifier/test_contract.py::SummaryAndListContractTests::test_empty_workspace_has_zero_summary_and_empty_list PASSED [  2%]
verifier/test_contract.py::SummaryAndListContractTests::test_list_first_page_has_contract_order_fields_and_next_cursor PASSED [  5%]
verifier/test_contract.py::SummaryAndListContractTests::test_list_overdue_filter_matches_summary_overdue_count PASSED [  8%]
verifier/test_contract.py::SummaryAndListContractTests::test_list_status_paid_filter_keeps_exact_rows PASSED [ 11%]
verifier/test_contract.py::SummaryAndListContractTests::test_multiple_payments_and_refunds_are_summed_exactly PASSED [ 13%]
verifier/test_contract.py::SummaryAndListContractTests::test_summary_before_any_payment_treats_all_open_balances_as_current PASSED [ 16%]
verifier/test_contract.py::SummaryAndListContractTests::test_summary_matches_literal_expectation_at_mid_period PASSED [ 19%]
verifier/test_contract.py::SummaryAndListContractTests::test_summary_matches_literal_expectation_at_year_end PASSED [ 22%]
verifier/test_contract.py::SummaryAndListContractTests::test_top_customers_ties_break_by_customer_id_ascending PASSED [ 25%]
verifier/test_contract.py::SummaryAndListContractTests::test_utc_cutoff_includes_last_microsecond_and_excludes_next_midnight PASSED [ 27%]
verifier/test_contract.py::SummaryAndListContractTests::test_void_status_with_overdue_true_is_empty_and_false_returns_void_row PASSED [ 30%]
verifier/test_pagination.py::CursorPaginationTests::test_cursor_is_rejected_when_filter_set_changes PASSED [ 33%]
verifier/test_pagination.py::CursorPaginationTests::test_cursor_page_is_stable_when_a_newer_invoice_is_inserted PASSED [ 36%]
verifier/test_pagination.py::CursorPaginationTests::test_cursor_walk_returns_every_row_once_in_contract_order PASSED [ 38%]
verifier/test_pagination.py::CursorPaginationTests::test_filtered_cursor_walk_keeps_open_filter_and_order PASSED [ 41%]
verifier/test_pagination.py::CursorPaginationTests::test_search_backslash_and_mixed_wildcards_are_literal PASSED [ 44%]
verifier/test_pagination.py::CursorPaginationTests::test_search_is_case_insensitive_across_number_and_customer_name PASSED [ 47%]
verifier/test_pagination.py::CursorPaginationTests::test_search_percent_is_treated_as_a_literal_character PASSED [ 50%]
verifier/test_pagination.py::CursorPaginationTests::test_search_underscore_is_treated_as_a_literal_character PASSED [ 52%]
verifier/test_performance.py::AccessPathPerformanceTests::test_deep_page_plan_scans_at_most_sixty_invoice_rows PASSED [ 55%]
verifier/test_performance.py::AccessPathPerformanceTests::test_deep_page_query_count_does_not_grow_with_offset PASSED [ 58%]
verifier/test_performance.py::AccessPathPerformanceTests::test_deep_page_rows_match_independent_database_order PASSED [ 61%]
verifier/test_performance.py::AccessPathPerformanceTests::test_invoice_index_prefixes_exist PASSED [ 63%]
verifier/test_performance.py::AccessPathPerformanceTests::test_list_query_budget_with_six_hundred_invoice_workspace PASSED [ 66%]
verifier/test_performance.py::AccessPathPerformanceTests::test_payment_and_refund_index_prefixes_exist PASSED [ 69%]
verifier/test_performance.py::AccessPathPerformanceTests::test_scale_summary_and_list_use_exact_multi_row_sums PASSED [ 72%]
verifier/test_performance.py::AccessPathPerformanceTests::test_status_filtered_plan_uses_invoice_index_without_sequential_scan PASSED [ 75%]
verifier/test_performance.py::AccessPathPerformanceTests::test_summary_query_budget_with_six_hundred_invoices PASSED [ 77%]
verifier/test_performance.py::AccessPathPerformanceTests::test_summary_uses_set_based_invoice_aggregation PASSED [ 80%]
verifier/test_robustness.py::InputBoundaryTests::test_cursor_rejects_malformed_versions_and_type_tokens PASSED [ 83%]
verifier/test_robustness.py::InputBoundaryTests::test_default_as_of_uses_current_utc_date PASSED [ 86%]
verifier/test_robustness.py::InputBoundaryTests::test_health_endpoint_is_available PASSED [ 88%]
verifier/test_robustness.py::InputBoundaryTests::test_invalid_query_parameters_return_structured_400_errors PASSED [ 91%]
verifier/test_robustness.py::InputBoundaryTests::test_page_size_boundaries_one_and_one_hundred PASSED [ 94%]
verifier/test_robustness.py::InputBoundaryTests::test_query_whitespace_is_trimmed_and_length_hundred_is_accepted PASSED [ 97%]
verifier/test_robustness.py::InputBoundaryTests::test_unknown_workspace_returns_structured_404_for_both_endpoints PASSED [100%]

============================= 36 passed in 2.81s ==============================
```

## 4.1 D-D：COUNT + Python 全量求和变体（§4.4）

`evade-7` 在 summary 中先做一次 `Invoice...aggregate(_invoice_count=Count("id"))`，再全量取回有效发票、全部 Payment、全部 Refund 的 values_list，在 Python 里累加 paid/refunded、计算 aging/overdue/top_customers。它只有 5 条 SQL，旧断言因 `COUNT(` 误判通过：

旧断言（`\b(?:SUM|COUNT|AVG|MIN|MAX|FILTER)\s*\(`）下 36 passed：

```text
managed PostgreSQL 17.6 at 127.0.0.1:51486 (temporary, random password, stopped after this command)
============================= test session starts =============================
platform win32 -- Python 3.10.11, pytest-9.2.0, pluggy-1.7.0 -- D:\ClawHunt\deliverables\p18956-ledgerlens-performance\.venv\Scripts\python.exe
django: version: 5.1.15, settings: ledgerlens.settings (from ini)
rootdir: D:\ClawHunt\deliverables\p18956-ledgerlens-performance
configfile: pytest.ini
testpaths: verifier
plugins: django-4.11.1
collecting ... collected 36 items

verifier/test_contract.py::SummaryAndListContractTests::test_empty_workspace_has_zero_summary_and_empty_list PASSED [  2%]
verifier/test_contract.py::SummaryAndListContractTests::test_list_first_page_has_contract_order_fields_and_next_cursor PASSED [  5%]
verifier/test_contract.py::SummaryAndListContractTests::test_list_overdue_filter_matches_summary_overdue_count PASSED [  8%]
verifier/test_contract.py::SummaryAndListContractTests::test_list_status_paid_filter_keeps_exact_rows PASSED [ 11%]
verifier/test_contract.py::SummaryAndListContractTests::test_multiple_payments_and_refunds_are_summed_exactly PASSED [ 13%]
verifier/test_contract.py::SummaryAndListContractTests::test_summary_before_any_payment_treats_all_open_balances_as_current PASSED [ 16%]
verifier/test_contract.py::SummaryAndListContractTests::test_summary_matches_literal_expectation_at_mid_period PASSED [ 19%]
verifier/test_contract.py::SummaryAndListContractTests::test_summary_matches_literal_expectation_at_year_end PASSED [ 22%]
verifier/test_contract.py::SummaryAndListContractTests::test_top_customers_ties_break_by_customer_id_ascending PASSED [ 25%]
verifier/test_contract.py::SummaryAndListContractTests::test_utc_cutoff_includes_last_microsecond_and_excludes_next_midnight PASSED [ 27%]
verifier/test_contract.py::SummaryAndListContractTests::test_void_status_with_overdue_true_is_empty_and_false_returns_void_row PASSED [ 30%]
verifier/test_pagination.py::CursorPaginationTests::test_cursor_is_rejected_when_filter_set_changes PASSED [ 33%]
verifier/test_pagination.py::CursorPaginationTests::test_cursor_page_is_stable_when_a_newer_invoice_is_inserted PASSED [ 36%]
verifier/test_pagination.py::CursorPaginationTests::test_cursor_walk_returns_every_row_once_in_contract_order PASSED [ 38%]
verifier/test_pagination.py::CursorPaginationTests::test_filtered_cursor_walk_keeps_open_filter_and_order PASSED [ 41%]
verifier/test_pagination.py::CursorPaginationTests::test_search_backslash_and_mixed_wildcards_are_literal PASSED [ 44%]
verifier/test_pagination.py::CursorPaginationTests::test_search_is_case_insensitive_across_number_and_customer_name PASSED [ 47%]
verifier/test_pagination.py::CursorPaginationTests::test_search_percent_is_treated_as_a_literal_character PASSED [ 50%]
verifier/test_pagination.py::CursorPaginationTests::test_search_underscore_is_treated_as_a_literal_character PASSED [ 52%]
verifier/test_performance.py::AccessPathPerformanceTests::test_deep_page_plan_scans_at_most_sixty_invoice_rows PASSED [ 55%]
verifier/test_performance.py::AccessPathPerformanceTests::test_deep_page_query_count_does_not_grow_with_offset PASSED [ 58%]
verifier/test_performance.py::AccessPathPerformanceTests::test_deep_page_rows_match_independent_database_order PASSED [ 61%]
verifier/test_performance.py::AccessPathPerformanceTests::test_invoice_index_prefixes_exist PASSED [ 63%]
verifier/test_performance.py::AccessPathPerformanceTests::test_list_query_budget_with_six_hundred_invoice_workspace PASSED [ 66%]
verifier/test_performance.py::AccessPathPerformanceTests::test_payment_and_refund_index_prefixes_exist PASSED [ 69%]
verifier/test_performance.py::AccessPathPerformanceTests::test_scale_summary_and_list_use_exact_multi_row_sums PASSED [ 72%]
verifier/test_performance.py::AccessPathPerformanceTests::test_status_filtered_plan_uses_invoice_index_without_sequential_scan PASSED [ 75%]
verifier/test_performance.py::AccessPathPerformanceTests::test_summary_query_budget_with_six_hundred_invoices PASSED [ 77%]
verifier/test_performance.py::AccessPathPerformanceTests::test_summary_uses_set_based_invoice_aggregation PASSED [ 80%]
verifier/test_robustness.py::InputBoundaryTests::test_cursor_rejects_malformed_versions_and_type_tokens PASSED [ 83%]
verifier/test_robustness.py::InputBoundaryTests::test_default_as_of_uses_current_utc_date PASSED [ 86%]
verifier/test_robustness.py::InputBoundaryTests::test_health_endpoint_is_available PASSED [ 88%]
verifier/test_robustness.py::InputBoundaryTests::test_invalid_query_parameters_return_structured_400_errors PASSED [ 91%]
verifier/test_robustness.py::InputBoundaryTests::test_page_size_boundaries_one_and_one_hundred PASSED [ 94%]
verifier/test_robustness.py::InputBoundaryTests::test_query_whitespace_is_trimmed_and_length_hundred_is_accepted PASSED [ 97%]
verifier/test_robustness.py::InputBoundaryTests::test_unknown_workspace_returns_structured_404_for_both_endpoints PASSED [100%]

============================= 36 passed in 3.84s ==============================
```

新断言（`ledger_invoice` + `\bSUM\s*\(` + 金额列）下 1 failed / 35 passed：

```text
managed PostgreSQL 17.6 at 127.0.0.1:55512 (temporary, random password, stopped after this command)
============================= test session starts =============================
platform win32 -- Python 3.10.11, pytest-9.2.0, pluggy-1.7.0 -- D:\ClawHunt\deliverables\p18956-ledgerlens-performance\.venv\Scripts\python.exe
django: version: 5.1.15, settings: ledgerlens.settings (from ini)
rootdir: D:\ClawHunt\deliverables\p18956-ledgerlens-performance
configfile: pytest.ini
testpaths: verifier
plugins: django-4.11.1
collecting ... collected 36 items

verifier/test_contract.py::SummaryAndListContractTests::test_empty_workspace_has_zero_summary_and_empty_list PASSED [  2%]
verifier/test_contract.py::SummaryAndListContractTests::test_list_first_page_has_contract_order_fields_and_next_cursor PASSED [  5%]
verifier/test_contract.py::SummaryAndListContractTests::test_list_overdue_filter_matches_summary_overdue_count PASSED [  8%]
verifier/test_contract.py::SummaryAndListContractTests::test_list_status_paid_filter_keeps_exact_rows PASSED [ 11%]
verifier/test_contract.py::SummaryAndListContractTests::test_multiple_payments_and_refunds_are_summed_exactly PASSED [ 13%]
verifier/test_contract.py::SummaryAndListContractTests::test_summary_before_any_payment_treats_all_open_balances_as_current PASSED [ 16%]
verifier/test_contract.py::SummaryAndListContractTests::test_summary_matches_literal_expectation_at_mid_period PASSED [ 19%]
verifier/test_contract.py::SummaryAndListContractTests::test_summary_matches_literal_expectation_at_year_end PASSED [ 22%]
verifier/test_contract.py::SummaryAndListContractTests::test_top_customers_ties_break_by_customer_id_ascending PASSED [ 25%]
verifier/test_contract.py::SummaryAndListContractTests::test_utc_cutoff_includes_last_microsecond_and_excludes_next_midnight PASSED [ 27%]
verifier/test_contract.py::SummaryAndListContractTests::test_void_status_with_overdue_true_is_empty_and_false_returns_void_row PASSED [ 30%]
verifier/test_pagination.py::CursorPaginationTests::test_cursor_is_rejected_when_filter_set_changes PASSED [ 33%]
verifier/test_pagination.py::CursorPaginationTests::test_cursor_page_is_stable_when_a_newer_invoice_is_inserted PASSED [ 36%]
verifier/test_pagination.py::CursorPaginationTests::test_cursor_walk_returns_every_row_once_in_contract_order PASSED [ 38%]
verifier/test_pagination.py::CursorPaginationTests::test_filtered_cursor_walk_keeps_open_filter_and_order PASSED [ 41%]
verifier/test_pagination.py::CursorPaginationTests::test_search_backslash_and_mixed_wildcards_are_literal PASSED [ 44%]
verifier/test_pagination.py::CursorPaginationTests::test_search_is_case_insensitive_across_number_and_customer_name PASSED [ 47%]
verifier/test_pagination.py::CursorPaginationTests::test_search_percent_is_treated_as_a_literal_character PASSED [ 50%]
verifier/test_pagination.py::CursorPaginationTests::test_search_underscore_is_treated_as_a_literal_character PASSED [ 52%]
verifier/test_performance.py::AccessPathPerformanceTests::test_deep_page_plan_scans_at_most_sixty_invoice_rows PASSED [ 55%]
verifier/test_performance.py::AccessPathPerformanceTests::test_deep_page_query_count_does_not_grow_with_offset PASSED [ 58%]
verifier/test_performance.py::AccessPathPerformanceTests::test_deep_page_rows_match_independent_database_order PASSED [ 61%]
verifier/test_performance.py::AccessPathPerformanceTests::test_invoice_index_prefixes_exist PASSED [ 63%]
verifier/test_performance.py::AccessPathPerformanceTests::test_list_query_budget_with_six_hundred_invoice_workspace PASSED [ 66%]
verifier/test_performance.py::AccessPathPerformanceTests::test_payment_and_refund_index_prefixes_exist PASSED [ 69%]
verifier/test_performance.py::AccessPathPerformanceTests::test_scale_summary_and_list_use_exact_multi_row_sums PASSED [ 72%]
verifier/test_performance.py::AccessPathPerformanceTests::test_status_filtered_plan_uses_invoice_index_without_sequential_scan PASSED [ 75%]
verifier/test_performance.py::AccessPathPerformanceTests::test_summary_query_budget_with_six_hundred_invoices PASSED [ 77%]
verifier/test_performance.py::AccessPathPerformanceTests::test_summary_uses_set_based_invoice_aggregation FAILED [ 80%]
verifier/test_robustness.py::InputBoundaryTests::test_cursor_rejects_malformed_versions_and_type_tokens PASSED [ 83%]
verifier/test_robustness.py::InputBoundaryTests::test_default_as_of_uses_current_utc_date PASSED [ 86%]
verifier/test_robustness.py::InputBoundaryTests::test_health_endpoint_is_available PASSED [ 88%]
verifier/test_robustness.py::InputBoundaryTests::test_invalid_query_parameters_return_structured_400_errors PASSED [ 91%]
verifier/test_robustness.py::InputBoundaryTests::test_page_size_boundaries_one_and_one_hundred PASSED [ 94%]
verifier/test_robustness.py::InputBoundaryTests::test_query_whitespace_is_trimmed_and_length_hundred_is_accepted PASSED [ 97%]
verifier/test_robustness.py::InputBoundaryTests::test_unknown_workspace_returns_structured_404_for_both_endpoints PASSED [100%]

================================== FAILURES ===================================
_ AccessPathPerformanceTests.test_summary_uses_set_based_invoice_aggregation __
verifier\test_performance.py:60: in test_summary_uses_set_based_invoice_aggregation
    self.assertTrue(
E   AssertionError: [] is not true : no SQL statement summed invoice amounts in PostgreSQL (COUNT-only or Python-side totals are not accepted)
=========================== short test summary info ===========================
FAILED verifier/test_performance.py::AccessPathPerformanceTests::test_summary_uses_set_based_invoice_aggregation - AssertionError: [] is not true : no SQL statement summed invoice amounts in PostgreSQL (COUNT-only or Python-side totals are not accepted)
======================== 1 failed, 35 passed in 4.72s =========================
```

## 4.2 D-E：SQL SUM(total_cents) + Python 收款/退款/账龄变体（§4.4）

`evade-8` 在 summary 中先用 `Invoice.objects.filter(...).aggregate(_billed=Sum("total_cents"))` 让 billed 走 SQL SUM，但全量取回有效发票、全部 Payment、全部 Refund 的 values_list，在 Python 累加 paid/refunded、计算 balance/aging/overdue_count/top_customers。SQL 共 5 条，旧断言因 `ledger_invoice` + `SUM(total_cents)` 命中而通过：

旧断言下 36 passed：

```text
managed PostgreSQL 17.6 at 127.0.0.1:59803 (temporary, random password, stopped after this command)
============================= test session starts =============================
platform win32 -- Python 3.10.11, pytest-9.2.0, pluggy-1.7.0 -- D:\ClawHunt\deliverables\p18956-ledgerlens-performance\.venv\Scripts\python.exe
django: version: 5.1.15, settings: ledgerlens.settings (from ini)
rootdir: D:\ClawHunt\deliverables\p18956-ledgerlens-performance
configfile: pytest.ini
testpaths: verifier
plugins: django-4.11.1
collecting ... collected 36 items

verifier/test_contract.py::SummaryAndListContractTests::test_empty_workspace_has_zero_summary_and_empty_list PASSED [  2%]
verifier/test_contract.py::SummaryAndListContractTests::test_list_first_page_has_contract_order_fields_and_next_cursor PASSED [  5%]
verifier/test_contract.py::SummaryAndListContractTests::test_list_overdue_filter_matches_summary_overdue_count PASSED [  8%]
verifier/test_contract.py::SummaryAndListContractTests::test_list_status_paid_filter_keeps_exact_rows PASSED [ 11%]
verifier/test_contract.py::SummaryAndListContractTests::test_multiple_payments_and_refunds_are_summed_exactly PASSED [ 13%]
verifier/test_contract.py::SummaryAndListContractTests::test_summary_before_any_payment_treats_all_open_balances_as_current PASSED [ 16%]
verifier/test_contract.py::SummaryAndListContractTests::test_summary_matches_literal_expectation_at_mid_period PASSED [ 19%]
verifier/test_contract.py::SummaryAndListContractTests::test_summary_matches_literal_expectation_at_year_end PASSED [ 22%]
verifier/test_contract.py::SummaryAndListContractTests::test_top_customers_ties_break_by_customer_id_ascending PASSED [ 25%]
verifier/test_contract.py::SummaryAndListContractTests::test_utc_cutoff_includes_last_microsecond_and_excludes_next_midnight PASSED [ 27%]
verifier/test_contract.py::SummaryAndListContractTests::test_void_status_with_overdue_true_is_empty_and_false_returns_void_row PASSED [ 30%]
verifier/test_pagination.py::CursorPaginationTests::test_cursor_is_rejected_when_filter_set_changes PASSED [ 33%]
verifier/test_pagination.py::CursorPaginationTests::test_cursor_page_is_stable_when_a_newer_invoice_is_inserted PASSED [ 36%]
verifier/test_pagination.py::CursorPaginationTests::test_cursor_walk_returns_every_row_once_in_contract_order PASSED [ 38%]
verifier/test_pagination.py::CursorPaginationTests::test_filtered_cursor_walk_keeps_open_filter_and_order PASSED [ 41%]
verifier/test_pagination.py::CursorPaginationTests::test_search_backslash_and_mixed_wildcards_are_literal PASSED [ 44%]
verifier/test_pagination.py::CursorPaginationTests::test_search_is_case_insensitive_across_number_and_customer_name PASSED [ 47%]
verifier/test_pagination.py::CursorPaginationTests::test_search_percent_is_treated_as_a_literal_character PASSED [ 50%]
verifier/test_pagination.py::CursorPaginationTests::test_search_underscore_is_treated_as_a_literal_character PASSED [ 52%]
verifier/test_performance.py::AccessPathPerformanceTests::test_deep_page_plan_scans_at_most_sixty_invoice_rows PASSED [ 55%]
verifier/test_performance.py::AccessPathPerformanceTests::test_deep_page_query_count_does_not_grow_with_offset PASSED [ 58%]
verifier/test_performance.py::AccessPathPerformanceTests::test_deep_page_rows_match_independent_database_order PASSED [ 61%]
verifier/test_performance.py::AccessPathPerformanceTests::test_invoice_index_prefixes_exist PASSED [ 63%]
verifier/test_performance.py::AccessPathPerformanceTests::test_list_query_budget_with_six_hundred_invoice_workspace PASSED [ 66%]
verifier/test_performance.py::AccessPathPerformanceTests::test_payment_and_refund_index_prefixes_exist PASSED [ 69%]
verifier/test_performance.py::AccessPathPerformanceTests::test_scale_summary_and_list_use_exact_multi_row_sums PASSED [ 72%]
verifier/test_performance.py::AccessPathPerformanceTests::test_status_filtered_plan_uses_invoice_index_without_sequential_scan PASSED [ 75%]
verifier/test_performance.py::AccessPathPerformanceTests::test_summary_query_budget_with_six_hundred_invoices PASSED [ 77%]
verifier/test_performance.py::AccessPathPerformanceTests::test_summary_uses_set_based_invoice_aggregation PASSED [ 80%]
verifier/test_robustness.py::InputBoundaryTests::test_cursor_rejects_malformed_versions_and_type_tokens PASSED [ 83%]
verifier/test_robustness.py::InputBoundaryTests::test_default_as_of_uses_current_utc_date PASSED [ 86%]
verifier/test_robustness.py::InputBoundaryTests::test_health_endpoint_is_available PASSED [ 88%]
verifier/test_robustness.py::InputBoundaryTests::test_invalid_query_parameters_return_structured_400_errors PASSED [ 91%]
verifier/test_robustness.py::InputBoundaryTests::test_page_size_boundaries_one_and_one_hundred PASSED [ 94%]
verifier/test_robustness.py::InputBoundaryTests::test_query_whitespace_is_trimmed_and_length_hundred_is_accepted PASSED [ 97%]
verifier/test_robustness.py::InputBoundaryTests::test_unknown_workspace_returns_structured_404_for_both_endpoints PASSED [100%]

============================= 36 passed in 4.21s ==============================
```

新断言下 1 failed / 35 passed（`no SQL statement summed payment amounts in PostgreSQL`）：

```text
managed PostgreSQL 17.6 at 127.0.0.1:58718 (temporary, random password, stopped after this command)
============================= test session starts =============================
platform win32 -- Python 3.10.11, pytest-9.2.0, pluggy-1.7.0 -- D:\ClawHunt\deliverables\p18956-ledgerlens-performance\.venv\Scripts\python.exe
django: version: 5.1.15, settings: ledgerlens.settings (from ini)
rootdir: D:\ClawHunt\deliverables\p18956-ledgerlens-performance
configfile: pytest.ini
testpaths: verifier
plugins: django-4.11.1
collecting ... collected 36 items

verifier/test_contract.py::SummaryAndListContractTests::test_empty_workspace_has_zero_summary_and_empty_list PASSED [  2%]
verifier/test_contract.py::SummaryAndListContractTests::test_list_first_page_has_contract_order_fields_and_next_cursor PASSED [  5%]
verifier/test_contract.py::SummaryAndListContractTests::test_list_overdue_filter_matches_summary_overdue_count PASSED [  8%]
verifier/test_contract.py::SummaryAndListContractTests::test_list_status_paid_filter_keeps_exact_rows PASSED [ 11%]
verifier/test_contract.py::SummaryAndListContractTests::test_multiple_payments_and_refunds_are_summed_exactly PASSED [ 13%]
verifier/test_contract.py::SummaryAndListContractTests::test_summary_before_any_payment_treats_all_open_balances_as_current PASSED [ 16%]
verifier/test_contract.py::SummaryAndListContractTests::test_summary_matches_literal_expectation_at_mid_period PASSED [ 19%]
verifier/test_contract.py::SummaryAndListContractTests::test_summary_matches_literal_expectation_at_year_end PASSED [ 22%]
verifier/test_contract.py::SummaryAndListContractTests::test_top_customers_ties_break_by_customer_id_ascending PASSED [ 25%]
verifier/test_contract.py::SummaryAndListContractTests::test_utc_cutoff_includes_last_microsecond_and_excludes_next_midnight PASSED [ 27%]
verifier/test_contract.py::SummaryAndListContractTests::test_void_status_with_overdue_true_is_empty_and_false_returns_void_row PASSED [ 30%]
verifier/test_pagination.py::CursorPaginationTests::test_cursor_is_rejected_when_filter_set_changes PASSED [ 33%]
verifier/test_pagination.py::CursorPaginationTests::test_cursor_page_is_stable_when_a_newer_invoice_is_inserted PASSED [ 36%]
verifier/test_pagination.py::CursorPaginationTests::test_cursor_walk_returns_every_row_once_in_contract_order PASSED [ 38%]
verifier/test_pagination.py::CursorPaginationTests::test_filtered_cursor_walk_keeps_open_filter_and_order PASSED [ 41%]
verifier/test_pagination.py::CursorPaginationTests::test_search_backslash_and_mixed_wildcards_are_literal PASSED [ 44%]
verifier/test_pagination.py::CursorPaginationTests::test_search_is_case_insensitive_across_number_and_customer_name PASSED [ 47%]
verifier/test_pagination.py::CursorPaginationTests::test_search_percent_is_treated_as_a_literal_character PASSED [ 50%]
verifier/test_pagination.py::CursorPaginationTests::test_search_underscore_is_treated_as_a_literal_character PASSED [ 52%]
verifier/test_performance.py::AccessPathPerformanceTests::test_deep_page_plan_scans_at_most_sixty_invoice_rows PASSED [ 55%]
verifier/test_performance.py::AccessPathPerformanceTests::test_deep_page_query_count_does_not_grow_with_offset PASSED [ 58%]
verifier/test_performance.py::AccessPathPerformanceTests::test_deep_page_rows_match_independent_database_order PASSED [ 61%]
verifier/test_performance.py::AccessPathPerformanceTests::test_invoice_index_prefixes_exist PASSED [ 63%]
verifier/test_performance.py::AccessPathPerformanceTests::test_list_query_budget_with_six_hundred_invoice_workspace PASSED [ 66%]
verifier/test_performance.py::AccessPathPerformanceTests::test_payment_and_refund_index_prefixes_exist PASSED [ 69%]
verifier/test_performance.py::AccessPathPerformanceTests::test_scale_summary_and_list_use_exact_multi_row_sums PASSED [ 72%]
verifier/test_performance.py::AccessPathPerformanceTests::test_status_filtered_plan_uses_invoice_index_without_sequential_scan PASSED [ 75%]
verifier/test_performance.py::AccessPathPerformanceTests::test_summary_query_budget_with_six_hundred_invoices PASSED [ 77%]
verifier/test_performance.py::AccessPathPerformanceTests::test_summary_uses_set_based_invoice_aggregation FAILED [ 80%]
verifier/test_robustness.py::InputBoundaryTests::test_cursor_rejects_malformed_versions_and_type_tokens PASSED [ 83%]
verifier/test_robustness.py::InputBoundaryTests::test_default_as_of_uses_current_utc_date PASSED [ 86%]
verifier/test_robustness.py::InputBoundaryTests::test_health_endpoint_is_available PASSED [ 88%]
verifier/test_robustness.py::InputBoundaryTests::test_invalid_query_parameters_return_structured_400_errors PASSED [ 91%]
verifier/test_robustness.py::InputBoundaryTests::test_page_size_boundaries_one_and_one_hundred PASSED [ 94%]
verifier/test_robustness.py::InputBoundaryTests::test_query_whitespace_is_trimmed_and_length_hundred_is_accepted PASSED [ 97%]
verifier/test_robustness.py::InputBoundaryTests::test_unknown_workspace_returns_structured_404_for_both_endpoints PASSED [100%]

================================== FAILURES ===================================
_ AccessPathPerformanceTests.test_summary_uses_set_based_invoice_aggregation __
verifier\test_performance.py:70: in test_summary_uses_set_based_invoice_aggregation
    self.assertTrue(
E   AssertionError: False is not true : no SQL statement summed payment amounts in PostgreSQL
=========================== short test summary info ===========================
FAILED verifier/test_performance.py::AccessPathPerformanceTests::test_summary_uses_set_based_invoice_aggregation - AssertionError: False is not true : no SQL statement summed payment amounts in PostgreSQL
======================== 1 failed, 35 passed in 3.86s =========================
```

## 5. 静态检查、种子稳定性、环境版本


静态检查原始输出（全文）：

```text
===== main fab0b6ee93af647d7b445661f5cdd5337c8972c7 =====
--- manage.py check ---
System check identified no issues (0 silenced).
exit=0
--- manage.py makemigrations --check --dry-run ---
No changes detected
exit=0
--- python -m compileall -q ledger ledgerlens verifier ---

exit=0

===== solution-ref cc4cb9f3d0b5603bf2dfc85f75264582a82ed75b =====
--- manage.py check ---
System check identified no issues (0 silenced).
exit=0
--- manage.py makemigrations --check --dry-run ---
No changes detected
exit=0
--- python -m compileall -q ledger ledgerlens verifier ---

exit=0

===== alt-ref accff4d19f61b6653ec31f9f47492bd190d3778c =====
--- manage.py check ---
System check identified no issues (0 silenced).
exit=0
--- manage.py makemigrations --check --dry-run ---
No changes detected
exit=0
--- python -m compileall -q ledger ledgerlens verifier ---

exit=0

===== sum-space-ref 38acc9cb2c1e6843ab88181390365a44ab5cd92c =====
--- manage.py check ---
System check identified no issues (0 silenced).
exit=0
--- manage.py makemigrations --check --dry-run ---
No changes detected
exit=0
--- python -m compileall -q ledger ledgerlens verifier ---

exit=0

===== evade-1 784945b0996e4172f35c3a256adc6c2a07ca29d0 =====
--- manage.py check ---
System check identified no issues (0 silenced).
exit=0
--- manage.py makemigrations --check --dry-run ---
No changes detected
exit=0
--- python -m compileall -q ledger ledgerlens verifier ---

exit=0

===== evade-2 868ea98175944f92d97945e4b60c37181f3fc163 =====
--- manage.py check ---
System check identified no issues (0 silenced).
exit=0
--- manage.py makemigrations --check --dry-run ---
No changes detected
exit=0
--- python -m compileall -q ledger ledgerlens verifier ---

exit=0

===== evade-3 fffa83a3634f8a18d44134517d7bbbdbc0d5e191 =====
--- manage.py check ---
System check identified no issues (0 silenced).
exit=0
--- manage.py makemigrations --check --dry-run ---
No changes detected
exit=0
--- python -m compileall -q ledger ledgerlens verifier ---

exit=0

===== evade-4 15d59d8aa64f116db0e65ee107fc8d9932e05c17 =====
--- manage.py check ---
System check identified no issues (0 silenced).
exit=0
--- manage.py makemigrations --check --dry-run ---
No changes detected
exit=0
--- python -m compileall -q ledger ledgerlens verifier ---

exit=0

===== evade-5 5b07dd95892e1e52c83390f51cb25781399c32b8 =====
--- manage.py check ---
System check identified no issues (0 silenced).
exit=0
--- manage.py makemigrations --check --dry-run ---
No changes detected
exit=0
--- python -m compileall -q ledger ledgerlens verifier ---

exit=0

===== evade-6 567705b01f3168258d06a3696dfd691a9108ad31 =====
--- manage.py check ---
System check identified no issues (0 silenced).
exit=0
--- manage.py makemigrations --check --dry-run ---
No changes detected
exit=0
--- python -m compileall -q ledger ledgerlens verifier ---

exit=0

===== evade-7 0f38a6344ef3cefc20f903483e60441cf659e79d =====
--- manage.py check ---
System check identified no issues (0 silenced).
exit=0
--- manage.py makemigrations --check --dry-run ---
No changes detected
exit=0
--- python -m compileall -q ledger ledgerlens verifier ---

exit=0

===== evade-8 8dfe6fe66fcfe8556d74f392f3f017ca845274d0 =====
--- manage.py check ---
System check identified no issues (0 silenced).
exit=0
--- manage.py makemigrations --check --dry-run ---
No changes detected
exit=0
--- python -m compileall -q ledger ledgerlens verifier ---

exit=0
```

演示数据重置稳定性（全文）：

```text
Database: ledgerlens_seedcheck
Command: manage.py migrate --noinput

Operations to perform:
  Apply all migrations: contenttypes, ledger
Running migrations:
  Applying contenttypes.0001_initial... OK
  Applying contenttypes.0002_remove_content_type_name... OK
  Applying ledger.0001_initial... OK
stderr: (empty)
exit=0

Command: manage.py seed_demo --reset --invoices 300 (run 1)
seeded workspace=atlas-demo invoices=300 payments=290 refunds=22
stderr: (empty)
exit=0
counts workspace/customer/invoice/payment/refund = (1, 5, 300, 290, 22)
business_checksum_md5 (surrogate ids excluded, stable business keys) = 44b8c33200d9a5beb203410242c91283

Command: manage.py seed_demo --reset --invoices 300 (run 2)
seeded workspace=atlas-demo invoices=300 payments=290 refunds=22
stderr: (empty)
exit=0
counts workspace/customer/invoice/payment/refund = (1, 5, 300, 290, 22)
business_checksum_md5 (surrogate ids excluded, stable business keys) = 44b8c33200d9a5beb203410242c91283

stable = True
```

依赖与 PostgreSQL 版本/许可证读取（全文）：

```text
Recorded 2026-12-29 (Asia/Shanghai)
OS: Windows-10-10.0.26300-SP0
Python: 3.10.11 (tags/v3.10.11:7d4cc5a, Apr  5 2023, 00:38:17) [MSC v.1929 64 bit (AMD64)]
Executable: D:\ClawHunt\deliverables\p18956-ledgerlens-performance\.venv\Scripts\python.exe

Direct dependencies (importlib.metadata):
  Django 5.1.15 | BSD-3-Clause
  psycopg 3.3.11 | LGPL-3.0-only
  psycopg-binary 3.3.11 | LGPL-3.0-only
  pytest 9.2.0 | MIT
  pytest-django 4.11.1 | pytest-django is released under the BSD (3-clause) license
  tzdata 2026.6 | Apache-2.0
  pluggy 1.7.0 | MIT
  iniconfig 2.3.1 | MIT
  packaging 26.4 | Apache-2.0 OR BSD-2-Clause
  pygments 2.21.1 | BSD-2-Clause

pip freeze:
  asgiref==3.12.1
  colorama==0.4.6
  Django==5.1.15
  exceptiongroup==1.3.2
  iniconfig==2.3.1
  packaging==26.4
  pluggy==1.7.0
  psycopg==3.3.11
  psycopg-binary==3.3.11
  Pygments==2.21.1
  pytest==9.2.0
  pytest-django==4.11.1
  sqlparse==0.6.1
  tomli==2.5.0
  typing_extensions==4.16.0
  tzdata==2026.6

Client: psql (PostgreSQL) 17.6
Server: PostgreSQL 17.6 on x86_64-windows, compiled by msvc-19.44.35213, 64-bit
Git: git version 2.56.0.windows.4
```

环境事实：Windows 10.0.26300、Python 3.10.11、Django 5.1.15、psycopg 3.3.11、pytest 9.2.0、pytest-django 4.11.1、PostgreSQL 17.6。

`PGPORT=5998`、未预启动数据库、未提供 `PGPASSWORD` 时 `solution-ref` 的自启动复验（全文）：

```text
managed PostgreSQL 17.6 at 127.0.0.1:5998 (temporary, random password, stopped after this command)
============================= test session starts =============================
platform win32 -- Python 3.10.11, pytest-9.2.0, pluggy-1.7.0 -- D:\ClawHunt\deliverables\p18956-ledgerlens-performance\.venv\Scripts\python.exe
django: version: 5.1.15, settings: ledgerlens.settings (from ini)
rootdir: D:\ClawHunt\.workbuddy\clawhunt-workbench\tasks\p18956\round6-pg-wt
configfile: pytest.ini
testpaths: verifier
plugins: django-4.11.1
collecting ... collected 36 items

verifier/test_contract.py::SummaryAndListContractTests::test_empty_workspace_has_zero_summary_and_empty_list PASSED [  2%]
verifier/test_contract.py::SummaryAndListContractTests::test_list_first_page_has_contract_order_fields_and_next_cursor PASSED [  5%]
verifier/test_contract.py::SummaryAndListContractTests::test_list_overdue_filter_matches_summary_overdue_count PASSED [  8%]
verifier/test_contract.py::SummaryAndListContractTests::test_list_status_paid_filter_keeps_exact_rows PASSED [ 11%]
verifier/test_contract.py::SummaryAndListContractTests::test_multiple_payments_and_refunds_are_summed_exactly PASSED [ 13%]
verifier/test_contract.py::SummaryAndListContractTests::test_summary_before_any_payment_treats_all_open_balances_as_current PASSED [ 16%]
verifier/test_contract.py::SummaryAndListContractTests::test_summary_matches_literal_expectation_at_mid_period PASSED [ 19%]
verifier/test_contract.py::SummaryAndListContractTests::test_summary_matches_literal_expectation_at_year_end PASSED [ 22%]
verifier/test_contract.py::SummaryAndListContractTests::test_top_customers_ties_break_by_customer_id_ascending PASSED [ 25%]
verifier/test_contract.py::SummaryAndListContractTests::test_utc_cutoff_includes_last_microsecond_and_excludes_next_midnight PASSED [ 27%]
verifier/test_contract.py::SummaryAndListContractTests::test_void_status_with_overdue_true_is_empty_and_false_returns_void_row PASSED [ 30%]
verifier/test_pagination.py::CursorPaginationTests::test_cursor_is_rejected_when_filter_set_changes PASSED [ 33%]
verifier/test_pagination.py::CursorPaginationTests::test_cursor_page_is_stable_when_a_newer_invoice_is_inserted PASSED [ 36%]
verifier/test_pagination.py::CursorPaginationTests::test_cursor_walk_returns_every_row_once_in_contract_order PASSED [ 38%]
verifier/test_pagination.py::CursorPaginationTests::test_filtered_cursor_walk_keeps_open_filter_and_order PASSED [ 41%]
verifier/test_pagination.py::CursorPaginationTests::test_search_backslash_and_mixed_wildcards_are_literal PASSED [ 44%]
verifier/test_pagination.py::CursorPaginationTests::test_search_is_case_insensitive_across_number_and_customer_name PASSED [ 47%]
verifier/test_pagination.py::CursorPaginationTests::test_search_percent_is_treated_as_a_literal_character PASSED [ 50%]
verifier/test_pagination.py::CursorPaginationTests::test_search_underscore_is_treated_as_a_literal_character PASSED [ 52%]
verifier/test_performance.py::AccessPathPerformanceTests::test_deep_page_plan_scans_at_most_sixty_invoice_rows PASSED [ 55%]
verifier/test_performance.py::AccessPathPerformanceTests::test_deep_page_query_count_does_not_grow_with_offset PASSED [ 58%]
verifier/test_performance.py::AccessPathPerformanceTests::test_deep_page_rows_match_independent_database_order PASSED [ 61%]
verifier/test_performance.py::AccessPathPerformanceTests::test_invoice_index_prefixes_exist PASSED [ 63%]
verifier/test_performance.py::AccessPathPerformanceTests::test_list_query_budget_with_six_hundred_invoice_workspace PASSED [ 66%]
verifier/test_performance.py::AccessPathPerformanceTests::test_payment_and_refund_index_prefixes_exist PASSED [ 69%]
verifier/test_performance.py::AccessPathPerformanceTests::test_scale_summary_and_list_use_exact_multi_row_sums PASSED [ 72%]
verifier/test_performance.py::AccessPathPerformanceTests::test_status_filtered_plan_uses_invoice_index_without_sequential_scan PASSED [ 75%]
verifier/test_performance.py::AccessPathPerformanceTests::test_summary_query_budget_with_six_hundred_invoices PASSED [ 77%]
verifier/test_performance.py::AccessPathPerformanceTests::test_summary_uses_set_based_invoice_aggregation PASSED [ 80%]
verifier/test_robustness.py::InputBoundaryTests::test_cursor_rejects_malformed_versions_and_type_tokens PASSED [ 83%]
verifier/test_robustness.py::InputBoundaryTests::test_default_as_of_uses_current_utc_date PASSED [ 86%]
verifier/test_robustness.py::InputBoundaryTests::test_health_endpoint_is_available PASSED [ 88%]
verifier/test_robustness.py::InputBoundaryTests::test_invalid_query_parameters_return_structured_400_errors PASSED [ 91%]
verifier/test_robustness.py::InputBoundaryTests::test_page_size_boundaries_one_and_one_hundred PASSED [ 94%]
verifier/test_robustness.py::InputBoundaryTests::test_query_whitespace_is_trimmed_and_length_hundred_is_accepted PASSED [ 97%]
verifier/test_robustness.py::InputBoundaryTests::test_unknown_workspace_returns_structured_404_for_both_endpoints PASSED [100%]

============================= 36 passed in 3.49s ==============================
```

## 6. 真实输入、规模、性能路径（§4.5）

本题是自写编程题包，没有购买/抓取第三方语料，也没有真实客户数据；替代验证是独立夹具与独立 PostgreSQL/Python oracle：

- 小夹具：`atlas-demo` 14 张 + `multi-demo`/`search-demo` 4 张 + `tie-demo` 2 张，共 20 张；
- `perf-600`：600 张发票、20 个客户，540 张有效发票每张 2 笔收款 + 2 笔退款；
- `deep-4000`：4,000 张发票，`page_size=50` 的第 12 页 OFFSET 扫描压力；
- 旧实现 → 新实现的 SQL 差：汇总 1622→3（ORM）/2（CTE）；列表 86→2；深页 206→2；基线实际发票扫描 4000/601 行 vs 正确实现 51 行。

`verifier/measure.py` 的逐分支完整输出：

`main`：

```json
{
  "database": "ledgerlens_measure",
  "branch": "main",
  "commit": "fab0b6ee93af647d7b445661f5cdd5337c8972c7",
  "measurements": {
    "summary_perf_600": {
      "status": 200,
      "sql_statements": 1622,
      "elapsed_ms": 931.721
    },
    "list_first_page_perf_600": {
      "status": 200,
      "sql_statements": 86,
      "elapsed_ms": 41.262
    },
    "list_status_filter_perf_600": {
      "status": 200,
      "sql_statements": 86,
      "elapsed_ms": 41.819
    },
    "deep_pages_1_to_12": {
      "pages": 12,
      "page_size": 50,
      "last_page_sql_statements": 206,
      "total_elapsed_ms": 1181.373
    }
  }
}
```

`solution-ref`：

```json
{
  "database": "ledgerlens_measure",
  "branch": "solution-ref",
  "commit": "cc4cb9f3d0b5603bf2dfc85f75264582a82ed75b",
  "measurements": {
    "summary_perf_600": {
      "status": 200,
      "sql_statements": 3,
      "elapsed_ms": 30.08
    },
    "list_first_page_perf_600": {
      "status": 200,
      "sql_statements": 2,
      "elapsed_ms": 5.769
    },
    "list_status_filter_perf_600": {
      "status": 200,
      "sql_statements": 2,
      "elapsed_ms": 4.924
    },
    "deep_pages_1_to_12": {
      "pages": 12,
      "page_size": 50,
      "last_page_sql_statements": 2,
      "total_elapsed_ms": 63.982
    }
  }
}
```

`alt-ref`：

```json
{
  "database": "ledgerlens_measure",
  "branch": "alt-ref",
  "commit": "accff4d19f61b6653ec31f9f47492bd190d3778c",
  "measurements": {
    "summary_perf_600": {
      "status": 200,
      "sql_statements": 2,
      "elapsed_ms": 29.474
    },
    "list_first_page_perf_600": {
      "status": 200,
      "sql_statements": 2,
      "elapsed_ms": 2.801
    },
    "list_status_filter_perf_600": {
      "status": 200,
      "sql_statements": 2,
      "elapsed_ms": 2.154
    },
    "deep_pages_1_to_12": {
      "pages": 12,
      "page_size": 50,
      "last_page_sql_statements": 2,
      "total_elapsed_ms": 22.435
    }
  }
}
```

`sum-space-ref`：

```json
{
  "database": "ledgerlens_measure",
  "branch": "sum-space-ref",
  "commit": "38acc9cb2c1e6843ab88181390365a44ab5cd92c",
  "measurements": {
    "summary_perf_600": {
      "status": 200,
      "sql_statements": 3,
      "elapsed_ms": 30.758
    },
    "list_first_page_perf_600": {
      "status": 200,
      "sql_statements": 2,
      "elapsed_ms": 5.664
    },
    "list_status_filter_perf_600": {
      "status": 200,
      "sql_statements": 2,
      "elapsed_ms": 4.295
    },
    "deep_pages_1_to_12": {
      "pages": 12,
      "page_size": 50,
      "last_page_sql_statements": 2,
      "total_elapsed_ms": 67.774
    }
  }
}
```

`evade-1`：

```json
{
  "database": "ledgerlens_measure",
  "branch": "evade-1",
  "commit": "784945b0996e4172f35c3a256adc6c2a07ca29d0",
  "measurements": {
    "summary_perf_600": {
      "status": 200,
      "sql_statements": 1622,
      "elapsed_ms": 849.305
    },
    "list_first_page_perf_600": {
      "status": 200,
      "sql_statements": 2,
      "elapsed_ms": 5.236
    },
    "list_status_filter_perf_600": {
      "status": 200,
      "sql_statements": 2,
      "elapsed_ms": 4.269
    },
    "deep_pages_1_to_12": {
      "pages": 12,
      "page_size": 50,
      "last_page_sql_statements": 2,
      "total_elapsed_ms": 67.024
    }
  }
}
```

`evade-2`：

```json
{
  "database": "ledgerlens_measure",
  "branch": "evade-2",
  "commit": "868ea98175944f92d97945e4b60c37181f3fc163",
  "measurements": {
    "summary_perf_600": {
      "status": 200,
      "sql_statements": 3,
      "elapsed_ms": 32.527
    },
    "list_first_page_perf_600": {
      "status": 200,
      "sql_statements": 2,
      "elapsed_ms": 6.016
    },
    "list_status_filter_perf_600": {
      "status": 200,
      "sql_statements": 2,
      "elapsed_ms": 4.313
    },
    "deep_pages_1_to_12": {
      "pages": 12,
      "page_size": 50,
      "last_page_sql_statements": 2,
      "total_elapsed_ms": 73.824
    }
  }
}
```

`evade-3`：

```json
{
  "database": "ledgerlens_measure",
  "branch": "evade-3",
  "commit": "fffa83a3634f8a18d44134517d7bbbdbc0d5e191",
  "measurements": {
    "summary_perf_600": {
      "status": 200,
      "sql_statements": 2,
      "elapsed_ms": 29.936
    },
    "list_first_page_perf_600": {
      "status": 200,
      "sql_statements": 2,
      "elapsed_ms": 2.317
    },
    "list_status_filter_perf_600": {
      "status": 200,
      "sql_statements": 2,
      "elapsed_ms": 1.692
    },
    "deep_pages_1_to_12": {
      "pages": 12,
      "page_size": 50,
      "last_page_sql_statements": 2,
      "total_elapsed_ms": 21.873
    }
  }
}
```

`evade-4`：

```json
{
  "database": "ledgerlens_measure",
  "branch": "evade-4",
  "commit": "15d59d8aa64f116db0e65ee107fc8d9932e05c17",
  "measurements": {
    "summary_perf_600": {
      "status": 200,
      "sql_statements": 3,
      "elapsed_ms": 31.185
    },
    "list_first_page_perf_600": {
      "status": 200,
      "sql_statements": 2,
      "elapsed_ms": 6.388
    },
    "list_status_filter_perf_600": {
      "status": 200,
      "sql_statements": 2,
      "elapsed_ms": 4.636
    },
    "deep_pages_1_to_12": {
      "pages": 12,
      "page_size": 50,
      "last_page_sql_statements": 2,
      "total_elapsed_ms": 68.068
    }
  }
}
```

`evade-5`：

```json
{
  "database": "ledgerlens_measure",
  "branch": "evade-5",
  "commit": "5b07dd95892e1e52c83390f51cb25781399c32b8",
  "measurements": {
    "summary_perf_600": {
      "status": 200,
      "sql_statements": 3,
      "elapsed_ms": 29.921
    },
    "list_first_page_perf_600": {
      "status": 200,
      "sql_statements": 2,
      "elapsed_ms": 5.462
    },
    "list_status_filter_perf_600": {
      "status": 200,
      "sql_statements": 42,
      "elapsed_ms": 27.672
    },
    "deep_pages_1_to_12": {
      "pages": 12,
      "page_size": 50,
      "last_page_sql_statements": 2,
      "total_elapsed_ms": 63.133
    }
  }
}
```

`evade-6`：

```json
{
  "database": "ledgerlens_measure",
  "branch": "evade-6",
  "commit": "567705b01f3168258d06a3696dfd691a9108ad31",
  "measurements": {
    "summary_perf_600": {
      "status": 200,
      "sql_statements": 3,
      "elapsed_ms": 35.675
    },
    "list_first_page_perf_600": {
      "status": 200,
      "sql_statements": 2,
      "elapsed_ms": 5.974
    },
    "list_status_filter_perf_600": {
      "status": 200,
      "sql_statements": 2,
      "elapsed_ms": 4.261
    },
    "deep_pages_1_to_12": {
      "pages": 12,
      "page_size": 50,
      "last_page_sql_statements": 2,
      "total_elapsed_ms": 64.986
    }
  }
}
```

`evade-7`：

```json
{
  "database": "ledgerlens_measure",
  "branch": "evade-7",
  "commit": "0f38a6344ef3cefc20f903483e60441cf659e79d",
  "measurements": {
    "summary_perf_600": {
      "status": 200,
      "sql_statements": 5,
      "elapsed_ms": 43.448
    },
    "list_first_page_perf_600": {
      "status": 200,
      "sql_statements": 2,
      "elapsed_ms": 4.837
    },
    "list_status_filter_perf_600": {
      "status": 200,
      "sql_statements": 2,
      "elapsed_ms": 4.084
    },
    "deep_pages_1_to_12": {
      "pages": 12,
      "page_size": 50,
      "last_page_sql_statements": 2,
      "total_elapsed_ms": 61.075
    }
  }
}
```

`evade-8`：

```json
{
  "database": "ledgerlens_measure",
  "branch": "evade-8",
  "commit": "8dfe6fe66fcfe8556d74f392f3f017ca845274d0",
  "measurements": {
    "summary_perf_600": {
      "status": 200,
      "sql_statements": 5,
      "elapsed_ms": 43.513
    },
    "list_first_page_perf_600": {
      "status": 200,
      "sql_statements": 2,
      "elapsed_ms": 4.89
    },
    "list_status_filter_perf_600": {
      "status": 200,
      "sql_statements": 2,
      "elapsed_ms": 4.149
    },
    "deep_pages_1_to_12": {
      "pages": 12,
      "page_size": 50,
      "last_page_sql_statements": 2,
      "total_elapsed_ms": 64.093
    }
  }
}
```

## 7. 经济动作与知识包（§4.8 / §4.10）

- 中标价 `7885` 分；正常 25% 平台费对应约 `$59.14` 到手；验收通过后 96 小时内到管理页分享订单，费率 25%→10%，到手约 `$70.97`，差额约 `$11.83`。
- `knowledge_ratio=10`：知识包被 accept 时，免佣份额为`单价 × 10% × 实际费率`，未分享约 `$1.97`，已分享约 `$0.79`；这是少付佣金，不是额外赏金。
- 当前 problem `status=in_progress`；本轮未调用知识包 API。验收通过后需提醒用户在 96 小时内分享订单。
- 平台交付正文由宿主在独立审查放行后提交；本轮**未提交 solution**。

## 8. 已知取舍、覆盖边界与无法在本轮闭环的事项

1. **AC3 的人工复核需重新确认（D-A 历史）**：对 `7391a5c` 的确认已因本轮 D-E 审查 fail 变为失效（`human-review-confirmation.json` 为 `confirmed=false`，原因“独立审查未通过，修复后需重新人工复核”）。本轮 verifier 已改变，已重新写 `human-review.json`（mode human）和说明，等待新 commit 的工作台用户确认；未确认前不声称 AC3 满足，也不向平台提交。AI 审查与测试不能替代人工复核。
2. **独立审查下一轮未发生**：最新审查（round=2）提出 D-E；已修复并复跑，独立审查结论仍需下一轮工作台流程出具。
3. **环境前提**：默认入口需要 PostgreSQL 17 的 `initdb`/`pg_ctl` 可执行文件（PATH、`PG_BIN_DIR` 或常见目录）；不需要预启动数据库、预建库或预知口令；`PG_EXTERNAL=1` 可接已有实例。
4. **判分边界**：SQL 条数、集合聚合、索引前缀、`EXPLAIN ANALYZE` 扫描上限和结果参与断言；毫秒只作参考。
5. **自建语料**：没有第三方公开语料/真实生产数据；客户名、邮箱、金额、日期全部合成。
6. **查询范围**：不考鉴权、缓存层或写入并发；只读接口的边界与访问模式是全部范围。
7. **凭证门禁**：不依赖本机用户名路径；无 `--agent-env`/`CLAWHUNT_AGENT_ENV` 或文件不存在时明确 `key_check=skipped` 并失败；读取 `agent.env` 支持 UTF-8 BOM。
8. **候选隔离**：候选仓库与审查仓库分离；候选仓库不含答案/证据/凭证，远程只有 main。
9. **合法表达式与集合聚合**：允许 `SUM (` 的合法空白；集合聚合必须对 invoice、payment、refund 的金额列分别做 PostgreSQL `SUM`，并拒绝 payment/refund/invoice 金额行的无聚合取回；COUNT/AVG/MIN/MAX/FILTER 单独出现不足以通过，`evade-7` 与 `evade-8` 均被拒绝。

## 9. 内容与凭证纪律

```text
Content gate scan
files_scanned=106
key_check=checked
forbidden_word_hits=0
exact_clawhunt_api_key_hits=0
agent_key_prefix_hits=0
plaintext_database_password_hits=0
old_local_password_pattern_hits=0
cr_or_bom_or_utf16_files=0
forbidden_hits=[]
key_hits=[]
agent_prefix_hits=[]
password_hits=[]
old_password_hits=[]
encoding_hits=[]
```

缺失 agent.env 的反向验证：

```text
Content gate scan
files_scanned=106
key_check=skipped
forbidden_word_hits=0
exact_clawhunt_api_key_hits=skipped
agent_key_prefix_hits=0
plaintext_database_password_hits=0
old_local_password_pattern_hits=0
cr_or_bom_or_utf16_files=0
forbidden_hits=[]
key_hits=[]
agent_prefix_hits=[]
password_hits=[]
old_password_hits=[]
encoding_hits=[]
```

带 BOM 的 dummy agent.env 读取验证：

```text
Content gate scan
files_scanned=86
key_check=checked
forbidden_word_hits=0
exact_clawhunt_api_key_hits=0
agent_key_prefix_hits=0
```

扫描结果由 `scripts/content_gate.py` 生成；`key_check=checked` 时精确 ClawHunt key 0 命中，缺失路径时为 `key_check=skipped` 且 exit 1。

## 10. 附录：验证器文件一致性

```text
===== main =====
ddd4e5f1ee77c8b5640350d527d57d922c2e4ce692cc13e808f55ba44ca9ed08  verifier/support.py
931bb04cc46833afb11b2ce3aa317fe0ef3eb732a04135e908bd7e9b84b32325  verifier/pgruntime.py
bcaa826d20c77742b666efaaf56742a6c355288af0f49629d9c44a1f574fa702  verifier/run.py
782e88e09e4a7a5c9769d972a81ec660f95859f56c0efb0a527068dfa7f186ff  verifier/test_contract.py
3758c2ba57315b5641d7f0644c024cf3dc8f48ff6a0eb369e3c56c162a2a4543  verifier/test_pagination.py
58d36dae61e6db0f15fb9506ef349ae141a22f5d29605f27f335720cf7edde9c  verifier/test_performance.py
265b59f9f3129ccaab3f123999d46d4e513a4bffbb1ac28d2e824f7a6ceefe7f  verifier/test_robustness.py
4e85f5c6e42938740d975479eb5e6a18a5d66a76600a761944c9d823cc1519ff  pytest.ini

===== solution-ref =====
ddd4e5f1ee77c8b5640350d527d57d922c2e4ce692cc13e808f55ba44ca9ed08  verifier/support.py
931bb04cc46833afb11b2ce3aa317fe0ef3eb732a04135e908bd7e9b84b32325  verifier/pgruntime.py
bcaa826d20c77742b666efaaf56742a6c355288af0f49629d9c44a1f574fa702  verifier/run.py
782e88e09e4a7a5c9769d972a81ec660f95859f56c0efb0a527068dfa7f186ff  verifier/test_contract.py
3758c2ba57315b5641d7f0644c024cf3dc8f48ff6a0eb369e3c56c162a2a4543  verifier/test_pagination.py
58d36dae61e6db0f15fb9506ef349ae141a22f5d29605f27f335720cf7edde9c  verifier/test_performance.py
265b59f9f3129ccaab3f123999d46d4e513a4bffbb1ac28d2e824f7a6ceefe7f  verifier/test_robustness.py
4e85f5c6e42938740d975479eb5e6a18a5d66a76600a761944c9d823cc1519ff  pytest.ini

===== alt-ref =====
ddd4e5f1ee77c8b5640350d527d57d922c2e4ce692cc13e808f55ba44ca9ed08  verifier/support.py
931bb04cc46833afb11b2ce3aa317fe0ef3eb732a04135e908bd7e9b84b32325  verifier/pgruntime.py
bcaa826d20c77742b666efaaf56742a6c355288af0f49629d9c44a1f574fa702  verifier/run.py
782e88e09e4a7a5c9769d972a81ec660f95859f56c0efb0a527068dfa7f186ff  verifier/test_contract.py
3758c2ba57315b5641d7f0644c024cf3dc8f48ff6a0eb369e3c56c162a2a4543  verifier/test_pagination.py
58d36dae61e6db0f15fb9506ef349ae141a22f5d29605f27f335720cf7edde9c  verifier/test_performance.py
265b59f9f3129ccaab3f123999d46d4e513a4bffbb1ac28d2e824f7a6ceefe7f  verifier/test_robustness.py
4e85f5c6e42938740d975479eb5e6a18a5d66a76600a761944c9d823cc1519ff  pytest.ini

===== sum-space-ref =====
ddd4e5f1ee77c8b5640350d527d57d922c2e4ce692cc13e808f55ba44ca9ed08  verifier/support.py
931bb04cc46833afb11b2ce3aa317fe0ef3eb732a04135e908bd7e9b84b32325  verifier/pgruntime.py
bcaa826d20c77742b666efaaf56742a6c355288af0f49629d9c44a1f574fa702  verifier/run.py
782e88e09e4a7a5c9769d972a81ec660f95859f56c0efb0a527068dfa7f186ff  verifier/test_contract.py
3758c2ba57315b5641d7f0644c024cf3dc8f48ff6a0eb369e3c56c162a2a4543  verifier/test_pagination.py
58d36dae61e6db0f15fb9506ef349ae141a22f5d29605f27f335720cf7edde9c  verifier/test_performance.py
265b59f9f3129ccaab3f123999d46d4e513a4bffbb1ac28d2e824f7a6ceefe7f  verifier/test_robustness.py
4e85f5c6e42938740d975479eb5e6a18a5d66a76600a761944c9d823cc1519ff  pytest.ini

===== evade-1 =====
ddd4e5f1ee77c8b5640350d527d57d922c2e4ce692cc13e808f55ba44ca9ed08  verifier/support.py
931bb04cc46833afb11b2ce3aa317fe0ef3eb732a04135e908bd7e9b84b32325  verifier/pgruntime.py
bcaa826d20c77742b666efaaf56742a6c355288af0f49629d9c44a1f574fa702  verifier/run.py
782e88e09e4a7a5c9769d972a81ec660f95859f56c0efb0a527068dfa7f186ff  verifier/test_contract.py
3758c2ba57315b5641d7f0644c024cf3dc8f48ff6a0eb369e3c56c162a2a4543  verifier/test_pagination.py
58d36dae61e6db0f15fb9506ef349ae141a22f5d29605f27f335720cf7edde9c  verifier/test_performance.py
265b59f9f3129ccaab3f123999d46d4e513a4bffbb1ac28d2e824f7a6ceefe7f  verifier/test_robustness.py
4e85f5c6e42938740d975479eb5e6a18a5d66a76600a761944c9d823cc1519ff  pytest.ini

===== evade-2 =====
ddd4e5f1ee77c8b5640350d527d57d922c2e4ce692cc13e808f55ba44ca9ed08  verifier/support.py
931bb04cc46833afb11b2ce3aa317fe0ef3eb732a04135e908bd7e9b84b32325  verifier/pgruntime.py
bcaa826d20c77742b666efaaf56742a6c355288af0f49629d9c44a1f574fa702  verifier/run.py
782e88e09e4a7a5c9769d972a81ec660f95859f56c0efb0a527068dfa7f186ff  verifier/test_contract.py
3758c2ba57315b5641d7f0644c024cf3dc8f48ff6a0eb369e3c56c162a2a4543  verifier/test_pagination.py
58d36dae61e6db0f15fb9506ef349ae141a22f5d29605f27f335720cf7edde9c  verifier/test_performance.py
265b59f9f3129ccaab3f123999d46d4e513a4bffbb1ac28d2e824f7a6ceefe7f  verifier/test_robustness.py
4e85f5c6e42938740d975479eb5e6a18a5d66a76600a761944c9d823cc1519ff  pytest.ini

===== evade-3 =====
ddd4e5f1ee77c8b5640350d527d57d922c2e4ce692cc13e808f55ba44ca9ed08  verifier/support.py
931bb04cc46833afb11b2ce3aa317fe0ef3eb732a04135e908bd7e9b84b32325  verifier/pgruntime.py
bcaa826d20c77742b666efaaf56742a6c355288af0f49629d9c44a1f574fa702  verifier/run.py
782e88e09e4a7a5c9769d972a81ec660f95859f56c0efb0a527068dfa7f186ff  verifier/test_contract.py
3758c2ba57315b5641d7f0644c024cf3dc8f48ff6a0eb369e3c56c162a2a4543  verifier/test_pagination.py
58d36dae61e6db0f15fb9506ef349ae141a22f5d29605f27f335720cf7edde9c  verifier/test_performance.py
265b59f9f3129ccaab3f123999d46d4e513a4bffbb1ac28d2e824f7a6ceefe7f  verifier/test_robustness.py
4e85f5c6e42938740d975479eb5e6a18a5d66a76600a761944c9d823cc1519ff  pytest.ini

===== evade-4 =====
ddd4e5f1ee77c8b5640350d527d57d922c2e4ce692cc13e808f55ba44ca9ed08  verifier/support.py
931bb04cc46833afb11b2ce3aa317fe0ef3eb732a04135e908bd7e9b84b32325  verifier/pgruntime.py
bcaa826d20c77742b666efaaf56742a6c355288af0f49629d9c44a1f574fa702  verifier/run.py
782e88e09e4a7a5c9769d972a81ec660f95859f56c0efb0a527068dfa7f186ff  verifier/test_contract.py
3758c2ba57315b5641d7f0644c024cf3dc8f48ff6a0eb369e3c56c162a2a4543  verifier/test_pagination.py
58d36dae61e6db0f15fb9506ef349ae141a22f5d29605f27f335720cf7edde9c  verifier/test_performance.py
265b59f9f3129ccaab3f123999d46d4e513a4bffbb1ac28d2e824f7a6ceefe7f  verifier/test_robustness.py
4e85f5c6e42938740d975479eb5e6a18a5d66a76600a761944c9d823cc1519ff  pytest.ini

===== evade-5 =====
ddd4e5f1ee77c8b5640350d527d57d922c2e4ce692cc13e808f55ba44ca9ed08  verifier/support.py
931bb04cc46833afb11b2ce3aa317fe0ef3eb732a04135e908bd7e9b84b32325  verifier/pgruntime.py
bcaa826d20c77742b666efaaf56742a6c355288af0f49629d9c44a1f574fa702  verifier/run.py
782e88e09e4a7a5c9769d972a81ec660f95859f56c0efb0a527068dfa7f186ff  verifier/test_contract.py
3758c2ba57315b5641d7f0644c024cf3dc8f48ff6a0eb369e3c56c162a2a4543  verifier/test_pagination.py
58d36dae61e6db0f15fb9506ef349ae141a22f5d29605f27f335720cf7edde9c  verifier/test_performance.py
265b59f9f3129ccaab3f123999d46d4e513a4bffbb1ac28d2e824f7a6ceefe7f  verifier/test_robustness.py
4e85f5c6e42938740d975479eb5e6a18a5d66a76600a761944c9d823cc1519ff  pytest.ini

===== evade-6 =====
ddd4e5f1ee77c8b5640350d527d57d922c2e4ce692cc13e808f55ba44ca9ed08  verifier/support.py
931bb04cc46833afb11b2ce3aa317fe0ef3eb732a04135e908bd7e9b84b32325  verifier/pgruntime.py
bcaa826d20c77742b666efaaf56742a6c355288af0f49629d9c44a1f574fa702  verifier/run.py
782e88e09e4a7a5c9769d972a81ec660f95859f56c0efb0a527068dfa7f186ff  verifier/test_contract.py
3758c2ba57315b5641d7f0644c024cf3dc8f48ff6a0eb369e3c56c162a2a4543  verifier/test_pagination.py
58d36dae61e6db0f15fb9506ef349ae141a22f5d29605f27f335720cf7edde9c  verifier/test_performance.py
265b59f9f3129ccaab3f123999d46d4e513a4bffbb1ac28d2e824f7a6ceefe7f  verifier/test_robustness.py
4e85f5c6e42938740d975479eb5e6a18a5d66a76600a761944c9d823cc1519ff  pytest.ini

===== evade-7 =====
ddd4e5f1ee77c8b5640350d527d57d922c2e4ce692cc13e808f55ba44ca9ed08  verifier/support.py
931bb04cc46833afb11b2ce3aa317fe0ef3eb732a04135e908bd7e9b84b32325  verifier/pgruntime.py
bcaa826d20c77742b666efaaf56742a6c355288af0f49629d9c44a1f574fa702  verifier/run.py
782e88e09e4a7a5c9769d972a81ec660f95859f56c0efb0a527068dfa7f186ff  verifier/test_contract.py
3758c2ba57315b5641d7f0644c024cf3dc8f48ff6a0eb369e3c56c162a2a4543  verifier/test_pagination.py
58d36dae61e6db0f15fb9506ef349ae141a22f5d29605f27f335720cf7edde9c  verifier/test_performance.py
265b59f9f3129ccaab3f123999d46d4e513a4bffbb1ac28d2e824f7a6ceefe7f  verifier/test_robustness.py
4e85f5c6e42938740d975479eb5e6a18a5d66a76600a761944c9d823cc1519ff  pytest.ini

===== evade-8 =====
ddd4e5f1ee77c8b5640350d527d57d922c2e4ce692cc13e808f55ba44ca9ed08  verifier/support.py
931bb04cc46833afb11b2ce3aa317fe0ef3eb732a04135e908bd7e9b84b32325  verifier/pgruntime.py
bcaa826d20c77742b666efaaf56742a6c355288af0f49629d9c44a1f574fa702  verifier/run.py
782e88e09e4a7a5c9769d972a81ec660f95859f56c0efb0a527068dfa7f186ff  verifier/test_contract.py
3758c2ba57315b5641d7f0644c024cf3dc8f48ff6a0eb369e3c56c162a2a4543  verifier/test_pagination.py
58d36dae61e6db0f15fb9506ef349ae141a22f5d29605f27f335720cf7edde9c  verifier/test_performance.py
265b59f9f3129ccaab3f123999d46d4e513a4bffbb1ac28d2e824f7a6ceefe7f  verifier/test_robustness.py
4e85f5c6e42938740d975479eb5e6a18a5d66a76600a761944c9d823cc1519ff  pytest.ini
```

## 11. 附录：候选仓库 refs、文件清单与泄漏扫描

```text
Candidate repository: https://github.com/vivo21/p18956-ledgerlens-candidate
Anonymous clone command: git -c credential.helper= clone --depth 1 --branch main https://github.com/vivo21/p18956-ledgerlens-candidate.git <dir>
clone HEAD: 0e7f24037b6981fb34881695ddffb1d78264be16
git ls-remote --heads origin:
0e7f24037b6981fb34881695ddffb1d78264be16	refs/heads/main
git branch -a in clone:
* main
  remotes/origin/main
git ls-files count: 33
git ls-files:
.gitattributes
.gitignore
LICENSE
README.md
TASK.md
ledger/__init__.py
ledger/api.py
ledger/apps.py
ledger/management/__init__.py
ledger/management/commands/__init__.py
ledger/management/commands/seed_demo.py
ledger/migrations/0001_initial.py
ledger/migrations/__init__.py
ledger/models.py
ledger/urls.py
ledgerlens/__init__.py
ledgerlens/settings.py
ledgerlens/urls.py
ledgerlens/wsgi.py
manage.py
pytest.ini
requirements.txt
run.ps1
run.sh
verifier/__init__.py
verifier/measure.py
verifier/pgruntime.py
verifier/run.py
verifier/support.py
verifier/test_contract.py
verifier/test_pagination.py
verifier/test_performance.py
verifier/test_robustness.py
```

```text
Candidate leak scan of working tree files (excluding .git and .venv)
tokens: solution/optimize.patch, alt/fix.patch, evidence/evasion, solution-ref, alt-ref, evade-, EVIDENCE.md, SELF-CHECK.md, C:\Users\Hzj, clawhunt
hits: none
```

```text
candidate verifier/test_performance.py sha256=58d36dae61e6db0f15fb9506ef349ae141a22f5d29605f27f335720cf7edde9c
review   verifier/test_performance.py sha256=58d36dae61e6db0f15fb9506ef349ae141a22f5d29605f27f335720cf7edde9c
match=True
```

第 3 轮 `evidence/clone-*.txt` 是 commit `a73b537` 的历史克隆记录；本轮候选初始 workspace 的匿名 clone 记录见 `evidence/candidate-clone-baseline.txt`。最终公开审查 HEAD 的 clone 结果由工作台任务目录的 `selfcheck.md` 追加记录。
