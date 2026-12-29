"""Evalua la API con un set fijo de preguntas.

Usage (desde level-2/):
    API_KEY=... python eval/evaluar.py [http://localhost:80]

"esperado": null marca una pregunta sin respuesta en la base: lo correcto es abstenerse.
"""

import json
import os
import sys
import unicodedata
from pathlib import Path

import requests

PREGUNTAS = Path(__file__).with_name("preguntas.jsonl")


def normalizar(texto: str) -> str:
    sin_tildes = unicodedata.normalize("NFKD", texto).encode("ascii", "ignore").decode()
    return sin_tildes.lower()


def acierta(respuesta: str, esperado: str | None) -> bool:
    texto = normalizar(respuesta)
    abstiene = "no tengo informacion" in texto
    if esperado is None:
        return abstiene
    return not abstiene and normalizar(esperado) in texto


def main() -> None:
    base = sys.argv[1] if len(sys.argv) > 1 else "http://localhost:80"
    headers = {"X-API-Key": os.getenv("API_KEY", "")}
    casos = [json.loads(linea) for linea in PREGUNTAS.read_text(encoding="utf-8").splitlines() if linea.strip()]
    aciertos = {True: 0, False: 0}
    totales = {True: 0, False: 0}
    for caso in casos:
        resp = requests.post(f"{base}/api/ask", json={"pregunta": caso["pregunta"]}, headers=headers, timeout=150)
        resp.raise_for_status()
        respuesta = resp.json()["respuesta"]
        con_respuesta = caso["esperado"] is not None
        ok = acierta(respuesta, caso["esperado"])
        totales[con_respuesta] += 1
        aciertos[con_respuesta] += ok
        print(f"{'OK ' if ok else 'MAL'} {caso['pregunta']} -> {' '.join(respuesta.split())[:90]}")
    print(f"\nCon respuesta: {aciertos[True]}/{totales[True]}")
    print(f"Sin respuesta (debe abstenerse): {aciertos[False]}/{totales[False]}")


if __name__ == "__main__":
    main()
