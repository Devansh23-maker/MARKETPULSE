"""Portable core rebuild. No Office automation, ML training or v1.0 acceptance claims."""
import argparse
import json
from pathlib import Path
import sys

from src.database import connect
from src.profile import OUT, RUN, digest, files, profile
from src.warehouse import load
from src.analysis import reconcile, inference
from src.audit import audit
from src.decisions import decisions


def sql_check(db, path):
    return db.execute(Path(path).read_text(encoding="utf-8")).fetchall()


def fixtures(db):
    row = sql_check(db, "sql/fixtures.sql")[0]
    if not all(row):
        raise RuntimeError("SQL fixture failed")
    return len(row)


def core():
    paths = files()
    missing = [str(p) for p in paths.values() if not p.is_file()]
    if missing:
        raise FileNotFoundError("Acquire the documented source files first: " + ", ".join(missing))
    RUN.mkdir(parents=True, exist_ok=True)
    manifest = profile()
    load(manifest)
    with connect() as db:
        n = fixtures(db)
        checks = dict(sql_check(db, "sql/check.sql"))
        failures = {k: v for k, v in checks.items() if k.startswith("fail_") and v}
        if failures:
            raise RuntimeError(f"SQL validation failed: {failures}")
        observed = db.execute("select manifest from audit.runs order by id desc limit 1").fetchone()[0]
        if observed != manifest or any(digest(paths[k]) != entry["sha256"]
                                       for k, entry in manifest.items()):
            raise RuntimeError("Source fingerprint reconciliation failed")
    reconcile()
    audit()
    inference()
    decisions()
    from src.history import compare
    compare()
    result = {"status": "passed", "scope": "portable core and historical replay",
              "sql_fixture_assertions": n, "sql_failure_checks": sum(k.startswith("fail_") for k in checks),
              "source_files": {k: {"sha256": v["sha256"], "rows": v["rows"]}
                               for k, v in manifest.items()},
              "native_excel_powerbi": "not run", "locked_ml": "not run"}
    target = RUN / "portable-core.json"
    tmp = target.with_suffix(".tmp")
    tmp.write_text(json.dumps(result, indent=2), encoding="utf-8")
    tmp.replace(target)
    print(json.dumps(result, indent=2))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--check", action="store_true", help="check database connectivity and SQL fixtures only")
    mode.add_argument("--run", action="store_true", help="run full source-to-decision core, with local source files")
    args = parser.parse_args()
    if not __debug__:
        raise RuntimeError("Run with Python assertions enabled")
    if args.check:
        with connect() as db:
            version = db.execute("show server_version").fetchone()[0]
            print(f"PostgreSQL {version}; {fixtures(db)} synthetic SQL assertions passed.")
    else:
        core()


if __name__ == "__main__":
    main()
