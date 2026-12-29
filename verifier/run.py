import os
import re
import subprocess
import sys

import psycopg
from psycopg import sql


def ensure_database():
    host = os.environ.setdefault("PGHOST", "127.0.0.1")
    port = os.environ.setdefault("PGPORT", "5433")
    user = os.environ.setdefault("PGUSER", "postgres")
    os.environ.setdefault("PGPASSWORD", "clawhunt123")
    database = os.environ.setdefault("PGDATABASE", "ledgerlens_verify")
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
