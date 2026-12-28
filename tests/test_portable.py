from pathlib import Path
from unittest.mock import Mock
import pytest

from src import database
from src.core_cli import fixtures


def test_explicit_binary_directory(monkeypatch, tmp_path):
    p = tmp_path / ("pg_ctl.exe" if database.os.name == "nt" else "pg_ctl")
    p.touch()
    monkeypatch.setenv("MARKETPULSE_PG_BIN", str(tmp_path))
    assert Path(database.postgres_bin("pg_ctl")) == p
    with pytest.raises(FileNotFoundError):
        database.postgres_bin("initdb")


def test_dedicated_external_database(monkeypatch):
    good = Mock()
    good.info.dbname = "marketpulse_test"
    bad = Mock()
    bad.info.dbname = "postgres"
    mock_connect = Mock(side_effect=[good, bad])
    monkeypatch.setattr(database.psycopg, "connect", mock_connect)
    monkeypatch.setenv("MARKETPULSE_DB_DSN", "dbname=marketpulse_test")
    assert database.connect() is good
    monkeypatch.setenv("MARKETPULSE_DB_DSN", "dbname=postgres")
    with pytest.raises(ValueError):
        database.connect()
    bad.close.assert_called_once()


def test_ci_never_starts_implicit_cluster(monkeypatch):
    monkeypatch.delenv("MARKETPULSE_DB_DSN", raising=False)
    monkeypatch.setenv("MARKETPULSE_REQUIRE_EXTERNAL", "1")
    with pytest.raises(RuntimeError, match="MARKETPULSE_DB_DSN"):
        database.connect()


def test_fixture_failure_is_error():
    db = Mock()
    db.execute.return_value.fetchall.return_value = [(True, False)]
    with pytest.raises(RuntimeError, match="SQL fixture"):
        fixtures(db)
    db.execute.return_value.fetchall.return_value = [(True, True)]
    assert fixtures(db) == 2


def test_missing_cluster_secret_is_preserved(monkeypatch, tmp_path):
    data = tmp_path / "pg18"
    data.mkdir()
    monkeypatch.setattr(database, "ROOT", tmp_path)
    monkeypatch.setattr(database, "DATA", data)
    monkeypatch.setattr(database, "SECRET", tmp_path / ".pgkey")
    monkeypatch.setattr(database, "postgres_bin", lambda name: name)
    with pytest.raises(RuntimeError, match="original key"):
        database._project_cluster()
    assert data.is_dir()
    assert not (tmp_path / ".pgkey").exists()
