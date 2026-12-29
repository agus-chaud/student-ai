"""Prueba la imagen levantada, con el modelo real. Se saltea sin LIBRARIAN_URL.

Usage (desde level-2/):
    LIBRARIAN_URL=http://localhost:80 API_KEY=... python -m pytest labs/test_contenedor.py
"""

import os
import time

import pytest
import requests

URL = os.getenv("LIBRARIAN_URL")
pytestmark = pytest.mark.skipif(not URL, reason="define LIBRARIAN_URL")
CABECERAS = {"X-API-Key": os.getenv("API_KEY", "")}


@pytest.fixture(scope="module", autouse=True)
def lista():
    for _ in range(60):
        try:
            if requests.get(f"{URL}/health", timeout=2).ok:
                return
        except requests.ConnectionError:
            pass
        time.sleep(1)
    pytest.fail("la API no arranco")


def preguntar(texto):
    resp = requests.post(f"{URL}/api/ask", json={"pregunta": texto}, headers=CABECERAS, timeout=150)
    assert resp.status_code == 200, resp.text
    return resp.json()


def test_indexa_dentro_de_la_imagen():
    resp = requests.post(f"{URL}/api/index", headers=CABECERAS, timeout=150)
    assert resp.status_code == 200, resp.text
    assert resp.json()["indexados"] > 0


def test_responde_con_datos_de_la_base():
    assert "Buenos Aires" in preguntar("¿Donde tiene su sede Z2H Academy?")["respuesta"]


def test_rechaza_sin_clave():
    resp = requests.post(f"{URL}/api/ask", json={"pregunta": "hola"}, timeout=30)
    assert resp.status_code == 401
