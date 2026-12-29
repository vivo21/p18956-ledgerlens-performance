# LedgerLens 应收账款性能优化题（Django + Postgres）

【18956 B5 性能优化·Django + Postgres·中等】delivering / 2026-12-29

这是一个完整可运行的编程评测题包，业务、数据、测试和参考实现都为本题新写，未使用真实企业数据。
题面见 [TASK.md](TASK.md)，逐项实测账本见 [EVIDENCE.md](EVIDENCE.md)，来源与许可见 [SOURCES.md](SOURCES.md)。

## 题目一句话

在保留应收账款汇总与发票浏览接口契约的前提下，把 600 张发票汇总的 1,622 条 SQL 降到 6 条以内，
把列表页 86 条 SQL 降到 5 条以内，并把会随 OFFSET 线性扫描的翻页改为真正的键集游标。

## 分支与结论

| 分支 | 内容 | verifier |
|---|---|---|
| 公开基线 `review-p18956`（本地 `main` 同树；远程没有 `main`） | 带 N+1、Python 汇总、OFFSET 游标和缺失复合索引的初始 workspace；含题面、verifier、补丁、证据 | 26 通过 / 9 失败 |
| `solution-ref` @ `4af9b24` | ORM 子查询 + 双侧聚合计 + 等值/范围索引导出的键集游标 | 35 / 35 |
| `alt-ref` @ `0729149` | 单条 CTE/JSON 聚合汇总 + 原生 SQL LATERAL 键集列表 + 另一套索引命名 | 35 / 35 |
| `evade-1` @ `23d9224` | 列表与索引已修，汇总仍是逐发票 N+1 | 33 通过 / 2 失败（汇总预算与聚合） |
| `evade-2` @ `63505b1` | SQL 数量已修，游标仍是 OFFSET | 33 通过 / 2 失败（插入稳定性和深页计划） |
| `evade-3` @ `b7e952e` | 全部性能路径已修，但用户输入 `%` / `_` / 反斜杠未按字面量转义 | 32 通过 / 3 失败（字面搜索） |
| `evade-4` @ `cd62bd9` | 完整性能路径，但收款/退款子查询用 MIN 代替 SUM | 32 通过 / 3 失败（多笔求和与截止日） |

本地 `main` 不在冻结期推送到远程 `main`；公开审查分支是 `review-p18956`，远程只有
`review-p18956` 和六个变体分支（`alt-ref`、`evade-1`、`evade-2`、`evade-3`、`evade-4`、`solution-ref`）。
买家应直接使用 `review-p18956`，不要 checkout 不存在的远程 `main`。
两个正确实现均通过同一套 35 例，四个规避样本都被对应的行为断言抓住。

## 提交与证据映射

| 用途 | commit / 位置 |
|---|---|
| 第 2 轮共享 verifier / PostgreSQL 自启动修复 | `5f06174` |
| main 的 `measure.py` 自启动接入 | `29042df` |
| `run.sh` 的 Windows venv 兼容修复 | `333d932` |
| 当前各变体 | `solution-ref=4af9b24`、`alt-ref=0729149`、`evade-1=23d9224`、`evade-2=63505b1`、`evade-3=b7e952e`、`evade-4=cd62bd9` |
| 当前证据生成时的 main 树 | `e21bd66` |
| 分支矩阵原始输出 | `evidence/verifier-<branch>.txt`、`evidence/verifier-ledger.txt`；生成时分支 commit 见文件与 EVIDENCE.md |
| SQL 量测 | `evidence/measure-*.json`，每个 JSON 内写有生成时的 `branch` 与 `commit` |
| 最终公开 HEAD | 远程 `review-p18956` 与 `delivery.json` 的 `commit_sha`；末次文档/证据提交不改代码树 |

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

- `TASK.md`：候选人可见的完整题面、接口契约、性能口径与评分测试说明。
- `ledger/`：Django 应用（模型、迁移、接口、演示造数命令）。
- `ledgerlens/`：Django 配置。
- `verifier/`：35 例 pytest-django 判定器、独立 oracle、运行入口、自启动 PostgreSQL runtime 与设计说明。
- `solution/optimize.patch`：基线到 `solution-ref` 的代码补丁。
- `alt/fix.patch`：基线到 `alt-ref` 的代码补丁。
- `evidence/evasion/*.patch`：基线到四个规避样本的补丁。
- `evidence/`：七个分支的原始 pytest 输出、SQL 实测、版本与清单。
- `verifier/measure.py`：只读量测入口，输出各分支的 SQL 条数与参考耗时。
- `scripts/`：清单生成与校验、内容/凭证门禁。

## 判分器怎么做到独立

`verifier/support.py` 用显式主键把测试数据直接写入 PostgreSQL，不依赖候选实现里的模型方法、
seed 命令或服务代码。汇总期望值首先是手算的字面量字典；分页用独立 SQL 与纯 Python oracle
对拍。执行计划与索引只看 `EXPLAIN ANALYZE` 与 `pg_index` 的列序前缀，不绑定索引名、SQL 写法
或游标编码；第二套实现采用原生 SQL 与不同索引命名仍全过。小夹具和 `perf-600` 都包含同一发票的
多笔收款与退款，并用字面 oracle 断言截止日 `23:59:59.999999` / 次日 `00:00:00` 的求和与排除。

`TASK.md` 写明的口径与 `verifier/DESIGN.md` 的覆盖表保持一致。耗时仅由 `measure.py` 记录参考值，
不作为通过条件；通过条件是可重复的 SQL 条数、扫描行数、计划节点、结果与错误码。

## 状态

第 2 轮已完成执行方 P3–P5 修复与自查，**等待独立交叉验证，未提交平台 solution**。
独立审查第 1 轮的 D1/D2/D3/D5/D6 已分别修正（证据见 EVIDENCE.md / SELF-CHECK.md）；
D4 的工程师独立复核记录必须由下一轮独立审查代理出具，本仓库不伪造该结论。
