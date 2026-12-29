from datetime import date, datetime, time, timedelta, timezone

from django.core.management.base import BaseCommand
from django.db import transaction

from ledger.models import Customer, Invoice, Payment, Refund, Workspace


CUSTOMERS = [
    "Acme 100% Co",
    "North_Star Ltd",
    "O'Brien & Sons",
    "Harbor Works",
    "Zeta Corp",
]


class Command(BaseCommand):
    help = "Create a deterministic synthetic ledger workspace for local practice."

    def add_arguments(self, parser):
        parser.add_argument("--invoices", type=int, default=600)
        parser.add_argument("--reset", action="store_true")
        parser.add_argument("--slug", default="atlas-demo")

    @transaction.atomic
    def handle(self, *args, **options):
        count = options["invoices"]
        if count < 1 or count > 5000:
            raise ValueError("--invoices must be between 1 and 5000")
        slug = options["slug"]
        workspace = Workspace.objects.filter(slug=slug).first()
        if workspace is not None and options["reset"]:
            workspace.invoices.all().delete()
            workspace.customers.all().delete()
            workspace.delete()
            workspace = None
        if workspace is None:
            workspace = Workspace.objects.create(
                slug=slug, name="Atlas Demo Ledger", base_currency="USD"
            )
        elif workspace.invoices.exists():
            self.stdout.write(
                self.style.WARNING(
                    "workspace already has invoices; use --reset to rebuild it"
                )
            )
            return

        customers = [
            Customer.objects.create(
                workspace=workspace,
                name=name,
                email=f"billing+{index}@example.test",
            )
            for index, name in enumerate(CUSTOMERS, start=1)
        ]
        invoices = []
        payments = []
        refunds = []
        start = date(2026, 1, 1)
        for index in range(1, count + 1):
            customer = customers[(index - 1) % len(customers)]
            total_cents = 10_000 + (index * 7_919) % 190_000
            issued_on = start + timedelta(days=index % 330)
            due_on = issued_on + timedelta(days=30)
            if index % 10 == 0:
                status = Invoice.STATUS_VOID
            elif index % 5 in (1, 2):
                status = Invoice.STATUS_PAID
            else:
                status = Invoice.STATUS_OPEN
            invoices.append(
                Invoice(
                    workspace=workspace,
                    customer=customer,
                    number=f"INV-2026-{index:05d}",
                    status=status,
                    total_cents=total_cents,
                    issued_on=issued_on,
                    due_on=due_on,
                )
            )
        Invoice.objects.bulk_create(invoices, batch_size=1000)
        stored = list(
            Invoice.objects.filter(workspace=workspace).order_by("id").values_list(
                "id", "status", "total_cents", "issued_on", flat=False
            )
        )
        for index, (invoice_id, status, total_cents, issued_on) in enumerate(
            stored, start=1
        ):
            if status == Invoice.STATUS_VOID:
                continue
            first_at = datetime.combine(
                issued_on + timedelta(days=5), time.min, tzinfo=timezone.utc
            )
            second_at = datetime.combine(
                issued_on + timedelta(days=20), time.min, tzinfo=timezone.utc
            )
            if status == Invoice.STATUS_PAID:
                first = total_cents // 2
                second = total_cents - first
                payments.append(
                    Payment(invoice_id=invoice_id, amount_cents=first, paid_at=first_at)
                )
                payments.append(
                    Payment(invoice_id=invoice_id, amount_cents=second, paid_at=second_at)
                )
                if index % 7 == 0:
                    refunds.append(
                        Refund(
                            invoice_id=invoice_id,
                            amount_cents=max(1, total_cents // 20),
                            refunded_at=second_at + timedelta(days=1),
                        )
                    )
            elif index % 3 == 0:
                amount = max(1, total_cents // 3)
                payments.append(
                    Payment(invoice_id=invoice_id, amount_cents=amount, paid_at=first_at)
                )
                if index % 11 == 0:
                    refunds.append(
                        Refund(
                            invoice_id=invoice_id,
                            amount_cents=max(1, amount // 10),
                            refunded_at=second_at,
                        )
                    )
        Payment.objects.bulk_create(payments, batch_size=2000)
        Refund.objects.bulk_create(refunds, batch_size=2000)
        self.stdout.write(
            self.style.SUCCESS(
                f"seeded workspace={slug} invoices={len(stored)} "
                f"payments={len(payments)} refunds={len(refunds)}"
            )
        )
