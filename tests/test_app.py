from unittest.mock import MagicMock

import psycopg2
import pytest

from app import app


@pytest.fixture
def client():
    app.config.update(TESTING=True)
    return app.test_client()


def test_health_does_not_need_database(client, monkeypatch):
    def unexpected_connection(**kwargs):
        pytest.fail("Health endpoint must not connect to PostgreSQL")

    monkeypatch.setattr("app.psycopg2.connect", unexpected_connection)
    response = client.get("/health")
    assert response.status_code == 200
    assert response.data == b"ok\n"


def test_index_inserts_visit_and_returns_count(client, monkeypatch):
    connection = MagicMock()
    cursor = connection.cursor.return_value.__enter__.return_value
    cursor.fetchone.return_value = (7,)
    connect = MagicMock(return_value=connection)
    monkeypatch.setattr("app.psycopg2.connect", connect)
    monkeypatch.setenv("DB_HOST", "test-db")
    monkeypatch.setenv("POSTGRES_DB", "testdb")
    monkeypatch.setenv("POSTGRES_USER", "tester")
    monkeypatch.setenv("POSTGRES_PASSWORD", "test-password")

    response = client.get("/")

    assert response.status_code == 200
    assert response.data == b"Visits: 7\n"
    connect.assert_called_once_with(
        host="test-db", dbname="testdb", user="tester", password="test-password", connect_timeout=3
    )
    assert [call.args[0] for call in cursor.execute.call_args_list] == [
        "CREATE TABLE IF NOT EXISTS visits (id SERIAL PRIMARY KEY)",
        "INSERT INTO visits DEFAULT VALUES",
        "SELECT count(*) FROM visits",
    ]


def test_index_returns_503_when_database_unavailable(client, monkeypatch):
    connect = MagicMock(side_effect=psycopg2.OperationalError("connection refused"))
    monkeypatch.setattr("app.psycopg2.connect", connect)
    response = client.get("/")
    assert response.status_code == 503
    assert response.data.startswith(b"No database:")


def test_database_failure_does_not_break_next_request(client, monkeypatch):
    connection = MagicMock()
    connection.cursor.return_value.__enter__.return_value.fetchone.return_value = (1,)
    connect = MagicMock(side_effect=[psycopg2.OperationalError("offline"), connection])
    monkeypatch.setattr("app.psycopg2.connect", connect)
    assert client.get("/").status_code == 503
    assert client.get("/").data == b"Visits: 1\n"
