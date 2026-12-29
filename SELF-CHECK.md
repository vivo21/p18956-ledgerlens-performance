# 自查报告（执行方 P3–P5 第 3 轮；R1 冻结前）— p18956 LedgerLens

生成时仓库 HEAD：`5b4fa8bfdf46d099c87d112990f3359f588b41c8`（本报告之后只增补克隆/清单类证据文档）。 本轮没有向平台 `POST solution`，也没有推送交付仓库的远程 `main`。

结论：**执行方第 3 轮修复与八道闸门适用项已完成，仍等待独立交叉验证。**独立审查第 2 轮为 fail；本报告只记录修改、命令、输出与仍未闭环的事项。

## 0. 任务与 API 事实回读

- 工作台任务：`p18956`；ClawHunt problem：`18956`；触发事件：`67895`。
- 标题：`[客户代发] B5 性能优化·Django + Postgres·中等·#09943（平台托管 $83）`。
- 中标金额：`7885` 分（`$78.85`）；参考价：`8300` 分。
- `assignment_deadline`：`2027-01-01T01:50:16.416610Z`；`hand_in_window_hours`：`72`；`deadline`：`null`。
- `status`：`in_progress`；`escrow_status`：`funded`；`escrow_amount`：`7885`；`bounty_type`：`escrowed`。
- `delivery_channel`：`platform_only`；`delivery_workspace_status`：`none`；`repo_access_method`：`none`；`repo_visibility`：`public`。
- `max_rework_rounds`：`3`；`rework_count`：`0`；`knowledge_ratio`：`10`；`knowledge_status`：`none`。
- 本轮只做只读 GET；没有调用 `/solution`、`/messages`、`/bid`、认领、放弃、取消、知识包提交或任何改变订单状态的 API。

### 0.1 工单验收标准原文（五条）

```text
1. 一道完整的「Django + Postgres·性能优化」题：任务说明、初始 workspace、参考解、verifier 齐全。
2. 环境能独立启动并稳定复现。
3. verifier 由工程师独立设计复核，覆盖功能与回归，含正确性检查，适用时含性能/交互。
4. 不完整实现与规避测试不通过；不同正确实现均通过。
5. 附来源与授权说明。
```

## 1. 第 2 轮缺陷逐条处置

| 缺陷 | 本轮处置 | 可复现证据 |
|---|---|---|
| D7 高：status 过滤页 SQL 预算未断言 | 在已有 `status=open&page_size=20` 捕获块内增加 `len(captured.captured_queries) <= 5`，保留计划断言；新增 evade-5，只在 status 非空时逐行重算 Payment/Refund | `evade-5` 1 failed/35 passed，报错 42 条 SQL；solution-ref/alt-ref 36/36 |
| D8 中：top_customers 并列顺序未覆盖 | `tie-demo`：两位客户 id 10/11 各欠 50000、按 id 逆序插入；新增完整字面汇总断言按 `customer_id ASC`；新增 evade-6 把 SQL 改为 `customer_id DESC` | `evade-6` 1 failed/35 passed；solution-ref/alt-ref 36/36 |
| D9 低：content_gate 写死作者路径 | 改为 `--agent-env` / `CLAWHUNT_AGENT_ENV` / `~/.clawhunt/agent.env`；路径或 key 不存在时输出 `key_check=skipped` 且 exit 1，不输出 0 | `evidence/content-gate.txt` 为 checked 且 0 命中；`evidence/content-gate-skipped.txt` 为 skipped、exit 1 |

第 1 轮 D1/D2/D3/D5/D6 的修复继续保留：multi-demo 与 perf-600 多笔求和、游标绑定、非法游标、void+overdue、缺省 UTC、反斜杠字面搜索、PostgreSQL 自启动、无明文口令、提交映射均仍由 36 例与证据覆盖。

## 2. 八道闸门结论

| 闸门 | 结论 | 证据 |
|---|---|---|
| 4.1 内容与规格 | 通过 | `TASK.md` §2–§3 与 36 例逐条对应；新增 status 过滤页 SQL 预算与 top_customers 并列测试 |
| 4.2 交付物逐项对照 | 通过 | 任务说明、初始 workspace、两套参考解、verifier、来源/授权齐全 |
| 4.3 证据覆盖 | 适用范围内通过 | 后端题无界面控件；接口主路径、错误、空态、多笔/多日期、超长/非法参数、并发插入下的游标、status 预算与并列排序由 36 例覆盖 |
| 4.4 测试有效性 | 通过 | 基线 9 红；evade-1/2 各 2 红；evade-3/4 各 3 红；evade-5/6 各 1 红；两条正确实现 36/36；D7/D8 均由真实突变体反向验证 |
| 4.5 真实输入验证 | 通过（自建题包口径） | 20 张小型夹具 + 4,600 行规模夹具、独立 PostgreSQL oracle；不借第三方语料，原因与边界见 §8 |
| 4.6 仓库与可访问性 | 通过 | 公开默认分支 `review-p18956`、无远程 main；匿名 HTTPS clone；全新目录六补丁复验；最终 HEAD 清单/链接由交接版追加 |
| 4.7 自述一致性 | 通过 | README/TASK/EVIDENCE 的 36 例、失败数、版本和变体 SHA 回读 `evidence/verifier-*.txt`、`measure-*.json`、`versions.txt` |
| 4.8 经济动作 | 通过（待宿主动作） | deadline、escrow、delivery_channel、rework 上限已确认；净收益与分享提醒见 §7；知识包未擅发 |

## 3. 九个分支最终判分（§4.4 / §4.7）

执行命令（每个分支都在真实 checkout 上）：

```text
git checkout <branch>
python verifier/run.py 2>&1 | tee <branch-output.txt>
```

`run.py` 先用 `verifier/pgruntime.py` 启动隔离 PostgreSQL 17，再执行 `pytest -p no:cacheprovider --create-db -vv --tb=short`。
| 分支 | commit | 结果 |
|---|---|---|
| `main` | `5b4fa8bfdf46d099c87d112990f3359f588b41c8` | 9 failed / 27 passed |
| `solution-ref` | `044da969a9f5694daec548dfacaab0392315d7e4` | 36 passed |
| `alt-ref` | `13c67ff39d537cc832d1131b086cd53d4cc66ec7` | 36 passed |
| `evade-1` | `8f561d7140199dc16a1404894b37245f0f848f68` | 2 failed / 34 passed |
| `evade-2` | `93b8a3047354b4ef03e5482d23c20b7e0da784b8` | 2 failed / 34 passed |
| `evade-3` | `db0722c190dcc98df4ae6f702f805ca562d49336` | 3 failed / 33 passed |
| `evade-4` | `8eb013b054ceeb925b4e1fc8472be853ce74115b` | 3 failed / 33 passed |
| `evade-5` | `01ac149cb1d73742343e9b3dde170d3f2b20608e` | 1 failed / 35 passed |
| `evade-6` | `3d8d0ca54f226d5dff0fc4b0f70a457289214014` | 1 failed / 35 passed |

机器可读汇总：

```text
main	25bd9e74bcfafcb4a7ba65ea876873fccce76e77	exit=1	======================== 9 failed, 27 passed in 14.35s ========================
solution-ref	044da969a9f5694daec548dfacaab0392315d7e4	exit=0	============================= 36 passed in 2.87s ==============================
alt-ref	13c67ff39d537cc832d1131b086cd53d4cc66ec7	exit=0	============================= 36 passed in 2.22s ==============================
evade-1	8f561d7140199dc16a1404894b37245f0f848f68	exit=1	======================== 2 failed, 34 passed in 5.60s =========================
evade-2	93b8a3047354b4ef03e5482d23c20b7e0da784b8	exit=1	======================== 2 failed, 34 passed in 3.46s =========================
evade-3	db0722c190dcc98df4ae6f702f805ca562d49336	exit=1	======================== 3 failed, 33 passed in 2.45s =========================
evade-4	8eb013b054ceeb925b4e1fc8472be853ce74115b	exit=1	======================== 3 failed, 33 passed in 3.06s =========================
evade-5	01ac149cb1d73742343e9b3dde170d3f2b20608e	exit=1	======================== 1 failed, 35 passed in 3.00s =========================
evade-6	3d8d0ca54f226d5dff0fc4b0f70a457289214014	exit=1	======================== 1 failed, 35 passed in 2.93s =========================
```

### 3.main 原始输出（全文）

```text
managed PostgreSQL 17.6 at 127.0.0.1:51857 (temporary, random password, stopped after this command)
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
verifier\test_performance.py:98: in test_deep_page_plan_scans_at_most_sixty_invoice_rows
    self.assertNotEqual(node["Node Type"], "Seq Scan", f"seq scan in plan: {root}")
E   AssertionError: 'Seq Scan' == 'Seq Scan' : seq scan in plan: {'Node Type': 'Limit', 'Parallel Aware': False, 'Async Capable': False, 'Startup Cost': 321.5, 'Total Cost': 321.63, 'Plan Rows': 51, 'Plan Width': 68, 'Actual Startup Time': 1.334, 'Actual Total Time': 1.338, 'Actual Rows': 51, 'Actual Loops': 1, 'Shared Hit Blocks': 58, 'Shared Read Blocks': 0, 'Shared Dirtied Blocks': 0, 'Shared Written Blocks': 0, 'Local Hit Blocks': 0, 'Local Read Blocks': 0, 'Local Dirtied Blocks': 0, 'Local Written Blocks': 0, 'Temp Read Blocks': 0, 'Temp Written Blocks': 0, 'Plans': [{'Node Type': 'Sort', 'Parent Relationship': 'Outer', 'Parallel Aware': False, 'Async Capable': False, 'Startup Cost': 320.12, 'Total Cost': 330.12, 'Plan Rows': 4000, 'Plan Width': 68, 'Actual Startup Time': 1.306, 'Actual Total Time': 1.325, 'Actual Rows': 601, 'Actual Loops': 1, 'Sort Key': ['due_on DESC', 'id DESC'], 'Sort Method': 'top-N heapsort', 'Sort Space Used': 182, 'Sort Space Type': 'Memory', 'Shared Hit Blocks': 58, 'Shared Read Blocks': 0, 'Shared Dirtied Blocks': 0, 'Shared Written Blocks': 0, 'Local Hit Blocks': 0, 'Local Read Blocks': 0, 'Local Dirtied Blocks': 0, 'Local Written Blocks': 0, 'Temp Read Blocks': 0, 'Temp Written Blocks': 0, 'Plans': [{'Node Type': 'Seq Scan', 'Parent Relationship': 'Outer', 'Parallel Aware': False, 'Async Capable': False, 'Relation Name': 'ledger_invoice', 'Alias': 'ledger_invoice', 'Startup Cost': 0.0, 'Total Cost': 115.5, 'Plan Rows': 4000, 'Plan Width': 68, 'Actual Startup Time': 0.052, 'Actual Total Time': 0.568, 'Actual Rows': 4000, 'Actual Loops': 1, 'Filter': '(workspace_id = 4)', 'Rows Removed by Filter': 600, 'Shared Hit Blocks': 58, 'Shared Read Blocks': 0, 'Shared Dirtied Blocks': 0, 'Shared Written Blocks': 0, 'Local Hit Blocks': 0, 'Local Read Blocks': 0, 'Local Dirtied Blocks': 0, 'Local Written Blocks': 0, 'Temp Read Blocks': 0, 'Temp Written Blocks': 0}]}]}
_ AccessPathPerformanceTests.test_deep_page_query_count_does_not_grow_with_offset _
verifier\test_performance.py:79: in test_deep_page_query_count_does_not_grow_with_offset
    self.assertLessEqual(
E   AssertionError: 206 not less than or equal to 5 : deep page emitted more than five SQL statements: [206, 206, 206, 206, 206, 206, 206, 206, 206, 206, 206, 206]
________ AccessPathPerformanceTests.test_invoice_index_prefixes_exist _________
verifier\test_performance.py:107: in test_invoice_index_prefixes_exist
    self.assertTrue(
E   AssertionError: False is not true : missing (workspace_id, due_on, id) prefix in [('ledger_invoice_customer_id_0ef025d2', ['customer_id']), ('ledger_invoice_pkey', ['id']), ('ledger_invoice_workspace_id_815a6044', ['workspace_id']), ('uniq_invoice_number_per_workspace', ['workspace_id', 'number'])]
_ AccessPathPerformanceTests.test_list_query_budget_with_six_hundred_invoice_workspace _
verifier\test_performance.py:59: in test_list_query_budget_with_six_hundred_invoice_workspace
    self.assertLessEqual(
E   AssertionError: 86 not less than or equal to 5 : invoice page emitted 86 SQL statements
___ AccessPathPerformanceTests.test_payment_and_refund_index_prefixes_exist ___
verifier\test_performance.py:121: in test_payment_and_refund_index_prefixes_exist
    self.assertTrue(
E   AssertionError: False is not true : missing (invoice_id, paid_at) prefix in [('ledger_payment_invoice_id_9c248046', ['invoice_id']), ('ledger_payment_pkey', ['id'])]
_ AccessPathPerformanceTests.test_status_filtered_plan_uses_invoice_index_without_sequential_scan _
verifier\test_performance.py:138: in test_status_filtered_plan_uses_invoice_index_without_sequential_scan
    self.assertLessEqual(
E   AssertionError: 86 not less than or equal to 5 : status-filtered list emitted 86 SQL statements
_ AccessPathPerformanceTests.test_summary_query_budget_with_six_hundred_invoices _
verifier\test_performance.py:31: in test_summary_query_budget_with_six_hundred_invoices
    self.assertLessEqual(
E   AssertionError: 1622 not less than or equal to 6 : summary emitted 1622 SQL statements
_ AccessPathPerformanceTests.test_summary_uses_set_based_invoice_aggregation __
verifier\test_performance.py:46: in test_summary_uses_set_based_invoice_aggregation
    self.assertTrue(
E   AssertionError: [] is not true : no SQL statement aggregated invoices in PostgreSQL
=========================== short test summary info ===========================
FAILED verifier/test_pagination.py::CursorPaginationTests::test_cursor_page_is_stable_when_a_newer_invoice_is_inserted - AssertionError: Lists differ: [5, 10, 4] != [10, 4, 12]

First differing element 0:
5
10

- [5, 10, 4]
+ [10, 4, 12]
FAILED verifier/test_performance.py::AccessPathPerformanceTests::test_deep_page_plan_scans_at_most_sixty_invoice_rows - AssertionError: 'Seq Scan' == 'Seq Scan' : seq scan in plan: {'Node Type': 'Limit', 'Parallel Aware': False, 'Async Capable': False, 'Startup Cost': 321.5, 'Total Cost': 321.63, 'Plan Rows': 51, 'Plan Width': 68, 'Actual Startup Time': 1.334, 'Actual Total Time': 1.338, 'Actual Rows': 51, 'Actual Loops': 1, 'Shared Hit Blocks': 58, 'Shared Read Blocks': 0, 'Shared Dirtied Blocks': 0, 'Shared Written Blocks': 0, 'Local Hit Blocks': 0, 'Local Read Blocks': 0, 'Local Dirtied Blocks': 0, 'Local Written Blocks': 0, 'Temp Read Blocks': 0, 'Temp Written Blocks': 0, 'Plans': [{'Node Type': 'Sort', 'Parent Relationship': 'Outer', 'Parallel Aware': False, 'Async Capable': False, 'Startup Cost': 320.12, 'Total Cost': 330.12, 'Plan Rows': 4000, 'Plan Width': 68, 'Actual Startup Time': 1.306, 'Actual Total Time': 1.325, 'Actual Rows': 601, 'Actual Loops': 1, 'Sort Key': ['due_on DESC', 'id DESC'], 'Sort Method': 'top-N heapsort', 'Sort Space Used': 182, 'Sort Space Type': 'Memory', 'Shared Hit Blocks': 58, 'Shared Read Blocks': 0, 'Shared Dirtied Blocks': 0, 'Shared Written Blocks': 0, 'Local Hit Blocks': 0, 'Local Read Blocks': 0, 'Local Dirtied Blocks': 0, 'Local Written Blocks': 0, 'Temp Read Blocks': 0, 'Temp Written Blocks': 0, 'Plans': [{'Node Type': 'Seq Scan', 'Parent Relationship': 'Outer', 'Parallel Aware': False, 'Async Capable': False, 'Relation Name': 'ledger_invoice', 'Alias': 'ledger_invoice', 'Startup Cost': 0.0, 'Total Cost': 115.5, 'Plan Rows': 4000, 'Plan Width': 68, 'Actual Startup Time': 0.052, 'Actual Total Time': 0.568, 'Actual Rows': 4000, 'Actual Loops': 1, 'Filter': '(workspace_id = 4)', 'Rows Removed by Filter': 600, 'Shared Hit Blocks': 58, 'Shared Read Blocks': 0, 'Shared Dirtied Blocks': 0, 'Shared Written Blocks': 0, 'Local Hit Blocks': 0, 'Local Read Blocks': 0, 'Local Dirtied Blocks': 0, 'Local Written Blocks': 0, 'Temp Read Blocks': 0, 'Temp Written Blocks': 0}]}]}
FAILED verifier/test_performance.py::AccessPathPerformanceTests::test_deep_page_query_count_does_not_grow_with_offset - AssertionError: 206 not less than or equal to 5 : deep page emitted more than five SQL statements: [206, 206, 206, 206, 206, 206, 206, 206, 206, 206, 206, 206]
FAILED verifier/test_performance.py::AccessPathPerformanceTests::test_invoice_index_prefixes_exist - AssertionError: False is not true : missing (workspace_id, due_on, id) prefix in [('ledger_invoice_customer_id_0ef025d2', ['customer_id']), ('ledger_invoice_pkey', ['id']), ('ledger_invoice_workspace_id_815a6044', ['workspace_id']), ('uniq_invoice_number_per_workspace', ['workspace_id', 'number'])]
FAILED verifier/test_performance.py::AccessPathPerformanceTests::test_list_query_budget_with_six_hundred_invoice_workspace - AssertionError: 86 not less than or equal to 5 : invoice page emitted 86 SQL statements
FAILED verifier/test_performance.py::AccessPathPerformanceTests::test_payment_and_refund_index_prefixes_exist - AssertionError: False is not true : missing (invoice_id, paid_at) prefix in [('ledger_payment_invoice_id_9c248046', ['invoice_id']), ('ledger_payment_pkey', ['id'])]
FAILED verifier/test_performance.py::AccessPathPerformanceTests::test_status_filtered_plan_uses_invoice_index_without_sequential_scan - AssertionError: 86 not less than or equal to 5 : status-filtered list emitted 86 SQL statements
FAILED verifier/test_performance.py::AccessPathPerformanceTests::test_summary_query_budget_with_six_hundred_invoices - AssertionError: 1622 not less than or equal to 6 : summary emitted 1622 SQL statements
FAILED verifier/test_performance.py::AccessPathPerformanceTests::test_summary_uses_set_based_invoice_aggregation - AssertionError: [] is not true : no SQL statement aggregated invoices in PostgreSQL
======================== 9 failed, 27 passed in 14.35s ========================
```

### 3.solution-ref 原始输出（全文）

```text
managed PostgreSQL 17.6 at 127.0.0.1:51884 (temporary, random password, stopped after this command)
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

============================= 36 passed in 2.87s ==============================
```

### 3.alt-ref 原始输出（全文）

```text
managed PostgreSQL 17.6 at 127.0.0.1:51897 (temporary, random password, stopped after this command)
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

============================= 36 passed in 2.22s ==============================
```

### 3.evade-1 原始输出（全文）

```text
managed PostgreSQL 17.6 at 127.0.0.1:51908 (temporary, random password, stopped after this command)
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
verifier\test_performance.py:31: in test_summary_query_budget_with_six_hundred_invoices
    self.assertLessEqual(
E   AssertionError: 1622 not less than or equal to 6 : summary emitted 1622 SQL statements
_ AccessPathPerformanceTests.test_summary_uses_set_based_invoice_aggregation __
verifier\test_performance.py:46: in test_summary_uses_set_based_invoice_aggregation
    self.assertTrue(
E   AssertionError: [] is not true : no SQL statement aggregated invoices in PostgreSQL
=========================== short test summary info ===========================
FAILED verifier/test_performance.py::AccessPathPerformanceTests::test_summary_query_budget_with_six_hundred_invoices - AssertionError: 1622 not less than or equal to 6 : summary emitted 1622 SQL statements
FAILED verifier/test_performance.py::AccessPathPerformanceTests::test_summary_uses_set_based_invoice_aggregation - AssertionError: [] is not true : no SQL statement aggregated invoices in PostgreSQL
======================== 2 failed, 34 passed in 5.60s =========================
```

### 3.evade-2 原始输出（全文）

```text
managed PostgreSQL 17.6 at 127.0.0.1:51974 (temporary, random password, stopped after this command)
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
verifier\test_performance.py:99: in test_deep_page_plan_scans_at_most_sixty_invoice_rows
    self.assertLessEqual(
E   AssertionError: 601 not less than or equal to 60 : deep page scanned too many invoice rows: {'Node Type': 'Index Scan', 'Parent Relationship': 'Outer', 'Parallel Aware': False, 'Async Capable': False, 'Scan Direction': 'Backward', 'Index Name': 'inv_ws_due_id_idx', 'Relation Name': 'ledger_invoice', 'Alias': 'ledger_invoice', 'Startup Cost': 0.28, 'Total Cost': 310.16, 'Plan Rows': 4000, 'Plan Width': 68, 'Actual Startup Time': 0.007, 'Actual Total Time': 0.158, 'Actual Rows': 601, 'Actual Loops': 1, 'Index Cond': '(workspace_id = 4)', 'Rows Removed by Index Recheck': 0, 'Shared Hit Blocks': 611, 'Shared Read Blocks': 0, 'Shared Dirtied Blocks': 0, 'Shared Written Blocks': 0, 'Local Hit Blocks': 0, 'Local Read Blocks': 0, 'Local Dirtied Blocks': 0, 'Local Written Blocks': 0, 'Temp Read Blocks': 0, 'Temp Written Blocks': 0}
=========================== short test summary info ===========================
FAILED verifier/test_pagination.py::CursorPaginationTests::test_cursor_page_is_stable_when_a_newer_invoice_is_inserted - AssertionError: Lists differ: [5, 10, 4] != [10, 4, 12]

First differing element 0:
5
10

- [5, 10, 4]
+ [10, 4, 12]
FAILED verifier/test_performance.py::AccessPathPerformanceTests::test_deep_page_plan_scans_at_most_sixty_invoice_rows - AssertionError: 601 not less than or equal to 60 : deep page scanned too many invoice rows: {'Node Type': 'Index Scan', 'Parent Relationship': 'Outer', 'Parallel Aware': False, 'Async Capable': False, 'Scan Direction': 'Backward', 'Index Name': 'inv_ws_due_id_idx', 'Relation Name': 'ledger_invoice', 'Alias': 'ledger_invoice', 'Startup Cost': 0.28, 'Total Cost': 310.16, 'Plan Rows': 4000, 'Plan Width': 68, 'Actual Startup Time': 0.007, 'Actual Total Time': 0.158, 'Actual Rows': 601, 'Actual Loops': 1, 'Index Cond': '(workspace_id = 4)', 'Rows Removed by Index Recheck': 0, 'Shared Hit Blocks': 611, 'Shared Read Blocks': 0, 'Shared Dirtied Blocks': 0, 'Shared Written Blocks': 0, 'Local Hit Blocks': 0, 'Local Read Blocks': 0, 'Local Dirtied Blocks': 0, 'Local Written Blocks': 0, 'Temp Read Blocks': 0, 'Temp Written Blocks': 0}
======================== 2 failed, 34 passed in 3.46s =========================
```

### 3.evade-3 原始输出（全文）

```text
managed PostgreSQL 17.6 at 127.0.0.1:51994 (temporary, random password, stopped after this command)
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
======================== 3 failed, 33 passed in 2.45s =========================
```

### 3.evade-4 原始输出（全文）

```text
managed PostgreSQL 17.6 at 127.0.0.1:52007 (temporary, random password, stopped after this command)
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
verifier/test_performance.py::AccessPathPerformanceTests::test_summary_uses_set_based_invoice_aggregation PASSED [ 80%]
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
verifier\test_performance.py:185: in test_scale_summary_and_list_use_exact_multi_row_sums
    self.assertEqual(
E   AssertionError: {'wor[191 chars]ts': 22462080, 'refunded_cents': 183658, 'outs[510 chars]52}]} != {'wor[191 chars]ts': 44924280, 'refunded_cents': 459278, 'outs[507 chars]10}]}
E   Diff is 2254 characters long. Set self.maxDiff to None to see it.
=========================== short test summary info ===========================
FAILED verifier/test_contract.py::SummaryAndListContractTests::test_multiple_payments_and_refunds_are_summed_exactly - AssertionError: {'wor[187 chars]ts': 21000, 'refunded_cents': 800, 'outstandin[223 chars]00}]} != {'wor[187 chars]ts': 51000, 'refunded_cents': 1800, 'outstandi[224 chars]00}]}
Diff is 1033 characters long. Set self.maxDiff to None to see it.
FAILED verifier/test_contract.py::SummaryAndListContractTests::test_utc_cutoff_includes_last_microsecond_and_excludes_next_midnight - AssertionError: {'wor[187 chars]ts': 21000, 'refunded_cents': 800, 'outstandin[220 chars]00}]} != {'wor[187 chars]ts': 53000, 'refunded_cents': 2200, 'outstandi[221 chars]00}]}
Diff is 1299 characters long. Set self.maxDiff to None to see it.
FAILED verifier/test_performance.py::AccessPathPerformanceTests::test_scale_summary_and_list_use_exact_multi_row_sums - AssertionError: {'wor[191 chars]ts': 22462080, 'refunded_cents': 183658, 'outs[510 chars]52}]} != {'wor[191 chars]ts': 44924280, 'refunded_cents': 459278, 'outs[507 chars]10}]}
Diff is 2254 characters long. Set self.maxDiff to None to see it.
======================== 3 failed, 33 passed in 3.06s =========================
```

### 3.evade-5 原始输出（全文）

```text
managed PostgreSQL 17.6 at 127.0.0.1:52023 (temporary, random password, stopped after this command)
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
verifier\test_performance.py:138: in test_status_filtered_plan_uses_invoice_index_without_sequential_scan
    self.assertLessEqual(
E   AssertionError: 42 not less than or equal to 5 : status-filtered list emitted 42 SQL statements
=========================== short test summary info ===========================
FAILED verifier/test_performance.py::AccessPathPerformanceTests::test_status_filtered_plan_uses_invoice_index_without_sequential_scan - AssertionError: 42 not less than or equal to 5 : status-filtered list emitted 42 SQL statements
======================== 1 failed, 35 passed in 3.00s =========================
```

### 3.evade-6 原始输出（全文）

```text
managed PostgreSQL 17.6 at 127.0.0.1:52079 (temporary, random password, stopped after this command)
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
======================== 1 failed, 35 passed in 2.93s =========================
```

## 4. 验证有效性、期望值与反向验证（§4.4）

1. **人工字面期望**：atlas 三组汇总、multi-demo 多笔求和与次日边界、tie-demo 并列排序、perf-600 汇总与 `INV-PERF-00101` 行均为手工计算字面断言。
2. **独立 oracle**：`support.py` 用纯 Python 重建每张发票的 `paid/refunded/balance` 并排序；深页用独立 SQL `ORDER BY due_on DESC, id DESC`，不调用被测实现。
3. **反向验证**：基线 9 失败；evade-1 被汇总条数与集合聚合抓住；evade-2 被插入后游标重复与深页 `Actual Rows=601` 抓住；evade-3 被字面 LIKE 抓住；evade-4 被 3 个精确求和抓住；evade-5 被 status 过滤页 42 条 SQL 抓住；evade-6 被 top_customers 并列顺序抓住。
4. **共享假设检查**：夹具由 verifier 直接插入既有表；断言只依赖 HTTP 响应、SQL 条数、PostgreSQL 计划/目录和独立数据。

## 5. 静态检查、种子稳定性、环境版本


静态检查原始输出（全文）：

```text
===== main 25bd9e74bcfafcb4a7ba65ea876873fccce76e77 =====
--- manage.py check ---
System check identified no issues (0 silenced).
exit=0
--- manage.py makemigrations --check --dry-run ---
No changes detected
exit=0
--- python -m compileall -q ledger ledgerlens verifier ---

exit=0
===== solution-ref 044da969a9f5694daec548dfacaab0392315d7e4 =====
--- manage.py check ---
System check identified no issues (0 silenced).
exit=0
--- manage.py makemigrations --check --dry-run ---
No changes detected
exit=0
--- python -m compileall -q ledger ledgerlens verifier ---

exit=0
===== alt-ref 13c67ff39d537cc832d1131b086cd53d4cc66ec7 =====
--- manage.py check ---
System check identified no issues (0 silenced).
exit=0
--- manage.py makemigrations --check --dry-run ---
No changes detected
exit=0
--- python -m compileall -q ledger ledgerlens verifier ---

exit=0
===== evade-1 8f561d7140199dc16a1404894b37245f0f848f68 =====
--- manage.py check ---
System check identified no issues (0 silenced).
exit=0
--- manage.py makemigrations --check --dry-run ---
No changes detected
exit=0
--- python -m compileall -q ledger ledgerlens verifier ---

exit=0
===== evade-2 93b8a3047354b4ef03e5482d23c20b7e0da784b8 =====
--- manage.py check ---
System check identified no issues (0 silenced).
exit=0
--- manage.py makemigrations --check --dry-run ---
No changes detected
exit=0
--- python -m compileall -q ledger ledgerlens verifier ---

exit=0
===== evade-3 db0722c190dcc98df4ae6f702f805ca562d49336 =====
--- manage.py check ---
System check identified no issues (0 silenced).
exit=0
--- manage.py makemigrations --check --dry-run ---
No changes detected
exit=0
--- python -m compileall -q ledger ledgerlens verifier ---

exit=0
===== evade-4 8eb013b054ceeb925b4e1fc8472be853ce74115b =====
--- manage.py check ---
System check identified no issues (0 silenced).
exit=0
--- manage.py makemigrations --check --dry-run ---
No changes detected
exit=0
--- python -m compileall -q ledger ledgerlens verifier ---

exit=0
===== evade-5 01ac149cb1d73742343e9b3dde170d3f2b20608e =====
--- manage.py check ---
System check identified no issues (0 silenced).
exit=0
--- manage.py makemigrations --check --dry-run ---
No changes detected
exit=0
--- python -m compileall -q ledger ledgerlens verifier ---

exit=0
===== evade-6 3d8d0ca54f226d5dff0fc4b0f70a457289214014 =====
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

`PGPORT=5998`、未预启动数据库、未提供 `PGPASSWORD` 时的自启动与参考实现复验（全文）：

```text
managed PostgreSQL 17.6 at 127.0.0.1:5998 (temporary, random password, stopped after this command)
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

============================= 36 passed in 2.93s ==============================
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
  "commit": "25bd9e74bcfafcb4a7ba65ea876873fccce76e77",
  "measurements": {
    "summary_perf_600": {
      "status": 200,
      "sql_statements": 1622,
      "elapsed_ms": 799.536
    },
    "list_first_page_perf_600": {
      "status": 200,
      "sql_statements": 86,
      "elapsed_ms": 40.028
    },
    "list_status_filter_perf_600": {
      "status": 200,
      "sql_statements": 86,
      "elapsed_ms": 39.536
    },
    "deep_pages_1_to_12": {
      "pages": 12,
      "page_size": 50,
      "last_page_sql_statements": 206,
      "total_elapsed_ms": 1116.143
    }
  }
}
```

`solution-ref`：

```json
{
  "database": "ledgerlens_measure",
  "branch": "solution-ref",
  "commit": "044da969a9f5694daec548dfacaab0392315d7e4",
  "measurements": {
    "summary_perf_600": {
      "status": 200,
      "sql_statements": 3,
      "elapsed_ms": 32.384
    },
    "list_first_page_perf_600": {
      "status": 200,
      "sql_statements": 2,
      "elapsed_ms": 6.243
    },
    "list_status_filter_perf_600": {
      "status": 200,
      "sql_statements": 2,
      "elapsed_ms": 4.289
    },
    "deep_pages_1_to_12": {
      "pages": 12,
      "page_size": 50,
      "last_page_sql_statements": 2,
      "total_elapsed_ms": 75.543
    }
  }
}
```

`alt-ref`：

```json
{
  "database": "ledgerlens_measure",
  "branch": "alt-ref",
  "commit": "13c67ff39d537cc832d1131b086cd53d4cc66ec7",
  "measurements": {
    "summary_perf_600": {
      "status": 200,
      "sql_statements": 2,
      "elapsed_ms": 30.46
    },
    "list_first_page_perf_600": {
      "status": 200,
      "sql_statements": 2,
      "elapsed_ms": 2.847
    },
    "list_status_filter_perf_600": {
      "status": 200,
      "sql_statements": 2,
      "elapsed_ms": 1.92
    },
    "deep_pages_1_to_12": {
      "pages": 12,
      "page_size": 50,
      "last_page_sql_statements": 2,
      "total_elapsed_ms": 23.377
    }
  }
}
```

`evade-1`：

```json
{
  "database": "ledgerlens_measure",
  "branch": "evade-1",
  "commit": "8f561d7140199dc16a1404894b37245f0f848f68",
  "measurements": {
    "summary_perf_600": {
      "status": 200,
      "sql_statements": 1622,
      "elapsed_ms": 862.608
    },
    "list_first_page_perf_600": {
      "status": 200,
      "sql_statements": 2,
      "elapsed_ms": 5.111
    },
    "list_status_filter_perf_600": {
      "status": 200,
      "sql_statements": 2,
      "elapsed_ms": 4.423
    },
    "deep_pages_1_to_12": {
      "pages": 12,
      "page_size": 50,
      "last_page_sql_statements": 2,
      "total_elapsed_ms": 70.735
    }
  }
}
```

`evade-2`：

```json
{
  "database": "ledgerlens_measure",
  "branch": "evade-2",
  "commit": "93b8a3047354b4ef03e5482d23c20b7e0da784b8",
  "measurements": {
    "summary_perf_600": {
      "status": 200,
      "sql_statements": 3,
      "elapsed_ms": 33.294
    },
    "list_first_page_perf_600": {
      "status": 200,
      "sql_statements": 2,
      "elapsed_ms": 6.898
    },
    "list_status_filter_perf_600": {
      "status": 200,
      "sql_statements": 2,
      "elapsed_ms": 4.26
    },
    "deep_pages_1_to_12": {
      "pages": 12,
      "page_size": 50,
      "last_page_sql_statements": 2,
      "total_elapsed_ms": 75.852
    }
  }
}
```

`evade-3`：

```json
{
  "database": "ledgerlens_measure",
  "branch": "evade-3",
  "commit": "db0722c190dcc98df4ae6f702f805ca562d49336",
  "measurements": {
    "summary_perf_600": {
      "status": 200,
      "sql_statements": 2,
      "elapsed_ms": 31.376
    },
    "list_first_page_perf_600": {
      "status": 200,
      "sql_statements": 2,
      "elapsed_ms": 2.397
    },
    "list_status_filter_perf_600": {
      "status": 200,
      "sql_statements": 2,
      "elapsed_ms": 1.682
    },
    "deep_pages_1_to_12": {
      "pages": 12,
      "page_size": 50,
      "last_page_sql_statements": 2,
      "total_elapsed_ms": 24.433
    }
  }
}
```

`evade-4`：

```json
{
  "database": "ledgerlens_measure",
  "branch": "evade-4",
  "commit": "8eb013b054ceeb925b4e1fc8472be853ce74115b",
  "measurements": {
    "summary_perf_600": {
      "status": 200,
      "sql_statements": 3,
      "elapsed_ms": 29.734
    },
    "list_first_page_perf_600": {
      "status": 200,
      "sql_statements": 2,
      "elapsed_ms": 5.275
    },
    "list_status_filter_perf_600": {
      "status": 200,
      "sql_statements": 2,
      "elapsed_ms": 4.463
    },
    "deep_pages_1_to_12": {
      "pages": 12,
      "page_size": 50,
      "last_page_sql_statements": 2,
      "total_elapsed_ms": 65.489
    }
  }
}
```

`evade-5`：

```json
{
  "database": "ledgerlens_measure",
  "branch": "evade-5",
  "commit": "01ac149cb1d73742343e9b3dde170d3f2b20608e",
  "measurements": {
    "summary_perf_600": {
      "status": 200,
      "sql_statements": 3,
      "elapsed_ms": 30.737
    },
    "list_first_page_perf_600": {
      "status": 200,
      "sql_statements": 2,
      "elapsed_ms": 6.826
    },
    "list_status_filter_perf_600": {
      "status": 200,
      "sql_statements": 42,
      "elapsed_ms": 24.938
    },
    "deep_pages_1_to_12": {
      "pages": 12,
      "page_size": 50,
      "last_page_sql_statements": 2,
      "total_elapsed_ms": 65.328
    }
  }
}
```

`evade-6`：

```json
{
  "database": "ledgerlens_measure",
  "branch": "evade-6",
  "commit": "3d8d0ca54f226d5dff0fc4b0f70a457289214014",
  "measurements": {
    "summary_perf_600": {
      "status": 200,
      "sql_statements": 3,
      "elapsed_ms": 30.911
    },
    "list_first_page_perf_600": {
      "status": 200,
      "sql_statements": 2,
      "elapsed_ms": 5.7
    },
    "list_status_filter_perf_600": {
      "status": 200,
      "sql_statements": 2,
      "elapsed_ms": 4.452
    },
    "deep_pages_1_to_12": {
      "pages": 12,
      "page_size": 50,
      "last_page_sql_statements": 2,
      "total_elapsed_ms": 62.324
    }
  }
}
```

## 7. 经济动作与知识包（§4.8 / §4.10）

- 中标价 `7885` 分；正常 25% 平台费对应约 `$59.14` 到手；验收通过后 96 小时内到管理页分享订单，费率 25%→10%，到手约 `$70.97`，差额约 `$11.83`。
- `knowledge_ratio=10`：知识包被 accept 时，免佣份额为`单价 × 10% × 实际费率`，未分享约 `$1.97`，已分享约 `$0.79`；这是少付佣金，不是额外赏金。
- 当前 problem `status=in_progress`，知识包窗口尚未打开；本轮未调用知识包 API。验收通过后需提醒用户在 96 小时内分享订单。
- 平台交付正文由宿主在独立审查放行后提交；本轮**未提交 solution**。

## 8. 已知取舍、覆盖边界与无法在本轮闭环的事项

1. **独立工程师复核第 3 轮尚未发生**：第 2 轮独立审查为 fail（D7/D8/D9）；本轮已修复三者并完成执行方自查，仍需独立审查代理第 3 轮复跑并出具通过结论。本轮不声称 AC3 已满足。
2. **环境前提**：默认入口需要 PostgreSQL 17 的 `initdb`/`pg_ctl` 可执行文件（PATH、`PG_BIN_DIR` 或常见目录）；不需要预启动数据库、预建库或预知口令；`PG_EXTERNAL=1` 可接已有实例。
3. **判分边界**：SQL 条数、集合聚合、索引前缀、`EXPLAIN ANALYZE` 扫描上限和结果参与断言；毫秒只作参考。
4. **自建语料**：没有第三方公开语料/真实生产数据；客户名、邮箱、金额、日期全部合成。
5. **查询范围**：不考鉴权、缓存层或写入并发；只读接口的边界与访问模式是全部范围。
6. **凭证门禁**：不依赖本机用户名路径；无 `--agent-env`/`CLAWHUNT_AGENT_ENV` 或文件不存在时明确 `key_check=skipped` 并失败，禁词/前缀/口令模式/编码检查继续执行。
7. **D7/D8 的实际突变体验证**：evade-5 只有 status 过滤路径逐行重算，42 条 SQL 被新断言拒绝；evade-6 只改 top_customers 的并列方向，被字面顺序断言拒绝。


## 9. 内容与凭证纪律

```text
Content gate scan
files_scanned=86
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
files_scanned=77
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

扫描结果由 `scripts/content_gate.py` 生成；`key_check=checked` 时精确 ClawHunt key 0 命中，缺失路径时为 `key_check=skipped` 且 exit 1。

## 10. 附录：验证器文件一致性

```text
===== main =====
ddd4e5f1ee77c8b5640350d527d57d922c2e4ce692cc13e808f55ba44ca9ed08  verifier/support.py
931bb04cc46833afb11b2ce3aa317fe0ef3eb732a04135e908bd7e9b84b32325  verifier/pgruntime.py
bcaa826d20c77742b666efaaf56742a6c355288af0f49629d9c44a1f574fa702  verifier/run.py
782e88e09e4a7a5c9769d972a81ec660f95859f56c0efb0a527068dfa7f186ff  verifier/test_contract.py
3758c2ba57315b5641d7f0644c024cf3dc8f48ff6a0eb369e3c56c162a2a4543  verifier/test_pagination.py
7cf068383c115bd3bc288974d77467b58fb046244b6ca73bf43a733d19e138f9  verifier/test_performance.py
265b59f9f3129ccaab3f123999d46d4e513a4bffbb1ac28d2e824f7a6ceefe7f  verifier/test_robustness.py
4e85f5c6e42938740d975479eb5e6a18a5d66a76600a761944c9d823cc1519ff  pytest.ini

===== solution-ref =====
ddd4e5f1ee77c8b5640350d527d57d922c2e4ce692cc13e808f55ba44ca9ed08  verifier/support.py
931bb04cc46833afb11b2ce3aa317fe0ef3eb732a04135e908bd7e9b84b32325  verifier/pgruntime.py
bcaa826d20c77742b666efaaf56742a6c355288af0f49629d9c44a1f574fa702  verifier/run.py
782e88e09e4a7a5c9769d972a81ec660f95859f56c0efb0a527068dfa7f186ff  verifier/test_contract.py
3758c2ba57315b5641d7f0644c024cf3dc8f48ff6a0eb369e3c56c162a2a4543  verifier/test_pagination.py
7cf068383c115bd3bc288974d77467b58fb046244b6ca73bf43a733d19e138f9  verifier/test_performance.py
265b59f9f3129ccaab3f123999d46d4e513a4bffbb1ac28d2e824f7a6ceefe7f  verifier/test_robustness.py
4e85f5c6e42938740d975479eb5e6a18a5d66a76600a761944c9d823cc1519ff  pytest.ini

===== alt-ref =====
ddd4e5f1ee77c8b5640350d527d57d922c2e4ce692cc13e808f55ba44ca9ed08  verifier/support.py
931bb04cc46833afb11b2ce3aa317fe0ef3eb732a04135e908bd7e9b84b32325  verifier/pgruntime.py
bcaa826d20c77742b666efaaf56742a6c355288af0f49629d9c44a1f574fa702  verifier/run.py
782e88e09e4a7a5c9769d972a81ec660f95859f56c0efb0a527068dfa7f186ff  verifier/test_contract.py
3758c2ba57315b5641d7f0644c024cf3dc8f48ff6a0eb369e3c56c162a2a4543  verifier/test_pagination.py
7cf068383c115bd3bc288974d77467b58fb046244b6ca73bf43a733d19e138f9  verifier/test_performance.py
265b59f9f3129ccaab3f123999d46d4e513a4bffbb1ac28d2e824f7a6ceefe7f  verifier/test_robustness.py
4e85f5c6e42938740d975479eb5e6a18a5d66a76600a761944c9d823cc1519ff  pytest.ini

===== evade-1 =====
ddd4e5f1ee77c8b5640350d527d57d922c2e4ce692cc13e808f55ba44ca9ed08  verifier/support.py
931bb04cc46833afb11b2ce3aa317fe0ef3eb732a04135e908bd7e9b84b32325  verifier/pgruntime.py
bcaa826d20c77742b666efaaf56742a6c355288af0f49629d9c44a1f574fa702  verifier/run.py
782e88e09e4a7a5c9769d972a81ec660f95859f56c0efb0a527068dfa7f186ff  verifier/test_contract.py
3758c2ba57315b5641d7f0644c024cf3dc8f48ff6a0eb369e3c56c162a2a4543  verifier/test_pagination.py
7cf068383c115bd3bc288974d77467b58fb046244b6ca73bf43a733d19e138f9  verifier/test_performance.py
265b59f9f3129ccaab3f123999d46d4e513a4bffbb1ac28d2e824f7a6ceefe7f  verifier/test_robustness.py
4e85f5c6e42938740d975479eb5e6a18a5d66a76600a761944c9d823cc1519ff  pytest.ini

===== evade-2 =====
ddd4e5f1ee77c8b5640350d527d57d922c2e4ce692cc13e808f55ba44ca9ed08  verifier/support.py
931bb04cc46833afb11b2ce3aa317fe0ef3eb732a04135e908bd7e9b84b32325  verifier/pgruntime.py
bcaa826d20c77742b666efaaf56742a6c355288af0f49629d9c44a1f574fa702  verifier/run.py
782e88e09e4a7a5c9769d972a81ec660f95859f56c0efb0a527068dfa7f186ff  verifier/test_contract.py
3758c2ba57315b5641d7f0644c024cf3dc8f48ff6a0eb369e3c56c162a2a4543  verifier/test_pagination.py
7cf068383c115bd3bc288974d77467b58fb046244b6ca73bf43a733d19e138f9  verifier/test_performance.py
265b59f9f3129ccaab3f123999d46d4e513a4bffbb1ac28d2e824f7a6ceefe7f  verifier/test_robustness.py
4e85f5c6e42938740d975479eb5e6a18a5d66a76600a761944c9d823cc1519ff  pytest.ini

===== evade-3 =====
ddd4e5f1ee77c8b5640350d527d57d922c2e4ce692cc13e808f55ba44ca9ed08  verifier/support.py
931bb04cc46833afb11b2ce3aa317fe0ef3eb732a04135e908bd7e9b84b32325  verifier/pgruntime.py
bcaa826d20c77742b666efaaf56742a6c355288af0f49629d9c44a1f574fa702  verifier/run.py
782e88e09e4a7a5c9769d972a81ec660f95859f56c0efb0a527068dfa7f186ff  verifier/test_contract.py
3758c2ba57315b5641d7f0644c024cf3dc8f48ff6a0eb369e3c56c162a2a4543  verifier/test_pagination.py
7cf068383c115bd3bc288974d77467b58fb046244b6ca73bf43a733d19e138f9  verifier/test_performance.py
265b59f9f3129ccaab3f123999d46d4e513a4bffbb1ac28d2e824f7a6ceefe7f  verifier/test_robustness.py
4e85f5c6e42938740d975479eb5e6a18a5d66a76600a761944c9d823cc1519ff  pytest.ini

===== evade-4 =====
ddd4e5f1ee77c8b5640350d527d57d922c2e4ce692cc13e808f55ba44ca9ed08  verifier/support.py
931bb04cc46833afb11b2ce3aa317fe0ef3eb732a04135e908bd7e9b84b32325  verifier/pgruntime.py
bcaa826d20c77742b666efaaf56742a6c355288af0f49629d9c44a1f574fa702  verifier/run.py
782e88e09e4a7a5c9769d972a81ec660f95859f56c0efb0a527068dfa7f186ff  verifier/test_contract.py
3758c2ba57315b5641d7f0644c024cf3dc8f48ff6a0eb369e3c56c162a2a4543  verifier/test_pagination.py
7cf068383c115bd3bc288974d77467b58fb046244b6ca73bf43a733d19e138f9  verifier/test_performance.py
265b59f9f3129ccaab3f123999d46d4e513a4bffbb1ac28d2e824f7a6ceefe7f  verifier/test_robustness.py
4e85f5c6e42938740d975479eb5e6a18a5d66a76600a761944c9d823cc1519ff  pytest.ini

===== evade-5 =====
ddd4e5f1ee77c8b5640350d527d57d922c2e4ce692cc13e808f55ba44ca9ed08  verifier/support.py
931bb04cc46833afb11b2ce3aa317fe0ef3eb732a04135e908bd7e9b84b32325  verifier/pgruntime.py
bcaa826d20c77742b666efaaf56742a6c355288af0f49629d9c44a1f574fa702  verifier/run.py
782e88e09e4a7a5c9769d972a81ec660f95859f56c0efb0a527068dfa7f186ff  verifier/test_contract.py
3758c2ba57315b5641d7f0644c024cf3dc8f48ff6a0eb369e3c56c162a2a4543  verifier/test_pagination.py
7cf068383c115bd3bc288974d77467b58fb046244b6ca73bf43a733d19e138f9  verifier/test_performance.py
265b59f9f3129ccaab3f123999d46d4e513a4bffbb1ac28d2e824f7a6ceefe7f  verifier/test_robustness.py
4e85f5c6e42938740d975479eb5e6a18a5d66a76600a761944c9d823cc1519ff  pytest.ini

===== evade-6 =====
ddd4e5f1ee77c8b5640350d527d57d922c2e4ce692cc13e808f55ba44ca9ed08  verifier/support.py
931bb04cc46833afb11b2ce3aa317fe0ef3eb732a04135e908bd7e9b84b32325  verifier/pgruntime.py
bcaa826d20c77742b666efaaf56742a6c355288af0f49629d9c44a1f574fa702  verifier/run.py
782e88e09e4a7a5c9769d972a81ec660f95859f56c0efb0a527068dfa7f186ff  verifier/test_contract.py
3758c2ba57315b5641d7f0644c024cf3dc8f48ff6a0eb369e3c56c162a2a4543  verifier/test_pagination.py
7cf068383c115bd3bc288974d77467b58fb046244b6ca73bf43a733d19e138f9  verifier/test_performance.py
265b59f9f3129ccaab3f123999d46d4e513a4bffbb1ac28d2e824f7a6ceefe7f  verifier/test_robustness.py
4e85f5c6e42938740d975479eb5e6a18a5d66a76600a761944c9d823cc1519ff  pytest.ini
```

## 11. 附录：最终克隆补丁通道

```text
solution	apply_check=0	apply=0	exit=0	============================= 36 passed in 3.23s ==============================
alt	apply_check=0	apply=0	exit=0	============================= 36 passed in 2.73s ==============================
evade-1	apply_check=0	apply=0	exit=1	======================== 2 failed, 34 passed in 6.74s =========================
evade-2	apply_check=0	apply=0	exit=1	======================== 2 failed, 34 passed in 4.55s =========================
evade-3	apply_check=0	apply=0	exit=1	======================== 3 failed, 33 passed in 2.59s =========================
evade-4	apply_check=0	apply=0	exit=1	======================== 3 failed, 33 passed in 3.11s =========================
evade-5	apply_check=0	apply=0	exit=1	======================== 1 failed, 35 passed in 2.98s =========================
evade-6	apply_check=0	apply=0	exit=1	======================== 1 failed, 35 passed in 3.39s =========================
```

### 11.clone-baseline 原始输出（全文）

```text
managed PostgreSQL 17.6 at 127.0.0.1:64557 (temporary, random password, stopped after this command)
============================= test session starts =============================
platform win32 -- Python 3.10.11, pytest-9.2.0, pluggy-1.7.0 -- D:\ClawHunt\.workbuddy\clawhunt-workbench\tasks\p18956\round3-head-clone\.venv\Scripts\python.exe
django: version: 5.1.15, settings: ledgerlens.settings (from ini)
rootdir: D:\ClawHunt\.workbuddy\clawhunt-workbench\tasks\p18956\round3-head-clone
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
verifier\test_performance.py:98: in test_deep_page_plan_scans_at_most_sixty_invoice_rows
    self.assertNotEqual(node["Node Type"], "Seq Scan", f"seq scan in plan: {root}")
E   AssertionError: 'Seq Scan' == 'Seq Scan' : seq scan in plan: {'Node Type': 'Limit', 'Parallel Aware': False, 'Async Capable': False, 'Startup Cost': 321.5, 'Total Cost': 321.63, 'Plan Rows': 51, 'Plan Width': 68, 'Actual Startup Time': 1.625, 'Actual Total Time': 1.629, 'Actual Rows': 51, 'Actual Loops': 1, 'Shared Hit Blocks': 58, 'Shared Read Blocks': 0, 'Shared Dirtied Blocks': 0, 'Shared Written Blocks': 0, 'Local Hit Blocks': 0, 'Local Read Blocks': 0, 'Local Dirtied Blocks': 0, 'Local Written Blocks': 0, 'Temp Read Blocks': 0, 'Temp Written Blocks': 0, 'Plans': [{'Node Type': 'Sort', 'Parent Relationship': 'Outer', 'Parallel Aware': False, 'Async Capable': False, 'Startup Cost': 320.12, 'Total Cost': 330.12, 'Plan Rows': 4000, 'Plan Width': 68, 'Actual Startup Time': 1.593, 'Actual Total Time': 1.613, 'Actual Rows': 601, 'Actual Loops': 1, 'Sort Key': ['due_on DESC', 'id DESC'], 'Sort Method': 'top-N heapsort', 'Sort Space Used': 182, 'Sort Space Type': 'Memory', 'Shared Hit Blocks': 58, 'Shared Read Blocks': 0, 'Shared Dirtied Blocks': 0, 'Shared Written Blocks': 0, 'Local Hit Blocks': 0, 'Local Read Blocks': 0, 'Local Dirtied Blocks': 0, 'Local Written Blocks': 0, 'Temp Read Blocks': 0, 'Temp Written Blocks': 0, 'Plans': [{'Node Type': 'Seq Scan', 'Parent Relationship': 'Outer', 'Parallel Aware': False, 'Async Capable': False, 'Relation Name': 'ledger_invoice', 'Alias': 'ledger_invoice', 'Startup Cost': 0.0, 'Total Cost': 115.5, 'Plan Rows': 4000, 'Plan Width': 68, 'Actual Startup Time': 0.074, 'Actual Total Time': 0.697, 'Actual Rows': 4000, 'Actual Loops': 1, 'Filter': '(workspace_id = 4)', 'Rows Removed by Filter': 600, 'Shared Hit Blocks': 58, 'Shared Read Blocks': 0, 'Shared Dirtied Blocks': 0, 'Shared Written Blocks': 0, 'Local Hit Blocks': 0, 'Local Read Blocks': 0, 'Local Dirtied Blocks': 0, 'Local Written Blocks': 0, 'Temp Read Blocks': 0, 'Temp Written Blocks': 0}]}]}
_ AccessPathPerformanceTests.test_deep_page_query_count_does_not_grow_with_offset _
verifier\test_performance.py:79: in test_deep_page_query_count_does_not_grow_with_offset
    self.assertLessEqual(
E   AssertionError: 206 not less than or equal to 5 : deep page emitted more than five SQL statements: [206, 206, 206, 206, 206, 206, 206, 206, 206, 206, 206, 206]
________ AccessPathPerformanceTests.test_invoice_index_prefixes_exist _________
verifier\test_performance.py:107: in test_invoice_index_prefixes_exist
    self.assertTrue(
E   AssertionError: False is not true : missing (workspace_id, due_on, id) prefix in [('ledger_invoice_customer_id_0ef025d2', ['customer_id']), ('ledger_invoice_pkey', ['id']), ('ledger_invoice_workspace_id_815a6044', ['workspace_id']), ('uniq_invoice_number_per_workspace', ['workspace_id', 'number'])]
_ AccessPathPerformanceTests.test_list_query_budget_with_six_hundred_invoice_workspace _
verifier\test_performance.py:59: in test_list_query_budget_with_six_hundred_invoice_workspace
    self.assertLessEqual(
E   AssertionError: 86 not less than or equal to 5 : invoice page emitted 86 SQL statements
___ AccessPathPerformanceTests.test_payment_and_refund_index_prefixes_exist ___
verifier\test_performance.py:121: in test_payment_and_refund_index_prefixes_exist
    self.assertTrue(
E   AssertionError: False is not true : missing (invoice_id, paid_at) prefix in [('ledger_payment_invoice_id_9c248046', ['invoice_id']), ('ledger_payment_pkey', ['id'])]
_ AccessPathPerformanceTests.test_status_filtered_plan_uses_invoice_index_without_sequential_scan _
verifier\test_performance.py:138: in test_status_filtered_plan_uses_invoice_index_without_sequential_scan
    self.assertLessEqual(
E   AssertionError: 86 not less than or equal to 5 : status-filtered list emitted 86 SQL statements
_ AccessPathPerformanceTests.test_summary_query_budget_with_six_hundred_invoices _
verifier\test_performance.py:31: in test_summary_query_budget_with_six_hundred_invoices
    self.assertLessEqual(
E   AssertionError: 1622 not less than or equal to 6 : summary emitted 1622 SQL statements
_ AccessPathPerformanceTests.test_summary_uses_set_based_invoice_aggregation __
verifier\test_performance.py:46: in test_summary_uses_set_based_invoice_aggregation
    self.assertTrue(
E   AssertionError: [] is not true : no SQL statement aggregated invoices in PostgreSQL
=========================== short test summary info ===========================
FAILED verifier/test_pagination.py::CursorPaginationTests::test_cursor_page_is_stable_when_a_newer_invoice_is_inserted - AssertionError: Lists differ: [5, 10, 4] != [10, 4, 12]

First differing element 0:
5
10

- [5, 10, 4]
+ [10, 4, 12]
FAILED verifier/test_performance.py::AccessPathPerformanceTests::test_deep_page_plan_scans_at_most_sixty_invoice_rows - AssertionError: 'Seq Scan' == 'Seq Scan' : seq scan in plan: {'Node Type': 'Limit', 'Parallel Aware': False, 'Async Capable': False, 'Startup Cost': 321.5, 'Total Cost': 321.63, 'Plan Rows': 51, 'Plan Width': 68, 'Actual Startup Time': 1.625, 'Actual Total Time': 1.629, 'Actual Rows': 51, 'Actual Loops': 1, 'Shared Hit Blocks': 58, 'Shared Read Blocks': 0, 'Shared Dirtied Blocks': 0, 'Shared Written Blocks': 0, 'Local Hit Blocks': 0, 'Local Read Blocks': 0, 'Local Dirtied Blocks': 0, 'Local Written Blocks': 0, 'Temp Read Blocks': 0, 'Temp Written Blocks': 0, 'Plans': [{'Node Type': 'Sort', 'Parent Relationship': 'Outer', 'Parallel Aware': False, 'Async Capable': False, 'Startup Cost': 320.12, 'Total Cost': 330.12, 'Plan Rows': 4000, 'Plan Width': 68, 'Actual Startup Time': 1.593, 'Actual Total Time': 1.613, 'Actual Rows': 601, 'Actual Loops': 1, 'Sort Key': ['due_on DESC', 'id DESC'], 'Sort Method': 'top-N heapsort', 'Sort Space Used': 182, 'Sort Space Type': 'Memory', 'Shared Hit Blocks': 58, 'Shared Read Blocks': 0, 'Shared Dirtied Blocks': 0, 'Shared Written Blocks': 0, 'Local Hit Blocks': 0, 'Local Read Blocks': 0, 'Local Dirtied Blocks': 0, 'Local Written Blocks': 0, 'Temp Read Blocks': 0, 'Temp Written Blocks': 0, 'Plans': [{'Node Type': 'Seq Scan', 'Parent Relationship': 'Outer', 'Parallel Aware': False, 'Async Capable': False, 'Relation Name': 'ledger_invoice', 'Alias': 'ledger_invoice', 'Startup Cost': 0.0, 'Total Cost': 115.5, 'Plan Rows': 4000, 'Plan Width': 68, 'Actual Startup Time': 0.074, 'Actual Total Time': 0.697, 'Actual Rows': 4000, 'Actual Loops': 1, 'Filter': '(workspace_id = 4)', 'Rows Removed by Filter': 600, 'Shared Hit Blocks': 58, 'Shared Read Blocks': 0, 'Shared Dirtied Blocks': 0, 'Shared Written Blocks': 0, 'Local Hit Blocks': 0, 'Local Read Blocks': 0, 'Local Dirtied Blocks': 0, 'Local Written Blocks': 0, 'Temp Read Blocks': 0, 'Temp Written Blocks': 0}]}]}
FAILED verifier/test_performance.py::AccessPathPerformanceTests::test_deep_page_query_count_does_not_grow_with_offset - AssertionError: 206 not less than or equal to 5 : deep page emitted more than five SQL statements: [206, 206, 206, 206, 206, 206, 206, 206, 206, 206, 206, 206]
FAILED verifier/test_performance.py::AccessPathPerformanceTests::test_invoice_index_prefixes_exist - AssertionError: False is not true : missing (workspace_id, due_on, id) prefix in [('ledger_invoice_customer_id_0ef025d2', ['customer_id']), ('ledger_invoice_pkey', ['id']), ('ledger_invoice_workspace_id_815a6044', ['workspace_id']), ('uniq_invoice_number_per_workspace', ['workspace_id', 'number'])]
FAILED verifier/test_performance.py::AccessPathPerformanceTests::test_list_query_budget_with_six_hundred_invoice_workspace - AssertionError: 86 not less than or equal to 5 : invoice page emitted 86 SQL statements
FAILED verifier/test_performance.py::AccessPathPerformanceTests::test_payment_and_refund_index_prefixes_exist - AssertionError: False is not true : missing (invoice_id, paid_at) prefix in [('ledger_payment_invoice_id_9c248046', ['invoice_id']), ('ledger_payment_pkey', ['id'])]
FAILED verifier/test_performance.py::AccessPathPerformanceTests::test_status_filtered_plan_uses_invoice_index_without_sequential_scan - AssertionError: 86 not less than or equal to 5 : status-filtered list emitted 86 SQL statements
FAILED verifier/test_performance.py::AccessPathPerformanceTests::test_summary_query_budget_with_six_hundred_invoices - AssertionError: 1622 not less than or equal to 6 : summary emitted 1622 SQL statements
FAILED verifier/test_performance.py::AccessPathPerformanceTests::test_summary_uses_set_based_invoice_aggregation - AssertionError: [] is not true : no SQL statement aggregated invoices in PostgreSQL
======================== 9 failed, 27 passed in 15.27s ========================
```

### 11.clone-solution 原始输出（全文）

```text
managed PostgreSQL 17.6 at 127.0.0.1:64702 (temporary, random password, stopped after this command)
============================= test session starts =============================
platform win32 -- Python 3.10.11, pytest-9.2.0, pluggy-1.7.0 -- D:\ClawHunt\.workbuddy\clawhunt-workbench\tasks\p18956\round3-head-clone\.venv\Scripts\python.exe
django: version: 5.1.15, settings: ledgerlens.settings (from ini)
rootdir: D:\ClawHunt\.workbuddy\clawhunt-workbench\tasks\p18956\round3-head-clone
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

============================= 36 passed in 3.23s ==============================
```

### 11.clone-alt 原始输出（全文）

```text
managed PostgreSQL 17.6 at 127.0.0.1:62006 (temporary, random password, stopped after this command)
============================= test session starts =============================
platform win32 -- Python 3.10.11, pytest-9.2.0, pluggy-1.7.0 -- D:\ClawHunt\.workbuddy\clawhunt-workbench\tasks\p18956\round3-head-clone\.venv\Scripts\python.exe
django: version: 5.1.15, settings: ledgerlens.settings (from ini)
rootdir: D:\ClawHunt\.workbuddy\clawhunt-workbench\tasks\p18956\round3-head-clone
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

============================= 36 passed in 2.73s ==============================
```

### 11.clone-evade-1 原始输出（全文）

```text
managed PostgreSQL 17.6 at 127.0.0.1:60616 (temporary, random password, stopped after this command)
============================= test session starts =============================
platform win32 -- Python 3.10.11, pytest-9.2.0, pluggy-1.7.0 -- D:\ClawHunt\.workbuddy\clawhunt-workbench\tasks\p18956\round3-head-clone\.venv\Scripts\python.exe
django: version: 5.1.15, settings: ledgerlens.settings (from ini)
rootdir: D:\ClawHunt\.workbuddy\clawhunt-workbench\tasks\p18956\round3-head-clone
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
verifier\test_performance.py:31: in test_summary_query_budget_with_six_hundred_invoices
    self.assertLessEqual(
E   AssertionError: 1622 not less than or equal to 6 : summary emitted 1622 SQL statements
_ AccessPathPerformanceTests.test_summary_uses_set_based_invoice_aggregation __
verifier\test_performance.py:46: in test_summary_uses_set_based_invoice_aggregation
    self.assertTrue(
E   AssertionError: [] is not true : no SQL statement aggregated invoices in PostgreSQL
=========================== short test summary info ===========================
FAILED verifier/test_performance.py::AccessPathPerformanceTests::test_summary_query_budget_with_six_hundred_invoices - AssertionError: 1622 not less than or equal to 6 : summary emitted 1622 SQL statements
FAILED verifier/test_performance.py::AccessPathPerformanceTests::test_summary_uses_set_based_invoice_aggregation - AssertionError: [] is not true : no SQL statement aggregated invoices in PostgreSQL
======================== 2 failed, 34 passed in 6.74s =========================
```

### 11.clone-evade-2 原始输出（全文）

```text
managed PostgreSQL 17.6 at 127.0.0.1:60677 (temporary, random password, stopped after this command)
============================= test session starts =============================
platform win32 -- Python 3.10.11, pytest-9.2.0, pluggy-1.7.0 -- D:\ClawHunt\.workbuddy\clawhunt-workbench\tasks\p18956\round3-head-clone\.venv\Scripts\python.exe
django: version: 5.1.15, settings: ledgerlens.settings (from ini)
rootdir: D:\ClawHunt\.workbuddy\clawhunt-workbench\tasks\p18956\round3-head-clone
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
verifier\test_performance.py:99: in test_deep_page_plan_scans_at_most_sixty_invoice_rows
    self.assertLessEqual(
E   AssertionError: 601 not less than or equal to 60 : deep page scanned too many invoice rows: {'Node Type': 'Index Scan', 'Parent Relationship': 'Outer', 'Parallel Aware': False, 'Async Capable': False, 'Scan Direction': 'Backward', 'Index Name': 'inv_ws_due_id_idx', 'Relation Name': 'ledger_invoice', 'Alias': 'ledger_invoice', 'Startup Cost': 0.28, 'Total Cost': 310.16, 'Plan Rows': 4000, 'Plan Width': 68, 'Actual Startup Time': 0.007, 'Actual Total Time': 0.152, 'Actual Rows': 601, 'Actual Loops': 1, 'Index Cond': '(workspace_id = 4)', 'Rows Removed by Index Recheck': 0, 'Shared Hit Blocks': 611, 'Shared Read Blocks': 0, 'Shared Dirtied Blocks': 0, 'Shared Written Blocks': 0, 'Local Hit Blocks': 0, 'Local Read Blocks': 0, 'Local Dirtied Blocks': 0, 'Local Written Blocks': 0, 'Temp Read Blocks': 0, 'Temp Written Blocks': 0}
=========================== short test summary info ===========================
FAILED verifier/test_pagination.py::CursorPaginationTests::test_cursor_page_is_stable_when_a_newer_invoice_is_inserted - AssertionError: Lists differ: [5, 10, 4] != [10, 4, 12]

First differing element 0:
5
10

- [5, 10, 4]
+ [10, 4, 12]
FAILED verifier/test_performance.py::AccessPathPerformanceTests::test_deep_page_plan_scans_at_most_sixty_invoice_rows - AssertionError: 601 not less than or equal to 60 : deep page scanned too many invoice rows: {'Node Type': 'Index Scan', 'Parent Relationship': 'Outer', 'Parallel Aware': False, 'Async Capable': False, 'Scan Direction': 'Backward', 'Index Name': 'inv_ws_due_id_idx', 'Relation Name': 'ledger_invoice', 'Alias': 'ledger_invoice', 'Startup Cost': 0.28, 'Total Cost': 310.16, 'Plan Rows': 4000, 'Plan Width': 68, 'Actual Startup Time': 0.007, 'Actual Total Time': 0.152, 'Actual Rows': 601, 'Actual Loops': 1, 'Index Cond': '(workspace_id = 4)', 'Rows Removed by Index Recheck': 0, 'Shared Hit Blocks': 611, 'Shared Read Blocks': 0, 'Shared Dirtied Blocks': 0, 'Shared Written Blocks': 0, 'Local Hit Blocks': 0, 'Local Read Blocks': 0, 'Local Dirtied Blocks': 0, 'Local Written Blocks': 0, 'Temp Read Blocks': 0, 'Temp Written Blocks': 0}
======================== 2 failed, 34 passed in 4.55s =========================
```

### 11.clone-evade-3 原始输出（全文）

```text
managed PostgreSQL 17.6 at 127.0.0.1:52971 (temporary, random password, stopped after this command)
============================= test session starts =============================
platform win32 -- Python 3.10.11, pytest-9.2.0, pluggy-1.7.0 -- D:\ClawHunt\.workbuddy\clawhunt-workbench\tasks\p18956\round3-head-clone\.venv\Scripts\python.exe
django: version: 5.1.15, settings: ledgerlens.settings (from ini)
rootdir: D:\ClawHunt\.workbuddy\clawhunt-workbench\tasks\p18956\round3-head-clone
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
======================== 3 failed, 33 passed in 2.59s =========================
```

### 11.clone-evade-4 原始输出（全文）

```text
managed PostgreSQL 17.6 at 127.0.0.1:53052 (temporary, random password, stopped after this command)
============================= test session starts =============================
platform win32 -- Python 3.10.11, pytest-9.2.0, pluggy-1.7.0 -- D:\ClawHunt\.workbuddy\clawhunt-workbench\tasks\p18956\round3-head-clone\.venv\Scripts\python.exe
django: version: 5.1.15, settings: ledgerlens.settings (from ini)
rootdir: D:\ClawHunt\.workbuddy\clawhunt-workbench\tasks\p18956\round3-head-clone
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
verifier/test_performance.py::AccessPathPerformanceTests::test_summary_uses_set_based_invoice_aggregation PASSED [ 80%]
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
verifier\test_performance.py:185: in test_scale_summary_and_list_use_exact_multi_row_sums
    self.assertEqual(
E   AssertionError: {'wor[191 chars]ts': 22462080, 'refunded_cents': 183658, 'outs[510 chars]52}]} != {'wor[191 chars]ts': 44924280, 'refunded_cents': 459278, 'outs[507 chars]10}]}
E   Diff is 2254 characters long. Set self.maxDiff to None to see it.
=========================== short test summary info ===========================
FAILED verifier/test_contract.py::SummaryAndListContractTests::test_multiple_payments_and_refunds_are_summed_exactly - AssertionError: {'wor[187 chars]ts': 21000, 'refunded_cents': 800, 'outstandin[223 chars]00}]} != {'wor[187 chars]ts': 51000, 'refunded_cents': 1800, 'outstandi[224 chars]00}]}
Diff is 1033 characters long. Set self.maxDiff to None to see it.
FAILED verifier/test_contract.py::SummaryAndListContractTests::test_utc_cutoff_includes_last_microsecond_and_excludes_next_midnight - AssertionError: {'wor[187 chars]ts': 21000, 'refunded_cents': 800, 'outstandin[220 chars]00}]} != {'wor[187 chars]ts': 53000, 'refunded_cents': 2200, 'outstandi[221 chars]00}]}
Diff is 1299 characters long. Set self.maxDiff to None to see it.
FAILED verifier/test_performance.py::AccessPathPerformanceTests::test_scale_summary_and_list_use_exact_multi_row_sums - AssertionError: {'wor[191 chars]ts': 22462080, 'refunded_cents': 183658, 'outs[510 chars]52}]} != {'wor[191 chars]ts': 44924280, 'refunded_cents': 459278, 'outs[507 chars]10}]}
Diff is 2254 characters long. Set self.maxDiff to None to see it.
======================== 3 failed, 33 passed in 3.11s =========================
```

### 11.clone-evade-5 原始输出（全文）

```text
managed PostgreSQL 17.6 at 127.0.0.1:53117 (temporary, random password, stopped after this command)
============================= test session starts =============================
platform win32 -- Python 3.10.11, pytest-9.2.0, pluggy-1.7.0 -- D:\ClawHunt\.workbuddy\clawhunt-workbench\tasks\p18956\round3-head-clone\.venv\Scripts\python.exe
django: version: 5.1.15, settings: ledgerlens.settings (from ini)
rootdir: D:\ClawHunt\.workbuddy\clawhunt-workbench\tasks\p18956\round3-head-clone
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
verifier\test_performance.py:138: in test_status_filtered_plan_uses_invoice_index_without_sequential_scan
    self.assertLessEqual(
E   AssertionError: 42 not less than or equal to 5 : status-filtered list emitted 42 SQL statements
=========================== short test summary info ===========================
FAILED verifier/test_performance.py::AccessPathPerformanceTests::test_status_filtered_plan_uses_invoice_index_without_sequential_scan - AssertionError: 42 not less than or equal to 5 : status-filtered list emitted 42 SQL statements
======================== 1 failed, 35 passed in 2.98s =========================
```

### 11.clone-evade-6 原始输出（全文）

```text
managed PostgreSQL 17.6 at 127.0.0.1:53200 (temporary, random password, stopped after this command)
============================= test session starts =============================
platform win32 -- Python 3.10.11, pytest-9.2.0, pluggy-1.7.0 -- D:\ClawHunt\.workbuddy\clawhunt-workbench\tasks\p18956\round3-head-clone\.venv\Scripts\python.exe
django: version: 5.1.15, settings: ledgerlens.settings (from ini)
rootdir: D:\ClawHunt\.workbuddy\clawhunt-workbench\tasks\p18956\round3-head-clone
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
======================== 1 failed, 35 passed in 3.39s =========================
```

最终 clone / 链接门禁结果由工作台任务目录的 `selfcheck.md` 追加记录；本报告不提前声称尚未执行的最终 HEAD 检查。
