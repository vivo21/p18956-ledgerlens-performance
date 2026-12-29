import json
from datetime import date, datetime, time, timedelta, timezone

from django.db import connection


WORKSPACES = [
    {"id": 1, "slug": "atlas-demo", "name": "Atlas Demo", "base_currency": "USD"},
    {"id": 2, "slug": "empty-demo", "name": "Empty Demo", "base_currency": "EUR"},
]

CUSTOMERS = [
    {"id": 1, "workspace_id": 1, "name": "Acme 100% Co", "email": "billing+1@example.test"},
    {"id": 2, "workspace_id": 1, "name": "North_Star Ltd", "email": "billing+2@example.test"},
    {"id": 3, "workspace_id": 1, "name": "O'Brien & Sons", "email": "billing+3@example.test"},
    {"id": 4, "workspace_id": 1, "name": "Harbor Works", "email": "billing+4@example.test"},
    {"id": 5, "workspace_id": 1, "name": "Zeta Corp", "email": "billing+5@example.test"},
]

INVOICES = [
    {"id": 1, "customer_id": 1, "number": "INV-2026-0001", "status": "open", "total_cents": 120000, "issued_on": "2026-10-01", "due_on": "2026-10-31"},
    {"id": 2, "customer_id": 2, "number": "INV-2026-0002", "status": "open", "total_cents": 80000, "issued_on": "2026-11-01", "due_on": "2026-11-30"},
    {"id": 3, "customer_id": 3, "number": "INV-2026-0003", "status": "open", "total_cents": 50000, "issued_on": "2026-12-01", "due_on": "2026-12-01"},
    {"id": 4, "customer_id": 1, "number": "INV-2026-0004", "status": "open", "total_cents": 30000, "issued_on": "2026-11-15", "due_on": "2026-12-15"},
    {"id": 5, "customer_id": 4, "number": "INV-2026-0005", "status": "open", "total_cents": 20000, "issued_on": "2026-12-01", "due_on": "2026-12-31"},
    {"id": 6, "customer_id": 2, "number": "INV-2026-0006", "status": "open", "total_cents": 15000, "issued_on": "2026-12-16", "due_on": "2027-01-15"},
    {"id": 7, "customer_id": 3, "number": "INV-2026-0007", "status": "paid", "total_cents": 60000, "issued_on": "2026-10-16", "due_on": "2026-11-15"},
    {"id": 8, "customer_id": 1, "number": "INV-2026-0008", "status": "paid", "total_cents": 45000, "issued_on": "2026-11-05", "due_on": "2026-12-05"},
    {"id": 9, "customer_id": 2, "number": "INV-2026-0009", "status": "void", "total_cents": 70000, "issued_on": "2026-10-01", "due_on": "2026-11-01"},
    {"id": 10, "customer_id": 5, "number": "INV-2026-0010", "status": "open", "total_cents": 99000, "issued_on": "2026-11-20", "due_on": "2026-12-20"},
    {"id": 11, "customer_id": 4, "number": "INV-2026-0011", "status": "open", "total_cents": 0, "issued_on": "2026-11-01", "due_on": "2026-12-01"},
    {"id": 12, "customer_id": 2, "number": "INV-2026-0012", "status": "paid", "total_cents": 30000, "issued_on": "2026-11-10", "due_on": "2026-12-10"},
    {"id": 13, "customer_id": 1, "number": "INV-2026-0013", "status": "open", "total_cents": 42000, "issued_on": "2026-10-01", "due_on": "2026-10-31"},
    {"id": 14, "customer_id": 3, "number": "INV-2026-0014", "status": "open", "total_cents": 11000, "issued_on": "2026-12-01", "due_on": "2026-12-31"},
]

PAYMENTS = [
    {"id": 1, "invoice_id": 1, "amount_cents": 40000, "paid_at": "2026-11-05T12:00:00+00:00"},
    {"id": 2, "invoice_id": 2, "amount_cents": 20000, "paid_at": "2026-12-02T10:00:00+00:00"},
    {"id": 3, "invoice_id": 3, "amount_cents": 10000, "paid_at": "2026-12-10T10:00:00+00:00"},
    {"id": 4, "invoice_id": 7, "amount_cents": 60000, "paid_at": "2026-11-10T08:00:00+00:00"},
    {"id": 5, "invoice_id": 8, "amount_cents": 45000, "paid_at": "2026-12-31T23:59:59+00:00"},
    {"id": 6, "invoice_id": 9, "amount_cents": 70000, "paid_at": "2026-10-30T09:00:00+00:00"},
    {"id": 7, "invoice_id": 10, "amount_cents": 100000, "paid_at": "2026-12-15T10:00:00+00:00"},
    {"id": 8, "invoice_id": 12, "amount_cents": 20000, "paid_at": "2026-11-20T10:00:00+00:00"},
    {"id": 9, "invoice_id": 13, "amount_cents": 42000, "paid_at": "2027-01-01T00:00:00+00:00"},
    {"id": 10, "invoice_id": 14, "amount_cents": 5000, "paid_at": "2026-12-31T00:00:00+00:00"},
]

REFUNDS = [
    {"id": 1, "invoice_id": 1, "amount_cents": 5000, "refunded_at": "2026-11-20T09:30:00+00:00"},
    {"id": 2, "invoice_id": 9, "amount_cents": 70000, "refunded_at": "2026-11-02T09:00:00+00:00"},
    {"id": 3, "invoice_id": 10, "amount_cents": 500, "refunded_at": "2026-12-16T10:00:00+00:00"},
    {"id": 4, "invoice_id": 12, "amount_cents": 5000, "refunded_at": "2026-11-25T10:00:00+00:00"},
    {"id": 5, "invoice_id": 14, "amount_cents": 1000, "refunded_at": "2026-12-31T23:59:59.999999+00:00"},
]

MULTI_WORKSPACES = [
    {"id": 5, "slug": "multi-demo", "name": "Multi Demo", "base_currency": "JPY"},
    {"id": 6, "slug": "search-demo", "name": "Search Demo", "base_currency": "USD"},
    {"id": 7, "slug": "tie-demo", "name": "Tie Demo", "base_currency": "USD"},
]

MULTI_CUSTOMERS = [
    {"id": 6, "workspace_id": 5, "name": "Multi Pay Co", "email": "billing+6@example.test"},
    {"id": 7, "workspace_id": 5, "name": "Boundary Co", "email": "billing+7@example.test"},
    {"id": 8, "workspace_id": 6, "name": "Back\\%_Slash\\_Co", "email": "billing+8@example.test"},
    {"id": 9, "workspace_id": 6, "name": "Plain Co", "email": "billing+9@example.test"},
    {"id": 11, "workspace_id": 7, "name": "Tie A", "email": "billing+11@example.test"},
    {"id": 10, "workspace_id": 7, "name": "Tie B", "email": "billing+10@example.test"},
]

MULTI_INVOICES = [
    {"id": 15, "workspace_id": 5, "customer_id": 6, "number": "INV-MULTI-1", "status": "open", "total_cents": 100000, "issued_on": "2026-11-20", "due_on": "2026-12-20"},
    {"id": 16, "workspace_id": 5, "customer_id": 7, "number": "INV-MULTI-BOUNDARY", "status": "open", "total_cents": 10000, "issued_on": "2026-12-01", "due_on": "2026-12-31"},
    {"id": 17, "workspace_id": 6, "customer_id": 8, "number": "INV-BS-1", "status": "open", "total_cents": 20000, "issued_on": "2026-11-20", "due_on": "2026-12-20"},
    {"id": 18, "workspace_id": 6, "customer_id": 9, "number": "INV-PLAIN-2", "status": "open", "total_cents": 20000, "issued_on": "2026-11-20", "due_on": "2026-12-21"},
    {"id": 19, "workspace_id": 7, "customer_id": 11, "number": "INV-TIE-A", "status": "open", "total_cents": 50000, "issued_on": "2026-11-20", "due_on": "2026-12-20"},
    {"id": 20, "workspace_id": 7, "customer_id": 10, "number": "INV-TIE-B", "status": "open", "total_cents": 50000, "issued_on": "2026-11-20", "due_on": "2026-12-20"},
]

MULTI_PAYMENTS = [
    {"id": 11, "invoice_id": 15, "amount_cents": 30000, "paid_at": "2026-12-01T10:00:00+00:00"},
    {"id": 12, "invoice_id": 15, "amount_cents": 20000, "paid_at": "2026-12-02T10:00:00+00:00"},
    {"id": 13, "invoice_id": 16, "amount_cents": 1000, "paid_at": "2026-12-31T23:59:59.999999+00:00"},
    {"id": 14, "invoice_id": 16, "amount_cents": 2000, "paid_at": "2027-01-01T00:00:00+00:00"},
]

MULTI_REFUNDS = [
    {"id": 6, "invoice_id": 15, "amount_cents": 1000, "refunded_at": "2026-12-03T10:00:00+00:00"},
    {"id": 7, "invoice_id": 15, "amount_cents": 500, "refunded_at": "2026-12-04T10:00:00+00:00"},
    {"id": 8, "invoice_id": 16, "amount_cents": 300, "refunded_at": "2026-12-31T23:59:59.999999+00:00"},
    {"id": 9, "invoice_id": 16, "amount_cents": 400, "refunded_at": "2027-01-01T00:00:00+00:00"},
]


def _parse_dt(value):
    return datetime.fromisoformat(value.replace("Z", "+00:00"))


def _bulk(table, columns, rows):
    if not rows:
        return
    names = ", ".join('"' + column + '"' for column in columns)
    marks = ", ".join(["%s"] * len(columns))
    sql = f'INSERT INTO "{table}" ({names}) VALUES ({marks})'
    with connection.cursor() as cursor:
        cursor.executemany(sql, rows)


def seed_small():
    _bulk(
        "ledger_workspace",
        ["id", "slug", "name", "base_currency"],
        [(row["id"], row["slug"], row["name"], row["base_currency"]) for row in WORKSPACES],
    )
    _bulk(
        "ledger_customer",
        ["id", "workspace_id", "name", "email", "created_at"],
        [
            (
                row["id"],
                row["workspace_id"],
                row["name"],
                row["email"],
                datetime(2026, 1, 1, 0, row["id"], tzinfo=timezone.utc),
            )
            for row in CUSTOMERS
        ],
    )
    _bulk(
        "ledger_invoice",
        [
            "id",
            "workspace_id",
            "customer_id",
            "number",
            "status",
            "total_cents",
            "issued_on",
            "due_on",
            "created_at",
        ],
        [
            (
                row["id"],
                1,
                row["customer_id"],
                row["number"],
                row["status"],
                row["total_cents"],
                date.fromisoformat(row["issued_on"]),
                date.fromisoformat(row["due_on"]),
                datetime(2026, 1, 1, 1, row["id"], tzinfo=timezone.utc),
            )
            for row in INVOICES
        ],
    )
    _bulk(
        "ledger_payment",
        ["id", "invoice_id", "amount_cents", "paid_at"],
        [
            (row["id"], row["invoice_id"], row["amount_cents"], _parse_dt(row["paid_at"]))
            for row in PAYMENTS
        ],
    )
    _bulk(
        "ledger_refund",
        ["id", "invoice_id", "amount_cents", "refunded_at"],
        [
            (row["id"], row["invoice_id"], row["amount_cents"], _parse_dt(row["refunded_at"]))
            for row in REFUNDS
        ],
    )
    _seed_multi()


def _seed_multi():
    _bulk(
        "ledger_workspace",
        ["id", "slug", "name", "base_currency"],
        [
            (row["id"], row["slug"], row["name"], row["base_currency"])
            for row in MULTI_WORKSPACES
        ],
    )
    _bulk(
        "ledger_customer",
        ["id", "workspace_id", "name", "email", "created_at"],
        [
            (
                row["id"],
                row["workspace_id"],
                row["name"],
                row["email"],
                datetime(2026, 1, 1, 0, row["id"], tzinfo=timezone.utc),
            )
            for row in MULTI_CUSTOMERS
        ],
    )
    _bulk(
        "ledger_invoice",
        [
            "id",
            "workspace_id",
            "customer_id",
            "number",
            "status",
            "total_cents",
            "issued_on",
            "due_on",
            "created_at",
        ],
        [
            (
                row["id"],
                row["workspace_id"],
                row["customer_id"],
                row["number"],
                row["status"],
                row["total_cents"],
                date.fromisoformat(row["issued_on"]),
                date.fromisoformat(row["due_on"]),
                datetime(2026, 1, 1, 1, row["id"], tzinfo=timezone.utc),
            )
            for row in MULTI_INVOICES
        ],
    )
    _bulk(
        "ledger_payment",
        ["id", "invoice_id", "amount_cents", "paid_at"],
        [
            (row["id"], row["invoice_id"], row["amount_cents"], _parse_dt(row["paid_at"]))
            for row in MULTI_PAYMENTS
        ],
    )
    _bulk(
        "ledger_refund",
        ["id", "invoice_id", "amount_cents", "refunded_at"],
        [
            (row["id"], row["invoice_id"], row["amount_cents"], _parse_dt(row["refunded_at"]))
            for row in MULTI_REFUNDS
        ],
    )


def seed_scale():
    _bulk(
        "ledger_workspace",
        ["id", "slug", "name", "base_currency"],
        [
            (3, "perf-600", "Perf 600", "USD"),
            (4, "deep-4000", "Deep 4000", "GBP"),
        ],
    )
    customer_rows = []
    for base, workspace_id in [(101, 3), (201, 4)]:
        for index in range(20):
            customer_rows.append(
                (
                    base + index,
                    workspace_id,
                    f"Synthetic Customer {workspace_id}-{index + 1:02d}",
                    f"billing+{workspace_id}-{index + 1}@example.test",
                    datetime(2026, 1, 1, 0, index, tzinfo=timezone.utc),
                )
            )
    _bulk(
        "ledger_customer",
        ["id", "workspace_id", "name", "email", "created_at"],
        customer_rows,
    )

    invoices = []
    payments = []
    refunds = []
    payment_id = 30001
    refund_id = 40001
    start = date(2026, 1, 1)
    for index in range(1, 601):
        customer_id = 101 + (index - 1) % 20
        total_cents = 10_000 + (index * 7_919) % 190_000
        issued_on = start + timedelta(days=index % 330)
        due_on = issued_on + timedelta(days=30)
        if index % 10 == 0:
            status = "void"
        elif index % 5 in (1, 2):
            status = "paid"
        else:
            status = "open"
        invoice_id = 10_000 + index
        number = f"INV-PERF-{index:05d}"
        invoices.append(
            (
                invoice_id,
                3,
                customer_id,
                number,
                status,
                total_cents,
                issued_on,
                due_on,
                datetime(2026, 1, 1, 1, index % 60, tzinfo=timezone.utc),
            )
        )
        if status == "void":
            continue
        first = total_cents // 2 if status == "paid" else total_cents // 3
        second = total_cents - first if status == "paid" else total_cents // 3
        payments.append(
            (
                payment_id,
                invoice_id,
                first,
                datetime.combine(issued_on + timedelta(days=10), time(12, 0), tzinfo=timezone.utc),
            )
        )
        payment_id += 1
        payments.append(
            (
                payment_id,
                invoice_id,
                second,
                datetime.combine(issued_on + timedelta(days=20), time(12, 0), tzinfo=timezone.utc),
            )
        )
        payment_id += 1
        refunds.append(
            (
                refund_id,
                invoice_id,
                max(1, total_cents // 200),
                datetime.combine(issued_on + timedelta(days=25), time(9, 0), tzinfo=timezone.utc),
            )
        )
        refund_id += 1
        refunds.append(
            (
                refund_id,
                invoice_id,
                max(2, total_cents // 300),
                datetime.combine(issued_on + timedelta(days=26), time(9, 0), tzinfo=timezone.utc),
            )
        )
        refund_id += 1

    for index in range(1, 4001):
        invoice_id = 20_000 + index
        due_on = start + timedelta(days=index % 500)
        invoices.append(
            (
                invoice_id,
                4,
                201 + (index - 1) % 20,
                f"INV-DEEP-{index:05d}",
                "open",
                10_000 + index,
                due_on - timedelta(days=30),
                due_on,
                datetime(2026, 1, 1, 2, index % 60, tzinfo=timezone.utc),
            )
        )

    _bulk(
        "ledger_invoice",
        [
            "id",
            "workspace_id",
            "customer_id",
            "number",
            "status",
            "total_cents",
            "issued_on",
            "due_on",
            "created_at",
        ],
        invoices,
    )
    _bulk(
        "ledger_payment",
        ["id", "invoice_id", "amount_cents", "paid_at"],
        payments,
    )
    _bulk(
        "ledger_refund",
        ["id", "invoice_id", "amount_cents", "refunded_at"],
        refunds,
    )
    with connection.cursor() as cursor:
        cursor.execute(
            "ANALYZE ledger_workspace, ledger_customer, ledger_invoice, "
            "ledger_payment, ledger_refund"
        )


def _cutoff(as_of):
    value = date.fromisoformat(as_of) if isinstance(as_of, str) else as_of
    return datetime.combine(value + timedelta(days=1), time.min, tzinfo=timezone.utc)


def _as_of_date(value):
    return date.fromisoformat(value) if isinstance(value, str) else value


def oracle_summary(as_of):
    as_of_date = _as_of_date(as_of)
    cutoff = _cutoff(as_of_date)
    payments_by_invoice = {}
    refunds_by_invoice = {}
    for row in PAYMENTS:
        if _parse_dt(row["paid_at"]) < cutoff:
            payments_by_invoice[row["invoice_id"]] = (
                payments_by_invoice.get(row["invoice_id"], 0) + row["amount_cents"]
            )
    for row in REFUNDS:
        if _parse_dt(row["refunded_at"]) < cutoff:
            refunds_by_invoice[row["invoice_id"]] = (
                refunds_by_invoice.get(row["invoice_id"], 0) + row["amount_cents"]
            )
    eligible = [row for row in INVOICES if row["status"] in ("open", "paid")]
    eligible_ids = {row["id"] for row in eligible}
    aging = {"current": 0, "1_30": 0, "31_60": 0, "61_plus": 0}
    by_customer = {}
    totals = {
        "invoice_count": len(eligible),
        "open_count": sum(1 for row in eligible if row["status"] == "open"),
        "overdue_count": 0,
        "billed_cents": sum(row["total_cents"] for row in eligible),
        "paid_cents": sum(
            amount for invoice_id, amount in payments_by_invoice.items() if invoice_id in eligible_ids
        ),
        "refunded_cents": sum(
            amount for invoice_id, amount in refunds_by_invoice.items() if invoice_id in eligible_ids
        ),
    }
    for row in eligible:
        paid = payments_by_invoice.get(row["id"], 0)
        refunded = refunds_by_invoice.get(row["id"], 0)
        outstanding = row["total_cents"] - paid + refunded
        customer = next(item for item in CUSTOMERS if item["id"] == row["customer_id"])
        group = by_customer.setdefault(
            customer["id"],
            {"id": customer["id"], "name": customer["name"], "outstanding_cents": 0},
        )
        group["outstanding_cents"] += outstanding
        if outstanding > 0:
            due_on = date.fromisoformat(row["due_on"])
            if due_on < as_of_date:
                totals["overdue_count"] += 1
            days = (as_of_date - due_on).days
            if days <= 0:
                aging["current"] += outstanding
            elif days <= 30:
                aging["1_30"] += outstanding
            elif days <= 60:
                aging["31_60"] += outstanding
            else:
                aging["61_plus"] += outstanding
    top = [item for item in by_customer.values() if item["outstanding_cents"] > 0]
    top.sort(key=lambda item: (-item["outstanding_cents"], item["id"]))
    workspace = WORKSPACES[0]
    return {
        "workspace": {
            "slug": workspace["slug"],
            "name": workspace["name"],
            "currency": workspace["base_currency"],
        },
        "as_of": as_of_date.isoformat(),
        **totals,
        "outstanding_cents": totals["billed_cents"] - totals["paid_cents"] + totals["refunded_cents"],
        "aging": aging,
        "top_customers": top[:5],
    }


def oracle_list(as_of, status=None, overdue=None, query=""):
    as_of_date = _as_of_date(as_of)
    cutoff = _cutoff(as_of_date)
    customers = {item["id"]: item for item in CUSTOMERS}
    rows = []
    for row in INVOICES:
        if status is not None and row["status"] != status:
            continue
        customer = customers[row["customer_id"]]
        needle = query.strip().lower()
        if needle and needle not in row["number"].lower() and needle not in customer["name"].lower():
            continue
        paid = sum(
            item["amount_cents"]
            for item in PAYMENTS
            if item["invoice_id"] == row["id"] and _parse_dt(item["paid_at"]) < cutoff
        )
        refunded = sum(
            item["amount_cents"]
            for item in REFUNDS
            if item["invoice_id"] == row["id"] and _parse_dt(item["refunded_at"]) < cutoff
        )
        balance = row["total_cents"] - paid + refunded
        is_overdue = (
            row["status"] != "void"
            and balance > 0
            and date.fromisoformat(row["due_on"]) < as_of_date
        )
        if overdue is not None and is_overdue != overdue:
            continue
        rows.append(
            {
                "id": row["id"],
                "number": row["number"],
                "status": row["status"],
                "customer": {"id": customer["id"], "name": customer["name"]},
                "total_cents": row["total_cents"],
                "paid_cents": paid,
                "refunded_cents": refunded,
                "balance_cents": balance,
                "currency": "USD",
                "issued_on": row["issued_on"],
                "due_on": row["due_on"],
            }
        )
    rows.sort(key=lambda item: (item["due_on"], item["id"]), reverse=True)
    return rows


def get_json(client, path, params=None):
    response = client.get(path, params or {})
    try:
        body = response.json()
    except (ValueError, json.JSONDecodeError):
        body = None
    return response, body


def request_json(client, path, params=None):
    response, body = get_json(client, path, params)
    assert response.status_code == 200, (
        f"{path} returned {response.status_code}: {response.content[:800]!r}"
    )
    return body


def walk_pages(client, path, params, page_size):
    results = []
    pages = 0
    cursor = None
    while True:
        page_params = dict(params)
        page_params["page_size"] = page_size
        if cursor is not None:
            page_params["cursor"] = cursor
        body = request_json(client, path, page_params)
        assert body["page_size"] == page_size
        results.extend(body["results"])
        pages += 1
        cursor = body["next_cursor"]
        if cursor is None:
            return results, pages
        assert pages < 100, "cursor walk did not terminate"


def _plan_nodes(node):
    yield node
    for child in node.get("Plans", []):
        yield from _plan_nodes(child)


def explain_json(sql):
    with connection.cursor() as cursor:
        cursor.execute("EXPLAIN (ANALYZE, BUFFERS, FORMAT JSON) " + sql)
        payload = cursor.fetchone()[0]
    if isinstance(payload, str):
        payload = json.loads(payload)
    if isinstance(payload, list):
        payload = payload[0]
    return payload["Plan"]


def invoice_plan(sql):
    root = explain_json(sql)
    nodes = list(_plan_nodes(root))
    invoice_nodes = [node for node in nodes if node.get("Relation Name") == "ledger_invoice"]
    assert invoice_nodes, f"plan did not touch ledger_invoice: {root}"
    return root, nodes, invoice_nodes


def index_prefixes(table):
    with connection.cursor() as cursor:
        cursor.execute(
            """
            SELECT i.indexrelid::regclass::text,
                   array_agg(a.attname ORDER BY u.ord)::text[]
            FROM pg_index i
            JOIN pg_class c ON c.oid = i.indrelid
            JOIN LATERAL unnest(i.indkey) WITH ORDINALITY AS u(attnum, ord) ON true
            JOIN pg_attribute a ON a.attrelid = c.oid AND a.attnum = u.attnum
            WHERE c.relname = %s
              AND i.indisvalid
              AND i.indisready
              AND i.indpred IS NULL
            GROUP BY i.indexrelid
            ORDER BY i.indexrelid::regclass::text
            """,
            [table],
        )
        return cursor.fetchall()


def has_index_prefix(table, prefix):
    return any(columns[: len(prefix)] == prefix for _, columns in index_prefixes(table))


def main_invoice_select(captured_queries):
    candidates = []
    for query in captured_queries:
        sql = query["sql"]
        upper = sql.upper()
        if "LEDGER_INVOICE" in upper and "ORDER BY" in upper and "SELECT" in upper:
            candidates.append(sql)
    assert candidates, "no invoice select was captured"
    return candidates[-1]
