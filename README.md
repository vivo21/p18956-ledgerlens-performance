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
| `main`（本地基线；只以 `review-p18956` 公开） | 带 N+1、Python 汇总、OFFSET 游标和缺失复合索引的初始 workspace；含题面、verifier、补丁、证据。基线代码提交 `5bc4a1f` | 19 通过 / 9 失败 |
| `solution-ref` @ `2937aa0` | ORM 子查询 + 双侧聚合计 + 等值/范围索引导出的键集游标 | 28 / 28 |
| `alt-ref` @ `3fd97ec` | 单条 CTE/JSON 聚合汇总 + 原生 SQL LATERAL 键集列表 + 另一套索引命名 | 28 / 28 |
| `evade-1` @ `b0120a5` | 列表与索引已修，汇总仍是逐发票 N+1 | 26 通过 / 2 失败（汇总预算与聚合） |
| `evade-2` @ `c715b78` | SQL 数量已修，游标仍是 OFFSET | 26 通过 / 2 失败（插入稳定性和深页计划） |
| `evade-3` @ `037d964` | 全部性能路径已修，但用户输入 `%` / `_` 未按字面量转义 | 26 通过 / 2 失败（字面搜索） |

本地 `main` 不在冻结期推送到远程 `main`；公开审查分支是 `review-p18956`，其提交与本地 `main` 相同。
两个正确实现均通过同一套 28 例，三个规避样本都被对应的行为断言抓住。

## 快速复现

已验证环境：Windows 11、Python 3.10.11、PostgreSQL 17.6（`127.0.0.1:5433`，用户 `postgres`）。
连接参数可用 `PGHOST`、`PGPORT`、`PGUSER`、`PGPASSWORD`、`PGDATABASE` 覆盖；
未设置时使用本机测试实例的默认值，`PGDATABASE` 默认 `ledgerlens_verify`。

从仓库根目录执行任一入口即可：

```bash
bash run.sh
```

```powershell
powershell -ExecutionPolicy Bypass -File run.ps1
```

入口会在缺少 `.venv` 时创建虚拟环境、安装 [requirements.txt](requirements.txt)，再由
[verifier/run.py](verifier/run.py) 确保基础库存在，并用 `pytest --create-db` 重建测试库。
它不需要已有业务数据，不读取任何外部凭证，每次运行从空库开始。

只读运行演示接口：

```bash
python -m venv .venv
.venv/Scripts/python.exe -m pip install -r requirements.txt
.venv/Scripts/python.exe manage.py migrate
.venv/Scripts/python.exe manage.py seed_demo --reset --invoices 600
```

`seed_demo` 使用固定公式生成虚构公司名、测试邮箱与金额；`ledger/management/commands/seed_demo.py`
中不含真实客户、手机号或生产数据。`verifier/support.py` 另有一套完全独立的小型精确夹具与
规模夹具，判分不调用 `seed_demo`。

## 目录

- `TASK.md`：候选人可见的完整题面、接口契约、性能口径与评分测试说明。
- `ledger/`：Django 应用（模型、迁移、接口、演示造数命令）。
- `ledgerlens/`：Django 配置。
- `verifier/`：28 例 pytest-django 判定器、独立 oracle、运行入口、设计说明。
- `solution/optimize.patch`：基线到 `solution-ref` 的代码补丁。
- `alt/fix.patch`：基线到 `alt-ref` 的代码补丁。
- `evidence/evasion/*.patch`：基线到三个规避样本的补丁。
- `evidence/`：六个分支的原始 pytest 输出、SQL 实测、版本与清单。
- `verifier/measure.py`：只读量测入口，输出各分支的 SQL 条数与参考耗时。
- `scripts/`：清单生成与校验。

## 判分器怎么做到独立

`verifier/support.py` 用显式主键把测试数据直接写入 PostgreSQL，不依赖候选实现里的模型方法、
seed 命令或服务代码。汇总期望值首先是手算的字面量字典；分页用独立 SQL 与纯 Python oracle
对拍。执行计划与索引只看 `EXPLAIN ANALYZE` 与 `pg_index` 的列序前缀，不绑定索引名、SQL 写法
或游标编码；第二套实现采用原生 SQL 与不同索引命名仍全过。

`TASK.md` 写明的口径与 `verifier/DESIGN.md` 的覆盖表保持一致。耗时仅由 `measure.py` 记录参考值，
不作为通过条件；通过条件是可重复的 SQL 条数、扫描行数、计划节点、结果与错误码。

## 状态

已完成执行方 P3–P5 自查，**等待独立交叉验证，未提交平台 solution**。
独立审查结论应由工作台独立审查代理写入本任务审查文件，本仓库不伪造工程师复核结论。
