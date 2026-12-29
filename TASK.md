# LedgerLens 应收账款汇总与发票列表性能优化

## 1. 背景

LedgerLens 是一个虚构的内部应收账款工作台。一个 workspace 下有多位客户、发票、收款和退款；
财务人员每天打开两个只读接口：

- `GET /api/workspaces/{slug}/summary?as_of=YYYY-MM-DD`：查看指定日期的应收、已收、退款、逾期、账龄分布和欠款最高的 5 位客户；
- `GET /api/workspaces/{slug}/invoices`：按状态、逾期、关键字和分页查看发票。

初始 workspace 的接口能返回正确业务数据，但实现把大量工作放在 Python 循环中：600 张发票的
汇总发出 1,622 条 SQL，列表首页发出 86 条 SQL，第 12 页发出 206 条 SQL 并全表顺序扫描。
任务是把访问模式改成适合 Django + PostgreSQL 的实现，同时保持所有接口字段、错误码和业务口径。

数据由仓库自带的固定公式生成，全部为合成数据。`verifier/` 另有一套独立于候选实现的夹具。

## 2. 必须保持的数据语义

### 2.1 数据表

以下表名和列名是既有 schema，候选实现必须保留；可以新增索引迁移，不得改名或删除列。

- `ledger_workspace(id, slug UNIQUE, name, base_currency)`
- `ledger_customer(id, workspace_id, name, email, created_at)`
- `ledger_invoice(id, workspace_id, customer_id, number, status, total_cents, issued_on, due_on, created_at)`
- `ledger_payment(id, invoice_id, amount_cents, paid_at)`
- `ledger_refund(id, invoice_id, amount_cents, refunded_at)`

`status` 只有 `open`、`paid`、`void`。金额全部是整数分（cents）。
每个 workspace 的 `base_currency` 是 ISO 三字母代码；本题不做跨币种换算，也不涉及汇率。
`number` 在 workspace 内唯一。`total_cents` 非负，`amount_cents` 为正。

### 2.2 截止时间

所有接口都接受可选参数 `as_of=YYYY-MM-DD`；缺省为当前 UTC 日期。
该日期表示**UTC 自然日的结束时刻**：

- 收款计入当且仅当 `paid_at` 小于 `as_of` 次日 `00:00:00 UTC`；
- 退款计入当且仅当 `refunded_at` 小于 `as_of` 次日 `00:00:00 UTC`；
- `as_of` 当天 `23:59:59.999999 UTC` 的收款/退款仍计入，次日 `00:00:00 UTC` 的记录不计入；
- 格式不合法返回 `400 {"error":{"code":"invalid_as_of","message":"..."}}`。

测试会同时覆盖月末、当日午夜边界、未来收款、历史回溯日期，以及同一张发票的多笔收款与退款。

### 2.3 汇总（summary）

只有 `status in ('open','paid')` 的发票属于有效应收；`void` 发票不进入汇总的任何合计、计数、账龄、逾期和 top 5。

对每张有效发票：

```
paid_cents       = 截止前该发票的收款合计
refunded_cents   = 截止前该发票的退款合计
balance_cents    = total_cents - paid_cents + refunded_cents
```

同一张发票可以有多笔收款、多笔退款；`paid_cents` 与 `refunded_cents` 必须分别把所有截止前明细相加，
不能只取其中一笔或对明细取最小值/最大值。收款与退款的截止边界都按 UTC 自然日处理。

允许 `balance_cents` 为负（多收）。负余额保留在总额 `outstanding_cents = billed_cents - paid_cents + refunded_cents`
中，但它不计入账龄、不计入 `overdue_count`，也不进入 `top_customers`。

`aging` 四档只统计 `balance_cents > 0` 的有效发票，按 `as_of - due_on` 的整天数：

- `current`：`due_on >= as_of`（未到期或当天到期）；
- `1_30`：`1 <= as_of - due_on <= 30`；
- `31_60`：`31 <= as_of - due_on <= 60`；
- `61_plus`：`as_of - due_on >= 61`。

`overdue_count` 统计 `balance_cents > 0` 且 `due_on < as_of` 的有效发票。

`top_customers` 按客户汇总有效发票的 `balance_cents`，只保留合计为正的客户，
按 `outstanding_cents DESC, customer_id ASC` 排序，最多 5 项。

响应必须恰含：

```json
{
  "workspace": {"slug": "...", "name": "...", "currency": "USD"},
  "as_of": "2026-12-31",
  "invoice_count": 13,
  "open_count": 10,
  "overdue_count": 6,
  "billed_cents": 602000,
  "paid_cents": 300000,
  "refunded_cents": 11500,
  "outstanding_cents": 313500,
  "aging": {"current": 42000, "1_30": 85000, "31_60": 60000, "61_plus": 127000},
  "top_customers": [{"id": 1, "name": "Acme 100% Co", "outstanding_cents": 157000}]
}
```

空 workspace 的计数、金额与四档账龄均为 `0`，`top_customers` 为 `[]`。
未知 workspace 返回 `404 {"error":{"code":"workspace_not_found","message":"..."}}`。

### 2.4 发票列表（invoices）

查询参数：

| 参数 | 规则 |
|---|---|
| `as_of` | 同 §2.2；影响 `paid_cents/refunded_cents/balance_cents` 与 `overdue` |
| `status` | 可选 `open` / `paid` / `void`；其他值 `400 invalid_status` |
| `overdue` | 可选字符串 `true` / `false`；其他值 `400 invalid_overdue` |
| `q` | 可选；去除首尾空白后长度 ≤ 100，超长 `400 invalid_q`；空串表示不过滤 |
| `page_size` | 可选整数 1–100，默认 20；非数字、`0`、`101` 等返回 `400 invalid_page_size` |
| `cursor` | 可选不透明字符串；只由服务端生成与解释，客户端原样回传 |

`overdue=true` 的发票必须同时满足：`status != 'void'`、`balance_cents > 0`、`due_on < as_of`。
`overdue=false` 是补集。列表仍可返回 `void` 发票（当未指定 `status` 且它不满足逾期条件时）。
`status=void` 时，`overdue=true` 应返回空集。

`q` 对 `invoice.number` 与 `customer.name` 做大小写不敏感子串匹配。
用户输入的 `%`、`_` 与反斜杠必须按字面字符处理；`q=%` 只能命中名称或编号中真的含有百分号的发票，
`q=_` 只能命中真的含有下划线的记录，`q=\`、`q=\%`、`q=\_` 以及 `B%k`/`B_k` 等组合同样按字面字符处理。
输入长度按去除首尾空白后的字符数计。

排序固定为 `due_on DESC, id DESC`，日期相同的行必须由 id 再次决胜。

响应：

```json
{
  "workspace": "atlas-demo",
  "as_of": "2026-12-31",
  "page_size": 5,
  "results": [
    {
      "id": 6,
      "number": "INV-2026-0006",
      "status": "open",
      "customer": {"id": 2, "name": "North_Star Ltd"},
      "total_cents": 15000,
      "paid_cents": 0,
      "refunded_cents": 0,
      "balance_cents": 15000,
      "currency": "USD",
      "issued_on": "2026-12-16",
      "due_on": "2027-01-15"
    }
  ],
  "next_cursor": "..."
}
```

- 没有下一页时 `next_cursor` 为 `null`；空结果也是 `null`。
- `next_cursor` 必须是非空字符串才能继续翻页；格式与编码由实现自由选择。
- 游标必须绑定它发出时的 `status`、`overdue`、`q`、`as_of`；任一项变化后使用旧游标返回
  `400 cursor_filter_mismatch`。
- 格式损坏、版本不对、类型不对的游标返回 `400 invalid_cursor`。
- **游标必须是键集翻页**：发布第一页后即使插入了一张排序更靠前的新发票，继续使用原游标时也不得重复已返回行或漏掉后续原有行。游标的内部格式不要求与参考解一致。
- 未知 workspace 返回 `404 workspace_not_found`。
- 其余参数错误统一为 `400 {"error":{"code":"...","message":"..."}}`，`message` 为非空字符串。

## 3. 性能与访问模式要求

以下是验收口径，不是参考实现内部细节。索引名、查询写法、游标编码、是否使用 ORM/原生 SQL 均自由。

1. **汇总查询预算**：在 600 张发票的 `perf-600` fixture 上处理 `summary`，一次请求最多 6 条 SQL。
   语句条数不随发票数增长；不得逐发票查询客户、收款或退款。汇总金额、账龄和逾期必须由 PostgreSQL
   的集合聚合（`SUM`/`COUNT`/`FILTER` 或等价 SQL）完成，不能把所有发票/流水读入 Python 再求和。
2. **列表查询预算**：同一 600 张发票 fixture 上取第一页（`page_size=20`）最多 5 条 SQL；
   取带 `status` 的页面同样最多 5 条。不得出现逐行客户/收款/退款查询。
3. **深页常数扫描**：在 4,000 张发票的 `deep-4000` fixture 上，用 `page_size=50` 连翻 12 页；
   每页最多 5 条 SQL，第 1 页与第 12 页的语句数相同；第 12 页的真实 SQL 经
   `EXPLAIN (ANALYZE, FORMAT JSON)` 后，`ledger_invoice` 节点不得是 `Seq Scan`，实际扫描行数 ≤ 60。
4. **过滤路径**：`perf-600` 上 `status=open` 的列表查询计划不得对 `ledger_invoice` 做 `Seq Scan`，
   且不得出现 `Sort` 节点。
5. **索引**：`pg_index` 中必须存在且有效（不限定名称、方向或是否 `DESC`）以下列序前缀：
   - `ledger_invoice(workspace_id, due_on, id)`
   - `ledger_invoice(workspace_id, status, due_on, id)`
   - `ledger_payment(invoice_id, paid_at)`
   - `ledger_refund(invoice_id, refunded_at)`

## 4. 候选实现的边界

- 可修改：`ledger/api.py`、`ledger/models.py`、新增 `ledger/migrations/0002_*.py` 等仅影响查询与索引的代码。
- 必须保留：表名与列名、现有 URL、响应字段名/类型、错误码、ISO 日期输出、`/api/health`。
- 必须保留：`verifier/`、`pytest.ini`、`verifier/support.py` 的测试数据与断言语义；判分时以题包自带的 verifier 为准。
- 不要求：前端、登录、缓存层、消息队列、跨币种或并发写事务。
- 允许：用 ORM 子查询、原生 SQL、CTE、LATERAL、窗口函数或组合实现；索引命名和游标编码不作限制。
- 本题只考单进程 Django + PostgreSQL 下的查询路径；不把毫秒耗时写成断言。`measure.py` 的耗时只作参考。

## 5. 评分器的 36 例

测试文件分组如下，组内测试名即验收点：

### 5.1 `verifier/test_contract.py`（11 例）

字面期望值采用人工计算的小型夹具，不用实现生成快照：

- 年末汇总、历史日期汇总、全部未收款日期的汇总（包含 `void`、负数余额、跨午夜、跨日 `as_of`）；
- 列表首页全字段、状态过滤；
- `overdue=true/false` 全量 id 与汇总 `overdue_count` 一致；
- 空 workspace 的全零汇总与空列表。
- `multi-demo` 同一发票多笔收款、多笔退款的汇总与列表精确求和；
- UTC 截止日 `23:59:59.999999` 包含与次日 `00:00:00` 排除的多笔混合；
- `status=void&overdue=true` 空集，`overdue=false` 返回 `void` 行及其余额。
- `tie-demo` 两位客户欠款相同且按 id 逆序建行，`top_customers` 必须按 `customer_id ASC` 排列。

### 5.2 `verifier/test_pagination.py`（8 例）

- 14 行按 5 条/页走完，结果逐字典等于独立 oracle；
- `status=open` 按 3 条/页走完；
- `status`、`overdue`、`q`、`as_of` 分别变化后旧游标返回 `cursor_filter_mismatch`；
- 首页后插入一张更靠前的发票，原游标第二页仍恰为 `[10, 4, 12]`；
- `q=%` 与 `q=_` 的字面量匹配；
- 编号/客户名的大小写不敏感搜索。
- 反斜杠、`%`、`_` 及混合 `\%`、`\_` 的字面搜索，`B%k`/`B_k` 不按通配符匹配。

### 5.3 `verifier/test_performance.py`（10 例）

- 600 张发票的汇总 ≤6 条 SQL，且存在同时引用 `ledger_invoice` 与 `SUM(` 的集合聚合语句；
- 600 张发票列表首页 ≤5 条 SQL；
- 4,000 张发票第 1–12 页每页 ≤5 条且第 1/12 页条数相等；
- 第 12 页计划无 `Seq Scan`，实际发票扫描行数 ≤60；
- 两组索引列序前缀；
- `status=open` 计划无 `Seq Scan`、无 `Sort`，同一请求 SQL 条数 ≤5；
- 深页前 600 行 id 与独立 PostgreSQL `ORDER BY due_on DESC, id DESC` 完全一致。
- `perf-600` 的汇总全字段字面期望与 `q=INV-PERF-00101` 的多笔金额行，直接校验 `paid_cents/refunded_cents/balance_cents`。

### 5.4 `verifier/test_robustness.py`（7 例）

- 非法 `status`/`overdue`/`page_size`/`q`/`as_of`/`cursor` 的 400 结构；
- 未知 workspace 的 404；
- `page_size=1` 与 `page_size=100` 边界；
- `/api/health`；
- 空白 `q` 与 100 字符边界。
- 损坏 base64、非 JSON、数组、错版本与错类型游标的 `invalid_cursor`；
- 未传 `as_of` 时汇总与列表都返回当前 UTC 日期。

合计 11 + 8 + 10 + 7 = 36 例。任何 1 例失败即整体判分器非零退出。

## 6. 复现命令

本机基线实测：

- 运行入口 `bash run.sh` / `powershell -File run.ps1` 自动创建或复用 `.venv` 并安装 [requirements.txt](requirements.txt)；
  默认用本机 PostgreSQL 17 服务端可执行文件（`initdb`/`pg_ctl`）在临时目录初始化并启动隔离集群，
  随机生成测试口令，命令结束后停止并清理，不依赖已运行的数据库实例；
- PostgreSQL 17 服务端可执行文件需在 PATH、`PG_BIN_DIR` 或常见安装目录中可找到；
  已有 PostgreSQL 的机器可设置 `PG_EXTERNAL=1` 并显式提供 `PGHOST/PGPORT/PGUSER/PGPASSWORD/PGDATABASE`；
- Python 3.10.11、Django 5.1.15、psycopg 3.3.11、pytest 9.2.0、pytest-django 4.11.1；
- 仓库与文档不含明文数据库口令；随机口令只在单次运行的内存和临时目录中存在。

分支矩阵以 [EVIDENCE.md](EVIDENCE.md) 的原始输出为准：基线 27/36（9 失败），两个参考实现 36/36，
`evade-1/2` 各 34/36，`evade-3/4` 各 33/36，`evade-5/6` 各 35/36，且失败点各自对应预期缺陷。

## 7. 题目来源与授权

业务背景、schema、接口契约、固定公式数据、verifier 与两套参考解均为本题新写；没有引用第三方题库、
客户源代码或真实生产数据。依赖与许可证见 [SOURCES.md](SOURCES.md)。仓库根 [LICENSE](LICENSE) 采用 MIT。
