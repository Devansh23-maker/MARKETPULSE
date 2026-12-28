"""PostgreSQL connections for the original Windows build and portable core.

Set MARKETPULSE_DB_DSN for a dedicated, already-created PostgreSQL database.
Otherwise use a project-owned loopback cluster; never manage an external service.
"""
from pathlib import Path
import os
import secrets
import shutil
import subprocess

# The previous Windows requirements used the pure-Python driver, which needs
# libpq from PostgreSQL on PATH. Retain that DLL discovery without changing
# non-Windows installations.
if os.name == "nt":
    _pg_bin = Path(os.environ.get("MARKETPULSE_PG_BIN", r"C:\Program Files\PostgreSQL\18\bin"))
    if _pg_bin.is_dir():
        os.environ["PATH"] = str(_pg_bin) + os.pathsep + os.environ.get("PATH", "")

import psycopg

ROOT = Path("artifacts").resolve()
DATA = ROOT / "pg18"
SECRET = ROOT / ".pgkey"
PORT = 55487


def postgres_bin(name):
    """Find a configured executable, an installed one, or the legacy path."""
    suffix = ".exe" if os.name == "nt" else ""
    executable = name + suffix
    configured = os.environ.get("MARKETPULSE_PG_BIN")
    if configured:
        candidate = Path(configured) / executable
        if not candidate.is_file():
            raise FileNotFoundError(f"{name} not found under MARKETPULSE_PG_BIN")
        return str(candidate)
    found = shutil.which(executable)
    if found:
        return found
    if os.name == "nt":
        legacy = Path(r"C:\Program Files\PostgreSQL\18\bin") / executable
        if legacy.is_file():
            return str(legacy)
    pg_config = shutil.which("pg_config")
    if pg_config:
        bindir = subprocess.run([pg_config, "--bindir"], check=True,
                                capture_output=True, text=True).stdout.strip()
        candidate = Path(bindir) / executable
        if candidate.is_file():
            return str(candidate)
    raise FileNotFoundError(f"Install PostgreSQL 18 or set MARKETPULSE_PG_BIN / MARKETPULSE_DB_DSN ({name})")


def _external(dsn):
    """Only allow an explicitly designated MARKETPULSE database."""
    db = psycopg.connect(dsn, connect_timeout=5)
    if db.info.dbname not in {"marketpulse", "marketpulse_test"}:
        db.close()
        raise ValueError("Use a dedicated database named marketpulse or marketpulse_test")
    return db


def _project_cluster():
    ROOT.mkdir(parents=True, exist_ok=True)
    initdb = postgres_bin("initdb")
    pg_ctl = postgres_bin("pg_ctl")
    if DATA.exists() and not SECRET.is_file():
        raise RuntimeError("Existing project cluster has no .pgkey; preserve and recover its original key")
    if not DATA.exists():
        if not SECRET.exists():
            fd = os.open(SECRET, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
            with os.fdopen(fd, "w") as key:
                key.write(secrets.token_hex(32))
        subprocess.run([initdb, "-D", str(DATA), "-U", "marketpulse", "-A",
                        "scram-sha-256", "--pwfile", str(SECRET), "-E", "UTF8",
                        "--locale=C"], check=True)
    base = [pg_ctl, "-D", str(DATA)]
    if subprocess.run(base + ["status"], capture_output=True).returncode:
        subprocess.run(base + ["-l", str(ROOT / "server.log"), "-o",
                               f"-p {PORT} -h 127.0.0.1", "start"], check=True)
    return psycopg.connect(host="127.0.0.1", port=PORT, dbname="postgres",
                           user="marketpulse", password=SECRET.read_text().strip(),
                           connect_timeout=5)


def connect():
    dsn = os.environ.get("MARKETPULSE_DB_DSN")
    if not dsn and os.environ.get("MARKETPULSE_REQUIRE_EXTERNAL") == "1":
        raise RuntimeError("MARKETPULSE_DB_DSN is required in this environment")
    return _external(dsn) if dsn else _project_cluster()


if __name__ == "__main__":
    with connect() as db:
        print(db.execute("select current_user,current_database(),version()").fetchone())
