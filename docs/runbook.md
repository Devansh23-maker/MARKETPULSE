# Rebuilding the core on Windows

Start at the root of a fresh checkout. The README lists the full sequence including the historical replay. The following commands cover the core stages only.

Use Python 3.13, PostgreSQL 18 installed in its standard Windows directory and the 11 inputs described in data/README.md. Install with the following commands.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-ml.txt
.\.venv\Scripts\python.exe -m src.pipeline --stage profile
.\.venv\Scripts\python.exe -m src.pipeline --all
```

Activate the venv or use its interpreter explicitly. Run the suite with python -m pytest -q. Run a stage with python -m src.pipeline --stage decisions. Available stages are profile, ingest, transform, validate, analytics, statistics, decisions, excel and report. Direct stages include their prerequisites. Ingest, transform and SQL checks share one transaction. Validation also performs pandas reconciliation and generates the figure. Excel includes local BI generation. The report step runs the acceptance suite and logs its result. The narrative executive brief requires review after any source change.

The cluster runs only on 127.0.0.1 port 55487. It is separate from the installed service. Keep artifacts/.pgkey private and paired with artifacts/pg18. Never point this pipeline at another cluster. To stop after use run

```powershell
& 'C:\Program Files\PostgreSQL\18\bin\pg_ctl.exe' -D (Resolve-Path artifacts/pg18) -m fast stop
```

The next database command restarts the project cluster. If a port conflict, missing key or Excel lock occurs, preserve the files and resolve that specific conflict before retrying. If a desktop verification failed run --all after correcting the installation. Check the native, model, verify and pytest logs in artifacts/runs/build. The current checkpoint is atomically replaced and run snapshots persist alongside it. After acceptance, changed dependencies stop reuse and require review. Preserve reviewed deliverables before any deliberate rebuild. Do not infer gate passage from the completed task list.
