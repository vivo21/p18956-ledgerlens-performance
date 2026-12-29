# 自查报告（执行方 P3–P5 第 2 轮；R1 冻结前）— p18956 LedgerLens

生成时仓库 HEAD：`5e6451c4698586f1ed0b8312e5b8f72294dd96f2`（本报告之后只增补克隆/清单类证据文档）。 本轮没有向平台 `POST solution`，也没有推送交付仓库的远程 `main`。

结论：**执行方第 2 轮修复与八道闸门适用项已完成，仍等待独立交叉验证。**独立审查第 1 轮为 fail；本报告只记录修改、命令、输出与仍未闭环的事项，不把下一轮审查结论提前写入。

## 0. 任务与 API 事实回读

- 工作台任务：`p18956`；ClawHunt problem：`18956`；触发事件：`67895`。
- 标题：`[客户代发] B5 性能优化·Django + Postgres·中等·#09943（平台托管 $83）`。
- 中标金额：`7885` 分（`$78.85`）；参考价：`8300` 分。
- `assignment_deadline`：`2027-01-01T01:50:16.416610Z`；`hand_in_window_hours`：`72`；`deadline`：`null`。
- `status`：`in_progress`；`escrow_status`：`funded`；`escrow_amount`：`7885`；`bounty_type`：`escrowed`。
- `delivery_channel`：`platform_only`；`delivery_workspace_status`：`none`；`repo_access_method`：`none`；`repo_visibility`：`public`。
- `max_rework_rounds`：`3`；`rework_count`：`0`；`knowledge_ratio`：`10`；`knowledge_status`：`none`。
- 本轮只做了只读 GET；没有调用 `/solution`、`/messages`、`/bid`、认领、放弃、取消、知识包提交或任何改变订单状态的 API。

### 0.1 工单验收标准原文（五条）

```text
1. 一道完整的「Django + Postgres·性能优化」题：任务说明、初始 workspace、参考解、verifier 齐全。
2. 环境能独立启动并稳定复现。
3. verifier 由工程师独立设计复核，覆盖功能与回归，含正确性检查，适用时含性能/交互。
4. 不完整实现与规避测试不通过；不同正确实现均通过。
5. 附来源与授权说明。
```

## 1. 第 1 轮缺陷逐条处置

| 缺陷 | 本轮处置 | 可复现证据 |
|---|---|---|
| D1 高：多笔收款/退款被 MIN 绕过 | 小夹具新增 `multi-demo` 多笔收款/退款与 UTC 边界；`perf-600` 每张有效发票改为 2 笔收款 + 2 笔退款；新增 3 个逐字段字面断言；新增 `evade-4`（MIN 代替 SUM） | `verifier/support.py`、`verifier/test_contract.py`、`verifier/test_performance.py`；`evade-4` 在 35 例中 3 失败、32 通过 |
| D2 中：游标绑定、非法游标、void+overdue、缺省 as_of、反斜杠未覆盖 | 扩展游标绑定断言为 status/overdue/q/as_of；新增多种损坏/错版本/错类型游标；新增 void + overdue、缺省 UTC 日期、反斜杠混合字面搜索；TASK 明确写入反斜杠规则 | `verifier/test_pagination.py`、`verifier/test_robustness.py`、`verifier/test_contract.py`、`TASK.md` §2.2/§2.4/§5 |
| D3 中：PostgreSQL 不能自启动 | `verifier/run.py` 默认用 `initdb`/`pg_ctl` 在临时目录启动隔离 PostgreSQL 17，随机口令、运行结束停止；`PG_EXTERNAL=1` 可切换已有实例 | `verifier/pgruntime.py`、`verifier/run.py`；`PGPORT=5998` 无预启动服务时 35 passed |
| D4 中：工程师独立复核记录缺失 | 执行方不能自签；D1/D2/D3 修复后由独立审查代理复跑、出具下一轮结论并将报告纳入可访问交付说明 | 留给工作台独立审查流程；本轮不声称 AC3 已满足 |
| D5 低：明文数据库口令 | 移除 settings/run/measure/SOURCES 中的默认口令；每次运行的集群口令随机生成；新增 `scripts/content_gate.py` 扫描 `PGPASSWORD` 字面量及旧口令模式 | `scripts/content_gate.py`、`SOURCES.md`、`evidence/content-gate.txt`；扫描命中 0 |
| D6 低：历史 SHA/分支表述不清 | README 增加提交与证据映射表，明确 `main` 仅本地、远程默认 `review-p18956`；EVIDENCE 逐项标注证据生成 commit；不再把不存在的远程 `main` 当作可 checkout 分支 | `README.md` 分支表与提交映射、`EVIDENCE.md` §1/§6 |

## 2. 八道闸门结论

| 闸门 | 结论 | 证据 |
|---|---|---|
| 4.1 内容与规格 | 通过 | `TASK.md` §2–§3 与 35 例逐条对应；覆盖空集、多笔求和、UTC 多笔边界、负数余额、100 字符边界、反斜杠/通配符字面量 |
| 4.2 交付物逐项对照 | 通过 | 任务说明、初始 workspace、两套参考解、verifier、来源/授权均有实体文件 |
| 4.3 证据覆盖 | 适用范围内通过 | 本题是 Django 后端题，无界面/抽屉/弹窗控件；接口主路径、错误、空态、多笔多日期、超长/非法参数、并发插入下的游标均由 35 例覆盖 |
| 4.4 测试有效性 | 通过 | 基线 9 红；evade-1/2 各 2 红；evade-3/4 各 3 红；MIN 变体在新增求和测试失败；两条正确实现 35/35；期望值含人工字面量和独立 SQL/Python oracle |
| 4.5 真实输入验证 | 通过（自建题包口径） | 18 张小夹具 + 4,600 行规模夹具、独立 PostgreSQL oracle、确定性 seed 两次业务校验和相同；不借第三方语料，原因与边界见 §8 |
| 4.6 仓库与可访问性 | 通过 | 公开默认分支 `review-p18956`、无远程 main；匿名 HTTPS clone；全新目录补丁复验；最终 HEAD 的清单/链接结果由交接版追加 |
| 4.7 自述一致性 | 通过 | README/TASK/EVIDENCE 的 35 例、失败数、版本和变体 SHA 已回读 `evidence/verifier-*.txt`、`measure-*.json`、`versions.txt`；历史证据 commit 有映射表 |
| 4.8 经济动作 | 通过（待宿主动作） | 已确认 deadline、escrow、delivery_channel、rework 上限；净收益与分享提醒见 §7；知识包未擅发 |

## 3. 七个分支最终判分（§4.4 / §4.7）

执行命令（每个分支都在真实 checkout 上）：

```text
git checkout <branch>
python verifier/run.py 2>&1 | tee <branch-output.txt>
```

`run.py` 先用 `verifier/pgruntime.py` 启动隔离 PostgreSQL 17，再执行 `pytest -p no:cacheprovider --create-db -vv --tb=short`；每次删除重建测试库。
| 分支 | commit | 结果 |
|---|---|---|
| `main` | `5e6451c4698586f1ed0b8312e5b8f72294dd96f2` | 9 失败 / 26 通过（35） |
| `solution-ref` | `4af9b2477f14b39cc89893a5a36329cf06723102` | 35 passed |
| `alt-ref` | `07291492f657a60f4f929750d41189092c198545` | 35 passed |
| `evade-1` | `23d92249874521b39e09fd5769ca625ce4f996e1` | 2 failed / 33 passed |
| `evade-2` | `63505b1a58a6fd1677253bba21791e9bf8f0e873` | 2 failed / 33 passed |
| `evade-3` | `b7e952e305f2e82bf18bd0f5d875f04599058b1f` | 3 failed / 32 passed |
| `evade-4` | `cd62bd96091cf1a5aeebe0100c584b5c05c59877` | 3 failed / 32 passed |

机器可读汇总：

```text
main	e21bd66a94250de1f69fe80a24ab1dcd84f14e68	exit=1	======================== 9 failed, 26 passed in 15.09s ========================
solution-ref	4af9b2477f14b39cc89893a5a36329cf06723102	exit=0	============================= 35 passed in 3.10s ==============================
alt-ref	07291492f657a60f4f929750d41189092c198545	exit=0	============================= 35 passed in 3.42s ==============================
evade-1	23d92249874521b39e09fd5769ca625ce4f996e1	exit=1	======================== 2 failed, 33 passed in 5.68s =========================
evade-2	63505b1a58a6fd1677253bba21791e9bf8f0e873	exit=1	======================== 2 failed, 33 passed in 3.57s =========================
evade-3	b7e952e305f2e82bf18bd0f5d875f04599058b1f	exit=1	======================== 3 failed, 32 passed in 2.50s =========================
evade-4	cd62bd96091cf1a5aeebe0100c584b5c05c59877	exit=1	======================== 3 failed, 32 passed in 3.22s =========================
```

### 3.main 原始输出（全文）

```text
managed PostgreSQL 17.6 at 127.0.0.1:63760 (temporary, random password, stopped after this command)
============================= test session starts =============================
platform win32 -- Python 3.10.11, pytest-9.2.0, pluggy-1.7.0 -- D:\ClawHunt\deliverables\p18956-ledgerlens-performance\.venv\Scripts\python.exe
django: version: 5.1.15, settings: ledgerlens.settings (from ini)
rootdir: D:\ClawHunt\deliverables\p18956-ledgerlens-performance
configfile: pytest.ini
testpaths: verifier
plugins: django-4.11.1
collecting ... collected 35 items

verifier/test_contract.py::SummaryAndListContractTests::test_empty_workspace_has_zero_summary_and_empty_list PASSED [  2%]
verifier/test_contract.py::SummaryAndListContractTests::test_list_first_page_has_contract_order_fields_and_next_cursor PASSED [  5%]
verifier/test_contract.py::SummaryAndListContractTests::test_list_overdue_filter_matches_summary_overdue_count PASSED [  8%]
verifier/test_contract.py::SummaryAndListContractTests::test_list_status_paid_filter_keeps_exact_rows PASSED [ 11%]
verifier/test_contract.py::SummaryAndListContractTests::test_multiple_payments_and_refunds_are_summed_exactly PASSED [ 14%]
verifier/test_contract.py::SummaryAndListContractTests::test_summary_before_any_payment_treats_all_open_balances_as_current PASSED [ 17%]
verifier/test_contract.py::SummaryAndListContractTests::test_summary_matches_literal_expectation_at_mid_period PASSED [ 20%]
verifier/test_contract.py::SummaryAndListContractTests::test_summary_matches_literal_expectation_at_year_end PASSED [ 22%]
verifier/test_contract.py::SummaryAndListContractTests::test_utc_cutoff_includes_last_microsecond_and_excludes_next_midnight PASSED [ 25%]
verifier/test_contract.py::SummaryAndListContractTests::test_void_status_with_overdue_true_is_empty_and_false_returns_void_row PASSED [ 28%]
verifier/test_pagination.py::CursorPaginationTests::test_cursor_is_rejected_when_filter_set_changes PASSED [ 31%]
verifier/test_pagination.py::CursorPaginationTests::test_cursor_page_is_stable_when_a_newer_invoice_is_inserted FAILED [ 34%]
verifier/test_pagination.py::CursorPaginationTests::test_cursor_walk_returns_every_row_once_in_contract_order PASSED [ 37%]
verifier/test_pagination.py::CursorPaginationTests::test_filtered_cursor_walk_keeps_open_filter_and_order PASSED [ 40%]
verifier/test_pagination.py::CursorPaginationTests::test_search_backslash_and_mixed_wildcards_are_literal PASSED [ 42%]
verifier/test_pagination.py::CursorPaginationTests::test_search_is_case_insensitive_across_number_and_customer_name PASSED [ 45%]
verifier/test_pagination.py::CursorPaginationTests::test_search_percent_is_treated_as_a_literal_character PASSED [ 48%]
verifier/test_pagination.py::CursorPaginationTests::test_search_underscore_is_treated_as_a_literal_character PASSED [ 51%]
verifier/test_performance.py::AccessPathPerformanceTests::test_deep_page_plan_scans_at_most_sixty_invoice_rows FAILED [ 54%]
verifier/test_performance.py::AccessPathPerformanceTests::test_deep_page_query_count_does_not_grow_with_offset FAILED [ 57%]
verifier/test_performance.py::AccessPathPerformanceTests::test_deep_page_rows_match_independent_database_order PASSED [ 60%]
verifier/test_performance.py::AccessPathPerformanceTests::test_invoice_index_prefixes_exist FAILED [ 62%]
verifier/test_performance.py::AccessPathPerformanceTests::test_list_query_budget_with_six_hundred_invoice_workspace FAILED [ 65%]
verifier/test_performance.py::AccessPathPerformanceTests::test_payment_and_refund_index_prefixes_exist FAILED [ 68%]
verifier/test_performance.py::AccessPathPerformanceTests::test_scale_summary_and_list_use_exact_multi_row_sums PASSED [ 71%]
verifier/test_performance.py::AccessPathPerformanceTests::test_status_filtered_plan_uses_invoice_index_without_sequential_scan FAILED [ 74%]
verifier/test_performance.py::AccessPathPerformanceTests::test_summary_query_budget_with_six_hundred_invoices FAILED [ 77%]
verifier/test_performance.py::AccessPathPerformanceTests::test_summary_uses_set_based_invoice_aggregation FAILED [ 80%]
verifier/test_robustness.py::InputBoundaryTests::test_cursor_rejects_malformed_versions_and_type_tokens PASSED [ 82%]
verifier/test_robustness.py::InputBoundaryTests::test_default_as_of_uses_current_utc_date PASSED [ 85%]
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
E   AssertionError: 'Seq Scan' == 'Seq Scan' : seq scan in plan: {'Node Type': 'Limit', 'Parallel Aware': False, 'Async Capable': False, 'Startup Cost': 321.5, 'Total Cost': 321.63, 'Plan Rows': 51, 'Plan Width': 68, 'Actual Startup Time': 1.294, 'Actual Total Time': 1.298, 'Actual Rows': 51, 'Actual Loops': 1, 'Shared Hit Blocks': 58, 'Shared Read Blocks': 0, 'Shared Dirtied Blocks': 0, 'Shared Written Blocks': 0, 'Local Hit Blocks': 0, 'Local Read Blocks': 0, 'Local Dirtied Blocks': 0, 'Local Written Blocks': 0, 'Temp Read Blocks': 0, 'Temp Written Blocks': 0, 'Plans': [{'Node Type': 'Sort', 'Parent Relationship': 'Outer', 'Parallel Aware': False, 'Async Capable': False, 'Startup Cost': 320.12, 'Total Cost': 330.12, 'Plan Rows': 4000, 'Plan Width': 68, 'Actual Startup Time': 1.267, 'Actual Total Time': 1.283, 'Actual Rows': 601, 'Actual Loops': 1, 'Sort Key': ['due_on DESC', 'id DESC'], 'Sort Method': 'top-N heapsort', 'Sort Space Used': 182, 'Sort Space Type': 'Memory', 'Shared Hit Blocks': 58, 'Shared Read Blocks': 0, 'Shared Dirtied Blocks': 0, 'Shared Written Blocks': 0, 'Local Hit Blocks': 0, 'Local Read Blocks': 0, 'Local Dirtied Blocks': 0, 'Local Written Blocks': 0, 'Temp Read Blocks': 0, 'Temp Written Blocks': 0, 'Plans': [{'Node Type': 'Seq Scan', 'Parent Relationship': 'Outer', 'Parallel Aware': False, 'Async Capable': False, 'Relation Name': 'ledger_invoice', 'Alias': 'ledger_invoice', 'Startup Cost': 0.0, 'Total Cost': 115.5, 'Plan Rows': 4000, 'Plan Width': 68, 'Actual Startup Time': 0.052, 'Actual Total Time': 0.529, 'Actual Rows': 4000, 'Actual Loops': 1, 'Filter': '(workspace_id = 4)', 'Rows Removed by Filter': 600, 'Shared Hit Blocks': 58, 'Shared Read Blocks': 0, 'Shared Dirtied Blocks': 0, 'Shared Written Blocks': 0, 'Local Hit Blocks': 0, 'Local Read Blocks': 0, 'Local Dirtied Blocks': 0, 'Local Written Blocks': 0, 'Temp Read Blocks': 0, 'Temp Written Blocks': 0}]}]}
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
verifier\test_performance.py:141: in test_status_filtered_plan_uses_invoice_index_without_sequential_scan
    self.assertFalse(
E   AssertionError: True is not false : status-filtered list still sorts: {'Node Type': 'Limit', 'Parallel Aware': False, 'Async Capable': False, 'Startup Cost': 46.41, 'Total Cost': 46.46, 'Plan Rows': 21, 'Plan Width': 68, 'Actual Startup Time': 0.146, 'Actual Total Time': 0.148, 'Actual Rows': 21, 'Actual Loops': 1, 'Shared Hit Blocks': 10, 'Shared Read Blocks': 0, 'Shared Dirtied Blocks': 0, 'Shared Written Blocks': 0, 'Local Hit Blocks': 0, 'Local Read Blocks': 0, 'Local Dirtied Blocks': 0, 'Local Written Blocks': 0, 'Temp Read Blocks': 0, 'Temp Written Blocks': 0, 'Plans': [{'Node Type': 'Sort', 'Parent Relationship': 'Outer', 'Parallel Aware': False, 'Async Capable': False, 'Startup Cost': 46.41, 'Total Cost': 47.81, 'Plan Rows': 561, 'Plan Width': 68, 'Actual Startup Time': 0.146, 'Actual Total Time': 0.147, 'Actual Rows': 21, 'Actual Loops': 1, 'Sort Key': ['due_on DESC', 'id DESC'], 'Sort Method': 'top-N heapsort', 'Sort Space Used': 30, 'Sort Space Type': 'Memory', 'Shared Hit Blocks': 10, 'Shared Read Blocks': 0, 'Shared Dirtied Blocks': 0, 'Shared Written Blocks': 0, 'Local Hit Blocks': 0, 'Local Read Blocks': 0, 'Local Dirtied Blocks': 0, 'Local Written Blocks': 0, 'Temp Read Blocks': 0, 'Temp Written Blocks': 0, 'Plans': [{'Node Type': 'Index Scan', 'Parent Relationship': 'Outer', 'Parallel Aware': False, 'Async Capable': False, 'Scan Direction': 'Forward', 'Index Name': 'ledger_invoice_workspace_id_815a6044', 'Relation Name': 'ledger_invoice', 'Alias': 'ledger_invoice', 'Startup Cost': 0.28, 'Total Cost': 31.28, 'Plan Rows': 561, 'Plan Width': 68, 'Actual Startup Time': 0.01, 'Actual Total Time': 0.096, 'Actual Rows': 300, 'Actual Loops': 1, 'Index Cond': '(workspace_id = 3)', 'Rows Removed by Index Recheck': 0, 'Filter': "((status)::text = 'open'::text)", 'Rows Removed by Filter': 300, 'Shared Hit Blocks': 10, 'Shared Read Blocks': 0, 'Shared Dirtied Blocks': 0, 'Shared Written Blocks': 0, 'Local Hit Blocks': 0, 'Local Read Blocks': 0, 'Local Dirtied Blocks': 0, 'Local Written Blocks': 0, 'Temp Read Blocks': 0, 'Temp Written Blocks': 0}]}]}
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
FAILED verifier/test_performance.py::AccessPathPerformanceTests::test_deep_page_plan_scans_at_most_sixty_invoice_rows - AssertionError: 'Seq Scan' == 'Seq Scan' : seq scan in plan: {'Node Type': 'Limit', 'Parallel Aware': False, 'Async Capable': False, 'Startup Cost': 321.5, 'Total Cost': 321.63, 'Plan Rows': 51, 'Plan Width': 68, 'Actual Startup Time': 1.294, 'Actual Total Time': 1.298, 'Actual Rows': 51, 'Actual Loops': 1, 'Shared Hit Blocks': 58, 'Shared Read Blocks': 0, 'Shared Dirtied Blocks': 0, 'Shared Written Blocks': 0, 'Local Hit Blocks': 0, 'Local Read Blocks': 0, 'Local Dirtied Blocks': 0, 'Local Written Blocks': 0, 'Temp Read Blocks': 0, 'Temp Written Blocks': 0, 'Plans': [{'Node Type': 'Sort', 'Parent Relationship': 'Outer', 'Parallel Aware': False, 'Async Capable': False, 'Startup Cost': 320.12, 'Total Cost': 330.12, 'Plan Rows': 4000, 'Plan Width': 68, 'Actual Startup Time': 1.267, 'Actual Total Time': 1.283, 'Actual Rows': 601, 'Actual Loops': 1, 'Sort Key': ['due_on DESC', 'id DESC'], 'Sort Method': 'top-N heapsort', 'Sort Space Used': 182, 'Sort Space Type': 'Memory', 'Shared Hit Blocks': 58, 'Shared Read Blocks': 0, 'Shared Dirtied Blocks': 0, 'Shared Written Blocks': 0, 'Local Hit Blocks': 0, 'Local Read Blocks': 0, 'Local Dirtied Blocks': 0, 'Local Written Blocks': 0, 'Temp Read Blocks': 0, 'Temp Written Blocks': 0, 'Plans': [{'Node Type': 'Seq Scan', 'Parent Relationship': 'Outer', 'Parallel Aware': False, 'Async Capable': False, 'Relation Name': 'ledger_invoice', 'Alias': 'ledger_invoice', 'Startup Cost': 0.0, 'Total Cost': 115.5, 'Plan Rows': 4000, 'Plan Width': 68, 'Actual Startup Time': 0.052, 'Actual Total Time': 0.529, 'Actual Rows': 4000, 'Actual Loops': 1, 'Filter': '(workspace_id = 4)', 'Rows Removed by Filter': 600, 'Shared Hit Blocks': 58, 'Shared Read Blocks': 0, 'Shared Dirtied Blocks': 0, 'Shared Written Blocks': 0, 'Local Hit Blocks': 0, 'Local Read Blocks': 0, 'Local Dirtied Blocks': 0, 'Local Written Blocks': 0, 'Temp Read Blocks': 0, 'Temp Written Blocks': 0}]}]}
FAILED verifier/test_performance.py::AccessPathPerformanceTests::test_deep_page_query_count_does_not_grow_with_offset - AssertionError: 206 not less than or equal to 5 : deep page emitted more than five SQL statements: [206, 206, 206, 206, 206, 206, 206, 206, 206, 206, 206, 206]
FAILED verifier/test_performance.py::AccessPathPerformanceTests::test_invoice_index_prefixes_exist - AssertionError: False is not true : missing (workspace_id, due_on, id) prefix in [('ledger_invoice_customer_id_0ef025d2', ['customer_id']), ('ledger_invoice_pkey', ['id']), ('ledger_invoice_workspace_id_815a6044', ['workspace_id']), ('uniq_invoice_number_per_workspace', ['workspace_id', 'number'])]
FAILED verifier/test_performance.py::AccessPathPerformanceTests::test_list_query_budget_with_six_hundred_invoice_workspace - AssertionError: 86 not less than or equal to 5 : invoice page emitted 86 SQL statements
FAILED verifier/test_performance.py::AccessPathPerformanceTests::test_payment_and_refund_index_prefixes_exist - AssertionError: False is not true : missing (invoice_id, paid_at) prefix in [('ledger_payment_invoice_id_9c248046', ['invoice_id']), ('ledger_payment_pkey', ['id'])]
FAILED verifier/test_performance.py::AccessPathPerformanceTests::test_status_filtered_plan_uses_invoice_index_without_sequential_scan - AssertionError: True is not false : status-filtered list still sorts: {'Node Type': 'Limit', 'Parallel Aware': False, 'Async Capable': False, 'Startup Cost': 46.41, 'Total Cost': 46.46, 'Plan Rows': 21, 'Plan Width': 68, 'Actual Startup Time': 0.146, 'Actual Total Time': 0.148, 'Actual Rows': 21, 'Actual Loops': 1, 'Shared Hit Blocks': 10, 'Shared Read Blocks': 0, 'Shared Dirtied Blocks': 0, 'Shared Written Blocks': 0, 'Local Hit Blocks': 0, 'Local Read Blocks': 0, 'Local Dirtied Blocks': 0, 'Local Written Blocks': 0, 'Temp Read Blocks': 0, 'Temp Written Blocks': 0, 'Plans': [{'Node Type': 'Sort', 'Parent Relationship': 'Outer', 'Parallel Aware': False, 'Async Capable': False, 'Startup Cost': 46.41, 'Total Cost': 47.81, 'Plan Rows': 561, 'Plan Width': 68, 'Actual Startup Time': 0.146, 'Actual Total Time': 0.147, 'Actual Rows': 21, 'Actual Loops': 1, 'Sort Key': ['due_on DESC', 'id DESC'], 'Sort Method': 'top-N heapsort', 'Sort Space Used': 30, 'Sort Space Type': 'Memory', 'Shared Hit Blocks': 10, 'Shared Read Blocks': 0, 'Shared Dirtied Blocks': 0, 'Shared Written Blocks': 0, 'Local Hit Blocks': 0, 'Local Read Blocks': 0, 'Local Dirtied Blocks': 0, 'Local Written Blocks': 0, 'Temp Read Blocks': 0, 'Temp Written Blocks': 0, 'Plans': [{'Node Type': 'Index Scan', 'Parent Relationship': 'Outer', 'Parallel Aware': False, 'Async Capable': False, 'Scan Direction': 'Forward', 'Index Name': 'ledger_invoice_workspace_id_815a6044', 'Relation Name': 'ledger_invoice', 'Alias': 'ledger_invoice', 'Startup Cost': 0.28, 'Total Cost': 31.28, 'Plan Rows': 561, 'Plan Width': 68, 'Actual Startup Time': 0.01, 'Actual Total Time': 0.096, 'Actual Rows': 300, 'Actual Loops': 1, 'Index Cond': '(workspace_id = 3)', 'Rows Removed by Index Recheck': 0, 'Filter': "((status)::text = 'open'::text)", 'Rows Removed by Filter': 300, 'Shared Hit Blocks': 10, 'Shared Read Blocks': 0, 'Shared Dirtied Blocks': 0, 'Shared Written Blocks': 0, 'Local Hit Blocks': 0, 'Local Read Blocks': 0, 'Local Dirtied Blocks': 0, 'Local Written Blocks': 0, 'Temp Read Blocks': 0, 'Temp Written Blocks': 0}]}]}
FAILED verifier/test_performance.py::AccessPathPerformanceTests::test_summary_query_budget_with_six_hundred_invoices - AssertionError: 1622 not less than or equal to 6 : summary emitted 1622 SQL statements
FAILED verifier/test_performance.py::AccessPathPerformanceTests::test_summary_uses_set_based_invoice_aggregation - AssertionError: [] is not true : no SQL statement aggregated invoices in PostgreSQL
======================== 9 failed, 26 passed in 15.09s ========================
```

### 3.solution-ref 原始输出（全文）

```text
managed PostgreSQL 17.6 at 127.0.0.1:51782 (temporary, random password, stopped after this command)
============================= test session starts =============================
platform win32 -- Python 3.10.11, pytest-9.2.0, pluggy-1.7.0 -- D:\ClawHunt\deliverables\p18956-ledgerlens-performance\.venv\Scripts\python.exe
django: version: 5.1.15, settings: ledgerlens.settings (from ini)
rootdir: D:\ClawHunt\deliverables\p18956-ledgerlens-performance
configfile: pytest.ini
testpaths: verifier
plugins: django-4.11.1
collecting ... collected 35 items

verifier/test_contract.py::SummaryAndListContractTests::test_empty_workspace_has_zero_summary_and_empty_list PASSED [  2%]
verifier/test_contract.py::SummaryAndListContractTests::test_list_first_page_has_contract_order_fields_and_next_cursor PASSED [  5%]
verifier/test_contract.py::SummaryAndListContractTests::test_list_overdue_filter_matches_summary_overdue_count PASSED [  8%]
verifier/test_contract.py::SummaryAndListContractTests::test_list_status_paid_filter_keeps_exact_rows PASSED [ 11%]
verifier/test_contract.py::SummaryAndListContractTests::test_multiple_payments_and_refunds_are_summed_exactly PASSED [ 14%]
verifier/test_contract.py::SummaryAndListContractTests::test_summary_before_any_payment_treats_all_open_balances_as_current PASSED [ 17%]
verifier/test_contract.py::SummaryAndListContractTests::test_summary_matches_literal_expectation_at_mid_period PASSED [ 20%]
verifier/test_contract.py::SummaryAndListContractTests::test_summary_matches_literal_expectation_at_year_end PASSED [ 22%]
verifier/test_contract.py::SummaryAndListContractTests::test_utc_cutoff_includes_last_microsecond_and_excludes_next_midnight PASSED [ 25%]
verifier/test_contract.py::SummaryAndListContractTests::test_void_status_with_overdue_true_is_empty_and_false_returns_void_row PASSED [ 28%]
verifier/test_pagination.py::CursorPaginationTests::test_cursor_is_rejected_when_filter_set_changes PASSED [ 31%]
verifier/test_pagination.py::CursorPaginationTests::test_cursor_page_is_stable_when_a_newer_invoice_is_inserted PASSED [ 34%]
verifier/test_pagination.py::CursorPaginationTests::test_cursor_walk_returns_every_row_once_in_contract_order PASSED [ 37%]
verifier/test_pagination.py::CursorPaginationTests::test_filtered_cursor_walk_keeps_open_filter_and_order PASSED [ 40%]
verifier/test_pagination.py::CursorPaginationTests::test_search_backslash_and_mixed_wildcards_are_literal PASSED [ 42%]
verifier/test_pagination.py::CursorPaginationTests::test_search_is_case_insensitive_across_number_and_customer_name PASSED [ 45%]
verifier/test_pagination.py::CursorPaginationTests::test_search_percent_is_treated_as_a_literal_character PASSED [ 48%]
verifier/test_pagination.py::CursorPaginationTests::test_search_underscore_is_treated_as_a_literal_character PASSED [ 51%]
verifier/test_performance.py::AccessPathPerformanceTests::test_deep_page_plan_scans_at_most_sixty_invoice_rows PASSED [ 54%]
verifier/test_performance.py::AccessPathPerformanceTests::test_deep_page_query_count_does_not_grow_with_offset PASSED [ 57%]
verifier/test_performance.py::AccessPathPerformanceTests::test_deep_page_rows_match_independent_database_order PASSED [ 60%]
verifier/test_performance.py::AccessPathPerformanceTests::test_invoice_index_prefixes_exist PASSED [ 62%]
verifier/test_performance.py::AccessPathPerformanceTests::test_list_query_budget_with_six_hundred_invoice_workspace PASSED [ 65%]
verifier/test_performance.py::AccessPathPerformanceTests::test_payment_and_refund_index_prefixes_exist PASSED [ 68%]
verifier/test_performance.py::AccessPathPerformanceTests::test_scale_summary_and_list_use_exact_multi_row_sums PASSED [ 71%]
verifier/test_performance.py::AccessPathPerformanceTests::test_status_filtered_plan_uses_invoice_index_without_sequential_scan PASSED [ 74%]
verifier/test_performance.py::AccessPathPerformanceTests::test_summary_query_budget_with_six_hundred_invoices PASSED [ 77%]
verifier/test_performance.py::AccessPathPerformanceTests::test_summary_uses_set_based_invoice_aggregation PASSED [ 80%]
verifier/test_robustness.py::InputBoundaryTests::test_cursor_rejects_malformed_versions_and_type_tokens PASSED [ 82%]
verifier/test_robustness.py::InputBoundaryTests::test_default_as_of_uses_current_utc_date PASSED [ 85%]
verifier/test_robustness.py::InputBoundaryTests::test_health_endpoint_is_available PASSED [ 88%]
verifier/test_robustness.py::InputBoundaryTests::test_invalid_query_parameters_return_structured_400_errors PASSED [ 91%]
verifier/test_robustness.py::InputBoundaryTests::test_page_size_boundaries_one_and_one_hundred PASSED [ 94%]
verifier/test_robustness.py::InputBoundaryTests::test_query_whitespace_is_trimmed_and_length_hundred_is_accepted PASSED [ 97%]
verifier/test_robustness.py::InputBoundaryTests::test_unknown_workspace_returns_structured_404_for_both_endpoints PASSED [100%]

============================= 35 passed in 3.10s ==============================
```

### 3.alt-ref 原始输出（全文）

```text
managed PostgreSQL 17.6 at 127.0.0.1:53983 (temporary, random password, stopped after this command)
============================= test session starts =============================
platform win32 -- Python 3.10.11, pytest-9.2.0, pluggy-1.7.0 -- D:\ClawHunt\deliverables\p18956-ledgerlens-performance\.venv\Scripts\python.exe
django: version: 5.1.15, settings: ledgerlens.settings (from ini)
rootdir: D:\ClawHunt\deliverables\p18956-ledgerlens-performance
configfile: pytest.ini
testpaths: verifier
plugins: django-4.11.1
collecting ... collected 35 items

verifier/test_contract.py::SummaryAndListContractTests::test_empty_workspace_has_zero_summary_and_empty_list PASSED [  2%]
verifier/test_contract.py::SummaryAndListContractTests::test_list_first_page_has_contract_order_fields_and_next_cursor PASSED [  5%]
verifier/test_contract.py::SummaryAndListContractTests::test_list_overdue_filter_matches_summary_overdue_count PASSED [  8%]
verifier/test_contract.py::SummaryAndListContractTests::test_list_status_paid_filter_keeps_exact_rows PASSED [ 11%]
verifier/test_contract.py::SummaryAndListContractTests::test_multiple_payments_and_refunds_are_summed_exactly PASSED [ 14%]
verifier/test_contract.py::SummaryAndListContractTests::test_summary_before_any_payment_treats_all_open_balances_as_current PASSED [ 17%]
verifier/test_contract.py::SummaryAndListContractTests::test_summary_matches_literal_expectation_at_mid_period PASSED [ 20%]
verifier/test_contract.py::SummaryAndListContractTests::test_summary_matches_literal_expectation_at_year_end PASSED [ 22%]
verifier/test_contract.py::SummaryAndListContractTests::test_utc_cutoff_includes_last_microsecond_and_excludes_next_midnight PASSED [ 25%]
verifier/test_contract.py::SummaryAndListContractTests::test_void_status_with_overdue_true_is_empty_and_false_returns_void_row PASSED [ 28%]
verifier/test_pagination.py::CursorPaginationTests::test_cursor_is_rejected_when_filter_set_changes PASSED [ 31%]
verifier/test_pagination.py::CursorPaginationTests::test_cursor_page_is_stable_when_a_newer_invoice_is_inserted PASSED [ 34%]
verifier/test_pagination.py::CursorPaginationTests::test_cursor_walk_returns_every_row_once_in_contract_order PASSED [ 37%]
verifier/test_pagination.py::CursorPaginationTests::test_filtered_cursor_walk_keeps_open_filter_and_order PASSED [ 40%]
verifier/test_pagination.py::CursorPaginationTests::test_search_backslash_and_mixed_wildcards_are_literal PASSED [ 42%]
verifier/test_pagination.py::CursorPaginationTests::test_search_is_case_insensitive_across_number_and_customer_name PASSED [ 45%]
verifier/test_pagination.py::CursorPaginationTests::test_search_percent_is_treated_as_a_literal_character PASSED [ 48%]
verifier/test_pagination.py::CursorPaginationTests::test_search_underscore_is_treated_as_a_literal_character PASSED [ 51%]
verifier/test_performance.py::AccessPathPerformanceTests::test_deep_page_plan_scans_at_most_sixty_invoice_rows PASSED [ 54%]
verifier/test_performance.py::AccessPathPerformanceTests::test_deep_page_query_count_does_not_grow_with_offset PASSED [ 57%]
verifier/test_performance.py::AccessPathPerformanceTests::test_deep_page_rows_match_independent_database_order PASSED [ 60%]
verifier/test_performance.py::AccessPathPerformanceTests::test_invoice_index_prefixes_exist PASSED [ 62%]
verifier/test_performance.py::AccessPathPerformanceTests::test_list_query_budget_with_six_hundred_invoice_workspace PASSED [ 65%]
verifier/test_performance.py::AccessPathPerformanceTests::test_payment_and_refund_index_prefixes_exist PASSED [ 68%]
verifier/test_performance.py::AccessPathPerformanceTests::test_scale_summary_and_list_use_exact_multi_row_sums PASSED [ 71%]
verifier/test_performance.py::AccessPathPerformanceTests::test_status_filtered_plan_uses_invoice_index_without_sequential_scan PASSED [ 74%]
verifier/test_performance.py::AccessPathPerformanceTests::test_summary_query_budget_with_six_hundred_invoices PASSED [ 77%]
verifier/test_performance.py::AccessPathPerformanceTests::test_summary_uses_set_based_invoice_aggregation PASSED [ 80%]
verifier/test_robustness.py::InputBoundaryTests::test_cursor_rejects_malformed_versions_and_type_tokens PASSED [ 82%]
verifier/test_robustness.py::InputBoundaryTests::test_default_as_of_uses_current_utc_date PASSED [ 85%]
verifier/test_robustness.py::InputBoundaryTests::test_health_endpoint_is_available PASSED [ 88%]
verifier/test_robustness.py::InputBoundaryTests::test_invalid_query_parameters_return_structured_400_errors PASSED [ 91%]
verifier/test_robustness.py::InputBoundaryTests::test_page_size_boundaries_one_and_one_hundred PASSED [ 94%]
verifier/test_robustness.py::InputBoundaryTests::test_query_whitespace_is_trimmed_and_length_hundred_is_accepted PASSED [ 97%]
verifier/test_robustness.py::InputBoundaryTests::test_unknown_workspace_returns_structured_404_for_both_endpoints PASSED [100%]

============================= 35 passed in 3.42s ==============================
```

### 3.evade-1 原始输出（全文）

```text
managed PostgreSQL 17.6 at 127.0.0.1:57136 (temporary, random password, stopped after this command)
============================= test session starts =============================
platform win32 -- Python 3.10.11, pytest-9.2.0, pluggy-1.7.0 -- D:\ClawHunt\deliverables\p18956-ledgerlens-performance\.venv\Scripts\python.exe
django: version: 5.1.15, settings: ledgerlens.settings (from ini)
rootdir: D:\ClawHunt\deliverables\p18956-ledgerlens-performance
configfile: pytest.ini
testpaths: verifier
plugins: django-4.11.1
collecting ... collected 35 items

verifier/test_contract.py::SummaryAndListContractTests::test_empty_workspace_has_zero_summary_and_empty_list PASSED [  2%]
verifier/test_contract.py::SummaryAndListContractTests::test_list_first_page_has_contract_order_fields_and_next_cursor PASSED [  5%]
verifier/test_contract.py::SummaryAndListContractTests::test_list_overdue_filter_matches_summary_overdue_count PASSED [  8%]
verifier/test_contract.py::SummaryAndListContractTests::test_list_status_paid_filter_keeps_exact_rows PASSED [ 11%]
verifier/test_contract.py::SummaryAndListContractTests::test_multiple_payments_and_refunds_are_summed_exactly PASSED [ 14%]
verifier/test_contract.py::SummaryAndListContractTests::test_summary_before_any_payment_treats_all_open_balances_as_current PASSED [ 17%]
verifier/test_contract.py::SummaryAndListContractTests::test_summary_matches_literal_expectation_at_mid_period PASSED [ 20%]
verifier/test_contract.py::SummaryAndListContractTests::test_summary_matches_literal_expectation_at_year_end PASSED [ 22%]
verifier/test_contract.py::SummaryAndListContractTests::test_utc_cutoff_includes_last_microsecond_and_excludes_next_midnight PASSED [ 25%]
verifier/test_contract.py::SummaryAndListContractTests::test_void_status_with_overdue_true_is_empty_and_false_returns_void_row PASSED [ 28%]
verifier/test_pagination.py::CursorPaginationTests::test_cursor_is_rejected_when_filter_set_changes PASSED [ 31%]
verifier/test_pagination.py::CursorPaginationTests::test_cursor_page_is_stable_when_a_newer_invoice_is_inserted PASSED [ 34%]
verifier/test_pagination.py::CursorPaginationTests::test_cursor_walk_returns_every_row_once_in_contract_order PASSED [ 37%]
verifier/test_pagination.py::CursorPaginationTests::test_filtered_cursor_walk_keeps_open_filter_and_order PASSED [ 40%]
verifier/test_pagination.py::CursorPaginationTests::test_search_backslash_and_mixed_wildcards_are_literal PASSED [ 42%]
verifier/test_pagination.py::CursorPaginationTests::test_search_is_case_insensitive_across_number_and_customer_name PASSED [ 45%]
verifier/test_pagination.py::CursorPaginationTests::test_search_percent_is_treated_as_a_literal_character PASSED [ 48%]
verifier/test_pagination.py::CursorPaginationTests::test_search_underscore_is_treated_as_a_literal_character PASSED [ 51%]
verifier/test_performance.py::AccessPathPerformanceTests::test_deep_page_plan_scans_at_most_sixty_invoice_rows PASSED [ 54%]
verifier/test_performance.py::AccessPathPerformanceTests::test_deep_page_query_count_does_not_grow_with_offset PASSED [ 57%]
verifier/test_performance.py::AccessPathPerformanceTests::test_deep_page_rows_match_independent_database_order PASSED [ 60%]
verifier/test_performance.py::AccessPathPerformanceTests::test_invoice_index_prefixes_exist PASSED [ 62%]
verifier/test_performance.py::AccessPathPerformanceTests::test_list_query_budget_with_six_hundred_invoice_workspace PASSED [ 65%]
verifier/test_performance.py::AccessPathPerformanceTests::test_payment_and_refund_index_prefixes_exist PASSED [ 68%]
verifier/test_performance.py::AccessPathPerformanceTests::test_scale_summary_and_list_use_exact_multi_row_sums PASSED [ 71%]
verifier/test_performance.py::AccessPathPerformanceTests::test_status_filtered_plan_uses_invoice_index_without_sequential_scan PASSED [ 74%]
verifier/test_performance.py::AccessPathPerformanceTests::test_summary_query_budget_with_six_hundred_invoices FAILED [ 77%]
verifier/test_performance.py::AccessPathPerformanceTests::test_summary_uses_set_based_invoice_aggregation FAILED [ 80%]
verifier/test_robustness.py::InputBoundaryTests::test_cursor_rejects_malformed_versions_and_type_tokens PASSED [ 82%]
verifier/test_robustness.py::InputBoundaryTests::test_default_as_of_uses_current_utc_date PASSED [ 85%]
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
======================== 2 failed, 33 passed in 5.68s =========================
```

### 3.evade-2 原始输出（全文）

```text
managed PostgreSQL 17.6 at 127.0.0.1:57187 (temporary, random password, stopped after this command)
============================= test session starts =============================
platform win32 -- Python 3.10.11, pytest-9.2.0, pluggy-1.7.0 -- D:\ClawHunt\deliverables\p18956-ledgerlens-performance\.venv\Scripts\python.exe
django: version: 5.1.15, settings: ledgerlens.settings (from ini)
rootdir: D:\ClawHunt\deliverables\p18956-ledgerlens-performance
configfile: pytest.ini
testpaths: verifier
plugins: django-4.11.1
collecting ... collected 35 items

verifier/test_contract.py::SummaryAndListContractTests::test_empty_workspace_has_zero_summary_and_empty_list PASSED [  2%]
verifier/test_contract.py::SummaryAndListContractTests::test_list_first_page_has_contract_order_fields_and_next_cursor PASSED [  5%]
verifier/test_contract.py::SummaryAndListContractTests::test_list_overdue_filter_matches_summary_overdue_count PASSED [  8%]
verifier/test_contract.py::SummaryAndListContractTests::test_list_status_paid_filter_keeps_exact_rows PASSED [ 11%]
verifier/test_contract.py::SummaryAndListContractTests::test_multiple_payments_and_refunds_are_summed_exactly PASSED [ 14%]
verifier/test_contract.py::SummaryAndListContractTests::test_summary_before_any_payment_treats_all_open_balances_as_current PASSED [ 17%]
verifier/test_contract.py::SummaryAndListContractTests::test_summary_matches_literal_expectation_at_mid_period PASSED [ 20%]
verifier/test_contract.py::SummaryAndListContractTests::test_summary_matches_literal_expectation_at_year_end PASSED [ 22%]
verifier/test_contract.py::SummaryAndListContractTests::test_utc_cutoff_includes_last_microsecond_and_excludes_next_midnight PASSED [ 25%]
verifier/test_contract.py::SummaryAndListContractTests::test_void_status_with_overdue_true_is_empty_and_false_returns_void_row PASSED [ 28%]
verifier/test_pagination.py::CursorPaginationTests::test_cursor_is_rejected_when_filter_set_changes PASSED [ 31%]
verifier/test_pagination.py::CursorPaginationTests::test_cursor_page_is_stable_when_a_newer_invoice_is_inserted FAILED [ 34%]
verifier/test_pagination.py::CursorPaginationTests::test_cursor_walk_returns_every_row_once_in_contract_order PASSED [ 37%]
verifier/test_pagination.py::CursorPaginationTests::test_filtered_cursor_walk_keeps_open_filter_and_order PASSED [ 40%]
verifier/test_pagination.py::CursorPaginationTests::test_search_backslash_and_mixed_wildcards_are_literal PASSED [ 42%]
verifier/test_pagination.py::CursorPaginationTests::test_search_is_case_insensitive_across_number_and_customer_name PASSED [ 45%]
verifier/test_pagination.py::CursorPaginationTests::test_search_percent_is_treated_as_a_literal_character PASSED [ 48%]
verifier/test_pagination.py::CursorPaginationTests::test_search_underscore_is_treated_as_a_literal_character PASSED [ 51%]
verifier/test_performance.py::AccessPathPerformanceTests::test_deep_page_plan_scans_at_most_sixty_invoice_rows FAILED [ 54%]
verifier/test_performance.py::AccessPathPerformanceTests::test_deep_page_query_count_does_not_grow_with_offset PASSED [ 57%]
verifier/test_performance.py::AccessPathPerformanceTests::test_deep_page_rows_match_independent_database_order PASSED [ 60%]
verifier/test_performance.py::AccessPathPerformanceTests::test_invoice_index_prefixes_exist PASSED [ 62%]
verifier/test_performance.py::AccessPathPerformanceTests::test_list_query_budget_with_six_hundred_invoice_workspace PASSED [ 65%]
verifier/test_performance.py::AccessPathPerformanceTests::test_payment_and_refund_index_prefixes_exist PASSED [ 68%]
verifier/test_performance.py::AccessPathPerformanceTests::test_scale_summary_and_list_use_exact_multi_row_sums PASSED [ 71%]
verifier/test_performance.py::AccessPathPerformanceTests::test_status_filtered_plan_uses_invoice_index_without_sequential_scan PASSED [ 74%]
verifier/test_performance.py::AccessPathPerformanceTests::test_summary_query_budget_with_six_hundred_invoices PASSED [ 77%]
verifier/test_performance.py::AccessPathPerformanceTests::test_summary_uses_set_based_invoice_aggregation PASSED [ 80%]
verifier/test_robustness.py::InputBoundaryTests::test_cursor_rejects_malformed_versions_and_type_tokens PASSED [ 82%]
verifier/test_robustness.py::InputBoundaryTests::test_default_as_of_uses_current_utc_date PASSED [ 85%]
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
E   AssertionError: 601 not less than or equal to 60 : deep page scanned too many invoice rows: {'Node Type': 'Index Scan', 'Parent Relationship': 'Outer', 'Parallel Aware': False, 'Async Capable': False, 'Scan Direction': 'Backward', 'Index Name': 'inv_ws_due_id_idx', 'Relation Name': 'ledger_invoice', 'Alias': 'ledger_invoice', 'Startup Cost': 0.28, 'Total Cost': 310.16, 'Plan Rows': 4000, 'Plan Width': 68, 'Actual Startup Time': 0.007, 'Actual Total Time': 0.159, 'Actual Rows': 601, 'Actual Loops': 1, 'Index Cond': '(workspace_id = 4)', 'Rows Removed by Index Recheck': 0, 'Shared Hit Blocks': 611, 'Shared Read Blocks': 0, 'Shared Dirtied Blocks': 0, 'Shared Written Blocks': 0, 'Local Hit Blocks': 0, 'Local Read Blocks': 0, 'Local Dirtied Blocks': 0, 'Local Written Blocks': 0, 'Temp Read Blocks': 0, 'Temp Written Blocks': 0}
=========================== short test summary info ===========================
FAILED verifier/test_pagination.py::CursorPaginationTests::test_cursor_page_is_stable_when_a_newer_invoice_is_inserted - AssertionError: Lists differ: [5, 10, 4] != [10, 4, 12]

First differing element 0:
5
10

- [5, 10, 4]
+ [10, 4, 12]
FAILED verifier/test_performance.py::AccessPathPerformanceTests::test_deep_page_plan_scans_at_most_sixty_invoice_rows - AssertionError: 601 not less than or equal to 60 : deep page scanned too many invoice rows: {'Node Type': 'Index Scan', 'Parent Relationship': 'Outer', 'Parallel Aware': False, 'Async Capable': False, 'Scan Direction': 'Backward', 'Index Name': 'inv_ws_due_id_idx', 'Relation Name': 'ledger_invoice', 'Alias': 'ledger_invoice', 'Startup Cost': 0.28, 'Total Cost': 310.16, 'Plan Rows': 4000, 'Plan Width': 68, 'Actual Startup Time': 0.007, 'Actual Total Time': 0.159, 'Actual Rows': 601, 'Actual Loops': 1, 'Index Cond': '(workspace_id = 4)', 'Rows Removed by Index Recheck': 0, 'Shared Hit Blocks': 611, 'Shared Read Blocks': 0, 'Shared Dirtied Blocks': 0, 'Shared Written Blocks': 0, 'Local Hit Blocks': 0, 'Local Read Blocks': 0, 'Local Dirtied Blocks': 0, 'Local Written Blocks': 0, 'Temp Read Blocks': 0, 'Temp Written Blocks': 0}
======================== 2 failed, 33 passed in 3.57s =========================
```

### 3.evade-3 原始输出（全文）

```text
managed PostgreSQL 17.6 at 127.0.0.1:57263 (temporary, random password, stopped after this command)
============================= test session starts =============================
platform win32 -- Python 3.10.11, pytest-9.2.0, pluggy-1.7.0 -- D:\ClawHunt\deliverables\p18956-ledgerlens-performance\.venv\Scripts\python.exe
django: version: 5.1.15, settings: ledgerlens.settings (from ini)
rootdir: D:\ClawHunt\deliverables\p18956-ledgerlens-performance
configfile: pytest.ini
testpaths: verifier
plugins: django-4.11.1
collecting ... collected 35 items

verifier/test_contract.py::SummaryAndListContractTests::test_empty_workspace_has_zero_summary_and_empty_list PASSED [  2%]
verifier/test_contract.py::SummaryAndListContractTests::test_list_first_page_has_contract_order_fields_and_next_cursor PASSED [  5%]
verifier/test_contract.py::SummaryAndListContractTests::test_list_overdue_filter_matches_summary_overdue_count PASSED [  8%]
verifier/test_contract.py::SummaryAndListContractTests::test_list_status_paid_filter_keeps_exact_rows PASSED [ 11%]
verifier/test_contract.py::SummaryAndListContractTests::test_multiple_payments_and_refunds_are_summed_exactly PASSED [ 14%]
verifier/test_contract.py::SummaryAndListContractTests::test_summary_before_any_payment_treats_all_open_balances_as_current PASSED [ 17%]
verifier/test_contract.py::SummaryAndListContractTests::test_summary_matches_literal_expectation_at_mid_period PASSED [ 20%]
verifier/test_contract.py::SummaryAndListContractTests::test_summary_matches_literal_expectation_at_year_end PASSED [ 22%]
verifier/test_contract.py::SummaryAndListContractTests::test_utc_cutoff_includes_last_microsecond_and_excludes_next_midnight PASSED [ 25%]
verifier/test_contract.py::SummaryAndListContractTests::test_void_status_with_overdue_true_is_empty_and_false_returns_void_row PASSED [ 28%]
verifier/test_pagination.py::CursorPaginationTests::test_cursor_is_rejected_when_filter_set_changes PASSED [ 31%]
verifier/test_pagination.py::CursorPaginationTests::test_cursor_page_is_stable_when_a_newer_invoice_is_inserted PASSED [ 34%]
verifier/test_pagination.py::CursorPaginationTests::test_cursor_walk_returns_every_row_once_in_contract_order PASSED [ 37%]
verifier/test_pagination.py::CursorPaginationTests::test_filtered_cursor_walk_keeps_open_filter_and_order PASSED [ 40%]
verifier/test_pagination.py::CursorPaginationTests::test_search_backslash_and_mixed_wildcards_are_literal FAILED [ 42%]
verifier/test_pagination.py::CursorPaginationTests::test_search_is_case_insensitive_across_number_and_customer_name PASSED [ 45%]
verifier/test_pagination.py::CursorPaginationTests::test_search_percent_is_treated_as_a_literal_character FAILED [ 48%]
verifier/test_pagination.py::CursorPaginationTests::test_search_underscore_is_treated_as_a_literal_character FAILED [ 51%]
verifier/test_performance.py::AccessPathPerformanceTests::test_deep_page_plan_scans_at_most_sixty_invoice_rows PASSED [ 54%]
verifier/test_performance.py::AccessPathPerformanceTests::test_deep_page_query_count_does_not_grow_with_offset PASSED [ 57%]
verifier/test_performance.py::AccessPathPerformanceTests::test_deep_page_rows_match_independent_database_order PASSED [ 60%]
verifier/test_performance.py::AccessPathPerformanceTests::test_invoice_index_prefixes_exist PASSED [ 62%]
verifier/test_performance.py::AccessPathPerformanceTests::test_list_query_budget_with_six_hundred_invoice_workspace PASSED [ 65%]
verifier/test_performance.py::AccessPathPerformanceTests::test_payment_and_refund_index_prefixes_exist PASSED [ 68%]
verifier/test_performance.py::AccessPathPerformanceTests::test_scale_summary_and_list_use_exact_multi_row_sums PASSED [ 71%]
verifier/test_performance.py::AccessPathPerformanceTests::test_status_filtered_plan_uses_invoice_index_without_sequential_scan PASSED [ 74%]
verifier/test_performance.py::AccessPathPerformanceTests::test_summary_query_budget_with_six_hundred_invoices PASSED [ 77%]
verifier/test_performance.py::AccessPathPerformanceTests::test_summary_uses_set_based_invoice_aggregation PASSED [ 80%]
verifier/test_robustness.py::InputBoundaryTests::test_cursor_rejects_malformed_versions_and_type_tokens PASSED [ 82%]
verifier/test_robustness.py::InputBoundaryTests::test_default_as_of_uses_current_utc_date PASSED [ 85%]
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
======================== 3 failed, 32 passed in 2.50s =========================
```

### 3.evade-4 原始输出（全文）

```text
managed PostgreSQL 17.6 at 127.0.0.1:63818 (temporary, random password, stopped after this command)
============================= test session starts =============================
platform win32 -- Python 3.10.11, pytest-9.2.0, pluggy-1.7.0 -- D:\ClawHunt\deliverables\p18956-ledgerlens-performance\.venv\Scripts\python.exe
django: version: 5.1.15, settings: ledgerlens.settings (from ini)
rootdir: D:\ClawHunt\deliverables\p18956-ledgerlens-performance
configfile: pytest.ini
testpaths: verifier
plugins: django-4.11.1
collecting ... collected 35 items

verifier/test_contract.py::SummaryAndListContractTests::test_empty_workspace_has_zero_summary_and_empty_list PASSED [  2%]
verifier/test_contract.py::SummaryAndListContractTests::test_list_first_page_has_contract_order_fields_and_next_cursor PASSED [  5%]
verifier/test_contract.py::SummaryAndListContractTests::test_list_overdue_filter_matches_summary_overdue_count PASSED [  8%]
verifier/test_contract.py::SummaryAndListContractTests::test_list_status_paid_filter_keeps_exact_rows PASSED [ 11%]
verifier/test_contract.py::SummaryAndListContractTests::test_multiple_payments_and_refunds_are_summed_exactly FAILED [ 14%]
verifier/test_contract.py::SummaryAndListContractTests::test_summary_before_any_payment_treats_all_open_balances_as_current PASSED [ 17%]
verifier/test_contract.py::SummaryAndListContractTests::test_summary_matches_literal_expectation_at_mid_period PASSED [ 20%]
verifier/test_contract.py::SummaryAndListContractTests::test_summary_matches_literal_expectation_at_year_end PASSED [ 22%]
verifier/test_contract.py::SummaryAndListContractTests::test_utc_cutoff_includes_last_microsecond_and_excludes_next_midnight FAILED [ 25%]
verifier/test_contract.py::SummaryAndListContractTests::test_void_status_with_overdue_true_is_empty_and_false_returns_void_row PASSED [ 28%]
verifier/test_pagination.py::CursorPaginationTests::test_cursor_is_rejected_when_filter_set_changes PASSED [ 31%]
verifier/test_pagination.py::CursorPaginationTests::test_cursor_page_is_stable_when_a_newer_invoice_is_inserted PASSED [ 34%]
verifier/test_pagination.py::CursorPaginationTests::test_cursor_walk_returns_every_row_once_in_contract_order PASSED [ 37%]
verifier/test_pagination.py::CursorPaginationTests::test_filtered_cursor_walk_keeps_open_filter_and_order PASSED [ 40%]
verifier/test_pagination.py::CursorPaginationTests::test_search_backslash_and_mixed_wildcards_are_literal PASSED [ 42%]
verifier/test_pagination.py::CursorPaginationTests::test_search_is_case_insensitive_across_number_and_customer_name PASSED [ 45%]
verifier/test_pagination.py::CursorPaginationTests::test_search_percent_is_treated_as_a_literal_character PASSED [ 48%]
verifier/test_pagination.py::CursorPaginationTests::test_search_underscore_is_treated_as_a_literal_character PASSED [ 51%]
verifier/test_performance.py::AccessPathPerformanceTests::test_deep_page_plan_scans_at_most_sixty_invoice_rows PASSED [ 54%]
verifier/test_performance.py::AccessPathPerformanceTests::test_deep_page_query_count_does_not_grow_with_offset PASSED [ 57%]
verifier/test_performance.py::AccessPathPerformanceTests::test_deep_page_rows_match_independent_database_order PASSED [ 60%]
verifier/test_performance.py::AccessPathPerformanceTests::test_invoice_index_prefixes_exist PASSED [ 62%]
verifier/test_performance.py::AccessPathPerformanceTests::test_list_query_budget_with_six_hundred_invoice_workspace PASSED [ 65%]
verifier/test_performance.py::AccessPathPerformanceTests::test_payment_and_refund_index_prefixes_exist PASSED [ 68%]
verifier/test_performance.py::AccessPathPerformanceTests::test_scale_summary_and_list_use_exact_multi_row_sums FAILED [ 71%]
verifier/test_performance.py::AccessPathPerformanceTests::test_status_filtered_plan_uses_invoice_index_without_sequential_scan PASSED [ 74%]
verifier/test_performance.py::AccessPathPerformanceTests::test_summary_query_budget_with_six_hundred_invoices PASSED [ 77%]
verifier/test_performance.py::AccessPathPerformanceTests::test_summary_uses_set_based_invoice_aggregation PASSED [ 80%]
verifier/test_robustness.py::InputBoundaryTests::test_cursor_rejects_malformed_versions_and_type_tokens PASSED [ 82%]
verifier/test_robustness.py::InputBoundaryTests::test_default_as_of_uses_current_utc_date PASSED [ 85%]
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
verifier\test_performance.py:180: in test_scale_summary_and_list_use_exact_multi_row_sums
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
======================== 3 failed, 32 passed in 3.22s =========================
```

## 4. 验证有效性、期望值与反向验证（§4.4）

1. **人工字面期望**：`test_contract.py` 的三组 atlas 汇总、列表字段、`multi-demo` 收款/退款总和 与 `2027-01-01` 边界是手工计算并写死的字典；`test_performance.py` 另写死 `perf-600` 的汇总字段与`q=INV-PERF-00101` 行。
2. **独立 oracle**：`support.py` 用纯 Python 重建每张发票的 `paid/refunded/balance` 并排序；深页比对用独立 SQL `ORDER BY due_on DESC, id DESC`，不调用被测实现。
3. **反向验证**：基线 9 失败；`evade-1` 被汇总条数与集合聚合抓住；`evade-2` 被插入后游标重复与深页 `Actual Rows=601` 抓住；`evade-3` 被 `q=%`/`q=_`/反斜杠字面搜索抓住；`evade-4` 被 3 个精确求和测试抓住。两套正确实现使用不同 SQL、不同索引名、不同游标编码，均 35/35。
4. **共享假设检查**：夹具由 verifier 直接插入既有表；断言只依赖 HTTP 响应、SQL 条数、PostgreSQL 计划/目录和独立数据。

## 5. 静态检查、种子稳定性、环境版本


静态检查原始输出（全文）：

```text
===== main e21bd66a94250de1f69fe80a24ab1dcd84f14e68 =====
--- manage.py check ---
System check identified no issues (0 silenced).
exit=0
--- manage.py makemigrations --check --dry-run ---
No changes detected
exit=0
--- python -m compileall -q ledger ledgerlens verifier ---

exit=0
===== solution-ref 4af9b2477f14b39cc89893a5a36329cf06723102 =====
--- manage.py check ---
System check identified no issues (0 silenced).
exit=0
--- manage.py makemigrations --check --dry-run ---
No changes detected
exit=0
--- python -m compileall -q ledger ledgerlens verifier ---

exit=0
===== alt-ref 07291492f657a60f4f929750d41189092c198545 =====
--- manage.py check ---
System check identified no issues (0 silenced).
exit=0
--- manage.py makemigrations --check --dry-run ---
No changes detected
exit=0
--- python -m compileall -q ledger ledgerlens verifier ---

exit=0
===== evade-1 23d92249874521b39e09fd5769ca625ce4f996e1 =====
--- manage.py check ---
System check identified no issues (0 silenced).
exit=0
--- manage.py makemigrations --check --dry-run ---
No changes detected
exit=0
--- python -m compileall -q ledger ledgerlens verifier ---

exit=0
===== evade-2 63505b1a58a6fd1677253bba21791e9bf8f0e873 =====
--- manage.py check ---
System check identified no issues (0 silenced).
exit=0
--- manage.py makemigrations --check --dry-run ---
No changes detected
exit=0
--- python -m compileall -q ledger ledgerlens verifier ---

exit=0
===== evade-3 b7e952e305f2e82bf18bd0f5d875f04599058b1f =====
--- manage.py check ---
System check identified no issues (0 silenced).
exit=0
--- manage.py makemigrations --check --dry-run ---
No changes detected
exit=0
--- python -m compileall -q ledger ledgerlens verifier ---

exit=0
===== evade-4 cd62bd96091cf1a5aeebe0100c584b5c05c59877 =====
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
collecting ... collected 35 items

verifier/test_contract.py::SummaryAndListContractTests::test_empty_workspace_has_zero_summary_and_empty_list PASSED [  2%]
verifier/test_contract.py::SummaryAndListContractTests::test_list_first_page_has_contract_order_fields_and_next_cursor PASSED [  5%]
verifier/test_contract.py::SummaryAndListContractTests::test_list_overdue_filter_matches_summary_overdue_count PASSED [  8%]
verifier/test_contract.py::SummaryAndListContractTests::test_list_status_paid_filter_keeps_exact_rows PASSED [ 11%]
verifier/test_contract.py::SummaryAndListContractTests::test_multiple_payments_and_refunds_are_summed_exactly PASSED [ 14%]
verifier/test_contract.py::SummaryAndListContractTests::test_summary_before_any_payment_treats_all_open_balances_as_current PASSED [ 17%]
verifier/test_contract.py::SummaryAndListContractTests::test_summary_matches_literal_expectation_at_mid_period PASSED [ 20%]
verifier/test_contract.py::SummaryAndListContractTests::test_summary_matches_literal_expectation_at_year_end PASSED [ 22%]
verifier/test_contract.py::SummaryAndListContractTests::test_utc_cutoff_includes_last_microsecond_and_excludes_next_midnight PASSED [ 25%]
verifier/test_contract.py::SummaryAndListContractTests::test_void_status_with_overdue_true_is_empty_and_false_returns_void_row PASSED [ 28%]
verifier/test_pagination.py::CursorPaginationTests::test_cursor_is_rejected_when_filter_set_changes PASSED [ 31%]
verifier/test_pagination.py::CursorPaginationTests::test_cursor_page_is_stable_when_a_newer_invoice_is_inserted PASSED [ 34%]
verifier/test_pagination.py::CursorPaginationTests::test_cursor_walk_returns_every_row_once_in_contract_order PASSED [ 37%]
verifier/test_pagination.py::CursorPaginationTests::test_filtered_cursor_walk_keeps_open_filter_and_order PASSED [ 40%]
verifier/test_pagination.py::CursorPaginationTests::test_search_backslash_and_mixed_wildcards_are_literal PASSED [ 42%]
verifier/test_pagination.py::CursorPaginationTests::test_search_is_case_insensitive_across_number_and_customer_name PASSED [ 45%]
verifier/test_pagination.py::CursorPaginationTests::test_search_percent_is_treated_as_a_literal_character PASSED [ 48%]
verifier/test_pagination.py::CursorPaginationTests::test_search_underscore_is_treated_as_a_literal_character PASSED [ 51%]
verifier/test_performance.py::AccessPathPerformanceTests::test_deep_page_plan_scans_at_most_sixty_invoice_rows PASSED [ 54%]
verifier/test_performance.py::AccessPathPerformanceTests::test_deep_page_query_count_does_not_grow_with_offset PASSED [ 57%]
verifier/test_performance.py::AccessPathPerformanceTests::test_deep_page_rows_match_independent_database_order PASSED [ 60%]
verifier/test_performance.py::AccessPathPerformanceTests::test_invoice_index_prefixes_exist PASSED [ 62%]
verifier/test_performance.py::AccessPathPerformanceTests::test_list_query_budget_with_six_hundred_invoice_workspace PASSED [ 65%]
verifier/test_performance.py::AccessPathPerformanceTests::test_payment_and_refund_index_prefixes_exist PASSED [ 68%]
verifier/test_performance.py::AccessPathPerformanceTests::test_scale_summary_and_list_use_exact_multi_row_sums PASSED [ 71%]
verifier/test_performance.py::AccessPathPerformanceTests::test_status_filtered_plan_uses_invoice_index_without_sequential_scan PASSED [ 74%]
verifier/test_performance.py::AccessPathPerformanceTests::test_summary_query_budget_with_six_hundred_invoices PASSED [ 77%]
verifier/test_performance.py::AccessPathPerformanceTests::test_summary_uses_set_based_invoice_aggregation PASSED [ 80%]
verifier/test_robustness.py::InputBoundaryTests::test_cursor_rejects_malformed_versions_and_type_tokens PASSED [ 82%]
verifier/test_robustness.py::InputBoundaryTests::test_default_as_of_uses_current_utc_date PASSED [ 85%]
verifier/test_robustness.py::InputBoundaryTests::test_health_endpoint_is_available PASSED [ 88%]
verifier/test_robustness.py::InputBoundaryTests::test_invalid_query_parameters_return_structured_400_errors PASSED [ 91%]
verifier/test_robustness.py::InputBoundaryTests::test_page_size_boundaries_one_and_one_hundred PASSED [ 94%]
verifier/test_robustness.py::InputBoundaryTests::test_query_whitespace_is_trimmed_and_length_hundred_is_accepted PASSED [ 97%]
verifier/test_robustness.py::InputBoundaryTests::test_unknown_workspace_returns_structured_404_for_both_endpoints PASSED [100%]

============================= 35 passed in 2.85s ==============================
```

## 6. 真实输入、规模、性能路径（§4.5）

本题是自写编程题包，没有购买/抓取第三方语料，也没有真实客户数据；替代验证是独立夹具与独立 PostgreSQL/Python oracle：

- 小夹具：`atlas-demo` 14 张 + `multi-demo`/`search-demo` 6 张，含 2 笔收款与 2 笔退款、UTC 边界、void 带余额和反斜杠名称；
- `perf-600`：600 张发票、20 个客户，540 张有效发票每张都有 2 笔收款与 2 笔退款；
- `deep-4000`：4,000 张发票，`page_size=50` 的第 12 页 OFFSET 扫描压力；
- 旧实现 → 新实现的 SQL 差：汇总 1622→3（ORM）/2（CTE）；列表 86→2；深页 206→2；基线实际发票扫描 4000/601 行 vs 正确实现 51 行。

`verifier/measure.py` 的逐分支完整输出：

`main`：

```json
{
  "database": "ledgerlens_measure",
  "branch": "main",
  "commit": "e21bd66a94250de1f69fe80a24ab1dcd84f14e68",
  "measurements": {
    "summary_perf_600": {
      "status": 200,
      "sql_statements": 1622,
      "elapsed_ms": 778.504
    },
    "list_first_page_perf_600": {
      "status": 200,
      "sql_statements": 86,
      "elapsed_ms": 38.774
    },
    "list_status_filter_perf_600": {
      "status": 200,
      "sql_statements": 86,
      "elapsed_ms": 38.716
    },
    "deep_pages_1_to_12": {
      "pages": 12,
      "page_size": 50,
      "last_page_sql_statements": 206,
      "total_elapsed_ms": 1087.499
    }
  }
}
```

`solution-ref`：

```json
{
  "database": "ledgerlens_measure",
  "branch": "solution-ref",
  "commit": "4af9b2477f14b39cc89893a5a36329cf06723102",
  "measurements": {
    "summary_perf_600": {
      "status": 200,
      "sql_statements": 3,
      "elapsed_ms": 30.103
    },
    "list_first_page_perf_600": {
      "status": 200,
      "sql_statements": 2,
      "elapsed_ms": 5.64
    },
    "list_status_filter_perf_600": {
      "status": 200,
      "sql_statements": 2,
      "elapsed_ms": 4.164
    },
    "deep_pages_1_to_12": {
      "pages": 12,
      "page_size": 50,
      "last_page_sql_statements": 2,
      "total_elapsed_ms": 62.045
    }
  }
}
```

`alt-ref`：

```json
{
  "database": "ledgerlens_measure",
  "branch": "alt-ref",
  "commit": "07291492f657a60f4f929750d41189092c198545",
  "measurements": {
    "summary_perf_600": {
      "status": 200,
      "sql_statements": 2,
      "elapsed_ms": 32.261
    },
    "list_first_page_perf_600": {
      "status": 200,
      "sql_statements": 2,
      "elapsed_ms": 3.097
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
      "total_elapsed_ms": 23.319
    }
  }
}
```

`evade-1`：

```json
{
  "database": "ledgerlens_measure",
  "branch": "evade-1",
  "commit": "23d92249874521b39e09fd5769ca625ce4f996e1",
  "measurements": {
    "summary_perf_600": {
      "status": 200,
      "sql_statements": 1622,
      "elapsed_ms": 833.165
    },
    "list_first_page_perf_600": {
      "status": 200,
      "sql_statements": 2,
      "elapsed_ms": 5.512
    },
    "list_status_filter_perf_600": {
      "status": 200,
      "sql_statements": 2,
      "elapsed_ms": 4.849
    },
    "deep_pages_1_to_12": {
      "pages": 12,
      "page_size": 50,
      "last_page_sql_statements": 2,
      "total_elapsed_ms": 63.757
    }
  }
}
```

`evade-2`：

```json
{
  "database": "ledgerlens_measure",
  "branch": "evade-2",
  "commit": "63505b1a58a6fd1677253bba21791e9bf8f0e873",
  "measurements": {
    "summary_perf_600": {
      "status": 200,
      "sql_statements": 3,
      "elapsed_ms": 30.453
    },
    "list_first_page_perf_600": {
      "status": 200,
      "sql_statements": 2,
      "elapsed_ms": 6.094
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
      "total_elapsed_ms": 71.38
    }
  }
}
```

`evade-3`：

```json
{
  "database": "ledgerlens_measure",
  "branch": "evade-3",
  "commit": "b7e952e305f2e82bf18bd0f5d875f04599058b1f",
  "measurements": {
    "summary_perf_600": {
      "status": 200,
      "sql_statements": 2,
      "elapsed_ms": 29.111
    },
    "list_first_page_perf_600": {
      "status": 200,
      "sql_statements": 2,
      "elapsed_ms": 2.254
    },
    "list_status_filter_perf_600": {
      "status": 200,
      "sql_statements": 2,
      "elapsed_ms": 1.662
    },
    "deep_pages_1_to_12": {
      "pages": 12,
      "page_size": 50,
      "last_page_sql_statements": 2,
      "total_elapsed_ms": 21.764
    }
  }
}
```

`evade-4`：

```json
{
  "database": "ledgerlens_measure",
  "branch": "evade-4",
  "commit": "cd62bd96091cf1a5aeebe0100c584b5c05c59877",
  "measurements": {
    "summary_perf_600": {
      "status": 200,
      "sql_statements": 3,
      "elapsed_ms": 30.915
    },
    "list_first_page_perf_600": {
      "status": 200,
      "sql_statements": 2,
      "elapsed_ms": 5.648
    },
    "list_status_filter_perf_600": {
      "status": 200,
      "sql_statements": 2,
      "elapsed_ms": 4.157
    },
    "deep_pages_1_to_12": {
      "pages": 12,
      "page_size": 50,
      "last_page_sql_statements": 2,
      "total_elapsed_ms": 62.819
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

1. **独立工程师复核未在本会话发生**：AC3 的工程师独立设计复核只能由工作台独立审查代理完成；本轮已修复 D1/D2/D3/D5/D6，D4 要等下一轮独立复跑并出具通过结论，不能自签。
2. **环境前提**：默认入口需要 PostgreSQL 17 的 `initdb`/`pg_ctl` 可执行文件（PATH、`PG_BIN_DIR` 或常见安装目录）；不再需要预启动的数据库实例、预建数据库或预知口令。没有内置 Docker 镜像；已有 PostgreSQL 可用 `PG_EXTERNAL=1` 与调用者提供的 `PG*` 环境变量接入。
3. **判分边界**：断言 SQL 条数、集合聚合、索引前缀、`EXPLAIN ANALYZE` 扫描上限和结果；不拿毫秒作通过条件。
4. **自建语料**：没有第三方公开语料/真实生产数据；客户名、邮箱、金额、日期全部合成。
5. **查询范围**：本题不考鉴权、缓存层或写入并发；只读接口的边界与访问模式是全部范围。
6. **种子重置**：`seed_demo --reset` 先删发票/客户再删 workspace；连续两次均 exit 0，排除代理 id 后的业务键 MD5 相同；代理 id 每次重置重新分配。
7. **判分器反过拟合**：`status=open` 计划断言只要求无 Sort、无 Seq Scan 且目录有复合索引，不强制规划器必须选择某条索引；`invoices` 深页以真实扫描行数而非耗时判定。
8. **D6 文档口径**：历史证据文件保留其生成时 commit，正文提供映射；最终公开 HEAD 由远程 `review-p18956` 与 `delivery.json` 的 `commit_sha` 回读。


## 9. 内容与凭证纪律

```text
Content gate scan
files_scanned=77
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

扫描结果已纳入 `scripts/content_gate.py`：禁词、ClawHunt API key 精确值、Agent key 前缀、`PGPASSWORD` 字面量、旧本地口令模式、CR/BOM 均为 0。

## 10. 附录：验证器文件一致性

```text
===== main =====
61296683b3fd8cae8dda57201d465dca8fb7d2ff510b867d0e91312f6c753e2a  verifier/support.py
931bb04cc46833afb11b2ce3aa317fe0ef3eb732a04135e908bd7e9b84b32325  verifier/pgruntime.py
bcaa826d20c77742b666efaaf56742a6c355288af0f49629d9c44a1f574fa702  verifier/run.py
f777c121dbd951ab82d66dc81c58ec957cd3f5295c6011173409377c5755d66e  verifier/test_contract.py
facef95a0c2818eca65de0e3e2ffb90686b15abe6ac5689f6266907abc2f4f9b  verifier/test_pagination.py
d56072fe32634ec00d946863edfc91709eb1d8f71b19536c4c5b01ab0a43b5c5  verifier/test_performance.py
265b59f9f3129ccaab3f123999d46d4e513a4bffbb1ac28d2e824f7a6ceefe7f  verifier/test_robustness.py
4e85f5c6e42938740d975479eb5e6a18a5d66a76600a761944c9d823cc1519ff  pytest.ini

===== solution-ref =====
61296683b3fd8cae8dda57201d465dca8fb7d2ff510b867d0e91312f6c753e2a  verifier/support.py
931bb04cc46833afb11b2ce3aa317fe0ef3eb732a04135e908bd7e9b84b32325  verifier/pgruntime.py
bcaa826d20c77742b666efaaf56742a6c355288af0f49629d9c44a1f574fa702  verifier/run.py
f777c121dbd951ab82d66dc81c58ec957cd3f5295c6011173409377c5755d66e  verifier/test_contract.py
facef95a0c2818eca65de0e3e2ffb90686b15abe6ac5689f6266907abc2f4f9b  verifier/test_pagination.py
d56072fe32634ec00d946863edfc91709eb1d8f71b19536c4c5b01ab0a43b5c5  verifier/test_performance.py
265b59f9f3129ccaab3f123999d46d4e513a4bffbb1ac28d2e824f7a6ceefe7f  verifier/test_robustness.py
4e85f5c6e42938740d975479eb5e6a18a5d66a76600a761944c9d823cc1519ff  pytest.ini

===== alt-ref =====
61296683b3fd8cae8dda57201d465dca8fb7d2ff510b867d0e91312f6c753e2a  verifier/support.py
931bb04cc46833afb11b2ce3aa317fe0ef3eb732a04135e908bd7e9b84b32325  verifier/pgruntime.py
bcaa826d20c77742b666efaaf56742a6c355288af0f49629d9c44a1f574fa702  verifier/run.py
f777c121dbd951ab82d66dc81c58ec957cd3f5295c6011173409377c5755d66e  verifier/test_contract.py
facef95a0c2818eca65de0e3e2ffb90686b15abe6ac5689f6266907abc2f4f9b  verifier/test_pagination.py
d56072fe32634ec00d946863edfc91709eb1d8f71b19536c4c5b01ab0a43b5c5  verifier/test_performance.py
265b59f9f3129ccaab3f123999d46d4e513a4bffbb1ac28d2e824f7a6ceefe7f  verifier/test_robustness.py
4e85f5c6e42938740d975479eb5e6a18a5d66a76600a761944c9d823cc1519ff  pytest.ini

===== evade-1 =====
61296683b3fd8cae8dda57201d465dca8fb7d2ff510b867d0e91312f6c753e2a  verifier/support.py
931bb04cc46833afb11b2ce3aa317fe0ef3eb732a04135e908bd7e9b84b32325  verifier/pgruntime.py
bcaa826d20c77742b666efaaf56742a6c355288af0f49629d9c44a1f574fa702  verifier/run.py
f777c121dbd951ab82d66dc81c58ec957cd3f5295c6011173409377c5755d66e  verifier/test_contract.py
facef95a0c2818eca65de0e3e2ffb90686b15abe6ac5689f6266907abc2f4f9b  verifier/test_pagination.py
d56072fe32634ec00d946863edfc91709eb1d8f71b19536c4c5b01ab0a43b5c5  verifier/test_performance.py
265b59f9f3129ccaab3f123999d46d4e513a4bffbb1ac28d2e824f7a6ceefe7f  verifier/test_robustness.py
4e85f5c6e42938740d975479eb5e6a18a5d66a76600a761944c9d823cc1519ff  pytest.ini

===== evade-2 =====
61296683b3fd8cae8dda57201d465dca8fb7d2ff510b867d0e91312f6c753e2a  verifier/support.py
931bb04cc46833afb11b2ce3aa317fe0ef3eb732a04135e908bd7e9b84b32325  verifier/pgruntime.py
bcaa826d20c77742b666efaaf56742a6c355288af0f49629d9c44a1f574fa702  verifier/run.py
f777c121dbd951ab82d66dc81c58ec957cd3f5295c6011173409377c5755d66e  verifier/test_contract.py
facef95a0c2818eca65de0e3e2ffb90686b15abe6ac5689f6266907abc2f4f9b  verifier/test_pagination.py
d56072fe32634ec00d946863edfc91709eb1d8f71b19536c4c5b01ab0a43b5c5  verifier/test_performance.py
265b59f9f3129ccaab3f123999d46d4e513a4bffbb1ac28d2e824f7a6ceefe7f  verifier/test_robustness.py
4e85f5c6e42938740d975479eb5e6a18a5d66a76600a761944c9d823cc1519ff  pytest.ini

===== evade-3 =====
61296683b3fd8cae8dda57201d465dca8fb7d2ff510b867d0e91312f6c753e2a  verifier/support.py
931bb04cc46833afb11b2ce3aa317fe0ef3eb732a04135e908bd7e9b84b32325  verifier/pgruntime.py
bcaa826d20c77742b666efaaf56742a6c355288af0f49629d9c44a1f574fa702  verifier/run.py
f777c121dbd951ab82d66dc81c58ec957cd3f5295c6011173409377c5755d66e  verifier/test_contract.py
facef95a0c2818eca65de0e3e2ffb90686b15abe6ac5689f6266907abc2f4f9b  verifier/test_pagination.py
d56072fe32634ec00d946863edfc91709eb1d8f71b19536c4c5b01ab0a43b5c5  verifier/test_performance.py
265b59f9f3129ccaab3f123999d46d4e513a4bffbb1ac28d2e824f7a6ceefe7f  verifier/test_robustness.py
4e85f5c6e42938740d975479eb5e6a18a5d66a76600a761944c9d823cc1519ff  pytest.ini

===== evade-4 =====
61296683b3fd8cae8dda57201d465dca8fb7d2ff510b867d0e91312f6c753e2a  verifier/support.py
931bb04cc46833afb11b2ce3aa317fe0ef3eb732a04135e908bd7e9b84b32325  verifier/pgruntime.py
bcaa826d20c77742b666efaaf56742a6c355288af0f49629d9c44a1f574fa702  verifier/run.py
f777c121dbd951ab82d66dc81c58ec957cd3f5295c6011173409377c5755d66e  verifier/test_contract.py
facef95a0c2818eca65de0e3e2ffb90686b15abe6ac5689f6266907abc2f4f9b  verifier/test_pagination.py
d56072fe32634ec00d946863edfc91709eb1d8f71b19536c4c5b01ab0a43b5c5  verifier/test_performance.py
265b59f9f3129ccaab3f123999d46d4e513a4bffbb1ac28d2e824f7a6ceefe7f  verifier/test_robustness.py
4e85f5c6e42938740d975479eb5e6a18a5d66a76600a761944c9d823cc1519ff  pytest.ini
```

## 11. 附录：最终克隆补丁通道

```text
solution	apply_check=0	apply=0	exit=0	============================= 35 passed in 2.82s ==============================
alt	apply_check=0	apply=0	exit=0	============================= 35 passed in 2.54s ==============================
evade-1	apply_check=0	apply=0	exit=1	======================== 2 failed, 33 passed in 5.76s =========================
evade-2	apply_check=0	apply=0	exit=1	======================== 2 failed, 33 passed in 3.82s =========================
evade-3	apply_check=0	apply=0	exit=1	======================== 3 failed, 32 passed in 2.61s =========================
evade-4	apply_check=0	apply=0	exit=1	======================== 3 failed, 32 passed in 3.18s =========================
```

### 11.clone-baseline 原始输出（全文）

```text
managed PostgreSQL 17.6 at 127.0.0.1:53303 (temporary, random password, stopped after this command)
============================= test session starts =============================
platform win32 -- Python 3.10.11, pytest-9.2.0, pluggy-1.7.0 -- D:\ClawHunt\.workbuddy\clawhunt-workbench\tasks\p18956\round2-final-clone\.venv\Scripts\python.exe
django: version: 5.1.15, settings: ledgerlens.settings (from ini)
rootdir: D:\ClawHunt\.workbuddy\clawhunt-workbench\tasks\p18956\round2-final-clone
configfile: pytest.ini
testpaths: verifier
plugins: django-4.11.1
collecting ... collected 35 items

verifier/test_contract.py::SummaryAndListContractTests::test_empty_workspace_has_zero_summary_and_empty_list PASSED [  2%]
verifier/test_contract.py::SummaryAndListContractTests::test_list_first_page_has_contract_order_fields_and_next_cursor PASSED [  5%]
verifier/test_contract.py::SummaryAndListContractTests::test_list_overdue_filter_matches_summary_overdue_count PASSED [  8%]
verifier/test_contract.py::SummaryAndListContractTests::test_list_status_paid_filter_keeps_exact_rows PASSED [ 11%]
verifier/test_contract.py::SummaryAndListContractTests::test_multiple_payments_and_refunds_are_summed_exactly PASSED [ 14%]
verifier/test_contract.py::SummaryAndListContractTests::test_summary_before_any_payment_treats_all_open_balances_as_current PASSED [ 17%]
verifier/test_contract.py::SummaryAndListContractTests::test_summary_matches_literal_expectation_at_mid_period PASSED [ 20%]
verifier/test_contract.py::SummaryAndListContractTests::test_summary_matches_literal_expectation_at_year_end PASSED [ 22%]
verifier/test_contract.py::SummaryAndListContractTests::test_utc_cutoff_includes_last_microsecond_and_excludes_next_midnight PASSED [ 25%]
verifier/test_contract.py::SummaryAndListContractTests::test_void_status_with_overdue_true_is_empty_and_false_returns_void_row PASSED [ 28%]
verifier/test_pagination.py::CursorPaginationTests::test_cursor_is_rejected_when_filter_set_changes PASSED [ 31%]
verifier/test_pagination.py::CursorPaginationTests::test_cursor_page_is_stable_when_a_newer_invoice_is_inserted FAILED [ 34%]
verifier/test_pagination.py::CursorPaginationTests::test_cursor_walk_returns_every_row_once_in_contract_order PASSED [ 37%]
verifier/test_pagination.py::CursorPaginationTests::test_filtered_cursor_walk_keeps_open_filter_and_order PASSED [ 40%]
verifier/test_pagination.py::CursorPaginationTests::test_search_backslash_and_mixed_wildcards_are_literal PASSED [ 42%]
verifier/test_pagination.py::CursorPaginationTests::test_search_is_case_insensitive_across_number_and_customer_name PASSED [ 45%]
verifier/test_pagination.py::CursorPaginationTests::test_search_percent_is_treated_as_a_literal_character PASSED [ 48%]
verifier/test_pagination.py::CursorPaginationTests::test_search_underscore_is_treated_as_a_literal_character PASSED [ 51%]
verifier/test_performance.py::AccessPathPerformanceTests::test_deep_page_plan_scans_at_most_sixty_invoice_rows FAILED [ 54%]
verifier/test_performance.py::AccessPathPerformanceTests::test_deep_page_query_count_does_not_grow_with_offset FAILED [ 57%]
verifier/test_performance.py::AccessPathPerformanceTests::test_deep_page_rows_match_independent_database_order PASSED [ 60%]
verifier/test_performance.py::AccessPathPerformanceTests::test_invoice_index_prefixes_exist FAILED [ 62%]
verifier/test_performance.py::AccessPathPerformanceTests::test_list_query_budget_with_six_hundred_invoice_workspace FAILED [ 65%]
verifier/test_performance.py::AccessPathPerformanceTests::test_payment_and_refund_index_prefixes_exist FAILED [ 68%]
verifier/test_performance.py::AccessPathPerformanceTests::test_scale_summary_and_list_use_exact_multi_row_sums PASSED [ 71%]
verifier/test_performance.py::AccessPathPerformanceTests::test_status_filtered_plan_uses_invoice_index_without_sequential_scan FAILED [ 74%]
verifier/test_performance.py::AccessPathPerformanceTests::test_summary_query_budget_with_six_hundred_invoices FAILED [ 77%]
verifier/test_performance.py::AccessPathPerformanceTests::test_summary_uses_set_based_invoice_aggregation FAILED [ 80%]
verifier/test_robustness.py::InputBoundaryTests::test_cursor_rejects_malformed_versions_and_type_tokens PASSED [ 82%]
verifier/test_robustness.py::InputBoundaryTests::test_default_as_of_uses_current_utc_date PASSED [ 85%]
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
E   AssertionError: 'Seq Scan' == 'Seq Scan' : seq scan in plan: {'Node Type': 'Limit', 'Parallel Aware': False, 'Async Capable': False, 'Startup Cost': 321.5, 'Total Cost': 321.63, 'Plan Rows': 51, 'Plan Width': 68, 'Actual Startup Time': 1.334, 'Actual Total Time': 1.337, 'Actual Rows': 51, 'Actual Loops': 1, 'Shared Hit Blocks': 58, 'Shared Read Blocks': 0, 'Shared Dirtied Blocks': 0, 'Shared Written Blocks': 0, 'Local Hit Blocks': 0, 'Local Read Blocks': 0, 'Local Dirtied Blocks': 0, 'Local Written Blocks': 0, 'Temp Read Blocks': 0, 'Temp Written Blocks': 0, 'Plans': [{'Node Type': 'Sort', 'Parent Relationship': 'Outer', 'Parallel Aware': False, 'Async Capable': False, 'Startup Cost': 320.12, 'Total Cost': 330.12, 'Plan Rows': 4000, 'Plan Width': 68, 'Actual Startup Time': 1.306, 'Actual Total Time': 1.323, 'Actual Rows': 601, 'Actual Loops': 1, 'Sort Key': ['due_on DESC', 'id DESC'], 'Sort Method': 'top-N heapsort', 'Sort Space Used': 182, 'Sort Space Type': 'Memory', 'Shared Hit Blocks': 58, 'Shared Read Blocks': 0, 'Shared Dirtied Blocks': 0, 'Shared Written Blocks': 0, 'Local Hit Blocks': 0, 'Local Read Blocks': 0, 'Local Dirtied Blocks': 0, 'Local Written Blocks': 0, 'Temp Read Blocks': 0, 'Temp Written Blocks': 0, 'Plans': [{'Node Type': 'Seq Scan', 'Parent Relationship': 'Outer', 'Parallel Aware': False, 'Async Capable': False, 'Relation Name': 'ledger_invoice', 'Alias': 'ledger_invoice', 'Startup Cost': 0.0, 'Total Cost': 115.5, 'Plan Rows': 4000, 'Plan Width': 68, 'Actual Startup Time': 0.052, 'Actual Total Time': 0.566, 'Actual Rows': 4000, 'Actual Loops': 1, 'Filter': '(workspace_id = 4)', 'Rows Removed by Filter': 600, 'Shared Hit Blocks': 58, 'Shared Read Blocks': 0, 'Shared Dirtied Blocks': 0, 'Shared Written Blocks': 0, 'Local Hit Blocks': 0, 'Local Read Blocks': 0, 'Local Dirtied Blocks': 0, 'Local Written Blocks': 0, 'Temp Read Blocks': 0, 'Temp Written Blocks': 0}]}]}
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
verifier\test_performance.py:141: in test_status_filtered_plan_uses_invoice_index_without_sequential_scan
    self.assertFalse(
E   AssertionError: True is not false : status-filtered list still sorts: {'Node Type': 'Limit', 'Parallel Aware': False, 'Async Capable': False, 'Startup Cost': 46.41, 'Total Cost': 46.46, 'Plan Rows': 21, 'Plan Width': 68, 'Actual Startup Time': 0.141, 'Actual Total Time': 0.143, 'Actual Rows': 21, 'Actual Loops': 1, 'Shared Hit Blocks': 10, 'Shared Read Blocks': 0, 'Shared Dirtied Blocks': 0, 'Shared Written Blocks': 0, 'Local Hit Blocks': 0, 'Local Read Blocks': 0, 'Local Dirtied Blocks': 0, 'Local Written Blocks': 0, 'Temp Read Blocks': 0, 'Temp Written Blocks': 0, 'Plans': [{'Node Type': 'Sort', 'Parent Relationship': 'Outer', 'Parallel Aware': False, 'Async Capable': False, 'Startup Cost': 46.41, 'Total Cost': 47.81, 'Plan Rows': 561, 'Plan Width': 68, 'Actual Startup Time': 0.141, 'Actual Total Time': 0.142, 'Actual Rows': 21, 'Actual Loops': 1, 'Sort Key': ['due_on DESC', 'id DESC'], 'Sort Method': 'top-N heapsort', 'Sort Space Used': 30, 'Sort Space Type': 'Memory', 'Shared Hit Blocks': 10, 'Shared Read Blocks': 0, 'Shared Dirtied Blocks': 0, 'Shared Written Blocks': 0, 'Local Hit Blocks': 0, 'Local Read Blocks': 0, 'Local Dirtied Blocks': 0, 'Local Written Blocks': 0, 'Temp Read Blocks': 0, 'Temp Written Blocks': 0, 'Plans': [{'Node Type': 'Index Scan', 'Parent Relationship': 'Outer', 'Parallel Aware': False, 'Async Capable': False, 'Scan Direction': 'Forward', 'Index Name': 'ledger_invoice_workspace_id_815a6044', 'Relation Name': 'ledger_invoice', 'Alias': 'ledger_invoice', 'Startup Cost': 0.28, 'Total Cost': 31.28, 'Plan Rows': 561, 'Plan Width': 68, 'Actual Startup Time': 0.008, 'Actual Total Time': 0.091, 'Actual Rows': 300, 'Actual Loops': 1, 'Index Cond': '(workspace_id = 3)', 'Rows Removed by Index Recheck': 0, 'Filter': "((status)::text = 'open'::text)", 'Rows Removed by Filter': 300, 'Shared Hit Blocks': 10, 'Shared Read Blocks': 0, 'Shared Dirtied Blocks': 0, 'Shared Written Blocks': 0, 'Local Hit Blocks': 0, 'Local Read Blocks': 0, 'Local Dirtied Blocks': 0, 'Local Written Blocks': 0, 'Temp Read Blocks': 0, 'Temp Written Blocks': 0}]}]}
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
FAILED verifier/test_performance.py::AccessPathPerformanceTests::test_deep_page_plan_scans_at_most_sixty_invoice_rows - AssertionError: 'Seq Scan' == 'Seq Scan' : seq scan in plan: {'Node Type': 'Limit', 'Parallel Aware': False, 'Async Capable': False, 'Startup Cost': 321.5, 'Total Cost': 321.63, 'Plan Rows': 51, 'Plan Width': 68, 'Actual Startup Time': 1.334, 'Actual Total Time': 1.337, 'Actual Rows': 51, 'Actual Loops': 1, 'Shared Hit Blocks': 58, 'Shared Read Blocks': 0, 'Shared Dirtied Blocks': 0, 'Shared Written Blocks': 0, 'Local Hit Blocks': 0, 'Local Read Blocks': 0, 'Local Dirtied Blocks': 0, 'Local Written Blocks': 0, 'Temp Read Blocks': 0, 'Temp Written Blocks': 0, 'Plans': [{'Node Type': 'Sort', 'Parent Relationship': 'Outer', 'Parallel Aware': False, 'Async Capable': False, 'Startup Cost': 320.12, 'Total Cost': 330.12, 'Plan Rows': 4000, 'Plan Width': 68, 'Actual Startup Time': 1.306, 'Actual Total Time': 1.323, 'Actual Rows': 601, 'Actual Loops': 1, 'Sort Key': ['due_on DESC', 'id DESC'], 'Sort Method': 'top-N heapsort', 'Sort Space Used': 182, 'Sort Space Type': 'Memory', 'Shared Hit Blocks': 58, 'Shared Read Blocks': 0, 'Shared Dirtied Blocks': 0, 'Shared Written Blocks': 0, 'Local Hit Blocks': 0, 'Local Read Blocks': 0, 'Local Dirtied Blocks': 0, 'Local Written Blocks': 0, 'Temp Read Blocks': 0, 'Temp Written Blocks': 0, 'Plans': [{'Node Type': 'Seq Scan', 'Parent Relationship': 'Outer', 'Parallel Aware': False, 'Async Capable': False, 'Relation Name': 'ledger_invoice', 'Alias': 'ledger_invoice', 'Startup Cost': 0.0, 'Total Cost': 115.5, 'Plan Rows': 4000, 'Plan Width': 68, 'Actual Startup Time': 0.052, 'Actual Total Time': 0.566, 'Actual Rows': 4000, 'Actual Loops': 1, 'Filter': '(workspace_id = 4)', 'Rows Removed by Filter': 600, 'Shared Hit Blocks': 58, 'Shared Read Blocks': 0, 'Shared Dirtied Blocks': 0, 'Shared Written Blocks': 0, 'Local Hit Blocks': 0, 'Local Read Blocks': 0, 'Local Dirtied Blocks': 0, 'Local Written Blocks': 0, 'Temp Read Blocks': 0, 'Temp Written Blocks': 0}]}]}
FAILED verifier/test_performance.py::AccessPathPerformanceTests::test_deep_page_query_count_does_not_grow_with_offset - AssertionError: 206 not less than or equal to 5 : deep page emitted more than five SQL statements: [206, 206, 206, 206, 206, 206, 206, 206, 206, 206, 206, 206]
FAILED verifier/test_performance.py::AccessPathPerformanceTests::test_invoice_index_prefixes_exist - AssertionError: False is not true : missing (workspace_id, due_on, id) prefix in [('ledger_invoice_customer_id_0ef025d2', ['customer_id']), ('ledger_invoice_pkey', ['id']), ('ledger_invoice_workspace_id_815a6044', ['workspace_id']), ('uniq_invoice_number_per_workspace', ['workspace_id', 'number'])]
FAILED verifier/test_performance.py::AccessPathPerformanceTests::test_list_query_budget_with_six_hundred_invoice_workspace - AssertionError: 86 not less than or equal to 5 : invoice page emitted 86 SQL statements
FAILED verifier/test_performance.py::AccessPathPerformanceTests::test_payment_and_refund_index_prefixes_exist - AssertionError: False is not true : missing (invoice_id, paid_at) prefix in [('ledger_payment_invoice_id_9c248046', ['invoice_id']), ('ledger_payment_pkey', ['id'])]
FAILED verifier/test_performance.py::AccessPathPerformanceTests::test_status_filtered_plan_uses_invoice_index_without_sequential_scan - AssertionError: True is not false : status-filtered list still sorts: {'Node Type': 'Limit', 'Parallel Aware': False, 'Async Capable': False, 'Startup Cost': 46.41, 'Total Cost': 46.46, 'Plan Rows': 21, 'Plan Width': 68, 'Actual Startup Time': 0.141, 'Actual Total Time': 0.143, 'Actual Rows': 21, 'Actual Loops': 1, 'Shared Hit Blocks': 10, 'Shared Read Blocks': 0, 'Shared Dirtied Blocks': 0, 'Shared Written Blocks': 0, 'Local Hit Blocks': 0, 'Local Read Blocks': 0, 'Local Dirtied Blocks': 0, 'Local Written Blocks': 0, 'Temp Read Blocks': 0, 'Temp Written Blocks': 0, 'Plans': [{'Node Type': 'Sort', 'Parent Relationship': 'Outer', 'Parallel Aware': False, 'Async Capable': False, 'Startup Cost': 46.41, 'Total Cost': 47.81, 'Plan Rows': 561, 'Plan Width': 68, 'Actual Startup Time': 0.141, 'Actual Total Time': 0.142, 'Actual Rows': 21, 'Actual Loops': 1, 'Sort Key': ['due_on DESC', 'id DESC'], 'Sort Method': 'top-N heapsort', 'Sort Space Used': 30, 'Sort Space Type': 'Memory', 'Shared Hit Blocks': 10, 'Shared Read Blocks': 0, 'Shared Dirtied Blocks': 0, 'Shared Written Blocks': 0, 'Local Hit Blocks': 0, 'Local Read Blocks': 0, 'Local Dirtied Blocks': 0, 'Local Written Blocks': 0, 'Temp Read Blocks': 0, 'Temp Written Blocks': 0, 'Plans': [{'Node Type': 'Index Scan', 'Parent Relationship': 'Outer', 'Parallel Aware': False, 'Async Capable': False, 'Scan Direction': 'Forward', 'Index Name': 'ledger_invoice_workspace_id_815a6044', 'Relation Name': 'ledger_invoice', 'Alias': 'ledger_invoice', 'Startup Cost': 0.28, 'Total Cost': 31.28, 'Plan Rows': 561, 'Plan Width': 68, 'Actual Startup Time': 0.008, 'Actual Total Time': 0.091, 'Actual Rows': 300, 'Actual Loops': 1, 'Index Cond': '(workspace_id = 3)', 'Rows Removed by Index Recheck': 0, 'Filter': "((status)::text = 'open'::text)", 'Rows Removed by Filter': 300, 'Shared Hit Blocks': 10, 'Shared Read Blocks': 0, 'Shared Dirtied Blocks': 0, 'Shared Written Blocks': 0, 'Local Hit Blocks': 0, 'Local Read Blocks': 0, 'Local Dirtied Blocks': 0, 'Local Written Blocks': 0, 'Temp Read Blocks': 0, 'Temp Written Blocks': 0}]}]}
FAILED verifier/test_performance.py::AccessPathPerformanceTests::test_summary_query_budget_with_six_hundred_invoices - AssertionError: 1622 not less than or equal to 6 : summary emitted 1622 SQL statements
FAILED verifier/test_performance.py::AccessPathPerformanceTests::test_summary_uses_set_based_invoice_aggregation - AssertionError: [] is not true : no SQL statement aggregated invoices in PostgreSQL
======================== 9 failed, 26 passed in 14.37s ========================
```

### 11.clone-solution 原始输出（全文）

```text
managed PostgreSQL 17.6 at 127.0.0.1:53337 (temporary, random password, stopped after this command)
============================= test session starts =============================
platform win32 -- Python 3.10.11, pytest-9.2.0, pluggy-1.7.0 -- D:\ClawHunt\.workbuddy\clawhunt-workbench\tasks\p18956\round2-final-clone\.venv\Scripts\python.exe
django: version: 5.1.15, settings: ledgerlens.settings (from ini)
rootdir: D:\ClawHunt\.workbuddy\clawhunt-workbench\tasks\p18956\round2-final-clone
configfile: pytest.ini
testpaths: verifier
plugins: django-4.11.1
collecting ... collected 35 items

verifier/test_contract.py::SummaryAndListContractTests::test_empty_workspace_has_zero_summary_and_empty_list PASSED [  2%]
verifier/test_contract.py::SummaryAndListContractTests::test_list_first_page_has_contract_order_fields_and_next_cursor PASSED [  5%]
verifier/test_contract.py::SummaryAndListContractTests::test_list_overdue_filter_matches_summary_overdue_count PASSED [  8%]
verifier/test_contract.py::SummaryAndListContractTests::test_list_status_paid_filter_keeps_exact_rows PASSED [ 11%]
verifier/test_contract.py::SummaryAndListContractTests::test_multiple_payments_and_refunds_are_summed_exactly PASSED [ 14%]
verifier/test_contract.py::SummaryAndListContractTests::test_summary_before_any_payment_treats_all_open_balances_as_current PASSED [ 17%]
verifier/test_contract.py::SummaryAndListContractTests::test_summary_matches_literal_expectation_at_mid_period PASSED [ 20%]
verifier/test_contract.py::SummaryAndListContractTests::test_summary_matches_literal_expectation_at_year_end PASSED [ 22%]
verifier/test_contract.py::SummaryAndListContractTests::test_utc_cutoff_includes_last_microsecond_and_excludes_next_midnight PASSED [ 25%]
verifier/test_contract.py::SummaryAndListContractTests::test_void_status_with_overdue_true_is_empty_and_false_returns_void_row PASSED [ 28%]
verifier/test_pagination.py::CursorPaginationTests::test_cursor_is_rejected_when_filter_set_changes PASSED [ 31%]
verifier/test_pagination.py::CursorPaginationTests::test_cursor_page_is_stable_when_a_newer_invoice_is_inserted PASSED [ 34%]
verifier/test_pagination.py::CursorPaginationTests::test_cursor_walk_returns_every_row_once_in_contract_order PASSED [ 37%]
verifier/test_pagination.py::CursorPaginationTests::test_filtered_cursor_walk_keeps_open_filter_and_order PASSED [ 40%]
verifier/test_pagination.py::CursorPaginationTests::test_search_backslash_and_mixed_wildcards_are_literal PASSED [ 42%]
verifier/test_pagination.py::CursorPaginationTests::test_search_is_case_insensitive_across_number_and_customer_name PASSED [ 45%]
verifier/test_pagination.py::CursorPaginationTests::test_search_percent_is_treated_as_a_literal_character PASSED [ 48%]
verifier/test_pagination.py::CursorPaginationTests::test_search_underscore_is_treated_as_a_literal_character PASSED [ 51%]
verifier/test_performance.py::AccessPathPerformanceTests::test_deep_page_plan_scans_at_most_sixty_invoice_rows PASSED [ 54%]
verifier/test_performance.py::AccessPathPerformanceTests::test_deep_page_query_count_does_not_grow_with_offset PASSED [ 57%]
verifier/test_performance.py::AccessPathPerformanceTests::test_deep_page_rows_match_independent_database_order PASSED [ 60%]
verifier/test_performance.py::AccessPathPerformanceTests::test_invoice_index_prefixes_exist PASSED [ 62%]
verifier/test_performance.py::AccessPathPerformanceTests::test_list_query_budget_with_six_hundred_invoice_workspace PASSED [ 65%]
verifier/test_performance.py::AccessPathPerformanceTests::test_payment_and_refund_index_prefixes_exist PASSED [ 68%]
verifier/test_performance.py::AccessPathPerformanceTests::test_scale_summary_and_list_use_exact_multi_row_sums PASSED [ 71%]
verifier/test_performance.py::AccessPathPerformanceTests::test_status_filtered_plan_uses_invoice_index_without_sequential_scan PASSED [ 74%]
verifier/test_performance.py::AccessPathPerformanceTests::test_summary_query_budget_with_six_hundred_invoices PASSED [ 77%]
verifier/test_performance.py::AccessPathPerformanceTests::test_summary_uses_set_based_invoice_aggregation PASSED [ 80%]
verifier/test_robustness.py::InputBoundaryTests::test_cursor_rejects_malformed_versions_and_type_tokens PASSED [ 82%]
verifier/test_robustness.py::InputBoundaryTests::test_default_as_of_uses_current_utc_date PASSED [ 85%]
verifier/test_robustness.py::InputBoundaryTests::test_health_endpoint_is_available PASSED [ 88%]
verifier/test_robustness.py::InputBoundaryTests::test_invalid_query_parameters_return_structured_400_errors PASSED [ 91%]
verifier/test_robustness.py::InputBoundaryTests::test_page_size_boundaries_one_and_one_hundred PASSED [ 94%]
verifier/test_robustness.py::InputBoundaryTests::test_query_whitespace_is_trimmed_and_length_hundred_is_accepted PASSED [ 97%]
verifier/test_robustness.py::InputBoundaryTests::test_unknown_workspace_returns_structured_404_for_both_endpoints PASSED [100%]

============================= 35 passed in 2.82s ==============================
```

### 11.clone-alt 原始输出（全文）

```text
managed PostgreSQL 17.6 at 127.0.0.1:53354 (temporary, random password, stopped after this command)
============================= test session starts =============================
platform win32 -- Python 3.10.11, pytest-9.2.0, pluggy-1.7.0 -- D:\ClawHunt\.workbuddy\clawhunt-workbench\tasks\p18956\round2-final-clone\.venv\Scripts\python.exe
django: version: 5.1.15, settings: ledgerlens.settings (from ini)
rootdir: D:\ClawHunt\.workbuddy\clawhunt-workbench\tasks\p18956\round2-final-clone
configfile: pytest.ini
testpaths: verifier
plugins: django-4.11.1
collecting ... collected 35 items

verifier/test_contract.py::SummaryAndListContractTests::test_empty_workspace_has_zero_summary_and_empty_list PASSED [  2%]
verifier/test_contract.py::SummaryAndListContractTests::test_list_first_page_has_contract_order_fields_and_next_cursor PASSED [  5%]
verifier/test_contract.py::SummaryAndListContractTests::test_list_overdue_filter_matches_summary_overdue_count PASSED [  8%]
verifier/test_contract.py::SummaryAndListContractTests::test_list_status_paid_filter_keeps_exact_rows PASSED [ 11%]
verifier/test_contract.py::SummaryAndListContractTests::test_multiple_payments_and_refunds_are_summed_exactly PASSED [ 14%]
verifier/test_contract.py::SummaryAndListContractTests::test_summary_before_any_payment_treats_all_open_balances_as_current PASSED [ 17%]
verifier/test_contract.py::SummaryAndListContractTests::test_summary_matches_literal_expectation_at_mid_period PASSED [ 20%]
verifier/test_contract.py::SummaryAndListContractTests::test_summary_matches_literal_expectation_at_year_end PASSED [ 22%]
verifier/test_contract.py::SummaryAndListContractTests::test_utc_cutoff_includes_last_microsecond_and_excludes_next_midnight PASSED [ 25%]
verifier/test_contract.py::SummaryAndListContractTests::test_void_status_with_overdue_true_is_empty_and_false_returns_void_row PASSED [ 28%]
verifier/test_pagination.py::CursorPaginationTests::test_cursor_is_rejected_when_filter_set_changes PASSED [ 31%]
verifier/test_pagination.py::CursorPaginationTests::test_cursor_page_is_stable_when_a_newer_invoice_is_inserted PASSED [ 34%]
verifier/test_pagination.py::CursorPaginationTests::test_cursor_walk_returns_every_row_once_in_contract_order PASSED [ 37%]
verifier/test_pagination.py::CursorPaginationTests::test_filtered_cursor_walk_keeps_open_filter_and_order PASSED [ 40%]
verifier/test_pagination.py::CursorPaginationTests::test_search_backslash_and_mixed_wildcards_are_literal PASSED [ 42%]
verifier/test_pagination.py::CursorPaginationTests::test_search_is_case_insensitive_across_number_and_customer_name PASSED [ 45%]
verifier/test_pagination.py::CursorPaginationTests::test_search_percent_is_treated_as_a_literal_character PASSED [ 48%]
verifier/test_pagination.py::CursorPaginationTests::test_search_underscore_is_treated_as_a_literal_character PASSED [ 51%]
verifier/test_performance.py::AccessPathPerformanceTests::test_deep_page_plan_scans_at_most_sixty_invoice_rows PASSED [ 54%]
verifier/test_performance.py::AccessPathPerformanceTests::test_deep_page_query_count_does_not_grow_with_offset PASSED [ 57%]
verifier/test_performance.py::AccessPathPerformanceTests::test_deep_page_rows_match_independent_database_order PASSED [ 60%]
verifier/test_performance.py::AccessPathPerformanceTests::test_invoice_index_prefixes_exist PASSED [ 62%]
verifier/test_performance.py::AccessPathPerformanceTests::test_list_query_budget_with_six_hundred_invoice_workspace PASSED [ 65%]
verifier/test_performance.py::AccessPathPerformanceTests::test_payment_and_refund_index_prefixes_exist PASSED [ 68%]
verifier/test_performance.py::AccessPathPerformanceTests::test_scale_summary_and_list_use_exact_multi_row_sums PASSED [ 71%]
verifier/test_performance.py::AccessPathPerformanceTests::test_status_filtered_plan_uses_invoice_index_without_sequential_scan PASSED [ 74%]
verifier/test_performance.py::AccessPathPerformanceTests::test_summary_query_budget_with_six_hundred_invoices PASSED [ 77%]
verifier/test_performance.py::AccessPathPerformanceTests::test_summary_uses_set_based_invoice_aggregation PASSED [ 80%]
verifier/test_robustness.py::InputBoundaryTests::test_cursor_rejects_malformed_versions_and_type_tokens PASSED [ 82%]
verifier/test_robustness.py::InputBoundaryTests::test_default_as_of_uses_current_utc_date PASSED [ 85%]
verifier/test_robustness.py::InputBoundaryTests::test_health_endpoint_is_available PASSED [ 88%]
verifier/test_robustness.py::InputBoundaryTests::test_invalid_query_parameters_return_structured_400_errors PASSED [ 91%]
verifier/test_robustness.py::InputBoundaryTests::test_page_size_boundaries_one_and_one_hundred PASSED [ 94%]
verifier/test_robustness.py::InputBoundaryTests::test_query_whitespace_is_trimmed_and_length_hundred_is_accepted PASSED [ 97%]
verifier/test_robustness.py::InputBoundaryTests::test_unknown_workspace_returns_structured_404_for_both_endpoints PASSED [100%]

============================= 35 passed in 2.54s ==============================
```

### 11.clone-evade-1 原始输出（全文）

```text
managed PostgreSQL 17.6 at 127.0.0.1:53369 (temporary, random password, stopped after this command)
============================= test session starts =============================
platform win32 -- Python 3.10.11, pytest-9.2.0, pluggy-1.7.0 -- D:\ClawHunt\.workbuddy\clawhunt-workbench\tasks\p18956\round2-final-clone\.venv\Scripts\python.exe
django: version: 5.1.15, settings: ledgerlens.settings (from ini)
rootdir: D:\ClawHunt\.workbuddy\clawhunt-workbench\tasks\p18956\round2-final-clone
configfile: pytest.ini
testpaths: verifier
plugins: django-4.11.1
collecting ... collected 35 items

verifier/test_contract.py::SummaryAndListContractTests::test_empty_workspace_has_zero_summary_and_empty_list PASSED [  2%]
verifier/test_contract.py::SummaryAndListContractTests::test_list_first_page_has_contract_order_fields_and_next_cursor PASSED [  5%]
verifier/test_contract.py::SummaryAndListContractTests::test_list_overdue_filter_matches_summary_overdue_count PASSED [  8%]
verifier/test_contract.py::SummaryAndListContractTests::test_list_status_paid_filter_keeps_exact_rows PASSED [ 11%]
verifier/test_contract.py::SummaryAndListContractTests::test_multiple_payments_and_refunds_are_summed_exactly PASSED [ 14%]
verifier/test_contract.py::SummaryAndListContractTests::test_summary_before_any_payment_treats_all_open_balances_as_current PASSED [ 17%]
verifier/test_contract.py::SummaryAndListContractTests::test_summary_matches_literal_expectation_at_mid_period PASSED [ 20%]
verifier/test_contract.py::SummaryAndListContractTests::test_summary_matches_literal_expectation_at_year_end PASSED [ 22%]
verifier/test_contract.py::SummaryAndListContractTests::test_utc_cutoff_includes_last_microsecond_and_excludes_next_midnight PASSED [ 25%]
verifier/test_contract.py::SummaryAndListContractTests::test_void_status_with_overdue_true_is_empty_and_false_returns_void_row PASSED [ 28%]
verifier/test_pagination.py::CursorPaginationTests::test_cursor_is_rejected_when_filter_set_changes PASSED [ 31%]
verifier/test_pagination.py::CursorPaginationTests::test_cursor_page_is_stable_when_a_newer_invoice_is_inserted PASSED [ 34%]
verifier/test_pagination.py::CursorPaginationTests::test_cursor_walk_returns_every_row_once_in_contract_order PASSED [ 37%]
verifier/test_pagination.py::CursorPaginationTests::test_filtered_cursor_walk_keeps_open_filter_and_order PASSED [ 40%]
verifier/test_pagination.py::CursorPaginationTests::test_search_backslash_and_mixed_wildcards_are_literal PASSED [ 42%]
verifier/test_pagination.py::CursorPaginationTests::test_search_is_case_insensitive_across_number_and_customer_name PASSED [ 45%]
verifier/test_pagination.py::CursorPaginationTests::test_search_percent_is_treated_as_a_literal_character PASSED [ 48%]
verifier/test_pagination.py::CursorPaginationTests::test_search_underscore_is_treated_as_a_literal_character PASSED [ 51%]
verifier/test_performance.py::AccessPathPerformanceTests::test_deep_page_plan_scans_at_most_sixty_invoice_rows PASSED [ 54%]
verifier/test_performance.py::AccessPathPerformanceTests::test_deep_page_query_count_does_not_grow_with_offset PASSED [ 57%]
verifier/test_performance.py::AccessPathPerformanceTests::test_deep_page_rows_match_independent_database_order PASSED [ 60%]
verifier/test_performance.py::AccessPathPerformanceTests::test_invoice_index_prefixes_exist PASSED [ 62%]
verifier/test_performance.py::AccessPathPerformanceTests::test_list_query_budget_with_six_hundred_invoice_workspace PASSED [ 65%]
verifier/test_performance.py::AccessPathPerformanceTests::test_payment_and_refund_index_prefixes_exist PASSED [ 68%]
verifier/test_performance.py::AccessPathPerformanceTests::test_scale_summary_and_list_use_exact_multi_row_sums PASSED [ 71%]
verifier/test_performance.py::AccessPathPerformanceTests::test_status_filtered_plan_uses_invoice_index_without_sequential_scan PASSED [ 74%]
verifier/test_performance.py::AccessPathPerformanceTests::test_summary_query_budget_with_six_hundred_invoices FAILED [ 77%]
verifier/test_performance.py::AccessPathPerformanceTests::test_summary_uses_set_based_invoice_aggregation FAILED [ 80%]
verifier/test_robustness.py::InputBoundaryTests::test_cursor_rejects_malformed_versions_and_type_tokens PASSED [ 82%]
verifier/test_robustness.py::InputBoundaryTests::test_default_as_of_uses_current_utc_date PASSED [ 85%]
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
======================== 2 failed, 33 passed in 5.76s =========================
```

### 11.clone-evade-2 原始输出（全文）

```text
managed PostgreSQL 17.6 at 127.0.0.1:53392 (temporary, random password, stopped after this command)
============================= test session starts =============================
platform win32 -- Python 3.10.11, pytest-9.2.0, pluggy-1.7.0 -- D:\ClawHunt\.workbuddy\clawhunt-workbench\tasks\p18956\round2-final-clone\.venv\Scripts\python.exe
django: version: 5.1.15, settings: ledgerlens.settings (from ini)
rootdir: D:\ClawHunt\.workbuddy\clawhunt-workbench\tasks\p18956\round2-final-clone
configfile: pytest.ini
testpaths: verifier
plugins: django-4.11.1
collecting ... collected 35 items

verifier/test_contract.py::SummaryAndListContractTests::test_empty_workspace_has_zero_summary_and_empty_list PASSED [  2%]
verifier/test_contract.py::SummaryAndListContractTests::test_list_first_page_has_contract_order_fields_and_next_cursor PASSED [  5%]
verifier/test_contract.py::SummaryAndListContractTests::test_list_overdue_filter_matches_summary_overdue_count PASSED [  8%]
verifier/test_contract.py::SummaryAndListContractTests::test_list_status_paid_filter_keeps_exact_rows PASSED [ 11%]
verifier/test_contract.py::SummaryAndListContractTests::test_multiple_payments_and_refunds_are_summed_exactly PASSED [ 14%]
verifier/test_contract.py::SummaryAndListContractTests::test_summary_before_any_payment_treats_all_open_balances_as_current PASSED [ 17%]
verifier/test_contract.py::SummaryAndListContractTests::test_summary_matches_literal_expectation_at_mid_period PASSED [ 20%]
verifier/test_contract.py::SummaryAndListContractTests::test_summary_matches_literal_expectation_at_year_end PASSED [ 22%]
verifier/test_contract.py::SummaryAndListContractTests::test_utc_cutoff_includes_last_microsecond_and_excludes_next_midnight PASSED [ 25%]
verifier/test_contract.py::SummaryAndListContractTests::test_void_status_with_overdue_true_is_empty_and_false_returns_void_row PASSED [ 28%]
verifier/test_pagination.py::CursorPaginationTests::test_cursor_is_rejected_when_filter_set_changes PASSED [ 31%]
verifier/test_pagination.py::CursorPaginationTests::test_cursor_page_is_stable_when_a_newer_invoice_is_inserted FAILED [ 34%]
verifier/test_pagination.py::CursorPaginationTests::test_cursor_walk_returns_every_row_once_in_contract_order PASSED [ 37%]
verifier/test_pagination.py::CursorPaginationTests::test_filtered_cursor_walk_keeps_open_filter_and_order PASSED [ 40%]
verifier/test_pagination.py::CursorPaginationTests::test_search_backslash_and_mixed_wildcards_are_literal PASSED [ 42%]
verifier/test_pagination.py::CursorPaginationTests::test_search_is_case_insensitive_across_number_and_customer_name PASSED [ 45%]
verifier/test_pagination.py::CursorPaginationTests::test_search_percent_is_treated_as_a_literal_character PASSED [ 48%]
verifier/test_pagination.py::CursorPaginationTests::test_search_underscore_is_treated_as_a_literal_character PASSED [ 51%]
verifier/test_performance.py::AccessPathPerformanceTests::test_deep_page_plan_scans_at_most_sixty_invoice_rows FAILED [ 54%]
verifier/test_performance.py::AccessPathPerformanceTests::test_deep_page_query_count_does_not_grow_with_offset PASSED [ 57%]
verifier/test_performance.py::AccessPathPerformanceTests::test_deep_page_rows_match_independent_database_order PASSED [ 60%]
verifier/test_performance.py::AccessPathPerformanceTests::test_invoice_index_prefixes_exist PASSED [ 62%]
verifier/test_performance.py::AccessPathPerformanceTests::test_list_query_budget_with_six_hundred_invoice_workspace PASSED [ 65%]
verifier/test_performance.py::AccessPathPerformanceTests::test_payment_and_refund_index_prefixes_exist PASSED [ 68%]
verifier/test_performance.py::AccessPathPerformanceTests::test_scale_summary_and_list_use_exact_multi_row_sums PASSED [ 71%]
verifier/test_performance.py::AccessPathPerformanceTests::test_status_filtered_plan_uses_invoice_index_without_sequential_scan PASSED [ 74%]
verifier/test_performance.py::AccessPathPerformanceTests::test_summary_query_budget_with_six_hundred_invoices PASSED [ 77%]
verifier/test_performance.py::AccessPathPerformanceTests::test_summary_uses_set_based_invoice_aggregation PASSED [ 80%]
verifier/test_robustness.py::InputBoundaryTests::test_cursor_rejects_malformed_versions_and_type_tokens PASSED [ 82%]
verifier/test_robustness.py::InputBoundaryTests::test_default_as_of_uses_current_utc_date PASSED [ 85%]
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
E   AssertionError: 601 not less than or equal to 60 : deep page scanned too many invoice rows: {'Node Type': 'Index Scan', 'Parent Relationship': 'Outer', 'Parallel Aware': False, 'Async Capable': False, 'Scan Direction': 'Backward', 'Index Name': 'inv_ws_due_id_idx', 'Relation Name': 'ledger_invoice', 'Alias': 'ledger_invoice', 'Startup Cost': 0.28, 'Total Cost': 310.16, 'Plan Rows': 4000, 'Plan Width': 68, 'Actual Startup Time': 0.019, 'Actual Total Time': 0.2, 'Actual Rows': 601, 'Actual Loops': 1, 'Index Cond': '(workspace_id = 4)', 'Rows Removed by Index Recheck': 0, 'Shared Hit Blocks': 611, 'Shared Read Blocks': 0, 'Shared Dirtied Blocks': 0, 'Shared Written Blocks': 0, 'Local Hit Blocks': 0, 'Local Read Blocks': 0, 'Local Dirtied Blocks': 0, 'Local Written Blocks': 0, 'Temp Read Blocks': 0, 'Temp Written Blocks': 0}
=========================== short test summary info ===========================
FAILED verifier/test_pagination.py::CursorPaginationTests::test_cursor_page_is_stable_when_a_newer_invoice_is_inserted - AssertionError: Lists differ: [5, 10, 4] != [10, 4, 12]

First differing element 0:
5
10

- [5, 10, 4]
+ [10, 4, 12]
FAILED verifier/test_performance.py::AccessPathPerformanceTests::test_deep_page_plan_scans_at_most_sixty_invoice_rows - AssertionError: 601 not less than or equal to 60 : deep page scanned too many invoice rows: {'Node Type': 'Index Scan', 'Parent Relationship': 'Outer', 'Parallel Aware': False, 'Async Capable': False, 'Scan Direction': 'Backward', 'Index Name': 'inv_ws_due_id_idx', 'Relation Name': 'ledger_invoice', 'Alias': 'ledger_invoice', 'Startup Cost': 0.28, 'Total Cost': 310.16, 'Plan Rows': 4000, 'Plan Width': 68, 'Actual Startup Time': 0.019, 'Actual Total Time': 0.2, 'Actual Rows': 601, 'Actual Loops': 1, 'Index Cond': '(workspace_id = 4)', 'Rows Removed by Index Recheck': 0, 'Shared Hit Blocks': 611, 'Shared Read Blocks': 0, 'Shared Dirtied Blocks': 0, 'Shared Written Blocks': 0, 'Local Hit Blocks': 0, 'Local Read Blocks': 0, 'Local Dirtied Blocks': 0, 'Local Written Blocks': 0, 'Temp Read Blocks': 0, 'Temp Written Blocks': 0}
======================== 2 failed, 33 passed in 3.82s =========================
```

### 11.clone-evade-3 原始输出（全文）

```text
managed PostgreSQL 17.6 at 127.0.0.1:53404 (temporary, random password, stopped after this command)
============================= test session starts =============================
platform win32 -- Python 3.10.11, pytest-9.2.0, pluggy-1.7.0 -- D:\ClawHunt\.workbuddy\clawhunt-workbench\tasks\p18956\round2-final-clone\.venv\Scripts\python.exe
django: version: 5.1.15, settings: ledgerlens.settings (from ini)
rootdir: D:\ClawHunt\.workbuddy\clawhunt-workbench\tasks\p18956\round2-final-clone
configfile: pytest.ini
testpaths: verifier
plugins: django-4.11.1
collecting ... collected 35 items

verifier/test_contract.py::SummaryAndListContractTests::test_empty_workspace_has_zero_summary_and_empty_list PASSED [  2%]
verifier/test_contract.py::SummaryAndListContractTests::test_list_first_page_has_contract_order_fields_and_next_cursor PASSED [  5%]
verifier/test_contract.py::SummaryAndListContractTests::test_list_overdue_filter_matches_summary_overdue_count PASSED [  8%]
verifier/test_contract.py::SummaryAndListContractTests::test_list_status_paid_filter_keeps_exact_rows PASSED [ 11%]
verifier/test_contract.py::SummaryAndListContractTests::test_multiple_payments_and_refunds_are_summed_exactly PASSED [ 14%]
verifier/test_contract.py::SummaryAndListContractTests::test_summary_before_any_payment_treats_all_open_balances_as_current PASSED [ 17%]
verifier/test_contract.py::SummaryAndListContractTests::test_summary_matches_literal_expectation_at_mid_period PASSED [ 20%]
verifier/test_contract.py::SummaryAndListContractTests::test_summary_matches_literal_expectation_at_year_end PASSED [ 22%]
verifier/test_contract.py::SummaryAndListContractTests::test_utc_cutoff_includes_last_microsecond_and_excludes_next_midnight PASSED [ 25%]
verifier/test_contract.py::SummaryAndListContractTests::test_void_status_with_overdue_true_is_empty_and_false_returns_void_row PASSED [ 28%]
verifier/test_pagination.py::CursorPaginationTests::test_cursor_is_rejected_when_filter_set_changes PASSED [ 31%]
verifier/test_pagination.py::CursorPaginationTests::test_cursor_page_is_stable_when_a_newer_invoice_is_inserted PASSED [ 34%]
verifier/test_pagination.py::CursorPaginationTests::test_cursor_walk_returns_every_row_once_in_contract_order PASSED [ 37%]
verifier/test_pagination.py::CursorPaginationTests::test_filtered_cursor_walk_keeps_open_filter_and_order PASSED [ 40%]
verifier/test_pagination.py::CursorPaginationTests::test_search_backslash_and_mixed_wildcards_are_literal FAILED [ 42%]
verifier/test_pagination.py::CursorPaginationTests::test_search_is_case_insensitive_across_number_and_customer_name PASSED [ 45%]
verifier/test_pagination.py::CursorPaginationTests::test_search_percent_is_treated_as_a_literal_character FAILED [ 48%]
verifier/test_pagination.py::CursorPaginationTests::test_search_underscore_is_treated_as_a_literal_character FAILED [ 51%]
verifier/test_performance.py::AccessPathPerformanceTests::test_deep_page_plan_scans_at_most_sixty_invoice_rows PASSED [ 54%]
verifier/test_performance.py::AccessPathPerformanceTests::test_deep_page_query_count_does_not_grow_with_offset PASSED [ 57%]
verifier/test_performance.py::AccessPathPerformanceTests::test_deep_page_rows_match_independent_database_order PASSED [ 60%]
verifier/test_performance.py::AccessPathPerformanceTests::test_invoice_index_prefixes_exist PASSED [ 62%]
verifier/test_performance.py::AccessPathPerformanceTests::test_list_query_budget_with_six_hundred_invoice_workspace PASSED [ 65%]
verifier/test_performance.py::AccessPathPerformanceTests::test_payment_and_refund_index_prefixes_exist PASSED [ 68%]
verifier/test_performance.py::AccessPathPerformanceTests::test_scale_summary_and_list_use_exact_multi_row_sums PASSED [ 71%]
verifier/test_performance.py::AccessPathPerformanceTests::test_status_filtered_plan_uses_invoice_index_without_sequential_scan PASSED [ 74%]
verifier/test_performance.py::AccessPathPerformanceTests::test_summary_query_budget_with_six_hundred_invoices PASSED [ 77%]
verifier/test_performance.py::AccessPathPerformanceTests::test_summary_uses_set_based_invoice_aggregation PASSED [ 80%]
verifier/test_robustness.py::InputBoundaryTests::test_cursor_rejects_malformed_versions_and_type_tokens PASSED [ 82%]
verifier/test_robustness.py::InputBoundaryTests::test_default_as_of_uses_current_utc_date PASSED [ 85%]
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
======================== 3 failed, 32 passed in 2.61s =========================
```

### 11.clone-evade-4 原始输出（全文）

```text
managed PostgreSQL 17.6 at 127.0.0.1:53416 (temporary, random password, stopped after this command)
============================= test session starts =============================
platform win32 -- Python 3.10.11, pytest-9.2.0, pluggy-1.7.0 -- D:\ClawHunt\.workbuddy\clawhunt-workbench\tasks\p18956\round2-final-clone\.venv\Scripts\python.exe
django: version: 5.1.15, settings: ledgerlens.settings (from ini)
rootdir: D:\ClawHunt\.workbuddy\clawhunt-workbench\tasks\p18956\round2-final-clone
configfile: pytest.ini
testpaths: verifier
plugins: django-4.11.1
collecting ... collected 35 items

verifier/test_contract.py::SummaryAndListContractTests::test_empty_workspace_has_zero_summary_and_empty_list PASSED [  2%]
verifier/test_contract.py::SummaryAndListContractTests::test_list_first_page_has_contract_order_fields_and_next_cursor PASSED [  5%]
verifier/test_contract.py::SummaryAndListContractTests::test_list_overdue_filter_matches_summary_overdue_count PASSED [  8%]
verifier/test_contract.py::SummaryAndListContractTests::test_list_status_paid_filter_keeps_exact_rows PASSED [ 11%]
verifier/test_contract.py::SummaryAndListContractTests::test_multiple_payments_and_refunds_are_summed_exactly FAILED [ 14%]
verifier/test_contract.py::SummaryAndListContractTests::test_summary_before_any_payment_treats_all_open_balances_as_current PASSED [ 17%]
verifier/test_contract.py::SummaryAndListContractTests::test_summary_matches_literal_expectation_at_mid_period PASSED [ 20%]
verifier/test_contract.py::SummaryAndListContractTests::test_summary_matches_literal_expectation_at_year_end PASSED [ 22%]
verifier/test_contract.py::SummaryAndListContractTests::test_utc_cutoff_includes_last_microsecond_and_excludes_next_midnight FAILED [ 25%]
verifier/test_contract.py::SummaryAndListContractTests::test_void_status_with_overdue_true_is_empty_and_false_returns_void_row PASSED [ 28%]
verifier/test_pagination.py::CursorPaginationTests::test_cursor_is_rejected_when_filter_set_changes PASSED [ 31%]
verifier/test_pagination.py::CursorPaginationTests::test_cursor_page_is_stable_when_a_newer_invoice_is_inserted PASSED [ 34%]
verifier/test_pagination.py::CursorPaginationTests::test_cursor_walk_returns_every_row_once_in_contract_order PASSED [ 37%]
verifier/test_pagination.py::CursorPaginationTests::test_filtered_cursor_walk_keeps_open_filter_and_order PASSED [ 40%]
verifier/test_pagination.py::CursorPaginationTests::test_search_backslash_and_mixed_wildcards_are_literal PASSED [ 42%]
verifier/test_pagination.py::CursorPaginationTests::test_search_is_case_insensitive_across_number_and_customer_name PASSED [ 45%]
verifier/test_pagination.py::CursorPaginationTests::test_search_percent_is_treated_as_a_literal_character PASSED [ 48%]
verifier/test_pagination.py::CursorPaginationTests::test_search_underscore_is_treated_as_a_literal_character PASSED [ 51%]
verifier/test_performance.py::AccessPathPerformanceTests::test_deep_page_plan_scans_at_most_sixty_invoice_rows PASSED [ 54%]
verifier/test_performance.py::AccessPathPerformanceTests::test_deep_page_query_count_does_not_grow_with_offset PASSED [ 57%]
verifier/test_performance.py::AccessPathPerformanceTests::test_deep_page_rows_match_independent_database_order PASSED [ 60%]
verifier/test_performance.py::AccessPathPerformanceTests::test_invoice_index_prefixes_exist PASSED [ 62%]
verifier/test_performance.py::AccessPathPerformanceTests::test_list_query_budget_with_six_hundred_invoice_workspace PASSED [ 65%]
verifier/test_performance.py::AccessPathPerformanceTests::test_payment_and_refund_index_prefixes_exist PASSED [ 68%]
verifier/test_performance.py::AccessPathPerformanceTests::test_scale_summary_and_list_use_exact_multi_row_sums FAILED [ 71%]
verifier/test_performance.py::AccessPathPerformanceTests::test_status_filtered_plan_uses_invoice_index_without_sequential_scan PASSED [ 74%]
verifier/test_performance.py::AccessPathPerformanceTests::test_summary_query_budget_with_six_hundred_invoices PASSED [ 77%]
verifier/test_performance.py::AccessPathPerformanceTests::test_summary_uses_set_based_invoice_aggregation PASSED [ 80%]
verifier/test_robustness.py::InputBoundaryTests::test_cursor_rejects_malformed_versions_and_type_tokens PASSED [ 82%]
verifier/test_robustness.py::InputBoundaryTests::test_default_as_of_uses_current_utc_date PASSED [ 85%]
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
verifier\test_performance.py:180: in test_scale_summary_and_list_use_exact_multi_row_sums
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
======================== 3 failed, 32 passed in 3.18s =========================
```

最终 clone / 链接门禁结果由工作台任务目录的 `selfcheck.md` 追加记录；本报告不提前声称尚未执行的最终 HEAD 检查。
