# level-2/labs/api_main.py
"""API FastAPI del servicio librarian con modelos Pydantic y observabilidad.

Usage:
    uvicorn labs.api_main:app --reload
"""

import logging
import os
import secrets
from contextlib import asynccontextmanager

from fastapi import Depends, FastAPI, Header, HTTPException

from labs.librarian_pkg import indexar_base, recuperar, generar
from labs.models import PreguntaRequest, RespuestaResponse
from labs.metrics import registrar_metricas, metricas_resumen

logging.basicConfig(level=logging.INFO)

logger = logging.getLogger("librarian")
SIN_DATOS = "No tengo informacion sobre eso."


def exigir_clave(x_api_key: str = Header(default="")) -> None:
    """Exige la cabecera X-API-Key. Sin API_KEY configurada no se atiende nada."""
    clave = os.getenv("API_KEY", "")
    if not clave:
        raise HTTPException(status_code=503, detail="API sin clave configurada")
    if not secrets.compare_digest(x_api_key.encode(), clave.encode()):
        raise HTTPException(status_code=401, detail="Clave invalida")


@asynccontextmanager
async def al_arrancar(app: FastAPI):
    """Reindexa al arrancar: reiniciar el servicio toma la base actual."""
    indexar_base()
    yield


app = FastAPI(
    lifespan=al_arrancar,
    title="Librarian API",
    description="Asistente RAG que responde con citas de la base de conocimiento.",
    version="0.3.0",
)

registrar_metricas(app)


@app.get("/health")
def health() -> dict:
    """Verifica que el servicio esta vivo."""
    return {"status": "ok"}


@app.get("/metrics", dependencies=[Depends(exigir_clave)])
def metrics() -> dict:
    """Resumen de metricas: requests, latencia y errores."""
    return metricas_resumen()


@app.post("/api/index", dependencies=[Depends(exigir_clave)])
def api_index() -> dict:
    """Indexa la base de conocimiento en ChromaDB."""
    n = indexar_base()
    return {"indexados": n}


@app.post("/api/ask", response_model=RespuestaResponse, dependencies=[Depends(exigir_clave)])
def ask(body: PreguntaRequest) -> RespuestaResponse:
    """Responde una pregunta usando el RAG y devuelve las fuentes."""
    try:
        contexto = recuperar(body.pregunta)
        respuesta = generar(body.pregunta, contexto) if contexto else SIN_DATOS
    except Exception as exc:  # noqa: BLE001
        logger.exception("error al responder")
        raise HTTPException(status_code=500, detail="Error interno") from exc

    fuentes = [fuente for _, fuente in contexto]
    return RespuestaResponse(pregunta=body.pregunta, respuesta=respuesta, fuentes=fuentes)
