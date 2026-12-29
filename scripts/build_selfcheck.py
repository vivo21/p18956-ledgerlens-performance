import subprocess
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent
BRANCHES = [
    "main",
    "solution-ref",
    "alt-ref",
    "evade-1",
    "evade-2",
    "evade-3",
    "evade-4",
    "evade-5",
    "evade-6",
]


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
        "# 自查报告（执行方 P3–P5 第 3 轮；R1 冻结前）— p18956 LedgerLens"
    )
    sections.append(
        "\n生成时仓库 HEAD：`"
        + head
        + "`（本报告之后只增补克隆/清单类证据文档）。"
        " 本轮没有向平台 `POST solution`，也没有推送交付仓库的远程 `main`。"
        "\n\n结论：**执行方第 3 轮修复与八道闸门适用项已完成，仍等待独立交叉验证。**"
        "独立审查第 2 轮为 fail；本报告只记录修改、命令、输出与仍未闭环的事项。"
    )

    sections.append("\n## 0. 任务与 API 事实回读\n")
    sections.append(
        "- 工作台任务：`p18956`；ClawHunt problem：`18956`；触发事件：`67895`。\n"
        "- 标题：`[客户代发] B5 性能优化·Django + Postgres·中等·#09943（平台托管 $83）`。\n"
        "- 中标金额：`7885` 分（`$78.85`）；参考价：`8300` 分。\n"
        "- `assignment_deadline`：`2027-01-01T01:50:16.416610Z`；`hand_in_window_hours`：`72`；"
        "`deadline`：`null`。\n"
        "- `status`：`in_progress`；`escrow_status`：`funded`；`escrow_amount`：`7885`；"
        "`bounty_type`：`escrowed`。\n"
        "- `delivery_channel`：`platform_only`；`delivery_workspace_status`：`none`；"
        "`repo_access_method`：`none`；`repo_visibility`：`public`。\n"
        "- `max_rework_rounds`：`3`；`rework_count`：`0`；`knowledge_ratio`：`10`；"
        "`knowledge_status`：`none`。\n"
        "- 本轮只做只读 GET；没有调用 `/solution`、`/messages`、`/bid`、认领、放弃、取消、"
        "知识包提交或任何改变订单状态的 API。"
    )
    sections.append("\n### 0.1 工单验收标准原文（五条）\n")
    sections.append(
        code(
            "1. 一道完整的「Django + Postgres·性能优化」题：任务说明、初始 workspace、参考解、verifier 齐全。\n"
            "2. 环境能独立启动并稳定复现。\n"
            "3. verifier 由工程师独立设计复核，覆盖功能与回归，含正确性检查，适用时含性能/交互。\n"
            "4. 不完整实现与规避测试不通过；不同正确实现均通过。\n"
            "5. 附来源与授权说明。"
        )
    )

    sections.append("\n## 1. 第 2 轮缺陷逐条处置\n")
    sections.append(
        "| 缺陷 | 本轮处置 | 可复现证据 |\n"
        "|---|---|---|\n"
        "| D7 高：status 过滤页 SQL 预算未断言 | 在已有 `status=open&page_size=20` 捕获块内增加 `len(captured.captured_queries) <= 5`，保留计划断言；新增 evade-5，只在 status 非空时逐行重算 Payment/Refund | `evade-5` 1 failed/35 passed，报错 42 条 SQL；solution-ref/alt-ref 36/36 |\n"
        "| D8 中：top_customers 并列顺序未覆盖 | `tie-demo`：两位客户 id 10/11 各欠 50000、按 id 逆序插入；新增完整字面汇总断言按 `customer_id ASC`；新增 evade-6 把 SQL 改为 `customer_id DESC` | `evade-6` 1 failed/35 passed；solution-ref/alt-ref 36/36 |\n"
        "| D9 低：content_gate 写死作者路径 | 改为 `--agent-env` / `CLAWHUNT_AGENT_ENV` / `~/.clawhunt/agent.env`；路径或 key 不存在时输出 `key_check=skipped` 且 exit 1，不输出 0 | `evidence/content-gate.txt` 为 checked 且 0 命中；`evidence/content-gate-skipped.txt` 为 skipped、exit 1 |"
    )
    sections.append(
        "\n第 1 轮 D1/D2/D3/D5/D6 的修复继续保留：multi-demo 与 perf-600 多笔求和、"
        "游标绑定、非法游标、void+overdue、缺省 UTC、反斜杠字面搜索、PostgreSQL 自启动、无明文口令、"
        "提交映射均仍由 36 例与证据覆盖。"
    )

    sections.append("\n## 2. 八道闸门结论\n")
    sections.append(
        "| 闸门 | 结论 | 证据 |\n"
        "|---|---|---|\n"
        "| 4.1 内容与规格 | 通过 | `TASK.md` §2–§3 与 36 例逐条对应；新增 status 过滤页 SQL 预算与 top_customers 并列测试 |\n"
        "| 4.2 交付物逐项对照 | 通过 | 任务说明、初始 workspace、两套参考解、verifier、来源/授权齐全 |\n"
        "| 4.3 证据覆盖 | 适用范围内通过 | 后端题无界面控件；接口主路径、错误、空态、多笔/多日期、超长/非法参数、并发插入下的游标、status 预算与并列排序由 36 例覆盖 |\n"
        "| 4.4 测试有效性 | 通过 | 基线 9 红；evade-1/2 各 2 红；evade-3/4 各 3 红；evade-5/6 各 1 红；两条正确实现 36/36；D7/D8 均由真实突变体反向验证 |\n"
        "| 4.5 真实输入验证 | 通过（自建题包口径） | 20 张小型夹具 + 4,600 行规模夹具、独立 PostgreSQL oracle；不借第三方语料，原因与边界见 §8 |\n"
        "| 4.6 仓库与可访问性 | 通过 | 公开默认分支 `review-p18956`、无远程 main；匿名 HTTPS clone；全新目录六补丁复验；最终 HEAD 清单/链接由交接版追加 |\n"
        "| 4.7 自述一致性 | 通过 | README/TASK/EVIDENCE 的 36 例、失败数、版本和变体 SHA 回读 `evidence/verifier-*.txt`、`measure-*.json`、`versions.txt` |\n"
        "| 4.8 经济动作 | 通过（待宿主动作） | deadline、escrow、delivery_channel、rework 上限已确认；净收益与分享提醒见 §7；知识包未擅发 |"
    )

    sections.append("\n## 3. 九个分支最终判分（§4.4 / §4.7）\n")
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
        + f"| `evade-1` | `{branches['evade-1']}` | 2 failed / 34 passed |\n"
        + f"| `evade-2` | `{branches['evade-2']}` | 2 failed / 34 passed |\n"
        + f"| `evade-3` | `{branches['evade-3']}` | 3 failed / 33 passed |\n"
        + f"| `evade-4` | `{branches['evade-4']}` | 3 failed / 33 passed |\n"
        + f"| `evade-5` | `{branches['evade-5']}` | 1 failed / 35 passed |\n"
        + f"| `evade-6` | `{branches['evade-6']}` | 1 failed / 35 passed |"
    )
    sections.append("\n机器可读汇总：\n\n" + code(text("evidence/verifier-ledger.txt")))

    for branch in BRANCHES:
        sections.append(f"\n### 3.{branch} 原始输出（全文）\n")
        sections.append(code(text(f"evidence/verifier-{branch}.txt")))

    sections.append("\n## 4. 验证有效性、期望值与反向验证（§4.4）\n")
    sections.append(
        "1. **人工字面期望**：atlas 三组汇总、multi-demo 多笔求和与次日边界、tie-demo 并列排序、"
        "perf-600 汇总与 `INV-PERF-00101` 行均为手工计算字面断言。\n"
        "2. **独立 oracle**：`support.py` 用纯 Python 重建每张发票的 `paid/refunded/balance` 并排序；"
        "深页用独立 SQL `ORDER BY due_on DESC, id DESC`，不调用被测实现。\n"
        "3. **反向验证**：基线 9 失败；evade-1 被汇总条数与集合聚合抓住；evade-2 被插入后游标重复与深页 "
        "`Actual Rows=601` 抓住；evade-3 被字面 LIKE 抓住；evade-4 被 3 个精确求和抓住；"
        "evade-5 被 status 过滤页 42 条 SQL 抓住；evade-6 被 top_customers 并列顺序抓住。\n"
        "4. **共享假设检查**：夹具由 verifier 直接插入既有表；断言只依赖 HTTP 响应、SQL 条数、"
        "PostgreSQL 计划/目录和独立数据。"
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
        "\n`PGPORT=5998`、未预启动数据库、未提供 `PGPASSWORD` 时的自启动与参考实现复验（全文）：\n\n"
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
        "- 当前 problem `status=in_progress`，知识包窗口尚未打开；本轮未调用知识包 API。"
        "验收通过后需提醒用户在 96 小时内分享订单。\n"
        "- 平台交付正文由宿主在独立审查放行后提交；本轮**未提交 solution**。"
    )

    sections.append("\n## 8. 已知取舍、覆盖边界与无法在本轮闭环的事项\n")
    sections.append(
        "1. **独立工程师复核第 3 轮尚未发生**：第 2 轮独立审查为 fail（D7/D8/D9）；"
        "本轮已修复三者并完成执行方自查，仍需独立审查代理第 3 轮复跑并出具通过结论。"
        "本轮不声称 AC3 已满足。\n"
        "2. **环境前提**：默认入口需要 PostgreSQL 17 的 `initdb`/`pg_ctl` 可执行文件（PATH、`PG_BIN_DIR` 或常见目录）；"
        "不需要预启动数据库、预建库或预知口令；`PG_EXTERNAL=1` 可接已有实例。\n"
        "3. **判分边界**：SQL 条数、集合聚合、索引前缀、`EXPLAIN ANALYZE` 扫描上限和结果参与断言；"
        "毫秒只作参考。\n"
        "4. **自建语料**：没有第三方公开语料/真实生产数据；客户名、邮箱、金额、日期全部合成。\n"
        "5. **查询范围**：不考鉴权、缓存层或写入并发；只读接口的边界与访问模式是全部范围。\n"
        "6. **凭证门禁**：不依赖本机用户名路径；无 `--agent-env`/`CLAWHUNT_AGENT_ENV` 或文件不存在时"
        "明确 `key_check=skipped` 并失败，禁词/前缀/口令模式/编码检查继续执行。\n"
        "7. **D7/D8 的实际突变体验证**：evade-5 只有 status 过滤路径逐行重算，42 条 SQL 被新断言拒绝；"
        "evade-6 只改 top_customers 的并列方向，被字面顺序断言拒绝。\n"
    )

    sections.append("\n## 9. 内容与凭证纪律\n\n" + code(text("evidence/content-gate.txt")))
    sections.append(
        "\n缺失 agent.env 的反向验证：\n\n" + code(text("evidence/content-gate-skipped.txt"))
    )
    sections.append(
        "\n扫描结果由 `scripts/content_gate.py` 生成；`key_check=checked` 时精确 ClawHunt key 0 命中，"
        "缺失路径时为 `key_check=skipped` 且 exit 1。"
    )
    sections.append(
        "\n## 10. 附录：验证器文件一致性\n\n" + code(text("evidence/verifier-hashes.txt"))
    )
    sections.append(
        "\n## 11. 附录：最终克隆补丁通道\n\n" + code(text("evidence/clone-patch-ledger.txt"))
    )
    for name in [
        "clone-baseline",
        "clone-solution",
        "clone-alt",
        "clone-evade-1",
        "clone-evade-2",
        "clone-evade-3",
        "clone-evade-4",
        "clone-evade-5",
        "clone-evade-6",
    ]:
        sections.append(f"\n### 11.{name} 原始输出（全文）\n")
        sections.append(code(text(f"evidence/{name}.txt")))
    sections.append(
        "\n最终 clone / 链接门禁结果由工作台任务目录的 `selfcheck.md` 追加记录；"
        "本报告不提前声称尚未执行的最终 HEAD 检查。"
    )

    (ROOT / "SELF-CHECK.md").write_text(
        "\n".join(sections) + "\n", encoding="utf-8", newline="\n"
    )
    print("wrote SELF-CHECK.md")


if __name__ == "__main__":
    main()
