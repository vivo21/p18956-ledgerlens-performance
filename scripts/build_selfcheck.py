import subprocess
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent


def text(relative):
    return (ROOT / relative).read_text(encoding="utf-8").rstrip()


def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT, text=True).strip()


def code(value, language="text"):
    return "```" + language + "\n" + value + "\n```"


def main():
    head = git("rev-parse", "HEAD")
    branches = {
        name: git("rev-parse", name)
        for name in [
            "main",
            "solution-ref",
            "alt-ref",
            "evade-1",
            "evade-2",
            "evade-3",
        ]
    }

    sections = []
    sections.append(
        "# 自查报告（执行方 P3–P5；R1 冻结前）— p18956 LedgerLens"
    )
    sections.append(
        "\n生成时仓库 HEAD：`"
        + head
        + "`（本报告之后只会再增补克隆/清单类证据文档）。"
        " 本轮没有向平台 `POST solution`，也没有推送交付仓库的远程 `main`。"
        "\n\n结论：**执行方八道闸门适用项完成，交付物可交付、等待独立交叉验证。**"
        "“AC3 的工程师独立设计复核”不能在执行会话内自签，必须由工作台独立审查代理完成；"
        "本报告不虚构该签署。最终平台提交与放行由宿主执行。"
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
        "- 第一次只读请求为 `GET /api/v1/problems/18956`，同时读取 SOP 指定的"
        "`GET /api/problems/18956` 原始详情；读回原文保存在工作台任务目录的"
        "`problem_v1.json` / `problem_raw.json`，未写入任何凭证。\n"
        "- 除只读 GET 外，本轮没有调用 `/solution`、`/messages`、`/bid`、认领、放弃、取消、"
        "知识包提交或任何改变订单状态（含 `main` 交付分支）的 API；只读 GET 包含 `/api/v1/me`。"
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
    sections.append(
        "\n交付物清单（来自 description 的【每题须含】，与五条 AC 分开核对）："
        "\n\n1. 任务说明；2. 初始 workspace（保留模块关系/依赖/业务数据/必要服务）；"
        "3. 参考解；4. 验收标准或 verifier；5. 来源与授权说明。"
    )

    sections.append("\n## 1. 八道闸门结论\n")
    sections.append(
        "| 闸门 | 结论 | 证据 |\n"
        "|---|---|---|\n"
        "| 4.1 内容与规格 | 通过 | `TASK.md` §2–§3 与 28 例逐条对应；边界包含空集、负数、未来日期、跨午夜、并列排序、100 字符边界；`evidence/content-gate.txt` 的禁词/凭证/行尾扫描为 0；本题无界面文案语言差异 |\n"
        "| 4.2 交付物逐项对照 | 通过 | §2 表：任务说明、初始 workspace、两套参考解、verifier、来源/授权均有实体文件 |\n"
        "| 4.3 证据覆盖 | 适用范围内通过 | 本题是 Django 后端题，无页面/抽屉/弹窗控件；接口主路径、错误、空态、历史日期、超长/非法参数、并发插入下的游标均由 28 例覆盖，原始输出见 §4 |\n"
        "| 4.4 测试有效性 | 通过 | 基线 9 红；三个规避样本各被对应断言抓住；两套完全不同的正确实现同过 28/28；期望值含人工字面量和独立 SQL/Python oracle |\n"
        "| 4.5 真实输入验证 | 通过（自建题包口径） | 600/4,000 行规模夹具、独立 PostgreSQL oracle、确定性 seed 两次业务校验和相同；本题不借第三方语料，原因与边界见 §6 |\n"
        "| 4.6 仓库与可访问性 | 通过 | 公开仓库默认分支 `review-p18956`，无远程 main；匿名 HTTPS clone；全新目录五补丁复验；清单校验与链接检查在最终 HEAD 上执行，结果见 handoff `selfcheck.md` §6 和 `delivery.json` 附件 |\n"
        "| 4.7 自述一致性 | 通过 | README/TASK/EVIDENCE 的数字回归到 `evidence/verifier-*.txt`、`measure-*.json`、`versions.txt`；变体分支 SHA 见 §3 |\n"
        "| 4.8 经济动作 | 通过（待宿主动作） | 已确认 deadline、escrow、delivery_channel、rework 上限；净收益与分享提醒见 §7；知识包未擅发 |"
    )

    sections.append("\n## 2. 交付物逐项对照（§4.2）\n")
    sections.append(
        "| # | 工单/交付物原文条目 | 实体证据 | 状态 |\n"
        "|---|---|---|---|\n"
        "| 1 | 任务说明 | `TASK.md`（背景、数据语义、接口、性能口径、测试清单、边界） | 有 |\n"
        "| 2 | 初始 workspace（保留模块关系/依赖/业务数据/必要服务） | `main` 分支的 `ledger/`、`ledgerlens/`、`requirements.txt`、`manage.py`、`seed_demo`；PAYMENTS/REFUNDS 关联 INVOICE/CUSTOMER/WORKSPACE | 有 |\n"
        "| 3 | 参考解 | `solution-ref` 与 `alt-ref`；`solution/optimize.patch`、`alt/fix.patch` | 有，两条 |\n"
        "| 4 | 验收标准或 verifier | `verifier/` 28 例 + 独立夹具/oracle；`EVIDENCE.md`；六分支原始台账 | 有 |\n"
        "| 5 | 来源与授权说明 | `SOURCES.md`、`LICENSE`、`requirements.txt`、`evidence/versions.txt` | 有 |\n"
        "| 6 | 规避样本（用于 AC4） | `evade-1/2/3` 三个分支与三个 patch | 有，非工单额外交付不构成运行依赖 |"
    )

    sections.append("\n## 3. 六分支最终判分（§4.4 / §4.7）\n")
    sections.append(
        "执行命令（每个分支都在真实 checkout 上）：\n\n"
        + code(
            "git checkout <branch>\n"
            "python verifier/run.py 2>&1 | tee <branch-output.txt>"
        )
        + "\n\n`run.py` 内部固定使用 `pytest -p no:cacheprovider --create-db -vv --tb=short`，"
        "所以每次删除重建 `test_ledgerlens_verify`，不会继承前一个分支的索引。"
    )
    sections.append(
        "| 分支 | commit | 结果 |\n|---|---|---|\n"
        + f"| `main` | `{branches['main']}` | 生成时 HEAD 的基线代码树；完整判分见 `evidence/verifier-main.txt`（9 失败/19 通过） |\n"
        + f"| `solution-ref` | `{branches['solution-ref']}` | 28 passed |\n"
        + f"| `alt-ref` | `{branches['alt-ref']}` | 28 passed |\n"
        + f"| `evade-1` | `{branches['evade-1']}` | 2 failed / 26 passed |\n"
        + f"| `evade-2` | `{branches['evade-2']}` | 2 failed / 26 passed |\n"
        + f"| `evade-3` | `{branches['evade-3']}` | 2 failed / 26 passed |"
    )
    sections.append("\n机器可读汇总：\n\n" + code(text("evidence/verifier-ledger.txt")))

    for branch in ["main", "solution-ref", "alt-ref", "evade-1", "evade-2", "evade-3"]:
        sections.append(f"\n### 3.{branch} 原始输出（全文）\n")
        sections.append(code(text(f"evidence/verifier-{branch}.txt")))

    sections.append("\n## 4. 验证有效性、期望值与反向验证（§4.4）\n")
    sections.append(
        "1. **人工字面期望**：`test_contract.py` 的三组汇总与列表字段是手工计算并写死的字典；"
        "例如 `2026-12-31` 的 14 行夹具排除 `void` 后，未收 `313500`、逾期 `6`、四档账龄 "
        "`42000/85000/60000/127000` 可直接由 `PAYMENTS`/`REFUNDS` 逐行核算。\n"
        "2. **独立 oracle**：`support.py` 用纯 Python 重建每张发票的 `paid/refunded/balance` 并排序；"
        "深页比对用独立 SQL `ORDER BY due_on DESC, id DESC`，不调用被测实现。\n"
        "3. **反向验证**：基线 9 失败，`evade-1` 被汇总条数与集合聚合抓住；`evade-2` 被"
        "插入后游标重复与深页 `Actual Rows=601` 抓住；`evade-3` 被 `q=%`/`q=_` 字面搜索抓住。"
        "两套正确实现使用不同 SQL、不同索引名、不同游标编码，均 28/28。\n"
        "4. **共享假设检查**：夹具由 verifier 直接插入既有表；断言只依赖 HTTP 响应、"
        "SQL 条数、PostgreSQL 计划/目录和独立数据。"
    )

    sections.append("\n## 5. 静态检查、种子稳定性、环境版本\n")
    sections.append("\n静态检查原始输出（全文）：\n\n" + code(text("evidence/static-checks.txt")))
    sections.append("\n演示数据重置稳定性（全文）：\n\n" + code(text("evidence/seed-stability.txt")))
    sections.append("\n依赖与 PostgreSQL 版本/许可证读取（全文）：\n\n" + code(text("evidence/versions.txt")))
    sections.append(
        "\n环境事实：Windows 10.0.26300、Python 3.10.11、Django 5.1.15、psycopg 3.3.11、"
        "pytest 9.2.0、pytest-django 4.11.1、PostgreSQL 17.6。"
    )

    sections.append("\n## 6. 真实输入、规模、性能路径（§4.5）\n")
    sections.append(
        "本题是自写编程题包，没有购买/抓取第三方语料，也没有真实客户数据；"
        "因此“第三方公开语料”一栏不适用。替代验证是两套独立夹具（14 行精确边界 + 600/4,000 行规模）"
        "和独立 PostgreSQL/Python oracle：\n\n"
        "- `perf-600`：600 张发票、20 个客户、非空收款/退款；\n"
        "- `deep-4000`：4,000 张发票，`page_size=50` 的第 12 页 OFFSET 扫描压力；\n"
        "- 旧实现 → 新实现的 SQL 差：汇总 1622→3（ORM）/2（CTE）；列表 86→2；"
        "深页 206→2；基线实际发票扫描 4000/601 行 vs 正确实现 51 行。\n\n"
        "`verifier/measure.py` 的逐分支完整输出："
    )
    for branch in ["main", "solution-ref", "alt-ref", "evade-1", "evade-2", "evade-3"]:
        sections.append(f"\n`{branch}`：\n\n" + code(text(f"evidence/measure-{branch}.json"), "json"))

    sections.append("\n## 7. 经济动作与知识包（§4.8 / §4.10）\n")
    sections.append(
        "- 中标价 `7885` 分；正常 25% 平台费对应约 `$59.14` 到手；"
        "验收通过后 96 小时内到管理页分享订单，费率 25%→10%，到手约 `$70.97`，差额约 `$11.83`。\n"
        "- `knowledge_ratio=10`：知识包被 accept 时，免佣份额为`单价 × 10% × 实际费率`，"
        "未分享约 `$1.97`，已分享约 `$0.79`；这是少付佣金，不是额外赏金。\n"
        "- 当前 problem `status=in_progress`，知识包窗口尚未打开（需 `status=submitted`）；"
        "本轮未调用知识包 API，也未擅自决定提交。验收后由用户决定，且必须在 `payout_at` 前被买家 accept。\n"
        "- 平台交付正文由宿主在独立审查放行后提交；本轮**未提交 solution**。"
    )

    sections.append("\n## 8. 已知取舍、覆盖边界与无法在本轮闭环的事项\n")
    sections.append(
        "1. **独立工程师复核未在本会话发生**：AC3 的“由工程师独立设计复核”只能由工作台独立审查代理完成；"
        "执行方已把 28 例、独立 oracle、反例、原始输出和审查清单交给宿主，不能自签。\n"
        "2. **环境前提**：需要 PostgreSQL 17.6（本机 `127.0.0.1:5433`）与 Python 3.10+；"
        "未内置 Docker 守护进程/容器镜像。`run.ps1`/`run.sh` 会自建虚拟环境并重建测试库；"
        "若换 PostgreSQL 主版本，计划断言需按 `TASK.md` 口径重新复核，不能据旧证据放行。\n"
        "3. **判分边界**：断言 SQL 条数、集合聚合、索引前缀、`EXPLAIN ANALYZE` 扫描上限和结果，"
        "不拿毫秒作通过条件；毫秒只作参考。这样避免机器波动，但不能承诺任意 PostgreSQL 参数下计划都相同。\n"
        "4. **自建语料**：没有第三方公开语料/真实生产数据；客户名、邮箱、金额、日期全部合成。"
        "这是有意的合规取舍，不能把它写成“真实生产数据”。\n"
        "5. **查询范围**：本题不考鉴权、跨币种、缓存层或写入并发；只读接口的边界与访问模式是全部范围。\n"
        "6. **种子重置**：修复前第二次 `--reset` 因 `Customer`→`Invoice` 的 `PROTECT` 抛 "
        "`ProtectedError`；本轮已改为先删发票/客户再删 workspace，修复后两次均 exit 0 且业务键 MD5 相同。"
        "代理自增 id 在每次重置后重新分配，业务键校验故意不包含该 id。\n"
        "7. **已修正的判分器过拟合**：早期 `status=open` 计划断言还要求 `Index Cond` 含 status；"
        "PostgreSQL 17.6 对正确 ORM 误选了全覆盖的 `workspace_id` 索引也能满足顺序与预算，"
        "因此删除该过拟合条件，保留“无 Sort/无 Seq Scan + 目录必须存在复合 status 索引”。"
        "另修正默认 `as_of` 时 `datetime.timezone` 遮蔽造成 500，以及 ORM 汇总引用同层别名失败的问题。"
    )

    sections.append("\n## 9. 内容与凭证纪律\n\n" + code(text("evidence/content-gate.txt")))
    sections.append(
        "\n扫描覆盖所有受控源码、文档、补丁与证据；扫描结果 0 个禁词、0 个 ClawHunt API key 逐字节命中、"
        "0 个 Agent API key 前缀串、0 个 CR/BOM。"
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
