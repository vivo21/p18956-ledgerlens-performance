import os
import re
import subprocess
import sys
from pathlib import Path

import psycopg
from psycopg import sql


PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from verifier.pgruntime import managed_postgres


def ensure_database():
    host = os.environ.get("PGHOST", "127.0.0.1")
    port = os.environ.get("PGPORT", "5433")
    user = os.environ.get("PGUSER", "postgres")
    if "PGPASSWORD" not in os.environ:
        raise SystemExit("PGPASSWORD is required when PG_EXTERNAL=1")
    database = os.environ.get("PGDATABASE", "ledgerlens_verify")
    if not re.fullmatch(r"[A-Za-z0-9_]+", database):
        raise SystemExit("PGDATABASE must contain only letters, digits, and underscores")
    with psycopg.connect(
        host=host, port=port, user=user, dbname="postgres", autocommit=True
    ) as connection:
        exists = connection.execute(
            "SELECT 1 FROM pg_database WHERE datname = %s", [database]
        ).fetchone()
        if not exists:
            connection.execute(
                sql.SQL("CREATE DATABASE {}").format(sql.Identifier(database))
            )
    return database


def main():
    os.environ.setdefault("PGDATABASE", "ledgerlens_verify")
    with managed_postgres() as runtime_env:
        os.environ.update(runtime_env)
        database = ensure_database()
        env = dict(os.environ)
        env["PGDATABASE"] = database
        command = [
            sys.executable,
            "-m",
            "pytest",
            "-p",
            "no:cacheprovider",
            "--create-db",
            "-vv",
            "--tb=short",
        ]
        completed = subprocess.run(command, env=env)
    raise SystemExit(completed.returncode)


if __name__ == "__main__":
    main()
