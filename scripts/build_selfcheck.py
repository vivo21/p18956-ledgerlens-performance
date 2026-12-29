import subprocess
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent
BRANCHES = [
    "main",
    "solution-ref",
    "alt-ref",
    "sum-space-ref",
    "evade-1",
    "evade-2",
    "evade-3",
    "evade-4",
    "evade-5",
    "evade-6",
    "evade-7",
    "evade-8",
]
CANDIDATE_REPO = "https://github.com/vivo21/p18956-ledgerlens-candidate"
CANDIDATE_COMMIT = "0e7f24037b6981fb34881695ddffb1d78264be16"


def text(relative):
    return (ROOT / relative).read_text(encoding="utf-8").rstrip()


def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT, text=True).strip()


def code(value, language="text"):
    return "```" + language + "\n" + value + "\n```"


def main():
    head = git("rev-parse", "HEAD")
    branches = {name: git("rev-parse", name) for name in BRANCHES}

    sections = []
    sections.append(
        "# 自查报告（执行方 P3–P5 第 6 轮；R1 冻结前）— p18956 LedgerLens"
    )
    sections.append(
        "\n生成时仓库 HEAD：`"
        + head
        + "`（本报告之后只增补克隆/清单类证据文档）。"
        " 本轮没有向平台 `POST solution`，也没有推送交付仓库的远程 `main`。"
        "\n\n结论：**执行方第 6 轮修复（D-E）与八道闸门中可自动完成项已完成；"
        "人工复核确认因本次修改 verifier 失效，已按工作台流程重新写入 `human-review.json`（mode=human）等待确认；"
        "独立审查仍需下一轮出具结论。**"
    )

    sections.append("\n## 0. 候选交付边界（本轮重点）\n")
    sections.append(
        "- **候选只拿**独立公开仓库 "
        + CANDIDATE_REPO
        + "（默认分支 `main`，commit `"
        + CANDIDATE_COMMIT
        + "`）。"
        "\n- 该仓库只有 33 个文件：`README.md`、`TASK.md`、`LICENSE`、`.gitattributes`、`.gitignore`、"
        "`requirements.txt`、`run.ps1`、`run.sh`、`pytest.ini`、`manage.py`、`ledger/`、`ledgerlens/`、"
        "`verifier/`（不含 `verifier/DESIGN.md`）。"
        "\n- 无 `solution/`、`alt/`、`evidence/`、`EVIDENCE.md`、`SELF-CHECK.md`、答案补丁、"
        "答案分支表、本机凭据；远程只有 `main` 一个分支。"
        "\n- 本仓库 `p18956-ledgerlens-performance` 是客户/审查题包，保存参考解、规避样本、"
        "verifier 设计与证据，不提供给候选人。"
    )
    sections.append("\n### 0.1 候选仓库匿名 clone 与基线复跑\n")
    sections.append(
        "命令：`git -c credential.helper= clone --depth 1 --branch main "
        + CANDIDATE_REPO
        + ".git <空目录>`；随后在无 `PG*` 环境运行 `run.ps1`。"
    )
    sections.append(code(text("evidence/candidate-clone-baseline.txt")))
    sections.append("\n候选仓库 refs 与文件清单：\n\n" + code(text("evidence/candidate-repo-refs.txt")))
    sections.append("\n候选仓库泄漏扫描：\n\n" + code(text("evidence/candidate-leak-scan.txt")))

    sections.append("\n## 1. 缺陷逐条处置（D-A 历史、D-B、D-C、D-D、D-E）\n")
    sections.append(
        "| 缺陷 | 处置 | 可复现证据 |\n"
        "|---|---|---|\n"
        "| D-A 高：AC3 工程师独立设计复核没有人工复核交接 | 前一轮工作台用户确认绑定 `da7c6ba`，随后因 D-D 独立审查 fail 失效；工作台于 2026-12-29T14:08:47.095Z 对 `7391a5c` 的确认也因本轮 D-E 独立审查 fail 失效（`human-review-confirmation.json` 变为 `confirmed=false`）。修复 D-E 改变了 verifier，已重新写 `human-review.json`/`human-review.md`（mode=human），等待新 commit 的用户确认 | 任务目录 `human-review.json`、`human-review.md`、`human-review-confirmation.json`；本轮不声称已重新确认，不伪造签字 |\n"
        "| D-B 高：初始 workspace 与答案混在同一公开默认分支/仓库 | 独立公开仓库 `vivo21/p18956-ledgerlens-candidate`（`main` @ `0e7f24037b6981fb34881695ddffb1d78264be16`，由 `65e5dae`/`bae996c` 同步 verifier 后得到），候选只含 33 个做题文件；审查仓库保留参考解/证据并标注不提供给候选 | 匿名 clone：基线 9 failed/27 passed，exit 1；远程仅 `main`；无答案补丁/分支/证据/凭证，见 `evidence/candidate-*` |\n"
        "| D-C 中：`SUM(` 字面断言误杀合法 `SUM (` SQL | 允许函数名与括号间空白；后续 D-D/D-E 收紧为金额 SQL 聚合要求，正确空白变体 `sum-space-ref` 仍 36/36 | 历史 `sum-space-ref` 修复前 1 failed/35 passed、修复后 36 passed；当前 `solution-ref`/`alt-ref`/`sum-space-ref` 均 36/36 |\n"
        "| D-D 高：集合聚合断言过宽，COUNT + Python 全量求和 36/36 通过 | 要求 `ledger_invoice` 金额 SUM，新增 `evade-7`（COUNT 后全量取回三表在 Python 求和） | 旧断言下 evade-7 36 passed（`evidence/pythonsum-oldverifier.txt`）；新断言下 1 failed/35 passed（`evidence/pythonsum-newverifier.txt`） |\n"
        "| D-E 高：只检查任意一条 SQL 的 SUM 金额列，SQL SUM(total_cents) + Python 收款/退款/账龄 36/36 通过 | 断言扩展为要求 `ledger_payment` 与 `ledger_refund` 各有 `\\bSUM\\s*\\([^)]*AMOUNT_CENTS`，并禁止 payment/refund/invoice 的金额列在无 SQL SUM 的情况下行级取回；新增 `evade-8`（受审 `variant-mixed-sum.patch`） | **旧断言下 evade-8 36 passed**（`evidence/mixedsum-oldverifier.txt`）；**新断言下 1 failed/35 passed**（`evidence/mixedsum-newverifier.txt`）；solution-ref/alt-ref/sum-space-ref 各 36/36；evade-7 仍 1 failed/35 passed；evade-4 因支付金额无 SUM 变为 4 failed/32 passed |"
    )
    sections.append(
        "\n第 3 轮 D7/D8/D9 与第 1 轮 D1/D2/D3/D5/D6 的修复继续保留："
        "status 过滤页 ≤5 条 SQL、top_customers 并列按 customer_id ASC、PostgreSQL 自启动、"
        "多笔求和、游标语义、无明文默认口令、content_gate 的 `key_check` 语义均仍有效。"
        "低风险观察项 content_gate 读取带 BOM 的 env 已改用 `utf-8-sig` 并实测 checked。"
    )

    sections.append("\n## 2. 八道闸门结论\n")
    sections.append(
        "| 闸门 | 结论 | 证据 |\n"
        "|---|---|---|\n"
        "| 4.1 内容与规格 | 通过 | TASK §2–§3 与 36 例逐条对应；集合聚合断言要求金额 SQL SUM，容忍合法空白，不把 COUNT/AVG/MIN/MAX/FILTER 当金额聚合 |\n"
        "| 4.2 交付物逐项对照 | 通过 | 候选 workspace 独立仓库；审查包含两套参考实现 + sum-space-ref、verifier、来源/授权、证据 |\n"
        "| 4.3 证据覆盖 | 适用范围内通过 | 后端题无界面控件；接口契约、错误、空态、多笔/多日期、超长/非法参数、并发插入游标、性能计划与 SQL 预算由 36 例覆盖 |\n"
        "| 4.4 测试有效性 | 通过 | 基线 9 红；evade-1/2 各 2 红；evade-3 3 红；evade-4 4 红；evade-5/6/7/8 各 1 红；三套正确实现 36/36；evade-7 旧断言 36 通过、新断言 1 红；evade-8 旧断言 36 通过、新断言 1 红 |\n"
        "| 4.5 真实输入验证 | 通过（自建题包口径） | 20 张小型夹具 + 4,600 行规模夹具、独立 PostgreSQL oracle；不借第三方语料，边界见 §8 |\n"
        "| 4.6 仓库与可访问性 | 候选仓库通过；审查仓库待最终 clone | 候选仓库匿名 clone、refs、泄漏扫描与基线复跑见 §0；审查仓库默认 `review-p18956`、无远程 main |\n"
        "| 4.7 自述一致性 | 通过 | README/TASK/EVIDENCE 的 36 例、失败数、版本、分支 SHA 回读 `evidence/verifier-*.txt`、`measure-*.json`、`versions.txt` |\n"
        "| 4.8 经济动作 | 通过（待宿主动作） | deadline、escrow、delivery_channel、rework 上限已确认；净收益与分享提醒见 §7；知识包未擅发 |\n"
        "| 人工复核（AC3） | **需重新确认** | 对 `7391a5c` 的确认因本轮 D-E 审查 fail 失效；已重新写 `human-review.json` mode=human，等待新 commit 用户确认，未确认前不声称完成 |"
    )

    sections.append("\n## 3. 十二分支最终判分（§4.4 / §4.7）\n")
    sections.append(
        "执行命令（每个分支都在真实 checkout 上）：\n\n"
        + code(
            "git checkout <branch>\n"
            "python verifier/run.py 2>&1 | tee <branch-output.txt>"
        )
        + "\n\n`run.py` 先用 `verifier/pgruntime.py` 启动隔离 PostgreSQL 17，再执行 "
        "`pytest -p no:cacheprovider --create-db -vv --tb=short`。"
    )
    sections.append(
        "| 分支 | commit | 结果 |\n|---|---|---|\n"
        + f"| `main` | `{branches['main']}` | 9 failed / 27 passed |\n"
        + f"| `solution-ref` | `{branches['solution-ref']}` | 36 passed |\n"
        + f"| `alt-ref` | `{branches['alt-ref']}` | 36 passed |\n"
        + f"| `sum-space-ref` | `{branches['sum-space-ref']}` | 36 passed |\n"
        + f"| `evade-1` | `{branches['evade-1']}` | 2 failed / 34 passed |\n"
        + f"| `evade-2` | `{branches['evade-2']}` | 2 failed / 34 passed |\n"
        + f"| `evade-3` | `{branches['evade-3']}` | 3 failed / 33 passed |\n"
        + f"| `evade-4` | `{branches['evade-4']}` | 3 failed / 33 passed |\n"
        + f"| `evade-5` | `{branches['evade-5']}` | 1 failed / 35 passed |\n"
        + f"| `evade-6` | `{branches['evade-6']}` | 1 failed / 35 passed |\n"
        + f"| `evade-7` | `{branches['evade-7']}` | 1 failed / 35 passed |\n"
        + f"| `evade-8` | `{branches['evade-8']}` | 1 failed / 35 passed |"
    )
    sections.append("\n机器可读汇总：\n\n" + code(text("evidence/verifier-ledger.txt")))
    for branch in BRANCHES:
        sections.append(f"\n### 3.{branch} 原始输出（全文）\n")
        sections.append(code(text(f"evidence/verifier-{branch}.txt")))

    sections.append("\n## 4. SUM 空白变体修复前/后（§4.4）\n")
    sections.append(
        "同一个 `sum-space-ref` 代码（b358786）只替换 verifier 测试文件：\n\n"
        "- 修复前断言 `\"SUM(\" in sql.upper()`：1 failed / 35 passed，失败在 "
        "`test_summary_uses_set_based_invoice_aggregation`；\n"
        "- 第 4 轮修复后正则 `\\b(?:SUM|COUNT|AVG|MIN|MAX|FILTER)\\s*\\(`：36 passed（该宽正则随后在 D-D 中收紧，见 §4.1）。\n\n"
        "修复前输出：\n\n" + code(text("evidence/sum-space-prefix.txt"))
        + "\n\n修复后输出：\n\n" + code(text("evidence/sum-space-postfix.txt"))
    )

    sections.append("\n## 4.1 D-D：COUNT + Python 全量求和变体（§4.4）\n")
    sections.append(
        "`evade-7` 在 summary 中先做一次 `Invoice...aggregate(_invoice_count=Count(\"id\"))`，"
        "再全量取回有效发票、全部 Payment、全部 Refund 的 values_list，在 Python 里累加 paid/refunded、"
        "计算 aging/overdue/top_customers。它只有 5 条 SQL，旧断言因 `COUNT(` 误判通过：\n\n"
        "旧断言（`\\b(?:SUM|COUNT|AVG|MIN|MAX|FILTER)\\s*\\(`）下 36 passed：\n\n"
        + code(text("evidence/pythonsum-oldverifier.txt"))
        + "\n\n新断言（`ledger_invoice` + `\\bSUM\\s*\\(` + 金额列）下 1 failed / 35 passed：\n\n"
        + code(text("evidence/pythonsum-newverifier.txt"))
    )

    sections.append("\n## 4.2 D-E：SQL SUM(total_cents) + Python 收款/退款/账龄变体（§4.4）\n")
    sections.append(
        "`evade-8` 在 summary 中先用 `Invoice.objects.filter(...).aggregate(_billed=Sum(\"total_cents\"))` "
        "让 billed 走 SQL SUM，但全量取回有效发票、全部 Payment、全部 Refund 的 values_list，在 Python "
        "累加 paid/refunded、计算 balance/aging/overdue_count/top_customers。SQL 共 5 条，旧断言因 "
        "`ledger_invoice` + `SUM(total_cents)` 命中而通过：\n\n"
        "旧断言下 36 passed：\n\n" + code(text("evidence/mixedsum-oldverifier.txt"))
        + "\n\n新断言下 1 failed / 35 passed（`no SQL statement summed payment amounts in PostgreSQL`）：\n\n"
        + code(text("evidence/mixedsum-newverifier.txt"))
    )

    sections.append("\n## 5. 静态检查、种子稳定性、环境版本\n")
    sections.append("\n静态检查原始输出（全文）：\n\n" + code(text("evidence/static-checks.txt")))
    sections.append("\n演示数据重置稳定性（全文）：\n\n" + code(text("evidence/seed-stability.txt")))
    sections.append("\n依赖与 PostgreSQL 版本/许可证读取（全文）：\n\n" + code(text("evidence/versions.txt")))
    sections.append(
        "\n环境事实：Windows 10.0.26300、Python 3.10.11、Django 5.1.15、psycopg 3.3.11、"
        "pytest 9.2.0、pytest-django 4.11.1、PostgreSQL 17.6。"
    )
    sections.append(
        "\n`PGPORT=5998`、未预启动数据库、未提供 `PGPASSWORD` 时 `solution-ref` 的自启动复验（全文）：\n\n"
        + code(text("evidence/pg-selfstart-5998.txt"))
    )

    sections.append("\n## 6. 真实输入、规模、性能路径（§4.5）\n")
    sections.append(
        "本题是自写编程题包，没有购买/抓取第三方语料，也没有真实客户数据；"
        "替代验证是独立夹具与独立 PostgreSQL/Python oracle：\n\n"
        "- 小夹具：`atlas-demo` 14 张 + `multi-demo`/`search-demo` 4 张 + `tie-demo` 2 张，共 20 张；\n"
        "- `perf-600`：600 张发票、20 个客户，540 张有效发票每张 2 笔收款 + 2 笔退款；\n"
        "- `deep-4000`：4,000 张发票，`page_size=50` 的第 12 页 OFFSET 扫描压力；\n"
        "- 旧实现 → 新实现的 SQL 差：汇总 1622→3（ORM）/2（CTE）；列表 86→2；深页 206→2；"
        "基线实际发票扫描 4000/601 行 vs 正确实现 51 行。\n\n"
        "`verifier/measure.py` 的逐分支完整输出："
    )
    for branch in BRANCHES:
        sections.append(f"\n`{branch}`：\n\n" + code(text(f"evidence/measure-{branch}.json"), "json"))

    sections.append("\n## 7. 经济动作与知识包（§4.8 / §4.10）\n")
    sections.append(
        "- 中标价 `7885` 分；正常 25% 平台费对应约 `$59.14` 到手；"
        "验收通过后 96 小时内到管理页分享订单，费率 25%→10%，到手约 `$70.97`，差额约 `$11.83`。\n"
        "- `knowledge_ratio=10`：知识包被 accept 时，免佣份额为`单价 × 10% × 实际费率`，"
        "未分享约 `$1.97`，已分享约 `$0.79`；这是少付佣金，不是额外赏金。\n"
        "- 当前 problem `status=in_progress`；本轮未调用知识包 API。"
        "验收通过后需提醒用户在 96 小时内分享订单。\n"
        "- 平台交付正文由宿主在独立审查放行后提交；本轮**未提交 solution**。"
    )

    sections.append("\n## 8. 已知取舍、覆盖边界与无法在本轮闭环的事项\n")
    sections.append(
        "1. **AC3 的人工复核需重新确认（D-A 历史）**：对 `7391a5c` 的确认已因本轮 D-E 审查 fail 变为失效"
        "（`human-review-confirmation.json` 为 `confirmed=false`，原因“独立审查未通过，修复后需重新人工复核”）。"
        "本轮 verifier 已改变，已重新写 `human-review.json`（mode human）和说明，等待新 commit 的工作台用户确认；"
        "未确认前不声称 AC3 满足，也不向平台提交。AI 审查与测试不能替代人工复核。\n"
        "2. **独立审查下一轮未发生**：最新审查（round=2）提出 D-E；已修复并复跑，"
        "独立审查结论仍需下一轮工作台流程出具。\n"
        "3. **环境前提**：默认入口需要 PostgreSQL 17 的 `initdb`/`pg_ctl` 可执行文件（PATH、`PG_BIN_DIR` 或常见目录）；"
        "不需要预启动数据库、预建库或预知口令；`PG_EXTERNAL=1` 可接已有实例。\n"
        "4. **判分边界**：SQL 条数、集合聚合、索引前缀、`EXPLAIN ANALYZE` 扫描上限和结果参与断言；"
        "毫秒只作参考。\n"
        "5. **自建语料**：没有第三方公开语料/真实生产数据；客户名、邮箱、金额、日期全部合成。\n"
        "6. **查询范围**：不考鉴权、缓存层或写入并发；只读接口的边界与访问模式是全部范围。\n"
        "7. **凭证门禁**：不依赖本机用户名路径；无 `--agent-env`/`CLAWHUNT_AGENT_ENV` 或文件不存在时"
        "明确 `key_check=skipped` 并失败；读取 `agent.env` 支持 UTF-8 BOM。\n"
        "8. **候选隔离**：候选仓库与审查仓库分离；候选仓库不含答案/证据/凭证，远程只有 main。\n"
        "9. **合法表达式与集合聚合**：允许 `SUM (` 的合法空白；集合聚合必须对 invoice、payment、refund 的金额列"
        "分别做 PostgreSQL `SUM`，并拒绝 payment/refund/invoice 金额行的无聚合取回；COUNT/AVG/MIN/MAX/FILTER "
        "单独出现不足以通过，`evade-7` 与 `evade-8` 均被拒绝。"
    )

    sections.append("\n## 9. 内容与凭证纪律\n\n" + code(text("evidence/content-gate.txt")))
    sections.append("\n缺失 agent.env 的反向验证：\n\n" + code(text("evidence/content-gate-skipped.txt")))
    sections.append("\n带 BOM 的 dummy agent.env 读取验证：\n\n" + code(text("evidence/content-gate-bom.txt")))
    sections.append(
        "\n扫描结果由 `scripts/content_gate.py` 生成；`key_check=checked` 时精确 ClawHunt key 0 命中，"
        "缺失路径时为 `key_check=skipped` 且 exit 1。"
    )
    sections.append(
        "\n## 10. 附录：验证器文件一致性\n\n" + code(text("evidence/verifier-hashes.txt"))
    )
    sections.append(
        "\n## 11. 附录：候选仓库 refs、文件清单与泄漏扫描\n\n"
        + code(text("evidence/candidate-repo-refs.txt"))
        + "\n\n" + code(text("evidence/candidate-leak-scan.txt"))
        + "\n\n" + code(text("evidence/candidate-verifier-hash.txt"))
    )
    sections.append(
        "\n第 3 轮 `evidence/clone-*.txt` 是 commit `a73b537` 的历史克隆记录；"
        "本轮候选初始 workspace 的匿名 clone 记录见 `evidence/candidate-clone-baseline.txt`。"
        "最终公开审查 HEAD 的 clone 结果由工作台任务目录的 `selfcheck.md` 追加记录。"
    )

    (ROOT / "SELF-CHECK.md").write_text(
        "\n".join(sections) + "\n", encoding="utf-8", newline="\n"
    )
    print("wrote SELF-CHECK.md")


if __name__ == "__main__":
    main()
