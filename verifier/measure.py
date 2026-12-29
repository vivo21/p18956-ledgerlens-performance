import json
import os
import re
import subprocess
import sys
import time
from pathlib import Path

import psycopg
from psycopg import sql


PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from verifier.pgruntime import managed_postgres


def recreate_database():
    host = os.environ.get("PGHOST", "127.0.0.1")
    port = os.environ.get("PGPORT", "5433")
    user = os.environ.get("PGUSER", "postgres")
    if "PGPASSWORD" not in os.environ:
        raise SystemExit("PGPASSWORD is required when PG_EXTERNAL=1")
    database = os.environ.get("PGDATABASE", "ledgerlens_measure")
    if not re.fullmatch(r"[A-Za-z0-9_]+", database):
        raise SystemExit("PGDATABASE must contain only letters, digits, and underscores")
    with psycopg.connect(
        host=host, port=port, user=user, dbname="postgres", autocommit=True
    ) as connection:
        connection.execute(
            sql.SQL("DROP DATABASE IF EXISTS {} WITH (FORCE)").format(
                sql.Identifier(database)
            )
        )
        connection.execute(
            sql.SQL("CREATE DATABASE {}").format(sql.Identifier(database))
        )
    os.environ["PGDATABASE"] = database
    return database


def _measure_inner(database):
    os.environ.setdefault("DJANGO_SETTINGS_MODULE", "ledgerlens.settings")
    import django

    django.setup()
    from django.core.management import call_command
    from django.db import connection
    from django.test import Client
    from django.test.utils import CaptureQueriesContext

    from verifier.support import seed_scale

    call_command("migrate", interactive=False, verbosity=0)
    seed_scale()
    client = Client()
    output = {
        "database": database,
        "branch": subprocess.check_output(
            ["git", "rev-parse", "--abbrev-ref", "HEAD"],
            cwd=PROJECT_ROOT,
            text=True,
        ).strip(),
        "commit": subprocess.check_output(
            ["git", "rev-parse", "HEAD"], cwd=PROJECT_ROOT, text=True
        ).strip(),
        "measurements": {},
    }

    def capture(name, url, params):
        started = time.perf_counter()
        with CaptureQueriesContext(connection) as captured:
            response = client.get(url, params)
        elapsed_ms = round((time.perf_counter() - started) * 1000, 3)
        if response.status_code != 200:
            raise SystemExit(f"{name}: HTTP {response.status_code}")
        output["measurements"][name] = {
            "status": response.status_code,
            "sql_statements": len(captured.captured_queries),
            "elapsed_ms": elapsed_ms,
        }
        return response.json()

    capture(
        "summary_perf_600",
        "/api/workspaces/perf-600/summary",
        {"as_of": "2026-12-31"},
    )
    capture(
        "list_first_page_perf_600",
        "/api/workspaces/perf-600/invoices",
        {"as_of": "2026-12-31", "page_size": 20},
    )
    capture(
        "list_status_filter_perf_600",
        "/api/workspaces/perf-600/invoices",
        {"as_of": "2026-12-31", "status": "open", "page_size": 20},
    )
    cursor = None
    last_count = None
    total_ms = 0.0
    for page in range(12):
        params = {"as_of": "2026-12-31", "page_size": 50}
        if cursor is not None:
            params["cursor"] = cursor
        started = time.perf_counter()
        with CaptureQueriesContext(connection) as captured:
            response = client.get("/api/workspaces/deep-4000/invoices", params)
        total_ms += (time.perf_counter() - started) * 1000
        if response.status_code != 200:
            raise SystemExit(f"deep page {page + 1}: HTTP {response.status_code}")
        body = response.json()
        cursor = body["next_cursor"]
        last_count = len(captured.captured_queries)
    output["measurements"]["deep_pages_1_to_12"] = {
        "pages": 12,
        "page_size": 50,
        "last_page_sql_statements": last_count,
        "total_elapsed_ms": round(total_ms, 3),
    }
    print(json.dumps(output, ensure_ascii=False, indent=2))


def measure():
    os.environ.setdefault("PGDATABASE", "ledgerlens_measure")
    with managed_postgres(notify=False) as runtime_env:
        os.environ.update(runtime_env)
        database = recreate_database()
        _measure_inner(database)


if __name__ == "__main__":
    measure()
