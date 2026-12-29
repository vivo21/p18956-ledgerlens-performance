import base64
import binascii
import json
from datetime import date, datetime, time, timedelta, timezone

from django.db.models import Q, Sum
from django.http import JsonResponse
from django.views.decorators.http import require_GET

from .models import Customer, Invoice, Payment, Refund, Workspace


STATUSES = {"open", "paid", "void"}
MAX_QUERY_LENGTH = 100
MAX_PAGE_SIZE = 100
DEFAULT_PAGE_SIZE = 20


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


def _encode_cursor(offset, status, overdue, query, as_of):
    payload = {
        "v": 1,
        "offset": offset,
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
    if not isinstance(payload, dict) or payload.get("v") != 1:
        raise ValueError("invalid cursor")
    offset = payload.get("offset")
    filters = payload.get("filters")
    if (
        not isinstance(offset, int)
        or offset < 0
        or not isinstance(filters, list)
        or len(filters) != 4
    ):
        raise ValueError("invalid cursor")
    return offset, filters


def _paid_and_refunded(invoice, cutoff):
    paid = (
        Payment.objects.filter(invoice=invoice, paid_at__lt=cutoff).aggregate(
            total=Sum("amount_cents")
        )["total"]
        or 0
    )
    refunded = (
        Refund.objects.filter(invoice=invoice, refunded_at__lt=cutoff).aggregate(
            total=Sum("amount_cents")
        )["total"]
        or 0
    )
    return paid, refunded


def _invoice_row(invoice, cutoff):
    paid, refunded = _paid_and_refunded(invoice, cutoff)
    customer = invoice.customer
    return {
        "id": invoice.id,
        "number": invoice.number,
        "status": invoice.status,
        "customer": {"id": customer.id, "name": customer.name},
        "total_cents": invoice.total_cents,
        "paid_cents": paid,
        "refunded_cents": refunded,
        "balance_cents": invoice.total_cents - paid + refunded,
        "currency": invoice.workspace.base_currency,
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

    invoices = Invoice.objects.filter(
        workspace=workspace, status__in=[Invoice.STATUS_OPEN, Invoice.STATUS_PAID]
    ).order_by("id")
    invoice_count = 0
    open_count = 0
    overdue_count = 0
    billed_cents = 0
    paid_cents = 0
    refunded_cents = 0
    aging = {"current": 0, "1_30": 0, "31_60": 0, "61_plus": 0}
    by_customer = {}

    for invoice in invoices:
        invoice_count += 1
        if invoice.status == Invoice.STATUS_OPEN:
            open_count += 1
        paid, refunded = _paid_and_refunded(invoice, cutoff)
        outstanding = invoice.total_cents - paid + refunded
        billed_cents += invoice.total_cents
        paid_cents += paid
        refunded_cents += refunded
        customer = invoice.customer
        entry = by_customer.setdefault(
            customer.id,
            {"id": customer.id, "name": customer.name, "outstanding_cents": 0},
        )
        entry["outstanding_cents"] += outstanding
        if outstanding > 0:
            if invoice.due_on < as_of:
                overdue_count += 1
            days_past_due = (as_of - invoice.due_on).days
            if days_past_due <= 0:
                aging["current"] += outstanding
            elif days_past_due <= 30:
                aging["1_30"] += outstanding
            elif days_past_due <= 60:
                aging["31_60"] += outstanding
            else:
                aging["61_plus"] += outstanding

    top_customers = [
        item for item in by_customer.values() if item["outstanding_cents"] > 0
    ]
    top_customers.sort(key=lambda item: (-item["outstanding_cents"], item["id"]))

    return JsonResponse(
        {
            "workspace": {
                "slug": workspace.slug,
                "name": workspace.name,
                "currency": workspace.base_currency,
            },
            "as_of": as_of.isoformat(),
            "invoice_count": invoice_count,
            "open_count": open_count,
            "overdue_count": overdue_count,
            "billed_cents": billed_cents,
            "paid_cents": paid_cents,
            "refunded_cents": refunded_cents,
            "outstanding_cents": billed_cents - paid_cents + refunded_cents,
            "aging": aging,
            "top_customers": top_customers[:5],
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
    offset = 0
    cursor = request.GET.get("cursor")
    if cursor is not None:
        try:
            offset, cursor_filters = _decode_cursor(cursor)
        except ValueError:
            return _error("invalid_cursor", "cursor is malformed.")
        if cursor_filters != filters:
            return _error(
                "cursor_filter_mismatch",
                "cursor belongs to a different filter set.",
            )

    cutoff = _cutoff(as_of)
    queryset = Invoice.objects.filter(workspace=workspace).order_by("-due_on", "-id")
    if status is not None:
        queryset = queryset.filter(status=status)
    if query:
        queryset = queryset.filter(
            Q(number__icontains=query) | Q(customer__name__icontains=query)
        )

    if overdue is None:
        window = list(queryset[offset : offset + page_size + 1])
        rows = [_invoice_row(invoice, cutoff) for invoice in window]
        has_more = len(rows) > page_size
        page_rows = rows[:page_size]
    else:
        all_rows = [_invoice_row(invoice, cutoff) for invoice in queryset.iterator()]
        filtered = []
        for row in all_rows:
            is_overdue = (
                row["status"] != Invoice.STATUS_VOID
                and row["balance_cents"] > 0
                and row["due_on"] < as_of.isoformat()
            )
            if is_overdue == overdue:
                filtered.append(row)
        window = filtered[offset : offset + page_size + 1]
        has_more = len(window) > page_size
        page_rows = window[:page_size]

    next_cursor = None
    if has_more:
        next_cursor = _encode_cursor(
            offset + len(page_rows), status, overdue, query, as_of
        )

    return JsonResponse(
        {
            "workspace": workspace.slug,
            "as_of": as_of.isoformat(),
            "page_size": page_size,
            "results": page_rows,
            "next_cursor": next_cursor,
        },
        json_dumps_params={"ensure_ascii": False},
    )
