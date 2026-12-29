# level-2/labs/librarian_pkg/kb.py
"""Carga e indexa la base de conocimiento en ChromaDB."""

import os

import chromadb

# La base vive fuera del volumen de datos: asi un cambio llega al contenedor.
RUTA_KB = os.getenv("KB_PATH", "kb/knowledge_base.md")
RUTA_COLECCION = "data/chroma_db"
NOMBRE_COLECCION = "conocimiento"


def _leer_parrafos(archivo: str) -> tuple[list[str], list[str]]:
    """Un parrafo por seccion, con su titulo unido al texto (DEC-002)."""
    with open(archivo, encoding="utf-8") as f:
        contenido = f.read()

    parrafos = []
    fuentes = []
    # Lo que esta antes del primer "## " es la introduccion del archivo, no conocimiento.
    for seccion in ("\n" + contenido).split("\n## ")[1:]:
        titulo, _, cuerpo = seccion.partition("\n")
        bloques = [b.strip() for b in cuerpo.split("\n\n") if b.strip()]
        if bloques:
            fuentes.append(titulo.strip())
            parrafos.append("\n".join([titulo.strip(), *bloques]))

    return parrafos, fuentes


def indexar_base(archivo: str = RUTA_KB) -> int:
    """Indexa la KB en ChromaDB y devuelve cuantos parrafos se guardaron."""
    client = chromadb.PersistentClient(path=RUTA_COLECCION)
    coleccion = client.get_or_create_collection(NOMBRE_COLECCION)

    parrafos, fuentes = _leer_parrafos(archivo)

    ids_existentes = coleccion.get()["ids"]
    if ids_existentes:
        coleccion.delete(ids=ids_existentes)

    coleccion.add(
        documents=parrafos,
        ids=[f"kb-{i}" for i in range(len(parrafos))],
        metadatas=[{"fuente": f} for f in fuentes],
    )
    return len(parrafos)
