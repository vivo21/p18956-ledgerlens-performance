import contextlib
import os
import re
import secrets
import shutil
import socket
import subprocess
import sys
import tempfile
from pathlib import Path


def _candidate_bin_dirs():
    configured = os.environ.get("PG_BIN_DIR")
    if configured:
        yield Path(configured)
    for executable in ("initdb", "pg_ctl"):
        found = shutil.which(executable)
        if found:
            yield Path(found).resolve().parent
    yield Path("D:/pgsql/pgsql/bin")
    yield Path("D:/pgsql/bin")
    for base in (
        Path("C:/Program Files/PostgreSQL"),
        Path("/usr/lib/postgresql"),
        Path("/usr/local/pgsql"),
    ):
        if base.is_dir():
            for child in sorted(base.iterdir(), reverse=True):
                if child.is_dir():
                    yield child / "bin"
                    yield child


def _find_bin_dir():
    for directory in _candidate_bin_dirs():
        if (directory / "initdb.exe").is_file() or (directory / "initdb").is_file():
            if (
                (directory / "pg_ctl.exe").is_file()
                or (directory / "pg_ctl").is_file()
            ):
                return directory
    raise SystemExit(
        "PostgreSQL 17 server binaries were not found. "
        "Install PostgreSQL 17 and put initdb/pg_ctl on PATH, "
        "or set PG_BIN_DIR to the PostgreSQL 17 bin directory. "
        "Alternatively set PG_EXTERNAL=1 and provide an existing server "
        "through PGHOST/PGPORT/PGUSER/PGPASSWORD."
    )


def _tool(directory, name):
    for suffix in (".exe", ""):
        candidate = directory / (name + suffix)
        if candidate.is_file():
            return str(candidate)
    raise SystemExit(f"missing PostgreSQL tool {name} under {directory}")


def _run(command, *, timeout):
    return subprocess.run(
        command,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=timeout,
    )


def _free_port():
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.bind(("127.0.0.1", 0))
        return sock.getsockname()[1]


def _version(initdb):
    result = _run([initdb, "--version"], timeout=20)
    output = (result.stdout + result.stderr).strip()
    match = re.search(r"PostgreSQL\)\s+(\d+)\.", output)
    if not match:
        raise SystemExit(f"cannot determine PostgreSQL version from: {output}")
    major = int(match.group(1))
    if major != 17:
        raise SystemExit(
            f"PostgreSQL 17 is required; {initdb} reports major version {major}. "
            "Set PG_BIN_DIR to a PostgreSQL 17 bin directory."
        )
    display_version = re.search(r"PostgreSQL\)\s+([0-9.]+)", output)
    return "PostgreSQL " + display_version.group(1)


def _require_external():
    if "PGPASSWORD" not in os.environ:
        raise SystemExit(
            "PG_EXTERNAL=1 requires PGPASSWORD to be supplied by the caller. "
            "No password is stored in the repository."
        )


@contextlib.contextmanager
def managed_postgres(notify=True):
    """Yield connection environment; start an isolated PG 17 cluster when needed."""
    if os.environ.get("PG_EXTERNAL") == "1":
        _require_external()
        yield {}
        return

    bin_dir = _find_bin_dir()
    initdb = _tool(bin_dir, "initdb")
    pg_ctl = _tool(bin_dir, "pg_ctl")
    version = _version(initdb)
    port = int(os.environ.get("PGPORT") or _free_port())
    if not 1 <= port <= 65535:
        raise SystemExit(f"invalid PGPORT: {port}")
    password = secrets.token_urlsafe(24)
    root = Path(tempfile.mkdtemp(prefix="ledgerlens-pg-"))
    data = root / "data"
    log = root / "postgres.log"
    password_file = root / "initdb-password"
    started = False
    try:
        password_file.write_text(password, encoding="utf-8")
        result = _run(
            [
                initdb,
                "-D",
                str(data),
                "--auth=scram-sha-256",
                "--username=postgres",
                "--pwfile",
                str(password_file),
                "--encoding=UTF8",
                "--locale=C",
            ],
            timeout=120,
        )
        if result.returncode != 0:
            raise SystemExit(
                "initdb failed:\n" + (result.stdout + result.stderr).strip()
            )
        password_file.unlink(missing_ok=True)
        result = subprocess.run(
            [
                pg_ctl,
                "-D",
                str(data),
                "-l",
                str(log),
                "-o",
                f"-p {port} -h 127.0.0.1",
                "-w",
                "start",
            ],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            timeout=120,
        )
        if result.returncode != 0:
            tail = ""
            if log.exists():
                tail = "\n" + log.read_text(encoding="utf-8", errors="replace")[-2000:]
            raise SystemExit(
                "PostgreSQL start failed:\n"
                + (result.stdout + result.stderr).strip()
                + tail
            )
        started = True
        if notify:
            print(
                f"managed {version} at 127.0.0.1:{port} "
                "(temporary, random password, stopped after this command)",
                file=sys.stdout,
                flush=True,
            )
        yield {
            "PGHOST": "127.0.0.1",
            "PGPORT": str(port),
            "PGUSER": "postgres",
            "PGPASSWORD": password,
        }
    finally:
        if started:
            _run([pg_ctl, "-D", str(data), "-m", "fast", "-w", "stop"], timeout=60)
        shutil.rmtree(root, ignore_errors=True)
