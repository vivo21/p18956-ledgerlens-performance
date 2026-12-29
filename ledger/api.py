import base64
import binascii
import hashlib
import json
from datetime import date, datetime, time, timedelta, timezone

from django.db import connection
from django.http import JsonResponse
from django.views.decorators.http import require_GET

from .models import Workspace


STATUSES = {"open", "paid", "void"}
MAX_QUERY_LENGTH = 100
MAX_PAGE_SIZE = 100
DEFAULT_PAGE_SIZE = 20

ELIGIBLE_CTE = """
WITH eligible AS (
    SELECT i.id,
           i.customer_id,
           i.status,
           i.total_cents,
           i.due_on,
           COALESCE(p.paid, 0)::bigint AS paid_cents,
           COALESCE(r.refunded, 0)::bigint AS refunded_cents,
           (i.total_cents - COALESCE(p.paid, 0) + COALESCE(r.refunded, 0))::bigint
               AS balance_cents
    FROM ledger_invoice i
    LEFT JOIN LATERAL (
        SELECT SUM(amount_cents)::bigint AS paid
        FROM ledger_payment
        WHERE invoice_id = i.id
          AND paid_at < %s
    ) p ON true
    LEFT JOIN LATERAL (
        SELECT SUM(amount_cents)::bigint AS refunded
        FROM ledger_refund
        WHERE invoice_id = i.id
          AND refunded_at < %s
    ) r ON true
    WHERE i.workspace_id = %s
      AND i.status IN ('open', 'paid')
)
"""


def _error(code, message, status=400):
    return JsonResponse(
        {"error": {"code": code, "message": message}},
        status=status,
        json_dumps_params={"ensure_ascii": False},
    )


def _parse_as_of(raw):
    if raw is None:
        return datetime.now(timezone.utc).date()
    if len(raw) != 10:
        raise ValueError("invalid as_of")
    try:
        return datetime.strptime(raw, "%Y-%m-%d").date()
    except ValueError as exc:
        raise ValueError("invalid as_of") from exc


def _parse_bool(raw, field):
    if raw is None:
        return None
    lowered = raw.strip().lower()
    if lowered == "true":
        return True
    if lowered == "false":
        return False
    raise ValueError("invalid " + field)


def _parse_page_size(raw):
    if raw is None:
        return DEFAULT_PAGE_SIZE
    if not raw.isdigit():
        raise ValueError("invalid page_size")
    value = int(raw)
    if value < 1 or value > MAX_PAGE_SIZE:
        raise ValueError("invalid page_size")
    return value


def _parse_query(raw):
    if raw is None:
        return ""
    value = raw.strip()
    if len(value) > MAX_QUERY_LENGTH:
        raise ValueError("invalid q")
    return value


def _cutoff(as_of):
    return datetime.combine(
        as_of + timedelta(days=1), time.min, tzinfo=timezone.utc
    )


def _like_pattern(value):
    escaped = (
        value.replace("\\", "\\\\")
        .replace("%", "\\%")
        .replace("_", "\\_")
    )
    return "%" + escaped + "%"


def _fingerprint(status, overdue, query, as_of):
    raw = json.dumps(
        [status, overdue, query, as_of.isoformat()],
        separators=(",", ":"),
        ensure_ascii=True,
    ).encode("ascii")
    return hashlib.sha256(raw).hexdigest()[:16]


def _encode_cursor(due_on, invoice_id, status, overdue, query, as_of):
    payload = {
        "v": "alt1",
        "due": due_on.isoformat(),
        "id": invoice_id,
        "fp": _fingerprint(status, overdue, query, as_of),
    }
    raw = json.dumps(payload, separators=(",", ":"), ensure_ascii=True).encode(
        "ascii"
    )
    return base64.urlsafe_b64encode(raw).decode("ascii").rstrip("=")


def _decode_cursor(token):
    if not token:
        raise ValueError("invalid cursor")
    try:
        padding = "=" * (-len(token) % 4)
        raw = base64.urlsafe_b64decode((token + padding).encode("ascii"))
        payload = json.loads(raw.decode("utf-8"))
    except (ValueError, UnicodeError, binascii.Error, json.JSONDecodeError) as exc:
        raise ValueError("invalid cursor") from exc
    if not isinstance(payload, dict) or payload.get("v") != "alt1":
        raise ValueError("invalid cursor")
    due_raw = payload.get("due")
    invoice_id = payload.get("id")
    fingerprint = payload.get("fp")
    if (
        not isinstance(due_raw, str)
        or not isinstance(invoice_id, int)
        or invoice_id < 1
        or not isinstance(fingerprint, str)
        or len(fingerprint) != 16
    ):
        raise ValueError("invalid cursor")
    try:
        due_on = datetime.strptime(due_raw, "%Y-%m-%d").date()
    except ValueError as exc:
        raise ValueError("invalid cursor") from exc
    return due_on, invoice_id, fingerprint


@require_GET
def health(request):
    return JsonResponse({"ok": True})


@require_GET
def summary(request, slug):
    workspace = Workspace.objects.filter(slug=slug).first()
    if workspace is None:
        return _error("workspace_not_found", "Workspace does not exist.", 404)
    try:
        as_of = _parse_as_of(request.GET.get("as_of"))
    except ValueError:
        return _error("invalid_as_of", "as_of must be a YYYY-MM-DD date.")
    cutoff = _cutoff(as_of)
    sql = (
        ELIGIBLE_CTE
        + """
        , totals AS (
            SELECT COUNT(*)::int AS invoice_count,
                   COUNT(*) FILTER (WHERE status = 'open')::int AS open_count,
                   COUNT(*) FILTER (
                       WHERE balance_cents > 0 AND due_on < %s
                   )::int AS overdue_count,
                   COALESCE(SUM(total_cents), 0)::bigint AS billed_cents,
                   COALESCE(SUM(paid_cents), 0)::bigint AS paid_cents,
                   COALESCE(SUM(refunded_cents), 0)::bigint AS refunded_cents,
                   COALESCE(SUM(balance_cents) FILTER (
                       WHERE balance_cents > 0 AND due_on >= %s
                   ), 0)::bigint AS current_cents,
                   COALESCE(SUM(balance_cents) FILTER (
                       WHERE balance_cents > 0
                         AND due_on >= %s AND due_on < %s
                   ), 0)::bigint AS days_1_30,
                   COALESCE(SUM(balance_cents) FILTER (
                       WHERE balance_cents > 0
                         AND due_on >= %s AND due_on < %s
                   ), 0)::bigint AS days_31_60,
                   COALESCE(SUM(balance_cents) FILTER (
                       WHERE balance_cents > 0 AND due_on < %s
                   ), 0)::bigint AS days_61_plus
            FROM eligible
        ),
        top_rows AS (
            SELECT e.customer_id AS id,
                   c.name AS name,
                   SUM(e.balance_cents)::bigint AS outstanding_cents
            FROM eligible e
            JOIN ledger_customer c ON c.id = e.customer_id
            GROUP BY e.customer_id, c.name
            HAVING SUM(e.balance_cents) > 0
            ORDER BY outstanding_cents DESC, id ASC
            LIMIT 5
        )
        SELECT t.*,
               COALESCE(
                   (
                       SELECT jsonb_agg(
                           jsonb_build_object(
                               'id', id,
                               'name', name,
                               'outstanding_cents', outstanding_cents
                           )
                           ORDER BY outstanding_cents DESC, id ASC
                       )
                       FROM top_rows
                   ),
                   '[]'::jsonb
               ) AS top_customers
        FROM totals t
        """
    )
    params = [
        cutoff,
        cutoff,
        workspace.id,
        as_of,
        as_of,
        as_of - timedelta(days=30),
        as_of,
        as_of - timedelta(days=60),
        as_of - timedelta(days=30),
        as_of - timedelta(days=60),
    ]
    with connection.cursor() as cursor:
        cursor.execute(sql, params)
        columns = [column[0] for column in cursor.description]
        metrics = dict(zip(columns, cursor.fetchone()))
    top_customers = metrics["top_customers"]
    if isinstance(top_customers, str):
        top_customers = json.loads(top_customers)

    return JsonResponse(
        {
            "workspace": {
                "slug": workspace.slug,
                "name": workspace.name,
                "currency": workspace.base_currency,
            },
            "as_of": as_of.isoformat(),
            "invoice_count": metrics["invoice_count"],
            "open_count": metrics["open_count"],
            "overdue_count": metrics["overdue_count"],
            "billed_cents": metrics["billed_cents"],
            "paid_cents": metrics["paid_cents"],
            "refunded_cents": metrics["refunded_cents"],
            "outstanding_cents": metrics["billed_cents"]
            - metrics["paid_cents"]
            + metrics["refunded_cents"],
            "aging": {
                "current": metrics["current_cents"],
                "1_30": metrics["days_1_30"],
                "31_60": metrics["days_31_60"],
                "61_plus": metrics["days_61_plus"],
            },
            "top_customers": top_customers,
        },
        json_dumps_params={"ensure_ascii": False},
    )


@require_GET
def invoices(request, slug):
    workspace = Workspace.objects.filter(slug=slug).first()
    if workspace is None:
        return _error("workspace_not_found", "Workspace does not exist.", 404)
    try:
        as_of = _parse_as_of(request.GET.get("as_of"))
        status = request.GET.get("status")
        if status == "":
            status = None
        if status is not None and status not in STATUSES:
            raise ValueError("invalid status")
        overdue = _parse_bool(request.GET.get("overdue"), "overdue")
        page_size = _parse_page_size(request.GET.get("page_size"))
        query = _parse_query(request.GET.get("q"))
    except ValueError as exc:
        message = str(exc)
        if message == "invalid status":
            return _error("invalid_status", "status must be open, paid, or void.")
        if message == "invalid overdue":
            return _error("invalid_overdue", "overdue must be true or false.")
        if message == "invalid page_size":
            return _error("invalid_page_size", "page_size must be an integer from 1 to 100.")
        if message == "invalid q":
            return _error("invalid_q", "q must be at most 100 characters.")
        return _error("invalid_as_of", "as_of must be a YYYY-MM-DD date.")

    fingerprint = _fingerprint(status, overdue, query, as_of)
    after_due_on = None
    after_id = None
    cursor = request.GET.get("cursor")
    if cursor is not None:
        try:
            after_due_on, after_id, cursor_fingerprint = _decode_cursor(cursor)
        except ValueError:
            return _error("invalid_cursor", "cursor is malformed.")
        if cursor_fingerprint != fingerprint:
            return _error(
                "cursor_filter_mismatch",
                "cursor belongs to a different filter set.",
            )

    cutoff = _cutoff(as_of)
    params = [cutoff, cutoff, workspace.id]
    inner = """
        SELECT i.id,
               i.number,
               i.status,
               i.customer_id,
               c.name AS customer_name,
               i.total_cents,
               COALESCE(p.paid, 0)::bigint AS paid_cents,
               COALESCE(r.refunded, 0)::bigint AS refunded_cents,
               (
                   i.total_cents - COALESCE(p.paid, 0) + COALESCE(r.refunded, 0)
               )::bigint AS balance_cents,
               i.issued_on,
               i.due_on
        FROM ledger_invoice i
        JOIN ledger_customer c ON c.id = i.customer_id
        LEFT JOIN LATERAL (
            SELECT SUM(amount_cents)::bigint AS paid
            FROM ledger_payment
            WHERE invoice_id = i.id
              AND paid_at < %s
        ) p ON true
        LEFT JOIN LATERAL (
            SELECT SUM(amount_cents)::bigint AS refunded
            FROM ledger_refund
            WHERE invoice_id = i.id
              AND refunded_at < %s
        ) r ON true
        WHERE i.workspace_id = %s
    """
    if status is not None:
        inner += " AND i.status = %s"
        params.append(status)
    if query:
        pattern = _like_pattern(query)
        inner += (
            " AND (i.number ILIKE %s ESCAPE '\\'"
            " OR c.name ILIKE %s ESCAPE '\\')"
        )
        params.extend([pattern, pattern])
    if after_due_on is not None:
        inner += " AND (i.due_on, i.id) < (%s::date, %s::bigint)"
        params.extend([after_due_on, after_id])

    outer = "SELECT * FROM rows"
    if overdue is not None:
        if overdue:
            outer += (
                " WHERE status <> 'void'"
                " AND balance_cents > 0 AND due_on < %s"
            )
        else:
            outer += (
                " WHERE NOT (status <> 'void'"
                " AND balance_cents > 0 AND due_on < %s)"
            )
        params.append(as_of)
    outer += " ORDER BY due_on DESC, id DESC LIMIT %s"
    params.append(page_size + 1)
    sql = "WITH rows AS (" + inner + ") " + outer

    with connection.cursor() as cursor:
        cursor.execute(sql, params)
        columns = [column[0] for column in cursor.description]
        fetched = [dict(zip(columns, row)) for row in cursor.fetchall()]

    has_more = len(fetched) > page_size
    page_rows = fetched[:page_size]
    next_cursor = None
    if has_more:
        last = page_rows[-1]
        next_cursor = _encode_cursor(
            last["due_on"], last["id"], status, overdue, query, as_of
        )

    results = [
        {
            "id": row["id"],
            "number": row["number"],
            "status": row["status"],
            "customer": {"id": row["customer_id"], "name": row["customer_name"]},
            "total_cents": row["total_cents"],
            "paid_cents": row["paid_cents"],
            "refunded_cents": row["refunded_cents"],
            "balance_cents": row["balance_cents"],
            "currency": workspace.base_currency,
            "issued_on": row["issued_on"].isoformat(),
            "due_on": row["due_on"].isoformat(),
        }
        for row in page_rows
    ]

    return JsonResponse(
        {
            "workspace": workspace.slug,
            "as_of": as_of.isoformat(),
            "page_size": page_size,
            "results": results,
            "next_cursor": next_cursor,
        },
        json_dumps_params={"ensure_ascii": False},
    )
