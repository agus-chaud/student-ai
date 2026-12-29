# level-2/labs/test_api.py
"""Tests de la API librarian con pytest + TestClient de FastAPI."""

import pytest
from fastapi.testclient import TestClient

from labs.api_main import app
from labs import api_main
from labs.librarian_pkg import kb, recuperar

CLAVE = "clave-de-prueba"


@pytest.fixture(scope="module", autouse=True)
def clave():
    """La API exige API_KEY; los tests fijan una propia."""
    with pytest.MonkeyPatch.context() as mp:
        mp.setenv("API_KEY", CLAVE)
        yield


@pytest.fixture(scope="module")
def client():
    """Cliente de pruebas que apunta a la app (sin levantar uvicorn)."""
    with TestClient(app, headers={"X-API-Key": CLAVE}) as c:
        yield c


@pytest.fixture(scope="module", autouse=True)
def indexar(client):
    """Indexa la KB una sola vez para toda la bateria de tests."""
    client.post("/api/index")


def test_health(client):
    """El endpoint /health debe reportar que el servicio esta vivo."""
    resp = client.get("/health")
    assert resp.status_code == 200
    assert resp.json() == {"status": "ok"}


def test_index_devuelve_parrafos(client):
    """El endpoint /api/index debe devolver la cantidad indexada."""
    resp = client.post("/api/index")
    assert resp.status_code == 200
    assert resp.json()["indexados"] > 0


def test_ask_responde_con_citas(client, monkeypatch):
    """/api/ask debe devolver pregunta, respuesta y fuentes."""

    def fake_generar(pregunta, contexto):
        return f"Respuesta de prueba. (Fuente: {contexto[0][1]})"

    monkeypatch.setattr(api_main, "generar", fake_generar)
    resp = client.post("/api/ask", json={"pregunta": "¿Que es una API REST?"})
    assert resp.status_code == 200
    data = resp.json()
    assert data["pregunta"] == "¿Que es una API REST?"
    assert "Respuesta de prueba" in data["respuesta"]
    assert len(data["fuentes"]) > 0


def test_ask_pregunta_vacia_devuelve_422(client):
    """Una pregunta vacia debe ser rechazada por Pydantic (422)."""
    resp = client.post("/api/ask", json={"pregunta": ""})
    assert resp.status_code == 422


def test_ask_sin_campo_devuelve_422(client):
    """Un request sin el campo 'pregunta' debe ser rechazado (422)."""
    resp = client.post("/api/ask", json={})
    assert resp.status_code == 422


@pytest.mark.parametrize("ruta", ["/api/index", "/api/ask"])
def test_sin_clave_devuelve_401(client, ruta):
    resp = client.post(ruta, json={"pregunta": "hola"}, headers={"X-API-Key": "otra"})
    assert resp.status_code == 401


def test_sin_clave_configurada_devuelve_503(client, monkeypatch):
    monkeypatch.delenv("API_KEY")
    assert client.post("/api/index").status_code == 503


def test_error_interno_no_se_expone(client, monkeypatch):
    def falla(pregunta):
        raise RuntimeError("detalle secreto")

    monkeypatch.setattr(api_main, "recuperar", falla)
    resp = client.post("/api/ask", json={"pregunta": "hola"})
    assert resp.status_code == 500
    assert "secreto" not in resp.text


def test_sin_contexto_se_abstiene_sin_llamar_al_modelo(client, monkeypatch):
    def no_llamar(pregunta, contexto):
        raise AssertionError("no debia llamar al modelo")

    monkeypatch.setattr(api_main, "recuperar", lambda pregunta: [])
    monkeypatch.setattr(api_main, "generar", no_llamar)
    resp = client.post("/api/ask", json={"pregunta": "algo ajeno"})
    assert resp.status_code == 200
    assert resp.json()["respuesta"] == "No tengo informacion sobre eso."
    assert resp.json()["fuentes"] == []


def test_si_el_mas_parecido_pasa_se_entregan_todos(client):
    """El umbral decide si hay tema, no recorta parrafos de a uno."""
    assert len(recuperar("¿Cual es la ventaja del RAG?")) == 3


def test_recuperar_se_abstiene_si_todo_esta_lejos(client, monkeypatch):
    monkeypatch.setenv("MAX_DISTANCIA", "0")
    assert recuperar("¿Que es una API REST?") == []


def test_cada_parrafo_indexado_lleva_su_titulo(tmp_path):
    archivo = tmp_path / "kb.md"
    archivo.write_text("## Mascota\n\nSe llama Tito.\n\nEs un pinguino.\n", encoding="utf-8")
    parrafos, fuentes = kb._leer_parrafos(str(archivo))
    assert parrafos == ["Mascota\nSe llama Tito.\nEs un pinguino."]
    assert fuentes == ["Mascota"]
