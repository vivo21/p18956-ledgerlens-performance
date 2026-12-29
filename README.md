# LedgerLens 应收账款性能优化题（Django + Postgres）

【18956 B5 性能优化·Django + Postgres·中等】delivering / 2026-12-29

这是一个完整可运行的编程评测题包，业务、数据、测试和参考实现都为本题新写，未使用真实企业数据。
题面见 [TASK.md](TASK.md)，本仓库的逐项实测账本见 [EVIDENCE.md](EVIDENCE.md)，来源与许可见 [SOURCES.md](SOURCES.md)。

## 候选交付边界（必读）

- **候选初始 workspace**：<https://github.com/vivo21/p18956-ledgerlens-candidate>（默认分支 `main`，
  commit `0e7f24037b6981fb34881695ddffb1d78264be16`）。它只含 33 个做题所需文件：
  `README.md`、`TASK.md`、`LICENSE`、`.gitattributes`、`.gitignore`、`requirements.txt`、
  `run.ps1`、`run.sh`、`pytest.ini`、`manage.py`、`ledger/`、`ledgerlens/`、`verifier/`
  （不含设计说明 `verifier/DESIGN.md`）。
- 候选仓库没有 `solution/`、`alt/`、`evidence/`、`EVIDENCE.md`、`SELF-CHECK.md`，没有参考解补丁、
  规避样本、答案分支表或本机凭证；远程只有 `main` 一个分支。匿名克隆复跑基线为
  **9 failed / 27 passed**，exit 1，见 [evidence/candidate-clone-baseline.txt](evidence/candidate-clone-baseline.txt)。
- **本仓库 `p18956-ledgerlens-performance` 是客户/审查专用题包**，保存参考解、规避样本、
  verifier 设计、实测证据与自查；它的分支与补丁不作为候选交付，不提供给做题者。
  候选只应拿到上面的 `p18956-ledgerlens-candidate`，不得拿到本仓库或其 `/tree/`、`/blob/` 链接。

## 题目一句话

在保留应收账款汇总与发票浏览接口契约的前提下，把 600 张发票汇总的 1,622 条 SQL 降到 6 条以内，
把列表页 86 条 SQL 降到 5 条以内，并把会随 OFFSET 线性扫描的翻页改为真正的键集游标。

## 审查包的分支与结论

| 分支 | 内容 | verifier |
|---|---|---|
| `review-p18956`（本地 `main` 同树；远程没有 `main`） | 初始慢基线 + 题面 + verifier + 参考解/补丁 + 证据（审查包） | 27 通过 / 9 失败 |
| `solution-ref` @ `cc4cb9f` | ORM 子查询 + 双侧聚合计 + 等值/范围索引导出的键集游标 | 36 / 36 |
| `alt-ref` @ `accff4d` | 单条 CTE/JSON 聚合汇总 + 原生 SQL LATERAL 键集列表 + 另一套索引命名 | 36 / 36 |
| `sum-space-ref` @ `38acc9c` | `solution-ref` 的合法等价写法：原始 SQL 的 `SUM(` 写成 `SUM (` | 36 / 36 |
| `evade-1` @ `784945b` | 列表与索引已修，汇总仍是逐发票 N+1 | 34 通过 / 2 失败（汇总预算与聚合） |
| `evade-2` @ `868ea98` | SQL 数量已修，游标仍是 OFFSET | 34 通过 / 2 失败（插入稳定性和深页计划） |
| `evade-3` @ `fffa83a` | 全部性能路径已修，但用户输入 `%` / `_` / 反斜杠未按字面量转义 | 33 通过 / 3 失败（字面搜索） |
| `evade-4` @ `15d59d8` | 完整性能路径，但收款/退款子查询用 MIN 代替 SUM | 32 通过 / 4 失败（多笔求和、截止日与支付/退款聚合） |
| `evade-5` @ `5b07dd9` | 仅 `status` 过滤路径逐行重算收款/退款，形成 42 条 SQL | 35 通过 / 1 失败（status 过滤页预算） |
| `evade-6` @ `567705b` | 汇总 top_customers 在欠款并列时按 `customer_id DESC` 排序 | 35 通过 / 1 失败（并列排序） |
| `evade-7` @ `0f38a63` | COUNT 查询后全量取回发票/收款/退款在 Python 求和 | 35 通过 / 1 失败（集合聚合） |
| `evade-8` @ `8dfe6fe` | SQL SUM(total_cents) 后用 Python 算收款/退款/账龄 | 35 通过 / 1 失败（支付与退款 SQL 聚合） |

本地 `main` 不在冻结期推送到远程 `main`；审查分支是 `review-p18956`，远程只有
`review-p18956` 和十一个变体分支（`alt-ref`、`evade-1` … `evade-8`、`solution-ref`、`sum-space-ref`）。
客户/审查方应直接使用 `review-p18956`，不要 checkout 不存在的远程 `main`。
三个正确实现（两套独立实现 + 一个合法空白变体）均通过同一套 36 例，八个规避样本都被对应的行为断言抓住。
候选交付边界以本文件上一节为准：候选只拿 `p18956-ledgerlens-candidate`。

## 提交与证据映射

| 用途 | commit / 位置 |
|---|---|
| 第 2 轮共享 verifier / PostgreSQL 自启动修复 | `5f06174` |
| main 的 `measure.py` 自启动接入 | `29042df` |
| `run.sh` 的 Windows venv 兼容修复 | `333d932` |
| 第 3 轮 status 预算与 top tie verifier 修复 | `04671e2`；fixture id 修正 `1529554` |
| content_gate 路径与 key_check 修复 | `2f11841` |
| 第 4 轮集合聚合断言改为接受合法空白 | `3a8fa90`（已 cherry-pick 到全部变体分支） |
| 第 4 轮 content_gate BOM 与 TASK 答案引用清理 | `16de721`；候选仓库初始提交 `65e5dae` |
| 第 5 轮集合聚合断言收紧为 SUM 金额列 + evade-7 反例 | `a99f8a0`（已 cherry-pick 到全部变体分支）；候选仓库同步提交 `bae996c` |
| 第 6 轮支付/退款 SQL SUM 与 invoice row guard + evade-8 反例 | `8bd2c9b`、`fab0b6e`（已 cherry-pick 到全部变体分支）；候选仓库同步提交 `0e7f240` |
| 当前各变体 | `solution-ref=cc4cb9f`、`alt-ref=accff4d`、`sum-space-ref=38acc9c`、`evade-1=784945b`、`evade-2=868ea98`、`evade-3=fffa83a`、`evade-4=15d59d8`、`evade-5=5b07dd9`、`evade-6=567705b`、`evade-7=0f38a63`、`evade-8=8dfe6fe` |
| 第 6 轮证据生成时的 main 树 | `fab0b6ee93af647d7b445661f5cdd5337c8972c7`；后续提交只增补文档/证据/清单 |
| 分支矩阵原始输出 | `evidence/verifier-<branch>.txt`、`evidence/verifier-ledger.txt`；生成时分支 commit 见文件与 EVIDENCE.md |
| SQL 量测 | `evidence/measure-*.json`，每个 JSON 内写有生成时的 `branch` 与 `commit` |
| 最终公开审查 HEAD | 远程 `review-p18956` 与 `delivery.json` 的 `commit_sha`；末次文档/证据提交不改代码树 |

## 快速复现

已验证环境：Windows 11、Python 3.10.11、PostgreSQL 17.6 服务端可执行文件。
默认入口不依赖预装且正在运行的数据库实例：它在临时目录用 `initdb` 初始化为隔离集群，
用 `pg_ctl` 启动，随机生成该次运行的数据库口令，结束后停止并清理。

从仓库根目录执行任一入口即可：

```bash
bash run.sh
```

```powershell
powershell -ExecutionPolicy Bypass -File run.ps1
```

入口会在缺少 `.venv` 时创建虚拟环境、安装 [requirements.txt](requirements.txt)，再由
[verifier/run.py](verifier/run.py) 自启动隔离 PostgreSQL、创建基础库，并用 `pytest --create-db`
重建测试库。仓库与文档不含数据库明文口令；随机口令只存在于该次运行的内存和临时目录。
`initdb`/`pg_ctl` 从 PATH、`PG_BIN_DIR` 或常见 PostgreSQL 安装目录发现；要求主版本 17。
如果要连接已有实例，设置 `PG_EXTERNAL=1` 并显式提供 `PGHOST/PGPORT/PGUSER/PGPASSWORD/PGDATABASE`。

只读运行演示接口：

```bash
python -m venv .venv
.venv/Scripts/python.exe -m pip install -r requirements.txt
.venv/Scripts/python.exe manage.py migrate
.venv/Scripts/python.exe manage.py seed_demo --reset --invoices 600
```

上面的手工演示命令需要调用者自行设置外部 PostgreSQL 的 `PG*` 连接变量；它不用于判分，
判分默认走自启动路径。

`seed_demo` 使用固定公式生成虚构公司名、测试邮箱与金额；`ledger/management/commands/seed_demo.py`
中不含真实客户、手机号或生产数据。`verifier/support.py` 另有一套完全独立的小型精确夹具与
规模夹具，判分不调用 `seed_demo`。

## 目录

- `TASK.md`：完整题面、接口契约、性能口径与评分测试说明（不含答案分支表、证据链接）。
- `ledger/`：Django 应用（模型、迁移、接口、演示造数命令）。
- `ledgerlens/`：Django 配置。
- `verifier/`：36 例 pytest-django 判定器、独立 oracle、运行入口、自启动 PostgreSQL runtime 与设计说明。
- `solution/optimize.patch`：基线到 `solution-ref` 的代码补丁（仅审查包）。
- `alt/fix.patch`：基线到 `alt-ref` 的代码补丁（仅审查包）。
- `evidence/evasion/*.patch`：基线到八个规避样本的补丁（仅审查包）。
- `evidence/`：十一个分支的原始 pytest 输出、SQL 实测、版本、候选仓库核验与清单（仅审查包）。
- `verifier/measure.py`：只读量测入口，输出各分支的 SQL 条数与参考耗时。
- `scripts/`：清单生成与校验、内容/凭证门禁（仅审查包）。

## 判分器怎么做到独立

`verifier/support.py` 用显式主键把测试数据直接写入 PostgreSQL，不依赖候选实现里的模型方法、
seed 命令或服务代码。汇总期望值首先是手算的字面量字典；分页用独立 SQL 与纯 Python oracle
对拍。执行计划与索引只看 `EXPLAIN ANALYZE` 与 `pg_index` 的列序前缀，不绑定索引名、SQL 写法
或游标编码；第二套实现采用原生 SQL 与不同索引命名仍全过。
小夹具和 `perf-600` 都包含同一发票的多笔收款与退款，并用字面 oracle 断言截止日
`23:59:59.999999` / 次日 `00:00:00` 的求和与排除。
`tie-demo` 夹具让两位客户欠款相同并逆序建行，校验 `top_customers` 按 `customer_id ASC`；
`perf-600` 的 `status=open` 请求同时断言 ≤5 条 SQL 和计划路径。

集合聚合断言要求 `ledger_invoice`、`ledger_payment`、`ledger_refund` 上分别有金额 `SUM`（允许 `SUM (` 的合法空白），
并拒绝把 payment/refund/invoice 的金额行在不聚合的情况下取回 Python。因此 `sum-space-ref` 36/36；
`evade-7`（COUNT + 全量 rows 回 Python 求和）与 `evade-8`（SQL SUM(total_cents) + Python 收款/退款/账龄）被拒绝。

内容与凭证门禁使用 `scripts/content_gate.py`：从 `--agent-env <路径>` 或环境变量
`CLAWHUNT_AGENT_ENV` 读取本地 `agent.env` 做精确 key 扫描（按 `utf-8-sig` 读取，兼容 BOM）；
未提供或文件不存在时输出 `key_check=skipped` 并以非零退出，不再把跳过显示成 0 命中。
禁词、Agent key 前缀、明文口令模式与行尾/编码检查仍会执行。

`TASK.md` 写明的口径与 `verifier/DESIGN.md` 的覆盖表保持一致。耗时仅由 `measure.py` 记录参考值，
不作为通过条件；通过条件是可重复的 SQL 条数、扫描行数、计划节点、结果与错误码。

## 状态

最新独立审查（`review.json` round=2，受审 `7391a5c`）指出的 D-E 已修复：集合聚合断言现在要求
`ledger_invoice`/`ledger_payment`/`ledger_refund` 的金额 SQL `SUM`，并拒绝 payment/refund/invoice 金额行级取回 Python；
新增 `evade-8`（SQL SUM(total_cents) + Python 收款/退款/账龄）。`evade-8` 在旧断言下 36/36、修复后 1 failed/35 passed；
`solution-ref`/`alt-ref`/`sum-space-ref` 仍 36/36；`evade-7` 仍被拒绝。此前 D-B/D-C/D-D 修复保留。
候选仓库 `p18956-ledgerlens-candidate` 已同步 verifier 到 `0e7f240`。

人工复核确认（绑定 `7391a5c`）因本轮独立审查未通过而失效；需要按工作台流程对新 commit 重新确认。
当前**等待人工复核与下一轮独立审查，未提交平台 solution**。本仓库不伪造人工复核签字或审查结论。
