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
        "# 自查报告（执行方 P3–P5 第 2 轮；R1 冻结前）— p18956 LedgerLens"
    )
    sections.append(
        "\n生成时仓库 HEAD：`"
        + head
        + "`（本报告之后只增补克隆/清单类证据文档）。"
        " 本轮没有向平台 `POST solution`，也没有推送交付仓库的远程 `main`。"
        "\n\n结论：**执行方第 2 轮修复与八道闸门适用项已完成，仍等待独立交叉验证。**"
        "独立审查第 1 轮为 fail；本报告只记录修改、命令、输出与仍未闭环的事项，"
        "不把下一轮审查结论提前写入。"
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
        "- 本轮只做了只读 GET；没有调用 `/solution`、`/messages`、`/bid`、认领、放弃、取消、"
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

    sections.append("\n## 1. 第 1 轮缺陷逐条处置\n")
    sections.append(
        "| 缺陷 | 本轮处置 | 可复现证据 |\n"
        "|---|---|---|\n"
        "| D1 高：多笔收款/退款被 MIN 绕过 | 小夹具新增 `multi-demo` 多笔收款/退款与 UTC 边界；`perf-600` 每张有效发票改为 2 笔收款 + 2 笔退款；新增 3 个逐字段字面断言；新增 `evade-4`（MIN 代替 SUM） | `verifier/support.py`、`verifier/test_contract.py`、`verifier/test_performance.py`；`evade-4` 在 35 例中 3 失败、32 通过 |\n"
        "| D2 中：游标绑定、非法游标、void+overdue、缺省 as_of、反斜杠未覆盖 | 扩展游标绑定断言为 status/overdue/q/as_of；新增多种损坏/错版本/错类型游标；新增 void + overdue、缺省 UTC 日期、反斜杠混合字面搜索；TASK 明确写入反斜杠规则 | `verifier/test_pagination.py`、`verifier/test_robustness.py`、`verifier/test_contract.py`、`TASK.md` §2.2/§2.4/§5 |\n"
        "| D3 中：PostgreSQL 不能自启动 | `verifier/run.py` 默认用 `initdb`/`pg_ctl` 在临时目录启动隔离 PostgreSQL 17，随机口令、运行结束停止；`PG_EXTERNAL=1` 可切换已有实例 | `verifier/pgruntime.py`、`verifier/run.py`；`PGPORT=5998` 无预启动服务时 35 passed |\n"
        "| D4 中：工程师独立复核记录缺失 | 执行方不能自签；D1/D2/D3 修复后由独立审查代理复跑、出具下一轮结论并将报告纳入可访问交付说明 | 留给工作台独立审查流程；本轮不声称 AC3 已满足 |\n"
        "| D5 低：明文数据库口令 | 移除 settings/run/measure/SOURCES 中的默认口令；每次运行的集群口令随机生成；新增 `scripts/content_gate.py` 扫描 `PGPASSWORD` 字面量及旧口令模式 | `scripts/content_gate.py`、`SOURCES.md`、`evidence/content-gate.txt`；扫描命中 0 |\n"
        "| D6 低：历史 SHA/分支表述不清 | README 增加提交与证据映射表，明确 `main` 仅本地、远程默认 `review-p18956`；EVIDENCE 逐项标注证据生成 commit；不再把不存在的远程 `main` 当作可 checkout 分支 | `README.md` 分支表与提交映射、`EVIDENCE.md` §1/§6 |"
    )

    sections.append("\n## 2. 八道闸门结论\n")
    sections.append(
        "| 闸门 | 结论 | 证据 |\n"
        "|---|---|---|\n"
        "| 4.1 内容与规格 | 通过 | `TASK.md` §2–§3 与 35 例逐条对应；覆盖空集、多笔求和、UTC 多笔边界、负数余额、100 字符边界、反斜杠/通配符字面量 |\n"
        "| 4.2 交付物逐项对照 | 通过 | 任务说明、初始 workspace、两套参考解、verifier、来源/授权均有实体文件 |\n"
        "| 4.3 证据覆盖 | 适用范围内通过 | 本题是 Django 后端题，无界面/抽屉/弹窗控件；接口主路径、错误、空态、多笔多日期、超长/非法参数、并发插入下的游标均由 35 例覆盖 |\n"
        "| 4.4 测试有效性 | 通过 | 基线 9 红；evade-1/2 各 2 红；evade-3/4 各 3 红；MIN 变体在新增求和测试失败；两条正确实现 35/35；期望值含人工字面量和独立 SQL/Python oracle |\n"
        "| 4.5 真实输入验证 | 通过（自建题包口径） | 18 张小夹具 + 4,600 行规模夹具、独立 PostgreSQL oracle、确定性 seed 两次业务校验和相同；不借第三方语料，原因与边界见 §8 |\n"
        "| 4.6 仓库与可访问性 | 通过 | 公开默认分支 `review-p18956`、无远程 main；匿名 HTTPS clone；全新目录补丁复验；最终 HEAD 的清单/链接结果由交接版追加 |\n"
        "| 4.7 自述一致性 | 通过 | README/TASK/EVIDENCE 的 35 例、失败数、版本和变体 SHA 已回读 `evidence/verifier-*.txt`、`measure-*.json`、`versions.txt`；历史证据 commit 有映射表 |\n"
        "| 4.8 经济动作 | 通过（待宿主动作） | 已确认 deadline、escrow、delivery_channel、rework 上限；净收益与分享提醒见 §7；知识包未擅发 |"
    )

    sections.append("\n## 3. 七个分支最终判分（§4.4 / §4.7）\n")
    sections.append(
        "执行命令（每个分支都在真实 checkout 上）：\n\n"
        + code(
            "git checkout <branch>\n"
            "python verifier/run.py 2>&1 | tee <branch-output.txt>"
        )
        + "\n\n`run.py` 先用 `verifier/pgruntime.py` 启动隔离 PostgreSQL 17，再执行 "
        "`pytest -p no:cacheprovider --create-db -vv --tb=short`；每次删除重建测试库。"
    )
    sections.append(
        "| 分支 | commit | 结果 |\n|---|---|---|\n"
        + f"| `main` | `{branches['main']}` | 9 失败 / 26 通过（35） |\n"
        + f"| `solution-ref` | `{branches['solution-ref']}` | 35 passed |\n"
        + f"| `alt-ref` | `{branches['alt-ref']}` | 35 passed |\n"
        + f"| `evade-1` | `{branches['evade-1']}` | 2 failed / 33 passed |\n"
        + f"| `evade-2` | `{branches['evade-2']}` | 2 failed / 33 passed |\n"
        + f"| `evade-3` | `{branches['evade-3']}` | 3 failed / 32 passed |\n"
        + f"| `evade-4` | `{branches['evade-4']}` | 3 failed / 32 passed |"
    )
    sections.append("\n机器可读汇总：\n\n" + code(text("evidence/verifier-ledger.txt")))

    for branch in BRANCHES:
        sections.append(f"\n### 3.{branch} 原始输出（全文）\n")
        sections.append(code(text(f"evidence/verifier-{branch}.txt")))

    sections.append("\n## 4. 验证有效性、期望值与反向验证（§4.4）\n")
    sections.append(
        "1. **人工字面期望**：`test_contract.py` 的三组 atlas 汇总、列表字段、`multi-demo` 收款/退款总和 "
        "与 `2027-01-01` 边界是手工计算并写死的字典；`test_performance.py` 另写死 `perf-600` 的汇总字段与"
        "`q=INV-PERF-00101` 行。\n"
        "2. **独立 oracle**：`support.py` 用纯 Python 重建每张发票的 `paid/refunded/balance` 并排序；"
        "深页比对用独立 SQL `ORDER BY due_on DESC, id DESC`，不调用被测实现。\n"
        "3. **反向验证**：基线 9 失败；`evade-1` 被汇总条数与集合聚合抓住；`evade-2` 被插入后游标重复与深页 "
        "`Actual Rows=601` 抓住；`evade-3` 被 `q=%`/`q=_`/反斜杠字面搜索抓住；`evade-4` 被 3 个精确求和测试抓住。"
        "两套正确实现使用不同 SQL、不同索引名、不同游标编码，均 35/35。\n"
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
        "- 小夹具：`atlas-demo` 14 张 + `multi-demo`/`search-demo` 6 张，含 2 笔收款与 2 笔退款、"
        "UTC 边界、void 带余额和反斜杠名称；\n"
        "- `perf-600`：600 张发票、20 个客户，540 张有效发票每张都有 2 笔收款与 2 笔退款；\n"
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
        "1. **独立工程师复核未在本会话发生**：AC3 的工程师独立设计复核只能由工作台独立审查代理完成；"
        "本轮已修复 D1/D2/D3/D5/D6，D4 要等下一轮独立复跑并出具通过结论，不能自签。\n"
        "2. **环境前提**：默认入口需要 PostgreSQL 17 的 `initdb`/`pg_ctl` 可执行文件（PATH、`PG_BIN_DIR` 或常见安装目录）；"
        "不再需要预启动的数据库实例、预建数据库或预知口令。没有内置 Docker 镜像；"
        "已有 PostgreSQL 可用 `PG_EXTERNAL=1` 与调用者提供的 `PG*` 环境变量接入。\n"
        "3. **判分边界**：断言 SQL 条数、集合聚合、索引前缀、`EXPLAIN ANALYZE` 扫描上限和结果；"
        "不拿毫秒作通过条件。\n"
        "4. **自建语料**：没有第三方公开语料/真实生产数据；客户名、邮箱、金额、日期全部合成。\n"
        "5. **查询范围**：本题不考鉴权、缓存层或写入并发；只读接口的边界与访问模式是全部范围。\n"
        "6. **种子重置**：`seed_demo --reset` 先删发票/客户再删 workspace；连续两次均 exit 0，"
        "排除代理 id 后的业务键 MD5 相同；代理 id 每次重置重新分配。\n"
        "7. **判分器反过拟合**：`status=open` 计划断言只要求无 Sort、无 Seq Scan 且目录有复合索引，"
        "不强制规划器必须选择某条索引；`invoices` 深页以真实扫描行数而非耗时判定。\n"
        "8. **D6 文档口径**：历史证据文件保留其生成时 commit，正文提供映射；最终公开 HEAD 由远程 "
        "`review-p18956` 与 `delivery.json` 的 `commit_sha` 回读。\n"
    )

    sections.append("\n## 9. 内容与凭证纪律\n\n" + code(text("evidence/content-gate.txt")))
    sections.append(
        "\n扫描结果已纳入 `scripts/content_gate.py`：禁词、ClawHunt API key 精确值、Agent key 前缀、"
        "`PGPASSWORD` 字面量、旧本地口令模式、CR/BOM 均为 0。"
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
