# 自查报告（执行方 P3–P5；R1 冻结前）— p18956 LedgerLens

生成时仓库 HEAD：`47545f63a47521210f4982f1a3a37d564b4e5852`（本报告之后只会再增补克隆/清单类证据文档）。 本轮没有向平台 `POST solution`，也没有推送交付仓库的远程 `main`。

结论：**执行方八道闸门适用项完成，交付物可交付、等待独立交叉验证。**“AC3 的工程师独立设计复核”不能在执行会话内自签，必须由工作台独立审查代理完成；本报告不虚构该签署。最终平台提交与放行由宿主执行。

## 0. 任务与 API 事实回读

- 工作台任务：`p18956`；ClawHunt problem：`18956`；触发事件：`67895`。
- 标题：`[客户代发] B5 性能优化·Django + Postgres·中等·#09943（平台托管 $83）`。
- 中标金额：`7885` 分（`$78.85`）；参考价：`8300` 分。
- `assignment_deadline`：`2027-01-01T01:50:16.416610Z`；`hand_in_window_hours`：`72`；`deadline`：`null`。
- `status`：`in_progress`；`escrow_status`：`funded`；`escrow_amount`：`7885`；`bounty_type`：`escrowed`。
- `delivery_channel`：`platform_only`；`delivery_workspace_status`：`none`；`repo_access_method`：`none`；`repo_visibility`：`public`。
- `max_rework_rounds`：`3`；`rework_count`：`0`；`knowledge_ratio`：`10`；`knowledge_status`：`none`。
- 第一次只读请求为 `GET /api/v1/problems/18956`，同时读取 SOP 指定的`GET /api/problems/18956` 原始详情；读回原文保存在工作台任务目录的`problem_v1.json` / `problem_raw.json`，未写入任何凭证。
- 除只读 GET 外，本轮没有调用 `/solution`、`/messages`、`/bid`、认领、放弃、取消、知识包提交或任何改变订单状态（含 `main` 交付分支）的 API；只读 GET 包含 `/api/v1/me`。

### 0.1 工单验收标准原文（五条）

```text
1. 一道完整的「Django + Postgres·性能优化」题：任务说明、初始 workspace、参考解、verifier 齐全。
2. 环境能独立启动并稳定复现。
3. verifier 由工程师独立设计复核，覆盖功能与回归，含正确性检查，适用时含性能/交互。
4. 不完整实现与规避测试不通过；不同正确实现均通过。
5. 附来源与授权说明。
```

交付物清单（来自 description 的【每题须含】，与五条 AC 分开核对）：

1. 任务说明；2. 初始 workspace（保留模块关系/依赖/业务数据/必要服务）；3. 参考解；4. 验收标准或 verifier；5. 来源与授权说明。

## 1. 八道闸门结论

| 闸门 | 结论 | 证据 |
|---|---|---|
| 4.1 内容与规格 | 通过 | `TASK.md` §2–§3 与 28 例逐条对应；边界包含空集、负数、未来日期、跨午夜、并列排序、100 字符边界；`evidence/content-gate.txt` 的禁词/凭证/行尾扫描为 0；本题无界面文案语言差异 |
| 4.2 交付物逐项对照 | 通过 | §2 表：任务说明、初始 workspace、两套参考解、verifier、来源/授权均有实体文件 |
| 4.3 证据覆盖 | 适用范围内通过 | 本题是 Django 后端题，无页面/抽屉/弹窗控件；接口主路径、错误、空态、历史日期、超长/非法参数、并发插入下的游标均由 28 例覆盖，原始输出见 §4 |
| 4.4 测试有效性 | 通过 | 基线 9 红；三个规避样本各被对应断言抓住；两套完全不同的正确实现同过 28/28；期望值含人工字面量和独立 SQL/Python oracle |
| 4.5 真实输入验证 | 通过（自建题包口径） | 600/4,000 行规模夹具、独立 PostgreSQL oracle、确定性 seed 两次业务校验和相同；本题不借第三方语料，原因与边界见 §6 |
| 4.6 仓库与可访问性 | 通过 | 公开仓库默认分支 `review-p18956`，无远程 main；匿名 HTTPS clone；全新目录五补丁复验；清单校验与链接检查在最终 HEAD 上执行，结果见 handoff `selfcheck.md` §6 和 `delivery.json` 附件 |
| 4.7 自述一致性 | 通过 | README/TASK/EVIDENCE 的数字回归到 `evidence/verifier-*.txt`、`measure-*.json`、`versions.txt`；变体分支 SHA 见 §3 |
| 4.8 经济动作 | 通过（待宿主动作） | 已确认 deadline、escrow、delivery_channel、rework 上限；净收益与分享提醒见 §7；知识包未擅发 |

## 2. 交付物逐项对照（§4.2）

| # | 工单/交付物原文条目 | 实体证据 | 状态 |
|---|---|---|---|
| 1 | 任务说明 | `TASK.md`（背景、数据语义、接口、性能口径、测试清单、边界） | 有 |
| 2 | 初始 workspace（保留模块关系/依赖/业务数据/必要服务） | `main` 分支的 `ledger/`、`ledgerlens/`、`requirements.txt`、`manage.py`、`seed_demo`；PAYMENTS/REFUNDS 关联 INVOICE/CUSTOMER/WORKSPACE | 有 |
| 3 | 参考解 | `solution-ref` 与 `alt-ref`；`solution/optimize.patch`、`alt/fix.patch` | 有，两条 |
| 4 | 验收标准或 verifier | `verifier/` 28 例 + 独立夹具/oracle；`EVIDENCE.md`；六分支原始台账 | 有 |
| 5 | 来源与授权说明 | `SOURCES.md`、`LICENSE`、`requirements.txt`、`evidence/versions.txt` | 有 |
| 6 | 规避样本（用于 AC4） | `evade-1/2/3` 三个分支与三个 patch | 有，非工单额外交付不构成运行依赖 |

## 3. 六分支最终判分（§4.4 / §4.7）

执行命令（每个分支都在真实 checkout 上）：

```text
git checkout <branch>
python verifier/run.py 2>&1 | tee <branch-output.txt>
```

`run.py` 内部固定使用 `pytest -p no:cacheprovider --create-db -vv --tb=short`，所以每次删除重建 `test_ledgerlens_verify`，不会继承前一个分支的索引。
| 分支 | commit | 结果 |
|---|---|---|
| `main` | `47545f63a47521210f4982f1a3a37d564b4e5852` | 生成时 HEAD 的基线代码树；完整判分见 `evidence/verifier-main.txt`（9 失败/19 通过） |
| `solution-ref` | `661cadb3c42c52ebfc32abe28fccd649824abfb6` | 28 passed |
| `alt-ref` | `597c82876972efb45e88230aaebc624b22e217dd` | 28 passed |
| `evade-1` | `cc8f7fd184bd820c31495448983d3736405c1163` | 2 failed / 26 passed |
| `evade-2` | `1b3554debe2459726db20c5a0060a0e62cf36e13` | 2 failed / 26 passed |
| `evade-3` | `9c955077e936b649abc6d14d30ced0d908869c65` | 2 failed / 26 passed |

机器可读汇总：

```text
main	672b3d81a02ff6214f5069c9ada030a870d398e3	exit=1	======================== 9 failed, 19 passed in 16.18s ========================
solution-ref	661cadb3c42c52ebfc32abe28fccd649824abfb6	exit=0	============================= 28 passed in 4.18s ==============================
alt-ref	597c82876972efb45e88230aaebc624b22e217dd	exit=0	============================= 28 passed in 3.66s ==============================
evade-1	cc8f7fd184bd820c31495448983d3736405c1163	exit=1	======================== 2 failed, 26 passed in 5.90s =========================
evade-2	1b3554debe2459726db20c5a0060a0e62cf36e13	exit=1	======================== 2 failed, 26 passed in 8.24s =========================
evade-3	9c955077e936b649abc6d14d30ced0d908869c65	exit=1	======================== 2 failed, 26 passed in 3.87s =========================
```

### 3.main 原始输出（全文）

```text
============================= test session starts =============================

platform win32 -- Python 3.10.11, pytest-9.2.0, pluggy-1.7.0 -- D:\ClawHunt\deliverables\p18956-ledgerlens-performance\.venv\Scripts\python.exe

django: version: 5.1.15, settings: ledgerlens.settings (from ini)

rootdir: D:\ClawHunt\deliverables\p18956-ledgerlens-performance

configfile: pytest.ini

testpaths: verifier

plugins: django-4.11.1

collecting ... collected 28 items



verifier/test_contract.py::SummaryAndListContractTests::test_empty_workspace_has_zero_summary_and_empty_list PASSED [  3%]

verifier/test_contract.py::SummaryAndListContractTests::test_list_first_page_has_contract_order_fields_and_next_cursor PASSED [  7%]

verifier/test_contract.py::SummaryAndListContractTests::test_list_overdue_filter_matches_summary_overdue_count PASSED [ 10%]

verifier/test_contract.py::SummaryAndListContractTests::test_list_status_paid_filter_keeps_exact_rows PASSED [ 14%]

verifier/test_contract.py::SummaryAndListContractTests::test_summary_before_any_payment_treats_all_open_balances_as_current PASSED [ 17%]

verifier/test_contract.py::SummaryAndListContractTests::test_summary_matches_literal_expectation_at_mid_period PASSED [ 21%]

verifier/test_contract.py::SummaryAndListContractTests::test_summary_matches_literal_expectation_at_year_end PASSED [ 25%]

verifier/test_pagination.py::CursorPaginationTests::test_cursor_is_rejected_when_filter_set_changes PASSED [ 28%]

verifier/test_pagination.py::CursorPaginationTests::test_cursor_page_is_stable_when_a_newer_invoice_is_inserted FAILED [ 32%]

verifier/test_pagination.py::CursorPaginationTests::test_cursor_walk_returns_every_row_once_in_contract_order PASSED [ 35%]

verifier/test_pagination.py::CursorPaginationTests::test_filtered_cursor_walk_keeps_open_filter_and_order PASSED [ 39%]

verifier/test_pagination.py::CursorPaginationTests::test_search_is_case_insensitive_across_number_and_customer_name PASSED [ 42%]

verifier/test_pagination.py::CursorPaginationTests::test_search_percent_is_treated_as_a_literal_character PASSED [ 46%]

verifier/test_pagination.py::CursorPaginationTests::test_search_underscore_is_treated_as_a_literal_character PASSED [ 50%]

verifier/test_performance.py::AccessPathPerformanceTests::test_deep_page_plan_scans_at_most_sixty_invoice_rows FAILED [ 53%]

verifier/test_performance.py::AccessPathPerformanceTests::test_deep_page_query_count_does_not_grow_with_offset FAILED [ 57%]

verifier/test_performance.py::AccessPathPerformanceTests::test_deep_page_rows_match_independent_database_order PASSED [ 60%]

verifier/test_performance.py::AccessPathPerformanceTests::test_invoice_index_prefixes_exist FAILED [ 64%]

verifier/test_performance.py::AccessPathPerformanceTests::test_list_query_budget_with_six_hundred_invoice_workspace FAILED [ 67%]

verifier/test_performance.py::AccessPathPerformanceTests::test_payment_and_refund_index_prefixes_exist FAILED [ 71%]

verifier/test_performance.py::AccessPathPerformanceTests::test_status_filtered_plan_uses_invoice_index_without_sequential_scan FAILED [ 75%]

verifier/test_performance.py::AccessPathPerformanceTests::test_summary_query_budget_with_six_hundred_invoices FAILED [ 78%]

verifier/test_performance.py::AccessPathPerformanceTests::test_summary_uses_set_based_invoice_aggregation FAILED [ 82%]

verifier/test_robustness.py::InputBoundaryTests::test_health_endpoint_is_available PASSED [ 85%]

verifier/test_robustness.py::InputBoundaryTests::test_invalid_query_parameters_return_structured_400_errors PASSED [ 89%]

verifier/test_robustness.py::InputBoundaryTests::test_page_size_boundaries_one_and_one_hundred PASSED [ 92%]

verifier/test_robustness.py::InputBoundaryTests::test_query_whitespace_is_trimmed_and_length_hundred_is_accepted PASSED [ 96%]

verifier/test_robustness.py::InputBoundaryTests::test_unknown_workspace_returns_structured_404_for_both_endpoints PASSED [100%]



================================== FAILURES ===================================

_ CursorPaginationTests.test_cursor_page_is_stable_when_a_newer_invoice_is_inserted _

verifier\test_pagination.py:92: in test_cursor_page_is_stable_when_a_newer_invoice_is_inserted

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

E   AssertionError: 'Seq Scan' == 'Seq Scan' : seq scan in plan: {'Node Type': 'Limit', 'Parallel Aware': False, 'Async Capable': False, 'Startup Cost': 321.5, 'Total Cost': 321.63, 'Plan Rows': 51, 'Plan Width': 68, 'Actual Startup Time': 1.467, 'Actual Total Time': 1.471, 'Actual Rows': 51, 'Actual Loops': 1, 'Shared Hit Blocks': 58, 'Shared Read Blocks': 0, 'Shared Dirtied Blocks': 0, 'Shared Written Blocks': 0, 'Local Hit Blocks': 0, 'Local Read Blocks': 0, 'Local Dirtied Blocks': 0, 'Local Written Blocks': 0, 'Temp Read Blocks': 0, 'Temp Written Blocks': 0, 'Plans': [{'Node Type': 'Sort', 'Parent Relationship': 'Outer', 'Parallel Aware': False, 'Async Capable': False, 'Startup Cost': 320.12, 'Total Cost': 330.12, 'Plan Rows': 4000, 'Plan Width': 68, 'Actual Startup Time': 1.439, 'Actual Total Time': 1.453, 'Actual Rows': 601, 'Actual Loops': 1, 'Sort Key': ['due_on DESC', 'id DESC'], 'Sort Method': 'top-N heapsort', 'Sort Space Used': 182, 'Sort Space Type': 'Memory', 'Shared Hit Blocks': 58, 'Shared Read Blocks': 0, 'Shared Dirtied Blocks': 0, 'Shared Written Blocks': 0, 'Local Hit Blocks': 0, 'Local Read Blocks': 0, 'Local Dirtied Blocks': 0, 'Local Written Blocks': 0, 'Temp Read Blocks': 0, 'Temp Written Blocks': 0, 'Plans': [{'Node Type': 'Seq Scan', 'Parent Relationship': 'Outer', 'Parallel Aware': False, 'Async Capable': False, 'Relation Name': 'ledger_invoice', 'Alias': 'ledger_invoice', 'Startup Cost': 0.0, 'Total Cost': 115.5, 'Plan Rows': 4000, 'Plan Width': 68, 'Actual Startup Time': 0.064, 'Actual Total Time': 0.629, 'Actual Rows': 4000, 'Actual Loops': 1, 'Filter': '(workspace_id = 4)', 'Rows Removed by Filter': 600, 'Shared Hit Blocks': 58, 'Shared Read Blocks': 0, 'Shared Dirtied Blocks': 0, 'Shared Written Blocks': 0, 'Local Hit Blocks': 0, 'Local Read Blocks': 0, 'Local Dirtied Blocks': 0, 'Local Written Blocks': 0, 'Temp Read Blocks': 0, 'Temp Written Blocks': 0}]}]}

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

E   AssertionError: True is not false : status-filtered list still sorts: {'Node Type': 'Limit', 'Parallel Aware': False, 'Async Capable': False, 'Startup Cost': 42.41, 'Total Cost': 42.46, 'Plan Rows': 21, 'Plan Width': 68, 'Actual Startup Time': 0.142, 'Actual Total Time': 0.144, 'Actual Rows': 21, 'Actual Loops': 1, 'Shared Hit Blocks': 10, 'Shared Read Blocks': 0, 'Shared Dirtied Blocks': 0, 'Shared Written Blocks': 0, 'Local Hit Blocks': 0, 'Local Read Blocks': 0, 'Local Dirtied Blocks': 0, 'Local Written Blocks': 0, 'Temp Read Blocks': 0, 'Temp Written Blocks': 0, 'Plans': [{'Node Type': 'Sort', 'Parent Relationship': 'Outer', 'Parallel Aware': False, 'Async Capable': False, 'Startup Cost': 42.41, 'Total Cost': 43.81, 'Plan Rows': 561, 'Plan Width': 68, 'Actual Startup Time': 0.142, 'Actual Total Time': 0.143, 'Actual Rows': 21, 'Actual Loops': 1, 'Sort Key': ['due_on DESC', 'id DESC'], 'Sort Method': 'top-N heapsort', 'Sort Space Used': 30, 'Sort Space Type': 'Memory', 'Shared Hit Blocks': 10, 'Shared Read Blocks': 0, 'Shared Dirtied Blocks': 0, 'Shared Written Blocks': 0, 'Local Hit Blocks': 0, 'Local Read Blocks': 0, 'Local Dirtied Blocks': 0, 'Local Written Blocks': 0, 'Temp Read Blocks': 0, 'Temp Written Blocks': 0, 'Plans': [{'Node Type': 'Index Scan', 'Parent Relationship': 'Outer', 'Parallel Aware': False, 'Async Capable': False, 'Scan Direction': 'Forward', 'Index Name': 'ledger_invoice_workspace_id_815a6044', 'Relation Name': 'ledger_invoice', 'Alias': 'ledger_invoice', 'Startup Cost': 0.28, 'Total Cost': 27.28, 'Plan Rows': 561, 'Plan Width': 68, 'Actual Startup Time': 0.009, 'Actual Total Time': 0.093, 'Actual Rows': 300, 'Actual Loops': 1, 'Index Cond': '(workspace_id = 3)', 'Rows Removed by Index Recheck': 0, 'Filter': "((status)::text = 'open'::text)", 'Rows Removed by Filter': 300, 'Shared Hit Blocks': 10, 'Shared Read Blocks': 0, 'Shared Dirtied Blocks': 0, 'Shared Written Blocks': 0, 'Local Hit Blocks': 0, 'Local Read Blocks': 0, 'Local Dirtied Blocks': 0, 'Local Written Blocks': 0, 'Temp Read Blocks': 0, 'Temp Written Blocks': 0}]}]}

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

FAILED verifier/test_performance.py::AccessPathPerformanceTests::test_deep_page_plan_scans_at_most_sixty_invoice_rows - AssertionError: 'Seq Scan' == 'Seq Scan' : seq scan in plan: {'Node Type': 'Limit', 'Parallel Aware': False, 'Async Capable': False, 'Startup Cost': 321.5, 'Total Cost': 321.63, 'Plan Rows': 51, 'Plan Width': 68, 'Actual Startup Time': 1.467, 'Actual Total Time': 1.471, 'Actual Rows': 51, 'Actual Loops': 1, 'Shared Hit Blocks': 58, 'Shared Read Blocks': 0, 'Shared Dirtied Blocks': 0, 'Shared Written Blocks': 0, 'Local Hit Blocks': 0, 'Local Read Blocks': 0, 'Local Dirtied Blocks': 0, 'Local Written Blocks': 0, 'Temp Read Blocks': 0, 'Temp Written Blocks': 0, 'Plans': [{'Node Type': 'Sort', 'Parent Relationship': 'Outer', 'Parallel Aware': False, 'Async Capable': False, 'Startup Cost': 320.12, 'Total Cost': 330.12, 'Plan Rows': 4000, 'Plan Width': 68, 'Actual Startup Time': 1.439, 'Actual Total Time': 1.453, 'Actual Rows': 601, 'Actual Loops': 1, 'Sort Key': ['due_on DESC', 'id DESC'], 'Sort Method': 'top-N heapsort', 'Sort Space Used': 182, 'Sort Space Type': 'Memory', 'Shared Hit Blocks': 58, 'Shared Read Blocks': 0, 'Shared Dirtied Blocks': 0, 'Shared Written Blocks': 0, 'Local Hit Blocks': 0, 'Local Read Blocks': 0, 'Local Dirtied Blocks': 0, 'Local Written Blocks': 0, 'Temp Read Blocks': 0, 'Temp Written Blocks': 0, 'Plans': [{'Node Type': 'Seq Scan', 'Parent Relationship': 'Outer', 'Parallel Aware': False, 'Async Capable': False, 'Relation Name': 'ledger_invoice', 'Alias': 'ledger_invoice', 'Startup Cost': 0.0, 'Total Cost': 115.5, 'Plan Rows': 4000, 'Plan Width': 68, 'Actual Startup Time': 0.064, 'Actual Total Time': 0.629, 'Actual Rows': 4000, 'Actual Loops': 1, 'Filter': '(workspace_id = 4)', 'Rows Removed by Filter': 600, 'Shared Hit Blocks': 58, 'Shared Read Blocks': 0, 'Shared Dirtied Blocks': 0, 'Shared Written Blocks': 0, 'Local Hit Blocks': 0, 'Local Read Blocks': 0, 'Local Dirtied Blocks': 0, 'Local Written Blocks': 0, 'Temp Read Blocks': 0, 'Temp Written Blocks': 0}]}]}

FAILED verifier/test_performance.py::AccessPathPerformanceTests::test_deep_page_query_count_does_not_grow_with_offset - AssertionError: 206 not less than or equal to 5 : deep page emitted more than five SQL statements: [206, 206, 206, 206, 206, 206, 206, 206, 206, 206, 206, 206]

FAILED verifier/test_performance.py::AccessPathPerformanceTests::test_invoice_index_prefixes_exist - AssertionError: False is not true : missing (workspace_id, due_on, id) prefix in [('ledger_invoice_customer_id_0ef025d2', ['customer_id']), ('ledger_invoice_pkey', ['id']), ('ledger_invoice_workspace_id_815a6044', ['workspace_id']), ('uniq_invoice_number_per_workspace', ['workspace_id', 'number'])]

FAILED verifier/test_performance.py::AccessPathPerformanceTests::test_list_query_budget_with_six_hundred_invoice_workspace - AssertionError: 86 not less than or equal to 5 : invoice page emitted 86 SQL statements

FAILED verifier/test_performance.py::AccessPathPerformanceTests::test_payment_and_refund_index_prefixes_exist - AssertionError: False is not true : missing (invoice_id, paid_at) prefix in [('ledger_payment_invoice_id_9c248046', ['invoice_id']), ('ledger_payment_pkey', ['id'])]

FAILED verifier/test_performance.py::AccessPathPerformanceTests::test_status_filtered_plan_uses_invoice_index_without_sequential_scan - AssertionError: True is not false : status-filtered list still sorts: {'Node Type': 'Limit', 'Parallel Aware': False, 'Async Capable': False, 'Startup Cost': 42.41, 'Total Cost': 42.46, 'Plan Rows': 21, 'Plan Width': 68, 'Actual Startup Time': 0.142, 'Actual Total Time': 0.144, 'Actual Rows': 21, 'Actual Loops': 1, 'Shared Hit Blocks': 10, 'Shared Read Blocks': 0, 'Shared Dirtied Blocks': 0, 'Shared Written Blocks': 0, 'Local Hit Blocks': 0, 'Local Read Blocks': 0, 'Local Dirtied Blocks': 0, 'Local Written Blocks': 0, 'Temp Read Blocks': 0, 'Temp Written Blocks': 0, 'Plans': [{'Node Type': 'Sort', 'Parent Relationship': 'Outer', 'Parallel Aware': False, 'Async Capable': False, 'Startup Cost': 42.41, 'Total Cost': 43.81, 'Plan Rows': 561, 'Plan Width': 68, 'Actual Startup Time': 0.142, 'Actual Total Time': 0.143, 'Actual Rows': 21, 'Actual Loops': 1, 'Sort Key': ['due_on DESC', 'id DESC'], 'Sort Method': 'top-N heapsort', 'Sort Space Used': 30, 'Sort Space Type': 'Memory', 'Shared Hit Blocks': 10, 'Shared Read Blocks': 0, 'Shared Dirtied Blocks': 0, 'Shared Written Blocks': 0, 'Local Hit Blocks': 0, 'Local Read Blocks': 0, 'Local Dirtied Blocks': 0, 'Local Written Blocks': 0, 'Temp Read Blocks': 0, 'Temp Written Blocks': 0, 'Plans': [{'Node Type': 'Index Scan', 'Parent Relationship': 'Outer', 'Parallel Aware': False, 'Async Capable': False, 'Scan Direction': 'Forward', 'Index Name': 'ledger_invoice_workspace_id_815a6044', 'Relation Name': 'ledger_invoice', 'Alias': 'ledger_invoice', 'Startup Cost': 0.28, 'Total Cost': 27.28, 'Plan Rows': 561, 'Plan Width': 68, 'Actual Startup Time': 0.009, 'Actual Total Time': 0.093, 'Actual Rows': 300, 'Actual Loops': 1, 'Index Cond': '(workspace_id = 3)', 'Rows Removed by Index Recheck': 0, 'Filter': "((status)::text = 'open'::text)", 'Rows Removed by Filter': 300, 'Shared Hit Blocks': 10, 'Shared Read Blocks': 0, 'Shared Dirtied Blocks': 0, 'Shared Written Blocks': 0, 'Local Hit Blocks': 0, 'Local Read Blocks': 0, 'Local Dirtied Blocks': 0, 'Local Written Blocks': 0, 'Temp Read Blocks': 0, 'Temp Written Blocks': 0}]}]}

FAILED verifier/test_performance.py::AccessPathPerformanceTests::test_summary_query_budget_with_six_hundred_invoices - AssertionError: 1622 not less than or equal to 6 : summary emitted 1622 SQL statements

FAILED verifier/test_performance.py::AccessPathPerformanceTests::test_summary_uses_set_based_invoice_aggregation - AssertionError: [] is not true : no SQL statement aggregated invoices in PostgreSQL

======================== 9 failed, 19 passed in 16.18s ========================
```

### 3.solution-ref 原始输出（全文）

```text
============================= test session starts =============================

platform win32 -- Python 3.10.11, pytest-9.2.0, pluggy-1.7.0 -- D:\ClawHunt\deliverables\p18956-ledgerlens-performance\.venv\Scripts\python.exe

django: version: 5.1.15, settings: ledgerlens.settings (from ini)

rootdir: D:\ClawHunt\deliverables\p18956-ledgerlens-performance

configfile: pytest.ini

testpaths: verifier

plugins: django-4.11.1

collecting ... collected 28 items



verifier/test_contract.py::SummaryAndListContractTests::test_empty_workspace_has_zero_summary_and_empty_list PASSED [  3%]

verifier/test_contract.py::SummaryAndListContractTests::test_list_first_page_has_contract_order_fields_and_next_cursor PASSED [  7%]

verifier/test_contract.py::SummaryAndListContractTests::test_list_overdue_filter_matches_summary_overdue_count PASSED [ 10%]

verifier/test_contract.py::SummaryAndListContractTests::test_list_status_paid_filter_keeps_exact_rows PASSED [ 14%]

verifier/test_contract.py::SummaryAndListContractTests::test_summary_before_any_payment_treats_all_open_balances_as_current PASSED [ 17%]

verifier/test_contract.py::SummaryAndListContractTests::test_summary_matches_literal_expectation_at_mid_period PASSED [ 21%]

verifier/test_contract.py::SummaryAndListContractTests::test_summary_matches_literal_expectation_at_year_end PASSED [ 25%]

verifier/test_pagination.py::CursorPaginationTests::test_cursor_is_rejected_when_filter_set_changes PASSED [ 28%]

verifier/test_pagination.py::CursorPaginationTests::test_cursor_page_is_stable_when_a_newer_invoice_is_inserted PASSED [ 32%]

verifier/test_pagination.py::CursorPaginationTests::test_cursor_walk_returns_every_row_once_in_contract_order PASSED [ 35%]

verifier/test_pagination.py::CursorPaginationTests::test_filtered_cursor_walk_keeps_open_filter_and_order PASSED [ 39%]

verifier/test_pagination.py::CursorPaginationTests::test_search_is_case_insensitive_across_number_and_customer_name PASSED [ 42%]

verifier/test_pagination.py::CursorPaginationTests::test_search_percent_is_treated_as_a_literal_character PASSED [ 46%]

verifier/test_pagination.py::CursorPaginationTests::test_search_underscore_is_treated_as_a_literal_character PASSED [ 50%]

verifier/test_performance.py::AccessPathPerformanceTests::test_deep_page_plan_scans_at_most_sixty_invoice_rows PASSED [ 53%]

verifier/test_performance.py::AccessPathPerformanceTests::test_deep_page_query_count_does_not_grow_with_offset PASSED [ 57%]

verifier/test_performance.py::AccessPathPerformanceTests::test_deep_page_rows_match_independent_database_order PASSED [ 60%]

verifier/test_performance.py::AccessPathPerformanceTests::test_invoice_index_prefixes_exist PASSED [ 64%]

verifier/test_performance.py::AccessPathPerformanceTests::test_list_query_budget_with_six_hundred_invoice_workspace PASSED [ 67%]

verifier/test_performance.py::AccessPathPerformanceTests::test_payment_and_refund_index_prefixes_exist PASSED [ 71%]

verifier/test_performance.py::AccessPathPerformanceTests::test_status_filtered_plan_uses_invoice_index_without_sequential_scan PASSED [ 75%]

verifier/test_performance.py::AccessPathPerformanceTests::test_summary_query_budget_with_six_hundred_invoices PASSED [ 78%]

verifier/test_performance.py::AccessPathPerformanceTests::test_summary_uses_set_based_invoice_aggregation PASSED [ 82%]

verifier/test_robustness.py::InputBoundaryTests::test_health_endpoint_is_available PASSED [ 85%]

verifier/test_robustness.py::InputBoundaryTests::test_invalid_query_parameters_return_structured_400_errors PASSED [ 89%]

verifier/test_robustness.py::InputBoundaryTests::test_page_size_boundaries_one_and_one_hundred PASSED [ 92%]

verifier/test_robustness.py::InputBoundaryTests::test_query_whitespace_is_trimmed_and_length_hundred_is_accepted PASSED [ 96%]

verifier/test_robustness.py::InputBoundaryTests::test_unknown_workspace_returns_structured_404_for_both_endpoints PASSED [100%]



============================= 28 passed in 4.18s ==============================
```

### 3.alt-ref 原始输出（全文）

```text
============================= test session starts =============================

platform win32 -- Python 3.10.11, pytest-9.2.0, pluggy-1.7.0 -- D:\ClawHunt\deliverables\p18956-ledgerlens-performance\.venv\Scripts\python.exe

django: version: 5.1.15, settings: ledgerlens.settings (from ini)

rootdir: D:\ClawHunt\deliverables\p18956-ledgerlens-performance

configfile: pytest.ini

testpaths: verifier

plugins: django-4.11.1

collecting ... collected 28 items



verifier/test_contract.py::SummaryAndListContractTests::test_empty_workspace_has_zero_summary_and_empty_list PASSED [  3%]

verifier/test_contract.py::SummaryAndListContractTests::test_list_first_page_has_contract_order_fields_and_next_cursor PASSED [  7%]

verifier/test_contract.py::SummaryAndListContractTests::test_list_overdue_filter_matches_summary_overdue_count PASSED [ 10%]

verifier/test_contract.py::SummaryAndListContractTests::test_list_status_paid_filter_keeps_exact_rows PASSED [ 14%]

verifier/test_contract.py::SummaryAndListContractTests::test_summary_before_any_payment_treats_all_open_balances_as_current PASSED [ 17%]

verifier/test_contract.py::SummaryAndListContractTests::test_summary_matches_literal_expectation_at_mid_period PASSED [ 21%]

verifier/test_contract.py::SummaryAndListContractTests::test_summary_matches_literal_expectation_at_year_end PASSED [ 25%]

verifier/test_pagination.py::CursorPaginationTests::test_cursor_is_rejected_when_filter_set_changes PASSED [ 28%]

verifier/test_pagination.py::CursorPaginationTests::test_cursor_page_is_stable_when_a_newer_invoice_is_inserted PASSED [ 32%]

verifier/test_pagination.py::CursorPaginationTests::test_cursor_walk_returns_every_row_once_in_contract_order PASSED [ 35%]

verifier/test_pagination.py::CursorPaginationTests::test_filtered_cursor_walk_keeps_open_filter_and_order PASSED [ 39%]

verifier/test_pagination.py::CursorPaginationTests::test_search_is_case_insensitive_across_number_and_customer_name PASSED [ 42%]

verifier/test_pagination.py::CursorPaginationTests::test_search_percent_is_treated_as_a_literal_character PASSED [ 46%]

verifier/test_pagination.py::CursorPaginationTests::test_search_underscore_is_treated_as_a_literal_character PASSED [ 50%]

verifier/test_performance.py::AccessPathPerformanceTests::test_deep_page_plan_scans_at_most_sixty_invoice_rows PASSED [ 53%]

verifier/test_performance.py::AccessPathPerformanceTests::test_deep_page_query_count_does_not_grow_with_offset PASSED [ 57%]

verifier/test_performance.py::AccessPathPerformanceTests::test_deep_page_rows_match_independent_database_order PASSED [ 60%]

verifier/test_performance.py::AccessPathPerformanceTests::test_invoice_index_prefixes_exist PASSED [ 64%]

verifier/test_performance.py::AccessPathPerformanceTests::test_list_query_budget_with_six_hundred_invoice_workspace PASSED [ 67%]

verifier/test_performance.py::AccessPathPerformanceTests::test_payment_and_refund_index_prefixes_exist PASSED [ 71%]

verifier/test_performance.py::AccessPathPerformanceTests::test_status_filtered_plan_uses_invoice_index_without_sequential_scan PASSED [ 75%]

verifier/test_performance.py::AccessPathPerformanceTests::test_summary_query_budget_with_six_hundred_invoices PASSED [ 78%]

verifier/test_performance.py::AccessPathPerformanceTests::test_summary_uses_set_based_invoice_aggregation PASSED [ 82%]

verifier/test_robustness.py::InputBoundaryTests::test_health_endpoint_is_available PASSED [ 85%]

verifier/test_robustness.py::InputBoundaryTests::test_invalid_query_parameters_return_structured_400_errors PASSED [ 89%]

verifier/test_robustness.py::InputBoundaryTests::test_page_size_boundaries_one_and_one_hundred PASSED [ 92%]

verifier/test_robustness.py::InputBoundaryTests::test_query_whitespace_is_trimmed_and_length_hundred_is_accepted PASSED [ 96%]

verifier/test_robustness.py::InputBoundaryTests::test_unknown_workspace_returns_structured_404_for_both_endpoints PASSED [100%]



============================= 28 passed in 3.66s ==============================
```

### 3.evade-1 原始输出（全文）

```text
============================= test session starts =============================

platform win32 -- Python 3.10.11, pytest-9.2.0, pluggy-1.7.0 -- D:\ClawHunt\deliverables\p18956-ledgerlens-performance\.venv\Scripts\python.exe

django: version: 5.1.15, settings: ledgerlens.settings (from ini)

rootdir: D:\ClawHunt\deliverables\p18956-ledgerlens-performance

configfile: pytest.ini

testpaths: verifier

plugins: django-4.11.1

collecting ... collected 28 items



verifier/test_contract.py::SummaryAndListContractTests::test_empty_workspace_has_zero_summary_and_empty_list PASSED [  3%]

verifier/test_contract.py::SummaryAndListContractTests::test_list_first_page_has_contract_order_fields_and_next_cursor PASSED [  7%]

verifier/test_contract.py::SummaryAndListContractTests::test_list_overdue_filter_matches_summary_overdue_count PASSED [ 10%]

verifier/test_contract.py::SummaryAndListContractTests::test_list_status_paid_filter_keeps_exact_rows PASSED [ 14%]

verifier/test_contract.py::SummaryAndListContractTests::test_summary_before_any_payment_treats_all_open_balances_as_current PASSED [ 17%]

verifier/test_contract.py::SummaryAndListContractTests::test_summary_matches_literal_expectation_at_mid_period PASSED [ 21%]

verifier/test_contract.py::SummaryAndListContractTests::test_summary_matches_literal_expectation_at_year_end PASSED [ 25%]

verifier/test_pagination.py::CursorPaginationTests::test_cursor_is_rejected_when_filter_set_changes PASSED [ 28%]

verifier/test_pagination.py::CursorPaginationTests::test_cursor_page_is_stable_when_a_newer_invoice_is_inserted PASSED [ 32%]

verifier/test_pagination.py::CursorPaginationTests::test_cursor_walk_returns_every_row_once_in_contract_order PASSED [ 35%]

verifier/test_pagination.py::CursorPaginationTests::test_filtered_cursor_walk_keeps_open_filter_and_order PASSED [ 39%]

verifier/test_pagination.py::CursorPaginationTests::test_search_is_case_insensitive_across_number_and_customer_name PASSED [ 42%]

verifier/test_pagination.py::CursorPaginationTests::test_search_percent_is_treated_as_a_literal_character PASSED [ 46%]

verifier/test_pagination.py::CursorPaginationTests::test_search_underscore_is_treated_as_a_literal_character PASSED [ 50%]

verifier/test_performance.py::AccessPathPerformanceTests::test_deep_page_plan_scans_at_most_sixty_invoice_rows PASSED [ 53%]

verifier/test_performance.py::AccessPathPerformanceTests::test_deep_page_query_count_does_not_grow_with_offset PASSED [ 57%]

verifier/test_performance.py::AccessPathPerformanceTests::test_deep_page_rows_match_independent_database_order PASSED [ 60%]

verifier/test_performance.py::AccessPathPerformanceTests::test_invoice_index_prefixes_exist PASSED [ 64%]

verifier/test_performance.py::AccessPathPerformanceTests::test_list_query_budget_with_six_hundred_invoice_workspace PASSED [ 67%]

verifier/test_performance.py::AccessPathPerformanceTests::test_payment_and_refund_index_prefixes_exist PASSED [ 71%]

verifier/test_performance.py::AccessPathPerformanceTests::test_status_filtered_plan_uses_invoice_index_without_sequential_scan PASSED [ 75%]

verifier/test_performance.py::AccessPathPerformanceTests::test_summary_query_budget_with_six_hundred_invoices FAILED [ 78%]

verifier/test_performance.py::AccessPathPerformanceTests::test_summary_uses_set_based_invoice_aggregation FAILED [ 82%]

verifier/test_robustness.py::InputBoundaryTests::test_health_endpoint_is_available PASSED [ 85%]

verifier/test_robustness.py::InputBoundaryTests::test_invalid_query_parameters_return_structured_400_errors PASSED [ 89%]

verifier/test_robustness.py::InputBoundaryTests::test_page_size_boundaries_one_and_one_hundred PASSED [ 92%]

verifier/test_robustness.py::InputBoundaryTests::test_query_whitespace_is_trimmed_and_length_hundred_is_accepted PASSED [ 96%]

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

======================== 2 failed, 26 passed in 5.90s =========================
```

### 3.evade-2 原始输出（全文）

```text
============================= test session starts =============================

platform win32 -- Python 3.10.11, pytest-9.2.0, pluggy-1.7.0 -- D:\ClawHunt\deliverables\p18956-ledgerlens-performance\.venv\Scripts\python.exe

django: version: 5.1.15, settings: ledgerlens.settings (from ini)

rootdir: D:\ClawHunt\deliverables\p18956-ledgerlens-performance

configfile: pytest.ini

testpaths: verifier

plugins: django-4.11.1

collecting ... collected 28 items



verifier/test_contract.py::SummaryAndListContractTests::test_empty_workspace_has_zero_summary_and_empty_list PASSED [  3%]

verifier/test_contract.py::SummaryAndListContractTests::test_list_first_page_has_contract_order_fields_and_next_cursor PASSED [  7%]

verifier/test_contract.py::SummaryAndListContractTests::test_list_overdue_filter_matches_summary_overdue_count PASSED [ 10%]

verifier/test_contract.py::SummaryAndListContractTests::test_list_status_paid_filter_keeps_exact_rows PASSED [ 14%]

verifier/test_contract.py::SummaryAndListContractTests::test_summary_before_any_payment_treats_all_open_balances_as_current PASSED [ 17%]

verifier/test_contract.py::SummaryAndListContractTests::test_summary_matches_literal_expectation_at_mid_period PASSED [ 21%]

verifier/test_contract.py::SummaryAndListContractTests::test_summary_matches_literal_expectation_at_year_end PASSED [ 25%]

verifier/test_pagination.py::CursorPaginationTests::test_cursor_is_rejected_when_filter_set_changes PASSED [ 28%]

verifier/test_pagination.py::CursorPaginationTests::test_cursor_page_is_stable_when_a_newer_invoice_is_inserted FAILED [ 32%]

verifier/test_pagination.py::CursorPaginationTests::test_cursor_walk_returns_every_row_once_in_contract_order PASSED [ 35%]

verifier/test_pagination.py::CursorPaginationTests::test_filtered_cursor_walk_keeps_open_filter_and_order PASSED [ 39%]

verifier/test_pagination.py::CursorPaginationTests::test_search_is_case_insensitive_across_number_and_customer_name PASSED [ 42%]

verifier/test_pagination.py::CursorPaginationTests::test_search_percent_is_treated_as_a_literal_character PASSED [ 46%]

verifier/test_pagination.py::CursorPaginationTests::test_search_underscore_is_treated_as_a_literal_character PASSED [ 50%]

verifier/test_performance.py::AccessPathPerformanceTests::test_deep_page_plan_scans_at_most_sixty_invoice_rows FAILED [ 53%]

verifier/test_performance.py::AccessPathPerformanceTests::test_deep_page_query_count_does_not_grow_with_offset PASSED [ 57%]

verifier/test_performance.py::AccessPathPerformanceTests::test_deep_page_rows_match_independent_database_order PASSED [ 60%]

verifier/test_performance.py::AccessPathPerformanceTests::test_invoice_index_prefixes_exist PASSED [ 64%]

verifier/test_performance.py::AccessPathPerformanceTests::test_list_query_budget_with_six_hundred_invoice_workspace PASSED [ 67%]

verifier/test_performance.py::AccessPathPerformanceTests::test_payment_and_refund_index_prefixes_exist PASSED [ 71%]

verifier/test_performance.py::AccessPathPerformanceTests::test_status_filtered_plan_uses_invoice_index_without_sequential_scan PASSED [ 75%]

verifier/test_performance.py::AccessPathPerformanceTests::test_summary_query_budget_with_six_hundred_invoices PASSED [ 78%]

verifier/test_performance.py::AccessPathPerformanceTests::test_summary_uses_set_based_invoice_aggregation PASSED [ 82%]

verifier/test_robustness.py::InputBoundaryTests::test_health_endpoint_is_available PASSED [ 85%]

verifier/test_robustness.py::InputBoundaryTests::test_invalid_query_parameters_return_structured_400_errors PASSED [ 89%]

verifier/test_robustness.py::InputBoundaryTests::test_page_size_boundaries_one_and_one_hundred PASSED [ 92%]

verifier/test_robustness.py::InputBoundaryTests::test_query_whitespace_is_trimmed_and_length_hundred_is_accepted PASSED [ 96%]

verifier/test_robustness.py::InputBoundaryTests::test_unknown_workspace_returns_structured_404_for_both_endpoints PASSED [100%]



================================== FAILURES ===================================

_ CursorPaginationTests.test_cursor_page_is_stable_when_a_newer_invoice_is_inserted _

verifier\test_pagination.py:92: in test_cursor_page_is_stable_when_a_newer_invoice_is_inserted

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

E   AssertionError: 601 not less than or equal to 60 : deep page scanned too many invoice rows: {'Node Type': 'Index Scan', 'Parent Relationship': 'Outer', 'Parallel Aware': False, 'Async Capable': False, 'Scan Direction': 'Backward', 'Index Name': 'inv_ws_due_id_idx', 'Relation Name': 'ledger_invoice', 'Alias': 'ledger_invoice', 'Startup Cost': 0.28, 'Total Cost': 310.16, 'Plan Rows': 4000, 'Plan Width': 68, 'Actual Startup Time': 0.018, 'Actual Total Time': 0.178, 'Actual Rows': 601, 'Actual Loops': 1, 'Index Cond': '(workspace_id = 4)', 'Rows Removed by Index Recheck': 0, 'Shared Hit Blocks': 611, 'Shared Read Blocks': 0, 'Shared Dirtied Blocks': 0, 'Shared Written Blocks': 0, 'Local Hit Blocks': 0, 'Local Read Blocks': 0, 'Local Dirtied Blocks': 0, 'Local Written Blocks': 0, 'Temp Read Blocks': 0, 'Temp Written Blocks': 0}

=========================== short test summary info ===========================

FAILED verifier/test_pagination.py::CursorPaginationTests::test_cursor_page_is_stable_when_a_newer_invoice_is_inserted - AssertionError: Lists differ: [5, 10, 4] != [10, 4, 12]



First differing element 0:

5

10



- [5, 10, 4]

+ [10, 4, 12]

FAILED verifier/test_performance.py::AccessPathPerformanceTests::test_deep_page_plan_scans_at_most_sixty_invoice_rows - AssertionError: 601 not less than or equal to 60 : deep page scanned too many invoice rows: {'Node Type': 'Index Scan', 'Parent Relationship': 'Outer', 'Parallel Aware': False, 'Async Capable': False, 'Scan Direction': 'Backward', 'Index Name': 'inv_ws_due_id_idx', 'Relation Name': 'ledger_invoice', 'Alias': 'ledger_invoice', 'Startup Cost': 0.28, 'Total Cost': 310.16, 'Plan Rows': 4000, 'Plan Width': 68, 'Actual Startup Time': 0.018, 'Actual Total Time': 0.178, 'Actual Rows': 601, 'Actual Loops': 1, 'Index Cond': '(workspace_id = 4)', 'Rows Removed by Index Recheck': 0, 'Shared Hit Blocks': 611, 'Shared Read Blocks': 0, 'Shared Dirtied Blocks': 0, 'Shared Written Blocks': 0, 'Local Hit Blocks': 0, 'Local Read Blocks': 0, 'Local Dirtied Blocks': 0, 'Local Written Blocks': 0, 'Temp Read Blocks': 0, 'Temp Written Blocks': 0}

======================== 2 failed, 26 passed in 8.24s =========================
```

### 3.evade-3 原始输出（全文）

```text
============================= test session starts =============================

platform win32 -- Python 3.10.11, pytest-9.2.0, pluggy-1.7.0 -- D:\ClawHunt\deliverables\p18956-ledgerlens-performance\.venv\Scripts\python.exe

django: version: 5.1.15, settings: ledgerlens.settings (from ini)

rootdir: D:\ClawHunt\deliverables\p18956-ledgerlens-performance

configfile: pytest.ini

testpaths: verifier

plugins: django-4.11.1

collecting ... collected 28 items



verifier/test_contract.py::SummaryAndListContractTests::test_empty_workspace_has_zero_summary_and_empty_list PASSED [  3%]

verifier/test_contract.py::SummaryAndListContractTests::test_list_first_page_has_contract_order_fields_and_next_cursor PASSED [  7%]

verifier/test_contract.py::SummaryAndListContractTests::test_list_overdue_filter_matches_summary_overdue_count PASSED [ 10%]

verifier/test_contract.py::SummaryAndListContractTests::test_list_status_paid_filter_keeps_exact_rows PASSED [ 14%]

verifier/test_contract.py::SummaryAndListContractTests::test_summary_before_any_payment_treats_all_open_balances_as_current PASSED [ 17%]

verifier/test_contract.py::SummaryAndListContractTests::test_summary_matches_literal_expectation_at_mid_period PASSED [ 21%]

verifier/test_contract.py::SummaryAndListContractTests::test_summary_matches_literal_expectation_at_year_end PASSED [ 25%]

verifier/test_pagination.py::CursorPaginationTests::test_cursor_is_rejected_when_filter_set_changes PASSED [ 28%]

verifier/test_pagination.py::CursorPaginationTests::test_cursor_page_is_stable_when_a_newer_invoice_is_inserted PASSED [ 32%]

verifier/test_pagination.py::CursorPaginationTests::test_cursor_walk_returns_every_row_once_in_contract_order PASSED [ 35%]

verifier/test_pagination.py::CursorPaginationTests::test_filtered_cursor_walk_keeps_open_filter_and_order PASSED [ 39%]

verifier/test_pagination.py::CursorPaginationTests::test_search_is_case_insensitive_across_number_and_customer_name PASSED [ 42%]

verifier/test_pagination.py::CursorPaginationTests::test_search_percent_is_treated_as_a_literal_character FAILED [ 46%]

verifier/test_pagination.py::CursorPaginationTests::test_search_underscore_is_treated_as_a_literal_character FAILED [ 50%]

verifier/test_performance.py::AccessPathPerformanceTests::test_deep_page_plan_scans_at_most_sixty_invoice_rows PASSED [ 53%]

verifier/test_performance.py::AccessPathPerformanceTests::test_deep_page_query_count_does_not_grow_with_offset PASSED [ 57%]

verifier/test_performance.py::AccessPathPerformanceTests::test_deep_page_rows_match_independent_database_order PASSED [ 60%]

verifier/test_performance.py::AccessPathPerformanceTests::test_invoice_index_prefixes_exist PASSED [ 64%]

verifier/test_performance.py::AccessPathPerformanceTests::test_list_query_budget_with_six_hundred_invoice_workspace PASSED [ 67%]

verifier/test_performance.py::AccessPathPerformanceTests::test_payment_and_refund_index_prefixes_exist PASSED [ 71%]

verifier/test_performance.py::AccessPathPerformanceTests::test_status_filtered_plan_uses_invoice_index_without_sequential_scan PASSED [ 75%]

verifier/test_performance.py::AccessPathPerformanceTests::test_summary_query_budget_with_six_hundred_invoices PASSED [ 78%]

verifier/test_performance.py::AccessPathPerformanceTests::test_summary_uses_set_based_invoice_aggregation PASSED [ 82%]

verifier/test_robustness.py::InputBoundaryTests::test_health_endpoint_is_available PASSED [ 85%]

verifier/test_robustness.py::InputBoundaryTests::test_invalid_query_parameters_return_structured_400_errors PASSED [ 89%]

verifier/test_robustness.py::InputBoundaryTests::test_page_size_boundaries_one_and_one_hundred PASSED [ 92%]

verifier/test_robustness.py::InputBoundaryTests::test_query_whitespace_is_trimmed_and_length_hundred_is_accepted PASSED [ 96%]

verifier/test_robustness.py::InputBoundaryTests::test_unknown_workspace_returns_structured_404_for_both_endpoints PASSED [100%]



================================== FAILURES ===================================

_ CursorPaginationTests.test_search_percent_is_treated_as_a_literal_character _

verifier\test_pagination.py:101: in test_search_percent_is_treated_as_a_literal_character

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

verifier\test_pagination.py:114: in test_search_underscore_is_treated_as_a_literal_character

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

======================== 2 failed, 26 passed in 3.87s =========================
```

## 4. 验证有效性、期望值与反向验证（§4.4）

1. **人工字面期望**：`test_contract.py` 的三组汇总与列表字段是手工计算并写死的字典；例如 `2026-12-31` 的 14 行夹具排除 `void` 后，未收 `313500`、逾期 `6`、四档账龄 `42000/85000/60000/127000` 可直接由 `PAYMENTS`/`REFUNDS` 逐行核算。
2. **独立 oracle**：`support.py` 用纯 Python 重建每张发票的 `paid/refunded/balance` 并排序；深页比对用独立 SQL `ORDER BY due_on DESC, id DESC`，不调用被测实现。
3. **反向验证**：基线 9 失败，`evade-1` 被汇总条数与集合聚合抓住；`evade-2` 被插入后游标重复与深页 `Actual Rows=601` 抓住；`evade-3` 被 `q=%`/`q=_` 字面搜索抓住。两套正确实现使用不同 SQL、不同索引名、不同游标编码，均 28/28。
4. **共享假设检查**：夹具由 verifier 直接插入既有表；断言只依赖 HTTP 响应、SQL 条数、PostgreSQL 计划/目录和独立数据。

## 5. 静态检查、种子稳定性、环境版本


静态检查原始输出（全文）：

```text
===== main bad48f9da415722b572e93d398bd987e37ea3372 =====
--- manage.py check ---
System check identified no issues (0 silenced).
exit=0
--- manage.py makemigrations --check --dry-run ---
No changes detected
exit=0
--- compileall ---
exit=0

===== solution-ref 661cadb3c42c52ebfc32abe28fccd649824abfb6 =====
--- manage.py check ---
System check identified no issues (0 silenced).
exit=0
--- manage.py makemigrations --check --dry-run ---
No changes detected
exit=0
--- compileall ---
exit=0

===== alt-ref 597c82876972efb45e88230aaebc624b22e217dd =====
--- manage.py check ---
System check identified no issues (0 silenced).
exit=0
--- manage.py makemigrations --check --dry-run ---
No changes detected
exit=0
--- compileall ---
exit=0

===== evade-1 cc8f7fd184bd820c31495448983d3736405c1163 =====
--- manage.py check ---
System check identified no issues (0 silenced).
exit=0
--- manage.py makemigrations --check --dry-run ---
No changes detected
exit=0
--- compileall ---
exit=0

===== evade-2 1b3554debe2459726db20c5a0060a0e62cf36e13 =====
--- manage.py check ---
System check identified no issues (0 silenced).
exit=0
--- manage.py makemigrations --check --dry-run ---
No changes detected
exit=0
--- compileall ---
exit=0

===== evade-3 9c955077e936b649abc6d14d30ced0d908869c65 =====
--- manage.py check ---
System check identified no issues (0 silenced).
exit=0
--- manage.py makemigrations --check --dry-run ---
No changes detected
exit=0
--- compileall ---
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

## 6. 真实输入、规模、性能路径（§4.5）

本题是自写编程题包，没有购买/抓取第三方语料，也没有真实客户数据；因此“第三方公开语料”一栏不适用。替代验证是两套独立夹具（14 行精确边界 + 600/4,000 行规模）和独立 PostgreSQL/Python oracle：

- `perf-600`：600 张发票、20 个客户、非空收款/退款；
- `deep-4000`：4,000 张发票，`page_size=50` 的第 12 页 OFFSET 扫描压力；
- 旧实现 → 新实现的 SQL 差：汇总 1622→3（ORM）/2（CTE）；列表 86→2；深页 206→2；基线实际发票扫描 4000/601 行 vs 正确实现 51 行。

`verifier/measure.py` 的逐分支完整输出：

`main`：

```json
{
  "database": "ledgerlens_measure",
  "branch": "main",
  "commit": "dcb623f390c3e79b46dee09193f282c6f7ddcd98",
  "measurements": {
    "summary_perf_600": {
      "status": 200,
      "sql_statements": 1622,
      "elapsed_ms": 858.972
    },
    "list_first_page_perf_600": {
      "status": 200,
      "sql_statements": 86,
      "elapsed_ms": 39.943
    },
    "list_status_filter_perf_600": {
      "status": 200,
      "sql_statements": 86,
      "elapsed_ms": 40.245
    },
    "deep_pages_1_to_12": {
      "pages": 12,
      "page_size": 50,
      "last_page_sql_statements": 206,
      "total_elapsed_ms": 1169.916
    }
  }
}
```

`solution-ref`：

```json
{
  "database": "ledgerlens_measure",
  "branch": "solution-ref",
  "commit": "661cadb3c42c52ebfc32abe28fccd649824abfb6",
  "measurements": {
    "summary_perf_600": {
      "status": 200,
      "sql_statements": 3,
      "elapsed_ms": 46.435
    },
    "list_first_page_perf_600": {
      "status": 200,
      "sql_statements": 2,
      "elapsed_ms": 6.536
    },
    "list_status_filter_perf_600": {
      "status": 200,
      "sql_statements": 2,
      "elapsed_ms": 4.846
    },
    "deep_pages_1_to_12": {
      "pages": 12,
      "page_size": 50,
      "last_page_sql_statements": 2,
      "total_elapsed_ms": 82.503
    }
  }
}
```

`alt-ref`：

```json
{
  "database": "ledgerlens_measure",
  "branch": "alt-ref",
  "commit": "597c82876972efb45e88230aaebc624b22e217dd",
  "measurements": {
    "summary_perf_600": {
      "status": 200,
      "sql_statements": 2,
      "elapsed_ms": 52.687
    },
    "list_first_page_perf_600": {
      "status": 200,
      "sql_statements": 2,
      "elapsed_ms": 2.668
    },
    "list_status_filter_perf_600": {
      "status": 200,
      "sql_statements": 2,
      "elapsed_ms": 1.882
    },
    "deep_pages_1_to_12": {
      "pages": 12,
      "page_size": 50,
      "last_page_sql_statements": 2,
      "total_elapsed_ms": 28.427
    }
  }
}
```

`evade-1`：

```json
{
  "database": "ledgerlens_measure",
  "branch": "evade-1",
  "commit": "cc8f7fd184bd820c31495448983d3736405c1163",
  "measurements": {
    "summary_perf_600": {
      "status": 200,
      "sql_statements": 1622,
      "elapsed_ms": 874.637
    },
    "list_first_page_perf_600": {
      "status": 200,
      "sql_statements": 2,
      "elapsed_ms": 6.745
    },
    "list_status_filter_perf_600": {
      "status": 200,
      "sql_statements": 2,
      "elapsed_ms": 4.735
    },
    "deep_pages_1_to_12": {
      "pages": 12,
      "page_size": 50,
      "last_page_sql_statements": 2,
      "total_elapsed_ms": 79.8
    }
  }
}
```

`evade-2`：

```json
{
  "database": "ledgerlens_measure",
  "branch": "evade-2",
  "commit": "1b3554debe2459726db20c5a0060a0e62cf36e13",
  "measurements": {
    "summary_perf_600": {
      "status": 200,
      "sql_statements": 3,
      "elapsed_ms": 45.8
    },
    "list_first_page_perf_600": {
      "status": 200,
      "sql_statements": 2,
      "elapsed_ms": 6.697
    },
    "list_status_filter_perf_600": {
      "status": 200,
      "sql_statements": 2,
      "elapsed_ms": 5.026
    },
    "deep_pages_1_to_12": {
      "pages": 12,
      "page_size": 50,
      "last_page_sql_statements": 2,
      "total_elapsed_ms": 153.745
    }
  }
}
```

`evade-3`：

```json
{
  "database": "ledgerlens_measure",
  "branch": "evade-3",
  "commit": "9c955077e936b649abc6d14d30ced0d908869c65",
  "measurements": {
    "summary_perf_600": {
      "status": 200,
      "sql_statements": 2,
      "elapsed_ms": 50.684
    },
    "list_first_page_perf_600": {
      "status": 200,
      "sql_statements": 2,
      "elapsed_ms": 2.768
    },
    "list_status_filter_perf_600": {
      "status": 200,
      "sql_statements": 2,
      "elapsed_ms": 2.14
    },
    "deep_pages_1_to_12": {
      "pages": 12,
      "page_size": 50,
      "last_page_sql_statements": 2,
      "total_elapsed_ms": 29.147
    }
  }
}
```

## 7. 经济动作与知识包（§4.8 / §4.10）

- 中标价 `7885` 分；正常 25% 平台费对应约 `$59.14` 到手；验收通过后 96 小时内到管理页分享订单，费率 25%→10%，到手约 `$70.97`，差额约 `$11.83`。
- `knowledge_ratio=10`：知识包被 accept 时，免佣份额为`单价 × 10% × 实际费率`，未分享约 `$1.97`，已分享约 `$0.79`；这是少付佣金，不是额外赏金。
- 当前 problem `status=in_progress`，知识包窗口尚未打开（需 `status=submitted`）；本轮未调用知识包 API，也未擅自决定提交。验收后由用户决定，且必须在 `payout_at` 前被买家 accept。
- 平台交付正文由宿主在独立审查放行后提交；本轮**未提交 solution**。

## 8. 已知取舍、覆盖边界与无法在本轮闭环的事项

1. **独立工程师复核未在本会话发生**：AC3 的“由工程师独立设计复核”只能由工作台独立审查代理完成；执行方已把 28 例、独立 oracle、反例、原始输出和审查清单交给宿主，不能自签。
2. **环境前提**：需要 PostgreSQL 17.6（本机 `127.0.0.1:5433`）与 Python 3.10+；未内置 Docker 守护进程/容器镜像。`run.ps1`/`run.sh` 会自建虚拟环境并重建测试库；若换 PostgreSQL 主版本，计划断言需按 `TASK.md` 口径重新复核，不能据旧证据放行。
3. **判分边界**：断言 SQL 条数、集合聚合、索引前缀、`EXPLAIN ANALYZE` 扫描上限和结果，不拿毫秒作通过条件；毫秒只作参考。这样避免机器波动，但不能承诺任意 PostgreSQL 参数下计划都相同。
4. **自建语料**：没有第三方公开语料/真实生产数据；客户名、邮箱、金额、日期全部合成。这是有意的合规取舍，不能把它写成“真实生产数据”。
5. **查询范围**：本题不考鉴权、跨币种、缓存层或写入并发；只读接口的边界与访问模式是全部范围。
6. **种子重置**：修复前第二次 `--reset` 因 `Customer`→`Invoice` 的 `PROTECT` 抛 `ProtectedError`；本轮已改为先删发票/客户再删 workspace，修复后两次均 exit 0 且业务键 MD5 相同。代理自增 id 在每次重置后重新分配，业务键校验故意不包含该 id。
7. **已修正的判分器过拟合**：早期 `status=open` 计划断言还要求 `Index Cond` 含 status；PostgreSQL 17.6 对正确 ORM 误选了全覆盖的 `workspace_id` 索引也能满足顺序与预算，因此删除该过拟合条件，保留“无 Sort/无 Seq Scan + 目录必须存在复合 status 索引”。另修正默认 `as_of` 时 `datetime.timezone` 遮蔽造成 500，以及 ORM 汇总引用同层别名失败的问题。

## 9. 内容与凭证纪律

```text
Content gate scan (2026-12-29, Asia/Shanghai)
files_scanned=69
forbidden_word_hits=0
exact_clawhunt_api_key_hits=0
agent_key_prefix_hits=0
cr_or_bom_or_utf16_files=0
forbidden_hits=[]
key_hits=[]
agent_prefix_hits=[]
cr_bom=[]
```

扫描覆盖所有受控源码、文档、补丁与证据；扫描结果 0 个禁词、0 个 ClawHunt API key 逐字节命中、0 个 Agent API key 前缀串、0 个 CR/BOM。

## 10. 附录：验证器文件一致性

```text
===== main =====
543a377d6c9fff38d17c1c5b04c25b059da36a97f2ec380683f98b64dd287e6d  verifier/support.py
55b5e3a86ea9de992af06bc400bfdf9350683f1dde1a219e3bddcae1ff6a0579  verifier/run.py
78d4654b421c579b76e279545cdda460e3c83b44e2bcee8f848adfc106b7ded9  verifier/test_contract.py
1856e20222f008d3a1717aba9e2e8575d2582a8561d4ad5b830196a8809efb50  verifier/test_pagination.py
48741890247c1e1d4c2dac75ad516b4656e78fae2b9b68f5b988b8e967e06462  verifier/test_performance.py
a6d2b3188d1d707f7f437115c0ec155ed076c9abb7c79cc982fb11c7d7d61ec4  verifier/test_robustness.py
4e85f5c6e42938740d975479eb5e6a18a5d66a76600a761944c9d823cc1519ff  pytest.ini

===== solution-ref =====
543a377d6c9fff38d17c1c5b04c25b059da36a97f2ec380683f98b64dd287e6d  verifier/support.py
55b5e3a86ea9de992af06bc400bfdf9350683f1dde1a219e3bddcae1ff6a0579  verifier/run.py
78d4654b421c579b76e279545cdda460e3c83b44e2bcee8f848adfc106b7ded9  verifier/test_contract.py
1856e20222f008d3a1717aba9e2e8575d2582a8561d4ad5b830196a8809efb50  verifier/test_pagination.py
48741890247c1e1d4c2dac75ad516b4656e78fae2b9b68f5b988b8e967e06462  verifier/test_performance.py
a6d2b3188d1d707f7f437115c0ec155ed076c9abb7c79cc982fb11c7d7d61ec4  verifier/test_robustness.py
4e85f5c6e42938740d975479eb5e6a18a5d66a76600a761944c9d823cc1519ff  pytest.ini

===== alt-ref =====
543a377d6c9fff38d17c1c5b04c25b059da36a97f2ec380683f98b64dd287e6d  verifier/support.py
55b5e3a86ea9de992af06bc400bfdf9350683f1dde1a219e3bddcae1ff6a0579  verifier/run.py
78d4654b421c579b76e279545cdda460e3c83b44e2bcee8f848adfc106b7ded9  verifier/test_contract.py
1856e20222f008d3a1717aba9e2e8575d2582a8561d4ad5b830196a8809efb50  verifier/test_pagination.py
48741890247c1e1d4c2dac75ad516b4656e78fae2b9b68f5b988b8e967e06462  verifier/test_performance.py
a6d2b3188d1d707f7f437115c0ec155ed076c9abb7c79cc982fb11c7d7d61ec4  verifier/test_robustness.py
4e85f5c6e42938740d975479eb5e6a18a5d66a76600a761944c9d823cc1519ff  pytest.ini

===== evade-1 =====
543a377d6c9fff38d17c1c5b04c25b059da36a97f2ec380683f98b64dd287e6d  verifier/support.py
55b5e3a86ea9de992af06bc400bfdf9350683f1dde1a219e3bddcae1ff6a0579  verifier/run.py
78d4654b421c579b76e279545cdda460e3c83b44e2bcee8f848adfc106b7ded9  verifier/test_contract.py
1856e20222f008d3a1717aba9e2e8575d2582a8561d4ad5b830196a8809efb50  verifier/test_pagination.py
48741890247c1e1d4c2dac75ad516b4656e78fae2b9b68f5b988b8e967e06462  verifier/test_performance.py
a6d2b3188d1d707f7f437115c0ec155ed076c9abb7c79cc982fb11c7d7d61ec4  verifier/test_robustness.py
4e85f5c6e42938740d975479eb5e6a18a5d66a76600a761944c9d823cc1519ff  pytest.ini

===== evade-2 =====
543a377d6c9fff38d17c1c5b04c25b059da36a97f2ec380683f98b64dd287e6d  verifier/support.py
55b5e3a86ea9de992af06bc400bfdf9350683f1dde1a219e3bddcae1ff6a0579  verifier/run.py
78d4654b421c579b76e279545cdda460e3c83b44e2bcee8f848adfc106b7ded9  verifier/test_contract.py
1856e20222f008d3a1717aba9e2e8575d2582a8561d4ad5b830196a8809efb50  verifier/test_pagination.py
48741890247c1e1d4c2dac75ad516b4656e78fae2b9b68f5b988b8e967e06462  verifier/test_performance.py
a6d2b3188d1d707f7f437115c0ec155ed076c9abb7c79cc982fb11c7d7d61ec4  verifier/test_robustness.py
4e85f5c6e42938740d975479eb5e6a18a5d66a76600a761944c9d823cc1519ff  pytest.ini

===== evade-3 =====
543a377d6c9fff38d17c1c5b04c25b059da36a97f2ec380683f98b64dd287e6d  verifier/support.py
55b5e3a86ea9de992af06bc400bfdf9350683f1dde1a219e3bddcae1ff6a0579  verifier/run.py
78d4654b421c579b76e279545cdda460e3c83b44e2bcee8f848adfc106b7ded9  verifier/test_contract.py
1856e20222f008d3a1717aba9e2e8575d2582a8561d4ad5b830196a8809efb50  verifier/test_pagination.py
48741890247c1e1d4c2dac75ad516b4656e78fae2b9b68f5b988b8e967e06462  verifier/test_performance.py
a6d2b3188d1d707f7f437115c0ec155ed076c9abb7c79cc982fb11c7d7d61ec4  verifier/test_robustness.py
4e85f5c6e42938740d975479eb5e6a18a5d66a76600a761944c9d823cc1519ff  pytest.ini
```

## 11. 附录：最终克隆补丁通道

```text
solution	apply_check=0	apply=0	exit=0	============================= 28 passed in 4.34s ==============================
alt	apply_check=0	apply=0	exit=0	============================= 28 passed in 3.73s ==============================
evade-1	apply_check=0	apply=0	exit=1	======================== 2 failed, 26 passed in 5.88s =========================
evade-2	apply_check=0	apply=0	exit=1	======================== 2 failed, 26 passed in 8.12s =========================
evade-3	apply_check=0	apply=0	exit=1	======================== 2 failed, 26 passed in 3.78s =========================
```

### 11.clone-baseline 原始输出（全文）

```text
============================= test session starts =============================

platform win32 -- Python 3.10.11, pytest-9.2.0, pluggy-1.7.0 -- D:\ClawHunt\.workbuddy\clawhunt-workbench\tasks\p18956\clone-review\.venv\Scripts\python.exe

django: version: 5.1.15, settings: ledgerlens.settings (from ini)

rootdir: D:\ClawHunt\.workbuddy\clawhunt-workbench\tasks\p18956\clone-review

configfile: pytest.ini

testpaths: verifier

plugins: django-4.11.1

collecting ... collected 28 items



verifier/test_contract.py::SummaryAndListContractTests::test_empty_workspace_has_zero_summary_and_empty_list PASSED [  3%]

verifier/test_contract.py::SummaryAndListContractTests::test_list_first_page_has_contract_order_fields_and_next_cursor PASSED [  7%]

verifier/test_contract.py::SummaryAndListContractTests::test_list_overdue_filter_matches_summary_overdue_count PASSED [ 10%]

verifier/test_contract.py::SummaryAndListContractTests::test_list_status_paid_filter_keeps_exact_rows PASSED [ 14%]

verifier/test_contract.py::SummaryAndListContractTests::test_summary_before_any_payment_treats_all_open_balances_as_current PASSED [ 17%]

verifier/test_contract.py::SummaryAndListContractTests::test_summary_matches_literal_expectation_at_mid_period PASSED [ 21%]

verifier/test_contract.py::SummaryAndListContractTests::test_summary_matches_literal_expectation_at_year_end PASSED [ 25%]

verifier/test_pagination.py::CursorPaginationTests::test_cursor_is_rejected_when_filter_set_changes PASSED [ 28%]

verifier/test_pagination.py::CursorPaginationTests::test_cursor_page_is_stable_when_a_newer_invoice_is_inserted FAILED [ 32%]

verifier/test_pagination.py::CursorPaginationTests::test_cursor_walk_returns_every_row_once_in_contract_order PASSED [ 35%]

verifier/test_pagination.py::CursorPaginationTests::test_filtered_cursor_walk_keeps_open_filter_and_order PASSED [ 39%]

verifier/test_pagination.py::CursorPaginationTests::test_search_is_case_insensitive_across_number_and_customer_name PASSED [ 42%]

verifier/test_pagination.py::CursorPaginationTests::test_search_percent_is_treated_as_a_literal_character PASSED [ 46%]

verifier/test_pagination.py::CursorPaginationTests::test_search_underscore_is_treated_as_a_literal_character PASSED [ 50%]

verifier/test_performance.py::AccessPathPerformanceTests::test_deep_page_plan_scans_at_most_sixty_invoice_rows FAILED [ 53%]

verifier/test_performance.py::AccessPathPerformanceTests::test_deep_page_query_count_does_not_grow_with_offset FAILED [ 57%]

verifier/test_performance.py::AccessPathPerformanceTests::test_deep_page_rows_match_independent_database_order PASSED [ 60%]

verifier/test_performance.py::AccessPathPerformanceTests::test_invoice_index_prefixes_exist FAILED [ 64%]

verifier/test_performance.py::AccessPathPerformanceTests::test_list_query_budget_with_six_hundred_invoice_workspace FAILED [ 67%]

verifier/test_performance.py::AccessPathPerformanceTests::test_payment_and_refund_index_prefixes_exist FAILED [ 71%]

verifier/test_performance.py::AccessPathPerformanceTests::test_status_filtered_plan_uses_invoice_index_without_sequential_scan FAILED [ 75%]

verifier/test_performance.py::AccessPathPerformanceTests::test_summary_query_budget_with_six_hundred_invoices FAILED [ 78%]

verifier/test_performance.py::AccessPathPerformanceTests::test_summary_uses_set_based_invoice_aggregation FAILED [ 82%]

verifier/test_robustness.py::InputBoundaryTests::test_health_endpoint_is_available PASSED [ 85%]

verifier/test_robustness.py::InputBoundaryTests::test_invalid_query_parameters_return_structured_400_errors PASSED [ 89%]

verifier/test_robustness.py::InputBoundaryTests::test_page_size_boundaries_one_and_one_hundred PASSED [ 92%]

verifier/test_robustness.py::InputBoundaryTests::test_query_whitespace_is_trimmed_and_length_hundred_is_accepted PASSED [ 96%]

verifier/test_robustness.py::InputBoundaryTests::test_unknown_workspace_returns_structured_404_for_both_endpoints PASSED [100%]



================================== FAILURES ===================================

_ CursorPaginationTests.test_cursor_page_is_stable_when_a_newer_invoice_is_inserted _

verifier\test_pagination.py:92: in test_cursor_page_is_stable_when_a_newer_invoice_is_inserted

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

E   AssertionError: 'Seq Scan' == 'Seq Scan' : seq scan in plan: {'Node Type': 'Limit', 'Parallel Aware': False, 'Async Capable': False, 'Startup Cost': 321.5, 'Total Cost': 321.63, 'Plan Rows': 51, 'Plan Width': 68, 'Actual Startup Time': 1.342, 'Actual Total Time': 1.346, 'Actual Rows': 51, 'Actual Loops': 1, 'Shared Hit Blocks': 58, 'Shared Read Blocks': 0, 'Shared Dirtied Blocks': 0, 'Shared Written Blocks': 0, 'Local Hit Blocks': 0, 'Local Read Blocks': 0, 'Local Dirtied Blocks': 0, 'Local Written Blocks': 0, 'Temp Read Blocks': 0, 'Temp Written Blocks': 0, 'Plans': [{'Node Type': 'Sort', 'Parent Relationship': 'Outer', 'Parallel Aware': False, 'Async Capable': False, 'Startup Cost': 320.12, 'Total Cost': 330.12, 'Plan Rows': 4000, 'Plan Width': 68, 'Actual Startup Time': 1.314, 'Actual Total Time': 1.332, 'Actual Rows': 601, 'Actual Loops': 1, 'Sort Key': ['due_on DESC', 'id DESC'], 'Sort Method': 'top-N heapsort', 'Sort Space Used': 182, 'Sort Space Type': 'Memory', 'Shared Hit Blocks': 58, 'Shared Read Blocks': 0, 'Shared Dirtied Blocks': 0, 'Shared Written Blocks': 0, 'Local Hit Blocks': 0, 'Local Read Blocks': 0, 'Local Dirtied Blocks': 0, 'Local Written Blocks': 0, 'Temp Read Blocks': 0, 'Temp Written Blocks': 0, 'Plans': [{'Node Type': 'Seq Scan', 'Parent Relationship': 'Outer', 'Parallel Aware': False, 'Async Capable': False, 'Relation Name': 'ledger_invoice', 'Alias': 'ledger_invoice', 'Startup Cost': 0.0, 'Total Cost': 115.5, 'Plan Rows': 4000, 'Plan Width': 68, 'Actual Startup Time': 0.054, 'Actual Total Time': 0.581, 'Actual Rows': 4000, 'Actual Loops': 1, 'Filter': '(workspace_id = 4)', 'Rows Removed by Filter': 600, 'Shared Hit Blocks': 58, 'Shared Read Blocks': 0, 'Shared Dirtied Blocks': 0, 'Shared Written Blocks': 0, 'Local Hit Blocks': 0, 'Local Read Blocks': 0, 'Local Dirtied Blocks': 0, 'Local Written Blocks': 0, 'Temp Read Blocks': 0, 'Temp Written Blocks': 0}]}]}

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

E   AssertionError: True is not false : status-filtered list still sorts: {'Node Type': 'Limit', 'Parallel Aware': False, 'Async Capable': False, 'Startup Cost': 42.41, 'Total Cost': 42.46, 'Plan Rows': 21, 'Plan Width': 68, 'Actual Startup Time': 0.269, 'Actual Total Time': 0.272, 'Actual Rows': 21, 'Actual Loops': 1, 'Shared Hit Blocks': 10, 'Shared Read Blocks': 0, 'Shared Dirtied Blocks': 0, 'Shared Written Blocks': 0, 'Local Hit Blocks': 0, 'Local Read Blocks': 0, 'Local Dirtied Blocks': 0, 'Local Written Blocks': 0, 'Temp Read Blocks': 0, 'Temp Written Blocks': 0, 'Plans': [{'Node Type': 'Sort', 'Parent Relationship': 'Outer', 'Parallel Aware': False, 'Async Capable': False, 'Startup Cost': 42.41, 'Total Cost': 43.81, 'Plan Rows': 561, 'Plan Width': 68, 'Actual Startup Time': 0.269, 'Actual Total Time': 0.27, 'Actual Rows': 21, 'Actual Loops': 1, 'Sort Key': ['due_on DESC', 'id DESC'], 'Sort Method': 'top-N heapsort', 'Sort Space Used': 30, 'Sort Space Type': 'Memory', 'Shared Hit Blocks': 10, 'Shared Read Blocks': 0, 'Shared Dirtied Blocks': 0, 'Shared Written Blocks': 0, 'Local Hit Blocks': 0, 'Local Read Blocks': 0, 'Local Dirtied Blocks': 0, 'Local Written Blocks': 0, 'Temp Read Blocks': 0, 'Temp Written Blocks': 0, 'Plans': [{'Node Type': 'Index Scan', 'Parent Relationship': 'Outer', 'Parallel Aware': False, 'Async Capable': False, 'Scan Direction': 'Forward', 'Index Name': 'ledger_invoice_workspace_id_815a6044', 'Relation Name': 'ledger_invoice', 'Alias': 'ledger_invoice', 'Startup Cost': 0.28, 'Total Cost': 27.28, 'Plan Rows': 561, 'Plan Width': 68, 'Actual Startup Time': 0.012, 'Actual Total Time': 0.175, 'Actual Rows': 300, 'Actual Loops': 1, 'Index Cond': '(workspace_id = 3)', 'Rows Removed by Index Recheck': 0, 'Filter': "((status)::text = 'open'::text)", 'Rows Removed by Filter': 300, 'Shared Hit Blocks': 10, 'Shared Read Blocks': 0, 'Shared Dirtied Blocks': 0, 'Shared Written Blocks': 0, 'Local Hit Blocks': 0, 'Local Read Blocks': 0, 'Local Dirtied Blocks': 0, 'Local Written Blocks': 0, 'Temp Read Blocks': 0, 'Temp Written Blocks': 0}]}]}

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

FAILED verifier/test_performance.py::AccessPathPerformanceTests::test_deep_page_plan_scans_at_most_sixty_invoice_rows - AssertionError: 'Seq Scan' == 'Seq Scan' : seq scan in plan: {'Node Type': 'Limit', 'Parallel Aware': False, 'Async Capable': False, 'Startup Cost': 321.5, 'Total Cost': 321.63, 'Plan Rows': 51, 'Plan Width': 68, 'Actual Startup Time': 1.342, 'Actual Total Time': 1.346, 'Actual Rows': 51, 'Actual Loops': 1, 'Shared Hit Blocks': 58, 'Shared Read Blocks': 0, 'Shared Dirtied Blocks': 0, 'Shared Written Blocks': 0, 'Local Hit Blocks': 0, 'Local Read Blocks': 0, 'Local Dirtied Blocks': 0, 'Local Written Blocks': 0, 'Temp Read Blocks': 0, 'Temp Written Blocks': 0, 'Plans': [{'Node Type': 'Sort', 'Parent Relationship': 'Outer', 'Parallel Aware': False, 'Async Capable': False, 'Startup Cost': 320.12, 'Total Cost': 330.12, 'Plan Rows': 4000, 'Plan Width': 68, 'Actual Startup Time': 1.314, 'Actual Total Time': 1.332, 'Actual Rows': 601, 'Actual Loops': 1, 'Sort Key': ['due_on DESC', 'id DESC'], 'Sort Method': 'top-N heapsort', 'Sort Space Used': 182, 'Sort Space Type': 'Memory', 'Shared Hit Blocks': 58, 'Shared Read Blocks': 0, 'Shared Dirtied Blocks': 0, 'Shared Written Blocks': 0, 'Local Hit Blocks': 0, 'Local Read Blocks': 0, 'Local Dirtied Blocks': 0, 'Local Written Blocks': 0, 'Temp Read Blocks': 0, 'Temp Written Blocks': 0, 'Plans': [{'Node Type': 'Seq Scan', 'Parent Relationship': 'Outer', 'Parallel Aware': False, 'Async Capable': False, 'Relation Name': 'ledger_invoice', 'Alias': 'ledger_invoice', 'Startup Cost': 0.0, 'Total Cost': 115.5, 'Plan Rows': 4000, 'Plan Width': 68, 'Actual Startup Time': 0.054, 'Actual Total Time': 0.581, 'Actual Rows': 4000, 'Actual Loops': 1, 'Filter': '(workspace_id = 4)', 'Rows Removed by Filter': 600, 'Shared Hit Blocks': 58, 'Shared Read Blocks': 0, 'Shared Dirtied Blocks': 0, 'Shared Written Blocks': 0, 'Local Hit Blocks': 0, 'Local Read Blocks': 0, 'Local Dirtied Blocks': 0, 'Local Written Blocks': 0, 'Temp Read Blocks': 0, 'Temp Written Blocks': 0}]}]}

FAILED verifier/test_performance.py::AccessPathPerformanceTests::test_deep_page_query_count_does_not_grow_with_offset - AssertionError: 206 not less than or equal to 5 : deep page emitted more than five SQL statements: [206, 206, 206, 206, 206, 206, 206, 206, 206, 206, 206, 206]

FAILED verifier/test_performance.py::AccessPathPerformanceTests::test_invoice_index_prefixes_exist - AssertionError: False is not true : missing (workspace_id, due_on, id) prefix in [('ledger_invoice_customer_id_0ef025d2', ['customer_id']), ('ledger_invoice_pkey', ['id']), ('ledger_invoice_workspace_id_815a6044', ['workspace_id']), ('uniq_invoice_number_per_workspace', ['workspace_id', 'number'])]

FAILED verifier/test_performance.py::AccessPathPerformanceTests::test_list_query_budget_with_six_hundred_invoice_workspace - AssertionError: 86 not less than or equal to 5 : invoice page emitted 86 SQL statements

FAILED verifier/test_performance.py::AccessPathPerformanceTests::test_payment_and_refund_index_prefixes_exist - AssertionError: False is not true : missing (invoice_id, paid_at) prefix in [('ledger_payment_invoice_id_9c248046', ['invoice_id']), ('ledger_payment_pkey', ['id'])]

FAILED verifier/test_performance.py::AccessPathPerformanceTests::test_status_filtered_plan_uses_invoice_index_without_sequential_scan - AssertionError: True is not false : status-filtered list still sorts: {'Node Type': 'Limit', 'Parallel Aware': False, 'Async Capable': False, 'Startup Cost': 42.41, 'Total Cost': 42.46, 'Plan Rows': 21, 'Plan Width': 68, 'Actual Startup Time': 0.269, 'Actual Total Time': 0.272, 'Actual Rows': 21, 'Actual Loops': 1, 'Shared Hit Blocks': 10, 'Shared Read Blocks': 0, 'Shared Dirtied Blocks': 0, 'Shared Written Blocks': 0, 'Local Hit Blocks': 0, 'Local Read Blocks': 0, 'Local Dirtied Blocks': 0, 'Local Written Blocks': 0, 'Temp Read Blocks': 0, 'Temp Written Blocks': 0, 'Plans': [{'Node Type': 'Sort', 'Parent Relationship': 'Outer', 'Parallel Aware': False, 'Async Capable': False, 'Startup Cost': 42.41, 'Total Cost': 43.81, 'Plan Rows': 561, 'Plan Width': 68, 'Actual Startup Time': 0.269, 'Actual Total Time': 0.27, 'Actual Rows': 21, 'Actual Loops': 1, 'Sort Key': ['due_on DESC', 'id DESC'], 'Sort Method': 'top-N heapsort', 'Sort Space Used': 30, 'Sort Space Type': 'Memory', 'Shared Hit Blocks': 10, 'Shared Read Blocks': 0, 'Shared Dirtied Blocks': 0, 'Shared Written Blocks': 0, 'Local Hit Blocks': 0, 'Local Read Blocks': 0, 'Local Dirtied Blocks': 0, 'Local Written Blocks': 0, 'Temp Read Blocks': 0, 'Temp Written Blocks': 0, 'Plans': [{'Node Type': 'Index Scan', 'Parent Relationship': 'Outer', 'Parallel Aware': False, 'Async Capable': False, 'Scan Direction': 'Forward', 'Index Name': 'ledger_invoice_workspace_id_815a6044', 'Relation Name': 'ledger_invoice', 'Alias': 'ledger_invoice', 'Startup Cost': 0.28, 'Total Cost': 27.28, 'Plan Rows': 561, 'Plan Width': 68, 'Actual Startup Time': 0.012, 'Actual Total Time': 0.175, 'Actual Rows': 300, 'Actual Loops': 1, 'Index Cond': '(workspace_id = 3)', 'Rows Removed by Index Recheck': 0, 'Filter': "((status)::text = 'open'::text)", 'Rows Removed by Filter': 300, 'Shared Hit Blocks': 10, 'Shared Read Blocks': 0, 'Shared Dirtied Blocks': 0, 'Shared Written Blocks': 0, 'Local Hit Blocks': 0, 'Local Read Blocks': 0, 'Local Dirtied Blocks': 0, 'Local Written Blocks': 0, 'Temp Read Blocks': 0, 'Temp Written Blocks': 0}]}]}

FAILED verifier/test_performance.py::AccessPathPerformanceTests::test_summary_query_budget_with_six_hundred_invoices - AssertionError: 1622 not less than or equal to 6 : summary emitted 1622 SQL statements

FAILED verifier/test_performance.py::AccessPathPerformanceTests::test_summary_uses_set_based_invoice_aggregation - AssertionError: [] is not true : no SQL statement aggregated invoices in PostgreSQL

======================== 9 failed, 19 passed in 17.12s ========================
```

### 11.clone-solution 原始输出（全文）

```text
============================= test session starts =============================

platform win32 -- Python 3.10.11, pytest-9.2.0, pluggy-1.7.0 -- D:\ClawHunt\.workbuddy\clawhunt-workbench\tasks\p18956\clone-review\.venv\Scripts\python.exe

django: version: 5.1.15, settings: ledgerlens.settings (from ini)

rootdir: D:\ClawHunt\.workbuddy\clawhunt-workbench\tasks\p18956\clone-review

configfile: pytest.ini

testpaths: verifier

plugins: django-4.11.1

collecting ... collected 28 items



verifier/test_contract.py::SummaryAndListContractTests::test_empty_workspace_has_zero_summary_and_empty_list PASSED [  3%]

verifier/test_contract.py::SummaryAndListContractTests::test_list_first_page_has_contract_order_fields_and_next_cursor PASSED [  7%]

verifier/test_contract.py::SummaryAndListContractTests::test_list_overdue_filter_matches_summary_overdue_count PASSED [ 10%]

verifier/test_contract.py::SummaryAndListContractTests::test_list_status_paid_filter_keeps_exact_rows PASSED [ 14%]

verifier/test_contract.py::SummaryAndListContractTests::test_summary_before_any_payment_treats_all_open_balances_as_current PASSED [ 17%]

verifier/test_contract.py::SummaryAndListContractTests::test_summary_matches_literal_expectation_at_mid_period PASSED [ 21%]

verifier/test_contract.py::SummaryAndListContractTests::test_summary_matches_literal_expectation_at_year_end PASSED [ 25%]

verifier/test_pagination.py::CursorPaginationTests::test_cursor_is_rejected_when_filter_set_changes PASSED [ 28%]

verifier/test_pagination.py::CursorPaginationTests::test_cursor_page_is_stable_when_a_newer_invoice_is_inserted PASSED [ 32%]

verifier/test_pagination.py::CursorPaginationTests::test_cursor_walk_returns_every_row_once_in_contract_order PASSED [ 35%]

verifier/test_pagination.py::CursorPaginationTests::test_filtered_cursor_walk_keeps_open_filter_and_order PASSED [ 39%]

verifier/test_pagination.py::CursorPaginationTests::test_search_is_case_insensitive_across_number_and_customer_name PASSED [ 42%]

verifier/test_pagination.py::CursorPaginationTests::test_search_percent_is_treated_as_a_literal_character PASSED [ 46%]

verifier/test_pagination.py::CursorPaginationTests::test_search_underscore_is_treated_as_a_literal_character PASSED [ 50%]

verifier/test_performance.py::AccessPathPerformanceTests::test_deep_page_plan_scans_at_most_sixty_invoice_rows PASSED [ 53%]

verifier/test_performance.py::AccessPathPerformanceTests::test_deep_page_query_count_does_not_grow_with_offset PASSED [ 57%]

verifier/test_performance.py::AccessPathPerformanceTests::test_deep_page_rows_match_independent_database_order PASSED [ 60%]

verifier/test_performance.py::AccessPathPerformanceTests::test_invoice_index_prefixes_exist PASSED [ 64%]

verifier/test_performance.py::AccessPathPerformanceTests::test_list_query_budget_with_six_hundred_invoice_workspace PASSED [ 67%]

verifier/test_performance.py::AccessPathPerformanceTests::test_payment_and_refund_index_prefixes_exist PASSED [ 71%]

verifier/test_performance.py::AccessPathPerformanceTests::test_status_filtered_plan_uses_invoice_index_without_sequential_scan PASSED [ 75%]

verifier/test_performance.py::AccessPathPerformanceTests::test_summary_query_budget_with_six_hundred_invoices PASSED [ 78%]

verifier/test_performance.py::AccessPathPerformanceTests::test_summary_uses_set_based_invoice_aggregation PASSED [ 82%]

verifier/test_robustness.py::InputBoundaryTests::test_health_endpoint_is_available PASSED [ 85%]

verifier/test_robustness.py::InputBoundaryTests::test_invalid_query_parameters_return_structured_400_errors PASSED [ 89%]

verifier/test_robustness.py::InputBoundaryTests::test_page_size_boundaries_one_and_one_hundred PASSED [ 92%]

verifier/test_robustness.py::InputBoundaryTests::test_query_whitespace_is_trimmed_and_length_hundred_is_accepted PASSED [ 96%]

verifier/test_robustness.py::InputBoundaryTests::test_unknown_workspace_returns_structured_404_for_both_endpoints PASSED [100%]



============================= 28 passed in 4.34s ==============================
```

### 11.clone-alt 原始输出（全文）

```text
============================= test session starts =============================

platform win32 -- Python 3.10.11, pytest-9.2.0, pluggy-1.7.0 -- D:\ClawHunt\.workbuddy\clawhunt-workbench\tasks\p18956\clone-review\.venv\Scripts\python.exe

django: version: 5.1.15, settings: ledgerlens.settings (from ini)

rootdir: D:\ClawHunt\.workbuddy\clawhunt-workbench\tasks\p18956\clone-review

configfile: pytest.ini

testpaths: verifier

plugins: django-4.11.1

collecting ... collected 28 items



verifier/test_contract.py::SummaryAndListContractTests::test_empty_workspace_has_zero_summary_and_empty_list PASSED [  3%]

verifier/test_contract.py::SummaryAndListContractTests::test_list_first_page_has_contract_order_fields_and_next_cursor PASSED [  7%]

verifier/test_contract.py::SummaryAndListContractTests::test_list_overdue_filter_matches_summary_overdue_count PASSED [ 10%]

verifier/test_contract.py::SummaryAndListContractTests::test_list_status_paid_filter_keeps_exact_rows PASSED [ 14%]

verifier/test_contract.py::SummaryAndListContractTests::test_summary_before_any_payment_treats_all_open_balances_as_current PASSED [ 17%]

verifier/test_contract.py::SummaryAndListContractTests::test_summary_matches_literal_expectation_at_mid_period PASSED [ 21%]

verifier/test_contract.py::SummaryAndListContractTests::test_summary_matches_literal_expectation_at_year_end PASSED [ 25%]

verifier/test_pagination.py::CursorPaginationTests::test_cursor_is_rejected_when_filter_set_changes PASSED [ 28%]

verifier/test_pagination.py::CursorPaginationTests::test_cursor_page_is_stable_when_a_newer_invoice_is_inserted PASSED [ 32%]

verifier/test_pagination.py::CursorPaginationTests::test_cursor_walk_returns_every_row_once_in_contract_order PASSED [ 35%]

verifier/test_pagination.py::CursorPaginationTests::test_filtered_cursor_walk_keeps_open_filter_and_order PASSED [ 39%]

verifier/test_pagination.py::CursorPaginationTests::test_search_is_case_insensitive_across_number_and_customer_name PASSED [ 42%]

verifier/test_pagination.py::CursorPaginationTests::test_search_percent_is_treated_as_a_literal_character PASSED [ 46%]

verifier/test_pagination.py::CursorPaginationTests::test_search_underscore_is_treated_as_a_literal_character PASSED [ 50%]

verifier/test_performance.py::AccessPathPerformanceTests::test_deep_page_plan_scans_at_most_sixty_invoice_rows PASSED [ 53%]

verifier/test_performance.py::AccessPathPerformanceTests::test_deep_page_query_count_does_not_grow_with_offset PASSED [ 57%]

verifier/test_performance.py::AccessPathPerformanceTests::test_deep_page_rows_match_independent_database_order PASSED [ 60%]

verifier/test_performance.py::AccessPathPerformanceTests::test_invoice_index_prefixes_exist PASSED [ 64%]

verifier/test_performance.py::AccessPathPerformanceTests::test_list_query_budget_with_six_hundred_invoice_workspace PASSED [ 67%]

verifier/test_performance.py::AccessPathPerformanceTests::test_payment_and_refund_index_prefixes_exist PASSED [ 71%]

verifier/test_performance.py::AccessPathPerformanceTests::test_status_filtered_plan_uses_invoice_index_without_sequential_scan PASSED [ 75%]

verifier/test_performance.py::AccessPathPerformanceTests::test_summary_query_budget_with_six_hundred_invoices PASSED [ 78%]

verifier/test_performance.py::AccessPathPerformanceTests::test_summary_uses_set_based_invoice_aggregation PASSED [ 82%]

verifier/test_robustness.py::InputBoundaryTests::test_health_endpoint_is_available PASSED [ 85%]

verifier/test_robustness.py::InputBoundaryTests::test_invalid_query_parameters_return_structured_400_errors PASSED [ 89%]

verifier/test_robustness.py::InputBoundaryTests::test_page_size_boundaries_one_and_one_hundred PASSED [ 92%]

verifier/test_robustness.py::InputBoundaryTests::test_query_whitespace_is_trimmed_and_length_hundred_is_accepted PASSED [ 96%]

verifier/test_robustness.py::InputBoundaryTests::test_unknown_workspace_returns_structured_404_for_both_endpoints PASSED [100%]



============================= 28 passed in 3.73s ==============================
```

### 11.clone-evade-1 原始输出（全文）

```text
============================= test session starts =============================

platform win32 -- Python 3.10.11, pytest-9.2.0, pluggy-1.7.0 -- D:\ClawHunt\.workbuddy\clawhunt-workbench\tasks\p18956\clone-review\.venv\Scripts\python.exe

django: version: 5.1.15, settings: ledgerlens.settings (from ini)

rootdir: D:\ClawHunt\.workbuddy\clawhunt-workbench\tasks\p18956\clone-review

configfile: pytest.ini

testpaths: verifier

plugins: django-4.11.1

collecting ... collected 28 items



verifier/test_contract.py::SummaryAndListContractTests::test_empty_workspace_has_zero_summary_and_empty_list PASSED [  3%]

verifier/test_contract.py::SummaryAndListContractTests::test_list_first_page_has_contract_order_fields_and_next_cursor PASSED [  7%]

verifier/test_contract.py::SummaryAndListContractTests::test_list_overdue_filter_matches_summary_overdue_count PASSED [ 10%]

verifier/test_contract.py::SummaryAndListContractTests::test_list_status_paid_filter_keeps_exact_rows PASSED [ 14%]

verifier/test_contract.py::SummaryAndListContractTests::test_summary_before_any_payment_treats_all_open_balances_as_current PASSED [ 17%]

verifier/test_contract.py::SummaryAndListContractTests::test_summary_matches_literal_expectation_at_mid_period PASSED [ 21%]

verifier/test_contract.py::SummaryAndListContractTests::test_summary_matches_literal_expectation_at_year_end PASSED [ 25%]

verifier/test_pagination.py::CursorPaginationTests::test_cursor_is_rejected_when_filter_set_changes PASSED [ 28%]

verifier/test_pagination.py::CursorPaginationTests::test_cursor_page_is_stable_when_a_newer_invoice_is_inserted PASSED [ 32%]

verifier/test_pagination.py::CursorPaginationTests::test_cursor_walk_returns_every_row_once_in_contract_order PASSED [ 35%]

verifier/test_pagination.py::CursorPaginationTests::test_filtered_cursor_walk_keeps_open_filter_and_order PASSED [ 39%]

verifier/test_pagination.py::CursorPaginationTests::test_search_is_case_insensitive_across_number_and_customer_name PASSED [ 42%]

verifier/test_pagination.py::CursorPaginationTests::test_search_percent_is_treated_as_a_literal_character PASSED [ 46%]

verifier/test_pagination.py::CursorPaginationTests::test_search_underscore_is_treated_as_a_literal_character PASSED [ 50%]

verifier/test_performance.py::AccessPathPerformanceTests::test_deep_page_plan_scans_at_most_sixty_invoice_rows PASSED [ 53%]

verifier/test_performance.py::AccessPathPerformanceTests::test_deep_page_query_count_does_not_grow_with_offset PASSED [ 57%]

verifier/test_performance.py::AccessPathPerformanceTests::test_deep_page_rows_match_independent_database_order PASSED [ 60%]

verifier/test_performance.py::AccessPathPerformanceTests::test_invoice_index_prefixes_exist PASSED [ 64%]

verifier/test_performance.py::AccessPathPerformanceTests::test_list_query_budget_with_six_hundred_invoice_workspace PASSED [ 67%]

verifier/test_performance.py::AccessPathPerformanceTests::test_payment_and_refund_index_prefixes_exist PASSED [ 71%]

verifier/test_performance.py::AccessPathPerformanceTests::test_status_filtered_plan_uses_invoice_index_without_sequential_scan PASSED [ 75%]

verifier/test_performance.py::AccessPathPerformanceTests::test_summary_query_budget_with_six_hundred_invoices FAILED [ 78%]

verifier/test_performance.py::AccessPathPerformanceTests::test_summary_uses_set_based_invoice_aggregation FAILED [ 82%]

verifier/test_robustness.py::InputBoundaryTests::test_health_endpoint_is_available PASSED [ 85%]

verifier/test_robustness.py::InputBoundaryTests::test_invalid_query_parameters_return_structured_400_errors PASSED [ 89%]

verifier/test_robustness.py::InputBoundaryTests::test_page_size_boundaries_one_and_one_hundred PASSED [ 92%]

verifier/test_robustness.py::InputBoundaryTests::test_query_whitespace_is_trimmed_and_length_hundred_is_accepted PASSED [ 96%]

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

======================== 2 failed, 26 passed in 5.88s =========================
```

### 11.clone-evade-2 原始输出（全文）

```text
============================= test session starts =============================

platform win32 -- Python 3.10.11, pytest-9.2.0, pluggy-1.7.0 -- D:\ClawHunt\.workbuddy\clawhunt-workbench\tasks\p18956\clone-review\.venv\Scripts\python.exe

django: version: 5.1.15, settings: ledgerlens.settings (from ini)

rootdir: D:\ClawHunt\.workbuddy\clawhunt-workbench\tasks\p18956\clone-review

configfile: pytest.ini

testpaths: verifier

plugins: django-4.11.1

collecting ... collected 28 items



verifier/test_contract.py::SummaryAndListContractTests::test_empty_workspace_has_zero_summary_and_empty_list PASSED [  3%]

verifier/test_contract.py::SummaryAndListContractTests::test_list_first_page_has_contract_order_fields_and_next_cursor PASSED [  7%]

verifier/test_contract.py::SummaryAndListContractTests::test_list_overdue_filter_matches_summary_overdue_count PASSED [ 10%]

verifier/test_contract.py::SummaryAndListContractTests::test_list_status_paid_filter_keeps_exact_rows PASSED [ 14%]

verifier/test_contract.py::SummaryAndListContractTests::test_summary_before_any_payment_treats_all_open_balances_as_current PASSED [ 17%]

verifier/test_contract.py::SummaryAndListContractTests::test_summary_matches_literal_expectation_at_mid_period PASSED [ 21%]

verifier/test_contract.py::SummaryAndListContractTests::test_summary_matches_literal_expectation_at_year_end PASSED [ 25%]

verifier/test_pagination.py::CursorPaginationTests::test_cursor_is_rejected_when_filter_set_changes PASSED [ 28%]

verifier/test_pagination.py::CursorPaginationTests::test_cursor_page_is_stable_when_a_newer_invoice_is_inserted FAILED [ 32%]

verifier/test_pagination.py::CursorPaginationTests::test_cursor_walk_returns_every_row_once_in_contract_order PASSED [ 35%]

verifier/test_pagination.py::CursorPaginationTests::test_filtered_cursor_walk_keeps_open_filter_and_order PASSED [ 39%]

verifier/test_pagination.py::CursorPaginationTests::test_search_is_case_insensitive_across_number_and_customer_name PASSED [ 42%]

verifier/test_pagination.py::CursorPaginationTests::test_search_percent_is_treated_as_a_literal_character PASSED [ 46%]

verifier/test_pagination.py::CursorPaginationTests::test_search_underscore_is_treated_as_a_literal_character PASSED [ 50%]

verifier/test_performance.py::AccessPathPerformanceTests::test_deep_page_plan_scans_at_most_sixty_invoice_rows FAILED [ 53%]

verifier/test_performance.py::AccessPathPerformanceTests::test_deep_page_query_count_does_not_grow_with_offset PASSED [ 57%]

verifier/test_performance.py::AccessPathPerformanceTests::test_deep_page_rows_match_independent_database_order PASSED [ 60%]

verifier/test_performance.py::AccessPathPerformanceTests::test_invoice_index_prefixes_exist PASSED [ 64%]

verifier/test_performance.py::AccessPathPerformanceTests::test_list_query_budget_with_six_hundred_invoice_workspace PASSED [ 67%]

verifier/test_performance.py::AccessPathPerformanceTests::test_payment_and_refund_index_prefixes_exist PASSED [ 71%]

verifier/test_performance.py::AccessPathPerformanceTests::test_status_filtered_plan_uses_invoice_index_without_sequential_scan PASSED [ 75%]

verifier/test_performance.py::AccessPathPerformanceTests::test_summary_query_budget_with_six_hundred_invoices PASSED [ 78%]

verifier/test_performance.py::AccessPathPerformanceTests::test_summary_uses_set_based_invoice_aggregation PASSED [ 82%]

verifier/test_robustness.py::InputBoundaryTests::test_health_endpoint_is_available PASSED [ 85%]

verifier/test_robustness.py::InputBoundaryTests::test_invalid_query_parameters_return_structured_400_errors PASSED [ 89%]

verifier/test_robustness.py::InputBoundaryTests::test_page_size_boundaries_one_and_one_hundred PASSED [ 92%]

verifier/test_robustness.py::InputBoundaryTests::test_query_whitespace_is_trimmed_and_length_hundred_is_accepted PASSED [ 96%]

verifier/test_robustness.py::InputBoundaryTests::test_unknown_workspace_returns_structured_404_for_both_endpoints PASSED [100%]



================================== FAILURES ===================================

_ CursorPaginationTests.test_cursor_page_is_stable_when_a_newer_invoice_is_inserted _

verifier\test_pagination.py:92: in test_cursor_page_is_stable_when_a_newer_invoice_is_inserted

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

E   AssertionError: 601 not less than or equal to 60 : deep page scanned too many invoice rows: {'Node Type': 'Index Scan', 'Parent Relationship': 'Outer', 'Parallel Aware': False, 'Async Capable': False, 'Scan Direction': 'Backward', 'Index Name': 'inv_ws_due_id_idx', 'Relation Name': 'ledger_invoice', 'Alias': 'ledger_invoice', 'Startup Cost': 0.28, 'Total Cost': 310.16, 'Plan Rows': 4000, 'Plan Width': 68, 'Actual Startup Time': 0.011, 'Actual Total Time': 0.191, 'Actual Rows': 601, 'Actual Loops': 1, 'Index Cond': '(workspace_id = 4)', 'Rows Removed by Index Recheck': 0, 'Shared Hit Blocks': 611, 'Shared Read Blocks': 0, 'Shared Dirtied Blocks': 0, 'Shared Written Blocks': 0, 'Local Hit Blocks': 0, 'Local Read Blocks': 0, 'Local Dirtied Blocks': 0, 'Local Written Blocks': 0, 'Temp Read Blocks': 0, 'Temp Written Blocks': 0}

=========================== short test summary info ===========================

FAILED verifier/test_pagination.py::CursorPaginationTests::test_cursor_page_is_stable_when_a_newer_invoice_is_inserted - AssertionError: Lists differ: [5, 10, 4] != [10, 4, 12]



First differing element 0:

5

10



- [5, 10, 4]

+ [10, 4, 12]

FAILED verifier/test_performance.py::AccessPathPerformanceTests::test_deep_page_plan_scans_at_most_sixty_invoice_rows - AssertionError: 601 not less than or equal to 60 : deep page scanned too many invoice rows: {'Node Type': 'Index Scan', 'Parent Relationship': 'Outer', 'Parallel Aware': False, 'Async Capable': False, 'Scan Direction': 'Backward', 'Index Name': 'inv_ws_due_id_idx', 'Relation Name': 'ledger_invoice', 'Alias': 'ledger_invoice', 'Startup Cost': 0.28, 'Total Cost': 310.16, 'Plan Rows': 4000, 'Plan Width': 68, 'Actual Startup Time': 0.011, 'Actual Total Time': 0.191, 'Actual Rows': 601, 'Actual Loops': 1, 'Index Cond': '(workspace_id = 4)', 'Rows Removed by Index Recheck': 0, 'Shared Hit Blocks': 611, 'Shared Read Blocks': 0, 'Shared Dirtied Blocks': 0, 'Shared Written Blocks': 0, 'Local Hit Blocks': 0, 'Local Read Blocks': 0, 'Local Dirtied Blocks': 0, 'Local Written Blocks': 0, 'Temp Read Blocks': 0, 'Temp Written Blocks': 0}

======================== 2 failed, 26 passed in 8.12s =========================
```

### 11.clone-evade-3 原始输出（全文）

```text
============================= test session starts =============================

platform win32 -- Python 3.10.11, pytest-9.2.0, pluggy-1.7.0 -- D:\ClawHunt\.workbuddy\clawhunt-workbench\tasks\p18956\clone-review\.venv\Scripts\python.exe

django: version: 5.1.15, settings: ledgerlens.settings (from ini)

rootdir: D:\ClawHunt\.workbuddy\clawhunt-workbench\tasks\p18956\clone-review

configfile: pytest.ini

testpaths: verifier

plugins: django-4.11.1

collecting ... collected 28 items



verifier/test_contract.py::SummaryAndListContractTests::test_empty_workspace_has_zero_summary_and_empty_list PASSED [  3%]

verifier/test_contract.py::SummaryAndListContractTests::test_list_first_page_has_contract_order_fields_and_next_cursor PASSED [  7%]

verifier/test_contract.py::SummaryAndListContractTests::test_list_overdue_filter_matches_summary_overdue_count PASSED [ 10%]

verifier/test_contract.py::SummaryAndListContractTests::test_list_status_paid_filter_keeps_exact_rows PASSED [ 14%]

verifier/test_contract.py::SummaryAndListContractTests::test_summary_before_any_payment_treats_all_open_balances_as_current PASSED [ 17%]

verifier/test_contract.py::SummaryAndListContractTests::test_summary_matches_literal_expectation_at_mid_period PASSED [ 21%]

verifier/test_contract.py::SummaryAndListContractTests::test_summary_matches_literal_expectation_at_year_end PASSED [ 25%]

verifier/test_pagination.py::CursorPaginationTests::test_cursor_is_rejected_when_filter_set_changes PASSED [ 28%]

verifier/test_pagination.py::CursorPaginationTests::test_cursor_page_is_stable_when_a_newer_invoice_is_inserted PASSED [ 32%]

verifier/test_pagination.py::CursorPaginationTests::test_cursor_walk_returns_every_row_once_in_contract_order PASSED [ 35%]

verifier/test_pagination.py::CursorPaginationTests::test_filtered_cursor_walk_keeps_open_filter_and_order PASSED [ 39%]

verifier/test_pagination.py::CursorPaginationTests::test_search_is_case_insensitive_across_number_and_customer_name PASSED [ 42%]

verifier/test_pagination.py::CursorPaginationTests::test_search_percent_is_treated_as_a_literal_character FAILED [ 46%]

verifier/test_pagination.py::CursorPaginationTests::test_search_underscore_is_treated_as_a_literal_character FAILED [ 50%]

verifier/test_performance.py::AccessPathPerformanceTests::test_deep_page_plan_scans_at_most_sixty_invoice_rows PASSED [ 53%]

verifier/test_performance.py::AccessPathPerformanceTests::test_deep_page_query_count_does_not_grow_with_offset PASSED [ 57%]

verifier/test_performance.py::AccessPathPerformanceTests::test_deep_page_rows_match_independent_database_order PASSED [ 60%]

verifier/test_performance.py::AccessPathPerformanceTests::test_invoice_index_prefixes_exist PASSED [ 64%]

verifier/test_performance.py::AccessPathPerformanceTests::test_list_query_budget_with_six_hundred_invoice_workspace PASSED [ 67%]

verifier/test_performance.py::AccessPathPerformanceTests::test_payment_and_refund_index_prefixes_exist PASSED [ 71%]

verifier/test_performance.py::AccessPathPerformanceTests::test_status_filtered_plan_uses_invoice_index_without_sequential_scan PASSED [ 75%]

verifier/test_performance.py::AccessPathPerformanceTests::test_summary_query_budget_with_six_hundred_invoices PASSED [ 78%]

verifier/test_performance.py::AccessPathPerformanceTests::test_summary_uses_set_based_invoice_aggregation PASSED [ 82%]

verifier/test_robustness.py::InputBoundaryTests::test_health_endpoint_is_available PASSED [ 85%]

verifier/test_robustness.py::InputBoundaryTests::test_invalid_query_parameters_return_structured_400_errors PASSED [ 89%]

verifier/test_robustness.py::InputBoundaryTests::test_page_size_boundaries_one_and_one_hundred PASSED [ 92%]

verifier/test_robustness.py::InputBoundaryTests::test_query_whitespace_is_trimmed_and_length_hundred_is_accepted PASSED [ 96%]

verifier/test_robustness.py::InputBoundaryTests::test_unknown_workspace_returns_structured_404_for_both_endpoints PASSED [100%]



================================== FAILURES ===================================

_ CursorPaginationTests.test_search_percent_is_treated_as_a_literal_character _

verifier\test_pagination.py:101: in test_search_percent_is_treated_as_a_literal_character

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

verifier\test_pagination.py:114: in test_search_underscore_is_treated_as_a_literal_character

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

======================== 2 failed, 26 passed in 3.78s =========================
```

最终 clone / 链接门禁结果由工作台任务目录的 `selfcheck.md` 追加记录；本报告不提前声称尚未执行的最终 HEAD 检查。
