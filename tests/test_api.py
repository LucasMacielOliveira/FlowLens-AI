from io import BytesIO

from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_health_endpoint() -> None:
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_home_page_is_available() -> None:
    response = client.get("/")

    assert response.status_code == 200
    assert "FlowLens AI" in response.text


def test_sample_data_is_available() -> None:
    response = client.get("/sample-data")

    assert response.status_code == 200
    assert "automation_name" in response.text


def test_upload_csv_returns_analysis() -> None:
    content = (
        b"automation_name,executed_by,executed_at,duration_seconds,status,error_message\n"
        b"Cadastro,ana,2026-08-01T10:00:00-03:00,12.5,success,\n"
        b"Cadastro,bia,2026-08-01T11:00:00-03:00,18.5,error,CPF ausente\n"
    )

    response = client.post(
        "/api/v1/analyses",
        files={"file": ("execucoes.csv", BytesIO(content), "text/csv")},
    )

    assert response.status_code == 200
    assert response.json()["overview"]["total_executions"] == 2
    assert response.json()["overview"]["success_rate"] == 50.0


def test_upload_rejects_unsupported_extension() -> None:
    response = client.post(
        "/api/v1/analyses",
        files={"file": ("execucoes.txt", BytesIO(b"invalid"), "text/plain")},
    )

    assert response.status_code == 422
    assert "não suportado" in response.json()["detail"]["message"]
