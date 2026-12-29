import base64
import binascii
import json
from datetime import date, datetime, time, timedelta, timezone

from django.db import connection
from django.db.models import (
    BigIntegerField,
    ExpressionWrapper,
    F,
    OuterRef,
    Q,
    Subquery,
    Sum,
    Value,
)
from django.db.models.functions import Coalesce
from django.http import JsonResponse
from django.views.decorators.http import require_GET

from .models import Invoice, Payment, Refund, Workspace


STATUSES = {"open", "paid", "void"}
MAX_QUERY_LENGTH = 100
MAX_PAGE_SIZE = 100
DEFAULT_PAGE_SIZE = 20

ELIGIBLE_SQL = """
WITH eligible AS (
    SELECT i.id,
           i.customer_id,
           i.status,
           i.total_cents,
           i.due_on,
           COALESCE(p.total, 0)::bigint AS paid_cents,
           COALESCE(r.total, 0)::bigint AS refunded_cents,
           (i.total_cents - COALESCE(p.total, 0) + COALESCE(r.total, 0))::bigint
               AS balance_cents
    FROM ledger_invoice i
    LEFT JOIN (
        SELECT invoice_id, SUM(amount_cents)::bigint AS total
        FROM ledger_payment
        WHERE paid_at < %s
        GROUP BY invoice_id
    ) p ON p.invoice_id = i.id
    LEFT JOIN (
        SELECT invoice_id, SUM(amount_cents)::bigint AS total
        FROM ledger_refund
        WHERE refunded_at < %s
        GROUP BY invoice_id
    ) r ON r.invoice_id = i.id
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


def _encode_cursor(after_due_on, after_id, status, overdue, query, as_of):
    payload = {
        "v": 2,
        "after": [after_due_on.isoformat(), after_id],
        "filters": [status, overdue, query, as_of.isoformat()],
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
    if not isinstance(payload, dict) or payload.get("v") != 2:
        raise ValueError("invalid cursor")
    after = payload.get("after")
    filters = payload.get("filters")
    if (
        not isinstance(after, list)
        or len(after) != 2
        or not isinstance(after[0], str)
        or not isinstance(after[1], int)
        or after[1] < 1
        or not isinstance(filters, list)
        or len(filters) != 4
    ):
        raise ValueError("invalid cursor")
    try:
        after_due_on = datetime.strptime(after[0], "%Y-%m-%d").date()
    except ValueError as exc:
        raise ValueError("invalid cursor") from exc
    return after_due_on, after[1], filters


def _paid_subquery(cutoff):
    return (
        Payment.objects.filter(invoice_id=OuterRef("pk"), paid_at__lt=cutoff)
        .values("invoice_id")
        .annotate(total=Sum("amount_cents"))
        .values("total")
    )


def _refund_subquery(cutoff):
    return (
        Refund.objects.filter(invoice_id=OuterRef("pk"), refunded_at__lt=cutoff)
        .values("invoice_id")
        .annotate(total=Sum("amount_cents"))
        .values("total")
    )


def _annotate_balances(queryset, cutoff):
    paid = Coalesce(
        Subquery(_paid_subquery(cutoff), output_field=BigIntegerField()),
        Value(0, output_field=BigIntegerField()),
    )
    refunded = Coalesce(
        Subquery(_refund_subquery(cutoff), output_field=BigIntegerField()),
        Value(0, output_field=BigIntegerField()),
    )
    queryset = queryset.annotate(paid_cents=paid, refunded_cents=refunded)
    return queryset.annotate(
        balance_cents=ExpressionWrapper(
            F("total_cents") - F("paid_cents") + F("refunded_cents"),
            output_field=BigIntegerField(),
        )
    )


def _invoice_row(invoice, currency):
    return {
        "id": invoice.id,
        "number": invoice.number,
        "status": invoice.status,
        "customer": {"id": invoice.customer_id, "name": invoice.customer.name},
        "total_cents": invoice.total_cents,
        "paid_cents": invoice.paid_cents,
        "refunded_cents": invoice.refunded_cents,
        "balance_cents": invoice.balance_cents,
        "currency": currency,
        "issued_on": invoice.issued_on.isoformat(),
        "due_on": invoice.due_on.isoformat(),
    }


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

    base_params = [cutoff, cutoff, workspace.id]
    metrics_sql = (
        ELIGIBLE_SQL
        + """
        SELECT COUNT(*)::bigint AS invoice_count,
               COUNT(*) FILTER (WHERE status = 'open')::bigint AS open_count,
               COUNT(*) FILTER (
                   WHERE balance_cents > 0 AND due_on < %s
               )::bigint AS overdue_count,
               COALESCE(SUM(total_cents), 0)::bigint AS billed_cents,
               COALESCE(SUM(paid_cents), 0)::bigint AS paid_cents,
               COALESCE(SUM(refunded_cents), 0)::bigint AS refunded_cents,
               COALESCE(SUM(balance_cents) FILTER (
                   WHERE balance_cents > 0 AND due_on >= %s
               ), 0)::bigint AS current,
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
        """
    )
    metrics_params = base_params + [
        as_of,
        as_of,
        as_of - timedelta(days=30),
        as_of,
        as_of - timedelta(days=60),
        as_of - timedelta(days=30),
        as_of - timedelta(days=60),
    ]
    with connection.cursor() as cursor:
        cursor.execute(metrics_sql, metrics_params)
        columns = [column[0] for column in cursor.description]
        metrics = dict(zip(columns, cursor.fetchone()))

    top_sql = (
        ELIGIBLE_SQL
        + """
        SELECT e.customer_id AS id,
               c.name AS name,
               SUM(e.balance_cents)::bigint AS outstanding_cents
        FROM eligible e
        JOIN ledger_customer c ON c.id = e.customer_id
        GROUP BY e.customer_id, c.name
        HAVING SUM(e.balance_cents) > 0
        ORDER BY outstanding_cents DESC, e.customer_id ASC
        LIMIT 5
        """
    )
    with connection.cursor() as cursor:
        cursor.execute(top_sql, base_params)
        top_customers = [
            {"id": row[0], "name": row[1], "outstanding_cents": row[2]}
            for row in cursor.fetchall()
        ]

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
                "current": metrics["current"],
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

    filters = [status, overdue, query, as_of.isoformat()]
    after_due_on = None
    after_id = None
    cursor = request.GET.get("cursor")
    if cursor is not None:
        try:
            after_due_on, after_id, cursor_filters = _decode_cursor(cursor)
        except ValueError:
            return _error("invalid_cursor", "cursor is malformed.")
        if cursor_filters != filters:
            return _error(
                "cursor_filter_mismatch",
                "cursor belongs to a different filter set.",
            )

    cutoff = _cutoff(as_of)
    queryset = Invoice.objects.filter(workspace=workspace).select_related("customer")
    if status is not None:
        queryset = queryset.filter(status=status)
    if query:
        queryset = queryset.filter(
            Q(number__icontains=query) | Q(customer__name__icontains=query)
        )
    queryset = _annotate_balances(queryset, cutoff)
    if overdue is not None:
        overdue_q = Q(balance_cents__gt=0, due_on__lt=as_of) & ~Q(
            status=Invoice.STATUS_VOID
        )
        if overdue:
            queryset = queryset.filter(overdue_q)
        else:
            queryset = queryset.exclude(overdue_q)
    if after_due_on is not None:
        queryset = queryset.filter(
            Q(due_on__lt=after_due_on)
            | Q(due_on=after_due_on, id__lt=after_id)
        )
    rows = list(queryset.order_by("-due_on", "-id")[: page_size + 1])
    has_more = len(rows) > page_size
    page_rows = rows[:page_size]
    if status is not None:
        for invoice in page_rows:
            paid = (
                Payment.objects.filter(
                    invoice_id=invoice.id, paid_at__lt=cutoff
                ).aggregate(total=Sum("amount_cents"))["total"]
                or 0
            )
            refunded = (
                Refund.objects.filter(
                    invoice_id=invoice.id, refunded_at__lt=cutoff
                ).aggregate(total=Sum("amount_cents"))["total"]
                or 0
            )
            invoice.paid_cents = paid
            invoice.refunded_cents = refunded
            invoice.balance_cents = invoice.total_cents - paid + refunded
    next_cursor = None
    if has_more:
        last = page_rows[-1]
        next_cursor = _encode_cursor(
            last.due_on, last.id, status, overdue, query, as_of
        )

    return JsonResponse(
        {
            "workspace": workspace.slug,
            "as_of": as_of.isoformat(),
            "page_size": page_size,
            "results": [
                _invoice_row(invoice, workspace.base_currency)
                for invoice in page_rows
            ],
            "next_cursor": next_cursor,
        },
        json_dumps_params={"ensure_ascii": False},
    )
