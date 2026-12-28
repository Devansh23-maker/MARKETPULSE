# Portable analytics core (v1.1)

The original v1.0.0 tag and private acceptance evidence remain unchanged. This runner builds core SQL/Python analytics and historical seller replay independently of Office. Excel COM automation and native Power BI verification still require a compatible Windows desktop. The v1.0 manifest describes only the tagged release; use the v1.1 branch/commit when reporting new test results.

## Setup on Linux, macOS or Windows

Use Python 3.12 or 3.13 and PostgreSQL 18. In a fresh checkout, create a virtual environment and install the portable dependencies:

```sh
python -m venv .venv
# Unix shells
. .venv/bin/activate
# On Windows PowerShell use .\.venv\Scripts\Activate.ps1 instead.
python -m pip install -r requirements-portable.txt
```

For a locally installed server, set MARKETPULSE_PG_BIN to its binary directory when executables are not on PATH. The Windows standard PostgreSQL 18 path remains supported. The local runner uses a dedicated cluster under artifacts/pg18 on loopback, port 55487, with a generated project key. Preserve the cluster and its key together. The local cluster must not be started as root.

Alternatively create a fresh, empty database named marketpulse (or marketpulse_test for synthetic testing) on your authorized PostgreSQL server. Set MARKETPULSE_DB_DSN via your secure environment or shell session. Do not commit credentials. The runner writes project schemas and replaces staging rows, so do not point it at a shared or pre-existing business database. The name check is a guard, not a substitute for isolation. Set MARKETPULSE_REQUIRE_EXTERNAL=1 to prohibit local cluster startup.

```sh
python -m src.core_cli --check
```

This checks PostgreSQL connectivity and nine read-only synthetic SQL invariants, without Olist data. For a real core rebuild, obtain all eleven original Olist CSVs as described in [data/README.md](../data/README.md), then:

```sh
python -m src.core_cli --run
```

The runner profiles sources, ingests transactionally, checks keys and monetary invariants, compares source/SQL/pandas, runs existing statistics and decisions, and replays seller prioritisation. It writes a scope-limited report at artifacts/runs/build/portable-core.json. It does not certify native Desktop reports or retrain or evaluate the frozen ML model. Archive prior output privately before a run. Do the full original Windows acceptance from the tagged v1.0 checkout when historical hashes must match.

CI runs synthetic Python tests on Linux and Windows (3.12/3.13), the read-only SQL fixtures in PostgreSQL 18, and standalone web demo tests. Private source data, reports, workbooks and models are not needed by CI. A full data-backed cross-machine rebuild requires the licensed local inputs; do not claim that synthetic checks certify it.

## v1.1 verification scope

The first Linux build passed 22 selected synthetic Python tests and five Node dashboard tests. The suite intentionally omits nine private-output integration tests in the selected files. The original v1.0 run of 33 tests is not reclassified as a v1.1 result. PostgreSQL integration and Windows matrix results must be read from the actual CI run. A complete second-machine analytical rebuild remains unverified without the source archives.
